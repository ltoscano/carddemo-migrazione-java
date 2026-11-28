---
key: cards/02
title: Data model for `CARDDATA` (CVACT02Y): table, keys, record mapping
labels: done, close-on-publish, ctx:cards, kind:schema, locked:table-carddata
depends: cards/01
order: 20
---
# Data model for `CARDDATA` (CVACT02Y): table, keys, record mapping

## Objective
Create the PostgreSQL table (Flyway migration) and the Java persistence model for the legacy VSAM entity **`CARDDATA`** (copybook `CVACT02Y`), owned by the `cards` context.

## Context
- Owner: `cards` (partition rule evidence: `analysis/partition.json` → `entity_owner.CARDDATA`; writers: `COCRDUPC`; readers: `CBACT02C`, `CBEXPORT`, `CBTRN01C`, `COCRDLIC`, `COCRDSLC`, `COCRDUPC`).
- Copybook: [`app/cpy/CVACT02Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CVACT02Y.cpy) — record(s): `CARD-RECORD`.
- AIX key: field `CARD-ACCT-ID`, offset 16 length 11 — from app/jcl/CARDFILE.jcl ALTERNATEINDEX AWS.M2.CARDDEMO.CARDDATA.VSAM.AIX
- PRIMARY key: field `CARD-NUM`, offset 0 length 16 — from app/jcl/CARDFILE.jcl CLUSTER AWS.M2.CARDDEMO.CARDDATA.VSAM.KSDS

- Golden source data: `app/data/ASCII/carddata.txt`.

### Field table (from the copybook)
| Level | Field | PIC / USAGE | Line |
|---|---|---|---|
| 01 | `CARD-RECORD` | `(group)` | 4 |
| 05 | `CARD-NUM` | `X(16)` | 5 |
| 05 | `CARD-ACCT-ID` | `9(11)` | 6 |
| 05 | `CARD-CVV-CD` | `9(03)` | 7 |
| 05 | `CARD-EMBOSSED-NAME` | `X(50)` | 8 |
| 05 | `CARD-EXPIRAION-DATE` | `X(10)` | 9 |
| 05 | `CARD-ACTIVE-STATUS` | `X(01)` | 10 |

## Suggested steps
1. Flyway migration `contexts/cards/src/main/resources/db/migration/V1_carddata__create_carddata.sql`: one column per elementary field; numeric `PIC S9(n)V99` → `NUMERIC(n+2,2)`; `PIC X(n)` → `CHAR(n)`/`VARCHAR(n)` keeping the declared length; PK = primary key field above; unique/non-unique index for each alternate index above.
2. Java record/entity in `dev.migration.cards.domain` and a repository in `infrastructure` (Spring Data JDBC or JPA, your choice, but keep `BigDecimal` for every decimal).
3. A fixed-width reader using the kernel `FixedRecord` that maps one fixture line to the entity.

## Acceptance criteria
- [ ] `cd contexts/cards && mvn -q -Dtest='*CarddataSchemaTest' test` is green: starts PostgreSQL via Testcontainers (Docker required), applies Flyway, and asserts PK and index definitions in `information_schema`/`pg_indexes`.
- [ ] Every line of the golden file parses into the entity; the count of parsed rows equals the count of non-empty lines of the file (`wc -l`, ignoring a trailing empty line).
- [ ] No `double`/`float`: `rg -n "double|float" contexts/cards/src/main` is empty.

### How to work on this issue (self-contained)
- Repository: `ltoscano/carddemo-migrazione-java`. Java module of this context: `contexts/cards/` (Maven, Java 21, Spring Boot 3.5.16). Run all commands from that directory unless stated otherwise.
- Upstream legacy source is **not** vendored here. Obtain it with: `git clone https://github.com/aws-samples/aws-mainframe-modernization-carddemo.git upstream && git -C upstream checkout 59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e` (Apache-2.0). All `path:line` references below are relative to that checkout and are linked to the exact commit.
- Analysis tooling (read-only, deterministic): `tools/legacy-analysis/` (README there). Pre-computed outputs: `analysis/` (`deps.json`, `partition.json`, `test-groups.json`, `nondeterminism.json`).
- Rules for every issue: amounts are `BigDecimal` (never `double`/`float`); keep the COBOL behaviour, do not invent idempotency or validations; stay inside the files named in this issue; if the COBOL contradicts a contract written here, stop and comment on the issue instead of guessing.
- Status label: this issue carries `todo`. Replace it with `in-progress` when you start and `done` when all acceptance criteria pass.

## Bounded context reference
- Context: `cards` (anchor entity `CARDDATA`), definition file [`contexts/cards/context.yaml`](../context.yaml)
- Context hash (sha256 of `cards` in `analysis/partition.json`, canonical JSON, reproduce with `python3 scripts/context_hash.py cards`): `bc73a546b40068b5606ff5a1071e4b4e5adf0b8c8f27d468ebffe259c798492e`
- `analysis/partition.json` sha256 `54b42fa669bbccc1c49a14fd2512dc87a91c28360e19d9303a4a2971ef70cb47`; `analysis/deps.json` sha256 `2ae1832e0fb86ebc6bd44deaccf61e76027ec347ba6ad1761812f17b8348f946`; `analysis/test-groups.json` sha256 `1de48d339f225374ffe8fe2f503472ecb74f8e916fd16c0b29f59e23771424f0`
- Owned entities: `CARDDATA`; programs in the context: `CBACT02C`, `COCRDLIC`, `COCRDSLC`, `COCRDUPC`.

## Dependency-graph nodes and edges
Node ids: `CTX:` context, `PGM:` program, `ENT:` data entity, `CPY:` copybook, `TRN:` CICS transaction, `JOB:` JCL job/step. Edge kinds follow the method document (`CALL`, `XCTL`, `LINK`, `DATA-R`, `DATA-W`, `COPY`, `EXEC`). Source: `analysis/deps.json`, `analysis/partition.json`.
- Node `CTX:cards` with 4 program nodes: `PGM:CBACT02C`, `PGM:COCRDLIC`, `PGM:COCRDSLC`, `PGM:COCRDUPC`.

## Cut rules applied
Rule ids are those of `docs/bounded-context-method.md` §2.2 (evidence per program in `analysis/partition-report.md`):
- `R8` - Online/batch program without owned-entity writes follows the entity bound to the domain copybooks it uses.
- `R5` - Online program writing entities of one group belongs to that context.
- `R2` - Entity group: entities written by the same online program, which is the only online writer of at least one, belong to the same group (transitive closure).
- `R4` - Owner of an entity = the context of the group that contains it (only entities with an online writer).

## Acceptance (execution compliance)
- **Acceptance command:** `acceptance/run-all.sh --issue cards/02` (from the repository root; the issue is `done` only when it exits 0).
- Execution compliance = the Java system must reproduce, for the same inputs, what the legacy COBOL produced: (a) program output / screens, (b) resulting state of the data entities, (c) MQ messages put on the queues. The oracle is the golden recorded from the legacy program (GnuCOBOL for batch), never a hand-written expectation.
- Oracle: structural (module builds, packages, tables/keys match the copybook layouts and the golden record lengths); no behavioural oracle needed for this issue kind (`schema`).
- Characterization command: `acceptance/run-all.sh --issue cards/02`; expected result: exit 0.

## Acceptance

- Test id: `cards/02` (type `contract`, status `ready`)
- Command: `acceptance/run-all.sh --issue cards/02`
- Oracle: `acceptance/golden/_datasets/CARDDATA.txt`
- Compares: data
- Done when the command exits 0 with result `PASS`; `PENDING`/`BLOCKED` results always exit non-zero.

(Snippet generated by `acceptance/tools/build_manifest.py` from `acceptance/issue-links.json`.)

## Required reading
Read these before writing code (paths relative to the repository root):
- `docs/migration-plan.md` - overall plan, target architecture, issue order (rule: every issue is verified by its characterization test, see `acceptance/README.md`).
- `docs/bounded-context-method.md` - §3.1 key conventions (K1/K2); §2.3 copybook rules (C1-C3).
- `contexts/cards/context.yaml` and `contexts/cards/README.md` - this context's definition and minimal contract.
- `docs/inconsistencies.md` - register of legacy inconsistencies (do not replicate silently): INC-DEP-10 — CSD: same TRANSID on multiple DEFINE PROGRAM.
- `docs/open-decisions.md` - decisions D1-D18 (see next section).
- `acceptance/README.md` - how the acceptance apparatus (execution compliance) works.

## Open decisions
Decisions recorded in `docs/open-decisions.md`. All of them are decided; those marked **relevant** change how this issue is implemented and must be respected. Where a decision is not yet applied to `analysis/partition.json` (D1/R16, D6), follow the official partition and the contract stated in the decision, and comment on the issue if they conflict.
- **D5** CICS screens: characterization and parity rewrite in Java + Angular (point 11) - **relevant** (see `docs/open-decisions.md#d5` and the ADR in `docs/decisions/`)
- **D4** Missing goldens for the batch programs that write (point 12) - **relevant** (see `docs/open-decisions.md#d4` and the ADR in `docs/decisions/`)
- **D11** "Batch/report" as a context? (point 6) - **relevant** (see `docs/open-decisions.md#d11` and the ADR in `docs/decisions/`)
- **D15** Global ddname -> DSN inference (point 14) - **relevant** (see `docs/open-decisions.md#d15` and the ADR in `docs/decisions/`)
- **D16** REST and event names derived from a template (point 15) - **relevant** (see `docs/open-decisions.md#d16` and the ADR in `docs/decisions/`)
- Other decisions (not flagged for this issue): D1, D2, D3, D6, D7, D8, D9, D10, D12, D13, D14, D17, D18.

## Worktree and labels
- Create your isolated worktree: `git worktree add ../wt/cards-02 -b agent/cards/02` (one worktree per agent and per issue; never share state between agents).
- Labels: `done`, `close-on-publish`, `ctx:cards`, `kind:schema`, `locked:table-carddata`. `locked:<contract or table>` labels mean only one open issue may hold that lock at a time.

## Retroactive tracking
- **close-on-publish**: tracked retroactively: deviation from method (issues before code, §9.2). The work already exists in the tested skeleton: `contexts/cards` (package `dev.migration.cards`, Spring Boot 3.5.16): 18 tests, 17 pass, 1 skipped (`@Disabled` PF-key/BMS characterization stub, no CICS oracle).
- The publish script opens this issue and closes it with a comment linking the commit that contains `contexts/cards/` (sha taken at publish time).

## Dependencies (must be `done` first)
- {{dep:cards/01}} - Bootstrap the `cards` module on the shared core

## Status
Label `done` (states: `todo` / `in-progress` / `done`; special: `pending-golden`, `blocked`, `close-on-publish`).
