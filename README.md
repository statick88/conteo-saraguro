# Conteo — local synthetic pilot

This pilot is for synthetic demonstration data only. Do not expose it on a network or use it for official results.

## Instalación local en Windows

1. Instala e inicia Docker Desktop.
2. Extrae esta distribución y ejecuta PowerShell:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\installers\windows\install.ps1
```

El instalador copia el piloto a `%LOCALAPPDATA%\Conteo\Saraguro`, genera en el `.env` local no versionado la contraseña PostgreSQL, el secreto de sesión y una cuenta administrativa inicial. Muestra la contraseña inicial una sola vez: guárdela en un gestor de contraseñas. Abre `http://127.0.0.1:8765`. No habilita captura electoral real.

## Instalaciones cantonales del piloto

Este repositorio entrega exclusivamente la instalación piloto de Saraguro. Compose fija `CONTEO_CANTON=saraguro`; no admite perfiles de otros cantones ni reutiliza su volumen PostgreSQL.

```sh
CONTEO_PORT=38820 docker compose -p conteo-saraguro up --build --wait
```

`/catalogo` contiene solo alcaldía, concejo urbano y rural, y juntas parroquiales de Saraguro. El piloto acepta únicamente `DEMO-2027` y `DEMO-01` para dignidades cantonales; la captura electoral real permanece deshabilitada. Ejecuta `tests/test_cantonal_catalog.py` y `tests/check_saraguro_browser.py` solo contra instancias desechables.

## Run the demo

Requires Docker with the Compose plugin. In the same shell, set a new password before the first start (keep it for subsequent starts with the same volume):

```sh
export CONTEO_DB_PASSWORD="$(openssl rand -hex 24)"
docker compose up --build --wait
```

Open <http://127.0.0.1:8765>, select a synthetic board, and upload a synthetic PNG no larger than 4 MiB. PostgreSQL keeps the original bytes and tally in the `postgres-data` named volume. `docker compose stop` stops the app without deleting data. PostgreSQL has no published port. Set `CONTEO_PORT` before `up` if port 8765 is in use. Use a different Compose project name (`docker compose -p NAME …`) for a fresh rehearsal. This branch does not import existing SQLite data; the SQLite pilot remains in `feat/synthetic-counting`.

Run the tests in a disposable Compose project, not on an operational database:

```sh
export CONTEO_PORT=38765
docker compose -p conteo-test up --build --wait
docker compose -p conteo-test exec -T app env TEST_DATABASE_URL=postgresql://conteo@db:5432/conteo python -B -m unittest -v
docker compose -p conteo-test stop
```

The tests create and remove their own schemas. For a non-container run, install `requirements.txt` with Python 3.12 and pass a PostgreSQL URL via `DATABASE_URL`. The application binds to loopback by default.

## Piloto local: registro y corroboración de actas en JSON

Este flujo es **solo para pruebas con datos ficticios**. No lo expongas en la red ni lo uses para registrar actas oficiales. No recibe fotografías, archivos ni texto libre. Guarda en PostgreSQL únicamente los datos estructurados de una captura que el operador declara haber revisado. No modifica `/loja` ni utiliza el flujo anterior de imágenes sintéticas.

### Usar la pantalla de captura guiada

Desde el inicio, abre **Registrar acta de prueba en JSON** (`/pilot/registro`). Usa un número de acta y una mesa con prefijo `DEMO-`. Selecciona la dignidad y pulsa **Consultar registro** antes de ingresar los votos. El formulario usa dos listas ficticias; no solicita fotos ni ejecuta OCR.

Pulsa **Revisar datos** para comparar la nueva captura con la anterior. Si un campo obligatorio no se lee, no confirmes la captura. Cuando las cifras sean fieles al documento, pulsa **Corroborar con el acta**. Si difieren de las ya registradas, se conservan ambas lecturas para revisión sin reemplazar el resultado anterior.

### Registrar una captura confirmada mediante la API

Envía `POST /pilot/actas-confirmadas` con `Content-Type: application/json` y un cuerpo UTF-8 de hasta 16 KiB. Ejemplo ficticio:

