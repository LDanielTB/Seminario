# Diseño y contrato de la aplicación local

## 1. Capas y responsabilidades

| Capa | Archivos y módulos | Responsabilidad |
|---|---|---|
| Presentación | `src/tienda/app.py`; `src/tienda/templates/base.html`, `inventario.html` y `venta.html` | Rutas Flask, lectura del formulario, mensajes HTTP y renderizado de HTML con Jinja2. Pico.css da estilo a las páginas. |
| Lógica de negocio | `src/tienda/ventas.py`; `src/tienda/reglas.py` | `registrar_venta` valida cantidad, producto y stock y calcula el stock restante. `estado_stock` clasifica las existencias. `calcular_descuento` conserva su contrato existente, aunque no se usa en estas rutas. |
| Datos | `src/tienda/db.py`; SQLite | Crear la tabla, listar productos y actualizar una venta bajo una transacción. Las consultas reciben sus valores mediante parámetros SQL. |

La capa de presentación llama a la capa de datos; la capa de datos reutiliza
`registrar_venta` en lugar de duplicar sus reglas. No se modifica la firma ni el
comportamiento de `registrar_venta` o de las funciones existentes de
`reglas.py`.

## 2. Esquema de datos

### Tabla obligatoria: `productos`

```sql
CREATE TABLE IF NOT EXISTS productos (
    nombre TEXT NOT NULL UNIQUE,
    stock INTEGER NOT NULL CHECK (stock >= 0)
);
```

El nombre es único y obligatorio; el stock es obligatorio y no puede ser
negativo. La base recién creada queda vacía. El alta de productos está fuera de
las rutas de este contrato.

### Tabla `quejas` (HU-07)

```sql
CREATE TABLE IF NOT EXISTS quejas (
    id INTEGER PRIMARY KEY,
    fecha TEXT NOT NULL,
    descripcion TEXT NOT NULL CHECK (length(trim(descripcion)) > 0)
);
```

`fecha` se valida como fecha calendario ISO `AAAA-MM-DD`; `descripcion` se
recorta en los extremos y no puede quedar vacía. El informe compara los conteos
de dos meses completos, desde el primer día del mes hasta el primer día del
siguiente mes (límite final exclusivo). No se guardan datos personales.

## 3. Rutas HTTP

| Método y ruta | Recibe | Respuesta |
|---|---|---|
| `GET /` | Ningún dato del usuario. | HTML con producto, unidades disponibles y clasificación `agotado`, `por pedir` o `suficiente`, calculada con `estado_stock(stock, STOCK_MINIMO)`. Si no hay productos, informa que el inventario está vacío. Éxito: HTTP 200. |
| `GET /venta` | Ningún dato del usuario. | HTML del formulario con el listado de productos. Éxito: HTTP 200. |
| `POST /venta` | Campos `producto`, `cantidad` (texto) y `csrf_token`. | HTML con mensaje de éxito y stock restante (HTTP 200), o el motivo del rechazo. Token ausente/incorrecto, cantidad inválida o stock insuficiente: HTTP 400. Producto inexistente: HTTP 404. El stock no cambia ante rechazo. |
| `GET /quejas` | Parámetros de consulta opcionales `mes_inicial` y `mes_final`, formato `AAAA-MM`. | HTML con formulario para registrar una queja y, si ambos meses son válidos, el informe comparativo. Éxito: HTTP 200. Parámetros inválidos o rango invertido: HTTP 400. |
| `POST /quejas` | Campos `fecha`, `descripcion` y `csrf_token`. | Registra la queja y muestra confirmación (HTTP 200); token, fecha o descripción inválidos: HTTP 400. |

El token CSRF se genera con `secrets`, se guarda en la sesión firmada por Flask y
se compara con el valor del formulario antes de procesar la venta. El método
`POST` recibe valores de formulario, no una cadena SQL. Las consultas deben
parametrizar producto, stock y cualquier otro valor. Jinja2 escapa los valores
insertados en las plantillas.

El formulario de quejas usa el mismo token de sesión. El informe no mezcla los
meses: cuenta la fecha de cada queja dentro de cada mes y compara las cantidades
resultantes.

## 4. Conversión de cantidad enviada por formulario

