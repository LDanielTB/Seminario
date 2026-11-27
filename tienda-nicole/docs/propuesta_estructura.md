# Propuesta de estructura del repositorio

**Proyecto:** Tienda de Nicole (`tienda-nicole/` dentro de `Seminario/`)
**Rama:** `proyecto-final`
**Criterio:** Cambio mínimo. Lo que ya está en un lugar razonable y funcional no se mueve para no romper citas ni historial.

---

## 1. Árbol actual vs. árbol propuesto

### Árbol actual (`tienda-nicole/` sin `.venv` ni cachés)

```text
Seminario/
├── .gitignore                      # Duplicado parcial de nivel superior
├── requirements.txt                # Duplicado antiguo (solo pytest)
└── tienda-nicole/
    ├── .env.example
    ├── .github/
    │   └── workflows/
    │       └── ci.yml
    ├── .gitignore
    ├── README.md
    ├── bitacora_ia.md
    ├── data/
    │   └── tienda.db               # Local, no versionada
    ├── docs/
    │   ├── adr-001-stack.md
    │   ├── diseno.md
    │   ├── guia_de_despliegue.md
    │   ├── indice_evidencias.md
    │   ├── plan_de_operacion.md
    │   ├── plan_de_pruebas.md
    │   ├── propuesta_readme.md     # Borrador sin seguimiento en Git
    │   ├── prueba_manual.md
    │   ├── revision_seguridad_final.md
    │   └── sustentacion/
    │       ├── diapositivas.md
    │       └── preguntas_ensayo.md
    ├── informe_final.md
    ├── pyproject.toml
    ├── pytest.ini
    ├── registro_pruebas.md
    ├── requirements.txt
    ├── revision_seguridad.md
    ├── scripts/
    │   └── cargar_datos_demo.py
    ├── src/
    │   └── tienda/
    │       ├── __init__.py
    │       ├── app.py
    │       ├── db.py
    │       ├── quejas.py
    │       ├── reglas.py
    │       └── ventas.py
    ├── static/
    │   └── css/
    │       └── pico.min.css
    ├── templates/
    │   ├── base.html
    │   ├── inventario.html
    │   ├── quejas.html
    │   └── venta.html
    └── tests/
        ├── conftest.py
        ├── test_app.py
        ├── test_reglas.py
        ├── test_ventas.py
        ├── test_ventas_casos.py
        └── web/
            ├── conftest.py
            ├── test_db.py
            ├── test_inventario_gestion.py
            ├── test_quejas.py
            ├── test_quejas_bordes.py
            ├── test_routes.py
            └── test_security.py
```

### Árbol propuesto (cambio mínimo)

La estructura interna de `tienda-nicole/` (`src/`, `tests/`, `templates/`, `static/`, `scripts/`, `data/`, `.github/`, `docs/`) **se conserva intacta** porque ya sigue una organización en capas estándar y todas sus rutas están citadas en el CI, las pruebas y los documentos de entrega.

Los únicos cambios propuestos son:
1. Completar `tienda-nicole/.gitignore` agregando `.ruff_cache/` e `instance/` sin eliminar reglas existentes.
2. Evaluar qué hacer con `Seminario/requirements.txt` y `Seminario/.gitignore` en la carpeta superior (ver sección 5).
3. Evaluar si `docs/propuesta_readme.md` se conserva como borrador histórico o se descarta una vez integrado en `README.md`.

---

## 2. Tabla de movimientos, eliminaciones o ajustes propuestos

| Origen | Destino / Acción | Razón | Referencias que habría que actualizar | Riesgo |
|---|---|---|---|---|
| `tienda-nicole/.gitignore` | Agregar `.ruff_cache/` e `instance/` | Evitar que la caché de Ruff o una base temporal en `instance/` aparezcan como archivos sin seguimiento. | Ninguna. | Muy bajo (solo añade reglas nuevas, no borra ninguna existente). |
| `docs/propuesta_readme.md` | Conservar o eliminar (a decisión del usuario) | Es un borrador previo sin commit; `README.md` sigue siendo el archivo principal. | Ninguna si se conserva; si se elimina, revisar cita en `docs/prueba_manual.md` (línea 6) y `docs/indice_evidencias.md` (línea 10). | Bajo, pero `docs/prueba_manual.md` lo enlaza actualmente. |
| `Seminario/requirements.txt` | Mantener o eliminar con `git rm` (a decisión del usuario) | Es una lista antigua solo de `pytest` que puede confundir frente a `tienda-nicole/requirements.txt`. | Ninguna en `tienda-nicole/` ni en `.github/workflows/ci.yml`. | Bajo (solo verificar que nadie instale desde la raíz superior). |
| `Seminario/.gitignore` | Mantener o sincronizar con `tienda-nicole/.gitignore` | En la raíz del repositorio Git ayuda a ignorar `.venv/` y cachés en la carpeta superior `Seminario/`. | Ninguna. | Bajo (no debe borrarse si `.venv/` sigue en `Seminario/.venv/`). |

