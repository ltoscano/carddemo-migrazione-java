---
key: cards/06
title: Port `CBACT02C` - Read and print card data file
labels: done, close-on-publish, ctx:cards, kind:batch
depends: cards/01, cards/02, cards/03, cards/13
order: 84
---
# Port `CBACT02C` - Read and print card data file

## Objective
Port the COBOL batch program **`CBACT02C`** (declared function: *Read and print card data file.*) to Java inside the `cards` bounded context, preserving its observable behaviour.

## Context
- Context: `cards` — partition rule `R8`; evidence: see `analysis/bounded-contexts.md`/`analysis/partition-report.md`.
- Source: [`app/cbl/CBACT02C.cbl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBACT02C.cbl) (144 lines). Type: batch. Transaction: `—`. JCL: [`app/jcl/READCARD.jcl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/jcl/READCARD.jcl).
- Calls: `CEE3ABD`. Called (CALL) by: nobody. Reached by XCTL from: nobody (entry transaction or batch).
- Cross-context accesses:
- none (all data owned by this context)

### Data and control operations (with upstream line)
| Operation | Target | Source |
|---|---|---|
| `READ` | `CARDFILE-FILE` (DD `CARDFILE`) | [`app/cbl/CBACT02C.cbl:93`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBACT02C.cbl#L93) |

### Copybooks used
- `CVACT02Y` — [`app/cpy/CVACT02Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CVACT02Y.cpy) (COPY at [`app/cbl/CBACT02C.cbl:45`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBACT02C.cbl#L45)) — class: kernel

## Contract
**Batch contract.** Spring Batch job `readcardJob` (one step per `EXEC PGM=`; JCL: [`app/jcl/READCARD.jcl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/jcl/READCARD.jcl) step `STEP05`).
Inputs/outputs (JCL DDs): `CARDFILE` → `AWS.M2.CARDDEMO.CARDDATA.VSAM.KSDS`. Job parameters: the JCL `PARM` if any (see JCL). Exit status: 0 = success, non-zero when the COBOL would `CALL 'CEE3ABD'` (abend).
Scheduler context (Control-M / CA7): not scheduled.

## Non-deterministic parts (assert them separately)
- none detected by `analysis/nondeterminism.raw.tsv` for this program

## Suggested steps
1. Create the job/step configuration with a reader per input DD and a writer per output DD; records are parsed with the kernel `FixedRecord` using the copybook layouts above.
2. Port the paragraph logic into a processor/tasklet (keep paragraph names in comments); keep the COBOL ordering of reads/writes (key order, sequential order).
3. Reproduce abnormal termination (`CEE3ABD` calls at 158) as a failed step with a non-zero exit code.
4. Access to entities of other contexts only through their published contracts.

## Acceptance criteria
- [ ] `cd contexts/cards && mvn -q -Dtest='Cbact02C*Test' test` is green and the test class exists.
- [ ] Characterization test(s) compare Java output with the golden fixture/oracle record by record; Fixtures: `contexts/cards/src/test/resources/golden/` (issue {{dep:cards/03}}). If the oracle is missing, the test is committed `@Disabled("oracle missing: <reason>")` and the reason is written in `contexts/cards/README.md` (open point).
- [ ] Every decimal field uses `BigDecimal` with the PIC scale; `rg -n "double|float" contexts/cards/src/main` is empty.
- [ ] Re-run test: running the job twice behaves as the COBOL does (no invented idempotency); rejects/abends reproduce the COBOL exit status.
- [ ] Non-deterministic outputs (timestamps, sequence numbers) are asserted in a separate test method from the deterministic content.

