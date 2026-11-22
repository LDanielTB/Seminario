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

- **Fecha:** 2026-11-07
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

- **Fecha:** 2026-11-07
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

- **Fecha:** 2026-11-07
- **Prompt o sugerencia:** Copilot descontaba el stock primero y luego revisaba si quedaba negativo.
- **Decisión:** Aceptada con cambios
- **Por qué:** Si había error, el inventario ya había cambiado. El contrato exige que el stock quede igual ante cualquier error.
- **Verificación:** La prueba venta mayor al stock deja el stock en 10 falló con esa versión. Moví la validación antes del descuento y pasó.
- **Commit relacionado:** Implementar registrar_venta (pruebas en verde)

## Resumen de decisiones de las entradas 1–4 (semana 5)

| Decisión | Cantidad |
|---|---|
| Aceptadas | 2 |
| Aceptadas con cambios | 1 |
| Rechazadas | 0 |

## Errores que atraparon las pruebas

La prueba de cantidad True falló con la primera versión porque en Python True se comporta como 1, se corrigió la validación y después pasaron las 11 pruebas. Para no fiarme solo de eso, probé a mano dos casos del README (vender 4 de 10 y vender 12 de 10) y revisé que la validación ocurriera antes de modificar el inventario.

## Reflexión final

El asistente me ayudó más al escribir las pruebas y al proponer la implementación, me ahorró el trabajo repetitivo y me dejó concentrarme en revisar. Las pruebas atraparon que la primera versión aceptaba True como cantidad, un error que no habría visto leyendo el código por encima. También confirmé que hacer las pruebas primero obliga a pensar los casos límite antes de programar y  prendí que no basta con que el código se vea bien lo que lo valida es que las pruebas pasen sin modificarlas.

# Entradas de la semana 6

### Entrada 5

- **Fecha:** 2026-11-14
- **Prompt exacto:** Pedí un diagnóstico del repositorio antes de cambiar nada

  ```text
  Fase 0, diagnóstico (no cambies nada): muestra la salida de git rev-parse --show-toplevel, git status y git log --oneline. Dime si la raíz del repositorio es la carpeta del proyecto o una carpeta superior, qué archivos duplicados hay (.gitignore, requirements.txt) y si hay cambios sin commit. Ubica los archivos nuevos de las fases siguientes junto al README.md del proyecto. Si la raíz de git es una carpeta superior, no muevas nada: avísame.
  ```

- **Decisión:** Aceptada
- **Por qué** El diagnóstico fue de solo lectura y respetó la instrucción de no mover nada.
- **Verificación:** Comparé la salida de git rev-parse --show-toplevel, git status y git log --oneline con lo que veo en el explorador de VS Code. Corrí pytest -q y pasaron las 11 pruebas.
- **Commit relacionado:** Ninguno

### Entrada 6

- **Fecha:** 2026-11-14
- **Prompt exacto:** Pedí configurar el linter y auditar las dependencias.

  ```text
  Fase 1, linter y dependencias (rama semana6-linter): agrega ruff y pip-audit; crea pyproject.toml con ruff y las reglas E, F, B y S, e ignora S101 solo en tests/; crea .env.example con un comentario que diga que el proyecto aún no usa variables; comprueba que .env esté en .gitignore; ejecuta ruff check . y pip-audit; fija las versiones en requirements.txt. Corrige cada aviso del linter en un commit aparte, o dime por qué no conviene corregirlo.
  ```

- **Decisión:** Aceptada
- **Por qué** Cumple lo que pide la tarea: Ruff 0.17.5 y pip-audit 2.10.1 con versión fijada, reglas E, F, B y S, y S101 ignorada solo en tests/, porque assert es la forma normal de comprobar en pytest.
- **Verificación:** ruff check . mostró «All checks passed!»; pip-audit -r requirements.txt mostró «No known vulnerabilities found»; después de actualizar pip, pip-audit dio el mismo resultado; pytest -q pasó las 11 pruebas.
- **Commit relacionado:** Configura Ruff y auditoría de dependencias.

### Entrada 7

