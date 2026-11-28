---
key: messaging/08
title: Characterization test suite for `messaging` (layer 1: isolated unit tests)
labels: todo, ctx:messaging, kind:test
depends: messaging/03, messaging/04, messaging/02
order: 139
---
# Characterization test suite for `messaging` (layer 1: isolated unit tests)

## Objective
Assemble the **isolated characterization suite** of the `messaging` context: tests that run (or replay) the original COBOL on the golden fixtures and record exact input/output, so adding a new context only adds its own tests (horizontal scaling) and tests run in three layers (vertical scaling).

## Context
- Unit group (from `analysis/test-groups.json` → `unit_groups.messaging`): `COACCT01`, `CODATE01`.
- Layer 1 (unit, fast): per program characterization tests already created by the program issues; this issue wires them under the Maven profile `unit` and checks that no test touches another context.
- Oracle and fixtures: `contexts/messaging/src/test/resources/golden/` (generated once, see the golden-fixtures issue); runner: `python3 -m legacyscan characterize --repo upstream --config tools/legacy-analysis/configs/carddemo.yaml --out build-notes/char --golden-dir <golden/PROGRAM> --actual <java-output-file>` (exit 0 equal / 1 differences / 2 corrupt fixture).
- Non-deterministic parts: list in `analysis/nondeterminism.md` for the programs above; asserted separately (masked in the comparison, checked by their own assertions: format and monotonicity for sequence numbers, plausibility window for timestamps).

## Suggested steps
1. Maven profile `unit` = `-Dgroups=unit`; tag all characterization tests with `@Tag("unit")`.
2. A script `contexts/messaging/scripts/run-unit.sh` running exactly `mvn -q -Punit test`.
3. A test that fails if any class in `contexts/messaging/src/test` imports another context's packages (isolation).

## Acceptance criteria
- [ ] `cd contexts/messaging && bash scripts/run-unit.sh` is green and finishes in under 60 seconds on a laptop (document the measured time).
- [ ] Each program of the unit group has at least one characterization test, or an explicit `@Disabled("oracle missing: …")` with the reason.
- [ ] The isolation test passes.

### How to work on this issue (self-contained)
- Repository: `ltoscano/carddemo-migrazione-java`. Java module of this context: `contexts/messaging/` (Maven, Java 21, Spring Boot 3.5.16). Run all commands from that directory unless stated otherwise.
- Upstream legacy source is **not** vendored here. Obtain it with: `git clone https://github.com/aws-samples/aws-mainframe-modernization-carddemo.git upstream && git -C upstream checkout 59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e` (Apache-2.0). All `path:line` references below are relative to that checkout and are linked to the exact commit.
- Analysis tooling (read-only, deterministic): `tools/legacy-analysis/` (README there). Pre-computed outputs: `analysis/` (`deps.json`, `partition.json`, `test-groups.json`, `nondeterminism.json`).
- Rules for every issue: amounts are `BigDecimal` (never `double`/`float`); keep the COBOL behaviour, do not invent idempotency or validations; stay inside the files named in this issue; if the COBOL contradicts a contract written here, stop and comment on the issue instead of guessing.
- Status label: this issue carries `todo`. Replace it with `in-progress` when you start and `done` when all acceptance criteria pass.

## Bounded context reference
- Context: `messaging` (anchor entity `messaging`), definition file [`contexts/messaging/context.yaml`](../context.yaml)
- Context hash (sha256 of `messaging` in `analysis/partition.json`, canonical JSON, reproduce with `python3 scripts/context_hash.py messaging`): `fd2c8fc474c23c3bcd3e8e33dd596fa7bcb281a700ac6286c6f80c5a62d3e1a1`
- `analysis/partition.json` sha256 `54b42fa669bbccc1c49a14fd2512dc87a91c28360e19d9303a4a2971ef70cb47`; `analysis/deps.json` sha256 `2ae1832e0fb86ebc6bd44deaccf61e76027ec347ba6ad1761812f17b8348f946`; `analysis/test-groups.json` sha256 `1de48d339f225374ffe8fe2f503472ecb74f8e916fd16c0b29f59e23771424f0`
- Owned entities: none; programs in the context: `COACCT01`, `CODATE01`.

## Dependency-graph nodes and edges
Node ids: `CTX:` context, `PGM:` program, `ENT:` data entity, `CPY:` copybook, `TRN:` CICS transaction, `JOB:` JCL job/step. Edge kinds follow the method document (`CALL`, `XCTL`, `LINK`, `DATA-R`, `DATA-W`, `COPY`, `EXEC`). Source: `analysis/deps.json`, `analysis/partition.json`.
- Node `CTX:messaging` with 2 program nodes: `PGM:COACCT01`, `PGM:CODATE01`.
- Cross-context edge `DATA-R`: `PGM:COACCT01` (`CTX:messaging`) -> `ENT:ACCTDATA` (`CTX:accounts`), `app/app-vsam-mq/cbl/COACCT01.cbl:396`.
- Contract edge: `CTX:messaging` consumes `ENT:ACCTDATA` from `CTX:accounts` (read).

