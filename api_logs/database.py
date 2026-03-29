"""
Módulo de base de datos SQLite para la API de logs de prensa.
Reutiliza la BD generada por generate_press_db.py (press_logs.db).
"""
from __future__ import annotations

import os
import sqlite3
from pathlib import Path

_DEFAULT_DB_PATH = Path(__file__).resolve().parent / "press_logs.db"


def get_db_path() -> Path:
    env_path = os.environ.get("PRESS_LOGS_DB_PATH")
    if env_path:
        return Path(env_path)
    return _DEFAULT_DB_PATH


def get_connection() -> sqlite3.Connection:
    path = get_db_path()
    if not path.exists():
        raise FileNotFoundError(
            f"No se encontró la base de datos en {path}. "
            "Ejecuta primero generate_press_db.py para crearla."
        )
    conn = sqlite3.connect(str(path))
    conn.row_factory = sqlite3.Row
    return conn


def ensure_tables(conn: sqlite3.Connection) -> None:
    """Crea las tablas si no existen (idempotente)."""
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS sensor_metadata (
            sensor_name       TEXT PRIMARY KEY,
            unit              TEXT NOT NULL,
            normal_min        REAL NOT NULL,
            normal_max        REAL NOT NULL,
            warning_threshold REAL NOT NULL,
            alarm_threshold   REAL NOT NULL
        );

        CREATE TABLE IF NOT EXISTS press_sensor_logs (
            id                      INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp               TEXT    NOT NULL,
            cycle_id                INTEGER NOT NULL,
            press_force_kn          REAL,
            hydraulic_pressure_bar  REAL,
            oil_temperature_c       REAL,
            die_temperature_c       REAL,
            vibration_mm_s          REAL,
            motor_current_a         REAL,
            cycle_time_s            REAL,
            stroke_position_mm      REAL,
            noise_level_db          REAL,
            status                  TEXT    NOT NULL DEFAULT 'OK'
        );

        CREATE INDEX IF NOT EXISTS idx_logs_cycle   ON press_sensor_logs(cycle_id);
        CREATE INDEX IF NOT EXISTS idx_logs_status   ON press_sensor_logs(status);
        CREATE INDEX IF NOT EXISTS idx_logs_timestamp ON press_sensor_logs(timestamp);
    """)
    conn.commit()
