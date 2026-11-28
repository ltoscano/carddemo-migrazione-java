---
key: cards/17
title: UI behaviour `COCRDLI` / CCLI: messages, validations, PF keys and navigation (`COCRDLIC`)
labels: pending-golden, ctx:cards, kind:ui
depends: cards/04, navigation/14, cards/14, cards/20
order: 138
---
# UI behaviour `COCRDLI` / CCLI: messages, validations, PF keys and navigation (`COCRDLIC`)

## Objective
Give the Angular screen of **`COCRDLI`** (transaction `CCLI`, program `COCRDLIC`) the **behaviour** of the legacy screen: bind it to the REST back end (the `COCRDLIC` port, issue {{dep:cards/04}}) so that messages, validations, PF keys and navigation are those of the COBOL program. The screen itself (fields and layout) is a separate issue that does not wait for this one: see "Split" below.

## Context
- BMS definition: [`app/bms/COCRDLI.bms`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/bms/COCRDLI.bms); symbolic map: [`app/cpy-bms/COCRDLI.CPY`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy-bms/COCRDLI.CPY); program [`app/cbl/COCRDLIC.cbl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COCRDLIC.cbl).
- **Split (screen / behaviour).** The appearance of a screen is fully defined by its BMS map; its behaviour lives in the COBOL program. The two are separate issues: the *screen* issue (fields, positions, lengths, protection; oracle = the BMS map, executable today) and this *behaviour* issue.
- Behaviour parity means: every validation message of the COBOL program is produced for the same input; every PF key listed below has the same effect; the same fields are filled, the cursor and the next screen are the same.
- Oracle: **missing**. Behaviour needs the legacy screens recorded case by case, which requires running the CICS program (see {{dep:cards/14}}); until then this issue carries `pending-golden` and its acceptance test reports `BLOCKED`. Tests written from the COBOL text alone are useful but are not an oracle: nobody checks that they describe what the program does.

### BMS fields (45)
| Field | Row | Col | Length | Attributes | Mode | In symbolic map |
|---|---|---|---|---|---|---|
| `TRNNAME` | 1 | 7 | 4 | ASKIP,FSET,NORM | output | yes |
| `TITLE01` | 1 | 21 | 40 | ASKIP,NORM | output | yes |
| `CURDATE` | 1 | 71 | 8 | ASKIP,NORM | output | yes |
| `PGMNAME` | 2 | 7 | 8 | ASKIP,NORM | output | yes |
| `TITLE02` | 2 | 21 | 40 | ASKIP,NORM | output | yes |
| `CURTIME` | 2 | 71 | 8 | ASKIP,NORM | output | yes |
| `PAGENO` | 4 | 76 | 3 |  | input | yes |
| `ACCTSID` | 6 | 44 | 11 | FSET,IC,NORM,UNPROT | input | yes |
| `CARDSID` | 7 | 44 | 16 | FSET,NORM,UNPROT | input | yes |
| `CRDSEL1` | 11 | 12 | 1 | FSET,NORM,PROT | output | yes |
| `ACCTNO1` | 11 | 22 | 11 | NORM,PROT | output | yes |
| `CRDNUM1` | 11 | 43 | 16 | NORM,PROT | output | yes |
| `CRDSTS1` | 11 | 67 | 1 | NORM,PROT | output | yes |
| `CRDSEL2` | 12 | 12 | 1 | FSET,NORM,PROT | output | yes |
| `CRDSTP2` | 12 | 14 | 1 | ASKIP,DRK,FSET | output | yes |
| `ACCTNO2` | 12 | 22 | 11 | NORM,PROT | output | yes |
| `CRDNUM2` | 12 | 43 | 16 | NORM,PROT | output | yes |
| `CRDSTS2` | 12 | 67 | 1 | NORM,PROT | output | yes |
| `CRDSEL3` | 13 | 12 | 1 | FSET,NORM,PROT | output | yes |
| `CRDSTP3` | 13 | 14 | 1 | ASKIP,DRK,FSET | output | yes |
| `ACCTNO3` | 13 | 22 | 11 | NORM,PROT | output | yes |
| `CRDNUM3` | 13 | 43 | 16 | NORM,PROT | output | yes |
| `CRDSTS3` | 13 | 67 | 1 | NORM,PROT | output | yes |
| `CRDSEL4` | 14 | 12 | 1 | FSET,NORM,PROT | output | yes |
| `CRDSTP4` | 14 | 14 | 1 | ASKIP,DRK,FSET | output | yes |
| `ACCTNO4` | 14 | 22 | 11 | NORM,PROT | output | yes |
| `CRDNUM4` | 14 | 43 | 16 | NORM,PROT | output | yes |
| `CRDSTS4` | 14 | 67 | 1 | NORM,PROT | output | yes |
| `CRDSEL5` | 15 | 12 | 1 | FSET,NORM,PROT | output | yes |
| `CRDSTP5` | 15 | 14 | 1 | ASKIP,DRK,FSET | output | yes |
| `ACCTNO5` | 15 | 22 | 11 | NORM,PROT | output | yes |
| `CRDNUM5` | 15 | 43 | 16 | NORM,PROT | output | yes |
| `CRDSTS5` | 15 | 67 | 1 | NORM,PROT | output | yes |
| `CRDSEL6` | 16 | 12 | 1 | FSET,NORM,PROT | output | yes |
| `CRDSTP6` | 16 | 14 | 1 | ASKIP,DRK,FSET | output | yes |
| `ACCTNO6` | 16 | 22 | 11 | NORM,PROT | output | yes |
| `CRDNUM6` | 16 | 43 | 16 | NORM,PROT | output | yes |
| `CRDSTS6` | 16 | 67 | 1 | NORM,PROT | output | yes |
| `CRDSEL7` | 17 | 12 | 1 | FSET,NORM,PROT | output | yes |
| `CRDSTP7` | 17 | 14 | 1 | ASKIP,DRK,FSET | output | yes |
| `ACCTNO7` | 17 | 22 | 11 | NORM,PROT | output | yes |
| `CRDNUM7` | 17 | 43 | 16 | NORM,PROT | output | yes |
| `CRDSTS7` | 17 | 67 | 1 | NORM,PROT | output | yes |
| `INFOMSG` | 20 | 19 | 45 | PROT | output | yes |
| `ERRMSG` | 23 | 1 | 78 | ASKIP,BRT,FSET | output | yes |

### PF/AID keys referenced by the program
- `CCARD-AID-ENTER` at [`app/cbl/COCRDLIC.cbl:371`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COCRDLIC.cbl#L371) (+3 more)
- `CCARD-AID-PFK03` at [`app/cbl/COCRDLIC.cbl:372`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COCRDLIC.cbl#L372) (+2 more)
- `CCARD-AID-PFK07` at [`app/cbl/COCRDLIC.cbl:373`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COCRDLIC.cbl#L373) (+4 more)
- `CCARD-AID-PFK08` at [`app/cbl/COCRDLIC.cbl:374`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COCRDLIC.cbl#L374) (+4 more)

### Validation paragraphs (behaviour to reproduce)
- `2200-EDIT-INPUTS` at [`app/cbl/COCRDLIC.cbl:985`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COCRDLIC.cbl#L985)
- `2210-EDIT-ACCOUNT` at [`app/cbl/COCRDLIC.cbl:1003`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COCRDLIC.cbl#L1003)
- `2220-EDIT-CARD` at [`app/cbl/COCRDLIC.cbl:1036`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COCRDLIC.cbl#L1036)
- `2250-EDIT-ARRAY` at [`app/cbl/COCRDLIC.cbl:1073`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COCRDLIC.cbl#L1073)

## Suggested steps
1. Start from the screen delivered by the screen issue (`ui/src/app/cards/cocrdli/`); do not change its field definition here.
2. Bind each action key to the REST call of the back-end issue; show the program messages on the error line exactly as in the COBOL (`WS-MESSAGE`).
3. Add one test per recorded legacy case (input, key pressed -> fields, message, next screen) once the screen goldens exist.

## Acceptance criteria
- [ ] `cd ui && npm test -- --watch=false --include='src/app/cards/cocrdli/**'` is green.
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
- Node `PGM:COCRDLIC` (online, 1255 lines, `app/cbl/COCRDLIC.cbl`) in `CTX:cards` (rule `R8`).
- Edge `XCTL`: `PGM:COCRDLIC` -> `PGM:COCRDLIC` (`cards`).
- Edge `XCTL`: `PGM:COCRDLIC` -> `PGM:COCRDSLC` (`cards`).
- Edge `XCTL`: `PGM:COCRDLIC` -> `PGM:COCRDUPC` (`cards`).
- Edge `XCTL`: `PGM:COCRDLIC` -> `PGM:COMEN01C` (`navigation`).
- Edge `XCTL`: `PGM:COCRDLIC` (`cards`) -> `PGM:COCRDLIC`.
- Edge `XCTL`: `PGM:COMEN01C` (`navigation`) -> `PGM:COCRDLIC`.
- Edge `DATA-R`: `PGM:COCRDLIC` -> `ENT:CARDDATA` (owner `cards`).
- Edge `COPY`: `PGM:COCRDLIC` -> `CPY:COCOM01Y` (class `kernel`, line 227).
- Edge `COPY`: `PGM:COCRDLIC` -> `CPY:COCRDLI` (class `private`, line 276).
- Edge `COPY`: `PGM:COCRDLIC` -> `CPY:COTTL01Y` (class `kernel`, line 272).
- Edge `COPY`: `PGM:COCRDLIC` -> `CPY:CSDAT01Y` (class `kernel`, line 279).
- Edge `COPY`: `PGM:COCRDLIC` -> `CPY:CSMSG01Y` (class `kernel`, line 281).
- Edge `COPY`: `PGM:COCRDLIC` -> `CPY:CSUSR01Y` (class `kernel`, line 285).
- Edge `COPY`: `PGM:COCRDLIC` -> `CPY:CVACT02Y` (class `kernel`, line 290).
- Edge `COPY`: `PGM:COCRDLIC` -> `CPY:CVCRD01Y` (class `boundary`, line 221).
- Edge `COPY`: `PGM:COCRDLIC` -> `CPY:DFHAID` (class `external-CICS`, line 268).
- Edge `COPY`: `PGM:COCRDLIC` -> `CPY:DFHBMSCA` (class `external-CICS`, line 267).
- Node `TRN:CCLI` -> `PGM:COCRDLIC` (CSD).

## Cut rules applied
Rule ids are those of `docs/bounded-context-method.md` §2.2 (evidence per program in `analysis/partition-report.md`):
- `R8` - Online/batch program without owned-entity writes follows the entity bound to the domain copybooks it uses.
- `R2` - Entity group: entities written by the same online program, which is the only online writer of at least one, belong to the same group (transitive closure).
- `R4` - Owner of an entity = the context of the group that contains it (only entities with an online writer).

## Acceptance (execution compliance)
- **Acceptance command:** `acceptance/run-all.sh --issue cards/17` (from the repository root; the issue is `done` only when it exits 0).
- Execution compliance = the Java system must reproduce, for the same inputs, what the legacy COBOL produced: (a) program output / screens, (b) resulting state of the data entities, (c) MQ messages put on the queues. The oracle is the golden recorded from the legacy program (GnuCOBOL for batch), never a hand-written expectation.
- Oracle class **C - static oracle (online program)**: GnuCOBOL cannot run `EXEC CICS`; until a CICS runtime or recorded 3270 sessions exist, the oracle is the BMS map definition (`LIT-THISMAPSET`; field names, positions, lengths from `app/bms`) and the message texts in the COBOL (method document §6.5).
- Characterization command: `acceptance/run-all.sh --issue cards/17`; expected result: every BMS field of the map(s) exists in the Java response with the same length, the PF-key transitions match the XCTL/RETURN edges above, data state: no entity written (read-only). Behavioural equivalence on recorded screens stays an open point until the CICS oracle exists (see open decisions).

## Acceptance

- Test id: `cards/17` (type `golden-online`, status `blocked-by-D5`)
- Command: `acceptance/run-all.sh --issue cards/17`
- Oracle: `none yet`
- Note: UI behaviour needs CICS screen goldens (D5).
- Done when the command exits 0 with result `PASS`; `PENDING`/`BLOCKED` results always exit non-zero.

(Snippet generated by `acceptance/tools/build_manifest.py` from `acceptance/issue-links.json`.)

## Required reading
Read these before writing code (paths relative to the repository root):
- `docs/migration-plan.md` - overall plan, target architecture, issue order (rule: every issue is verified by its characterization test, see `acceptance/README.md`).
- `docs/bounded-context-method.md` - §2.2 cut rules.
- `contexts/cards/context.yaml` and `contexts/cards/README.md` - this context's definition and minimal contract.
- `docs/inconsistencies.md` - register of legacy inconsistencies (do not replicate silently): INC-DEP-10 — CSD: same TRANSID on multiple DEFINE PROGRAM.
- `docs/open-decisions.md` - decisions D1-D18 (see next section).
- `acceptance/README.md` - how the acceptance apparatus (execution compliance) works.

## Open decisions
Decisions recorded in `docs/open-decisions.md`. All of them are decided; those marked **relevant** change how this issue is implemented and must be respected. Where a decision is not yet applied to `analysis/partition.json` (D1/R16, D6), follow the official partition and the contract stated in the decision, and comment on the issue if they conflict.
- **D5** CICS screens: characterization and parity rewrite in Java + Angular (point 11) - **relevant** (see `docs/open-decisions.md#d5` and the ADR in `docs/decisions/`)
- **D16** REST and event names derived from a template (point 15) - **relevant** (see `docs/open-decisions.md#d16` and the ADR in `docs/decisions/`)
- **D18** Residuals of the `cards` context (point 18) - **relevant** (see `docs/open-decisions.md#d18` and the ADR in `docs/decisions/`)
- Other decisions (not flagged for this issue): D1, D2, D3, D4, D6, D7, D8, D9, D10, D11, D12, D13, D14, D15, D17.

## Worktree and labels
- Create your isolated worktree: `git worktree add ../wt/cards-17 -b agent/cards/17` (one worktree per agent and per issue; never share state between agents).
- Labels: `pending-golden`, `ctx:cards`, `kind:ui`. `locked:<contract or table>` labels mean only one open issue may hold that lock at a time.

## Dependencies (must be `done` first)
- {{dep:cards/04}} - Port `COCRDLIC` - List Credit Cards a) All cards if no context passed and
- {{dep:navigation/14}} - Angular shell: workspace, routing, session store and PF-key service
- {{dep:cards/14}} - Golden screens for `cards` (CICS capture, blocked)
- {{dep:cards/20}} - UI screen `COCRDLI` / CCLI: Angular screen with the fields of the BMS map (layout)

## Status
Label `pending-golden` (states: `todo` / `in-progress` / `done`; special: `pending-golden`, `blocked`, `close-on-publish`).
