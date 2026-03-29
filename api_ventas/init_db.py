"""
Script para crear la base de datos SQLite y cargar datos de ejemplo.
Ejecutar desde la raíz del proyecto: python -m api_ventas.init_db
"""
from __future__ import annotations

import sys


def main() -> None:
    from .database import init_db
    path = init_db(force_seed="--force" in sys.argv)
    print(f"Base de datos inicializada: {path}")
    if "--force" in sys.argv:
        print("Datos de ejemplo reinsertados (force_seed=True).")


if __name__ == "__main__":
    main()
