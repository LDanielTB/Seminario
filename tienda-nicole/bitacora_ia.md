# Bitácora de uso de IA

Proyecto: Aplicación de la tienda de Nicole (inventario y ventas)
Estudiante: Luis Daniel Tovar Beltran
Funcionalidad: HU-02 Registrar una venta sin dejar el stock en negativo
Asistente usado: GitHub Copilot en VS Code, modo chat

## Entradas

### Entrada 1

- **Fecha:** 2026-11-07
- **Prompt o sugerencia:** Pedí las pruebas antes del código. Prompt exacto:

  ```text
  Actúa como desarrollador Python que practica "pruebas primero".
  Contexto: aplicación de la tienda de Nicole (inventario y ventas), en capas, con Python y pytest. La función registrar_venta va en src/tienda/ventas.py. Su contrato está en #file:README.md (sección "Funcionalidad de la semana 5"). El archivo ventas.py solo tiene un esqueleto que lanza NotImplementedError.
  Tarea: escribe las pruebas en tests/test_ventas.py. No escribas ni modifiques la implementación.
  Casos obligatorios, con el inventario de ejemplo {"Cuaderno": 10, "Lapicero": 25}:
  - Normales: vender 4 Cuadernos devuelve 6 y deja 6 en el inventario; vender Cuadernos no cambia el stock de Lapicero; dos ventas seguidas (4 y 3) dejan 3.
  - Límite: vender las 10 unidades deja 0; vender 1 unidad de un producto con 1 en stock deja 0; vender 0 unidades se rechaza con ValueError "cantidad inválida".
  - Error: vender 12 con stock 10 lanza ValueError "stock insuficiente" y el stock sigue en 10; cantidad -3 lanza ValueError "cantidad inválida" y el stock sigue en 10; cantidad 2.5 lanza ValueError "cantidad inválida"; cantidad True lanza ValueError "cantidad inválida"; producto inexistente lanza KeyError.
  Formato: funciones pytest con nombres en español que digan qué prueban (por ejemplo test_venta_mayor_al_stock_se_rechaza), usando un fixture para el inventario. Sin dependencias fuera de pytest.
  Restricciones: no inventes casos fuera de la lista y no agregues pruebas que dependan de una base de datos. Al final, dime qué casos agregaste o dejaste fuera, si hay alguno.
  ```

- **Decisión:** Aceptada
- **Por qué:** Comprobe las 11 pruebas y cubren los caso y los nombres que prueban y no se agregaron casos del contrato.
- **Verificación:** Corrí pytest y las 11 fallaron con NotImplementedError.
- **Commit relacionado:** Pruebas de registrar_venta (en rojo)

### Entrada 2

- **Fecha:** [2026-11-07]
- **Prompt o sugerencia:** Pedí la implementación con el contrato y las pruebas como contexto. Prompt exacto:

  ```text
  Actúa como desarrollador Python senior.
  Contexto: aplicación de la tienda de Nicole, en capas; esta función va en la capa de lógica. Contrato en #file:README.md (sección "Funcionalidad de la semana 5") y pruebas en #file:tests/test_ventas.py.
  Tarea: implementa registrar_venta en #file:src/tienda/ventas.py para que todas las pruebas pasen.
  Formato: una función con anotaciones de tipos y un docstring corto que resuma el contrato. Devuelve el stock restante y actualiza el inventario recibido.
  Restricciones: solo librería estándar; no modifiques ni borres ninguna prueba; valida todo antes de cambiar el inventario, de modo que si hay error el stock quede igual; no imprimas nada; no agregues funciones ni archivos que el contrato no pida. Al terminar, explica en pocas líneas qué hace cada bloque del código.
  ```

- **Decisión:** Aceptada con cambios
- **Por qué:** La primera versión aceptaba True como cantidad, porque en Python `True == 1`. Agregué la comprobación para rechazar booleanos, como pide el contrato.
- **Verificación:** La prueba de cantidad True falló con la primera versión después paso por el cambio. Al final corrí pytest y pasaron las 11 pruebas.
- **Commit relacionado:** Implementar registrar_venta (pruebas en verde)

### Entrada 3

