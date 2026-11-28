---
key: transactions/09
title: Port `COTRN00C` - List Transactions from TRANSACT file
labels: todo, ctx:transactions, kind:online
depends: transactions/01, transactions/05, transactions/07
order: 97
---
# Port `COTRN00C` - List Transactions from TRANSACT file

## Objective
Port the COBOL CICS transaction program **`COTRN00C`** (declared function: *List Transactions from TRANSACT file*) to Java inside the `transactions` bounded context, preserving its observable behaviour.

## Context
- Context: `transactions` — partition rule `R8`; evidence: see `analysis/bounded-contexts.md`/`analysis/partition-report.md`.
- Source: [`app/cbl/COTRN00C.cbl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COTRN00C.cbl) (529 lines). Type: online. Transaction: `CT00`. JCL: —.
- Calls: none. Called (CALL) by: nobody. Reached by XCTL from: `COMEN01C`, `COTRN01C`.
- Cross-context accesses:
- none (all data owned by this context)

### Data and control operations (with upstream line)
| Operation | Target | Source |
|---|---|---|
| `EXEC CICS RETURN` |  | [`app/cbl/COTRN00C.cbl:138`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COTRN00C.cbl#L138) |
| `EXEC CICS XCTL` | COMEN01C, COSGN00C, COTRN01C | [`app/cbl/COTRN00C.cbl:192`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COTRN00C.cbl#L192) |
| `EXEC CICS XCTL` | COMEN01C, COSGN00C, COTRN01C | [`app/cbl/COTRN00C.cbl:518`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COTRN00C.cbl#L518) |
| `EXEC CICS SEND` | COTRN0A | [`app/cbl/COTRN00C.cbl:534`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COTRN00C.cbl#L534) |
| `EXEC CICS SEND` | COTRN0A | [`app/cbl/COTRN00C.cbl:542`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COTRN00C.cbl#L542) |
| `EXEC CICS RECEIVE` | COTRN0A | [`app/cbl/COTRN00C.cbl:556`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COTRN00C.cbl#L556) |
| `EXEC CICS STARTBR` | TRANSACT | [`app/cbl/COTRN00C.cbl:593`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COTRN00C.cbl#L593) |
| `EXEC CICS READNEXT` | TRANSACT | [`app/cbl/COTRN00C.cbl:626`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COTRN00C.cbl#L626) |
| `EXEC CICS READPREV` | TRANSACT | [`app/cbl/COTRN00C.cbl:660`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COTRN00C.cbl#L660) |
| `EXEC CICS ENDBR` | TRANSACT | [`app/cbl/COTRN00C.cbl:694`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COTRN00C.cbl#L694) |

### Copybooks used
- `COCOM01Y` — [`app/cpy/COCOM01Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/COCOM01Y.cpy) (COPY at [`app/cbl/COTRN00C.cbl:61`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COTRN00C.cbl#L61)) — class: kernel
- `COTRN00` — [`app/cpy-bms/COTRN00.CPY`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy-bms/COTRN00.CPY) (COPY at [`app/cbl/COTRN00C.cbl:72`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COTRN00C.cbl#L72)) — class: private
- `COTTL01Y` — [`app/cpy/COTTL01Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/COTTL01Y.cpy) (COPY at [`app/cbl/COTRN00C.cbl:74`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COTRN00C.cbl#L74)) — class: kernel
- `CSDAT01Y` — [`app/cpy/CSDAT01Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CSDAT01Y.cpy) (COPY at [`app/cbl/COTRN00C.cbl:75`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COTRN00C.cbl#L75)) — class: kernel
- `CSMSG01Y` — [`app/cpy/CSMSG01Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CSMSG01Y.cpy) (COPY at [`app/cbl/COTRN00C.cbl:76`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COTRN00C.cbl#L76)) — class: kernel
- `CVTRA05Y` — [`app/cpy/CVTRA05Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CVTRA05Y.cpy) (COPY at [`app/cbl/COTRN00C.cbl:78`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COTRN00C.cbl#L78)) — class: kernel
- `DFHAID` — [`app/cpy/DFHAID.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/DFHAID.cpy) (COPY at [`app/cbl/COTRN00C.cbl:80`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COTRN00C.cbl#L80)) — class: external-CICS
- `DFHBMSCA` — [`app/cpy/DFHBMSCA.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/DFHBMSCA.cpy) (COPY at [`app/cbl/COTRN00C.cbl:81`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COTRN00C.cbl#L81)) — class: external-CICS

## Contract
**Online contract (REST equivalent of the BMS screen).** `POST /api/v1/cics/ct00` with body
`{"aid":"ENTER|PF3|PF4|PF5|PF7|PF8|PF12", "commarea":{…COCOM01Y fields…}, "input":{…map input fields…}}`
and response `{"commarea":{…}, "output":{…map output fields…}, "message":"…"}`.
`aid` replaces the attention key (`DFHENTER`, `DFHPF3`, … from `DFHAID`); `commarea` replaces `DFHCOMMAREA` and must be persisted by the service between the two CICS phases (`CDEMO-PGM-ENTER` first call → present screen; `CDEMO-PGM-REENTER` second call → process input).
BMS map `COTRN00` ([`app/bms/COTRN00.bms`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/bms/COTRN00.bms), copybook [`app/cpy-bms/COTRN00.CPY`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy-bms/COTRN00.CPY)): 59 input data fields (`…I`), 59 output fields (`…O`).

Input fields: `TRNNAMEI` X(4), `TITLE01I` X(40), `CURDATEI` X(8), `PGMNAMEI` X(8), `TITLE02I` X(40), `CURTIMEI` X(8), `PAGENUMI` X(8), `TRNIDINI` X(16), `SEL0001I` X(1), `TRNID01I` X(16), `TDATE01I` X(8), `TDESC01I` X(26), `TAMT001I` X(12), `SEL0002I` X(1), `TRNID02I` X(16), `TDATE02I` X(8), `TDESC02I` X(26), `TAMT002I` X(12), `SEL0003I` X(1), `TRNID03I` X(16), `TDATE03I` X(8), `TDESC03I` X(26), `TAMT003I` X(12), `SEL0004I` X(1), `TRNID04I` X(16), `TDATE04I` X(8), `TDESC04I` X(26), `TAMT004I` X(12), `SEL0005I` X(1), `TRNID05I` X(16), `TDATE05I` X(8), `TDESC05I` X(26), `TAMT005I` X(12), `SEL0006I` X(1), `TRNID06I` X(16), `TDATE06I` X(8), `TDESC06I` X(26), `TAMT006I` X(12), `SEL0007I` X(1), `TRNID07I` X(16), `TDATE07I` X(8), `TDESC07I` X(26), `TAMT007I` X(12), `SEL0008I` X(1), `TRNID08I` X(16), `TDATE08I` X(8), `TDESC08I` X(26), `TAMT008I` X(12), `SEL0009I` X(1), `TRNID09I` X(16), `TDATE09I` X(8), `TDESC09I` X(26), `TAMT009I` X(12), `SEL0010I` X(1), `TRNID10I` X(16), `TDATE10I` X(8), `TDESC10I` X(26), `TAMT010I` X(12), `ERRMSGI` X(78)

Transaction id: `CT00`. Programs reached by `XCTL`: `COMEN01C`, `COSGN00C`, `COTRN01C` (navigation targets are returned in `commarea.toProgram`, the client decides).

## Non-deterministic parts (assert them separately)
- `N1-clock-funzione` at [`app/cbl/COTRN00C.cbl:569`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COTRN00C.cbl#L569): `MOVE FUNCTION CURRENT-DATE TO WS-CURDATE-DATA`
- `N4-sequenza-id` at [`app/cbl/COTRN00C.cbl:322`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COTRN00C.cbl#L322): `PERFORM ENDBR-TRANSACT-FILE`
- `N4-sequenza-id` at [`app/cbl/COTRN00C.cbl:340`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COTRN00C.cbl#L340): `PERFORM READPREV-TRANSACT-FILE`
- `N4-sequenza-id` at [`app/cbl/COTRN00C.cbl:352`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COTRN00C.cbl#L352): `PERFORM READPREV-TRANSACT-FILE`
- `N4-sequenza-id` at [`app/cbl/COTRN00C.cbl:360`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COTRN00C.cbl#L360): `PERFORM READPREV-TRANSACT-FILE`
- `N4-sequenza-id` at [`app/cbl/COTRN00C.cbl:371`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COTRN00C.cbl#L371): `PERFORM ENDBR-TRANSACT-FILE`
- `N4-sequenza-id` at [`app/cbl/COTRN00C.cbl:656`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COTRN00C.cbl#L656): `* READPREV-TRANSACT-FILE`
- `N4-sequenza-id` at [`app/cbl/COTRN00C.cbl:658`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COTRN00C.cbl#L658): `READPREV-TRANSACT-FILE.`
- `N4-sequenza-id` at [`app/cbl/COTRN00C.cbl:660`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COTRN00C.cbl#L660): `EXEC CICS READPREV`
- `N4-sequenza-id` at [`app/cbl/COTRN00C.cbl:690`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COTRN00C.cbl#L690): `* ENDBR-TRANSACT-FILE`
- `N4-sequenza-id` at [`app/cbl/COTRN00C.cbl:692`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COTRN00C.cbl#L692): `ENDBR-TRANSACT-FILE.`
- `N4-sequenza-id` at [`app/cbl/COTRN00C.cbl:694`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COTRN00C.cbl#L694): `EXEC CICS ENDBR`
- `N7-key-ordering` at [`app/cbl/COTRN00C.cbl:281`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COTRN00C.cbl#L281): `PERFORM STARTBR-TRANSACT-FILE`
- `N7-key-ordering` at [`app/cbl/COTRN00C.cbl:286`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COTRN00C.cbl#L286): `PERFORM READNEXT-TRANSACT-FILE`
- `N7-key-ordering` at [`app/cbl/COTRN00C.cbl:298`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COTRN00C.cbl#L298): `PERFORM READNEXT-TRANSACT-FILE`

## Suggested steps
1. Model the `commarea` and map input/output as Java records (`api` package) using the field tables of the copybooks listed above.
2. Implement the program logic as a Spring service in `application` (one method per COBOL paragraph that is a behavioural unit; keep paragraph names in comments).
3. Persist/restore the conversation state to reproduce the two CICS phases; the first call must not write any data.
4. Access to entities of other contexts goes only through the contracts of those contexts (client interface in `infrastructure`).

## Acceptance criteria
- [ ] `cd contexts/transactions && mvn -q -Dtest='Cotrn00C*Test' test` is green and the test class exists.
- [ ] Characterization test(s) compare Java output with the golden fixture/oracle record by record; Fixtures: `contexts/transactions/src/test/resources/golden/` (issue {{dep:transactions/07}}). If the oracle is missing, the test is committed `@Disabled("oracle missing: <reason>")` and the reason is written in `contexts/transactions/README.md` (open point).
- [ ] Every decimal field uses `BigDecimal` with the PIC scale; `rg -n "double|float" contexts/transactions/src/main` is empty.
- [ ] Two-phase test: first call (`PGM-ENTER`) does not persist; second call (`PGM-REENTER`) applies the effect; invalid input leaves data untouched.
- [ ] Non-deterministic outputs (timestamps, sequence numbers) are asserted in a separate test method from the deterministic content.

### How to work on this issue (self-contained)
- Repository: `ltoscano/carddemo-migrazione-java`. Java module of this context: `contexts/transactions/` (Maven, Java 21, Spring Boot 3.5.16). Run all commands from that directory unless stated otherwise.
- Upstream legacy source is **not** vendored here. Obtain it with: `git clone https://github.com/aws-samples/aws-mainframe-modernization-carddemo.git upstream && git -C upstream checkout 59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e` (Apache-2.0). All `path:line` references below are relative to that checkout and are linked to the exact commit.
- Analysis tooling (read-only, deterministic): `tools/legacy-analysis/` (README there). Pre-computed outputs: `analysis/` (`deps.json`, `partition.json`, `test-groups.json`, `nondeterminism.json`).
- Rules for every issue: amounts are `BigDecimal` (never `double`/`float`); keep the COBOL behaviour, do not invent idempotency or validations; stay inside the files named in this issue; if the COBOL contradicts a contract written here, stop and comment on the issue instead of guessing.
- Status label: this issue carries `todo`. Replace it with `in-progress` when you start and `done` when all acceptance criteria pass.

## Bounded context reference
- Context: `transactions` (anchor entity `TRANSACT`), definition file [`contexts/transactions/context.yaml`](../context.yaml)
- Context hash (sha256 of `transactions` in `analysis/partition.json`, canonical JSON, reproduce with `python3 scripts/context_hash.py transactions`): `26a576d1aa307bb8b147a1914a5fea8e8d67db8091ba4934a16da57be0e51d6e`
- `analysis/partition.json` sha256 `54b42fa669bbccc1c49a14fd2512dc87a91c28360e19d9303a4a2971ef70cb47`; `analysis/deps.json` sha256 `2ae1832e0fb86ebc6bd44deaccf61e76027ec347ba6ad1761812f17b8348f946`; `analysis/test-groups.json` sha256 `1de48d339f225374ffe8fe2f503472ecb74f8e916fd16c0b29f59e23771424f0`
- Owned entities: `CARDXREF`, `TCATBALF`, `TRANCATG`, `TRANSACT`, `TRANTYPE`; programs in the context: `CBACT03C`, `CBTRN02C`, `CBTRN03C`, `COBIL00C`, `CORPT00C`, `COTRN00C`, `COTRN01C`, `COTRN02C`.

## Dependency-graph nodes and edges
Node ids: `CTX:` context, `PGM:` program, `ENT:` data entity, `CPY:` copybook, `TRN:` CICS transaction, `JOB:` JCL job/step. Edge kinds follow the method document (`CALL`, `XCTL`, `LINK`, `DATA-R`, `DATA-W`, `COPY`, `EXEC`). Source: `analysis/deps.json`, `analysis/partition.json`.
- Node `PGM:COTRN00C` (online, 529 lines, `app/cbl/COTRN00C.cbl`) in `CTX:transactions` (rule `R8`).
- Edge `XCTL`: `PGM:COTRN00C` -> `PGM:COMEN01C` (`navigation`).
- Edge `XCTL`: `PGM:COTRN00C` -> `PGM:COSGN00C` (`users-security`).
- Edge `XCTL`: `PGM:COTRN00C` -> `PGM:COTRN01C` (`transactions`).
- Edge `XCTL`: `PGM:COMEN01C` (`navigation`) -> `PGM:COTRN00C`.
- Edge `XCTL`: `PGM:COTRN01C` (`transactions`) -> `PGM:COTRN00C`.
- Edge `DATA-R`: `PGM:COTRN00C` -> `ENT:TRANSACT` (owner `transactions`).
- Edge `COPY`: `PGM:COTRN00C` -> `CPY:COCOM01Y` (class `kernel`, line 61).
- Edge `COPY`: `PGM:COTRN00C` -> `CPY:COTRN00` (class `private`, line 72).
- Edge `COPY`: `PGM:COTRN00C` -> `CPY:COTTL01Y` (class `kernel`, line 74).
- Edge `COPY`: `PGM:COTRN00C` -> `CPY:CSDAT01Y` (class `kernel`, line 75).
- Edge `COPY`: `PGM:COTRN00C` -> `CPY:CSMSG01Y` (class `kernel`, line 76).
- Edge `COPY`: `PGM:COTRN00C` -> `CPY:CVTRA05Y` (class `kernel`, line 78).
- Edge `COPY`: `PGM:COTRN00C` -> `CPY:DFHAID` (class `external-CICS`, line 80).
- Edge `COPY`: `PGM:COTRN00C` -> `CPY:DFHBMSCA` (class `external-CICS`, line 81).
- Node `TRN:CT00` -> `PGM:COTRN00C` (CSD).

## Cut rules applied
Rule ids are those of `docs/bounded-context-method.md` §2.2 (evidence per program in `analysis/partition-report.md`):
- `R8` - Online/batch program without owned-entity writes follows the entity bound to the domain copybooks it uses.
- `R6` - Read-only online program (or entity without writer) follows the largest number of distinct entities read.
- `R6b` - Reference entity follows the context that reads it most (tie-break: lower id).
- `R2` - Entity group: entities written by the same online program, which is the only online writer of at least one, belong to the same group (transitive closure).
- `R4` - Owner of an entity = the context of the group that contains it (only entities with an online writer).

## Acceptance (execution compliance)
- **Acceptance command:** `acceptance/run-all.sh --issue transactions/09` (from the repository root; the issue is `done` only when it exits 0).
- Execution compliance = the Java system must reproduce, for the same inputs, what the legacy COBOL produced: (a) program output / screens, (b) resulting state of the data entities, (c) MQ messages put on the queues. The oracle is the golden recorded from the legacy program (GnuCOBOL for batch), never a hand-written expectation.
- Oracle class **C - static oracle (online program)**: GnuCOBOL cannot run `EXEC CICS`; until a CICS runtime or recorded 3270 sessions exist, the oracle is the BMS map definition (`COTRN00`; field names, positions, lengths from `app/bms`) and the message texts in the COBOL (method document §6.5).
- Characterization command: `acceptance/run-all.sh --issue transactions/09`; expected result: every BMS field of the map(s) exists in the Java response with the same length, the PF-key transitions match the XCTL/RETURN edges above, data state: no entity written (read-only). Behavioural equivalence on recorded screens stays an open point until the CICS oracle exists (see open decisions).

## Acceptance

- Test id: `transactions/09` (type `golden-online`, status `blocked-by-D5`)
- Command: `acceptance/run-all.sh --issue transactions/09`
- Oracle: `none yet`
- Note: CICS online program: no screen golden yet (EXEC CICS/BMS cannot run under GnuCOBOL); see decision D5.
- Done when the command exits 0 with result `PASS`; `PENDING`/`BLOCKED` results always exit non-zero.

(Snippet generated by `acceptance/tools/build_manifest.py` from `acceptance/issue-links.json`.)

## Required reading
Read these before writing code (paths relative to the repository root):
- `docs/migration-plan.md` - overall plan, target architecture, issue order (rule: every issue is verified by its characterization test, see `acceptance/README.md`).
- `docs/bounded-context-method.md` - §2.2 cut rules; §6.1-6.2 test layers; §6.4 masks.
- `contexts/transactions/context.yaml` and `contexts/transactions/README.md` - this context's definition and minimal contract.
- `docs/inconsistencies.md` - register of legacy inconsistencies (do not replicate silently); no entry names this scope directly, scan the register for the entities involved.
- `docs/open-decisions.md` - decisions D1-D18 (see next section).
- `acceptance/README.md` - how the acceptance apparatus (execution compliance) works.

## Open decisions
Decisions recorded in `docs/open-decisions.md`. All of them are decided; those marked **relevant** change how this issue is implemented and must be respected. Where a decision is not yet applied to `analysis/partition.json` (D1/R16, D6), follow the official partition and the contract stated in the decision, and comment on the issue if they conflict.
- **D5** CICS screens: characterization and parity rewrite in Java + Angular (point 11) - **relevant** (see `docs/open-decisions.md#d5` and the ADR in `docs/decisions/`)
- **D16** REST and event names derived from a template (point 15) - **relevant** (see `docs/open-decisions.md#d16` and the ADR in `docs/decisions/`)
- Other decisions (not flagged for this issue): D1, D2, D3, D4, D6, D7, D8, D9, D10, D11, D12, D13, D14, D15, D17, D18.

## Worktree and labels
- Create your isolated worktree: `git worktree add ../wt/transactions-09 -b agent/transactions/09` (one worktree per agent and per issue; never share state between agents).
- Labels: `todo`, `ctx:transactions`, `kind:online`. `locked:<contract or table>` labels mean only one open issue may hold that lock at a time.

## Dependencies (must be `done` first)
- {{dep:transactions/01}} - Bootstrap the `transactions` module on the shared core
- {{dep:transactions/05}} - Data model for `TRANSACT` (CVTRA05Y): table, keys, record mapping
- {{dep:transactions/07}} - Golden fixtures for `transactions` (generated once from the COBOL)

## Status
Label `todo` (states: `todo` / `in-progress` / `done`; special: `pending-golden`, `blocked`, `close-on-publish`).
