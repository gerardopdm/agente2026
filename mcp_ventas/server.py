"""
Servidor MCP de ventas simuladas.
Expone tools que consumen la API REST api_ventas (GET /api/ventas/ y GET /api/ventas/{id}/).
Configuración: VENTAS_API_BASE_URL (ej: http://127.0.0.1:8002).
"""
from __future__ import annotations

import os
from typing import Optional

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Ventas Simuladas", json_response=True)

VENTAS_API_BASE_URL = os.environ.get("VENTAS_API_BASE_URL", "http://127.0.0.1:8002").rstrip("/")


def _get(url_path: str) -> dict:
    """GET a la API de ventas."""
    import urllib.request
    import json as _json
    url = f"{VENTAS_API_BASE_URL}{url_path}"
    req = urllib.request.Request(url, method="GET")
    with urllib.request.urlopen(req, timeout=30) as resp:
        return _json.loads(resp.read().decode())


@mcp.tool()
def listar_ventas(
    fecha_desde: Optional[str] = None,
    fecha_hasta: Optional[str] = None,
    ciudad: Optional[str] = None,
    estado: Optional[str] = None,
) -> str:
    """
    Lista las ventas con total por venta. Filtros opcionales: fecha_desde, fecha_hasta (YYYY-MM-DD), ciudad, estado.
    Usa esta herramienta cuando el usuario pida ver ventas, resumen de ventas o filtrar por fecha/ubicación.
    """
    params = []
    if fecha_desde:
        params.append(f"fecha_desde={fecha_desde}")
    if fecha_hasta:
        params.append(f"fecha_hasta={fecha_hasta}")
    if ciudad:
        params.append(f"ciudad={ciudad}")
    if estado:
        params.append(f"estado={estado}")
    qs = "&".join(params)
    path = "/api/ventas/" + ("?" + qs if qs else "")
    try:
        data = _get(path)
        import json
        return json.dumps(data, ensure_ascii=False, indent=2)
    except Exception as e:
        return f"Error al consultar ventas: {e}"


@mcp.tool()
def obtener_detalle_venta(venta_id: int) -> str:
    """
    Obtiene el detalle de una venta por ID: cabecera (cliente, fecha, ciudad, estado) y partidas (producto, cantidad, importe) y total_venta.
    Usa esta herramienta cuando el usuario pida el detalle de una venta concreta o las partidas/líneas de una venta.
    """
    try:
        data = _get(f"/api/ventas/{venta_id}/")
        import json
        return json.dumps(data, ensure_ascii=False, indent=2)
    except Exception as e:
        return f"Error al obtener detalle de venta {venta_id}: {e}"


def main():
    """Ejecución por stdio (por defecto)."""
    mcp.run()


if __name__ == "__main__":
    main()
