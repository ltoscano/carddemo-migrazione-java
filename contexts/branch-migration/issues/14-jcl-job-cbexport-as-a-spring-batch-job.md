---
key: branch-migration/14
title: JCL job `CBEXPORT` as a Spring Batch job
labels: pending-golden, ctx:branch-migration, kind:job
depends: branch-migration/05, accounts/03, accounts/02, transactions/02, transactions/05, cards/02, branch-migration/02, branch-migration/01, branch-migration/12
order: 80
---
# JCL job `CBEXPORT` as a Spring Batch job

## Objective
Reproduce the JCL job **`CBEXPORT`** (app/jcl/CBEXPORT.jcl) in the `branch-migration` context as a Spring Batch job (one step per `EXEC`), keeping the DD-to-dataset mapping, the order of the steps and the return-code behaviour.

## Context
- JCL: [`app/jcl/CBEXPORT.jcl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/jcl/CBEXPORT.jcl). Programs executed: `CBEXPORT`. Entities touched through DDs: `CUSTDATA`, `ACCTDATA`, `CARDXREF`, `TRANSACT`, `CARDDATA`, `EXPORT`.
- Not present in the Control-M / CA7 definitions of the repository.

| Step | Program / proc | PARM | DDs (dataset) |
|---|---|---|---|
| `STEP01` | `IDCAMS` |  |  |
| `STEP02` | `CBEXPORT` |  | `STEPLIB`→`AWS.M2.CARDDEMO.LOADLIB`, `CUSTFILE`→`AWS.M2.CARDDEMO.CUSTDATA.VSAM.KSDS`, `ACCTFILE`→`AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS`, `XREFFILE`→`AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS`, `TRANSACT`→`AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS |

- Utility steps (IDCAMS DEFINE/REPRO, SORT, IEFBR14) have no COBOL oracle: they map to Flyway/SQL operations or a Spring Batch tasklet; keep the dataset names as logical repository names (see `docs/inconsistencies.md`, INC-NAM-05 for DD aliases).

## Suggested steps
1. One Spring Batch `Job` named `cbexportJob` with a `Step` per JCL step, in the same order; `PARM` becomes a job parameter.
2. Map each DD to a repository/table or a file resource through configuration, never hardcoded paths.
3. Translate the return codes (`COND` / abend) into the job exit status.

## Acceptance criteria
- [ ] `cd contexts/branch-migration && mvn -q -Dtest='*CbexportJobTest' test` is green.
- [ ] The job runs the steps in the JCL order (asserted from the step execution names).
- [ ] Output datasets/tables equal the golden of the programs executed (golden issues in the dependencies); utility-only jobs: row counts equal the input fixture line counts.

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
- Node `CTX:branch-migration` with 2 program nodes: `PGM:CBEXPORT`, `PGM:CBIMPORT`.
- Contract edge: `CTX:branch-migration` consumes `ENT:ACCTDATA` from `CTX:accounts` (read).
- Contract edge: `CTX:branch-migration` consumes `ENT:CUSTDATA` from `CTX:accounts` (read).
- Contract edge: `CTX:branch-migration` consumes `ENT:CARDDATA` from `CTX:cards` (read).
- Contract edge: `CTX:branch-migration` consumes `ENT:CARDXREF` from `CTX:transactions` (read).
- Contract edge: `CTX:branch-migration` consumes `ENT:TRANSACT` from `CTX:transactions` (read).

## Cut rules applied
Rule ids are those of `docs/bounded-context-method.md` §2.2 (evidence per program in `analysis/partition-report.md`):
- `R5` - Online program writing entities of one group belongs to that context.
- `R8` - Online/batch program without owned-entity writes follows the entity bound to the domain copybooks it uses.
- `R2` - Entity group: entities written by the same online program, which is the only online writer of at least one, belong to the same group (transitive closure).
- `R4` - Owner of an entity = the context of the group that contains it (only entities with an online writer).

## Acceptance (execution compliance)
- **Acceptance command:** `acceptance/run-all.sh --issue branch-migration/14` (from the repository root; the issue is `done` only when it exits 0).
- Execution compliance = the Java system must reproduce, for the same inputs, what the legacy COBOL produced: (a) program output / screens, (b) resulting state of the data entities, (c) MQ messages put on the queues. The oracle is the golden recorded from the legacy program (GnuCOBOL for batch), never a hand-written expectation.
- Oracle: structural (module builds, packages, tables/keys match the copybook layouts and the golden record lengths); no behavioural oracle needed for this issue kind (`job`).
- Characterization command: `acceptance/run-all.sh --issue branch-migration/14`; expected result: exit 0.

## Acceptance

- Test id: `branch-migration/14` (type `golden-batch`, status `pending-golden`)
- Command: `acceptance/run-all.sh --issue branch-migration/14`
- Oracle: `none yet`
- Note: export with N1/N5/N6 nondeterminism (timestamps, sequence) and EXPORT layout: masks not defined yet (D4).
- Done when the command exits 0 with result `PASS`; `PENDING`/`BLOCKED` results always exit non-zero.

(Snippet generated by `acceptance/tools/build_manifest.py` from `acceptance/issue-links.json`.)

## Required reading
Read these before writing code (paths relative to the repository root):
- `docs/migration-plan.md` - overall plan, target architecture, issue order (rule: every issue is verified by its characterization test, see `acceptance/README.md`).
- `docs/bounded-context-method.md` - §2.2 cut rules.
- `contexts/branch-migration/context.yaml` and `contexts/branch-migration/README.md` - this context's definition and minimal contract.
- `docs/inconsistencies.md` - register of legacy inconsistencies (do not replicate silently): INC-DOC-06 — Twenty JCL not cited in the README; INC-DEP-02 — CBIMPORT.jcl does not define the DD CARDOUT used by the program; INC-NAM-05 — Same VSAM files with different DD names across programs.
- `docs/open-decisions.md` - decisions D1-D18 (see next section).
- `acceptance/README.md` - how the acceptance apparatus (execution compliance) works.

## Open decisions
Decisions recorded in `docs/open-decisions.md`. All of them are decided; those marked **relevant** change how this issue is implemented and must be respected. Where a decision is not yet applied to `analysis/partition.json` (D1/R16, D6), follow the official partition and the contract stated in the decision, and comment on the issue if they conflict.
- **D6** Owner of CARDXREF / CXACAIX (point 1) - **relevant** (see `docs/open-decisions.md#d6` and the ADR in `docs/decisions/`)
- **D11** "Batch/report" as a context? (point 6) - **relevant** (see `docs/open-decisions.md#d11` and the ADR in `docs/decisions/`)
- **D15** Global ddname -> DSN inference (point 14) - **relevant** (see `docs/open-decisions.md#d15` and the ADR in `docs/decisions/`)
- **D17** Scheduler Control-M vs CA7 (point 16) - **relevant** (see `docs/open-decisions.md#d17` and the ADR in `docs/decisions/`)
- Other decisions (not flagged for this issue): D1, D2, D3, D4, D5, D7, D8, D9, D10, D12, D13, D14, D16, D18.

## Worktree and labels
- Create your isolated worktree: `git worktree add ../wt/branch-migration-14 -b agent/branch-migration/14` (one worktree per agent and per issue; never share state between agents).
- Labels: `pending-golden`, `ctx:branch-migration`, `kind:job`. `locked:<contract or table>` labels mean only one open issue may hold that lock at a time.

## Dependencies (must be `done` first)
- {{dep:branch-migration/05}} - Port `CBEXPORT` - Export Customer Data for Branch Migration Reads normali
- {{dep:accounts/03}} - Data model for `CUSTDATA` (CUSTREC): table, keys, record mapping
- {{dep:accounts/02}} - Data model for `ACCTDATA` (CVACT01Y): table, keys, record mapping
- {{dep:transactions/02}} - Data model for `CARDXREF` (CVACT03Y): table, keys, record mapping
- {{dep:transactions/05}} - Data model for `TRANSACT` (CVTRA05Y): table, keys, record mapping
- {{dep:cards/02}} - Data model for `CARDDATA` (CVACT02Y): table, keys, record mapping
- {{dep:branch-migration/02}} - Data model for `EXPORT` (CVEXPORT): table, keys, record mapping
- {{dep:branch-migration/01}} - Bootstrap the `branch-migration` module on the shared core
- {{dep:branch-migration/12}} - Golden fixture for batch program `CBEXPORT` (pending-golden)

## Status
Label `pending-golden` (states: `todo` / `in-progress` / `done`; special: `pending-golden`, `blocked`, `close-on-publish`).
