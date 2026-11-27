"""Pruebas de contrato y abuso para añadir, eliminar y ajustar stock."""

import sqlite3

import pytest

from tienda.db import (
    agregar_producto_db,
    ajustar_stock_db,
    eliminar_producto_db,
    listar_productos,
)

# ---------------------------------------------------------------------------
# Capa de datos: añadir producto
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("nombre", "stock"),
    [
        # Caso normal: nombre común con stock positivo.
        ("Cuaderno", 10),
        # Caso normal: nombre con tilde y apóstrofo.
        ("Bolsa O'Río", 4),
        # Límite: stock inicial exactamente cero es válido.
        ("Papel de seda", 0),
        # Límite: nombre con ñ y stock de una unidad.
        ("Ñame", 1),
    ],
)
def test_agregar_producto_db_casos_validos_y_limite(
    ruta_db,
    nombre: str,
    stock: int,
) -> None:
    """Permite añadir productos válidos incluidos límites 0, 1 y Unicode."""
    agregar_producto_db(ruta_db, nombre, stock)

    assert listar_productos(ruta_db) == [(nombre, stock)]


@pytest.mark.parametrize(
    ("nombre", "stock", "mensaje"),
    [
        # Error: nombre vacío.
        ("", 5, "nombre inválido"),
        # Límite inválido: nombre formado solo por espacios.
        ("   ", 5, "nombre inválido"),
        # Límite inválido: stock negativo inmediatamente inferior a 0.
        ("Lápiz", -1, "stock inválido"),
        # Error: stock decimal no es entero estricto.
        ("Lápiz", 2.5, "stock inválido"),
        # Error: stock booleano no debe aceptarse como 0 o 1.
        ("Lápiz", False, "stock inválido"),
        # Error: stock como texto.
        ("Lápiz", "5", "stock inválido"),
    ],
)
def test_agregar_producto_db_rechaza_entradas_invalidas_y_conserva_db(
    ruta_db,
    agregar_producto,
    nombre: str,
    stock: object,
    mensaje: str,
) -> None:
    """Rechaza nombres o stocks inválidos sin alterar productos existentes."""
    agregar_producto("Arroz", 8)

    with pytest.raises(ValueError, match=mensaje):
        agregar_producto_db(ruta_db, nombre, stock)  # type: ignore[arg-type]

    assert listar_productos(ruta_db) == [("Arroz", 8)]


# ---------------------------------------------------------------------------
# Capa de datos: eliminar producto y atomicidad de ajuste
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("productos_iniciales", "a_eliminar", "esperados"),
    [
        # Caso normal: elimina un producto y conserva los demás.
        ([("Arroz", 8), ("Pan", 3)], "Arroz", [("Pan", 3)]),
        # Caso normal: elimina producto con ñ y tilde.
        ([("Ñame", 2), ("Café", 5)], "Ñame", [("Café", 5)]),
        # Límite: elimina producto con stock en cero dejando tabla vacía.
        ([("Sal", 0)], "Sal", []),
        # Límite: elimina producto con apóstrofo conservando otro.
        ([("O'Río", 1), ("Avena", 4)], "O'Río", [("Avena", 4)]),
    ],
)
def test_eliminar_producto_db_conserva_resto_del_inventario(
    ruta_db,
    agregar_producto,
    productos_iniciales: list[tuple[str, int]],
    a_eliminar: str,
    esperados: list[tuple[str, int]],
) -> None:
    """Eliminar un producto deja intacto el resto del inventario."""
    for nombre, stock in productos_iniciales:
        agregar_producto(nombre, stock)

    eliminar_producto_db(ruta_db, a_eliminar)

    assert listar_productos(ruta_db) == esperados


@pytest.mark.parametrize(
    ("stock_inicial", "delta", "esperado"),
    [
        # Caso normal: aumentar stock.
        (5, 4, 9),
        # Caso normal: disminuir parcialmente.
        (8, -3, 5),
        # Límite: aumentar desde cero en 1 unidad.
        (0, 1, 1),
        # Límite: disminuir exactamente todo el stock deja 0.
        (5, -5, 0),
    ],
)
def test_ajustar_stock_db_casos_normales_y_limite(
    ruta_db,
    agregar_producto,
    stock_inicial: int,
    delta: int,
    esperado: int,
) -> None:
    """Aumentar y disminuir stock cumple los casos normales y límites."""
    agregar_producto("Arroz", stock_inicial)

    assert ajustar_stock_db(ruta_db, "Arroz", delta) == esperado
    assert listar_productos(ruta_db) == [("Arroz", esperado)]


