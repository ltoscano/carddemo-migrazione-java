---
key: navigation/02
title: Golden fixtures for `navigation` (generated once from the COBOL)
labels: todo, ctx:navigation, kind:test
depends: navigation/01
order: 28
---
# Golden fixtures for `navigation` (generated once from the COBOL)

## Objective
Generate and store, **once**, the golden fixtures that all tests of the `navigation` context reuse: the input data files, and the COBOL outputs used as oracle.

## Context
- Programs of this context: `COADM01C`, `COMEN01C`.
- Input data: the sample files in [`app/data/ASCII`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/data/ASCII) and [`app/data/EBCDIC`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/data/EBCDIC) of the upstream repository (not vendored; see "How to work").
- Oracle: output of the original COBOL. Batch programs can be compiled and run with GnuCOBOL (`cobc`) only when the program and its files are configured in `tools/legacy-analysis/configs/carddemo.yaml` under `golden`. At the time of writing only `CBACT02C` is configured; for the other programs the oracle is **not available yet** (open point: needs either extra configs or a CICS/VSAM emulator).
- Tool: `python3 -m legacyscan golden --repo upstream --config tools/legacy-analysis/configs/carddemo.yaml --out contexts/navigation/src/test/resources/golden` (exit code 2 when `cobc` is missing). Fixture schema: `tools/legacy-analysis/schemas/golden.md`.
- Non-deterministic parts of the COBOL (clock, sequence numbers, ...) are listed per program in `analysis/nondeterminism.json`; fixtures must mask them and the tests must assert them separately.

## Suggested steps
1. Install GnuCOBOL (`cobc --version`), then run the tool command above for the programs configured; commit the resulting `golden/<PROGRAM>/` directories.
2. For programs without an oracle, create `golden/<PROGRAM>/README.md` stating "oracle missing", and copy the relevant input lines from the upstream data files (checksummed with `sha256sum`) so that later work can plug the oracle in.
3. Add `contexts/navigation/src/test/resources/golden/MANIFEST.sha256` and a test that fails when a fixture changes (fixtures are generated once and never edited by hand).

## Acceptance criteria
- [ ] `sha256sum -c contexts/navigation/src/test/resources/golden/MANIFEST.sha256` passes.
- [ ] For every batch program of the context (none) there is a `golden/<PROGRAM>/` directory with either a real COBOL output or an explicit `oracle missing` note.
- [ ] Running the generation command twice yields identical files (`diff -r`).

### How to work on this issue (self-contained)
- Repository: `ltoscano/carddemo-migrazione-java`. Java module of this context: `contexts/navigation/` (Maven, Java 21, Spring Boot 3.5.16). Run all commands from that directory unless stated otherwise.
- Upstream legacy source is **not** vendored here. Obtain it with: `git clone https://github.com/aws-samples/aws-mainframe-modernization-carddemo.git upstream && git -C upstream checkout 59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e` (Apache-2.0). All `path:line` references below are relative to that checkout and are linked to the exact commit.
- Analysis tooling (read-only, deterministic): `tools/legacy-analysis/` (README there). Pre-computed outputs: `analysis/` (`deps.json`, `partition.json`, `test-groups.json`, `nondeterminism.json`).
- Rules for every issue: amounts are `BigDecimal` (never `double`/`float`); keep the COBOL behaviour, do not invent idempotency or validations; stay inside the files named in this issue; if the COBOL contradicts a contract written here, stop and comment on the issue instead of guessing.
- Status label: this issue carries `todo`. Replace it with `in-progress` when you start and `done` when all acceptance criteria pass.