```json
{
  "confirmed": true,
  "process": "DEMO-2027",
  "mesa": "DEMO-07",
  "dignity": "mayor",
  "act": "DEMO-M07",
  "kind": "mesa",
  "votes": {
    "options": {"DEMO-A": 94, "DEMO-B": 58},
    "blanks": 3,
    "nulls": 0
  }
}
```

- `process`, `mesa`, `act` y las claves de `options` empiezan por `DEMO-`, seguidos de 1 a 24 caracteres de `A–Z`, `0–9` o guion. No representan identificadores oficiales.
- `dignity`: `province` (prefectura y viceprefectura), `mayor` (alcaldía), `council` (concejo urbano), `council-rural` (concejo rural) o `parish` (junta parroquial rural). No se verifica la asignación de papeletas.
- `kind`: `mesa` o `junta`. Si un acta de junta contiene varias mesas, envía una captura por mesa y dignidad, únicamente cuando su desglose aparece en el documento. No distribuyas un total general entre mesas.
- `options` acepta de 1 a 64 opciones ficticias. Las cifras son enteros de 0 a 9.999. Un dato obligatorio ilegible se deja pendiente; no se reemplaza por cero para poder registrar la captura.

| HTTP | Estado JSON | Qué significa |
| --- | --- | --- |
| `201` | `registered` | Se registra la primera captura confirmada para ese proceso, mesa y dignidad. |
| `200` | `duplicate` | La captura ya consta; no se vuelve a registrar. |
| `200` | `corroborated` | Otra evidencia coincide con los votos registrados; no se vuelven a sumar. |
| `409` | `disputed` | Hay cifras distintas. El resultado original no cambia y la nueva lectura queda disponible para revisión. Reenviar la misma diferencia no genera otra observación. |
| `400` | `invalid` | Datos no válidos o sin confirmar. No se guarda nada. |

Para consultar esa unidad, usa `GET /pilot/actas-confirmadas?process=DEMO-2027&mesa=DEMO-07&dignity=mayor`. Devuelve la primera captura y las observaciones de corroboración o diferencia; responde `404` si no hay captura para esa clave. Una declaración de corroboración no certifica la autenticidad del acta.

### Consultar resultados sintéticos

`/resultados` y `/results` muestran los mismos totales de la demostración, con estilos locales. `/results.csv` continúa siendo la descarga CSV. Para el avance y la corroboración del piloto JSON, usa `/pilot/panel`.

### Consultar el avance del piloto

Desde el inicio, abre **Panel de actas de prueba** (`/pilot/panel`). Puedes filtrar por provincia de Loja, cantón, parroquia y dignidad. Pulsa **Actualizar panel** después de registrar otra evidencia y **Ver historial** para comparar la captura original con cada lectura posterior. El buscador y el filtro de estado solo cambian el listado, no los totales de las barras. Cuando no hay unidades esperadas para la selección, el panel no muestra porcentaje.

Para ensayar el ciclo, registra `DEMO-03` en alcaldía, corrobora con un acta de junta que indique las mismas cifras y luego envía otra lectura distinta. Comprueba que el registro siga contando una sola vez, que la diferencia se vea en el historial y que esa mesa salga del subtotal corroborado. El subtotal agrupa **opciones ficticias**, blancos y nulos; este piloto no identifica candidatos o movimientos desde las actas.

`GET /pilot/panel/datos` consulta `DEMO-2027` sin modificar la base. El total proviene de cuatro asignaciones **ficticias**, no del número de actas que ya ingresaron:

| Cantón / parroquia de referencia | Mesa ficticia | Dignidad |
| --- | --- | --- |
| Saraguro / Urdaneta-Paquishapa | `DEMO-03`, `DEMO-07` | Alcaldía |
| Loja / Vilcabamba-Victoria | `DEMO-02` | Alcaldía |
| Loja / Vilcabamba-Victoria | `DEMO-06` | Junta parroquial rural |

