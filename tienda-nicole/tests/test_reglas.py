import pytest

from tienda.reglas import calcular_descuento, estado_stock
from tienda.ventas import registrar_venta


@pytest.mark.parametrize(
    ("stock", "stock_minimo", "esperado"),
    [
        # Partición válida: stock agotado.
        pytest.param(0, 5, "agotado", id="agotado"),
        # Partición válida: stock entre 1 y el mínimo.
        pytest.param(1, 5, "por pedir", id="primer-por-pedir"),
        # Partición válida: stock entre 1 y el mínimo.
        pytest.param(3, 5, "por pedir", id="interior-por-pedir"),
        # Límite: último valor de «por pedir», igual al mínimo.
        pytest.param(5, 5, "por pedir", id="ultimo-por-pedir"),
        # Límite: primer valor superior al mínimo.
        pytest.param(6, 5, "suficiente", id="primer-suficiente"),
        # Partición válida: stock superior al mínimo.
        pytest.param(20, 5, "suficiente", id="interior-suficiente"),
        # Límite: mínimo válido más pequeño.
        pytest.param(1, 1, "por pedir", id="minimo-valido-uno"),
        # Límite: un stock por encima del mínimo válido más pequeño.
        pytest.param(2, 1, "suficiente", id="minimo-uno-mas-uno"),
    ],
)
def test_estado_stock_clasifica_particiones_y_limites(
    stock, stock_minimo, esperado
):
    assert estado_stock(stock, stock_minimo) == esperado


@pytest.mark.parametrize(
    ("stock", "stock_minimo"),
    [
        # Partición inválida: stock negativo.
        pytest.param(-1, 5, id="stock-negativo"),
        # Partición inválida: stock no entero.
        pytest.param(2.5, 5, id="stock-decimal"),
        # Partición inválida: booleanos no son enteros válidos.
        pytest.param(True, 5, id="stock-booleano"),
        pytest.param("2", 5, id="stock-texto"),
        # Límite: último mínimo inválido.
        pytest.param(3, 0, id="minimo-cero"),
        # Partición inválida: mínimo negativo.
        pytest.param(3, -2, id="minimo-negativo"),
        pytest.param(3, 2.5, id="minimo-decimal"),
        pytest.param(3, True, id="minimo-booleano"),
        pytest.param(3, "5", id="minimo-texto"),
    ],
)
def test_estado_stock_rechaza_entradas_invalidas(stock, stock_minimo):
    with pytest.raises(ValueError):
        estado_stock(stock, stock_minimo)


@pytest.mark.parametrize(
    ("subtotal", "cliente_frecuente", "en_promocion", "esperado"),
    [
        # Tabla de decisión R1: cliente no frecuente.
        pytest.param(80_000, False, False, 0.0, id="no-frecuente"),
        # Partición válida y tabla de decisión R2: subtotal bajo.
        pytest.param(30_000, True, False, 0.0, id="frecuente-bajo-umbral"),
        # Límite: último subtotal antes del umbral.
        pytest.param(49_999, True, False, 0.0, id="ultimo-sin-descuento"),
        # Límite: primer subtotal que alcanza el umbral.
        pytest.param(50_000, True, False, 2_500.0, id="umbral-inclusivo"),
        # Límite: un peso por encima del umbral.
        pytest.param(50_001, True, False, 2_500.05, id="sobre-el-umbral"),
        # Tabla de decisión R4: compra en promoción.
        pytest.param(80_000, True, True, 0.0, id="compra-en-promocion"),
        # Límite: primer subtotal válido.
        pytest.param(1, True, False, 0.0, id="primer-subtotal-valido"),
    ],
)
def test_calcular_descuento_cubre_decisiones_y_limites(
    subtotal, cliente_frecuente, en_promocion, esperado
):
    descuento = calcular_descuento(subtotal, cliente_frecuente, en_promocion)

    assert descuento == pytest.approx(esperado)


@pytest.mark.parametrize(
    "subtotal",
    [
        # Límite: último subtotal inválido.
        pytest.param(0, id="subtotal-cero"),
        # Partición inválida: subtotal negativo.
        pytest.param(-5_000, id="subtotal-negativo"),
        # Partición inválida: subtotal no entero.
        pytest.param(50_000.5, id="subtotal-decimal"),
        # Partición inválida: booleano no es un subtotal entero válido.
        pytest.param(True, id="subtotal-booleano"),
        pytest.param("50000", id="subtotal-texto"),
    ],
)
def test_calcular_descuento_rechaza_subtotales_invalidos(subtotal):
    with pytest.raises(ValueError):
        calcular_descuento(subtotal, True, False)


@pytest.mark.parametrize(
    ("subtotal", "cliente_frecuente", "en_promocion", "esperado"),
    [
        # Partición válida: subtotal alto; tabla de decisión R3.
        pytest.param(80_000, True, False, 4_000.0, id="r3-descuento-aplicable"),
    ],
)
def test_calcular_descuento_aplica_cinco_por_ciento(
    subtotal, cliente_frecuente, en_promocion, esperado
):
    descuento = calcular_descuento(subtotal, cliente_frecuente, en_promocion)

    assert descuento == pytest.approx(esperado)


def test_venta_sin_stock_se_rechaza_y_conserva_inventario():
    inventario = {"Cuaderno": 0}

    with pytest.raises(ValueError) as error:
        registrar_venta(inventario, "Cuaderno", 1)

    assert error.value.args == ("stock insuficiente",)
    assert inventario["Cuaderno"] == 0


def test_cantidad_texto_se_rechaza():
    with pytest.raises(ValueError) as error:
        registrar_venta({"Cuaderno": 10}, "Cuaderno", "3")

    assert error.value.args == ("cantidad inválida",)


def test_cantidad_invalida_se_rechaza_antes_de_buscar_producto():
    with pytest.raises(ValueError) as error:
        registrar_venta({"Cuaderno": 10}, "Goma", 0)

    assert error.value.args == ("cantidad inválida",)
