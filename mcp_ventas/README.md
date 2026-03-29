# MCP Ventas

Servidor MCP (Model Context Protocol) que expone herramientas de ventas simuladas. Consume la API REST de `api_ventas/` (FastAPI).

## Importante: dos procesos distintos

| Qué ejecutas | Para qué sirve | ¿Abre un puerto? |
|--------------|----------------|-------------------|
| **API de ventas** (`uvicorn api_ventas.main:app ... --port 8002`) | Sirve HTTP en **http://127.0.0.1:8002** (Swagger, `/api/ventas/`, etc.). | **Sí**, puerto 8002. |
| **MCP Ventas** (`python -m mcp_ventas`) | Proceso que habla por **stdin/stdout** (stdio). Lo usa Django como subproceso al invocar las tools. | **No**. No abre ningún puerto. |

- **http://127.0.0.1:8002** solo responde si tienes la **API de ventas** en marcha (uvicorn). Ejecútala en una terminal aparte.
- Si ejecutas `python -m mcp_ventas` a mano, es normal que la consola no muestre nada: el proceso queda esperando mensajes MCP por stdin. No hace falta dejarlo corriendo; Django lo arranca cuando el agente usa las herramientas de ventas.

## Requisitos

- Python 3.10+
- La API de ventas debe estar en ejecución (por defecto `http://127.0.0.1:8002`) para que el MCP pueda consultar ventas.

## Instalación

Desde la raíz del proyecto (o con el venv activo):

```bash
pip install -r mcp_ventas/requirements.txt
```

O instalar la dependencia global del proyecto: `pip install mcp`.

## Variables de entorno

- **VENTAS_API_BASE_URL**: URL base de la API de ventas (por defecto: `http://127.0.0.1:8002`).

## Herramientas expuestas

- **listar_ventas**: Lista ventas con total por venta. Parámetros opcionales: `fecha_desde`, `fecha_hasta`, `ciudad`, `estado`.
- **obtener_detalle_venta**: Detalle de una venta por ID (cabecera + partidas + total).

## Ejecución (stdio)

Para que el backend Django (cliente MCP) se conecte por stdio:

```bash
python -m mcp_ventas
```

El proceso lee/escribe en stdin/stdout según el protocolo MCP. No se usa en modo interactivo; Django lo arranca como subproceso al invocar herramientas.

## Configuración en Django

En **Admin → Conexiones MCP** crear una conexión, por ejemplo:

- **Nombre**: MCP Ventas Demo
- **Slug**: ventas-demo
- **Tipo de transporte**: stdio
- **Configuración de conexión** (JSON):
  ```json
  {
    "command": "python",
    "args": ["-m", "mcp_ventas"],
    "env": {
      "VENTAS_API_BASE_URL": "http://127.0.0.1:8002"
    }
  }
  ```
- **Prefijo de tools**: ventas (opcional; si está vacío se usa el slug).

El agente del chatbot verá las tools como `ventas.listar_ventas` y `ventas.obtener_detalle_venta` y las invocará mediante la herramienta `query_mcp_tool`.

## Cómo probar que todo funciona

1. **Para que http://127.0.0.1:8002 funcione** (y Swagger en `/docs`): en una terminal, con el venv activo, ejecuta:
   ```powershell
   python -m uvicorn api_ventas.main:app --reload --host 0.0.0.0 --port 8002
   ```
   Opcional: si aún no tienes datos, ejecuta antes `python -m api_ventas.init_db`.

2. **No hace falta** ejecutar `python -m mcp_ventas` a mano. El backend Django lo lanza como subproceso cuando el usuario hace una pregunta que requiere las herramientas de ventas (por ejemplo, "¿qué ventas hay?").
