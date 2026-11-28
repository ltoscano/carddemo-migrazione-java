---
key: transactions/05
title: Data model for `TRANSACT` (CVTRA05Y): table, keys, record mapping
labels: todo, ctx:transactions, kind:schema, locked:table-transact
depends: transactions/01
order: 37
---
# Data model for `TRANSACT` (CVTRA05Y): table, keys, record mapping

## Objective
Create the PostgreSQL table (Flyway migration) and the Java persistence model for the legacy VSAM entity **`TRANSACT`** (copybook `CVTRA05Y`), owned by the `transactions` context.

## Context
- Owner: `transactions` (partition rule evidence: `analysis/partition.json` → `entity_owner.TRANSACT`; writers: `CBTRN02C`, `COBIL00C`, `COTRN02C`; readers: `CBEXPORT`, `CBTRN01C`, `COBIL00C`, `COTRN00C`, `COTRN01C`, `COTRN02C`).
- Copybook: [`app/cpy/CVTRA05Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CVTRA05Y.cpy) — record(s): `TRAN-RECORD`.
- AIX key: field `TRAN-PROC-TS`, offset 304 length 26 — from app/jcl/TRANIDX.jcl ALTERNATEINDEX AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX
- PRIMARY key: field `TRAN-ID`, offset 0 length 16 — from app/jcl/TRANFILE.jcl CLUSTER AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS
- Absorbed entities (same owner, rule R4): `TCATBALF`
- Golden source data: `app/data/ASCII/dailytran.txt`.

### Field table (from the copybook)
| Level | Field | PIC / USAGE | Line |
|---|---|---|---|
| 01 | `TRAN-RECORD` | `(group)` | 4 |
| 05 | `TRAN-ID` | `X(16)` | 5 |
| 05 | `TRAN-TYPE-CD` | `X(02)` | 6 |
| 05 | `TRAN-CAT-CD` | `9(04)` | 7 |
| 05 | `TRAN-SOURCE` | `X(10)` | 8 |
| 05 | `TRAN-DESC` | `X(100)` | 9 |
| 05 | `TRAN-AMT` | `S9(09)V99` | 10 |
| 05 | `TRAN-MERCHANT-ID` | `9(09)` | 11 |
| 05 | `TRAN-MERCHANT-NAME` | `X(50)` | 12 |
| 05 | `TRAN-MERCHANT-CITY` | `X(50)` | 13 |
| 05 | `TRAN-MERCHANT-ZIP` | `X(10)` | 14 |
| 05 | `TRAN-CARD-NUM` | `X(16)` | 15 |
| 05 | `TRAN-ORIG-TS` | `X(26)` | 16 |
| 05 | `TRAN-PROC-TS` | `X(26)` | 17 |

## Suggested steps
1. Flyway migration `contexts/transactions/src/main/resources/db/migration/V1_transact__create_transact.sql`: one column per elementary field; numeric `PIC S9(n)V99` → `NUMERIC(n+2,2)`; `PIC X(n)` → `CHAR(n)`/`VARCHAR(n)` keeping the declared length; PK = primary key field above; unique/non-unique index for each alternate index above.
2. Java record/entity in `dev.migration.transactions.domain` and a repository in `infrastructure` (Spring Data JDBC or JPA, your choice, but keep `BigDecimal` for every decimal).
3. A fixed-width reader using the kernel `FixedRecord` that maps one fixture line to the entity.

## Acceptance criteria
- [ ] `cd contexts/transactions && mvn -q -Dtest='*TransactSchemaTest' test` is green: starts PostgreSQL via Testcontainers (Docker required), applies Flyway, and asserts PK and index definitions in `information_schema`/`pg_indexes`.
- [ ] Every line of the golden file parses into the entity; the count of parsed rows equals the count of non-empty lines of the file (`wc -l`, ignoring a trailing empty line).
- [ ] No `double`/`float`: `rg -n "double|float" contexts/transactions/src/main` is empty.

### How to work on this issue (self-contained)
- Repository: `ltoscano/carddemo-migrazione-java`. Java module of this context: `contexts/transactions/` (Maven, Java 21, Spring Boot 3.5.16). Run all commands from that directory unless stated otherwise.
- Upstream legacy source is **not** vendored here. Obtain it with: `git clone https://github.com/aws-samples/aws-mainframe-modernization-carddemo.git upstream && git -C upstream checkout 59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e` (Apache-2.0). All `path:line` references below are relative to that checkout and are linked to the exact commit.
- Analysis tooling (read-only, deterministic): `tools/legacy-analysis/` (README there). Pre-computed outputs: `analysis/` (`deps.json`, `partition.json`, `test-groups.json`, `nondeterminism.json`).
- Rules for every issue: amounts are `BigDecimal` (never `double`/`float`); keep the COBOL behaviour, do not invent idempotency or validations; stay inside the files named in this issue; if the COBOL contradicts a contract written here, stop and comment on the issue instead of guessing.
- Status label: this issue carries `todo`. Replace it with `in-progress` when you start and `done` when all acceptance criteria pass.

## Bounded context reference
- Context: `transactions` (anchor entity `TRANSACT`), definition file [`contexts/transactions/context.yaml`](../context.yaml)
- Context hash (sha256 of `transactions` in `analysis/partition.json`, canonical JSON, reproduce with `python3 scripts/context_hash.py transactions`): `26a576d1aa307bb8b147a1914a5fea8e8d67db8091ba4934a16da57be0e51d6e`
- `analysis/partition.json` sha256 `54b42fa669bbccc1c49a14fd2512dc87a91c28360e19d9303a4a2971ef70cb47`; `analysis/deps.json` sha256 `2ae1832e0fb86ebc6bd44deaccf61e76027ec347ba6ad1761812f17b8348f946`; `analysis/test-groups.json` sha256 `1de48d339f225374ffe8fe2f503472ecb74f8e916fd16c0b29f59e23771424f0`
- Owned entities: `CARDXREF`, `TCATBALF`, `TRANCATG`, `TRANSACT`, `TRANTYPE`; programs in the context: `CBACT03C`, `CBTRN02C`, `CBTRN03C`, `COBIL00C`, `CORPT00C`, `COTRN00C`, `COTRN01C`, `COTRN02C`.

## Dependency-graph nodes and edges
Node ids: `CTX:` context, `PGM:` program, `ENT:` data entity, `CPY:` copybook, `TRN:` CICS transaction, `JOB:` JCL job/step. Edge kinds follow the method document (`CALL`, `XCTL`, `LINK`, `DATA-R`, `DATA-W`, `COPY`, `EXEC`). Source: `analysis/deps.json`, `analysis/partition.json`.
- Node `CTX:transactions` with 8 program nodes: `PGM:CBACT03C`, `PGM:CBTRN02C`, `PGM:CBTRN03C`, `PGM:COBIL00C`, `PGM:CORPT00C`, `PGM:COTRN00C`, `PGM:COTRN01C`, `PGM:COTRN02C`.
- Contract edge: `CTX:transactions` consumes `ENT:ACCTDATA` from `CTX:accounts` (read).
- Contract edge: `CTX:transactions` consumes `ENT:ACCTDATA` from `CTX:accounts` (write).

## Cut rules applied
Rule ids are those of `docs/bounded-context-method.md` §2.2 (evidence per program in `analysis/partition-report.md`):
- `R8` - Online/batch program without owned-entity writes follows the entity bound to the domain copybooks it uses.
- `R5` - Online program writing entities of one group belongs to that context.
- `R9` - Read-only batch touching one group follows the data.
- `R6` - Read-only online program (or entity without writer) follows the largest number of distinct entities read.
- `R6b` - Reference entity follows the context that reads it most (tie-break: lower id).
- `R2` - Entity group: entities written by the same online program, which is the only online writer of at least one, belong to the same group (transitive closure).
- `R4` - Owner of an entity = the context of the group that contains it (only entities with an online writer).

## Acceptance (execution compliance)
- **Acceptance command:** `acceptance/run-all.sh --issue transactions/05` (from the repository root; the issue is `done` only when it exits 0).
- Execution compliance = the Java system must reproduce, for the same inputs, what the legacy COBOL produced: (a) program output / screens, (b) resulting state of the data entities, (c) MQ messages put on the queues. The oracle is the golden recorded from the legacy program (GnuCOBOL for batch), never a hand-written expectation.
- Oracle: structural (module builds, packages, tables/keys match the copybook layouts and the golden record lengths); no behavioural oracle needed for this issue kind (`schema`).
- Characterization command: `acceptance/run-all.sh --issue transactions/05`; expected result: exit 0.

## Acceptance

- Test id: `transactions/05` (type `contract`, status `pending-golden`)
- Command: `acceptance/run-all.sh --issue transactions/05`
- Oracle: `none yet`
- Note: no legacy data fixture for TRANSACT in app/data/ASCII.
- Done when the command exits 0 with result `PASS`; `PENDING`/`BLOCKED` results always exit non-zero.

(Snippet generated by `acceptance/tools/build_manifest.py` from `acceptance/issue-links.json`.)

## Required reading
Read these before writing code (paths relative to the repository root):
- `docs/migration-plan.md` - overall plan, target architecture, issue order (rule: every issue is verified by its characterization test, see `acceptance/README.md`).
- `docs/bounded-context-method.md` - §3.1 key conventions (K1/K2); §2.3 copybook rules (C1-C3).
- `contexts/transactions/context.yaml` and `contexts/transactions/README.md` - this context's definition and minimal contract.
- `docs/inconsistencies.md` - register of legacy inconsistencies (do not replicate silently): INC-LAY-03 — COTRN02C: amount with 9 integer digits displayed in an 8-digit field; INC-NAM-05 — Same VSAM files with different DD names across programs.
- `docs/open-decisions.md` - decisions D1-D18 (see next section).
- `acceptance/README.md` - how the acceptance apparatus (execution compliance) works.

## Open decisions
Decisions recorded in `docs/open-decisions.md`. All of them are decided; those marked **relevant** change how this issue is implemented and must be respected. Where a decision is not yet applied to `analysis/partition.json` (D1/R16, D6), follow the official partition and the contract stated in the decision, and comment on the issue if they conflict.
- **D1** Five batch programs on which the two partitioners disagree (point 5; links point 6) - **relevant** (see `docs/open-decisions.md#d1` and the ADR in `docs/decisions/`)
- **D5** CICS screens: characterization and parity rewrite in Java + Angular (point 11) - **relevant** (see `docs/open-decisions.md#d5` and the ADR in `docs/decisions/`)
- **D4** Missing goldens for the batch programs that write (point 12) - **relevant** (see `docs/open-decisions.md#d4` and the ADR in `docs/decisions/`)
- **D6** Owner of CARDXREF / CXACAIX (point 1) - **relevant** (see `docs/open-decisions.md#d6` and the ADR in `docs/decisions/`)
- **D7** `S9(10)V99` overpunch and message code page (point 17, signs part) - **relevant** (see `docs/open-decisions.md#d7` and the ADR in `docs/decisions/`)
- **D10** Threshold sensitivity (point 4) - **relevant** (see `docs/open-decisions.md#d10` and the ADR in `docs/decisions/`)
- **D11** "Batch/report" as a context? (point 6) - **relevant** (see `docs/open-decisions.md#d11` and the ADR in `docs/decisions/`)
- **D15** Global ddname -> DSN inference (point 14) - **relevant** (see `docs/open-decisions.md#d15` and the ADR in `docs/decisions/`)
- **D16** REST and event names derived from a template (point 15) - **relevant** (see `docs/open-decisions.md#d16` and the ADR in `docs/decisions/`)
- Other decisions (not flagged for this issue): D2, D3, D8, D9, D12, D13, D14, D17, D18.

## Worktree and labels
- Create your isolated worktree: `git worktree add ../wt/transactions-05 -b agent/transactions/05` (one worktree per agent and per issue; never share state between agents).
- Labels: `todo`, `ctx:transactions`, `kind:schema`, `locked:table-transact`. `locked:<contract or table>` labels mean only one open issue may hold that lock at a time.

## Dependencies (must be `done` first)
- {{dep:transactions/01}} - Bootstrap the `transactions` module on the shared core

## Status
Label `todo` (states: `todo` / `in-progress` / `done`; special: `pending-golden`, `blocked`, `close-on-publish`).
