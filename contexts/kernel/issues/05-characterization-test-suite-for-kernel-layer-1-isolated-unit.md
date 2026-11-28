---
key: kernel/05
title: Characterization test suite for `kernel` (layer 1: isolated unit tests)
labels: todo, ctx:kernel, kind:test
depends: kernel/02, kernel/03
order: 126
---
# Characterization test suite for `kernel` (layer 1: isolated unit tests)

## Objective
Assemble the **isolated characterization suite** of the `kernel` context: tests that run (or replay) the original COBOL on the golden fixtures and record exact input/output, so adding a new context only adds its own tests (horizontal scaling) and tests run in three layers (vertical scaling).

## Context
- Unit group (from `analysis/test-groups.json` → `unit_groups.kernel`): `COBSWAIT`, `CSUTLDTC`.
- Layer 1 (unit, fast): per program characterization tests already created by the program issues; this issue wires them under the Maven profile `unit` and checks that no test touches another context.
- Oracle and fixtures: `contexts/kernel/src/test/resources/golden/` (generated once, see the golden-fixtures issue); runner: `python3 -m legacyscan characterize --repo upstream --config tools/legacy-analysis/configs/carddemo.yaml --out build-notes/char --golden-dir <golden/PROGRAM> --actual <java-output-file>` (exit 0 equal / 1 differences / 2 corrupt fixture).
- Non-deterministic parts: list in `analysis/nondeterminism.md` for the programs above; asserted separately (masked in the comparison, checked by their own assertions: format and monotonicity for sequence numbers, plausibility window for timestamps).

## Suggested steps
1. Maven profile `unit` = `-Dgroups=unit`; tag all characterization tests with `@Tag("unit")`.
2. A script `contexts/kernel/scripts/run-unit.sh` running exactly `mvn -q -Punit test`.
3. A test that fails if any class in `contexts/kernel/src/test` imports another context's packages (isolation).

## Acceptance criteria
- [ ] `cd contexts/kernel && bash scripts/run-unit.sh` is green and finishes in under 60 seconds on a laptop (document the measured time).
- [ ] Each program of the unit group has at least one characterization test, or an explicit `@Disabled("oracle missing: …")` with the reason.
- [ ] The isolation test passes.

### How to work on this issue (self-contained)
- Repository: `ltoscano/carddemo-migrazione-java`. Java module of this context: `contexts/kernel/` (Maven, Java 21, Spring Boot 3.5.16). Run all commands from that directory unless stated otherwise.
- Upstream legacy source is **not** vendored here. Obtain it with: `git clone https://github.com/aws-samples/aws-mainframe-modernization-carddemo.git upstream && git -C upstream checkout 59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e` (Apache-2.0). All `path:line` references below are relative to that checkout and are linked to the exact commit.
- Analysis tooling (read-only, deterministic): `tools/legacy-analysis/` (README there). Pre-computed outputs: `analysis/` (`deps.json`, `partition.json`, `test-groups.json`, `nondeterminism.json`).
- Rules for every issue: amounts are `BigDecimal` (never `double`/`float`); keep the COBOL behaviour, do not invent idempotency or validations; stay inside the files named in this issue; if the COBOL contradicts a contract written here, stop and comment on the issue instead of guessing.
- Status label: this issue carries `todo`. Replace it with `in-progress` when you start and `done` when all acceptance criteria pass.

## Bounded context reference
- Context: `kernel` (anchor entity `kernel`), definition file [`contexts/kernel/context.yaml`](../context.yaml)
- Context hash (sha256 of `kernel` in `analysis/partition.json`, canonical JSON, reproduce with `python3 scripts/context_hash.py kernel`): `51c642b3b5d088af0043b2dadf3da8db2fea1f961ee4c41e86a86e6e5761e0d6`
- `analysis/partition.json` sha256 `54b42fa669bbccc1c49a14fd2512dc87a91c28360e19d9303a4a2971ef70cb47`; `analysis/deps.json` sha256 `2ae1832e0fb86ebc6bd44deaccf61e76027ec347ba6ad1761812f17b8348f946`; `analysis/test-groups.json` sha256 `1de48d339f225374ffe8fe2f503472ecb74f8e916fd16c0b29f59e23771424f0`
- Owned entities: none; programs in the context: `COBSWAIT`, `CSUTLDTC`.

