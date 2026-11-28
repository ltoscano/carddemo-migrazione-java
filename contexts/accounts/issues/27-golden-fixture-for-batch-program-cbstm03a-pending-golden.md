---
key: accounts/27
title: Golden fixture for batch program `CBSTM03A` (pending-golden)
labels: pending-golden, ctx:accounts, kind:golden
depends: accounts/01, accounts/05
order: 11
---
# Golden fixture for batch program `CBSTM03A` (pending-golden)

## Objective
Record, **once**, the legacy output of the batch program **`CBSTM03A`** as a golden fixture (stdout, return code, resulting dataset state, masked non-deterministic fields) so that the Java port is verified by execution compliance.

## Context
- Program: [`app/cbl/CBSTM03A.CBL`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBSTM03A.CBL) (784 lines), context `accounts`; JCL steps that run it: [`app/jcl/CREASTMT.JCL`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/jcl/CREASTMT.JCL) (`CREASTMT/STEP040`).
- Files read/written (SELECT/DD):
  - `STMTFILE` (None, file `STMT-FILE`)
  - `HTMLFILE` (None, file `HTML-FILE`)
- Entities written: none.
- Golden status: **`pending-golden`** - the program has not been executed with GnuCOBOL in the analysis (`docs/bounded-context-method.md` §6.0 lists it as *not run*); the loader for its input datasets and any `CEE3ABD`/vendor stubs must be written first.

### Non-deterministic parts (mask and assert separately)
- none detected by `analysis/nondeterminism.raw.tsv`

## Suggested steps
1. Configure `CBSTM03A` under `golden:` in `tools/legacy-analysis/configs/carddemo.yaml` (loader for each input file, `cobc -x -I app/cpy`, `DD_<NAME>` environment) or use `tools/bc-method/tools/gen_golden.sh`.
2. Run `python3 -m legacyscan golden --repo upstream --config tools/legacy-analysis/configs/carddemo.yaml --out contexts/accounts/src/test/resources/golden` twice; the two outputs must be identical.
3. Commit `golden/CBSTM03A/` (inputs, `expected.stdout`, expected dataset dumps, `manifest.json` with SHA-256) and add it to `MANIFEST.sha256`.
4. If the program cannot be run, keep this issue `pending-golden` and write the reason in `golden/CBSTM03A/README.md`; never create a hand-written expected output.

## Acceptance criteria
- [ ] `sha256sum -c contexts/accounts/src/test/resources/golden/MANIFEST.sha256` passes and lists `CBSTM03A`.
- [ ] Two consecutive generation runs give byte-identical fixtures (`diff -r`).
- [ ] Non-deterministic fields are listed in `manifest.json` with offset/length masks.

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
- Node `PGM:CBSTM03A` (batch, 784 lines, `app/cbl/CBSTM03A.CBL`) in `CTX:accounts` (rule `R8`).
- Edge `CALL`: `PGM:CBSTM03A` -> `PGM:CBSTM03B` (`accounts`, line 351).
- Edge `CALL`: `PGM:CBSTM03A` -> `PGM:CEE3ABD` (`external`, line 923).
- Edge `COPY`: `PGM:CBSTM03A` -> `CPY:COSTM01` (class `private`, line 51).
- Edge `COPY`: `PGM:CBSTM03A` -> `CPY:CUSTREC` (class `private`, line 55).
- Edge `COPY`: `PGM:CBSTM03A` -> `CPY:CVACT01Y` (class `kernel`, line 57).
- Edge `COPY`: `PGM:CBSTM03A` -> `CPY:CVACT03Y` (class `kernel`, line 53).
- Edge `EXEC`: `JOB:CREASTMT/STEP040` (`app/jcl/CREASTMT.JCL`) -> `PGM:CBSTM03A`.

## Cut rules applied
Rule ids are those of `docs/bounded-context-method.md` §2.2 (evidence per program in `analysis/partition-report.md`):
- `R8` - Online/batch program without owned-entity writes follows the entity bound to the domain copybooks it uses.
- `R6` - Read-only online program (or entity without writer) follows the largest number of distinct entities read.
- `R2` - Entity group: entities written by the same online program, which is the only online writer of at least one, belong to the same group (transitive closure).
- `R4` - Owner of an entity = the context of the group that contains it (only entities with an online writer).

