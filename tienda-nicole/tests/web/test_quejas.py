"""Pruebas de registro de quejas y comparación mensual."""

import sqlite3

import pytest

from tienda.db import inicializar_db

_SQL_CREAR_QUEJAS_TEST = """
CREATE TABLE IF NOT EXISTS quejas (
    id INTEGER PRIMARY KEY,
    fecha TEXT NOT NULL,
    descripcion TEXT NOT NULL CHECK (length(trim(descripcion)) > 0)
)
"""
_SQL_INSERTAR_QUEJA_TEST = (
    "INSERT INTO quejas (fecha, descripcion) VALUES (?, ?)"
)


def _insertar_quejas(ruta_db, quejas: list[tuple[str, str]]) -> None:
    """Prepara filas para probar los informes mensuales."""
    with sqlite3.connect(ruta_db) as conexion:
        conexion.execute(_SQL_CREAR_QUEJAS_TEST)
        conexion.executemany(_SQL_INSERTAR_QUEJA_TEST, quejas)


def test_inicializar_db_crea_tabla_quejas(ruta_db) -> None:
    """La inicialización prepara también la tabla necesaria para HU-07."""
    inicializar_db(ruta_db)

    with sqlite3.connect(ruta_db) as conexion:
        tabla = conexion.execute(
            "SELECT name FROM sqlite_master WHERE type = ? AND name = ?",
            ("table", "quejas"),
        ).fetchone()
        columnas = conexion.execute("PRAGMA table_info(quejas)").fetchall()

    assert tabla == ("quejas",)
    assert [columna[1] for columna in columnas] == [
        "id",
        "fecha",
        "descripcion",
    ]


def test_post_quejas_registra_fecha_y_descripcion(
    cliente_web,
    token_csrf,
    ruta_db,
) -> None:
    """El formulario guarda la fecha y la descripción ingresadas."""
    respuesta = cliente_web.post(
        "/quejas",
        data={
            "fecha": "2026-01-15",
            "descripcion": "Faltaban hojas para envolver.",
            "csrf_token": token_csrf,
        },
    )

    assert respuesta.status_code == 200
    assert "Queja registrada." in respuesta.get_data(as_text=True)
    with sqlite3.connect(ruta_db) as conexion:
        fila = conexion.execute(
            "SELECT fecha, descripcion FROM quejas"
        ).fetchone()
    assert fila == ("2026-01-15", "Faltaban hojas para envolver.")


@pytest.mark.parametrize(
    ("fecha", "descripcion", "mensaje"),
    [
        # Error: fecha calendaria inexistente.
        ("2026-02-30", "La fecha no existe", "fecha inválida"),
        # Error: formato no ISO.
        ("15/01/2026", "Formato incorrecto", "fecha inválida"),
        # Error: fecha vacía.
        ("", "Sin fecha", "fecha inválida"),
        # Error: descripción vacía.
        ("2026-01-15", "", "descripción inválida"),
        # Límite inválido: espacios no cuentan como una descripción.
        ("2026-01-15", "   ", "descripción inválida"),
    ],
)
def test_post_quejas_rechaza_fecha_o_descripcion_invalida(
    cliente_web,
    token_csrf,
    ruta_db,
    fecha: str,
    descripcion: str,
    mensaje: str,
) -> None:
    """Los datos inválidos no crean filas y muestran un error explícito."""
    _insertar_quejas(ruta_db, [])

    respuesta = cliente_web.post(
        "/quejas",
        data={
            "fecha": fecha,
            "descripcion": descripcion,
            "csrf_token": token_csrf,
        },
    )

    assert respuesta.status_code == 400
    assert mensaje in respuesta.get_data(as_text=True)
    with sqlite3.connect(ruta_db) as conexion:
        total = conexion.execute("SELECT COUNT(*) FROM quejas").fetchone()[0]
    assert total == 0