## Cut rules applied
Rule ids are those of `docs/bounded-context-method.md` §2.2 (evidence per program in `analysis/partition-report.md`):
- `R0b` - Messaging promotion: programs calling the MQ API form the autonomous messaging context.
- `R14` - Cross-context read: edge DATA-R.

## Acceptance (execution compliance)
- **Acceptance command:** `acceptance/run-all.sh --issue messaging/08` (from the repository root; the issue is `done` only when it exits 0).
- Execution compliance = the Java system must reproduce, for the same inputs, what the legacy COBOL produced: (a) program output / screens, (b) resulting state of the data entities, (c) MQ messages put on the queues. The oracle is the golden recorded from the legacy program (GnuCOBOL for batch), never a hand-written expectation.
- Oracle: the golden fixtures of the programs involved (see the dependencies of this issue); the test compares program output, data state (entities written by the programs involved) and MQ messages with the golden.
- Characterization command: `acceptance/run-all.sh --issue messaging/08`; expected result: exit 0 and a per-fixture report with no difference.

## Acceptance

- Test id: `messaging/08` (type `golden-mq`, status `ready`)
- Command: `acceptance/run-all.sh --issue messaging/08`
- Oracle: `acceptance/golden/COACCT01`
- Done when the command exits 0 with result `PASS`; `PENDING`/`BLOCKED` results always exit non-zero.

(Snippet generated by `acceptance/tools/build_manifest.py` from `acceptance/issue-links.json`.)

## Required reading
Read these before writing code (paths relative to the repository root):
- `docs/migration-plan.md` - overall plan, target architecture, issue order (rule: every issue is verified by its characterization test, see `acceptance/README.md`).
- `docs/bounded-context-method.md` - §6.1 horizontal suites (T1-T2); §6.4 masks.
- `contexts/messaging/context.yaml` and `contexts/messaging/README.md` - this context's definition and minimal contract.
- `docs/inconsistencies.md` - register of legacy inconsistencies (do not replicate silently): INC-MQ-01 — Different MQ transactional semantics between the two modules; INC-MQ-04 — No backout queue, no retry count, no poison message handling; INC-MQ-06 — Different numeric formats in reply messages; INC-MQ-07 — MSGID and CORRELID copied differently; INC-MQ-08 — CODATE01/COACCT01 ignore MQMD-REPLYTOQ; COPAUA0C uses it; INC-MQ-09 — Different error channel: application MQ queue versus CICS TD queue; INC-MQ-11 — Real queue, trigger and connection definitions are missing from the repository; INC-MQ-13 — IBM CMQ* copybooks are included but not present in the repository; INC-DOC-01 — app-vsam-mq README: queue names differ from the code; INC-DOC-02 — app-vsam-mq README: message format differs from the code; INC-DOC-03 — Module `app-transaction-type-db2-mq` does not exist; module labels in the README differ from the directories; INC-DOC-07 — Copied CSD description: COACCT01 and CODATE01 described as 'LIST CARDS'.
- `docs/open-decisions.md` - decisions D1-D18 (see next section).
- `acceptance/README.md` - how the acceptance apparatus (execution compliance) works.
- `docs/mq-analysis.md` - static analysis of the MQ modules (queues, syncpoint semantics, risks); mandatory for this issue.

## Open decisions
Decisions recorded in `docs/open-decisions.md`. All of them are decided; those marked **relevant** change how this issue is implemented and must be respected. Where a decision is not yet applied to `analysis/partition.json` (D1/R16, D6), follow the official partition and the contract stated in the decision, and comment on the issue if they conflict.
- **D2** XA versus transactional outbox versus hybrid (point 10) - **relevant** (see `docs/open-decisions.md#d2` and the ADR in `docs/decisions/`)
- **D5** CICS screens: characterization and parity rewrite in Java + Angular (point 11) - **relevant** (see `docs/open-decisions.md#d5` and the ADR in `docs/decisions/`)
- **D3** MQ input queue name absent from the repo (point 9) - **relevant** (see `docs/open-decisions.md#d3` and the ADR in `docs/decisions/`)
- **D7** `S9(10)V99` overpunch and message code page (point 17, signs part) - **relevant** (see `docs/open-decisions.md#d7` and the ADR in `docs/decisions/`)
- **D16** REST and event names derived from a template (point 15) - **relevant** (see `docs/open-decisions.md#d16` and the ADR in `docs/decisions/`)
- Other decisions (not flagged for this issue): D1, D4, D6, D8, D9, D10, D11, D12, D13, D14, D15, D17, D18.

## Worktree and labels
- Create your isolated worktree: `git worktree add ../wt/messaging-08 -b agent/messaging/08` (one worktree per agent and per issue; never share state between agents).
- Labels: `todo`, `ctx:messaging`, `kind:test`. `locked:<contract or table>` labels mean only one open issue may hold that lock at a time.

## Dependencies (must be `done` first)
- {{dep:messaging/03}} - Port `COACCT01` (MQ-triggered CICS program)
- {{dep:messaging/04}} - Port `CODATE01` (MQ-triggered CICS program)
- {{dep:messaging/02}} - Golden fixtures for `messaging` (generated once from the COBOL)

## Status
Label `todo` (states: `todo` / `in-progress` / `done`; special: `pending-golden`, `blocked`, `close-on-publish`).
