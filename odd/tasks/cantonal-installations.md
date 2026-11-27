# Conteo: three isolated cantonal installations
Shared codebase. Keep the existing MVP and its database intact; no real act intake or publication is authorized.

## Specs
- S1 — «1. solo para saraguro alcaldia y todas las dignidades inferiores».
- S2 — «2. Macara alcaldia y todas las dignidades infereiores».
- S3 — «3 uno para nangaritza, este utiliza el mismo formato pero con los datos de donde corresponden».
- S4 — «Un código, tres instalaciones independientes (recomendado)».
- S5 — «deben ser repositorios diferentes».

## Tasks
- T1 | S1–S4 | Map territorial inputs, routes, pilot boundaries and deployment isolation | verified | `dfb3334`
- T2 | S1, S4 | Deliver Saraguro's profile, launch documentation and scoped isolation checks independently | verified | `57206cc`
- T3 | S2, S4 | Deliver Macará's profile, launch documentation and scoped isolation checks independently | verified | `dd7bfe3`
- T4 | S3, S4 | Deliver Nangaritza's official local catalogs and installation checks independently | verified | `08bb2af`
- T5 | S1, S4 | Address Saraguro review advisories without reopening its approved delivery | verified | `a1ce222`
- T6 | S1–S5 | Split each cantonal delivery into its own repository while preserving Prefecture coverage | in progress | pending

## Log
- L1 — «si todo es correcto vamos a realizar la separacion en 3 sistemas diferentes: 1. solo para saraguro alcaldia y todas las dignidades inferiores, 2. Macara alcaldia y todas las dignidades infereiores y 3 uno para nangaritza, este utiliza el mismo formato pero con los datos de donde corresponden».
- L2 — User selected «Un código, tres instalaciones independientes (recomendado)».
- L3 — Explorer `mwxnbitg-26-giwz` mapped the catalog, pilot and Compose boundaries. The 14 October CNE workbook contains Nangaritza (19/130), 4 parishes, 8 precincts, 24 boards and 6,052 electors. No real act assignment inferred.
- L4 — RED: `test_cantonal_catalog.py` fails because the legacy renderer does not accept an installation profile; the provincial regression already passes.
- L5 — Catalog unit RED/GREEN, scoped API and PostgreSQL guard implemented. Browser RED: `/catalogo` returned 404 on the original MVP. Job-218 exposed legacy mocks not supplying a `to_regclass` result; the mocks now supply the expected DB contract. Job-220 passed nine database tests and found a mayor-view JS error; the switch now limits member lists to council and parish.
- L6 — CNE job-217 recovered 23 profiles; job-219 verified the missing mayor profile `9304`. Complete archive: 24 list profiles, 164 positions. Workbook and roster preparation remain separate from deployment verification.
- L7 — Job-221: nine PostgreSQL/WSGI tests, three catalog unit tests and four browser checks passed. Separate volume names, scope-only media and no cross-instance records verified. Job-220 JS error corrected, no data change.
- L8 — T2 outside verification PASS (S1/S2/S4), native `review-2b64d77c66b0c588` approved. Slice `dfb3334`; preserve the pre-existing styled upload in `061b0d8`. The accumulated branch is not one review candidate.
- L9 — T3 RED: Nangaritza unavailable before adding its own data. Official roster sources are stored per record; territorial row counts and JRV ranges reconcile with the CNE workbook. No Nangaritza portraits are bundled yet.
- L10 — Job 222: one Docker image, three named PostgreSQL volumes; 9 database tests, 4 catalog unit tests and 4 browser checks passed. Independent S3/S4 verification passed and native `review-7b14b18384d7392d` approved. Shared Docker image bundles all allowlisted inputs, but profiles serve only their own catalog and database. Local preview: Saraguro `38823`, Macará `38824`, Nangaritza `38822`. No real act capture or publishing.
- L11 — «no olvides que prefectura incluye todo pero son entregas por separado Saraguro, Macará y Nangaritza».
- L12 — Native review `review-08676593bffa4774` approved Saraguro. Its two non-blocking advisory claims were addressed in a follow-up: panel scope names the canton and the browser check exercises allowed and rejected synthetic pilot requests.
- L13 — On the split commits, Saraguro passed native review; Macará (`dd7bfe3` against `57206cc`) and Nangaritza (`08bb2af` against `dd7bfe3`) were assessed as medium and not due. The scoped catalog suite passed 4/4 and disposable-browser checks passed for all three installations.
- L14 — «deben ser repositorios diferentes».
- L15 — User selected local sibling repositories: `/Users/statick/dev/conteo-saraguro`, `/Users/statick/dev/conteo-macara` and `/Users/statick/dev/conteo-nangaritza`.