## Dependency-graph nodes and edges
Node ids: `CTX:` context, `PGM:` program, `ENT:` data entity, `CPY:` copybook, `TRN:` CICS transaction, `JOB:` JCL job/step. Edge kinds follow the method document (`CALL`, `XCTL`, `LINK`, `DATA-R`, `DATA-W`, `COPY`, `EXEC`). Source: `analysis/deps.json`, `analysis/partition.json`.
- Node `CTX:kernel` with 2 program nodes: `PGM:COBSWAIT`, `PGM:CSUTLDTC`.
- Cross-context edge `CALL`: `PGM:CORPT00C` (`CTX:transactions`) -> `PGM:CSUTLDTC` (`CTX:kernel`), `app/cbl/CORPT00C.cbl:392`.
- Cross-context edge `CALL`: `PGM:COTRN02C` (`CTX:transactions`) -> `PGM:CSUTLDTC` (`CTX:kernel`), `app/cbl/COTRN02C.cbl:393`.

## Cut rules applied
Rule ids are those of `docs/bounded-context-method.md` §2.2 (evidence per program in `analysis/partition-report.md`):
- `R10` - Other batch (writes, or touches >= 2 groups, or none) goes to the batch context.

## Acceptance (execution compliance)
- **Acceptance command:** `acceptance/run-all.sh --issue kernel/05` (from the repository root; the issue is `done` only when it exits 0).
- Execution compliance = the Java system must reproduce, for the same inputs, what the legacy COBOL produced: (a) program output / screens, (b) resulting state of the data entities, (c) MQ messages put on the queues. The oracle is the golden recorded from the legacy program (GnuCOBOL for batch), never a hand-written expectation.
- Oracle: the golden fixtures of the programs involved (see the dependencies of this issue); the test compares program output, data state (entities written by the programs involved) and MQ messages with the golden.
- Characterization command: `acceptance/run-all.sh --issue kernel/05`; expected result: exit 0 and a per-fixture report with no difference.

## Acceptance

- Test id: `kernel/05` (type `unit`, status `pending-golden`)
- Command: `acceptance/run-all.sh --issue kernel/05`
- Oracle: `none yet`
- Note: no executable golden for context kernel yet.
- Done when the command exits 0 with result `PASS`; `PENDING`/`BLOCKED` results always exit non-zero.

(Snippet generated by `acceptance/tools/build_manifest.py` from `acceptance/issue-links.json`.)

## Required reading
Read these before writing code (paths relative to the repository root):
- `docs/migration-plan.md` - overall plan, target architecture, issue order (rule: every issue is verified by its characterization test, see `acceptance/README.md`).
- `docs/bounded-context-method.md` - §6.1 horizontal suites (T1-T2); §6.4 masks.
- `contexts/kernel/context.yaml` and `contexts/kernel/README.md` - this context's definition and minimal contract.
- `docs/inconsistencies.md` - register of legacy inconsistencies (do not replicate silently): INC-NAM-02 — Naming prefixes not respected.
- `docs/open-decisions.md` - decisions D1-D18 (see next section).
- `acceptance/README.md` - how the acceptance apparatus (execution compliance) works.

## Open decisions
Decisions recorded in `docs/open-decisions.md`. All of them are decided; those marked **relevant** change how this issue is implemented and must be respected. Where a decision is not yet applied to `analysis/partition.json` (D1/R16, D6), follow the official partition and the contract stated in the decision, and comment on the issue if they conflict.
- **D11** "Batch/report" as a context? (point 6) - **relevant** (see `docs/open-decisions.md#d11` and the ADR in `docs/decisions/`)
- **D14** Assembler and external services (point 13) - **relevant** (see `docs/open-decisions.md#d14` and the ADR in `docs/decisions/`)
- Other decisions (not flagged for this issue): D1, D2, D3, D4, D5, D6, D7, D8, D9, D10, D12, D13, D15, D16, D17, D18.

## Worktree and labels
- Create your isolated worktree: `git worktree add ../wt/kernel-05 -b agent/kernel/05` (one worktree per agent and per issue; never share state between agents).
- Labels: `todo`, `ctx:kernel`, `kind:test`. `locked:<contract or table>` labels mean only one open issue may hold that lock at a time.

## Dependencies (must be `done` first)
- {{dep:kernel/02}} - Port `COBSWAIT` - UTILITY PROGRAM TO WAIT
- {{dep:kernel/03}} - Port `CSUTLDTC` (batch program)

## Status
Label `todo` (states: `todo` / `in-progress` / `done`; special: `pending-golden`, `blocked`, `close-on-publish`).