@pytest.mark.parametrize(
    ("delta", "error_esperado", "mensaje"),
    [
        # Límite inválido: delta cero no cambia ni es operación válida.
        (0, ValueError, "cantidad inválida"),
        # Error: booleano True se rechaza como cantidad.
        (True, ValueError, "cantidad inválida"),
        # Error: decimal se rechaza.
        (1.5, ValueError, "cantidad inválida"),
        # Error: disminuir más allá del stock disponible.
        (-6, ValueError, "stock insuficiente"),
    ],
)
def test_ajustar_stock_db_rechaza_invalidos(
    ruta_db,
    agregar_producto,
    delta: object,
    error_esperado: type[Exception],
    mensaje: str,
) -> None:
    """Rechaza deltas inválidos o que dejen stock negativo sin cambiar la base."""
    agregar_producto("Arroz", 5)

    with pytest.raises(error_esperado, match=mensaje):
        ajustar_stock_db(ruta_db, "Arroz", delta)  # type: ignore[arg-type]

    assert listar_productos(ruta_db) == [("Arroz", 5)]


def test_ajustar_stock_db_producto_inexistente_lanza_keyerror(ruta_db) -> None:
    """Ajustar stock de un producto inexistente lanza KeyError."""
    with pytest.raises(KeyError):
        ajustar_stock_db(ruta_db, "Desconocido", 1)


def test_ajustar_stock_db_es_atomico_ante_fallo_de_escritura(
    ruta_db,
    agregar_producto,
) -> None:
    """Un fallo SQLite durante la actualización revierte la transacción."""
    agregar_producto("Arroz", 8)
    with sqlite3.connect(ruta_db) as conexion:
        conexion.execute(
            """
            CREATE TRIGGER bloquear_ajuste_stock
            BEFORE UPDATE OF stock ON productos
            BEGIN
                SELECT RAISE(ABORT, 'fallo de prueba');
            END
            """
        )

    with pytest.raises(sqlite3.IntegrityError):
        ajustar_stock_db(ruta_db, "Arroz", 2)

    assert listar_productos(ruta_db) == [("Arroz", 8)]


# ---------------------------------------------------------------------------
# Rutas web y seguridad (abuso, CSRF, SQLi, XSS, GET en POST)
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("nombre", "stock"),
    [
        # Caso normal: producto nuevo con stock positivo.
        ("Cuaderno", "10"),
        # Caso normal: nombre con tilde y ñ.
        ("Piña dulce", "3"),
        # Límite: stock inicial cero es válido en formulario.
        ("Papel", "0"),
        # Límite: nombre con apóstrofo legítimo.
        ("Bolsa O'Río", "1"),
    ],
)
def test_post_productos_casos_validos_y_limite(
    cliente_web,
    token_csrf,
    ruta_db,
    nombre: str,
    stock: str,
) -> None:
    """POST /productos acepta nombres Unicode/apóstrofo y stock >= 0."""
    respuesta = cliente_web.post(
        "/productos",
        data={"nombre": nombre, "stock": stock, "csrf_token": token_csrf},
    )

    assert respuesta.status_code == 200
    assert listar_productos(ruta_db) == [(nombre, int(stock))]


@pytest.mark.parametrize(
    ("nombre", "stock", "mensaje"),
    [
        # Error: solo espacios en nombre.
        ("   ", "4", "nombre inválido"),
        # Límite inválido: stock decimal.
        ("Lápiz", "1.5", "stock inválido"),
        # Error: stock vacío.
        ("Lápiz", "", "stock inválido"),
        # Error: stock con signo positivo explícito.
        ("Lápiz", "+2", "stock inválido"),
        # Error: duplicado exacto.
        ("Arroz", "2", "producto ya existe"),
    ],
)
def test_post_productos_rechaza_entradas_invalidas_y_limite(
    cliente_web,
    token_csrf,
    agregar_producto,
    ruta_db,
    nombre: str,
    stock: str,
    mensaje: str,
) -> None:
    """POST /productos rechaza entradas inválidas y mantiene la base intacta."""
    agregar_producto("Arroz", 5)

    respuesta = cliente_web.post(
        "/productos",
        data={"nombre": nombre, "stock": stock, "csrf_token": token_csrf},
    )

    assert respuesta.status_code == 400
    assert mensaje in respuesta.get_data(as_text=True)
    assert listar_productos(ruta_db) == [("Arroz", 5)]


