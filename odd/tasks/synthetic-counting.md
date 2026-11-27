# Synthetic tally pilot
Local web deliverable, separate from the previous repository. Work in vertical slices; prove the count before adding deployment work.
Acceptance evidence must be reproducible without real election data.

## Specs

- S1 — “crea un nuevo repo desde 0 y basado en los errores del pasado la haremos de forma sencilla”
- S2 — Accepted scope: “cargar dos actas sintéticas, revisarlas contra sus imágenes, aprobarlas y mostrar totales, cobertura y una corrección que no duplique votos.”
- S3 — Accepted counting rule: “por junta y dignidad solo cuenta una revisión aprobada. Una corrección crea una nueva revisión; al aprobarla, sustituye a la anterior en una sola transacción. La anterior queda en el historial.”
- S4 — Accepted demo: “los votos cambian de `95/75` a `100/70`, el total sigue en `190` y la cobertura no cambia. Verificar que el CSV coincide.”
- S5 — Accepted handoff: “Otra persona repite la demo usando el README. Entregar el commit, los datos de prueba, evidencia del ensayo y los límites conocidos.”

## Tasks

- T1 | S1–S2 | parent, runnable acceptance test and first act capture with reviewable image | verified; core delivery `e1960c4`
- T2 | S2–S4 | parent, review, transactional approval/replacement, results and CSV | verified; core delivery `e1960c4`
- T3 | S4–S5 | clean-start replay and evidence | automated rehearsal, final review, README and fixtures verified; core delivery `e1960c4`; external operator walkthrough not observed

## Log

- L1 — “entonces abandonemos lo anterior y hagamos esto. crea un nuevo repo desde 0 y basado en los errores del pasado la haremos de forma sencilla”
- L2 — “/Users/statick/dev/conteo”; initialized local Git on `feat/synthetic-counting`, no remote. Stopped the previous demo job without deleting artifacts.
- L3 — First slice: stdlib Python WSGI on loopback and SQLite, one bounded PNG capture form and exact original retrieval. `python3 -B -m unittest -v`: RED exit 1 (app absent), GREEN exit 0 (1 test, original bytes and persistence). CLI help exit 0. Independent item-2 verification launched (`mwtg4sjo-3-gvxm`); initial native assessment could not resolve untracked scope. No commit, publish, or later-slice acceptance yet.
- L4 — Independent verification passed on Python 3.15.2: actual loopback HTTP form 200, upload 303, capture/original 200 and exact bytes retained after separate process restart. First combined command exited 143 on intended SIGTERM; separate restart and cleanup checks exited 0. Python 3.11 not exercised. PNG signature check is not structural validation. Native START returned consent-declined-this-candidate, no lineage created; do not retry this candidate.
- L5 — User: “vamos a realizar las revisiones al final”; “mucho tiempo pasaamos revisando codigo antes que construyendolo”; “si aplicamos por defecto tdd, primero los test, luego el codigo si y solo si al final se realiza los test”.
- L6 — Python 3.12, `-B -m unittest -v`: RED exit 1 (new revision path returned 404, capture regression passed), GREEN exit 0 (2 tests). Revision draft is separate from approval; SQLite updates the single active pointer atomically and preserves history. HTML and CSV match the fixture.
- L7 — Loopback HTTP replay with disposable DB: 2 tests, exit 0. PNG fixtures delivered under `fixtures/`, profile metadata normalized and both images identified at 1080×660 without warnings after normalization. Final suite with the shipped originals, stale/repeated approvals and exact unchanged CSV: 2 tests, exit 0, Python 3.12. Independent final verification `mwtghop3-4-zbjy` started; no browser or outside-person reproduction observed yet.
- L8 — Independent Python 3.12.16 suite: 2 tests passed. Fresh loopback HTTP with the shipped PNGs verified exact originals, unchanged totals for drafts, exact HTML/CSV before and after replacement, three 409 responses without totals changes, and retained historical approval. T2/S2–S4 functional PASS; S5 partial pending commit. No concurrency stress, forced crash, or human browser walkthrough.
- L9 — Final native review `review-11837c958ec61991` approved and acknowledged for the staged candidate. Non-blocking findings: R1-csrf-approval (approval lacks an origin/CSRF check), R3-invalid-input-coverage (missing negative input tests). No correction transition. Local delivery commit `e1960c4`, no remote or publication.
