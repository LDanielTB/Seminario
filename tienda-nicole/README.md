# Tienda de Nicole

## Qué es

Proyecto local en Python para registrar una venta y descontar unidades del inventario recibido. Actualmente solo está implementada la función `registrar_venta`; no hay interfaz de usuario ni aplicación que se inicie como servicio.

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

## Instalación

Desde la carpeta `tienda-nicole`, crea un entorno virtual e instala las dependencias fijadas:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Ejecución

No existe un comando para iniciar una aplicación: actualmente el proyecto solo ofrece la función `registrar_venta`. Para invocarla desde PowerShell, establece la ruta del código y ejecuta una llamada de ejemplo:

```powershell
$env:PYTHONPATH = "src"
.\.venv\Scripts\python.exe -c "from tienda.ventas import registrar_venta; inventario = {'Cuaderno': 10}; print(registrar_venta(inventario, 'Cuaderno', 4)); print(inventario)"
```

La salida muestra el stock restante (`6`) y el inventario actualizado (`{'Cuaderno': 6}`).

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
│       └── ventas.py
├── tests/
│   └── test_ventas.py
├── .env.example
├── .gitignore
├── bitacora_ia.md
├── pyproject.toml
├── pytest.ini
├── README.md
└── requirements.txt
```

## Uso de IA

La bitácora [bitacora_ia.md](./bitacora_ia.md) registra el uso de IA, las decisiones tomadas y las verificaciones realizadas durante el desarrollo.

## Autor y licencia

- **Autor:** Luis Daniel Tovar Beltran
- **Licencia:** [pendiente]