@pytest.mark.parametrize(
    ("accion", "cantidad", "status_esperado", "stock_final"),
    [
        # Caso normal: aumentar stock.
        ("aumentar", "4", 200, 9),
        # Caso normal: disminuir parcialmente.
        ("disminuir", "2", 200, 3),
        # Límite: disminuir exactamente todo el stock deja 0.
        ("disminuir", "5", 200, 0),
        # Límite: aumentar 1 unidad.
        ("aumentar", "1", 200, 6),
        # Límite inválido: cantidad cero rechazada.
        ("aumentar", "0", 400, 5),
        # Error: cantidad negativa rechazada.
        ("disminuir", "-2", 400, 5),
        # Error: cantidad decimal rechazada.
        ("aumentar", "1.5", 400, 5),
        # Error: cantidad texto rechazada.
        ("aumentar", "abc", 400, 5),
        # Error: cantidad vacía rechazada.
        ("disminuir", "", 400, 5),
        # Error: acción desconocida rechazada.
        ("multiplicar", "2", 400, 5),
    ],
)
def test_post_productos_stock_casos_y_validaciones(
    cliente_web,
    token_csrf,
    agregar_producto,
    ruta_db,
    accion: str,
    cantidad: str,
    status_esperado: int,
    stock_final: int,
) -> None:
    """POST /productos/stock valida acción, cantidad entera > 0 y límites."""
    agregar_producto("Arroz", 5)

    respuesta = cliente_web.post(
        "/productos/stock",
        data={
            "producto": "Arroz",
            "cantidad": cantidad,
            "accion": accion,
            "csrf_token": token_csrf,
        },
    )

    assert respuesta.status_code == status_esperado
    assert listar_productos(ruta_db) == [("Arroz", stock_final)]


def test_post_productos_stock_producto_inexistente_da_404(
    cliente_web,
    token_csrf,
) -> None:
    """Ajustar stock de un producto inexistente responde 404."""
    respuesta = cliente_web.post(
        "/productos/stock",
        data={
            "producto": "Desconocido",
            "cantidad": "1",
            "accion": "aumentar",
            "csrf_token": token_csrf,
        },
    )

    assert respuesta.status_code == 404
    assert "producto no encontrado" in respuesta.get_data(as_text=True)


def test_get_productos_eliminar_no_elimina_nada(
    cliente_web,
    agregar_producto,
    ruta_db,
) -> None:
    """GET a /productos/eliminar no está permitido y no altera el inventario."""
    agregar_producto("Arroz", 5)

    respuesta = cliente_web.get("/productos/eliminar")

    assert respuesta.status_code == 405
    assert listar_productos(ruta_db) == [("Arroz", 5)]


@pytest.mark.parametrize(
    "nombre_hostil",
    [
        # Abuso SQLi: apóstrofo e intento de DROP TABLE.
        "Arroz'; DROP TABLE productos;--",
        # Abuso XSS: etiqueta script debe mostrarse escapada en HTML.
        "<script>alert(1)</script>",
    ],
)
def test_abuso_sqli_y_xss_al_agregar_producto(
    cliente_web,
    token_csrf,
    ruta_db,
    nombre_hostil: str,
) -> None:
    """Nombres con SQLi o HTML se almacenan como dato y se escapan en HTML."""
    respuesta = cliente_web.post(
        "/productos",
        data={"nombre": nombre_hostil, "stock": "2", "csrf_token": token_csrf},
    )

    assert respuesta.status_code == 200
    assert (nombre_hostil, 2) in listar_productos(ruta_db)
    contenido = cliente_web.get("/").get_data(as_text=True)
    assert "<script>alert(1)</script>" not in contenido
