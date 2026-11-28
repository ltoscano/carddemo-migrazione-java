---
key: statements-consumers/01
title: Bootstrap the `statements-consumers` module on the shared core
labels: todo, ctx:statements-consumers, kind:bootstrap
depends: kernel/01
order: 30
---
# Bootstrap the `statements-consumers` module on the shared core

## Objective
Make the Java module of the bounded context **`statements-consumers`** build and run an empty Spring Boot application with the agreed package layout, so that the following issues of this context only add code.

## Context
- COBOL programs of this context (1): `CBTRN01C`.
- Owned data entities: none (this context owns no VSAM entity).
- The skeleton already exists in `contexts/statements-consumers/` (Maven, Java 21, Spring Boot 3.5.16); packages `dev.migration.statementsconsumers.{domain,application,api,infrastructure}`.
- Dependency on the shared core: artifact `carddemo-kernel` (see issue {{dep:kernel/01}}).

## Suggested steps
1. Add `carddemo-kernel` as a Maven dependency (local install of `contexts/kernel` or a multi-module parent, your choice; document it in `contexts/statements-consumers/README.md`).
2. Keep the four packages; add an `ArchUnit`-style test (or a simple package test) asserting that `domain` imports nothing from `api` or `infrastructure`.
3. Add a `/actuator/health` smoke test with Spring Boot test support.

## Acceptance criteria
- [ ] `cd contexts/statements-consumers && mvn -q verify` is green.
- [ ] `mvn -q spring-boot:run` starts and `curl -s localhost:8080/actuator/health` returns `{"status":"UP"}` (stop afterwards).
- [ ] The package-layout test passes.

### How to work on this issue (self-contained)
- Repository: `ltoscano/carddemo-migrazione-java`. Java module of this context: `contexts/statements-consumers/` (Maven, Java 21, Spring Boot 3.5.16). Run all commands from that directory unless stated otherwise.
- Upstream legacy source is **not** vendored here. Obtain it with: `git clone https://github.com/aws-samples/aws-mainframe-modernization-carddemo.git upstream && git -C upstream checkout 59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e` (Apache-2.0). All `path:line` references below are relative to that checkout and are linked to the exact commit.
- Analysis tooling (read-only, deterministic): `tools/legacy-analysis/` (README there). Pre-computed outputs: `analysis/` (`deps.json`, `partition.json`, `test-groups.json`, `nondeterminism.json`).
- Rules for every issue: amounts are `BigDecimal` (never `double`/`float`); keep the COBOL behaviour, do not invent idempotency or validations; stay inside the files named in this issue; if the COBOL contradicts a contract written here, stop and comment on the issue instead of guessing.
- Status label: this issue carries `todo`. Replace it with `in-progress` when you start and `done` when all acceptance criteria pass.

## Bounded context reference
- Context: `statements-consumers` (anchor entity `cross-context-consumers`), definition file [`contexts/statements-consumers/context.yaml`](../context.yaml)
- Context hash (sha256 of `statements-consumers` in `analysis/partition.json`, canonical JSON, reproduce with `python3 scripts/context_hash.py statements-consumers`): `092b09c8b75c01fc302b3c30a06740873dfb7c5c819cd989845d348898876e23`
- `analysis/partition.json` sha256 `54b42fa669bbccc1c49a14fd2512dc87a91c28360e19d9303a4a2971ef70cb47`; `analysis/deps.json` sha256 `2ae1832e0fb86ebc6bd44deaccf61e76027ec347ba6ad1761812f17b8348f946`; `analysis/test-groups.json` sha256 `1de48d339f225374ffe8fe2f503472ecb74f8e916fd16c0b29f59e23771424f0`
- Owned entities: none; programs in the context: `CBTRN01C`.

