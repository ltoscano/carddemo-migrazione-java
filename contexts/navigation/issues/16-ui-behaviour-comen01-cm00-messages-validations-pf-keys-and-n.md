---
key: navigation/16
title: UI behaviour `COMEN01` / CM00: messages, validations, PF keys and navigation (`COMEN01C`)
labels: pending-golden, ctx:navigation, kind:ui
depends: navigation/04, navigation/14, navigation/13, navigation/18
order: 150
---
# UI behaviour `COMEN01` / CM00: messages, validations, PF keys and navigation (`COMEN01C`)

## Objective
Give the Angular screen of **`COMEN01`** (transaction `CM00`, program `COMEN01C`) the **behaviour** of the legacy screen: bind it to the REST back end (the `COMEN01C` port, issue {{dep:navigation/04}}) so that messages, validations, PF keys and navigation are those of the COBOL program. The screen itself (fields and layout) is a separate issue that does not wait for this one: see "Split" below.

## Context
- BMS definition: [`app/bms/COMEN01.bms`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/bms/COMEN01.bms); symbolic map: [`app/cpy-bms/COMEN01.CPY`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy-bms/COMEN01.CPY); program [`app/cbl/COMEN01C.cbl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COMEN01C.cbl).
- **Split (screen / behaviour).** The appearance of a screen is fully defined by its BMS map; its behaviour lives in the COBOL program. The two are separate issues: the *screen* issue (fields, positions, lengths, protection; oracle = the BMS map, executable today) and this *behaviour* issue.
- Behaviour parity means: every validation message of the COBOL program is produced for the same input; every PF key listed below has the same effect; the same fields are filled, the cursor and the next screen are the same.
- Oracle: **missing**. Behaviour needs the legacy screens recorded case by case, which requires running the CICS program (see {{dep:navigation/13}}); until then this issue carries `pending-golden` and its acceptance test reports `BLOCKED`. Tests written from the COBOL text alone are useful but are not an oracle: nobody checks that they describe what the program does.

### BMS fields (20)
| Field | Row | Col | Length | Attributes | Mode | In symbolic map |
|---|---|---|---|---|---|---|
| `TRNNAME` | 1 | 7 | 4 | ASKIP,FSET,NORM | output | yes |
| `TITLE01` | 1 | 21 | 40 | ASKIP,FSET,NORM | output | yes |
| `CURDATE` | 1 | 71 | 8 | ASKIP,FSET,NORM | output | yes |
| `PGMNAME` | 2 | 7 | 8 | ASKIP,FSET,NORM | output | yes |
| `TITLE02` | 2 | 21 | 40 | ASKIP,FSET,NORM | output | yes |
| `CURTIME` | 2 | 71 | 8 | ASKIP,FSET,NORM | output | yes |
| `OPTN001` | 6 | 20 | 40 | ASKIP,FSET,NORM | output | yes |
| `OPTN002` | 7 | 20 | 40 | ASKIP,FSET,NORM | output | yes |
| `OPTN003` | 8 | 20 | 40 | ASKIP,FSET,NORM | output | yes |
| `OPTN004` | 9 | 20 | 40 | ASKIP,FSET,NORM | output | yes |
| `OPTN005` | 10 | 20 | 40 | ASKIP,FSET,NORM | output | yes |
| `OPTN006` | 11 | 20 | 40 | ASKIP,FSET,NORM | output | yes |
| `OPTN007` | 12 | 20 | 40 | ASKIP,FSET,NORM | output | yes |
| `OPTN008` | 13 | 20 | 40 | ASKIP,FSET,NORM | output | yes |
| `OPTN009` | 14 | 20 | 40 | ASKIP,FSET,NORM | output | yes |
| `OPTN010` | 15 | 20 | 40 | ASKIP,FSET,NORM | output | yes |
| `OPTN011` | 16 | 20 | 40 | ASKIP,FSET,NORM | output | yes |
| `OPTN012` | 17 | 20 | 40 | ASKIP,FSET,NORM | output | yes |
| `OPTION` | 20 | 41 | 2 | FSET,IC,NORM,NUM,UNPROT | input | yes |
| `ERRMSG` | 23 | 1 | 78 | ASKIP,BRT,FSET | output | yes |

### PF/AID keys referenced by the program
- `DFHENTER` at [`app/cbl/COMEN01C.cbl:94`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COMEN01C.cbl#L94)
- `DFHPF3` at [`app/cbl/COMEN01C.cbl:96`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COMEN01C.cbl#L96)

### Validation paragraphs (behaviour to reproduce)
- no EDIT/VALID/CHECK paragraph; validations (if any) are inline in the program

## Suggested steps
1. Start from the screen delivered by the screen issue (`ui/src/app/navigation/comen01/`); do not change its field definition here.
2. Bind each action key to the REST call of the back-end issue; show the program messages on the error line exactly as in the COBOL (`WS-MESSAGE`).
3. Add one test per recorded legacy case (input, key pressed -> fields, message, next screen) once the screen goldens exist.

## Acceptance criteria
- [ ] `cd ui && npm test -- --watch=false --include='src/app/navigation/comen01/**'` is green.
- [ ] Each PF key above is bound to the same action as in the COBOL (test per key).
- [ ] Validation messages: one test per EDIT/VALID/CHECK paragraph above with the message text taken from the COBOL source.

### How to work on this issue (self-contained)
- Repository: `ltoscano/carddemo-migrazione-java`. Java module of this context: `contexts/navigation/` (Maven, Java 21, Spring Boot 3.5.16). Run all commands from that directory unless stated otherwise.
- Upstream legacy source is **not** vendored here. Obtain it with: `git clone https://github.com/aws-samples/aws-mainframe-modernization-carddemo.git upstream && git -C upstream checkout 59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e` (Apache-2.0). All `path:line` references below are relative to that checkout and are linked to the exact commit.
- Analysis tooling (read-only, deterministic): `tools/legacy-analysis/` (README there). Pre-computed outputs: `analysis/` (`deps.json`, `partition.json`, `test-groups.json`, `nondeterminism.json`).
- Rules for every issue: amounts are `BigDecimal` (never `double`/`float`); keep the COBOL behaviour, do not invent idempotency or validations; stay inside the files named in this issue; if the COBOL contradicts a contract written here, stop and comment on the issue instead of guessing.
- Status label: this issue carries `todo`. Replace it with `in-progress` when you start and `done` when all acceptance criteria pass.

## Bounded context reference
- Context: `navigation` (anchor entity `navigation`), definition file [`contexts/navigation/context.yaml`](../context.yaml)
- Context hash (sha256 of `navigation` in `analysis/partition.json`, canonical JSON, reproduce with `python3 scripts/context_hash.py navigation`): `334aac6dd5b86fb238bc3f8656d90b58dbe32432979eee394bb1774c107dca2d`
- `analysis/partition.json` sha256 `54b42fa669bbccc1c49a14fd2512dc87a91c28360e19d9303a4a2971ef70cb47`; `analysis/deps.json` sha256 `2ae1832e0fb86ebc6bd44deaccf61e76027ec347ba6ad1761812f17b8348f946`; `analysis/test-groups.json` sha256 `1de48d339f225374ffe8fe2f503472ecb74f8e916fd16c0b29f59e23771424f0`
- Owned entities: none; programs in the context: `COADM01C`, `COMEN01C`.

## Dependency-graph nodes and edges
Node ids: `CTX:` context, `PGM:` program, `ENT:` data entity, `CPY:` copybook, `TRN:` CICS transaction, `JOB:` JCL job/step. Edge kinds follow the method document (`CALL`, `XCTL`, `LINK`, `DATA-R`, `DATA-W`, `COPY`, `EXEC`). Source: `analysis/deps.json`, `analysis/partition.json`.
- Node `PGM:COMEN01C` (online, 213 lines, `app/cbl/COMEN01C.cbl`) in `CTX:navigation` (rule `R7`).
- Edge `XCTL`: `PGM:COMEN01C` -> `PGM:COACTUPC` (`accounts`).
- Edge `XCTL`: `PGM:COMEN01C` -> `PGM:COACTVWC` (`accounts`).
- Edge `XCTL`: `PGM:COMEN01C` -> `PGM:COBIL00C` (`transactions`).
- Edge `XCTL`: `PGM:COMEN01C` -> `PGM:COCRDLIC` (`cards`).
- Edge `XCTL`: `PGM:COMEN01C` -> `PGM:COCRDSLC` (`cards`).
- Edge `XCTL`: `PGM:COMEN01C` -> `PGM:COCRDUPC` (`cards`).
- Edge `XCTL`: `PGM:COMEN01C` -> `PGM:COPAUS0C` (`?`).
- Edge `XCTL`: `PGM:COMEN01C` -> `PGM:CORPT00C` (`transactions`).
- Edge `XCTL`: `PGM:COMEN01C` -> `PGM:COSGN00C` (`users-security`).
- Edge `XCTL`: `PGM:COMEN01C` -> `PGM:COTRN00C` (`transactions`).
- Edge `XCTL`: `PGM:COMEN01C` -> `PGM:COTRN01C` (`transactions`).
- Edge `XCTL`: `PGM:COMEN01C` -> `PGM:COTRN02C` (`transactions`).
- Edge `XCTL`: `PGM:COACTUPC` (`accounts`) -> `PGM:COMEN01C`.
- Edge `XCTL`: `PGM:COACTVWC` (`accounts`) -> `PGM:COMEN01C`.
- Edge `XCTL`: `PGM:COBIL00C` (`transactions`) -> `PGM:COMEN01C`.
- Edge `XCTL`: `PGM:COCRDLIC` (`cards`) -> `PGM:COMEN01C`.
- Edge `XCTL`: `PGM:COCRDSLC` (`cards`) -> `PGM:COMEN01C`.
- Edge `XCTL`: `PGM:COCRDUPC` (`cards`) -> `PGM:COMEN01C`.
- Edge `XCTL`: `PGM:COPAUS0C` (`?`) -> `PGM:COMEN01C`.
- Edge `XCTL`: `PGM:CORPT00C` (`transactions`) -> `PGM:COMEN01C`.
- Edge `XCTL`: `PGM:COSGN00C` (`users-security`) -> `PGM:COMEN01C`.
- Edge `XCTL`: `PGM:COTRN00C` (`transactions`) -> `PGM:COMEN01C`.
- Edge `XCTL`: `PGM:COTRN01C` (`transactions`) -> `PGM:COMEN01C`.
- Edge `XCTL`: `PGM:COTRN02C` (`transactions`) -> `PGM:COMEN01C`.
- Edge `COPY`: `PGM:COMEN01C` -> `CPY:COCOM01Y` (class `kernel`, line 50).
- Edge `COPY`: `PGM:COMEN01C` -> `CPY:COMEN01` (class `private`, line 53).
- Edge `COPY`: `PGM:COMEN01C` -> `CPY:COMEN02Y` (class `private`, line 51).
- Edge `COPY`: `PGM:COMEN01C` -> `CPY:COTTL01Y` (class `kernel`, line 55).
- Edge `COPY`: `PGM:COMEN01C` -> `CPY:CSDAT01Y` (class `kernel`, line 56).
- Edge `COPY`: `PGM:COMEN01C` -> `CPY:CSMSG01Y` (class `kernel`, line 57).
- Edge `COPY`: `PGM:COMEN01C` -> `CPY:CSUSR01Y` (class `kernel`, line 58).
- Edge `COPY`: `PGM:COMEN01C` -> `CPY:DFHAID` (class `external-CICS`, line 60).
- Edge `COPY`: `PGM:COMEN01C` -> `CPY:DFHBMSCA` (class `external-CICS`, line 61).
- Node `TRN:CM00` -> `PGM:COMEN01C` (CSD).

## Cut rules applied
Rule ids are those of `docs/bounded-context-method.md` §2.2 (evidence per program in `analysis/partition-report.md`):
- `R7` - Dispatcher (zero entities, XCTL to >= 3 programs) belongs to the context of the program reached by the entry transaction.

## Acceptance (execution compliance)
- **Acceptance command:** `acceptance/run-all.sh --issue navigation/16` (from the repository root; the issue is `done` only when it exits 0).
- Execution compliance = the Java system must reproduce, for the same inputs, what the legacy COBOL produced: (a) program output / screens, (b) resulting state of the data entities, (c) MQ messages put on the queues. The oracle is the golden recorded from the legacy program (GnuCOBOL for batch), never a hand-written expectation.
- Oracle class **C - static oracle (online program)**: GnuCOBOL cannot run `EXEC CICS`; until a CICS runtime or recorded 3270 sessions exist, the oracle is the BMS map definition (`COMEN01`; field names, positions, lengths from `app/bms`) and the message texts in the COBOL (method document §6.5).
- Characterization command: `acceptance/run-all.sh --issue navigation/16`; expected result: every BMS field of the map(s) exists in the Java response with the same length, the PF-key transitions match the XCTL/RETURN edges above, data state: no entity written (read-only). Behavioural equivalence on recorded screens stays an open point until the CICS oracle exists (see open decisions).

## Acceptance

- Test id: `navigation/16` (type `golden-online`, status `blocked-by-D5`)
- Command: `acceptance/run-all.sh --issue navigation/16`
- Oracle: `none yet`
- Note: UI behaviour needs CICS screen goldens (D5).
- Done when the command exits 0 with result `PASS`; `PENDING`/`BLOCKED` results always exit non-zero.

(Snippet generated by `acceptance/tools/build_manifest.py` from `acceptance/issue-links.json`.)

## Required reading
Read these before writing code (paths relative to the repository root):
- `docs/migration-plan.md` - overall plan, target architecture, issue order (rule: every issue is verified by its characterization test, see `acceptance/README.md`).
- `docs/bounded-context-method.md` - §2.2 cut rules.
- `contexts/navigation/context.yaml` and `contexts/navigation/README.md` - this context's definition and minimal contract.
- `docs/inconsistencies.md` - register of legacy inconsistencies (do not replicate silently): INC-DEP-08 — The admin menu performs XCTL to optional programs without an installation check.
- `docs/open-decisions.md` - decisions D1-D18 (see next section).
- `acceptance/README.md` - how the acceptance apparatus (execution compliance) works.

## Open decisions
Decisions recorded in `docs/open-decisions.md`. All of them are decided; those marked **relevant** change how this issue is implemented and must be respected. Where a decision is not yet applied to `analysis/partition.json` (D1/R16, D6), follow the official partition and the contract stated in the decision, and comment on the issue if they conflict.
- **D5** CICS screens: characterization and parity rewrite in Java + Angular (point 11) - **relevant** (see `docs/open-decisions.md#d5` and the ADR in `docs/decisions/`)
- **D10** Threshold sensitivity (point 4) - **relevant** (see `docs/open-decisions.md#d10` and the ADR in `docs/decisions/`)
- **D16** REST and event names derived from a template (point 15) - **relevant** (see `docs/open-decisions.md#d16` and the ADR in `docs/decisions/`)
- Other decisions (not flagged for this issue): D1, D2, D3, D4, D6, D7, D8, D9, D11, D12, D13, D14, D15, D17, D18.

## Worktree and labels
- Create your isolated worktree: `git worktree add ../wt/navigation-16 -b agent/navigation/16` (one worktree per agent and per issue; never share state between agents).
- Labels: `pending-golden`, `ctx:navigation`, `kind:ui`. `locked:<contract or table>` labels mean only one open issue may hold that lock at a time.

## Dependencies (must be `done` first)
- {{dep:navigation/04}} - Port `COMEN01C` - Main Menu for the Regular users
- {{dep:navigation/14}} - Angular shell: workspace, routing, session store and PF-key service
- {{dep:navigation/13}} - Golden screens for `navigation` (CICS capture, blocked)
- {{dep:navigation/18}} - UI screen `COMEN01` / CM00: Angular screen with the fields of the BMS map (layout)

## Status
Label `pending-golden` (states: `todo` / `in-progress` / `done`; special: `pending-golden`, `blocked`, `close-on-publish`).
