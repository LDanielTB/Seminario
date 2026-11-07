def registrar_venta(inventario: dict[str, int], producto: str, cantidad: int) -> int:
    """Descuenta una cantidad válida del inventario y devuelve el stock restante."""
    if type(cantidad) is not int or cantidad <= 0:
        raise ValueError("cantidad inválida")

    stock_actual = inventario[producto]
    if cantidad > stock_actual:
        raise ValueError("stock insuficiente")

    stock_restante = stock_actual - cantidad
    inventario[producto] = stock_restante
    return stock_restante