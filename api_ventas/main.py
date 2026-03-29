"""
API de ventas simuladas — FastAPI.
Endpoints: GET /api/ventas/ (resumen global), GET /api/ventas/{id}/ (detalle por venta).
"""
from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from typing import Any, Generator, Optional

from fastapi import FastAPI, HTTPException, Query
from .database import create_tables, get_connection, get_db_path

app = FastAPI(
    title="API Ventas Simuladas",
    description="API de simulación de ventas con SQLite. Resumen global y detalle por venta.",
    version="1.0.0",
)


@contextmanager
def db_connection() -> Generator[sqlite3.Connection, None, None]:
    """Context manager para conexión a la base de datos."""
    conn = get_connection()
    try:
        create_tables(conn)
        yield conn
    finally:
        conn.close()


@app.get("/health/")
def health() -> dict[str, str]:
    """Estado del servicio."""
    return {"status": "ok", "service": "api-ventas-simuladas"}


@app.get("/api/ventas/")
def listar_ventas(
    fecha_desde: Optional[str] = Query(None, description="Fecha mínima (YYYY-MM-DD)"),
    fecha_hasta: Optional[str] = Query(None, description="Fecha máxima (YYYY-MM-DD)"),
    ciudad: Optional[str] = Query(None, description="Filtrar por ciudad"),
    estado: Optional[str] = Query(None, description="Filtrar por estado"),
) -> dict[str, Any]:
    """
    Resumen global de ventas.
    Devuelve listado de ventas con total por venta y total_registros.
    Filtros opcionales: fecha_desde, fecha_hasta, ciudad, estado.
    """
    with db_connection() as conn:
        cursor = conn.cursor()
        sql = """
            SELECT v.id, v.cliente, v.fecha, v.ciudad, v.estado,
                   COALESCE(SUM(p.importe), 0) AS total
            FROM ventas v
            LEFT JOIN partidas p ON p.venta_id = v.id
            WHERE 1=1
        """
        params: list[Any] = []
        if fecha_desde:
            sql += " AND v.fecha >= ?"
            params.append(fecha_desde)
        if fecha_hasta:
            sql += " AND v.fecha <= ?"
            params.append(fecha_hasta)
        if ciudad:
            sql += " AND v.ciudad = ?"
            params.append(ciudad)
        if estado:
            sql += " AND v.estado = ?"
            params.append(estado)
        sql += " GROUP BY v.id ORDER BY v.fecha DESC, v.id"
        cursor.execute(sql, params)
        rows = cursor.fetchall()
        ventas = [
            {
                "id": r["id"],
                "cliente": r["cliente"],
                "fecha": r["fecha"],
                "ciudad": r["ciudad"],
                "estado": r["estado"],
                "total": round(float(r["total"]), 2),
            }
            for r in rows
        ]
        return {"ventas": ventas, "total_registros": len(ventas)}


@app.get("/api/ventas/{venta_id}/")
def detalle_venta(venta_id: int) -> dict[str, Any]:
    """
    Detalle de una venta: cabecera más partidas (producto, cantidad, importe) y total_venta.
    """
    with db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, cliente, fecha, ciudad, estado FROM ventas WHERE id = ?",
            (venta_id,),
        )
        row = cursor.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Venta no encontrada")
        venta = {
            "id": row["id"],
            "cliente": row["cliente"],
            "fecha": row["fecha"],
            "ciudad": row["ciudad"],
            "estado": row["estado"],
        }
        cursor.execute(
            "SELECT id, producto, cantidad, importe FROM partidas WHERE venta_id = ? ORDER BY id",
            (venta_id,),
        )
        partidas = [
            {
                "id": r["id"],
                "producto": r["producto"],
                "cantidad": float(r["cantidad"]),
                "importe": round(float(r["importe"]), 2),
            }
            for r in cursor.fetchall()
        ]
        total_venta = round(sum(p["importe"] for p in partidas), 2)
        venta["partidas"] = partidas
        venta["total_venta"] = total_venta
        return venta


@app.on_event("startup")
def startup() -> None:
    """Asegura que la base de datos y las tablas existan al arrancar."""
    conn = get_connection()
    try:
        create_tables(conn)
    finally:
        conn.close()
