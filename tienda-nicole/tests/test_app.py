"""Pruebas de las rutas web y la persistencia SQLite."""

import sqlite3

import pytest
from flask.testing import FlaskClient

from tienda.app import create_app


def _token_csrf(cliente) -> str:
    """Obtiene un token CSRF válido para los POST legítimos de prueba."""
    cliente.get("/venta")
    with cliente.session_transaction() as sesion:
        return str(sesion["csrf_token"])


@pytest.fixture
def cliente_web(tmp_path) -> FlaskClient:
    """Crea un cliente web con una base de datos temporal."""
    app = create_app(tmp_path / "tienda.db")
    app.config["TESTING"] = True
    return app.test_client()


def _agregar_producto(ruta_db, nombre: str, stock: int) -> None:
    with sqlite3.connect(ruta_db) as conexion:
        conexion.execute(
            "INSERT INTO productos (nombre, stock) VALUES (?, ?)",
            (nombre, stock),
        )


def test_inventario_muestra_el_estado_de_stock(cliente_web, tmp_path) -> None:
    """Clasifica existencias usando el mínimo configurado."""
    _agregar_producto(tmp_path / "tienda.db", "Arroz", 5)

    respuesta = cliente_web.get("/")

    assert respuesta.status_code == 200
    assert b"Arroz" in respuesta.data
    assert b"por pedir" in respuesta.data


def test_venta_actualiza_el_stock_persistido(cliente_web, tmp_path) -> None:
    """Una venta válida descuenta el stock en SQLite."""
    ruta_db = tmp_path / "tienda.db"
    _agregar_producto(ruta_db, "Arroz", 8)

    respuesta = cliente_web.post(
        "/venta",
        data={
            "producto": "Arroz",
            "cantidad": "3",
            "csrf_token": _token_csrf(cliente_web),
        },
    )

    assert respuesta.status_code == 200
    assert b"Venta registrada. Stock restante: 5." in respuesta.data
    with sqlite3.connect(ruta_db) as conexion:
        stock = conexion.execute(
            "SELECT stock FROM productos WHERE nombre = ?",
            ("Arroz",),
        ).fetchone()[0]
    assert stock == 5


@pytest.mark.parametrize(
    ("producto", "cantidad", "mensaje", "status_code"),
    [
        ("Arroz", "no-numérico", "cantidad inválida", 400),
        ("Arroz", "0", "cantidad inválida", 400),
        ("Arroz", "9", "stock insuficiente", 400),
        ("Desconocido", "1", "producto no encontrado", 404),
    ],
)
def test_venta_rechaza_entradas_invalidas(
    cliente_web: FlaskClient,
    tmp_path,
    producto: str,
    cantidad: str,
    mensaje: str,
    status_code: int,
) -> None:
    """Muestra el error de negocio y no registra una venta inválida."""
    ruta_db = tmp_path / "tienda.db"
    _agregar_producto(ruta_db, "Arroz", 8)

    respuesta = cliente_web.post(
        "/venta",
        data={
            "producto": producto,
            "cantidad": cantidad,
            "csrf_token": _token_csrf(cliente_web),
        },
    )

    assert respuesta.status_code == status_code
    assert mensaje.encode() in respuesta.data
    with sqlite3.connect(ruta_db) as conexion:
        stock = conexion.execute(
            "SELECT stock FROM productos WHERE nombre = ?",
            ("Arroz",),
        ).fetchone()[0]
    assert stock == 8


def test_base_de_datos_rechaza_stock_negativo(tmp_path) -> None:
    """La restricción CHECK impide guardar stock negativo."""
    ruta_db = tmp_path / "tienda.db"
    create_app(ruta_db)

    with sqlite3.connect(ruta_db) as conexion, pytest.raises(sqlite3.IntegrityError):
        conexion.execute(
            "INSERT INTO productos (nombre, stock) VALUES (?, ?)",
            ("Arroz", -1),
        )


def test_base_de_datos_rechaza_nombres_duplicados(tmp_path) -> None:
    """La restricción UNIQUE impide registrar dos productos con el mismo nombre."""
    ruta_db = tmp_path / "tienda.db"
    create_app(ruta_db)
    _agregar_producto(ruta_db, "Arroz", 8)

    with sqlite3.connect(ruta_db) as conexion, pytest.raises(sqlite3.IntegrityError):
        conexion.execute(
            "INSERT INTO productos (nombre, stock) VALUES (?, ?)",
            ("Arroz", 4),
        )
