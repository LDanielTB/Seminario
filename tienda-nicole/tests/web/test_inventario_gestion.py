"""Pruebas para agregar, eliminar y ajustar stock de productos."""

import pytest

from tienda.db import (
    agregar_producto_db,
    ajustar_stock_db,
    eliminar_producto_db,
    listar_productos,
)


def test_agregar_producto_db_guarda_producto_y_stock(ruta_db) -> None:
    """Agrega un producto válido y lo deja disponible en el listado."""
    agregar_producto_db(ruta_db, "Borrador", 10)

    assert listar_productos(ruta_db) == [("Borrador", 10)]


@pytest.mark.parametrize(
    ("nombre", "stock", "mensaje"),
    [
        ("", 5, "nombre inválido"),
        ("   ", 5, "nombre inválido"),
        ("Cuaderno", -1, "stock inválido"),
        ("Cuaderno", True, "stock inválido"),
    ],
)
def test_agregar_producto_db_rechaza_entradas_invalidas(
    ruta_db,
    nombre: str,
    stock: int,
    mensaje: str,
) -> None:
    """Rechaza nombres vacíos y stocks negativos o booleanos."""
    with pytest.raises(ValueError, match=mensaje):
        agregar_producto_db(ruta_db, nombre, stock)

    assert listar_productos(ruta_db) == []


def test_agregar_producto_db_rechaza_duplicado(
    ruta_db,
    agregar_producto,
) -> None:
    """Impide registrar dos productos con el mismo nombre."""
    agregar_producto("Arroz", 5)

    with pytest.raises(ValueError, match="producto ya existe"):
        agregar_producto_db(ruta_db, "Arroz", 10)

    assert listar_productos(ruta_db) == [("Arroz", 5)]


def test_ajustar_stock_db_aumenta_y_disminuye(
    ruta_db,
    agregar_producto,
) -> None:
    """Actualiza el stock con deltas positivos y negativos válidos."""
    agregar_producto("Arroz", 5)

    assert ajustar_stock_db(ruta_db, "Arroz", 3) == 8
    assert ajustar_stock_db(ruta_db, "Arroz", -4) == 4
    assert listar_productos(ruta_db) == [("Arroz", 4)]


def test_ajustar_stock_db_rechaza_stock_negativo_y_conserva_valor(
    ruta_db,
    agregar_producto,
) -> None:
    """No permite disminuir más unidades de las disponibles."""
    agregar_producto("Arroz", 2)

    with pytest.raises(ValueError, match="stock insuficiente"):
        ajustar_stock_db(ruta_db, "Arroz", -3)

    assert listar_productos(ruta_db) == [("Arroz", 2)]


def test_eliminar_producto_db_borra_producto(
    ruta_db,
    agregar_producto,
) -> None:
    """Elimina un producto existente y lanza KeyError si no existe."""
    agregar_producto("Arroz", 5)

    eliminar_producto_db(ruta_db, "Arroz")
    assert listar_productos(ruta_db) == []

    with pytest.raises(KeyError):
        eliminar_producto_db(ruta_db, "Arroz")


def test_post_productos_agrega_y_muestra_en_inventario(
    cliente_web,
    token_csrf,
    ruta_db,
) -> None:
    """La ruta POST /productos crea el producto y lo muestra en pantalla."""
    respuesta = cliente_web.post(
        "/productos",
        data={"nombre": "Tajalápiz", "stock": "12", "csrf_token": token_csrf},
    )

    assert respuesta.status_code == 200
    contenido = respuesta.get_data(as_text=True)
    assert "Producto agregado: Tajalápiz (12 unidades)." in contenido
    assert listar_productos(ruta_db) == [("Tajalápiz", 12)]