- **Fecha:** [2026-11-07]
- **Prompt o sugerencia:** Pedí un refactor con las pruebas en verde. Prompt exacto:

  ```text
  Actúa como revisor de código Python.
  Contexto: registrar_venta en #file:src/tienda/ventas.py ya pasa todas las pruebas de #file:tests/test_ventas.py. Contrato en #file:README.md.
  Tarea: propón y aplica UN refactor que mejore la legibilidad sin cambiar el comportamiento: extraer la validación de la cantidad a una función privada _validar_cantidad y reemplazar los mensajes de error repetidos por constantes con nombre.
  Restricciones: no toques los archivos de tests; no cambies la firma, los mensajes ni los tipos de excepción; sin librerías nuevas. Explica qué cambió y por qué en 3 líneas como máximo. Después de aplicar el cambio dime qué comando debo correr para comprobarlo.
  ```

- **Decisión:** Aceptada
- **Por qué:** Extrajo la validación a `_validar_cantidad` y puso los mensajes en constantes.No cambió la firma ni el comportamiento.
- **Verificación:** Corrí pytest sin tocar las pruebas y siguieron pasando las 11. Comparé los mensajes de error con los del README.
- **Commit relacionado:** Refactor: extrae _validar_cantidad y constantes de mensajes

### Entrada 4

- **Fecha:** [2026-11-07]
- **Prompt o sugerencia:** Copilot descontaba el stock primero y luego revisaba si quedaba negativo.
- **Decisión:** Aceptada con cambios
- **Por qué:** Si había error, el inventario ya había cambiado. El contrato exige que el stock quede igual ante cualquier error.
- **Verificación:** La prueba venta mayor al stock deja el stock en 10 falló con esa versión. Moví la validación antes del descuento y pasó.
- **Commit relacionado:** Implementar registrar_venta (pruebas en verde)

### Entrada 5 — Fase 0: diagnóstico

- **Fecha:** 2026-11-14
- **Prompt exacto:**

  ```text
  Fase 0, diagnóstico (no cambies nada): muestra la salida de git rev-parse --show-toplevel, git status y git log --oneline. Dime si la raíz del repositorio es la carpeta del proyecto o una carpeta superior, qué archivos duplicados hay (.gitignore, requirements.txt) y si hay cambios sin commit. Ubica los archivos nuevos de las fases siguientes junto al README.md del proyecto. Si la raíz de git es una carpeta superior, no muevas nada: avísame.
  ```

- **Decisión:** Solicitó solo diagnóstico y explícitamente indicó no cambiar ni mover archivos. Después pidió la Fase 1; no expresó aceptación explícita del diagnóstico: [por confirmar].
- **Qué hice:** Confirmé que la raíz Git es `C:\Users\Daniel\Desktop\Seminario`, superior al proyecto; `.gitignore` y `requirements.txt` existen tanto en la raíz como en `tienda-nicole`. `revision_seguridad.md` estaba sin seguimiento junto al README del proyecto.
- **Verificación:** `git rev-parse --show-toplevel` devolvió `C:/Users/Daniel/Desktop/Seminario`; `git status` mostró `main` un commit adelante de `origin/main` y `tienda-nicole/revision_seguridad.md` sin seguimiento. `git log --oneline` mostró `a08d9b3`, `89fa589`, `d7137de`, `3e58406` y `6b12cfc`. `pytest -q`: 11 pruebas aprobadas. `ruff check .`: no se pudo ejecutar porque Ruff todavía no estaba instalado.
- **Commit relacionado:** No aplica; fase diagnóstica sin cambios.

### Entrada 6 — Fase 1: linter y dependencias

- **Fecha:** 2026-11-14
- **Prompt exacto:**

  ```text
  Fase 1, linter y dependencias (rama semana6-linter): agrega ruff y pip-audit; crea pyproject.toml con ruff y las reglas E, F, B y S, e ignora S101 solo en tests/; crea .env.example con un comentario que diga que el proyecto aún no usa variables; comprueba que .env esté en .gitignore; ejecuta ruff check . y pip-audit; fija las versiones en requirements.txt. Corrige cada aviso del linter en un commit aparte, o dime por qué no conviene corregirlo.
  ```

- **Decisión:** Solicitó configurar las herramientas en `semana6-linter` y luego pidió la Fase 2; no expresó aceptación explícita del resultado: [por confirmar].
- **Qué hice:** Añadí Ruff 0.17.5, pip-audit 2.10.1 y `.env.example`; configuré E, F, B, S y la excepción S101 solo en `tests/`. Confirmé que `.env` ya estaba ignorado. Ruff no reportó avisos. La auditoría inicial del entorno encontró 12 vulnerabilidades conocidas en pip 25.0.1; actualicé el pip local a 26.3.
- **Verificación:** `ruff check .`: `All checks passed!`; `pip-audit -r requirements.txt`: `No known vulnerabilities found`; tras actualizar pip, `pip-audit`: `No known vulnerabilities found`; `pytest -q`: 11 pruebas aprobadas.
- **Commit relacionado:** `2dd25ff0cd26d285db4325b46bc2efaa421e9c97`.