### How to work on this issue (self-contained)
- Repository: `ltoscano/carddemo-migrazione-java`. Java module of this context: `contexts/cards/` (Maven, Java 21, Spring Boot 3.5.16). Run all commands from that directory unless stated otherwise.
- Upstream legacy source is **not** vendored here. Obtain it with: `git clone https://github.com/aws-samples/aws-mainframe-modernization-carddemo.git upstream && git -C upstream checkout 59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e` (Apache-2.0). All `path:line` references below are relative to that checkout and are linked to the exact commit.
- Analysis tooling (read-only, deterministic): `tools/legacy-analysis/` (README there). Pre-computed outputs: `analysis/` (`deps.json`, `partition.json`, `test-groups.json`, `nondeterminism.json`).
- Rules for every issue: amounts are `BigDecimal` (never `double`/`float`); keep the COBOL behaviour, do not invent idempotency or validations; stay inside the files named in this issue; if the COBOL contradicts a contract written here, stop and comment on the issue instead of guessing.
- Status label: this issue carries `todo`. Replace it with `in-progress` when you start and `done` when all acceptance criteria pass.

## Bounded context reference
- Context: `cards` (anchor entity `CARDDATA`), definition file [`contexts/cards/context.yaml`](../context.yaml)
- Context hash (sha256 of `cards` in `analysis/partition.json`, canonical JSON, reproduce with `python3 scripts/context_hash.py cards`): `bc73a546b40068b5606ff5a1071e4b4e5adf0b8c8f27d468ebffe259c798492e`
- `analysis/partition.json` sha256 `54b42fa669bbccc1c49a14fd2512dc87a91c28360e19d9303a4a2971ef70cb47`; `analysis/deps.json` sha256 `2ae1832e0fb86ebc6bd44deaccf61e76027ec347ba6ad1761812f17b8348f946`; `analysis/test-groups.json` sha256 `1de48d339f225374ffe8fe2f503472ecb74f8e916fd16c0b29f59e23771424f0`
- Owned entities: `CARDDATA`; programs in the context: `CBACT02C`, `COCRDLIC`, `COCRDSLC`, `COCRDUPC`.

## Dependency-graph nodes and edges
Node ids: `CTX:` context, `PGM:` program, `ENT:` data entity, `CPY:` copybook, `TRN:` CICS transaction, `JOB:` JCL job/step. Edge kinds follow the method document (`CALL`, `XCTL`, `LINK`, `DATA-R`, `DATA-W`, `COPY`, `EXEC`). Source: `analysis/deps.json`, `analysis/partition.json`.
- Node `PGM:CBACT02C` (batch, 144 lines, `app/cbl/CBACT02C.cbl`) in `CTX:cards` (rule `R8`).
- Edge `CALL`: `PGM:CBACT02C` -> `PGM:CEE3ABD` (`external`, line 158).
- Edge `DATA-R`: `PGM:CBACT02C` -> `ENT:CARDDATA` (owner `cards`).
- Edge `COPY`: `PGM:CBACT02C` -> `CPY:CVACT02Y` (class `kernel`, line 45).
- Edge `EXEC`: `JOB:READCARD/STEP05` (`app/jcl/READCARD.jcl`) -> `PGM:CBACT02C`.

## Cut rules applied
Rule ids are those of `docs/bounded-context-method.md` §2.2 (evidence per program in `analysis/partition-report.md`):
- `R8` - Online/batch program without owned-entity writes follows the entity bound to the domain copybooks it uses.
- `R2` - Entity group: entities written by the same online program, which is the only online writer of at least one, belong to the same group (transitive closure).
- `R4` - Owner of an entity = the context of the group that contains it (only entities with an online writer).

## Acceptance (execution compliance)
- **Acceptance command:** `acceptance/run-all.sh --issue cards/06` (from the repository root; the issue is `done` only when it exits 0).
- Execution compliance = the Java system must reproduce, for the same inputs, what the legacy COBOL produced: (a) program output / screens, (b) resulting state of the data entities, (c) MQ messages put on the queues. The oracle is the golden recorded from the legacy program (GnuCOBOL for batch), never a hand-written expectation.
- Oracle class **A - recorded golden**: `contexts/cards/src/test/resources/golden/CBACT02C/` (`expected.stdout`: 52 lines, sha256 `49fee7f32ca60ee73a9a518f5db3422e94c2553256b09423b3fd60e48cab15dd`, COBOL exit code 0), produced by GnuCOBOL from the legacy program `CBACT02C`.
- Characterization command: `cd contexts/cards && mvn -q -Dtest='Cbact02c*Test' test`; expected result: all tests pass, output identical to the golden (52 lines), fixture integrity verified against `manifest.json`; data state: no entity written (read-only).

