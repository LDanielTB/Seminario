"""Fixtures aisladas para las pruebas de la aplicación web."""

import sqlite3
from collections.abc import Callable
from pathlib import Path

import pytest
from flask import Flask
from flask.testing import FlaskClient

from tienda.app import create_app
from tienda.db import inicializar_db


@pytest.fixture
def ruta_db(tmp_path: Path) -> Path:
    """Crea una base temporal con el esquema de inventario."""
    ruta = tmp_path / "tienda-web.db"
    inicializar_db(ruta)
    return ruta


@pytest.fixture
def aplicacion(ruta_db: Path) -> Flask:
    """Crea una aplicación Flask de prueba ligada a la base temporal."""
    app = create_app(ruta_db)
    app.config["TESTING"] = True
    return app


@pytest.fixture
def cliente_web(aplicacion: Flask) -> FlaskClient:
    """Devuelve el cliente de prueba de Flask."""
    return aplicacion.test_client()


@pytest.fixture
def token_csrf(cliente_web: FlaskClient) -> str:
    """Obtiene el token que el formulario guarda en la sesión."""
    cliente_web.get("/venta")
    with cliente_web.session_transaction() as sesion:
        return str(sesion["csrf_token"])


@pytest.fixture
def agregar_producto(ruta_db: Path) -> Callable[[str, int], None]:
    """Inserta productos en la base temporal usando parámetros SQL."""

    def agregar(nombre: str, stock: int) -> None:
        with sqlite3.connect(ruta_db) as conexion:
            conexion.execute(
                "INSERT INTO productos (nombre, stock) VALUES (?, ?)",
                (nombre, stock),
            )

    return agregar
