# Revisión final de calidad y seguridad

- **Fecha:** 2026-11-26
- **Rama:** `proyecto-final`
- **Alcance:** código nuevo de la aplicación Flask/SQLite, pruebas web, configuración y dependencias.
- **Modelo de formato:** [revision_seguridad.md](../revision_seguridad.md), consultado sin modificarlo.

## 1. Herramientas y criterios

- Python 3.12.10, pytest 9.2.0 y Ruff 0.17.5.
- `pytest -q`: **116 passed**.
- `ruff check .`: **All checks passed!**
- `ruff check --select E,F,B,S .`: **All checks passed!**
- `pip-audit -r requirements.txt`: **No known vulnerabilities found**, después de actualizar Flask a 3.1.3.
- Verificación AST de docstrings: todas las funciones públicas nuevas contienen secciones `Args`, `Returns` y `Raises`.
- Las mutaciones temporales se restauraron individualmente con `git restore`. Al terminar, los únicos cambios pendientes son el `README.md` protegido, preexistente y no modificado por esta revisión.

## 2. Hallazgos

| Id | Archivo y línea | Problema | Categoría | Severidad | Corrección | Commit |
|---|---|---|---|---|---|---|
| 1 | `requirements.txt:1` | Flask 3.1.2 estaba afectado por PYSEC-2026-2151 / CVE-2026-27205 (CVSS 4.3, media). El riesgo descrito depende de un proxy de caché y de un patrón particular de acceso a la sesión; la aplicación es local y usa `session.get` para leer valores y guardar el token. | Dependencias / exposición de caché | Media | Con autorización, se actualizó el pin a Flask 3.1.3. `pip-audit` posterior no encontró vulnerabilidades. [Aviso OSV](https://osv.dev/vulnerability/PYSEC-2026-2151). | `c5c26e2` |
| 2 | `src/tienda/quejas.py:87-91` | `rango_mes("9999-12")` desbordaba al calcular el límite exclusivo del año 10000 y propagaba el mensaje genérico de `date` al llamador. La ruta ya convertía ese `ValueError` en una respuesta 400. | Robustez / límite de calendario | Baja | Se normalizó el error a `ValueError("mes inválido")`, se documentó el límite y se añadió una prueba de regresión. | `be6b450` |

No se confirmaron otros hallazgos en el alcance revisado.

## 3. Revisión por criterio

| Criterio | Resultado |
|---|---|
| Corrección y pruebas | La suite completa queda en 116 pruebas aprobadas. Se añadió cobertura para el desbordamiento de `9999-12`; no se modificaron pruebas protegidas. |
| Diseño y legibilidad | El commit `9bf330c` centralizó la validación CSRF compartida. `ed95bed` completó docstrings Google de las funciones públicas nuevas. |
| Inyección SQL | Sin hallazgo. Las consultas de datos usan SQL fijo y pasan los datos como parámetros; las pruebas cubren nombres y descripciones con intentos de inyección. |
| XSS | Sin hallazgo. Las plantillas usan el escape automático de Jinja2 y las pruebas confirman que etiquetas HTML ingresadas como nombres se muestran escapadas. |
| CSRF | Sin hallazgo. El token se genera con `secrets`, se guarda en la sesión y se compara con `secrets.compare_digest`; los POST sin token se rechazan con 400. |
| Bind y modo debug | Sin hallazgo. El punto de entrada usa `127.0.0.1` y `debug=False`; una prueba verifica ambas opciones. |
| Secretos e historial | No se encontraron patrones comunes de claves privadas, access keys de AWS, tokens `gh[pousr]_`/Slack `xox...`, archivos `.env` o bases `.db` en el historial local inspeccionado. Los resultados de búsqueda de `SECRET_KEY` correspondían a lectura de variable de entorno o ejemplos documentales, no a una clave real. `.gitignore` excluye `.env` y `*.db`; `.env.example` deja `SECRET_KEY` vacío. Esta comprobación no permite determinar exposiciones fuera del repositorio ni confirmar rotaciones. |
| Contraseñas | No aplica: la aplicación no tiene cuentas ni almacena contraseñas. |
| Control de acceso | No aplica al alcance local actual: no existen usuarios ni roles y el servidor se enlaza solo a localhost. Autenticación y autorización para un despliegue en red quedan fuera de alcance. |
| Dependencias | Se corrigió el único aviso de `pip-audit` elevando Flask de 3.1.2 a 3.1.3; las dependencias directas siguen fijadas en `requirements.txt`. |

## 4. Pruebas de mutación

Cada mutación se ejecutó por separado con `pytest -q`, sin commit, y luego se restauró. Los nombres entre corchetes son los identificadores parametrizados mostrados por pytest.

| # | Cambio temporal | Resultado de `pytest -q` | Pruebas que fallaron |
|---|---|---|---|
| 1 | `src/tienda/ventas.py:48`, `>` por `>=` | 9 failed, 107 passed | `tests/test_ventas.py::test_venta_de_todo_el_stock_deja_cero`; `tests/test_ventas.py::test_venta_de_una_unidad_con_stock_de_una_deja_cero`; `tests/test_ventas_casos.py::test_venta_de_producto_con_stock_uno_deja_cero`; `tests/web/test_db.py::test_registrar_venta_db_persiste_el_stock_restante[Pan-5-5-0]`; `tests/web/test_db.py::test_registrar_venta_db_persiste_el_stock_restante[Leche-1-1-0]`; `tests/web/test_routes.py::test_post_venta_valida_muestra_y_guarda_el_restante[Pan-5-5-0]`; `tests/web/test_routes.py::test_post_venta_valida_muestra_y_guarda_el_restante[Leche-1-1-0]`; `tests/web/test_security.py::test_nombres_legitimos_se_tratan_como_datos[\xd1ame-1-1-0]`; `tests/web/test_security.py::test_nombres_legitimos_se_tratan_como_datos[Pan-5-5-0]`. |
| 2 | `src/tienda/reglas.py:37`, `<=` por `<` | 4 failed, 112 passed | `tests/test_app.py::test_inventario_muestra_el_estado_de_stock`; `tests/test_reglas.py::test_estado_stock_clasifica_particiones_y_limites[ultimo-por-pedir]`; `tests/test_reglas.py::test_estado_stock_clasifica_particiones_y_limites[minimo-valido-uno]`; `tests/web/test_routes.py::test_get_inventario_muestra_estado_de_cada_producto[5-por pedir]`. |
| 3 | `src/tienda/reglas.py:65`, `>=` por `>` | 1 failed, 115 passed | `tests/test_reglas.py::test_calcular_descuento_cubre_decisiones_y_limites[umbral-inclusivo]`. |
| 4 | `src/tienda/reglas.py:5`, descuento 0.05 por 0.5 | 3 failed, 113 passed | `tests/test_reglas.py::test_calcular_descuento_cubre_decisiones_y_limites[umbral-inclusivo]`; `tests/test_reglas.py::test_calcular_descuento_cubre_decisiones_y_limites[sobre-el-umbral]`; `tests/test_reglas.py::test_calcular_descuento_aplica_cinco_por_ciento[r3-descuento-aplicable]`. |
| 5 | `src/tienda/reglas.py:62-69`, devolver siempre 0.0 | 3 failed, 113 passed | `tests/test_reglas.py::test_calcular_descuento_cubre_decisiones_y_limites[umbral-inclusivo]`; `tests/test_reglas.py::test_calcular_descuento_cubre_decisiones_y_limites[sobre-el-umbral]`; `tests/test_reglas.py::test_calcular_descuento_aplica_cinco_por_ciento[r3-descuento-aplicable]`. |

Después de cada restauración, `git status --short --branch` mostró únicamente el `README.md` protegido que ya estaba modificado antes de estas acciones.