Cada fila representa una mesa y dignidad esperadas. Su estado es `missing` (sin registrar), `registered` (primera captura), `corroborated` (otra evidencia coincide) o `disputed` (hay una diferencia guardada). La diferencia tiene prioridad y excluye esa fila del subtotal corroborado. Los registros de `DEMO-2027` fuera del listado se cuentan por separado como `unassigned`; no aumentan el total ni el avance. Para ver el historial de una fila, consulta la clave en `/pilot/actas-confirmadas`.

## Actualización de calidad de retratos

El catálogo incluye 89 copias de baja nitidez cuya identidad se cotejó con la ficha del CNE. Los manifiestos las identifican con `quality: blurred_or_obscured`. Esta actualización reemplaza los conteos anteriores de los lotes: 1.360 puestos tienen retrato y 2.196 conservan solo el nombre. Las omisiones por marcas, archivos inválidos o identidad no confirmada se mantienen.

## Retratos de prefectura sin consulta en línea

En `/loja`, selecciona **Prefectura** para ver los ocho retratos de los cuatro binomios de Loja. Son copias JPG de las imágenes visibles en las fichas del proceso `140` de Voto Informado. `catalogs/prefecture-media/manifest.json` registra la ficha de origen y el SHA-256 de cada copia. El sistema incluye los retratos en la página; el navegador no consulta al CNE ni a otros servidores para mostrarlos.

Las cuatro fichas provinciales mostraron iconos genéricos en lugar de logotipos identificables. Por eso se conservan el nombre y el número de cada lista sin agregar esos iconos. Este cambio no modifica candidaturas, asignaciones de papeletas ni la consulta de solo lectura.

## Retratos de concejalías de Saraguro

En `/loja`, elige **Saraguro** y **Concejo urbano** o **Concejo rural**. Se muestran siete retratos locales asociados a sus candidaturas principales. Para otras 23 posiciones se mantiene el nombre sin foto: en 19 no se pudo cotejar una imagen y cuatro no se incorporaron por contener marcas de documentos. No se muestran imágenes genéricas como logotipos. Consulta `catalogs/saraguro-council-media/manifest.json` para revisar la fuente, el rol, el orden y el SHA-256 de cada archivo incluido.

## Retratos de vocalías rurales de Saraguro

En `/loja`, elige **Saraguro**, **Junta parroquial** y una parroquia rural. Se incluyen 60 retratos que se cotejaron con las fichas de Voto Informado de 24 listas. Para 180 posiciones se conserva el nombre sin foto: 144 no tenían un retrato cotejable y 36 imágenes tenían marcas de documentos. Las copias cargan desde la propia página y no se muestran en otras parroquias ni como logotipos. La fuente y la huella de cada retrato constan en `catalogs/saraguro-parish-media/manifest.json`.

## Retratos de alcaldía de Saraguro

Las cuatro candidaturas de alcaldía de Saraguro en `/loja` muestran retratos cotejados con Voto Informado. La página los sirve sin consultas externas y no publica los íconos genéricos de las organizaciones. Las fuentes y huellas constan en `catalogs/saraguro-mayor-media/manifest.json`.

## Retratos de alcaldía del cantón Loja

Las ocho candidaturas de alcaldía del cantón Loja en `/loja` muestran retratos cotejados con Voto Informado. No se realizan solicitudes externas ni se incluyen íconos genéricos como logotipos. Las fuentes y huellas constan en `catalogs/loja-mayor-media/manifest.json`.

## Retratos de concejalías del cantón Loja

En `/loja`, el concejo urbano muestra 19 retratos en la circunscripción 1 y 18 en la 2; el concejo rural muestra 6. Las 109 posiciones restantes conservan los nombres sin foto. El catálogo se mantiene de solo lectura y no solicita imágenes externas. Fuentes, huellas y motivos de omisión: `catalogs/loja-council-media/manifest.json`.

## Retratos de vocalías del cantón Loja

En `/loja`, selecciona **Loja**, **Junta parroquial** y la parroquia correspondiente. Las 53 fichas aportaron 190 retratos cotejados de 530 posiciones. Las 340 posiciones restantes conservan el nombre sin foto. Las imágenes se sirven localmente; sus fuentes, huellas y motivos de omisión están en `catalogs/loja-parish-media/manifest.json`.

## Retratos de alcaldía de Olmedo

