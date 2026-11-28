---
key: cards/12
title: End-to-end flow `ONLINE-CCUP` (layer 3)
labels: todo, ctx:cards, kind:test
depends: cards/07, navigation/04, users-security/04
order: 175
---
# End-to-end flow `ONLINE-CCUP` (layer 3)

## Objective
Layer 3 (end-to-end) test of the critical flow **`ONLINE-CCUP`** instead of testing the whole system at once.

## Context
- Flow group: `online_xctl`; transaction path COSGN00C → COMEN01C → COCRDUPC (transactions CC00, CM00, CCUP); persistent entities written: `CARDDATA`; selection rule: writes persistent entities; path from the entry point via XCTL; contexts involved: `cards`, `navigation`, `users-security`.
- COBOL programs in the flow: `COCRDUPC`, `COMEN01C`, `COSGN00C`.
- Source of the flow: static analysis of XCTL edges from the entry program (`analysis/test-groups.json`, rule MAX_PATH=4).
- Oracle: COBOL output when available; otherwise the open point is recorded in `contexts/cards/README.md`. For online flows the legacy screens come from a CICS emulator or recorded sessions (not available from GnuCOBOL alone).

## Suggested steps
1. Compose the contexts listed above (Docker Compose profile `e2e`) and load the golden fixtures.
2. Drive the transactions in order through `POST /api/v1/cics/<transid>` carrying the commarea; assert persisted state of the written entities.
3. Keep the scenario in `contexts/cards/src/test/java/e2e/` tagged `@Tag("e2e")`.

## Acceptance criteria
- [ ] `cd contexts/cards && mvn -q -Pe2e -Dtest='*OnlineCcup*' verify` is green (or `@Disabled` with the explicit missing-oracle reason).
- [ ] The scenario runs the steps in the order `CC00 → CM00 → CCUP`.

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
- **Acceptance command:** `acceptance/run-all.sh --issue cards/12` (from the repository root; the issue is `done` only when it exits 0).
- Execution compliance = the Java system must reproduce, for the same inputs, what the legacy COBOL produced: (a) program output / screens, (b) resulting state of the data entities, (c) MQ messages put on the queues. The oracle is the golden recorded from the legacy program (GnuCOBOL for batch), never a hand-written expectation.
- Oracle: the golden fixtures of the programs involved (see the dependencies of this issue); the test compares program output, data state (entities written by the programs involved) and MQ messages with the golden.
- Characterization command: `acceptance/run-all.sh --issue cards/12`; expected result: exit 0 and a per-fixture report with no difference.

## Acceptance

- Test id: `cards/12` (type `golden-online`, status `blocked-by-D5`)
- Command: `acceptance/run-all.sh --issue cards/12`
- Oracle: `none yet`
- Note: online flow: needs CICS screen goldens (D5).
- Done when the command exits 0 with result `PASS`; `PENDING`/`BLOCKED` results always exit non-zero.

(Snippet generated by `acceptance/tools/build_manifest.py` from `acceptance/issue-links.json`.)

## Required reading
Read these before writing code (paths relative to the repository root):
- `docs/migration-plan.md` - overall plan, target architecture, issue order (rule: every issue is verified by its characterization test, see `acceptance/README.md`).
- `docs/bounded-context-method.md` - §6.2 level 3 end-to-end flows (T6); §6.5 online transactions.
- `contexts/cards/context.yaml` and `contexts/cards/README.md` - this context's definition and minimal contract.
- `docs/inconsistencies.md` - register of legacy inconsistencies (do not replicate silently): INC-DEP-10 — CSD: same TRANSID on multiple DEFINE PROGRAM.
- `docs/open-decisions.md` - decisions D1-D18 (see next section).
- `acceptance/README.md` - how the acceptance apparatus (execution compliance) works.

## Open decisions
Decisions recorded in `docs/open-decisions.md`. All of them are decided; those marked **relevant** change how this issue is implemented and must be respected. Where a decision is not yet applied to `analysis/partition.json` (D1/R16, D6), follow the official partition and the contract stated in the decision, and comment on the issue if they conflict.
- **D5** CICS screens: characterization and parity rewrite in Java + Angular (point 11) - **relevant** (see `docs/open-decisions.md#d5` and the ADR in `docs/decisions/`)
- **D4** Missing goldens for the batch programs that write (point 12) - **relevant** (see `docs/open-decisions.md#d4` and the ADR in `docs/decisions/`)
- **D11** "Batch/report" as a context? (point 6) - **relevant** (see `docs/open-decisions.md#d11` and the ADR in `docs/decisions/`)
- **D16** REST and event names derived from a template (point 15) - **relevant** (see `docs/open-decisions.md#d16` and the ADR in `docs/decisions/`)
- **D17** Scheduler Control-M vs CA7 (point 16) - **relevant** (see `docs/open-decisions.md#d17` and the ADR in `docs/decisions/`)
- **D18** Residuals of the `cards` context (point 18) - **relevant** (see `docs/open-decisions.md#d18` and the ADR in `docs/decisions/`)
- Other decisions (not flagged for this issue): D1, D2, D3, D6, D7, D8, D9, D10, D12, D13, D14, D15.

## Worktree and labels
- Create your isolated worktree: `git worktree add ../wt/cards-12 -b agent/cards/12` (one worktree per agent and per issue; never share state between agents).
- Labels: `todo`, `ctx:cards`, `kind:test`. `locked:<contract or table>` labels mean only one open issue may hold that lock at a time.

## Dependencies (must be `done` first)
- {{dep:cards/07}} - Port `COCRDUPC` - Accept and process credit card detail request    *
- {{dep:navigation/04}} - Port `COMEN01C` - Main Menu for the Regular users
- {{dep:users-security/04}} - Port `COSGN00C` - Signon Screen for the CardDemo Application

## Status
Label `todo` (states: `todo` / `in-progress` / `done`; special: `pending-golden`, `blocked`, `close-on-publish`).
