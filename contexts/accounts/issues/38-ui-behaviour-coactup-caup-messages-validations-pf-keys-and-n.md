---
key: accounts/38
title: UI behaviour `COACTUP` / CAUP: messages, validations, PF keys and navigation (`COACTUPC`)
labels: pending-golden, ctx:accounts, kind:ui
depends: accounts/11, navigation/14, accounts/29, accounts/40
order: 130
---
# UI behaviour `COACTUP` / CAUP: messages, validations, PF keys and navigation (`COACTUPC`)

## Objective
Give the Angular screen of **`COACTUP`** (transaction `CAUP`, program `COACTUPC`) the **behaviour** of the legacy screen: bind it to the REST back end (the `COACTUPC` port, issue {{dep:accounts/11}}) so that messages, validations, PF keys and navigation are those of the COBOL program. The screen itself (fields and layout) is a separate issue that does not wait for this one: see "Split" below.

## Context
- BMS definition: [`app/bms/COACTUP.bms`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/bms/COACTUP.bms); symbolic map: [`app/cpy-bms/COACTUP.CPY`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy-bms/COACTUP.CPY); program [`app/cbl/COACTUPC.cbl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COACTUPC.cbl).
- **Split (screen / behaviour).** The appearance of a screen is fully defined by its BMS map; its behaviour lives in the COBOL program. The two are separate issues: the *screen* issue (fields, positions, lengths, protection; oracle = the BMS map, executable today) and this *behaviour* issue.
- Behaviour parity means: every validation message of the COBOL program is produced for the same input; every PF key listed below has the same effect; the same fields are filled, the cursor and the next screen are the same.
- Oracle: **missing**. Behaviour needs the legacy screens recorded case by case, which requires running the CICS program (see {{dep:accounts/29}}); until then this issue carries `pending-golden` and its acceptance test reports `BLOCKED`. Tests written from the COBOL text alone are useful but are not an oracle: nobody checks that they describe what the program does.

### BMS fields (54)
| Field | Row | Col | Length | Attributes | Mode | In symbolic map |
|---|---|---|---|---|---|---|
| `TRNNAME` | 1 | 7 | 4 | ASKIP,FSET,NORM | output | yes |
| `TITLE01` | 1 | 21 | 40 | ASKIP,NORM | output | yes |
| `CURDATE` | 1 | 71 | 8 | ASKIP,NORM | output | yes |
| `PGMNAME` | 2 | 7 | 8 | ASKIP,NORM | output | yes |
| `TITLE02` | 2 | 21 | 40 | ASKIP,NORM | output | yes |
| `CURTIME` | 2 | 71 | 8 | ASKIP,NORM | output | yes |
| `ACCTSID` | 5 | 38 | 11 | IC,UNPROT | input | yes |
| `ACSTTUS` | 5 | 70 | 1 | UNPROT | input | yes |
| `OPNYEAR` | 6 | 17 | 4 | FSET,UNPROT | input | yes |
| `OPNMON` | 6 | 24 | 2 | UNPROT | input | yes |
| `OPNDAY` | 6 | 29 | 2 | UNPROT | input | yes |
| `ACRDLIM` | 6 | 61 | 15 | FSET,UNPROT | input | yes |
| `EXPYEAR` | 7 | 17 | 4 | UNPROT | input | yes |
| `EXPMON` | 7 | 24 | 2 | UNPROT | input | yes |
| `EXPDAY` | 7 | 29 | 2 | UNPROT | input | yes |
| `ACSHLIM` | 7 | 61 | 15 | FSET,UNPROT | input | yes |
| `RISYEAR` | 8 | 17 | 4 | UNPROT | input | yes |
| `RISMON` | 8 | 24 | 2 | UNPROT | input | yes |
| `RISDAY` | 8 | 29 | 2 | UNPROT | input | yes |
| `ACURBAL` | 8 | 61 | 15 | FSET,UNPROT | input | yes |
| `ACRCYCR` | 9 | 61 | 15 | FSET,UNPROT | input | yes |
| `AADDGRP` | 10 | 23 | 10 | UNPROT | input | yes |
| `ACRCYDB` | 10 | 61 | 15 | FSET,UNPROT | input | yes |
| `ACSTNUM` | 12 | 23 | 9 | UNPROT | input | yes |
| `ACTSSN1` | 12 | 55 | 3 | UNPROT | input | yes |
| `ACTSSN2` | 12 | 61 | 2 | UNPROT | input | yes |
| `ACTSSN3` | 12 | 66 | 4 | UNPROT | input | yes |
| `DOBYEAR` | 13 | 23 | 4 | UNPROT | input | yes |
| `DOBMON` | 13 | 30 | 2 | UNPROT | input | yes |
| `DOBDAY` | 13 | 35 | 2 | UNPROT | input | yes |
| `ACSTFCO` | 13 | 62 | 3 | UNPROT | input | yes |
| `ACSFNAM` | 15 | 1 | 25 | UNPROT | input | yes |
| `ACSMNAM` | 15 | 28 | 25 | UNPROT | input | yes |
| `ACSLNAM` | 15 | 55 | 25 | UNPROT | input | yes |
| `ACSADL1` | 16 | 10 | 50 | UNPROT | input | yes |
| `ACSSTTE` | 16 | 73 | 2 | UNPROT | input | yes |
| `ACSADL2` | 17 | 10 | 50 | UNPROT | input | yes |
| `ACSZIPC` | 17 | 73 | 5 | UNPROT | input | yes |
| `ACSCITY` | 18 | 10 | 50 | UNPROT | input | yes |
| `ACSCTRY` | 18 | 73 | 3 | UNPROT | input | yes |
| `ACSPH1A` | 19 | 10 | 3 | UNPROT | input | yes |
| `ACSPH1B` | 19 | 14 | 3 | UNPROT | input | yes |
| `ACSPH1C` | 19 | 18 | 4 | UNPROT | input | yes |
| `ACSGOVT` | 19 | 58 | 20 | UNPROT | input | yes |
| `ACSPH2A` | 20 | 10 | 3 | UNPROT | input | yes |
| `ACSPH2B` | 20 | 14 | 3 | UNPROT | input | yes |
| `ACSPH2C` | 20 | 18 | 4 | UNPROT | input | yes |
| `ACSEFTC` | 20 | 41 | 10 | UNPROT | input | yes |
| `ACSPFLG` | 20 | 78 | 1 | UNPROT | input | yes |
| `INFOMSG` | 22 | 23 | 45 | ASKIP | output | yes |
| `ERRMSG` | 23 | 1 | 78 | ASKIP,BRT,FSET | output | yes |
| `FKEYS` | 24 | 1 | 21 | ASKIP,NORM | output | yes |
| `FKEY05` | 24 | 23 | 7 | ASKIP,DRK | output | yes |
| `FKEY12` | 24 | 31 | 10 | ASKIP,DRK | output | yes |

### PF/AID keys referenced by the program
- `CCARD-AID-ENTER` at [`app/cbl/COACTUPC.cbl:906`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COACTUPC.cbl#L906) (+1 more)
- `CCARD-AID-PFK03` at [`app/cbl/COACTUPC.cbl:907`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COACTUPC.cbl#L907) (+2 more)
- `CCARD-AID-PFK05` at [`app/cbl/COACTUPC.cbl:908`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COACTUPC.cbl#L908) (+1 more)
- `CCARD-AID-PFK12` at [`app/cbl/COACTUPC.cbl:910`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COACTUPC.cbl#L910) (+1 more)

### Validation paragraphs (behaviour to reproduce)
- `1200-EDIT-MAP-INPUTS` at [`app/cbl/COACTUPC.cbl:1429`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COACTUPC.cbl#L1429)
- `1210-EDIT-ACCOUNT` at [`app/cbl/COACTUPC.cbl:1783`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COACTUPC.cbl#L1783)
- `1215-EDIT-MANDATORY` at [`app/cbl/COACTUPC.cbl:1824`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COACTUPC.cbl#L1824)
- `1220-EDIT-YESNO` at [`app/cbl/COACTUPC.cbl:1856`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COACTUPC.cbl#L1856)
- `1225-EDIT-ALPHA-REQD` at [`app/cbl/COACTUPC.cbl:1898`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COACTUPC.cbl#L1898)
- `1230-EDIT-ALPHANUM-REQD` at [`app/cbl/COACTUPC.cbl:1955`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COACTUPC.cbl#L1955)
- `1235-EDIT-ALPHA-OPT` at [`app/cbl/COACTUPC.cbl:2012`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COACTUPC.cbl#L2012)
- `1240-EDIT-ALPHANUM-OPT` at [`app/cbl/COACTUPC.cbl:2061`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COACTUPC.cbl#L2061)
- `1245-EDIT-NUM-REQD` at [`app/cbl/COACTUPC.cbl:2109`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COACTUPC.cbl#L2109)
- `1250-EDIT-SIGNED-9V2` at [`app/cbl/COACTUPC.cbl:2180`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COACTUPC.cbl#L2180)
- `1260-EDIT-US-PHONE-NUM` at [`app/cbl/COACTUPC.cbl:2225`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COACTUPC.cbl#L2225)
- `1265-EDIT-US-SSN` at [`app/cbl/COACTUPC.cbl:2431`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COACTUPC.cbl#L2431)
- `1270-EDIT-US-STATE-CD` at [`app/cbl/COACTUPC.cbl:2493`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COACTUPC.cbl#L2493)
- `1275-EDIT-FICO-SCORE` at [`app/cbl/COACTUPC.cbl:2514`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COACTUPC.cbl#L2514)
- `1280-EDIT-US-STATE-ZIP-CD` at [`app/cbl/COACTUPC.cbl:2536`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COACTUPC.cbl#L2536)
- `9700-CHECK-CHANGE-IN-REC` at [`app/cbl/COACTUPC.cbl:4109`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COACTUPC.cbl#L4109)

## Suggested steps
1. Start from the screen delivered by the screen issue (`ui/src/app/accounts/coactup/`); do not change its field definition here.
2. Bind each action key to the REST call of the back-end issue; show the program messages on the error line exactly as in the COBOL (`WS-MESSAGE`).
3. Add one test per recorded legacy case (input, key pressed -> fields, message, next screen) once the screen goldens exist.

## Acceptance criteria
- [ ] `cd ui && npm test -- --watch=false --include='src/app/accounts/coactup/**'` is green.
- [ ] Each PF key above is bound to the same action as in the COBOL (test per key).
- [ ] Validation messages: one test per EDIT/VALID/CHECK paragraph above with the message text taken from the COBOL source.

### How to work on this issue (self-contained)
- Repository: `ltoscano/carddemo-migrazione-java`. Java module of this context: `contexts/accounts/` (Maven, Java 21, Spring Boot 3.5.16). Run all commands from that directory unless stated otherwise.
- Upstream legacy source is **not** vendored here. Obtain it with: `git clone https://github.com/aws-samples/aws-mainframe-modernization-carddemo.git upstream && git -C upstream checkout 59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e` (Apache-2.0). All `path:line` references below are relative to that checkout and are linked to the exact commit.
- Analysis tooling (read-only, deterministic): `tools/legacy-analysis/` (README there). Pre-computed outputs: `analysis/` (`deps.json`, `partition.json`, `test-groups.json`, `nondeterminism.json`).
- Rules for every issue: amounts are `BigDecimal` (never `double`/`float`); keep the COBOL behaviour, do not invent idempotency or validations; stay inside the files named in this issue; if the COBOL contradicts a contract written here, stop and comment on the issue instead of guessing.
- Status label: this issue carries `todo`. Replace it with `in-progress` when you start and `done` when all acceptance criteria pass.

## Bounded context reference
- Context: `accounts` (anchor entity `ACCTDATA`), definition file [`contexts/accounts/context.yaml`](../context.yaml)
- Context hash (sha256 of `accounts` in `analysis/partition.json`, canonical JSON, reproduce with `python3 scripts/context_hash.py accounts`): `88b55572d08aad4379f0bd86713ac2f45bdca94b4faf0cf065a43157ff7b342a`
- `analysis/partition.json` sha256 `54b42fa669bbccc1c49a14fd2512dc87a91c28360e19d9303a4a2971ef70cb47`; `analysis/deps.json` sha256 `2ae1832e0fb86ebc6bd44deaccf61e76027ec347ba6ad1761812f17b8348f946`; `analysis/test-groups.json` sha256 `1de48d339f225374ffe8fe2f503472ecb74f8e916fd16c0b29f59e23771424f0`
- Owned entities: `ACCTDATA`, `CUSTDATA`, `DISCGRP`; programs in the context: `CBACT01C`, `CBACT04C`, `CBCUS01C`, `CBSTM03A`, `CBSTM03B`, `COACTUPC`, `COACTVWC`.

## Dependency-graph nodes and edges
Node ids: `CTX:` context, `PGM:` program, `ENT:` data entity, `CPY:` copybook, `TRN:` CICS transaction, `JOB:` JCL job/step. Edge kinds follow the method document (`CALL`, `XCTL`, `LINK`, `DATA-R`, `DATA-W`, `COPY`, `EXEC`). Source: `analysis/deps.json`, `analysis/partition.json`.
- Node `PGM:COACTUPC` (online, 3368 lines, `app/cbl/COACTUPC.cbl`) in `CTX:accounts` (rule `R5`).
- Edge `XCTL`: `PGM:COACTUPC` -> `PGM:COMEN01C` (`navigation`).
- Edge `XCTL`: `PGM:COMEN01C` (`navigation`) -> `PGM:COACTUPC`.
- Edge `DATA-W` (+DATA-R): `PGM:COACTUPC` -> `ENT:ACCTDATA` (owner `accounts`).
- Edge `DATA-R`: `PGM:COACTUPC` -> `ENT:CARDXREF` (owner `transactions`; **cross-context**).
- Edge `DATA-W` (+DATA-R): `PGM:COACTUPC` -> `ENT:CUSTDATA` (owner `accounts`).
  - evidence `DATA-R` ACCTDATA->TRANSACT: `app/cbl/COACTUPC.cbl:3654`
- Edge `COPY`: `PGM:COACTUPC` -> `CPY:COACTUP` (class `private`, line 623).
- Edge `COPY`: `PGM:COACTUPC` -> `CPY:COCOM01Y` (class `kernel`, line 650).
- Edge `COPY`: `PGM:COACTUPC` -> `CPY:COTTL01Y` (class `kernel`, line 620).
- Edge `COPY`: `PGM:COACTUPC` -> `CPY:CSDAT01Y` (class `kernel`, line 626).
- Edge `COPY`: `PGM:COACTUPC` -> `CPY:CSLKPCDY` (class `private`, line 602).
- Edge `COPY`: `PGM:COACTUPC` -> `CPY:CSMSG01Y` (class `kernel`, line 629).
- Edge `COPY`: `PGM:COACTUPC` -> `CPY:CSMSG02Y` (class `boundary`, line 632).
- Edge `COPY`: `PGM:COACTUPC` -> `CPY:CSSETATY` (class `private`, line 3208).
- Edge `COPY`: `PGM:COACTUPC` -> `CPY:CSUSR01Y` (class `kernel`, line 635).
- Edge `COPY`: `PGM:COACTUPC` -> `CPY:CSUTLDPY` (class `private`, line 4232).
- Edge `COPY`: `PGM:COACTUPC` -> `CPY:CVACT01Y` (class `kernel`, line 640).
- Edge `COPY`: `PGM:COACTUPC` -> `CPY:CVACT03Y` (class `kernel`, line 643).
- Edge `COPY`: `PGM:COACTUPC` -> `CPY:CVCRD01Y` (class `boundary`, line 597).
- Edge `COPY`: `PGM:COACTUPC` -> `CPY:CVCUS01Y` (class `kernel`, line 646).
- Edge `COPY`: `PGM:COACTUPC` -> `CPY:DFHAID` (class `external-CICS`, line 616).
- Edge `COPY`: `PGM:COACTUPC` -> `CPY:DFHBMSCA` (class `external-CICS`, line 615).
- Node `TRN:CAUP` -> `PGM:COACTUPC` (CSD).

## Cut rules applied
Rule ids are those of `docs/bounded-context-method.md` §2.2 (evidence per program in `analysis/partition-report.md`):
- `R5` - Online program writing entities of one group belongs to that context.
- `R6` - Read-only online program (or entity without writer) follows the largest number of distinct entities read.
- `R2` - Entity group: entities written by the same online program, which is the only online writer of at least one, belong to the same group (transitive closure).
- `R4` - Owner of an entity = the context of the group that contains it (only entities with an online writer).
- `R14` - Cross-context read: edge DATA-R.

## Acceptance (execution compliance)
- **Acceptance command:** `acceptance/run-all.sh --issue accounts/38` (from the repository root; the issue is `done` only when it exits 0).
- Execution compliance = the Java system must reproduce, for the same inputs, what the legacy COBOL produced: (a) program output / screens, (b) resulting state of the data entities, (c) MQ messages put on the queues. The oracle is the golden recorded from the legacy program (GnuCOBOL for batch), never a hand-written expectation.
- Oracle class **C - static oracle (online program)**: GnuCOBOL cannot run `EXEC CICS`; until a CICS runtime or recorded 3270 sessions exist, the oracle is the BMS map definition (`CCARD-NEXT-MAPSET`, `LIT-THISMAPSET`; field names, positions, lengths from `app/bms`) and the message texts in the COBOL (method document §6.5).
- Characterization command: `acceptance/run-all.sh --issue accounts/38`; expected result: every BMS field of the map(s) exists in the Java response with the same length, the PF-key transitions match the XCTL/RETURN edges above, data state: entities written `ACCTDATA`, `CUSTDATA`. Behavioural equivalence on recorded screens stays an open point until the CICS oracle exists (see open decisions).

## Acceptance

- Test id: `accounts/38` (type `golden-online`, status `blocked-by-D5`)
- Command: `acceptance/run-all.sh --issue accounts/38`
- Oracle: `none yet`
- Note: UI behaviour needs CICS screen goldens (D5).
- Done when the command exits 0 with result `PASS`; `PENDING`/`BLOCKED` results always exit non-zero.

(Snippet generated by `acceptance/tools/build_manifest.py` from `acceptance/issue-links.json`.)

## Required reading
Read these before writing code (paths relative to the repository root):
- `docs/migration-plan.md` - overall plan, target architecture, issue order (rule: every issue is verified by its characterization test, see `acceptance/README.md`).
- `docs/bounded-context-method.md` - §2.2 cut rules.
- `contexts/accounts/context.yaml` and `contexts/accounts/README.md` - this context's definition and minimal contract.
- `docs/inconsistencies.md` - register of legacy inconsistencies (do not replicate silently): INC-LAY-01 — CDEMO-CARD-NUM numeric 9(16) while the card number is alphanumeric X(16).
- `docs/open-decisions.md` - decisions D1-D18 (see next section).
- `acceptance/README.md` - how the acceptance apparatus (execution compliance) works.

## Open decisions
Decisions recorded in `docs/open-decisions.md`. All of them are decided; those marked **relevant** change how this issue is implemented and must be respected. Where a decision is not yet applied to `analysis/partition.json` (D1/R16, D6), follow the official partition and the contract stated in the decision, and comment on the issue if they conflict.
- **D5** CICS screens: characterization and parity rewrite in Java + Angular (point 11) - **relevant** (see `docs/open-decisions.md#d5` and the ADR in `docs/decisions/`)
- **D6** Owner of CARDXREF / CXACAIX (point 1) - **relevant** (see `docs/open-decisions.md#d6` and the ADR in `docs/decisions/`)
- **D7** `S9(10)V99` overpunch and message code page (point 17, signs part) - **relevant** (see `docs/open-decisions.md#d7` and the ADR in `docs/decisions/`)
- **D16** REST and event names derived from a template (point 15) - **relevant** (see `docs/open-decisions.md#d16` and the ADR in `docs/decisions/`)
- Other decisions (not flagged for this issue): D1, D2, D3, D4, D8, D9, D10, D11, D12, D13, D14, D15, D17, D18.

## Worktree and labels
- Create your isolated worktree: `git worktree add ../wt/accounts-38 -b agent/accounts/38` (one worktree per agent and per issue; never share state between agents).
- Labels: `pending-golden`, `ctx:accounts`, `kind:ui`. `locked:<contract or table>` labels mean only one open issue may hold that lock at a time.

## Dependencies (must be `done` first)
- {{dep:accounts/11}} - Port `COACTUPC` - Accept and process ACCOUNT UPDATE                *
- {{dep:navigation/14}} - Angular shell: workspace, routing, session store and PF-key service
- {{dep:accounts/29}} - Golden screens for `accounts` (CICS capture, blocked)
- {{dep:accounts/40}} - UI screen `COACTUP` / CAUP: Angular screen with the fields of the BMS map (layout)

## Status
Label `pending-golden` (states: `todo` / `in-progress` / `done`; special: `pending-golden`, `blocked`, `close-on-publish`).
