# Registro de pruebas: tabla de casos y pruebas de la IA

Proyecto: Aplicación de la tienda de Nicole (inventario y ventas)
Estudiante: Luis Daniel Tovar Beltran
Fecha: 2026-11-21

## 1. Tabla de casos

### Regla: registrar_venta(inventario, producto, cantidad). Descuenta unidades del stock sin dejarlo nunca en negativo

**Regla completa:** HU-02: «Como empleada del mostrador, quiero registrar una venta que descuente el stock sin dejarlo nunca en negativo para no vender lo que no tengo.» Según el contrato del README, la cantidad debe ser un entero mayor que 0 (no vale 0, negativos, decimales ni booleanos). Si la cantidad supera el stock, la venta se rechaza con ValueError «stock insuficiente» y el inventario no cambia. Si el producto no existe, se lanza KeyError. Ante cualquier error el inventario queda exactamente igual que antes. La función devuelve el stock restante.

| Técnica | Partición o límite | Entrada | Esperado | Prueba que lo cubre |
|---|---|---|---|---|
| Partición válida | Venta menor al stock | Cuaderno con 10, cantidad 4 | Devuelve 6 | test_venta_actualiza_stock_y_devuelve_restante |
| Límite | Última cantidad válida: igual al stock | Cuaderno con 10, cantidad 10 | Devuelve 0 | test_venta_de_todo_el_stock_deja_cero |
| Límite | Primera cantidad inválida por stock | Cuaderno con 10, cantidad 11 | ValueError «stock insuficiente»; el stock sigue en 10 | test_venta_primera_cantidad_mayor_al_stock_no_modifica_inventario [primera-cantidad-mayor-al-stock] |
| Límite | Primera cantidad válida | Cuaderno con 10, cantidad 1 | Devuelve 9 | test_venta_primera_cantidad_valida_devuelve_restante [primera-cantidad-valida] |
| Límite | Última cantidad inválida por valor | cantidad 0 | ValueError «cantidad inválida» | test_venta_de_cero_unidades_se_rechaza |
| Límite | Stock de una unidad | Cuaderno con 1, cantidad 1 | Devuelve 0 | test_venta_de_una_unidad_con_stock_de_una_deja_cero |
| Límite | Producto agotado: stock 0 y primera cantidad válida | producto con stock 0, cantidad 1 | ValueError «stock insuficiente»; inventario sin cambios | test_venta_de_producto_sin_stock_se_rechaza |
| Partición inválida | Cantidad negativa | cantidad -3 | ValueError «cantidad inválida» | test_cantidad_negativa_se_rechaza |
| Partición inválida | Cantidad decimal | cantidad 2.5 | ValueError «cantidad inválida» | test_cantidad_decimal_se_rechaza |
| Partición inválida | Cantidad booleana | cantidad True | ValueError «cantidad inválida» | test_cantidad_booleano_se_rechaza |
| Partición inválida | Cantidad como texto | cantidad "3" | ValueError «cantidad inválida» | test_venta_cantidad_texto_se_rechaza [cantidad-texto] |
| Partición inválida | Producto inexistente | producto ausente del inventario, cantidad 1 | KeyError | test_producto_inexistente_se_rechaza |
| Partición inválida | Orden de validación: producto inexistente y cantidad inválida | producto ausente, cantidad 0 | ValueError «cantidad inválida» | test_cantidad_invalida_se_rechaza_antes_de_buscar_producto |

**Ambigüedades encontradas:** La regla no dice qué error sale si el producto no existe y la cantidad también es inválida. Decisión: se valida primero la cantidad, así que sale ValueError, como en el contrato. Tampoco dice si se acepta una cantidad como texto numérico. Decisión: no, solo enteros. Tampoco define qué pasa si el inventario ya trae un stock negativo; se asume que eso nunca ocurre, como dice el contrato.

### Regla: estado_stock(stock, stock_minimo). Clasifica un producto como agotado, por pedir o suficiente

**Regla completa:** Un producto está «agotado» si su stock es 0. Está «por pedir» si su stock está entre 1 y el stock mínimo, ambos incluidos. Está «suficiente» si su stock es mayor que el stock mínimo. El stock debe ser un entero mayor o igual a 0 y el stock mínimo un entero mayor o igual a 1; si no, se lanza ValueError. Los booleanos no son valores válidos.

