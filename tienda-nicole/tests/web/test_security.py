"""Pruebas de abuso para entradas y configuración local."""

import importlib.util
from pathlib import Path

import pytest
from flask import Flask


@pytest.mark.parametrize(
    ("nombre", "stock_inicial", "cantidad", "stock_restante"),
    [
        # Caso normal: nombre común se maneja como valor parametrizado.
        ("Arroz", 8, "3", 5),
        # Caso normal: el apóstrofo y la ñ forman parte del nombre.
        ("O'Río", 9, "4", 5),
        # Límite: cantidad uno consume el stock de una unidad.
        ("Ñame", 1, "1", 0),
        # Límite: venta igual al stock deja cero unidades.
        ("Pan", 5, "5", 0),
    ],
)
def test_nombres_legitimos_se_tratan_como_datos(
    cliente_web,
    token_csrf,
    agregar_producto,
    ruta_db,
    nombre: str,
    stock_inicial: int,
    cantidad: str,
    stock_restante: int,
) -> None:
    """Nombres normales y Unicode no alteran las consultas SQL."""
    from tienda.db import listar_productos

    agregar_producto(nombre, stock_inicial)

    respuesta = cliente_web.post(
        "/venta",
        data={
            "producto": nombre,
            "cantidad": cantidad,
            "csrf_token": token_csrf,
        },
    )

    assert respuesta.status_code == 200
    assert f"Stock restante: {stock_restante}." in respuesta.get_data(
        as_text=True
    )
    assert listar_productos(ruta_db) == [(nombre, stock_restante)]


@pytest.mark.parametrize(
    "nombre",
    [
        # Entrada hostil: apóstrofo y texto con intento de borrar la tabla.
        "Arroz'; DROP TABLE productos;--",
        # Entrada hostil: comilla y comentario SQL.
        "O'Río' OR 1=1 --",
    ],
)
def test_nombre_con_inyeccion_sql_no_rompe_la_tabla(
    cliente_web,
    token_csrf,
    agregar_producto,
    ruta_db,
    nombre: str,
) -> None:
    """El nombre hostil se trata como dato y produce producto no encontrado."""
    from tienda.db import listar_productos

    agregar_producto("Arroz", 8)

    respuesta = cliente_web.post(
        "/venta",
        data={
            "producto": nombre,
            "cantidad": "1",
            "csrf_token": token_csrf,
        },
    )

    assert respuesta.status_code == 404
    assert "producto no encontrado" in respuesta.get_data(as_text=True)
    assert listar_productos(ruta_db) == [("Arroz", 8)]


@pytest.mark.parametrize(
    "nombre",
    [
        # HTML hostil: etiqueta script debe aparecer como texto escapado.
        "<script>alert(1)</script>",
        # HTML hostil: etiqueta de imagen con atributo de evento.
        '<img src=x onerror="alert(1)">',
    ],
)
def test_nombre_html_se_muestra_escapado(
    cliente_web,
    agregar_producto,
    nombre: str,
) -> None:
    """Jinja2 no interpreta nombres de producto como etiquetas ejecutables."""
    agregar_producto(nombre, 3)

    respuesta = cliente_web.get("/")
    contenido = respuesta.get_data(as_text=True)

    assert respuesta.status_code == 200
    assert nombre not in contenido
    assert "&lt;" in contenido
    assert "&gt;" in contenido


def test_post_sin_token_de_formulario_es_rechazado(
    cliente_web,
    agregar_producto,
    ruta_db,
) -> None:
    """Una petición de venta sin token CSRF responde 400 y no descuenta stock."""
    from tienda.db import listar_productos

    agregar_producto("Arroz", 8)

    respuesta = cliente_web.post(
        "/venta",
        data={"producto": "Arroz", "cantidad": "1"},
    )

    assert respuesta.status_code == 400
    assert listar_productos(ruta_db) == [("Arroz", 8)]


def test_punto_de_entrada_solo_escucha_en_localhost(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """El servidor de desarrollo se configura para enlazarse a 127.0.0.1."""
    from tienda.app import create_app

    ruta_app = Path(create_app.__code__.co_filename)
    especificacion = importlib.util.spec_from_file_location("__main__", ruta_app)
    assert especificacion is not None
    assert especificacion.loader is not None
    modulo = importlib.util.module_from_spec(especificacion)
    llamada: dict[str, object] = {}

    def capturar_run(self: Flask, **kwargs: object) -> None:
        llamada.update(kwargs)

    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "local.db"))
    monkeypatch.setattr(Flask, "run", capturar_run)

    especificacion.loader.exec_module(modulo)

    assert llamada == {"host": "127.0.0.1", "port": 5000, "debug": False}