El campo `cantidad` se recibe como texto. El contrato de presentación acepta
únicamente una secuencia no vacía de dígitos ASCII (`0` a `9`), sin signo,
espacios, separador decimal ni texto adicional. Se convierte a `int` solo
después de validar esa forma.

- Vacío, signo (`+2`, `-2`), decimal (`2.5`), espacios (` 2 `) o texto no
  numérico producen el mensaje `cantidad inválida` y no llaman a la capa de
  datos.
- `"0"` es una representación válida de entero, pero se pasa como `0` a
  `registrar_venta`; la función existente lo rechaza con
  `ValueError("cantidad inválida")`.
- Una cantidad positiva convertida se entrega sin alteraciones a
  `registrar_venta_db`, que la pasa a `registrar_venta`.

La implementación convierte el texto en `parsear_cantidad` y pasa el entero
resultante a la función existente de ventas.

## 5. Contratos de funciones nuevas

Los contratos de esta sección describen el comportamiento esperado. La función
`parsear_cantidad` es propuesta para centralizar la validación léxica de la
entrada del formulario y todavía debe implementarse con pruebas primero.

### `create_app`

**Firma:** `create_app(ruta_db: str | Path | None = None) -> Flask`

- **Recibe:** ruta opcional del archivo SQLite. Si no se entrega, usa
  `TIENDA_DB`; si no está definida, usa `data/tienda.db` bajo la carpeta del
  proyecto.
- **Devuelve:** aplicación Flask lista, con la tabla `productos` inicializada.
- **Errores:** propaga errores de sistema de archivos o `sqlite3.Error` si no se
  puede crear o abrir la base.
- **Supuestos:** `SECRET_KEY` se obtiene del entorno; si falta, se genera una
  clave aleatoria de ejecución y se registra un aviso. No se codifica una
  clave. Al iniciar el servidor, el host es `127.0.0.1` y debug está apagado.
- **Casos límite:** una base inexistente se crea; una base existente conserva
  sus productos; un directorio de base inexistente se crea.
- **Ejemplos:**
  1. Entrada `create_app(Path("instance/tienda.db"))` → aplicación con la base
     indicada inicializada.
  2. Entrada `create_app(None)` con `TIENDA_DB=datos/local.db` → aplicación
     configurada para `datos/local.db`.
  3. Entrada `create_app(None)` sin `TIENDA_DB` → aplicación con el archivo
     local predeterminado.

### `_resolver_ruta_db`

**Firma:** `_resolver_ruta_db(ruta_db: str | Path | None) -> Path`

- **Recibe:** ruta opcional explícita.
- **Devuelve:** ruta absoluta; usa `TIENDA_DB` si no se entrega argumento y, en
  su ausencia, `data/tienda.db` bajo el proyecto.
- **Errores:** propaga los errores de conversión de una ruta inválida.
- **Supuestos:** las rutas relativas se resuelven desde la carpeta del proyecto.
- **Casos límite:** una ruta absoluta se conserva; una variable vacía usa el
  valor predeterminado; una ruta relativa se une a la carpeta del proyecto.
- **Ejemplos:**
  1. `Path("data/demo.db")` → ruta absoluta de `data/demo.db` en el proyecto.
  2. Sin argumento y `TIENDA_DB=C:/datos/tienda.db` → `C:/datos/tienda.db`.
  3. Sin argumento ni `TIENDA_DB` → ruta absoluta de `data/tienda.db`.

### `_crear_app_secret_key`

**Firma:** `_crear_app_secret_key() -> str`

- **Recibe:** nada; consulta la variable de entorno `SECRET_KEY`.
- **Devuelve:** el secreto configurado o una cadena aleatoria generada con
  `secrets`.
- **Errores:** la generación aleatoria no usa una respuesta fija si falta la
  variable; errores del sistema de aleatoriedad se propagan.
- **Supuestos:** se registra un aviso cuando el secreto se genera para la
  ejecución; las sesiones firmadas dejan de ser válidas tras reiniciar.
- **Casos límite:** una variable vacía se trata como ausente; una variable
  definida se utiliza literalmente; cada generación sin variable puede cambiar.
