---
key: accounts/39
title: UI parity `COACTVW` / CAVW: Angular screen + REST back end (`COACTVWC`)
labels: pending-golden, ctx:accounts, kind:ui
depends: accounts/06, navigation/14, accounts/29
order: 130
---
# UI parity `COACTVW` / CAVW: Angular screen + REST back end (`COACTVWC`)

## Objective
Rewrite the 3270 screen **`COACTVW`** (transaction `CAVW`, program `COACTVWC`) as a parity pair: the REST back end (the `COACTVWC` port, issue {{dep:accounts/06}}) and an Angular screen in `ui/src/app/accounts/coactvw/` with the same fields, validations and PF-key behaviour.

## Context
- BMS definition: [`app/bms/COACTVW.bms`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/bms/COACTVW.bms); symbolic map: [`app/cpy-bms/COACTVW.CPY`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy-bms/COACTVW.CPY); program [`app/cbl/COACTVWC.cbl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COACTVWC.cbl).
- Parity means: every BMS field exists in the Angular form with the same name, order (row/col), maximum length and protection (`ASKIP` = read-only, `UNPROT` = editable, `NUM` = numeric); every validation message of the COBOL program is produced for the same input; every PF key listed below has the same effect.
- Oracle: **static** (BMS definition + COBOL text). Golden screens of the legacy are `blocked` until a CICS runtime exists (see {{dep:accounts/29}}); this issue carries `pending-golden`.

### BMS fields (37)
| Field | Row | Col | Length | Attributes | Mode | In symbolic map |
|---|---|---|---|---|---|---|
| `TRNNAME` | 1 | 7 | 4 | ASKIP,FSET,NORM | output | yes |
| `TITLE01` | 1 | 21 | 40 | ASKIP,NORM | output | yes |
| `CURDATE` | 1 | 71 | 8 | ASKIP,NORM | output | yes |
| `PGMNAME` | 2 | 7 | 8 | ASKIP,NORM | output | yes |
| `TITLE02` | 2 | 21 | 40 | ASKIP,NORM | output | yes |
| `CURTIME` | 2 | 71 | 8 | ASKIP,NORM | output | yes |
| `ACCTSID` | 5 | 38 | 11 | FSET,IC,NORM,UNPROT | input | yes |
| `ACSTTUS` | 5 | 70 | 1 | ASKIP | output | yes |
| `ADTOPEN` | 6 | 17 | 10 |  | input | yes |
| `ACRDLIM` | 6 | 61 | 15 |  | input | yes |
| `AEXPDT` | 7 | 17 | 10 |  | input | yes |
| `ACSHLIM` | 7 | 61 | 15 |  | input | yes |
| `AREISDT` | 8 | 17 | 10 |  | input | yes |
| `ACURBAL` | 8 | 61 | 15 |  | input | yes |
| `ACRCYCR` | 9 | 61 | 15 |  | input | yes |
| `AADDGRP` | 10 | 23 | 10 |  | input | yes |
| `ACRCYDB` | 10 | 61 | 15 |  | input | yes |
| `ACSTNUM` | 12 | 23 | 9 |  | input | yes |
| `ACSTSSN` | 12 | 54 | 12 |  | input | yes |
| `ACSTDOB` | 13 | 23 | 10 |  | input | yes |
| `ACSTFCO` | 13 | 61 | 3 |  | input | yes |
| `ACSFNAM` | 15 | 1 | 25 |  | input | yes |
| `ACSMNAM` | 15 | 28 | 25 |  | input | yes |
| `ACSLNAM` | 15 | 55 | 25 |  | input | yes |
| `ACSADL1` | 16 | 10 | 50 |  | input | yes |
| `ACSSTTE` | 16 | 73 | 2 |  | input | yes |
| `ACSADL2` | 17 | 10 | 50 |  | input | yes |
| `ACSZIPC` | 17 | 73 | 5 |  | input | yes |
| `ACSCITY` | 18 | 10 | 50 |  | input | yes |
| `ACSCTRY` | 18 | 73 | 3 |  | input | yes |
| `ACSPHN1` | 19 | 10 | 13 |  | input | yes |
| `ACSGOVT` | 19 | 58 | 20 |  | input | yes |
| `ACSPHN2` | 20 | 10 | 13 |  | input | yes |
| `ACSEFTC` | 20 | 41 | 10 |  | input | yes |
| `ACSPFLG` | 20 | 78 | 1 |  | input | yes |
| `INFOMSG` | 22 | 23 | 45 | PROT | output | yes |
| `ERRMSG` | 23 | 1 | 78 | ASKIP,BRT,FSET | output | yes |

### PF/AID keys referenced by the program
- `CCARD-AID-ENTER` at [`app/cbl/COACTVWC.cbl:307`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COACTVWC.cbl#L307) (+1 more)
- `CCARD-AID-PFK03` at [`app/cbl/COACTVWC.cbl:308`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COACTVWC.cbl#L308) (+1 more)

### Validation paragraphs (behaviour to reproduce)
- `2200-EDIT-MAP-INPUTS` at [`app/cbl/COACTVWC.cbl:622`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COACTVWC.cbl#L622)
- `2210-EDIT-ACCOUNT` at [`app/cbl/COACTVWC.cbl:649`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COACTVWC.cbl#L649)

## Suggested steps
1. Write `COACTVW.screen.ts` (a `ScreenDefinition` generated from the table above, not typed by hand) and the component using the shared `ScreenFormComponent`.
2. Bind each action key to the REST call of the back-end issue; show the program messages on the error line exactly as in the COBOL (`WS-MESSAGE`).
3. Add the parity test `COACTVW.parity.spec.ts`: fields vs `analysis/bms_fields.tsv`, lengths, protection, PF-key map.

## Acceptance criteria
- [ ] `cd ui && npm test -- --watch=false --include='src/app/accounts/coactvw/**'` is green and includes the field-parity test (all 37 fields).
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
- Node `PGM:COACTVWC` (online, 810 lines, `app/cbl/COACTVWC.cbl`) in `CTX:accounts` (rule `R8`).
- Edge `XCTL`: `PGM:COACTVWC` -> `PGM:COMEN01C` (`navigation`).
- Edge `XCTL`: `PGM:COMEN01C` (`navigation`) -> `PGM:COACTVWC`.
- Edge `DATA-R`: `PGM:COACTVWC` -> `ENT:ACCTDATA` (owner `accounts`).
- Edge `DATA-R`: `PGM:COACTVWC` -> `ENT:CARDXREF` (owner `transactions`; **cross-context**).
- Edge `DATA-R`: `PGM:COACTVWC` -> `ENT:CUSTDATA` (owner `accounts`).
  - evidence `DATA-R` ACCTDATA->TRANSACT: `app/cbl/COACTVWC.cbl:727`
- Edge `COPY`: `PGM:COACTVWC` -> `CPY:COACTVW` (class `private`, line 229).
- Edge `COPY`: `PGM:COACTVWC` -> `CPY:COCOM01Y` (class `kernel`, line 211).
- Edge `COPY`: `PGM:COACTVWC` -> `CPY:COTTL01Y` (class `kernel`, line 226).
- Edge `COPY`: `PGM:COACTVWC` -> `CPY:CSDAT01Y` (class `kernel`, line 232).
- Edge `COPY`: `PGM:COACTVWC` -> `CPY:CSMSG01Y` (class `kernel`, line 235).
- Edge `COPY`: `PGM:COACTVWC` -> `CPY:CSMSG02Y` (class `boundary`, line 238).
- Edge `COPY`: `PGM:COACTVWC` -> `CPY:CSUSR01Y` (class `kernel`, line 241).
- Edge `COPY`: `PGM:COACTVWC` -> `CPY:CVACT01Y` (class `kernel`, line 244).
- Edge `COPY`: `PGM:COACTVWC` -> `CPY:CVACT02Y` (class `kernel`, line 248).
- Edge `COPY`: `PGM:COACTVWC` -> `CPY:CVACT03Y` (class `kernel`, line 251).
- Edge `COPY`: `PGM:COACTVWC` -> `CPY:CVCRD01Y` (class `boundary`, line 207).
- Edge `COPY`: `PGM:COACTVWC` -> `CPY:CVCUS01Y` (class `kernel`, line 254).
- Edge `COPY`: `PGM:COACTVWC` -> `CPY:DFHAID` (class `external-CICS`, line 222).
- Edge `COPY`: `PGM:COACTVWC` -> `CPY:DFHBMSCA` (class `external-CICS`, line 221).
- Node `TRN:CAVW` -> `PGM:COACTVWC` (CSD).

## Cut rules applied
Rule ids are those of `docs/bounded-context-method.md` §2.2 (evidence per program in `analysis/partition-report.md`):
- `R8` - Online/batch program without owned-entity writes follows the entity bound to the domain copybooks it uses.
- `R6` - Read-only online program (or entity without writer) follows the largest number of distinct entities read.
- `R2` - Entity group: entities written by the same online program, which is the only online writer of at least one, belong to the same group (transitive closure).
- `R4` - Owner of an entity = the context of the group that contains it (only entities with an online writer).
- `R14` - Cross-context read: edge DATA-R.

## Acceptance (execution compliance)
- **Acceptance command:** `acceptance/run-all.sh --issue accounts/39` (from the repository root; the issue is `done` only when it exits 0).
- Execution compliance = the Java system must reproduce, for the same inputs, what the legacy COBOL produced: (a) program output / screens, (b) resulting state of the data entities, (c) MQ messages put on the queues. The oracle is the golden recorded from the legacy program (GnuCOBOL for batch), never a hand-written expectation.
- Oracle class **C - static oracle (online program)**: GnuCOBOL cannot run `EXEC CICS`; until a CICS runtime or recorded 3270 sessions exist, the oracle is the BMS map definition (`CCARD-NEXT-MAPSET`, `LIT-THISMAPSET`; field names, positions, lengths from `app/bms`) and the message texts in the COBOL (method document §6.5).
- Characterization command: `acceptance/run-all.sh --issue accounts/39`; expected result: every BMS field of the map(s) exists in the Java response with the same length, the PF-key transitions match the XCTL/RETURN edges above, data state: no entity written (read-only). Behavioural equivalence on recorded screens stays an open point until the CICS oracle exists (see open decisions).

## Acceptance

- Test id: `accounts/39` (type `golden-online`, status `blocked-by-D5`)
- Command: `acceptance/run-all.sh --issue accounts/39`
- Oracle: `none yet`
- Note: UI parity needs CICS screen goldens (D5).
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
- **D7** `S9(10)V99` overpunch and message code page (point 17, signs part) - **relevant** (see `docs/open-decisions.md#d7` and the ADR in `docs/decisions/`)
- **D10** Threshold sensitivity (point 4) - **relevant** (see `docs/open-decisions.md#d10` and the ADR in `docs/decisions/`)
- **D16** REST and event names derived from a template (point 15) - **relevant** (see `docs/open-decisions.md#d16` and the ADR in `docs/decisions/`)
- Other decisions (not flagged for this issue): D1, D2, D3, D4, D6, D8, D9, D11, D12, D13, D14, D15, D17, D18.

## Worktree and labels
- Create your isolated worktree: `git worktree add ../wt/accounts-39 -b agent/accounts/39` (one worktree per agent and per issue; never share state between agents).
- Labels: `pending-golden`, `ctx:accounts`, `kind:ui`. `locked:<contract or table>` labels mean only one open issue may hold that lock at a time.

## Dependencies (must be `done` first)
- {{dep:accounts/06}} - Port `COACTVWC` - Accept and process Account View request          *
- {{dep:navigation/14}} - Angular shell: workspace, routing, session store and PF-key service
- {{dep:accounts/29}} - Golden screens for `accounts` (CICS capture, blocked)

## Status
Label `pending-golden` (states: `todo` / `in-progress` / `done`; special: `pending-golden`, `blocked`, `close-on-publish`).
