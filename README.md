# Agente LLM 2026

Prototipo de agente conversacional basado en modelos de lenguaje (ver [PRD](docs/PRD.MD) y [Plan por fases](docs/PLAN_DESARROLLO_FASES.MD)).

## Fase 1 — Fundamentos y autenticación ✅

- **Stack:** Python 3.11+, Django 5, Django REST Framework, JWT (Simple JWT), MariaDB o SQLite.
- **Apps:** `core`, `users`, `conversations` (esqueleto).
- **Auth:** `POST /auth/login/`, `POST /auth/refresh/`, `GET /auth/me/`.
- **API:** `GET /health/`, OpenAPI en `/api/schema/`, Swagger UI en `/api/schema/swagger/`.

## Fase 2 — Catálogo de LLMs ✅

- **App:** `apps.llms` (modelo `LLMConnection`, API key cifrada, panel en Django admin).
- **Proveedores:** OpenAI, Anthropic, Google Gemini, Groq, Ollama (LangChain unificado).
- **Endpoint:** `POST /api/chat/test-llm/` con `message` y opcionalmente `connection_id`; devuelve la respuesta del modelo.

### Requisitos

- Python 3.11 o superior.
- Por defecto se usa **SQLite** (`USE_SQLITE=True` en `.env`), sin dependencias extra.
- Para **MariaDB**: instalar librerías C del sistema y luego `pip install -r requirements-mysql.txt` (ver comentarios en ese archivo por distro).

### Instalación

1. Clonar o abrir el proyecto y crear/activar el entorno virtual (o configurar `pyenv` con una versión 3.11+).

2. Instalar dependencias:

   ```bash
   pip install -r requirements.txt
   ```

3. Copiar variables de entorno:

   ```bash
   copy .env.example .env
   ```

   Editar `.env`: al menos `SECRET_KEY` y, si quieres MariaDB, `USE_SQLITE=False` y los valores `DB_*`.

4. Aplicar migraciones:

   ```bash
   python manage.py migrate
   ```

5. Crear un superusuario (opcional):

   ```bash
   python manage.py createsuperuser
   ```

6. (Opcional) Crear el venv en Windows: ver [docs/entorno-windows.md](docs/entorno-windows.md) y `.\scripts\setup-venv-windows.ps1`.

### Cómo ejecutar backend y frontend

Hay que levantar **backend** y **frontend** por separado (en dos terminales).

**Backend (Django API)**

Con el entorno virtual activado (o `pyenv`/venv según tu setup), desde la **raíz del proyecto**:

```bash
python manage.py runserver
```

- API en: `http://localhost:8000/`
- Health: `http://localhost:8000/health/`
- Swagger: `http://localhost:8000/api/schema/swagger/`

**Frontend (Vite + React)**

Desde una **segunda terminal**, en la carpeta del frontend:

```bash
cd frontend
npm install
npm run dev
```

- App en: `http://localhost:5173/` (o el puerto que indique Vite).

Para producción: `npm run build` genera la build en `frontend/dist`; el backend puede servir esos estáticos si se configura.

### Pruebas sugeridas (Fase 1)

- **Health:** `GET http://localhost:8000/health/` → `{"status":"ok","version":"1.0.0"}`.
- **Swagger:** abrir `http://localhost:8000/api/schema/swagger/`.
- **Login:** `POST http://localhost:8000/auth/login/` con `username` y `password` → devuelve `access` y `refresh`.
- **Usuario actual:** `GET http://localhost:8000/auth/me/` con header `Authorization: Bearer <access>`.
- **Endpoint protegido:** `GET http://localhost:8000/api/` con token; sin token debe devolver 401.

### Pruebas sugeridas (Fase 2)

- En **Django admin** → Conexiones LLM: crear una conexión (p. ej. OpenAI u Ollama), poner API key si aplica, modelo (ej. `gpt-4o-mini` o `llama3.2`), activar y marcar "por defecto".
- **Test LLM:** `POST http://localhost:8000/api/chat/test-llm/` con header `Authorization: Bearer <token>` y body `{"message": "Di hola en una palabra"}` → respuesta con `response`, `connection_id`, `model`.

### API Ventas Simuladas

API REST independiente que simula datos de ventas (SQLite) para pruebas y futura integración con MCP.

- **Inicializar datos:** `python -m api_ventas.init_db`
- **Ejecutar API:** `python -m uvicorn api_ventas.main:app --reload --host 0.0.0.0 --port 8002`
- **Documentación:** [api_ventas/README.md](api_ventas/README.md) y [docs/ESPECIFICACION_API_VENTAS_SIMULADOR.md](docs/ESPECIFICACION_API_VENTAS_SIMULADOR.md)

