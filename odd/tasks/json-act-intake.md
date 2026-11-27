# Registro de actas en JSON — piloto local aislado
Implementar el registro y la corroboración de actas antes de conectar el panel a datos persistidos. El catálogo `/loja` y el flujo de imágenes sintéticas quedan separados.

## Specs

- S1 — “no se almacena el acta, solo el json de la evidencia con los datos a la base de datos”
- S2 — “si ya esta la mesa dentro del acta de junta, simplemente se corrobora la data ya ingresada”
- S3 — “en el caso de que no sea legible, si y solo si esos campos son necesarios llenarlos de forma manual, y debe haber un boton de corroborar que los datos son reales, caso contrario el usuario debe llenar manualmente si su criterio es diferente al de ocr”
- S4 — “y un punto clave son las actas con confusion, el poder tener la informacion de primera para poder debatir”
- S5 — “no olvides actualzar la documentacion a espanol de ecuador”

## Tasks

- T1 | S1–S5 | API JSON local y evidencia aislada en PostgreSQL: registro, corroboración y diferencias | verificado | `bba18af`
- T2 | S1–S5 | Integrar la captura guiada y la revisión de cifras al piloto local | verificado | `2be7d26`

## Log

- L1 — “me agrada, avancemos”
- L2 — Se seleccionó “Registrar y corroborar actas (recomendado)”.
- L3 — Usar identificadores de demostración. No se habilita el uso operativo, la carga oficial, el OCR en vivo ni la asignación de papeletas. La confirmación es una declaración del operador, no una certificación del acta.
- L4 — “no olvides actualzar la documentacion a espanol de ecuador”
- L5 — El job-55 observó el RED: la ruta no existía y devolvía `404`; se añadió una tabla aislada, validación estricta y serialización por proceso, mesa y dignidad. El job-56 ejecuta la suite completa y las regresiones de `/loja`.
- L6 — El job-56 pasó las 7 pruebas de PostgreSQL y ambas regresiones de Chrome a 390 y 1440 px. Se verificó el resultado único bajo concurrencia y que `/loja` sigue de solo lectura.
- L7 — T1 completada con verificación independiente y revisión `review-319f3eaec8533931`. El job-57 confirmó que `/pilot/registro` todavía devolvía `404` antes de la implementación de T2.
- L8 — El job-58 falló por un selector ambiguo en Chrome. El job-59 pasó con el selector exacto: siete pruebas de PostgreSQL, captura nueva y discrepancia sin sobrescritura, y regresiones de `/loja` a 390 y 1440 px. La prueba incorporada coincide byte por byte con la que se ejecutó. La verificación independiente aprobó el flujo y el empaquetado de forma estática; consultar el historial de observaciones sigue fuera de esta pantalla.
- L9 — Revisión nativa de T2 aprobada y cerrada (`review-ebb0e48e1f50101f`). Quedan como seguimiento la cobertura de corroboración idéntica en el navegador y el tiempo límite de consulta; no se habilita la operación real.
