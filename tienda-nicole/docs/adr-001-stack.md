# ADR-001: Stack local de la aplicación de tienda

- **Estado:** propuesta de diseño para el proyecto final.
- **Fecha:** [por confirmar].
- **Contexto:** la tienda necesita consultar existencias y registrar ventas desde
  un navegador en el equipo local. Los datos deben persistir en el equipo y las
  reglas existentes de ventas se conservan.

## Decisión

Usar Flask para las rutas HTTP, Jinja2 para renderizar HTML en el servidor,
Pico.css para los estilos y SQLite mediante `sqlite3` para persistir los
productos. El servidor de desarrollo se enlaza únicamente a `127.0.0.1`; no se
publica en una interfaz de red ni se despliega como servicio remoto.

La lógica de venta sigue en `src/tienda/ventas.py` y las reglas de clasificación
siguen en `src/tienda/reglas.py`. `src/tienda/db.py` contiene el acceso a datos,
y `src/tienda/app.py` y sus plantillas presentan la aplicación.

Pico.css 2.1.1 se descarga desde el paquete oficial publicado en npm/jsDelivr y
se sirve como archivo estático local desde `static/css/pico.min.css`. La
aplicación no requiere conexión a Internet para mostrar sus estilos.

## Alternativas consideradas

| Alternativa | Decisión y motivo |
|---|---|
| FastAPI | Descartada para esta entrega: está orientada a APIs y validación de datos; la aplicación necesita pocas rutas HTML renderizadas en el servidor, que Flask resuelve directamente. |
| Django | Descartada por su alcance mayor —ORM, administración y estructura integrada— frente a una aplicación local pequeña que puede usar SQLite estándar y las funciones de negocio existentes. |
| Tkinter | Descartada porque produciría una interfaz de escritorio, no la interfaz web solicitada para un navegador. |
| Archivo JSON | Descartado como almacenamiento principal porque no ofrece las transacciones y restricciones de integridad de SQLite para descontar existencias de forma segura ante fallos. |

## Consecuencias

- La base de datos queda en un archivo local y las ventas usan transacciones
  SQLite.
- Se conserva la separación entre presentación, negocio y datos.
- No se añade un ORM ni una dependencia distinta de Flask para el servidor.
- La aplicación debe iniciarse enlazada a `127.0.0.1`, con debug apagado por
  defecto y sin secretos escritos en el código.
- La interfaz requiere navegador y sus estilos quedan disponibles sin conexión
  al servirse desde el propio proyecto.

## Supuestos y cuestiones abiertas

- `STOCK_MINIMO = 5` es un supuesto temporal, pendiente de la respuesta a P-01:
  ¿con cuántas unidades se considera que un producto está por agotarse?
- La base nueva no contiene productos iniciales ni se incluye una pantalla para
  darlos de alta en este alcance.
- El nombre del producto se compara exactamente, sin normalización de espacios
  ni mayúsculas.
- HU-07 (comparar mensualmente las quejas por errores) es opcional; no forma
  parte del alcance de las rutas iniciales.
