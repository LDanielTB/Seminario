import pytest


@pytest.fixture
def inventario_tienda() -> dict[str, int]:
    return {
        "Arroz": 10_000,
        "Pan de yuca": 1,
        "Piña": 7,
        "Ñame": 4,
        "Fríjol": 0,
        "Harina de maíz": 12,
        "Avena": 9,
        "Jabón neutro": 3,
        "Leche": 10,
        "Sal": 15,
        "Yuca": 5,
        "Guayaba": 6,
    }


@pytest.fixture
def clientes_prueba() -> list[dict[str, str | bool | None]]:
    return [
        {
            "nombre": "Cliente Ámbar 01",
            "telefono": "300 000 00 01",
            "frecuente": True,
        },
        {
            "nombre": "Cliente Ñandú 02",
            "telefono": "300 000 00 02",
            "frecuente": False,
        },
        {
            "nombre": "Cliente O'Río 03",
            "telefono": "300 000 00 03",
            "frecuente": True,
        },
        {
            "nombre": "Cliente Brisa 04",
            "telefono": "300 000 00 04",
            "frecuente": False,
        },
        {
            "nombre": "Cliente Cedro 05",
            "telefono": "300 000 00 05",
            "frecuente": True,
        },
        {
            "nombre": "Cliente Guayacán 06",
            "telefono": "300 000 00 06",
            "frecuente": False,
        },
        {
            "nombre": "Cliente Colibrí 07",
            "telefono": "300 000 00 07",
            "frecuente": True,
        },
        {
            "nombre": "Cliente Nube 08",
            "telefono": None,
            "frecuente": False,
        },
    ]