- **Ejemplos:**
  1. `SECRET_KEY=secreto-configurado` → devuelve ese valor.
  2. `SECRET_KEY=""` → devuelve un secreto aleatorio y registra un aviso.
  3. Sin `SECRET_KEY` → devuelve un secreto aleatorio y registra un aviso.

### `_obtener_token_csrf`

**Firma:** `_obtener_token_csrf() -> str`

- **Recibe:** nada; consulta la sesión Flask activa.
- **Devuelve:** token CSRF existente o un token creado con `secrets` y guardado
  en la sesión.
- **Errores:** fuera de un contexto de solicitud Flask no existe sesión y se
  propaga el error de contexto.
- **Supuestos:** la sesión se firma con la `SECRET_KEY` de la aplicación.
- **Casos límite:** una sesión con token conserva el mismo token; una sesión
  nueva recibe token impredecible; no se usa un token constante compartido.
- **Ejemplos:**
  1. Sesión vacía → genera y guarda una cadena de token.
  2. Sesión que ya contiene el token `"abc"` → devuelve `"abc"`.
  3. Solicitud posterior con la misma sesión → devuelve el token guardado.

### `_conectar`

**Firma:** `_conectar(ruta_db: str | Path) -> sqlite3.Connection`

- **Recibe:** ruta de un archivo SQLite.
- **Devuelve:** conexión abierta a ese archivo.
- **Errores:** propaga errores del sistema de archivos o de SQLite.
- **Supuestos:** la carpeta padre puede crearse y el proceso tiene permiso de
  escritura.
- **Casos límite:** si la carpeta padre ya existe no se altera; si no existe se
  crea; una ruta no escribible falla explícitamente.
- **Ejemplos:**
  1. `Path("instance/tienda.db")` con `instance/` existente → conexión abierta.
  2. `Path("datos/nuevo/tienda.db")` con `datos/nuevo/` ausente → crea las
     carpetas y devuelve conexión.
  3. Ruta bajo un directorio sin permiso de escritura → propaga el error, no
     devuelve una conexión ficticia.

### `inicializar_db`

**Firma:** `inicializar_db(ruta_db: str | Path) -> None`

- **Recibe:** ruta de la base local.
- **Devuelve:** `None`; deja creada la tabla `productos` si faltaba.
- **Errores:** propaga errores del sistema de archivos y `sqlite3.Error`.
- **Supuestos:** usa el esquema de productos definido en la sección 2; no carga
  productos de ejemplo ni reemplaza datos existentes.
- **Casos límite:** es repetible; no borra filas; una definición incompatible
  de tabla existente produce error al operar, no se oculta.
- **Ejemplos:**
  1. Base nueva → crea `productos` vacía.
  2. Tabla ya creada con productos → termina sin alterar las filas.
  3. Ruta inválida o sin permisos → propaga el error de creación/conexión.

### `listar_productos`

**Firma:** `listar_productos(ruta_db: str | Path) -> list[tuple[str, int]]`

- **Recibe:** ruta de la base.
- **Devuelve:** lista ordenada por nombre, cada elemento `(nombre, stock)`.
- **Errores:** propaga `sqlite3.Error` si falla la lectura.
- **Supuestos:** cada fila satisface el esquema de la tabla `productos`.
- **Casos límite:** base sin productos devuelve lista vacía; stock `0` se incluye;
  no se transforma el nombre del producto.
- **Ejemplos:**
  1. Tabla vacía → `[]`.
  2. Filas `("Arroz", 8)` y `("Pan", 0)` → `[("Arroz", 8), ("Pan", 0)]`.
  3. Una fila `("Ñame", 4)` → incluye `("Ñame", 4)` sin perder la tilde o ñ.

### `registrar_venta_db`

**Firma:**
`registrar_venta_db(ruta_db: str | Path, producto: str, cantidad: int) -> int`

- **Recibe:** ruta SQLite, nombre exacto de producto y cantidad entera.
- **Devuelve:** stock restante persistido si la venta se completa.
- **Errores:** `ValueError("cantidad inválida")` si la cantidad no cumple el
  contrato de negocio; `KeyError` si el producto no existe; 
  `ValueError("stock insuficiente")` si supera el stock; `sqlite3.Error` si falla
  la operación de base de datos.
