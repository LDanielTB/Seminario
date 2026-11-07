import pytest

from tienda.ventas import registrar_venta


@pytest.fixture
def inventario():
    return {"Cuaderno": 10, "Lapicero": 25}


def test_venta_actualiza_stock_y_devuelve_restante(inventario):
    resultado = registrar_venta(inventario, "Cuaderno", 4)

    assert resultado == 6
    assert inventario["Cuaderno"] == 6


def test_venta_no_modifica_stock_de_otro_producto(inventario):
    registrar_venta(inventario, "Cuaderno", 4)

    assert inventario["Lapicero"] == 25


def test_ventas_seguidas_descontar_acumulativamente(inventario):
    registrar_venta(inventario, "Cuaderno", 4)
    resultado = registrar_venta(inventario, "Cuaderno", 3)

    assert resultado == 3
    assert inventario["Cuaderno"] == 3


def test_venta_de_todo_el_stock_deja_cero(inventario):
    resultado = registrar_venta(inventario, "Cuaderno", 10)

    assert resultado == 0
    assert inventario["Cuaderno"] == 0


def test_venta_de_una_unidad_con_stock_de_una_deja_cero(inventario):
    inventario["Cuaderno"] = 1

    resultado = registrar_venta(inventario, "Cuaderno", 1)

    assert resultado == 0
    assert inventario["Cuaderno"] == 0


def test_venta_de_cero_unidades_se_rechaza(inventario):
    with pytest.raises(ValueError) as error:
        registrar_venta(inventario, "Cuaderno", 0)

    assert error.value.args == ("cantidad inválida",)
    assert inventario["Cuaderno"] == 10


def test_venta_mayor_al_stock_se_rechaza(inventario):
    with pytest.raises(ValueError) as error:
        registrar_venta(inventario, "Cuaderno", 12)

    assert error.value.args == ("stock insuficiente",)
    assert inventario["Cuaderno"] == 10


def test_cantidad_negativa_se_rechaza(inventario):
    with pytest.raises(ValueError) as error:
        registrar_venta(inventario, "Cuaderno", -3)

    assert error.value.args == ("cantidad inválida",)
    assert inventario["Cuaderno"] == 10


def test_cantidad_decimal_se_rechaza(inventario):
    with pytest.raises(ValueError) as error:
        registrar_venta(inventario, "Cuaderno", 2.5)

    assert error.value.args == ("cantidad inválida",)


def test_cantidad_booleano_se_rechaza(inventario):
    with pytest.raises(ValueError) as error:
        registrar_venta(inventario, "Cuaderno", True)

    assert error.value.args == ("cantidad inválida",)


def test_producto_inexistente_se_rechaza(inventario):
    with pytest.raises(KeyError):
        registrar_venta(inventario, "Goma", 1)