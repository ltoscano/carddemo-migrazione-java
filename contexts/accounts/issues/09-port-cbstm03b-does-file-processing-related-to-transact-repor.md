---
key: accounts/09
title: Port `CBSTM03B` - Does file processing related to Transact Report
labels: todo, ctx:accounts, kind:batch
depends: accounts/01, accounts/02, transactions/02, accounts/03, accounts/05, accounts/28
order: 67
---
# Port `CBSTM03B` - Does file processing related to Transact Report

## Objective
Port the COBOL batch program **`CBSTM03B`** (declared function: *Does file processing related to Transact Report*) to Java inside the `accounts` bounded context, preserving its observable behaviour.

## Context
- Context: `accounts` — partition rule `R12`; evidence: see `analysis/bounded-contexts.md`/`analysis/partition-report.md`.
- Source: [`app/cbl/CBSTM03B.CBL`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBSTM03B.CBL) (162 lines). Type: batch. Transaction: `—`. JCL: —.
- Calls: none. Called (CALL) by: `CBSTM03A`. Reached by XCTL from: nobody (entry transaction or batch).
- Cross-context accesses:
- `CARDXREF` (read) is owned by context `transactions` → use that context's published contract (see its issue {{dep:transactions/02}})

### Data and control operations (with upstream line)
| Operation | Target | Source |
|---|---|---|
| `READ` | `ACCT-FILE` (DD `ACCTFILE`) | [`app/cbl/CBSTM03B.CBL:215`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBSTM03B.CBL#L215) |
| `READ` | `CUST-FILE` (DD `CUSTFILE`) | [`app/cbl/CBSTM03B.CBL:190`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBSTM03B.CBL#L190) |
| `READ` | `TRNX-FILE` (DD `TRNXFILE`) | [`app/cbl/CBSTM03B.CBL:141`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBSTM03B.CBL#L141) |
| `READ` | `XREF-FILE` (DD `XREFFILE`) | [`app/cbl/CBSTM03B.CBL:165`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBSTM03B.CBL#L165) |

### Copybooks used


## Contract
**Batch contract.** Spring Batch job `cbstm03bJob` (one step per `EXEC PGM=`; JCL: none — no JCL in `app/jcl` runs this program).
Inputs/outputs (JCL DDs): n/a. Job parameters: the JCL `PARM` if any (see JCL). Exit status: 0 = success, non-zero when the COBOL would `CALL 'CEE3ABD'` (abend).
Scheduler context (Control-M / CA7): not scheduled.

## Non-deterministic parts (assert them separately)
- none detected by `analysis/nondeterminism.raw.tsv` for this program

## Known inconsistencies touching this program
See `docs/inconsistencies.md` for the full entries (evidence, risk, proposed Java solution):
- INC-DEP-01 — CBTRN01C has no JCL and no callers
- INC-NAM-05 — Same VSAM files with different DD names across programs

## Suggested steps
1. Create the job/step configuration with a reader per input DD and a writer per output DD; records are parsed with the kernel `FixedRecord` using the copybook layouts above.
2. Port the paragraph logic into a processor/tasklet (keep paragraph names in comments); keep the COBOL ordering of reads/writes (key order, sequential order).
3. Reproduce abnormal termination (`CEE3ABD` calls at ) as a failed step with a non-zero exit code.
4. Access to entities of other contexts only through their published contracts.

## Acceptance criteria
- [ ] `cd contexts/accounts && mvn -q -Dtest='Cbstm03B*Test' test` is green and the test class exists.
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
- Node `PGM:CBSTM03B` (batch, 162 lines, `app/cbl/CBSTM03B.CBL`) in `CTX:accounts` (rule `R12`).
- Edge `CALL`: `PGM:CBSTM03A` (`accounts`) -> `PGM:CBSTM03B`.
- Edge `DATA-R`: `PGM:CBSTM03B` -> `ENT:ACCTDATA` (owner `accounts`).
- Edge `DATA-R`: `PGM:CBSTM03B` -> `ENT:CARDXREF` (owner `transactions`; **cross-context**).
- Edge `DATA-R`: `PGM:CBSTM03B` -> `ENT:CUSTDATA` (owner `accounts`).
  - evidence `DATA-R` ACCTDATA->TRANSACT: `app/cbl/CBSTM03B.CBL:165`

## Cut rules applied
Rule ids are those of `docs/bounded-context-method.md` §2.2 (evidence per program in `analysis/partition-report.md`):
- `R12` - Optional module: one context per module directory.
- `R6` - Read-only online program (or entity without writer) follows the largest number of distinct entities read.
- `R2` - Entity group: entities written by the same online program, which is the only online writer of at least one, belong to the same group (transitive closure).
- `R4` - Owner of an entity = the context of the group that contains it (only entities with an online writer).
- `R14` - Cross-context read: edge DATA-R.

## Acceptance (execution compliance)
- **Acceptance command:** `acceptance/run-all.sh --issue accounts/09` (from the repository root; the issue is `done` only when it exits 0).
- Execution compliance = the Java system must reproduce, for the same inputs, what the legacy COBOL produced: (a) program output / screens, (b) resulting state of the data entities, (c) MQ messages put on the queues. The oracle is the golden recorded from the legacy program (GnuCOBOL for batch), never a hand-written expectation.
- Oracle class **B - golden to be recorded** from the COBOL with GnuCOBOL: golden issue `accounts/28` produces `contexts/accounts/src/test/resources/golden/CBSTM03B/` once (infrastructure: `accounts/05`); do not regenerate afterwards.
- Characterization command: `acceptance/run-all.sh --issue accounts/09`; expected result: Java output (files/records written, return code) equals the golden record by record, non-deterministic fields masked and asserted separately; data state: no entity written (read-only).

## Acceptance

- Test id: `accounts/09` (type `golden-batch`, status `pending-golden`)
- Command: `acceptance/run-all.sh --issue accounts/09`
- Oracle: `none yet`
- Decisions: D1, D4 (see docs/open-decisions.md)
- Note: called by CBSTM03A; same CREASTMT prerequisite (D4).
- Done when the command exits 0 with result `PASS`; `PENDING`/`BLOCKED` results always exit non-zero.

(Snippet generated by `acceptance/tools/build_manifest.py` from `acceptance/issue-links.json`.)

## Required reading
Read these before writing code (paths relative to the repository root):
- `docs/migration-plan.md` - overall plan, target architecture, issue order (rule: every issue is verified by its characterization test, see `acceptance/README.md`).
- `docs/bounded-context-method.md` - §2.2 cut rules; §6.1-6.2 test layers; §6.4 masks.
- `contexts/accounts/context.yaml` and `contexts/accounts/README.md` - this context's definition and minimal contract.
- `docs/inconsistencies.md` - register of legacy inconsistencies (do not replicate silently): INC-DEP-01 — CBTRN01C has no JCL and no callers; INC-NAM-05 — Same VSAM files with different DD names across programs.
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
- Create your isolated worktree: `git worktree add ../wt/accounts-09 -b agent/accounts/09` (one worktree per agent and per issue; never share state between agents).
- Labels: `todo`, `ctx:accounts`, `kind:batch`. `locked:<contract or table>` labels mean only one open issue may hold that lock at a time.

## Dependencies (must be `done` first)
- {{dep:accounts/01}} - Bootstrap the `accounts` module on the shared core
- {{dep:accounts/02}} - Data model for `ACCTDATA` (CVACT01Y): table, keys, record mapping
- {{dep:transactions/02}} - Data model for `CARDXREF` (CVACT03Y): table, keys, record mapping
- {{dep:accounts/03}} - Data model for `CUSTDATA` (CUSTREC): table, keys, record mapping
- {{dep:accounts/05}} - Golden fixtures for `accounts` (generated once from the COBOL)
- {{dep:accounts/28}} - Golden fixture for batch program `CBSTM03B` (pending-golden)

## Status
Label `todo` (states: `todo` / `in-progress` / `done`; special: `pending-golden`, `blocked`, `close-on-publish`).
