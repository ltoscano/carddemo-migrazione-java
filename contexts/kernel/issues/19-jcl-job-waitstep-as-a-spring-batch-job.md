---
key: kernel/19
title: JCL job `WAITSTEP` as a Spring Batch job
labels: todo, ctx:kernel, kind:job
depends: kernel/02, kernel/06
order: 63
---
# JCL job `WAITSTEP` as a Spring Batch job

## Objective
Reproduce the JCL job **`WAITSTEP`** (app/jcl/WAITSTEP.jcl) in the `kernel` context as a Spring Batch job (one step per `EXEC`), keeping the DD-to-dataset mapping, the order of the steps and the return-code behaviour.

## Context
- JCL: [`app/jcl/WAITSTEP.jcl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/jcl/WAITSTEP.jcl). Programs executed: `COBSWAIT`. Entities touched through DDs: none.
- Scheduler (Control-M / CA7): folder `MONTHLY-InterestCalculation`, waits for `MONTHLY-InterestCalculation-COMBTRAN`, signals `MONTHLY-InterestCalculation-WAITSTEP`.

| Step | Program / proc | PARM | DDs (dataset) |
|---|---|---|---|
| `WAIT` | `COBSWAIT` |  | `STEPLIB`→`AWS.M2.CARDDEMO.LOADLIB` |

- Utility steps (IDCAMS DEFINE/REPRO, SORT, IEFBR14) have no COBOL oracle: they map to Flyway/SQL operations or a Spring Batch tasklet; keep the dataset names as logical repository names (see `docs/inconsistencies.md`, INC-NAM-05 for DD aliases).

## Suggested steps
1. One Spring Batch `Job` named `waitstepJob` with a `Step` per JCL step, in the same order; `PARM` becomes a job parameter.
2. Map each DD to a repository/table or a file resource through configuration, never hardcoded paths.
3. Translate the return codes (`COND` / abend) into the job exit status.

## Acceptance criteria
- [ ] `cd contexts/kernel && mvn -q -Dtest='*WaitstepJobTest' test` is green.
- [ ] The job runs the steps in the JCL order (asserted from the step execution names).
- [ ] Output datasets/tables equal the golden of the programs executed (golden issues in the dependencies); utility-only jobs: row counts equal the input fixture line counts.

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
- Node `CTX:kernel` with 2 program nodes: `PGM:COBSWAIT`, `PGM:CSUTLDTC`.
- Cross-context edge `CALL`: `PGM:CORPT00C` (`CTX:transactions`) -> `PGM:CSUTLDTC` (`CTX:kernel`), `app/cbl/CORPT00C.cbl:392`.
- Cross-context edge `CALL`: `PGM:COTRN02C` (`CTX:transactions`) -> `PGM:CSUTLDTC` (`CTX:kernel`), `app/cbl/COTRN02C.cbl:393`.

## Cut rules applied
Rule ids are those of `docs/bounded-context-method.md` §2.2 (evidence per program in `analysis/partition-report.md`):
- `R10` - Other batch (writes, or touches >= 2 groups, or none) goes to the batch context.

## Acceptance (execution compliance)
- **Acceptance command:** `acceptance/run-all.sh --issue kernel/19` (from the repository root; the issue is `done` only when it exits 0).
- Execution compliance = the Java system must reproduce, for the same inputs, what the legacy COBOL produced: (a) program output / screens, (b) resulting state of the data entities, (c) MQ messages put on the queues. The oracle is the golden recorded from the legacy program (GnuCOBOL for batch), never a hand-written expectation.
- Oracle: structural (module builds, packages, tables/keys match the copybook layouts and the golden record lengths); no behavioural oracle needed for this issue kind (`job`).
- Characterization command: `acceptance/run-all.sh --issue kernel/19`; expected result: exit 0.

## Acceptance

- Test id: `kernel/19` (type `golden-batch`, status `pending-golden`)
- Command: `acceptance/run-all.sh --issue kernel/19`
- Oracle: `none yet`
- Note: no legacy oracle for job WAITSTEP: utility/IDCAMS/SORT/FTP steps or programs without golden (steps: COBSWAIT).
- Done when the command exits 0 with result `PASS`; `PENDING`/`BLOCKED` results always exit non-zero.

(Snippet generated by `acceptance/tools/build_manifest.py` from `acceptance/issue-links.json`.)

## Required reading
Read these before writing code (paths relative to the repository root):
- `docs/migration-plan.md` - overall plan, target architecture, issue order (rule: every issue is verified by its characterization test, see `acceptance/README.md`).
- `docs/bounded-context-method.md` - §2.2 cut rules.
- `contexts/kernel/context.yaml` and `contexts/kernel/README.md` - this context's definition and minimal contract.
- `docs/inconsistencies.md` - register of legacy inconsistencies (do not replicate silently): INC-NAM-02 — Naming prefixes not respected.
- `docs/open-decisions.md` - decisions D1-D18 (see next section).
- `acceptance/README.md` - how the acceptance apparatus (execution compliance) works.

## Open decisions
Decisions recorded in `docs/open-decisions.md`. All of them are decided; those marked **relevant** change how this issue is implemented and must be respected. Where a decision is not yet applied to `analysis/partition.json` (D1/R16, D6), follow the official partition and the contract stated in the decision, and comment on the issue if they conflict.
- **D11** "Batch/report" as a context? (point 6) - **relevant** (see `docs/open-decisions.md#d11` and the ADR in `docs/decisions/`)
- **D14** Assembler and external services (point 13) - **relevant** (see `docs/open-decisions.md#d14` and the ADR in `docs/decisions/`)
- **D15** Global ddname -> DSN inference (point 14) - **relevant** (see `docs/open-decisions.md#d15` and the ADR in `docs/decisions/`)
- **D17** Scheduler Control-M vs CA7 (point 16) - **relevant** (see `docs/open-decisions.md#d17` and the ADR in `docs/decisions/`)
- Other decisions (not flagged for this issue): D1, D2, D3, D4, D5, D6, D7, D8, D9, D10, D12, D13, D16, D18.

## Worktree and labels
- Create your isolated worktree: `git worktree add ../wt/kernel-19 -b agent/kernel/19` (one worktree per agent and per issue; never share state between agents).
- Labels: `todo`, `ctx:kernel`, `kind:job`. `locked:<contract or table>` labels mean only one open issue may hold that lock at a time.

## Dependencies (must be `done` first)
- {{dep:kernel/02}} - Port `COBSWAIT` - UTILITY PROGRAM TO WAIT
- {{dep:kernel/06}} - Golden fixture for batch program `COBSWAIT` (blocked)

## Status
Label `todo` (states: `todo` / `in-progress` / `done`; special: `pending-golden`, `blocked`, `close-on-publish`).
