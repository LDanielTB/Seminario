"""Pruebas de la capa SQLite."""

import re
import sqlite3

import pytest

from tienda.db import inicializar_db, listar_productos, registrar_venta_db


def test_inicializar_db_crea_tabla_productos(ruta_db) -> None:
    """La inicialización crea la tabla sin añadir productos implícitos."""
    inicializar_db(ruta_db)

    with sqlite3.connect(ruta_db) as conexion:
        tabla = conexion.execute(
            "SELECT name FROM sqlite_master WHERE type = ? AND name = ?",
            ("table", "productos"),
        ).fetchone()

    assert tabla == ("productos",)
    assert listar_productos(ruta_db) == []


def test_esquema_rechaza_stock_negativo_y_nombre_duplicado(ruta_db) -> None:
    """Las restricciones de SQLite protegen el inventario."""
    with sqlite3.connect(ruta_db) as conexion:
        conexion.execute(
            "INSERT INTO productos (nombre, stock) VALUES (?, ?)",
            ("Arroz", 4),
        )
        with pytest.raises(sqlite3.IntegrityError):
            conexion.execute(
                "INSERT INTO productos (nombre, stock) VALUES (?, ?)",
                ("Arroz", 8),
            )
        with pytest.raises(sqlite3.IntegrityError):
            conexion.execute(
                "INSERT INTO productos (nombre, stock) VALUES (?, ?)",
                ("Pan", -1),
            )


def test_listar_productos_devuelve_nombre_y_stock_ordenados(
    ruta_db,
    agregar_producto,
) -> None:
    """El listado incluye el stock cero y ordena por nombre."""
    agregar_producto("Pan", 0)
    agregar_producto("Arroz", 5)

    assert listar_productos(ruta_db) == [("Arroz", 5), ("Pan", 0)]


@pytest.mark.parametrize(
    ("nombre", "stock_inicial", "cantidad", "stock_restante"),
    [
        # Caso normal: vender una parte del inventario.
        ("Arroz", 8, 3, 5),
        # Caso normal: conservar unidades después de otra venta.
        ("Avena", 12, 4, 8),
        # Límite: la cantidad vendida es exactamente todo el stock.
        ("Pan", 5, 5, 0),
        # Límite: vender la única unidad disponible.
        ("Leche", 1, 1, 0),
    ],
)
def test_registrar_venta_db_persiste_el_stock_restante(
    ruta_db,
    agregar_producto,
    nombre: str,
    stock_inicial: int,
    cantidad: int,
    stock_restante: int,
) -> None:
    """Cada venta válida devuelve y persiste el nuevo stock."""
    agregar_producto(nombre, stock_inicial)

    resultado = registrar_venta_db(ruta_db, nombre, cantidad)

    assert resultado == stock_restante
    assert listar_productos(ruta_db) == [(nombre, stock_restante)]


@pytest.mark.parametrize(
    ("nombre", "stock_inicial", "cantidad", "mensaje"),
    [
        # Error: la venta supera el stock disponible.
        ("Arroz", 4, 5, "stock insuficiente"),
        # Error: la cantidad cero no es válida.
        ("Arroz", 4, 0, "cantidad inválida"),
        # Error: una cantidad negativa no es válida.
        ("Arroz", 4, -3, "cantidad inválida"),
        # Error: el producto no existe en la tabla.
        ("Desconocido", None, 1, None),
    ],
)
def test_registrar_venta_db_rechaza_y_conserva_inventario(
    ruta_db,
    agregar_producto,
    nombre: str,
    stock_inicial: int | None,
    cantidad: int,
    mensaje: str | None,
) -> None:
    """Un rechazo de negocio no cambia ninguna fila del inventario."""
    agregar_producto("Arroz", 4)
    if stock_inicial is not None and nombre != "Arroz":
        agregar_producto(nombre, stock_inicial)

    if mensaje is None:
        with pytest.raises(KeyError) as error:
            registrar_venta_db(ruta_db, nombre, cantidad)
        assert type(error.value) is KeyError
    else:
        with pytest.raises(ValueError, match=re.escape(mensaje)) as error:
            registrar_venta_db(ruta_db, nombre, cantidad)
        assert type(error.value) is ValueError

    assert listar_productos(ruta_db) == [("Arroz", 4)]


def test_error_durante_la_escritura_revierte_toda_la_venta(
    ruta_db,
    agregar_producto,
) -> None:
    """Un error intermedio al actualizar stock no confirma la transacción."""
    agregar_producto("Arroz", 8)
    with sqlite3.connect(ruta_db) as conexion:
        conexion.execute(
            """
            CREATE TRIGGER rechazar_actualizacion_stock
            BEFORE UPDATE OF stock ON productos
            BEGIN
                SELECT RAISE(ABORT, 'fallo de escritura de prueba');
            END
            """
        )

    with pytest.raises(sqlite3.IntegrityError) as error:
        registrar_venta_db(ruta_db, "Arroz", 3)
    assert type(error.value) is sqlite3.IntegrityError
    assert listar_productos(ruta_db) == [("Arroz", 8)]
