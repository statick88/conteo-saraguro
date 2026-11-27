# PostgreSQL and Compose for Conteo
Extend the verified local pilot on a separate branch, with a fresh PostgreSQL volume and no data migration or deployment.
Keep the same synthetic HTTP acceptance flow; review code after implementation and functional verification.

## Specs

- S1 — “por la cantidad de informacion y actas a procesar, creo es mejor utilziar docker compose para levantar y cambiar a postresql”
- S2 — “Implementar ahora en una rama nueva”: “Conservar el piloto actual, arrancar PostgreSQL con un volumen nuevo y probar que la corrección no duplica votos. Sin migrar datos existentes ni desplegar.”
- S3 — “si aplicamos por defecto tdd, primero los test, luego el codigo si y solo si al final se realiza los test”
- S4 — “vamos a realizar las revisiones al final”

## Tasks

- T1 | S1–S4 | parent: test-first PostgreSQL tally and Compose with HTTP replay, persistence and documentation | done; implementation commit `d3ae7b2`

## Log

- L1 — “por la cantidad de informacion y actas a procesar, creo es mejor utilziar docker compose para levantar y cambiar a postresql”
- L2 — “Implementar ahora en una rama nueva”; `feat/postgres-compose` starts at the unchanged SQLite pilot `67d8a1b`. Local synthetic use only; no migration, remote, or deployment.
- L3 — RED exit 1 on missing PostgreSQL configuration: expected configuration error and no local database; previous SQLite CLI instead created a file. First Compose runtime attempt brought up both services and passed the startup test, but two PostgreSQL tests errored on `Identifier.string` in the test setup. Fixed the setup to keep its generated schema name directly; fresh Compose proof (job-6) launched. Previous project stopped without deleting its volume; DB exited 0 and app exited 137 on stop.
- L4 — Independent static verification (`mwthas0y-5-mfcc`): no static correctness blocker; confirmed localhost bind, private DB, isolated test schema, named volume and transactional active pointer. No concurrent runtime proof yet; one instance of the HTTP server processes requests serially.
- L5 — Job-6 exit 0: both Compose services healthy, three tests passed against PostgreSQL (including 95/75 → 100/70, 190 votes and 2/3 boards, unchanged after rejected approvals), exact original persisted after a full Compose stop/start. Host CSV for the restart-only unapproved capture remained zero. Test services stopped; named volumes preserved. No load or concurrency stress test.
- L6 — Final native review `review-9849312c76acaf38` approved and acknowledged. One non-blocking suggestion (`R2-advisory-lock-key`): name and document the reserved lock key. Local delivery commit `d3ae7b2`; no publishing or migration.
