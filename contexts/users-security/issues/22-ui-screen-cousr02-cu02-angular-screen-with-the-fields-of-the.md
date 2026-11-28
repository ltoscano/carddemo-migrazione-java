---
key: users-security/22
title: UI screen `COUSR02` / CU02: Angular screen with the fields of the BMS map (layout)
labels: todo, ctx:users-security, kind:ui
depends: navigation/14
order: 173
---
# UI screen `COUSR02` / CU02: Angular screen with the fields of the BMS map (layout)

## Objective
Build the Angular screen that replaces the 3270 screen **`COUSR02`** (transaction `CU02`, program `COUSR02C`): **the same fields as the BMS map**, in the same order, with the same lengths and the same protection. Layout only: no call to the back end, no validation, no PF-key effect (that is the behaviour issue {{dep:users-security/17}}, which depends on this one).

## Context
- BMS definition: [`app/bms/COUSR02.bms`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/bms/COUSR02.bms); symbolic map: [`app/cpy-bms/COUSR02.CPY`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy-bms/COUSR02.CPY).
- **Split (screen / behaviour).** The appearance of a screen is fully defined by its BMS map, so this issue has an oracle today and does not wait for the CICS runtime, for the port of `COUSR02C` or for the golden screens. The behaviour (messages, validations, PF keys, navigation) lives in the COBOL program and is issue {{dep:users-security/17}}.
- Oracle: **the BMS map**, as extracted in `analysis/bms_fields.tsv` (12 named fields for this map).
- Screen definition file: `ui/src/app/userssecurity/cousr02/COUSR02.screen.json`
- Parity means: every named BMS field exists with the same name, row, column, length, attributes and mode (`ASKIP`/`PROT` = read-only, `UNPROT` = editable, `NUM` = numeric, `DRK` = hidden input, `IC` = initial cursor). The screen is **not** a 3270 emulation (decision D5, ADR-0001): row and column give the order and grouping of the fields, not a 24x80 character grid.
- Not covered by the oracle yet: the literal labels of the map (unnamed `DFHMDF` with `INITIAL`, e.g. the captions next to the fields) are not in `analysis/bms_fields.tsv`. Copy them from the BMS source with their row/column and list them in the definition file under `labels`; they are not compared by the acceptance test (declared limit).

### BMS fields (12)
| Field | Row | Col | Length | Attributes | Mode | In symbolic map |
|---|---|---|---|---|---|---|
| `TRNNAME` | 1 | 7 | 4 | ASKIP,FSET,NORM | output | yes |
| `TITLE01` | 1 | 21 | 40 | ASKIP,FSET,NORM | output | yes |
| `CURDATE` | 1 | 71 | 8 | ASKIP,FSET,NORM | output | yes |
| `PGMNAME` | 2 | 7 | 8 | ASKIP,FSET,NORM | output | yes |
| `TITLE02` | 2 | 21 | 40 | ASKIP,FSET,NORM | output | yes |
| `CURTIME` | 2 | 71 | 8 | ASKIP,FSET,NORM | output | yes |
| `USRIDIN` | 6 | 21 | 8 | FSET,IC,NORM,UNPROT | input | yes |
| `FNAME` | 11 | 18 | 20 | FSET,NORM,UNPROT | input | yes |
| `LNAME` | 11 | 56 | 20 | FSET,NORM,UNPROT | input | yes |
| `PASSWD` | 13 | 16 | 8 | DRK,FSET,UNPROT | input | yes |
| `USRTYPE` | 15 | 17 | 1 | FSET,NORM,UNPROT | input | yes |
| `ERRMSG` | 23 | 1 | 78 | ASKIP,BRT,FSET | output | yes |

## Suggested steps
1. Generate `ui/src/app/userssecurity/cousr02/COUSR02.screen.json` from `analysis/bms_fields.tsv` (a script, not typed by hand). Format: `{"map": "COUSR02", "fields": [{"name": "...", "row": 1, "col": 1, "length": 1, "attrb": ["ASKIP", "NORM"], "mode": "output"}, ...], "labels": [{"row": 1, "col": 1, "text": "..."}]}`.
2. Write the component with the shared `ScreenFormComponent`; it reads the definition file and renders nothing that is not in it.
3. Add `COUSR02.screen.spec.ts`: the rendered form has exactly the fields of the definition, in row/column order, with `maxlength` = length, read-only for `ASKIP`/`PROT`, password input for `DRK`, initial focus on `IC`.

