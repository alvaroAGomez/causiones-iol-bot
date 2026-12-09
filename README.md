# 📈 Causiones IOL Bot

Bot de Telegram que monitorea en tiempo real las tasas de cauciones bursátiles desde InvertirOnline (IOL), enviando alertas personalizadas a cada usuario cuando se detectan oportunidades según sus preferencias.

También expone una API HTTP (FastAPI) con las estadísticas del día para integración con dashboards o aplicaciones externas.

---

## ✨ Características principales

### Para usuarios
- **Alertas automáticas** cuando la tasa supera tu objetivo personal.
- **Configuración flexible** desde un menú interactivo (`/menu`):
  - Tasa objetivo (TNA mínima para alertar).
  - Frecuencia de escaneo (cada cuántos minutos revisa el mercado).
  - Filtro anti-spam (variación mínima entre alertas).
  - Días de plazo a seguir en el gráfico personalizado.
  - Activar/desactivar Top 3 mejores tasas en las alertas.
- **Gráficos de tendencia** general y personalizado.
- **Top 3** mejores tasas del momento incluidas en las alertas.
- **Alertas críticas** (tasas extremas) enviadas por Telegram.

### Para el administrador
- Modo **Abierto/Cerrado**: controla si los nuevos usuarios se aprueban automáticamente o requieren autorización manual.
- **Aprobación de usuarios** pendientes con botones inline.
- **Lista de usuarios** con estado (VIP / Pendiente).
- **Estadísticas** del bot (total usuarios, tokens, etc.).

### API HTTP
- Endpoint de estadísticas del día (tasa máxima, mínima, promedio, última).
- Endpoint de health check.
- Protección opcional con API Key (header `X-API-Key`).
- CORS configurado para integración con frontends.

---

## 📁 Estructura del proyecto

```
├── main.py                 # Entrypoint: bot + API en el mismo event loop
├── config.py               # Variables de entorno y constantes
├── api/
│   └── app.py              # App FastAPI y endpoints
├── bot/
│   ├── handlers.py         # Comandos y lógica del bot
│   └── formateo.py         # Formateo de mensajes y reportes
├── services/
│   ├── caucion_service.py  # Lógica de negocio y análisis
│   ├── scraper_iol.py      # Scraping de datos de IOL
│   ├── cache_service.py    # Caché de datos recientes
│   └── historial_service.py# Historial de puntos de datos
├── models/
│   └── models.py           # Modelos de datos (dataclasses)
├── requirements.txt
├── env.example             # Plantilla de variables de entorno
└── .gitignore
```

---

## 🛠️ Requisitos

- Python 3.10+
- pip

### Dependencias principales

| Paquete | Uso |
|---------|-----|
| python-telegram-bot | Framework del bot |
| fastapi + uvicorn | API HTTP |
| requests | Peticiones HTTP |
| pandas + lxml | Parsing de tablas HTML |
| matplotlib | Generación de gráficos |
| python-dotenv | Carga de `.env` |
| pytz | Manejo de zonas horarias |

---

## 🚀 Instalación

1. **Clonar el repositorio**

2. **Crear entorno virtual:**

```bash
python -m venv .venv
```

3. **Activar entorno virtual:**

Windows:
```bat
.venv\Scripts\activate
```

Linux/macOS:
```bash
source .venv/bin/activate
```

4. **Instalar dependencias:**

```bash
pip install -r requirements.txt
```

---

## ⚙️ Configuración

1. Copiar la plantilla de variables de entorno:

```bash
cp env.example .env
```

2. Completar las variables en `.env`:

| Variable | Requerida | Descripción |
|----------|-----------|-------------|
| `TELEGRAM_BOT_TOKEN` | ✅ | Token del bot obtenido de @BotFather |
| `TELEGRAM_ADMIN_ID` | ❌ | Chat ID del administrador (si no se setea, no hay funciones admin) |
| `DONAR_ALIAS_PPAY` | ❌ | Alias para donaciones por Personal Pay |
| `DONAR_LEMONTAG` | ❌ | LemonTag para donaciones por Lemon |
| `DONAR_USDT_TRC20` | ❌ | Dirección USDT (TRC20) para donaciones crypto |
| `DONAR_MP_LINK` | ❌ | Link de Mercado Pago para donaciones |
| `API_HOST` | ❌ | Host de la API (default configurable) |
| `API_PORT` | ❌ | Puerto de la API (default configurable) |
| `API_KEY` | ❌ | Clave para proteger el endpoint (si está vacío, es público) |

---

## ▶️ Ejecución

```bash
python main.py
```

Esto inicia simultáneamente:
- 🤖 El bot de Telegram (polling)
- 🌐 La API HTTP

---

## 🤖 Comandos del Bot

### Comandos de usuario

