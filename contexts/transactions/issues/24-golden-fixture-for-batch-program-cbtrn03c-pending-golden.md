---
key: transactions/24
title: Golden fixture for batch program `CBTRN03C` (pending-golden)
labels: pending-golden, ctx:transactions, kind:golden
depends: transactions/01, transactions/07
order: 43
---
# Golden fixture for batch program `CBTRN03C` (pending-golden)

## Objective
Record, **once**, the legacy output of the batch program **`CBTRN03C`** as a golden fixture (stdout, return code, resulting dataset state, masked non-deterministic fields) so that the Java port is verified by execution compliance.

## Context
- Program: [`app/cbl/CBTRN03C.cbl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBTRN03C.cbl) (596 lines), context `transactions`; JCL steps that run it: [`app/jcl/TRANREPT.jcl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/jcl/TRANREPT.jcl) (`TRANREPT/STEP10R`), [`app/proc/TRANREPT.prc`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/proc/TRANREPT.prc) (`TRANREPT(proc)/STEP10R`).
- Files read/written (SELECT/DD):
  - `TRANFILE` (None, file `TRANSACT-FILE`)
  - `CARDXREF` (RANDOM, file `XREF-FILE`)
  - `TRANTYPE` (RANDOM, file `TRANTYPE-FILE`)
  - `TRANCATG` (RANDOM, file `TRANCATG-FILE`)
  - `TRANREPT` (None, file `REPORT-FILE`)
  - `DATEPARM` (None, file `DATE-PARMS-FILE`)
- Entities written: none.
- Golden status: **`pending-golden`** - the program has not been executed with GnuCOBOL in the analysis (`docs/bounded-context-method.md` §6.0 lists it as *not run*); the loader for its input datasets and any `CEE3ABD`/vendor stubs must be written first.

