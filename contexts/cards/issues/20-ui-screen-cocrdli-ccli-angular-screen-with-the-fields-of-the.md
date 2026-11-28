---
key: cards/20
title: UI screen `COCRDLI` / CCLI: Angular screen with the fields of the BMS map (layout)
labels: todo, ctx:cards, kind:ui
depends: navigation/14
order: 137
---
# UI screen `COCRDLI` / CCLI: Angular screen with the fields of the BMS map (layout)

## Objective
Build the Angular screen that replaces the 3270 screen **`COCRDLI`** (transaction `CCLI`, program `COCRDLIC`): **the same fields as the BMS map**, in the same order, with the same lengths and the same protection. Layout only: no call to the back end, no validation, no PF-key effect (that is the behaviour issue {{dep:cards/17}}, which depends on this one).

## Context
- BMS definition: [`app/bms/COCRDLI.bms`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/bms/COCRDLI.bms); symbolic map: [`app/cpy-bms/COCRDLI.CPY`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy-bms/COCRDLI.CPY).
- **Split (screen / behaviour).** The appearance of a screen is fully defined by its BMS map, so this issue has an oracle today and does not wait for the CICS runtime, for the port of `COCRDLIC` or for the golden screens. The behaviour (messages, validations, PF keys, navigation) lives in the COBOL program and is issue {{dep:cards/17}}.
- Oracle: **the BMS map**, as extracted in `analysis/bms_fields.tsv` (45 named fields for this map).
- Screen definition file: `ui/src/app/cards/cocrdli/COCRDLI.screen.json`
- Parity means: every named BMS field exists with the same name, row, column, length, attributes and mode (`ASKIP`/`PROT` = read-only, `UNPROT` = editable, `NUM` = numeric, `DRK` = hidden input, `IC` = initial cursor). The screen is **not** a 3270 emulation (decision D5, ADR-0001): row and column give the order and grouping of the fields, not a 24x80 character grid.
- Not covered by the oracle yet: the literal labels of the map (unnamed `DFHMDF` with `INITIAL`, e.g. the captions next to the fields) are not in `analysis/bms_fields.tsv`. Copy them from the BMS source with their row/column and list them in the definition file under `labels`; they are not compared by the acceptance test (declared limit).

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

## Suggested steps
1. Generate `ui/src/app/cards/cocrdli/COCRDLI.screen.json` from `analysis/bms_fields.tsv` (a script, not typed by hand). Format: `{"map": "COCRDLI", "fields": [{"name": "...", "row": 1, "col": 1, "length": 1, "attrb": ["ASKIP", "NORM"], "mode": "output"}, ...], "labels": [{"row": 1, "col": 1, "text": "..."}]}`.
2. Write the component with the shared `ScreenFormComponent`; it reads the definition file and renders nothing that is not in it.
3. Add `COCRDLI.screen.spec.ts`: the rendered form has exactly the fields of the definition, in row/column order, with `maxlength` = length, read-only for `ASKIP`/`PROT`, password input for `DRK`, initial focus on `IC`.

## Acceptance criteria
- [ ] `acceptance/run-all.sh --issue <this issue>` exits 0: `ui/src/app/cards/cocrdli/COCRDLI.screen.json` equals the rows of `COCRDLI` in `analysis/bms_fields.tsv`, field by field (name, row, col, length, attributes, mode; no field missing, none added).
- [ ] `cd ui && npm test -- --watch=false --include='src/app/cards/cocrdli/**'` is green and includes the rendering test of step 3.
- [ ] The diff touches only `ui/src/app/cards/cocrdli/`.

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
- **Acceptance command:** `acceptance/run-all.sh --issue cards/20` (from the repository root; the issue is `done` only when it exits 0).
- Execution compliance = the Java system must reproduce, for the same inputs, what the legacy COBOL produced: (a) program output / screens, (b) resulting state of the data entities, (c) MQ messages put on the queues. The oracle is the golden recorded from the legacy program (GnuCOBOL for batch), never a hand-written expectation.
- Oracle class **C - static oracle (online program)**: GnuCOBOL cannot run `EXEC CICS`; until a CICS runtime or recorded 3270 sessions exist, the oracle is the BMS map definition (`LIT-THISMAPSET`; field names, positions, lengths from `app/bms`) and the message texts in the COBOL (method document §6.5).
- Characterization command: `acceptance/run-all.sh --issue cards/20`; expected result: every BMS field of the map(s) exists in the Java response with the same length, the PF-key transitions match the XCTL/RETURN edges above, data state: no entity written (read-only). Behavioural equivalence on recorded screens stays an open point until the CICS oracle exists (see open decisions).

## Acceptance

- Test id: `cards/20` (type `ui-layout`, status `ready`)
- Command: `acceptance/run-all.sh --issue cards/20`
- Oracle: `analysis/bms_fields.tsv`
- Compares: field names, row, col, length, attributes, mode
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
- Create your isolated worktree: `git worktree add ../wt/cards-20 -b agent/cards/20` (one worktree per agent and per issue; never share state between agents).
- Labels: `todo`, `ctx:cards`, `kind:ui`. `locked:<contract or table>` labels mean only one open issue may hold that lock at a time.

## Dependencies (must be `done` first)
- {{dep:navigation/14}} - Angular shell: workspace, routing, session store and PF-key service

## Status
Label `todo` (states: `todo` / `in-progress` / `done`; special: `pending-golden`, `blocked`, `close-on-publish`).
