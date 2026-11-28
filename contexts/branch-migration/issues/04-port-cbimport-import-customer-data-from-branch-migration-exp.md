---
key: branch-migration/04
title: Port `CBIMPORT` - Import Customer Data from Branch Migration Export Reads
labels: todo, ctx:branch-migration, kind:batch
depends: branch-migration/01, branch-migration/02, branch-migration/03, branch-migration/13
order: 78
---
# Port `CBIMPORT` - Import Customer Data from Branch Migration Export Reads

## Objective
Port the COBOL batch program **`CBIMPORT`** (declared function: *Import Customer Data from Branch Migration Export Reads multi-record export file and splits it into separate normalized target files (CUSTOMER, ACCOUN CARD-XREF, TRANSACTION) with validation*) to Java inside the `branch-migration` bounded context, preserving its observable behaviour.

## Context
- Context: `branch-migration` — partition rule `R8`; evidence: see `analysis/bounded-contexts.md`/`analysis/partition-report.md`.
- Source: [`app/cbl/CBIMPORT.cbl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBIMPORT.cbl) (381 lines). Type: batch. Transaction: `—`. JCL: [`app/jcl/CBIMPORT.jcl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/jcl/CBIMPORT.jcl).
- Calls: `CEE3ABD`. Called (CALL) by: nobody. Reached by XCTL from: nobody (entry transaction or batch).
- Cross-context accesses:
- none (all data owned by this context)