## Acceptance (execution compliance)
- **Acceptance command:** `acceptance/run-all.sh --issue accounts/27` (from the repository root; the issue is `done` only when it exits 0).
- Execution compliance = the Java system must reproduce, for the same inputs, what the legacy COBOL produced: (a) program output / screens, (b) resulting state of the data entities, (c) MQ messages put on the queues. The oracle is the golden recorded from the legacy program (GnuCOBOL for batch), never a hand-written expectation.
- Oracle class **B - golden to be recorded** from the COBOL with GnuCOBOL: golden issue `accounts/27` produces `contexts/accounts/src/test/resources/golden/CBSTM03A/` once (infrastructure: `accounts/05`); do not regenerate afterwards.
- Characterization command: `acceptance/run-all.sh --issue accounts/27`; expected result: Java output (files/records written, return code) equals the golden record by record, non-deterministic fields masked and asserted separately; data state: no entity written (read-only).

## Acceptance

- Test id: `accounts/27` (type `golden-batch`, status `pending-golden`)
- Command: `acceptance/run-all.sh --issue accounts/27`
- Oracle: `none yet`
- Note: needs the CREASTMT SORT step (TRXFL staging file) emulated before the program can run under GnuCOBOL (D4).
- Done when the command exits 0 with result `PASS`; `PENDING`/`BLOCKED` results always exit non-zero.

(Snippet generated by `acceptance/tools/build_manifest.py` from `acceptance/issue-links.json`.)

## Required reading
Read these before writing code (paths relative to the repository root):
- `docs/migration-plan.md` - overall plan, target architecture, issue order (rule: every issue is verified by its characterization test, see `acceptance/README.md`).
- `docs/bounded-context-method.md` - §6.3 Golden fixtures; §6.4 non-deterministic parts and masks.
- `contexts/accounts/context.yaml` and `contexts/accounts/README.md` - this context's definition and minimal contract.
- `docs/inconsistencies.md` - register of legacy inconsistencies (do not replicate silently): INC-DEP-01 — CBTRN01C has no JCL and no callers; INC-NAM-04 — Two copybooks define CUSTOMER-RECORD (CUSTREC and CVCUS01Y).
- `docs/open-decisions.md` - decisions D1-D18 (see next section).
- `acceptance/README.md` - how the acceptance apparatus (execution compliance) works.

## Open decisions
Decisions recorded in `docs/open-decisions.md`. All of them are decided; those marked **relevant** change how this issue is implemented and must be respected. Where a decision is not yet applied to `analysis/partition.json` (D1/R16, D6), follow the official partition and the contract stated in the decision, and comment on the issue if they conflict.
- **D1** Five batch programs on which the two partitioners disagree (point 5; links point 6) - **relevant** (see `docs/open-decisions.md#d1` and the ADR in `docs/decisions/`)
- **D4** Missing goldens for the batch programs that write (point 12) - **relevant** (see `docs/open-decisions.md#d4` and the ADR in `docs/decisions/`)
- **D8** TRXFL without owner (point 2) - **relevant** (see `docs/open-decisions.md#d8` and the ADR in `docs/decisions/`)
- **D10** Threshold sensitivity (point 4) - **relevant** (see `docs/open-decisions.md#d10` and the ADR in `docs/decisions/`)
- **D11** "Batch/report" as a context? (point 6) - **relevant** (see `docs/open-decisions.md#d11` and the ADR in `docs/decisions/`)
- Other decisions (not flagged for this issue): D2, D3, D5, D6, D7, D9, D12, D13, D14, D15, D16, D17, D18.

## Worktree and labels
- Create your isolated worktree: `git worktree add ../wt/accounts-27 -b agent/accounts/27` (one worktree per agent and per issue; never share state between agents).
- Labels: `pending-golden`, `ctx:accounts`, `kind:golden`. `locked:<contract or table>` labels mean only one open issue may hold that lock at a time.

## Dependencies (must be `done` first)
- {{dep:accounts/01}} - Bootstrap the `accounts` module on the shared core
- {{dep:accounts/05}} - Golden fixtures for `accounts` (generated once from the COBOL)

## Status
Label `pending-golden` (states: `todo` / `in-progress` / `done`; special: `pending-golden`, `blocked`, `close-on-publish`).
