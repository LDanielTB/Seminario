# Informe de revisión de código y seguridad

Proyecto: Aplicación de la tienda de Nicole (inventario y ventas)  
Estudiante: Luis Daniel Tovar Beltran  
Fecha: 2026/11/14  
Commit revisado: `2dd25ff0cd26d285db4325b46bc2efaa421e9c97`

## 1. Herramientas y criterios

- **Python:** 3.12.10.
- **Pruebas:** pytest 9.2.0.
- **Linter:** ruff 0.17.5, con las reglas E, F, B y S. `S101` se ignora solo en `tests/`, según `pyproject.toml`.
- **Auditoría de dependencias:** pip-audit 2.10.1. `pip-audit -r requirements.txt` informó `No known vulnerabilities found`. La auditoría inicial del entorno encontró 12 vulnerabilidades conocidas en pip 25.0.1; se actualizó pip a 26.3 y la ejecución posterior de `pip-audit` informó `No known vulnerabilities found`.
- **Versiones fijadas en `requirements.txt`:** pytest 9.2.0, ruff 0.17.5 y pip-audit 2.10.1.
- **Lista de revisión:** corrección y pruebas, diseño y legibilidad, y seguridad (inyección, secretos, contraseñas, control de acceso y dependencias).
- **Revisión con IA:** GitHub Copilot en VS Code, agente `security-review`; prompt completo en la entrada 7 de `bitacora_ia.md`.

### Puntos de seguridad revisados

| Punto | ¿Aplica? | Resultado |
|---|---|---|
| Inyección (consultas con parámetros) | No | El código revisado trabaja con un diccionario en memoria; no hay base de datos ni consultas. |
| Secretos (código, historial, `.gitignore`, `.env.example`) | Sí | La revisión de IA informó que no detectó indicadores de secretos en los 15 commits examinados. `.gitignore` excluye `.env` y `.env.example` indica que el proyecto aún no usa variables. Esto no confirma si alguna clave se expuso por otros medios o fue rotada; véase «Claves expuestas». |
| Contraseñas (scrypt, bcrypt o argon2 con sal) | No | El proyecto no tiene usuarios ni guarda contraseñas. |
| Control de acceso (rol verificado y prueba de abuso) | No | La funcionalidad revisada es una función local de lógica, sin usuarios, roles ni operaciones restringidas. |
| Dependencias (existencia, necesidad, versión fijada, pip-audit) | Sí | Las tres dependencias directas están fijadas. La auditoría del archivo de requisitos y la auditoría final del entorno no encontraron vulnerabilidades conocidas. |

## 2. Tabla de hallazgos

| Id | Archivo y línea | Problema | Categoría (OWASP o tipo) | Severidad | Corrección | Commit |
|---|---|---|---|---|---|---|
| — | — | No se reportaron hallazgos confirmados ni sospechas reportables en el alcance revisado. | — | — | No aplica | — |

**Severidad:** alta (permite acceder o cambiar datos sin permiso, o expone secretos), media (error probable o riesgo con condiciones), baja (estilo o mantenibilidad).

### Avisos del linter no corregidos

| Regla | Archivo y línea | Por qué se mantiene |
|---|---|---|
| S101 (excepción configurada; no fue un aviso de `ruff check .`) | `tests/test_ventas.py:14-83` | `assert` es la forma normal de comprobar resultados en pytest. La excepción se limita a `tests/`; `ruff check .` informó `All checks passed!`. |

## 3. Revisión con IA

**Prompt usado:** entrada 7 de `bitacora_ia.md`:

```text
Fase 2, revisión (solo lectura, no edites archivos): revisa src/tienda/ventas.py, tests/test_ventas.py, requirements.txt, .gitignore y pyproject.toml con tres criterios: (1) corrección y pruebas, (2) diseño y legibilidad, (3) seguridad: inyección, secretos (también en el historial de git), contraseñas, control de acceso y dependencias. Entrega una tabla con Id, Archivo y línea, Problema, Categoría (OWASP o tipo), Severidad (alta, media o baja) y Corrección sugerida. Sepárala en "Problemas seguros" y "Sospechas". Al final indica qué puntos de seguridad no aplican y por qué.
```

| Hallazgo de la IA | ¿Real o falso positivo? | Cómo lo verifiqué |
|---|---|---|
| Ninguno reportado. | No aplica. | La revisión de IA no encontró problemas confirmados ni sospechas reportables. |

**Lo que la IA no encontró:** [Completar por el autor: indicar si encontró algún problema que no apareció en la revisión o dejar su propia explicación de por qué no hubo otros hallazgos.]

## 4. Pendientes

| Pendiente | Por qué no se corrigió todavía | Plan |
|---|---|---|
| Revisar inyección al añadir persistencia | El código revisado aún no tiene base de datos ni consultas. | Repetir la revisión si se agrega persistencia. |
| Revisar control de acceso al añadir usuarios o roles | La función revisada no tiene usuarios ni operaciones restringidas. | Revisarlo cuando exista esa funcionalidad. |
| Confirmar si alguna clave fue expuesta fuera del historial visible y, en tal caso, si fue rotada | No se puede verificar solo con el código e historial revisados. | Confirmación del autor. |

**Claves expuestas:** [Por confirmar por el autor: la revisión del código e historial visible no detectó indicadores, pero no permite comprobar exposiciones por otros medios ni confirmar rotaciones.]
