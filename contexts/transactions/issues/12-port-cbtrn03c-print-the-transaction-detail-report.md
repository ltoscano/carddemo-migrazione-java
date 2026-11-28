---
key: transactions/12
title: Port `CBTRN03C` - Print the transaction detail report
labels: todo, ctx:transactions, kind:batch
depends: transactions/01, transactions/02, transactions/04, transactions/06, transactions/07, transactions/24
order: 100
---
# Port `CBTRN03C` - Print the transaction detail report

## Objective
Port the COBOL batch program **`CBTRN03C`** (declared function: *Print the transaction detail report.*) to Java inside the `transactions` bounded context, preserving its observable behaviour.

## Context
- Context: `transactions` — partition rule `R8`; evidence: see `analysis/bounded-contexts.md`/`analysis/partition-report.md`.
- Source: [`app/cbl/CBTRN03C.cbl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBTRN03C.cbl) (596 lines). Type: batch. Transaction: `—`. JCL: [`app/jcl/TRANREPT.jcl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/jcl/TRANREPT.jcl), [`app/proc/TRANREPT.prc`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/proc/TRANREPT.prc).
- Calls: `CEE3ABD`. Called (CALL) by: nobody. Reached by XCTL from: nobody (entry transaction or batch).
- Cross-context accesses:
- none (all data owned by this context)