Se muestran localmente cinco retratos cotejados de las seis candidaturas de alcaldía de Olmedo. Una imagen borrosa se omite sin retirar el nombre. Las fuentes y huellas constan en `catalogs/olmedo-mayor-media/manifest.json`.

## Retratos de concejalías de Olmedo

Se muestran localmente ocho retratos de concejalías urbanas y dos de concejalías rurales. Las 20 posiciones restantes conservan los nombres sin foto. Las fuentes, huellas y motivos de omisión constan en `catalogs/olmedo-council-media/manifest.json`.

## Retratos de vocalías de Olmedo

`/loja` muestra 13 retratos locales de las tres fichas de vocalías de Olmedo y conserva el nombre sin foto en las otras 17 posiciones. Las fuentes, huellas y motivos de omisión constan en `catalogs/olmedo-parish-media/manifest.json`.

## Retratos de alcaldía de Quilanga

`/loja` muestra localmente los seis retratos cotejados de alcaldía de Quilanga. Las fuentes y huellas constan en `catalogs/quilanga-mayor-media/manifest.json`.

## Retratos de concejalías de Quilanga

`/loja` muestra localmente 6 retratos de concejalías urbanas y 6 de rurales. Las otras 34 posiciones conservan el nombre sin foto. Fuentes, huellas y omisiones: `catalogs/quilanga-council-media/manifest.json`.

## Retratos de vocalías de Quilanga

`/loja` muestra 34 retratos locales de vocalías de Quilanga y conserva el nombre sin foto en las otras 56 posiciones. Fuentes, huellas y omisiones: `catalogs/quilanga-parish-media/manifest.json`.

## Retratos de alcaldía de Calvas

`/loja` muestra localmente los tres retratos cotejados de alcaldía de Calvas. Las fuentes y huellas constan en `catalogs/calvas-mayor-media/manifest.json`.

## Retratos de concejalías de Calvas

`/loja` muestra siete retratos locales de concejalías urbanas y uno de concejalías rurales. Las otras 22 posiciones conservan el nombre sin foto. Fuentes, huellas y omisiones: `catalogs/calvas-council-media/manifest.json`.

## Retratos de vocalías de Calvas

`/loja` muestra localmente 54 retratos de vocalías de Calvas y conserva el nombre sin foto en las 76 posiciones restantes. Fuentes, huellas y omisiones: `catalogs/calvas-parish-media/manifest.json`.

## Retratos de alcaldía de Paltas

`/loja` muestra cinco retratos locales de las seis candidaturas de alcaldía de Paltas. Una imagen se excluyó por marcas visibles; el nombre se mantiene. Fuentes y huellas: `catalogs/paltas-mayor-media/manifest.json`.

## Retratos de concejalías de Paltas

`/loja` muestra ocho retratos locales de concejalías urbanas y cinco de rurales. Las otras 31 posiciones conservan el nombre sin foto. Fuentes, huellas y omisiones: `catalogs/paltas-council-media/manifest.json`.

## Retratos de vocalías de Paltas

`/loja` muestra 96 retratos locales de vocalías de Paltas. Las otras 184 posiciones conservan el nombre sin foto. Fuentes, huellas y omisiones: `catalogs/paltas-parish-media/manifest.json`.

## Retratos de alcaldía de Catamayo

`/loja` muestra localmente los siete retratos cotejados de alcaldía de Catamayo. Fuentes y huellas: `catalogs/catamayo-mayor-media/manifest.json`.

## Retratos de concejalías de Catamayo

`/loja` muestra 15 retratos locales de concejalías urbanas y uno de rurales. Las otras 32 posiciones conservan el nombre sin foto. Fuentes, huellas y omisiones: `catalogs/catamayo-council-media/manifest.json`.

## Retratos de vocalías de Catamayo

`/loja` muestra localmente 53 retratos de vocalías de Catamayo y conserva el nombre sin foto en las otras 97 posiciones. Fuentes, huellas y omisiones: `catalogs/catamayo-parish-media/manifest.json`.

## Retratos de alcaldía de Espíndola

