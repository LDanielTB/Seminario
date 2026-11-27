# Guía de despliegue local

## Alcance

Esta guía instala y ejecuta la aplicación en el mismo computador, solo en
`127.0.0.1`; no describe un despliegue público ni un servidor de producción.
El punto de entrada fija el host local y `debug=False` en
[app.py](../src/tienda/app.py). La aplicación Flask, la base de datos SQLite
y las plantillas se añadieron en `60fd895`; Flask quedó fijado posteriormente
en 3.1.3 en `c5c26e2`.

## Requisitos

- Python 3.12, según [README.md](../README.md) y la configuración de
  [pyproject.toml](../pyproject.toml).
- Los paquetes fijados en [requirements.txt](../requirements.txt).
- PowerShell en los ejemplos de esta guía.

No se requiere un servicio de base de datos externo. `sqlite3` forma parte de
la biblioteca estándar de Python; Jinja2 viene con Flask. Los archivos de
configuración de ejemplo están en [.env.example](../.env.example); la
aplicación no carga automáticamente un archivo `.env`.

## Instalación y configuración

Con el contenido del repositorio disponible localmente, abre PowerShell en la
carpeta `tienda-nicole` y ejecuta:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Configura las variables en esa misma sesión de PowerShell:

```powershell
$env:PYTHONPATH = "src"
$env:TIENDA_DB = "data\tienda.db"
$env:SECRET_KEY = (.\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(32))")
```

`TIENDA_DB` es opcional: si no se define, la aplicación usa
`data/tienda.db`. Si no se define `SECRET_KEY`, se genera una clave aleatoria
para esa ejecución y se registra un aviso; las sesiones dejan de ser válidas
al reiniciar. No guardes una clave real en Git.

## Creación de la base y datos de demostración

Al iniciar, `create_app` crea las tablas si no existen. Una base nueva no tiene
productos. Para cargar los 12 productos sintéticos, ejecuta:

```powershell
.\.venv\Scripts\python.exe scripts\cargar_datos_demo.py
```

El script [cargar_datos_demo.py](../scripts/cargar_datos_demo.py) crea el
esquema y carga o repone el stock inicial de los productos de demostración. No
borra quejas previas; no lo ejecutes sobre datos de operación que quieras
conservar.

## Inicio y comprobación

Inicia la aplicación desde la misma carpeta:

```powershell
.\.venv\Scripts\python.exe -m tienda.app
```

Abre `http://127.0.0.1:5000/`. Como comprobación desde otra sesión de
PowerShell, mientras el servidor sigue activo:

```powershell
$response = Invoke-WebRequest -Uri "http://127.0.0.1:5000/" -UseBasicParsing -TimeoutSec 2
$response.StatusCode
```

El resultado esperado de la comprobación es HTTP `200`. Detén el servidor con
Ctrl+C en la terminal que lo inició. La aplicación está diseñada para acceso
local; no la expongas a la red.

## Resultado de instalación y ejecución en carpeta temporal

Se probó el procedimiento en una copia temporal fuera del repositorio,
extraída localmente del commit `3876d21`; no se clonó ni consultó ningún
remoto. Se creó un entorno virtual temporal, se instaló `requirements.txt`,
se cargaron los datos de demostración y se inició el servidor. Resultado real:

```text
INSTALL: pip install -r requirements.txt completed successfully
Se cargaron 12 productos ficticios en <TEMP>\tienda-nicole\data\tienda.db
GET /: HTTP 200
Inventory page contains title: True
Temporary deployment copy removed.
```

El servidor se detuvo al terminar la comprobación y la copia temporal fue
eliminada. Los registros completos de la ejecución fueron los comandos y la
salida observados durante esta fase; se omite la ruta temporal específica.

## Pipeline

No existe un workflow versionado bajo `.github/workflows/`; por tanto, el
proyecto no tiene un pipeline automatizado del cual describir pasos ni estado.
Las pruebas, Ruff y la auditoría de dependencias se ejecutan manualmente según
el [plan de pruebas](./plan_de_pruebas.md). No se afirma que exista una
ejecución de GitHub Actions en verde.

## Evidencia y bitácora

La implementación y su punto de entrada están en
[app.py](../src/tienda/app.py), la inicialización de SQLite en
[db.py](../src/tienda/db.py) y la carga sintética en
[cargar_datos_demo.py](../scripts/cargar_datos_demo.py). Los commits relevantes
son `60fd895`, `27d15b8` y `c5c26e2`. La
[bitácora](../bitacora_ia.md) no contiene entradas de las fases de desarrollo
de esta aplicación web.
