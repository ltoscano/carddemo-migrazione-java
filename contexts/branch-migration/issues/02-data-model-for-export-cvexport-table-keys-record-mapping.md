---
key: branch-migration/02
title: Data model for `EXPORT` (CVEXPORT): table, keys, record mapping
labels: todo, ctx:branch-migration, kind:schema, locked:table-export
depends: branch-migration/01
order: 15
---
# Data model for `EXPORT` (CVEXPORT): table, keys, record mapping

## Objective
Create the PostgreSQL table (Flyway migration) and the Java persistence model for the legacy VSAM entity **`EXPORT`** (copybook `CVEXPORT`), owned by the `branch-migration` context.

## Context
- Owner: `branch-migration` (partition rule evidence: `analysis/partition.json` → `entity_owner.EXPORT`; writers: `CBEXPORT`; readers: `CBIMPORT`).
- Copybook: [`app/cpy/CVEXPORT.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CVEXPORT.cpy) — record(s): `EXPORT-RECORD`.
- PRIMARY key: offset 28 length 4 — from app/jcl/CBEXPORT.jcl CLUSTER AWS.M2.CARDDEMO.EXPORT.DATA

- Golden source data: `(none in app/data; derive from the COBOL program that writes it)` (**file not found in the clone — check the path**).

### Field table (from the copybook)
| Level | Field | PIC / USAGE | Line |
|---|---|---|---|
| 01 | `EXPORT-RECORD` | `(group)` | 9 |
| 05 | `EXPORT-REC-TYPE` | `X(1)` | 10 |
| 05 | `EXPORT-TIMESTAMP` | `X(26)` | 11 |
| 05 | `EXPORT-TIMESTAMP-R` | `(group)` | 12 |
| 10 | `EXPORT-DATE` | `X(10)` | 13 |
| 10 | `EXPORT-DATE-TIME-SEP` | `X(1)` | 14 |
| 10 | `EXPORT-TIME` | `X(15)` | 15 |
| 05 | `EXPORT-SEQUENCE-NUM` | `9(9)` COMP | 16 |
| 05 | `EXPORT-BRANCH-ID` | `X(4)` | 17 |
| 05 | `EXPORT-REGION-CODE` | `X(5)` | 18 |
| 05 | `EXPORT-RECORD-DATA` | `X(460)` | 19 |
| 05 | `EXPORT-CUSTOMER-DATA` | `(group)` | 24 |
| 10 | `EXP-CUST-ID` | `9(09)` COMP | 25 |
| 10 | `EXP-CUST-FIRST-NAME` | `X(25)` | 26 |
| 10 | `EXP-CUST-MIDDLE-NAME` | `X(25)` | 27 |
| 10 | `EXP-CUST-LAST-NAME` | `X(25)` | 28 |
| 10 | `EXP-CUST-ADDR-LINES` | `(group)` | 29 |
| 15 | `EXP-CUST-ADDR-LINE` | `X(50)` | 30 |
| 10 | `EXP-CUST-ADDR-STATE-CD` | `X(02)` | 31 |
| 10 | `EXP-CUST-ADDR-COUNTRY-CD` | `X(03)` | 32 |
| 10 | `EXP-CUST-ADDR-ZIP` | `X(10)` | 33 |
| 10 | `EXP-CUST-PHONE-NUMS` | `(group)` | 34 |
| 15 | `EXP-CUST-PHONE-NUM` | `X(15)` | 35 |
| 10 | `EXP-CUST-SSN` | `9(09)` | 36 |
| 10 | `EXP-CUST-GOVT-ISSUED-ID` | `X(20)` | 37 |
| 10 | `EXP-CUST-DOB-YYYY-MM-DD` | `X(10)` | 38 |
| 10 | `EXP-CUST-EFT-ACCOUNT-ID` | `X(10)` | 39 |
| 10 | `EXP-CUST-PRI-CARD-HOLDER-IND` | `X(01)` | 40 |
| 10 | `EXP-CUST-FICO-CREDIT-SCORE` | `9(03)` COMP-3 | 41 |
| 05 | `EXPORT-ACCOUNT-DATA` | `(group)` | 47 |
| 10 | `EXP-ACCT-ID` | `9(11)` | 48 |
| 10 | `EXP-ACCT-ACTIVE-STATUS` | `X(01)` | 49 |
| 10 | `EXP-ACCT-CURR-BAL` | `S9(10)V99` COMP-3 | 50 |
| 10 | `EXP-ACCT-CREDIT-LIMIT` | `S9(10)V99` | 51 |
| 10 | `EXP-ACCT-CASH-CREDIT-LIMIT` | `S9(10)V99` COMP-3 | 52 |
| 10 | `EXP-ACCT-OPEN-DATE` | `X(10)` | 53 |
| 10 | `EXP-ACCT-EXPIRAION-DATE` | `X(10)` | 54 |
| 10 | `EXP-ACCT-REISSUE-DATE` | `X(10)` | 55 |
| 10 | `EXP-ACCT-CURR-CYC-CREDIT` | `S9(10)V99` | 56 |
| 10 | `EXP-ACCT-CURR-CYC-DEBIT` | `S9(10)V99` COMP | 57 |
| 10 | `EXP-ACCT-ADDR-ZIP` | `X(10)` | 58 |
| 10 | `EXP-ACCT-GROUP-ID` | `X(10)` | 59 |
| 05 | `EXPORT-TRANSACTION-DATA` | `(group)` | 65 |
| 10 | `EXP-TRAN-ID` | `X(16)` | 66 |
| 10 | `EXP-TRAN-TYPE-CD` | `X(02)` | 67 |
| 10 | `EXP-TRAN-CAT-CD` | `9(04)` | 68 |
| 10 | `EXP-TRAN-SOURCE` | `X(10)` | 69 |
| 10 | `EXP-TRAN-DESC` | `X(100)` | 70 |
| 10 | `EXP-TRAN-AMT` | `S9(09)V99` COMP-3 | 71 |
| 10 | `EXP-TRAN-MERCHANT-ID` | `9(09)` COMP | 72 |
| 10 | `EXP-TRAN-MERCHANT-NAME` | `X(50)` | 73 |
| 10 | `EXP-TRAN-MERCHANT-CITY` | `X(50)` | 74 |
| 10 | `EXP-TRAN-MERCHANT-ZIP` | `X(10)` | 75 |
| 10 | `EXP-TRAN-CARD-NUM` | `X(16)` | 76 |
| 10 | `EXP-TRAN-ORIG-TS` | `X(26)` | 77 |
| 10 | `EXP-TRAN-PROC-TS` | `X(26)` | 78 |
| 05 | `EXPORT-CARD-XREF-DATA` | `(group)` | 84 |
| 10 | `EXP-XREF-CARD-NUM` | `X(16)` | 85 |
| 10 | `EXP-XREF-CUST-ID` | `9(09)` | 86 |
| 10 | `EXP-XREF-ACCT-ID` | `9(11)` COMP | 87 |
| 05 | `EXPORT-CARD-DATA` | `(group)` | 93 |
| 10 | `EXP-CARD-NUM` | `X(16)` | 94 |
| 10 | `EXP-CARD-ACCT-ID` | `9(11)` COMP | 95 |
| 10 | `EXP-CARD-CVV-CD` | `9(03)` COMP | 96 |
| 10 | `EXP-CARD-EMBOSSED-NAME` | `X(50)` | 97 |
| 10 | `EXP-CARD-EXPIRAION-DATE` | `X(10)` | 98 |
| 10 | `EXP-CARD-ACTIVE-STATUS` | `X(01)` | 99 |

## Suggested steps
1. Flyway migration `contexts/branch-migration/src/main/resources/db/migration/V1_export__create_export.sql`: one column per elementary field; numeric `PIC S9(n)V99` → `NUMERIC(n+2,2)`; `PIC X(n)` → `CHAR(n)`/`VARCHAR(n)` keeping the declared length; PK = primary key field above; unique/non-unique index for each alternate index above.
2. Java record/entity in `dev.migration.branchmigration.domain` and a repository in `infrastructure` (Spring Data JDBC or JPA, your choice, but keep `BigDecimal` for every decimal).
3. A fixed-width reader using the kernel `FixedRecord` that maps one fixture line to the entity.

## Acceptance criteria
- [ ] `cd contexts/branch-migration && mvn -q -Dtest='*ExportSchemaTest' test` is green: starts PostgreSQL via Testcontainers (Docker required), applies Flyway, and asserts PK and index definitions in `information_schema`/`pg_indexes`.
- [ ] Every line of the golden file parses into the entity; the count of parsed rows equals the count of non-empty lines of the file (`wc -l`, ignoring a trailing empty line).
- [ ] No `double`/`float`: `rg -n "double|float" contexts/branch-migration/src/main` is empty.

### How to work on this issue (self-contained)
- Repository: `ltoscano/carddemo-migrazione-java`. Java module of this context: `contexts/branch-migration/` (Maven, Java 21, Spring Boot 3.5.16). Run all commands from that directory unless stated otherwise.
- Upstream legacy source is **not** vendored here. Obtain it with: `git clone https://github.com/aws-samples/aws-mainframe-modernization-carddemo.git upstream && git -C upstream checkout 59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e` (Apache-2.0). All `path:line` references below are relative to that checkout and are linked to the exact commit.
- Analysis tooling (read-only, deterministic): `tools/legacy-analysis/` (README there). Pre-computed outputs: `analysis/` (`deps.json`, `partition.json`, `test-groups.json`, `nondeterminism.json`).
- Rules for every issue: amounts are `BigDecimal` (never `double`/`float`); keep the COBOL behaviour, do not invent idempotency or validations; stay inside the files named in this issue; if the COBOL contradicts a contract written here, stop and comment on the issue instead of guessing.
- Status label: this issue carries `todo`. Replace it with `in-progress` when you start and `done` when all acceptance criteria pass.

## Bounded context reference
- Context: `branch-migration` (anchor entity `EXPORT`), definition file [`contexts/branch-migration/context.yaml`](../context.yaml)
- Context hash (sha256 of `branch-migration` in `analysis/partition.json`, canonical JSON, reproduce with `python3 scripts/context_hash.py branch-migration`): `c07a914e4539a1ec30e1bc8f0fe91dda388063f0ab66654c12689d1678a2e2f1`
- `analysis/partition.json` sha256 `54b42fa669bbccc1c49a14fd2512dc87a91c28360e19d9303a4a2971ef70cb47`; `analysis/deps.json` sha256 `2ae1832e0fb86ebc6bd44deaccf61e76027ec347ba6ad1761812f17b8348f946`; `analysis/test-groups.json` sha256 `1de48d339f225374ffe8fe2f503472ecb74f8e916fd16c0b29f59e23771424f0`
- Owned entities: `EXPORT`; programs in the context: `CBEXPORT`, `CBIMPORT`.

## Dependency-graph nodes and edges
Node ids: `CTX:` context, `PGM:` program, `ENT:` data entity, `CPY:` copybook, `TRN:` CICS transaction, `JOB:` JCL job/step. Edge kinds follow the method document (`CALL`, `XCTL`, `LINK`, `DATA-R`, `DATA-W`, `COPY`, `EXEC`). Source: `analysis/deps.json`, `analysis/partition.json`.
- Node `CTX:branch-migration` with 2 program nodes: `PGM:CBEXPORT`, `PGM:CBIMPORT`.
- Contract edge: `CTX:branch-migration` consumes `ENT:ACCTDATA` from `CTX:accounts` (read).
- Contract edge: `CTX:branch-migration` consumes `ENT:CUSTDATA` from `CTX:accounts` (read).
- Contract edge: `CTX:branch-migration` consumes `ENT:CARDDATA` from `CTX:cards` (read).
- Contract edge: `CTX:branch-migration` consumes `ENT:CARDXREF` from `CTX:transactions` (read).
- Contract edge: `CTX:branch-migration` consumes `ENT:TRANSACT` from `CTX:transactions` (read).

## Cut rules applied
Rule ids are those of `docs/bounded-context-method.md` §2.2 (evidence per program in `analysis/partition-report.md`):
- `R5` - Online program writing entities of one group belongs to that context.
- `R8` - Online/batch program without owned-entity writes follows the entity bound to the domain copybooks it uses.
- `R2` - Entity group: entities written by the same online program, which is the only online writer of at least one, belong to the same group (transitive closure).
- `R4` - Owner of an entity = the context of the group that contains it (only entities with an online writer).

## Acceptance (execution compliance)
- **Acceptance command:** `acceptance/run-all.sh --issue branch-migration/02` (from the repository root; the issue is `done` only when it exits 0).
- Execution compliance = the Java system must reproduce, for the same inputs, what the legacy COBOL produced: (a) program output / screens, (b) resulting state of the data entities, (c) MQ messages put on the queues. The oracle is the golden recorded from the legacy program (GnuCOBOL for batch), never a hand-written expectation.
- Oracle: structural (module builds, packages, tables/keys match the copybook layouts and the golden record lengths); no behavioural oracle needed for this issue kind (`schema`).
- Characterization command: `acceptance/run-all.sh --issue branch-migration/02`; expected result: exit 0.

## Acceptance

- Test id: `branch-migration/02` (type `contract`, status `pending-golden`)
- Command: `acceptance/run-all.sh --issue branch-migration/02`
- Oracle: `none yet`
- Note: EXPORT records only exist after running CBEXPORT (pending, D4).
- Done when the command exits 0 with result `PASS`; `PENDING`/`BLOCKED` results always exit non-zero.

(Snippet generated by `acceptance/tools/build_manifest.py` from `acceptance/issue-links.json`.)

## Required reading
Read these before writing code (paths relative to the repository root):
- `docs/migration-plan.md` - overall plan, target architecture, issue order (rule: every issue is verified by its characterization test, see `acceptance/README.md`).
- `docs/bounded-context-method.md` - §3.1 key conventions (K1/K2); §2.3 copybook rules (C1-C3).
- `contexts/branch-migration/context.yaml` and `contexts/branch-migration/README.md` - this context's definition and minimal contract.
- `docs/inconsistencies.md` - register of legacy inconsistencies (do not replicate silently): INC-DOC-06 — Twenty JCL not cited in the README; INC-DEP-02 — CBIMPORT.jcl does not define the DD CARDOUT used by the program; INC-NAM-05 — Same VSAM files with different DD names across programs.
- `docs/open-decisions.md` - decisions D1-D18 (see next section).
- `acceptance/README.md` - how the acceptance apparatus (execution compliance) works.

## Open decisions
Decisions recorded in `docs/open-decisions.md`. All of them are decided; those marked **relevant** change how this issue is implemented and must be respected. Where a decision is not yet applied to `analysis/partition.json` (D1/R16, D6), follow the official partition and the contract stated in the decision, and comment on the issue if they conflict.
- **D6** Owner of CARDXREF / CXACAIX (point 1) - **relevant** (see `docs/open-decisions.md#d6` and the ADR in `docs/decisions/`)
- **D11** "Batch/report" as a context? (point 6) - **relevant** (see `docs/open-decisions.md#d11` and the ADR in `docs/decisions/`)
- **D15** Global ddname -> DSN inference (point 14) - **relevant** (see `docs/open-decisions.md#d15` and the ADR in `docs/decisions/`)
- Other decisions (not flagged for this issue): D1, D2, D3, D4, D5, D7, D8, D9, D10, D12, D13, D14, D16, D17, D18.

## Worktree and labels
- Create your isolated worktree: `git worktree add ../wt/branch-migration-02 -b agent/branch-migration/02` (one worktree per agent and per issue; never share state between agents).
- Labels: `todo`, `ctx:branch-migration`, `kind:schema`, `locked:table-export`. `locked:<contract or table>` labels mean only one open issue may hold that lock at a time.

## Dependencies (must be `done` first)
- {{dep:branch-migration/01}} - Bootstrap the `branch-migration` module on the shared core

## Status
Label `todo` (states: `todo` / `in-progress` / `done`; special: `pending-golden`, `blocked`, `close-on-publish`).
