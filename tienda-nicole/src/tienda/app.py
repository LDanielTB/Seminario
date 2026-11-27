"""Aplicación web local para consultar inventario y registrar ventas."""

import logging
import os
import secrets
from http import HTTPStatus
from pathlib import Path

from flask import Flask, render_template, request, session

from tienda.db import inicializar_db, listar_productos, registrar_venta_db
from tienda.reglas import estado_stock

_PROJECT_ROOT = Path(__file__).resolve().parents[2]
_DB_DEFAULT_RELATIVE_PATH = Path("data") / "tienda.db"
_HOST_LOCAL = "127.0.0.1"
_PORT_DEFAULT = 5000
_DEBUG_DEFAULT = False
_CSRF_SESSION_KEY = "csrf_token"
_CSRF_FORM_KEY = "csrf_token"
_ERROR_CANTIDAD_INVALIDA = "cantidad inválida"
_ERROR_CSRF_INVALIDO = "token CSRF inválido"
_ERROR_PRODUCTO_NO_ENCONTRADO = "producto no encontrado"
_DIGITOS_ASCII = frozenset("0123456789")

# Supuesto pendiente de validar con el negocio: el mínimo es de cinco unidades.
STOCK_MINIMO = 5


def _resolver_ruta_db(ruta_db: str | Path | None) -> Path:
    """Resuelve la ruta de base de datos configurada para la aplicación.

    Args:
        ruta_db (str | Path | None): Ruta explícita opcional.

    Returns:
        Path: Ruta absoluta al archivo SQLite.
    """
    if ruta_db is None:
        valor_ruta = os.environ.get("TIENDA_DB")
        ruta = Path(valor_ruta) if valor_ruta else _DB_DEFAULT_RELATIVE_PATH
    else:
        ruta = Path(ruta_db)

    ruta = ruta.expanduser()
    return ruta if ruta.is_absolute() else _PROJECT_ROOT / ruta


def _crear_app_secret_key() -> str:
    """Obtiene el secreto de Flask o genera uno aleatorio para esta ejecución.

    Returns:
        str: Clave de sesión leída del entorno o generada con secrets.
    """
    secret_key = os.environ.get("SECRET_KEY")
    if secret_key:
        return secret_key

    logging.getLogger(__name__).warning(
        "SECRET_KEY no está definida; se generó una clave aleatoria. "
        "Las sesiones dejarán de ser válidas al reiniciar."
    )
    return secrets.token_hex(32)


def _obtener_token_csrf() -> str:
    """Obtiene el token CSRF de la sesión o crea uno aleatorio.

    Returns:
        str: Token asociado a la sesión actual.
    """
    token = session.get(_CSRF_SESSION_KEY)
    if not isinstance(token, str):
        token = secrets.token_urlsafe(32)
        session[_CSRF_SESSION_KEY] = token
    return token


def parsear_cantidad(cantidad_texto: str) -> int:
    """Convierte una cantidad de formulario que contenga solo dígitos ASCII.

    Args:
        cantidad_texto (str): Texto enviado en el campo de cantidad.

    Returns:
        int: Cantidad representada por el texto.

    Raises:
        ValueError: Si el texto está vacío o contiene caracteres que no sean
            dígitos ASCII.
    """
    if not cantidad_texto or any(
        caracter not in _DIGITOS_ASCII for caracter in cantidad_texto
    ):
        raise ValueError(_ERROR_CANTIDAD_INVALIDA)
    return int(cantidad_texto)


def create_app(ruta_db: str | Path | None = None) -> Flask:
    """Crea la aplicación web y prepara la base de datos local.

    Args:
        ruta_db (str | Path | None): Ruta opcional del archivo SQLite. Si se
            omite, usa ``TIENDA_DB`` o ``data/tienda.db``.

    Returns:
        Flask: Aplicación configurada para ejecutarse en localhost.
    """
    app = Flask(
        __name__,
        template_folder=str(_PROJECT_ROOT / "templates"),
        static_folder=str(_PROJECT_ROOT / "static"),
    )
    app.config["SECRET_KEY"] = _crear_app_secret_key()
    app.config["DATABASE_PATH"] = str(_resolver_ruta_db(ruta_db))
    inicializar_db(app.config["DATABASE_PATH"])

    @app.get("/")
    def inventario() -> str:
        """Muestra el inventario y el estado de cada producto."""
        productos = [
            {
                "nombre": nombre,
                "stock": stock,
                "estado": estado_stock(stock, STOCK_MINIMO),
            }
            for nombre, stock in listar_productos(app.config["DATABASE_PATH"])
        ]
        return render_template("inventario.html", productos=productos)

    @app.get("/venta")
    def formulario_venta() -> str:
        """Muestra el formulario y crea el token CSRF de la sesión."""
        return render_template(
            "venta.html",
            productos=listar_productos(app.config["DATABASE_PATH"]),
            csrf_token=_obtener_token_csrf(),
            mensaje=None,
            error=None,
            producto_seleccionado="",
        )

    @app.post("/venta")
    def registrar_venta() -> tuple[str, int]:
        """Valida y registra la venta enviada desde el formulario."""
        token_sesion = session.get(_CSRF_SESSION_KEY)
        token_formulario = request.form.get(_CSRF_FORM_KEY, "")
        if (
            not isinstance(token_sesion, str)
            or not token_formulario
            or not secrets.compare_digest(token_sesion, token_formulario)
        ):
            return _renderizar_venta(
                app,
                error=_ERROR_CSRF_INVALIDO,
                producto_seleccionado=request.form.get("producto", ""),
            ), HTTPStatus.BAD_REQUEST

        producto = request.form.get("producto", "")
        try:
            cantidad = parsear_cantidad(request.form.get("cantidad", ""))
        except ValueError:
            return _renderizar_venta(
                app,
                error=_ERROR_CANTIDAD_INVALIDA,
                producto_seleccionado=producto,
            ), HTTPStatus.BAD_REQUEST

        try:
            stock_restante = registrar_venta_db(
                app.config["DATABASE_PATH"],
                producto,
                cantidad,
            )
        except ValueError as error:
            return _renderizar_venta(
                app,
                error=str(error),
                producto_seleccionado=producto,
            ), HTTPStatus.BAD_REQUEST
        except KeyError:
            return _renderizar_venta(
                app,
                error=_ERROR_PRODUCTO_NO_ENCONTRADO,
                producto_seleccionado=producto,
            ), HTTPStatus.NOT_FOUND

        return _renderizar_venta(
            app,
            mensaje=f"Venta registrada. Stock restante: {stock_restante}.",
            producto_seleccionado=producto,
        ), HTTPStatus.OK

    return app


def _renderizar_venta(
    app: Flask,
    *,
    mensaje: str | None = None,
    error: str | None = None,
    producto_seleccionado: str = "",
) -> str:
    """Renderiza el formulario con el resultado de una operación.

    Args:
        app (Flask): Aplicación que contiene la ruta de base de datos.
        mensaje (str | None): Mensaje de éxito opcional.
        error (str | None): Mensaje de error opcional.
        producto_seleccionado (str): Producto a conservar en la selección.

    Returns:
        str: HTML renderizado para la página de venta.
    """
    return render_template(
        "venta.html",
        productos=listar_productos(app.config["DATABASE_PATH"]),
        csrf_token=_obtener_token_csrf(),
        mensaje=mensaje,
        error=error,
        producto_seleccionado=producto_seleccionado,
    )


if __name__ == "__main__":
    app = create_app()
    app.run(
        host=_HOST_LOCAL,
        port=_PORT_DEFAULT,
        debug=_DEBUG_DEFAULT,
    )
