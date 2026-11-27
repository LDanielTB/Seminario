"""Validaciones y comparación mensual de quejas."""

from datetime import date

_ERROR_FECHA_INVALIDA = "fecha inválida"
_ERROR_DESCRIPCION_INVALIDA = "descripción inválida"
_ERROR_MES_INVALIDO = "mes inválido"
_ERROR_CONTEO_INVALIDO = "conteo inválido"
_DIGITOS_ASCII = frozenset("0123456789")


def validar_fecha_queja(fecha_texto: str) -> str:
    """Valida una fecha ISO y devuelve su representación normalizada.

    Args:
        fecha_texto (str): Fecha en formato ``AAAA-MM-DD``.

    Returns:
        str: La fecha calendario en formato ISO.

    Raises:
        ValueError: Si el texto no es una fecha ISO válida.
    """
    if (
        len(fecha_texto) != 10
        or fecha_texto[4] != "-"
        or fecha_texto[7] != "-"
        or any(
            caracter not in _DIGITOS_ASCII
            for indice, caracter in enumerate(fecha_texto)
            if indice not in (4, 7)
        )
    ):
        raise ValueError(_ERROR_FECHA_INVALIDA)

    try:
        return date.fromisoformat(fecha_texto).isoformat()
    except ValueError:
        raise ValueError(_ERROR_FECHA_INVALIDA) from None


def validar_descripcion_queja(descripcion: str) -> str:
    """Recorta y valida que la descripción contenga texto.

    Args:
        descripcion (str): Texto introducido en el formulario.

    Returns:
        str: Descripción sin espacios al inicio ni al final.

    Raises:
        ValueError: Si la descripción está vacía o solo contiene espacios.
    """
    descripcion_limpia = descripcion.strip()
    if not descripcion_limpia:
        raise ValueError(_ERROR_DESCRIPCION_INVALIDA)
    return descripcion_limpia


def rango_mes(mes: str) -> tuple[date, date]:
    """Devuelve el primer día de un mes y el del mes siguiente.

    Args:
        mes (str): Mes calendario en formato ``AAAA-MM``.

    Returns:
        tuple[date, date]: Inicio incluido y fin exclusivo del mes.

    Raises:
        ValueError: Si el mes no existe o no tiene formato válido.
            También si el límite exclusivo excede el año admitido por date.
    """
    if (
        len(mes) != 7
        or mes[4] != "-"
        or any(
            caracter not in _DIGITOS_ASCII
            for indice, caracter in enumerate(mes)
            if indice != 4
        )
    ):
        raise ValueError(_ERROR_MES_INVALIDO)

    try:
        anio = int(mes[:4])
        numero_mes = int(mes[5:])
        inicio = date(anio, numero_mes, 1)
        if numero_mes == 12:
            fin_exclusivo = date(anio + 1, 1, 1)
        else:
            fin_exclusivo = date(anio, numero_mes + 1, 1)
    except ValueError:
        raise ValueError(_ERROR_MES_INVALIDO) from None

    return inicio, fin_exclusivo


def comparar_quejas(
    mes_inicial: str,
    cantidad_inicial: int,
    mes_final: str,
    cantidad_final: int,
) -> str:
    """Compara dos meses y determina si las quejas se redujeron a la mitad.

    Args:
        mes_inicial (str): Primer mes en formato ``AAAA-MM``.
        cantidad_inicial (int): Quejas contadas en el primer mes.
        mes_final (str): Mes final en formato ``AAAA-MM``.
        cantidad_final (int): Quejas contadas en el mes final.

    Returns:
        str: Mensaje de meta cumplida o no cumplida con los conteos.

    Raises:
        ValueError: Si los meses son inválidos o no cronológicos, o si un conteo
            no es un entero no negativo.
    """
    fecha_inicial, _ = rango_mes(mes_inicial)
    fecha_final, _ = rango_mes(mes_final)
    if fecha_final < fecha_inicial:
        raise ValueError(_ERROR_MES_INVALIDO)
    if (
        type(cantidad_inicial) is not int
        or cantidad_inicial < 0
        or type(cantidad_final) is not int
        or cantidad_final < 0
    ):
        raise ValueError(_ERROR_CONTEO_INVALIDO)

    estado_meta = (
        "meta cumplida"
        if cantidad_final * 2 <= cantidad_inicial
        else "meta no cumplida"
    )
    sustantivo = "queja" if cantidad_final == 1 else "quejas"
    return (
        f"{estado_meta}: de {cantidad_inicial} a "
        f"{cantidad_final} {sustantivo}"
    )