### Data and control operations (with upstream line)
| Operation | Target | Source |
|---|---|---|
| `READ` | `DATE-PARMS-FILE` (DD `DATEPARM`) | [`app/cbl/CBTRN03C.cbl:221`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBTRN03C.cbl#L221) |
| `WRITE` | `REPORT-FILE` (DD `TRANREPT`) | [`app/cbl/CBTRN03C.cbl:345`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBTRN03C.cbl#L345) |
| `READ` | `TRANCATG-FILE` (DD `TRANCATG`) | [`app/cbl/CBTRN03C.cbl:505`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBTRN03C.cbl#L505) |
| `READ` | `TRANSACT-FILE` (DD `TRANFILE`) | [`app/cbl/CBTRN03C.cbl:249`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBTRN03C.cbl#L249) |
| `READ` | `TRANTYPE-FILE` (DD `TRANTYPE`) | [`app/cbl/CBTRN03C.cbl:495`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBTRN03C.cbl#L495) |
| `READ` | `XREF-FILE` (DD `CARDXREF`) | [`app/cbl/CBTRN03C.cbl:485`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBTRN03C.cbl#L485) |

### Copybooks used
- `CVACT03Y` — [`app/cpy/CVACT03Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CVACT03Y.cpy) (COPY at [`app/cbl/CBTRN03C.cbl:98`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBTRN03C.cbl#L98)) — class: kernel
- `CVTRA03Y` — [`app/cpy/CVTRA03Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CVTRA03Y.cpy) (COPY at [`app/cbl/CBTRN03C.cbl:103`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBTRN03C.cbl#L103)) — class: private
- `CVTRA04Y` — [`app/cpy/CVTRA04Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CVTRA04Y.cpy) (COPY at [`app/cbl/CBTRN03C.cbl:108`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBTRN03C.cbl#L108)) — class: private
- `CVTRA05Y` — [`app/cpy/CVTRA05Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CVTRA05Y.cpy) (COPY at [`app/cbl/CBTRN03C.cbl:93`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBTRN03C.cbl#L93)) — class: kernel
- `CVTRA07Y` — [`app/cpy/CVTRA07Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CVTRA07Y.cpy) (COPY at [`app/cbl/CBTRN03C.cbl:113`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBTRN03C.cbl#L113)) — class: private

## Contract
**Batch contract.** Spring Batch job `tranreptJob` (one step per `EXEC PGM=`; JCL: [`app/jcl/TRANREPT.jcl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/jcl/TRANREPT.jcl) step `STEP10R`, [`app/proc/TRANREPT.prc`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/proc/TRANREPT.prc) step `STEP10R`).
Inputs/outputs (JCL DDs): `TRANFILE` → `AWS.M2.CARDDEMO.TRANSACT.DALY(+1)`, `CARDXREF` → `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS`, `TRANTYPE` → `AWS.M2.CARDDEMO.TRANTYPE.VSAM.KSDS`, `TRANCATG` → `AWS.M2.CARDDEMO.TRANCATG.VSAM.KSDS`, `DATEPARM` → `AWS.M2.CARDDEMO.DATEPARM`, `TRANREPT` → `AWS.M2.CARDDEMO.TRANREPT(+1)`. Job parameters: the JCL `PARM` if any (see JCL). Exit status: 0 = success, non-zero when the COBOL would `CALL 'CEE3ABD'` (abend).
Scheduler context (Control-M / CA7): not scheduled.

## Non-deterministic parts (assert them separately)
- `N4-sequenza-id` at [`app/cbl/CBTRN03C.cbl:299`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBTRN03C.cbl#L299): `ADD 1 TO WS-LINE-COUNTER`
- `N4-sequenza-id` at [`app/cbl/CBTRN03C.cbl:302`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBTRN03C.cbl#L302): `ADD 1 TO WS-LINE-COUNTER`
- `N4-sequenza-id` at [`app/cbl/CBTRN03C.cbl:311`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBTRN03C.cbl#L311): `ADD 1 TO WS-LINE-COUNTER`
- `N4-sequenza-id` at [`app/cbl/CBTRN03C.cbl:314`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBTRN03C.cbl#L314): `ADD 1 TO WS-LINE-COUNTER`
- `N4-sequenza-id` at [`app/cbl/CBTRN03C.cbl:327`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBTRN03C.cbl#L327): `ADD 1 TO WS-LINE-COUNTER`
- `N4-sequenza-id` at [`app/cbl/CBTRN03C.cbl:331`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBTRN03C.cbl#L331): `ADD 1 TO WS-LINE-COUNTER`
- `N4-sequenza-id` at [`app/cbl/CBTRN03C.cbl:335`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBTRN03C.cbl#L335): `ADD 1 TO WS-LINE-COUNTER`
- `N4-sequenza-id` at [`app/cbl/CBTRN03C.cbl:339`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBTRN03C.cbl#L339): `ADD 1 TO WS-LINE-COUNTER`
- `N4-sequenza-id` at [`app/cbl/CBTRN03C.cbl:373`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBTRN03C.cbl#L373): `ADD 1 TO WS-LINE-COUNTER`

## Known inconsistencies touching this program
See `docs/inconsistencies.md` for the full entries (evidence, risk, proposed Java solution):
- INC-NAM-05 — Same VSAM files with different DD names across programs

## Suggested steps
1. Create the job/step configuration with a reader per input DD and a writer per output DD; records are parsed with the kernel `FixedRecord` using the copybook layouts above.
2. Port the paragraph logic into a processor/tasklet (keep paragraph names in comments); keep the COBOL ordering of reads/writes (key order, sequential order).
3. Reproduce abnormal termination (`CEE3ABD` calls at 630) as a failed step with a non-zero exit code.
4. Access to entities of other contexts only through their published contracts.

## Acceptance criteria
- [ ] `cd contexts/transactions && mvn -q -Dtest='Cbtrn03C*Test' test` is green and the test class exists.
- [ ] Characterization test(s) compare Java output with the golden fixture/oracle record by record; Fixtures: `contexts/transactions/src/test/resources/golden/` (issue {{dep:transactions/07}}). If the oracle is missing, the test is committed `@Disabled("oracle missing: <reason>")` and the reason is written in `contexts/transactions/README.md` (open point).
- [ ] Every decimal field uses `BigDecimal` with the PIC scale; `rg -n "double|float" contexts/transactions/src/main` is empty.
- [ ] Re-run test: running the job twice behaves as the COBOL does (no invented idempotency); rejects/abends reproduce the COBOL exit status.
- [ ] Non-deterministic outputs (timestamps, sequence numbers) are asserted in a separate test method from the deterministic content.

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
- **Acceptance command:** `acceptance/run-all.sh --issue transactions/12` (from the repository root; the issue is `done` only when it exits 0).
- Execution compliance = the Java system must reproduce, for the same inputs, what the legacy COBOL produced: (a) program output / screens, (b) resulting state of the data entities, (c) MQ messages put on the queues. The oracle is the golden recorded from the legacy program (GnuCOBOL for batch), never a hand-written expectation.
- Oracle class **B - golden to be recorded** from the COBOL with GnuCOBOL: golden issue `transactions/24` produces `contexts/transactions/src/test/resources/golden/CBTRN03C/` once (infrastructure: `transactions/07`); do not regenerate afterwards.
- Characterization command: `acceptance/run-all.sh --issue transactions/12`; expected result: Java output (files/records written, return code) equals the golden record by record, non-deterministic fields masked and asserted separately; data state: no entity written (read-only).

## Acceptance

- Test id: `transactions/12` (type `golden-batch`, status `pending-golden`)
- Command: `acceptance/run-all.sh --issue transactions/12`
- Oracle: `none yet`
- Decisions: D4 (see docs/open-decisions.md)
- Note: needs the TRANREPT SORT/INCLUDE step (date filter on TRAN-PROC-TS) emulated and a DATEPARM file (D4).
- Done when the command exits 0 with result `PASS`; `PENDING`/`BLOCKED` results always exit non-zero.

(Snippet generated by `acceptance/tools/build_manifest.py` from `acceptance/issue-links.json`.)

## Required reading
Read these before writing code (paths relative to the repository root):
- `docs/migration-plan.md` - overall plan, target architecture, issue order (rule: every issue is verified by its characterization test, see `acceptance/README.md`).
- `docs/bounded-context-method.md` - §2.2 cut rules; §6.1-6.2 test layers; §6.4 masks.
- `contexts/transactions/context.yaml` and `contexts/transactions/README.md` - this context's definition and minimal contract.
- `docs/inconsistencies.md` - register of legacy inconsistencies (do not replicate silently): INC-NAM-05 — Same VSAM files with different DD names across programs.
- `docs/open-decisions.md` - decisions D1-D18 (see next section).
- `acceptance/README.md` - how the acceptance apparatus (execution compliance) works.

## Open decisions
Decisions recorded in `docs/open-decisions.md`. All of them are decided; those marked **relevant** change how this issue is implemented and must be respected. Where a decision is not yet applied to `analysis/partition.json` (D1/R16, D6), follow the official partition and the contract stated in the decision, and comment on the issue if they conflict.
- **D11** "Batch/report" as a context? (point 6) - **relevant** (see `docs/open-decisions.md#d11` and the ADR in `docs/decisions/`)
- Other decisions (not flagged for this issue): D1, D2, D3, D4, D5, D6, D7, D8, D9, D10, D12, D13, D14, D15, D16, D17, D18.

## Worktree and labels
- Create your isolated worktree: `git worktree add ../wt/transactions-12 -b agent/transactions/12` (one worktree per agent and per issue; never share state between agents).
- Labels: `todo`, `ctx:transactions`, `kind:batch`. `locked:<contract or table>` labels mean only one open issue may hold that lock at a time.

## Dependencies (must be `done` first)
- {{dep:transactions/01}} - Bootstrap the `transactions` module on the shared core
- {{dep:transactions/02}} - Data model for `CARDXREF` (CVACT03Y): table, keys, record mapping
- {{dep:transactions/04}} - Data model for `TRANCATG` (CVTRA04Y): table, keys, record mapping
- {{dep:transactions/06}} - Data model for `TRANTYPE` (CVTRA03Y): table, keys, record mapping
- {{dep:transactions/07}} - Golden fixtures for `transactions` (generated once from the COBOL)
- {{dep:transactions/24}} - Golden fixture for batch program `CBTRN03C` (pending-golden)

## Status
Label `todo` (states: `todo` / `in-progress` / `done`; special: `pending-golden`, `blocked`, `close-on-publish`).