`/loja` muestra tres retratos locales de las cinco candidaturas de alcaldía de Espíndola. Dos fichas no pudieron cotejarse en la consulta: se conserva el nombre de cada candidatura sin inferir que no tenga foto. Fuentes, huellas y omisiones: `catalogs/espindola-mayor-media/manifest.json`.

## Retratos de concejalías de Espíndola

`/loja` muestra siete retratos locales de concejalías rurales. Las otras 13 posiciones, incluidas las candidaturas urbanas, conservan el nombre sin foto. Fuentes, huellas y omisiones: `catalogs/espindola-council-media/manifest.json`.

## Retratos de vocalías de Espíndola

`/loja` muestra 76 retratos locales de vocalías de Espíndola. Las otras 134 posiciones conservan el nombre sin foto. Fuentes, huellas y omisiones: `catalogs/espindola-parish-media/manifest.json`.

## Retrato de alcaldía de Macará

`/loja` muestra un retrato local de alcaldía. Las otras cuatro candidaturas conservan el nombre sin foto. Fuentes, huella y omisiones: `catalogs/macara-mayor-media/manifest.json`.

## Retratos de vocalías de Macará

`/loja` muestra 36 retratos locales. Las otras 84 posiciones conservan el nombre sin foto. Fuentes, huellas y omisiones: `catalogs/macara-parish-media/manifest.json`.

## Retratos de alcaldía de Celica

`/loja` muestra los seis retratos cotejados de alcaldía sin consultas externas. Fuentes y huellas: `catalogs/celica-mayor-media/manifest.json`.

## Retratos de concejalías de Celica

`/loja` muestra 12 retratos locales de concejalías; 28 puestos conservan el nombre sin foto. Fuentes, huellas y omisiones: `catalogs/celica-council-media/manifest.json`.

## Retratos de vocalías de Celica

`/loja` muestra 60 retratos locales de vocalías. Las otras 110 posiciones conservan el nombre sin foto. Fuentes, huellas y omisiones: `catalogs/celica-parish-media/manifest.json`.

## Retratos de alcaldía de Chaguarpamba

`/loja` muestra cinco retratos locales. Una candidatura conserva el nombre sin foto. Fuentes, huellas y omisiones: `catalogs/chaguarpamba-mayor-media/manifest.json`.

## Retratos de concejalías de Chaguarpamba

`/loja` muestra 11 retratos locales de concejalías; 19 puestos conservan el nombre sin foto. Fuentes, huellas y omisiones: `catalogs/chaguarpamba-council-media/manifest.json`.

## Retratos de vocalías de Chaguarpamba

`/loja` muestra 52 retratos locales; 108 puestos conservan el nombre sin foto. Fuentes, huellas y omisiones: `catalogs/chaguarpamba-parish-media/manifest.json`.

## Retratos de alcaldía de Gonzanamá

`/loja` muestra tres retratos locales. Una candidatura conserva el nombre sin foto. Fuentes, huellas y omisiones: `catalogs/gonzanama-mayor-media/manifest.json`.

## Retratos de concejalías de Gonzanamá

`/loja` muestra 11 retratos locales de concejalías; 29 puestos conservan el nombre sin foto. Fuentes, huellas y omisiones: `catalogs/gonzanama-council-media/manifest.json`.

## Retratos de vocalías de Gonzanamá

`/loja` muestra 34 retratos locales; 76 puestos conservan el nombre sin foto. Fuentes, huellas y omisiones: `catalogs/gonzanama-parish-media/manifest.json`.

## Retratos de alcaldía de Pindal

`/loja` muestra ocho retratos locales. Una candidatura conserva el nombre sin foto. Fuentes, huellas y omisiones: `catalogs/pindal-mayor-media/manifest.json`.

## Retratos de concejalías de Pindal

`/loja` muestra 20 retratos locales de concejalías; 44 puestos conservan el nombre sin foto. Fuentes, huellas y omisiones: `catalogs/pindal-council-media/manifest.json`.

## Retratos de vocalías de Pindal

`/loja` muestra 65 retratos locales; 75 puestos conservan el nombre sin foto. Fuentes, huellas y omisiones: `catalogs/pindal-parish-media/manifest.json`.