## Bounded context reference
- Context: `navigation` (anchor entity `navigation`), definition file [`contexts/navigation/context.yaml`](../context.yaml)
- Context hash (sha256 of `navigation` in `analysis/partition.json`, canonical JSON, reproduce with `python3 scripts/context_hash.py navigation`): `334aac6dd5b86fb238bc3f8656d90b58dbe32432979eee394bb1774c107dca2d`
- `analysis/partition.json` sha256 `54b42fa669bbccc1c49a14fd2512dc87a91c28360e19d9303a4a2971ef70cb47`; `analysis/deps.json` sha256 `2ae1832e0fb86ebc6bd44deaccf61e76027ec347ba6ad1761812f17b8348f946`; `analysis/test-groups.json` sha256 `1de48d339f225374ffe8fe2f503472ecb74f8e916fd16c0b29f59e23771424f0`
- Owned entities: none; programs in the context: `COADM01C`, `COMEN01C`.

## Dependency-graph nodes and edges
Node ids: `CTX:` context, `PGM:` program, `ENT:` data entity, `CPY:` copybook, `TRN:` CICS transaction, `JOB:` JCL job/step. Edge kinds follow the method document (`CALL`, `XCTL`, `LINK`, `DATA-R`, `DATA-W`, `COPY`, `EXEC`). Source: `analysis/deps.json`, `analysis/partition.json`.
- Node `CTX:navigation` with 2 program nodes: `PGM:COADM01C`, `PGM:COMEN01C`.
- Cross-context edge `XCTL`: `PGM:COACTUPC` (`CTX:accounts`) -> `PGM:COMEN01C` (`CTX:navigation`), `app/cbl/COACTUPC.cbl:956`.
- Cross-context edge `XCTL`: `PGM:COACTVWC` (`CTX:accounts`) -> `PGM:COMEN01C` (`CTX:navigation`), `app/cbl/COACTVWC.cbl:349`.
- Cross-context edge `XCTL`: `PGM:COADM01C` (`CTX:navigation`) -> `PGM:COSGN00C` (`CTX:users-security`), `app/cbl/COADM01C.cbl:145`.
- Cross-context edge `XCTL`: `PGM:COADM01C` (`CTX:navigation`) -> `PGM:COUSR00C` (`CTX:users-security`), `app/cbl/COADM01C.cbl:145`.
- Cross-context edge `XCTL`: `PGM:COADM01C` (`CTX:navigation`) -> `PGM:COUSR01C` (`CTX:users-security`), `app/cbl/COADM01C.cbl:145`.
- Cross-context edge `XCTL`: `PGM:COADM01C` (`CTX:navigation`) -> `PGM:COUSR02C` (`CTX:users-security`), `app/cbl/COADM01C.cbl:145`.
- Cross-context edge `XCTL`: `PGM:COADM01C` (`CTX:navigation`) -> `PGM:COUSR03C` (`CTX:users-security`), `app/cbl/COADM01C.cbl:145`.
- Cross-context edge `XCTL`: `PGM:COBIL00C` (`CTX:transactions`) -> `PGM:COMEN01C` (`CTX:navigation`), `app/cbl/COBIL00C.cbl:281`.
- Cross-context edge `XCTL`: `PGM:COCRDLIC` (`CTX:cards`) -> `PGM:COMEN01C` (`CTX:navigation`), `app/cbl/COCRDLIC.cbl:402`.
- Cross-context edge `XCTL`: `PGM:COCRDSLC` (`CTX:cards`) -> `PGM:COMEN01C` (`CTX:navigation`), `app/cbl/COCRDSLC.cbl:331`.
- Cross-context edge `XCTL`: `PGM:COCRDUPC` (`CTX:cards`) -> `PGM:COMEN01C` (`CTX:navigation`), `app/cbl/COCRDUPC.cbl:473`.
- Cross-context edge `XCTL`: `PGM:COMEN01C` (`CTX:navigation`) -> `PGM:COACTUPC` (`CTX:accounts`), `app/cbl/COMEN01C.cbl:156`.
- Cross-context edge `XCTL`: `PGM:COMEN01C` (`CTX:navigation`) -> `PGM:COACTVWC` (`CTX:accounts`), `app/cbl/COMEN01C.cbl:156`.
- Cross-context edge `XCTL`: `PGM:COMEN01C` (`CTX:navigation`) -> `PGM:COBIL00C` (`CTX:transactions`), `app/cbl/COMEN01C.cbl:156`.
- Cross-context edge `XCTL`: `PGM:COMEN01C` (`CTX:navigation`) -> `PGM:COCRDLIC` (`CTX:cards`), `app/cbl/COMEN01C.cbl:156`.
- Cross-context edge `XCTL`: `PGM:COMEN01C` (`CTX:navigation`) -> `PGM:COCRDSLC` (`CTX:cards`), `app/cbl/COMEN01C.cbl:156`.
- Cross-context edge `XCTL`: `PGM:COMEN01C` (`CTX:navigation`) -> `PGM:COCRDUPC` (`CTX:cards`), `app/cbl/COMEN01C.cbl:156`.
- Cross-context edge `XCTL`: `PGM:COMEN01C` (`CTX:navigation`) -> `PGM:CORPT00C` (`CTX:transactions`), `app/cbl/COMEN01C.cbl:156`.
- Cross-context edge `XCTL`: `PGM:COMEN01C` (`CTX:navigation`) -> `PGM:COSGN00C` (`CTX:users-security`), `app/cbl/COMEN01C.cbl:156`.
- Cross-context edge `XCTL`: `PGM:COMEN01C` (`CTX:navigation`) -> `PGM:COTRN00C` (`CTX:transactions`), `app/cbl/COMEN01C.cbl:156`.
- Cross-context edge `XCTL`: `PGM:COMEN01C` (`CTX:navigation`) -> `PGM:COTRN01C` (`CTX:transactions`), `app/cbl/COMEN01C.cbl:156`.
- Cross-context edge `XCTL`: `PGM:COMEN01C` (`CTX:navigation`) -> `PGM:COTRN02C` (`CTX:transactions`), `app/cbl/COMEN01C.cbl:156`.
- Cross-context edge `XCTL`: `PGM:CORPT00C` (`CTX:transactions`) -> `PGM:COMEN01C` (`CTX:navigation`), `app/cbl/CORPT00C.cbl:548`.
- Cross-context edge `XCTL`: `PGM:COSGN00C` (`CTX:users-security`) -> `PGM:COADM01C` (`CTX:navigation`), `app/cbl/COSGN00C.cbl:231`.
- Cross-context edge `XCTL`: `PGM:COSGN00C` (`CTX:users-security`) -> `PGM:COMEN01C` (`CTX:navigation`), `app/cbl/COSGN00C.cbl:231`.
- Cross-context edge `XCTL`: `PGM:COTRN00C` (`CTX:transactions`) -> `PGM:COMEN01C` (`CTX:navigation`), `app/cbl/COTRN00C.cbl:192`.
- Cross-context edge `XCTL`: `PGM:COTRN01C` (`CTX:transactions`) -> `PGM:COMEN01C` (`CTX:navigation`), `app/cbl/COTRN01C.cbl:205`.
- Cross-context edge `XCTL`: `PGM:COTRN02C` (`CTX:transactions`) -> `PGM:COMEN01C` (`CTX:navigation`), `app/cbl/COTRN02C.cbl:508`.
- Cross-context edge `XCTL`: `PGM:COUSR00C` (`CTX:users-security`) -> `PGM:COADM01C` (`CTX:navigation`), `app/cbl/COUSR00C.cbl:196`.
- Cross-context edge `XCTL`: `PGM:COUSR01C` (`CTX:users-security`) -> `PGM:COADM01C` (`CTX:navigation`), `app/cbl/COUSR01C.cbl:175`.
- Cross-context edge `XCTL`: `PGM:COUSR02C` (`CTX:users-security`) -> `PGM:COADM01C` (`CTX:navigation`), `app/cbl/COUSR02C.cbl:258`.
- Cross-context edge `XCTL`: `PGM:COUSR03C` (`CTX:users-security`) -> `PGM:COADM01C` (`CTX:navigation`), `app/cbl/COUSR03C.cbl:205`.

