"""Aplicación web local para consultar inventario y registrar ventas."""

import logging
import os
import secrets
from http import HTTPStatus
from pathlib import Path

from flask import Flask, render_template, request, session

from tienda.db import (
    agregar_producto_db,
    ajustar_stock_db,
    contar_quejas_periodo,
    eliminar_producto_db,
    inicializar_db,
    listar_productos,
    registrar_queja_db,
    registrar_venta_db,
)
from tienda.quejas import (
    comparar_quejas,
    rango_mes,
    validar_descripcion_queja,
    validar_fecha_queja,
)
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
_ERROR_MES_INVALIDO = "mes inválido"
_ERROR_PRODUCTO_NO_ENCONTRADO = "producto no encontrado"
_ERROR_STOCK_INVALIDO = "stock inválido"
_ERROR_ACCION_INVALIDA = "acción inválida"
_ERROR_FECHA_INVALIDA = "fecha inválida"
_ERROR_DESCRIPCION_INVALIDA = "descripción inválida"
_ACCION_AUMENTAR = "aumentar"
_ACCION_DISMINUIR = "disminuir"
_MENSAJE_QUEJA_REGISTRADA = "Queja registrada."
_DIGITOS_ASCII = frozenset("0123456789")

# Supuesto pendiente de validar con el negocio: el mínimo es de cinco unidades.
STOCK_MINIMO = 5


def _resolver_ruta_db(ruta_db: str | Path | None) -> Path:
    """Resuelve la ruta de base de datos configurada para la aplicación.

    Args:
        ruta_db (str | Path | None): Ruta explícita opcional.

    Returns:
        Path: Ruta absoluta al archivo SQLite.

    Raises:
        TypeError: Si la ruta entregada no puede convertirse en Path.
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

    Args:
        None.

    Returns:
        str: Clave de sesión leída del entorno o generada con secrets.

    Raises:
        OSError: Si el sistema operativo no puede proporcionar aleatoriedad.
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

    Args:
        None.

    Returns:
        str: Token asociado a la sesión actual.

    Raises:
        RuntimeError: Si se llama fuera de un contexto de solicitud Flask.
    """
    token = session.get(_CSRF_SESSION_KEY)
    if not isinstance(token, str):
        token = secrets.token_urlsafe(32)
        session[_CSRF_SESSION_KEY] = token
    return token


def _validar_token_csrf() -> bool:
    """Comprueba el token recibido contra el guardado en la sesión.

    Returns:
        bool: True si ambos tokens son cadenas iguales en tiempo constante.

    Raises:
        RuntimeError: Si se llama fuera de un contexto de solicitud Flask.
    """
    token_sesion = session.get(_CSRF_SESSION_KEY)
    token_formulario = request.form.get(_CSRF_FORM_KEY, "")
    return (
        isinstance(token_sesion, str)
        and bool(token_formulario)
        and secrets.compare_digest(token_sesion, token_formulario)
    )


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


def _calcular_delta_stock(accion: str, cantidad_texto: str) -> int:
    """Convierte acción y cantidad de formulario en un delta entero válido.

    Args:
        accion (str): Acción solicitada (``"aumentar"`` o ``"disminuir"``).
        cantidad_texto (str): Texto recibido en el campo ``cantidad``.

    Returns:
        int: Delta positivo o negativo distinto de cero.

    Raises:
        ValueError: Si la cantidad o la acción son inválidas.
    """
    cantidad = parsear_cantidad(cantidad_texto)
    if cantidad <= 0:
        raise ValueError(_ERROR_CANTIDAD_INVALIDA)
    if accion == _ACCION_AUMENTAR:
        return cantidad
    if accion == _ACCION_DISMINUIR:
        return -cantidad
    raise ValueError(_ERROR_ACCION_INVALIDA)


