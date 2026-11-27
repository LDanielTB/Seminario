"""Acceso local a la base de datos de inventario."""

import sqlite3
from contextlib import closing
from datetime import date
from pathlib import Path

from tienda.ventas import registrar_venta

_SQL_CREAR_PRODUCTOS = """
CREATE TABLE IF NOT EXISTS productos (
    nombre TEXT NOT NULL UNIQUE,
    stock INTEGER NOT NULL CHECK (stock >= 0)
)
"""
_SQL_CREAR_QUEJAS = """
CREATE TABLE IF NOT EXISTS quejas (
    id INTEGER PRIMARY KEY,
    fecha TEXT NOT NULL,
    descripcion TEXT NOT NULL CHECK (length(trim(descripcion)) > 0)
)
"""
_SQL_LISTAR_PRODUCTOS = """
SELECT nombre, stock
FROM productos
ORDER BY nombre COLLATE NOCASE
"""
_SQL_OBTENER_STOCK = "SELECT stock FROM productos WHERE nombre = ?"
_SQL_ACTUALIZAR_STOCK = "UPDATE productos SET stock = ? WHERE nombre = ?"
_SQL_INSERTAR_PRODUCTO = "INSERT INTO productos (nombre, stock) VALUES (?, ?)"
_SQL_ELIMINAR_PRODUCTO = "DELETE FROM productos WHERE nombre = ?"
_SQL_INSERTAR_QUEJA = """
INSERT INTO quejas (fecha, descripcion)
VALUES (?, ?)
"""
_SQL_CONTAR_QUEJAS_PERIODO = """
SELECT COUNT(*)
FROM quejas
WHERE fecha >= ? AND fecha < ?
"""
_STOCK_INICIAL_MINIMO = 0
_ERROR_NOMBRE_INVALIDO = "nombre inválido"
_ERROR_STOCK_INVALIDO = "stock inválido"
_ERROR_PRODUCTO_EXISTENTE = "producto ya existe"
_ERROR_CANTIDAD_INVALIDA = "cantidad inválida"
_ERROR_STOCK_INSUFICIENTE = "stock insuficiente"


def _conectar(ruta_db: str | Path) -> sqlite3.Connection:
    """Abre la base local y crea el directorio que la contiene.

    Args:
        ruta_db (str | Path): Ruta del archivo SQLite.

    Returns:
        sqlite3.Connection: Conexión abierta a la base de datos.

    Raises:
        OSError: Si no se puede crear el directorio de la base.
        sqlite3.Error: Si SQLite no puede abrir el archivo.
    """
    ruta = Path(ruta_db).expanduser()
    ruta.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(ruta)


def inicializar_db(ruta_db: str | Path) -> None:
    """Crea las tablas de productos y quejas si todavía no existen.

    Args:
        ruta_db (str | Path): Ruta del archivo SQLite.

    Returns:
        None.

    Raises:
        OSError: Si no se puede crear la ruta de la base.
        sqlite3.Error: Si no se pueden crear las tablas.
    """
    with closing(_conectar(ruta_db)) as conexion, conexion:
        conexion.execute(_SQL_CREAR_PRODUCTOS)
        conexion.execute(_SQL_CREAR_QUEJAS)


def listar_productos(ruta_db: str | Path) -> list[tuple[str, int]]:
    """Devuelve los productos ordenados por nombre.

    Args:
        ruta_db (str | Path): Ruta del archivo SQLite.

    Returns:
        list[tuple[str, int]]: Pares de nombre y unidades disponibles.

    Raises:
        sqlite3.Error: Si falla la consulta de productos.
    """
    with closing(_conectar(ruta_db)) as conexion:
        filas = conexion.execute(_SQL_LISTAR_PRODUCTOS).fetchall()
    return [(str(nombre), int(stock)) for nombre, stock in filas]


def registrar_venta_db(
    ruta_db: str | Path,
    producto: str,
    cantidad: int,
) -> int:
    """Registra una venta y guarda el stock restante en una transacción.

    Args:
        ruta_db (str | Path): Ruta del archivo SQLite.
        producto (str): Nombre exacto del producto vendido.
        cantidad (int): Unidades que se desean vender.

    Returns:
        int: Stock restante después de la venta.

    Raises:
        KeyError: Si el producto no existe.
        ValueError: Si la cantidad es inválida o supera el stock.
        sqlite3.Error: Si ocurre un error de base de datos.
    """
    with closing(_conectar(ruta_db)) as conexion, conexion:
        conexion.execute("BEGIN IMMEDIATE")
        fila = conexion.execute(_SQL_OBTENER_STOCK, (producto,)).fetchone()
        inventario = (
            {} if fila is None else {producto: int(fila[0])}
        )
        stock_restante = registrar_venta(inventario, producto, cantidad)
        conexion.execute(
            _SQL_ACTUALIZAR_STOCK,
            (stock_restante, producto),
        )
    return stock_restante


