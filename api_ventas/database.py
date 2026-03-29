"""
Módulo de base de datos SQLite para la API de ventas simuladas.
Crea tablas ventas y partidas, y permite poblar datos de ejemplo.
"""
from __future__ import annotations

import calendar
import os
import random
import sqlite3
from pathlib import Path
from typing import Optional

# Ruta por defecto: api_ventas/data/ventas.db (relativa a este archivo)
_DEFAULT_DB_DIR = Path(__file__).resolve().parent / "data"
_DEFAULT_DB_PATH = _DEFAULT_DB_DIR / "ventas.db"


def get_db_path() -> Path:
    """Ruta del archivo SQLite (variable de entorno VENTAS_DB_PATH o valor por defecto)."""
    env_path = os.environ.get("VENTAS_DB_PATH")
    if env_path:
        return Path(env_path)
    return _DEFAULT_DB_PATH


def get_connection() -> sqlite3.Connection:
    """Abre una conexión a la base de datos. Crea el directorio y las tablas si no existen."""
    path = get_db_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path))
    conn.row_factory = sqlite3.Row
    return conn


def create_tables(conn: sqlite3.Connection) -> None:
    """Crea las tablas ventas y partidas si no existen."""
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS ventas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente TEXT NOT NULL,
            fecha TEXT NOT NULL,
            ciudad TEXT NOT NULL,
            estado TEXT NOT NULL
        );
        CREATE INDEX IF NOT EXISTS idx_ventas_fecha ON ventas(fecha);
        CREATE INDEX IF NOT EXISTS idx_ventas_ciudad ON ventas(ciudad);
        CREATE INDEX IF NOT EXISTS idx_ventas_estado ON ventas(estado);

        CREATE TABLE IF NOT EXISTS partidas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            venta_id INTEGER NOT NULL,
            producto TEXT NOT NULL,
            cantidad REAL NOT NULL,
            importe REAL NOT NULL,
            FOREIGN KEY (venta_id) REFERENCES ventas(id)
        );
        CREATE INDEX IF NOT EXISTS idx_partidas_venta_id ON partidas(venta_id);
    """)
    conn.commit()


# Datos base para generar ventas de ejemplo (120+ ventas en todos los meses)
_CLIENTES = [
    "Acme Corp", "Tech Solutions SA", "Distribuidora Norte", "Comercial del Pacífico",
    "Inversiones Centro", "Grupo Industrial Sur", "Alimentos y Más", "Farmacias del Bajío",
    "Construcciones del Este", "Servicios Integrales", "Suministros García", "Importadora López",
    "Ferretería Nacional", "Electrónica del Valle", "Papelería Central", "Supermercados Unidos",
    "Restaurantes La Casona", "Hotel Plaza", "Transportes Rápidos", "Clínica Santa María",
    "Gimnasio Vital", "Auto Parts MX", "Ropa y Moda", "Muebles Don José", "Juguetes El Niño",
    "Farmacia San Pablo", "Panadería La Esquina", "Carnicería El Toro", "Verdulería Fresca",
    "Tienda de Conveniencia", "Bebidas del Norte", "Lácteos La Vaquita", "Pescadería Mar Azul",
]
_CIUDADES_ESTADOS = [
    ("Ciudad de México", "CDMX"), ("Guadalajara", "Jalisco"), ("Monterrey", "Nuevo León"),
    ("Tijuana", "Baja California"), ("León", "Guanajuato"), ("Puebla", "Puebla"),
    ("Querétaro", "Querétaro"), ("Aguascalientes", "Aguascalientes"), ("Mérida", "Yucatán"),
    ("Cancún", "Quintana Roo"), ("Toluca", "Estado de México"), ("Morelia", "Michoacán"),
    ("Hermosillo", "Sonora"), ("Chihuahua", "Chihuahua"), ("Saltillo", "Coahuila"),
]
_PARTIDAS_PLANTILLA = [
    ("Producto A", 10, 5000.00), ("Producto B", 5, 10200.50), ("Laptop Pro", 2, 28500.00),
    ("Mouse inalámbrico", 5, 1250.00), ("Refrigerador", 1, 12500.00), ("Microondas", 3, 7200.00),
    ("Monitor 27\"", 4, 16800.00), ("Teclado mecánico", 4, 4800.00), ("Silla ergonómica", 6, 14400.00),
    ("Escritorio", 2, 8200.00), ("Cemento (bulto)", 50, 12500.00), ("Varilla", 100, 8900.00),
    ("Arroz (kg)", 200, 4200.00), ("Aceite (L)", 80, 3600.00), ("Medicamento X", 30, 2100.00),
    ("Vitaminas", 20, 1800.00), ("Block", 500, 3500.00), ("Pintura (L)", 40, 9200.00),
    ("Consultoría día", 5, 15000.00), ("Soporte mensual", 1, 4500.00), ("Impresora", 1, 8900.00),
    ("Toner", 4, 3200.00), ("Café (kg)", 25, 1850.00), ("Agua embotellada", 100, 850.00),
]


def _fecha_aleatoria_en_mes(anio: int, mes: int) -> str:
    """Genera una fecha aleatoria en el mes dado (formato YYYY-MM-DD)."""
    _, ultimo = calendar.monthrange(anio, mes)
    dia = random.randint(1, ultimo)
    return f"{anio}-{mes:02d}-{dia:02d}"


def seed_data(conn: sqlite3.Connection) -> None:
    """Inserta ventas y partidas de ejemplo. No borra datos existentes."""
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM ventas")
    if cursor.fetchone()[0] > 0:
        return  # Ya hay datos

    random.seed(42)  # Reproducible
    anio = 2025
    ventas_a_generar: list[tuple[str, str, str, str]] = []

    # Generar al menos 10 ventas por mes (12 meses) = 120 ventas
    for mes in range(1, 13):
        for _ in range(10):
            cliente = random.choice(_CLIENTES)
            fecha = _fecha_aleatoria_en_mes(anio, mes)
            ciudad, estado = random.choice(_CIUDADES_ESTADOS)
            ventas_a_generar.append((cliente, fecha, ciudad, estado))

    # Insertar cada venta y sus partidas (necesitamos venta_id para partidas)
    for cliente, fecha, ciudad, estado in ventas_a_generar:
        cursor.execute(
            "INSERT INTO ventas (cliente, fecha, ciudad, estado) VALUES (?, ?, ?, ?)",
            (cliente, fecha, ciudad, estado),
        )
        venta_id = cursor.lastrowid
        # 1 a 3 partidas por venta, elegidas al azar
        num_partidas = random.randint(1, 3)
        partidas = random.sample(_PARTIDAS_PLANTILLA, min(num_partidas, len(_PARTIDAS_PLANTILLA)))
        for producto, cantidad, importe in partidas:
            # Variar ligeramente cantidad e importe para diversidad
            mult = round(random.uniform(0.8, 1.3), 2)
            cursor.execute(
                "INSERT INTO partidas (venta_id, producto, cantidad, importe) VALUES (?, ?, ?, ?)",
                (venta_id, producto, round(cantidad * mult, 2), round(importe * mult, 2)),
            )
    conn.commit()


def init_db(force_seed: bool = False) -> Path:
    """
    Crea las tablas y, si no hay registros (o force_seed=True), inserta datos de ejemplo.
    Devuelve la ruta del archivo de base de datos.
    """
    path = get_db_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = get_connection()
    try:
        create_tables(conn)
        if force_seed:
            conn.execute("DELETE FROM partidas")
            conn.execute("DELETE FROM ventas")
            conn.commit()
        seed_data(conn)
    finally:
        conn.close()
    return path
