"""
Servidor MCP de logs de prensa hidráulica.
Expone tools que consumen la API REST api_logs (puerto 8003).
Configuración: LOGS_API_BASE_URL (ej: http://127.0.0.1:8003).
"""
from __future__ import annotations

import os
from typing import Optional

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Logs Prensa Hidráulica", json_response=True)

LOGS_API_BASE_URL = os.environ.get("LOGS_API_BASE_URL", "http://127.0.0.1:8003").rstrip("/")


def _get(url_path: str) -> dict:
    """GET a la API de logs."""
    import urllib.request
    import json as _json
    url = f"{LOGS_API_BASE_URL}{url_path}"
    req = urllib.request.Request(url, method="GET")
    with urllib.request.urlopen(req, timeout=30) as resp:
        return _json.loads(resp.read().decode())


@mcp.tool()
def listar_logs(
    cycle_desde: Optional[int] = None,
    cycle_hasta: Optional[int] = None,
    timestamp_desde: Optional[str] = None,
    timestamp_hasta: Optional[str] = None,
    status: Optional[str] = None,
    limit: int = 100,
    offset: int = 0,
) -> str:
    """
    Lista lecturas de sensores de la prensa hidráulica con filtros opcionales.
    Filtros: cycle_desde, cycle_hasta (número de ciclo), timestamp_desde/hasta (YYYY-MM-DD HH:MM:SS),
    status (OK, WARNING, ALARM), limit y offset para paginación.
    Usa esta herramienta cuando el usuario pida ver logs, lecturas de sensores, o datos de la prensa.
    """
    params = []
    if cycle_desde is not None:
        params.append(f"cycle_desde={cycle_desde}")
    if cycle_hasta is not None:
        params.append(f"cycle_hasta={cycle_hasta}")
    if timestamp_desde:
        params.append(f"timestamp_desde={timestamp_desde}")
    if timestamp_hasta:
        params.append(f"timestamp_hasta={timestamp_hasta}")
    if status:
        params.append(f"status={status}")
    params.append(f"limit={limit}")
    params.append(f"offset={offset}")
    qs = "&".join(params)
    path = f"/api/logs/?{qs}"
    try:
        data = _get(path)
        import json
        return json.dumps(data, ensure_ascii=False, indent=2)
    except Exception as e:
        return f"Error al consultar logs: {e}"


@mcp.tool()
def obtener_detalle_log(log_id: int) -> str:
    """
    Obtiene el detalle de un registro individual de la prensa por su ID.
    Devuelve todos los valores de sensores: fuerza, presión hidráulica, temperaturas,
    vibración, corriente del motor, tiempo de ciclo, posición del pistón, ruido y status.
    Usa esta herramienta cuando el usuario pida el detalle de una lectura concreta.
    """
    try:
        data = _get(f"/api/logs/{log_id}/")
        import json
        return json.dumps(data, ensure_ascii=False, indent=2)
    except Exception as e:
        return f"Error al obtener detalle del log {log_id}: {e}"


@mcp.tool()
def obtener_anomalias(
    limit: int = 200,
    offset: int = 0,
) -> str:
    """
    Obtiene los registros anómalos de la prensa (status WARNING o ALARM).
    Estos indican posibles fallos: sobrecalentamiento, caída de presión, vibración excesiva, etc.
    Usa esta herramienta cuando el usuario pregunte por anomalías, fallos, alertas o diagnóstico de la prensa.
    """
    params = f"limit={limit}&offset={offset}"
    try:
        data = _get(f"/api/logs/anomalies/?{params}")
        import json
        return json.dumps(data, ensure_ascii=False, indent=2)
    except Exception as e:
        return f"Error al consultar anomalías: {e}"


@mcp.tool()
def estadisticas_sensores(
    status: Optional[str] = None,
) -> str:
    """
    Obtiene estadísticas globales (min, max, avg) de cada sensor de la prensa y conteo por status.
    Opcionalmente filtra por status (OK, WARNING, ALARM) para comparar comportamiento normal vs anómalo.
    Usa esta herramienta cuando el usuario pida resúmenes, estadísticas o comparativas de los sensores.
    """
    params = []
    if status:
        params.append(f"status={status}")
    qs = "&".join(params)
    path = "/api/logs/stats/" + ("?" + qs if qs else "")
    try:
        data = _get(path)
        import json
        return json.dumps(data, ensure_ascii=False, indent=2)
    except Exception as e:
        return f"Error al consultar estadísticas: {e}"


@mcp.tool()
def metadata_sensores() -> str:
    """
    Obtiene los rangos normales y umbrales de advertencia/alarma de cada sensor de la prensa.
    Sensores: fuerza (kN), presión hidráulica (bar), temperatura aceite (°C), temperatura troquel (°C),
    vibración (mm/s), corriente motor (A), tiempo de ciclo (s), posición pistón (mm), ruido (dB).
    Usa esta herramienta cuando el usuario pregunte por los límites operativos, rangos normales o umbrales.
    """
    try:
        data = _get("/api/metadata/")
        import json
        return json.dumps(data, ensure_ascii=False, indent=2)
    except Exception as e:
        return f"Error al consultar metadata de sensores: {e}"


def main():
    """Ejecución por stdio (por defecto)."""
    mcp.run()


if __name__ == "__main__":
    main()