def create_app(ruta_db: str | Path | None = None) -> Flask:
    """Crea la aplicación web y prepara la base de datos local.

    Args:
        ruta_db (str | Path | None): Ruta opcional del archivo SQLite. Si se
            omite, usa ``TIENDA_DB`` o ``data/tienda.db``.

    Returns:
        Flask: Aplicación configurada para ejecutarse en localhost.

    Raises:
        OSError: Si no se puede crear el directorio de la base de datos.
        sqlite3.Error: Si no se puede inicializar la base de datos.
    """
    app = Flask(
        __name__,
        template_folder=str(_PROJECT_ROOT / "templates"),
        static_folder=str(_PROJECT_ROOT / "static"),
    )
    app.config["SECRET_KEY"] = _crear_app_secret_key()
    app.config["DATABASE_PATH"] = str(_resolver_ruta_db(ruta_db))
    inicializar_db(app.config["DATABASE_PATH"])

    _registrar_rutas_inventario(app)
    _registrar_rutas_productos(app)
    _registrar_rutas_ventas(app)
    _registrar_rutas_quejas(app)

    return app


def _registrar_rutas_inventario(app: Flask) -> None:
    """Registra la ruta de consulta de inventario en la aplicación."""

    @app.get("/")
    def inventario() -> str:
        """Muestra el inventario y el estado de cada producto.

        Args:
            None.

        Returns:
            str: Página HTML con productos, stock y clasificación.

        Raises:
            sqlite3.Error: Si falla la lectura del inventario.
        """
        return _renderizar_inventario(app)


def _registrar_rutas_productos(app: Flask) -> None:
    """Registra las rutas de alta, ajuste de stock y eliminación de productos."""

    @app.post("/productos")
    def agregar_producto() -> tuple[str, int]:
        """Agrega un producto nuevo al inventario desde el formulario.

        Args:
            None. Lee nombre, stock y token CSRF del formulario.

        Returns:
            tuple[str, int]: HTML del inventario y estado HTTP.

        Raises:
            sqlite3.Error: Si falla la inserción en la base de datos.
        """
        if not _validar_token_csrf():
            return _renderizar_inventario(
                app,
                error=_ERROR_CSRF_INVALIDO,
            ), HTTPStatus.BAD_REQUEST

        nombre = request.form.get("nombre", "").strip()
        try:
            stock = parsear_cantidad(request.form.get("stock", ""))
        except ValueError:
            return _renderizar_inventario(
                app,
                error=_ERROR_STOCK_INVALIDO,
            ), HTTPStatus.BAD_REQUEST

        try:
            agregar_producto_db(app.config["DATABASE_PATH"], nombre, stock)
        except ValueError as error:
            return _renderizar_inventario(
                app,
                error=str(error),
            ), HTTPStatus.BAD_REQUEST

        return _renderizar_inventario(
            app,
            mensaje=f"Producto agregado: {nombre} ({stock} unidades).",
        ), HTTPStatus.OK

    @app.post("/productos/stock")
    def ajustar_stock() -> tuple[str, int]:
        """Aumenta o disminuye el stock de un producto existente.

        Args:
            None. Lee producto, cantidad, acción y token CSRF del formulario.

        Returns:
            tuple[str, int]: HTML del inventario y estado HTTP.

        Raises:
            sqlite3.Error: Si falla la actualización del stock.
        """
        if not _validar_token_csrf():
            return _renderizar_inventario(
                app,
                error=_ERROR_CSRF_INVALIDO,
            ), HTTPStatus.BAD_REQUEST

        producto = request.form.get("producto", "")
        accion = request.form.get("accion", "")
        cantidad_texto = request.form.get("cantidad", "")

        try:
            delta = _calcular_delta_stock(accion, cantidad_texto)
            nuevo_stock = ajustar_stock_db(
                app.config["DATABASE_PATH"],
                producto,
                delta,
            )
        except ValueError as error:
            return _renderizar_inventario(
                app,
                error=str(error),
            ), HTTPStatus.BAD_REQUEST
        except KeyError:
            return _renderizar_inventario(
                app,
                error=_ERROR_PRODUCTO_NO_ENCONTRADO,
            ), HTTPStatus.NOT_FOUND

        return _renderizar_inventario(
            app,
            mensaje=f"Stock actualizado para {producto}: {nuevo_stock}.",
        ), HTTPStatus.OK

    @app.post("/productos/eliminar")
    def eliminar_producto() -> tuple[str, int]:
        """Elimina un producto del inventario.

        Args:
            None. Lee producto y token CSRF del formulario.

        Returns:
            tuple[str, int]: HTML del inventario y estado HTTP.

        Raises:
            sqlite3.Error: Si falla la eliminación en la base de datos.
        """
        if not _validar_token_csrf():
            return _renderizar_inventario(
                app,
                error=_ERROR_CSRF_INVALIDO,
            ), HTTPStatus.BAD_REQUEST

        producto = request.form.get("producto", "")
        try:
            eliminar_producto_db(app.config["DATABASE_PATH"], producto)
        except KeyError:
            return _renderizar_inventario(
                app,
                error=_ERROR_PRODUCTO_NO_ENCONTRADO,
            ), HTTPStatus.NOT_FOUND

        return _renderizar_inventario(
            app,
            mensaje=f"Producto eliminado: {producto}.",
        ), HTTPStatus.OK


