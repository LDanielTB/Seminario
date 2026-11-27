"""Casos de límite del calendario usados por los informes de quejas."""

import pytest

from tienda.quejas import rango_mes


def test_rango_mes_rechaza_diciembre_del_ultimo_ano_admitido() -> None:
    """Rechaza un mes cuyo límite exclusivo excedería el año admitido."""
    with pytest.raises(ValueError, match=r"^mes inválido$") as error:
        rango_mes("9999-12")

    assert type(error.value) is ValueError