| Técnica | Partición o límite | Entrada | Esperado | Prueba que lo cubre |
|---|---|---|---|---|
| Partición válida | Agotado | stock 0, mínimo 5 | «agotado» | test_estado_stock_clasifica_particiones_y_limites [agotado] |
| Partición válida | Por pedir | stock 3, mínimo 5 | «por pedir» | test_estado_stock_clasifica_particiones_y_limites [interior-por-pedir] |
| Partición válida | Suficiente | stock 20, mínimo 5 | «suficiente» | test_estado_stock_clasifica_particiones_y_limites [interior-suficiente] |
| Límite | Primer valor de «por pedir» | stock 1, mínimo 5 | «por pedir» | test_estado_stock_clasifica_particiones_y_limites [primer-por-pedir] |
| Límite | Último valor de «por pedir» | stock 5, mínimo 5 | «por pedir» | test_estado_stock_clasifica_particiones_y_limites [ultimo-por-pedir] |
| Límite | Primer valor de «suficiente» | stock 6, mínimo 5 | «suficiente» | test_estado_stock_clasifica_particiones_y_limites [primer-suficiente] |
| Límite | Mínimo más pequeño válido | stock 1, mínimo 1 | «por pedir» | test_estado_stock_clasifica_particiones_y_limites [minimo-valido-uno] |
| Límite | Mínimo más pequeño válido, un valor más | stock 2, mínimo 1 | «suficiente» | test_estado_stock_clasifica_particiones_y_limites [minimo-uno-mas-uno] |
| Partición inválida | Stock negativo | stock -1, mínimo 5 | ValueError | test_estado_stock_rechaza_entradas_invalidas [stock-negativo] |
| Partición inválida | Stock mínimo en cero | stock 3, mínimo 0 | ValueError | test_estado_stock_rechaza_entradas_invalidas [minimo-cero] |
| Partición inválida | Stock mínimo negativo | stock 3, mínimo -2 | ValueError | test_estado_stock_rechaza_entradas_invalidas [minimo-negativo] |
| Partición inválida | Stock decimal | stock 2.5, mínimo 5 | ValueError | test_estado_stock_rechaza_entradas_invalidas [stock-decimal] |
| Partición inválida | Stock booleano | stock True, mínimo 5 | ValueError | test_estado_stock_rechaza_entradas_invalidas [stock-booleano] |
| Partición inválida | Stock como texto | stock "3", mínimo 5 | ValueError | test_estado_stock_rechaza_entradas_invalidas [stock-texto] |
| Partición inválida | Stock mínimo decimal | stock 3, mínimo 2.5 | ValueError | test_estado_stock_rechaza_entradas_invalidas [minimo-decimal] |
| Partición inválida | Stock mínimo booleano | stock 3, mínimo True | ValueError | test_estado_stock_rechaza_entradas_invalidas [minimo-booleano] |
| Partición inválida | Stock mínimo como texto | stock 3, mínimo "5" | ValueError | test_estado_stock_rechaza_entradas_invalidas [minimo-texto] |

**Ambigüedades encontradas:** La regla no dice si el stock igual al mínimo cuenta como «por pedir» o como «suficiente». Decisión: cuenta como «por pedir». Tampoco dice si el mínimo es el mismo para todos los productos. Decisión: se recibe como parámetro, así que puede ser distinto por producto. La regla tampoco define el mensaje del ValueError; las pruebas comprueban solo el tipo de error.

### Regla: calcular_descuento(subtotal, cliente_frecuente, en_promocion). Descuento por compra grande de un cliente frecuente

**Regla completa:** Un cliente frecuente recibe un descuento del 5 % sobre el subtotal si el subtotal es de 50.000 pesos o más y la compra no está en promoción. En cualquier otro caso el descuento es 0. La función devuelve el valor del descuento en pesos. El subtotal debe ser un entero mayor que 0; si no, se lanza ValueError. Los booleanos no son un subtotal válido.