def _registrar_rutas_ventas(app: Flask) -> None:
    """Registra las rutas de consulta de formulario y registro de ventas."""

    @app.get("/venta")
    def formulario_venta() -> str:
        """Muestra el formulario y crea el token CSRF de la sesión.

        Args:
            None.

        Returns:
            str: Página HTML con el formulario y productos disponibles.

        Raises:
            sqlite3.Error: Si falla la lectura de productos.
            RuntimeError: Si no hay un contexto de solicitud para la sesión.
        """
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
        """Valida y registra la venta enviada desde el formulario.

        Args:
            None. Lee producto, cantidad y token CSRF del formulario.

        Returns:
            tuple[str, int]: HTML del resultado y estado HTTP.

        Raises:
            sqlite3.Error: Si falla la transacción de venta.
        """
        if not _validar_token_csrf():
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


def _registrar_rutas_quejas(app: Flask) -> None:
    """Registra las rutas de consulta mensual y registro de quejas."""

    @app.get("/quejas")
    def mostrar_quejas() -> tuple[str, int]:
        """Muestra el formulario y, si se indicó, el informe mensual.

        Args:
            None. Lee los meses inicial y final de la consulta.

        Returns:
            tuple[str, int]: HTML del formulario/informe y estado HTTP.

        Raises:
            sqlite3.Error: Si falla la consulta mensual.
        """
        mes_inicial = request.args.get("mes_inicial", "")
        mes_final = request.args.get("mes_final", "")
        if not mes_inicial and not mes_final:
            return _renderizar_quejas(app), HTTPStatus.OK
        if not mes_inicial or not mes_final:
            return _renderizar_quejas(
                app,
                error=_ERROR_MES_INVALIDO,
                mes_inicial=mes_inicial,
                mes_final=mes_final,
            ), HTTPStatus.BAD_REQUEST

        try:
            inicio_inicial, fin_inicial = rango_mes(mes_inicial)
            inicio_final, fin_final = rango_mes(mes_final)
            cantidad_inicial = contar_quejas_periodo(
                app.config["DATABASE_PATH"],
                inicio_inicial,
                fin_inicial,
            )
            cantidad_final = contar_quejas_periodo(
                app.config["DATABASE_PATH"],
                inicio_final,
                fin_final,
            )
            informe = comparar_quejas(
                mes_inicial,
                cantidad_inicial,
                mes_final,
                cantidad_final,
            )
        except ValueError:
            return _renderizar_quejas(
                app,
                error=_ERROR_MES_INVALIDO,
                mes_inicial=mes_inicial,
                mes_final=mes_final,
            ), HTTPStatus.BAD_REQUEST

        return _renderizar_quejas(
            app,
            informe=informe,
            mes_inicial=mes_inicial,
            mes_final=mes_final,
        ), HTTPStatus.OK

    @app.post("/quejas")
    def registrar_queja() -> tuple[str, int]:
        """Valida y guarda una queja enviada desde el formulario.

        Args:
            None. Lee fecha, descripción y token CSRF del formulario.

        Returns:
            tuple[str, int]: HTML del resultado y estado HTTP.

        Raises:
            sqlite3.Error: Si falla la inserción de la queja.
        """
        if not _validar_token_csrf():
            return _renderizar_quejas(
                app,
                error=_ERROR_CSRF_INVALIDO,
            ), HTTPStatus.BAD_REQUEST

        try:
            fecha = validar_fecha_queja(request.form.get("fecha", ""))
        except ValueError:
            return _renderizar_quejas(
                app,
                error=_ERROR_FECHA_INVALIDA,
            ), HTTPStatus.BAD_REQUEST

        try:
            descripcion = validar_descripcion_queja(
                request.form.get("descripcion", "")
            )
        except ValueError:
            return _renderizar_quejas(
                app,
                error=_ERROR_DESCRIPCION_INVALIDA,
            ), HTTPStatus.BAD_REQUEST

        registrar_queja_db(
            app.config["DATABASE_PATH"],
            fecha,
            descripcion,
        )
        return _renderizar_quejas(
            app,
            mensaje=_MENSAJE_QUEJA_REGISTRADA,
        ), HTTPStatus.OK


