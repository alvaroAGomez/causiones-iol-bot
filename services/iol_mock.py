"""Offline HTTP transport for the real IOL REST provider (no network)."""
import json
from pathlib import Path
from threading import Lock

import httpx

from services.iol_rest import IOLRestProvider


def construir_mock(escenario="normal"):
    archivo = Path(__file__).resolve().parents[1] / "fixtures" / "iol_mock.json"
    escenarios = json.loads(archivo.read_text(encoding="utf-8"))
    if escenario not in escenarios:
        raise ValueError(f"Escenario mock desconocido: {escenario}")
    frames = escenarios[escenario]
    plazos = sorted({int(k) for frame in frames for k in frame})
    lock = Lock()
    # The provider fetches each term once per cycle. Keep one common frame
    # across concurrent requests, advancing after the last term.
    indice = 0
    vistos = set()

    def responder(request):
        nonlocal indice
        path = request.url.path
        if path == "/auth/token":
            data = {"access_token": "mock-token", "refresh_token": "mock-refresh", "expires_in": 900}
        elif request.headers.get("Authorization") != "Bearer mock-token":
            return httpx.Response(401, json={"error": "mock unauthorized"})
        elif path == "/broker/market-data/repos/terms":
            data = [{"term_id": d, "term_days": d} for d in plazos]
        elif path == "/broker/market-data/repos/quotes":
            plazo = int(request.url.params["term_id"])
            with lock:
                tasa = frames[indice].get(str(plazo))
                vistos.add(plazo)
                if len(vistos) == len(plazos):
                    vistos.clear()
                    indice = (indice + 1) % len(frames)
            data = [] if tasa is None else [{"position": 1, "ask": {"rate": tasa, "amount": 1000000}}]
        else:
            return httpx.Response(404, json={"error": "mock route not found"})
        return httpx.Response(200, json={"data": data, "error": None})

    client = httpx.Client(base_url="https://iol.mock.invalid", transport=httpx.MockTransport(responder))
    return IOLRestProvider("mock-user", "mock-password", client)
