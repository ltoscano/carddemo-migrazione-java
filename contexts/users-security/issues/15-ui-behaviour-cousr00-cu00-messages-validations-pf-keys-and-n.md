---
key: users-security/15
title: UI behaviour `COUSR00` / CU00: messages, validations, PF keys and navigation (`COUSR00C`)
labels: pending-golden, ctx:users-security, kind:ui
depends: users-security/05, navigation/14, users-security/11, users-security/20
order: 170
---
# UI behaviour `COUSR00` / CU00: messages, validations, PF keys and navigation (`COUSR00C`)

## Objective
Give the Angular screen of **`COUSR00`** (transaction `CU00`, program `COUSR00C`) the **behaviour** of the legacy screen: bind it to the REST back end (the `COUSR00C` port, issue {{dep:users-security/05}}) so that messages, validations, PF keys and navigation are those of the COBOL program. The screen itself (fields and layout) is a separate issue that does not wait for this one: see "Split" below.

## Context
- BMS definition: [`app/bms/COUSR00.bms`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/bms/COUSR00.bms); symbolic map: [`app/cpy-bms/COUSR00.CPY`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy-bms/COUSR00.CPY); program [`app/cbl/COUSR00C.cbl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COUSR00C.cbl).
- **Split (screen / behaviour).** The appearance of a screen is fully defined by its BMS map; its behaviour lives in the COBOL program. The two are separate issues: the *screen* issue (fields, positions, lengths, protection; oracle = the BMS map, executable today) and this *behaviour* issue.
- Behaviour parity means: every validation message of the COBOL program is produced for the same input; every PF key listed below has the same effect; the same fields are filled, the cursor and the next screen are the same.
- Oracle: **missing**. Behaviour needs the legacy screens recorded case by case, which requires running the CICS program (see {{dep:users-security/11}}); until then this issue carries `pending-golden` and its acceptance test reports `BLOCKED`. Tests written from the COBOL text alone are useful but are not an oracle: nobody checks that they describe what the program does.

### BMS fields (59)
| Field | Row | Col | Length | Attributes | Mode | In symbolic map |
|---|---|---|---|---|---|---|
| `TRNNAME` | 1 | 7 | 4 | ASKIP,FSET,NORM | output | yes |
| `TITLE01` | 1 | 21 | 40 | ASKIP,FSET,NORM | output | yes |
| `CURDATE` | 1 | 71 | 8 | ASKIP,FSET,NORM | output | yes |
| `PGMNAME` | 2 | 7 | 8 | ASKIP,FSET,NORM | output | yes |
| `TITLE02` | 2 | 21 | 40 | ASKIP,FSET,NORM | output | yes |
| `CURTIME` | 2 | 71 | 8 | ASKIP,FSET,NORM | output | yes |
| `PAGENUM` | 4 | 71 | 8 | ASKIP,FSET,NORM | output | yes |
| `USRIDIN` | 6 | 21 | 8 | FSET,NORM,UNPROT | input | yes |
| `SEL0001` | 10 | 6 | 1 | FSET,NORM,UNPROT | input | yes |
| `USRID01` | 10 | 12 | 8 | ASKIP,FSET,NORM | output | yes |
| `FNAME01` | 10 | 24 | 20 | ASKIP,FSET,NORM | output | yes |
| `LNAME01` | 10 | 48 | 20 | ASKIP,FSET,NORM | output | yes |
| `UTYPE01` | 10 | 73 | 1 | ASKIP,FSET,NORM | output | yes |
| `SEL0002` | 11 | 6 | 1 | FSET,NORM,UNPROT | input | yes |
| `USRID02` | 11 | 12 | 8 | ASKIP,FSET,NORM | output | yes |
| `FNAME02` | 11 | 24 | 20 | ASKIP,FSET,NORM | output | yes |
| `LNAME02` | 11 | 48 | 20 | ASKIP,FSET,NORM | output | yes |
| `UTYPE02` | 11 | 73 | 1 | ASKIP,FSET,NORM | output | yes |
| `SEL0003` | 12 | 6 | 1 | FSET,NORM,UNPROT | input | yes |
| `USRID03` | 12 | 12 | 8 | ASKIP,FSET,NORM | output | yes |
| `FNAME03` | 12 | 24 | 20 | ASKIP,FSET,NORM | output | yes |
| `LNAME03` | 12 | 48 | 20 | ASKIP,FSET,NORM | output | yes |
| `UTYPE03` | 12 | 73 | 1 | ASKIP,FSET,NORM | output | yes |
| `SEL0004` | 13 | 6 | 1 | FSET,NORM,UNPROT | input | yes |
| `USRID04` | 13 | 12 | 8 | ASKIP,FSET,NORM | output | yes |
| `FNAME04` | 13 | 24 | 20 | ASKIP,FSET,NORM | output | yes |
| `LNAME04` | 13 | 48 | 20 | ASKIP,FSET,NORM | output | yes |
| `UTYPE04` | 13 | 73 | 1 | ASKIP,FSET,NORM | output | yes |
| `SEL0005` | 14 | 6 | 1 | FSET,NORM,UNPROT | input | yes |
| `USRID05` | 14 | 12 | 8 | ASKIP,FSET,NORM | output | yes |
| `FNAME05` | 14 | 24 | 20 | ASKIP,FSET,NORM | output | yes |
| `LNAME05` | 14 | 48 | 20 | ASKIP,FSET,NORM | output | yes |
| `UTYPE05` | 14 | 73 | 1 | ASKIP,FSET,NORM | output | yes |
| `SEL0006` | 15 | 6 | 1 | FSET,NORM,UNPROT | input | yes |
| `USRID06` | 15 | 12 | 8 | ASKIP,FSET,NORM | output | yes |
| `FNAME06` | 15 | 24 | 20 | ASKIP,FSET,NORM | output | yes |
| `LNAME06` | 15 | 48 | 20 | ASKIP,FSET,NORM | output | yes |
| `UTYPE06` | 15 | 73 | 1 | ASKIP,FSET,NORM | output | yes |
| `SEL0007` | 16 | 6 | 1 | FSET,NORM,UNPROT | input | yes |
| `USRID07` | 16 | 12 | 8 | ASKIP,FSET,NORM | output | yes |
| `FNAME07` | 16 | 24 | 20 | ASKIP,FSET,NORM | output | yes |
| `LNAME07` | 16 | 48 | 20 | ASKIP,FSET,NORM | output | yes |
| `UTYPE07` | 16 | 73 | 1 | ASKIP,FSET,NORM | output | yes |
| `SEL0008` | 17 | 6 | 1 | FSET,NORM,UNPROT | input | yes |
| `USRID08` | 17 | 12 | 8 | ASKIP,FSET,NORM | output | yes |
| `FNAME08` | 17 | 24 | 20 | ASKIP,FSET,NORM | output | yes |
| `LNAME08` | 17 | 48 | 20 | ASKIP,FSET,NORM | output | yes |
| `UTYPE08` | 17 | 73 | 1 | ASKIP,FSET,NORM | output | yes |
| `SEL0009` | 18 | 6 | 1 | FSET,NORM,UNPROT | input | yes |
| `USRID09` | 18 | 12 | 8 | ASKIP,FSET,NORM | output | yes |
| `FNAME09` | 18 | 24 | 20 | ASKIP,FSET,NORM | output | yes |
| `LNAME09` | 18 | 48 | 20 | ASKIP,FSET,NORM | output | yes |
| `UTYPE09` | 18 | 73 | 1 | ASKIP,FSET,NORM | output | yes |
| `SEL0010` | 19 | 6 | 1 | FSET,NORM,UNPROT | input | yes |
| `USRID10` | 19 | 12 | 8 | ASKIP,FSET,NORM | output | yes |
| `FNAME10` | 19 | 24 | 20 | ASKIP,FSET,NORM | output | yes |
| `LNAME10` | 19 | 48 | 20 | ASKIP,FSET,NORM | output | yes |
| `UTYPE10` | 19 | 73 | 1 | ASKIP,FSET,NORM | output | yes |
| `ERRMSG` | 23 | 1 | 78 | ASKIP,BRT,FSET | output | yes |

### PF/AID keys referenced by the program
- `DFHENTER` at [`app/cbl/COUSR00C.cbl:123`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COUSR00C.cbl#L123) (+2 more)
- `DFHPF3` at [`app/cbl/COUSR00C.cbl:125`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COUSR00C.cbl#L125) (+1 more)
- `DFHPF7` at [`app/cbl/COUSR00C.cbl:128`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COUSR00C.cbl#L128) (+1 more)
- `DFHPF8` at [`app/cbl/COUSR00C.cbl:130`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COUSR00C.cbl#L130) (+1 more)

### Validation paragraphs (behaviour to reproduce)
- no EDIT/VALID/CHECK paragraph; validations (if any) are inline in the program

## Suggested steps
1. Start from the screen delivered by the screen issue (`ui/src/app/userssecurity/cousr00/`); do not change its field definition here.
2. Bind each action key to the REST call of the back-end issue; show the program messages on the error line exactly as in the COBOL (`WS-MESSAGE`).
3. Add one test per recorded legacy case (input, key pressed -> fields, message, next screen) once the screen goldens exist.

## Acceptance criteria
- [ ] `cd ui && npm test -- --watch=false --include='src/app/userssecurity/cousr00/**'` is green.
- [ ] Each PF key above is bound to the same action as in the COBOL (test per key).
- [ ] Validation messages: one test per EDIT/VALID/CHECK paragraph above with the message text taken from the COBOL source.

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
- Node `PGM:COUSR00C` (online, 531 lines, `app/cbl/COUSR00C.cbl`) in `CTX:users-security` (rule `R8`).
- Edge `XCTL`: `PGM:COUSR00C` -> `PGM:COADM01C` (`navigation`).
- Edge `XCTL`: `PGM:COUSR00C` -> `PGM:COSGN00C` (`users-security`).
- Edge `XCTL`: `PGM:COUSR00C` -> `PGM:COUSR02C` (`users-security`).
- Edge `XCTL`: `PGM:COUSR00C` -> `PGM:COUSR03C` (`users-security`).
- Edge `XCTL`: `PGM:COADM01C` (`navigation`) -> `PGM:COUSR00C`.
- Edge `DATA-R`: `PGM:COUSR00C` -> `ENT:USRSEC` (owner `users-security`).
- Edge `COPY`: `PGM:COUSR00C` -> `CPY:COCOM01Y` (class `kernel`, line 66).
- Edge `COPY`: `PGM:COUSR00C` -> `CPY:COTTL01Y` (class `kernel`, line 78).
- Edge `COPY`: `PGM:COUSR00C` -> `CPY:COUSR00` (class `private`, line 76).
- Edge `COPY`: `PGM:COUSR00C` -> `CPY:CSDAT01Y` (class `kernel`, line 79).
- Edge `COPY`: `PGM:COUSR00C` -> `CPY:CSMSG01Y` (class `kernel`, line 80).
- Edge `COPY`: `PGM:COUSR00C` -> `CPY:CSUSR01Y` (class `kernel`, line 81).
- Edge `COPY`: `PGM:COUSR00C` -> `CPY:DFHAID` (class `external-CICS`, line 83).
- Edge `COPY`: `PGM:COUSR00C` -> `CPY:DFHBMSCA` (class `external-CICS`, line 84).
- Node `TRN:CU00` -> `PGM:COUSR00C` (CSD).

## Cut rules applied
Rule ids are those of `docs/bounded-context-method.md` §2.2 (evidence per program in `analysis/partition-report.md`):
- `R8` - Online/batch program without owned-entity writes follows the entity bound to the domain copybooks it uses.
- `R2` - Entity group: entities written by the same online program, which is the only online writer of at least one, belong to the same group (transitive closure).
- `R4` - Owner of an entity = the context of the group that contains it (only entities with an online writer).

## Acceptance (execution compliance)
- **Acceptance command:** `acceptance/run-all.sh --issue users-security/15` (from the repository root; the issue is `done` only when it exits 0).
- Execution compliance = the Java system must reproduce, for the same inputs, what the legacy COBOL produced: (a) program output / screens, (b) resulting state of the data entities, (c) MQ messages put on the queues. The oracle is the golden recorded from the legacy program (GnuCOBOL for batch), never a hand-written expectation.
- Oracle class **C - static oracle (online program)**: GnuCOBOL cannot run `EXEC CICS`; until a CICS runtime or recorded 3270 sessions exist, the oracle is the BMS map definition (`COUSR00`; field names, positions, lengths from `app/bms`) and the message texts in the COBOL (method document §6.5).
- Characterization command: `acceptance/run-all.sh --issue users-security/15`; expected result: every BMS field of the map(s) exists in the Java response with the same length, the PF-key transitions match the XCTL/RETURN edges above, data state: no entity written (read-only). Behavioural equivalence on recorded screens stays an open point until the CICS oracle exists (see open decisions).

## Acceptance

- Test id: `users-security/15` (type `golden-online`, status `blocked-by-D5`)
- Command: `acceptance/run-all.sh --issue users-security/15`
- Oracle: `none yet`
- Note: UI behaviour needs CICS screen goldens (D5).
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
- Create your isolated worktree: `git worktree add ../wt/users-security-15 -b agent/users-security/15` (one worktree per agent and per issue; never share state between agents).
- Labels: `pending-golden`, `ctx:users-security`, `kind:ui`. `locked:<contract or table>` labels mean only one open issue may hold that lock at a time.

## Dependencies (must be `done` first)
- {{dep:users-security/05}} - Port `COUSR00C` - List all users from USRSEC file
- {{dep:navigation/14}} - Angular shell: workspace, routing, session store and PF-key service
- {{dep:users-security/11}} - Golden screens for `users-security` (CICS capture, blocked)
- {{dep:users-security/20}} - UI screen `COUSR00` / CU00: Angular screen with the fields of the BMS map (layout)

## Status
Label `pending-golden` (states: `todo` / `in-progress` / `done`; special: `pending-golden`, `blocked`, `close-on-publish`).
