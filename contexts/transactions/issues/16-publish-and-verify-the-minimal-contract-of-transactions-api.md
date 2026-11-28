---
key: transactions/16
title: Publish and verify the minimal contract of `transactions` (API + events)
labels: todo, ctx:transactions, kind:contract, locked:contract-transactions
depends: transactions/11, transactions/15, transactions/12, transactions/13, transactions/08, transactions/09, transactions/10, transactions/14
order: 146
---
# Publish and verify the minimal contract of `transactions` (API + events)

## Objective
Publish the **minimal contract** of the `transactions` context (REST API + events) as machine-readable files and verify it with contract tests, so other contexts can integrate without reading this context's code.

## Context
- Entities published by this context (owned): `CARDXREF`, `TCATBALF`, `TRANCATG`, `TRANSACT`, `TRANTYPE`.
- Entities consumed from other contexts: `ACCTDATA` from `ACCTDATA` (read), `ACCTDATA` from `ACCTDATA` (write).
- Derivation rule: rule R14 of the method (`tools/legacy-analysis/README.md`): published = owned entities, consumed = entities read/written by this context's programs but owned elsewhere; fields come from the copybook layouts.

### Entity `CARDXREF` (copybook `CVACT03Y`, record `CARD-XREF-RECORD`)
- REST: `GET /api/v1/transactions/card-xref/{key}` (+ list/search by the alternate key where one exists); `PUT`/`POST` only if the legacy has a writer in this context.
- Events (derived from the context's own writers): none (no program of this context writes it) → topic/queue `carddemo.transactions.card-xref.<event>`; payload = the fields below.
- Foreign readers today: `CBACT04C`→`ACCTDATA`, `CBEXPORT`→`EXPORT`, `CBSTM03B`→`ACCTDATA`, `CBTRN01C`→`cross-context-consumers`, `COACTUPC`→`ACCTDATA`, `COACTVWC`→`ACCTDATA`; foreign writers today: none.

| Level | Field | PIC / USAGE | Line |
|---|---|---|---|
| 05 | `XREF-CARD-NUM` | `X(16)` | - |
| 05 | `XREF-CUST-ID` | `9(09)` | - |
| 05 | `XREF-ACCT-ID` | `9(11)` | - |

### Entity `TCATBALF` (copybook `CVTRA01Y`, record `TRAN-CAT-BAL-RECORD`)
- REST: `GET /api/v1/transactions/tran-cat-bal/{key}` (+ list/search by the alternate key where one exists); `PUT`/`POST` only if the legacy has a writer in this context.
- Events (derived from the context's own writers): Updated, Created → topic/queue `carddemo.transactions.tran-cat-bal.<event>`; payload = the fields below.
- Foreign readers today: `CBACT04C`→`ACCTDATA`; foreign writers today: none.

| Level | Field | PIC / USAGE | Line |
|---|---|---|---|
| 05 | `TRANCAT-ACCT-ID` | `9(11)` | - |
| 05 | `TRANCAT-TYPE-CD` | `X(02)` | - |
| 05 | `TRANCAT-CD` | `9(04)` | - |
| 05 | `TRAN-CAT-BAL` | `S9(09)V99` | - |

### Entity `TRANCATG` (copybook `CVTRA04Y`, record `TRAN-CAT-RECORD`)
- REST: `GET /api/v1/transactions/tran-cat/{key}` (+ list/search by the alternate key where one exists); `PUT`/`POST` only if the legacy has a writer in this context.
- Events (derived from the context's own writers): none (no program of this context writes it) → topic/queue `carddemo.transactions.tran-cat.<event>`; payload = the fields below.
- Foreign readers today: none; foreign writers today: none.

| Level | Field | PIC / USAGE | Line |
|---|---|---|---|
| 05 | `TRAN-TYPE-CD` | `X(02)` | - |
| 05 | `TRAN-CAT-CD` | `9(04)` | - |
| 05 | `TRAN-CAT-TYPE-DESC` | `X(50)` | - |

### Entity `TRANSACT` (copybook `CVTRA05Y`, record `TRAN-RECORD`)
- REST: `GET /api/v1/transactions/tran/{key}` (+ list/search by the alternate key where one exists); `PUT`/`POST` only if the legacy has a writer in this context.
- Events (derived from the context's own writers): Created → topic/queue `carddemo.transactions.tran.<event>`; payload = the fields below.
- Foreign readers today: `CBEXPORT`→`EXPORT`, `CBTRN01C`→`cross-context-consumers`; foreign writers today: none.

| Level | Field | PIC / USAGE | Line |
|---|---|---|---|
| 05 | `TRAN-ID` | `X(16)` | - |
| 05 | `TRAN-TYPE-CD` | `X(02)` | - |
| 05 | `TRAN-CAT-CD` | `9(04)` | - |
| 05 | `TRAN-SOURCE` | `X(10)` | - |
| 05 | `TRAN-DESC` | `X(100)` | - |
| 05 | `TRAN-AMT` | `S9(09)V99` | - |
| 05 | `TRAN-MERCHANT-ID` | `9(09)` | - |
| 05 | `TRAN-MERCHANT-NAME` | `X(50)` | - |
| 05 | `TRAN-MERCHANT-CITY` | `X(50)` | - |
| 05 | `TRAN-MERCHANT-ZIP` | `X(10)` | - |
| 05 | `TRAN-CARD-NUM` | `X(16)` | - |
| 05 | `TRAN-ORIG-TS` | `X(26)` | - |
| 05 | `TRAN-PROC-TS` | `X(26)` | - |

### Entity `TRANTYPE` (copybook `CVTRA03Y`, record `TRAN-TYPE-RECORD`)
- REST: `GET /api/v1/transactions/tran-type/{key}` (+ list/search by the alternate key where one exists); `PUT`/`POST` only if the legacy has a writer in this context.
- Events (derived from the context's own writers): none (no program of this context writes it) → topic/queue `carddemo.transactions.tran-type.<event>`; payload = the fields below.
- Foreign readers today: none; foreign writers today: none.

| Level | Field | PIC / USAGE | Line |
|---|---|---|---|
| 05 | `TRAN-TYPE` | `X(02)` | - |
| 05 | `TRAN-TYPE-DESC` | `X(50)` | - |



## Suggested steps
1. Write `contexts/transactions/src/main/resources/openapi.yaml` (OpenAPI 3.1) and `contexts/transactions/src/main/resources/events/*.schema.json` (JSON Schema) for the entities above.
2. Add consumer-driven contract tests (e.g. Spring Cloud Contract or plain JSON-schema validation) that run against the implemented controllers.
3. Document the contract in `contexts/transactions/README.md` ("Minimal contract" section).

## Acceptance criteria
- [ ] `cd contexts/transactions && mvn -q -Dtest='*ContractTest' test` is green.
- [ ] `openapi.yaml` validates (`npx @redocly/cli lint contexts/transactions/src/main/resources/openapi.yaml` or equivalent) and every field of the tables above is present with the same name/scale.
- [ ] Every JSON schema validates a sample built from the golden fixtures.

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
- **Acceptance command:** `acceptance/run-all.sh --issue transactions/16` (from the repository root; the issue is `done` only when it exits 0).
- Execution compliance = the Java system must reproduce, for the same inputs, what the legacy COBOL produced: (a) program output / screens, (b) resulting state of the data entities, (c) MQ messages put on the queues. The oracle is the golden recorded from the legacy program (GnuCOBOL for batch), never a hand-written expectation.
- Oracle: the golden fixtures of the programs involved (see the dependencies of this issue); the test compares program output, data state (entities written by the programs involved) and MQ messages with the golden.
- Characterization command: `acceptance/run-all.sh --issue transactions/16`; expected result: exit 0 and a per-fixture report with no difference.

## Acceptance

- Test id: `transactions/16` (type `contract`, status `ready`)
- Command: `acceptance/run-all.sh --issue transactions/16`
- Oracle: `analysis/partition.json#contracts.transactions`
- Compares: entities, fields
- Done when the command exits 0 with result `PASS`; `PENDING`/`BLOCKED` results always exit non-zero.

(Snippet generated by `acceptance/tools/build_manifest.py` from `acceptance/issue-links.json`.)

## Required reading
Read these before writing code (paths relative to the repository root):
- `docs/migration-plan.md` - overall plan, target architecture, issue order (rule: every issue is verified by its characterization test, see `acceptance/README.md`).
- `docs/bounded-context-method.md` - §3.3 domain events; §3.6 contract versioning.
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
- **D16** REST and event names derived from a template (point 15) - **relevant** (see `docs/open-decisions.md#d16` and the ADR in `docs/decisions/`)
- Other decisions (not flagged for this issue): D2, D3, D8, D9, D12, D13, D14, D15, D17, D18.

## Worktree and labels
- Create your isolated worktree: `git worktree add ../wt/transactions-16 -b agent/transactions/16` (one worktree per agent and per issue; never share state between agents).
- Labels: `todo`, `ctx:transactions`, `kind:contract`, `locked:contract-transactions`. `locked:<contract or table>` labels mean only one open issue may hold that lock at a time.

## Dependencies (must be `done` first)
- {{dep:transactions/11}} - Port `CBACT03C` - Read and print account cross reference data file
- {{dep:transactions/15}} - Port `CBTRN02C` - Post the records from daily transaction file
- {{dep:transactions/12}} - Port `CBTRN03C` - Print the transaction detail report
- {{dep:transactions/13}} - Port `COBIL00C` - Bill Payment
- {{dep:transactions/08}} - Port `CORPT00C` - Print Transaction reports by submitting batch job from
- {{dep:transactions/09}} - Port `COTRN00C` - List Transactions from TRANSACT file
- {{dep:transactions/10}} - Port `COTRN01C` - View a Transaction from TRANSACT file
- {{dep:transactions/14}} - Port `COTRN02C` - Add a new Transaction to TRANSACT file

## Status
Label `todo` (states: `todo` / `in-progress` / `done`; special: `pending-golden`, `blocked`, `close-on-publish`).
