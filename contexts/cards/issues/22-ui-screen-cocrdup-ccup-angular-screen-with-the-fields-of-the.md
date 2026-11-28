---
key: cards/22
title: UI screen `COCRDUP` / CCUP: Angular screen with the fields of the BMS map (layout)
labels: todo, ctx:cards, kind:ui
depends: navigation/14
order: 141
---
# UI screen `COCRDUP` / CCUP: Angular screen with the fields of the BMS map (layout)

## Objective
Build the Angular screen that replaces the 3270 screen **`COCRDUP`** (transaction `CCUP`, program `COCRDUPC`): **the same fields as the BMS map**, in the same order, with the same lengths and the same protection. Layout only: no call to the back end, no validation, no PF-key effect (that is the behaviour issue {{dep:cards/19}}, which depends on this one).

## Context
- BMS definition: [`app/bms/COCRDUP.bms`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/bms/COCRDUP.bms); symbolic map: [`app/cpy-bms/COCRDUP.CPY`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy-bms/COCRDUP.CPY).
- **Split (screen / behaviour).** The appearance of a screen is fully defined by its BMS map, so this issue has an oracle today and does not wait for the CICS runtime, for the port of `COCRDUPC` or for the golden screens. The behaviour (messages, validations, PF keys, navigation) lives in the COBOL program and is issue {{dep:cards/19}}.
- Oracle: **the BMS map**, as extracted in `analysis/bms_fields.tsv` (17 named fields for this map).
- Screen definition file: `ui/src/app/cards/cocrdup/COCRDUP.screen.json`
- Parity means: every named BMS field exists with the same name, row, column, length, attributes and mode (`ASKIP`/`PROT` = read-only, `UNPROT` = editable, `NUM` = numeric, `DRK` = hidden input, `IC` = initial cursor). The screen is **not** a 3270 emulation (decision D5, ADR-0001): row and column give the order and grouping of the fields, not a 24x80 character grid.
- Not covered by the oracle yet: the literal labels of the map (unnamed `DFHMDF` with `INITIAL`, e.g. the captions next to the fields) are not in `analysis/bms_fields.tsv`. Copy them from the BMS source with their row/column and list them in the definition file under `labels`; they are not compared by the acceptance test (declared limit).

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

## Suggested steps
1. Generate `ui/src/app/cards/cocrdup/COCRDUP.screen.json` from `analysis/bms_fields.tsv` (a script, not typed by hand). Format: `{"map": "COCRDUP", "fields": [{"name": "...", "row": 1, "col": 1, "length": 1, "attrb": ["ASKIP", "NORM"], "mode": "output"}, ...], "labels": [{"row": 1, "col": 1, "text": "..."}]}`.
2. Write the component with the shared `ScreenFormComponent`; it reads the definition file and renders nothing that is not in it.
3. Add `COCRDUP.screen.spec.ts`: the rendered form has exactly the fields of the definition, in row/column order, with `maxlength` = length, read-only for `ASKIP`/`PROT`, password input for `DRK`, initial focus on `IC`.

## Acceptance criteria
- [ ] `acceptance/run-all.sh --issue <this issue>` exits 0: `ui/src/app/cards/cocrdup/COCRDUP.screen.json` equals the rows of `COCRDUP` in `analysis/bms_fields.tsv`, field by field (name, row, col, length, attributes, mode; no field missing, none added).
- [ ] `cd ui && npm test -- --watch=false --include='src/app/cards/cocrdup/**'` is green and includes the rendering test of step 3.
- [ ] The diff touches only `ui/src/app/cards/cocrdup/`.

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
- **Acceptance command:** `acceptance/run-all.sh --issue cards/22` (from the repository root; the issue is `done` only when it exits 0).
- Execution compliance = the Java system must reproduce, for the same inputs, what the legacy COBOL produced: (a) program output / screens, (b) resulting state of the data entities, (c) MQ messages put on the queues. The oracle is the golden recorded from the legacy program (GnuCOBOL for batch), never a hand-written expectation.
- Oracle class **C - static oracle (online program)**: GnuCOBOL cannot run `EXEC CICS`; until a CICS runtime or recorded 3270 sessions exist, the oracle is the BMS map definition (`CCARD-NEXT-MAPSET`, `LIT-THISMAPSET`; field names, positions, lengths from `app/bms`) and the message texts in the COBOL (method document §6.5).
- Characterization command: `acceptance/run-all.sh --issue cards/22`; expected result: every BMS field of the map(s) exists in the Java response with the same length, the PF-key transitions match the XCTL/RETURN edges above, data state: entities written `CARDDATA`. Behavioural equivalence on recorded screens stays an open point until the CICS oracle exists (see open decisions).

## Acceptance

- Test id: `cards/22` (type `ui-layout`, status `ready`)
- Command: `acceptance/run-all.sh --issue cards/22`
- Oracle: `analysis/bms_fields.tsv`
- Compares: field names, row, col, length, attributes, mode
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
- Create your isolated worktree: `git worktree add ../wt/cards-22 -b agent/cards/22` (one worktree per agent and per issue; never share state between agents).
- Labels: `todo`, `ctx:cards`, `kind:ui`. `locked:<contract or table>` labels mean only one open issue may hold that lock at a time.

## Dependencies (must be `done` first)
- {{dep:navigation/14}} - Angular shell: workspace, routing, session store and PF-key service

## Status
Label `todo` (states: `todo` / `in-progress` / `done`; special: `pending-golden`, `blocked`, `close-on-publish`).