## Acceptance criteria
- [ ] `acceptance/run-all.sh --issue <this issue>` exits 0: `ui/src/app/userssecurity/cousr02/COUSR02.screen.json` equals the rows of `COUSR02` in `analysis/bms_fields.tsv`, field by field (name, row, col, length, attributes, mode; no field missing, none added).
- [ ] `cd ui && npm test -- --watch=false --include='src/app/userssecurity/cousr02/**'` is green and includes the rendering test of step 3.
- [ ] The diff touches only `ui/src/app/userssecurity/cousr02/`.

### How to work on this issue (self-contained)
- Repository: `ltoscano/carddemo-migrazione-java`. Java module of this context: `contexts/users-security/` (Maven, Java 21, Spring Boot 3.5.16). Run all commands from that directory unless stated otherwise.
- Upstream legacy source is **not** vendored here. Obtain it with: `git clone https://github.com/aws-samples/aws-mainframe-modernization-carddemo.git upstream && git -C upstream checkout 59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e` (Apache-2.0). All `path:line` references below are relative to that checkout and are linked to the exact commit.
- Analysis tooling (read-only, deterministic): `tools/legacy-analysis/` (README there). Pre-computed outputs: `analysis/` (`deps.json`, `partition.json`, `test-groups.json`, `nondeterminism.json`).
- Rules for every issue: amounts are `BigDecimal` (never `double`/`float`); keep the COBOL behaviour, do not invent idempotency or validations; stay inside the files named in this issue; if the COBOL contradicts a contract written here, stop and comment on the issue instead of guessing.
- Status label: this issue carries `todo`. Replace it with `in-progress` when you start and `done` when all acceptance criteria pass.

## Bounded context reference
- Context: `users-security` (anchor entity `USRSEC`), definition file [`contexts/users-security/context.yaml`](../context.yaml)
- Context hash (sha256 of `users-security` in `analysis/partition.json`, canonical JSON, reproduce with `python3 scripts/context_hash.py users-security`): `cc316710b790a872bac68c360a9f09285b32b4b3b1d5bb639ed3f785135c0c2f`
- `analysis/partition.json` sha256 `54b42fa669bbccc1c49a14fd2512dc87a91c28360e19d9303a4a2971ef70cb47`; `analysis/deps.json` sha256 `2ae1832e0fb86ebc6bd44deaccf61e76027ec347ba6ad1761812f17b8348f946`; `analysis/test-groups.json` sha256 `1de48d339f225374ffe8fe2f503472ecb74f8e916fd16c0b29f59e23771424f0`
- Owned entities: `USRSEC`; programs in the context: `COSGN00C`, `COUSR00C`, `COUSR01C`, `COUSR02C`, `COUSR03C`.

## Dependency-graph nodes and edges
Node ids: `CTX:` context, `PGM:` program, `ENT:` data entity, `CPY:` copybook, `TRN:` CICS transaction, `JOB:` JCL job/step. Edge kinds follow the method document (`CALL`, `XCTL`, `LINK`, `DATA-R`, `DATA-W`, `COPY`, `EXEC`). Source: `analysis/deps.json`, `analysis/partition.json`.
- Node `PGM:COUSR02C` (online, 303 lines, `app/cbl/COUSR02C.cbl`) in `CTX:users-security` (rule `R5`).
- Edge `XCTL`: `PGM:COUSR02C` -> `PGM:COADM01C` (`navigation`).
- Edge `XCTL`: `PGM:COUSR02C` -> `PGM:COSGN00C` (`users-security`).
- Edge `XCTL`: `PGM:COADM01C` (`navigation`) -> `PGM:COUSR02C`.
- Edge `XCTL`: `PGM:COUSR00C` (`users-security`) -> `PGM:COUSR02C`.
- Edge `DATA-W` (+DATA-R): `PGM:COUSR02C` -> `ENT:USRSEC` (owner `users-security`).
- Edge `COPY`: `PGM:COUSR02C` -> `CPY:COCOM01Y` (class `kernel`, line 49).
- Edge `COPY`: `PGM:COUSR02C` -> `CPY:COTTL01Y` (class `kernel`, line 62).
- Edge `COPY`: `PGM:COUSR02C` -> `CPY:COUSR02` (class `private`, line 60).
- Edge `COPY`: `PGM:COUSR02C` -> `CPY:CSDAT01Y` (class `kernel`, line 63).
- Edge `COPY`: `PGM:COUSR02C` -> `CPY:CSMSG01Y` (class `kernel`, line 64).
- Edge `COPY`: `PGM:COUSR02C` -> `CPY:CSUSR01Y` (class `kernel`, line 65).
- Edge `COPY`: `PGM:COUSR02C` -> `CPY:DFHAID` (class `external-CICS`, line 67).
- Edge `COPY`: `PGM:COUSR02C` -> `CPY:DFHBMSCA` (class `external-CICS`, line 68).
- Node `TRN:CU02` -> `PGM:COUSR02C` (CSD).

