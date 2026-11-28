---
key: statements-consumers/07
title: Golden fixture for batch program `CBTRN01C` (pending-golden)
labels: pending-golden, ctx:statements-consumers, kind:golden
depends: statements-consumers/01, statements-consumers/02
order: 32
---
# Golden fixture for batch program `CBTRN01C` (pending-golden)

## Objective
Record, **once**, the legacy output of the batch program **`CBTRN01C`** as a golden fixture (stdout, return code, resulting dataset state, masked non-deterministic fields) so that the Java port is verified by execution compliance.

## Context
- Program: [`app/cbl/CBTRN01C.cbl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBTRN01C.cbl) (415 lines), context `statements-consumers`; JCL steps that run it: none (not executed by any JCL).
- Files read/written (SELECT/DD):
  - `DALYTRAN` (SEQUENTIAL, file `DALYTRAN-FILE`)
  - `CUSTFILE` (RANDOM, file `CUSTOMER-FILE`)
  - `XREFFILE` (RANDOM, file `XREF-FILE`)
  - `CARDFILE` (RANDOM, file `CARD-FILE`)
  - `ACCTFILE` (RANDOM, file `ACCOUNT-FILE`)
  - `TRANFILE` (RANDOM, file `TRANSACT-FILE`)
- Entities written: none.
- Golden status: **`pending-golden`** - the program is in no JCL, proc or scheduler (open point P6): it is not executed by the upstream repository, so no job-level input exists; it has not been run with GnuCOBOL.

### Non-deterministic parts (mask and assert separately)
- none detected by `analysis/nondeterminism.raw.tsv`

## Suggested steps
1. Configure `CBTRN01C` under `golden:` in `tools/legacy-analysis/configs/carddemo.yaml` (loader for each input file, `cobc -x -I app/cpy`, `DD_<NAME>` environment) or use `tools/bc-method/tools/gen_golden.sh`.
2. Run `python3 -m legacyscan golden --repo upstream --config tools/legacy-analysis/configs/carddemo.yaml --out contexts/statements-consumers/src/test/resources/golden` twice; the two outputs must be identical.
3. Commit `golden/CBTRN01C/` (inputs, `expected.stdout`, expected dataset dumps, `manifest.json` with SHA-256) and add it to `MANIFEST.sha256`.
4. If the program cannot be run, keep this issue `pending-golden` and write the reason in `golden/CBTRN01C/README.md`; never create a hand-written expected output.

## Acceptance criteria
- [ ] `sha256sum -c contexts/statements-consumers/src/test/resources/golden/MANIFEST.sha256` passes and lists `CBTRN01C`.
- [ ] Two consecutive generation runs give byte-identical fixtures (`diff -r`).
- [ ] Non-deterministic fields are listed in `manifest.json` with offset/length masks.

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
- Node `PGM:CBTRN01C` (batch, 415 lines, `app/cbl/CBTRN01C.cbl`) in `CTX:statements-consumers` (rule `R8x`).
- Edge `CALL`: `PGM:CBTRN01C` -> `PGM:CEE3ABD` (`external`, line 473).
- Edge `DATA-R`: `PGM:CBTRN01C` -> `ENT:ACCTDATA` (owner `accounts`; **cross-context**).
- Edge `DATA-R`: `PGM:CBTRN01C` -> `ENT:CARDDATA` (owner `cards`; **cross-context**).
- Edge `DATA-R`: `PGM:CBTRN01C` -> `ENT:CARDXREF` (owner `transactions`; **cross-context**).
- Edge `DATA-R`: `PGM:CBTRN01C` -> `ENT:CUSTDATA` (owner `accounts`; **cross-context**).
- Edge `DATA-R`: `PGM:CBTRN01C` -> `ENT:TRANSACT` (owner `transactions`; **cross-context**).
  - evidence `DATA-R` cross-context-consumers->ACCTDATA: `app/cbl/CBTRN01C.cbl:243`
  - evidence `DATA-R` cross-context-consumers->CARDDATA: `app/cbl/CBTRN01C.cbl:309`
  - evidence `DATA-R` cross-context-consumers->TRANSACT: `app/cbl/CBTRN01C.cbl:229`
  - evidence `DATA-R` cross-context-consumers->ACCTDATA: `app/cbl/CBTRN01C.cbl:273`
  - evidence `DATA-R` cross-context-consumers->TRANSACT: `app/cbl/CBTRN01C.cbl:345`
- Edge `COPY`: `PGM:CBTRN01C` -> `CPY:CVACT01Y` (class `kernel`, line 119).
- Edge `COPY`: `PGM:CBTRN01C` -> `CPY:CVACT02Y` (class `kernel`, line 114).
- Edge `COPY`: `PGM:CBTRN01C` -> `CPY:CVACT03Y` (class `kernel`, line 109).
- Edge `COPY`: `PGM:CBTRN01C` -> `CPY:CVCUS01Y` (class `kernel`, line 104).
- Edge `COPY`: `PGM:CBTRN01C` -> `CPY:CVTRA05Y` (class `kernel`, line 124).
- Edge `COPY`: `PGM:CBTRN01C` -> `CPY:CVTRA06Y` (class `boundary`, line 99).

## Cut rules applied
Rule ids are those of `docs/bounded-context-method.md` §2.2 (evidence per program in `analysis/partition-report.md`):
- `R14` - Cross-context read: edge DATA-R.

## Acceptance (execution compliance)
- **Acceptance command:** `acceptance/run-all.sh --issue statements-consumers/07` (from the repository root; the issue is `done` only when it exits 0).
- Execution compliance = the Java system must reproduce, for the same inputs, what the legacy COBOL produced: (a) program output / screens, (b) resulting state of the data entities, (c) MQ messages put on the queues. The oracle is the golden recorded from the legacy program (GnuCOBOL for batch), never a hand-written expectation.
- Oracle class **B - golden to be recorded** from the COBOL with GnuCOBOL: golden issue `statements-consumers/07` produces `contexts/statements-consumers/src/test/resources/golden/CBTRN01C/` once (infrastructure: `statements-consumers/02`); do not regenerate afterwards.
- Characterization command: `acceptance/run-all.sh --issue statements-consumers/07`; expected result: Java output (files/records written, return code) equals the golden record by record, non-deterministic fields masked and asserted separately; data state: no entity written (read-only).

## Acceptance

- Test id: `statements-consumers/07` (type `golden-batch`, status `pending-golden`)
- Command: `acceptance/run-all.sh --issue statements-consumers/07`
- Oracle: `none yet`
- Note: not generated yet (D4): reads DALYTRAN/CUSTFILE/XREFFILE/CARDFILE/ACCTFILE/TRANFILE; feasible with the existing loaders.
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
- Create your isolated worktree: `git worktree add ../wt/statements-consumers-07 -b agent/statements-consumers/07` (one worktree per agent and per issue; never share state between agents).
- Labels: `pending-golden`, `ctx:statements-consumers`, `kind:golden`. `locked:<contract or table>` labels mean only one open issue may hold that lock at a time.

## Dependencies (must be `done` first)
- {{dep:statements-consumers/01}} - Bootstrap the `statements-consumers` module on the shared core
- {{dep:statements-consumers/02}} - Golden fixtures for `statements-consumers` (generated once from the COBOL)

## Status
Label `pending-golden` (states: `todo` / `in-progress` / `done`; special: `pending-golden`, `blocked`, `close-on-publish`).