def _renderizar_inventario(
    app: Flask,
    *,
    mensaje: str | None = None,
    error: str | None = None,
) -> str:
    """Renderiza el inventario y los controles de gestión de productos.

    Args:
        app (Flask): Aplicación que contiene la ruta de base de datos.
        mensaje (str | None): Mensaje de éxito opcional.
        error (str | None): Mensaje de error opcional.

    Returns:
        str: HTML renderizado para la página de inventario.

    Raises:
        sqlite3.Error: Si falla la lectura de productos.
        jinja2.TemplateError: Si falla el renderizado de la plantilla.
    """
    productos = [
        {
            "nombre": nombre,
            "stock": stock,
            "estado": estado_stock(stock, STOCK_MINIMO),
        }
        for nombre, stock in listar_productos(app.config["DATABASE_PATH"])
    ]
    return render_template(
        "inventario.html",
        productos=productos,
        csrf_token=_obtener_token_csrf(),
        mensaje=mensaje,
        error=error,
    )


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

    Raises:
        sqlite3.Error: Si falla la lectura de productos.
        jinja2.TemplateError: Si falla el renderizado de la plantilla.
    """
    return render_template(
        "venta.html",
        productos=listar_productos(app.config["DATABASE_PATH"]),
        csrf_token=_obtener_token_csrf(),
        mensaje=mensaje,
        error=error,
        producto_seleccionado=producto_seleccionado,
    )


def _renderizar_quejas(
    app: Flask,
    *,
    mensaje: str | None = None,
    error: str | None = None,
    informe: str | None = None,
    mes_inicial: str = "",
    mes_final: str = "",
) -> str:
    """Renderiza el formulario de quejas y su mensaje o informe.

    Args:
        app (Flask): Aplicación que contiene la configuración de sesión.
        mensaje (str | None): Mensaje de éxito opcional.
        error (str | None): Mensaje de error opcional.
        informe (str | None): Resultado de la comparación mensual.
        mes_inicial (str): Mes inicial seleccionado.
        mes_final (str): Mes final seleccionado.

    Returns:
        str: HTML renderizado para la página de quejas.

    Raises:
        jinja2.TemplateError: Si falla el renderizado de la plantilla.
    """
    return render_template(
        "quejas.html",
        csrf_token=_obtener_token_csrf(),
        mensaje=mensaje,
        error=error,
        informe=informe,
        mes_inicial=mes_inicial,
        mes_final=mes_final,
    )


if __name__ == "__main__":
    app = create_app()
    app.run(
        host=_HOST_LOCAL,
        port=_PORT_DEFAULT,
        debug=_DEBUG_DEFAULT,
    )
