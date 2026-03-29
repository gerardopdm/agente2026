"""
API de logs de sensores de prensa hidráulica — FastAPI.

Endpoints:
  GET /health/
  GET /api/logs/               — listado con filtros
  GET /api/logs/{log_id}/      — registro individual
  GET /api/logs/stats/         — estadísticas globales por sensor
  GET /api/logs/anomalies/     — solo registros WARNING / ALARM
  GET /api/metadata/           — rangos y umbrales de cada sensor
"""
from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from typing import Any, Generator, Optional

from fastapi import FastAPI, HTTPException, Query

from .database import ensure_tables, get_connection

app = FastAPI(
    title="API Logs Prensa Hidráulica",
    description="Logs de sensores de una prensa de línea de producción (SQLite).",
    version="1.0.0",
)

SENSOR_COLUMNS = [
    "press_force_kn",
    "hydraulic_pressure_bar",
    "oil_temperature_c",
    "die_temperature_c",
    "vibration_mm_s",
    "motor_current_a",
    "cycle_time_s",
    "stroke_position_mm",
    "noise_level_db",
]


@contextmanager
def db() -> Generator[sqlite3.Connection, None, None]:
    conn = get_connection()
    try:
        ensure_tables(conn)
        yield conn
    finally:
        conn.close()


def _row_to_dict(row: sqlite3.Row) -> dict[str, Any]:
    return {k: row[k] for k in row.keys()}


# ── Health ──────────────────────────────────────────────────────────────────

@app.get("/health/")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "api-logs-prensa"}


# ── Metadata ────────────────────────────────────────────────────────────────

@app.get("/api/metadata/")
def sensor_metadata() -> dict[str, Any]:
    """Devuelve los rangos normales y umbrales de cada sensor."""
    with db() as conn:
        rows = conn.execute("SELECT * FROM sensor_metadata ORDER BY sensor_name").fetchall()
        sensors = [_row_to_dict(r) for r in rows]
        return {"sensors": sensors, "total": len(sensors)}


# ── Listado de logs ────────────────────────────────────────────────────────

@app.get("/api/logs/")
def listar_logs(
    timestamp_desde: Optional[str] = Query(None, description="Timestamp mínimo (YYYY-MM-DD HH:MM:SS)"),
    timestamp_hasta: Optional[str] = Query(None, description="Timestamp máximo"),
    cycle_desde: Optional[int] = Query(None, description="Ciclo mínimo"),
    cycle_hasta: Optional[int] = Query(None, description="Ciclo máximo"),
    status: Optional[str] = Query(None, description="Filtrar por status: OK, WARNING, ALARM"),
    limit: int = Query(100, ge=1, le=1000, description="Máximo de registros"),
    offset: int = Query(0, ge=0, description="Desplazamiento para paginación"),
) -> dict[str, Any]:
    """
    Listado de lecturas de sensores con filtros opcionales y paginación.
    """
    with db() as conn:
        where_clauses: list[str] = []
        params: list[Any] = []

        if timestamp_desde:
            where_clauses.append("timestamp >= ?")
            params.append(timestamp_desde)
        if timestamp_hasta:
            where_clauses.append("timestamp <= ?")
            params.append(timestamp_hasta)
        if cycle_desde is not None:
            where_clauses.append("cycle_id >= ?")
            params.append(cycle_desde)
        if cycle_hasta is not None:
            where_clauses.append("cycle_id <= ?")
            params.append(cycle_hasta)
        if status:
            where_clauses.append("status = ?")
            params.append(status.upper())

        where_sql = " AND ".join(where_clauses)
        if where_sql:
            where_sql = "WHERE " + where_sql

        count = conn.execute(
            f"SELECT COUNT(*) FROM press_sensor_logs {where_sql}", params
        ).fetchone()[0]

        rows = conn.execute(
            f"SELECT * FROM press_sensor_logs {where_sql} ORDER BY cycle_id LIMIT ? OFFSET ?",
            params + [limit, offset],
        ).fetchall()

        logs = [_row_to_dict(r) for r in rows]
        return {"logs": logs, "total_registros": count, "limit": limit, "offset": offset}


# ── Anomalías (ANTES de la ruta con {log_id} para evitar conflicto) ─────

@app.get("/api/logs/anomalies/")
def anomalies(
    limit: int = Query(200, ge=1, le=1000),
    offset: int = Query(0, ge=0),
) -> dict[str, Any]:
    """Devuelve solo los registros con status WARNING o ALARM."""
    with db() as conn:
        count = conn.execute(
            "SELECT COUNT(*) FROM press_sensor_logs WHERE status IN ('WARNING','ALARM')"
        ).fetchone()[0]

        rows = conn.execute(
            "SELECT * FROM press_sensor_logs WHERE status IN ('WARNING','ALARM') "
            "ORDER BY cycle_id LIMIT ? OFFSET ?",
            (limit, offset),
        ).fetchall()

        logs = [_row_to_dict(r) for r in rows]
        return {"anomalies": logs, "total_anomalies": count, "limit": limit, "offset": offset}


# ── Estadísticas (ANTES de la ruta con {log_id}) ───────────────────────────

@app.get("/api/logs/stats/")
def stats(
    status: Optional[str] = Query(None, description="Filtrar estadísticas por status"),
) -> dict[str, Any]:
    """
    Estadísticas (min, max, avg) de cada sensor.
    Opcionalmente filtradas por status.
    """
    with db() as conn:
        where_sql = ""
        params: list[Any] = []
        if status:
            where_sql = "WHERE status = ?"
            params.append(status.upper())

        total = conn.execute(
            f"SELECT COUNT(*) FROM press_sensor_logs {where_sql}", params
        ).fetchone()[0]

        agg_parts = []
        for col in SENSOR_COLUMNS:
            agg_parts.append(
                f"MIN({col}) AS {col}_min, MAX({col}) AS {col}_max, "
                f"ROUND(AVG({col}),2) AS {col}_avg"
            )

        agg_sql = ", ".join(agg_parts)
        row = conn.execute(
            f"SELECT {agg_sql} FROM press_sensor_logs {where_sql}", params
        ).fetchone()

        sensor_stats = {}
        for col in SENSOR_COLUMNS:
            sensor_stats[col] = {
                "min": row[f"{col}_min"],
                "max": row[f"{col}_max"],
                "avg": row[f"{col}_avg"],
            }

        status_counts = {}
        for r in conn.execute(
            "SELECT status, COUNT(*) AS cnt FROM press_sensor_logs GROUP BY status ORDER BY status"
        ):
            status_counts[r["status"]] = r["cnt"]

        return {
            "total_registros": total,
            "status_counts": status_counts,
            "sensor_stats": sensor_stats,
        }


# ── Detalle de un registro (al final, para no capturar stats/anomalies) ──

@app.get("/api/logs/{log_id}/")
def detalle_log(log_id: int) -> dict[str, Any]:
    """Devuelve un registro individual con todos los valores de sensores."""
    with db() as conn:
        row = conn.execute(
            "SELECT * FROM press_sensor_logs WHERE id = ?", (log_id,)
        ).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Registro no encontrado")
        return _row_to_dict(row)


# ── Startup ─────────────────────────────────────────────────────────────────

@app.on_event("startup")
def startup() -> None:
    conn = get_connection()
    try:
        ensure_tables(conn)
    finally:
        conn.close()