- **Fecha:** 2026-11-14
- **Prompt exacto:** Pedí la segunda revisión de calidad y seguridad

  ```text
  Fase 2, revisión (solo lectura, no edites archivos): revisa src/tienda/ventas.py, tests/test_ventas.py, requirements.txt, .gitignore y pyproject.toml con tres criterios: (1) corrección y pruebas, (2) diseño y legibilidad, (3) seguridad: inyección, secretos (también en el historial de git), contraseñas, control de acceso y dependencias. Entrega una tabla con Id, Archivo y línea, Problema, Categoría (OWASP o tipo), Severidad (alta, media o baja) y Corrección sugerida. Sepárala en "Problemas seguros" y "Sospechas". Al final indica qué puntos de seguridad no aplican y por qué. Si en una categoría no hay problemas, dilo; no inventes.
  ```

- **Decisión:** Aceptada
- **Por qué** La revisión no reportó problemas seguros ni sospechas, y eso coincide con lo que veo en el código: trabaja con un diccionario en memoria, sin usuarios, contraseñas ni base de datos, así que inyección, contraseñas y control de acceso no aplican
- **Verificación:** Revisé ventas.py línea por línea. Corrí yo mismo git ls-files | Select-String "\.env", que solo mostró .env.example, y git log -p --all | Select-String -Pattern "password|secret|api_key|token", que no mostró claves reales
- **Commit relacionado:** Configura Ruff y auditoría de dependencias

### Entrada 8

- **Fecha:** 2026-11-14
- **Prompt exacto:** Pedí verificar cada hallazgo y corregir solo los reales

  ```text
  Fase 3, verificar y corregir: para cada hallazgo de la Fase 2, ábrelo en el código, compruébalo con una prueba corta o con la salida de una herramienta y clasifícalo como real o falso positivo, con la evidencia. Corrige solo los reales, uno por commit, cada uno en una rama fix/h-xx. Si la corrección cambia el comportamiento, agrega una prueba nueva (de abuso, si aplica) sin tocar las existentes. Deja para mí la clasificación de lo que no puedas verificar.
  ```

- **Decisión:** Aceptada
- **Por qué** Como la Fase 2 no reportó hallazgos, no había nada que clasificar como real o falso positivo ni que corregir.
- **Verificación:** pytest -q pasó las 11 pruebas y ruff check . mostró «All checks passed!».
- **Commit relacionado:** Ninguno

### Entrada 9

- **Fecha:** 2026-11-14
- **Prompt exacto:** Pedí los docstrings de las funciones principales y el refactor señalado por la revisión.

  ```text
  Fase 4, docstrings y refactor (rama semana6-docs): escribe el docstring de registrar_venta y de _validar_cantidad, en español y estilo Google, con qué hace, Args con tipos, Returns y Raises. Cada afirmación debe coincidir con lo que hace el código y con el contrato del README; si no coinciden, avísame. Aplica además el refactor que haya señalado la revisión, sin cambiar el comportamiento.
  ```

- **Decisión:** Aceptada
- **Por qué** Agregó docstrings en español y estilo Google a registrar_venta y _validar_cantidad, con qué hacen, Args, Returns y Raises, y comparó cada afirmación con el código y con el contrato del README sin encontrar discrepancias. La revisión no señaló ningún refactor nuevo, así que solo se agregaron los docstrings. El refactor de extraer _validar_cantidad y las constantes de mensajes ya se hizo en la semana 5.
- **Verificación:** Comparé cada línea de Raises con el código: ValueError("cantidad inválida") sale de _validar_cantidad, ValueError("stock insuficiente") sale de registrar_venta, y el KeyError sale de inventario[producto] cuando el producto no existe. pytest -q pasó las 11 pruebas y ruff check . mostró «All checks passed!».
- **Commit relacionado:** Documenta ventas con docstrings Google en español

### Entrada 10

- **Fecha:** 2026-11-14
- **Prompt exacto:** 

