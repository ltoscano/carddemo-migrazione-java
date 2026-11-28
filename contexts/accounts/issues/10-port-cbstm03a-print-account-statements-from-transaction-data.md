---
key: accounts/10
title: Port `CBSTM03A` - Print Account Statements from Transaction data in two f
labels: todo, ctx:accounts, kind:batch
depends: accounts/01, accounts/09, accounts/05, accounts/27
order: 68
---
# Port `CBSTM03A` - Print Account Statements from Transaction data in two f

## Objective
Port the COBOL batch program **`CBSTM03A`** (declared function: *Print Account Statements from Transaction data in two formats : 1/plain text and 2/HTML*) to Java inside the `accounts` bounded context, preserving its observable behaviour.

## Context
- Context: `accounts` — partition rule `R8`; evidence: see `analysis/bounded-contexts.md`/`analysis/partition-report.md`.
- Source: [`app/cbl/CBSTM03A.CBL`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBSTM03A.CBL) (784 lines). Type: batch. Transaction: `—`. JCL: [`app/jcl/CREASTMT.JCL`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/jcl/CREASTMT.JCL).
- Calls: `CBSTM03B`, `CEE3ABD`. Called (CALL) by: nobody. Reached by XCTL from: nobody (entry transaction or batch).
- Cross-context accesses:
- none (all data owned by this context)

