# Conteo: local MVP integration
Scope: synthetic pilot only. Preserve both source worktrees and the operational hold on real elections.

## Specs
- S1 — «procede con la integracion» (after «integrar el panel, cerrar la revisión pendiente del catálogo y ejecutar en una sola versión el flujo **registrar acta → corroborar → ver el avance**»).

## Tasks
- T1 | S1 | Combine the verified catalog and panel on a separate local branch | verified | `f414e71`, `3492777`
- T2 | S1 | Verify the integrated browser flow and reconcile review for the candidate | functional and independent verification passed | final media/test slice

## Log
- L1 — «procede con la integracion»
- L2 — RED: job-207 no encontró imagen previa; job-208 compiló la base e10f54c y la nueva prueba falló porque `/pilot/panel` no responde 200 antes de integrar.
- L3 — Job-209: 8 pruebas PostgreSQL aprobadas; Playwright detectó un identificador de prueba sin prefijo `DEMO-`. Job-210: 5 suites Playwright aprobadas tras corregir el dato de prueba.
- L4 — «el css no se aplica en /resultados». RED: `/resultados` 404 y `/results` sin CSS. Job-211: 8 pruebas PostgreSQL y 6 suites Playwright aprobadas; ambos enlaces con CSS y paridad del CSV. La vista local es http://127.0.0.1:38814/.
- L5 — Stable candidate verified independently; reviewed separate synthetic panel/results slice `f414e71` and portrait routing/Macará slice `3492777`, not the accumulated 134-commit catalog lineage. The first review assessment failed because the base SHA was invalid; the corrected baseline was verified with `git rev-parse`.
- L6 — Native approvals: `review-fe6854f8f4a48834`, `review-d02292ccef38406f`. The four mayor manifests retained their original formatting; the rendered HTML matched byte-for-byte before and after that formatting-only change.
