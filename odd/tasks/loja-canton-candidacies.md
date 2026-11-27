# Loja canton candidacies
Use official public Voto Informado profiles; keep the dataset separate by jurisdiction. Read-only until the official forms and ballot assignments support an operational capture path.

## Specs

- S1 — “vamos por canton y junta parroquial, si ya esta saraguro, vamos por loja”
- S2 — “La idea es tener información de todos los candidatos en un solo sistema al momento de subir el acta”

## Tasks

- T1 | S1–S2 | Verify public profiles, then add read-only Loja canton mayor, rural and two urban council catalogs, and 13 parish-board catalogs with territorial isolation | verified; implementation `8c37b8a`

## Log

- L1 — “vamos por canton y junta parroquial, si ya esta saraguro, vamos por loja”
- L2 — Public CNE process 140, Loja province `11`, Loja canton `300`: 8 mayoral and 7 rural council lists on the index; two urban districts under dignity 12; 13 rural parishes under dignity 6. Generic urban dignity 5 did not accept the filters in job-33, which exited 1; dignity 12 is the explicitly scoped route. Candidate names and members are not verified until individual profiles are read. No authorization to infer precinct-to-urban-ballot assignments.
- L3 — Job-34 exit 0: 82 official profiles in 17 scopes (8 mayor, 7 rural council, 6/8 urban districts, 53 parish lists in 13 rural parishes). Checked each profile's province, canton, dignity and applicable parish/circumscription codes; stored public names, list IDs and profile IDs. Party display text normalizes whitespace only.
- L4 — Browser RED expected eight mayoral lists but found four Saraguro rows before implementation; GREEN 390/1440 for 17 Loja scopes, Saraguro regression, shared Prefectura and territory isolation. Official upload stays disabled. SQLite/PostgreSQL vote workflow not changed. Job-35 exit 0: both Compose services healthy, five server tests passed and Chromium on live `/loja` at 390/1440 passed canton candidacy and 1,312-board territorial checks; test project stopped. Independent verifier `mwtucjel-a-8uiu` launched.
- L5 — To avoid repeating a provider context-budget stop on the earlier combined extraction, isolate the territorial and candidacy snapshots from the runtime wiring into separate locally buildable work units. No review override or publishing. Inert data-only units: territory `ee33e25` and candidacies `958e563`. Application wiring and tests remain a separate candidate.
- L6 — The standalone Playwright verifier passed against the rendered local catalog at 390 px and 1440 px. It covered the eight Loja mayoral lists, seven rural-council lists, both urban districts (6/8), thirteen parish-board scopes, all sixteen mayoral canton entries and Saraguro isolation. The browser environment was prepared locally because Python 3.15 cannot install the pinned `psycopg-binary==3.2.13`; this verifier does not import it. Implementation was already included in `8c37b8a`; no operational act capture was enabled.
- L7 — Native assessment for this documentation-only closure was unassessable because unrelated untracked design/list directories require an explicit review-scope declaration. The verified rendered-catalog check remains the functional evidence; no review authority was started or bypassed.
