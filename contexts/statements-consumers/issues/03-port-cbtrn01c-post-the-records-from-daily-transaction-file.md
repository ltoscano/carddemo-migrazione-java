---
key: statements-consumers/03
title: Port `CBTRN01C` - Post the records from daily transaction file
labels: todo, ctx:statements-consumers, kind:batch
depends: statements-consumers/01, accounts/02, cards/02, transactions/02, accounts/03, transactions/05, statements-consumers/02, statements-consumers/07
order: 95
---
# Port `CBTRN01C` - Post the records from daily transaction file

## Objective
Port the COBOL batch program **`CBTRN01C`** (declared function: *Post the records from daily transaction file.*) to Java inside the `statements-consumers` bounded context, preserving its observable behaviour.

## Context
- Context: `statements-consumers` — partition rule `R8x`; evidence: see `analysis/bounded-contexts.md`/`analysis/partition-report.md`.
- Source: [`app/cbl/CBTRN01C.cbl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBTRN01C.cbl) (415 lines). Type: batch. Transaction: `—`. JCL: —.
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
| `READ` | `ACCOUNT-FILE` (DD `ACCTFILE`) | [`app/cbl/CBTRN01C.cbl:243`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBTRN01C.cbl#L243) |
| `READ` | `DALYTRAN-FILE` (DD `DALYTRAN`) | [`app/cbl/CBTRN01C.cbl:203`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBTRN01C.cbl#L203) |
| `READ` | `XREF-FILE` (DD `XREFFILE`) | [`app/cbl/CBTRN01C.cbl:229`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBTRN01C.cbl#L229) |

### Copybooks used
- `CVACT01Y` — [`app/cpy/CVACT01Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CVACT01Y.cpy) (COPY at [`app/cbl/CBTRN01C.cbl:119`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBTRN01C.cbl#L119)) — class: kernel
- `CVACT02Y` — [`app/cpy/CVACT02Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CVACT02Y.cpy) (COPY at [`app/cbl/CBTRN01C.cbl:114`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBTRN01C.cbl#L114)) — class: kernel
- `CVACT03Y` — [`app/cpy/CVACT03Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CVACT03Y.cpy) (COPY at [`app/cbl/CBTRN01C.cbl:109`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBTRN01C.cbl#L109)) — class: kernel
- `CVCUS01Y` — [`app/cpy/CVCUS01Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CVCUS01Y.cpy) (COPY at [`app/cbl/CBTRN01C.cbl:104`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBTRN01C.cbl#L104)) — class: kernel
- `CVTRA05Y` — [`app/cpy/CVTRA05Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CVTRA05Y.cpy) (COPY at [`app/cbl/CBTRN01C.cbl:124`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBTRN01C.cbl#L124)) — class: kernel
- `CVTRA06Y` — [`app/cpy/CVTRA06Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CVTRA06Y.cpy) (COPY at [`app/cbl/CBTRN01C.cbl:99`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBTRN01C.cbl#L99)) — class: boundary

## Contract
**Batch contract.** Spring Batch job `cbtrn01cJob` (one step per `EXEC PGM=`; JCL: none — no JCL in `app/jcl` runs this program).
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
3. Reproduce abnormal termination (`CEE3ABD` calls at 473) as a failed step with a non-zero exit code.
4. Access to entities of other contexts only through their published contracts.

## Acceptance criteria
- [ ] `cd contexts/statements-consumers && mvn -q -Dtest='Cbtrn01C*Test' test` is green and the test class exists.
- [ ] Characterization test(s) compare Java output with the golden fixture/oracle record by record; Fixtures: `contexts/statements-consumers/src/test/resources/golden/` (issue {{dep:statements-consumers/02}}). If the oracle is missing, the test is committed `@Disabled("oracle missing: <reason>")` and the reason is written in `contexts/statements-consumers/README.md` (open point).
- [ ] Every decimal field uses `BigDecimal` with the PIC scale; `rg -n "double|float" contexts/statements-consumers/src/main` is empty.
- [ ] Re-run test: running the job twice behaves as the COBOL does (no invented idempotency); rejects/abends reproduce the COBOL exit status.
- [ ] Non-deterministic outputs (timestamps, sequence numbers) are asserted in a separate test method from the deterministic content.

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
- **Acceptance command:** `acceptance/run-all.sh --issue statements-consumers/03` (from the repository root; the issue is `done` only when it exits 0).
- Execution compliance = the Java system must reproduce, for the same inputs, what the legacy COBOL produced: (a) program output / screens, (b) resulting state of the data entities, (c) MQ messages put on the queues. The oracle is the golden recorded from the legacy program (GnuCOBOL for batch), never a hand-written expectation.
- Oracle class **B - golden to be recorded** from the COBOL with GnuCOBOL: golden issue `statements-consumers/07` produces `contexts/statements-consumers/src/test/resources/golden/CBTRN01C/` once (infrastructure: `statements-consumers/02`); do not regenerate afterwards.
- Characterization command: `acceptance/run-all.sh --issue statements-consumers/03`; expected result: Java output (files/records written, return code) equals the golden record by record, non-deterministic fields masked and asserted separately; data state: no entity written (read-only).

## Acceptance

- Test id: `statements-consumers/03` (type `golden-batch`, status `pending-golden`)
- Command: `acceptance/run-all.sh --issue statements-consumers/03`
- Oracle: `none yet`
- Decisions: D4 (see docs/open-decisions.md)
- Note: not generated yet (D4): reads DALYTRAN/CUSTFILE/XREFFILE/CARDFILE/ACCTFILE/TRANFILE; feasible with the existing loaders.
- Done when the command exits 0 with result `PASS`; `PENDING`/`BLOCKED` results always exit non-zero.

(Snippet generated by `acceptance/tools/build_manifest.py` from `acceptance/issue-links.json`.)

## Required reading
Read these before writing code (paths relative to the repository root):
- `docs/migration-plan.md` - overall plan, target architecture, issue order (rule: every issue is verified by its characterization test, see `acceptance/README.md`).
- `docs/bounded-context-method.md` - §2.2 cut rules; §6.1-6.2 test layers; §6.4 masks.
- `contexts/statements-consumers/context.yaml` and `contexts/statements-consumers/README.md` - this context's definition and minimal contract.
- `docs/inconsistencies.md` - register of legacy inconsistencies (do not replicate silently): INC-DEP-01 — CBTRN01C has no JCL and no callers; INC-NAM-05 — Same VSAM files with different DD names across programs.
- `docs/open-decisions.md` - decisions D1-D18 (see next section).
- `acceptance/README.md` - how the acceptance apparatus (execution compliance) works.

## Open decisions
Decisions recorded in `docs/open-decisions.md`. All of them are decided; those marked **relevant** change how this issue is implemented and must be respected. Where a decision is not yet applied to `analysis/partition.json` (D1/R16, D6), follow the official partition and the contract stated in the decision, and comment on the issue if they conflict.
- **D9** Orphan CBTRN01C (point 3) - **relevant** (see `docs/open-decisions.md#d9` and the ADR in `docs/decisions/`)
- **D11** "Batch/report" as a context? (point 6) - **relevant** (see `docs/open-decisions.md#d11` and the ADR in `docs/decisions/`)
- Other decisions (not flagged for this issue): D1, D2, D3, D4, D5, D6, D7, D8, D10, D12, D13, D14, D15, D16, D17, D18.

## Worktree and labels
- Create your isolated worktree: `git worktree add ../wt/statements-consumers-03 -b agent/statements-consumers/03` (one worktree per agent and per issue; never share state between agents).
- Labels: `todo`, `ctx:statements-consumers`, `kind:batch`. `locked:<contract or table>` labels mean only one open issue may hold that lock at a time.

## Dependencies (must be `done` first)
- {{dep:statements-consumers/01}} - Bootstrap the `statements-consumers` module on the shared core
- {{dep:accounts/02}} - Data model for `ACCTDATA` (CVACT01Y): table, keys, record mapping
- {{dep:cards/02}} - Data model for `CARDDATA` (CVACT02Y): table, keys, record mapping
- {{dep:transactions/02}} - Data model for `CARDXREF` (CVACT03Y): table, keys, record mapping
- {{dep:accounts/03}} - Data model for `CUSTDATA` (CUSTREC): table, keys, record mapping
- {{dep:transactions/05}} - Data model for `TRANSACT` (CVTRA05Y): table, keys, record mapping
- {{dep:statements-consumers/02}} - Golden fixtures for `statements-consumers` (generated once from the COBOL)
- {{dep:statements-consumers/07}} - Golden fixture for batch program `CBTRN01C` (pending-golden)

## Status
Label `todo` (states: `todo` / `in-progress` / `done`; special: `pending-golden`, `blocked`, `close-on-publish`).