@pytest.mark.parametrize(
    ("nombre", "stock", "mensaje"),
    [
        ("", "5", "nombre inválido"),
        ("Arroz", "5", "producto ya existe"),
        ("Lapicero", "-2", "stock inválido"),
        ("Lapicero", "abc", "stock inválido"),
    ],
)
def test_post_productos_rechaza_datos_invalidos(
    cliente_web,
    token_csrf,
    agregar_producto,
    ruta_db,
    nombre: str,
    stock: str,
    mensaje: str,
) -> None:
    """Rechaza nombres vacíos, duplicados o stocks inválidos con HTTP 400."""
    agregar_producto("Arroz", 5)

    respuesta = cliente_web.post(
        "/productos",
        data={"nombre": nombre, "stock": stock, "csrf_token": token_csrf},
    )

    assert respuesta.status_code == 400
    assert mensaje in respuesta.get_data(as_text=True)
    assert listar_productos(ruta_db) == [("Arroz", 5)]


def test_post_productos_stock_aumenta_y_disminuye(
    cliente_web,
    token_csrf,
    agregar_producto,
    ruta_db,
) -> None:
    """Permite aumentar y disminuir el stock desde el inventario."""
    agregar_producto("Cuaderno", 4)

    r_mas = cliente_web.post(
        "/productos/stock",
        data={
            "producto": "Cuaderno",
            "cantidad": "6",
            "accion": "aumentar",
            "csrf_token": token_csrf,
        },
    )
    assert r_mas.status_code == 200
    assert "Stock actualizado para Cuaderno: 10." in r_mas.get_data(as_text=True)

    r_menos = cliente_web.post(
        "/productos/stock",
        data={
            "producto": "Cuaderno",
            "cantidad": "3",
            "accion": "disminuir",
            "csrf_token": token_csrf,
        },
    )
    assert r_menos.status_code == 200
    assert "Stock actualizado para Cuaderno: 7." in r_menos.get_data(as_text=True)
    assert listar_productos(ruta_db) == [("Cuaderno", 7)]


def test_post_productos_stock_rechaza_disminuir_bajo_cero(
    cliente_web,
    token_csrf,
    agregar_producto,
    ruta_db,
) -> None:
    """Rechaza disminuir el stock por debajo de cero."""
    agregar_producto("Cuaderno", 2)

    respuesta = cliente_web.post(
        "/productos/stock",
        data={
            "producto": "Cuaderno",
            "cantidad": "5",
            "accion": "disminuir",
            "csrf_token": token_csrf,
        },
    )

    assert respuesta.status_code == 400
    assert "stock insuficiente" in respuesta.get_data(as_text=True)
    assert listar_productos(ruta_db) == [("Cuaderno", 2)]


def test_post_productos_eliminar_borra_producto(
    cliente_web,
    token_csrf,
    agregar_producto,
    ruta_db,
) -> None:
    """Elimina un producto existente y devuelve 404 si no existe."""
    agregar_producto("Regla", 5)

    r_ok = cliente_web.post(
        "/productos/eliminar",
        data={"producto": "Regla", "csrf_token": token_csrf},
    )
    assert r_ok.status_code == 200
    assert "Producto eliminado: Regla." in r_ok.get_data(as_text=True)
    assert listar_productos(ruta_db) == []

    r_404 = cliente_web.post(
        "/productos/eliminar",
        data={"producto": "Regla", "csrf_token": token_csrf},
    )
    assert r_404.status_code == 404
    assert "producto no encontrado" in r_404.get_data(as_text=True)


@pytest.mark.parametrize(
    "ruta",
    ["/productos", "/productos/stock", "/productos/eliminar"],
)
def test_rutas_inventario_sin_csrf_son_rechazadas(
    cliente_web,
    ruta: str,
) -> None:
    """Todas las rutas POST de gestión de inventario exigen token CSRF."""
    respuesta = cliente_web.post(ruta, data={"producto": "Arroz"})

    assert respuesta.status_code == 400
    assert "token CSRF inválido" in respuesta.get_data(as_text=True)
