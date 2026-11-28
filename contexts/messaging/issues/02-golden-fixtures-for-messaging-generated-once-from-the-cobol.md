---
key: messaging/02
title: Golden fixtures for `messaging` (generated once from the COBOL)
labels: pending-golden, ctx:messaging, kind:test
depends: messaging/01
order: 25
---
# Golden fixtures for `messaging` (generated once from the COBOL)

## Objective
Generate and store, **once**, the golden fixtures that all tests of the `messaging` context reuse: the input data files, and the COBOL outputs used as oracle.

## Context
- Programs of this context: `COACCT01`, `CODATE01`.
- Input data: the sample files in [`app/data/ASCII`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/data/ASCII) and [`app/data/EBCDIC`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/data/EBCDIC) of the upstream repository (not vendored; see "How to work").
- Oracle: output of the original COBOL. Batch programs can be compiled and run with GnuCOBOL (`cobc`) only when the program and its files are configured in `tools/legacy-analysis/configs/carddemo.yaml` under `golden`. At the time of writing only `CBACT02C` is configured; for the other programs the oracle is **not available yet** (open point: needs either extra configs or a CICS/VSAM emulator).
- Tool: `python3 -m legacyscan golden --repo upstream --config tools/legacy-analysis/configs/carddemo.yaml --out contexts/messaging/src/test/resources/golden` (exit code 2 when `cobc` is missing). Fixture schema: `tools/legacy-analysis/schemas/golden.md`.
- Non-deterministic parts of the COBOL (clock, sequence numbers, ...) are listed per program in `analysis/nondeterminism.json`; fixtures must mask them and the tests must assert them separately.

## Suggested steps
1. Install GnuCOBOL (`cobc --version`), then run the tool command above for the programs configured; commit the resulting `golden/<PROGRAM>/` directories.
2. For programs without an oracle, create `golden/<PROGRAM>/README.md` stating "oracle missing", and copy the relevant input lines from the upstream data files (checksummed with `sha256sum`) so that later work can plug the oracle in.
3. Add `contexts/messaging/src/test/resources/golden/MANIFEST.sha256` and a test that fails when a fixture changes (fixtures are generated once and never edited by hand).

## Acceptance criteria
- [ ] `sha256sum -c contexts/messaging/src/test/resources/golden/MANIFEST.sha256` passes.
- [ ] For every batch program of the context (none) there is a `golden/<PROGRAM>/` directory with either a real COBOL output or an explicit `oracle missing` note.
- [ ] Running the generation command twice yields identical files (`diff -r`).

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
- **Acceptance command:** `acceptance/run-all.sh --issue messaging/02` (from the repository root; the issue is `done` only when it exits 0).
- Execution compliance = the Java system must reproduce, for the same inputs, what the legacy COBOL produced: (a) program output / screens, (b) resulting state of the data entities, (c) MQ messages put on the queues. The oracle is the golden recorded from the legacy program (GnuCOBOL for batch), never a hand-written expectation.
- Oracle class **B - golden creation issue**: record the COBOL output once with GnuCOBOL (`tools/legacy-analysis`: `python3 -m legacyscan golden --repo <upstream> --config tools/legacy-analysis/configs/carddemo.yaml --out <out>`); expected result: two consecutive runs give an identical `MANIFEST.sha256`; fixtures committed under `contexts/messaging/src/test/resources/golden/` and never regenerated by CI.
- Characterization command: `acceptance/run-all.sh --issue messaging/02`; expected result: manifest hash recomputed from the files equals the committed one.

## Acceptance

- Test id: `messaging/02` (type `golden-mq`, status `ready`)
- Command: `acceptance/run-all.sh --issue messaging/02`
- Oracle: `acceptance/golden/COACCT01`
- Done when the command exits 0 with result `PASS`; `PENDING`/`BLOCKED` results always exit non-zero.

(Snippet generated by `acceptance/tools/build_manifest.py` from `acceptance/issue-links.json`.)

## Required reading
Read these before writing code (paths relative to the repository root):
- `docs/migration-plan.md` - overall plan, target architecture, issue order (rule: every issue is verified by its characterization test, see `acceptance/README.md`).
- `docs/bounded-context-method.md` - §6.3 Golden fixtures; §6.4 non-deterministic parts and masks.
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
- **D4** Missing goldens for the batch programs that write (point 12) - **relevant** (see `docs/open-decisions.md#d4` and the ADR in `docs/decisions/`)
- **D7** `S9(10)V99` overpunch and message code page (point 17, signs part) - **relevant** (see `docs/open-decisions.md#d7` and the ADR in `docs/decisions/`)
- **D16** REST and event names derived from a template (point 15) - **relevant** (see `docs/open-decisions.md#d16` and the ADR in `docs/decisions/`)
- Other decisions (not flagged for this issue): D1, D6, D8, D9, D10, D11, D12, D13, D14, D15, D17, D18.

## Worktree and labels
- Create your isolated worktree: `git worktree add ../wt/messaging-02 -b agent/messaging/02` (one worktree per agent and per issue; never share state between agents).
- Labels: `pending-golden`, `ctx:messaging`, `kind:test`. `locked:<contract or table>` labels mean only one open issue may hold that lock at a time.

## Why `pending-golden`
- The messaging programs are MQ-triggered CICS programs; GnuCOBOL has neither CICS nor MQ; the only golden is the stub-based one of `COACCT01` in `acceptance/golden/COACCT01/`. See the golden issue for MQ messages of this context. No fixture may be invented.

## Dependencies (must be `done` first)
- {{dep:messaging/01}} - Bootstrap the `messaging` module on the shared core

## Status
Label `pending-golden` (states: `todo` / `in-progress` / `done`; special: `pending-golden`, `blocked`, `close-on-publish`).