```text
  Actúa como desarrollador Python senior que refactoriza código existente.
Contexto: proyecto "tienda-nicole". La función registrar_venta y su ayudante _validar_cantidad están en src/tienda/ventas.py. Las 11 pruebas de tests/test_ventas.py y ruff check . pasan hoy. El contrato está en el README.md (sección "Funcionalidad de la semana 5"). Trabaja en una rama nueva llamada refactor-semana6.
Tarea: haz un refactor de legibilidad en dos pasos, sin cambiar el comportamiento:
1. Extrae la comprobación de stock a una función privada _validar_stock_suficiente(stock_actual, cantidad), simétrica a _validar_cantidad, para que registrar_venta se lea en cuatro pasos: validar la cantidad, obtener el stock, validar el stock y descontar y devolver.
2. Extrae la condición de tipo de _validar_cantidad a una función privada _es_entero_estricto(valor) con un comentario corto que explique por qué no se usa isinstance: en Python bool es subclase de int y True se comportaría como 1.
Formato: funciones pequeñas con anotaciones de tipos y un docstring corto en español, estilo Google, como los que ya existen. Conserva las constantes de los mensajes.
Restricciones: no modifiques ni borres ninguna prueba; no cambies la firma de registrar_venta, los tipos de excepción, los mensajes ni el orden de las validaciones (primero la cantidad, luego el producto, luego el stock); sin dependencias, archivos ni funciones públicas nuevas. Si ves otro cambio que convenga pero altere el comportamiento (por ejemplo, el mensaje del KeyError), no lo hagas: solo avísame. Al terminar ejecuta pytest -q y ruff check ., muéstrame el diff y explica el cambio en 3 líneas como máximo. No integres a main hasta que yo escriba "integrar".
```

- **Decisión:** Aceptada
- **Por qué:** La revisión no señaló cambios de código y esta semana solo se habían agregado docstrings, así que quedaba un refactor real por hacer. El refactor separa la validación del stock en `_validar_stock_suficiente`, de modo que `registrar_venta` se lee en pasos, y deja `_es_entero_estricto` con un comentario que explica por qué se rechaza `True`, el error que atrapó una prueba en la semana 5.
- **Verificación:** Corrí `pytest -q`: pasaron las 11 pruebas, sin modificar ninguna. `ruff check .` mostró «All checks passed!».
- **Commit relacionado:** Refactor: extrae _validar_stock_suficiente y _es_entero_estricto 

### Resumen de decisiones de las entradas 5 a 10 (semana 6)

| Decisión | Cantidad |
|---|---|
| Aceptadas | 6 |
| Aceptadas con cambios | 0 |
| Rechazadas | 0 |

## Errores que atraparon las pruebas (semana 6)

Esta semana ninguna prueba falló con el código de Copilot: las 11 pasaron en cada fase, también después del refactor. El único problema real que apareció, las 12 vulnerabilidades de pip 25.0.1, lo encontró pip-audit y no una prueba (entrada 6).

## Reflexión final (semana 6)

Esta semana el asistente me ayudó más como ayudante de revisión, preparó el linter, la auditoría de dependencias y los docstrings, y mostró que la raíz de Git estaba en una carpeta superior al proyecto. La revisión con IA no reportó hallazgos en el código, y eso coincidió con lo que vi al leerlo, trabaja con un diccionario en memoria, sin usuarios ni base de datos. El único problema real lo encontró pip-audit, no la IA, pip 25.0.1 tenía 12 vulnerabilidades, que se resolvieron al actualizarlo. Aprendí que una revisión sin hallazgos no prueba que todo esté bien, y que debo comprobarla con otras herramientas y con mi propia lectura. El refactor separó la validación del stock y explicó por qué se rechaza True, y las 11 pruebas siguieron en verde sin modificarlas. La próxima vez trabajaría cada fase en su rama desde el inicio, revisaría cada diff antes de integrar y agregaría una prueba de abuso cuando exista el control de acceso por rol.

# Entradas de la semana 7

El prompt general se envió una sola vez, al inicio, y aplica a las entradas 11 a 15.

