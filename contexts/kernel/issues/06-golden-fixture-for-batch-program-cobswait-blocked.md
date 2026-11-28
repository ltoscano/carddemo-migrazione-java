---
key: kernel/06
title: Golden fixture for batch program `COBSWAIT` (blocked)
labels: blocked, ctx:kernel, kind:golden
depends: 
order: 2
---
# Golden fixture for batch program `COBSWAIT` (blocked)

## Objective
Record, **once**, the legacy output of the batch program **`COBSWAIT`** as a golden fixture (stdout, return code, resulting dataset state, masked non-deterministic fields) so that the Java port is verified by execution compliance.

## Context
- Program: [`app/cbl/COBSWAIT.cbl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COBSWAIT.cbl) (13 lines), context `kernel`; JCL steps that run it: [`app/jcl/WAITSTEP.jcl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/jcl/WAITSTEP.jcl) (`WAITSTEP/WAIT`).
- Files read/written (SELECT/DD):
- none declared
- Entities written: none.
- Golden status: **`blocked`** - the program calls the assembler routine `MVSWAIT` (`app/asm/MVSWAIT.asm`), which GnuCOBOL cannot execute; the only observable behaviour is the elapsed wait, to be asserted with an injected clock. No fabricated golden.

### Non-deterministic parts (mask and assert separately)
- `N8-config-esterna` at [`app/cbl/COBSWAIT.cbl:36`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COBSWAIT.cbl#L36): `ACCEPT PARM-VALUE FROM SYSIN.`

## Suggested steps
1. Configure `COBSWAIT` under `golden:` in `tools/legacy-analysis/configs/carddemo.yaml` (loader for each input file, `cobc -x -I app/cpy`, `DD_<NAME>` environment) or use `tools/bc-method/tools/gen_golden.sh`.
2. Run `python3 -m legacyscan golden --repo upstream --config tools/legacy-analysis/configs/carddemo.yaml --out contexts/kernel/src/test/resources/golden` twice; the two outputs must be identical.
3. Commit `golden/COBSWAIT/` (inputs, `expected.stdout`, expected dataset dumps, `manifest.json` with SHA-256) and add it to `MANIFEST.sha256`.
4. If the program cannot be run, keep this issue `blocked` and write the reason in `golden/COBSWAIT/README.md`; never create a hand-written expected output.

## Acceptance criteria
- [ ] `sha256sum -c contexts/kernel/src/test/resources/golden/MANIFEST.sha256` passes and lists `COBSWAIT`.
- [ ] Two consecutive generation runs give byte-identical fixtures (`diff -r`).
- [ ] Non-deterministic fields are listed in `manifest.json` with offset/length masks.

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
- Node `PGM:COBSWAIT` (batch, 13 lines, `app/cbl/COBSWAIT.cbl`) in `CTX:kernel` (rule `R10`).
- Edge `CALL`: `PGM:COBSWAIT` -> `PGM:MVSWAIT` (`external`, line 38).
- Edge `EXEC`: `JOB:WAITSTEP/WAIT` (`app/jcl/WAITSTEP.jcl`) -> `PGM:COBSWAIT`.

## Cut rules applied
Rule ids are those of `docs/bounded-context-method.md` §2.2 (evidence per program in `analysis/partition-report.md`):
- `R10` - Other batch (writes, or touches >= 2 groups, or none) goes to the batch context.

## Acceptance (execution compliance)
- **Acceptance command:** `acceptance/run-all.sh --issue kernel/06` (from the repository root; the issue is `done` only when it exits 0).
- Execution compliance = the Java system must reproduce, for the same inputs, what the legacy COBOL produced: (a) program output / screens, (b) resulting state of the data entities, (c) MQ messages put on the queues. The oracle is the golden recorded from the legacy program (GnuCOBOL for batch), never a hand-written expectation.
- Oracle class **B - golden to be recorded** from the COBOL with GnuCOBOL: golden issue `kernel/06` produces `contexts/kernel/src/test/resources/golden/COBSWAIT/` once (infrastructure: `?`); do not regenerate afterwards.
- Characterization command: `acceptance/run-all.sh --issue kernel/06`; expected result: Java output (files/records written, return code) equals the golden record by record, non-deterministic fields masked and asserted separately; data state: no entity written (read-only).

## Acceptance

- Test id: `kernel/06` (type `golden-batch`, status `pending-golden`)
- Command: `acceptance/run-all.sh --issue kernel/06`
- Oracle: `none yet`
- Note: utility that only waits (MVSWAIT assembler); no observable output to compare.
- Done when the command exits 0 with result `PASS`; `PENDING`/`BLOCKED` results always exit non-zero.

(Snippet generated by `acceptance/tools/build_manifest.py` from `acceptance/issue-links.json`.)

## Required reading
Read these before writing code (paths relative to the repository root):
- `docs/migration-plan.md` - overall plan, target architecture, issue order (rule: every issue is verified by its characterization test, see `acceptance/README.md`).
- `docs/bounded-context-method.md` - §6.3 Golden fixtures; §6.4 non-deterministic parts and masks.
- `contexts/kernel/context.yaml` and `contexts/kernel/README.md` - this context's definition and minimal contract.
- `docs/inconsistencies.md` - register of legacy inconsistencies (do not replicate silently): INC-NAM-02 — Naming prefixes not respected.
- `docs/open-decisions.md` - decisions D1-D18 (see next section).
- `acceptance/README.md` - how the acceptance apparatus (execution compliance) works.

## Open decisions
Decisions recorded in `docs/open-decisions.md`. All of them are decided; those marked **relevant** change how this issue is implemented and must be respected. Where a decision is not yet applied to `analysis/partition.json` (D1/R16, D6), follow the official partition and the contract stated in the decision, and comment on the issue if they conflict.
- **D4** Missing goldens for the batch programs that write (point 12) - **relevant** (see `docs/open-decisions.md#d4` and the ADR in `docs/decisions/`)
- **D11** "Batch/report" as a context? (point 6) - **relevant** (see `docs/open-decisions.md#d11` and the ADR in `docs/decisions/`)
- **D14** Assembler and external services (point 13) - **relevant** (see `docs/open-decisions.md#d14` and the ADR in `docs/decisions/`)
- Other decisions (not flagged for this issue): D1, D2, D3, D5, D6, D7, D8, D9, D10, D12, D13, D15, D16, D17, D18.

## Worktree and labels
- Create your isolated worktree: `git worktree add ../wt/kernel-06 -b agent/kernel/06` (one worktree per agent and per issue; never share state between agents).
- Labels: `blocked`, `ctx:kernel`, `kind:golden`. `locked:<contract or table>` labels mean only one open issue may hold that lock at a time.

## Dependencies (must be `done` first)
- none

## Status
Label `blocked` (states: `todo` / `in-progress` / `done`; special: `pending-golden`, `blocked`, `close-on-publish`).
