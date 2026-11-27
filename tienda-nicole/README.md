# Tienda de Nicole

## Qué es

Proyecto en Python para consultar las existencias y registrar ventas desde una interfaz web. La aplicación usa Flask y SQLite.

### Funcionalidad de la semana 5

#### Historia de usuario

**HU-02.** Como empleada del mostrador, quiero registrar una venta que descuente el stock sin dejarlo nunca en negativo para no vender lo que no tengo. *Necesidad de origen: N-02.*

- **Escenario 1: venta con stock suficiente.** Dado que el producto Cuaderno tiene 10 unidades en stock, cuando se registra una venta de 4 unidades, entonces el stock queda en 6.
- **Escenario 2 (error): venta mayor al stock.** Dado que Cuaderno tiene 10 unidades en stock, cuando se registra una venta de 12 unidades, entonces la venta se rechaza y el stock sigue en 10.

> Nota: esta historia viene del documento de requisitos de la semana 3 y se adaptó al cambio de proyecto (de pruebas generadas con IA a la aplicación de la tienda de Nicole).

#### Contrato de la función

Archivo: `src/tienda/ventas.py`

```python
def registrar_venta(inventario: dict[str, int], producto: str, cantidad: int) -> int:
```

**Recibe**

- `inventario`: diccionario que relaciona el nombre de cada producto con sus unidades en stock (enteros mayores o iguales a 0).
- `producto`: nombre del producto vendido.
- `cantidad`: unidades vendidas. Debe ser un entero mayor que 0.

**Devuelve**

- El stock restante del producto después de la venta. Además, actualiza el diccionario `inventario` recibido.

**Errores**

- `ValueError("cantidad inválida")` si `cantidad` no es un entero mayor que 0. Esto incluye 0, negativos, decimales y booleanos.
- `ValueError("stock insuficiente")` si `cantidad` es mayor que el stock del producto.
- `KeyError` si `producto` no existe en el inventario.

**Supuestos**

- El stock de cada producto ya es un entero mayor o igual a 0.
- Los nombres de producto se comparan tal cual, sin cambiar mayúsculas ni espacios.
- La función no guarda en disco ni en base de datos: solo trabaja con el diccionario que recibe.

**Casos límite**

- Vender exactamente todo el stock deja el producto en 0 y es válido.
- Vender 1 unidad de un producto con 1 en stock es válido.
- Vender 0 unidades se rechaza.
- Si hay un error, el inventario queda exactamente igual que antes.

**Ejemplos**

| Inventario inicial | Llamada | Resultado |
|---|---|---|
| `{"Cuaderno": 10}` | `registrar_venta(inv, "Cuaderno", 4)` | Devuelve `6`; el stock de Cuaderno queda en 6 |
| `{"Cuaderno": 10}` | `registrar_venta(inv, "Cuaderno", 10)` | Devuelve `0`; el stock queda en 0 |
| `{"Cuaderno": 10}` | `registrar_venta(inv, "Cuaderno", 12)` | `ValueError("stock insuficiente")`; el stock sigue en 10 |
| `{"Cuaderno": 10}` | `registrar_venta(inv, "Cuaderno", 0)` | `ValueError("cantidad inválida")`; el stock sigue en 10 |
| `{"Cuaderno": 10}` | `registrar_venta(inv, "Lapicero", 1)` | `KeyError` |

## Requisitos

- Python 3.12.
- PowerShell para los comandos de esta guía.
- Flask para la aplicación web; SQLite y Jinja2 vienen con Python y Flask, respectivamente.

## Instalación

Desde la carpeta `tienda-nicole`, crea un entorno virtual e instala las dependencias fijadas:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Ejecución

Desde la carpeta `tienda-nicole`, puedes usar los valores predeterminados y arrancar la aplicación:

```powershell
$env:PYTHONPATH = "src"
.\.venv\Scripts\python.exe -m tienda.app
```

El servidor escucha solo en `127.0.0.1:5000`. Abre `http://127.0.0.1:5000/` para consultar el inventario o `http://127.0.0.1:5000/venta` para registrar una venta. Las existencias se guardan en `instance/tienda.db`; la carpeta se crea al iniciar la aplicación.

Una base nueva empieza sin productos; esta interfaz no incluye una ruta para dar de alta productos.

`DATABASE_PATH` permite elegir otra ruta. `SECRET_KEY` se lee del entorno para configurar Flask. No se carga automáticamente un archivo `.env`; `.env.example` documenta las variables y puedes establecerlas en PowerShell:

```powershell
$env:DATABASE_PATH = "instance\tienda.db"
$env:SECRET_KEY = (.\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(32))")
```

El mínimo de existencias para clasificar el estado está fijado en 5 como supuesto pendiente de validar con el negocio.

## Pruebas

Desde la carpeta `tienda-nicole`, ejecuta:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

## Estructura del proyecto

```text
tienda-nicole/
├── src/
│   └── tienda/
│       ├── __init__.py
│       ├── app.py
│       ├── db.py
│       ├── templates/
│       │   ├── base.html
│       │   ├── inventario.html
│       │   └── venta.html
│       ├── reglas.py
│       └── ventas.py
├── tests/
│   ├── conftest.py
│   ├── test_app.py
│   ├── test_reglas.py
│   ├── test_ventas.py
│   └── test_ventas_casos.py
├── .env.example
├── .gitignore
├── bitacora_ia.md
├── instance/             # Base local ignorada por Git
├── pyproject.toml
├── pytest.ini
├── README.md
└── requirements.txt
```

## Uso de IA

La bitácora [bitacora_ia.md](./bitacora_ia.md) registra el uso de IA, las decisiones tomadas y las verificaciones realizadas durante el desarrollo.

## Autor y licencia

- **Autor:** Luis Daniel Tovar Beltran
- **Licencia:** [pendiente]---------------------------------
