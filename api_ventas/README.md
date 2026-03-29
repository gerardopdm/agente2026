# API Ventas Simuladas

API REST que simula un sistema de ventas con SQLite. Expone resumen global de ventas y detalle por venta (cabecera + partidas).

## Requisitos

- Python 3.11+
- Dependencias: `pip install -r api_ventas/requirements.txt` (o instalar desde la raíz del proyecto con el venv activado).

## Inicializar la base de datos

Desde la **raíz del proyecto**, con el entorno virtual activado:

```powershell
python -m api_ventas.init_db
```

Para forzar la recarga de datos de ejemplo (borra ventas/partidas y vuelve a insertar):

```powershell
python -m api_ventas.init_db --force
```

La base SQLite se crea en `api_ventas/data/ventas.db`. Para usar otra ruta, define la variable de entorno `VENTAS_DB_PATH`.

## Ejecutar la API

Desde la **raíz del proyecto**:

```powershell
uvicorn api_ventas.main:app --reload --host 0.0.0.0 --port 8002
```

- **API:** http://localhost:8002/
- **Documentación Swagger:** http://localhost:8002/docs
- **Health:** http://localhost:8002/health/

Para otro puerto o host, usa las opciones `--port` y `--host` de uvicorn. La variable de entorno `PORT` no se usa por defecto; pásala en la línea de comandos.

## Endpoints

| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/health/` | Estado del servicio |
| GET | `/api/ventas/` | Listado de ventas con total por venta. Filtros: `fecha_desde`, `fecha_hasta`, `ciudad`, `estado` |
| GET | `/api/ventas/{id}/` | Detalle de una venta (cabecera + partidas + total_venta) |

Ejemplos:

- `GET /api/ventas/` — todas las ventas
- `GET /api/ventas/?ciudad=Ciudad de México` — ventas en CDMX
- `GET /api/ventas/1/` — detalle de la venta con id 1

## Estructura

```
api_ventas/
├── __init__.py
├── main.py          # FastAPI app y rutas
├── database.py     # SQLite, tablas, seed
├── init_db.py      # Script de inicialización
├── requirements.txt
├── data/           # ventas.db (generado)
└── README.md
```

Ver [ESPECIFICACION_API_VENTAS_SIMULADOR.md](../docs/ESPECIFICACION_API_VENTAS_SIMULADOR.md) para el diseño completo.