| Técnica | Partición o límite | Entrada | Esperado | Prueba que lo cubre |
|---|---|---|---|---|
| Partición válida | Subtotal alto, frecuente, sin promoción | 80.000, frecuente, sin promoción | 4000.0 | test_calcular_descuento_aplica_cinco_por_ciento [r3-descuento-aplicable] |
| Partición válida | Subtotal bajo | 30.000, frecuente, sin promoción | 0.0 | test_calcular_descuento_cubre_decisiones_y_limites [frecuente-bajo-umbral] |
| Límite | Último valor sin descuento | 49.999, frecuente, sin promoción | 0.0 | test_calcular_descuento_cubre_decisiones_y_limites [ultimo-sin-descuento] |
| Límite | Primer valor con descuento | 50.000, frecuente, sin promoción | 2500.0 | test_calcular_descuento_cubre_decisiones_y_limites [umbral-inclusivo] |
| Límite | Un valor más sobre el borde | 50.001, frecuente, sin promoción | 2500.05 (con pytest.approx) | test_calcular_descuento_cubre_decisiones_y_limites [sobre-el-umbral] |
| Límite | Primer subtotal válido | 1, frecuente, sin promoción | 0.0 | test_calcular_descuento_cubre_decisiones_y_limites [primer-subtotal-valido] |
| Límite | Último subtotal inválido | 0, frecuente, sin promoción | ValueError | test_calcular_descuento_rechaza_subtotales_invalidos [subtotal-cero] |
| Partición inválida | Subtotal negativo | -5.000, frecuente, sin promoción | ValueError | test_calcular_descuento_rechaza_subtotales_invalidos [subtotal-negativo] |
| Partición inválida | Subtotal decimal | 50.000,5, frecuente, sin promoción | ValueError | test_calcular_descuento_rechaza_subtotales_invalidos [subtotal-decimal] |
| Partición inválida | Subtotal booleano | True, frecuente, sin promoción | ValueError | test_calcular_descuento_rechaza_subtotales_invalidos [subtotal-booleano] |
| Partición inválida | Subtotal como texto | "50000", frecuente, sin promoción | ValueError | test_calcular_descuento_rechaza_subtotales_invalidos [subtotal-texto] |

**Tabla de decisión** (condiciones: C1 = cliente frecuente, C2 = subtotal de 50.000 o más, C3 = compra sin promoción):

| Regla | C1 | C2 | C3 | Descuento | Entrada de ejemplo | Prueba que lo cubre |
|---|---|---|---|---|---|---|
| R1 | No | No importa | No importa | 0 % | 80.000, no frecuente, sin promoción → 0.0 | test_calcular_descuento_cubre_decisiones_y_limites [no-frecuente] |
| R2 | Sí | No | No importa | 0 % | 30.000, frecuente, sin promoción → 0.0 | test_calcular_descuento_cubre_decisiones_y_limites [frecuente-bajo-umbral] |
| R3 | Sí | Sí | Sí | 5 % | 80.000, frecuente, sin promoción → 4000.0 | test_calcular_descuento_aplica_cinco_por_ciento [r3-descuento-aplicable] |
| R4 | Sí | Sí | No | 0 % | 80.000, frecuente, en promoción → 0.0 | test_calcular_descuento_cubre_decisiones_y_limites [compra-en-promocion] |

La tabla completa tiene 8 combinaciones (2 × 2 × 2). Se simplificó a 4 reglas porque, si el cliente no es frecuente (R1) o el subtotal es menor a 50.000 (R2), las demás condiciones no cambian el resultado.

**Ambigüedades encontradas:** La regla no dice si el 50.000 incluye o no el borde. Decisión: «50.000 o más», así que el borde sí recibe descuento. Tampoco dice si el descuento se calcula sobre el subtotal completo o solo sobre lo que no está en promoción. Decisión: se aplica sobre el subtotal completo y solo si la compra no está en promoción. Tampoco dice si el descuento se redondea (en pesos colombianos no hay centavos). Decisión: no se redondea, se devuelve el valor exacto, por eso 50.001 da 2500.05. La regla no define qué pasa si cliente_frecuente o en_promocion no son booleanos. Decisión: se asume que siempre llegan como booleanos y no se prueban casos inválidos de esos dos argumentos. Tampoco define el mensaje del ValueError; las pruebas comprueban solo el tipo de error.

## 2. Pruebas de la IA descartadas o corregidas

**Prompt usado:** Prompts de la Fase 3 y de la Fase 5. La revisión se hizo sin abrir src/ y comparando cada prueba con la regla.