@pytest.mark.parametrize(
    ("cantidad_inicial", "cantidad_final", "esperado"),
    [
        # Caso normal: tres a una cumple la reducción a la mitad o más.
        (3, 1, "meta cumplida: de 3 a 1 queja"),
        # Caso normal: tres a dos no alcanza la reducción requerida.
        (3, 2, "meta no cumplida: de 3 a 2 quejas"),
        # Límite: cero inicial y cero final cumple porque no hubo aumento.
        (0, 0, "meta cumplida: de 0 a 0 quejas"),
        # Límite: desde cero, cualquier queja final incumple la meta.
        (0, 1, "meta no cumplida: de 0 a 1 queja"),
        # Límite: exactamente la mitad también cumple.
        (4, 2, "meta cumplida: de 4 a 2 quejas"),
    ],
)
def test_get_quejas_compara_los_conteos_mensuales(
    cliente_web,
    ruta_db,
    cantidad_inicial: int,
    cantidad_final: int,
    esperado: str,
) -> None:
    """El informe aplica la regla de mitad o menos, incluso con cero inicial."""
    filas = [
        (f"2026-01-{dia:02d}", f"Queja inicial {dia}")
        for dia in range(1, cantidad_inicial + 1)
    ]
    filas.extend(
        (f"2026-04-{dia:02d}", f"Queja final {dia}")
        for dia in range(1, cantidad_final + 1)
    )
    _insertar_quejas(ruta_db, filas)

    respuesta = cliente_web.get(
        "/quejas",
        query_string={"mes_inicial": "2026-01", "mes_final": "2026-04"},
    )

    assert respuesta.status_code == 200
    assert esperado in respuesta.get_data(as_text=True)


def test_informe_mensual_no_cuenta_fechas_de_meses_adyacentes(
    cliente_web,
    ruta_db,
) -> None:
    """El conteo incluye solo fechas del mes inicial y del final indicados."""
    _insertar_quejas(
        ruta_db,
        [
            ("2025-12-31", "Fuera antes"),
            ("2026-01-01", "Inicio de enero"),
            ("2026-01-31", "Fin de enero"),
            ("2026-02-01", "Mes intermedio"),
            ("2026-04-30", "Fin de abril"),
            ("2026-05-01", "Fuera después"),
        ],
    )

    respuesta = cliente_web.get(
        "/quejas",
        query_string={"mes_inicial": "2026-01", "mes_final": "2026-04"},
    )

    assert respuesta.status_code == 200
    assert "meta cumplida: de 2 a 1 queja" in respuesta.get_data(as_text=True)


@pytest.mark.parametrize(
    ("mes_inicial", "mes_final"),
    [
        # Error: número de mes fuera de rango.
        ("2026-13", "2026-04"),
        # Error: el mes inicial debe preceder o ser igual al final.
        ("2026-04", "2026-01"),
    ],
)
def test_get_quejas_rechaza_meses_invalidos(
    cliente_web,
    mes_inicial: str,
    mes_final: str,
) -> None:
    """El informe no compara meses inválidos ni un rango invertido."""
    respuesta = cliente_web.get(
        "/quejas",
        query_string={
            "mes_inicial": mes_inicial,
            "mes_final": mes_final,
        },
    )

    assert respuesta.status_code == 400
    assert "mes" in respuesta.get_data(as_text=True).lower()


def test_post_quejas_sin_token_csrf_es_rechazado(
    cliente_web,
    ruta_db,
) -> None:
    """Un POST sin el token de sesión no registra la queja."""
    _insertar_quejas(ruta_db, [])

    respuesta = cliente_web.post(
        "/quejas",
        data={"fecha": "2026-01-15", "descripcion": "Faltaba un producto"},
    )

    assert respuesta.status_code == 400
    with sqlite3.connect(ruta_db) as conexion:
        total = conexion.execute("SELECT COUNT(*) FROM quejas").fetchone()[0]
    assert total == 0


def test_descripcion_sql_hostil_se_guarda_como_dato(
    cliente_web,
    token_csrf,
    ruta_db,
) -> None:
    """Una descripción con SQL no ejecuta sentencias ni elimina tablas."""
    _insertar_quejas(ruta_db, [])
    descripcion = "O'Río'; DROP TABLE productos;--"

    respuesta = cliente_web.post(
        "/quejas",
        data={
            "fecha": "2026-03-08",
            "descripcion": descripcion,
            "csrf_token": token_csrf,
        },
    )

    assert respuesta.status_code == 200
    with sqlite3.connect(ruta_db) as conexion:
        fila = conexion.execute(
            "SELECT fecha, descripcion FROM quejas"
        ).fetchone()
        tabla_productos = conexion.execute(
            "SELECT name FROM sqlite_master WHERE type = ? AND name = ?",
            ("table", "productos"),
        ).fetchone()
    assert fila == ("2026-03-08", descripcion)
    assert tabla_productos == ("productos",)
