---
key: navigation/04
title: Port `COMEN01C` - Main Menu for the Regular users
labels: todo, ctx:navigation, kind:online
depends: navigation/01, navigation/02
order: 93
---
# Port `COMEN01C` - Main Menu for the Regular users

## Objective
Port the COBOL CICS transaction program **`COMEN01C`** (declared function: *Main Menu for the Regular users*) to Java inside the `navigation` bounded context, preserving its observable behaviour.

## Context
- Context: `navigation` — partition rule `R7`; evidence: see `analysis/bounded-contexts.md`/`analysis/partition-report.md`.
- Source: [`app/cbl/COMEN01C.cbl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COMEN01C.cbl) (213 lines). Type: online. Transaction: `CM00`. JCL: —.
- Calls: none. Called (CALL) by: nobody. Reached by XCTL from: `COACTUPC`, `COACTVWC`, `COBIL00C`, `COCRDLIC`, `COCRDSLC`, `COCRDUPC`, `COPAUS0C`, `CORPT00C`, `COSGN00C`, `COTRN00C`, `COTRN01C`, `COTRN02C`.
- Cross-context accesses:
- none (all data owned by this context)

### Data and control operations (with upstream line)
| Operation | Target | Source |
|---|---|---|
| `EXEC CICS RETURN` |  | [`app/cbl/COMEN01C.cbl:107`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COMEN01C.cbl#L107) |
| `EXEC CICS XCTL` | COACTUPC, COACTVWC, COBIL00C, COCRDLIC, COCRDSLC, COCRDUPC, COPAUS0C, CORPT00C, COTRN00C, COTRN01C, COTRN02C | [`app/cbl/COMEN01C.cbl:156`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COMEN01C.cbl#L156) |
| `EXEC CICS XCTL` | COACTUPC, COACTVWC, COBIL00C, COCRDLIC, COCRDSLC, COCRDUPC, COPAUS0C, CORPT00C, COTRN00C, COTRN01C, COTRN02C | [`app/cbl/COMEN01C.cbl:184`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COMEN01C.cbl#L184) |
| `EXEC CICS XCTL` | COSGN00C | [`app/cbl/COMEN01C.cbl:201`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COMEN01C.cbl#L201) |
| `EXEC CICS SEND` | COMEN1A | [`app/cbl/COMEN01C.cbl:215`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COMEN01C.cbl#L215) |
| `EXEC CICS RECEIVE` | COMEN1A | [`app/cbl/COMEN01C.cbl:227`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COMEN01C.cbl#L227) |

### Copybooks used
- `COCOM01Y` — [`app/cpy/COCOM01Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/COCOM01Y.cpy) (COPY at [`app/cbl/COMEN01C.cbl:50`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COMEN01C.cbl#L50)) — class: kernel
- `COMEN01` — [`app/cpy-bms/COMEN01.CPY`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy-bms/COMEN01.CPY) (COPY at [`app/cbl/COMEN01C.cbl:53`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COMEN01C.cbl#L53)) — class: private
- `COMEN02Y` — [`app/cpy/COMEN02Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/COMEN02Y.cpy) (COPY at [`app/cbl/COMEN01C.cbl:51`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COMEN01C.cbl#L51)) — class: private
- `COTTL01Y` — [`app/cpy/COTTL01Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/COTTL01Y.cpy) (COPY at [`app/cbl/COMEN01C.cbl:55`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COMEN01C.cbl#L55)) — class: kernel
- `CSDAT01Y` — [`app/cpy/CSDAT01Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CSDAT01Y.cpy) (COPY at [`app/cbl/COMEN01C.cbl:56`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COMEN01C.cbl#L56)) — class: kernel
- `CSMSG01Y` — [`app/cpy/CSMSG01Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CSMSG01Y.cpy) (COPY at [`app/cbl/COMEN01C.cbl:57`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COMEN01C.cbl#L57)) — class: kernel
- `CSUSR01Y` — [`app/cpy/CSUSR01Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CSUSR01Y.cpy) (COPY at [`app/cbl/COMEN01C.cbl:58`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COMEN01C.cbl#L58)) — class: kernel
- `DFHAID` — [`app/cpy/DFHAID.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/DFHAID.cpy) (COPY at [`app/cbl/COMEN01C.cbl:60`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COMEN01C.cbl#L60)) — class: external-CICS
- `DFHBMSCA` — [`app/cpy/DFHBMSCA.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/DFHBMSCA.cpy) (COPY at [`app/cbl/COMEN01C.cbl:61`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COMEN01C.cbl#L61)) — class: external-CICS

## Contract
**Online contract (REST equivalent of the BMS screen).** `POST /api/v1/cics/cm00` with body
`{"aid":"ENTER|PF3|PF4|PF5|PF7|PF8|PF12", "commarea":{…COCOM01Y fields…}, "input":{…map input fields…}}`
and response `{"commarea":{…}, "output":{…map output fields…}, "message":"…"}`.
`aid` replaces the attention key (`DFHENTER`, `DFHPF3`, … from `DFHAID`); `commarea` replaces `DFHCOMMAREA` and must be persisted by the service between the two CICS phases (`CDEMO-PGM-ENTER` first call → present screen; `CDEMO-PGM-REENTER` second call → process input).
BMS map `COMEN01` ([`app/bms/COMEN01.bms`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/bms/COMEN01.bms), copybook [`app/cpy-bms/COMEN01.CPY`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy-bms/COMEN01.CPY)): 20 input data fields (`…I`), 20 output fields (`…O`).

Input fields: `TRNNAMEI` X(4), `TITLE01I` X(40), `CURDATEI` X(8), `PGMNAMEI` X(8), `TITLE02I` X(40), `CURTIMEI` X(8), `OPTN001I` X(40), `OPTN002I` X(40), `OPTN003I` X(40), `OPTN004I` X(40), `OPTN005I` X(40), `OPTN006I` X(40), `OPTN007I` X(40), `OPTN008I` X(40), `OPTN009I` X(40), `OPTN010I` X(40), `OPTN011I` X(40), `OPTN012I` X(40), `OPTIONI` X(2), `ERRMSGI` X(78)

Transaction id: `CM00`. Programs reached by `XCTL`: `COACTUPC`, `COACTVWC`, `COBIL00C`, `COCRDLIC`, `COCRDSLC`, `COCRDUPC`, `COPAUS0C`, `CORPT00C`, `COSGN00C`, `COTRN00C`, `COTRN01C`, `COTRN02C` (navigation targets are returned in `commarea.toProgram`, the client decides).

## Non-deterministic parts (assert them separately)
- `N1-clock-funzione` at [`app/cbl/COMEN01C.cbl:240`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COMEN01C.cbl#L240): `MOVE FUNCTION CURRENT-DATE TO WS-CURDATE-DATA`

## Known inconsistencies touching this program
See `docs/inconsistencies.md` for the full entries (evidence, risk, proposed Java solution):
- INC-DEP-08 — The admin menu performs XCTL to optional programs without an installation check

## Suggested steps
1. Model the `commarea` and map input/output as Java records (`api` package) using the field tables of the copybooks listed above.
2. Implement the program logic as a Spring service in `application` (one method per COBOL paragraph that is a behavioural unit; keep paragraph names in comments).
3. Persist/restore the conversation state to reproduce the two CICS phases; the first call must not write any data.
4. Access to entities of other contexts goes only through the contracts of those contexts (client interface in `infrastructure`).

## Acceptance criteria
- [ ] `cd contexts/navigation && mvn -q -Dtest='Comen01C*Test' test` is green and the test class exists.
- [ ] Characterization test(s) compare Java output with the golden fixture/oracle record by record; Fixtures: `contexts/navigation/src/test/resources/golden/` (issue {{dep:navigation/02}}). If the oracle is missing, the test is committed `@Disabled("oracle missing: <reason>")` and the reason is written in `contexts/navigation/README.md` (open point).
- [ ] Every decimal field uses `BigDecimal` with the PIC scale; `rg -n "double|float" contexts/navigation/src/main` is empty.
- [ ] Two-phase test: first call (`PGM-ENTER`) does not persist; second call (`PGM-REENTER`) applies the effect; invalid input leaves data untouched.
- [ ] Non-deterministic outputs (timestamps, sequence numbers) are asserted in a separate test method from the deterministic content.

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
- **Acceptance command:** `acceptance/run-all.sh --issue navigation/04` (from the repository root; the issue is `done` only when it exits 0).
- Execution compliance = the Java system must reproduce, for the same inputs, what the legacy COBOL produced: (a) program output / screens, (b) resulting state of the data entities, (c) MQ messages put on the queues. The oracle is the golden recorded from the legacy program (GnuCOBOL for batch), never a hand-written expectation.
- Oracle class **C - static oracle (online program)**: GnuCOBOL cannot run `EXEC CICS`; until a CICS runtime or recorded 3270 sessions exist, the oracle is the BMS map definition (`COMEN01`; field names, positions, lengths from `app/bms`) and the message texts in the COBOL (method document §6.5).
- Characterization command: `acceptance/run-all.sh --issue navigation/04`; expected result: every BMS field of the map(s) exists in the Java response with the same length, the PF-key transitions match the XCTL/RETURN edges above, data state: no entity written (read-only). Behavioural equivalence on recorded screens stays an open point until the CICS oracle exists (see open decisions).

## Acceptance

- Test id: `navigation/04` (type `golden-online`, status `blocked-by-D5`)
- Command: `acceptance/run-all.sh --issue navigation/04`
- Oracle: `none yet`
- Note: CICS online program: no screen golden yet (EXEC CICS/BMS cannot run under GnuCOBOL); see decision D5.
- Done when the command exits 0 with result `PASS`; `PENDING`/`BLOCKED` results always exit non-zero.

(Snippet generated by `acceptance/tools/build_manifest.py` from `acceptance/issue-links.json`.)

## Required reading
Read these before writing code (paths relative to the repository root):
- `docs/migration-plan.md` - overall plan, target architecture, issue order (rule: every issue is verified by its characterization test, see `acceptance/README.md`).
- `docs/bounded-context-method.md` - §2.2 cut rules; §6.1-6.2 test layers; §6.4 masks.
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
- Create your isolated worktree: `git worktree add ../wt/navigation-04 -b agent/navigation/04` (one worktree per agent and per issue; never share state between agents).
- Labels: `todo`, `ctx:navigation`, `kind:online`. `locked:<contract or table>` labels mean only one open issue may hold that lock at a time.

## Dependencies (must be `done` first)
- {{dep:navigation/01}} - Bootstrap the `navigation` module on the shared core
- {{dep:navigation/02}} - Golden fixtures for `navigation` (generated once from the COBOL)

## Status
Label `todo` (states: `todo` / `in-progress` / `done`; special: `pending-golden`, `blocked`, `close-on-publish`).
