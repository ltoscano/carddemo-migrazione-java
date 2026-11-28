---
key: accounts/13
title: Publish and verify the minimal contract of `accounts` (API + events)
labels: todo, ctx:accounts, kind:contract, locked:contract-accounts
depends: accounts/07, accounts/12, accounts/08, accounts/10, accounts/09, accounts/11, accounts/06
order: 127
---
# Publish and verify the minimal contract of `accounts` (API + events)

## Objective
Publish the **minimal contract** of the `accounts` context (REST API + events) as machine-readable files and verify it with contract tests, so other contexts can integrate without reading this context's code.

## Context
- Entities published by this context (owned): `ACCTDATA`, `CUSTDATA`, `DISCGRP`.
- Entities consumed from other contexts: `CARDXREF` from `TRANSACT` (read), `TCATBALF` from `TRANSACT` (read).
- Derivation rule: rule R14 of the method (`tools/legacy-analysis/README.md`): published = owned entities, consumed = entities read/written by this context's programs but owned elsewhere; fields come from the copybook layouts.

### Entity `ACCTDATA` (copybook `CVACT01Y`, record `ACCOUNT-RECORD`)
- REST: `GET /api/v1/accounts/account/{key}` (+ list/search by the alternate key where one exists); `PUT`/`POST` only if the legacy has a writer in this context.
- Events (derived from the context's own writers): Updated → topic/queue `carddemo.accounts.account.<event>`; payload = the fields below.
- Foreign readers today: `CBEXPORT`→`EXPORT`, `CBTRN01C`→`cross-context-consumers`, `CBTRN02C`→`TRANSACT`, `COACCT01`→`messaging`, `COBIL00C`→`TRANSACT`; foreign writers today: `CBTRN02C`→`TRANSACT` (REWRITE app/cbl/CBTRN02C.cbl:554), `COBIL00C`→`TRANSACT` (REWRITE app/cbl/COBIL00C.cbl:379).

| Level | Field | PIC / USAGE | Line |
|---|---|---|---|
| 05 | `ACCT-ID` | `9(11)` | - |
| 05 | `ACCT-ACTIVE-STATUS` | `X(01)` | - |
| 05 | `ACCT-CURR-BAL` | `S9(10)V99` | - |
| 05 | `ACCT-CREDIT-LIMIT` | `S9(10)V99` | - |
| 05 | `ACCT-CASH-CREDIT-LIMIT` | `S9(10)V99` | - |
| 05 | `ACCT-OPEN-DATE` | `X(10)` | - |
| 05 | `ACCT-EXPIRAION-DATE` | `X(10)` | - |
| 05 | `ACCT-REISSUE-DATE` | `X(10)` | - |
| 05 | `ACCT-CURR-CYC-CREDIT` | `S9(10)V99` | - |
| 05 | `ACCT-CURR-CYC-DEBIT` | `S9(10)V99` | - |
| 05 | `ACCT-ADDR-ZIP` | `X(10)` | - |
| 05 | `ACCT-GROUP-ID` | `X(10)` | - |

### Entity `CUSTDATA` (copybook `CUSTREC`, record `CUSTOMER-RECORD`)
- REST: `GET /api/v1/accounts/customer/{key}` (+ list/search by the alternate key where one exists); `PUT`/`POST` only if the legacy has a writer in this context.
- Events (derived from the context's own writers): Updated → topic/queue `carddemo.accounts.customer.<event>`; payload = the fields below.
- Foreign readers today: `CBEXPORT`→`EXPORT`, `CBTRN01C`→`cross-context-consumers`; foreign writers today: none.

| Level | Field | PIC / USAGE | Line |
|---|---|---|---|
| 05 | `CUST-ID` | `9(09)` | - |
| 05 | `CUST-FIRST-NAME` | `X(25)` | - |
| 05 | `CUST-MIDDLE-NAME` | `X(25)` | - |
| 05 | `CUST-LAST-NAME` | `X(25)` | - |
| 05 | `CUST-ADDR-LINE-1` | `X(50)` | - |
| 05 | `CUST-ADDR-LINE-2` | `X(50)` | - |
| 05 | `CUST-ADDR-LINE-3` | `X(50)` | - |
| 05 | `CUST-ADDR-STATE-CD` | `X(02)` | - |
| 05 | `CUST-ADDR-COUNTRY-CD` | `X(03)` | - |
| 05 | `CUST-ADDR-ZIP` | `X(10)` | - |
| 05 | `CUST-PHONE-NUM-1` | `X(15)` | - |
| 05 | `CUST-PHONE-NUM-2` | `X(15)` | - |
| 05 | `CUST-SSN` | `9(09)` | - |
| 05 | `CUST-GOVT-ISSUED-ID` | `X(20)` | - |
| 05 | `CUST-DOB-YYYYMMDD` | `X(10)` | - |
| 05 | `CUST-EFT-ACCOUNT-ID` | `X(10)` | - |
| 05 | `CUST-PRI-CARD-HOLDER-IND` | `X(01)` | - |
| 05 | `CUST-FICO-CREDIT-SCORE` | `9(03)` | - |

### Entity `DISCGRP` (copybook `CVTRA02Y`, record `DIS-GROUP-RECORD`)
- REST: `GET /api/v1/accounts/dis-group/{key}` (+ list/search by the alternate key where one exists); `PUT`/`POST` only if the legacy has a writer in this context.
- Events (derived from the context's own writers): none (no program of this context writes it) → topic/queue `carddemo.accounts.dis-group.<event>`; payload = the fields below.
- Foreign readers today: none; foreign writers today: none.

| Level | Field | PIC / USAGE | Line |
|---|---|---|---|
| 05 | `DIS-ACCT-GROUP-ID` | `X(10)` | - |
| 05 | `DIS-TRAN-TYPE-CD` | `X(02)` | - |
| 05 | `DIS-TRAN-CAT-CD` | `9(04)` | - |
| 05 | `DIS-INT-RATE` | `S9(04)V99` | - |



## Suggested steps
1. Write `contexts/accounts/src/main/resources/openapi.yaml` (OpenAPI 3.1) and `contexts/accounts/src/main/resources/events/*.schema.json` (JSON Schema) for the entities above.
2. Add consumer-driven contract tests (e.g. Spring Cloud Contract or plain JSON-schema validation) that run against the implemented controllers.
3. Document the contract in `contexts/accounts/README.md` ("Minimal contract" section).

## Acceptance criteria
- [ ] `cd contexts/accounts && mvn -q -Dtest='*ContractTest' test` is green.
- [ ] `openapi.yaml` validates (`npx @redocly/cli lint contexts/accounts/src/main/resources/openapi.yaml` or equivalent) and every field of the tables above is present with the same name/scale.
- [ ] Every JSON schema validates a sample built from the golden fixtures.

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
- **Acceptance command:** `acceptance/run-all.sh --issue accounts/13` (from the repository root; the issue is `done` only when it exits 0).
- Execution compliance = the Java system must reproduce, for the same inputs, what the legacy COBOL produced: (a) program output / screens, (b) resulting state of the data entities, (c) MQ messages put on the queues. The oracle is the golden recorded from the legacy program (GnuCOBOL for batch), never a hand-written expectation.
- Oracle: the golden fixtures of the programs involved (see the dependencies of this issue); the test compares program output, data state (entities written by the programs involved) and MQ messages with the golden.
- Characterization command: `acceptance/run-all.sh --issue accounts/13`; expected result: exit 0 and a per-fixture report with no difference.

## Acceptance

- Test id: `accounts/13` (type `contract`, status `ready`)
- Command: `acceptance/run-all.sh --issue accounts/13`
- Oracle: `analysis/partition.json#contracts.accounts`
- Compares: entities, fields
- Done when the command exits 0 with result `PASS`; `PENDING`/`BLOCKED` results always exit non-zero.

(Snippet generated by `acceptance/tools/build_manifest.py` from `acceptance/issue-links.json`.)

## Required reading
Read these before writing code (paths relative to the repository root):
- `docs/migration-plan.md` - overall plan, target architecture, issue order (rule: every issue is verified by its characterization test, see `acceptance/README.md`).
- `docs/bounded-context-method.md` - §3.3 domain events; §3.6 contract versioning.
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
- **D16** REST and event names derived from a template (point 15) - **relevant** (see `docs/open-decisions.md#d16` and the ADR in `docs/decisions/`)
- Other decisions (not flagged for this issue): D2, D3, D9, D12, D13, D15, D17, D18.

## Worktree and labels
- Create your isolated worktree: `git worktree add ../wt/accounts-13 -b agent/accounts/13` (one worktree per agent and per issue; never share state between agents).
- Labels: `todo`, `ctx:accounts`, `kind:contract`, `locked:contract-accounts`. `locked:<contract or table>` labels mean only one open issue may hold that lock at a time.

## Dependencies (must be `done` first)
- {{dep:accounts/07}} - Port `CBACT01C` - READ THE ACCOUNT FILE AND WRITE INTO FILES
- {{dep:accounts/12}} - Port `CBACT04C` - This is a interest calculator program
- {{dep:accounts/08}} - Port `CBCUS01C` - Read and print customer data file
- {{dep:accounts/10}} - Port `CBSTM03A` - Print Account Statements from Transaction data in two f
- {{dep:accounts/09}} - Port `CBSTM03B` - Does file processing related to Transact Report
- {{dep:accounts/11}} - Port `COACTUPC` - Accept and process ACCOUNT UPDATE                *
- {{dep:accounts/06}} - Port `COACTVWC` - Accept and process Account View request          *

## Status
Label `todo` (states: `todo` / `in-progress` / `done`; special: `pending-golden`, `blocked`, `close-on-publish`).