## Dependency-graph nodes and edges
Node ids: `CTX:` context, `PGM:` program, `ENT:` data entity, `CPY:` copybook, `TRN:` CICS transaction, `JOB:` JCL job/step. Edge kinds follow the method document (`CALL`, `XCTL`, `LINK`, `DATA-R`, `DATA-W`, `COPY`, `EXEC`). Source: `analysis/deps.json`, `analysis/partition.json`.
- Node `CTX:statements-consumers` with 1 program nodes: `PGM:CBTRN01C`.
- Contract edge: `CTX:statements-consumers` consumes `ENT:ACCTDATA` from `CTX:accounts` (read).
- Contract edge: `CTX:statements-consumers` consumes `ENT:CUSTDATA` from `CTX:accounts` (read).
- Contract edge: `CTX:statements-consumers` consumes `ENT:CARDDATA` from `CTX:cards` (read).
- Contract edge: `CTX:statements-consumers` consumes `ENT:CARDXREF` from `CTX:transactions` (read).
- Contract edge: `CTX:statements-consumers` consumes `ENT:TRANSACT` from `CTX:transactions` (read).

## Cut rules applied
Rule ids are those of `docs/bounded-context-method.md` §2.2 (evidence per program in `analysis/partition-report.md`):
- (no program-level rule: shared-core or test issue)

## Acceptance (execution compliance)
- **Acceptance command:** `acceptance/run-all.sh --issue statements-consumers/01` (from the repository root; the issue is `done` only when it exits 0).
- Execution compliance = the Java system must reproduce, for the same inputs, what the legacy COBOL produced: (a) program output / screens, (b) resulting state of the data entities, (c) MQ messages put on the queues. The oracle is the golden recorded from the legacy program (GnuCOBOL for batch), never a hand-written expectation.
- Oracle: structural (module builds, packages, tables/keys match the copybook layouts and the golden record lengths); no behavioural oracle needed for this issue kind (`bootstrap`).
- Characterization command: `acceptance/run-all.sh --issue statements-consumers/01`; expected result: exit 0.

## Acceptance

- Test id: `statements-consumers/01` (type `unit`, status `ready`)
- Command: `acceptance/run-all.sh --issue statements-consumers/01`
- Oracle: `none yet`
- Compares: module builds, module tests green
- Done when the command exits 0 with result `PASS`; `PENDING`/`BLOCKED` results always exit non-zero.

(Snippet generated by `acceptance/tools/build_manifest.py` from `acceptance/issue-links.json`.)

## Required reading
Read these before writing code (paths relative to the repository root):
- `docs/migration-plan.md` - overall plan, target architecture, issue order (rule: every issue is verified by its characterization test, see `acceptance/README.md`).
- `docs/bounded-context-method.md` - §4 Horizontal scalability (A1-A7); §2.5 outcome per context.
- `contexts/statements-consumers/context.yaml` and `contexts/statements-consumers/README.md` - this context's definition and minimal contract.
- `docs/inconsistencies.md` - register of legacy inconsistencies (do not replicate silently): INC-DEP-01 — CBTRN01C has no JCL and no callers; INC-NAM-05 — Same VSAM files with different DD names across programs.
- `docs/open-decisions.md` - decisions D1-D18 (see next section).
- `acceptance/README.md` - how the acceptance apparatus (execution compliance) works.

## Open decisions
Decisions recorded in `docs/open-decisions.md`. All of them are decided; those marked **relevant** change how this issue is implemented and must be respected. Where a decision is not yet applied to `analysis/partition.json` (D1/R16, D6), follow the official partition and the contract stated in the decision, and comment on the issue if they conflict.
- **D9** Orphan CBTRN01C (point 3) - **relevant** (see `docs/open-decisions.md#d9` and the ADR in `docs/decisions/`)
- **D11** "Batch/report" as a context? (point 6) - **relevant** (see `docs/open-decisions.md#d11` and the ADR in `docs/decisions/`)
- Other decisions (not flagged for this issue): D1, D2, D3, D4, D5, D6, D7, D8, D10, D12, D13, D14, D15, D16, D17, D18.

## Worktree and labels
- Create your isolated worktree: `git worktree add ../wt/statements-consumers-01 -b agent/statements-consumers/01` (one worktree per agent and per issue; never share state between agents).
- Labels: `todo`, `ctx:statements-consumers`, `kind:bootstrap`. `locked:<contract or table>` labels mean only one open issue may hold that lock at a time.

## Dependencies (must be `done` first)
- {{dep:kernel/01}} - Shared core library: COBOL codecs, COMMAREA session model, shared texts

## Status
Label `todo` (states: `todo` / `in-progress` / `done`; special: `pending-golden`, `blocked`, `close-on-publish`).