### Entrada 7 — Fase 2: revisión de solo lectura

- **Fecha:** 2026-11-14
- **Prompt exacto:**

  ```text
  Fase 2, revisión (solo lectura, no edites archivos): revisa src/tienda/ventas.py, tests/test_ventas.py, requirements.txt, .gitignore y pyproject.toml con tres criterios: (1) corrección y pruebas, (2) diseño y legibilidad, (3) seguridad: inyección, secretos (también en el historial de git), contraseñas, control de acceso y dependencias. Entrega una tabla con Id, Archivo y línea, Problema, Categoría (OWASP o tipo), Severidad (alta, media o baja) y Corrección sugerida. Sepárala en "Problemas seguros" y "Sospechas". Al final indica qué puntos de seguridad no aplican y por qué.
  ```

- **Decisión:** Solicitó revisión de solo lectura y luego pidió verificar hallazgos; no expresó aceptación explícita del resultado: [por confirmar].
- **Qué hice:** La revisión con el agente `security-review` no reportó problemas confirmados ni sospechas reportables. Informó que la búsqueda heurística de indicadores de secretos en 15 commits no encontró resultados. El código local trabaja con un diccionario en memoria y no tiene usuarios ni base de datos.
- **Verificación:** Commit revisado: `2dd25ff0cd26d285db4325b46bc2efaa421e9c97`. El agente informó que las 11 pruebas pasaban. No ejecuté un comando de auditoría adicional durante esta fase; para el resultado de `pip-audit`, véase la entrada 6.
- **Commit relacionado:** No aplica; revisión sin cambios. Commit revisado: `2dd25ff0cd26d285db4325b46bc2efaa421e9c97`.

### Entrada 8 — Fase 3: verificar y corregir

- **Fecha:** 2026-11-14
- **Prompt exacto:**

  ```text
  Fase 3, verificar y corregir: para cada hallazgo de la Fase 2, ábrelo en el código, compruébalo con una prueba corta o con la salida de una herramienta y clasifícalo como real o falso positivo, con la evidencia. Corrige solo los reales, uno por commit, cada uno en una rama fix/h-xx. Si la corrección cambia el comportamiento, agrega una prueba nueva (de abuso, si aplica) sin tocar las existentes. Deja para mí la clasificación de lo que no puedas verificar.
  ```

- **Decisión:** Solicitó verificar y corregir hallazgos reales. Como la Fase 2 no reportó hallazgos, no hubo correcciones que clasificar; después pidió la Fase 4, sin aceptación explícita: [por confirmar].
- **Qué hice:** Creé la rama `semana6-verificacion`. No modifiqué archivos ni creé ramas `fix/h-xx`, porque no había hallazgos.
- **Verificación:** `pytest -q`: 11 pruebas aprobadas. `ruff check .`: `All checks passed!`.
- **Commit relacionado:** No aplica; no hubo cambios.

### Entrada 9 — Fase 4: docstrings y refactor

- **Fecha:** 2026-11-14
- **Prompt exacto:**

  ```text
  Fase 4, docstrings y refactor (rama semana6-docs): escribe el docstring de registrar_venta y de _validar_cantidad, en español y estilo Google, con qué hace, Args con tipos, Returns y Raises. Cada afirmación debe coincidir con lo que hace el código y con el contrato del README; si no coinciden, avísame. Aplica además el refactor que haya señalado la revisión, sin cambiar el comportamiento.
  ```

- **Decisión:** Solicitó docstrings y el refactor señalado por la revisión; como no se había señalado ningún refactor, añadí solo los docstrings. Después pidió la Fase 5, sin aceptación explícita: [por confirmar].
- **Qué hice:** Añadí docstrings Google en español a `registrar_venta` y `_validar_cantidad`. Comparé las afirmaciones con el código y el contrato del README; no encontré discrepancias.
- **Verificación:** `pytest -q`: 11 pruebas aprobadas. `ruff check .`: `All checks passed!`.
- **Commit relacionado:** `d723d3c89269c6d76436bf29d3444147e70f949d`.

### Entrada 10 — Fase 5: README