> **Nota:** No se propone mover `src/`, `tests/`, `templates/`, `static/`, `scripts/`, `docs/*.md` ni ningún archivo de la raíz de `tienda-nicole/`.

---

## 3. Archivos que NO se mueven y por qué

### Archivos protegidos (no se modifican, borran, renombran ni mueven)
- `bitacora_ia.md`
- `registro_pruebas.md`
- `revision_seguridad.md`
- `src/tienda/ventas.py`
- `src/tienda/reglas.py`
- `tests/test_ventas.py`
- `tests/test_reglas.py`
- `tests/test_ventas_casos.py`
- `tests/conftest.py`
- `pyproject.toml`
- `pytest.ini`

### Archivos y carpetas citados en los archivos protegidos (comprobado con `grep`)
- `src/` y `tests/` (citados en `bitacora_ia.md`, `registro_pruebas.md`, `revision_seguridad.md` y `pyproject.toml`).
- `README.md`, `requirements.txt`, `.gitignore`, `.env.example` (citados en `bitacora_ia.md` y `revision_seguridad.md`).

### Archivos citados en el informe, CI y documentación de entrega
- `docs/adr-001-stack.md`, `docs/diseno.md`, `docs/guia_de_despliegue.md`, `docs/indice_evidencias.md`, `docs/plan_de_operacion.md`, `docs/plan_de_pruebas.md`, `docs/revision_seguridad_final.md` (enlazados desde `informe_final.md`, `docs/indice_evidencias.md` y `docs/sustentacion/diapositivas.md`).
- `.github/workflows/ci.yml` (configurado con `working-directory: tienda-nicole` y rutas `src`, `requirements.txt`).
- `scripts/cargar_datos_demo.py`, `templates/*.html`, `static/css/pico.min.css` (citados en `docs/diseno.md` y `docs/guia_de_despliegue.md`).

---

## 4. Qué se deja de versionar y reglas de `.gitignore`

Según `git ls-files`, actualmente **no** hay `.env`, `.db`, `__pycache__`, `.pytest_cache`, `.ruff_cache` ni `.venv` versionados en Git (solo `.env.example`, que es una plantilla sin secretos).

### Lista final propuesta para `tienda-nicole/.gitignore`
Se conservan todas las reglas actuales y se añaden únicamente `.ruff_cache/` e `instance/`:

```gitignore
.venv/
__pycache__/
.pytest_cache/
.ruff_cache/
.env
*.db
*.sqlite3
instance/
```

---

## 5. Qué hacer con los archivos duplicados de la carpeta superior `Seminario/`

1. **`Seminario/.gitignore`:** **Conservarlo** (no borrarlo). Como la raíz real del repositorio Git es `Seminario/` y el entorno virtual está en `Seminario/.venv/`, este `.gitignore` evita que `.venv/`, `__pycache__/` o `.pytest_cache/` de la carpeta superior aparezcan en `git status`. Si se desea, se pueden añadir `*.db` y `.ruff_cache/` sin quitar ninguna regla actual.
2. **`Seminario/requirements.txt`:** Contiene solo `pytest==9.2.0` y sus dependencias transitivas (`colorama`, `iniconfig`, `packaging`, `pluggy`, `Pygments`), mientras que `tienda-nicole/requirements.txt` contiene las dependencias reales (`Flask==3.1.3`, `pytest==9.2.0`, `pytest-cov==7.1.0`, `ruff==0.17.5`, `pip-audit==2.10.1`). **Propuesta:** eliminarlo con `git rm` (solo si el usuario lo aprueba) o dejarlo como archivo histórico aclarando en el `README` que las dependencias se instalan desde `tienda-nicole/requirements.txt`.

---

## 6. Convención de nombres para `docs/`

Los documentos actuales en la raíz de `docs/` (`adr-001-stack.md`, `diseno.md`, `guia_de_despliegue.md`, `indice_evidencias.md`, `plan_de_operacion.md`, `plan_de_pruebas.md`, `revision_seguridad_final.md`) **se mantienen en su ubicación actual** porque están enlazados en `informe_final.md`, `docs/indice_evidencias.md` y `docs/sustentacion/diapositivas.md`.

Para documentos **nuevos** en adelante:
- `docs/sustentacion/` — material de exposición (`diapositivas.md`, `preguntas_ensayo.md`).
- `docs/modulos/` — entregas o anexos de módulos anteriores (por ejemplo, si se agregan la propuesta del módulo 1 o la entrevista del módulo 2 pendientes en `docs/indice_evidencias.md`).
- Nombres en `snake_case` o `kebab-case` en minúsculas, sin espacios ni tildes (ej. `propuesta_estructura.md`).
