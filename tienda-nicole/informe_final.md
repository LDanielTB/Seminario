# Informe final del proyecto integrador

**Proyecto:** Aplicación web de inventario y ventas de la tienda de Nicole
**Estudiante:** Luis Daniel Tovar Beltran
**Repositorio:** -------------------------------------------------
**Fecha:** 2026-11-27

---

## Sección 1 — Identificación del proyecto

La aplicación web de la **tienda de Nicole** permite consultar existencias y registrar ventas desde un navegador en el equipo local. Está construida con Python 3.12, Flask 3.1.3, SQLite y Jinja2; los estilos se sirven con Pico.css 2.1.1 de forma local. El servidor de desarrollo escucha únicamente en `127.0.0.1`.

El proyecto se organiza en tres capas: presentación (`app.py` y plantillas HTML), lógica de negocio (`ventas.py`, `reglas.py`, `quejas.py`) y datos (`db.py` + SQLite). Las reglas centrales —descontar stock sin dejarlo negativo, clasificar existencias y comparar quejas mensuales— están aisladas en funciones puras y verificadas con pytest.

La carpeta del proyecto es [`tienda-nicole/`](./); la decisión de stack está en [`docs/adr-001-stack.md`](./docs/adr-001-stack.md) (commit `60fd895`); el diseño de capas y los contratos de las funciones están en [`docs/diseno.md`](./docs/diseno.md) (commits `60fd895`, `27d15b8`, `be6b450`).

---

## Sección 2 — Cambio de proyecto respecto a la propuesta

> [!IMPORTANT]
> El proyecto cambió de forma significativa entre el módulo 1 y la entrega final.

La propuesta original del módulo 1 planteaba la generación de pruebas con IA para una API de inventario genérica. El documento de requisitos del módulo 2 y la entrevista asociada recogen ese alcance. Desde la semana 5 el proyecto se adaptó a la **aplicación web de la tienda de Nicole**: Flask, SQLite, rutas HTTP, plantillas HTML y persistencia real.

| Momento | Alcance |
|---|---|
| Módulo 1 (propuesta) | Pruebas generadas con IA para una API de inventario [pendiente: propuesta original no encontrada en el repositorio] |
| Módulo 2 (entrevista / requisitos) | Documento de requisitos basado en la propuesta anterior [pendiente: archivo de entrevista no encontrado en el repositorio] |
| Semana 5 en adelante | Aplicación web local con Flask, SQLite, Jinja2 y Pico.css para la tienda de Nicole |

**Evidencia del cambio:** la nota del [README](./README.md) en la sección «Funcionalidad de la semana 5» dice explícitamente: *«esta historia viene del documento de requisitos de la semana 3 y se adaptó al cambio de proyecto (de pruebas generadas con IA a la aplicación de la tienda de Nicole)»*. El commit `60fd895` introduce la aplicación web completa. La propuesta inicial y el archivo de entrevista no están en el repositorio: véase [`docs/indice_evidencias.md`](./docs/indice_evidencias.md), filas de módulos 1 y 2.

---

## Sección 3 — Uso de IA por fase del proyecto

La bitácora completa está en [`bitacora_ia.md`](./bitacora_ia.md). Las fases corresponden a las semanas del seminario, la herramienta usada en todas fue **GitHub Copilot**.

