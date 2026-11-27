# Panel de actas — piloto local
Conectar el panel aprobado al registro JSON de PostgreSQL, solo con datos ficticios. `/loja` permanece de solo lectura.

## Specs

- S1 — “necesitamos incluir barras de progreso, para dar la sensacion de lo que falta para saber el total”
- S2 — “y un punto clave son las actas con confusion, el poder tener la informacion de primera para poder debatir”
- S3 — “debo poder elegir entre cualquier canton, parroquia, dignidad, y me agrada la ui”
- S4 — “tambien debo tener la opcion a nivel provincial”
- S5 — “no se almacena el acta, solo el json de la evidencia con los datos a la base de datos”
- S6 — “si ya esta la mesa dentro del acta de junta, simplemente se corrobora la data ya ingresada”
- S7 — “no olvides actualzar la documentacion a espanol de ecuador”

## Tasks

- T1 | S1, S2, S5–S7 | Unidades esperadas de demostración y API de lectura del panel | verificado | `72db953`
- T2 | S1–S7 | Panel conectado: filtros territoriales, barras e historial de diferencias | verificado | `1c66832`

## Log

- L1 — “procede”
- L2 — Se autorizó conectar el panel al piloto con un listado explícito de mesa × dignidad, barras de avance e historial. El total no se deriva de actas recibidas. No se asignan papeletas oficiales ni se envían fotos.
- L3 — Diseño de referencia: `design/panel-argumentacion/01-panel-actas.html` (Seguimiento y diferencias de actas).
- L4 — Job-60 observó `404` antes de crear la ruta; job-61 pasó las ocho pruebas con PostgreSQL, incluida la transición sin registro → registrado → corroborado → con diferencia y el conteo separado de capturas sin asignación.
- L5 — Job-62 observó `404` antes de habilitar `/pilot/panel`. El panel usa el territorio del catálogo para filtrar, pero los totales se limitan al conjunto de prueba y no representan coberturas oficiales.
- L6 — El job-63 pasó ocho pruebas con PostgreSQL y los flujos de panel, captura y catálogo en Chrome a 390 y 1440 px. La verificación independiente aprobó S1–S7 de forma estática y la revisión nativa `review-26997f7ed10baaca` quedó aprobada y cerrada. El panel es solo del piloto y no identifica candidaturas ni movimientos desde las actas.
