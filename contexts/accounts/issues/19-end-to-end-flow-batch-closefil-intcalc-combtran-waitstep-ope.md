---
key: accounts/19
title: End-to-end flow `BATCH-CLOSEFIL>INTCALC>COMBTRAN>WAITSTEP>OPENFIL` (layer 3)
labels: todo, ctx:accounts, kind:test
depends: accounts/12, kernel/02
order: 181
---
# End-to-end flow `BATCH-CLOSEFIL>INTCALC>COMBTRAN>WAITSTEP>OPENFIL` (layer 3)

## Objective
Layer 3 (end-to-end) test of the critical flow **`BATCH-CLOSEFIL>INTCALC>COMBTRAN>WAITSTEP>OPENFIL`** instead of testing the whole system at once.

## Context
- Flow group: `batch_scheduler`; jobs: `CLOSEFIL`, `INTCALC`, `COMBTRAN`, `WAITSTEP`, `OPENFIL`; contexts involved: `accounts`, `kernel`.
- COBOL programs in the flow: `CBACT04C`, `COBSWAIT`.
- Source of the flow: scheduler (INCOND/OUTCOND).
- Oracle: COBOL output when available; otherwise the open point is recorded in `contexts/accounts/README.md`. For online flows the legacy screens come from a CICS emulator or recorded sessions (not available from GnuCOBOL alone).

## Suggested steps
1. Compose the contexts listed above (Docker Compose profile `e2e`) and load the golden fixtures.
2. Run the Spring Batch job(s) in the same order as the scheduler/JCL; compare output datasets/tables with the oracle.
3. Keep the scenario in `contexts/accounts/src/test/java/e2e/` tagged `@Tag("e2e")`.

## Acceptance criteria
- [ ] `cd contexts/accounts && mvn -q -Pe2e -Dtest='*BatchClosefilIntcalcCombtranWaitstepOpenfil*' verify` is green (or `@Disabled` with the explicit missing-oracle reason).
- [ ] The scenario runs the steps in the order `CLOSEFIL → INTCALC → COMBTRAN → WAITSTEP → OPENFIL`.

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
- **Acceptance command:** `acceptance/run-all.sh --issue accounts/19` (from the repository root; the issue is `done` only when it exits 0).
- Execution compliance = the Java system must reproduce, for the same inputs, what the legacy COBOL produced: (a) program output / screens, (b) resulting state of the data entities, (c) MQ messages put on the queues. The oracle is the golden recorded from the legacy program (GnuCOBOL for batch), never a hand-written expectation.
- Oracle: the golden fixtures of the programs involved (see the dependencies of this issue); the test compares program output, data state (entities written by the programs involved) and MQ messages with the golden.
- Characterization command: `acceptance/run-all.sh --issue accounts/19`; expected result: exit 0 and a per-fixture report with no difference.

## Acceptance

- Test id: `accounts/19` (type `golden-batch`, status `pending-golden`)
- Command: `acceptance/run-all.sh --issue accounts/19`
- Oracle: `none yet`
- Note: chain includes CICS file close/open (CEMT via TSO), a SORT (COMBTRAN) and a wait step; only INTCALC (CBACT04C) has a golden.
- Done when the command exits 0 with result `PASS`; `PENDING`/`BLOCKED` results always exit non-zero.

(Snippet generated by `acceptance/tools/build_manifest.py` from `acceptance/issue-links.json`.)

## Required reading
Read these before writing code (paths relative to the repository root):
- `docs/migration-plan.md` - overall plan, target architecture, issue order (rule: every issue is verified by its characterization test, see `acceptance/README.md`).
- `docs/bounded-context-method.md` - §6.2 level 3 end-to-end flows (T6); §6.5 online transactions.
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
- **D17** Scheduler Control-M vs CA7 (point 16) - **relevant** (see `docs/open-decisions.md#d17` and the ADR in `docs/decisions/`)
- Other decisions (not flagged for this issue): D2, D3, D9, D12, D13, D15, D18.

## Worktree and labels
- Create your isolated worktree: `git worktree add ../wt/accounts-19 -b agent/accounts/19` (one worktree per agent and per issue; never share state between agents).
- Labels: `todo`, `ctx:accounts`, `kind:test`. `locked:<contract or table>` labels mean only one open issue may hold that lock at a time.

## Dependencies (must be `done` first)
- {{dep:accounts/12}} - Port `CBACT04C` - This is a interest calculator program
- {{dep:kernel/02}} - Port `COBSWAIT` - UTILITY PROGRAM TO WAIT

## Status
Label `todo` (states: `todo` / `in-progress` / `done`; special: `pending-golden`, `blocked`, `close-on-publish`).
