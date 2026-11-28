---
key: cards/05
title: Port `COCRDSLC` - Accept and process credit card detail request    *
labels: todo, ctx:cards, kind:online
depends: cards/01, cards/02, cards/03
order: 83
---
# Port `COCRDSLC` - Accept and process credit card detail request    *

## Objective
Port the COBOL CICS transaction program **`COCRDSLC`** (declared function: *Accept and process credit card detail request    **) to Java inside the `cards` bounded context, preserving its observable behaviour.

## Context
- Context: `cards` — partition rule `R8`; evidence: see `analysis/bounded-contexts.md`/`analysis/partition-report.md`.
- Source: [`app/cbl/COCRDSLC.cbl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COCRDSLC.cbl) (757 lines). Type: online. Transaction: `CCDL`. JCL: —.
- Calls: none. Called (CALL) by: nobody. Reached by XCTL from: `COCRDLIC`, `COMEN01C`.
- Cross-context accesses:
- none (all data owned by this context)

### Data and control operations (with upstream line)
| Operation | Target | Source |
|---|---|---|
| `EXEC CICS XCTL` | COMEN01C | [`app/cbl/COCRDSLC.cbl:331`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COCRDSLC.cbl#L331) |
| `EXEC CICS RETURN` |  | [`app/cbl/COCRDSLC.cbl:402`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COCRDSLC.cbl#L402) |
| `EXEC CICS SEND` | CCARD-NEXT-MAP | [`app/cbl/COCRDSLC.cbl:569`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COCRDSLC.cbl#L569) |
| `EXEC CICS RECEIVE` | LIT-THISMAP | [`app/cbl/COCRDSLC.cbl:597`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COCRDSLC.cbl#L597) |
| `EXEC CICS READ` | CARDDAT | [`app/cbl/COCRDSLC.cbl:742`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COCRDSLC.cbl#L742) |
| `EXEC CICS READ` | CARDAIX | [`app/cbl/COCRDSLC.cbl:783`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COCRDSLC.cbl#L783) |
| `EXEC CICS RETURN` |  | [`app/cbl/COCRDSLC.cbl:828`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COCRDSLC.cbl#L828) |
| `EXEC CICS RETURN` |  | [`app/cbl/COCRDSLC.cbl:846`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COCRDSLC.cbl#L846) |
| `EXEC CICS SEND` |  | [`app/cbl/COCRDSLC.cbl:865`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COCRDSLC.cbl#L865) |

### Copybooks used
- `COCOM01Y` — [`app/cpy/COCOM01Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/COCOM01Y.cpy) (COPY at [`app/cbl/COCRDSLC.cbl:198`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COCRDSLC.cbl#L198)) — class: kernel
- `COCRDSL` — [`app/cpy-bms/COCRDSL.CPY`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy-bms/COCRDSL.CPY) (COPY at [`app/cbl/COCRDSLC.cbl:215`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COCRDSLC.cbl#L215)) — class: private
- `COTTL01Y` — [`app/cpy/COTTL01Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/COTTL01Y.cpy) (COPY at [`app/cbl/COCRDSLC.cbl:213`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COCRDSLC.cbl#L213)) — class: kernel
- `CSDAT01Y` — [`app/cpy/CSDAT01Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CSDAT01Y.cpy) (COPY at [`app/cbl/COCRDSLC.cbl:218`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COCRDSLC.cbl#L218)) — class: kernel
- `CSMSG01Y` — [`app/cpy/CSMSG01Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CSMSG01Y.cpy) (COPY at [`app/cbl/COCRDSLC.cbl:221`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COCRDSLC.cbl#L221)) — class: kernel
- `CSMSG02Y` — [`app/cpy/CSMSG02Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CSMSG02Y.cpy) (COPY at [`app/cbl/COCRDSLC.cbl:224`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COCRDSLC.cbl#L224)) — class: boundary
- `CSUSR01Y` — [`app/cpy/CSUSR01Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CSUSR01Y.cpy) (COPY at [`app/cbl/COCRDSLC.cbl:227`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COCRDSLC.cbl#L227)) — class: kernel
- `CVACT02Y` — [`app/cpy/CVACT02Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CVACT02Y.cpy) (COPY at [`app/cbl/COCRDSLC.cbl:234`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COCRDSLC.cbl#L234)) — class: kernel
- `CVCRD01Y` — [`app/cpy/CVCRD01Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CVCRD01Y.cpy) (COPY at [`app/cbl/COCRDSLC.cbl:194`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COCRDSLC.cbl#L194)) — class: boundary
- `CVCUS01Y` — [`app/cpy/CVCUS01Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CVCUS01Y.cpy) (COPY at [`app/cbl/COCRDSLC.cbl:240`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COCRDSLC.cbl#L240)) — class: kernel
- `DFHAID` — [`app/cpy/DFHAID.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/DFHAID.cpy) (COPY at [`app/cbl/COCRDSLC.cbl:209`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COCRDSLC.cbl#L209)) — class: external-CICS
- `DFHBMSCA` — [`app/cpy/DFHBMSCA.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/DFHBMSCA.cpy) (COPY at [`app/cbl/COCRDSLC.cbl:208`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COCRDSLC.cbl#L208)) — class: external-CICS

## Contract
**Online contract (REST equivalent of the BMS screen).** `POST /api/v1/cics/ccdl` with body
`{"aid":"ENTER|PF3|PF4|PF5|PF7|PF8|PF12", "commarea":{…COCOM01Y fields…}, "input":{…map input fields…}}`
and response `{"commarea":{…}, "output":{…map output fields…}, "message":"…"}`.
`aid` replaces the attention key (`DFHENTER`, `DFHPF3`, … from `DFHAID`); `commarea` replaces `DFHCOMMAREA` and must be persisted by the service between the two CICS phases (`CDEMO-PGM-ENTER` first call → present screen; `CDEMO-PGM-REENTER` second call → process input).
Transaction id: `CCDL`. Programs reached by `XCTL`: `COMEN01C` (navigation targets are returned in `commarea.toProgram`, the client decides).

## Non-deterministic parts (assert them separately)
- `N1-clock-funzione` at [`app/cbl/COCRDSLC.cbl:430`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COCRDSLC.cbl#L430): `MOVE FUNCTION CURRENT-DATE TO WS-CURDATE-DATA`
- `N1-clock-funzione` at [`app/cbl/COCRDSLC.cbl:437`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COCRDSLC.cbl#L437): `MOVE FUNCTION CURRENT-DATE TO WS-CURDATE-DATA`

## Suggested steps
1. Model the `commarea` and map input/output as Java records (`api` package) using the field tables of the copybooks listed above.
2. Implement the program logic as a Spring service in `application` (one method per COBOL paragraph that is a behavioural unit; keep paragraph names in comments).
3. Persist/restore the conversation state to reproduce the two CICS phases; the first call must not write any data.
4. Access to entities of other contexts goes only through the contracts of those contexts (client interface in `infrastructure`).

## Acceptance criteria
- [ ] `cd contexts/cards && mvn -q -Dtest='Cocrdslc*Test' test` is green and the test class exists.
- [ ] Characterization test(s) compare Java output with the golden fixture/oracle record by record; Fixtures: `contexts/cards/src/test/resources/golden/` (issue {{dep:cards/03}}). If the oracle is missing, the test is committed `@Disabled("oracle missing: <reason>")` and the reason is written in `contexts/cards/README.md` (open point).
- [ ] Every decimal field uses `BigDecimal` with the PIC scale; `rg -n "double|float" contexts/cards/src/main` is empty.
- [ ] Two-phase test: first call (`PGM-ENTER`) does not persist; second call (`PGM-REENTER`) applies the effect; invalid input leaves data untouched.
- [ ] Non-deterministic outputs (timestamps, sequence numbers) are asserted in a separate test method from the deterministic content.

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
- Node `PGM:COCRDSLC` (online, 757 lines, `app/cbl/COCRDSLC.cbl`) in `CTX:cards` (rule `R8`).
- Edge `XCTL`: `PGM:COCRDSLC` -> `PGM:COMEN01C` (`navigation`).
- Edge `XCTL`: `PGM:COCRDLIC` (`cards`) -> `PGM:COCRDSLC`.
- Edge `XCTL`: `PGM:COMEN01C` (`navigation`) -> `PGM:COCRDSLC`.
- Edge `DATA-R`: `PGM:COCRDSLC` -> `ENT:CARDDATA` (owner `cards`).
- Edge `COPY`: `PGM:COCRDSLC` -> `CPY:COCOM01Y` (class `kernel`, line 198).
- Edge `COPY`: `PGM:COCRDSLC` -> `CPY:COCRDSL` (class `private`, line 215).
- Edge `COPY`: `PGM:COCRDSLC` -> `CPY:COTTL01Y` (class `kernel`, line 213).
- Edge `COPY`: `PGM:COCRDSLC` -> `CPY:CSDAT01Y` (class `kernel`, line 218).
- Edge `COPY`: `PGM:COCRDSLC` -> `CPY:CSMSG01Y` (class `kernel`, line 221).
- Edge `COPY`: `PGM:COCRDSLC` -> `CPY:CSMSG02Y` (class `boundary`, line 224).
- Edge `COPY`: `PGM:COCRDSLC` -> `CPY:CSUSR01Y` (class `kernel`, line 227).
- Edge `COPY`: `PGM:COCRDSLC` -> `CPY:CVACT02Y` (class `kernel`, line 234).
- Edge `COPY`: `PGM:COCRDSLC` -> `CPY:CVCRD01Y` (class `boundary`, line 194).
- Edge `COPY`: `PGM:COCRDSLC` -> `CPY:CVCUS01Y` (class `kernel`, line 240).
- Edge `COPY`: `PGM:COCRDSLC` -> `CPY:DFHAID` (class `external-CICS`, line 209).
- Edge `COPY`: `PGM:COCRDSLC` -> `CPY:DFHBMSCA` (class `external-CICS`, line 208).
- Node `TRN:CCDL` -> `PGM:COCRDSLC` (CSD).

## Cut rules applied
Rule ids are those of `docs/bounded-context-method.md` §2.2 (evidence per program in `analysis/partition-report.md`):
- `R8` - Online/batch program without owned-entity writes follows the entity bound to the domain copybooks it uses.
- `R2` - Entity group: entities written by the same online program, which is the only online writer of at least one, belong to the same group (transitive closure).
- `R4` - Owner of an entity = the context of the group that contains it (only entities with an online writer).

## Acceptance (execution compliance)
- **Acceptance command:** `acceptance/run-all.sh --issue cards/05` (from the repository root; the issue is `done` only when it exits 0).
- Execution compliance = the Java system must reproduce, for the same inputs, what the legacy COBOL produced: (a) program output / screens, (b) resulting state of the data entities, (c) MQ messages put on the queues. The oracle is the golden recorded from the legacy program (GnuCOBOL for batch), never a hand-written expectation.
- Oracle class **C - static oracle (online program)**: GnuCOBOL cannot run `EXEC CICS`; until a CICS runtime or recorded 3270 sessions exist, the oracle is the BMS map definition (`CCARD-NEXT-MAPSET`, `LIT-THISMAPSET`; field names, positions, lengths from `app/bms`) and the message texts in the COBOL (method document §6.5).
- Characterization command: `acceptance/run-all.sh --issue cards/05`; expected result: every BMS field of the map(s) exists in the Java response with the same length, the PF-key transitions match the XCTL/RETURN edges above, data state: no entity written (read-only). Behavioural equivalence on recorded screens stays an open point until the CICS oracle exists (see open decisions).

## Acceptance

- Test id: `cards/05` (type `golden-online`, status `blocked-by-D5`)
- Command: `acceptance/run-all.sh --issue cards/05`
- Oracle: `none yet`
- Note: CICS online program: no screen golden yet (EXEC CICS/BMS cannot run under GnuCOBOL); see decision D5.
- Done when the command exits 0 with result `PASS`; `PENDING`/`BLOCKED` results always exit non-zero.

(Snippet generated by `acceptance/tools/build_manifest.py` from `acceptance/issue-links.json`.)

## Required reading
Read these before writing code (paths relative to the repository root):
- `docs/migration-plan.md` - overall plan, target architecture, issue order (rule: every issue is verified by its characterization test, see `acceptance/README.md`).
- `docs/bounded-context-method.md` - §2.2 cut rules; §6.1-6.2 test layers; §6.4 masks.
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
- Create your isolated worktree: `git worktree add ../wt/cards-05 -b agent/cards/05` (one worktree per agent and per issue; never share state between agents).
- Labels: `todo`, `ctx:cards`, `kind:online`. `locked:<contract or table>` labels mean only one open issue may hold that lock at a time.

## Partial skeleton coverage
- A tested skeleton already implements part of this program in `contexts/cards/` (see `SKELETON.md`, section on what remains). The issue stays `todo`: finish the remaining behaviour listed there (tracked retroactively: deviation from method, issues before code, §9.2).

## Dependencies (must be `done` first)
- {{dep:cards/01}} - Bootstrap the `cards` module on the shared core
- {{dep:cards/02}} - Data model for `CARDDATA` (CVACT02Y): table, keys, record mapping
- {{dep:cards/03}} - Golden fixtures for `cards` (generated once from the COBOL)

## Status
Label `todo` (states: `todo` / `in-progress` / `done`; special: `pending-golden`, `blocked`, `close-on-publish`).
