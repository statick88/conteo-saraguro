# Imágenes electorales sin consulta en línea — prefectura de Loja
Cotejar Voto Informado y publicar en el piloto solo imágenes de prefectura y viceprefectura que se puedan asociar a la ficha correcta. Trabajar por etapas, sin mezclar cantones ni parroquias en esta entrega.

## Specs

- S1 — “necesito que descargues las imagnes de logos y candidatos para nuestro sistema, no podemos depender de la consulta online por temas de privacidad”
- S2 — “hazlo como la info de cada canton y parroquia”
- S3 — “inicia desde la prefectura”
- S4 — “prioriza el logo de voto informado”

## Tasks

- T1 | S1–S4 | Cotejar retratos de las cuatro listas provinciales y conservar evidencia local | verificado | `7a45c58`
- T2 | S1–S4 | Mostrar las imágenes verificadas de prefectura desde el propio sistema y comprobar que no salen solicitudes a terceros | verificado | `8b0e90e`
- T3 | S1, S4 | Obtener logotipos oficiales de prefectura | bloqueado: falta una fuente que los identifique; Voto Informado muestra iconos genéricos | sin commit

## Log

- L1 — “necesito que descargues las imagnes de logos y candidatos para nuestro sistema, no podemos depender de la consulta online por temas de privacidad”
- L2 — “hazlo como la info de cada canton y parroquia”
- L3 — “inicia desde la prefectura”
- L4 — Voto Informado es la fuente prioritaria. Los iconos genéricos o reutilizados no se atribuyen como logotipos oficiales. Se conserva el nombre y número cuando falta un logo verificable.
- L5 — Jobs 69 y 70 no produjeron retratos utilizables. El job-71 cotejó cuatro fichas y permitió verificar visualmente siete retratos; el job-72 verificó la carga y la imagen restante. Los ocho JPG corresponden a las candidaturas del catálogo. Las cuatro imágenes de organización del portal fueron iconos genéricos, no logos verificados.
- L6 — Chrome observó el RED: había 0 de 8 retratos en prefectura antes del cambio. El navegador recibirá las ocho copias desde la página del propio sistema, sin depender de un servidor de imágenes externo.
- L7 — El job-73 pasó las siete pruebas de PostgreSQL y las regresiones de Chrome a 390 y 1440 px. La verificación independiente confirmó las ocho asociaciones y su empaquetado de manera estática; la revisión nativa `review-5adbf8c2e0792c8a` quedó aprobada y cerrada. Los logotipos oficiales siguen pendientes de una fuente verificable.
