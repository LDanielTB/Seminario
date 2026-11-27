# Preguntas de ensayo para la sustentación

Estudia cada pregunta localizando el archivo y las líneas indicadas. **No están escritas las respuestas**: encuéntralas tú en el código y en la bitácora.

---

## Bloque 1 — Código y contratos

**P-01.** Abre `src/tienda/ventas.py` y explica línea a línea qué hace `_es_entero_estricto`. ¿Por qué no se usa `isinstance`?
> Archivo: [`src/tienda/ventas.py`](../../src/tienda/ventas.py) — líneas 5–15

**P-02.** Abre `src/tienda/ventas.py`. El orden de las tres validaciones en `registrar_venta` (líneas 67–70) no es al azar. ¿Por qué se valida la cantidad antes de acceder al inventario? ¿Qué pasaría si se invirtiera el orden?
> Archivo: [`src/tienda/ventas.py`](../../src/tienda/ventas.py) — líneas 67–74

**P-03.** Abre `src/tienda/reglas.py` línea 37. ¿Por qué se usa `<=` y no `<`? Muestra la prueba que fallaría si cambiaras `<=` por `<`.
> Archivos: [`src/tienda/reglas.py`](../../src/tienda/reglas.py) L37 · [`tests/test_reglas.py`](../../tests/test_reglas.py) (prueba `test_estado_stock_clasifica_particiones_y_limites`, caso `ultimo-por-pedir`)

**P-04.** Abre `src/tienda/db.py`. ¿Qué evita que una venta deje el stock en negativo a nivel de base de datos, además de la validación en Python?
> Archivo: [`src/tienda/db.py`](../../src/tienda/db.py) — busca `CHECK (stock >= 0)` y el bloque de transacción en `registrar_venta_db`

**P-05.** Abre `src/tienda/app.py`. ¿Dónde se genera y dónde se valida el token CSRF? ¿Qué respuesta HTTP devuelve la ruta si el token es incorrecto o está ausente?
> Archivo: [`src/tienda/app.py`](../../src/tienda/app.py) — busca `_obtener_token_csrf` y `secrets.compare_digest` · [`docs/diseno.md`](../diseno.md) sección 3

---

## Bloque 2 — Pruebas y verificación

**P-06.** Abre `tests/test_ventas.py`, línea 56. ¿Qué verifica exactamente `test_venta_mayor_al_stock_se_rechaza`? ¿Qué dos cosas comprueba el `assert` del final, y por qué son necesarias las dos?
> Archivo: [`tests/test_ventas.py`](../../tests/test_ventas.py) — líneas 56–61

**P-07.** La suite tiene 116 pruebas. Abre `docs/plan_de_pruebas.md` y explica qué niveles cubre cada archivo. ¿Por qué hay pruebas en `tests/web/` separadas de las de `tests/`?
> Archivo: [`docs/plan_de_pruebas.md`](../plan_de_pruebas.md) — tabla de conteo

**P-08.** Abre `tests/web/test_security.py`. ¿Qué intenta inyectar la prueba de SQL y cómo verifica que falló el intento? ¿Qué mecanismo en `db.py` lo evita?
> Archivos: [`tests/web/test_security.py`](../../tests/web/test_security.py) · [`src/tienda/db.py`](../../src/tienda/db.py)

**P-09.** ¿Qué es una prueba de mutación? Muestra en `docs/revision_seguridad_final.md` la tabla de mutaciones y explica qué prueba detectó la mutación número 1.
> Archivo: [`docs/revision_seguridad_final.md`](../revision_seguridad_final.md) — sección 4, tabla de mutaciones

**P-10.** Abre `tests/conftest.py`. ¿Por qué hay un producto con stock 0 y uno con stock 1 en el fixture? ¿Qué casos de prueba los usan?
> Archivos: [`tests/conftest.py`](../../tests/conftest.py) L7–19 · [`tests/test_ventas_casos.py`](../../tests/test_ventas_casos.py)

---

## Bloque 3 — Uso de IA y verificación

