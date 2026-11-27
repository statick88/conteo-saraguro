# Loja province candidacies — staged rollout
Complete the read-only candidacy catalog one canton at a time. Keep territorial coverage, CNE candidacy evidence, and operational ballot assignments separate.

## Specs

- S1 — “necesitamos completar cada una de las parroquias, cantones de la provincia de loja”
- S2 — “pero hagamoslo por etapas no de la sola”

## Tasks

- T1 | S1–S2 | Stage 1, Olmedo: verify applicable official CNE scopes and list profiles for Olmedo and La Tingue | done; data commit `11d6b49` on `feat/olmedo-candidacies`
- T2 | S1–S2 | Stage 1, Olmedo: integrate the verified records and check that the page does not mix cantons or parishes | done; runtime commit `9540bd7`, verified on live Compose and Chrome, approved review `review-ee19733a58ebe39a`
- T3 | S1–S2 | Stage 2, Quilanga: verify CNE candidate lists for the canton and rural parishes | done; data commit `228e88d`
- T4 | S1–S2 | Stage 2, Quilanga: display verified lists and test canton and parish isolation | done; runtime commit `24640f3`; independent verification and native approval `review-ba5d5f878561fd56`
- T5 | S1–S2 | Stage 3, Sozoranga: verify CNE candidate lists | done; data commit `3ff49ba`
- T6 | S1–S2 | Stage 3, Sozoranga: integrate and verify scope isolation | done; runtime commit `39299c2`; independent S1/S2 PASS and native approval `review-2c78382271ae1807`
- T7 | S1–S2 | Stage 4, Pindal: verify official list profiles | done; data commit `70e167c`
- T8 | S1–S2 | Stage 4, Pindal: integrate and verify scope isolation | done; runtime commit `1780822`; independent S1/S2 PASS and native approval `review-341de39533804ab9`
- T9 | S1–S2 | Stage 5, Celica: verify official list profiles | done; data commit `1602453`
- T10 | S1–S2 | Stage 5, Celica: integrate and verify scope isolation | done; runtime commit `5196e4f`; independent S1/S2 PASS and native approval `review-906ab5702210bbf1`
- T11 | S1–S2 | Stage 6, Chaguarpamba: verify official list profiles | done; data commit `04fa98a`
- T12 | S1–S2 | Stage 6, Chaguarpamba: integrate and verify scope isolation | done; runtime commit `7ed4c01`; native review `review-4b1dc337ebd62189`
- T13 | S1–S2 | Stage 7, Gonzanamá: verify official list profiles alongside Chaguarpamba checks | done; data commit `dbfacbd`
- T14 | S1–S2 | Stage 7, Gonzanamá: integrate and verify scope isolation | done; runtime commit `ae2878a`; native review `review-76131f02e3ede58a`
- T15 | S1–S2 | Stage 8, Macará: verify official list profiles | done; data commit `6d2c089`
- T16 | S1–S2 | Stage 8, Macará: integrate and verify scope isolation | done; runtime commit `a72c589`; native review `review-e7dacf0db3fd9919`
- T17 | S1–S2 | Stage 9, Catamayo: verify official list profiles | done; data commit `19d6f3e`
- T18 | S1–S2 | Stage 9, Catamayo: integrate and verify scope isolation | done; runtime commit `413c329`; native review `review-3177ce8a0748a924`
- T19 | S1–S2 | Stage 10, Zapotillo: verify official list profiles | done; data commit `b896805`
- T20 | S1–S2 | Stage 10, Zapotillo: integrate and verify scope isolation | done; runtime commit `d59a4b9`; native review `review-f1c73edb261d5490`
- T21 | S1–S2 | Stage 11, Puyango: verify official list profiles | done; data commit `fd977a0`
- T22 | S1–S2 | Stage 11, Puyango: integrate and verify scope isolation | done; runtime commit `0bc8cab`; native review `review-c74f4534a38d50b6`
- T23 | S1–S2 | Stage 12, Espíndola: verify official list profiles | done; data commit `7781ea7`
- T24 | S1–S2 | Stage 12, Espíndola: integrate and verify scope isolation | done; runtime commit `c0d376a`; native review `review-3f4d56a330ce8d84`
- T25 | S1–S2 | Stage 13, Calvas: verify official list profiles | done; data commit `9dfab22`
- T26 | S1–S2 | Stage 13, Calvas: integrate and verify scope isolation | done; runtime commit `5b25a44`; native review `review-1b1ff17706cdaa22`
- T27 | S1–S2 | Stage 14, Paltas: verify official list profiles | done; data commit `8102c2f`
- T28 | S1–S2 | Stage 14, Paltas: integrate and verify final province coverage | done; runtime commit `1f7ccf2`; native review `review-d9ad62d9fef47751`