Endpoints: `GET /api/ventas/` (resumen global, con filtros opcionales), `GET /api/ventas/{id}/` (detalle con partidas). Swagger en `http://localhost:8002/docs`.

#### Pasos para ejecutar el servidor de la API

Desde PowerShell, en la raíz del proyecto:

1. Activar el entorno virtual:

   ```powershell
   & "$env:USERPROFILE\.venvs\agente2026\Scripts\Activate.ps1"
   ```

2. Instalar dependencias si aún no lo has hecho:

   ```powershell
   python -m pip install -r requirements.txt
   ```

3. Inicializar la base de datos con datos de ejemplo:

   ```powershell
   python -m api_ventas.init_db
   ```

4. Levantar el servidor FastAPI:

   ```powershell
   python -m uvicorn api_ventas.main:app --reload --host 0.0.0.0 --port 8002
   ```

5. Abrir la API en el navegador:

   - Swagger: `http://localhost:8002/docs`
   - Health: `http://localhost:8002/health/`
   - Ventas: `http://localhost:8002/api/ventas/`

### API Logs Prensa Hidráulica

API REST independiente que expone datos de sensores de una prensa hidráulica de línea de producción (SQLite). Incluye ~1000 registros con una zona de anomalías progresivas (ciclos 401-600) para diagnóstico.

- **Generar/regenerar datos:** `python api_logs/generate_press_db.py`
- **Ejecutar API:** `python -m uvicorn api_logs.main:app --host 127.0.0.1 --port 8003`
- **Swagger:** `http://localhost:8003/docs`

Endpoints:

| Endpoint | Descripción |
|---|---|
| `GET /health/` | Estado del servicio |
| `GET /api/metadata/` | Rangos normales y umbrales de los 9 sensores |
| `GET /api/logs/` | Listado con filtros: `timestamp_desde/hasta`, `cycle_desde/hasta`, `status`, paginación (`limit`, `offset`) |
| `GET /api/logs/anomalies/` | Solo registros `WARNING` y `ALARM` (200 registros) |
| `GET /api/logs/stats/` | Estadísticas (min, max, avg) por sensor, filtrable por `status` |
| `GET /api/logs/{log_id}/` | Detalle de un registro individual |

#### Pasos para ejecutar la API de logs

Desde PowerShell, en la raíz del proyecto:

1. Activar el entorno virtual:

   ```powershell
   & "$env:USERPROFILE\.venvs\agente2026\Scripts\Activate.ps1"
   ```

2. (Solo la primera vez) Generar la base de datos:

   ```powershell
   python api_logs/generate_press_db.py
   ```

3. Levantar el servidor FastAPI:

   ```powershell
   python -m uvicorn api_logs.main:app --host 127.0.0.1 --port 8003
   ```

4. Abrir en el navegador:

   - Swagger: `http://localhost:8003/docs`
   - Health: `http://localhost:8003/health/`
   - Logs: `http://localhost:8003/api/logs/`
   - Anomalías: `http://localhost:8003/api/logs/anomalies/`
   - Estadísticas: `http://localhost:8003/api/logs/stats/`

### Integración MCP (Fase 6)

Los servidores MCP se definen en base de datos y el agente los consume vía la herramienta `query_mcp_tool`.

- **App Django:** `apps.mcps` — modelo `MCPConnection`, admin para CRUD, cliente MCP (stdio).
- **Servidor MCP de ventas:** `mcp_ventas/` — proceso independiente que consume la API de ventas; herramientas: `listar_ventas`, `obtener_detalle_venta`.
- **Servidor MCP de logs:** `mcp_logs/` — proceso independiente que consume la API de logs de prensa; herramientas: `listar_logs`, `obtener_detalle_log`, `obtener_anomalias`, `estadisticas_sensores`, `metadata_sensores`.

#### Cómo ejecutar el servidor MCP

El servidor MCP de ventas se comunica por **stdio** (stdin/stdout). Para pruebas en terminal o para que Django lo arranque como subproceso, sigue estos pasos:

1. **Requisitos previos**
   - Tener la **API de ventas** en marcha (puerto 8002). Ver [Pasos para ejecutar el servidor de la API](#pasos-para-ejecutar-el-servidor-de-la-api).
   - Entorno virtual activado y dependencias instaladas (`pip install -r requirements.txt` incluye `mcp`; o `pip install -r mcp_ventas/requirements.txt`).

2. **Ejecutar el servidor MCP** (desde la raíz del proyecto, con el venv activo):

   ```powershell
   python -m mcp_ventas
   ```

   El proceso queda a la escucha por stdio según el protocolo MCP. No es interactivo: o bien lo dejas corriendo para pruebas con un cliente MCP, o **Django lo arranca automáticamente** como subproceso cuando el agente invoca las herramientas (`ventas.listar_ventas`, `ventas.obtener_detalle_venta`).

3. **Variable de entorno opcional**
   - `VENTAS_API_BASE_URL`: URL base de la API de ventas (por defecto: `http://127.0.0.1:8002`).

**Para usar el MCP de ventas:**

1. Tener la **API de ventas** en marcha (puerto 8002).
2. En **Django admin** → **Conexiones MCP**, crear una conexión:
   - Nombre: MCP Ventas Demo
   - Slug: `ventas-demo`
   - Tipo: stdio
   - Configuración (JSON): `{"command": "python", "args": ["-m", "mcp_ventas"], "env": {"VENTAS_API_BASE_URL": "http://127.0.0.1:8002"}}`
   - Prefijo de tools: `ventas` (opcional)
3. El agente verá las tools `ventas.listar_ventas` y `ventas.obtener_detalle_venta` y las invocará automáticamente cuando el usuario pregunte por ventas.

Documentación: [docs/ESPECIFICACION_DISENO_MCP_DB.md](docs/ESPECIFICACION_DISENO_MCP_DB.md), [mcp_ventas/README.md](mcp_ventas/README.md).

#### Servidor MCP de logs de prensa

El servidor MCP de logs se comunica por **stdio** igual que el de ventas. Expone 5 herramientas para consultar datos de sensores de la prensa.

1. **Requisitos previos**
   - Tener la **API de logs** en marcha (puerto 8003). Ver [Pasos para ejecutar la API de logs](#pasos-para-ejecutar-la-api-de-logs).
   - Entorno virtual activado y dependencias instaladas (`pip install -r mcp_logs/requirements.txt`).

2. **Ejecutar el servidor MCP** (desde la raíz del proyecto, con el venv activo):

   ```powershell
   python -m mcp_logs
   ```

3. **Variable de entorno opcional**
   - `LOGS_API_BASE_URL`: URL base de la API de logs (por defecto: `http://127.0.0.1:8003`).

**Para usar el MCP de logs en Django:**

1. Tener la **API de logs** en marcha (puerto 8003).
2. En **Django admin** → **Conexiones MCP**, crear una conexión:
   - Nombre: MCP Logs Prensa
   - Slug: `logs-prensa`
   - Tipo: stdio
   - Configuración (JSON): `{"command": "python", "args": ["-m", "mcp_logs"], "env": {"LOGS_API_BASE_URL": "http://127.0.0.1:8003"}}`
   - Prefijo de tools: `prensa` (opcional)
3. El agente verá las tools `prensa.listar_logs`, `prensa.obtener_anomalias`, `prensa.estadisticas_sensores`, `prensa.metadata_sensores` y `prensa.obtener_detalle_log`.

### Estructura del proyecto

```
agente2026/
├── config/           # Settings, URLs, schema OpenAPI
├── apps/
│   ├── core/         # Health, API root
│   ├── users/        # User, Role, auth JWT
│   ├── llms/         # Catálogo LLM, test-llm (Fase 2)
│   ├── conversations/# Agente ReAct, tools (Fase 4)
│   ├── apis/         # Conexiones API REST (Fase 5)
│   └── mcps/         # Conexiones MCP (Fase 6)
├── api_ventas/       # API ventas simuladas (FastAPI, SQLite)
├── api_logs/         # API logs prensa hidráulica (FastAPI, SQLite)
├── mcp_ventas/       # Servidor MCP de ventas (independiente)
├── mcp_logs/         # Servidor MCP de logs de prensa (independiente)
├── frontend/         # Vite + React (npm run dev)
├── docs/             # PRD y plan de fases
├── manage.py
└── requirements.txt
```

# Pasos secuenciales de ejecución
1. python -m mcp_ventas
2. python -m mcp_logs
3. python -m uvicorn api_ventas.main:app --reload --host 0.0.0.0 --port 8002
4. python -m uvicorn api_logs.main:app --host 127.0.0.1 --port 8003
5. python .\manage.py runserver
6. cd frontend
7. npm install
8. npm run dev