def agregar_producto_db(
    ruta_db: str | Path,
    nombre: str,
    stock: int,
) -> None:
    """Agrega un producto nuevo con su stock inicial al inventario.

    Args:
        ruta_db (str | Path): Ruta del archivo SQLite.
        nombre (str): Nombre del producto; no puede estar vacío.
        stock (int): Stock inicial; debe ser un entero mayor o igual a 0.

    Returns:
        None.

    Raises:
        ValueError: Si el nombre está vacío, el stock es inválido o el
            producto ya existe.
        sqlite3.Error: Si ocurre un error de base de datos distinto a duplicado.
    """
    nombre_limpio = nombre.strip() if isinstance(nombre, str) else ""
    if not nombre_limpio:
        raise ValueError(_ERROR_NOMBRE_INVALIDO)
    if type(stock) is not int or stock < _STOCK_INICIAL_MINIMO:
        raise ValueError(_ERROR_STOCK_INVALIDO)

    try:
        with closing(_conectar(ruta_db)) as conexion, conexion:
            conexion.execute(_SQL_INSERTAR_PRODUCTO, (nombre_limpio, stock))
    except sqlite3.IntegrityError as error:
        raise ValueError(_ERROR_PRODUCTO_EXISTENTE) from error


def ajustar_stock_db(
    ruta_db: str | Path,
    producto: str,
    delta: int,
) -> int:
    """Aumenta o disminuye el stock de un producto en una transacción.

    Args:
        ruta_db (str | Path): Ruta del archivo SQLite.
        producto (str): Nombre exacto del producto.
        delta (int): Cambio entero distinto de cero (positivo aumenta,
            negativo disminuye).

    Returns:
        int: Nuevo stock guardado en la base de datos.

    Raises:
        KeyError: Si el producto no existe.
        ValueError: Si ``delta`` es inválido o el stock resultante sería negativo.
        sqlite3.Error: Si ocurre un error de base de datos.
    """
    if type(delta) is not int or delta == 0:
        raise ValueError(_ERROR_CANTIDAD_INVALIDA)

    with closing(_conectar(ruta_db)) as conexion, conexion:
        conexion.execute("BEGIN IMMEDIATE")
        fila = conexion.execute(_SQL_OBTENER_STOCK, (producto,)).fetchone()
        if fila is None:
            raise KeyError(producto)
        nuevo_stock = int(fila[0]) + delta
        if nuevo_stock < 0:
            raise ValueError(_ERROR_STOCK_INSUFICIENTE)
        conexion.execute(_SQL_ACTUALIZAR_STOCK, (nuevo_stock, producto))
    return nuevo_stock


def eliminar_producto_db(ruta_db: str | Path, producto: str) -> None:
    """Elimina un producto del inventario por su nombre exacto.

    Args:
        ruta_db (str | Path): Ruta del archivo SQLite.
        producto (str): Nombre exacto del producto a eliminar.

    Returns:
        None.

    Raises:
        KeyError: Si el producto no existe en la base de datos.
        sqlite3.Error: Si ocurre un error de base de datos.
    """
    with closing(_conectar(ruta_db)) as conexion, conexion:
        conexion.execute("BEGIN IMMEDIATE")
        cursor = conexion.execute(_SQL_ELIMINAR_PRODUCTO, (producto,))
        if cursor.rowcount == 0:
            raise KeyError(producto)


def registrar_queja_db(
    ruta_db: str | Path,
    fecha: str,
    descripcion: str,
) -> int:
    """Guarda una queja con fecha y descripción.

    Args:
        ruta_db (str | Path): Ruta del archivo SQLite.
        fecha (str): Fecha de calendario en formato ISO ``AAAA-MM-DD``.
        descripcion (str): Descripción no vacía, validada por la presentación.

    Returns:
        int: Identificador de la queja insertada.

    Raises:
        sqlite3.Error: Si ocurre un error al guardar la queja.
    """
    with closing(_conectar(ruta_db)) as conexion, conexion:
        cursor = conexion.execute(
            _SQL_INSERTAR_QUEJA,
            (fecha, descripcion),
        )
        return int(cursor.lastrowid)


def contar_quejas_periodo(
    ruta_db: str | Path,
    fecha_inicio: date,
    fecha_fin_exclusiva: date,
) -> int:
    """Cuenta quejas en un intervalo de fechas semiabierto.

    Args:
        ruta_db (str | Path): Ruta del archivo SQLite.
        fecha_inicio (date): Primer día incluido en el periodo.
        fecha_fin_exclusiva (date): Primer día no incluido en el periodo.

    Returns:
        int: Número de quejas registradas dentro del intervalo.

    Raises:
        sqlite3.Error: Si ocurre un error al consultar la base.
    """
    with closing(_conectar(ruta_db)) as conexion:
        fila = conexion.execute(
            _SQL_CONTAR_QUEJAS_PERIODO,
            (fecha_inicio.isoformat(), fecha_fin_exclusiva.isoformat()),
        ).fetchone()
    return int(fila[0])