| Prueba generada | Decisión | Por qué | En su lugar |
|---|---|---|---|
| test_estado_stock_rechaza_entradas_invalidas: casos stock-texto, minimo-decimal, minimo-booleano y minimo-texto | Corregida | Pregunta 1: el esperado sí sale de la regla (stock y mínimo deben ser enteros), pero la tabla no tenía esas filas | Se conserva la prueba y se agregaron las cuatro filas a la tabla de estado_stock |
| test_calcular_descuento_rechaza_subtotales_invalidos: caso subtotal-texto | Corregida | Igual que la anterior: el esperado sale de la regla (el subtotal debe ser entero), pero la tabla no tenía la fila | Se conserva la prueba y se agregó la fila a la tabla de calcular_descuento |
| test_venta_sin_stock_se_rechaza_y_conserva_inventario | Conservada | Pregunta 3: parcialmente redundante, porque repite el caso de stock 0 con cantidad 1 que ya cubre test_venta_de_producto_sin_stock_se_rechaza. Se conserva porque pasa, no afecta el resultado de la suite y prefiero no borrar pruebas sin una razón de cobertura | Se mantiene sin cambios; la redundancia queda anotada aquí |
| test_cantidad_texto_se_rechaza | Conservada | Pregunta 3: parcialmente redundante, porque duplica test_venta_cantidad_texto_se_rechaza. Se conserva por la misma razón | Se mantiene sin cambios; la redundancia queda anotada aquí |
| test_venta_de_producto_con_stock_uno_deja_cero | Conservada | Repite en lógica test_venta_de_una_unidad_con_stock_de_una_deja_cero, pero es la que comprueba el uso del fixture de datos | Se conservan las dos, cada una con un propósito distinto |

**Valores de la columna Decisión:** Conservada, Corregida, Descartada .

La revisión no encontró esperados que salieran del código ni pruebas que pasaran con cualquier implementación. Las demás pruebas se conservaron porque cada una cubre una fila distinta de las tablas.

## 3. Romper el código a propósito

Hecho con GitHub Copilot (Fase 6); los comandos y resultados son los reales de esa sesión. Después de cada cambio se ejecutó pytest -q y se deshizo con git restore; al final, git diff de src/ quedó vacío y las 50 pruebas pasaron. No hizo falta agregar casos.

| Cambio introducido | Archivo y línea | ¿Alguna prueba falló? | Qué hice |
|---|---|---|---|
| `cantidad > stock_actual` por `cantidad >= stock_actual` | src/tienda/ventas.py:48 | Sí: test_venta_de_todo_el_stock_deja_cero, test_venta_de_una_unidad_con_stock_de_una_deja_cero y test_venta_de_producto_con_stock_uno_deja_cero | Nada: la suite protege ese borde |
| `stock <= stock_minimo` por `stock < stock_minimo` | src/tienda/reglas.py:37 | Sí: test_estado_stock_clasifica_particiones_y_limites [ultimo-por-pedir] y [minimo-valido-uno] | Nada: la suite protege ese borde |
| `subtotal >= _UMBRAL_DESCUENTO` por `subtotal > _UMBRAL_DESCUENTO` | src/tienda/reglas.py:65 | Sí: test_calcular_descuento_cubre_decisiones_y_limites [umbral-inclusivo] | Nada: la suite protege el borde de 50.000 |
| Porcentaje `0.05` por `0.5` | src/tienda/reglas.py:5 | Sí: test_calcular_descuento_cubre_decisiones_y_limites [umbral-inclusivo] y [sobre-el-umbral], y test_calcular_descuento_aplica_cinco_por_ciento [r3-descuento-aplicable] | Nada: la suite protege el valor de la tasa |
| calcular_descuento devuelve siempre `0.0` | src/tienda/reglas.py:68 | Sí: test_calcular_descuento_cubre_decisiones_y_limites [umbral-inclusivo] y [sobre-el-umbral], y test_calcular_descuento_aplica_cinco_por_ciento [r3-descuento-aplicable] | Nada: la suite detecta una función que no calcula |

## 4. Datos de prueba

**Origen:** sintéticos generados con IA, en el fixture de tests/conftest.py. Confirmo que no hay datos de personas reales.

**Casos difíciles incluidos:** 12 productos y 8 clientes ficticios con contexto local. Incluyen nombres con tilde y ñ, un nombre con apóstrofo, un cliente con nombre vacío, un cliente sin teléfono, un producto con stock 0, un producto con stock 1 y un stock de 10.000. Los teléfonos usan un formato ficticio de 300 000 00 01 en adelante. Tres pruebas usan el fixture, venta de un producto con stock 1, venta de un producto con tilde y venta de un producto sin stock.