- **Supuestos:** conserva el orden de validación de `registrar_venta`: cantidad,
  producto y luego stock. La transacción se confirma solo si venta y escritura
  terminan correctamente.
- **Casos límite:** vender todo el stock deja cero; cero unidades se rechaza; en
  cualquier error el stock persistido queda igual que antes.
- **Ejemplos:**
  1. Stock `8`, producto `"Arroz"`, cantidad `3` → devuelve `5` y guarda `5`.
  2. Stock `3`, producto `"Pan"`, cantidad `3` → devuelve `0` y guarda `0`.
  3. Stock `8`, producto `"Arroz"`, cantidad `9` →
     `ValueError("stock insuficiente")`; conserva `8`.

### `parsear_cantidad` (propuesta)

**Firma:** `parsear_cantidad(cantidad_texto: str) -> int`

- **Recibe:** el valor de texto del campo `cantidad`.
- **Devuelve:** entero si el texto contiene solo dígitos ASCII.
- **Errores:** `ValueError("cantidad inválida")` para texto vacío, signo,
  espacios, decimales, dígitos no ASCII o caracteres no numéricos.
- **Supuestos:** no decide si cero es cantidad vendible; cero se entrega a
  `registrar_venta`, que conserva la regla existente.
- **Casos límite:** ceros a la izquierda representan el mismo entero; `"0"`
  devuelve `0`; texto vacío no se convierte.
- **Ejemplos:**
  1. `"12"` → `12`.
  2. `"0"` → `0`, luego la regla de ventas lo rechaza.
  3. `""`, `"+2"`, `"-2"`, `"2.5"` o `" 2 "` →
     `ValueError("cantidad inválida")`.

### `inventario` (vista de `GET /`)

**Firma interna:** `inventario() -> str`

- **Recibe:** ninguna entrada de usuario.
- **Devuelve:** HTML de existencias y estado de cada producto.
- **Errores:** propaga errores de lectura de la base; no inventa existencias si
  la base falla.
- **Supuestos:** clasifica con `estado_stock(stock, STOCK_MINIMO)`.
- **Casos límite:** inventario vacío muestra el mensaje de lista vacía; stock
  `0` se clasifica como agotado; stock `5` se clasifica por pedir bajo el
  supuesto actual.
- **Ejemplos:**
  1. Ninguna fila → HTML sin filas y aviso de inventario vacío.
  2. `("Arroz", 0)` → HTML con Arroz, cero y `agotado`.
  3. `("Arroz", 5)` → HTML con Arroz, cinco y `por pedir`.

### `formulario_venta` (vista de `GET /venta`)

**Firma interna:** `formulario_venta() -> str`

- **Recibe:** ninguna entrada de usuario.
- **Devuelve:** HTML del formulario y opciones de producto disponibles.
- **Errores:** propaga errores de lectura de la base.
- **Supuestos:** el formulario usa `POST /venta`; no crea productos.
- **Casos límite:** con base vacía, muestra el formulario sin opciones de
  producto.
- **Ejemplos:**
  1. Base vacía → formulario con selector sin productos.
  2. Una fila `("Arroz", 8)` → opción Arroz con ocho unidades disponibles.
  3. Producto `"Ñame"` → opción conserva correctamente la ñ.

### `registrar_venta` (vista de `POST /venta`)

**Firma interna:** `registrar_venta() -> tuple[str, int]`

- **Recibe:** campos de formulario `producto`, `cantidad` (texto) y
  `csrf_token`.
- **Devuelve:** tupla de HTML y estado HTTP. Venta exitosa: 200; cantidad
  inválida o stock insuficiente: 400; producto inexistente: 404.
- **Errores:** muestra los errores de negocio definidos; fallos inesperados de
  SQLite no se convierten en mensajes de éxito.
- **Supuestos:** valida el token CSRF antes de la venta y convierte cantidad
  mediante `parsear_cantidad`; solo una cantidad válida llega a
  `registrar_venta_db`.
- **Casos límite:** no cambia stock ante errores; una petición fallida no
  detiene el servidor ni impide atender otra petición.