## Log

- L1 — “necesitamos completar cada una de las parroquias, cantones de la provincia de loja”
- L2 — “pero hagamoslo por etapas no de la sola”
- L3 — The territory snapshot already lists all 16 cantons and 104 parishes. Existing local candidacy snapshots cover Saraguro and Loja canton. Olmedo (`311`) is the first remaining canton; its territorial records list Olmedo (`6730`) and La Tingue (`2120`). The official CNE process 140 index yielded no readable list content via generic fetch; verify applicable dignities and their profiles through the public browser interface before recording any scope as empty or inapplicable. No ballot assignment or operational upload is part of this rollout.
- L4 — Chrome job-5 observed 6 mayor, 3 rural council, 3 urban council, and 3 La Tingue parish board list cards. Job-6 did not verify profile contents despite exiting 0; it read the list route. Job-7 identified the profile route. Job-8 exited 0 after validating province/canton/dignity/list and La Tingue parish in 15 distinct profile URLs. Parsed all visible principals and alternates, asserted per-list member counts and JSON round trip, checked the staged diff, and committed only the data snapshot on an isolated worktree. Runtime integration depends on the earlier Loja candidate, still bound to review `review-d08b33e1f229333f`; Chrome passed its default Saraguro test but did not resolve provider authority at that point.
- L5 — The earlier Loja candidate was approved on a fresh native review and committed as `8c37b8a`. Olmedo browser RED found 0 of 6 mayor lists before wiring. Offline Chrome GREEN passed at 390/1440. Initial Compose image build succeeded but the default address pool was exhausted. Job-12 used a disposable network and exited 0: five PostgreSQL server tests and both live Chrome checks passed; containers, test volume and network removed.
- L6 — Independent verification found that Olmedo inherited the November 23 consultation date. Browser RED reproduced the mismatch; GREEN confirmed both captions show November 24 from the snapshot. Job-13 exited 0 after five PostgreSQL tests and both live Chrome checks at 390/1440; disposable resources removed. Independent S1/S2 PASS and native approval acknowledged for the corrected candidate.
- L7 — “coninuemos con lo que teniamos de 2026,”. CNE process 140, canton `740`: jobs 15 and 16 verified 24 distinct official profiles on November 24, 2026, including 6 mayoral, 5 urban council, 4 rural council, 4 Fundochamba (`360`) and 5 San Antonio de las Aradas (`3345`) lists. The CNE rural parish filter did not list Quilanga / La Paz (`6260`); do not infer an assignment by board.
- L8 — Quilanga browser RED found 0 of 6 mayoral lists before wiring. Job-17 exited 0 after five PostgreSQL tests and both live Chrome checks at 390/1440: verified lists across five Quilanga scopes, canton/parish isolation, prior catalog behavior, and disabled act upload. Disposable Compose resources removed.
- L9 — Independent verifier passed S1 for the Quilanga slice and S2; the native review approved and acknowledged its final candidate.
- L10 — “continua”. Job-18 verified 22 distinct official CNE process 140 profiles for Sozoranga (`345`): 6 mayoral, 3 urban council, 3 rural council, 5 Nueva Fátima (`2575`) and 5 Tacamoros (`3935`). Sozoranga parish (`6120`) was absent from the official rural parish filter. No ballot assignment inferred.
- L11 — Browser RED found 0 of 6 mayoral lists before wiring; job-19 GREEN passed five PostgreSQL tests and both Chrome checks on live `/loja` at 390/1440, including scope isolation and previous catalogs. Disposable resources removed.
- L12 — Independent verification passed S1 and S2 for Sozoranga. Native approval acknowledged; its informational tracker inconsistency is resolved by recording T6 completion in this documentation slice.
- L13 — “.continua”. For Pindal (`730`), job-20 stopped on the urban list 61 party-name assertion. Job-21 confirmed profile `10802` and an extra space only in its URL. Job-22 normalized whitespace for comparison and verified 36 unique official profiles: 9 mayoral, 7 urban council, 6 rural council, and 4/4/6 parish-board lists for 12 de Diciembre, Chaquinal and Milagros.
- L14 — Browser RED showed 0 of 9 mayoral lists before integration. Job-23 GREEN passed 5 PostgreSQL server tests and both live Chrome checks at 390/1440, including Pindal scopes, prior catalogs, disabled upload and territorial coverage. Disposable resources removed.
- L15 — Independent static verification passed S1/S2, and native approval was acknowledged. The live browser checks cover embedding indirectly; restoration of the fallback caption on switching away was verified statically, not asserted directly.
- L16 — “continua”. Job-24 verified 31 distinct CNE process 140 profiles for Celica (`315`) across mayoral, urban and rural council, and four rural parish-board scopes. No board assignment inferred.
- L17 — Browser RED found 0 of 6 mayoral lists before wiring. Job-25 GREEN passed 5 PostgreSQL tests and both live Chrome checks at 390/1440, including Celica scope isolation, previous catalogs, and disabled upload. Disposable resources removed.
- L18 — Independent static verification passed S1/S2; native approval acknowledged for the runtime candidate.
- L19 — “al terminar un canton evalua y avanza con el siguiente en paralelo”. Job-26 verified 28 CNE process 140 list profiles for Chaguarpamba (`815`), including four rural parishes. Each canton remains a separate delivery unit.
- L20 — Chaguarpamba RED showed no mayoral lists before wiring. Job-28 GREEN passed five PostgreSQL tests and both Chrome checks against live `/loja` at 390/1440, including all four rural parish scopes and prior catalogs. Job-27 failed before querying Gonzanamá profiles because the browser API requires a string label; job-29 selects the public option by its canton code.
- L21 — Independent S1/S2 PASS for Chaguarpamba; native approval acknowledged. Gonzanamá retrieval completed in parallel, and will be delivered in a separate work unit.
- L22 — Job-29 verified 23 unique official CNE profiles for Gonzanamá (`335`), 4/4/4 at canton level and 3/3/3/2 in the four rural parishes.
- L23 — Gonzanamá browser RED found 0 of 4 mayoral lists. Job-30 GREEN passed 5 PostgreSQL tests and both Chrome checks at 390/1440 on live `/loja`; disposable resources removed. Job-31 started Macará source verification in parallel.
- L24 — Gonzanamá independent static S1/S2 PASS and native approval acknowledged. The browser verified representative IDs, not every profile. Job-31 verified 22 Macará profiles in parallel; integration remains separate.
- L25 — Job-31 verified 22 CNE process 140 profiles for Macará (`325`): 5 mayoral, 2 urban council, 3 rural council and 4 lists each for rural parishes `2085`, `2145`, `3265`. No ballot assignments inferred.
- L26 — Macará browser RED found 0 of 5 mayoral lists. Job-32 passed 5 PostgreSQL tests and both Chrome checks at 390/1440 on live `/loja`, including clearing populated Sabiango records when switching cantons. Disposable resources removed. Job-33 started Catamayo source verification in parallel.
- L27 — Macará independent S1/S2 PASS; native approval acknowledged. Job-33 verified 31 official Catamayo profiles in parallel.
- L28 — Job-33 verified 31 official CNE profiles for Catamayo (`290`): 7 mayoral, 5 urban council, 4 rural council and 4/4/4/3 in El Tambo, Guayquichuma, San Pedro de la Bendita and Zambi. No ballot assignment inferred.
- L29 — Catamayo browser RED found 0 of 7 mayoral lists. Job-34 passed five PostgreSQL tests and both live Chrome checks at 390/1440; clearing populated Zambi records on switching to Calvas was verified. Disposable resources removed. Job-35 started Zapotillo source verification in parallel.
- L30 — Catamayo independent S1/S2 PASS; native approval acknowledged. Job-35 verified 24 official Zapotillo profiles in parallel.
- L31 — Job-35 verified 24 official CNE process 140 profiles for Zapotillo (`295`) across the three canton contests and six rural parish-board scopes. No ballot assignment inferred.
- L32 — Zapotillo browser RED found 0 of 5 mayoral lists before wiring. Job-37 passed five PostgreSQL tests and both live Chrome checks at 390/1440, including province-wide territory, Zapotillo’s six rural scopes, prior cantons and disabled uploads. Disposable resources removed. Puyango source retrieval started in parallel (job-36).
- L33 — Independent S1/S2 PASS; direct re-fetch blocked by CNE edge response, so the verifier checked the captured source snapshot. Native approval acknowledged. Job-36 verified 29 Puyango profiles in parallel.
- L34 — Job-36 verified 29 CNE process 140 list profiles for Puyango (`330`), including five rural parishes. No board assignment inferred.
- L35 — Puyango browser RED found 0 of 6 mayoral lists before wiring. Job-39 GREEN passed five PostgreSQL tests and both live Chrome checks at 390/1440, including all five rural parish scopes, prior cantons, and disabled uploads. Disposable resources removed. Parallel Espíndola job-38 timed out while waiting for the province selector; job-40 diagnoses its public response.
- L36 — Puyango independent S1/S2 PASS; native approval acknowledged. Catalog registration duplication is a non-blocking maintenance suggestion. Espíndola source job-40 returned HTTP 200 with no body text or selectors; no catalog was inferred.
- L37 — User supplied five official Espíndola mayor profile links and matching screenshots. Job-43 checked all five directly. Job-44 used the official filtered listing and verified 30 distinct process 140 profiles across canton and six rural parish scopes. No ballot assignment inferred.
- L38 — Four user-supplied CNE council profile links match the verified snapshot: urban `9318` and `7037`; rural `3080` and `7043`.
- L39 — Espíndola browser RED found 0 of 5 mayoral lists. Job-45 passed five PostgreSQL tests and both Chrome checks on live `/loja`, including all mayor/council IDs, six rural parish scopes, and canton isolation. Disposable resources removed; job-46 began filtered Calvas source checks in parallel.
- L40 — Espíndola independent S1/S2 PASS; native approval acknowledged. Browser coverage asserts a representative ID per rural parish, not all profile IDs. Job-46 verified 22 Calvas profiles in parallel.
- L41 — Job-46 verified all 22 distinct CNE process 140 profiles for Calvas (`320`) across canton-level and four rural parish-board scopes. No ballot assignment inferred.
- L42 — Calvas browser RED found 0 of 3 mayoral lists before wiring. Job-48 passed five PostgreSQL tests and both live Chrome checks at 390/1440, including Calvas scopes, prior cantons, clearing when switching to Paltas and disabled uploads. Disposable resources removed. Job-47 began Paltas source checks in parallel.
- L43 — Calvas independent S1/S2 PASS; native approval acknowledged. Job-47 verified 43 Paltas profiles in parallel.
- L44 — Job-47 verified 43 CNE process 140 profiles for Paltas (`310`): 6 mayoral, 4 urban council, 5 rural council and 28 across seven rural parish-board scopes. No ballot assignments inferred.
- L45 — Paltas browser RED found 0 of 6 mayoral lists before wiring. Job-49 passed five PostgreSQL tests and both live Chrome checks at 390/1440, including Paltas scopes, records clearing between cantons, mayoral lists for all 16 cantons and disabled uploads.
- L46 — Paltas independent S1/S2 PASS; all 16 canton IDs have a mayoral catalog and all 17 registered catalog files are included in Docker. Native approval acknowledged. This completes the read-only rollout; current-process act capture and board-to-ballot assignments remain out of scope.