## Cut rules applied
Rule ids are those of `docs/bounded-context-method.md` §2.2 (evidence per program in `analysis/partition-report.md`):
- `R5` - Online program writing entities of one group belongs to that context.
- `R2` - Entity group: entities written by the same online program, which is the only online writer of at least one, belong to the same group (transitive closure).
- `R4` - Owner of an entity = the context of the group that contains it (only entities with an online writer).

## Acceptance (execution compliance)
- **Acceptance command:** `acceptance/run-all.sh --issue users-security/22` (from the repository root; the issue is `done` only when it exits 0).
- Execution compliance = the Java system must reproduce, for the same inputs, what the legacy COBOL produced: (a) program output / screens, (b) resulting state of the data entities, (c) MQ messages put on the queues. The oracle is the golden recorded from the legacy program (GnuCOBOL for batch), never a hand-written expectation.
- Oracle class **C - static oracle (online program)**: GnuCOBOL cannot run `EXEC CICS`; until a CICS runtime or recorded 3270 sessions exist, the oracle is the BMS map definition (`COUSR02`; field names, positions, lengths from `app/bms`) and the message texts in the COBOL (method document §6.5).
- Characterization command: `acceptance/run-all.sh --issue users-security/22`; expected result: every BMS field of the map(s) exists in the Java response with the same length, the PF-key transitions match the XCTL/RETURN edges above, data state: entities written `USRSEC`. Behavioural equivalence on recorded screens stays an open point until the CICS oracle exists (see open decisions).

## Acceptance

- Test id: `users-security/22` (type `ui-layout`, status `ready`)
- Command: `acceptance/run-all.sh --issue users-security/22`
- Oracle: `analysis/bms_fields.tsv`
- Compares: field names, row, col, length, attributes, mode
- Done when the command exits 0 with result `PASS`; `PENDING`/`BLOCKED` results always exit non-zero.

(Snippet generated by `acceptance/tools/build_manifest.py` from `acceptance/issue-links.json`.)

## Required reading
Read these before writing code (paths relative to the repository root):
- `docs/migration-plan.md` - overall plan, target architecture, issue order (rule: every issue is verified by its characterization test, see `acceptance/README.md`).
- `docs/bounded-context-method.md` - §2.2 cut rules.
- `contexts/users-security/context.yaml` and `contexts/users-security/README.md` - this context's definition and minimal contract.
- `docs/inconsistencies.md` - register of legacy inconsistencies (do not replicate silently); no entry names this scope directly, scan the register for the entities involved.
- `docs/open-decisions.md` - decisions D1-D18 (see next section).
- `acceptance/README.md` - how the acceptance apparatus (execution compliance) works.

## Open decisions
Decisions recorded in `docs/open-decisions.md`. All of them are decided; those marked **relevant** change how this issue is implemented and must be respected. Where a decision is not yet applied to `analysis/partition.json` (D1/R16, D6), follow the official partition and the contract stated in the decision, and comment on the issue if they conflict.
- **D5** CICS screens: characterization and parity rewrite in Java + Angular (point 11) - **relevant** (see `docs/open-decisions.md#d5` and the ADR in `docs/decisions/`)
- **D16** REST and event names derived from a template (point 15) - **relevant** (see `docs/open-decisions.md#d16` and the ADR in `docs/decisions/`)
- Other decisions (not flagged for this issue): D1, D2, D3, D4, D6, D7, D8, D9, D10, D11, D12, D13, D14, D15, D17, D18.

## Worktree and labels
- Create your isolated worktree: `git worktree add ../wt/users-security-22 -b agent/users-security/22` (one worktree per agent and per issue; never share state between agents).
- Labels: `todo`, `ctx:users-security`, `kind:ui`. `locked:<contract or table>` labels mean only one open issue may hold that lock at a time.

## Dependencies (must be `done` first)
- {{dep:navigation/14}} - Angular shell: workspace, routing, session store and PF-key service

## Status
Label `todo` (states: `todo` / `in-progress` / `done`; special: `pending-golden`, `blocked`, `close-on-publish`).
