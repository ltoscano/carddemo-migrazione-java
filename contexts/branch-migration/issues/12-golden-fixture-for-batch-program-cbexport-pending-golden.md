---
key: branch-migration/12
title: Golden fixture for batch program `CBEXPORT` (pending-golden)
labels: pending-golden, ctx:branch-migration, kind:golden
depends: branch-migration/01, branch-migration/03, branch-migration/02
order: 17
---
# Golden fixture for batch program `CBEXPORT` (pending-golden)

## Objective
Record, **once**, the legacy output of the batch program **`CBEXPORT`** as a golden fixture (stdout, return code, resulting dataset state, masked non-deterministic fields) so that the Java port is verified by execution compliance.

## Context
- Program: [`app/cbl/CBEXPORT.cbl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBEXPORT.cbl) (458 lines), context `branch-migration`; JCL steps that run it: [`app/jcl/CBEXPORT.jcl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/jcl/CBEXPORT.jcl) (`CBEXPORT/STEP02`).
- Files read/written (SELECT/DD):
  - `CUSTFILE` (SEQUENTIAL, file `CUSTOMER-INPUT`)
  - `ACCTFILE` (SEQUENTIAL, file `ACCOUNT-INPUT`)
  - `XREFFILE` (SEQUENTIAL, file `XREF-INPUT`)
  - `TRANSACT` (SEQUENTIAL, file `TRANSACTION-INPUT`)
  - `CARDFILE` (SEQUENTIAL, file `CARD-INPUT`)
  - `EXPFILE` (SEQUENTIAL, file `EXPORT-OUTPUT`)
- Entities written: `EXPORT`.
- Golden status: **`pending-golden`** - the program has not been executed with GnuCOBOL in the analysis (`docs/bounded-context-method.md` §6.0 lists it as *not run*); the loader for its input datasets and any `CEE3ABD`/vendor stubs must be written first.