### Data and control operations (with upstream line)
| Operation | Target | Source |
|---|---|---|
| `WRITE` | `HTML-FILE` (DD `HTMLFILE`) | [`app/cbl/CBSTM03A.CBL:440`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBSTM03A.CBL#L440) |
| `WRITE` | `STMT-FILE` (DD `STMTFILE`) | [`app/cbl/CBSTM03A.CBL:435`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBSTM03A.CBL#L435) |

### Copybooks used
- `COSTM01` — [`app/cpy/COSTM01.CPY`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/COSTM01.CPY) (COPY at [`app/cbl/CBSTM03A.CBL:51`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBSTM03A.CBL#L51)) — class: private
- `CUSTREC` — [`app/cpy/CUSTREC.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CUSTREC.cpy) (COPY at [`app/cbl/CBSTM03A.CBL:55`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBSTM03A.CBL#L55)) — class: private
- `CVACT01Y` — [`app/cpy/CVACT01Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CVACT01Y.cpy) (COPY at [`app/cbl/CBSTM03A.CBL:57`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBSTM03A.CBL#L57)) — class: kernel
- `CVACT03Y` — [`app/cpy/CVACT03Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CVACT03Y.cpy) (COPY at [`app/cbl/CBSTM03A.CBL:53`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBSTM03A.CBL#L53)) — class: kernel

## Contract
**Batch contract.** Spring Batch job `creastmtJob` (one step per `EXEC PGM=`; JCL: [`app/jcl/CREASTMT.JCL`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/jcl/CREASTMT.JCL) step `STEP040`).
Inputs/outputs (JCL DDs): `TRNXFILE` → `AWS.M2.CARDDEMO.TRXFL.VSAM.KSDS`, `XREFFILE` → `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS`, `ACCTFILE` → `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS`, `CUSTFILE` → `AWS.M2.CARDDEMO.CUSTDATA.VSAM.KSDS`, `STMTFILE` → `DISP=(NEW,CATLG,DELETE),UNIT=SYSDA,DCB=(LRECL=80,B`, `HTMLFILE` → `AWS.M2.CARDDEMO.STATEMNT.HTML`. Job parameters: the JCL `PARM` if any (see JCL). Exit status: 0 = success, non-zero when the COBOL would `CALL 'CEE3ABD'` (abend).
Scheduler context (Control-M / CA7): not scheduled.

## Non-deterministic parts (assert them separately)
- none detected by `analysis/nondeterminism.raw.tsv` for this program

## Known inconsistencies touching this program
See `docs/inconsistencies.md` for the full entries (evidence, risk, proposed Java solution):
- INC-DEP-01 — CBTRN01C has no JCL and no callers
- INC-NAM-04 — Two copybooks define CUSTOMER-RECORD (CUSTREC and CVCUS01Y)

## Suggested steps
1. Create the job/step configuration with a reader per input DD and a writer per output DD; records are parsed with the kernel `FixedRecord` using the copybook layouts above.
2. Port the paragraph logic into a processor/tasklet (keep paragraph names in comments); keep the COBOL ordering of reads/writes (key order, sequential order).
3. Reproduce abnormal termination (`CEE3ABD` calls at 351, 923) as a failed step with a non-zero exit code.
4. Access to entities of other contexts only through their published contracts.

## Acceptance criteria
- [ ] `cd contexts/accounts && mvn -q -Dtest='Cbstm03A*Test' test` is green and the test class exists.
- [ ] Characterization test(s) compare Java output with the golden fixture/oracle record by record; Fixtures: `contexts/accounts/src/test/resources/golden/` (issue {{dep:accounts/05}}). If the oracle is missing, the test is committed `@Disabled("oracle missing: <reason>")` and the reason is written in `contexts/accounts/README.md` (open point).
- [ ] Every decimal field uses `BigDecimal` with the PIC scale; `rg -n "double|float" contexts/accounts/src/main` is empty.
- [ ] Re-run test: running the job twice behaves as the COBOL does (no invented idempotency); rejects/abends reproduce the COBOL exit status.
- [ ] Non-deterministic outputs (timestamps, sequence numbers) are asserted in a separate test method from the deterministic content.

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
- **Acceptance command:** `acceptance/run-all.sh --issue accounts/10` (from the repository root; the issue is `done` only when it exits 0).
- Execution compliance = the Java system must reproduce, for the same inputs, what the legacy COBOL produced: (a) program output / screens, (b) resulting state of the data entities, (c) MQ messages put on the queues. The oracle is the golden recorded from the legacy program (GnuCOBOL for batch), never a hand-written expectation.
- Oracle class **B - golden to be recorded** from the COBOL with GnuCOBOL: golden issue `accounts/27` produces `contexts/accounts/src/test/resources/golden/CBSTM03A/` once (infrastructure: `accounts/05`); do not regenerate afterwards.
- Characterization command: `acceptance/run-all.sh --issue accounts/10`; expected result: Java output (files/records written, return code) equals the golden record by record, non-deterministic fields masked and asserted separately; data state: no entity written (read-only).

## Acceptance

- Test id: `accounts/10` (type `golden-batch`, status `pending-golden`)
- Command: `acceptance/run-all.sh --issue accounts/10`
- Oracle: `none yet`
- Decisions: D1, D4 (see docs/open-decisions.md)
- Note: needs the CREASTMT SORT step (TRXFL staging file) emulated before the program can run under GnuCOBOL (D4).
- Done when the command exits 0 with result `PASS`; `PENDING`/`BLOCKED` results always exit non-zero.

(Snippet generated by `acceptance/tools/build_manifest.py` from `acceptance/issue-links.json`.)

## Required reading
Read these before writing code (paths relative to the repository root):
- `docs/migration-plan.md` - overall plan, target architecture, issue order (rule: every issue is verified by its characterization test, see `acceptance/README.md`).
- `docs/bounded-context-method.md` - §2.2 cut rules; §6.1-6.2 test layers; §6.4 masks.
- `contexts/accounts/context.yaml` and `contexts/accounts/README.md` - this context's definition and minimal contract.
- `docs/inconsistencies.md` - register of legacy inconsistencies (do not replicate silently): INC-DEP-01 — CBTRN01C has no JCL and no callers; INC-NAM-04 — Two copybooks define CUSTOMER-RECORD (CUSTREC and CVCUS01Y).
- `docs/open-decisions.md` - decisions D1-D18 (see next section).
- `acceptance/README.md` - how the acceptance apparatus (execution compliance) works.

## Open decisions
Decisions recorded in `docs/open-decisions.md`. All of them are decided; those marked **relevant** change how this issue is implemented and must be respected. Where a decision is not yet applied to `analysis/partition.json` (D1/R16, D6), follow the official partition and the contract stated in the decision, and comment on the issue if they conflict.
- **D1** Five batch programs on which the two partitioners disagree (point 5; links point 6) - **relevant** (see `docs/open-decisions.md#d1` and the ADR in `docs/decisions/`)
- **D8** TRXFL without owner (point 2) - **relevant** (see `docs/open-decisions.md#d8` and the ADR in `docs/decisions/`)
- **D10** Threshold sensitivity (point 4) - **relevant** (see `docs/open-decisions.md#d10` and the ADR in `docs/decisions/`)
- **D11** "Batch/report" as a context? (point 6) - **relevant** (see `docs/open-decisions.md#d11` and the ADR in `docs/decisions/`)
- Other decisions (not flagged for this issue): D2, D3, D4, D5, D6, D7, D9, D12, D13, D14, D15, D16, D17, D18.

## Worktree and labels
- Create your isolated worktree: `git worktree add ../wt/accounts-10 -b agent/accounts/10` (one worktree per agent and per issue; never share state between agents).
- Labels: `todo`, `ctx:accounts`, `kind:batch`. `locked:<contract or table>` labels mean only one open issue may hold that lock at a time.

## Dependencies (must be `done` first)
- {{dep:accounts/01}} - Bootstrap the `accounts` module on the shared core
- {{dep:accounts/09}} - Port `CBSTM03B` - Does file processing related to Transact Report
- {{dep:accounts/05}} - Golden fixtures for `accounts` (generated once from the COBOL)
- {{dep:accounts/27}} - Golden fixture for batch program `CBSTM03A` (pending-golden)

## Status
Label `todo` (states: `todo` / `in-progress` / `done`; special: `pending-golden`, `blocked`, `close-on-publish`).
