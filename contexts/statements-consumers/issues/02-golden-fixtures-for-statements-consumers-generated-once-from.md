---
key: statements-consumers/02
title: Golden fixtures for `statements-consumers` (generated once from the COBOL)
labels: todo, ctx:statements-consumers, kind:test
depends: statements-consumers/01
order: 31
---
# Golden fixtures for `statements-consumers` (generated once from the COBOL)

## Objective
Generate and store, **once**, the golden fixtures that all tests of the `statements-consumers` context reuse: the input data files, and the COBOL outputs used as oracle.

## Context
- Programs of this context: `CBTRN01C`.
- Input data: the sample files in [`app/data/ASCII`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/data/ASCII) and [`app/data/EBCDIC`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/data/EBCDIC) of the upstream repository (not vendored; see "How to work").
- Oracle: output of the original COBOL. Batch programs can be compiled and run with GnuCOBOL (`cobc`) only when the program and its files are configured in `tools/legacy-analysis/configs/carddemo.yaml` under `golden`. At the time of writing only `CBACT02C` is configured; for the other programs the oracle is **not available yet** (open point: needs either extra configs or a CICS/VSAM emulator).
- Tool: `python3 -m legacyscan golden --repo upstream --config tools/legacy-analysis/configs/carddemo.yaml --out contexts/statements-consumers/src/test/resources/golden` (exit code 2 when `cobc` is missing). Fixture schema: `tools/legacy-analysis/schemas/golden.md`.
- Non-deterministic parts of the COBOL (clock, sequence numbers, ...) are listed per program in `analysis/nondeterminism.json`; fixtures must mask them and the tests must assert them separately.

## Suggested steps
1. Install GnuCOBOL (`cobc --version`), then run the tool command above for the programs configured; commit the resulting `golden/<PROGRAM>/` directories.
2. For programs without an oracle, create `golden/<PROGRAM>/README.md` stating "oracle missing", and copy the relevant input lines from the upstream data files (checksummed with `sha256sum`) so that later work can plug the oracle in.
3. Add `contexts/statements-consumers/src/test/resources/golden/MANIFEST.sha256` and a test that fails when a fixture changes (fixtures are generated once and never edited by hand).

## Acceptance criteria
- [ ] `sha256sum -c contexts/statements-consumers/src/test/resources/golden/MANIFEST.sha256` passes.
- [ ] For every batch program of the context (CBTRN01C) there is a `golden/<PROGRAM>/` directory with either a real COBOL output or an explicit `oracle missing` note.
- [ ] Running the generation command twice yields identical files (`diff -r`).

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
- **Acceptance command:** `acceptance/run-all.sh --issue statements-consumers/02` (from the repository root; the issue is `done` only when it exits 0).
- Execution compliance = the Java system must reproduce, for the same inputs, what the legacy COBOL produced: (a) program output / screens, (b) resulting state of the data entities, (c) MQ messages put on the queues. The oracle is the golden recorded from the legacy program (GnuCOBOL for batch), never a hand-written expectation.
- Oracle class **B - golden creation issue**: record the COBOL output once with GnuCOBOL (`tools/legacy-analysis`: `python3 -m legacyscan golden --repo <upstream> --config tools/legacy-analysis/configs/carddemo.yaml --out <out>`); expected result: two consecutive runs give an identical `MANIFEST.sha256`; fixtures committed under `contexts/statements-consumers/src/test/resources/golden/` and never regenerated by CI.
- Characterization command: `acceptance/run-all.sh --issue statements-consumers/02`; expected result: manifest hash recomputed from the files equals the committed one.

## Acceptance

- Test id: `statements-consumers/02` (type `golden-batch`, status `pending-golden`)
- Command: `acceptance/run-all.sh --issue statements-consumers/02`
- Oracle: `none yet`
- Note: no golden fixture yet for any program of context statements-consumers.
- Done when the command exits 0 with result `PASS`; `PENDING`/`BLOCKED` results always exit non-zero.

(Snippet generated by `acceptance/tools/build_manifest.py` from `acceptance/issue-links.json`.)

## Required reading
Read these before writing code (paths relative to the repository root):
- `docs/migration-plan.md` - overall plan, target architecture, issue order (rule: every issue is verified by its characterization test, see `acceptance/README.md`).
- `docs/bounded-context-method.md` - §6.3 Golden fixtures; §6.4 non-deterministic parts and masks.
- `contexts/statements-consumers/context.yaml` and `contexts/statements-consumers/README.md` - this context's definition and minimal contract.
- `docs/inconsistencies.md` - register of legacy inconsistencies (do not replicate silently): INC-DEP-01 — CBTRN01C has no JCL and no callers; INC-NAM-05 — Same VSAM files with different DD names across programs.
- `docs/open-decisions.md` - decisions D1-D18 (see next section).
- `acceptance/README.md` - how the acceptance apparatus (execution compliance) works.

## Open decisions
Decisions recorded in `docs/open-decisions.md`. All of them are decided; those marked **relevant** change how this issue is implemented and must be respected. Where a decision is not yet applied to `analysis/partition.json` (D1/R16, D6), follow the official partition and the contract stated in the decision, and comment on the issue if they conflict.
- **D4** Missing goldens for the batch programs that write (point 12) - **relevant** (see `docs/open-decisions.md#d4` and the ADR in `docs/decisions/`)
- **D9** Orphan CBTRN01C (point 3) - **relevant** (see `docs/open-decisions.md#d9` and the ADR in `docs/decisions/`)
- **D11** "Batch/report" as a context? (point 6) - **relevant** (see `docs/open-decisions.md#d11` and the ADR in `docs/decisions/`)
- Other decisions (not flagged for this issue): D1, D2, D3, D5, D6, D7, D8, D10, D12, D13, D14, D15, D16, D17, D18.

## Worktree and labels
- Create your isolated worktree: `git worktree add ../wt/statements-consumers-02 -b agent/statements-consumers/02` (one worktree per agent and per issue; never share state between agents).
- Labels: `todo`, `ctx:statements-consumers`, `kind:test`. `locked:<contract or table>` labels mean only one open issue may hold that lock at a time.

## Dependencies (must be `done` first)
- {{dep:statements-consumers/01}} - Bootstrap the `statements-consumers` module on the shared core

## Status
Label `todo` (states: `todo` / `in-progress` / `done`; special: `pending-golden`, `blocked`, `close-on-publish`).