**P-11.** Qué te habría pasado si aceptabas la primera respuesta de Copilot para `registrar_venta` sin correrla contra las pruebas? Muestra en la bitácora la entrada donde quedó registrado ese error.
> Archivo: [`bitacora_ia.md`](../../bitacora_ia.md) — entradas 2 y 4 (líneas 32–74)

**P-12.** En la entrada 12 de la bitácora pediste que Copilot **no abriera `src/`** al generar las pruebas. ¿Por qué? ¿Qué riesgo evita esa restricción?
> Archivo: [`bitacora_ia.md`](../../bitacora_ia.md) — entrada 13 (líneas 246–258) · [`registro_pruebas.md`](../../registro_pruebas.md)

**P-13.** Abre la bitácora, entrada 14. ¿Qué faltó en la primera respuesta de Copilot y cómo lo detectaste? ¿Fue la IA o fuiste tú quien encontró el problema?
> Archivo: [`bitacora_ia.md`](../../bitacora_ia.md) — líneas 260–272

**P-14.** Si mañana la IA dejara de existir, ¿podrías mantener este código? Señala en el README y en `docs/` los documentos que permiten entender y modificar el sistema sin asistencia de IA.
> Archivos: [`README.md`](../../README.md) · [`docs/diseno.md`](../diseno.md) · [`docs/plan_de_pruebas.md`](../plan_de_pruebas.md) · [`docs/adr-001-stack.md`](../adr-001-stack.md)

**P-15.** Abre la bitácora, resumen de la semana 7 (línea 288). ¿Cuántas sugerencias de Copilot aceptaste sin cambios y cuántas modificaste? ¿Qué dice eso sobre cómo usaste la herramienta?
> Archivo: [`bitacora_ia.md`](../../bitacora_ia.md) — líneas 288–294

---

## Bloque 4 — Ética, privacidad y decisiones legales

**P-16.** ¿Qué dato personal maneja tu sistema? Abre `docs/diseno.md`, sección «Tabla quejas», y lee el campo `descripcion`. ¿Podría guardar datos personales? ¿Qué dice la Ley 1581 de 2012 al respecto?
> Archivo: [`docs/diseno.md`](../diseno.md) — líneas 31–44 (tabla `quejas`) · [`informe_final.md`](../../informe_final.md) sección 6

**P-17.** Abre `.gitignore`. ¿Qué archivos excluye y por qué es importante que `.env` y `*.db` no estén versionados? ¿Qué contiene `.env.example`?
> Archivos: [`.gitignore`](../../.gitignore) · [`.env.example`](../../.env.example)

**P-18.** `STOCK_MINIMO = 5` aparece en `docs/adr-001-stack.md` y en `docs/diseno.md` como supuesto temporal. ¿Qué decisión ética o de negocio implica fijar ese valor sin validarlo con Nicole? ¿Qué consecuencia tiene para productos de alta o baja rotación?
> Archivos: [`docs/adr-001-stack.md`](../adr-001-stack.md) L46 · [`docs/diseno.md`](../diseno.md) L490–492 · [`informe_final.md`](../../informe_final.md) sección 6 (sesgo)

**P-19.** Abre `docs/revision_seguridad_final.md`, hallazgo 1. ¿Qué CVE afectaba a Flask 3.1.2? ¿En qué condiciones era explotable y por qué el riesgo era menor en esta aplicación? ¿Cómo se corrigió?
> Archivo: [`docs/revision_seguridad_final.md`](../revision_seguridad_final.md) — líneas 20–23 · commit `c5c26e2`

**P-20.** Abre `src/tienda/quejas.py`. Si un usuario envía una descripción de queja que contiene `<script>alert(1)</script>`, ¿qué impide que ese script se ejecute en el navegador? ¿Dónde ocurre esa protección, en Python o en la plantilla?
> Archivos: [`src/tienda/quejas.py`](../../src/tienda/quejas.py) · [`templates/quejas.html`](../../templates/quejas.html) · [`docs/revision_seguridad_final.md`](../revision_seguridad_final.md) fila XSS
