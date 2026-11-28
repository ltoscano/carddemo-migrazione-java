---
key: users-security/05
title: Port `COUSR00C` - List all users from USRSEC file
labels: todo, ctx:users-security, kind:online
depends: users-security/01, users-security/02, users-security/03
order: 119
---
# Port `COUSR00C` - List all users from USRSEC file

## Objective
Port the COBOL CICS transaction program **`COUSR00C`** (declared function: *List all users from USRSEC file*) to Java inside the `users-security` bounded context, preserving its observable behaviour.

## Context
- Context: `users-security` — partition rule `R8`; evidence: see `analysis/bounded-contexts.md`/`analysis/partition-report.md`.
- Source: [`app/cbl/COUSR00C.cbl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COUSR00C.cbl) (531 lines). Type: online. Transaction: `CU00`. JCL: —.
- Calls: none. Called (CALL) by: nobody. Reached by XCTL from: `COADM01C`.
- Cross-context accesses:
- none (all data owned by this context)

### Data and control operations (with upstream line)
| Operation | Target | Source |
|---|---|---|
| `EXEC CICS RETURN` |  | [`app/cbl/COUSR00C.cbl:141`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COUSR00C.cbl#L141) |
| `EXEC CICS XCTL` | COADM01C, COSGN00C, COUSR02C, COUSR03C | [`app/cbl/COUSR00C.cbl:196`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COUSR00C.cbl#L196) |
| `EXEC CICS XCTL` | COADM01C, COSGN00C, COUSR02C, COUSR03C | [`app/cbl/COUSR00C.cbl:206`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COUSR00C.cbl#L206) |
| `EXEC CICS XCTL` | COADM01C, COSGN00C, COUSR02C, COUSR03C | [`app/cbl/COUSR00C.cbl:514`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COUSR00C.cbl#L514) |
| `EXEC CICS SEND` | COUSR0A | [`app/cbl/COUSR00C.cbl:529`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COUSR00C.cbl#L529) |
| `EXEC CICS SEND` | COUSR0A | [`app/cbl/COUSR00C.cbl:537`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COUSR00C.cbl#L537) |
| `EXEC CICS RECEIVE` | COUSR0A | [`app/cbl/COUSR00C.cbl:551`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COUSR00C.cbl#L551) |
| `EXEC CICS STARTBR` | USRSEC | [`app/cbl/COUSR00C.cbl:588`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COUSR00C.cbl#L588) |
| `EXEC CICS READNEXT` | USRSEC | [`app/cbl/COUSR00C.cbl:621`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COUSR00C.cbl#L621) |
| `EXEC CICS READPREV` | USRSEC | [`app/cbl/COUSR00C.cbl:655`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COUSR00C.cbl#L655) |
| `EXEC CICS ENDBR` | USRSEC | [`app/cbl/COUSR00C.cbl:689`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COUSR00C.cbl#L689) |

### Copybooks used
- `COCOM01Y` — [`app/cpy/COCOM01Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/COCOM01Y.cpy) (COPY at [`app/cbl/COUSR00C.cbl:66`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COUSR00C.cbl#L66)) — class: kernel
- `COTTL01Y` — [`app/cpy/COTTL01Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/COTTL01Y.cpy) (COPY at [`app/cbl/COUSR00C.cbl:78`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COUSR00C.cbl#L78)) — class: kernel
- `COUSR00` — [`app/cpy-bms/COUSR00.CPY`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy-bms/COUSR00.CPY) (COPY at [`app/cbl/COUSR00C.cbl:76`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COUSR00C.cbl#L76)) — class: private
- `CSDAT01Y` — [`app/cpy/CSDAT01Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CSDAT01Y.cpy) (COPY at [`app/cbl/COUSR00C.cbl:79`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COUSR00C.cbl#L79)) — class: kernel
- `CSMSG01Y` — [`app/cpy/CSMSG01Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CSMSG01Y.cpy) (COPY at [`app/cbl/COUSR00C.cbl:80`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COUSR00C.cbl#L80)) — class: kernel
- `CSUSR01Y` — [`app/cpy/CSUSR01Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CSUSR01Y.cpy) (COPY at [`app/cbl/COUSR00C.cbl:81`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COUSR00C.cbl#L81)) — class: kernel
- `DFHAID` — [`app/cpy/DFHAID.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/DFHAID.cpy) (COPY at [`app/cbl/COUSR00C.cbl:83`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COUSR00C.cbl#L83)) — class: external-CICS
- `DFHBMSCA` — [`app/cpy/DFHBMSCA.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/DFHBMSCA.cpy) (COPY at [`app/cbl/COUSR00C.cbl:84`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COUSR00C.cbl#L84)) — class: external-CICS

## Contract
**Online contract (REST equivalent of the BMS screen).** `POST /api/v1/cics/cu00` with body
`{"aid":"ENTER|PF3|PF4|PF5|PF7|PF8|PF12", "commarea":{…COCOM01Y fields…}, "input":{…map input fields…}}`
and response `{"commarea":{…}, "output":{…map output fields…}, "message":"…"}`.
`aid` replaces the attention key (`DFHENTER`, `DFHPF3`, … from `DFHAID`); `commarea` replaces `DFHCOMMAREA` and must be persisted by the service between the two CICS phases (`CDEMO-PGM-ENTER` first call → present screen; `CDEMO-PGM-REENTER` second call → process input).
BMS map `COUSR00` ([`app/bms/COUSR00.bms`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/bms/COUSR00.bms), copybook [`app/cpy-bms/COUSR00.CPY`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy-bms/COUSR00.CPY)): 59 input data fields (`…I`), 59 output fields (`…O`).

Input fields: `TRNNAMEI` X(4), `TITLE01I` X(40), `CURDATEI` X(8), `PGMNAMEI` X(8), `TITLE02I` X(40), `CURTIMEI` X(8), `PAGENUMI` X(8), `USRIDINI` X(8), `SEL0001I` X(1), `USRID01I` X(8), `FNAME01I` X(20), `LNAME01I` X(20), `UTYPE01I` X(1), `SEL0002I` X(1), `USRID02I` X(8), `FNAME02I` X(20), `LNAME02I` X(20), `UTYPE02I` X(1), `SEL0003I` X(1), `USRID03I` X(8), `FNAME03I` X(20), `LNAME03I` X(20), `UTYPE03I` X(1), `SEL0004I` X(1), `USRID04I` X(8), `FNAME04I` X(20), `LNAME04I` X(20), `UTYPE04I` X(1), `SEL0005I` X(1), `USRID05I` X(8), `FNAME05I` X(20), `LNAME05I` X(20), `UTYPE05I` X(1), `SEL0006I` X(1), `USRID06I` X(8), `FNAME06I` X(20), `LNAME06I` X(20), `UTYPE06I` X(1), `SEL0007I` X(1), `USRID07I` X(8), `FNAME07I` X(20), `LNAME07I` X(20), `UTYPE07I` X(1), `SEL0008I` X(1), `USRID08I` X(8), `FNAME08I` X(20), `LNAME08I` X(20), `UTYPE08I` X(1), `SEL0009I` X(1), `USRID09I` X(8), `FNAME09I` X(20), `LNAME09I` X(20), `UTYPE09I` X(1), `SEL0010I` X(1), `USRID10I` X(8), `FNAME10I` X(20), `LNAME10I` X(20), `UTYPE10I` X(1), `ERRMSGI` X(78)

Transaction id: `CU00`. Programs reached by `XCTL`: `COADM01C`, `COSGN00C`, `COUSR02C`, `COUSR03C` (navigation targets are returned in `commarea.toProgram`, the client decides).

## Non-deterministic parts (assert them separately)
- `N1-clock-funzione` at [`app/cbl/COUSR00C.cbl:564`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COUSR00C.cbl#L564): `MOVE FUNCTION CURRENT-DATE TO WS-CURDATE-DATA`
- `N4-sequenza-id` at [`app/cbl/COUSR00C.cbl:325`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COUSR00C.cbl#L325): `PERFORM ENDBR-USER-SEC-FILE`
- `N4-sequenza-id` at [`app/cbl/COUSR00C.cbl:343`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COUSR00C.cbl#L343): `PERFORM READPREV-USER-SEC-FILE`
- `N4-sequenza-id` at [`app/cbl/COUSR00C.cbl:355`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COUSR00C.cbl#L355): `PERFORM READPREV-USER-SEC-FILE`
- `N4-sequenza-id` at [`app/cbl/COUSR00C.cbl:363`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COUSR00C.cbl#L363): `PERFORM READPREV-USER-SEC-FILE`
- `N4-sequenza-id` at [`app/cbl/COUSR00C.cbl:374`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COUSR00C.cbl#L374): `PERFORM ENDBR-USER-SEC-FILE`
- `N4-sequenza-id` at [`app/cbl/COUSR00C.cbl:651`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COUSR00C.cbl#L651): `* READPREV-USER-SEC-FILE`
- `N4-sequenza-id` at [`app/cbl/COUSR00C.cbl:653`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COUSR00C.cbl#L653): `READPREV-USER-SEC-FILE.`
- `N4-sequenza-id` at [`app/cbl/COUSR00C.cbl:655`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COUSR00C.cbl#L655): `EXEC CICS READPREV`
- `N4-sequenza-id` at [`app/cbl/COUSR00C.cbl:685`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COUSR00C.cbl#L685): `* ENDBR-USER-SEC-FILE`
- `N4-sequenza-id` at [`app/cbl/COUSR00C.cbl:687`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COUSR00C.cbl#L687): `ENDBR-USER-SEC-FILE.`
- `N4-sequenza-id` at [`app/cbl/COUSR00C.cbl:689`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COUSR00C.cbl#L689): `EXEC CICS ENDBR`
- `N7-key-ordering` at [`app/cbl/COUSR00C.cbl:284`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COUSR00C.cbl#L284): `PERFORM STARTBR-USER-SEC-FILE`
- `N7-key-ordering` at [`app/cbl/COUSR00C.cbl:289`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COUSR00C.cbl#L289): `PERFORM READNEXT-USER-SEC-FILE`
- `N7-key-ordering` at [`app/cbl/COUSR00C.cbl:301`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COUSR00C.cbl#L301): `PERFORM READNEXT-USER-SEC-FILE`

## Suggested steps
1. Model the `commarea` and map input/output as Java records (`api` package) using the field tables of the copybooks listed above.
2. Implement the program logic as a Spring service in `application` (one method per COBOL paragraph that is a behavioural unit; keep paragraph names in comments).
3. Persist/restore the conversation state to reproduce the two CICS phases; the first call must not write any data.
4. Access to entities of other contexts goes only through the contracts of those contexts (client interface in `infrastructure`).

## Acceptance criteria
- [ ] `cd contexts/users-security && mvn -q -Dtest='Cousr00C*Test' test` is green and the test class exists.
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
- **Acceptance command:** `acceptance/run-all.sh --issue users-security/05` (from the repository root; the issue is `done` only when it exits 0).
- Execution compliance = the Java system must reproduce, for the same inputs, what the legacy COBOL produced: (a) program output / screens, (b) resulting state of the data entities, (c) MQ messages put on the queues. The oracle is the golden recorded from the legacy program (GnuCOBOL for batch), never a hand-written expectation.
- Oracle class **C - static oracle (online program)**: GnuCOBOL cannot run `EXEC CICS`; until a CICS runtime or recorded 3270 sessions exist, the oracle is the BMS map definition (`COUSR00`; field names, positions, lengths from `app/bms`) and the message texts in the COBOL (method document §6.5).
- Characterization command: `acceptance/run-all.sh --issue users-security/05`; expected result: every BMS field of the map(s) exists in the Java response with the same length, the PF-key transitions match the XCTL/RETURN edges above, data state: no entity written (read-only). Behavioural equivalence on recorded screens stays an open point until the CICS oracle exists (see open decisions).

## Acceptance

- Test id: `users-security/05` (type `golden-online`, status `blocked-by-D5`)
- Command: `acceptance/run-all.sh --issue users-security/05`
- Oracle: `none yet`
- Note: CICS online program: no screen golden yet (EXEC CICS/BMS cannot run under GnuCOBOL); see decision D5.
- Done when the command exits 0 with result `PASS`; `PENDING`/`BLOCKED` results always exit non-zero.

(Snippet generated by `acceptance/tools/build_manifest.py` from `acceptance/issue-links.json`.)

## Required reading
Read these before writing code (paths relative to the repository root):
- `docs/migration-plan.md` - overall plan, target architecture, issue order (rule: every issue is verified by its characterization test, see `acceptance/README.md`).
- `docs/bounded-context-method.md` - §2.2 cut rules; §6.1-6.2 test layers; §6.4 masks.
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
- Create your isolated worktree: `git worktree add ../wt/users-security-05 -b agent/users-security/05` (one worktree per agent and per issue; never share state between agents).
- Labels: `todo`, `ctx:users-security`, `kind:online`. `locked:<contract or table>` labels mean only one open issue may hold that lock at a time.

## Dependencies (must be `done` first)
- {{dep:users-security/01}} - Bootstrap the `users-security` module on the shared core
- {{dep:users-security/02}} - Data model for `USRSEC` (CSUSR01Y): table, keys, record mapping
- {{dep:users-security/03}} - Golden fixtures for `users-security` (generated once from the COBOL)

## Status
Label `todo` (states: `todo` / `in-progress` / `done`; special: `pending-golden`, `blocked`, `close-on-publish`).