| Comando | Descripción |
|---------|-------------|
| `/start` | Registrarse / iniciar el bot |
| `/menu` | Menú interactivo de configuración |
| `/ahora` | Ver tasas actuales del mercado |
| `/tendencia` | Gráfico general de tendencia del día |
| `/mitendencia` | Gráfico personalizado (plazo configurado) |
| `/ayuda` | Guía de uso detallada |
| `/donar` | Opciones para apoyar el bot |
| `/stop` | Detener alertas automáticas |

### Comandos de administrador

| Comando | Descripción |
|---------|-------------|
| `/modo` | Alternar entre modo Abierto/Cerrado |
| `/pendientes` | Ver y aprobar/rechazar solicitudes |
| `/usuarios` | Lista completa de usuarios registrados |
| `/stats` | Estadísticas generales del bot |

---

## 🌐 API HTTP

### Endpoints

| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/health` | Health check |
| GET | `/api/estadisticas/hoy` | Estadísticas de cauciones del día |

### Autenticación

Si `API_KEY` está configurada, se requiere el header:

```
X-API-Key: <tu_clave>
```

### Ejemplo de respuesta

```json
{
  "fecha": "2026-05-24",
  "mercado_abierto": true,
  "total_registros": 48,
  "tasa_minima": 42.50,
  "tasa_maxima": { "valor": 68.75, "hora": "14:35:12" },
  "promedio": 55.30,
  "ultima_tasa": { "valor": 63.10, "hora": "17:30:02" }
}
```

---

## Pruebas automatizadas

Con las dependencias de `requirements.txt` instaladas, ejecutá desde la raíz:

```bash
python -m unittest discover -s tests -v
```

Las pruebas usan respuestas simuladas de IOL y Telegram, un reloj controlado y la API en memoria. No requieren credenciales reales.

---

## 📋 Notas

- El archivo `.env` está excluido de git por seguridad.
- `bot_datos.pickle` (persistencia de usuarios) también se ignora en git.
- El bot monitorea de lunes a viernes, de 10:25 hasta antes de las 17:00 (hora argentina). Actualizá `Config.DIAS_SIN_CAUCIONES` en `config.py` con las jornadas sin cauciones del [calendario de BYMA](https://www.byma.com.ar/mercado/calendario-bursatil).
- Los datos se consultan mediante IOL REST periódicamente y se mantienen en caché para optimizar rendimiento.
- El archivo `Causiones-IOL-Bot.py` es una versión legacy monolítica; el entrypoint recomendado es `main.py`.

## Migración a IOL REST

Copiar `.env.example` a `.env` y completar `IOL_USERNAME`, `IOL_PASSWORD` e `IOL_POLL_SECONDS` (300 por defecto). El bot usa exclusivamente la API REST para cotizaciones ARS; el scraper queda como código legacy sin uso en main.py. No se realizan operaciones bursátiles. En `/menu` → Plazos de alertas, ingresar `auto` (menor vencimiento habilitado), `auto 2 7` o `2 3 7` (días exactos, 1–60). Los usuarios existentes migran al modo automático. El Top 3 queda limitado a los plazos seleccionados. Los gráficos mantienen su configuración anterior. Ejecutar `python -m unittest discover -s tests -v` antes de desplegar. Confirmar tasas tomadoras y límites de IOL en una rueda real antes de producción.


## Pruebas locales sin IOL

Usar un token de un bot Telegram de pruebas (BotFather), no el bot de producción.
En el archivo local .env:

```dotenv
IOL_MODE=mock
IOL_MOCK_SCENARIO=normal
IOL_MOCK_POLL_SECONDS=10
API_HOST=127.0.0.1
```

No requiere usuario ni contraseña IOL. El proveedor REST procesa respuestas HTTP
simuladas mediante httpx.MockTransport, sin conexión de red a IOL. El bot de
Telegram sí requiere conexión y su propio token. La persistencia de usuarios
mock se guarda en bot_datos_mock.pickle, separada de producción.

Escenarios editables en fixtures/iol_mock.json: normal (4, 7, 14, 30 días,
incluye pico de 105% y ausencia de cotización a 7 días) y weekday (1, 2, 3, 7).
Cada ciclo recorre un snapshot y vuelve al primero al terminar.

Con python main.py, probar /start, /menu, /ahora, /tendencia y /mitendencia.
Configurar alertas a 0.1 minutos para observar los ciclos rápidamente.
Consultar GET /api/estadisticas/hoy: en mock devuelve simulado=true y
mercado_abierto=false. El historial se llena a medida que pasan los ciclos.
Para volver a producción, IOL_MODE=rest y credenciales reales; nunca publicar
el .env. Ejecutar pruebas con IOL_MODE=rest (usan transportes HTTP simulados).