```text
Actúa como ingeniero de software que diseña y prueba reglas de negocio en un proyecto Python con pytest. Trabaja por fases y detente al terminar cada una: espera a que yo escriba "continuar" antes de pasar a la siguiente.

Contexto: proyecto "tienda-nicole" (inventario y ventas de la tienda de Nicole), aplicación local en capas. Ya existen registrar_venta en src/tienda/ventas.py, sus 11 pruebas en tests/test_ventas.py, ruff configurado en pyproject.toml, README.md y bitacora_ia.md. El archivo registro_pruebas.md, en la raíz, tiene las reglas de negocio completas y las tablas de casos: es la fuente de verdad. Uso Windows (PowerShell).

Reglas para todas las fases:
- No modifiques ni borres ninguna prueba existente. Si una prueba falla, no cambies el esperado ni el código: avísame cuál falló y por qué, porque primero reviso la regla.
- No edites registro_pruebas.md ni bitacora_ia.md: los escribo yo.
- Haz un commit por cada cambio lógico, con un mensaje que diga qué se hizo.
- Trabaja en la rama semana7-pruebas. No integres a main hasta que yo escriba "integrar".
- No inventes resultados, nombres de pruebas, hashes ni salidas: usa la salida real de los comandos.
- Al terminar cada fase ejecuta pytest -q y ruff check . y pégame el resultado.
```

### Entrada 11. Implementar las dos reglas nuevas

- **Fecha:** 2026-11-21
- **Prompt o sugerencia:** Pedí implementar las funciones nuevas según su regla. Prompt exacto:

  ```text
  Fase 1, implementación: crea src/tienda/reglas.py con dos funciones, implementadas exactamente según las reglas de la sección 1 de registro_pruebas.md: estado_stock(stock: int, stock_minimo: int) -> str y calcular_descuento(subtotal: int, cliente_frecuente: bool, en_promocion: bool) -> float. Usa anotaciones de tipos, docstring en español estilo Google (qué hace, Args, Returns, Raises) y constantes con nombre para los valores de la regla (el umbral de 50000 y el 5 %), sin valores mágicos. Solo librería estándar; valida las entradas con los mismos criterios de registrar_venta (type(x) is int, sin booleanos). No escribas pruebas, no modifiques ventas.py ni tests/ y no agregues funciones ni archivos más allá de lo pedido. Muéstrame el diff y espera; cuando yo escriba "commit", haz el commit con el mensaje "Agrega estado_stock y calcular_descuento".
  ```

- **Decisión:** Aceptada
- **Por qué:** Revise en el diff que cada condición coincida con la regla, que no haya valores inventados y que los docstrings digan lo que hace el código
- **Verificación:** Leí el diff línea por línea, corrí "pytest -q" y "ruff check ."" y probé a mano un caso de cada función
- **Commit relacionado:** Agrega estado_stock y calcular_descuento

### Entrada 12. Diseño de casos con IA

- **Fecha:** 2026-11-21
- **Prompt o sugerencia:** Pedí una propuesta propia de casos para compararla con mi tabla. Prompt exacto:

  ```text
  Fase 2, diseño de casos (solo lectura, no edites archivos): para cada regla de la sección 1 de registro_pruebas.md (registrar_venta, estado_stock y calcular_descuento), propón tu propia tabla de casos con particiones de equivalencia (incluidas las inválidas), valores límite (el último valor de una partición y el primero de la siguiente) y, para calcular_descuento, una tabla de decisión simplificada. Compárala con la tabla que ya está en el archivo y dime qué casos faltan, cuáles sobran, qué esperados no salen de la regla, qué ambigüedades quedan sin resolver y si alguna fila inventa una regla que el cliente no dijo. Los esperados salen solo de la regla, nunca del código: no abras src/ en esta fase. Si la regla es ambigua, pregúntame en lugar de decidir.
  ```

- **Decisión:** Aceptada con cambios
- **Por qué:** Copilot comparó las tres tablas con las reglas sin abrir src/ y no encontró esperados que salieran del código ni filas que inventaran reglas. Señaló como faltantes la venta con stock 0 y cantidad 1, el orden de validación, el stock mínimo decimal y booleano, el stock como texto y el subtotal como texto, y las agregué a las tablas.
- **Verificación:** Apliqué las cinco preguntas (particiones, límites, origen del esperado, ambigüedades y reglas inventadas) a la propuesta y a mis tablas. Todos los esperados salen de las reglas, no del código, porque Copilot no abrió src/.
- **Commit relacionado:** Registro de pruebas de la semana 7

### Entrada 13. Generación de las pruebas

