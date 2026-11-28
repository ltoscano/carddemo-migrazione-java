---
key: transactions/44
title: UI behaviour `COTRN02` / CT02: messages, validations, PF keys and navigation (`COTRN02C`)
labels: pending-golden, ctx:transactions, kind:ui
depends: transactions/14, navigation/14, transactions/25, transactions/49
order: 164
---
# UI behaviour `COTRN02` / CT02: messages, validations, PF keys and navigation (`COTRN02C`)

## Objective
Give the Angular screen of **`COTRN02`** (transaction `CT02`, program `COTRN02C`) the **behaviour** of the legacy screen: bind it to the REST back end (the `COTRN02C` port, issue {{dep:transactions/14}}) so that messages, validations, PF keys and navigation are those of the COBOL program. The screen itself (fields and layout) is a separate issue that does not wait for this one: see "Split" below.

## Context
- BMS definition: [`app/bms/COTRN02.bms`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/bms/COTRN02.bms); symbolic map: [`app/cpy-bms/COTRN02.CPY`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy-bms/COTRN02.CPY); program [`app/cbl/COTRN02C.cbl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COTRN02C.cbl).
- **Split (screen / behaviour).** The appearance of a screen is fully defined by its BMS map; its behaviour lives in the COBOL program. The two are separate issues: the *screen* issue (fields, positions, lengths, protection; oracle = the BMS map, executable today) and this *behaviour* issue.
- Behaviour parity means: every validation message of the COBOL program is produced for the same input; every PF key listed below has the same effect; the same fields are filled, the cursor and the next screen are the same.
- Oracle: **missing**. Behaviour needs the legacy screens recorded case by case, which requires running the CICS program (see {{dep:transactions/25}}); until then this issue carries `pending-golden` and its acceptance test reports `BLOCKED`. Tests written from the COBOL text alone are useful but are not an oracle: nobody checks that they describe what the program does.

### BMS fields (21)
| Field | Row | Col | Length | Attributes | Mode | In symbolic map |
|---|---|---|---|---|---|---|
| `TRNNAME` | 1 | 7 | 4 | ASKIP,FSET,NORM | output | yes |
| `TITLE01` | 1 | 21 | 40 | ASKIP,FSET,NORM | output | yes |
| `CURDATE` | 1 | 71 | 8 | ASKIP,FSET,NORM | output | yes |
| `PGMNAME` | 2 | 7 | 8 | ASKIP,FSET,NORM | output | yes |
| `TITLE02` | 2 | 21 | 40 | ASKIP,FSET,NORM | output | yes |
| `CURTIME` | 2 | 71 | 8 | ASKIP,FSET,NORM | output | yes |
| `ACTIDIN` | 6 | 21 | 11 | FSET,IC,NORM,UNPROT | input | yes |
| `CARDNIN` | 6 | 55 | 16 | FSET,NORM,UNPROT | input | yes |
| `TTYPCD` | 10 | 15 | 2 | FSET,NORM,UNPROT | input | yes |
| `TCATCD` | 10 | 36 | 4 | FSET,NORM,UNPROT | input | yes |
| `TRNSRC` | 10 | 54 | 10 | FSET,NORM,UNPROT | input | yes |
| `TDESC` | 12 | 19 | 60 | FSET,NORM,UNPROT | input | yes |
| `TRNAMT` | 14 | 14 | 12 | FSET,NORM,UNPROT | input | yes |
| `TORIGDT` | 14 | 42 | 10 | FSET,NORM,UNPROT | input | yes |
| `TPROCDT` | 14 | 68 | 10 | FSET,NORM,UNPROT | input | yes |
| `MID` | 16 | 19 | 9 | FSET,NORM,UNPROT | input | yes |
| `MNAME` | 16 | 48 | 30 | FSET,NORM,UNPROT | input | yes |
| `MCITY` | 18 | 21 | 25 | FSET,NORM,UNPROT | input | yes |
| `MZIP` | 18 | 67 | 10 | FSET,NORM,UNPROT | input | yes |
| `CONFIRM` | 21 | 63 | 1 | FSET,NORM,UNPROT | input | yes |
| `ERRMSG` | 23 | 1 | 78 | ASKIP,BRT,FSET | output | yes |

### PF/AID keys referenced by the program
- `DFHENTER` at [`app/cbl/COTRN02C.cbl:134`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COTRN02C.cbl#L134)
- `DFHPF3` at [`app/cbl/COTRN02C.cbl:136`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COTRN02C.cbl#L136)
- `DFHPF4` at [`app/cbl/COTRN02C.cbl:144`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COTRN02C.cbl#L144)
- `DFHPF5` at [`app/cbl/COTRN02C.cbl:146`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COTRN02C.cbl#L146)

### Validation paragraphs (behaviour to reproduce)
- no EDIT/VALID/CHECK paragraph; validations (if any) are inline in the program

## Suggested steps
1. Start from the screen delivered by the screen issue (`ui/src/app/transactions/cotrn02/`); do not change its field definition here.
2. Bind each action key to the REST call of the back-end issue; show the program messages on the error line exactly as in the COBOL (`WS-MESSAGE`).
3. Add one test per recorded legacy case (input, key pressed -> fields, message, next screen) once the screen goldens exist.

## Acceptance criteria
- [ ] `cd ui && npm test -- --watch=false --include='src/app/transactions/cotrn02/**'` is green.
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
- Node `PGM:COTRN02C` (online, 614 lines, `app/cbl/COTRN02C.cbl`) in `CTX:transactions` (rule `R5`).
- Edge `CALL`: `PGM:COTRN02C` -> `PGM:CSUTLDTC` (`kernel`, line 393).
- Edge `XCTL`: `PGM:COTRN02C` -> `PGM:COMEN01C` (`navigation`).
- Edge `XCTL`: `PGM:COTRN02C` -> `PGM:COSGN00C` (`users-security`).
- Edge `XCTL`: `PGM:COMEN01C` (`navigation`) -> `PGM:COTRN02C`.
- Edge `DATA-R`: `PGM:COTRN02C` -> `ENT:CARDXREF` (owner `transactions`).
- Edge `DATA-W` (+DATA-R): `PGM:COTRN02C` -> `ENT:TRANSACT` (owner `transactions`).
- Edge `COPY`: `PGM:COTRN02C` -> `CPY:COCOM01Y` (class `kernel`, line 71).
- Edge `COPY`: `PGM:COTRN02C` -> `CPY:COTRN02` (class `private`, line 82).
- Edge `COPY`: `PGM:COTRN02C` -> `CPY:COTTL01Y` (class `kernel`, line 84).
- Edge `COPY`: `PGM:COTRN02C` -> `CPY:CSDAT01Y` (class `kernel`, line 85).
- Edge `COPY`: `PGM:COTRN02C` -> `CPY:CSMSG01Y` (class `kernel`, line 86).
- Edge `COPY`: `PGM:COTRN02C` -> `CPY:CVACT01Y` (class `kernel`, line 89).
- Edge `COPY`: `PGM:COTRN02C` -> `CPY:CVACT03Y` (class `kernel`, line 90).
- Edge `COPY`: `PGM:COTRN02C` -> `CPY:CVTRA05Y` (class `kernel`, line 88).
- Edge `COPY`: `PGM:COTRN02C` -> `CPY:DFHAID` (class `external-CICS`, line 92).
- Edge `COPY`: `PGM:COTRN02C` -> `CPY:DFHBMSCA` (class `external-CICS`, line 93).
- Node `TRN:CT02` -> `PGM:COTRN02C` (CSD).

## Cut rules applied
Rule ids are those of `docs/bounded-context-method.md` §2.2 (evidence per program in `analysis/partition-report.md`):
- `R5` - Online program writing entities of one group belongs to that context.
- `R6` - Read-only online program (or entity without writer) follows the largest number of distinct entities read.
- `R6b` - Reference entity follows the context that reads it most (tie-break: lower id).
- `R2` - Entity group: entities written by the same online program, which is the only online writer of at least one, belong to the same group (transitive closure).
- `R4` - Owner of an entity = the context of the group that contains it (only entities with an online writer).

## Acceptance (execution compliance)
- **Acceptance command:** `acceptance/run-all.sh --issue transactions/44` (from the repository root; the issue is `done` only when it exits 0).
- Execution compliance = the Java system must reproduce, for the same inputs, what the legacy COBOL produced: (a) program output / screens, (b) resulting state of the data entities, (c) MQ messages put on the queues. The oracle is the golden recorded from the legacy program (GnuCOBOL for batch), never a hand-written expectation.
- Oracle class **C - static oracle (online program)**: GnuCOBOL cannot run `EXEC CICS`; until a CICS runtime or recorded 3270 sessions exist, the oracle is the BMS map definition (`COTRN02`; field names, positions, lengths from `app/bms`) and the message texts in the COBOL (method document §6.5).
- Characterization command: `acceptance/run-all.sh --issue transactions/44`; expected result: every BMS field of the map(s) exists in the Java response with the same length, the PF-key transitions match the XCTL/RETURN edges above, data state: entities written `TRANSACT`. Behavioural equivalence on recorded screens stays an open point until the CICS oracle exists (see open decisions).

## Acceptance

- Test id: `transactions/44` (type `golden-online`, status `blocked-by-D5`)
- Command: `acceptance/run-all.sh --issue transactions/44`
- Oracle: `none yet`
- Note: UI behaviour needs CICS screen goldens (D5).
- Done when the command exits 0 with result `PASS`; `PENDING`/`BLOCKED` results always exit non-zero.

(Snippet generated by `acceptance/tools/build_manifest.py` from `acceptance/issue-links.json`.)

## Required reading
Read these before writing code (paths relative to the repository root):
- `docs/migration-plan.md` - overall plan, target architecture, issue order (rule: every issue is verified by its characterization test, see `acceptance/README.md`).
- `docs/bounded-context-method.md` - §2.2 cut rules.
- `contexts/transactions/context.yaml` and `contexts/transactions/README.md` - this context's definition and minimal contract.
- `docs/inconsistencies.md` - register of legacy inconsistencies (do not replicate silently): INC-LAY-03 — COTRN02C: amount with 9 integer digits displayed in an 8-digit field.
- `docs/open-decisions.md` - decisions D1-D18 (see next section).
- `acceptance/README.md` - how the acceptance apparatus (execution compliance) works.

## Open decisions
Decisions recorded in `docs/open-decisions.md`. All of them are decided; those marked **relevant** change how this issue is implemented and must be respected. Where a decision is not yet applied to `analysis/partition.json` (D1/R16, D6), follow the official partition and the contract stated in the decision, and comment on the issue if they conflict.
- **D5** CICS screens: characterization and parity rewrite in Java + Angular (point 11) - **relevant** (see `docs/open-decisions.md#d5` and the ADR in `docs/decisions/`)
- **D6** Owner of CARDXREF / CXACAIX (point 1) - **relevant** (see `docs/open-decisions.md#d6` and the ADR in `docs/decisions/`)
- **D16** REST and event names derived from a template (point 15) - **relevant** (see `docs/open-decisions.md#d16` and the ADR in `docs/decisions/`)
- Other decisions (not flagged for this issue): D1, D2, D3, D4, D7, D8, D9, D10, D11, D12, D13, D14, D15, D17, D18.

## Worktree and labels
- Create your isolated worktree: `git worktree add ../wt/transactions-44 -b agent/transactions/44` (one worktree per agent and per issue; never share state between agents).
- Labels: `pending-golden`, `ctx:transactions`, `kind:ui`. `locked:<contract or table>` labels mean only one open issue may hold that lock at a time.

## Dependencies (must be `done` first)
- {{dep:transactions/14}} - Port `COTRN02C` - Add a new Transaction to TRANSACT file
- {{dep:navigation/14}} - Angular shell: workspace, routing, session store and PF-key service
- {{dep:transactions/25}} - Golden screens for `transactions` (CICS capture, blocked)
- {{dep:transactions/49}} - UI screen `COTRN02` / CT02: Angular screen with the fields of the BMS map (layout)

## Status
Label `pending-golden` (states: `todo` / `in-progress` / `done`; special: `pending-golden`, `blocked`, `close-on-publish`).