- **Fecha:** 2026-11-14
- **Prompt exacto:**

  ```text
  Fase 5, README (rama semana6-readme): reescribe el README con ocho secciones en este orden: Qué es, Requisitos, Instalación, Ejecución, Pruebas, Estructura del proyecto, Uso de IA, Autor y licencia. Conserva la sección "Funcionalidad de la semana 5". Autor: Luis Daniel Tovar Beltran. La licencia la defino yo: déjala como [pendiente]. No inventes interfaz ni funcionalidades: hoy solo existe la función registrar_venta. Prueba los comandos de instalación, ejecución y pruebas clonando el repositorio en una carpeta temporal fuera del proyecto, y pégame el resultado.
  ```

- **Decisión:** Solicitó la reescritura con las ocho secciones y la prueba en un clon temporal; después pidió la Fase 6, sin aceptación explícita: [por confirmar].
- **Qué hice:** Reorganicé el README, conservé «Funcionalidad de la semana 5», indiqué la única función implementada y dejé la licencia como `[pendiente]`.
- **Verificación:** Cloné la rama local en `%TEMP%`. `python -m venv .venv` y `python -m pip install -r requirements.txt` terminaron correctamente. El ejemplo de ejecución imprimió `6` y `{'Cuaderno': 6}`. `python -m pytest -q`: 11 pruebas aprobadas. `ruff check .`: `All checks passed!`. Eliminé el clon temporal al terminar.
- **Commit relacionado:** `88e632acdc1fc8e1474268b86c3e6734d169f430`.

### Entrada 11 — Fase 6: informe y bitácora

- **Fecha:** 2026-11-14
- **Prompt exacto:**

  ```text
  Fase 6, informe y bitácora (rama semana6-informe): completa revision_seguridad.md usando como plantilla #file:revision_seguridad.md, con sus mismas secciones, y solo con datos reales: hash del commit revisado, versiones de las herramientas, resultado de pip-audit, hallazgos con archivo, línea y commit. Deja entre corchetes lo que solo yo puedo saber: "Lo que la IA no encontró" y las claves expuestas si no puedes comprobarlo. En bitacora_ia.md continúa la numeración con una entrada por cada fase en que me ayudaste: el prompt exacto que recibiste, qué hiciste, la verificación (comando y resultado) y el commit real. En "Decisión" escribe lo que se pueda observar en esta sesión; si no se puede saber, escribe [por confirmar]. No escribas la reflexión final por mí.
  ```

- **Decisión:** Solicitó completar el informe y continuar la bitácora sin redactar por ella la reflexión final. Aceptación posterior del resultado: [por confirmar].
- **Qué hice:** Completé el informe con el commit revisado `2dd25ff0cd26d285db4325b46bc2efaa421e9c97`, versiones y resultados registrados. Dejé entre corchetes la confirmación personal de «Lo que la IA no encontró» y de posibles claves expuestas. Añadí las entradas de las fases 0 a 6 y conservé la reflexión final existente sin modificarla.
- **Verificación:** `python --version`: 3.12.10; `pytest --version`: 9.2.0; `ruff --version`: 0.17.5; `pip-audit --version`: 2.10.1; `pip --version`: 26.3. `pip-audit -r requirements.txt` y `pip-audit`: `No known vulnerabilities found`. `pytest -q`: 11 pruebas aprobadas. `ruff check .`: `All checks passed!`.
- **Commit relacionado:** informe `8034fcd` (`8034fcde9e1ca1f44a5416077517f753ab37b95c`) y corrección de formato `0da77ab` (`0da77ab52e62939b66424d6e88746577290b57ea`); la bitácora se registra en un commit posterior de esta fase.

## Resumen de decisiones de las entradas 1–4 (semana 5)

| Decisión | Cantidad |
|---|---|
| Aceptadas | 2 |
| Aceptadas con cambios | 1 |
| Rechazadas | 0 |

## Errores que atraparon las pruebas

La prueba de cantidad True falló con la primera versión porque en Python True se comporta como 1, se corrigió la validación y después pasaron las 11 pruebas. Para no fiarme solo de eso, probé a mano dos casos del README (vender 4 de 10 y vender 12 de 10) y revisé que la validación ocurriera antes de modificar el inventario.

## Reflexión final (5 a 8 líneas)

El asistente me ayudó más al escribir las pruebas y al proponer la implementación, me ahorró el trabajo repetitivo y me dejó concentrarme en revisar. Las pruebas atraparon que la primera versión aceptaba True como cantidad, un error que no habría visto leyendo el código por encima. También confirmé que hacer las pruebas primero obliga a pensar los casos límite antes de programar y  prendí que no basta con que el código se vea bien lo que lo valida es que las pruebas pasen sin modificarlas.