## Cut rules applied
Rule ids are those of `docs/bounded-context-method.md` §2.2 (evidence per program in `analysis/partition-report.md`):
- `R7` - Dispatcher (zero entities, XCTL to >= 3 programs) belongs to the context of the program reached by the entry transaction.

## Acceptance (execution compliance)
- **Acceptance command:** `acceptance/run-all.sh --issue navigation/02` (from the repository root; the issue is `done` only when it exits 0).
- Execution compliance = the Java system must reproduce, for the same inputs, what the legacy COBOL produced: (a) program output / screens, (b) resulting state of the data entities, (c) MQ messages put on the queues. The oracle is the golden recorded from the legacy program (GnuCOBOL for batch), never a hand-written expectation.
- Oracle class **B - golden creation issue**: record the COBOL output once with GnuCOBOL (`tools/legacy-analysis`: `python3 -m legacyscan golden --repo <upstream> --config tools/legacy-analysis/configs/carddemo.yaml --out <out>`); expected result: two consecutive runs give an identical `MANIFEST.sha256`; fixtures committed under `contexts/navigation/src/test/resources/golden/` and never regenerated by CI.
- Characterization command: `acceptance/run-all.sh --issue navigation/02`; expected result: manifest hash recomputed from the files equals the committed one.

## Acceptance

