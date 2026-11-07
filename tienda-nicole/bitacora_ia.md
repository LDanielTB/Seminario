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

## Resumen

| Decisión | Cantidad |
|---|---|
| Aceptadas | 2 |
| Aceptadas con cambios | 1 |
| Rechazadas | 0 |

## Errores que atraparon las pruebas

La prueba de cantidad `True` falló con la primera versión porque en Python `True` se comporta como `1`; se corrigió la validación y después pasaron las 11 pruebas. Para no fiarme solo de eso, probé a mano dos casos del README (vender 4 de 10 y vender 12 de 10) y revisé que la validación ocurriera antes de modificar el inventario.

## Reflexión final (5 a 8 líneas)

El asistente me ayudó más al escribir las pruebas y al proponer la implementación, me ahorró el trabajo repetitivo y me dejó concentrarme en revisar. Las pruebas atraparon que la primera versión aceptaba True como cantidad, un error que no habría visto leyendo el código por encima. También confirmé que hacer las pruebas primero obliga a pensar los casos límite antes de programar y  prendí que no basta con que el código se vea bien lo que lo valida es que las pruebas pasen sin modificarlas.