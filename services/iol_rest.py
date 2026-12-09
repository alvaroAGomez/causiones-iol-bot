"""Proveedor REST de IOL: exclusivamente lectura de datos de mercado."""
import logging
import math
import os
import threading
import time
from concurrent.futures import ThreadPoolExecutor

import httpx

from models.models import DatosCaucion

logger = logging.getLogger(__name__)


class IOLRestProvider:
    def __init__(self, username=None, password=None, client=None):
        self.username = username or os.getenv("IOL_USERNAME")
        self.password = password or os.getenv("IOL_PASSWORD")
        if not self.username or not self.password:
            raise ValueError("Configurar IOL_USERNAME e IOL_PASSWORD")
        self.client = client or httpx.Client(
            base_url="https://api.iolinversiones.com", timeout=10
        )
        self._lock = threading.Lock()
        self._token = None
        self._refresh = None
        self._expires = 0.0
        self._terms = []
        self._terms_until = 0.0
        self.plazo_minimo = None
        self._blocked_until = 0.0

    @staticmethod
    def _data(response):
        response.raise_for_status()
        payload = response.json()
        if payload.get("error") is not None or payload.get("data") is None:
            raise ValueError("Respuesta IOL inválida")
        return payload["data"]

    def _access_token(self, rejected=None):
        with self._lock:
            if self._token and time.monotonic() < self._expires and self._token != rejected:
                return self._token
            data = None
            if self._refresh:
                response = self.client.post("/auth/token", json={
                    "grant_type": "refresh_token", "refresh_token": self._refresh
                })
                if response.status_code not in (400, 401, 403):
                    data = self._data(response)
            if data is None:
                data = self._data(self.client.post("/auth/token", json={
                    "grant_type": "password", "username": self.username,
                    "password": self.password
                }))
            self._token = data["access_token"]
            self._refresh = data["refresh_token"]
            self._expires = time.monotonic() + max(0, float(data["expires_in"]) - 60)
            return self._token

    def _get(self, path, **params):
        if time.monotonic() < self._blocked_until:
            raise RuntimeError("IOL temporalmente limitado")
        token = self._access_token()
        response = self.client.get(path, params=params,
                                   headers={"Authorization": f"Bearer {token}"})
        if response.status_code == 401:
            token = self._access_token(rejected=token)
            response = self.client.get(path, params=params,
                                       headers={"Authorization": f"Bearer {token}"})
        if response.status_code == 429:
            try:
                delay = max(60, int(response.headers.get("Retry-After", "60")))
            except ValueError:
                delay = 60
            self._blocked_until = time.monotonic() + delay
        return self._data(response)

    def _quote(self, term):
        try:
            rows = self._get("/broker/market-data/repos/quotes",
                             currency="ARS", term_id=term["term_id"])
            # Mantener la tasa tomadora: ask, según el contrato oficial.
            for row in sorted(rows, key=lambda r: r["position"]):
                ask = row.get("ask") or {}
                rate = float(ask.get("rate") or 0)
                amount = float(ask.get("amount") or 0)
                if math.isfinite(rate) and math.isfinite(amount) and rate > 0 and amount > 0:
                    return DatosCaucion(int(term["term_days"]), rate)
        except (httpx.HTTPError, ValueError, KeyError, TypeError, RuntimeError) as exc:
            logger.warning("IOL: error consultando plazo %s (%s)", term.get("term_days"), type(exc).__name__)
        return None

    def obtener_datos(self):
        try:
            if time.monotonic() >= self._terms_until:
                self._terms = self._get("/broker/market-data/repos/terms", currency="ARS")
                self._terms_until = time.monotonic() + 300
            terms = [t for t in self._terms if 1 <= int(t["term_days"]) <= 60]
            self.plazo_minimo = min((int(t["term_days"]) for t in terms), default=None)
            if not terms:
                return []
            with ThreadPoolExecutor(max_workers=4) as pool:
                return sorted((d for d in pool.map(self._quote, terms) if d is not None),
                              key=lambda d: d.dias)
        except (httpx.HTTPError, ValueError, KeyError, TypeError, RuntimeError) as exc:
            logger.warning("IOL: no se pudo actualizar mercado (%s)", type(exc).__name__)
            return []