## Acceptance

- Test id: `cards/06` (type `golden-batch`, status `ready`)
- Command: `acceptance/run-all.sh --issue cards/06`
- Oracle: `acceptance/golden/CBACT02C/manifest.json` (golden version `bb2732b28ab7`)
- Compares: stdout, return_code
- Done when the command exits 0 with result `PASS`; `PENDING`/`BLOCKED` results always exit non-zero.

(Snippet generated by `acceptance/tools/build_manifest.py` from `acceptance/issue-links.json`.)

## Required reading
Read these before writing code (paths relative to the repository root):
- `docs/migration-plan.md` - overall plan, target architecture, issue order (rule: every issue is verified by its characterization test, see `acceptance/README.md`).
- `docs/bounded-context-method.md` - §2.2 cut rules; §6.1-6.2 test layers; §6.4 masks.
- `contexts/cards/context.yaml` and `contexts/cards/README.md` - this context's definition and minimal contract.
- `docs/inconsistencies.md` - register of legacy inconsistencies (do not replicate silently); no entry names this scope directly, scan the register for the entities involved.
- `docs/open-decisions.md` - decisions D1-D18 (see next section).
- `acceptance/README.md` - how the acceptance apparatus (execution compliance) works.

## Open decisions
Decisions recorded in `docs/open-decisions.md`. All of them are decided; those marked **relevant** change how this issue is implemented and must be respected. Where a decision is not yet applied to `analysis/partition.json` (D1/R16, D6), follow the official partition and the contract stated in the decision, and comment on the issue if they conflict.
- **D4** Missing goldens for the batch programs that write (point 12) - **relevant** (see `docs/open-decisions.md#d4` and the ADR in `docs/decisions/`)
- **D11** "Batch/report" as a context? (point 6) - **relevant** (see `docs/open-decisions.md#d11` and the ADR in `docs/decisions/`)
- **D18** Residuals of the `cards` context (point 18) - **relevant** (see `docs/open-decisions.md#d18` and the ADR in `docs/decisions/`)
- Other decisions (not flagged for this issue): D1, D2, D3, D5, D6, D7, D8, D9, D10, D12, D13, D14, D15, D16, D17.

## Worktree and labels
- Create your isolated worktree: `git worktree add ../wt/cards-06 -b agent/cards/06` (one worktree per agent and per issue; never share state between agents).
- Labels: `done`, `close-on-publish`, `ctx:cards`, `kind:batch`. `locked:<contract or table>` labels mean only one open issue may hold that lock at a time.

## Retroactive tracking
- **close-on-publish**: tracked retroactively: deviation from method (issues before code, §9.2). The work already exists in the tested skeleton: `contexts/cards` (package `dev.migration.cards`, Spring Boot 3.5.16): 18 tests, 17 pass, 1 skipped (`@Disabled` PF-key/BMS characterization stub, no CICS oracle).
- The publish script opens this issue and closes it with a comment linking the commit that contains `contexts/cards/` (sha taken at publish time).

## Dependencies (must be `done` first)
- {{dep:cards/01}} - Bootstrap the `cards` module on the shared core
- {{dep:cards/02}} - Data model for `CARDDATA` (CVACT02Y): table, keys, record mapping
- {{dep:cards/03}} - Golden fixtures for `cards` (generated once from the COBOL)
- {{dep:cards/13}} - Golden fixture for batch program `CBACT02C` (done)

## Status
Label `done` (states: `todo` / `in-progress` / `done`; special: `pending-golden`, `blocked`, `close-on-publish`).
