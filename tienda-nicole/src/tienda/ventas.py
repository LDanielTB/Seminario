_ERROR_CANTIDAD_INVALIDA = "cantidad inválida"
_ERROR_STOCK_INSUFICIENTE = "stock insuficiente"


def _validar_cantidad(cantidad: int) -> None:
    if type(cantidad) is not int or cantidad <= 0:
        raise ValueError(_ERROR_CANTIDAD_INVALIDA)


def registrar_venta(inventario: dict[str, int], producto: str, cantidad: int) -> int:
    """Descuenta una cantidad válida del inventario y devuelve el stock restante."""
    _validar_cantidad(cantidad)

    stock_actual = inventario[producto]
    if cantidad > stock_actual:
        raise ValueError(_ERROR_STOCK_INSUFICIENTE)

    stock_restante = stock_actual - cantidad
    inventario[producto] = stock_restante
    return stock_restante