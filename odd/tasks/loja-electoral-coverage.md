# Conteo — Saraguro first, then Loja
Keep territory, source-verified candidacy catalogs and ballot assignment separate. Do not mix synthetic and operational records.

## Specs

- S1 — “priorizar Saraguro para la primera entrega”
- S2 — “Saraguro: Centro Democrático (Alcalde, Junta Parroquial, Concejales y Prefecto)”
- S3 — “La idea es tener información de todos los candidatos en un solo sistema al momento de subir el acta”
- S4 — “ya no seria conteo saraguro sino conteo, ojo con ui/ux”
- S5 — “mientras tenemos esta info, avancemos con todos los cantones y juntas receptoras del voto de la provincia”

## Tasks

- T1 | S1–S4 | Saraguro: verified catalogs and ballot assignment for the requested dignities, then tested capture/review/approval for the first completed ballot | blocked on official act specimens and council ballot assignment; read-only rosters in `a78e9e7`
- T2 | S3–S5 | expand read-only territorial selection to all 16 cantons of Loja while the operational Saraguro flow is blocked | done; verified local delivery `a78e9e7`

## Log

- L1 — “cuando acabes con Saraguro sigues con todos los demas de la provincia de Loja”
- L2 — The CNE public Voto Informado page yielded four mayoral lists for Loja `11`, Saraguro `305`, verified against their individual official profiles. `01-captura.html` now shows these four names read-only in portal order, not verified ballot order. Focused Chromium RED then GREEN on 390px/1440px, existing territorial checks passed, and `/saraguro` HTTP contract passed against the mounted candidate. No official writes or database import.
- L3 — The October 14, 2026 precinct distribution contains 16 cantons, 200 precincts and 1,312 voting boards in Loja, including Saraguro. It is a territorial source, not a candidacy catalog or municipal ballot assignment map.
- L4 — Prefectura: portal shows four Loja tickets; profile IDs `11746`, `8288`, `2139`, `10929`. Initial profile DOM probes were incomplete; official visible headings and names confirmed by job-26 exit 0. Browser RED for missing provincial panel, then GREEN at 390/1440 including dignity isolation and disabled upload. No valid council-to-board mapping yet.
- L5 — Urban council (`8779`, `8399`, `11231`), rural council (`6369`, `8642`, `12032`) and 24 parish lists across all ten rural parishes verified through CNE visible profiles. Job-28 partially succeeded on all parishes but missed rural council due to different role headings; job-29 verified the three rural profiles via visible text. Read-only roster panel separates council types and parish selection; no operational mapping or real-act writes.
- L6 — “mientras tenemos esta info, avancemos con todos los cantones y juntas receptoras del voto de la provincia”. Proceed with T2's territorial scope while T1 waits for official act specimens and ballot assignments.
- L7 — T2 RED: missing canton selector and `/loja` homepage link (both exit 1). GREEN: job-30 exit 0, 4 tests against isolated PostgreSQL Compose; Chromium at 390 and 1440 px passed reset/isolation/guard checks and enumerated all 16 cantons, 104 parishes, 200 precincts and 1,312 distinct voting-board IDs. Saraguro parish catalog and Alcaldía/Prefectura browser regressions passed. Containers stopped; no operational data imported. Independent verification `mwtswcv9-8-5t20` launched.
- L8 — Independent S5 PASS: same 1,312 keys and 672 F/640 M, Saraguro defaults, catalog isolation plus `/loja`/`/saraguro` alias and packaging; browser check passed at both widths. Native review `review-f1136ad104bd2925` approved and acknowledged. Advisory `R2-catalog-format` is a future maintenance issue; no corrective transition. Delivery `a78e9e7` local only.
