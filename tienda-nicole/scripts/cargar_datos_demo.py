"""Carga productos sintéticos para probar la aplicación de la tienda."""

import os
import sqlite3
import sys
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parents[1]
_DB_DEFAULT_RELATIVE_PATH = Path("data") / "tienda.db"
_SQL_UPSERT_PRODUCTO = """
INSERT INTO productos (nombre, stock)
VALUES (?, ?)
ON CONFLICT(nombre) DO UPDATE SET stock = excluded.stock
"""
_PRODUCTOS_DEMO = (
    ("Cuaderno de líneas", 12),
    ("Hojas de colores", 7),
    ("Lapicero azul", 20),
    ("Marcador para pizarra", 6),
    ("Álbum de recuerdos", 4),
    ("Tarjeta de cumpleaños", 10),
    ("Papel de regalo con ñandú", 8),
    ("Bolsa decorativa O'Río", 3),
    ("Papel de seda", 0),
    ("Taza con diseño de guayacán", 1),
    ("Sobre de colores", 9),
    ("Regla de madera", 5),
)


def _resolver_ruta_db() -> Path:
    """Obtiene la ruta de base configurada o el valor local predeterminado.

    Args:
        None.

    Returns:
        Path: Ruta absoluta al archivo SQLite del proyecto.

    Raises:
        RuntimeError: Si no se puede expandir la ruta de usuario configurada.
    """
    valor_ruta = os.environ.get("TIENDA_DB")
    ruta = Path(valor_ruta) if valor_ruta else _DB_DEFAULT_RELATIVE_PATH
    ruta = ruta.expanduser()
    return ruta if ruta.is_absolute() else _PROJECT_ROOT / ruta


def main() -> None:
    """Inicializa la base y carga los productos ficticios de demostración.

    Args:
        None.

    Returns:
        None.

    Raises:
        OSError: Si no se puede crear el directorio de datos.
        sqlite3.Error: Si falla la inicialización o carga de los productos.
    """
    sys.path.insert(0, str(_PROJECT_ROOT / "src"))
    from tienda.db import inicializar_db

    ruta_db = _resolver_ruta_db()
    inicializar_db(ruta_db)
    with sqlite3.connect(ruta_db) as conexion:
        conexion.executemany(_SQL_UPSERT_PRODUCTO, _PRODUCTOS_DEMO)
    print(f"Se cargaron {len(_PRODUCTOS_DEMO)} productos ficticios en {ruta_db}")


if __name__ == "__main__":
    main()