| Fase | Herramienta | Qué se hizo con IA | Evidencia | Cómo se verificó |
|---|---|---|---|---|
| **Semana 5 — Pruebas primero (HU-02)** | GitHub Copilot | Se pidieron las pruebas antes de la implementación (11 casos de `registrar_venta`). Luego se pidió la implementación; la primera versión aceptaba `True` como cantidad porque en Python `bool` es subclase de `int`. Se pidió refactor extrayendo `_validar_cantidad` y constantes. | [bitácora, entradas 1–4](./bitacora_ia.md#entrada-1) · commits `6b12cfc`, `3e58406`, `d7137de` | `pytest -q` pasó 11 pruebas en cada paso; la prueba de `True` detectó el error antes del refactor. |
| **Semana 6 — Linter, auditoría y docstrings** | GitHub Copilot | Diagnóstico de repositorio (fase 0, solo lectura). Configuración de Ruff (reglas E, F, B, S; S101 ignorada en tests/) y pip-audit. Revisión de seguridad (ningún hallazgo real). Docstrings Google en español para `registrar_venta` y `_validar_cantidad`. Refactor: extrae `_validar_stock_suficiente` y `_es_entero_estricto`. | [bitácora, entradas 5–10](./bitacora_ia.md#entrada-5) · commits `2dd25ff`, `d723d3c`, `e8cd863` | `ruff check .` → «All checks passed!»; `pip-audit -r requirements.txt` → «No known vulnerabilities found»; `pytest -q` → 11 pruebas en verde. |
| **Semana 7 — Reglas de negocio y pruebas parametrizadas** | GitHub Copilot | Implementación de `estado_stock` y `calcular_descuento`. Diseño de casos con particiones y tabla de decisión (comparación con la tabla del estudiante). Generación de pruebas parametrizadas (`test_reglas.py`, `test_ventas_casos.py`). Datos sintéticos en `tests/conftest.py` (tienda de barrio de Neiva). Revisión de las pruebas generadas. | [bitácora, entradas 11–15](./bitacora_ia.md#entrada-11) · commits `378265a`, `b63a3e9`, `13e0bc6`, `2197718` | `pytest -v` → 50 pruebas; mutaciones en 5 puntos del código produjeron fallos detectables; `ruff check .` → «All checks passed!». |
| **Fases de implementación web (commits `60fd895`–`be6b450`)** | [sin evidencia en bitácora] | La bitácora no contiene entradas para las fases de diseño, implementación de las rutas Flask, capa de datos y pruebas web. Véase [`docs/indice_evidencias.md`](./docs/indice_evidencias.md). | — | [sin evidencia] |
| **Revisión final de calidad y seguridad** | GitHub Copilot | Revisión de código Flask/SQLite y dependencias; hallazgo y corrección de Flask 3.1.2 (CVE-2026-27205); normalización del error de `rango_mes("9999-12")`. | [`docs/revision_seguridad_final.md`](./docs/revision_seguridad_final.md) · commits `c5c26e2`, `be6b450` | `pytest -q` → 116 pruebas; `ruff check .` → «All checks passed!»; `pip-audit` → «No known vulnerabilities found». |
| **Pipeline de CI** | GitHub Copilot | Creación del workflow `.github/workflows/ci.yml` que ejecuta Ruff, pytest con cobertura y pip-audit en GitHub Actions. | commit `508e468` | El archivo `ci.yml` está en el repositorio; la ejecución en GitHub Actions es [pendiente: enlace tras el push]. |

> [!NOTE]
> Las fases de diseño de la aplicación web, implementación de rutas, capa de datos y pruebas web no tienen entradas en `bitacora_ia.md`. Esta ausencia está registrada en [`docs/indice_evidencias.md`](./docs/indice_evidencias.md).

---

## Sección 4 — Casos en que la IA se equivocó

A continuación se documentan los casos con evidencia confirmada en la bitácora. Los candidatos son los que el estudiante indicó implícitamente al registrar «Aceptada con cambios» o describir un error atrapado por las pruebas.

### Caso A — `True` aceptado como cantidad válida

- **Fase:** Semana 5, entrada 2 ([bitácora](./bitacora_ia.md#entrada-2))
- **Qué propuso la IA:** La primera implementación de `registrar_venta` aceptaba `True` como cantidad porque en Python `True == 1` y la comprobación de tipo usada permitía booleanos.
- **Qué estaba mal:** El contrato exige rechazar booleanos con `ValueError("cantidad inválida")`; `True` es subclase de `int` y se comporta como `1`, por lo que la validación de tipo simple `isinstance(x, int)` no lo rechaza.
- **Cómo se detectó:** La prueba `test_cantidad_booleana_true_se_rechaza` falló con la primera versión de la implementación.
- **Qué se hizo:** Se agregó la comprobación `type(x) is int` (sin `isinstance`) para rechazar booleanos. La prueba pasó después del cambio.
- **Commit:** `3e58406` (implementación) + corrección incorporada antes del commit final.

### Caso B — Stock descontado antes de validar (orden de operaciones incorrecto)

- **Fase:** Semana 5, entrada 4 ([bitácora](./bitacora_ia.md), entrada 4)
- **Qué propuso la IA:** Una versión de Copilot descontaba el stock del inventario primero y luego revisaba si el resultado era negativo.
- **Qué estaba mal:** Si la cantidad superaba el stock, el inventario ya había cambiado cuando se lanzaba el error; el contrato exige que ante cualquier error el stock quede exactamente igual que antes.
- **Cómo se detectó:** La prueba `test_venta_mayor_al_stock_deja_el_stock_en_diez` falló: el stock quedó modificado a un valor negativo en lugar de conservar el valor original.
- **Qué se hizo:** Se movió la validación del stock antes de la operación de descuento. La prueba pasó.
- **Commit:** `3e58406`.

### Caso C — Cliente con nombre vacío omitido en los datos sintéticos

- **Fase:** Semana 7, entrada 14 ([bitácora](./bitacora_ia.md#entrada-14))
- **Qué propuso la IA:** La primera versión de `tests/conftest.py` generó 12 productos y 8 clientes, pero no incluyó el caso difícil de cliente con nombre vacío que el prompt pedía explícitamente.
- **Qué estaba mal:** La lista de casos difíciles del prompt incluía un cliente con nombre vacío (`""`); la primera versión de Copilot lo omitió.
- **Cómo se detectó:** El estudiante comparó la lista generada con los requisitos del prompt y verificó que faltaba ese caso.
- **Qué se hizo:** Copilot agregó el cliente con nombre vacío en un segundo commit sin tocar las pruebas existentes.
- **Commit:** `2197718`.

---

## Sección 5 — Estado del producto

### Arquitectura

Tres capas con separación de responsabilidades: presentación (`app.py` + plantillas), lógica (`ventas.py`, `reglas.py`, `quejas.py`) y datos (`db.py` + SQLite). Diseño en [`docs/diseno.md`](./docs/diseno.md); decisión de stack en [`docs/adr-001-stack.md`](./docs/adr-001-stack.md) (commit `60fd895`).

### Historias Must y estado real

| Historia | Ruta | Estado según pruebas y prueba manual |
|---|---|---|
| HU-01: registrar una venta | `GET /venta`, `POST /venta` |  Implementada. `test_routes.py` cubre ventas válidas; [`docs/prueba_manual.md`](./docs/prueba_manual.md) HU-01 describe el flujo manual. |
| HU-02: nunca dejar el stock en negativo | `POST /venta` |  Implementada. `test_routes.py` y `test_db.py` cubren rechazo y rollback; `CHECK (stock >= 0)` en SQLite es una segunda barrera. |
| HU-03: rechazar ventas de cero unidades | `POST /venta` |  Implementada. `test_routes.py` cubre cantidad `"0"` → HTTP 400. |
| HU-05: consultar existencias | `GET /` |  Implementada. `test_app.py` y `test_routes.py` cubren el inventario con estado. |
| HU-06: mostrar motivo del rechazo | `POST /venta` |  Implementada. `test_routes.py` cubre los tres mensajes posibles. |
| HU-08: seguir vendiendo tras un fallo | `POST /venta` |  Implementada. `test_db.py` cubre rollback y petición posterior válida. |
| HU-10: mantener el flujo de uso | `GET /venta`, `POST /venta`, `GET /` |  Implementada. Las reglas de `registrar_venta` y los mensajes establecidos se conservan. |
| HU-07: comparar quejas por mes (opcional, implementada) | `GET /quejas`, `POST /quejas` |  Implementada. `test_quejas.py` y `test_quejas_bordes.py` cubren validación, CSRF y límite de calendario. |

### Pruebas

Conteo verificado con `pytest --collect-only -q` (ver [`docs/plan_de_pruebas.md`](./docs/plan_de_pruebas.md)):

| Archivo | Pruebas |
|---|---:|
| `tests/test_app.py` | 8 |
| `tests/test_reglas.py` | 33 |
| `tests/test_ventas.py` | 11 |
| `tests/test_ventas_casos.py` | 6 |
| `tests/web/test_db.py` | 12 |
| `tests/web/test_quejas.py` | 17 |
| `tests/web/test_quejas_bordes.py` | 1 |
| `tests/web/test_routes.py` | 18 |
| `tests/web/test_security.py` | 10 |
| **Total** | **116** |

Resultado de `pytest -q`: **116 passed** ([`docs/revision_seguridad_final.md`](./docs/revision_seguridad_final.md), sección 1).

**Cobertura:** el pipeline `ci.yml` ejecuta `pytest --cov=tienda --cov-report=term-missing` (commit `508e468`), pero no se midió la cobertura en el equipo local durante el desarrollo y este informe no afirma un porcentaje ([`docs/plan_de_pruebas.md`](./docs/plan_de_pruebas.md)).

**Pipeline:** el workflow `.github/workflows/ci.yml` ejecuta Ruff, pytest y pip-audit en GitHub Actions en cada push y pull request (commit `508e468`). Resultado de la última ejecución: ----------------------------------.

### Pendientes reales

| Pendiente | Por qué |
|---|---|
| Alta de productos desde la interfaz | Fuera del alcance acordado; la base empieza vacía y se puebla con el script de demostración. |
| `STOCK_MINIMO` pendiente de validar con Nicole (P-01 en [`docs/diseno.md`](./docs/diseno.md)) | El umbral de 5 unidades es un supuesto temporal; la respuesta de la usuaria no se recibió durante el proyecto. |
| Resultado del pipeline en GitHub Actions | No se hizo push a un repositorio remoto durante el proyecto; el enlace de la ejecución queda [pendiente]. |
| Propuesta original y archivo de entrevista | No se encontraron en el repositorio; véase [`docs/indice_evidencias.md`](./docs/indice_evidencias.md). |

---

## Sección 6 — Consideraciones éticas

### Datos personales y Ley 1581 de 2012

La aplicación maneja únicamente nombres de productos y cantidades de stock. No almacena nombres de clientes, teléfonos ni ningún otro dato personal de personas naturales en la base de datos `productos` ni en la tabla `quejas`.

Los datos de prueba son **completamente sintéticos**: el fixture `inventario_tienda` en [`tests/conftest.py`](./tests/conftest.py) usa productos ficticios (Arroz, Pan de yuca, Ñame, etc.); el fixture `clientes_prueba` usa nombres inventados y teléfonos en el rango `300 000 00 01`–`300 000 00 08` que no corresponden a personas reales (commit `13e0bc6`). El script [`scripts/cargar_datos_demo.py`](./scripts/cargar_datos_demo.py) usa los mismos productos ficticios de la tienda (commit `13e0bc6`).

El archivo `.env` y el archivo de base de datos (`*.db`) están excluidos de Git en [`.gitignore`](./.gitignore), lo que evita versionar credenciales o datos operativos. `.env.example` documenta las variables sin valores reales.

El permiso para grabar la entrevista del módulo 2 y pasarla por una herramienta de IA es [por confirmar]: no se encontró evidencia de ese permiso en el repositorio.

### Sesgo

- **Regla de descuento por cliente frecuente:** `calcular_descuento` aplica 5 % a partir de \$50 000 si el cliente es frecuente o el producto está en promoción ([`src/tienda/reglas.py`](./src/tienda/reglas.py), commit `378265a`). El umbral de \$50 000 y el porcentaje de 5 % son valores que la IA sugirió como parámetros de la función; la regla de negocio la definió el estudiante en [`registro_pruebas.md`](./registro_pruebas.md). Las sugerencias de Copilot siguieron el patrón de «valor umbral + porcentaje fijo», que es el patrón más común en ejemplos de descuento y no fue ajustado a datos reales de la tienda.
- **Stock mínimo fijo:** `STOCK_MINIMO = 5` es una constante temporal, supuesto explícito pendiente de respuesta de Nicole a P-01 ([`docs/diseno.md`](./docs/diseno.md), [`docs/adr-001-stack.md`](./docs/adr-001-stack.md)). Un umbral fijo puede sub-alertar para productos de alta rotación o sobre-alertar para productos de baja rotación.
- **Patrones comunes de la IA:** Copilot propuso estructuras de función, mensajes de error y nombres de constantes que siguen convenciones del ecosistema Python/pytest. Estas sugerencias no incluyen sesgos hacia personas, pero sí hacia patrones de código de mayor visibilidad en su corpus.

### Transparencia

- La bitácora [`bitacora_ia.md`](./bitacora_ia.md) registra cada prompt, decisión (aceptada / aceptada con cambios) y verificación para las semanas 5, 6 y 7.
- Los commits con participación de Copilot incluyen la nota `Co-authored-by: Copilot <223556219+Copilot@users.noreply.github.com>` (visible en el commit `508e468` del pipeline y en otros commits de la semana 7).
- El [README](./README.md) tiene una sección «Uso de IA» que enlaza a la bitácora.

### Responsabilidad

- **¿Quién responde?** Luis Daniel Tovar Beltran es el autor del proyecto; la responsabilidad sobre el código entregado es del estudiante, no de Copilot.
- **Límites que establecen las pruebas, el linter y la revisión manual:** 116 pruebas automatizadas verifican el comportamiento de las reglas y las rutas; 5 pruebas de mutación comprobaron que fallos en el código producen fallos en la suite ([`docs/revision_seguridad_final.md`](./docs/revision_seguridad_final.md)); Ruff verifica estilo y errores estáticos; la revisión manual de seguridad ([`docs/revision_seguridad_final.md`](./docs/revision_seguridad_final.md)) cubrió inyección SQL, XSS, CSRF, bind y dependencias. Estos controles reducen el riesgo pero no eliminan la responsabilidad del desarrollador.

### Propiedad intelectual y política de uso

- **Flask 3.1.3:** licencia BSD-3-Clause ([fuente oficial](https://flask.palletsprojects.com/en/stable/license/)).
- **Jinja2:** licencia BSD-3-Clause, viene con Flask ([fuente oficial](https://jinja.palletsprojects.com/en/stable/license/)).
- **Pico.css 2.1.1:** licencia MIT ([fuente oficial en npm](https://www.npmjs.com/package/@picocss/pico)); servido desde el archivo local [`static/css/pico.min.css`](./static/css/pico.min.css) (commit `60fd895`).
- **SQLite:** de dominio público; `sqlite3` viene con Python.
- **Licencia del proyecto:** [pendiente].
- **Política de uso de GitHub Copilot:** el uso se rige por los [términos de GitHub Copilot](https://docs.github.com/en/site-policy/github-terms/github-terms-for-additional-products-and-features#github-copilot). El código generado fue revisado y modificado por el estudiante antes de incorporarlo.

### Dilema ético — candidatos para elegir

Umbral de descuento sin datos reales de la tienda
La regla `calcular_descuento` aplica 5 % a partir de \$50 000. Ese umbral fue propuesto por la IA como valor de ejemplo y el estudiante lo adoptó sin validarlo con Nicole. Si la tienda tiene productos cuyo precio promedio es muy distinto de ese umbral, la regla puede beneficiar sistemáticamente a unos clientes y excluir a otros sin que la dueña lo haya decidido conscientemente. *Evidencia:* [`src/tienda/reglas.py`](./src/tienda/reglas.py) (commit `378265a`), [`registro_pruebas.md`](./registro_pruebas.md), [bitácora, entrada 11](./bitacora_ia.md#entrada-11).

> **Instrucción para el estudiante:** escribe la reflexión del dilema en esta sección. No la redacté yo. -------------------------------

---

## Sección 7 — Reflexiones del estudiante

> [!IMPORTANT]
> Esta sección no fue redactada por el agente. Se lista el material disponible en `bitacora_ia.md` para que el estudiante lo use como base.

A continuación se enlaza cada reflexión registrada en la bitácora. El estudiante debe trasladar aquí, con sus propias palabras, las reflexiones que considere más representativas de su aprendizaje.

| Semana | Reflexión registrada | Enlace |
|---|---|---|
| Semana 5 | Reflexión sobre pruebas primero, el error de `True` y la diferencia entre que el código «se vea bien» y que las pruebas pasen. | [bitacora_ia.md — Reflexión final (semana 5)](./bitacora_ia.md) |
| Semana 6 | Reflexión sobre la IA como ayudante de revisión, la raíz de Git en carpeta superior, el único problema real encontrado por pip-audit (no por la IA) y el aprendizaje sobre revisión sin hallazgos. | [bitacora_ia.md — Reflexión final (semana 6)](./bitacora_ia.md) |
| Semana 7 | Reflexión sobre diseñar y revisar pruebas con IA, el origen de los esperados (regla escrita, no código ejecutado), las pruebas de mutación y la redundancia detectada en la suite. | [bitacora_ia.md — Reflexión final (semana 7)](./bitacora_ia.md) |

> **Instrucción para el estudiante:** el proyecto también cambió significativamente (sección 2). La reflexión de esta sección debe mencionar ese cambio y lo que aprendiste de él.

---

## Sección 8 — Referencias y evidencias

- **Bitácora de uso de IA:** [`bitacora_ia.md`](./bitacora_ia.md) — Entradas 1–15, semanas 5, 6 y 7.
- **Índice de evidencias:** [`docs/indice_evidencias.md`](./docs/indice_evidencias.md) — Estado de cada documento de evidencia, pendientes y lo que no se encontró.
- **Diseño y contratos:** [`docs/diseno.md`](./docs/diseno.md) · commits `60fd895`, `27d15b8`, `be6b450`.
- **Decisión de stack (ADR-001):** [`docs/adr-001-stack.md`](./docs/adr-001-stack.md) · commit `60fd895`.
- **Plan de pruebas:** [`docs/plan_de_pruebas.md`](./docs/plan_de_pruebas.md) · commit `9bc65ba`.
- **Revisión de seguridad (semana 6):** [`revision_seguridad.md`](./revision_seguridad.md) · commit `2dd25ff`.
- **Revisión de seguridad final:** [`docs/revision_seguridad_final.md`](./docs/revision_seguridad_final.md) · commit `6bb5c36`.
- **Plan de operación:** [`docs/plan_de_operacion.md`](./docs/plan_de_operacion.md) · commit `042c938`.
- **Guía de despliegue:** [`docs/guia_de_despliegue.md`](./docs/guia_de_despliegue.md) · commit `44805a5`.
- **Prueba manual:** [`docs/prueba_manual.md`](./docs/prueba_manual.md).
- **Pipeline CI:** [`.github/workflows/ci.yml`](./.github/workflows/ci.yml) · commit `508e468`. Resultado de la última ejecución: ----------------------
- **README del proyecto:** [`README.md`](./README.md).
