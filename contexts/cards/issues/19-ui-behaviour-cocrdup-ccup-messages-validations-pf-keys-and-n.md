---
key: cards/19
title: UI behaviour `COCRDUP` / CCUP: messages, validations, PF keys and navigation (`COCRDUPC`)
labels: pending-golden, ctx:cards, kind:ui
depends: cards/07, navigation/14, cards/14, cards/22
order: 142
---
# UI behaviour `COCRDUP` / CCUP: messages, validations, PF keys and navigation (`COCRDUPC`)

## Objective
Give the Angular screen of **`COCRDUP`** (transaction `CCUP`, program `COCRDUPC`) the **behaviour** of the legacy screen: bind it to the REST back end (the `COCRDUPC` port, issue {{dep:cards/07}}) so that messages, validations, PF keys and navigation are those of the COBOL program. The screen itself (fields and layout) is a separate issue that does not wait for this one: see "Split" below.

## Context
- BMS definition: [`app/bms/COCRDUP.bms`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/bms/COCRDUP.bms); symbolic map: [`app/cpy-bms/COCRDUP.CPY`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy-bms/COCRDUP.CPY); program [`app/cbl/COCRDUPC.cbl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COCRDUPC.cbl).
- **Split (screen / behaviour).** The appearance of a screen is fully defined by its BMS map; its behaviour lives in the COBOL program. The two are separate issues: the *screen* issue (fields, positions, lengths, protection; oracle = the BMS map, executable today) and this *behaviour* issue.
- Behaviour parity means: every validation message of the COBOL program is produced for the same input; every PF key listed below has the same effect; the same fields are filled, the cursor and the next screen are the same.
- Oracle: **missing**. Behaviour needs the legacy screens recorded case by case, which requires running the CICS program (see {{dep:cards/14}}); until then this issue carries `pending-golden` and its acceptance test reports `BLOCKED`. Tests written from the COBOL text alone are useful but are not an oracle: nobody checks that they describe what the program does.

### BMS fields (17)
| Field | Row | Col | Length | Attributes | Mode | In symbolic map |
|---|---|---|---|---|---|---|
| `TRNNAME` | 1 | 7 | 4 | ASKIP,FSET,NORM | output | yes |
| `TITLE01` | 1 | 21 | 40 | ASKIP,NORM | output | yes |
| `CURDATE` | 1 | 71 | 8 | ASKIP,NORM | output | yes |
| `PGMNAME` | 2 | 7 | 8 | ASKIP,NORM | output | yes |
| `TITLE02` | 2 | 21 | 40 | ASKIP,NORM | output | yes |
| `CURTIME` | 2 | 71 | 8 | ASKIP,NORM | output | yes |
| `ACCTSID` | 7 | 45 | 11 | FSET,IC,NORM,PROT | output | yes |
| `CARDSID` | 8 | 45 | 16 | FSET,NORM,UNPROT | input | yes |
| `CRDNAME` | 11 | 25 | 50 | UNPROT | input | yes |
| `CRDSTCD` | 13 | 25 | 1 | UNPROT | input | yes |
| `EXPMON` | 15 | 25 | 2 | UNPROT | input | yes |
| `EXPYEAR` | 15 | 30 | 4 | UNPROT | input | yes |
| `EXPDAY` | 15 | 36 | 2 | DRK,FSET,PROT | output | yes |
| `INFOMSG` | 20 | 25 | 40 | PROT | output | yes |
| `ERRMSG` | 23 | 1 | 80 | ASKIP,BRT,FSET | output | yes |
| `FKEYS` | 24 | 1 | 21 | ASKIP,NORM | output | yes |
| `FKEYSC` | 24 | 23 | 18 | ASKIP,DRK | output | yes |

### PF/AID keys referenced by the program
- `CCARD-AID-ENTER` at [`app/cbl/COCRDUPC.cbl:414`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COCRDUPC.cbl#L414) (+1 more)
- `CCARD-AID-PFK03` at [`app/cbl/COCRDUPC.cbl:415`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COCRDUPC.cbl#L415) (+2 more)
- `CCARD-AID-PFK05` at [`app/cbl/COCRDUPC.cbl:416`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COCRDUPC.cbl#L416) (+1 more)
- `CCARD-AID-PFK12` at [`app/cbl/COCRDUPC.cbl:418`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COCRDUPC.cbl#L418) (+2 more)

### Validation paragraphs (behaviour to reproduce)
- `1200-EDIT-MAP-INPUTS` at [`app/cbl/COCRDUPC.cbl:641`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COCRDUPC.cbl#L641)
- `1210-EDIT-ACCOUNT` at [`app/cbl/COCRDUPC.cbl:721`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COCRDUPC.cbl#L721)
- `1220-EDIT-CARD` at [`app/cbl/COCRDUPC.cbl:762`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COCRDUPC.cbl#L762)
- `1230-EDIT-NAME` at [`app/cbl/COCRDUPC.cbl:806`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COCRDUPC.cbl#L806)
- `1240-EDIT-CARDSTATUS` at [`app/cbl/COCRDUPC.cbl:845`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COCRDUPC.cbl#L845)
- `1250-EDIT-EXPIRY-MON` at [`app/cbl/COCRDUPC.cbl:877`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COCRDUPC.cbl#L877)
- `1260-EDIT-EXPIRY-YEAR` at [`app/cbl/COCRDUPC.cbl:913`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COCRDUPC.cbl#L913)
- `9300-CHECK-CHANGE-IN-REC` at [`app/cbl/COCRDUPC.cbl:1498`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COCRDUPC.cbl#L1498)

## Suggested steps
1. Start from the screen delivered by the screen issue (`ui/src/app/cards/cocrdup/`); do not change its field definition here.
2. Bind each action key to the REST call of the back-end issue; show the program messages on the error line exactly as in the COBOL (`WS-MESSAGE`).
3. Add one test per recorded legacy case (input, key pressed -> fields, message, next screen) once the screen goldens exist.

## Acceptance criteria
- [ ] `cd ui && npm test -- --watch=false --include='src/app/cards/cocrdup/**'` is green.
- [ ] Each PF key above is bound to the same action as in the COBOL (test per key).
- [ ] Validation messages: one test per EDIT/VALID/CHECK paragraph above with the message text taken from the COBOL source.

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
- Node `PGM:COCRDUPC` (online, 1365 lines, `app/cbl/COCRDUPC.cbl`) in `CTX:cards` (rule `R5`).
- Edge `XCTL`: `PGM:COCRDUPC` -> `PGM:COMEN01C` (`navigation`).
- Edge `XCTL`: `PGM:COCRDLIC` (`cards`) -> `PGM:COCRDUPC`.
- Edge `XCTL`: `PGM:COMEN01C` (`navigation`) -> `PGM:COCRDUPC`.
- Edge `DATA-W` (+DATA-R): `PGM:COCRDUPC` -> `ENT:CARDDATA` (owner `cards`).
- Edge `COPY`: `PGM:COCRDUPC` -> `CPY:COCOM01Y` (class `kernel`, line 272).
- Edge `COPY`: `PGM:COCRDUPC` -> `CPY:COCRDUP` (class `private`, line 334).
- Edge `COPY`: `PGM:COCRDUPC` -> `CPY:COTTL01Y` (class `kernel`, line 332).
- Edge `COPY`: `PGM:COCRDUPC` -> `CPY:CSDAT01Y` (class `kernel`, line 337).
- Edge `COPY`: `PGM:COCRDUPC` -> `CPY:CSMSG01Y` (class `kernel`, line 340).
- Edge `COPY`: `PGM:COCRDUPC` -> `CPY:CSMSG02Y` (class `boundary`, line 343).
- Edge `COPY`: `PGM:COCRDUPC` -> `CPY:CSUSR01Y` (class `kernel`, line 346).
- Edge `COPY`: `PGM:COCRDUPC` -> `CPY:CVACT02Y` (class `kernel`, line 353).
- Edge `COPY`: `PGM:COCRDUPC` -> `CPY:CVCRD01Y` (class `boundary`, line 268).
- Edge `COPY`: `PGM:COCRDUPC` -> `CPY:CVCUS01Y` (class `kernel`, line 359).
- Edge `COPY`: `PGM:COCRDUPC` -> `CPY:DFHAID` (class `external-CICS`, line 328).
- Edge `COPY`: `PGM:COCRDUPC` -> `CPY:DFHBMSCA` (class `external-CICS`, line 327).
- Node `TRN:CCUP` -> `PGM:COCRDUPC` (CSD).

## Cut rules applied
Rule ids are those of `docs/bounded-context-method.md` §2.2 (evidence per program in `analysis/partition-report.md`):
- `R5` - Online program writing entities of one group belongs to that context.
- `R2` - Entity group: entities written by the same online program, which is the only online writer of at least one, belong to the same group (transitive closure).
- `R4` - Owner of an entity = the context of the group that contains it (only entities with an online writer).

## Acceptance (execution compliance)
- **Acceptance command:** `acceptance/run-all.sh --issue cards/19` (from the repository root; the issue is `done` only when it exits 0).
- Execution compliance = the Java system must reproduce, for the same inputs, what the legacy COBOL produced: (a) program output / screens, (b) resulting state of the data entities, (c) MQ messages put on the queues. The oracle is the golden recorded from the legacy program (GnuCOBOL for batch), never a hand-written expectation.
- Oracle class **C - static oracle (online program)**: GnuCOBOL cannot run `EXEC CICS`; until a CICS runtime or recorded 3270 sessions exist, the oracle is the BMS map definition (`CCARD-NEXT-MAPSET`, `LIT-THISMAPSET`; field names, positions, lengths from `app/bms`) and the message texts in the COBOL (method document §6.5).
- Characterization command: `acceptance/run-all.sh --issue cards/19`; expected result: every BMS field of the map(s) exists in the Java response with the same length, the PF-key transitions match the XCTL/RETURN edges above, data state: entities written `CARDDATA`. Behavioural equivalence on recorded screens stays an open point until the CICS oracle exists (see open decisions).

## Acceptance

- Test id: `cards/19` (type `golden-online`, status `blocked-by-D5`)
- Command: `acceptance/run-all.sh --issue cards/19`
- Oracle: `none yet`
- Note: UI behaviour needs CICS screen goldens (D5).
- Done when the command exits 0 with result `PASS`; `PENDING`/`BLOCKED` results always exit non-zero.

(Snippet generated by `acceptance/tools/build_manifest.py` from `acceptance/issue-links.json`.)

## Required reading
Read these before writing code (paths relative to the repository root):
- `docs/migration-plan.md` - overall plan, target architecture, issue order (rule: every issue is verified by its characterization test, see `acceptance/README.md`).
- `docs/bounded-context-method.md` - §2.2 cut rules.
- `contexts/cards/context.yaml` and `contexts/cards/README.md` - this context's definition and minimal contract.
- `docs/inconsistencies.md` - register of legacy inconsistencies (do not replicate silently); no entry names this scope directly, scan the register for the entities involved.
- `docs/open-decisions.md` - decisions D1-D18 (see next section).
- `acceptance/README.md` - how the acceptance apparatus (execution compliance) works.

## Open decisions
Decisions recorded in `docs/open-decisions.md`. All of them are decided; those marked **relevant** change how this issue is implemented and must be respected. Where a decision is not yet applied to `analysis/partition.json` (D1/R16, D6), follow the official partition and the contract stated in the decision, and comment on the issue if they conflict.
- **D5** CICS screens: characterization and parity rewrite in Java + Angular (point 11) - **relevant** (see `docs/open-decisions.md#d5` and the ADR in `docs/decisions/`)
- **D16** REST and event names derived from a template (point 15) - **relevant** (see `docs/open-decisions.md#d16` and the ADR in `docs/decisions/`)
- **D18** Residuals of the `cards` context (point 18) - **relevant** (see `docs/open-decisions.md#d18` and the ADR in `docs/decisions/`)
- Other decisions (not flagged for this issue): D1, D2, D3, D4, D6, D7, D8, D9, D10, D11, D12, D13, D14, D15, D17.

## Worktree and labels
- Create your isolated worktree: `git worktree add ../wt/cards-19 -b agent/cards/19` (one worktree per agent and per issue; never share state between agents).
- Labels: `pending-golden`, `ctx:cards`, `kind:ui`. `locked:<contract or table>` labels mean only one open issue may hold that lock at a time.

## Dependencies (must be `done` first)
- {{dep:cards/07}} - Port `COCRDUPC` - Accept and process credit card detail request    *
- {{dep:navigation/14}} - Angular shell: workspace, routing, session store and PF-key service
- {{dep:cards/14}} - Golden screens for `cards` (CICS capture, blocked)
- {{dep:cards/22}} - UI screen `COCRDUP` / CCUP: Angular screen with the fields of the BMS map (layout)

## Status
Label `pending-golden` (states: `todo` / `in-progress` / `done`; special: `pending-golden`, `blocked`, `close-on-publish`).