## Retratos de alcaldía de Puyango

`/loja` muestra los seis retratos de alcaldía sin consultas externas. Fuentes y huellas: `catalogs/puyango-mayor-media/manifest.json`.

## Retratos de concejalías de Puyango

`/loja` muestra 14 retratos locales de concejalías; 16 puestos conservan el nombre sin foto. Fuentes, huellas y omisiones: `catalogs/puyango-council-media/manifest.json`.

## Retratos de vocalías de Puyango

`/loja` muestra 77 retratos locales; 93 puestos conservan el nombre sin foto. Fuentes, huellas y omisiones: `catalogs/puyango-parish-media/manifest.json`.

## Retratos de alcaldía de Sozoranga

`/loja` muestra cuatro retratos locales. Dos candidaturas conservan el nombre sin foto. Fuentes, huellas y omisiones: `catalogs/sozoranga-mayor-media/manifest.json`.

## Retratos de concejalías y vocalías de Sozoranga

`/loja` muestra 4 retratos locales de concejalías y 25 de vocalías. Los 101 puestos restantes conservan el nombre sin foto. Fuentes, huellas y omisiones: `catalogs/sozoranga-council-media/manifest.json` y `catalogs/sozoranga-parish-media/manifest.json`.

## Retratos de Zapotillo

`/loja` muestra 3 retratos locales de alcaldía, 6 de concejalías y 67 de vocalías. Los 99 puestos restantes conservan el nombre sin foto. Fuentes, huellas y omisiones: los manifiestos de `catalogs/zapotillo-mayor-media/`, `catalogs/zapotillo-council-media/` y `catalogs/zapotillo-parish-media/`.

## Loja geographic catalog

