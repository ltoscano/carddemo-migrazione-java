---
key: transactions/41
title: UI parity `CORPT00` / CR00: Angular screen + REST back end (`CORPT00C`)
labels: pending-golden, ctx:transactions, kind:ui
depends: transactions/08, navigation/14, transactions/25
order: 149
---
# UI parity `CORPT00` / CR00: Angular screen + REST back end (`CORPT00C`)

## Objective
Rewrite the 3270 screen **`CORPT00`** (transaction `CR00`, program `CORPT00C`) as a parity pair: the REST back end (the `CORPT00C` port, issue {{dep:transactions/08}}) and an Angular screen in `ui/src/app/transactions/corpt00/` with the same fields, validations and PF-key behaviour.

## Context
- BMS definition: [`app/bms/CORPT00.bms`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/bms/CORPT00.bms); symbolic map: [`app/cpy-bms/CORPT00.CPY`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy-bms/CORPT00.CPY); program [`app/cbl/CORPT00C.cbl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CORPT00C.cbl).
- Parity means: every BMS field exists in the Angular form with the same name, order (row/col), maximum length and protection (`ASKIP` = read-only, `UNPROT` = editable, `NUM` = numeric); every validation message of the COBOL program is produced for the same input; every PF key listed below has the same effect.
- Oracle: **static** (BMS definition + COBOL text). Golden screens of the legacy are `blocked` until a CICS runtime exists (see {{dep:transactions/25}}); this issue carries `pending-golden`.

### BMS fields (17)
| Field | Row | Col | Length | Attributes | Mode | In symbolic map |
|---|---|---|---|---|---|---|
| `TRNNAME` | 1 | 7 | 4 | ASKIP,FSET,NORM | output | yes |
| `TITLE01` | 1 | 21 | 40 | ASKIP,FSET,NORM | output | yes |
| `CURDATE` | 1 | 71 | 8 | ASKIP,FSET,NORM | output | yes |
| `PGMNAME` | 2 | 7 | 8 | ASKIP,FSET,NORM | output | yes |
| `TITLE02` | 2 | 21 | 40 | ASKIP,FSET,NORM | output | yes |
| `CURTIME` | 2 | 71 | 8 | ASKIP,FSET,NORM | output | yes |
| `MONTHLY` | 7 | 10 | 1 | FSET,IC,NORM,UNPROT | input | yes |
| `YEARLY` | 9 | 10 | 1 | FSET,NORM,UNPROT | input | yes |
| `CUSTOM` | 11 | 10 | 1 | FSET,NORM,UNPROT | input | yes |
| `SDTMM` | 13 | 29 | 2 | FSET,NORM,NUM,UNPROT | input | yes |
| `SDTDD` | 13 | 34 | 2 | FSET,NORM,NUM,UNPROT | input | yes |
| `SDTYYYY` | 13 | 39 | 4 | FSET,NORM,NUM,UNPROT | input | yes |
| `EDTMM` | 14 | 29 | 2 | FSET,NORM,NUM,UNPROT | input | yes |
| `EDTDD` | 14 | 34 | 2 | FSET,NORM,NUM,UNPROT | input | yes |
| `EDTYYYY` | 14 | 39 | 4 | FSET,NORM,NUM,UNPROT | input | yes |
| `CONFIRM` | 19 | 66 | 1 | FSET,NORM,UNPROT | input | yes |
| `ERRMSG` | 23 | 1 | 78 | ASKIP,BRT,FSET | output | yes |

### PF/AID keys referenced by the program
- `DFHENTER` at [`app/cbl/CORPT00C.cbl:185`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CORPT00C.cbl#L185)
- `DFHPF3` at [`app/cbl/CORPT00C.cbl:187`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CORPT00C.cbl#L187)

### Validation paragraphs (behaviour to reproduce)
- no EDIT/VALID/CHECK paragraph; validations (if any) are inline in the program

## Suggested steps
1. Write `CORPT00.screen.ts` (a `ScreenDefinition` generated from the table above, not typed by hand) and the component using the shared `ScreenFormComponent`.
2. Bind each action key to the REST call of the back-end issue; show the program messages on the error line exactly as in the COBOL (`WS-MESSAGE`).
3. Add the parity test `CORPT00.parity.spec.ts`: fields vs `analysis/bms_fields.tsv`, lengths, protection, PF-key map.

## Acceptance criteria
- [ ] `cd ui && npm test -- --watch=false --include='src/app/transactions/corpt00/**'` is green and includes the field-parity test (all 17 fields).
- [ ] Each PF key above is bound to the same action as in the COBOL (test per key).
- [ ] Validation messages: one test per EDIT/VALID/CHECK paragraph above with the message text taken from the COBOL source.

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
- Node `PGM:CORPT00C` (online, 498 lines, `app/cbl/CORPT00C.cbl`) in `CTX:transactions` (rule `R9`).
- Edge `CALL`: `PGM:CORPT00C` -> `PGM:CSUTLDTC` (`kernel`, line 392).
- Edge `XCTL`: `PGM:CORPT00C` -> `PGM:COMEN01C` (`navigation`).
- Edge `XCTL`: `PGM:CORPT00C` -> `PGM:COSGN00C` (`users-security`).
- Edge `XCTL`: `PGM:COMEN01C` (`navigation`) -> `PGM:CORPT00C`.
- Edge `COPY`: `PGM:CORPT00C` -> `CPY:COCOM01Y` (class `kernel`, line 138).
- Edge `COPY`: `PGM:CORPT00C` -> `CPY:CORPT00` (class `private`, line 140).
- Edge `COPY`: `PGM:CORPT00C` -> `CPY:COTTL01Y` (class `kernel`, line 142).
- Edge `COPY`: `PGM:CORPT00C` -> `CPY:CSDAT01Y` (class `kernel`, line 143).
- Edge `COPY`: `PGM:CORPT00C` -> `CPY:CSMSG01Y` (class `kernel`, line 144).
- Edge `COPY`: `PGM:CORPT00C` -> `CPY:CVTRA05Y` (class `kernel`, line 146).
- Edge `COPY`: `PGM:CORPT00C` -> `CPY:DFHAID` (class `external-CICS`, line 148).
- Edge `COPY`: `PGM:CORPT00C` -> `CPY:DFHBMSCA` (class `external-CICS`, line 149).
- Node `TRN:CR00` -> `PGM:CORPT00C` (CSD).

## Cut rules applied
Rule ids are those of `docs/bounded-context-method.md` §2.2 (evidence per program in `analysis/partition-report.md`):
- `R9` - Read-only batch touching one group follows the data.
- `R6` - Read-only online program (or entity without writer) follows the largest number of distinct entities read.
- `R6b` - Reference entity follows the context that reads it most (tie-break: lower id).
- `R2` - Entity group: entities written by the same online program, which is the only online writer of at least one, belong to the same group (transitive closure).
- `R4` - Owner of an entity = the context of the group that contains it (only entities with an online writer).

## Acceptance (execution compliance)
- **Acceptance command:** `acceptance/run-all.sh --issue transactions/41` (from the repository root; the issue is `done` only when it exits 0).
- Execution compliance = the Java system must reproduce, for the same inputs, what the legacy COBOL produced: (a) program output / screens, (b) resulting state of the data entities, (c) MQ messages put on the queues. The oracle is the golden recorded from the legacy program (GnuCOBOL for batch), never a hand-written expectation.
- Oracle class **C - static oracle (online program)**: GnuCOBOL cannot run `EXEC CICS`; until a CICS runtime or recorded 3270 sessions exist, the oracle is the BMS map definition (`CORPT00`; field names, positions, lengths from `app/bms`) and the message texts in the COBOL (method document §6.5).
- Characterization command: `acceptance/run-all.sh --issue transactions/41`; expected result: every BMS field of the map(s) exists in the Java response with the same length, the PF-key transitions match the XCTL/RETURN edges above, data state: no entity written (read-only). Behavioural equivalence on recorded screens stays an open point until the CICS oracle exists (see open decisions).

## Acceptance

- Test id: `transactions/41` (type `golden-online`, status `blocked-by-D5`)
- Command: `acceptance/run-all.sh --issue transactions/41`
- Oracle: `none yet`
- Note: UI parity needs CICS screen goldens (D5).
- Done when the command exits 0 with result `PASS`; `PENDING`/`BLOCKED` results always exit non-zero.

(Snippet generated by `acceptance/tools/build_manifest.py` from `acceptance/issue-links.json`.)

## Required reading
Read these before writing code (paths relative to the repository root):
- `docs/migration-plan.md` - overall plan, target architecture, issue order (rule: every issue is verified by its characterization test, see `acceptance/README.md`).
- `docs/bounded-context-method.md` - §2.2 cut rules.
- `contexts/transactions/context.yaml` and `contexts/transactions/README.md` - this context's definition and minimal contract.
- `docs/inconsistencies.md` - register of legacy inconsistencies (do not replicate silently); no entry names this scope directly, scan the register for the entities involved.
- `docs/open-decisions.md` - decisions D1-D18 (see next section).
- `acceptance/README.md` - how the acceptance apparatus (execution compliance) works.

## Open decisions
Decisions recorded in `docs/open-decisions.md`. All of them are decided; those marked **relevant** change how this issue is implemented and must be respected. Where a decision is not yet applied to `analysis/partition.json` (D1/R16, D6), follow the official partition and the contract stated in the decision, and comment on the issue if they conflict.
- **D5** CICS screens: characterization and parity rewrite in Java + Angular (point 11) - **relevant** (see `docs/open-decisions.md#d5` and the ADR in `docs/decisions/`)
- **D10** Threshold sensitivity (point 4) - **relevant** (see `docs/open-decisions.md#d10` and the ADR in `docs/decisions/`)
- **D16** REST and event names derived from a template (point 15) - **relevant** (see `docs/open-decisions.md#d16` and the ADR in `docs/decisions/`)
- Other decisions (not flagged for this issue): D1, D2, D3, D4, D6, D7, D8, D9, D11, D12, D13, D14, D15, D17, D18.

## Worktree and labels
- Create your isolated worktree: `git worktree add ../wt/transactions-41 -b agent/transactions/41` (one worktree per agent and per issue; never share state between agents).
- Labels: `pending-golden`, `ctx:transactions`, `kind:ui`. `locked:<contract or table>` labels mean only one open issue may hold that lock at a time.

## Dependencies (must be `done` first)
- {{dep:transactions/08}} - Port `CORPT00C` - Print Transaction reports by submitting batch job from
- {{dep:navigation/14}} - Angular shell: workspace, routing, session store and PF-key service
- {{dep:transactions/25}} - Golden screens for `transactions` (CICS capture, blocked)

## Status
Label `pending-golden` (states: `todo` / `in-progress` / `done`; special: `pending-golden`, `blocked`, `close-on-publish`).
