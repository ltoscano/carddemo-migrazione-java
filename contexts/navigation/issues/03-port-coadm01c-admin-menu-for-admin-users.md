---
key: navigation/03
title: Port `COADM01C` - Admin Menu for Admin users
labels: todo, ctx:navigation, kind:online
depends: navigation/01, navigation/02
order: 92
---
# Port `COADM01C` - Admin Menu for Admin users

## Objective
Port the COBOL CICS transaction program **`COADM01C`** (declared function: *Admin Menu for Admin users*) to Java inside the `navigation` bounded context, preserving its observable behaviour.

## Context
- Context: `navigation` — partition rule `R7`; evidence: see `analysis/bounded-contexts.md`/`analysis/partition-report.md`.
- Source: [`app/cbl/COADM01C.cbl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COADM01C.cbl) (228 lines). Type: online. Transaction: `CA00`. JCL: —.
- Calls: none. Called (CALL) by: nobody. Reached by XCTL from: `COSGN00C`, `COTRTLIC`, `COTRTUPC`, `COUSR00C`, `COUSR01C`, `COUSR02C`, `COUSR03C`.
- Cross-context accesses:
- none (all data owned by this context)

### Data and control operations (with upstream line)
| Operation | Target | Source |
|---|---|---|
| `EXEC CICS RETURN` |  | [`app/cbl/COADM01C.cbl:111`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COADM01C.cbl#L111) |
| `EXEC CICS XCTL` | COTRTLIC, COTRTUPC, COUSR00C, COUSR01C, COUSR02C, COUSR03C | [`app/cbl/COADM01C.cbl:145`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COADM01C.cbl#L145) |
| `EXEC CICS XCTL` | COSGN00C | [`app/cbl/COADM01C.cbl:168`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COADM01C.cbl#L168) |
| `EXEC CICS SEND` | COADM1A | [`app/cbl/COADM01C.cbl:182`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COADM01C.cbl#L182) |
| `EXEC CICS RECEIVE` | COADM1A | [`app/cbl/COADM01C.cbl:194`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COADM01C.cbl#L194) |
| `EXEC CICS RETURN` |  | [`app/cbl/COADM01C.cbl:280`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COADM01C.cbl#L280) |

### Copybooks used
- `COADM01` — [`app/cpy-bms/COADM01.CPY`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy-bms/COADM01.CPY) (COPY at [`app/cbl/COADM01C.cbl:53`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COADM01C.cbl#L53)) — class: private
- `COADM02Y` — [`app/cpy/COADM02Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/COADM02Y.cpy) (COPY at [`app/cbl/COADM01C.cbl:51`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COADM01C.cbl#L51)) — class: private
- `COCOM01Y` — [`app/cpy/COCOM01Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/COCOM01Y.cpy) (COPY at [`app/cbl/COADM01C.cbl:50`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COADM01C.cbl#L50)) — class: kernel
- `COTTL01Y` — [`app/cpy/COTTL01Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/COTTL01Y.cpy) (COPY at [`app/cbl/COADM01C.cbl:55`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COADM01C.cbl#L55)) — class: kernel
- `CSDAT01Y` — [`app/cpy/CSDAT01Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CSDAT01Y.cpy) (COPY at [`app/cbl/COADM01C.cbl:56`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COADM01C.cbl#L56)) — class: kernel
- `CSMSG01Y` — [`app/cpy/CSMSG01Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CSMSG01Y.cpy) (COPY at [`app/cbl/COADM01C.cbl:57`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COADM01C.cbl#L57)) — class: kernel
- `CSUSR01Y` — [`app/cpy/CSUSR01Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CSUSR01Y.cpy) (COPY at [`app/cbl/COADM01C.cbl:58`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COADM01C.cbl#L58)) — class: kernel
- `DFHAID` — [`app/cpy/DFHAID.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/DFHAID.cpy) (COPY at [`app/cbl/COADM01C.cbl:60`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COADM01C.cbl#L60)) — class: external-CICS
- `DFHBMSCA` — [`app/cpy/DFHBMSCA.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/DFHBMSCA.cpy) (COPY at [`app/cbl/COADM01C.cbl:61`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COADM01C.cbl#L61)) — class: external-CICS

## Contract
**Online contract (REST equivalent of the BMS screen).** `POST /api/v1/cics/ca00` with body
`{"aid":"ENTER|PF3|PF4|PF5|PF7|PF8|PF12", "commarea":{…COCOM01Y fields…}, "input":{…map input fields…}}`
and response `{"commarea":{…}, "output":{…map output fields…}, "message":"…"}`.
`aid` replaces the attention key (`DFHENTER`, `DFHPF3`, … from `DFHAID`); `commarea` replaces `DFHCOMMAREA` and must be persisted by the service between the two CICS phases (`CDEMO-PGM-ENTER` first call → present screen; `CDEMO-PGM-REENTER` second call → process input).
BMS map `COADM01` ([`app/bms/COADM01.bms`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/bms/COADM01.bms), copybook [`app/cpy-bms/COADM01.CPY`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy-bms/COADM01.CPY)): 20 input data fields (`…I`), 20 output fields (`…O`).

Input fields: `TRNNAMEI` X(4), `TITLE01I` X(40), `CURDATEI` X(8), `PGMNAMEI` X(8), `TITLE02I` X(40), `CURTIMEI` X(8), `OPTN001I` X(40), `OPTN002I` X(40), `OPTN003I` X(40), `OPTN004I` X(40), `OPTN005I` X(40), `OPTN006I` X(40), `OPTN007I` X(40), `OPTN008I` X(40), `OPTN009I` X(40), `OPTN010I` X(40), `OPTN011I` X(40), `OPTN012I` X(40), `OPTIONI` X(2), `ERRMSGI` X(78)

Transaction id: `CA00`. Programs reached by `XCTL`: `COSGN00C`, `COTRTLIC`, `COTRTUPC`, `COUSR00C`, `COUSR01C`, `COUSR02C`, `COUSR03C` (navigation targets are returned in `commarea.toProgram`, the client decides).

## Non-deterministic parts (assert them separately)
- `N1-clock-funzione` at [`app/cbl/COADM01C.cbl:207`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COADM01C.cbl#L207): `MOVE FUNCTION CURRENT-DATE TO WS-CURDATE-DATA`

## Known inconsistencies touching this program
See `docs/inconsistencies.md` for the full entries (evidence, risk, proposed Java solution):
- INC-DOC-08 — README: the base admin menu (COADM01C) is labelled as an optional Db2 module
- INC-DEP-08 — The admin menu performs XCTL to optional programs without an installation check

## Suggested steps
1. Model the `commarea` and map input/output as Java records (`api` package) using the field tables of the copybooks listed above.
2. Implement the program logic as a Spring service in `application` (one method per COBOL paragraph that is a behavioural unit; keep paragraph names in comments).
3. Persist/restore the conversation state to reproduce the two CICS phases; the first call must not write any data.
4. Access to entities of other contexts goes only through the contracts of those contexts (client interface in `infrastructure`).

## Acceptance criteria
- [ ] `cd contexts/navigation && mvn -q -Dtest='Coadm01C*Test' test` is green and the test class exists.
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
- Node `PGM:COADM01C` (online, 228 lines, `app/cbl/COADM01C.cbl`) in `CTX:navigation` (rule `R7`).
- Edge `XCTL`: `PGM:COADM01C` -> `PGM:COSGN00C` (`users-security`).
- Edge `XCTL`: `PGM:COADM01C` -> `PGM:COTRTLIC` (`?`).
- Edge `XCTL`: `PGM:COADM01C` -> `PGM:COTRTUPC` (`?`).
- Edge `XCTL`: `PGM:COADM01C` -> `PGM:COUSR00C` (`users-security`).
- Edge `XCTL`: `PGM:COADM01C` -> `PGM:COUSR01C` (`users-security`).
- Edge `XCTL`: `PGM:COADM01C` -> `PGM:COUSR02C` (`users-security`).
- Edge `XCTL`: `PGM:COADM01C` -> `PGM:COUSR03C` (`users-security`).
- Edge `XCTL`: `PGM:COSGN00C` (`users-security`) -> `PGM:COADM01C`.
- Edge `XCTL`: `PGM:COTRTLIC` (`?`) -> `PGM:COADM01C`.
- Edge `XCTL`: `PGM:COTRTUPC` (`?`) -> `PGM:COADM01C`.
- Edge `XCTL`: `PGM:COUSR00C` (`users-security`) -> `PGM:COADM01C`.
- Edge `XCTL`: `PGM:COUSR01C` (`users-security`) -> `PGM:COADM01C`.
- Edge `XCTL`: `PGM:COUSR02C` (`users-security`) -> `PGM:COADM01C`.
- Edge `XCTL`: `PGM:COUSR03C` (`users-security`) -> `PGM:COADM01C`.
- Edge `COPY`: `PGM:COADM01C` -> `CPY:COADM01` (class `private`, line 53).
- Edge `COPY`: `PGM:COADM01C` -> `CPY:COADM02Y` (class `private`, line 51).
- Edge `COPY`: `PGM:COADM01C` -> `CPY:COCOM01Y` (class `kernel`, line 50).
- Edge `COPY`: `PGM:COADM01C` -> `CPY:COTTL01Y` (class `kernel`, line 55).
- Edge `COPY`: `PGM:COADM01C` -> `CPY:CSDAT01Y` (class `kernel`, line 56).
- Edge `COPY`: `PGM:COADM01C` -> `CPY:CSMSG01Y` (class `kernel`, line 57).
- Edge `COPY`: `PGM:COADM01C` -> `CPY:CSUSR01Y` (class `kernel`, line 58).
- Edge `COPY`: `PGM:COADM01C` -> `CPY:DFHAID` (class `external-CICS`, line 60).
- Edge `COPY`: `PGM:COADM01C` -> `CPY:DFHBMSCA` (class `external-CICS`, line 61).
- Node `TRN:CA00` -> `PGM:COADM01C` (CSD).

## Cut rules applied
Rule ids are those of `docs/bounded-context-method.md` §2.2 (evidence per program in `analysis/partition-report.md`):
- `R7` - Dispatcher (zero entities, XCTL to >= 3 programs) belongs to the context of the program reached by the entry transaction.

## Acceptance (execution compliance)
- **Acceptance command:** `acceptance/run-all.sh --issue navigation/03` (from the repository root; the issue is `done` only when it exits 0).
- Execution compliance = the Java system must reproduce, for the same inputs, what the legacy COBOL produced: (a) program output / screens, (b) resulting state of the data entities, (c) MQ messages put on the queues. The oracle is the golden recorded from the legacy program (GnuCOBOL for batch), never a hand-written expectation.
- Oracle class **C - static oracle (online program)**: GnuCOBOL cannot run `EXEC CICS`; until a CICS runtime or recorded 3270 sessions exist, the oracle is the BMS map definition (`COADM01`; field names, positions, lengths from `app/bms`) and the message texts in the COBOL (method document §6.5).
- Characterization command: `acceptance/run-all.sh --issue navigation/03`; expected result: every BMS field of the map(s) exists in the Java response with the same length, the PF-key transitions match the XCTL/RETURN edges above, data state: no entity written (read-only). Behavioural equivalence on recorded screens stays an open point until the CICS oracle exists (see open decisions).

## Acceptance

- Test id: `navigation/03` (type `golden-online`, status `blocked-by-D5`)
- Command: `acceptance/run-all.sh --issue navigation/03`
- Oracle: `none yet`
- Note: CICS online program: no screen golden yet (EXEC CICS/BMS cannot run under GnuCOBOL); see decision D5.
- Done when the command exits 0 with result `PASS`; `PENDING`/`BLOCKED` results always exit non-zero.

(Snippet generated by `acceptance/tools/build_manifest.py` from `acceptance/issue-links.json`.)

## Required reading
Read these before writing code (paths relative to the repository root):
- `docs/migration-plan.md` - overall plan, target architecture, issue order (rule: every issue is verified by its characterization test, see `acceptance/README.md`).
- `docs/bounded-context-method.md` - §2.2 cut rules; §6.1-6.2 test layers; §6.4 masks.
- `contexts/navigation/context.yaml` and `contexts/navigation/README.md` - this context's definition and minimal contract.
- `docs/inconsistencies.md` - register of legacy inconsistencies (do not replicate silently): INC-DOC-08 — README: the base admin menu (COADM01C) is labelled as an optional Db2 module; INC-DEP-08 — The admin menu performs XCTL to optional programs without an installation check.
- `docs/open-decisions.md` - decisions D1-D18 (see next section).
- `acceptance/README.md` - how the acceptance apparatus (execution compliance) works.

## Open decisions
Decisions recorded in `docs/open-decisions.md`. All of them are decided; those marked **relevant** change how this issue is implemented and must be respected. Where a decision is not yet applied to `analysis/partition.json` (D1/R16, D6), follow the official partition and the contract stated in the decision, and comment on the issue if they conflict.
- **D5** CICS screens: characterization and parity rewrite in Java + Angular (point 11) - **relevant** (see `docs/open-decisions.md#d5` and the ADR in `docs/decisions/`)
- **D10** Threshold sensitivity (point 4) - **relevant** (see `docs/open-decisions.md#d10` and the ADR in `docs/decisions/`)
- **D16** REST and event names derived from a template (point 15) - **relevant** (see `docs/open-decisions.md#d16` and the ADR in `docs/decisions/`)
- Other decisions (not flagged for this issue): D1, D2, D3, D4, D6, D7, D8, D9, D11, D12, D13, D14, D15, D17, D18.

## Worktree and labels
- Create your isolated worktree: `git worktree add ../wt/navigation-03 -b agent/navigation/03` (one worktree per agent and per issue; never share state between agents).
- Labels: `todo`, `ctx:navigation`, `kind:online`. `locked:<contract or table>` labels mean only one open issue may hold that lock at a time.

## Dependencies (must be `done` first)
- {{dep:navigation/01}} - Bootstrap the `navigation` module on the shared core
- {{dep:navigation/02}} - Golden fixtures for `navigation` (generated once from the COBOL)

## Status
Label `todo` (states: `todo` / `in-progress` / `done`; special: `pending-golden`, `blocked`, `close-on-publish`).
