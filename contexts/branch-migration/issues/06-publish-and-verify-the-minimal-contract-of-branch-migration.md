---
key: branch-migration/06
title: Publish and verify the minimal contract of `branch-migration` (API + events)
labels: todo, ctx:branch-migration, kind:contract, locked:contract-branch-migration
depends: branch-migration/05, branch-migration/04
order: 133
---
# Publish and verify the minimal contract of `branch-migration` (API + events)

## Objective
Publish the **minimal contract** of the `branch-migration` context (REST API + events) as machine-readable files and verify it with contract tests, so other contexts can integrate without reading this context's code.

## Context
- Entities published by this context (owned): `EXPORT`.
- Entities consumed from other contexts: `ACCTDATA` from `ACCTDATA` (read), `CUSTDATA` from `ACCTDATA` (read), `CARDDATA` from `CARDDATA` (read), `CARDXREF` from `TRANSACT` (read), `TRANSACT` from `TRANSACT` (read).
- Derivation rule: rule R14 of the method (`tools/legacy-analysis/README.md`): published = owned entities, consumed = entities read/written by this context's programs but owned elsewhere; fields come from the copybook layouts.

### Entity `EXPORT` (copybook `CVEXPORT`, record `EXPORT-RECORD`)
- REST: `GET /api/v1/branch-migration/export/{key}` (+ list/search by the alternate key where one exists); `PUT`/`POST` only if the legacy has a writer in this context.
- Events (derived from the context's own writers): Created → topic/queue `carddemo.branch-migration.export.<event>`; payload = the fields below.
- Foreign readers today: none; foreign writers today: none.

| Level | Field | PIC / USAGE | Line |
|---|---|---|---|
| 05 | `EXPORT-REC-TYPE` | `X(1)` | - |
| 05 | `EXPORT-TIMESTAMP` | `X(26)` | - |
| 05 | `EXPORT-DATE` | `X(10)` | - |
| 05 | `EXPORT-DATE-TIME-SEP` | `X(1)` | - |
| 05 | `EXPORT-TIME` | `X(15)` | - |
| 05 | `EXPORT-SEQUENCE-NUM` | `9(9) COMP` | - |
| 05 | `EXPORT-BRANCH-ID` | `X(4)` | - |
| 05 | `EXPORT-REGION-CODE` | `X(5)` | - |
| 05 | `EXPORT-RECORD-DATA` | `X(460)` | - |
| 05 | `EXP-CUST-ID` | `9(09) COMP` | - |
| 05 | `EXP-CUST-FIRST-NAME` | `X(25)` | - |
| 05 | `EXP-CUST-MIDDLE-NAME` | `X(25)` | - |
| 05 | `EXP-CUST-LAST-NAME` | `X(25)` | - |
| 05 | `EXP-CUST-ADDR-LINE` | `X(50)` | - |
| 05 | `EXP-CUST-ADDR-STATE-CD` | `X(02)` | - |
| 05 | `EXP-CUST-ADDR-COUNTRY-CD` | `X(03)` | - |
| 05 | `EXP-CUST-ADDR-ZIP` | `X(10)` | - |
| 05 | `EXP-CUST-PHONE-NUM` | `X(15)` | - |
| 05 | `EXP-CUST-SSN` | `9(09)` | - |
| 05 | `EXP-CUST-GOVT-ISSUED-ID` | `X(20)` | - |
| 05 | `EXP-CUST-DOB-YYYY-MM-DD` | `X(10)` | - |
| 05 | `EXP-CUST-EFT-ACCOUNT-ID` | `X(10)` | - |
| 05 | `EXP-CUST-PRI-CARD-HOLDER-IND` | `X(01)` | - |
| 05 | `EXP-CUST-FICO-CREDIT-SCORE` | `9(03) COMP-3` | - |
| 05 | `EXP-ACCT-ID` | `9(11)` | - |
| 05 | `EXP-ACCT-ACTIVE-STATUS` | `X(01)` | - |
| 05 | `EXP-ACCT-CURR-BAL` | `S9(10)V99 COMP-3` | - |
| 05 | `EXP-ACCT-CREDIT-LIMIT` | `S9(10)V99` | - |
| 05 | `EXP-ACCT-CASH-CREDIT-LIMIT` | `S9(10)V99 COMP-3` | - |
| 05 | `EXP-ACCT-OPEN-DATE` | `X(10)` | - |
| 05 | `EXP-ACCT-EXPIRAION-DATE` | `X(10)` | - |
| 05 | `EXP-ACCT-REISSUE-DATE` | `X(10)` | - |
| 05 | `EXP-ACCT-CURR-CYC-CREDIT` | `S9(10)V99` | - |
| 05 | `EXP-ACCT-CURR-CYC-DEBIT` | `S9(10)V99 COMP` | - |
| 05 | `EXP-ACCT-ADDR-ZIP` | `X(10)` | - |
| 05 | `EXP-ACCT-GROUP-ID` | `X(10)` | - |
| 05 | `EXP-TRAN-ID` | `X(16)` | - |
| 05 | `EXP-TRAN-TYPE-CD` | `X(02)` | - |
| 05 | `EXP-TRAN-CAT-CD` | `9(04)` | - |
| 05 | `EXP-TRAN-SOURCE` | `X(10)` | - |
| 05 | `EXP-TRAN-DESC` | `X(100)` | - |
| 05 | `EXP-TRAN-AMT` | `S9(09)V99 COMP-3` | - |
| 05 | `EXP-TRAN-MERCHANT-ID` | `9(09) COMP` | - |
| 05 | `EXP-TRAN-MERCHANT-NAME` | `X(50)` | - |
| 05 | `EXP-TRAN-MERCHANT-CITY` | `X(50)` | - |
| 05 | `EXP-TRAN-MERCHANT-ZIP` | `X(10)` | - |
| 05 | `EXP-TRAN-CARD-NUM` | `X(16)` | - |
| 05 | `EXP-TRAN-ORIG-TS` | `X(26)` | - |
| 05 | `EXP-TRAN-PROC-TS` | `X(26)` | - |
| 05 | `EXP-XREF-CARD-NUM` | `X(16)` | - |
| 05 | `EXP-XREF-CUST-ID` | `9(09)` | - |
| 05 | `EXP-XREF-ACCT-ID` | `9(11) COMP` | - |
| 05 | `EXP-CARD-NUM` | `X(16)` | - |
| 05 | `EXP-CARD-ACCT-ID` | `9(11) COMP` | - |
| 05 | `EXP-CARD-CVV-CD` | `9(03) COMP` | - |
| 05 | `EXP-CARD-EMBOSSED-NAME` | `X(50)` | - |
| 05 | `EXP-CARD-EXPIRAION-DATE` | `X(10)` | - |
| 05 | `EXP-CARD-ACTIVE-STATUS` | `X(01)` | - |



## Suggested steps
1. Write `contexts/branch-migration/src/main/resources/openapi.yaml` (OpenAPI 3.1) and `contexts/branch-migration/src/main/resources/events/*.schema.json` (JSON Schema) for the entities above.
2. Add consumer-driven contract tests (e.g. Spring Cloud Contract or plain JSON-schema validation) that run against the implemented controllers.
3. Document the contract in `contexts/branch-migration/README.md` ("Minimal contract" section).

## Acceptance criteria
- [ ] `cd contexts/branch-migration && mvn -q -Dtest='*ContractTest' test` is green.
- [ ] `openapi.yaml` validates (`npx @redocly/cli lint contexts/branch-migration/src/main/resources/openapi.yaml` or equivalent) and every field of the tables above is present with the same name/scale.
- [ ] Every JSON schema validates a sample built from the golden fixtures.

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
- **Acceptance command:** `acceptance/run-all.sh --issue branch-migration/06` (from the repository root; the issue is `done` only when it exits 0).
- Execution compliance = the Java system must reproduce, for the same inputs, what the legacy COBOL produced: (a) program output / screens, (b) resulting state of the data entities, (c) MQ messages put on the queues. The oracle is the golden recorded from the legacy program (GnuCOBOL for batch), never a hand-written expectation.
- Oracle: the golden fixtures of the programs involved (see the dependencies of this issue); the test compares program output, data state (entities written by the programs involved) and MQ messages with the golden.
- Characterization command: `acceptance/run-all.sh --issue branch-migration/06`; expected result: exit 0 and a per-fixture report with no difference.

## Acceptance

- Test id: `branch-migration/06` (type `contract`, status `ready`)
- Command: `acceptance/run-all.sh --issue branch-migration/06`
- Oracle: `analysis/partition.json#contracts.branch-migration`
- Compares: entities, fields
- Done when the command exits 0 with result `PASS`; `PENDING`/`BLOCKED` results always exit non-zero.

(Snippet generated by `acceptance/tools/build_manifest.py` from `acceptance/issue-links.json`.)

## Required reading
Read these before writing code (paths relative to the repository root):
- `docs/migration-plan.md` - overall plan, target architecture, issue order (rule: every issue is verified by its characterization test, see `acceptance/README.md`).
- `docs/bounded-context-method.md` - §3.3 domain events; §3.6 contract versioning.
- `contexts/branch-migration/context.yaml` and `contexts/branch-migration/README.md` - this context's definition and minimal contract.
- `docs/inconsistencies.md` - register of legacy inconsistencies (do not replicate silently): INC-DOC-06 — Twenty JCL not cited in the README; INC-DEP-02 — CBIMPORT.jcl does not define the DD CARDOUT used by the program; INC-NAM-05 — Same VSAM files with different DD names across programs.
- `docs/open-decisions.md` - decisions D1-D18 (see next section).
- `acceptance/README.md` - how the acceptance apparatus (execution compliance) works.

## Open decisions
Decisions recorded in `docs/open-decisions.md`. All of them are decided; those marked **relevant** change how this issue is implemented and must be respected. Where a decision is not yet applied to `analysis/partition.json` (D1/R16, D6), follow the official partition and the contract stated in the decision, and comment on the issue if they conflict.
- **D6** Owner of CARDXREF / CXACAIX (point 1) - **relevant** (see `docs/open-decisions.md#d6` and the ADR in `docs/decisions/`)
- **D11** "Batch/report" as a context? (point 6) - **relevant** (see `docs/open-decisions.md#d11` and the ADR in `docs/decisions/`)
- **D16** REST and event names derived from a template (point 15) - **relevant** (see `docs/open-decisions.md#d16` and the ADR in `docs/decisions/`)
- Other decisions (not flagged for this issue): D1, D2, D3, D4, D5, D7, D8, D9, D10, D12, D13, D14, D15, D17, D18.

## Worktree and labels
- Create your isolated worktree: `git worktree add ../wt/branch-migration-06 -b agent/branch-migration/06` (one worktree per agent and per issue; never share state between agents).
- Labels: `todo`, `ctx:branch-migration`, `kind:contract`, `locked:contract-branch-migration`. `locked:<contract or table>` labels mean only one open issue may hold that lock at a time.

## Dependencies (must be `done` first)
- {{dep:branch-migration/05}} - Port `CBEXPORT` - Export Customer Data for Branch Migration Reads normali
- {{dep:branch-migration/04}} - Port `CBIMPORT` - Import Customer Data from Branch Migration Export Reads

## Status
Label `todo` (states: `todo` / `in-progress` / `done`; special: `pending-golden`, `blocked`, `close-on-publish`).
