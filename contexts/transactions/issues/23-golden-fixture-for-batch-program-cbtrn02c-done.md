---
key: transactions/23
title: Golden fixture for batch program `CBTRN02C` (done)
labels: done, close-on-publish, ctx:transactions, kind:golden
depends: transactions/01, transactions/07, accounts/02, transactions/03, transactions/05
order: 42
---
# Golden fixture for batch program `CBTRN02C` (done)

## Objective
Record, **once**, the legacy output of the batch program **`CBTRN02C`** as a golden fixture (stdout, return code, resulting dataset state, masked non-deterministic fields) so that the Java port is verified by execution compliance.

## Context
- Program: [`app/cbl/CBTRN02C.cbl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBTRN02C.cbl) (672 lines), context `transactions`; JCL steps that run it: [`app/jcl/POSTTRAN.jcl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/jcl/POSTTRAN.jcl) (`POSTTRAN/STEP15`).
- Files read/written (SELECT/DD):
  - `DALYTRAN` (SEQUENTIAL, file `DALYTRAN-FILE`)
  - `TRANFILE` (RANDOM, file `TRANSACT-FILE`)
  - `XREFFILE` (RANDOM, file `XREF-FILE`)
  - `DALYREJS` (SEQUENTIAL, file `DALYREJS-FILE`)
  - `ACCTFILE` (RANDOM, file `ACCOUNT-FILE`)
  - `TCATBALF` (RANDOM, file `TCATBAL-FILE`)
- Entities written: `ACCTDATA`, `TCATBALF`, `TRANSACT`.
- Golden status: **`done`** - golden recorded with cobc (GnuCOBOL) 3.2.0 and stored in `acceptance/golden/CBTRN02C/` (inputs, `expected/`, `manifest.json` with SHA-256, `golden_version` bad3e62d2fed...; indexed by `acceptance/golden/GOLDEN.sha256`). Retroactive: the issue is closed on publish together with `acceptance/`.

