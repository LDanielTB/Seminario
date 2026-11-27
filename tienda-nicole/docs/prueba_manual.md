# Lista de comprobación manual

## Preparación

1. Instala las dependencias y carga los productos de demostración siguiendo la
   sección **Ejecución** de [la propuesta del README](./propuesta_readme.md).
2. Inicia la aplicación y abre `http://127.0.0.1:5000/`.
3. La carga inicial tiene 12 productos sintéticos. Entre ellos están
   `Cuaderno de líneas` (12 unidades), `Papel de seda` (0) y
   `Taza con diseño de guayacán` (1).
4. Los formularios de venta y quejas incluyen su token CSRF automáticamente.
   No borres ese campo al enviar formularios.
5. El script de demostración repone el stock de esos productos, pero no borra
   quejas anteriores. Para probar los conteos de HU-07, usa una base nueva o
   meses sin quejas registradas.

## HU-01 — Registrar una venta

- [ ] Abre **Registrar venta** (`/venta`), selecciona `Taza con diseño de
  guayacán` y registra 1 unidad.
- [ ] Esperado: aparece `Venta registrada. Stock restante: 0.`.
- [ ] Abre el inventario (`/`) y confirma que la taza tiene 0 unidades.

## HU-02 — No dejar el stock en negativo

- [ ] En `/venta`, intenta vender 1 unidad de `Papel de seda`, que inicia con
  stock 0.
- [ ] Esperado: aparece `stock insuficiente`; el inventario sigue mostrando 0,
  nunca un valor negativo.

## HU-03 — Rechazar ventas de cero unidades

- [ ] Selecciona `Cuaderno de líneas` y prueba cantidad 0.
- [ ] El campo del navegador tiene `min="1"` y puede detener el envío antes de
  llegar al servidor. Para comprobar también la validación del servidor, usa
  las herramientas de desarrollo del navegador para omitir temporalmente la
  validación nativa del formulario y envía el valor 0.
- [ ] Esperado al llegar al servidor: aparece `cantidad inválida` y el stock
  permanece igual.

## HU-05 — Consultar las existencias

- [ ] Abre `/` y comprueba que la tabla muestra nombre, unidades y estado de
  cada producto.
- [ ] Confirma estos ejemplos de la carga demo: `Papel de seda` tiene 0 y está
  `agotado`; la taza tiene 0 y está `agotado` porque HU-01 ya vendió su única
  unidad; `Regla de madera` tiene 5 y está `por pedir`;
  `Marcador para pizarra` tiene 6 y está `suficiente`.
- [ ] Esperado: cada fila muestra las existencias persistidas en SQLite.

## HU-06 — Mostrar el motivo de una venta rechazada

- [ ] **Stock insuficiente:** intenta vender 13 unidades de `Cuaderno de
  líneas`, que inicia con 12. Esperado: `stock insuficiente`, sin cambio de
  stock.
- [ ] **Cantidad inválida:** prueba 0, -3, 1.5, texto y vacío. Los controles
  HTML pueden impedir algunos envíos; para verificar la respuesta del servidor,
  usa las herramientas de desarrollo para cambiar temporalmente el campo de
  cantidad a texto y omitir la validación nativa del formulario. Esperado:
  `cantidad inválida`, sin cambio de stock.
- [ ] **Producto no encontrado:** desde las herramientas de desarrollo, añade
  temporalmente al selector una opción con valor `Producto inexistente` y
  envíala con cantidad 1. Esperado: `producto no encontrado`; no se crea ni
  modifica ningún producto.

## HU-08 — Seguir vendiendo si una operación falla

- [ ] Intenta primero una venta superior al stock de `Cuaderno de líneas`.
- [ ] Esperado: la operación se rechaza y las existencias no cambian.
- [ ] Sin reiniciar el servidor, registra después una venta válida de 1 unidad
  de ese cuaderno.
- [ ] Esperado: la segunda venta se registra, muestra el stock restante y el
  inventario sigue respondiendo en `/`.

## HU-10 — Mantener el flujo de uso

- [ ] Desde el inventario, abre el formulario, selecciona un producto, indica
  una cantidad y confirma la venta.
- [ ] Esperado: el flujo sigue siendo seleccionar producto, indicar cantidad y
  confirmar; el resultado muestra el restante o el motivo del rechazo. No se
  requiere una cuenta de usuario.

## HU-07 — Comparar las quejas por mes (opcional, implementada)

- [ ] En meses sin quejas previas, registra una queja solo en el mes final y
  compara esos meses. En una base nueva, compara mayo con junio de 2026 y
  registra la queja final con fecha `2026-06-05`. Esperado:
  `meta no cumplida: de 0 a 1 queja`.
- [ ] Para la comparación normal, registra tres quejas con fechas de enero de
  2026 (por ejemplo, `2026-01-05`, `2026-01-10` y `2026-01-15`) y una queja
  con fecha de abril de 2026 (por ejemplo, `2026-04-05`).
- [ ] Compara `2026-01` con `2026-04`. Esperado:
  `meta cumplida: de 3 a 1 queja`.
- [ ] Registra una segunda queja en abril (por ejemplo, `2026-04-10`) y repite
  la comparación. Esperado:
  `meta no cumplida: de 3 a 2 quejas`.
- [ ] Para validar errores, usa las herramientas de desarrollo del navegador
  para omitir temporalmente la validación nativa; cambia el campo de fecha a
  texto y envía `2026-02-30`, o deja vacía la descripción. Esperado:
  `fecha inválida` o `descripción inválida`, respectivamente; no se registra
  la queja rechazada.
