---
key: branch-migration/13
title: Golden fixture for batch program `CBIMPORT` (pending-golden)
labels: pending-golden, ctx:branch-migration, kind:golden
depends: branch-migration/01, branch-migration/03
order: 18
---
# Golden fixture for batch program `CBIMPORT` (pending-golden)

## Objective
Record, **once**, the legacy output of the batch program **`CBIMPORT`** as a golden fixture (stdout, return code, resulting dataset state, masked non-deterministic fields) so that the Java port is verified by execution compliance.

## Context
- Program: [`app/cbl/CBIMPORT.cbl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBIMPORT.cbl) (381 lines), context `branch-migration`; JCL steps that run it: [`app/jcl/CBIMPORT.jcl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/jcl/CBIMPORT.jcl) (`CBIMPORT/STEP01`).
- Files read/written (SELECT/DD):
  - `EXPFILE` (SEQUENTIAL, file `EXPORT-INPUT`)
  - `CUSTOUT` (SEQUENTIAL, file `CUSTOMER-OUTPUT`)
  - `ACCTOUT` (SEQUENTIAL, file `ACCOUNT-OUTPUT`)
  - `XREFOUT` (SEQUENTIAL, file `XREF-OUTPUT`)
  - `TRNXOUT` (SEQUENTIAL, file `TRANSACTION-OUTPUT`)
  - `CARDOUT` (SEQUENTIAL, file `CARD-OUTPUT`)
  - `ERROUT` (SEQUENTIAL, file `ERROR-OUTPUT`)
- Entities written: none.
- Golden status: **`pending-golden`** - the program has not been executed with GnuCOBOL in the analysis (`docs/bounded-context-method.md` §6.0 lists it as *not run*); the loader for its input datasets and any `CEE3ABD`/vendor stubs must be written first.

