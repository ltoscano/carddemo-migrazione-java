---
key: accounts/03
title: Data model for `CUSTDATA` (CUSTREC): table, keys, record mapping
labels: todo, ctx:accounts, kind:schema, locked:table-custdata
depends: accounts/01
order: 5
---
# Data model for `CUSTDATA` (CUSTREC): table, keys, record mapping

## Objective
Create the PostgreSQL table (Flyway migration) and the Java persistence model for the legacy VSAM entity **`CUSTDATA`** (copybook `CUSTREC`), owned by the `accounts` context.

## Context
- Owner: `accounts` (partition rule evidence: `analysis/partition.json` → `entity_owner.CUSTDATA`; writers: `COACTUPC`; readers: `CBCUS01C`, `CBEXPORT`, `CBSTM03B`, `CBTRN01C`, `COACTUPC`, `COACTVWC`).
- Copybook: [`app/cpy/CUSTREC.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CUSTREC.cpy) — record(s): `CUSTOMER-RECORD`.
- PRIMARY key: field `CUST-ID`, offset 0 length 9 — from app/jcl/CUSTFILE.jcl CLUSTER AWS.M2.CARDDEMO.CUSTDATA.VSAM.KSDS

- Golden source data: `app/data/ASCII/custdata.txt`.

### Field table (from the copybook)
| Level | Field | PIC / USAGE | Line |
|---|---|---|---|
| 01 | `CUSTOMER-RECORD` | `(group)` | 4 |
| 05 | `CUST-ID` | `9(09)` | 5 |
| 05 | `CUST-FIRST-NAME` | `X(25)` | 6 |
| 05 | `CUST-MIDDLE-NAME` | `X(25)` | 7 |
| 05 | `CUST-LAST-NAME` | `X(25)` | 8 |
| 05 | `CUST-ADDR-LINE-1` | `X(50)` | 9 |
| 05 | `CUST-ADDR-LINE-2` | `X(50)` | 10 |
| 05 | `CUST-ADDR-LINE-3` | `X(50)` | 11 |
| 05 | `CUST-ADDR-STATE-CD` | `X(02)` | 12 |
| 05 | `CUST-ADDR-COUNTRY-CD` | `X(03)` | 13 |
| 05 | `CUST-ADDR-ZIP` | `X(10)` | 14 |
| 05 | `CUST-PHONE-NUM-1` | `X(15)` | 15 |
| 05 | `CUST-PHONE-NUM-2` | `X(15)` | 16 |
| 05 | `CUST-SSN` | `9(09)` | 17 |
| 05 | `CUST-GOVT-ISSUED-ID` | `X(20)` | 18 |
| 05 | `CUST-DOB-YYYYMMDD` | `X(10)` | 19 |
| 05 | `CUST-EFT-ACCOUNT-ID` | `X(10)` | 20 |
| 05 | `CUST-PRI-CARD-HOLDER-IND` | `X(01)` | 21 |
| 05 | `CUST-FICO-CREDIT-SCORE` | `9(03)` | 22 |

## Suggested steps
1. Flyway migration `contexts/accounts/src/main/resources/db/migration/V1_custdata__create_custdata.sql`: one column per elementary field; numeric `PIC S9(n)V99` → `NUMERIC(n+2,2)`; `PIC X(n)` → `CHAR(n)`/`VARCHAR(n)` keeping the declared length; PK = primary key field above; unique/non-unique index for each alternate index above.
2. Java record/entity in `dev.migration.accounts.domain` and a repository in `infrastructure` (Spring Data JDBC or JPA, your choice, but keep `BigDecimal` for every decimal).
3. A fixed-width reader using the kernel `FixedRecord` that maps one fixture line to the entity.

## Acceptance criteria
- [ ] `cd contexts/accounts && mvn -q -Dtest='*CustdataSchemaTest' test` is green: starts PostgreSQL via Testcontainers (Docker required), applies Flyway, and asserts PK and index definitions in `information_schema`/`pg_indexes`.
- [ ] Every line of the golden file parses into the entity; the count of parsed rows equals the count of non-empty lines of the file (`wc -l`, ignoring a trailing empty line).
- [ ] No `double`/`float`: `rg -n "double|float" contexts/accounts/src/main` is empty.

### How to work on this issue (self-contained)
- Repository: `ltoscano/carddemo-migrazione-java`. Java module of this context: `contexts/accounts/` (Maven, Java 21, Spring Boot 3.5.16). Run all commands from that directory unless stated otherwise.
- Upstream legacy source is **not** vendored here. Obtain it with: `git clone https://github.com/aws-samples/aws-mainframe-modernization-carddemo.git upstream && git -C upstream checkout 59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e` (Apache-2.0). All `path:line` references below are relative to that checkout and are linked to the exact commit.
- Analysis tooling (read-only, deterministic): `tools/legacy-analysis/` (README there). Pre-computed outputs: `analysis/` (`deps.json`, `partition.json`, `test-groups.json`, `nondeterminism.json`).
- Rules for every issue: amounts are `BigDecimal` (never `double`/`float`); keep the COBOL behaviour, do not invent idempotency or validations; stay inside the files named in this issue; if the COBOL contradicts a contract written here, stop and comment on the issue instead of guessing.
- Status label: this issue carries `todo`. Replace it with `in-progress` when you start and `done` when all acceptance criteria pass.

## Bounded context reference
- Context: `accounts` (anchor entity `ACCTDATA`), definition file [`contexts/accounts/context.yaml`](../context.yaml)
- Context hash (sha256 of `accounts` in `analysis/partition.json`, canonical JSON, reproduce with `python3 scripts/context_hash.py accounts`): `88b55572d08aad4379f0bd86713ac2f45bdca94b4faf0cf065a43157ff7b342a`
- `analysis/partition.json` sha256 `54b42fa669bbccc1c49a14fd2512dc87a91c28360e19d9303a4a2971ef70cb47`; `analysis/deps.json` sha256 `2ae1832e0fb86ebc6bd44deaccf61e76027ec347ba6ad1761812f17b8348f946`; `analysis/test-groups.json` sha256 `1de48d339f225374ffe8fe2f503472ecb74f8e916fd16c0b29f59e23771424f0`
- Owned entities: `ACCTDATA`, `CUSTDATA`, `DISCGRP`; programs in the context: `CBACT01C`, `CBACT04C`, `CBCUS01C`, `CBSTM03A`, `CBSTM03B`, `COACTUPC`, `COACTVWC`.

## Dependency-graph nodes and edges
Node ids: `CTX:` context, `PGM:` program, `ENT:` data entity, `CPY:` copybook, `TRN:` CICS transaction, `JOB:` JCL job/step. Edge kinds follow the method document (`CALL`, `XCTL`, `LINK`, `DATA-R`, `DATA-W`, `COPY`, `EXEC`). Source: `analysis/deps.json`, `analysis/partition.json`.
- Node `CTX:accounts` with 7 program nodes: `PGM:CBACT01C`, `PGM:CBACT04C`, `PGM:CBCUS01C`, `PGM:CBSTM03A`, `PGM:CBSTM03B`, `PGM:COACTUPC`, `PGM:COACTVWC`.
- Contract edge: `CTX:accounts` consumes `ENT:CARDXREF` from `CTX:transactions` (read).
- Contract edge: `CTX:accounts` consumes `ENT:TCATBALF` from `CTX:transactions` (read).

## Cut rules applied
Rule ids are those of `docs/bounded-context-method.md` §2.2 (evidence per program in `analysis/partition-report.md`):
- `R8` - Online/batch program without owned-entity writes follows the entity bound to the domain copybooks it uses.
- `R5` - Online program writing entities of one group belongs to that context.
- `R12` - Optional module: one context per module directory.
- `R6` - Read-only online program (or entity without writer) follows the largest number of distinct entities read.
- `R2` - Entity group: entities written by the same online program, which is the only online writer of at least one, belong to the same group (transitive closure).
- `R4` - Owner of an entity = the context of the group that contains it (only entities with an online writer).

## Acceptance (execution compliance)
- **Acceptance command:** `acceptance/run-all.sh --issue accounts/03` (from the repository root; the issue is `done` only when it exits 0).
- Execution compliance = the Java system must reproduce, for the same inputs, what the legacy COBOL produced: (a) program output / screens, (b) resulting state of the data entities, (c) MQ messages put on the queues. The oracle is the golden recorded from the legacy program (GnuCOBOL for batch), never a hand-written expectation.
- Oracle: structural (module builds, packages, tables/keys match the copybook layouts and the golden record lengths); no behavioural oracle needed for this issue kind (`schema`).
- Characterization command: `acceptance/run-all.sh --issue accounts/03`; expected result: exit 0.

## Acceptance

- Test id: `accounts/03` (type `contract`, status `ready`)
- Command: `acceptance/run-all.sh --issue accounts/03`
- Oracle: `acceptance/golden/_datasets/CUSTDATA.txt`
- Compares: data
- Done when the command exits 0 with result `PASS`; `PENDING`/`BLOCKED` results always exit non-zero.

(Snippet generated by `acceptance/tools/build_manifest.py` from `acceptance/issue-links.json`.)

## Required reading
Read these before writing code (paths relative to the repository root):
- `docs/migration-plan.md` - overall plan, target architecture, issue order (rule: every issue is verified by its characterization test, see `acceptance/README.md`).
- `docs/bounded-context-method.md` - §3.1 key conventions (K1/K2); §2.3 copybook rules (C1-C3).
- `contexts/accounts/context.yaml` and `contexts/accounts/README.md` - this context's definition and minimal contract.
- `docs/inconsistencies.md` - register of legacy inconsistencies (do not replicate silently): INC-DEP-01 — CBTRN01C has no JCL and no callers; INC-LAY-01 — CDEMO-CARD-NUM numeric 9(16) while the card number is alphanumeric X(16); INC-NAM-04 — Two copybooks define CUSTOMER-RECORD (CUSTREC and CVCUS01Y); INC-NAM-05 — Same VSAM files with different DD names across programs.
- `docs/open-decisions.md` - decisions D1-D18 (see next section).
- `acceptance/README.md` - how the acceptance apparatus (execution compliance) works.

## Open decisions
Decisions recorded in `docs/open-decisions.md`. All of them are decided; those marked **relevant** change how this issue is implemented and must be respected. Where a decision is not yet applied to `analysis/partition.json` (D1/R16, D6), follow the official partition and the contract stated in the decision, and comment on the issue if they conflict.
- **D1** Five batch programs on which the two partitioners disagree (point 5; links point 6) - **relevant** (see `docs/open-decisions.md#d1` and the ADR in `docs/decisions/`)
- **D5** CICS screens: characterization and parity rewrite in Java + Angular (point 11) - **relevant** (see `docs/open-decisions.md#d5` and the ADR in `docs/decisions/`)
- **D4** Missing goldens for the batch programs that write (point 12) - **relevant** (see `docs/open-decisions.md#d4` and the ADR in `docs/decisions/`)
- **D6** Owner of CARDXREF / CXACAIX (point 1) - **relevant** (see `docs/open-decisions.md#d6` and the ADR in `docs/decisions/`)
- **D7** `S9(10)V99` overpunch and message code page (point 17, signs part) - **relevant** (see `docs/open-decisions.md#d7` and the ADR in `docs/decisions/`)
- **D8** TRXFL without owner (point 2) - **relevant** (see `docs/open-decisions.md#d8` and the ADR in `docs/decisions/`)
- **D10** Threshold sensitivity (point 4) - **relevant** (see `docs/open-decisions.md#d10` and the ADR in `docs/decisions/`)
- **D11** "Batch/report" as a context? (point 6) - **relevant** (see `docs/open-decisions.md#d11` and the ADR in `docs/decisions/`)
- **D14** Assembler and external services (point 13) - **relevant** (see `docs/open-decisions.md#d14` and the ADR in `docs/decisions/`)
- **D15** Global ddname -> DSN inference (point 14) - **relevant** (see `docs/open-decisions.md#d15` and the ADR in `docs/decisions/`)
- **D16** REST and event names derived from a template (point 15) - **relevant** (see `docs/open-decisions.md#d16` and the ADR in `docs/decisions/`)
- Other decisions (not flagged for this issue): D2, D3, D9, D12, D13, D17, D18.

## Worktree and labels
- Create your isolated worktree: `git worktree add ../wt/accounts-03 -b agent/accounts/03` (one worktree per agent and per issue; never share state between agents).
- Labels: `todo`, `ctx:accounts`, `kind:schema`, `locked:table-custdata`. `locked:<contract or table>` labels mean only one open issue may hold that lock at a time.

## Dependencies (must be `done` first)
- {{dep:accounts/01}} - Bootstrap the `accounts` module on the shared core

## Status
Label `todo` (states: `todo` / `in-progress` / `done`; special: `pending-golden`, `blocked`, `close-on-publish`).