- **Ejemplos:**
  1. `producto=Arroz`, `cantidad=3`, stock `8` → HTML de éxito, stock restante
     `5`, estado HTTP 200.
  2. `producto=Arroz`, `cantidad=0` → mensaje `cantidad inválida`, HTTP 400.
  3. `producto=Desconocido`, `cantidad=1` →
     `producto no encontrado`, HTTP 404.

### `registrar_queja_db`

**Firma:**
`registrar_queja_db(ruta_db: str | Path, fecha: str, descripcion: str) -> int`

- **Recibe:** ruta SQLite, fecha ISO y descripción no vacía.
- **Devuelve:** identificador entero de la queja insertada.
- **Errores:** propaga `sqlite3.Error` si falla la escritura; la validación del
  formato se realiza antes de llamar a esta función.
- **Supuestos:** descripción ya recortada; el texto se inserta con parámetros.
- **Casos límite:** una descripción formada solo por espacios se rechaza antes
  de persistir; cada inserción genera un id; la fecha determina el mes del
  informe.
- **Ejemplos:**
  1. `("2026-01-15", "Faltaban hojas")` → id nuevo y fila persistida.
  2. `("2026-04-30", "Demora al registrar")` → id nuevo y fila de abril.
  3. `("2026-02-01", "O'Río")` → descripción almacenada literalmente, sin
     alterar la consulta SQL.

### `contar_quejas_mes`

**Firma:** `contar_quejas_mes(ruta_db: str | Path, mes: str) -> int`

- **Recibe:** ruta SQLite y mes calendario en formato `AAAA-MM`.
- **Devuelve:** número de quejas cuya fecha cae dentro de ese mes.
- **Errores:** `ValueError` si el mes no existe o no tiene formato válido;
  propaga `sqlite3.Error` si falla la consulta.
- **Supuestos:** las fechas guardadas son fechas ISO válidas; el conteo usa
  inicio del mes incluido y comienzo del mes siguiente excluido.
- **Casos límite:** mes sin registros devuelve `0`; diciembre incluye sus días
  hasta el 31 sin contar enero siguiente; el día final del mes se incluye.
- **Ejemplos:**
  1. Tres filas en enero de 2026 → `contar_quejas_mes(..., "2026-01")` devuelve
     `3`.
  2. Ninguna fila en abril → devuelve `0`.
  3. Una fila el 30 de abril y otra el 1 de mayo → abril devuelve `1`.

### `comparar_quejas`

**Firma:**
`comparar_quejas(mes_inicial: str, cantidad_inicial: int, mes_final: str, cantidad_final: int) -> str`

- **Recibe:** etiquetas de los meses y sus conteos, con meses ordenados
  cronológicamente y cantidades enteras no negativas.
- **Devuelve:** mensaje exacto de meta cumplida si
  `cantidad_final * 2 <= cantidad_inicial`; en otro caso, mensaje de meta no
  cumplida.
- **Errores:** `ValueError` si los conteos son negativos o no son enteros, o si
  el mes final precede al inicial.
- **Supuestos:** el mes inicial y el final son los dos periodos que se comparan;
  no se agregan meses intermedios al cálculo.
- **Casos límite:** con cero quejas iniciales la meta solo se cumple si el mes
  final también tiene cero; de cero a una queja no se cumple.
- **Ejemplos:**
  1. Enero `3`, abril `1` → `meta cumplida: de 3 a 1 queja`.
  2. Enero `3`, abril `2` → `meta no cumplida: de 3 a 2 quejas`.
  3. Enero `0`, abril `0` → `meta cumplida: de 0 a 0 quejas`.
  4. Enero `0`, abril `1` → `meta no cumplida: de 0 a 1 queja`.

### `quejas` (vistas `GET /quejas` y `POST /quejas`)

**Firmas internas:** `mostrar_quejas() -> str`;
`registrar_queja() -> tuple[str, int]`.

- **Recibe:** `GET` acepta `mes_inicial` y `mes_final`; `POST` recibe `fecha`,
  `descripcion` y `csrf_token`.
- **Devuelve:** HTML de formulario e informe; POST confirma registro o devuelve
  error de validación.
- **Errores:** HTTP 400 para mes/rango inválido, token ausente o incorrecto,
  fecha no válida o descripción vacía.
