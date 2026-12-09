import os
import unittest
from unittest.mock import Mock, patch
import httpx

with patch.dict(os.environ, {"TELEGRAM_BOT_TOKEN": "123:test-token"}):
    from models.models import DatosCaucion, ConfiguracionUsuario
    from services.iol_rest import IOLRestProvider
    from services.caucion_service import ServicioCauciones, AnalizadorMercado


class IOLRestTests(unittest.TestCase):
    def test_auth_terms_and_quotes(self):
        def handle(request):
            path = request.url.path
            if path == "/auth/token":
                data = {"access_token": "fake", "refresh_token": "fake-refresh", "expires_in": 900}
            elif path.endswith("/terms"):
                self.assertEqual(request.headers["Authorization"], "Bearer fake")
                data = [{"term_id": 42, "term_days": 4}, {"term_id": 77, "term_days": 7}]
            else:
                self.assertTrue(path.endswith("/quotes"))
                data = [{"position": 1, "ask": {"rate": 25.5, "amount": 1000}}]
            return httpx.Response(200, json={"data": data, "error": None})
        with httpx.Client(base_url="https://example.invalid", transport=httpx.MockTransport(handle)) as client:
            provider = IOLRestProvider("fake-user", "fake-password", client)
            self.assertEqual(provider.obtener_datos(), [DatosCaucion(4, 25.5), DatosCaucion(7, 25.5)])
            self.assertEqual(provider.plazo_minimo, 4)

    def test_users_have_independent_terms(self):
        svc = ServicioCauciones(Mock(), Mock(), Mock(), AnalizadorMercado())
        svc.plazo_minimo = 4
        data = [DatosCaucion(4, 25), DatosCaucion(7, 35), DatosCaucion(30, 40)]
        a = ConfiguracionUsuario(plazos_alertas=[7])
        b = ConfiguracionUsuario(plazo_automatico=False, plazos_alertas=[30])
        self.assertEqual([d.dias for d in svc.analizar(0, a, data).oportunidades], [4, 7])
        self.assertEqual([d.dias for d in svc.analizar(0, b, data).oportunidades], [4, 30])
        self.assertEqual(svc.analizar(0, ConfiguracionUsuario(), data[1:]).oportunidades, [])
