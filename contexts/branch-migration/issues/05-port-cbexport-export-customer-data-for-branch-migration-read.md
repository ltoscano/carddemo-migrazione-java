---
key: branch-migration/05
title: Port `CBEXPORT` - Export Customer Data for Branch Migration Reads normali
labels: todo, ctx:branch-migration, kind:batch, locked:table-export
depends: branch-migration/01, accounts/02, cards/02, transactions/02, accounts/03, branch-migration/02, transactions/05, branch-migration/03, branch-migration/12
order: 79
---
# Port `CBEXPORT` - Export Customer Data for Branch Migration Reads normali

## Objective
Port the COBOL batch program **`CBEXPORT`** (declared function: *Export Customer Data for Branch Migration Reads normalized CardDemo files and creates multi-record export file for data migration*) to Java inside the `branch-migration` bounded context, preserving its observable behaviour.

## Context
- Context: `branch-migration` — partition rule `R5`; evidence: see `analysis/bounded-contexts.md`/`analysis/partition-report.md`.
- Source: [`app/cbl/CBEXPORT.cbl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBEXPORT.cbl) (458 lines). Type: batch. Transaction: `—`. JCL: [`app/jcl/CBEXPORT.jcl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/jcl/CBEXPORT.jcl).
- Calls: `CEE3ABD`. Called (CALL) by: nobody. Reached by XCTL from: nobody (entry transaction or batch).
- Cross-context accesses:
- `ACCTDATA` (read) is owned by context `accounts` → use that context's published contract (see its issue {{dep:accounts/02}})
- `CARDDATA` (read) is owned by context `cards` → use that context's published contract (see its issue {{dep:cards/02}})
- `CARDXREF` (read) is owned by context `transactions` → use that context's published contract (see its issue {{dep:transactions/02}})
- `CUSTDATA` (read) is owned by context `accounts` → use that context's published contract (see its issue {{dep:accounts/03}})
- `TRANSACT` (read) is owned by context `transactions` → use that context's published contract (see its issue {{dep:transactions/05}})

