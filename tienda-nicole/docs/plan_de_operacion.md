# Plan de operación local

## Alcance y responsables

La aplicación es de uso local, con Flask y una base SQLite en un archivo. No
se ha configurado un servidor de producción, monitorización ni operación
remota. El punto de entrada enlaza el servidor a `127.0.0.1` y deja `debug`
desactivado ([app.py](../src/tienda/app.py), commit `60fd895`). La bitácora
disponible no registra las fases de desarrollo web, por lo que no se cita una
entrada inexistente ([bitacora_ia.md](../bitacora_ia.md)).

| Rol | Responsabilidad |
|---|---|
| Nicole, usuaria | Usar la interfaz y comunicar fallos o diferencias de datos al desarrollador. |
| Luis Daniel Tovar Beltran, desarrollador | Revisar el reporte, respaldar los datos antes de intervenir, diagnosticar la aplicación y validar cualquier cambio. |

El canal y el tiempo esperado para comunicar o atender incidentes están
[por confirmar].

## Inicio y detención

Los pasos de instalación y ejecución se describen en la
[guía de despliegue](./guia_de_despliegue.md). Para uso normal, inicia la
aplicación desde PowerShell según esa guía y detén el proceso con Ctrl+C en la
misma terminal. No expongas el servidor a la red. Si se usa `SECRET_KEY`
generada automáticamente, las sesiones dejan de ser válidas al reiniciar; una
clave configurada debe mantenerse fuera de Git ([app.py](../src/tienda/app.py),
commit `60fd895`).

## Copia de seguridad y restauración

La ruta de la base es `TIENDA_DB` o `data/tienda.db`; SQLite crea el archivo
localmente y las operaciones de venta se guardan en una transacción
([app.py](../src/tienda/app.py), [db.py](../src/tienda/db.py), commit
`60fd895`). No existe en el proyecto un comando de copia, programación de
respaldos ni restauración automática. La frecuencia, retención y ubicación
segura de las copias están [por confirmar].

Procedimiento manual recomendado para un archivo de base de datos local:

1. Detén la aplicación con Ctrl+C para evitar copiar el archivo mientras está
   abierto para escritura.
2. Copia el archivo configurado en `TIENDA_DB` a una ubicación de respaldo
   aprobada. Si la variable no está definida, el archivo predeterminado es
   `data\tienda.db`.
3. Conserva la copia original hasta verificar el respaldo. La política de
   nombres, retención y cifrado está [por confirmar].
4. Para restaurar, detén la aplicación, conserva una copia del archivo actual
   para diagnóstico y sustituye el archivo de la base por el respaldo elegido.
   Reinicia la aplicación y comprueba el inventario y una operación de lectura.
   Prueba el registro de ventas únicamente con datos aprobados para esa
   comprobación; los datos de prueba y el procedimiento formal están
   [por confirmar].

El esquema se crea si no existe, pero no hay evidencia de un mecanismo de
migraciones entre versiones ([db.py](../src/tienda/db.py), commit `60fd895`).
Antes de actualizar el código, confirma que el esquema del respaldo sea
compatible; esa matriz de compatibilidad está [por confirmar].

## Registro de errores y respuesta a fallos

No hay registro persistente de errores ni panel de monitorización. Si falta
`SECRET_KEY`, el código emite un aviso mediante el logger de Python; los errores
de SQLite pueden propagarse desde las rutas ([app.py](../src/tienda/app.py),
[db.py](../src/tienda/db.py), commit `60fd895`). Conserva la salida de la
terminal y anota los pasos que precedieron al fallo en el canal de incidencias,
que está [por confirmar]. No incluyas secretos ni datos personales en el
reporte.

Si la aplicación deja de responder o los datos parecen inconsistentes:

1. No repitas una operación de escritura si no sabes si alcanzó a completarse.
2. Detén la aplicación y conserva una copia del archivo de base actual antes
   de intentar reparaciones.
3. Registra el mensaje observado, la hora local y los pasos reproducibles, sin
   editar manualmente la base de datos.
4. El desarrollador revisa el estado y decide si hace falta restaurar un
   respaldo. No hay recuperación automática ni procedimiento de reparación
   implementado.
5. Después de una corrección o restauración, ejecuta las comprobaciones del
   [plan de pruebas](./plan_de_pruebas.md) antes de volver al uso habitual.

La transacción de venta y la restricción `CHECK (stock >= 0)` protegen la
actualización de inventario frente a rechazos y stock negativo; esto no
reemplaza las copias de seguridad ([db.py](../src/tienda/db.py), commit
`60fd895`).

## Actualización de dependencias y cambios

Las versiones instaladas deben corresponder a
[requirements.txt](../requirements.txt). No hay un proceso automático de
actualización. Antes de cambiar dependencias, el desarrollador debe revisar la
versión propuesta, actualizar el archivo de requisitos de forma controlada y
ejecutar pytest, Ruff y pip-audit según el
[plan de pruebas](./plan_de_pruebas.md). La frecuencia de revisión y la ventana
de mantenimiento están [por confirmar]. No agregues dependencias sin aprobar
el cambio.

Los cambios de código se prueban primero en una copia no operativa o con una
base temporal y se validan antes de reemplazar la versión usada. La existencia
de un entorno de staging y el proceso de autorización de cambios están
[por confirmar]. No existe un pipeline automatizado versionado bajo
`.github/workflows/`; las validaciones documentadas se ejecutan manualmente
([plan de pruebas](./plan_de_pruebas.md)).

## Evidencia y límites

La configuración local y las transacciones pueden revisarse en
[app.py](../src/tienda/app.py) y [db.py](../src/tienda/db.py), commit
`60fd895`. Los comandos para instalación y ejecución están en la
[guía de despliegue](./guia_de_despliegue.md), cuya prueba temporal consta en
ese documento. La [bitácora](../bitacora_ia.md) no contiene entradas para la
implementación web; no se atribuyen entradas ni resultados a esa bitácora.
