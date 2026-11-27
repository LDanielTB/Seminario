# Plan de pruebas

## Alcance y estrategia

La suite comprueba las reglas de negocio, la persistencia SQLite, las rutas
Flask y algunos casos de abuso. Los casos de `registrar_venta`,
`estado_stock` y `calcular_descuento` se especifican en el
[registro de pruebas](../registro_pruebas.md). Ese registro es evidencia de la
versión anterior del proyecto; las pruebas web nuevas están en `tests/web/`.

| Nivel o área | Archivos de prueba | Qué comprueba |
|---|---|---|
| Unidad: ventas y reglas | [test_ventas.py](../tests/test_ventas.py), [test_ventas_casos.py](../tests/test_ventas_casos.py), [test_reglas.py](../tests/test_reglas.py) | Descuento de inventario, validación de cantidades, clasificación de stock y cálculo de descuentos. |
| Aplicación | [test_app.py](../tests/test_app.py) | Inventario presentado por la app y restricciones visibles de la base de datos. |
| Capa de datos | [test_db.py](../tests/web/test_db.py) | Creación y consulta de tablas, transacción de venta, rechazos y rollback ante error de escritura. |
| Quejas y límites de calendario | [test_quejas.py](../tests/web/test_quejas.py), [test_quejas_bordes.py](../tests/web/test_quejas_bordes.py) | Validación de fecha y descripción, comparación mensual, CSRF, consulta hostil y límite `9999-12`. |
| Rutas | [test_routes.py](../tests/web/test_routes.py) | Respuestas de inventario y formularios, ventas válidas y rechazadas, cantidades límite e inválidas. |
| Abuso y configuración local | [test_security.py](../tests/web/test_security.py) | Inyección SQL, escape HTML, POST sin token CSRF y enlace del servidor a localhost. |

Las áreas anteriores se solapan: por ejemplo, las pruebas de CSRF y de
inyección de la ruta de quejas también comprueban comportamiento de rutas. La
tabla siguiente cuenta cada prueba una sola vez, por archivo.

## Casos, técnicas y conteo verificado

Se usan particiones de equivalencia para entradas válidas e inválidas, valores
límite para existencias y cantidades, y una tabla de decisión para las reglas
de descuento. Las pruebas parametrizadas de reglas conservan esperados fijos;
los casos decimales usan tolerancia cuando corresponde. La referencia de esas
técnicas para las reglas está en el [registro de pruebas](../registro_pruebas.md).

Conteo obtenido con `pytest --collect-only -q` desde `tienda-nicole`, con
`PYTHONPATH=src`:

| Archivo | Pruebas recolectadas |
|---|---:|
| [tests/test_app.py](../tests/test_app.py) | 8 |
| [tests/test_reglas.py](../tests/test_reglas.py) | 33 |
| [tests/test_ventas.py](../tests/test_ventas.py) | 11 |
| [tests/test_ventas_casos.py](../tests/test_ventas_casos.py) | 6 |
| [tests/web/test_db.py](../tests/web/test_db.py) | 12 |
| [tests/web/test_quejas.py](../tests/web/test_quejas.py) | 17 |
| [tests/web/test_quejas_bordes.py](../tests/web/test_quejas_bordes.py) | 1 |
| [tests/web/test_routes.py](../tests/web/test_routes.py) | 18 |
| [tests/web/test_security.py](../tests/web/test_security.py) | 10 |
| **Total** | **116** |

El conteo es el resultado real de la recolección en esta revisión; cambia si
cambian las pruebas. No se midió cobertura porcentual y este plan no afirma un
porcentaje.

## Herramientas y ejecución en PowerShell

Desde la carpeta `tienda-nicole`, con las dependencias instaladas:

```powershell
$env:PYTHONPATH = "src"
.\.venv\Scripts\python.exe -m pytest --collect-only -q
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\pip-audit.exe -r requirements.txt
```

- `pytest --collect-only -q` lista los casos y permite verificar el conteo.
- `pytest -q` ejecuta la suite.
- `ruff check .` revisa el estilo y errores estáticos con la configuración de
  [pyproject.toml](../pyproject.toml).
- `pip-audit -r requirements.txt` busca vulnerabilidades conocidas en los
  paquetes fijados en [requirements.txt](../requirements.txt).

Resultados reales de esta fase: `pytest --collect-only -q` recolectó 116
pruebas; `pytest -q` pasó 116; Ruff informó `All checks passed!`; y
`pip-audit -r requirements.txt` informó `No known vulnerabilities found`.

## Integración continua

No hay un workflow versionado bajo `.github/workflows/`; por tanto, estas
comprobaciones se ejecutan manualmente y no existe un resultado de pipeline que
pueda declararse verde. La ausencia del pipeline también está registrada en el
[índice de evidencias](./indice_evidencias.md).

## Trazabilidad

Las pruebas de datos y rutas web se añadieron en `7ce82c9`; las de quejas, en
`e1d9c61`. La [bitácora](../bitacora_ia.md), entradas 12–15, documenta las
pruebas de reglas de la versión anterior, no la suite web final.