- **Supuestos:** la fecha se presenta en ISO `AAAA-MM-DD`; se guarda la
  descripción recortada; el formulario se protege con el token CSRF de sesión.
- **Casos límite:** meses sin quejas cuentan como cero; febrero respeta el año
  bisiesto; descripción vacía o con espacios no se registra.
- **Ejemplos:**
  1. Enero `3`, abril `1` en GET → HTML con `meta cumplida: de 3 a 1 queja`.
  2. Enero `3`, abril `2` en GET → HTML con `meta no cumplida: de 3 a 2 quejas`.
  3. POST con fecha `2026-02-30` → HTTP 400, ninguna fila insertada.

### `_renderizar_venta`

**Firma:**
`_renderizar_venta(app: Flask, *, mensaje: str | None = None, error: str | None = None, producto_seleccionado: str = "") -> str`

- **Recibe:** aplicación con `DATABASE_PATH`, mensaje opcional, error opcional y
  nombre seleccionado opcional.
- **Devuelve:** HTML del formulario con productos actuales y el mensaje
  correspondiente.
- **Errores:** propaga errores al volver a leer productos.
- **Supuestos:** texto de usuario se representa mediante Jinja2, que escapa
  valores en HTML.
- **Casos límite:** puede mostrar solo mensaje, solo error o ninguno; un nombre
  que no está en la lista no agrega una opción artificial.
- **Ejemplos:**
  1. `mensaje="Venta registrada"` → HTML con mensaje de éxito.
  2. `error="stock insuficiente"` → HTML con el error.
  3. Sin mensaje ni error y producto seleccionado `"Arroz"` → formulario
     conservando la selección si el producto sigue listado.

## 6. Historias de usuario y aceptación

| Historia | Ruta | Criterio de aceptación |
|---|---|---|
| HU-01: registrar una venta con producto y cantidad | `GET /venta`, `POST /venta` | El formulario permite enviar un producto existente y cantidad; con stock suficiente se guarda el nuevo stock y se muestra el restante. |
| HU-02: nunca dejar el stock en negativo | `POST /venta` | Una venta mayor al stock se rechaza; el stock no cambia ni queda negativo. SQLite también impide insertar stock menor que cero. |
| HU-03: rechazar ventas de cero unidades | `POST /venta` | `"0"` llega a `registrar_venta`, que responde `ValueError("cantidad inválida")`; no se modifica el stock. |
| HU-05: consultar cuántas unidades quedan | `GET /` | Se muestra una fila por producto con su cantidad persistida. |
| HU-06: mostrar el motivo de una venta rechazada | `POST /venta` | La respuesta muestra `stock insuficiente`, `cantidad inválida` o `producto no encontrado`, según el error. |
| HU-08: seguir vendiendo si una operación falla | `POST /venta` | Un error se limita a esa petición, se revierte la transacción y una petición posterior válida puede registrarse. |
| HU-10: no cambiar la forma en que la tienda usa el sistema | `GET /venta`, `POST /venta`, `GET /` | El flujo sigue siendo seleccionar producto, indicar cantidad y confirmar; las reglas de `registrar_venta` y los mensajes establecidos se conservan. |

## 7. Supuestos, preguntas y alcance

- **P-01:** ¿con cuántas unidades se considera que un producto está por agotarse?
  Mientras se confirma, `STOCK_MINIMO = 5` es una constante y supuesto
  explícitamente temporal.
- Los nombres se comparan exactamente; no se recortan ni normalizan.
- Un producto debe existir previamente en SQLite. El alta de productos no está
  incluida en las tres rutas actuales.
- La base y la clave de Flask se configuran mediante `TIENDA_DB` y
  `SECRET_KEY`; si no se define esta última se genera una clave aleatoria y se
  avisa. No hay secretos fijos en el código. Debug permanece apagado y el host
  es `127.0.0.1`.
- Los datos y la hoja de estilos Pico.css 2.1.1 permanecen locales; no se
  requieren peticiones a terceros para consultar la aplicación.
- HU-07 compara únicamente los meses inicial y final seleccionados; no calcula
  una serie histórica ni clasifica la causa de cada queja.
- Fuera de alcance: ventas por Internet, cuentas o autenticación de usuarios,
  despliegue en un servidor remoto y administración/alta de productos.
