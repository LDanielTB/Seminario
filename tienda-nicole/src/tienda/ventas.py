_ERROR_CANTIDAD_INVALIDA = "cantidad inválida"
_ERROR_STOCK_INSUFICIENTE = "stock insuficiente"


def _es_entero_estricto(valor: object) -> bool:
    """Indica si el valor es exactamente un entero.

    Args:
        valor (object): Valor que se desea comprobar.

    Returns:
        bool: True si el valor es un entero y no un booleano.
    """
    # bool hereda de int; isinstance(True, int) lo aceptaría como 1.
    return type(valor) is int


def _validar_cantidad(cantidad: int) -> None:
    """Valida que la cantidad sea un entero mayor que cero.

    Args:
        cantidad (int): Cantidad de unidades que se desea validar.

    Returns:
        None.

    Raises:
        ValueError: Si la cantidad no es un entero mayor que cero,
            incluidos los valores booleanos.
    """
    if not _es_entero_estricto(cantidad) or cantidad <= 0:
        raise ValueError(_ERROR_CANTIDAD_INVALIDA)


def _validar_stock_suficiente(stock_actual: int, cantidad: int) -> None:
    """Valida que el stock cubra la cantidad solicitada.

    Args:
        stock_actual (int): Unidades disponibles actualmente.
        cantidad (int): Unidades que se quieren vender.

    Returns:
        None.

    Raises:
        ValueError: Si la cantidad supera el stock disponible.
    """
    if cantidad > stock_actual:
        raise ValueError(_ERROR_STOCK_INSUFICIENTE)


def registrar_venta(inventario: dict[str, int], producto: str, cantidad: int) -> int:
    """Registra una venta y actualiza el inventario sin dejar stock negativo.

    Args:
        inventario (dict[str, int]): Productos y sus unidades disponibles.
        producto (str): Nombre exacto del producto que se va a vender.
        cantidad (int): Unidades que se van a vender; debe ser un entero positivo.

    Returns:
        int: Stock restante del producto después de la venta.

    Raises:
        ValueError: Si la cantidad no es un entero positivo o supera el stock.
        KeyError: Si el producto no existe en el inventario.
    """
    _validar_cantidad(cantidad)

    stock_actual = inventario[producto]
    _validar_stock_suficiente(stock_actual, cantidad)

    stock_restante = stock_actual - cantidad
    inventario[producto] = stock_restante
    return stock_restante