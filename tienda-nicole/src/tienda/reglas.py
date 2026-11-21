_STOCK_AGOTADO = 0
_STOCK_MINIMO_VALIDO = 1
_SUBTOTAL_MINIMO_VALIDO = 1
_UMBRAL_DESCUENTO = 50_000
_PORCENTAJE_DESCUENTO = 0.05
_DESCUENTO_CERO = 0.0

_ESTADO_AGOTADO = "agotado"
_ESTADO_POR_PEDIR = "por pedir"
_ESTADO_SUFFICIENTE = "suficiente"

_ERROR_STOCK_INVALIDO = "stock debe ser un entero mayor o igual a 0"
_ERROR_STOCK_MINIMO_INVALIDO = "stock_minimo debe ser un entero mayor o igual a 1"
_ERROR_SUBTOTAL_INVALIDO = "subtotal debe ser un entero mayor que 0"


def estado_stock(stock: int, stock_minimo: int) -> str:
    """Clasifica el nivel de stock respecto al mínimo indicado.

    Args:
        stock (int): Unidades disponibles; debe ser un entero mayor o igual a 0.
        stock_minimo (int): Nivel mínimo; debe ser un entero mayor o igual a 1.

    Returns:
        str: ``"agotado"``, ``"por pedir"`` o ``"suficiente"``.

    Raises:
        ValueError: Si el stock o el mínimo no cumplen sus límites enteros.
    """
    if type(stock) is not int or stock < _STOCK_AGOTADO:
        raise ValueError(_ERROR_STOCK_INVALIDO)
    if type(stock_minimo) is not int or stock_minimo < _STOCK_MINIMO_VALIDO:
        raise ValueError(_ERROR_STOCK_MINIMO_INVALIDO)

    if stock == _STOCK_AGOTADO:
        return _ESTADO_AGOTADO
    if stock <= stock_minimo:
        return _ESTADO_POR_PEDIR
    return _ESTADO_SUFFICIENTE


def calcular_descuento(
    subtotal: int,
    cliente_frecuente: bool,
    en_promocion: bool,
) -> float:
    """Calcula el descuento para una compra que cumple la regla de cliente frecuente.

    Args:
        subtotal (int): Valor de la compra; debe ser un entero mayor que 0.
        cliente_frecuente (bool): Indica si el cliente es frecuente.
        en_promocion (bool): Indica si la compra ya está en promoción.

    Returns:
        float: Descuento en pesos, o 0.0 si no aplica.

    Raises:
        ValueError: Si el subtotal no es un entero mayor que 0.
    """
    if type(subtotal) is not int or subtotal < _SUBTOTAL_MINIMO_VALIDO:
        raise ValueError(_ERROR_SUBTOTAL_INVALIDO)

    if (
        cliente_frecuente
        and subtotal >= _UMBRAL_DESCUENTO
        and not en_promocion
    ):
        return subtotal * _PORCENTAJE_DESCUENTO
    return _DESCUENTO_CERO