### Data and control operations (with upstream line)
| Operation | Target | Source |
|---|---|---|
| `WRITE` | `ERROR-OUTPUT` (DD `ERROUT`) | [`app/cbl/CBIMPORT.cbl:439`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBIMPORT.cbl#L439) |
| `READ` | `EXPORT-INPUT` (DD `EXPFILE`) | [`app/cbl/CBIMPORT.cbl:261`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBIMPORT.cbl#L261) |

### Copybooks used
- `CVACT01Y` — [`app/cpy/CVACT01Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CVACT01Y.cpy) (COPY at [`app/cbl/CBIMPORT.cbl:89`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBIMPORT.cbl#L89)) — class: kernel
- `CVACT02Y` — [`app/cpy/CVACT02Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CVACT02Y.cpy) (COPY at [`app/cbl/CBIMPORT.cbl:104`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBIMPORT.cbl#L104)) — class: kernel
- `CVACT03Y` — [`app/cpy/CVACT03Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CVACT03Y.cpy) (COPY at [`app/cbl/CBIMPORT.cbl:94`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBIMPORT.cbl#L94)) — class: kernel
- `CVCUS01Y` — [`app/cpy/CVCUS01Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CVCUS01Y.cpy) (COPY at [`app/cbl/CBIMPORT.cbl:84`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBIMPORT.cbl#L84)) — class: kernel
- `CVEXPORT` — [`app/cpy/CVEXPORT.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CVEXPORT.cpy) (COPY at [`app/cbl/CBIMPORT.cbl:113`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBIMPORT.cbl#L113)) — class: private
- `CVTRA05Y` — [`app/cpy/CVTRA05Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CVTRA05Y.cpy) (COPY at [`app/cbl/CBIMPORT.cbl:99`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBIMPORT.cbl#L99)) — class: kernel

## Contract
**Batch contract.** Spring Batch job `cbimportJob` (one step per `EXEC PGM=`; JCL: [`app/jcl/CBIMPORT.jcl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/jcl/CBIMPORT.jcl) step `STEP01`).
Inputs/outputs (JCL DDs): `EXPFILE` → `AWS.M2.CARDDEMO.EXPORT.DATA`, `CUSTOUT` → `AWS.M2.CARDDEMO.CUSTDATA.IMPORT`, `ACCTOUT` → `AWS.M2.CARDDEMO.ACCTDATA.IMPORT`, `XREFOUT` → `AWS.M2.CARDDEMO.CARDXREF.IMPORT`, `TRNXOUT` → `AWS.M2.CARDDEMO.TRANSACT.IMPORT`, `ERROUT` → `AWS.M2.CARDDEMO.IMPORT.ERRORS`. Job parameters: the JCL `PARM` if any (see JCL). Exit status: 0 = success, non-zero when the COBOL would `CALL 'CEE3ABD'` (abend).
Scheduler context (Control-M / CA7): not scheduled.

## Non-deterministic parts (assert them separately)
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

## Known inconsistencies touching this program
See `docs/inconsistencies.md` for the full entries (evidence, risk, proposed Java solution):
- INC-DOC-06 — Twenty JCL not cited in the README
- INC-DEP-02 — CBIMPORT.jcl does not define the DD CARDOUT used by the program

## Suggested steps
1. Create the job/step configuration with a reader per input DD and a writer per output DD; records are parsed with the kernel `FixedRecord` using the copybook layouts above.
2. Port the paragraph logic into a processor/tasklet (keep paragraph names in comments); keep the COBOL ordering of reads/writes (key order, sequential order).
3. Reproduce abnormal termination (`CEE3ABD` calls at 484) as a failed step with a non-zero exit code.
4. Access to entities of other contexts only through their published contracts.

## Acceptance criteria
- [ ] `cd contexts/branch-migration && mvn -q -Dtest='Cbimport*Test' test` is green and the test class exists.
- [ ] Characterization test(s) compare Java output with the golden fixture/oracle record by record; Fixtures: `contexts/branch-migration/src/test/resources/golden/` (issue {{dep:branch-migration/03}}). If the oracle is missing, the test is committed `@Disabled("oracle missing: <reason>")` and the reason is written in `contexts/branch-migration/README.md` (open point).
- [ ] Every decimal field uses `BigDecimal` with the PIC scale; `rg -n "double|float" contexts/branch-migration/src/main` is empty.
- [ ] Re-run test: running the job twice behaves as the COBOL does (no invented idempotency); rejects/abends reproduce the COBOL exit status.
- [ ] Non-deterministic outputs (timestamps, sequence numbers) are asserted in a separate test method from the deterministic content.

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
- **Acceptance command:** `acceptance/run-all.sh --issue branch-migration/04` (from the repository root; the issue is `done` only when it exits 0).
- Execution compliance = the Java system must reproduce, for the same inputs, what the legacy COBOL produced: (a) program output / screens, (b) resulting state of the data entities, (c) MQ messages put on the queues. The oracle is the golden recorded from the legacy program (GnuCOBOL for batch), never a hand-written expectation.
- Oracle class **B - golden to be recorded** from the COBOL with GnuCOBOL: golden issue `branch-migration/13` produces `contexts/branch-migration/src/test/resources/golden/CBIMPORT/` once (infrastructure: `branch-migration/03`); do not regenerate afterwards.
- Characterization command: `acceptance/run-all.sh --issue branch-migration/04`; expected result: Java output (files/records written, return code) equals the golden record by record, non-deterministic fields masked and asserted separately; data state: no entity written (read-only).

## Acceptance

- Test id: `branch-migration/04` (type `golden-batch`, status `pending-golden`)
- Command: `acceptance/run-all.sh --issue branch-migration/04`
- Oracle: `none yet`
- Decisions: D4 (see docs/open-decisions.md)
- Note: needs an EXPORT file produced by CBEXPORT (D4).
- Done when the command exits 0 with result `PASS`; `PENDING`/`BLOCKED` results always exit non-zero.

(Snippet generated by `acceptance/tools/build_manifest.py` from `acceptance/issue-links.json`.)

## Required reading
Read these before writing code (paths relative to the repository root):
- `docs/migration-plan.md` - overall plan, target architecture, issue order (rule: every issue is verified by its characterization test, see `acceptance/README.md`).
- `docs/bounded-context-method.md` - §2.2 cut rules; §6.1-6.2 test layers; §6.4 masks.
- `contexts/branch-migration/context.yaml` and `contexts/branch-migration/README.md` - this context's definition and minimal contract.
- `docs/inconsistencies.md` - register of legacy inconsistencies (do not replicate silently): INC-DOC-06 — Twenty JCL not cited in the README; INC-DEP-02 — CBIMPORT.jcl does not define the DD CARDOUT used by the program.
- `docs/open-decisions.md` - decisions D1-D18 (see next section).
- `acceptance/README.md` - how the acceptance apparatus (execution compliance) works.

## Open decisions
Decisions recorded in `docs/open-decisions.md`. All of them are decided; those marked **relevant** change how this issue is implemented and must be respected. Where a decision is not yet applied to `analysis/partition.json` (D1/R16, D6), follow the official partition and the contract stated in the decision, and comment on the issue if they conflict.
- **D11** "Batch/report" as a context? (point 6) - **relevant** (see `docs/open-decisions.md#d11` and the ADR in `docs/decisions/`)
- Other decisions (not flagged for this issue): D1, D2, D3, D4, D5, D6, D7, D8, D9, D10, D12, D13, D14, D15, D16, D17, D18.

## Worktree and labels
- Create your isolated worktree: `git worktree add ../wt/branch-migration-04 -b agent/branch-migration/04` (one worktree per agent and per issue; never share state between agents).
- Labels: `todo`, `ctx:branch-migration`, `kind:batch`. `locked:<contract or table>` labels mean only one open issue may hold that lock at a time.

## Dependencies (must be `done` first)
- {{dep:branch-migration/01}} - Bootstrap the `branch-migration` module on the shared core
- {{dep:branch-migration/02}} - Data model for `EXPORT` (CVEXPORT): table, keys, record mapping
- {{dep:branch-migration/03}} - Golden fixtures for `branch-migration` (generated once from the COBOL)
- {{dep:branch-migration/13}} - Golden fixture for batch program `CBIMPORT` (pending-golden)

## Status
Label `todo` (states: `todo` / `in-progress` / `done`; special: `pending-golden`, `blocked`, `close-on-publish`).