### Data and control operations (with upstream line)
| Operation | Target | Source |
|---|---|---|
| `READ` | `ACCOUNT-INPUT` (DD `ACCTFILE`) | [`app/cbl/CBEXPORT.cbl:329`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBEXPORT.cbl#L329) |
| `READ` | `CARD-INPUT` (DD `CARDFILE`) | [`app/cbl/CBEXPORT.cbl:513`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBEXPORT.cbl#L513) |
| `READ` | `CUSTOMER-INPUT` (DD `CUSTFILE`) | [`app/cbl/CBEXPORT.cbl:260`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBEXPORT.cbl#L260) |
| `WRITE` | `EXPORT-OUTPUT` (DD `EXPFILE`) | [`app/cbl/CBEXPORT.cbl:301`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBEXPORT.cbl#L301) |
| `READ` | `TRANSACTION-INPUT` (DD `TRANSACT`) | [`app/cbl/CBEXPORT.cbl:448`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBEXPORT.cbl#L448) |
| `READ` | `XREF-INPUT` (DD `XREFFILE`) | [`app/cbl/CBEXPORT.cbl:393`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBEXPORT.cbl#L393) |

### Copybooks used
- `CVACT01Y` — [`app/cpy/CVACT01Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CVACT01Y.cpy) (COPY at [`app/cbl/CBEXPORT.cbl:78`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBEXPORT.cbl#L78)) — class: kernel
- `CVACT02Y` — [`app/cpy/CVACT02Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CVACT02Y.cpy) (COPY at [`app/cbl/CBEXPORT.cbl:87`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBEXPORT.cbl#L87)) — class: kernel
- `CVACT03Y` — [`app/cpy/CVACT03Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CVACT03Y.cpy) (COPY at [`app/cbl/CBEXPORT.cbl:81`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBEXPORT.cbl#L81)) — class: kernel
- `CVCUS01Y` — [`app/cpy/CVCUS01Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CVCUS01Y.cpy) (COPY at [`app/cbl/CBEXPORT.cbl:75`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBEXPORT.cbl#L75)) — class: kernel
- `CVEXPORT` — [`app/cpy/CVEXPORT.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CVEXPORT.cpy) (COPY at [`app/cbl/CBEXPORT.cbl:96`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBEXPORT.cbl#L96)) — class: private
- `CVTRA05Y` — [`app/cpy/CVTRA05Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CVTRA05Y.cpy) (COPY at [`app/cbl/CBEXPORT.cbl:84`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBEXPORT.cbl#L84)) — class: kernel

## Contract
**Batch contract.** Spring Batch job `cbexportJob` (one step per `EXEC PGM=`; JCL: [`app/jcl/CBEXPORT.jcl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/jcl/CBEXPORT.jcl) step `STEP02`).
Inputs/outputs (JCL DDs): `CUSTFILE` → `AWS.M2.CARDDEMO.CUSTDATA.VSAM.KSDS`, `ACCTFILE` → `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS`, `XREFFILE` → `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS`, `TRANSACT` → `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS`, `CARDFILE` → `AWS.M2.CARDDEMO.CARDDATA.VSAM.KSDS`, `EXPFILE` → `AWS.M2.CARDDEMO.EXPORT.DATA`. Job parameters: the JCL `PARM` if any (see JCL). Exit status: 0 = success, non-zero when the COBOL would `CALL 'CEE3ABD'` (abend).
Scheduler context (Control-M / CA7): not scheduled.

## Non-deterministic parts (assert them separately)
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
- `N5-timestamp-field` at [`app/cbl/CBEXPORT.cbl:481`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBEXPORT.cbl#L481): `MOVE TRAN-ORIG-TS TO EXP-TRAN-ORIG-TS`
- `N5-timestamp-field` at [`app/cbl/CBEXPORT.cbl:482`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBEXPORT.cbl#L482): `MOVE TRAN-PROC-TS TO EXP-TRAN-PROC-TS`
- `N5-timestamp-field` at [`app/cbl/CBEXPORT.cbl:528`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBEXPORT.cbl#L528): `MOVE WS-FORMATTED-TIMESTAMP TO EXPORT-TIMESTAMP`

## Known inconsistencies touching this program
See `docs/inconsistencies.md` for the full entries (evidence, risk, proposed Java solution):
- INC-DOC-06 — Twenty JCL not cited in the README
- INC-NAM-05 — Same VSAM files with different DD names across programs

## Suggested steps
1. Create the job/step configuration with a reader per input DD and a writer per output DD; records are parsed with the kernel `FixedRecord` using the copybook layouts above.
2. Port the paragraph logic into a processor/tasklet (keep paragraph names in comments); keep the COBOL ordering of reads/writes (key order, sequential order).
3. Reproduce abnormal termination (`CEE3ABD` calls at 579) as a failed step with a non-zero exit code.
4. Access to entities of other contexts only through their published contracts.

## Acceptance criteria
- [ ] `cd contexts/branch-migration && mvn -q -Dtest='Cbexport*Test' test` is green and the test class exists.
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
- **Acceptance command:** `acceptance/run-all.sh --issue branch-migration/05` (from the repository root; the issue is `done` only when it exits 0).
- Execution compliance = the Java system must reproduce, for the same inputs, what the legacy COBOL produced: (a) program output / screens, (b) resulting state of the data entities, (c) MQ messages put on the queues. The oracle is the golden recorded from the legacy program (GnuCOBOL for batch), never a hand-written expectation.
- Oracle class **B - golden to be recorded** from the COBOL with GnuCOBOL: golden issue `branch-migration/12` produces `contexts/branch-migration/src/test/resources/golden/CBEXPORT/` once (infrastructure: `branch-migration/03`); do not regenerate afterwards.
- Characterization command: `acceptance/run-all.sh --issue branch-migration/05`; expected result: Java output (files/records written, return code) equals the golden record by record, non-deterministic fields masked and asserted separately; data state: entities written `EXPORT`.

## Acceptance

- Test id: `branch-migration/05` (type `golden-batch`, status `pending-golden`)
- Command: `acceptance/run-all.sh --issue branch-migration/05`
- Oracle: `none yet`
- Decisions: D4 (see docs/open-decisions.md)
- Note: export with N1/N5/N6 nondeterminism (timestamps, sequence) and EXPORT layout: masks not defined yet (D4).
- Done when the command exits 0 with result `PASS`; `PENDING`/`BLOCKED` results always exit non-zero.

(Snippet generated by `acceptance/tools/build_manifest.py` from `acceptance/issue-links.json`.)

## Required reading
Read these before writing code (paths relative to the repository root):
- `docs/migration-plan.md` - overall plan, target architecture, issue order (rule: every issue is verified by its characterization test, see `acceptance/README.md`).
- `docs/bounded-context-method.md` - §2.2 cut rules; §6.1-6.2 test layers; §6.4 masks.
- `contexts/branch-migration/context.yaml` and `contexts/branch-migration/README.md` - this context's definition and minimal contract.
- `docs/inconsistencies.md` - register of legacy inconsistencies (do not replicate silently): INC-DOC-06 — Twenty JCL not cited in the README; INC-NAM-05 — Same VSAM files with different DD names across programs.
- `docs/open-decisions.md` - decisions D1-D18 (see next section).
- `acceptance/README.md` - how the acceptance apparatus (execution compliance) works.

## Open decisions
Decisions recorded in `docs/open-decisions.md`. All of them are decided; those marked **relevant** change how this issue is implemented and must be respected. Where a decision is not yet applied to `analysis/partition.json` (D1/R16, D6), follow the official partition and the contract stated in the decision, and comment on the issue if they conflict.
- **D6** Owner of CARDXREF / CXACAIX (point 1) - **relevant** (see `docs/open-decisions.md#d6` and the ADR in `docs/decisions/`)
- **D11** "Batch/report" as a context? (point 6) - **relevant** (see `docs/open-decisions.md#d11` and the ADR in `docs/decisions/`)
- Other decisions (not flagged for this issue): D1, D2, D3, D4, D5, D7, D8, D9, D10, D12, D13, D14, D15, D16, D17, D18.

## Worktree and labels
- Create your isolated worktree: `git worktree add ../wt/branch-migration-05 -b agent/branch-migration/05` (one worktree per agent and per issue; never share state between agents).
- Labels: `todo`, `ctx:branch-migration`, `kind:batch`, `locked:table-export`. `locked:<contract or table>` labels mean only one open issue may hold that lock at a time.

## Dependencies (must be `done` first)
- {{dep:branch-migration/01}} - Bootstrap the `branch-migration` module on the shared core
- {{dep:accounts/02}} - Data model for `ACCTDATA` (CVACT01Y): table, keys, record mapping
- {{dep:cards/02}} - Data model for `CARDDATA` (CVACT02Y): table, keys, record mapping
- {{dep:transactions/02}} - Data model for `CARDXREF` (CVACT03Y): table, keys, record mapping
- {{dep:accounts/03}} - Data model for `CUSTDATA` (CUSTREC): table, keys, record mapping
- {{dep:branch-migration/02}} - Data model for `EXPORT` (CVEXPORT): table, keys, record mapping
- {{dep:transactions/05}} - Data model for `TRANSACT` (CVTRA05Y): table, keys, record mapping
- {{dep:branch-migration/03}} - Golden fixtures for `branch-migration` (generated once from the COBOL)
- {{dep:branch-migration/12}} - Golden fixture for batch program `CBEXPORT` (pending-golden)

## Status
Label `todo` (states: `todo` / `in-progress` / `done`; special: `pending-golden`, `blocked`, `close-on-publish`).