- Test id: `navigation/02` (type `golden-batch`, status `pending-golden`)
- Command: `acceptance/run-all.sh --issue navigation/02`
- Oracle: `none yet`
- Note: no golden fixture yet for any program of context navigation.
- Done when the command exits 0 with result `PASS`; `PENDING`/`BLOCKED` results always exit non-zero.

(Snippet generated by `acceptance/tools/build_manifest.py` from `acceptance/issue-links.json`.)

## Required reading
Read these before writing code (paths relative to the repository root):
- `docs/migration-plan.md` - overall plan, target architecture, issue order (rule: every issue is verified by its characterization test, see `acceptance/README.md`).
- `docs/bounded-context-method.md` - §6.3 Golden fixtures; §6.4 non-deterministic parts and masks.
- `contexts/navigation/context.yaml` and `contexts/navigation/README.md` - this context's definition and minimal contract.
- `docs/inconsistencies.md` - register of legacy inconsistencies (do not replicate silently): INC-DOC-08 — README: the base admin menu (COADM01C) is labelled as an optional Db2 module; INC-DEP-08 — The admin menu performs XCTL to optional programs without an installation check.
- `docs/open-decisions.md` - decisions D1-D18 (see next section).
- `acceptance/README.md` - how the acceptance apparatus (execution compliance) works.

## Open decisions
Decisions recorded in `docs/open-decisions.md`. All of them are decided; those marked **relevant** change how this issue is implemented and must be respected. Where a decision is not yet applied to `analysis/partition.json` (D1/R16, D6), follow the official partition and the contract stated in the decision, and comment on the issue if they conflict.
- **D5** CICS screens: characterization and parity rewrite in Java + Angular (point 11) - **relevant** (see `docs/open-decisions.md#d5` and the ADR in `docs/decisions/`)
- **D4** Missing goldens for the batch programs that write (point 12) - **relevant** (see `docs/open-decisions.md#d4` and the ADR in `docs/decisions/`)
- **D10** Threshold sensitivity (point 4) - **relevant** (see `docs/open-decisions.md#d10` and the ADR in `docs/decisions/`)
- **D16** REST and event names derived from a template (point 15) - **relevant** (see `docs/open-decisions.md#d16` and the ADR in `docs/decisions/`)
- Other decisions (not flagged for this issue): D1, D2, D3, D6, D7, D8, D9, D11, D12, D13, D14, D15, D17, D18.

## Worktree and labels
- Create your isolated worktree: `git worktree add ../wt/navigation-02 -b agent/navigation/02` (one worktree per agent and per issue; never share state between agents).
- Labels: `todo`, `ctx:navigation`, `kind:test`. `locked:<contract or table>` labels mean only one open issue may hold that lock at a time.

## Dependencies (must be `done` first)
- {{dep:navigation/01}} - Bootstrap the `navigation` module on the shared core

## Status
Label `todo` (states: `todo` / `in-progress` / `done`; special: `pending-golden`, `blocked`, `close-on-publish`).