From the home page, select **Consultar juntas de Loja** (`/loja`; `/saraguro` remains an alias). Choose a canton, parish, precinct and voting board. The CNE public precinct distribution dated October 14, 2026 supplies all 16 cantons, 104 parishes, 200 precincts and 1,312 boards (672 female, 640 male). Saraguro opens by default with its 87 boards. The same board number in the two series is shown as two different options. Changing a canton clears all lower-level selections. Prefecture is a provincial roster. Verified local rosters are available for all 16 cantons. This is read-only. **Alcaldía** shows all four candidacies listed in [Voto Informado del CNE](https://votoinformado.cne.gob.ec/voto-informado/dignidad/140/4?nombre=ALCALDE&ambito=C&origen=inicio) (filters Loja `11` → Saraguro `305`, checked November 23, 2026). The page preserves portal order, not an independently verified ballot order. CNE profile record IDs: `553`, `8393`, `10437`, `12038`. **Prefectura** shows all four Loja tickets from its [Voto Informado listing](https://votoinformado.cne.gob.ec/voto-informado/dignidad/140/2?nombre=PREFECTO%20Y%20VICEPREFECTO&ambito=P&origen=inicio) (province Loja `11`; checked on the same date; profile IDs `11746`, `8288`, `2139`, `10929`). These provincial tickets apply to Saraguro and can be reused across Loja. The [urban council](https://votoinformado.cne.gob.ec/voto-informado/dignidad/140/5?nombre=CONCEJALES%20URBANOS&ambito=C&origen=inicio) and [rural council](https://votoinformado.cne.gob.ec/voto-informado/dignidad/140/3?nombre=CONCEJALES%20RURALES&ambito=C&origen=inicio) each display three lists. Selecting a rural parish displays its [parish board lists](https://votoinformado.cne.gob.ec/voto-informado/dignidad/140/6?nombre=VOCALES%20DE%20JUNTA%20PARROQUIAL%20RURAL&ambito=Q&origen=inicio) (24 lists across 10 parishes). These are reference catalogs, not a verified ballot order or council ballot assignment by polling board. Do not use the synthetic capture workflow for real acts.

For **Loja canton** (`300`), select Loja in the canton field. The [CNE Voto Informado process](https://votoinformado.cne.gob.ec/voto-informado/dignidades/140?origen=inicio) yielded 82 official list profiles across 17 scopes: 8 mayoral lists, 7 rural council lists, 6 and 8 urban council lists in constituencies 1 and 2, and 53 parish-board lists in 13 rural parishes. Use the separate urban constituency selector to consult those rosters; it does not assign a ballot to a voting board. The source snapshot is `catalogs/loja-canton-300.json` (one list per line), checked on November 23, 2026.

For **Olmedo canton** (`311`), the CNE snapshot `catalogs/loja-canton-311.json` contains 15 list profiles checked on November 24, 2026: 6 mayoral, 3 urban council, 3 rural council and 3 parish board lists for La Tingue (`2120`). The urban parish of Olmedo has no rural parish-board catalog. This remains a read-only reference, not a ballot assignment.

For **Quilanga canton** (`740`), `catalogs/loja-canton-740.json` preserves 24 official CNE list profiles checked on November 24, 2026: 6 mayoral, 5 urban council, 4 rural council, 4 rural parish-board lists for Fundochamba (`360`) and 5 for San Antonio de las Aradas (`3345`). The CNE rural-parish filter does not list Quilanga / La Paz (`6260`). The catalog does not assign ballots to polling boards.

For **Sozoranga canton** (`345`), `catalogs/loja-canton-345.json` preserves 22 official CNE list profiles checked on November 24, 2026: 6 mayoral, 3 urban council, 3 rural council, 5 rural parish-board lists for Nueva Fátima (`2575`) and 5 for Tacamoros (`3935`). The CNE rural-parish filter does not list Sozoranga parish (`6120`). The catalog does not assign ballots to polling boards.

For **Pindal canton** (`730`), `catalogs/loja-canton-730.json` preserves 36 official CNE list profiles checked on November 24, 2026: 9 mayoral, 7 urban council, 6 rural council, and 4, 4 and 6 rural parish-board lists for 12 de Diciembre (`1035`), Chaquinal (`835`) and Milagros (`4545`), respectively. The CNE rural-parish filter does not list Pindal / Federico Páez (`5810`). The catalog does not assign ballots to polling boards.

For **Celica canton** (`315`), `catalogs/loja-canton-315.json` preserves 31 official CNE list profiles checked on November 24, 2026: 6 mayoral, 4 urban council, 4 rural council, and 4, 5, 4 and 4 rural parish-board lists for Cruzpamba / Bustamante (`695`), Sabanilla (`3255`), San Juan de Pózul (`3535`) and Tnte. M. Rodríguez Loayza (`1495`), respectively. The CNE rural-parish filter does not list Celica parish (`5195`). The catalog does not assign ballots to polling boards.

For **Chaguarpamba canton** (`815`), `catalogs/loja-canton-815.json` preserves 28 official CNE profiles checked on November 24, 2026: 6 mayoral, 3 urban council, 3 rural council and 4 rural parish-board lists each for Amarillos, Buenavista, El Rosario and Santa Rufina. The CNE rural-parish filter does not list Chaguarpamba parish (`6530`). No ballots are assigned to polling boards.

For **Gonzanamá canton** (`335`), `catalogs/loja-canton-335.json` preserves 23 official CNE profiles checked on November 24, 2026: 4 each for mayoral, urban council and rural council contests, plus 3, 3, 3 and 2 rural parish-board lists for Changaimina / La Libertad, Nambacola, Purunuma / Eguiguren and Sacapalca. The CNE rural-parish filter does not list Gonzanamá parish (`5400`). No ballots are assigned to polling boards.

For **Macará canton** (`325`), `catalogs/loja-canton-325.json` preserves 22 official CNE profiles checked on November 24, 2026: 5 mayoral, 2 urban council, 3 rural council, and 4 rural parish-board lists each for La Rama, La Victoria and Sabiango. The CNE rural-parish filter does not list Gral. Eloy Alfaro (`5385`) or Macará parish (`5680`). No ballots are assigned to polling boards.

For **Catamayo canton** (`290`), `catalogs/loja-canton-290.json` preserves 31 official CNE profiles checked on November 24, 2026: 7 mayoral, 5 urban council, 4 rural council and 4, 4, 4 and 3 rural parish-board lists for El Tambo, Guayquichuma, San Pedro de la Bendita and Zambi. The CNE rural-parish filter does not list Catamayo (`5270`) or San José (`6825`). No ballots are assigned to polling boards.

For **Zapotillo canton** (`295`), `catalogs/loja-canton-295.json` preserves 24 official CNE profiles checked on November 24, 2026: 5 mayoral, 2 urban council, 2 rural council and 15 rural parish-board lists across Bolaspamba, Cazaderos, Garzareal, Limones, Mangahurco and Paletillas. The CNE rural-parish filter does not list Zapotillo parish (`6320`). No ballots are assigned to polling boards.

For **Puyango canton** (`330`), `catalogs/loja-canton-330.json` preserves 29 official CNE profiles checked on November 24, 2026: 6 mayoral, 3 urban council, 3 rural council and 17 rural parish-board lists across Ciano, El Arenal, El Limo / Mariana de Jesús, Mercadillo and Vicentino. The CNE rural-parish filter does not list Alamor (`5005`). No ballots are assigned to polling boards.

For **Espíndola canton** (`340`), `catalogs/loja-canton-340.json` preserves 30 official CNE profiles checked on November 24, 2026: 5 mayoral, 2 urban council, 2 rural council, and 21 rural parish-board lists across 27 de Abril / La Naranja, Bellavista, El Airo, El Ingenio, Jimbura and Santa Teresita. The CNE rural-parish filter does not list Amaluza (`5020`). No ballots are assigned to polling boards.

For **Calvas canton** (`320`), `catalogs/loja-canton-320.json` preserves 22 official CNE profiles checked on November 24, 2026: 3 mayoral, 3 urban council, 3 rural council, and 13 rural parish-board lists across Colaizaca, El Lucero, Sanguillín and Utuana. The CNE rural-parish filter does not list Cariamanga (`5175`), Chile (`5240`) or San Vicente (`6025`). No ballots are assigned to polling boards.

For **Paltas canton** (`310`), `catalogs/loja-canton-310.json` preserves 43 official CNE profiles checked on November 24, 2026: 6 mayoral, 4 urban council, 5 rural council, and 28 rural parish-board lists across Cangonamá, Casanga, Guachanamá, Lauro Guerrero, Orianga, San Antonio and Yamana. The CNE rural-parish filter does not list Catacocha (`5180`) or Lourdes (`5595`). No ballots are assigned to polling boards.

The source data is versioned in `catalogs/loja-territory.json` (one precinct per line) and `catalogs/loja-candidacies.json` (one list per line). Update individual records in those files, not the HTML template. The application embeds the catalogs when it starts; rebuild the image or restart the local app after updating the files. For a self-contained offline preview, run `python catalog_page.py > /tmp/conteo-loja-preview.html` and open the generated file rather than the template.

Run the optional browser check with Playwright and Chromium installed in a development environment: `python tests/check_loja_browser.py http://127.0.0.1:8765/loja`; omit the URL to check a temporary rendered file. It checks every polling-board option and canton isolation without recording any votes.

## Acceptance walkthrough

Use `fixtures/DEMO-01.png` and `fixtures/DEMO-02.png`. For each image, select its board, save the capture, enter the votes while viewing the original, save the draft, then approve from the revision page. Drafts do not count. For this rehearsal deliberately enter `35/45` on the second act to simulate a transcription error; the image shows `40/40`.

| Board | Candidate A | Candidate B | Blank | Null |
| --- | ---: | ---: | ---: | ---: |
| DEMO-01 | 60 | 30 | 5 | 5 |
| DEMO-02 | 35 | 45 | 4 | 6 |
| DEMO-02 replacement | 40 | 40 | 4 | 6 |

After approving the first two revisions, expect 95/75 votes, 170 valid, 9 blank, 11 null, 190 total and 2 of 3 boards. Open the second capture again, enter replacement values and approve its new revision. Expect 100/70 with the same total and coverage. Download the CSV and compare it with the web page. The previous revision remains in the capture history as **Sustituida**.

This is a single-operator local demo: one synthetic contest, no OCR, no offline queue, no CNE import and no user accounts. PNG screening checks size and signature, not full structure.