### Non-deterministic parts (mask and assert separately)
- `N4-sequenza-id` at [`app/cbl/CBTRN03C.cbl:299`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBTRN03C.cbl#L299): `ADD 1 TO WS-LINE-COUNTER`
- `N4-sequenza-id` at [`app/cbl/CBTRN03C.cbl:302`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBTRN03C.cbl#L302): `ADD 1 TO WS-LINE-COUNTER`
- `N4-sequenza-id` at [`app/cbl/CBTRN03C.cbl:311`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBTRN03C.cbl#L311): `ADD 1 TO WS-LINE-COUNTER`
- `N4-sequenza-id` at [`app/cbl/CBTRN03C.cbl:314`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBTRN03C.cbl#L314): `ADD 1 TO WS-LINE-COUNTER`
- `N4-sequenza-id` at [`app/cbl/CBTRN03C.cbl:327`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBTRN03C.cbl#L327): `ADD 1 TO WS-LINE-COUNTER`
- `N4-sequenza-id` at [`app/cbl/CBTRN03C.cbl:331`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBTRN03C.cbl#L331): `ADD 1 TO WS-LINE-COUNTER`
- `N4-sequenza-id` at [`app/cbl/CBTRN03C.cbl:335`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBTRN03C.cbl#L335): `ADD 1 TO WS-LINE-COUNTER`
- `N4-sequenza-id` at [`app/cbl/CBTRN03C.cbl:339`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBTRN03C.cbl#L339): `ADD 1 TO WS-LINE-COUNTER`
- `N4-sequenza-id` at [`app/cbl/CBTRN03C.cbl:373`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBTRN03C.cbl#L373): `ADD 1 TO WS-LINE-COUNTER`

## Suggested steps
1. Configure `CBTRN03C` under `golden:` in `tools/legacy-analysis/configs/carddemo.yaml` (loader for each input file, `cobc -x -I app/cpy`, `DD_<NAME>` environment) or use `tools/bc-method/tools/gen_golden.sh`.
2. Run `python3 -m legacyscan golden --repo upstream --config tools/legacy-analysis/configs/carddemo.yaml --out contexts/transactions/src/test/resources/golden` twice; the two outputs must be identical.
3. Commit `golden/CBTRN03C/` (inputs, `expected.stdout`, expected dataset dumps, `manifest.json` with SHA-256) and add it to `MANIFEST.sha256`.
4. If the program cannot be run, keep this issue `pending-golden` and write the reason in `golden/CBTRN03C/README.md`; never create a hand-written expected output.

## Acceptance criteria
- [ ] `sha256sum -c contexts/transactions/src/test/resources/golden/MANIFEST.sha256` passes and lists `CBTRN03C`.
- [ ] Two consecutive generation runs give byte-identical fixtures (`diff -r`).
- [ ] Non-deterministic fields are listed in `manifest.json` with offset/length masks.

### How to work on this issue (self-contained)
- Repository: `ltoscano/carddemo-migrazione-java`. Java module of this context: `contexts/transactions/` (Maven, Java 21, Spring Boot 3.5.16). Run all commands from that directory unless stated otherwise.
- Upstream legacy source is **not** vendored here. Obtain it with: `git clone https://github.com/aws-samples/aws-mainframe-modernization-carddemo.git upstream && git -C upstream checkout 59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e` (Apache-2.0). All `path:line` references below are relative to that checkout and are linked to the exact commit.
- Analysis tooling (read-only, deterministic): `tools/legacy-analysis/` (README there). Pre-computed outputs: `analysis/` (`deps.json`, `partition.json`, `test-groups.json`, `nondeterminism.json`).
- Rules for every issue: amounts are `BigDecimal` (never `double`/`float`); keep the COBOL behaviour, do not invent idempotency or validations; stay inside the files named in this issue; if the COBOL contradicts a contract written here, stop and comment on the issue instead of guessing.
- Status label: this issue carries `todo`. Replace it with `in-progress` when you start and `done` when all acceptance criteria pass.

## Bounded context reference
- Context: `transactions` (anchor entity `TRANSACT`), definition file [`contexts/transactions/context.yaml`](../context.yaml)
- Context hash (sha256 of `transactions` in `analysis/partition.json`, canonical JSON, reproduce with `python3 scripts/context_hash.py transactions`): `26a576d1aa307bb8b147a1914a5fea8e8d67db8091ba4934a16da57be0e51d6e`
- `analysis/partition.json` sha256 `54b42fa669bbccc1c49a14fd2512dc87a91c28360e19d9303a4a2971ef70cb47`; `analysis/deps.json` sha256 `2ae1832e0fb86ebc6bd44deaccf61e76027ec347ba6ad1761812f17b8348f946`; `analysis/test-groups.json` sha256 `1de48d339f225374ffe8fe2f503472ecb74f8e916fd16c0b29f59e23771424f0`
- Owned entities: `CARDXREF`, `TCATBALF`, `TRANCATG`, `TRANSACT`, `TRANTYPE`; programs in the context: `CBACT03C`, `CBTRN02C`, `CBTRN03C`, `COBIL00C`, `CORPT00C`, `COTRN00C`, `COTRN01C`, `COTRN02C`.

## Dependency-graph nodes and edges
Node ids: `CTX:` context, `PGM:` program, `ENT:` data entity, `CPY:` copybook, `TRN:` CICS transaction, `JOB:` JCL job/step. Edge kinds follow the method document (`CALL`, `XCTL`, `LINK`, `DATA-R`, `DATA-W`, `COPY`, `EXEC`). Source: `analysis/deps.json`, `analysis/partition.json`.
- Node `PGM:CBTRN03C` (batch, 596 lines, `app/cbl/CBTRN03C.cbl`) in `CTX:transactions` (rule `R8`).
- Edge `CALL`: `PGM:CBTRN03C` -> `PGM:CEE3ABD` (`external`, line 630).
- Edge `DATA-R`: `PGM:CBTRN03C` -> `ENT:CARDXREF` (owner `transactions`).
- Edge `DATA-R`: `PGM:CBTRN03C` -> `ENT:TRANCATG` (owner `transactions`).
- Edge `DATA-R`: `PGM:CBTRN03C` -> `ENT:TRANTYPE` (owner `transactions`).
- Edge `COPY`: `PGM:CBTRN03C` -> `CPY:CVACT03Y` (class `kernel`, line 98).
- Edge `COPY`: `PGM:CBTRN03C` -> `CPY:CVTRA03Y` (class `private`, line 103).
- Edge `COPY`: `PGM:CBTRN03C` -> `CPY:CVTRA04Y` (class `private`, line 108).
- Edge `COPY`: `PGM:CBTRN03C` -> `CPY:CVTRA05Y` (class `kernel`, line 93).
- Edge `COPY`: `PGM:CBTRN03C` -> `CPY:CVTRA07Y` (class `private`, line 113).
- Edge `EXEC`: `JOB:TRANREPT/STEP10R` (`app/jcl/TRANREPT.jcl`) -> `PGM:CBTRN03C`.
- Edge `EXEC`: `JOB:TRANREPT(proc)/STEP10R` (`app/proc/TRANREPT.prc`) -> `PGM:CBTRN03C`.

## Cut rules applied
Rule ids are those of `docs/bounded-context-method.md` §2.2 (evidence per program in `analysis/partition-report.md`):
- `R8` - Online/batch program without owned-entity writes follows the entity bound to the domain copybooks it uses.
- `R6` - Read-only online program (or entity without writer) follows the largest number of distinct entities read.
- `R6b` - Reference entity follows the context that reads it most (tie-break: lower id).
- `R2` - Entity group: entities written by the same online program, which is the only online writer of at least one, belong to the same group (transitive closure).
- `R4` - Owner of an entity = the context of the group that contains it (only entities with an online writer).

## Acceptance (execution compliance)
- **Acceptance command:** `acceptance/run-all.sh --issue transactions/24` (from the repository root; the issue is `done` only when it exits 0).
- Execution compliance = the Java system must reproduce, for the same inputs, what the legacy COBOL produced: (a) program output / screens, (b) resulting state of the data entities, (c) MQ messages put on the queues. The oracle is the golden recorded from the legacy program (GnuCOBOL for batch), never a hand-written expectation.
- Oracle class **B - golden to be recorded** from the COBOL with GnuCOBOL: golden issue `transactions/24` produces `contexts/transactions/src/test/resources/golden/CBTRN03C/` once (infrastructure: `transactions/07`); do not regenerate afterwards.
- Characterization command: `acceptance/run-all.sh --issue transactions/24`; expected result: Java output (files/records written, return code) equals the golden record by record, non-deterministic fields masked and asserted separately; data state: no entity written (read-only).

## Acceptance

- Test id: `transactions/24` (type `golden-batch`, status `pending-golden`)
- Command: `acceptance/run-all.sh --issue transactions/24`
- Oracle: `none yet`
- Note: needs the TRANREPT SORT/INCLUDE step (date filter on TRAN-PROC-TS) emulated and a DATEPARM file (D4).
- Done when the command exits 0 with result `PASS`; `PENDING`/`BLOCKED` results always exit non-zero.

(Snippet generated by `acceptance/tools/build_manifest.py` from `acceptance/issue-links.json`.)

## Required reading
Read these before writing code (paths relative to the repository root):
- `docs/migration-plan.md` - overall plan, target architecture, issue order (rule: every issue is verified by its characterization test, see `acceptance/README.md`).
- `docs/bounded-context-method.md` - §6.3 Golden fixtures; §6.4 non-deterministic parts and masks.
- `contexts/transactions/context.yaml` and `contexts/transactions/README.md` - this context's definition and minimal contract.
- `docs/inconsistencies.md` - register of legacy inconsistencies (do not replicate silently): INC-NAM-05 — Same VSAM files with different DD names across programs.
- `docs/open-decisions.md` - decisions D1-D18 (see next section).
- `acceptance/README.md` - how the acceptance apparatus (execution compliance) works.

## Open decisions
Decisions recorded in `docs/open-decisions.md`. All of them are decided; those marked **relevant** change how this issue is implemented and must be respected. Where a decision is not yet applied to `analysis/partition.json` (D1/R16, D6), follow the official partition and the contract stated in the decision, and comment on the issue if they conflict.
- **D4** Missing goldens for the batch programs that write (point 12) - **relevant** (see `docs/open-decisions.md#d4` and the ADR in `docs/decisions/`)
- **D11** "Batch/report" as a context? (point 6) - **relevant** (see `docs/open-decisions.md#d11` and the ADR in `docs/decisions/`)
- Other decisions (not flagged for this issue): D1, D2, D3, D5, D6, D7, D8, D9, D10, D12, D13, D14, D15, D16, D17, D18.

## Worktree and labels
- Create your isolated worktree: `git worktree add ../wt/transactions-24 -b agent/transactions/24` (one worktree per agent and per issue; never share state between agents).
- Labels: `pending-golden`, `ctx:transactions`, `kind:golden`. `locked:<contract or table>` labels mean only one open issue may hold that lock at a time.

## Dependencies (must be `done` first)
- {{dep:transactions/01}} - Bootstrap the `transactions` module on the shared core
- {{dep:transactions/07}} - Golden fixtures for `transactions` (generated once from the COBOL)

## Status
Label `pending-golden` (states: `todo` / `in-progress` / `done`; special: `pending-golden`, `blocked`, `close-on-publish`).