### Non-deterministic parts (mask and assert separately)
- `N1-clock-funzione` at [`app/cbl/CBTRN02C.cbl:693`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBTRN02C.cbl#L693): `MOVE FUNCTION CURRENT-DATE TO COBOL-TS`
- `N4-sequenza-id` at [`app/cbl/CBTRN02C.cbl:206`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBTRN02C.cbl#L206): `ADD 1 TO WS-TRANSACTION-COUNT`
- `N4-sequenza-id` at [`app/cbl/CBTRN02C.cbl:214`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBTRN02C.cbl#L214): `ADD 1 TO WS-REJECT-COUNT`

## Suggested steps
The golden already exists in `acceptance/golden/CBTRN02C/`. Do not regenerate it (see `acceptance/README.md`).
1. Verify the recorded fixture: `sha256sum -c` on the `CBTRN02C` lines of `acceptance/golden/GOLDEN.sha256` (the harness does it before every run).
2. Regeneration is allowed only through a dedicated golden-change issue: `acceptance/tools/golden/gen-golden.sh --program CBTRN02C` (two runs must be byte-identical).

## Acceptance criteria
- [ ] the acceptance command of this issue (section *Acceptance* below) does not report golden drift (`GOLDEN.sha256` verified).
- [ ] `acceptance/golden/CBTRN02C/manifest.json` lists the non-deterministic fields masked (`stdout_masks`).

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
- Node `PGM:CBTRN02C` (batch, 672 lines, `app/cbl/CBTRN02C.cbl`) in `CTX:transactions` (rule `R5`).
- Edge `CALL`: `PGM:CBTRN02C` -> `PGM:CEE3ABD` (`external`, line 711).
- Edge `DATA-W` (+DATA-R): `PGM:CBTRN02C` -> `ENT:ACCTDATA` (owner `accounts`; **cross-context**).
- Edge `DATA-R`: `PGM:CBTRN02C` -> `ENT:CARDXREF` (owner `transactions`).
- Edge `DATA-W` (+DATA-R): `PGM:CBTRN02C` -> `ENT:TCATBALF` (owner `transactions`).
- Edge `DATA-W`: `PGM:CBTRN02C` -> `ENT:TRANSACT` (owner `transactions`).
  - evidence `DATA-R` TRANSACT->ACCTDATA: `app/cbl/CBTRN02C.cbl:395`
  - evidence `DATA-W` TRANSACT->ACCTDATA: `app/cbl/CBTRN02C.cbl:554`
- Edge `COPY`: `PGM:CBTRN02C` -> `CPY:CVACT01Y` (class `kernel`, line 121).
- Edge `COPY`: `PGM:CBTRN02C` -> `CPY:CVACT03Y` (class `kernel`, line 112).
- Edge `COPY`: `PGM:CBTRN02C` -> `CPY:CVTRA01Y` (class `boundary`, line 126).
- Edge `COPY`: `PGM:CBTRN02C` -> `CPY:CVTRA05Y` (class `kernel`, line 107).
- Edge `COPY`: `PGM:CBTRN02C` -> `CPY:CVTRA06Y` (class `boundary`, line 102).
- Edge `EXEC`: `JOB:POSTTRAN/STEP15` (`app/jcl/POSTTRAN.jcl`) -> `PGM:CBTRN02C`.

## Cut rules applied
Rule ids are those of `docs/bounded-context-method.md` §2.2 (evidence per program in `analysis/partition-report.md`):
- `R5` - Online program writing entities of one group belongs to that context.
- `R6` - Read-only online program (or entity without writer) follows the largest number of distinct entities read.
- `R6b` - Reference entity follows the context that reads it most (tie-break: lower id).
- `R2` - Entity group: entities written by the same online program, which is the only online writer of at least one, belong to the same group (transitive closure).
- `R4` - Owner of an entity = the context of the group that contains it (only entities with an online writer).
- `R13` - Cross-context write: recorded as an explicit contract (edge DATA-W).
- `R14` - Cross-context read: edge DATA-R.

## Acceptance (execution compliance)
- **Acceptance command:** `acceptance/run-all.sh --issue transactions/23` (from the repository root; the issue is `done` only when it exits 0).
- Execution compliance = the Java system must reproduce, for the same inputs, what the legacy COBOL produced: (a) program output / screens, (b) resulting state of the data entities, (c) MQ messages put on the queues. The oracle is the golden recorded from the legacy program (GnuCOBOL for batch), never a hand-written expectation.
- Oracle class **B - golden to be recorded** from the COBOL with GnuCOBOL (reproducible golden already verified for job `POSTTRAN` in the method document §6.0; sha256 manifest identical over two runs): golden issue `transactions/23` produces `contexts/transactions/src/test/resources/golden/CBTRN02C/` once (infrastructure: `transactions/07`); do not regenerate afterwards.
- Characterization command: `acceptance/run-all.sh --issue transactions/23`; expected result: Java output (files/records written, return code) equals the golden record by record, non-deterministic fields masked and asserted separately; data state: entities written `ACCTDATA`, `TCATBALF`, `TRANSACT`.

## Acceptance

- Test id: `transactions/23` (type `golden-batch`, status `ready`)
- Command: `acceptance/run-all.sh --issue transactions/23`
- Oracle: `acceptance/golden/CBTRN02C` (golden version `bad3e62d2fed`)
- Done when the command exits 0 with result `PASS`; `PENDING`/`BLOCKED` results always exit non-zero.

(Snippet generated by `acceptance/tools/build_manifest.py` from `acceptance/issue-links.json`.)

## Required reading
Read these before writing code (paths relative to the repository root):
- `docs/migration-plan.md` - overall plan, target architecture, issue order (rule: every issue is verified by its characterization test, see `acceptance/README.md`).
- `docs/bounded-context-method.md` - §6.3 Golden fixtures; §6.4 non-deterministic parts and masks.
- `contexts/transactions/context.yaml` and `contexts/transactions/README.md` - this context's definition and minimal contract.
- `docs/inconsistencies.md` - register of legacy inconsistencies (do not replicate silently): INC-NAM-05 — Same VSAM files with different DD names across programs.
- `docs/open-decisions.md` - decisions D1-D18 (see next section).
- `acceptance/README.md` - how the acceptance apparatus (execution compliance) works.

## Open decisions
Decisions recorded in `docs/open-decisions.md`. All of them are decided; those marked **relevant** change how this issue is implemented and must be respected. Where a decision is not yet applied to `analysis/partition.json` (D1/R16, D6), follow the official partition and the contract stated in the decision, and comment on the issue if they conflict.
- **D1** Five batch programs on which the two partitioners disagree (point 5; links point 6) - **relevant** (see `docs/open-decisions.md#d1` and the ADR in `docs/decisions/`)
- **D4** Missing goldens for the batch programs that write (point 12) - **relevant** (see `docs/open-decisions.md#d4` and the ADR in `docs/decisions/`)
- **D6** Owner of CARDXREF / CXACAIX (point 1) - **relevant** (see `docs/open-decisions.md#d6` and the ADR in `docs/decisions/`)
- **D7** `S9(10)V99` overpunch and message code page (point 17, signs part) - **relevant** (see `docs/open-decisions.md#d7` and the ADR in `docs/decisions/`)
- **D11** "Batch/report" as a context? (point 6) - **relevant** (see `docs/open-decisions.md#d11` and the ADR in `docs/decisions/`)
- Other decisions (not flagged for this issue): D2, D3, D5, D8, D9, D10, D12, D13, D14, D15, D16, D17, D18.

## Worktree and labels
- Create your isolated worktree: `git worktree add ../wt/transactions-23 -b agent/transactions/23` (one worktree per agent and per issue; never share state between agents).
- Labels: `done`, `close-on-publish`, `ctx:transactions`, `kind:golden`. `locked:<contract or table>` labels mean only one open issue may hold that lock at a time.

## Retroactive tracking
- **close-on-publish**: tracked retroactively: deviation from method (issues before code, §9.2). The golden of `CBTRN02C` is stored in `acceptance/golden/CBTRN02C/`; the issue is opened and closed at publish time with a comment linking the commit that contains it (publish with `--include-acceptance`).

## Dependencies (must be `done` first)
- {{dep:transactions/01}} - Bootstrap the `transactions` module on the shared core
- {{dep:transactions/07}} - Golden fixtures for `transactions` (generated once from the COBOL)
- {{dep:accounts/02}} - Data model for `ACCTDATA` (CVACT01Y): table, keys, record mapping
- {{dep:transactions/03}} - Data model for `TCATBALF` (CVTRA01Y): table, keys, record mapping
- {{dep:transactions/05}} - Data model for `TRANSACT` (CVTRA05Y): table, keys, record mapping

## Status
Label `done` (states: `todo` / `in-progress` / `done`; special: `pending-golden`, `blocked`, `close-on-publish`).
