# Tienda de Nicole

## 1. Qué es

Proyecto local en Python para consultar las existencias y registrar ventas en
una tienda de barrio. La aplicación usa Flask, SQLite, Jinja2 y Pico.css; los
datos se guardan en una base SQLite local. El servidor de desarrollo se enlaza
solo a `127.0.0.1`.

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

## 2. Requisitos

- Python 3.12.
- PowerShell en Windows para los comandos de esta guía.
- Flask 3.1.3, pytest 9.2.0, Ruff 0.17.5 y pip-audit 2.10.1, fijados en
  `requirements.txt`.
- SQLite y `secrets` de la biblioteca estándar de Python; Jinja2 viene con Flask.
- No se necesita un servidor externo: la aplicación escucha en `127.0.0.1`.

## 3. Instalación

Una vez que el repositorio esté clonado, abre PowerShell en la carpeta
`tienda-nicole` y ejecuta:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## 4. Ejecución

Desde la carpeta `tienda-nicole`, configura el módulo Python, genera una clave
aleatoria de sesión y carga los productos ficticios:

```powershell
$env:PYTHONPATH = "src"
$env:SECRET_KEY = (.\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(32))")
.\.venv\Scripts\python.exe scripts\cargar_datos_demo.py
```

El script carga o actualiza 12 productos sintéticos. Después inicia el servidor:

```powershell
.\.venv\Scripts\python.exe -m tienda.app
```

Abre `http://127.0.0.1:5000/` para consultar el inventario, `http://127.0.0.1:5000/venta`
para registrar ventas y `http://127.0.0.1:5000/quejas` para registrar y comparar
quejas por mes. La base predeterminada es `data/tienda.db`; se crea si no existe.
`TIENDA_DB` permite elegir otra ruta. Si no defines `SECRET_KEY`, la aplicación
genera una clave aleatoria de ejecución y avisa que las sesiones vencerán al
reiniciar.

Detén el servidor con Ctrl+C en la terminal donde se está ejecutando.

## 5. Pruebas

Desde `tienda-nicole`, ejecuta:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

## 6. Estructura del proyecto

```text
tienda-nicole/
├── src/tienda/
│   ├── app.py
│   ├── db.py
│   ├── quejas.py
│   ├── reglas.py
│   └── ventas.py
├── templates/
│   ├── base.html
│   ├── inventario.html
│   ├── quejas.html
│   └── venta.html
├── static/css/pico.min.css
├── scripts/cargar_datos_demo.py
├── tests/
│   ├── test_app.py
│   ├── test_reglas.py
│   ├── test_ventas.py
│   ├── test_ventas_casos.py
│   └── web/
├── docs/
├── requirements.txt
└── README.md
```

## 7. Uso de IA

La bitácora [bitacora_ia.md](./bitacora_ia.md) registra el uso de IA, las
decisiones tomadas y las verificaciones realizadas durante el desarrollo.

## 8. Autor y licencia

- **Autor:** Luis Daniel Tovar Beltran
- **Licencia:** [pendiente]
