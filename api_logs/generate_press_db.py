"""
Genera una base de datos SQLite con logs simulados de sensores
de una prensa hidráulica en una línea de producción.

Estructura:
  - sensor_metadata: rangos normales y umbrales por sensor.
  - press_sensor_logs: ~1000 registros con 3 zonas:
      1) Normal inicial   (ciclos 1-400)
      2) Anomalía gradual (ciclos 401-600)
      3) Normal final     (ciclos 601-1000)
"""

import sqlite3
import random
import math
from datetime import datetime, timedelta
from pathlib import Path

DB_PATH = Path(__file__).parent / "press_logs.db"

SENSOR_META = [
    ("press_force_kn",        "kN",  800, 1000, 1050, 1100),
    ("hydraulic_pressure_bar", "bar", 180,  220,  170,  150),
    ("oil_temperature_c",      "°C",  40,   55,   65,   75),
    ("die_temperature_c",      "°C",  30,   45,   55,   65),
    ("vibration_mm_s",        "mm/s", 0.5,  2.5,  3.5,  5.0),
    ("motor_current_a",        "A",   35,   50,   55,   65),
    ("cycle_time_s",           "s",   3.5,  4.5,  5.5,  6.5),
    ("stroke_position_mm",     "mm", 149,  151,  148,  146),
    ("noise_level_db",         "dB",  75,   85,   90,   95),
]

TOTAL_CYCLES = 1000
NORMAL1_END = 400
ANOMALY_END = 600

random.seed(42)


def rand_normal(low: float, high: float) -> float:
    mu = (low + high) / 2
    sigma = (high - low) / 6
    return round(random.gauss(mu, sigma), 2)


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def create_tables(cur: sqlite3.Cursor):
    cur.execute("DROP TABLE IF EXISTS sensor_metadata")
    cur.execute("DROP TABLE IF EXISTS press_sensor_logs")

    cur.execute("""
        CREATE TABLE sensor_metadata (
            sensor_name       TEXT PRIMARY KEY,
            unit              TEXT NOT NULL,
            normal_min        REAL NOT NULL,
            normal_max        REAL NOT NULL,
            warning_threshold REAL NOT NULL,
            alarm_threshold   REAL NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE press_sensor_logs (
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
        )
    """)


def insert_metadata(cur: sqlite3.Cursor):
    cur.executemany(
        "INSERT INTO sensor_metadata VALUES (?,?,?,?,?,?)",
        SENSOR_META,
    )


def status_for(cycle: int) -> str:
    if cycle <= NORMAL1_END or cycle > ANOMALY_END:
        return "OK"
    progress = (cycle - NORMAL1_END) / (ANOMALY_END - NORMAL1_END)
    if progress < 0.35:
        return "WARNING"
    return "ALARM"


def generate_row(cycle: int, ts: datetime) -> tuple:
    if cycle <= NORMAL1_END or cycle > ANOMALY_END:
        press_force   = rand_normal(850, 980)
        hyd_pressure  = rand_normal(190, 215)
        oil_temp      = rand_normal(42, 53)
        die_temp      = rand_normal(32, 43)
        vibration     = rand_normal(0.7, 2.2)
        motor_current = rand_normal(37, 48)
        cycle_time    = rand_normal(3.6, 4.4)
        stroke_pos    = rand_normal(149.2, 150.8)
        noise         = rand_normal(76, 84)
    else:
        t = (cycle - NORMAL1_END) / (ANOMALY_END - NORMAL1_END)
        smooth = (1 - math.cos(t * math.pi)) / 2

        press_force   = round(lerp(rand_normal(850, 950), rand_normal(680, 740), smooth), 2)
        hyd_pressure  = round(lerp(rand_normal(195, 210), rand_normal(145, 160), smooth), 2)
        oil_temp      = round(lerp(rand_normal(50, 55),   rand_normal(72, 80),   smooth), 2)
        die_temp      = round(lerp(rand_normal(38, 44),   rand_normal(58, 68),   smooth), 2)
        vibration     = round(lerp(rand_normal(1.8, 2.5), rand_normal(5.0, 6.5), smooth), 2)
        motor_current = round(lerp(rand_normal(45, 50),   rand_normal(60, 70),   smooth), 2)
        cycle_time    = round(lerp(rand_normal(4.2, 4.6), rand_normal(5.8, 6.8), smooth), 2)
        stroke_pos    = round(lerp(rand_normal(149.5, 150.5), rand_normal(145, 148), smooth), 2)
        noise         = round(lerp(rand_normal(80, 85),   rand_normal(90, 98),   smooth), 2)

    return (
        ts.isoformat(sep=" ", timespec="milliseconds"),
        cycle,
        press_force,
        hyd_pressure,
        oil_temp,
        die_temp,
        vibration,
        motor_current,
        cycle_time,
        stroke_pos,
        noise,
        status_for(cycle),
    )


def main():
    conn = sqlite3.connect(str(DB_PATH))
    cur = conn.cursor()

    create_tables(cur)
    insert_metadata(cur)

    start = datetime(2026, 3, 24, 6, 0, 0)
    ts = start

    rows = []
    for cycle in range(1, TOTAL_CYCLES + 1):
        row = generate_row(cycle, ts)
        rows.append(row)
        cycle_duration = float(row[8])
        ts += timedelta(seconds=cycle_duration + random.uniform(0.3, 1.0))

    cur.executemany(
        """INSERT INTO press_sensor_logs
           (timestamp, cycle_id, press_force_kn, hydraulic_pressure_bar,
            oil_temperature_c, die_temperature_c, vibration_mm_s,
            motor_current_a, cycle_time_s, stroke_position_mm,
            noise_level_db, status)
           VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
        rows,
    )

    conn.commit()

    total = cur.execute("SELECT COUNT(*) FROM press_sensor_logs").fetchone()[0]
    warnings = cur.execute(
        "SELECT COUNT(*) FROM press_sensor_logs WHERE status='WARNING'"
    ).fetchone()[0]
    alarms = cur.execute(
        "SELECT COUNT(*) FROM press_sensor_logs WHERE status='ALARM'"
    ).fetchone()[0]

    print(f"Base de datos creada en: {DB_PATH}")
    print(f"  Total registros : {total}")
    print(f"  OK              : {total - warnings - alarms}")
    print(f"  WARNING         : {warnings}")
    print(f"  ALARM           : {alarms}")

    conn.close()


if __name__ == "__main__":
    main()