- **Fecha:** 2026-11-21
- **Prompt o sugerencia:** Pedí las pruebas a partir de la regla y de mi tabla revisada, sin dejar que lea el código. Prompt exacto:

  ```text
  Fase 3, pruebas: escribe pruebas pytest para cada fila de las tablas de la sección 1 de registro_pruebas.md (usa la versión actual del archivo). No abras ni leas src/: los esperados salen solo de las reglas y las tablas. Pon las de estado_stock y calcular_descuento en tests/test_reglas.py, y las de registrar_venta que no estén ya en tests/test_ventas.py en un archivo nuevo tests/test_ventas_casos.py (puedes leer tests/test_ventas.py para no repetir casos). Usa @pytest.mark.parametrize con un comentario por fila que diga de qué partición o límite viene, pytest.approx para los decimales, pytest.raises con el tipo de error exacto y match con el mensaje cuando la regla lo defina, esperados fijos escritos a mano (nunca calculados con la misma fórmula) y nombres de prueba en español que digan qué prueban. No agregues casos que no estén en la tabla; si una fila te parece ambigua o contradictoria, avísame en lugar de decidir. Ejecuta pytest -v. Si alguna prueba falla, no cambies el esperado ni el código: muéstrame el fallo. Si todas pasan, haz el commit "Pruebas parametrizadas de las reglas". Al final lista, en una tabla, qué prueba cubre cada fila de cada tabla.
  ```

- **Decisión:** Aceptada
- **Por qué:** Copilot revisó cuáles filas de las tablas no estaban cubiertas y agregó solo la fila R3 de calcular_descuento y tres casos de registrar_venta en el archivo nuevo tests/test_ventas_casos.py: la primera cantidad válida, la primera cantidad mayor al stock y la cantidad como texto. Entregó el mapa de cada fila a su prueba y no encontró filas ambiguas o contradictorias.
- **Verificación:** pytest -v pasó 47 pruebas y ruff check . dio «All checks passed!». Usé el mapa de Copilot para llenar la columna «Prueba que lo cubre» de registro_pruebas.md y comprobé los nombres con pytest --collect-only -q.
- **Commit relacionado:** Pruebas parametrizadas de las reglas

### Entrada 14. Datos sintéticos

- **Fecha:** 2026-11-21
- **Prompt o sugerencia:** Pedí datos de prueba sintéticos con contexto local para usarlos en fixtures. Prompt exacto:

  ```text
  Fase 4, datos sintéticos: genera datos de prueba ficticios para una tienda de barrio en Neiva, Huila (Colombia), como fixtures de pytest en tests/conftest.py: inventario_tienda (dict nombre -> stock, 12 productos) y clientes_prueba (lista de 8 dicts con nombre, teléfono y si es frecuente). Sin personas reales ni teléfonos reales (usa el formato 300 000 00 01 a 300 000 00 08) y sin marcas ni empresas reales. Incluye casos difíciles: nombres con tilde y ñ, un nombre con apóstrofo, un cliente con nombre vacío, un producto con stock 0, un producto con stock 1, un stock grande (10.000) y un cliente sin teléfono. Después agrega en tests/test_ventas_casos.py 3 pruebas de registrar_venta que usen el fixture inventario_tienda con esperados fijos: vender el producto con stock 1, vender un producto con tilde o ñ en el nombre y vender el producto con stock 0 (debe rechazarse con ValueError). No modifiques ninguna prueba existente. Haz el commit "Fixtures de datos sintéticos y pruebas con ellos".
  ```

- **Decisión:** Aceptada con cambios
- **Por qué:** Copilot generó 12 productos y 8 clientes ficticios en tests/conftest.py, con nombres con tilde, ñ y apóstrofo, y un cliente sin teléfono, más tres pruebas de registrar_venta que usan el fixture con esperados fijos. La primera versión no traía un cliente con nombre vacío. Copilot lo detectó al comparar el resultado con la lista de casos difíciles y lo agregó en un segundo commit, sin tocar las pruebas existentes.
- **Verificación:** Revisé que ningún dato corresponda a una persona real, que los casos difíciles estén y que los fixtures se usen en las pruebas. pytest -q pasó 50 pruebas y ruff check . dio «All checks passed!».
- **Commit relacionado:** Fixtures de datos sintéticos y pruebas con ellos - Incluye cliente sintético con nombre vacío

### Entrada 15. Revisión de las pruebas generadas

