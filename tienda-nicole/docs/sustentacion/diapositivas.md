---
marp: true
theme: default
paginate: true
style: |
  section {
    font-size: 1.4rem;
  }
  section h1 {
    font-size: 2rem;
    color: #1a5276;
  }
  section h2 {
    font-size: 1.6rem;
    color: #1a5276;
  }
  .evidence {
    font-size: 0.9rem;
    color: #555;
    border-left: 3px solid #1a5276;
    padding-left: 0.5rem;
  }
---

# Tienda de Nicole
## Inventario y ventas con verificación asistida por IA

**Luis Daniel Tovar Beltran**
Seminario de Programación — 2026

<!--
⏱ 1 minuto

📋 MOSTRAR EN VIVO:
  - Ningún comando. Esta diapositiva es introductoria.

📸 CAPTURAS PENDIENTES:
  - [captura pendiente: pantalla principal de la aplicación corriendo en http://127.0.0.1:5000/ con al menos un producto en el inventario — guardar como cap01_inventario.png]
-->

---

## 1 · Problema y usuario

**Nicole** lleva el inventario de su tienda de barrio a mano.

- ❌ Vende productos sin stock → queda en negativo
- ❌ No sabe cuándo reabastecer
- ❌ No tiene registro de reclamos de clientes

**Solución pedida:** aplicación web local — sin cuenta, sin Internet, sin servidor remoto.

[captura pendiente: cap01_inventario.png]

<!--
⏱ 1 minuto

📋 MOSTRAR EN VIVO:
  - Abrir http://127.0.0.1:5000/ en el navegador.
  - Señalar la columna "estado": agotado / por pedir / suficiente.

📸 CAPTURAS PENDIENTES:
  - [captura pendiente: tabla del inventario con los tres estados visibles (agotado, por pedir, suficiente) — guardar como cap01_inventario.png]
-->

---

## 2 · Solución y arquitectura

```
Presentación   app.py + plantillas HTML + Pico.css
     │
Lógica         ventas.py · reglas.py · quejas.py
     │
Datos          db.py + SQLite (archivo local)
```

- Flask 3.1.3 · SQLite · Jinja2 · Pico.css 2.1.1
- Servidor enlazado **solo** a `127.0.0.1`
- 3 rutas: `/` inventario · `/venta` · `/quejas`

> Decisión de stack: `docs/adr-001-stack.md` — commit `60fd895`

<!--
⏱ 1 minuto

📋 MOSTRAR EN VIVO:
  - Abrir docs/adr-001-stack.md y leer la tabla de alternativas consideradas (FastAPI, Django, Tkinter, JSON).
  - Ruta del archivo: tienda-nicole/docs/adr-001-stack.md

📸 CAPTURAS PENDIENTES:
  - [captura pendiente: diagrama de capas del archivo docs/diseno.md, sección "1. Capas y responsabilidades" — guardar como cap02_arquitectura.png]
-->

---

## 3 · IA en el ciclo de vida (semanas 5–7)

| Fase | Qué se hizo con IA | Evidencia |
|------|-------------------|-----------|
| **Pruebas primero** | 11 casos de `registrar_venta` antes de escribir código | Bitácora entrada 1 · commit `6b12cfc` |
| **Implementación** | Primera versión — error de `True` detectado por prueba | Bitácora entrada 2 · commit `3e58406` |
| **Linter + auditoría** | Ruff, pip-audit, docstrings Google | Bitácora entradas 5–9 · commit `2dd25ff` |
| **Reglas de negocio** | `estado_stock`, `calcular_descuento`, 50 pruebas parametrizadas | Bitácora entradas 11–13 · commit `b63a3e9` |
| **Datos sintéticos** | 12 productos y 8 clientes ficticios, casos difíciles | Bitácora entrada 14 · commit `13e0bc6` |
| **Revisión final** | 116 pruebas · CVE Flask 3.1.2 → 3.1.3 | `docs/revision_seguridad_final.md` · commit `c5c26e2` |

<!--
⏱ 3 minutos

📋 MOSTRAR EN VIVO:
  1. Abrir bitacora_ia.md, entrada 1 (líneas 10–31) — leer el prompt y la decisión.
     Ruta: tienda-nicole/bitacora_ia.md
  2. Ejecutar en terminal:
       cd tienda-nicole
       git show --stat 6b12cfc
     (muestra que solo se creó tests/test_ventas.py, sin tocar ventas.py)
  3. Ejecutar:
       git show --stat 3e58406
     (muestra que se agregó la implementación en ventas.py)
  4. Ejecutar:
       .\.venv\Scripts\python.exe -m pytest -q
     (debe mostrar 116 passed)

📸 CAPTURAS PENDIENTES:
  - [captura pendiente: salida de git show --stat 6b12cfc mostrando solo test_ventas.py — guardar como cap03_commit_rojo.png]
  - [captura pendiente: salida de pytest -q con "116 passed" — guardar como cap03_116_pruebas.png]
-->

---

## 5 · Mi mejor caso: `True` como cantidad válida

**Qué propuso la IA**
```python
# Primera versión — INCORRECTA
if not isinstance(cantidad, int) or cantidad <= 0:
    raise ValueError("cantidad inválida")
```
`True` pasaba la validación porque `isinstance(True, int)` es `True` en Python.

**La prueba que lo detectó** (`tests/test_ventas.py`, línea 79)
```python
def test_cantidad_booleano_se_rechaza(inventario):
    with pytest.raises(ValueError) as error:
        registrar_venta(inventario, "Cuaderno", True)
    assert error.value.args == ("cantidad inválida",)
```

<!--
⏱ 1,5 minutos

📋 MOSTRAR EN VIVO:
  1. Abrir tests/test_ventas.py, líneas 79–83.
     Ruta: tienda-nicole/tests/test_ventas.py#L79-L83
  2. Abrir src/tienda/ventas.py, línea 15:
       return type(valor) is int
     Señalar el comentario de la línea 14 que explica por qué no se usa isinstance.
     Ruta: tienda-nicole/src/tienda/ventas.py#L14-L15

📸 CAPTURAS PENDIENTES:
  - [captura pendiente: test_ventas.py con test_cantidad_booleano_se_rechaza visible (líneas 79–83) — guardar como cap05_prueba_bool.png]
  - [captura pendiente: ventas.py línea 14–15 con el comentario de bool/int visible — guardar como cap05_fix_bool.png]
-->

---

## 6 · Del error a la corrección

**El error:** `bool` hereda de `int` en Python → `isinstance(True, int)` es `True`

```python
# Versión correcta — ventas.py línea 15
return type(valor) is int   # bool no pasa: type(True) is bool
```

**Flujo TDD que lo atrapó:**

```
pytest → FAIL  (True aceptado como 1)
      ↓
Cambio: isinstance → type(x) is int
      ↓
pytest → PASS  (11/11 pruebas en verde)
```

> Bitácora entrada 2 · commit `3e58406` · [`src/tienda/ventas.py` L5–L15](../../src/tienda/ventas.py)

<!--
⏱ 1,5 minutos

📋 MOSTRAR EN VIVO:
  1. En terminal, ejecutar la prueba sola para ver que hoy pasa:
       cd tienda-nicole
       .\.venv\Scripts\python.exe -m pytest tests/test_ventas.py::test_cantidad_booleano_se_rechaza -v
  2. Abrir bitacora_ia.md, entrada 2 (líneas 32–48), leer la sección "Decisión: Aceptada con cambios".
     Ruta: tienda-nicole/bitacora_ia.md#L45-L48

📸 CAPTURAS PENDIENTES:
  - [captura pendiente: salida de pytest para test_cantidad_booleano_se_rechaza mostrando PASSED — guardar como cap06_prueba_pasa.png]
-->

---

## 7 · Decisión ética: datos personales y Ley 1581 de 2012

**¿Qué datos maneja la aplicación?**
- Solo nombres de productos y cantidades de stock
- **No** guarda nombres de clientes, teléfonos ni datos personales

**Medidas concretas en el código:**
| Medida | Dónde |
|--------|-------|
| Datos de prueba 100 % ficticios | `tests/conftest.py` L1–65 · commit `13e0bc6` |
| `.env` y `*.db` fuera de Git | `.gitignore` |
| Teléfonos no reales (rango `300 000 00 01–08`) | `tests/conftest.py` L26–64 |
| Sin secretos fijos en el código | `src/tienda/app.py` — `SECRET_KEY` del entorno |

> `informe_final.md` Sección 6 · [`docs/indice_evidencias.md`](../indice_evidencias.md)

<!--
⏱ 1 minuto

📋 MOSTRAR EN VIVO:
  1. Abrir .gitignore y señalar las líneas que excluyen .env y *.db.
     Ruta: tienda-nicole/.gitignore
  2. Abrir tests/conftest.py, señalar que los teléfonos son ficticios (líneas 26, 31, 36, etc.)
     Ruta: tienda-nicole/tests/conftest.py

📸 CAPTURAS PENDIENTES:
  - [captura pendiente: .gitignore con las líneas de .env y *.db visibles — guardar como cap07_gitignore.png]
-->

---

## 8 · Qué aprendí · Qué haría distinto

**Lo que aprendí**
- Las pruebas primero obligan a pensar los bordes **antes** de programar
- La IA se equivoca en detalles del lenguaje (`True` como `int`); las pruebas los atrapan
- Una revisión sin hallazgos no prueba que todo esté bien — hay que verificar con otras herramientas

**Qué haría distinto**
- Bitácora desde el primer día de la aplicación web (quedaron fases sin registrar)
- Confirmar el umbral de stock mínimo con Nicole antes de fijar `STOCK_MINIMO = 5`
- Push al repositorio remoto desde el inicio para tener el pipeline en verde como evidencia

> Reflexiones completas: [`bitacora_ia.md`](../../bitacora_ia.md) — semanas 5, 6 y 7

<!--
⏱ 1 minuto

📋 MOSTRAR EN VIVO:
  - Abrir bitacora_ia.md, sección "Reflexión final (semana 7)" (líneas 307–309).
    Ruta: tienda-nicole/bitacora_ia.md#L307-L309
  - No ejecutar comandos: esta diapositiva es de cierre.

📸 CAPTURAS PENDIENTES:
  - Ninguna captura adicional para esta diapositiva.
-->
