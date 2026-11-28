---
key: cards/18
title: UI behaviour `COCRDSL` / CCDL: messages, validations, PF keys and navigation (`COCRDSLC`)
labels: pending-golden, ctx:cards, kind:ui
depends: cards/05, navigation/14, cards/14, cards/21
order: 140
---
# UI behaviour `COCRDSL` / CCDL: messages, validations, PF keys and navigation (`COCRDSLC`)

## Objective
Give the Angular screen of **`COCRDSL`** (transaction `CCDL`, program `COCRDSLC`) the **behaviour** of the legacy screen: bind it to the REST back end (the `COCRDSLC` port, issue {{dep:cards/05}}) so that messages, validations, PF keys and navigation are those of the COBOL program. The screen itself (fields and layout) is a separate issue that does not wait for this one: see "Split" below.

## Context
- BMS definition: [`app/bms/COCRDSL.bms`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/bms/COCRDSL.bms); symbolic map: [`app/cpy-bms/COCRDSL.CPY`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy-bms/COCRDSL.CPY); program [`app/cbl/COCRDSLC.cbl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COCRDSLC.cbl).
- **Split (screen / behaviour).** The appearance of a screen is fully defined by its BMS map; its behaviour lives in the COBOL program. The two are separate issues: the *screen* issue (fields, positions, lengths, protection; oracle = the BMS map, executable today) and this *behaviour* issue.
- Behaviour parity means: every validation message of the COBOL program is produced for the same input; every PF key listed below has the same effect; the same fields are filled, the cursor and the next screen are the same.
- Oracle: **missing**. Behaviour needs the legacy screens recorded case by case, which requires running the CICS program (see {{dep:cards/14}}); until then this issue carries `pending-golden` and its acceptance test reports `BLOCKED`. Tests written from the COBOL text alone are useful but are not an oracle: nobody checks that they describe what the program does.

### BMS fields (15)
| Field | Row | Col | Length | Attributes | Mode | In symbolic map |
|---|---|---|---|---|---|---|
| `TRNNAME` | 1 | 7 | 4 | ASKIP,FSET,NORM | output | yes |
| `TITLE01` | 1 | 21 | 40 | ASKIP,NORM | output | yes |
| `CURDATE` | 1 | 71 | 8 | ASKIP,NORM | output | yes |
| `PGMNAME` | 2 | 7 | 8 | ASKIP,NORM | output | yes |
| `TITLE02` | 2 | 21 | 40 | ASKIP,NORM | output | yes |
| `CURTIME` | 2 | 71 | 8 | ASKIP,NORM | output | yes |
| `ACCTSID` | 7 | 45 | 11 | FSET,IC,NORM,UNPROT | input | yes |
| `CARDSID` | 8 | 45 | 16 | FSET,NORM,UNPROT | input | yes |
| `CRDNAME` | 11 | 25 | 50 |  | input | yes |
| `CRDSTCD` | 13 | 25 | 1 | ASKIP | output | yes |
| `EXPMON` | 15 | 25 | 2 | ASKIP | output | yes |
| `EXPYEAR` | 15 | 30 | 4 | ASKIP | output | yes |
| `INFOMSG` | 20 | 25 | 40 | PROT | output | yes |
| `ERRMSG` | 23 | 1 | 80 | ASKIP,BRT,FSET | output | yes |
| `FKEYS` | 24 | 1 | 75 | ASKIP,NORM | output | yes |

### PF/AID keys referenced by the program
- `CCARD-AID-ENTER` at [`app/cbl/COCRDSLC.cbl:292`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COCRDSLC.cbl#L292) (+1 more)
- `CCARD-AID-PFK03` at [`app/cbl/COCRDSLC.cbl:293`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COCRDSLC.cbl#L293) (+1 more)

### Validation paragraphs (behaviour to reproduce)
- `2200-EDIT-MAP-INPUTS` at [`app/cbl/COCRDSLC.cbl:608`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COCRDSLC.cbl#L608)
- `2210-EDIT-ACCOUNT` at [`app/cbl/COCRDSLC.cbl:647`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COCRDSLC.cbl#L647)
- `2220-EDIT-CARD` at [`app/cbl/COCRDSLC.cbl:685`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COCRDSLC.cbl#L685)

## Suggested steps
1. Start from the screen delivered by the screen issue (`ui/src/app/cards/cocrdsl/`); do not change its field definition here.
2. Bind each action key to the REST call of the back-end issue; show the program messages on the error line exactly as in the COBOL (`WS-MESSAGE`).
3. Add one test per recorded legacy case (input, key pressed -> fields, message, next screen) once the screen goldens exist.

## Acceptance criteria
- [ ] `cd ui && npm test -- --watch=false --include='src/app/cards/cocrdsl/**'` is green.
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
- Node `PGM:COCRDSLC` (online, 757 lines, `app/cbl/COCRDSLC.cbl`) in `CTX:cards` (rule `R8`).
- Edge `XCTL`: `PGM:COCRDSLC` -> `PGM:COMEN01C` (`navigation`).
- Edge `XCTL`: `PGM:COCRDLIC` (`cards`) -> `PGM:COCRDSLC`.
- Edge `XCTL`: `PGM:COMEN01C` (`navigation`) -> `PGM:COCRDSLC`.
- Edge `DATA-R`: `PGM:COCRDSLC` -> `ENT:CARDDATA` (owner `cards`).
- Edge `COPY`: `PGM:COCRDSLC` -> `CPY:COCOM01Y` (class `kernel`, line 198).
- Edge `COPY`: `PGM:COCRDSLC` -> `CPY:COCRDSL` (class `private`, line 215).
- Edge `COPY`: `PGM:COCRDSLC` -> `CPY:COTTL01Y` (class `kernel`, line 213).
- Edge `COPY`: `PGM:COCRDSLC` -> `CPY:CSDAT01Y` (class `kernel`, line 218).
- Edge `COPY`: `PGM:COCRDSLC` -> `CPY:CSMSG01Y` (class `kernel`, line 221).
- Edge `COPY`: `PGM:COCRDSLC` -> `CPY:CSMSG02Y` (class `boundary`, line 224).
- Edge `COPY`: `PGM:COCRDSLC` -> `CPY:CSUSR01Y` (class `kernel`, line 227).
- Edge `COPY`: `PGM:COCRDSLC` -> `CPY:CVACT02Y` (class `kernel`, line 234).
- Edge `COPY`: `PGM:COCRDSLC` -> `CPY:CVCRD01Y` (class `boundary`, line 194).
- Edge `COPY`: `PGM:COCRDSLC` -> `CPY:CVCUS01Y` (class `kernel`, line 240).
- Edge `COPY`: `PGM:COCRDSLC` -> `CPY:DFHAID` (class `external-CICS`, line 209).
- Edge `COPY`: `PGM:COCRDSLC` -> `CPY:DFHBMSCA` (class `external-CICS`, line 208).
- Node `TRN:CCDL` -> `PGM:COCRDSLC` (CSD).

## Cut rules applied
Rule ids are those of `docs/bounded-context-method.md` §2.2 (evidence per program in `analysis/partition-report.md`):
- `R8` - Online/batch program without owned-entity writes follows the entity bound to the domain copybooks it uses.
- `R2` - Entity group: entities written by the same online program, which is the only online writer of at least one, belong to the same group (transitive closure).
- `R4` - Owner of an entity = the context of the group that contains it (only entities with an online writer).

## Acceptance (execution compliance)
- **Acceptance command:** `acceptance/run-all.sh --issue cards/18` (from the repository root; the issue is `done` only when it exits 0).
- Execution compliance = the Java system must reproduce, for the same inputs, what the legacy COBOL produced: (a) program output / screens, (b) resulting state of the data entities, (c) MQ messages put on the queues. The oracle is the golden recorded from the legacy program (GnuCOBOL for batch), never a hand-written expectation.
- Oracle class **C - static oracle (online program)**: GnuCOBOL cannot run `EXEC CICS`; until a CICS runtime or recorded 3270 sessions exist, the oracle is the BMS map definition (`CCARD-NEXT-MAPSET`, `LIT-THISMAPSET`; field names, positions, lengths from `app/bms`) and the message texts in the COBOL (method document §6.5).
- Characterization command: `acceptance/run-all.sh --issue cards/18`; expected result: every BMS field of the map(s) exists in the Java response with the same length, the PF-key transitions match the XCTL/RETURN edges above, data state: no entity written (read-only). Behavioural equivalence on recorded screens stays an open point until the CICS oracle exists (see open decisions).

## Acceptance

- Test id: `cards/18` (type `golden-online`, status `blocked-by-D5`)
- Command: `acceptance/run-all.sh --issue cards/18`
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
- Create your isolated worktree: `git worktree add ../wt/cards-18 -b agent/cards/18` (one worktree per agent and per issue; never share state between agents).
- Labels: `pending-golden`, `ctx:cards`, `kind:ui`. `locked:<contract or table>` labels mean only one open issue may hold that lock at a time.

## Dependencies (must be `done` first)
- {{dep:cards/05}} - Port `COCRDSLC` - Accept and process credit card detail request    *
- {{dep:navigation/14}} - Angular shell: workspace, routing, session store and PF-key service
- {{dep:cards/14}} - Golden screens for `cards` (CICS capture, blocked)
- {{dep:cards/21}} - UI screen `COCRDSL` / CCDL: Angular screen with the fields of the BMS map (layout)

## Status
Label `pending-golden` (states: `todo` / `in-progress` / `done`; special: `pending-golden`, `blocked`, `close-on-publish`).
