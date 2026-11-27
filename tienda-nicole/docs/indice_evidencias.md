# Índice de evidencias

Este índice distingue los documentos de la versión anterior del proyecto de
las evidencias de la aplicación web final. Los enlaces son relativos a este
archivo. Una fila marcada como pendiente indica que el documento fuente no está
en el repositorio; no se sustituye por una fuente inventada.

| Módulo o fase | Tipo de evidencia | Documento o ubicación actual | Estado y evidencia |
|---|---|---|---|
| 1. Fundamentos | Propuesta del proyecto | [Pendiente: agregar a `docs/` el archivo original de propuesta del módulo 1 (Word o PDF)] | No se encontró en el árbol actual. La [propuesta del README](./propuesta_readme.md) no es la propuesta inicial del proyecto. |
| 2. Requisitos | Requisitos del proyecto | [README del proyecto](../README.md), [registro de pruebas](../registro_pruebas.md) | Contienen la historia HU-02 y reglas de la versión anterior; no son un documento de requisitos de la aplicación web final. El README registra la adaptación en su nota de la semana 5. |
| 2. Requisitos | Entrevista | [Pendiente: agregar a `docs/` el archivo original de entrevista del módulo 2 (Word o PDF)] | No se encontró en el repositorio ni en el historial local revisado. |
| 3. Diseño | Diseño | [diseno.md](./diseno.md) | Diseño de capas, rutas, contratos y decisiones. Commits relacionados: `60fd895`, `27d15b8` y `be6b450`. No hay entrada de bitácora del proyecto web final. |
| 3. Diseño | ADR | [adr-001-stack.md](./adr-001-stack.md) | Decisión de stack local. Commit relacionado: `60fd895`. |
| 4. Código | Implementación | [app.py](../src/tienda/app.py), [db.py](../src/tienda/db.py), [quejas.py](../src/tienda/quejas.py) | Código web en capas. Commits relacionados: `60fd895`, `27d15b8`, `9bf330c` y `be6b450`. La bitácora no documenta estas fases de implementación web. |
| 4. Código | Revisión de código y seguridad | [Revisión de la semana 6](../revision_seguridad.md), [revisión final](./revision_seguridad_final.md) | La revisión final del proyecto web está en el commit `6bb5c36`; la bitácora anterior sí registra la revisión de la semana 6 en la entrada 7, pero no la auditoría final de la web. |
| 5. Pruebas | Plan / casos de prueba | [plan_de_pruebas.md](./plan_de_pruebas.md), [registro_pruebas.md](../registro_pruebas.md) | El plan describe estrategia y conteo de la suite web; el registro contiene casos y reglas de la versión anterior. Plan web: commit `9bc65ba`. Las entradas 12–15 de la [bitácora](../bitacora_ia.md) describen el trabajo anterior, no las pruebas web. |
| 5. Pruebas | Pruebas de la aplicación web | [tests/test_app.py](../tests/test_app.py), [tests/web/](../tests/web) | Pruebas web agregadas en `7ce82c9` y ampliadas en `e1d9c61`. No hay una entrada de bitácora para estas pruebas. |
| 5. Pruebas | Prueba manual | [prueba_manual.md](./prueba_manual.md) | Checklist de historias de usuario; archivo presente en el árbol de trabajo, todavía sin commit. |
| 6. Operación | Guía de despliegue y ejecución | [guia_de_despliegue.md](./guia_de_despliegue.md), [README del proyecto](../README.md) | La guía documenta los pasos locales y una comprobación en copia temporal; commit `44805a5`. El README está modificado en el árbol de trabajo y sus instrucciones de base de datos requieren revisión. |
| 6. Operación | Plan de operación | [plan_de_operacion.md](./plan_de_operacion.md) | Procedimientos manuales, límites conocidos y decisiones pendientes; commit `042c938`. |
| 6. Operación | Pipeline | [Pendiente: agregar el workflow de CI bajo `.github/workflows/`] | No se encontró un workflow versionado ni evidencia de una ejecución de GitHub Actions. |
| Transversal | Bitácora de IA | [bitacora_ia.md](../bitacora_ia.md) | Contiene entradas hasta la semana 7; no contiene las fases de desarrollo de la aplicación web final. |
| Entrega final | Informe | [Pendiente: agregar a `docs/` el informe final de ocho secciones (`informe_final.md`)] | La plantilla disponible no está en el repositorio; el informe todavía no existe aquí. |
| Entrega final | Sustentación | [Pendiente: agregar a `docs/` la sustentación de máximo ocho diapositivas (`sustentacion.md`)] | Aún no existe el entregable. |