### Non-deterministic parts (mask and assert separately)
- `N1-clock-accept` at [`app/cbl/CBEXPORT.cbl:175`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBEXPORT.cbl#L175): `ACCEPT WS-CURRENT-DATE FROM DATE YYYYMMDD`
- `N1-clock-accept` at [`app/cbl/CBEXPORT.cbl:176`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBEXPORT.cbl#L176): `ACCEPT WS-CURRENT-TIME FROM TIME`
- `N4-sequenza-id` at [`app/cbl/CBEXPORT.cbl:276`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBEXPORT.cbl#L276): `ADD 1 TO WS-SEQUENCE-COUNTER`
- `N4-sequenza-id` at [`app/cbl/CBEXPORT.cbl:345`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBEXPORT.cbl#L345): `ADD 1 TO WS-SEQUENCE-COUNTER`
- `N4-sequenza-id` at [`app/cbl/CBEXPORT.cbl:372`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBEXPORT.cbl#L372): `ADD 1 TO WS-ACCOUNT-RECORDS-EXPORTED`
- `N4-sequenza-id` at [`app/cbl/CBEXPORT.cbl:409`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBEXPORT.cbl#L409): `ADD 1 TO WS-SEQUENCE-COUNTER`
- `N4-sequenza-id` at [`app/cbl/CBEXPORT.cbl:464`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBEXPORT.cbl#L464): `ADD 1 TO WS-SEQUENCE-COUNTER`
- `N4-sequenza-id` at [`app/cbl/CBEXPORT.cbl:529`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBEXPORT.cbl#L529): `ADD 1 TO WS-SEQUENCE-COUNTER`
- `N5-timestamp-field` at [`app/cbl/CBEXPORT.cbl:275`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBEXPORT.cbl#L275): `MOVE WS-FORMATTED-TIMESTAMP TO EXPORT-TIMESTAMP`
- `N5-timestamp-field` at [`app/cbl/CBEXPORT.cbl:344`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBEXPORT.cbl#L344): `MOVE WS-FORMATTED-TIMESTAMP TO EXPORT-TIMESTAMP`
- `N5-timestamp-field` at [`app/cbl/CBEXPORT.cbl:408`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBEXPORT.cbl#L408): `MOVE WS-FORMATTED-TIMESTAMP TO EXPORT-TIMESTAMP`
- `N5-timestamp-field` at [`app/cbl/CBEXPORT.cbl:463`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBEXPORT.cbl#L463): `MOVE WS-FORMATTED-TIMESTAMP TO EXPORT-TIMESTAMP`

## Suggested steps
1. Configure `CBEXPORT` under `golden:` in `tools/legacy-analysis/configs/carddemo.yaml` (loader for each input file, `cobc -x -I app/cpy`, `DD_<NAME>` environment) or use `tools/bc-method/tools/gen_golden.sh`.
2. Run `python3 -m legacyscan golden --repo upstream --config tools/legacy-analysis/configs/carddemo.yaml --out contexts/branch-migration/src/test/resources/golden` twice; the two outputs must be identical.
3. Commit `golden/CBEXPORT/` (inputs, `expected.stdout`, expected dataset dumps, `manifest.json` with SHA-256) and add it to `MANIFEST.sha256`.
4. If the program cannot be run, keep this issue `pending-golden` and write the reason in `golden/CBEXPORT/README.md`; never create a hand-written expected output.

## Acceptance criteria
- [ ] `sha256sum -c contexts/branch-migration/src/test/resources/golden/MANIFEST.sha256` passes and lists `CBEXPORT`.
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
- Node `PGM:CBEXPORT` (batch, 458 lines, `app/cbl/CBEXPORT.cbl`) in `CTX:branch-migration` (rule `R5`).
- Edge `CALL`: `PGM:CBEXPORT` -> `PGM:CEE3ABD` (`external`, line 579).
- Edge `DATA-R`: `PGM:CBEXPORT` -> `ENT:ACCTDATA` (owner `accounts`; **cross-context**).
- Edge `DATA-R`: `PGM:CBEXPORT` -> `ENT:CARDDATA` (owner `cards`; **cross-context**).
- Edge `DATA-R`: `PGM:CBEXPORT` -> `ENT:CARDXREF` (owner `transactions`; **cross-context**).
- Edge `DATA-R`: `PGM:CBEXPORT` -> `ENT:CUSTDATA` (owner `accounts`; **cross-context**).
- Edge `DATA-W`: `PGM:CBEXPORT` -> `ENT:EXPORT` (owner `branch-migration`).
- Edge `DATA-R`: `PGM:CBEXPORT` -> `ENT:TRANSACT` (owner `transactions`; **cross-context**).
  - evidence `DATA-R` EXPORT->ACCTDATA: `app/cbl/CBEXPORT.cbl:329`
  - evidence `DATA-R` EXPORT->CARDDATA: `app/cbl/CBEXPORT.cbl:513`
  - evidence `DATA-R` EXPORT->TRANSACT: `app/cbl/CBEXPORT.cbl:393`
  - evidence `DATA-R` EXPORT->ACCTDATA: `app/cbl/CBEXPORT.cbl:260`
  - evidence `DATA-R` EXPORT->TRANSACT: `app/cbl/CBEXPORT.cbl:448`
- Edge `COPY`: `PGM:CBEXPORT` -> `CPY:CVACT01Y` (class `kernel`, line 78).
- Edge `COPY`: `PGM:CBEXPORT` -> `CPY:CVACT02Y` (class `kernel`, line 87).
- Edge `COPY`: `PGM:CBEXPORT` -> `CPY:CVACT03Y` (class `kernel`, line 81).
- Edge `COPY`: `PGM:CBEXPORT` -> `CPY:CVCUS01Y` (class `kernel`, line 75).
- Edge `COPY`: `PGM:CBEXPORT` -> `CPY:CVEXPORT` (class `private`, line 96).
- Edge `COPY`: `PGM:CBEXPORT` -> `CPY:CVTRA05Y` (class `kernel`, line 84).
- Edge `EXEC`: `JOB:CBEXPORT/STEP02` (`app/jcl/CBEXPORT.jcl`) -> `PGM:CBEXPORT`.

## Cut rules applied
Rule ids are those of `docs/bounded-context-method.md` §2.2 (evidence per program in `analysis/partition-report.md`):
- `R5` - Online program writing entities of one group belongs to that context.
- `R2` - Entity group: entities written by the same online program, which is the only online writer of at least one, belong to the same group (transitive closure).
- `R4` - Owner of an entity = the context of the group that contains it (only entities with an online writer).
- `R14` - Cross-context read: edge DATA-R.

## Acceptance (execution compliance)
- **Acceptance command:** `acceptance/run-all.sh --issue branch-migration/12` (from the repository root; the issue is `done` only when it exits 0).
- Execution compliance = the Java system must reproduce, for the same inputs, what the legacy COBOL produced: (a) program output / screens, (b) resulting state of the data entities, (c) MQ messages put on the queues. The oracle is the golden recorded from the legacy program (GnuCOBOL for batch), never a hand-written expectation.
- Oracle class **B - golden to be recorded** from the COBOL with GnuCOBOL: golden issue `branch-migration/12` produces `contexts/branch-migration/src/test/resources/golden/CBEXPORT/` once (infrastructure: `branch-migration/03`); do not regenerate afterwards.
- Characterization command: `acceptance/run-all.sh --issue branch-migration/12`; expected result: Java output (files/records written, return code) equals the golden record by record, non-deterministic fields masked and asserted separately; data state: entities written `EXPORT`.

## Acceptance

- Test id: `branch-migration/12` (type `golden-batch`, status `pending-golden`)
- Command: `acceptance/run-all.sh --issue branch-migration/12`
- Oracle: `none yet`
- Note: export with N1/N5/N6 nondeterminism (timestamps, sequence) and EXPORT layout: masks not defined yet (D4).
- Done when the command exits 0 with result `PASS`; `PENDING`/`BLOCKED` results always exit non-zero.

(Snippet generated by `acceptance/tools/build_manifest.py` from `acceptance/issue-links.json`.)

## Required reading
Read these before writing code (paths relative to the repository root):
- `docs/migration-plan.md` - overall plan, target architecture, issue order (rule: every issue is verified by its characterization test, see `acceptance/README.md`).
- `docs/bounded-context-method.md` - §6.3 Golden fixtures; §6.4 non-deterministic parts and masks.
- `contexts/branch-migration/context.yaml` and `contexts/branch-migration/README.md` - this context's definition and minimal contract.
- `docs/inconsistencies.md` - register of legacy inconsistencies (do not replicate silently): INC-DOC-06 — Twenty JCL not cited in the README; INC-NAM-05 — Same VSAM files with different DD names across programs.
- `docs/open-decisions.md` - decisions D1-D18 (see next section).
- `acceptance/README.md` - how the acceptance apparatus (execution compliance) works.

## Open decisions
Decisions recorded in `docs/open-decisions.md`. All of them are decided; those marked **relevant** change how this issue is implemented and must be respected. Where a decision is not yet applied to `analysis/partition.json` (D1/R16, D6), follow the official partition and the contract stated in the decision, and comment on the issue if they conflict.
- **D4** Missing goldens for the batch programs that write (point 12) - **relevant** (see `docs/open-decisions.md#d4` and the ADR in `docs/decisions/`)
- **D6** Owner of CARDXREF / CXACAIX (point 1) - **relevant** (see `docs/open-decisions.md#d6` and the ADR in `docs/decisions/`)
- **D11** "Batch/report" as a context? (point 6) - **relevant** (see `docs/open-decisions.md#d11` and the ADR in `docs/decisions/`)
- Other decisions (not flagged for this issue): D1, D2, D3, D5, D7, D8, D9, D10, D12, D13, D14, D15, D16, D17, D18.

## Worktree and labels
- Create your isolated worktree: `git worktree add ../wt/branch-migration-12 -b agent/branch-migration/12` (one worktree per agent and per issue; never share state between agents).
- Labels: `pending-golden`, `ctx:branch-migration`, `kind:golden`. `locked:<contract or table>` labels mean only one open issue may hold that lock at a time.

## Dependencies (must be `done` first)
- {{dep:branch-migration/01}} - Bootstrap the `branch-migration` module on the shared core
- {{dep:branch-migration/03}} - Golden fixtures for `branch-migration` (generated once from the COBOL)
- {{dep:branch-migration/02}} - Data model for `EXPORT` (CVEXPORT): table, keys, record mapping

## Status
Label `pending-golden` (states: `todo` / `in-progress` / `done`; special: `pending-golden`, `blocked`, `close-on-publish`).