### Non-deterministic parts (mask and assert separately)
- `N1-clock-funzione` at [`app/cbl/CBIMPORT.cbl:178`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBIMPORT.cbl#L178): `MOVE FUNCTION CURRENT-DATE(1:4) TO WS-IMPORT-DATE(1:4)`
- `N1-clock-funzione` at [`app/cbl/CBIMPORT.cbl:180`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBIMPORT.cbl#L180): `MOVE FUNCTION CURRENT-DATE(5:2) TO WS-IMPORT-DATE(6:2)`
- `N1-clock-funzione` at [`app/cbl/CBIMPORT.cbl:182`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBIMPORT.cbl#L182): `MOVE FUNCTION CURRENT-DATE(7:2) TO WS-IMPORT-DATE(9:2)`
- `N1-clock-funzione` at [`app/cbl/CBIMPORT.cbl:184`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBIMPORT.cbl#L184): `MOVE FUNCTION CURRENT-DATE(9:2) TO WS-IMPORT-TIME(1:2)`
- `N1-clock-funzione` at [`app/cbl/CBIMPORT.cbl:186`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBIMPORT.cbl#L186): `MOVE FUNCTION CURRENT-DATE(11:2) TO WS-IMPORT-TIME(4:2)`
- `N1-clock-funzione` at [`app/cbl/CBIMPORT.cbl:188`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBIMPORT.cbl#L188): `MOVE FUNCTION CURRENT-DATE(13:2) TO WS-IMPORT-TIME(7:2)`
- `N1-clock-funzione` at [`app/cbl/CBIMPORT.cbl:429`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBIMPORT.cbl#L429): `MOVE FUNCTION CURRENT-DATE TO ERR-TIMESTAMP`
- `N4-sequenza-id` at [`app/cbl/CBIMPORT.cbl:349`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBIMPORT.cbl#L349): `ADD 1 TO WS-ACCOUNT-RECORDS-IMPORTED.`
- `N4-sequenza-id` at [`app/cbl/CBIMPORT.cbl:427`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBIMPORT.cbl#L427): `ADD 1 TO WS-UNKNOWN-RECORD-TYPE-COUNT`
- `N5-timestamp-field` at [`app/cbl/CBIMPORT.cbl:388`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBIMPORT.cbl#L388): `MOVE EXP-TRAN-ORIG-TS TO TRAN-ORIG-TS`
- `N5-timestamp-field` at [`app/cbl/CBIMPORT.cbl:389`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBIMPORT.cbl#L389): `MOVE EXP-TRAN-PROC-TS TO TRAN-PROC-TS`

## Suggested steps
1. Configure `CBIMPORT` under `golden:` in `tools/legacy-analysis/configs/carddemo.yaml` (loader for each input file, `cobc -x -I app/cpy`, `DD_<NAME>` environment) or use `tools/bc-method/tools/gen_golden.sh`.
2. Run `python3 -m legacyscan golden --repo upstream --config tools/legacy-analysis/configs/carddemo.yaml --out contexts/branch-migration/src/test/resources/golden` twice; the two outputs must be identical.
3. Commit `golden/CBIMPORT/` (inputs, `expected.stdout`, expected dataset dumps, `manifest.json` with SHA-256) and add it to `MANIFEST.sha256`.
4. If the program cannot be run, keep this issue `pending-golden` and write the reason in `golden/CBIMPORT/README.md`; never create a hand-written expected output.

## Acceptance criteria
- [ ] `sha256sum -c contexts/branch-migration/src/test/resources/golden/MANIFEST.sha256` passes and lists `CBIMPORT`.
- [ ] Two consecutive generation runs give byte-identical fixtures (`diff -r`).
- [ ] Non-deterministic fields are listed in `manifest.json` with offset/length masks.

### How to work on this issue (self-contained)
- Repository: `ltoscano/carddemo-migrazione-java`. Java module of this context: `contexts/branch-migration/` (Maven, Java 21, Spring Boot 3.5.16). Run all commands from that directory unless stated otherwise.
- Upstream legacy source is **not** vendored here. Obtain it with: `git clone https://github.com/aws-samples/aws-mainframe-modernization-carddemo.git upstream && git -C upstream checkout 59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e` (Apache-2.0). All `path:line` references below are relative to that checkout and are linked to the exact commit.
- Analysis tooling (read-only, deterministic): `tools/legacy-analysis/` (README there). Pre-computed outputs: `analysis/` (`deps.json`, `partition.json`, `test-groups.json`, `nondeterminism.json`).
- Rules for every issue: amounts are `BigDecimal` (never `double`/`float`); keep the COBOL behaviour, do not invent idempotency or validations; stay inside the files named in this issue; if the COBOL contradicts a contract written here, stop and comment on the issue instead of guessing.
- Status label: this issue carries `todo`. Replace it with `in-progress` when you start and `done` when all acceptance criteria pass.

## Bounded context reference
- Context: `branch-migration` (anchor entity `EXPORT`), definition file [`contexts/branch-migration/context.yaml`](../context.yaml)
- Context hash (sha256 of `branch-migration` in `analysis/partition.json`, canonical JSON, reproduce with `python3 scripts/context_hash.py branch-migration`): `c07a914e4539a1ec30e1bc8f0fe91dda388063f0ab66654c12689d1678a2e2f1`
- `analysis/partition.json` sha256 `54b42fa669bbccc1c49a14fd2512dc87a91c28360e19d9303a4a2971ef70cb47`; `analysis/deps.json` sha256 `2ae1832e0fb86ebc6bd44deaccf61e76027ec347ba6ad1761812f17b8348f946`; `analysis/test-groups.json` sha256 `1de48d339f225374ffe8fe2f503472ecb74f8e916fd16c0b29f59e23771424f0`
- Owned entities: `EXPORT`; programs in the context: `CBEXPORT`, `CBIMPORT`.

## Dependency-graph nodes and edges
Node ids: `CTX:` context, `PGM:` program, `ENT:` data entity, `CPY:` copybook, `TRN:` CICS transaction, `JOB:` JCL job/step. Edge kinds follow the method document (`CALL`, `XCTL`, `LINK`, `DATA-R`, `DATA-W`, `COPY`, `EXEC`). Source: `analysis/deps.json`, `analysis/partition.json`.
- Node `PGM:CBIMPORT` (batch, 381 lines, `app/cbl/CBIMPORT.cbl`) in `CTX:branch-migration` (rule `R8`).
- Edge `CALL`: `PGM:CBIMPORT` -> `PGM:CEE3ABD` (`external`, line 484).
- Edge `DATA-R`: `PGM:CBIMPORT` -> `ENT:EXPORT` (owner `branch-migration`).
- Edge `COPY`: `PGM:CBIMPORT` -> `CPY:CVACT01Y` (class `kernel`, line 89).
- Edge `COPY`: `PGM:CBIMPORT` -> `CPY:CVACT02Y` (class `kernel`, line 104).
- Edge `COPY`: `PGM:CBIMPORT` -> `CPY:CVACT03Y` (class `kernel`, line 94).
- Edge `COPY`: `PGM:CBIMPORT` -> `CPY:CVCUS01Y` (class `kernel`, line 84).
- Edge `COPY`: `PGM:CBIMPORT` -> `CPY:CVEXPORT` (class `private`, line 113).
- Edge `COPY`: `PGM:CBIMPORT` -> `CPY:CVTRA05Y` (class `kernel`, line 99).
- Edge `EXEC`: `JOB:CBIMPORT/STEP01` (`app/jcl/CBIMPORT.jcl`) -> `PGM:CBIMPORT`.

## Cut rules applied
Rule ids are those of `docs/bounded-context-method.md` §2.2 (evidence per program in `analysis/partition-report.md`):
- `R8` - Online/batch program without owned-entity writes follows the entity bound to the domain copybooks it uses.
- `R2` - Entity group: entities written by the same online program, which is the only online writer of at least one, belong to the same group (transitive closure).
- `R4` - Owner of an entity = the context of the group that contains it (only entities with an online writer).

## Acceptance (execution compliance)
- **Acceptance command:** `acceptance/run-all.sh --issue branch-migration/13` (from the repository root; the issue is `done` only when it exits 0).
- Execution compliance = the Java system must reproduce, for the same inputs, what the legacy COBOL produced: (a) program output / screens, (b) resulting state of the data entities, (c) MQ messages put on the queues. The oracle is the golden recorded from the legacy program (GnuCOBOL for batch), never a hand-written expectation.
- Oracle class **B - golden to be recorded** from the COBOL with GnuCOBOL: golden issue `branch-migration/13` produces `contexts/branch-migration/src/test/resources/golden/CBIMPORT/` once (infrastructure: `branch-migration/03`); do not regenerate afterwards.
- Characterization command: `acceptance/run-all.sh --issue branch-migration/13`; expected result: Java output (files/records written, return code) equals the golden record by record, non-deterministic fields masked and asserted separately; data state: no entity written (read-only).

## Acceptance

- Test id: `branch-migration/13` (type `golden-batch`, status `pending-golden`)
- Command: `acceptance/run-all.sh --issue branch-migration/13`
- Oracle: `none yet`
- Note: needs an EXPORT file produced by CBEXPORT (D4).
- Done when the command exits 0 with result `PASS`; `PENDING`/`BLOCKED` results always exit non-zero.

(Snippet generated by `acceptance/tools/build_manifest.py` from `acceptance/issue-links.json`.)

## Required reading
Read these before writing code (paths relative to the repository root):
- `docs/migration-plan.md` - overall plan, target architecture, issue order (rule: every issue is verified by its characterization test, see `acceptance/README.md`).
- `docs/bounded-context-method.md` - §6.3 Golden fixtures; §6.4 non-deterministic parts and masks.
- `contexts/branch-migration/context.yaml` and `contexts/branch-migration/README.md` - this context's definition and minimal contract.
- `docs/inconsistencies.md` - register of legacy inconsistencies (do not replicate silently): INC-DOC-06 — Twenty JCL not cited in the README; INC-DEP-02 — CBIMPORT.jcl does not define the DD CARDOUT used by the program.
- `docs/open-decisions.md` - decisions D1-D18 (see next section).
- `acceptance/README.md` - how the acceptance apparatus (execution compliance) works.

## Open decisions
Decisions recorded in `docs/open-decisions.md`. All of them are decided; those marked **relevant** change how this issue is implemented and must be respected. Where a decision is not yet applied to `analysis/partition.json` (D1/R16, D6), follow the official partition and the contract stated in the decision, and comment on the issue if they conflict.
- **D4** Missing goldens for the batch programs that write (point 12) - **relevant** (see `docs/open-decisions.md#d4` and the ADR in `docs/decisions/`)
- **D11** "Batch/report" as a context? (point 6) - **relevant** (see `docs/open-decisions.md#d11` and the ADR in `docs/decisions/`)
- Other decisions (not flagged for this issue): D1, D2, D3, D5, D6, D7, D8, D9, D10, D12, D13, D14, D15, D16, D17, D18.

## Worktree and labels
- Create your isolated worktree: `git worktree add ../wt/branch-migration-13 -b agent/branch-migration/13` (one worktree per agent and per issue; never share state between agents).
- Labels: `pending-golden`, `ctx:branch-migration`, `kind:golden`. `locked:<contract or table>` labels mean only one open issue may hold that lock at a time.

## Dependencies (must be `done` first)
- {{dep:branch-migration/01}} - Bootstrap the `branch-migration` module on the shared core
- {{dep:branch-migration/03}} - Golden fixtures for `branch-migration` (generated once from the COBOL)

## Status
Label `pending-golden` (states: `todo` / `in-progress` / `done`; special: `pending-golden`, `blocked`, `close-on-publish`).
