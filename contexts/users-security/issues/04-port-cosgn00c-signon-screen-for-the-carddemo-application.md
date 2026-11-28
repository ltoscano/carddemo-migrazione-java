---
key: users-security/04
title: Port `COSGN00C` - Signon Screen for the CardDemo Application
labels: todo, ctx:users-security, kind:online
depends: users-security/01, users-security/02, users-security/03
order: 118
---
# Port `COSGN00C` - Signon Screen for the CardDemo Application

## Objective
Port the COBOL CICS transaction program **`COSGN00C`** (declared function: *Signon Screen for the CardDemo Application*) to Java inside the `users-security` bounded context, preserving its observable behaviour.

## Context
- Context: `users-security` — partition rule `R8`; evidence: see `analysis/bounded-contexts.md`/`analysis/partition-report.md`.
- Source: [`app/cbl/COSGN00C.cbl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COSGN00C.cbl) (172 lines). Type: online. Transaction: `CC00`. JCL: —.
- Calls: none. Called (CALL) by: nobody. Reached by XCTL from: `COADM01C`, `COBIL00C`, `COMEN01C`, `COPAUS0C`, `CORPT00C`, `COTRN00C`, `COTRN01C`, `COTRN02C`, `COUSR00C`, `COUSR01C`, `COUSR02C`, `COUSR03C`.
- Cross-context accesses:
- none (all data owned by this context)

### Data and control operations (with upstream line)
| Operation | Target | Source |
|---|---|---|
| `EXEC CICS RETURN` |  | [`app/cbl/COSGN00C.cbl:98`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COSGN00C.cbl#L98) |
| `EXEC CICS RECEIVE` | COSGN0A | [`app/cbl/COSGN00C.cbl:110`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COSGN00C.cbl#L110) |
| `EXEC CICS SEND` | COSGN0A | [`app/cbl/COSGN00C.cbl:151`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COSGN00C.cbl#L151) |
| `EXEC CICS RETURN` |  | [`app/cbl/COSGN00C.cbl:171`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COSGN00C.cbl#L171) |
| `EXEC CICS READ` | USRSEC | [`app/cbl/COSGN00C.cbl:211`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COSGN00C.cbl#L211) |
| `EXEC CICS XCTL` | COADM01C | [`app/cbl/COSGN00C.cbl:231`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COSGN00C.cbl#L231) |
| `EXEC CICS XCTL` | COMEN01C | [`app/cbl/COSGN00C.cbl:236`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COSGN00C.cbl#L236) |

### Copybooks used
- `COCOM01Y` — [`app/cpy/COCOM01Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/COCOM01Y.cpy) (COPY at [`app/cbl/COSGN00C.cbl:48`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COSGN00C.cbl#L48)) — class: kernel
- `COSGN00` — [`app/cpy-bms/COSGN00.CPY`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy-bms/COSGN00.CPY) (COPY at [`app/cbl/COSGN00C.cbl:50`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COSGN00C.cbl#L50)) — class: private
- `COTTL01Y` — [`app/cpy/COTTL01Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/COTTL01Y.cpy) (COPY at [`app/cbl/COSGN00C.cbl:52`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COSGN00C.cbl#L52)) — class: kernel
- `CSDAT01Y` — [`app/cpy/CSDAT01Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CSDAT01Y.cpy) (COPY at [`app/cbl/COSGN00C.cbl:53`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COSGN00C.cbl#L53)) — class: kernel
- `CSMSG01Y` — [`app/cpy/CSMSG01Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CSMSG01Y.cpy) (COPY at [`app/cbl/COSGN00C.cbl:54`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COSGN00C.cbl#L54)) — class: kernel
- `CSUSR01Y` — [`app/cpy/CSUSR01Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CSUSR01Y.cpy) (COPY at [`app/cbl/COSGN00C.cbl:55`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COSGN00C.cbl#L55)) — class: kernel
- `DFHAID` — [`app/cpy/DFHAID.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/DFHAID.cpy) (COPY at [`app/cbl/COSGN00C.cbl:57`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COSGN00C.cbl#L57)) — class: external-CICS
- `DFHBMSCA` — [`app/cpy/DFHBMSCA.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/DFHBMSCA.cpy) (COPY at [`app/cbl/COSGN00C.cbl:58`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COSGN00C.cbl#L58)) — class: external-CICS

## Contract
**Online contract (REST equivalent of the BMS screen).** `POST /api/v1/cics/cc00` with body
`{"aid":"ENTER|PF3|PF4|PF5|PF7|PF8|PF12", "commarea":{…COCOM01Y fields…}, "input":{…map input fields…}}`
and response `{"commarea":{…}, "output":{…map output fields…}, "message":"…"}`.
`aid` replaces the attention key (`DFHENTER`, `DFHPF3`, … from `DFHAID`); `commarea` replaces `DFHCOMMAREA` and must be persisted by the service between the two CICS phases (`CDEMO-PGM-ENTER` first call → present screen; `CDEMO-PGM-REENTER` second call → process input).
BMS map `COSGN00` ([`app/bms/COSGN00.bms`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/bms/COSGN00.bms), copybook [`app/cpy-bms/COSGN00.CPY`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy-bms/COSGN00.CPY)): 11 input data fields (`…I`), 11 output fields (`…O`).

Input fields: `TRNNAMEI` X(4), `TITLE01I` X(40), `CURDATEI` X(8), `PGMNAMEI` X(8), `TITLE02I` X(40), `CURTIMEI` X(9), `APPLIDI` X(8), `SYSIDI` X(8), `USERIDI` X(8), `PASSWDI` X(8), `ERRMSGI` X(78)

Transaction id: `CC00`. Programs reached by `XCTL`: `COADM01C`, `COMEN01C` (navigation targets are returned in `commarea.toProgram`, the client decides).

## Non-deterministic parts (assert them separately)
- `N1-clock-funzione` at [`app/cbl/COSGN00C.cbl:179`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COSGN00C.cbl#L179): `MOVE FUNCTION CURRENT-DATE TO WS-CURDATE-DATA`

## Known inconsistencies touching this program
See `docs/inconsistencies.md` for the full entries (evidence, risk, proposed Java solution):
- INC-DEP-10 — CSD: same TRANSID on multiple DEFINE PROGRAM

## Suggested steps
1. Model the `commarea` and map input/output as Java records (`api` package) using the field tables of the copybooks listed above.
2. Implement the program logic as a Spring service in `application` (one method per COBOL paragraph that is a behavioural unit; keep paragraph names in comments).
3. Persist/restore the conversation state to reproduce the two CICS phases; the first call must not write any data.
4. Access to entities of other contexts goes only through the contracts of those contexts (client interface in `infrastructure`).

## Acceptance criteria
- [ ] `cd contexts/users-security && mvn -q -Dtest='Cosgn00C*Test' test` is green and the test class exists.
- [ ] Characterization test(s) compare Java output with the golden fixture/oracle record by record; Fixtures: `contexts/users-security/src/test/resources/golden/` (issue {{dep:users-security/03}}). If the oracle is missing, the test is committed `@Disabled("oracle missing: <reason>")` and the reason is written in `contexts/users-security/README.md` (open point).
- [ ] Every decimal field uses `BigDecimal` with the PIC scale; `rg -n "double|float" contexts/users-security/src/main` is empty.
- [ ] Two-phase test: first call (`PGM-ENTER`) does not persist; second call (`PGM-REENTER`) applies the effect; invalid input leaves data untouched.
- [ ] Non-deterministic outputs (timestamps, sequence numbers) are asserted in a separate test method from the deterministic content.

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
- Node `PGM:COSGN00C` (online, 172 lines, `app/cbl/COSGN00C.cbl`) in `CTX:users-security` (rule `R8`).
- Edge `XCTL`: `PGM:COSGN00C` -> `PGM:COADM01C` (`navigation`).
- Edge `XCTL`: `PGM:COSGN00C` -> `PGM:COMEN01C` (`navigation`).
- Edge `XCTL`: `PGM:COADM01C` (`navigation`) -> `PGM:COSGN00C`.
- Edge `XCTL`: `PGM:COBIL00C` (`transactions`) -> `PGM:COSGN00C`.
- Edge `XCTL`: `PGM:COMEN01C` (`navigation`) -> `PGM:COSGN00C`.
- Edge `XCTL`: `PGM:COPAUS0C` (`?`) -> `PGM:COSGN00C`.
- Edge `XCTL`: `PGM:CORPT00C` (`transactions`) -> `PGM:COSGN00C`.
- Edge `XCTL`: `PGM:COTRN00C` (`transactions`) -> `PGM:COSGN00C`.
- Edge `XCTL`: `PGM:COTRN01C` (`transactions`) -> `PGM:COSGN00C`.
- Edge `XCTL`: `PGM:COTRN02C` (`transactions`) -> `PGM:COSGN00C`.
- Edge `XCTL`: `PGM:COUSR00C` (`users-security`) -> `PGM:COSGN00C`.
- Edge `XCTL`: `PGM:COUSR01C` (`users-security`) -> `PGM:COSGN00C`.
- Edge `XCTL`: `PGM:COUSR02C` (`users-security`) -> `PGM:COSGN00C`.
- Edge `XCTL`: `PGM:COUSR03C` (`users-security`) -> `PGM:COSGN00C`.
- Edge `DATA-R`: `PGM:COSGN00C` -> `ENT:USRSEC` (owner `users-security`).
- Edge `COPY`: `PGM:COSGN00C` -> `CPY:COCOM01Y` (class `kernel`, line 48).
- Edge `COPY`: `PGM:COSGN00C` -> `CPY:COSGN00` (class `private`, line 50).
- Edge `COPY`: `PGM:COSGN00C` -> `CPY:COTTL01Y` (class `kernel`, line 52).
- Edge `COPY`: `PGM:COSGN00C` -> `CPY:CSDAT01Y` (class `kernel`, line 53).
- Edge `COPY`: `PGM:COSGN00C` -> `CPY:CSMSG01Y` (class `kernel`, line 54).
- Edge `COPY`: `PGM:COSGN00C` -> `CPY:CSUSR01Y` (class `kernel`, line 55).
- Edge `COPY`: `PGM:COSGN00C` -> `CPY:DFHAID` (class `external-CICS`, line 57).
- Edge `COPY`: `PGM:COSGN00C` -> `CPY:DFHBMSCA` (class `external-CICS`, line 58).
- Node `TRN:CC00` -> `PGM:COSGN00C` (CSD).

## Cut rules applied
Rule ids are those of `docs/bounded-context-method.md` §2.2 (evidence per program in `analysis/partition-report.md`):
- `R8` - Online/batch program without owned-entity writes follows the entity bound to the domain copybooks it uses.
- `R2` - Entity group: entities written by the same online program, which is the only online writer of at least one, belong to the same group (transitive closure).
- `R4` - Owner of an entity = the context of the group that contains it (only entities with an online writer).

## Acceptance (execution compliance)
- **Acceptance command:** `acceptance/run-all.sh --issue users-security/04` (from the repository root; the issue is `done` only when it exits 0).
- Execution compliance = the Java system must reproduce, for the same inputs, what the legacy COBOL produced: (a) program output / screens, (b) resulting state of the data entities, (c) MQ messages put on the queues. The oracle is the golden recorded from the legacy program (GnuCOBOL for batch), never a hand-written expectation.
- Oracle class **C - static oracle (online program)**: GnuCOBOL cannot run `EXEC CICS`; until a CICS runtime or recorded 3270 sessions exist, the oracle is the BMS map definition (`COSGN00`; field names, positions, lengths from `app/bms`) and the message texts in the COBOL (method document §6.5).
- Characterization command: `acceptance/run-all.sh --issue users-security/04`; expected result: every BMS field of the map(s) exists in the Java response with the same length, the PF-key transitions match the XCTL/RETURN edges above, data state: no entity written (read-only). Behavioural equivalence on recorded screens stays an open point until the CICS oracle exists (see open decisions).

## Acceptance

- Test id: `users-security/04` (type `golden-online`, status `blocked-by-D5`)
- Command: `acceptance/run-all.sh --issue users-security/04`
- Oracle: `none yet`
- Note: CICS online program: no screen golden yet (EXEC CICS/BMS cannot run under GnuCOBOL); see decision D5.
- Done when the command exits 0 with result `PASS`; `PENDING`/`BLOCKED` results always exit non-zero.

(Snippet generated by `acceptance/tools/build_manifest.py` from `acceptance/issue-links.json`.)

## Required reading
Read these before writing code (paths relative to the repository root):
- `docs/migration-plan.md` - overall plan, target architecture, issue order (rule: every issue is verified by its characterization test, see `acceptance/README.md`).
- `docs/bounded-context-method.md` - §2.2 cut rules; §6.1-6.2 test layers; §6.4 masks.
- `contexts/users-security/context.yaml` and `contexts/users-security/README.md` - this context's definition and minimal contract.
- `docs/inconsistencies.md` - register of legacy inconsistencies (do not replicate silently): INC-DEP-10 — CSD: same TRANSID on multiple DEFINE PROGRAM.
- `docs/open-decisions.md` - decisions D1-D18 (see next section).
- `acceptance/README.md` - how the acceptance apparatus (execution compliance) works.

## Open decisions
Decisions recorded in `docs/open-decisions.md`. All of them are decided; those marked **relevant** change how this issue is implemented and must be respected. Where a decision is not yet applied to `analysis/partition.json` (D1/R16, D6), follow the official partition and the contract stated in the decision, and comment on the issue if they conflict.
- **D5** CICS screens: characterization and parity rewrite in Java + Angular (point 11) - **relevant** (see `docs/open-decisions.md#d5` and the ADR in `docs/decisions/`)
- **D16** REST and event names derived from a template (point 15) - **relevant** (see `docs/open-decisions.md#d16` and the ADR in `docs/decisions/`)
- Other decisions (not flagged for this issue): D1, D2, D3, D4, D6, D7, D8, D9, D10, D11, D12, D13, D14, D15, D17, D18.

## Worktree and labels
- Create your isolated worktree: `git worktree add ../wt/users-security-04 -b agent/users-security/04` (one worktree per agent and per issue; never share state between agents).
- Labels: `todo`, `ctx:users-security`, `kind:online`. `locked:<contract or table>` labels mean only one open issue may hold that lock at a time.

## Dependencies (must be `done` first)
- {{dep:users-security/01}} - Bootstrap the `users-security` module on the shared core
- {{dep:users-security/02}} - Data model for `USRSEC` (CSUSR01Y): table, keys, record mapping
- {{dep:users-security/03}} - Golden fixtures for `users-security` (generated once from the COBOL)

## Status
Label `todo` (states: `todo` / `in-progress` / `done`; special: `pending-golden`, `blocked`, `close-on-publish`).
