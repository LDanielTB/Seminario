"""Pruebas de las rutas y del contrato del formulario."""

import pytest


@pytest.mark.parametrize(
    ("stock", "estado"),
    [
        # Límite: sin unidades, el producto está agotado.
        (0, "agotado"),
        # Límite: una unidad sigue dentro del mínimo temporal.
        (1, "por pedir"),
        # Límite: igualdad con STOCK_MINIMO.
        (5, "por pedir"),
        # Caso normal: más que el mínimo es suficiente.
        (6, "suficiente"),
    ],
)
def test_get_inventario_muestra_estado_de_cada_producto(
    cliente_web,
    agregar_producto,
    stock: int,
    estado: str,
) -> None:
    """El inventario muestra el estado esperado para cada nivel de stock."""
    agregar_producto("Arroz", stock)

    respuesta = cliente_web.get("/")

    assert respuesta.status_code == 200
    contenido = respuesta.get_data(as_text=True)
    assert "Arroz" in contenido
    assert estado in contenido


def test_get_venta_muestra_el_formulario_y_los_productos(
    cliente_web,
    agregar_producto,
) -> None:
    """El formulario presenta producto y cantidad para enviar una venta."""
    agregar_producto("Arroz", 8)

    respuesta = cliente_web.get("/venta")

    assert respuesta.status_code == 200
    contenido = respuesta.get_data(as_text=True)
    assert 'name="producto"' in contenido
    assert 'name="cantidad"' in contenido
    assert "Arroz" in contenido


@pytest.mark.parametrize(
    ("nombre", "stock_inicial", "cantidad", "stock_restante"),
    [
        # Caso normal: descontar una parte del stock.
        ("Arroz", 8, "3", 5),
        # Caso normal: otra venta parcial válida.
        ("Avena", 10, "4", 6),
        # Límite: vender exactamente todo el stock.
        ("Pan", 5, "5", 0),
        # Límite: cantidad uno con una unidad disponible.
        ("Leche", 1, "1", 0),
    ],
)
def test_post_venta_valida_muestra_y_guarda_el_restante(
    cliente_web,
    token_csrf,
    agregar_producto,
    ruta_db,
    nombre: str,
    stock_inicial: int,
    cantidad: str,
    stock_restante: int,
) -> None:
    """Una venta aceptada muestra el restante y lo persiste."""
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
    contenido = respuesta.get_data(as_text=True)
    assert f"Stock restante: {stock_restante}." in contenido
    from tienda.db import listar_productos

    assert listar_productos(ruta_db) == [(nombre, stock_restante)]


@pytest.mark.parametrize(
    ("producto", "cantidad", "mensaje", "status_code"),
    [
        # Error: excede el stock.
        ("Arroz", "9", "stock insuficiente", 400),
        # Límite inválido: cero unidades.
        ("Arroz", "0", "cantidad inválida", 400),
        # Entrada inválida: cantidad negativa.
        ("Arroz", "-3", "cantidad inválida", 400),
        # Entrada inválida: cantidad decimal.
        ("Arroz", "1.5", "cantidad inválida", 400),
        # Entrada inválida: texto en lugar de dígitos.
        ("Arroz", "texto", "cantidad inválida", 400),
        # Entrada inválida: campo vacío.
        ("Arroz", "", "cantidad inválida", 400),
        # Contrato estricto: no aceptar un signo positivo.
        ("Arroz", "+1", "cantidad inválida", 400),
        # Contrato estricto: no aceptar espacios alrededor del número.
        ("Arroz", " 1 ", "cantidad inválida", 400),
        # Error: el producto solicitado no está registrado.
        ("Desconocido", "1", "producto no encontrado", 404),
    ],
)
def test_post_venta_rechazada_muestra_motivo_y_no_cambia_stock(
    cliente_web,
    token_csrf,
    agregar_producto,
    ruta_db,
    producto: str,
    cantidad: str,
    mensaje: str,
    status_code: int,
) -> None:
    """Un rechazo comunica el motivo y conserva el inventario."""
    agregar_producto("Arroz", 8)

    respuesta = cliente_web.post(
        "/venta",
        data={
            "producto": producto,
            "cantidad": cantidad,
            "csrf_token": token_csrf,
        },
    )

    assert respuesta.status_code == status_code
    assert mensaje in respuesta.get_data(as_text=True)
    from tienda.db import listar_productos

    assert listar_productos(ruta_db) == [("Arroz", 8)]
