import pytest

from tienda.ventas import registrar_venta


@pytest.mark.parametrize(
    ("cantidad", "esperado"),
    [
        # Límite: primera cantidad válida con stock 10.
        pytest.param(1, 9, id="primera-cantidad-valida"),
    ],
)
def test_venta_primera_cantidad_valida_devuelve_restante(cantidad, esperado):
    inventario = {"Cuaderno": 10}

    resultado = registrar_venta(inventario, "Cuaderno", cantidad)

    assert resultado == esperado
    assert inventario["Cuaderno"] == esperado


@pytest.mark.parametrize(
    ("stock_inicial", "cantidad"),
    [
        # Límite: primera cantidad que supera el stock (11 frente a 10).
        pytest.param(10, 11, id="primera-cantidad-mayor-al-stock"),
    ],
)
def test_venta_primera_cantidad_mayor_al_stock_no_modifica_inventario(
    stock_inicial, cantidad
):
    inventario = {"Cuaderno": stock_inicial}

    with pytest.raises(ValueError, match=r"^stock insuficiente$"):
        registrar_venta(inventario, "Cuaderno", cantidad)

    assert inventario["Cuaderno"] == stock_inicial


@pytest.mark.parametrize(
    "cantidad",
    [
        # Partición inválida: cantidad como texto numérico.
        pytest.param("3", id="cantidad-texto"),
    ],
)
def test_venta_cantidad_texto_se_rechaza(cantidad):
    with pytest.raises(ValueError, match=r"^cantidad inválida$"):
        registrar_venta({"Cuaderno": 10}, "Cuaderno", cantidad)


def test_venta_de_producto_con_stock_uno_deja_cero(inventario_tienda):
    resultado = registrar_venta(inventario_tienda, "Pan de yuca", 1)

    assert resultado == 0
    assert inventario_tienda["Pan de yuca"] == 0


def test_venta_de_producto_con_tilde_actualiza_stock(inventario_tienda):
    resultado = registrar_venta(inventario_tienda, "Piña", 2)

    assert resultado == 5
    assert inventario_tienda["Piña"] == 5


def test_venta_de_producto_sin_stock_se_rechaza(inventario_tienda):
    with pytest.raises(ValueError, match=r"^stock insuficiente$"):
        registrar_venta(inventario_tienda, "Fríjol", 1)

    assert inventario_tienda["Fríjol"] == 0
