import os
import unittest
from unittest.mock import patch

with patch.dict(os.environ, {"TELEGRAM_BOT_TOKEN": "123:test-token"}):
    from config import Config
    from services.iol_mock import construir_mock
    from services.caucion_service import ServicioCauciones, AnalizadorMercado
    from services.cache_service import CacheService
    from services.historial_service import HistorialService
    from models.models import ConfiguracionUsuario


class MockMarketTests(unittest.TestCase):
    def test_sequence_and_missing_quote(self):
        provider = construir_mock("normal")
        try:
            frames = [provider.obtener_datos() for _ in range(6)]
            self.assertEqual(provider.plazo_minimo, 4)
            self.assertEqual(max(d.tasa for d in frames[4]), 105)
            self.assertNotIn(7, [d.dias for d in frames[5]])
            self.assertEqual(provider.obtener_datos(), frames[0])
        finally:
            provider.client.close()

    def test_simulated_market_and_user_filters(self):
        provider = construir_mock("weekday")
        try:
            with patch.object(Config, "MOCK_MODE", True):
                svc = ServicioCauciones(provider, CacheService(), HistorialService(), AnalizadorMercado())
                datos = svc.obtener_datos()
                cfg = ConfiguracionUsuario(plazos_alertas=[7])
                resultado = svc.analizar(0, cfg, datos)
                self.assertEqual([d.dias for d in resultado.oportunidades], [1, 7])
                self.assertIsNotNone(svc.get_estadisticas_hoy())
        finally:
            provider.client.close()
