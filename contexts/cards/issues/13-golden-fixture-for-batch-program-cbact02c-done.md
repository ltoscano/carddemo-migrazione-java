---
key: cards/13
title: Golden fixture for batch program `CBACT02C` (done)
labels: done, close-on-publish, ctx:cards, kind:golden
depends: cards/01, cards/03
order: 22
---
# Golden fixture for batch program `CBACT02C` (done)

## Objective
Record, **once**, the legacy output of the batch program **`CBACT02C`** as a golden fixture (stdout, return code, resulting dataset state, masked non-deterministic fields) so that the Java port is verified by execution compliance.

## Context
- Program: [`app/cbl/CBACT02C.cbl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBACT02C.cbl) (144 lines), context `cards`; JCL steps that run it: [`app/jcl/READCARD.jcl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/jcl/READCARD.jcl) (`READCARD/STEP05`).
- Files read/written (SELECT/DD):
  - `CARDFILE` (SEQUENTIAL, file `CARDFILE-FILE`)
- Entities written: none.
- Golden status: **`done`** - golden recorded with cobc (GnuCOBOL) 3.2.0 and stored in `acceptance/golden/CBACT02C/` (inputs, `expected/`, `manifest.json` with SHA-256, `golden_version` bb2732b28ab7...; indexed by `acceptance/golden/GOLDEN.sha256`). Retroactive: the issue is closed on publish together with `acceptance/`.

### Non-deterministic parts (mask and assert separately)
- none detected by `analysis/nondeterminism.raw.tsv`

## Suggested steps
The golden already exists in `acceptance/golden/CBACT02C/`. Do not regenerate it (see `acceptance/README.md`).
1. Verify the recorded fixture: `sha256sum -c` on the `CBACT02C` lines of `acceptance/golden/GOLDEN.sha256` (the harness does it before every run).
2. Regeneration is allowed only through a dedicated golden-change issue: `acceptance/tools/golden/gen-golden.sh --program CBACT02C` (two runs must be byte-identical).

## Acceptance criteria
- [ ] the acceptance command of this issue (section *Acceptance* below) does not report golden drift (`GOLDEN.sha256` verified).
- [ ] `acceptance/golden/CBACT02C/manifest.json` lists the non-deterministic fields masked (`stdout_masks`).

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
- **Acceptance command:** `acceptance/run-all.sh --issue cards/13` (from the repository root; the issue is `done` only when it exits 0).
- Execution compliance = the Java system must reproduce, for the same inputs, what the legacy COBOL produced: (a) program output / screens, (b) resulting state of the data entities, (c) MQ messages put on the queues. The oracle is the golden recorded from the legacy program (GnuCOBOL for batch), never a hand-written expectation.
- Oracle class **A - recorded golden**: `contexts/cards/src/test/resources/golden/CBACT02C/` (`expected.stdout`: 52 lines, sha256 `49fee7f32ca60ee73a9a518f5db3422e94c2553256b09423b3fd60e48cab15dd`, COBOL exit code 0), produced by GnuCOBOL from the legacy program `CBACT02C`.
- Characterization command: `cd contexts/cards && mvn -q -Dtest='Cbact02c*Test' test`; expected result: all tests pass, output identical to the golden (52 lines), fixture integrity verified against `manifest.json`; data state: no entity written (read-only).

## Acceptance

- Test id: `cards/13` (type `golden-batch`, status `ready`)
- Command: `acceptance/run-all.sh --issue cards/13`
- Oracle: `acceptance/golden/CBACT02C` (golden version `bb2732b28ab7`)
- Done when the command exits 0 with result `PASS`; `PENDING`/`BLOCKED` results always exit non-zero.

(Snippet generated by `acceptance/tools/build_manifest.py` from `acceptance/issue-links.json`.)

## Required reading
Read these before writing code (paths relative to the repository root):
- `docs/migration-plan.md` - overall plan, target architecture, issue order (rule: every issue is verified by its characterization test, see `acceptance/README.md`).
- `docs/bounded-context-method.md` - §6.3 Golden fixtures; §6.4 non-deterministic parts and masks.
- `contexts/cards/context.yaml` and `contexts/cards/README.md` - this context's definition and minimal contract.
- `docs/inconsistencies.md` - register of legacy inconsistencies (do not replicate silently); no entry names this scope directly, scan the register for the entities involved.
- `docs/open-decisions.md` - decisions D1-D18 (see next section).
- `acceptance/README.md` - how the acceptance apparatus (execution compliance) works.

## Open decisions
Decisions recorded in `docs/open-decisions.md`. All of them are decided; those marked **relevant** change how this issue is implemented and must be respected. Where a decision is not yet applied to `analysis/partition.json` (D1/R16, D6), follow the official partition and the contract stated in the decision, and comment on the issue if they conflict.
- **D4** Missing goldens for the batch programs that write (point 12) - **relevant** (see `docs/open-decisions.md#d4` and the ADR in `docs/decisions/`)
- **D11** "Batch/report" as a context? (point 6) - **relevant** (see `docs/open-decisions.md#d11` and the ADR in `docs/decisions/`)
- Other decisions (not flagged for this issue): D1, D2, D3, D5, D6, D7, D8, D9, D10, D12, D13, D14, D15, D16, D17, D18.

## Worktree and labels
- Create your isolated worktree: `git worktree add ../wt/cards-13 -b agent/cards/13` (one worktree per agent and per issue; never share state between agents).
- Labels: `done`, `close-on-publish`, `ctx:cards`, `kind:golden`. `locked:<contract or table>` labels mean only one open issue may hold that lock at a time.

## Retroactive tracking
- **close-on-publish**: tracked retroactively: deviation from method (issues before code, §9.2). Fixture stored in `contexts/cards/src/test/resources/golden/CBACT02C/` (sha256 of `expected.stdout` in `manifest.json`).

## Dependencies (must be `done` first)
- {{dep:cards/01}} - Bootstrap the `cards` module on the shared core
- {{dep:cards/03}} - Golden fixtures for `cards` (generated once from the COBOL)

## Status
Label `done` (states: `todo` / `in-progress` / `done`; special: `pending-golden`, `blocked`, `close-on-publish`).
