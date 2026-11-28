---
key: kernel/04
title: Publish and verify the minimal contract of `kernel` (API + events)
labels: todo, ctx:kernel, kind:contract, locked:contract-kernel
depends: kernel/02, kernel/03
order: 125
---
# Publish and verify the minimal contract of `kernel` (API + events)

## Objective
Publish the **minimal contract** of the `kernel` context (REST API + events) as machine-readable files and verify it with contract tests, so other contexts can integrate without reading this context's code.

## Context
- Entities published by this context (owned): none.
- Entities consumed from other contexts: nothing.
- Derivation rule: rule R14 of the method (`tools/legacy-analysis/README.md`): published = owned entities, consumed = entities read/written by this context's programs but owned elsewhere; fields come from the copybook layouts.



## Suggested steps
1. Write `contexts/kernel/src/main/resources/openapi.yaml` (OpenAPI 3.1) and `contexts/kernel/src/main/resources/events/*.schema.json` (JSON Schema) for the entities above.
2. Add consumer-driven contract tests (e.g. Spring Cloud Contract or plain JSON-schema validation) that run against the implemented controllers.
3. Document the contract in `contexts/kernel/README.md` ("Minimal contract" section).

## Acceptance criteria
- [ ] `cd contexts/kernel && mvn -q -Dtest='*ContractTest' test` is green.
- [ ] `openapi.yaml` validates (`npx @redocly/cli lint contexts/kernel/src/main/resources/openapi.yaml` or equivalent) and every field of the tables above is present with the same name/scale.
- [ ] Every JSON schema validates a sample built from the golden fixtures.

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
- **Acceptance command:** `acceptance/run-all.sh --issue kernel/04` (from the repository root; the issue is `done` only when it exits 0).
- Execution compliance = the Java system must reproduce, for the same inputs, what the legacy COBOL produced: (a) program output / screens, (b) resulting state of the data entities, (c) MQ messages put on the queues. The oracle is the golden recorded from the legacy program (GnuCOBOL for batch), never a hand-written expectation.
- Oracle: the golden fixtures of the programs involved (see the dependencies of this issue); the test compares program output, data state (entities written by the programs involved) and MQ messages with the golden.
- Characterization command: `acceptance/run-all.sh --issue kernel/04`; expected result: exit 0 and a per-fixture report with no difference.

## Acceptance

- Test id: `kernel/04` (type `contract`, status `ready`)
- Command: `acceptance/run-all.sh --issue kernel/04`
- Oracle: `analysis/partition.json#contracts.kernel`
- Compares: entities, fields
- Done when the command exits 0 with result `PASS`; `PENDING`/`BLOCKED` results always exit non-zero.

(Snippet generated by `acceptance/tools/build_manifest.py` from `acceptance/issue-links.json`.)

## Required reading
Read these before writing code (paths relative to the repository root):
- `docs/migration-plan.md` - overall plan, target architecture, issue order (rule: every issue is verified by its characterization test, see `acceptance/README.md`).
- `docs/bounded-context-method.md` - §3.3 domain events; §3.6 contract versioning.
- `contexts/kernel/context.yaml` and `contexts/kernel/README.md` - this context's definition and minimal contract.
- `docs/inconsistencies.md` - register of legacy inconsistencies (do not replicate silently): INC-NAM-02 — Naming prefixes not respected.
- `docs/open-decisions.md` - decisions D1-D18 (see next section).
- `acceptance/README.md` - how the acceptance apparatus (execution compliance) works.

## Open decisions
Decisions recorded in `docs/open-decisions.md`. All of them are decided; those marked **relevant** change how this issue is implemented and must be respected. Where a decision is not yet applied to `analysis/partition.json` (D1/R16, D6), follow the official partition and the contract stated in the decision, and comment on the issue if they conflict.
- **D11** "Batch/report" as a context? (point 6) - **relevant** (see `docs/open-decisions.md#d11` and the ADR in `docs/decisions/`)
- **D14** Assembler and external services (point 13) - **relevant** (see `docs/open-decisions.md#d14` and the ADR in `docs/decisions/`)
- **D16** REST and event names derived from a template (point 15) - **relevant** (see `docs/open-decisions.md#d16` and the ADR in `docs/decisions/`)
- Other decisions (not flagged for this issue): D1, D2, D3, D4, D5, D6, D7, D8, D9, D10, D12, D13, D15, D17, D18.

## Worktree and labels
- Create your isolated worktree: `git worktree add ../wt/kernel-04 -b agent/kernel/04` (one worktree per agent and per issue; never share state between agents).
- Labels: `todo`, `ctx:kernel`, `kind:contract`, `locked:contract-kernel`. `locked:<contract or table>` labels mean only one open issue may hold that lock at a time.

## Dependencies (must be `done` first)
- {{dep:kernel/02}} - Port `COBSWAIT` - UTILITY PROGRAM TO WAIT
- {{dep:kernel/03}} - Port `CSUTLDTC` (batch program)

## Status
Label `todo` (states: `todo` / `in-progress` / `done`; special: `pending-golden`, `blocked`, `close-on-publish`).