- **Fecha:** 2026-11-21
- **Prompt o sugerencia:** Pedí una revisión de las pruebas con las tres preguntas, sin editar. Prompt exacto:

  ```text
  Fase 5, revisión de pruebas (solo lectura, no edites archivos): para cada prueba de tests/test_reglas.py y tests/test_ventas_casos.py responde tres preguntas: (1) ¿el esperado sale de la regla de registro_pruebas.md o de ejecutar el código?, (2) ¿fallaría si rompo el código? Dime qué cambio lo haría fallar, (3) ¿cubre algo que otra prueba no cubre? Entrégalo en una tabla con las columnas Prueba, Esperado sale de la regla, Fallaría si rompo el código, Aporta algo nuevo y Recomendación (conservar, corregir o descartar). Marca con [duda] lo que no puedas afirmar.
  ```

- **Decisión:** Aceptada con cambios
- **Por qué:** Copilot confirmó que todos los esperados salen de las reglas. Recomendó corregir dos pruebas, test_estado_stock_rechaza_entradas_invalidas y test_calcular_descuento_rechaza_subtotales_invalidos, porque esos casos no estaban en la tabla, los esperados eran correctos, así que corregí la tabla.
- **Verificación:** Abrí cada prueba marcada como débil o redundante y comprobé el problema. Anoté cada decisión en la sección 2 de registro_pruebas.md. pytest -q pasó 50 pruebas y ruff check . dio «All checks passed!».
- **Commit relacionado:** Ninguno

## Resumen de decisiones de las entradas 11 a 15 (semana 7)

| Decisión | Cantidad |
|---|---|
| Aceptadas | 2 |
| Aceptadas con cambios | 3 |
| Rechazadas | 0 |

## Errores que atraparon las pruebas (semana 7)

Esta semana ninguna prueba falló: las pruebas pasaron en cada fase. Los errores que atraparon fueron los que introduje a propósito. Con cinco cambios al código, uno a la vez, falló al menos una prueba en cada caso:

- Cambiar `cantidad > stock_actual` por `>=` en `ventas.py:48` hizo fallar `test_venta_de_todo_el_stock_deja_cero` y otras dos pruebas, porque vender todo el stock dejó de ser válido.
- Cambiar `stock <= stock_minimo` por `<` en `reglas.py:37` hizo fallar los casos `ultimo-por-pedir` y `minimo-valido-uno` de `test_estado_stock_clasifica_particiones_y_limites`.
- Cambiar `subtotal >= _UMBRAL_DESCUENTO` por `>` en `reglas.py:65` hizo fallar el caso `umbral-inclusivo`: 50.000 dejó de recibir descuento.
- Cambiar el porcentaje de 0.05 a 0.5 en `reglas.py:5`, o hacer que `calcular_descuento` devuelva siempre 0.0 en `reglas.py:68`, hizo fallar los casos `umbral-inclusivo` y `sobre-el-umbral` y la prueba `test_calcular_descuento_aplica_cinco_por_ciento`.

Después de cada cambio borre el error con `git restore`, y al final las pruebas pasaron y el código de `src/` quedó igual. Como las cinco mutaciones fueron detectadas, no hizo falta agregar ningún caso. Los problemas que sí encontré fueron de la suite y no del código, la revisión señaló dos pruebas redundantes y varios casos de entradas inválidas que no estaban en la tabla de casos.

## Reflexión final (semana 7)

Esta semana el asistente me ayudó más a diseñar y a revisar que a escribir código: comparó mis tablas de casos con las reglas, generó las pruebas parametrizadas y los datos sintéticos, y señaló pruebas redundantes. Donde dio más problemas fue en la cantidad: escribió pruebas con casos que no estaban en mi tabla, repitió algunos casos y en la primera versión de los datos se olvidó del cliente con nombre vacío. Aprendí que los esperados deben salir de la regla escrita y no de ejecutar el código, por eso no dejé que Copilot leyera `src/` al generar las pruebas. Romper el código a propósito me mostró que mi suite protege los bordes, como el 50.000 y el stock igual al mínimo, algo que no se ve solo porque las pruebas pasen. La próxima vez confirmaría las cifras de las reglas con el cliente antes de escribir la tabla y revisaría la redundancia de las pruebas apenas se generen.