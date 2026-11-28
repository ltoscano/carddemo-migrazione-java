---
key: kernel/03
title: Port `CSUTLDTC` (batch program)
labels: todo, ctx:kernel, kind:batch
depends: kernel/01
order: 50
---
# Port `CSUTLDTC` (batch program)

## Objective
Port the COBOL batch program **`CSUTLDTC`** (declared function: *(no function header found)*) to Java inside the `kernel` bounded context, preserving its observable behaviour.

## Context
- Context: `kernel` — partition rule `R10`; evidence: see `analysis/bounded-contexts.md`/`analysis/partition-report.md`.
- Source: [`app/cbl/CSUTLDTC.cbl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CSUTLDTC.cbl) (127 lines). Type: batch. Transaction: `—`. JCL: —.
- Calls: none. Called (CALL) by: `CORPT00C`, `COTRN02C`. Reached by XCTL from: nobody (entry transaction or batch).
- Cross-context accesses:
- none (all data owned by this context)

### Data and control operations (with upstream line)
(no file/CICS operations found by the scanner)

### Copybooks used


## Contract
**Batch contract.** Spring Batch job `csutldtcJob` (one step per `EXEC PGM=`; JCL: none — no JCL in `app/jcl` runs this program).
Inputs/outputs (JCL DDs): n/a. Job parameters: the JCL `PARM` if any (see JCL). Exit status: 0 = success, non-zero when the COBOL would `CALL 'CEE3ABD'` (abend).
Scheduler context (Control-M / CA7): not scheduled.

## Non-deterministic parts (assert them separately)
- `N3-lib-date` at [`app/cbl/CSUTLDTC.cbl:2`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CSUTLDTC.cbl#L2): `***** CALL TO CEEDAYS *******`
- `N3-lib-date` at [`app/cbl/CSUTLDTC.cbl:24`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CSUTLDTC.cbl#L24): `**** Date passed to CEEDAYS API`
- `N3-lib-date` at [`app/cbl/CSUTLDTC.cbl:32`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CSUTLDTC.cbl#L32): `**** DATE FORMAT PASSED TO CEEDAYS API`
- `N3-lib-date` at [`app/cbl/CSUTLDTC.cbl:40`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CSUTLDTC.cbl#L40): `**** OUTPUT from CEEDAYS - LILLIAN DATE FORMAT`
- `N3-lib-date` at [`app/cbl/CSUTLDTC.cbl:59`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CSUTLDTC.cbl#L59): `* CEEDAYS API FEEDBACK CODE`
- `N3-lib-date` at [`app/cbl/CSUTLDTC.cbl:116`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CSUTLDTC.cbl#L116): `CALL "CEEDAYS" USING`

## Suggested steps
1. Create the job/step configuration with a reader per input DD and a writer per output DD; records are parsed with the kernel `FixedRecord` using the copybook layouts above.
2. Port the paragraph logic into a processor/tasklet (keep paragraph names in comments); keep the COBOL ordering of reads/writes (key order, sequential order).
3. Reproduce abnormal termination (`CEE3ABD` calls at ) as a failed step with a non-zero exit code.
4. Access to entities of other contexts only through their published contracts.

## Acceptance criteria
- [ ] `cd contexts/kernel && mvn -q -Dtest='Csutldtc*Test' test` is green and the test class exists.
- [ ] Characterization test(s) compare Java output with the golden fixture/oracle record by record; Fixtures: inputs derived from the upstream data files; no golden directory for this context. If the oracle is missing, the test is committed `@Disabled("oracle missing: <reason>")` and the reason is written in `contexts/kernel/README.md` (open point).
- [ ] Every decimal field uses `BigDecimal` with the PIC scale; `rg -n "double|float" contexts/kernel/src/main` is empty.
- [ ] Re-run test: running the job twice behaves as the COBOL does (no invented idempotency); rejects/abends reproduce the COBOL exit status.
- [ ] Non-deterministic outputs (timestamps, sequence numbers) are asserted in a separate test method from the deterministic content.

### How to work on this issue (self-contained)
- Repository: `ltoscano/carddemo-migrazione-java`. Java module of this context: `contexts/kernel/` (Maven, Java 21, Spring Boot 3.5.16). Run all commands from that directory unless stated otherwise.
- Upstream legacy source is **not** vendored here. Obtain it with: `git clone https://github.com/aws-samples/aws-mainframe-modernization-carddemo.git upstream && git -C upstream checkout 59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e` (Apache-2.0). All `path:line` references below are relative to that checkout and are linked to the exact commit.
- Analysis tooling (read-only, deterministic): `tools/legacy-analysis/` (README there). Pre-computed outputs: `analysis/` (`deps.json`, `partition.json`, `test-groups.json`, `nondeterminism.json`).
- Rules for every issue: amounts are `BigDecimal` (never `double`/`float`); keep the COBOL behaviour, do not invent idempotency or validations; stay inside the files named in this issue; if the COBOL contradicts a contract written here, stop and comment on the issue instead of guessing.
- Status label: this issue carries `todo`. Replace it with `in-progress` when you start and `done` when all acceptance criteria pass.

## Bounded context reference
- Context: `kernel` (anchor entity `kernel`), definition file [`contexts/kernel/context.yaml`](../context.yaml)
- Context hash (sha256 of `kernel` in `analysis/partition.json`, canonical JSON, reproduce with `python3 scripts/context_hash.py kernel`): `51c642b3b5d088af0043b2dadf3da8db2fea1f961ee4c41e86a86e6e5761e0d6`
- `analysis/partition.json` sha256 `54b42fa669bbccc1c49a14fd2512dc87a91c28360e19d9303a4a2971ef70cb47`; `analysis/deps.json` sha256 `2ae1832e0fb86ebc6bd44deaccf61e76027ec347ba6ad1761812f17b8348f946`; `analysis/test-groups.json` sha256 `1de48d339f225374ffe8fe2f503472ecb74f8e916fd16c0b29f59e23771424f0`
- Owned entities: none; programs in the context: `COBSWAIT`, `CSUTLDTC`.

## Dependency-graph nodes and edges
Node ids: `CTX:` context, `PGM:` program, `ENT:` data entity, `CPY:` copybook, `TRN:` CICS transaction, `JOB:` JCL job/step. Edge kinds follow the method document (`CALL`, `XCTL`, `LINK`, `DATA-R`, `DATA-W`, `COPY`, `EXEC`). Source: `analysis/deps.json`, `analysis/partition.json`.
- Node `PGM:CSUTLDTC` (batch, 127 lines, `app/cbl/CSUTLDTC.cbl`) in `CTX:kernel` (rule `R10`).
- Edge `CALL`: `PGM:CORPT00C` (`transactions`) -> `PGM:CSUTLDTC`.
- Edge `CALL`: `PGM:COTRN02C` (`transactions`) -> `PGM:CSUTLDTC`.

## Cut rules applied
Rule ids are those of `docs/bounded-context-method.md` §2.2 (evidence per program in `analysis/partition-report.md`):
- `R10` - Other batch (writes, or touches >= 2 groups, or none) goes to the batch context.

## Acceptance (execution compliance)
- **Acceptance command:** `acceptance/run-all.sh --issue kernel/03` (from the repository root; the issue is `done` only when it exits 0).
- Execution compliance = the Java system must reproduce, for the same inputs, what the legacy COBOL produced: (a) program output / screens, (b) resulting state of the data entities, (c) MQ messages put on the queues. The oracle is the golden recorded from the legacy program (GnuCOBOL for batch), never a hand-written expectation.
- Oracle class **B - golden to be recorded** from the COBOL with GnuCOBOL: golden issue `?` produces `contexts/kernel/src/test/resources/golden/CSUTLDTC/` once (infrastructure: `?`); do not regenerate afterwards.
- Characterization command: `acceptance/run-all.sh --issue kernel/03`; expected result: Java output (files/records written, return code) equals the golden record by record, non-deterministic fields masked and asserted separately; data state: no entity written (read-only).

## Acceptance

- Test id: `kernel/03` (type `golden-batch`, status `pending-golden`)
- Command: `acceptance/run-all.sh --issue kernel/03`
- Oracle: `none yet`
- Note: date validation subroutine calling the LE service CEEDAYS, which GnuCOBOL does not provide; needs a CEEDAYS stub.
- Done when the command exits 0 with result `PASS`; `PENDING`/`BLOCKED` results always exit non-zero.

(Snippet generated by `acceptance/tools/build_manifest.py` from `acceptance/issue-links.json`.)

## Required reading
Read these before writing code (paths relative to the repository root):
- `docs/migration-plan.md` - overall plan, target architecture, issue order (rule: every issue is verified by its characterization test, see `acceptance/README.md`).
- `docs/bounded-context-method.md` - §2.2 cut rules; §6.1-6.2 test layers; §6.4 masks.
- `contexts/kernel/context.yaml` and `contexts/kernel/README.md` - this context's definition and minimal contract.
- `docs/inconsistencies.md` - register of legacy inconsistencies (do not replicate silently); no entry names this scope directly, scan the register for the entities involved.
- `docs/open-decisions.md` - decisions D1-D18 (see next section).
- `acceptance/README.md` - how the acceptance apparatus (execution compliance) works.

## Open decisions
Decisions recorded in `docs/open-decisions.md`. All of them are decided; those marked **relevant** change how this issue is implemented and must be respected. Where a decision is not yet applied to `analysis/partition.json` (D1/R16, D6), follow the official partition and the contract stated in the decision, and comment on the issue if they conflict.
- **D11** "Batch/report" as a context? (point 6) - **relevant** (see `docs/open-decisions.md#d11` and the ADR in `docs/decisions/`)
- **D14** Assembler and external services (point 13) - **relevant** (see `docs/open-decisions.md#d14` and the ADR in `docs/decisions/`)
- Other decisions (not flagged for this issue): D1, D2, D3, D4, D5, D6, D7, D8, D9, D10, D12, D13, D15, D16, D17, D18.

## Worktree and labels
- Create your isolated worktree: `git worktree add ../wt/kernel-03 -b agent/kernel/03` (one worktree per agent and per issue; never share state between agents).
- Labels: `todo`, `ctx:kernel`, `kind:batch`. `locked:<contract or table>` labels mean only one open issue may hold that lock at a time.

## Dependencies (must be `done` first)
- {{dep:kernel/01}} - Shared core library: COBOL codecs, COMMAREA session model, shared texts

## Status
Label `todo` (states: `todo` / `in-progress` / `done`; special: `pending-golden`, `blocked`, `close-on-publish`).
