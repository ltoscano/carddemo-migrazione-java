---
key: messaging/03
title: Port `COACCT01` (MQ-triggered CICS program)
labels: todo, ctx:messaging, kind:mq
depends: messaging/01, accounts/02, messaging/02
order: 88
---
# Port `COACCT01` (MQ-triggered CICS program)

## Objective
Port the COBOL MQ-triggered CICS program **`COACCT01`** (declared function: *(no function header found)*) to Java inside the `messaging` bounded context, preserving its observable behaviour.

## Context
- Context: `messaging` — partition rule `R0b`; evidence: see `analysis/bounded-contexts.md`/`analysis/partition-report.md`.
- Source: [`app/app-vsam-mq/cbl/COACCT01.cbl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/app-vsam-mq/cbl/COACCT01.cbl) (601 lines). Type: mq. Transaction: `CDRA`. JCL: —.
- Calls: `MQCLOSE`, `MQGET`, `MQOPEN`, `MQPUT`. Called (CALL) by: nobody. Reached by XCTL from: nobody (entry transaction or batch).
- Cross-context accesses:
- `ACCTDATA` (read) is owned by context `accounts` → use that context's published contract (see its issue {{dep:accounts/02}})

### Data and control operations (with upstream line)
| Operation | Target | Source |
|---|---|---|
| `EXEC CICS READ` | ACCTDAT | [`app/app-vsam-mq/cbl/COACCT01.cbl:396`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/app-vsam-mq/cbl/COACCT01.cbl#L396) |
| `EXEC CICS RETURN` |  | [`app/app-vsam-mq/cbl/COACCT01.cbl:549`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/app-vsam-mq/cbl/COACCT01.cbl#L549) |

### Copybooks used
- `CMQGMOV` — [`app/cpy/CMQGMOV.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CMQGMOV.cpy) (COPY at [`app/app-vsam-mq/cbl/COACCT01.cbl:71`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/app-vsam-mq/cbl/COACCT01.cbl#L71)) — class: private
- `CMQMDV` — [`app/cpy/CMQMDV.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CMQMDV.cpy) (COPY at [`app/app-vsam-mq/cbl/COACCT01.cbl:79`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/app-vsam-mq/cbl/COACCT01.cbl#L79)) — class: private
- `CMQODV` — [`app/cpy/CMQODV.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CMQODV.cpy) (COPY at [`app/app-vsam-mq/cbl/COACCT01.cbl:83`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/app-vsam-mq/cbl/COACCT01.cbl#L83)) — class: private
- `CMQPMOV` — [`app/cpy/CMQPMOV.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CMQPMOV.cpy) (COPY at [`app/app-vsam-mq/cbl/COACCT01.cbl:75`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/app-vsam-mq/cbl/COACCT01.cbl#L75)) — class: private
- `CMQTML` — [`app/cpy/CMQTML.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CMQTML.cpy) (COPY at [`app/app-vsam-mq/cbl/COACCT01.cbl:90`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/app-vsam-mq/cbl/COACCT01.cbl#L90)) — class: private
- `CMQV` — [`app/cpy/CMQV.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CMQV.cpy) (COPY at [`app/app-vsam-mq/cbl/COACCT01.cbl:87`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/app-vsam-mq/cbl/COACCT01.cbl#L87)) — class: private
- `CVACT01Y` — [`app/cpy/CVACT01Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CVACT01Y.cpy) (COPY at [`app/app-vsam-mq/cbl/COACCT01.cbl:171`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/app-vsam-mq/cbl/COACCT01.cbl#L171)) — class: kernel

## Contract
**Messaging contract (explicit "publish event X on queue Y").** The program is started by an MQ trigger (`EXEC CICS RETRIEVE INTO(MQTM)` at [`app/app-vsam-mq/cbl/COACCT01.cbl:191`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/app-vsam-mq/cbl/COACCT01.cbl#L191)), reads request messages, and publishes one reply message per request.
- Queues with literal names: `CARD.DEMO.REPLY.ACCT` as `REPLY-QUEUE-NAME` ([`app/app-vsam-mq/cbl/COACCT01.cbl:198`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/app-vsam-mq/cbl/COACCT01.cbl#L198)); `CARD.DEMO.ERROR` as `ERROR-QUEUE-NAME` ([`app/app-vsam-mq/cbl/COACCT01.cbl:294`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/app-vsam-mq/cbl/COACCT01.cbl#L294)).
- Syncpoint: `EXEC CICS SYNCPOINT` at [`app/app-vsam-mq/cbl/COACCT01.cbl:326`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/app-vsam-mq/cbl/COACCT01.cbl#L326); GET wait interval: 5000 ms ([`app/app-vsam-mq/cbl/COACCT01.cbl:337`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/app-vsam-mq/cbl/COACCT01.cbl#L337)).
- Java contract: JMS destination `cdra.request` (consumed), `cdra.reply` (published), `cdra.error` (published on failure); message bodies keep the legacy layouts below; legacy MQMD fields map to JMS headers (`JMSCorrelationID`, `JMSReplyTo`, `JMSDeliveryMode`, `JMSExpiration`) — see `docs/mq-analysis.md` §5.
`REQUEST-MSG-COPY` (message/working layout):
`WS-FUNC` X(04), `WS-KEY` 9(11), `WS-FILLER` X(985)

`WS-ACCT-RESPONSE` (message/working layout):
`WS-ACCT-LBL` X(13), `WS-ACCT-ID` 9(11), `WS-STATUS-LBL` X(17), `WS-ACCT-ACTIVE-STATUS` X(01), `WS-CURR-BAL-LBL` X(10), `WS-ACCT-CURR-BAL` S9(10)V99, `WS-CRDT-LMT-LBL` X(15), `WS-ACCT-CREDIT-LIMIT` S9(10)V99, `WS-CASH-LIMIT-LBL` X(13), `WS-ACCT-CASH-CREDIT-LIMIT` S9(10)V99, `WS-OPEN-DATE-LBL` X(12), `WS-ACCT-OPEN-DATE` X(10), `WS-EXPR-DATE-LBL` X(12), `WS-ACCT-EXPIRAION-DATE` X(10), `WS-REISSUE-DT-LBL` X(12), `WS-ACCT-REISSUE-DATE` X(10), `WS-CURR-CYC-CREDIT-LBL` X(13), `WS-ACCT-CURR-CYC-CREDIT` S9(10)V99, `WS-CURR-CYC-DEBIT-LBL` X(12), `WS-ACCT-CURR-CYC-DEBIT` S9(10)V99, `WS-ACCT-GRP-LBL` X(11), `WS-ACCT-GROUP-ID` X(10)

`WS-DATE-TIME` (message/working layout):
`WS-ABS-TIME` S9(15), `WS-MMDDYYYY` X(10), `WS-TIME` X(8)


## MQ operations (static facts from the scanner)
- API calls: `MQOPEN` [`app/app-vsam-mq/cbl/COACCT01.cbl:233`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/app-vsam-mq/cbl/COACCT01.cbl#L233), `MQOPEN` [`app/app-vsam-mq/cbl/COACCT01.cbl:267`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/app-vsam-mq/cbl/COACCT01.cbl#L267), `MQOPEN` [`app/app-vsam-mq/cbl/COACCT01.cbl:302`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/app-vsam-mq/cbl/COACCT01.cbl#L302), `MQGET` [`app/app-vsam-mq/cbl/COACCT01.cbl:352`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/app-vsam-mq/cbl/COACCT01.cbl#L352), `MQPUT` [`app/app-vsam-mq/cbl/COACCT01.cbl:479`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/app-vsam-mq/cbl/COACCT01.cbl#L479), `MQPUT` [`app/app-vsam-mq/cbl/COACCT01.cbl:516`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/app-vsam-mq/cbl/COACCT01.cbl#L516), `MQCLOSE` [`app/app-vsam-mq/cbl/COACCT01.cbl:557`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/app-vsam-mq/cbl/COACCT01.cbl#L557), `MQCLOSE` [`app/app-vsam-mq/cbl/COACCT01.cbl:579`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/app-vsam-mq/cbl/COACCT01.cbl#L579), `MQCLOSE` [`app/app-vsam-mq/cbl/COACCT01.cbl:602`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/app-vsam-mq/cbl/COACCT01.cbl#L602)
- Option flags:
  - `MQ-OPTIONS` [`app/app-vsam-mq/cbl/COACCT01.cbl:229`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/app-vsam-mq/cbl/COACCT01.cbl#L229): MQOO-INPUT-SHARED, MQOO-SAVE-ALL-CONTEXT, MQOO-FAIL-IF-QUIESCING
  - `MQ-OPTIONS` [`app/app-vsam-mq/cbl/COACCT01.cbl:263`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/app-vsam-mq/cbl/COACCT01.cbl#L263): MQOO-OUTPUT, MQOO-PASS-ALL-CONTEXT, MQOO-FAIL-IF-QUIESCING
  - `MQ-OPTIONS` [`app/app-vsam-mq/cbl/COACCT01.cbl:298`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/app-vsam-mq/cbl/COACCT01.cbl#L298): MQOO-OUTPUT, MQOO-PASS-ALL-CONTEXT, MQOO-FAIL-IF-QUIESCING
  - `MQGMO-OPTIONS` [`app/app-vsam-mq/cbl/COACCT01.cbl:347`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/app-vsam-mq/cbl/COACCT01.cbl#L347): MQGMO-SYNCPOINT, MQGMO-FAIL-IF-QUIESCING, MQGMO-CONVERT, MQGMO-WAIT
  - `MQPMO-OPTIONS` [`app/app-vsam-mq/cbl/COACCT01.cbl:475`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/app-vsam-mq/cbl/COACCT01.cbl#L475): MQPMO-SYNCPOINT, MQPMO-DEFAULT-CONTEXT, MQPMO-FAIL-IF-QUIESCING
  - `MQPMO-OPTIONS` [`app/app-vsam-mq/cbl/COACCT01.cbl:512`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/app-vsam-mq/cbl/COACCT01.cbl#L512): MQPMO-SYNCPOINT, MQPMO-DEFAULT-CONTEXT, MQPMO-FAIL-IF-QUIESCING
- Findings on queues, formats, syncpoint/commit behaviour and risks for this program: see `docs/mq-analysis.md` (sections 2-5). Java target: Spring JMS over ActiveMQ Artemis (Docker Compose); transactional coupling with PostgreSQL via JTA/XA or transactional outbox (open decision).

## Non-deterministic parts (assert them separately)
- none detected by `analysis/nondeterminism.raw.tsv` for this program

## Known inconsistencies touching this program
See `docs/inconsistencies.md` for the full entries (evidence, risk, proposed Java solution):
- INC-MQ-01 — Different MQ transactional semantics between the two modules
- INC-MQ-06 — Different numeric formats in reply messages
- INC-MQ-07 — MSGID and CORRELID copied differently
- INC-MQ-08 — CODATE01/COACCT01 ignore MQMD-REPLYTOQ; COPAUA0C uses it
- INC-MQ-09 — Different error channel: application MQ queue versus CICS TD queue
- INC-MQ-13 — IBM CMQ* copybooks are included but not present in the repository
- INC-DOC-01 — app-vsam-mq README: queue names differ from the code
- INC-DOC-02 — app-vsam-mq README: message format differs from the code
- INC-DOC-03 — Module `app-transaction-type-db2-mq` does not exist; module labels in the README differ from the directories
- INC-DOC-07 — Copied CSD description: COACCT01 and CODATE01 described as 'LIST CARDS'

## Suggested steps
1. Implement a JMS listener (transacted session) for the request destination and a publisher for reply/error destinations as in the contract above.
2. Port the request parsing and the reply formatting field by field using the layouts above (including overpunch/implicit decimals of the DISPLAY fields).
3. Keep one unit of work per message: receive + reply (+ error reply) commit together, as the CICS `SYNCPOINT` does.
4. Reproduce the error paths (error queue message text) and document every intentional difference (no backout queue exists in the legacy).

## Acceptance criteria
- [ ] `cd contexts/messaging && mvn -q -Dtest='Coacct01*Test' test` is green and the test class exists.
- [ ] Characterization test(s) compare Java output with the golden fixture/oracle record by record; Fixtures: `contexts/messaging/src/test/resources/golden/` (issue {{dep:messaging/02}}). If the oracle is missing, the test is committed `@Disabled("oracle missing: <reason>")` and the reason is written in `contexts/messaging/README.md` (open point).
- [ ] Every decimal field uses `BigDecimal` with the PIC scale; `rg -n "double|float" contexts/messaging/src/main` is empty.
- [ ] Request/reply test: for every request shape accepted by the COBOL the reply bytes/text equal the oracle; an invalid request produces the legacy error message on the error destination.
- [ ] Non-deterministic outputs (timestamps, sequence numbers) are asserted in a separate test method from the deterministic content.

### How to work on this issue (self-contained)
- Repository: `ltoscano/carddemo-migrazione-java`. Java module of this context: `contexts/messaging/` (Maven, Java 21, Spring Boot 3.5.16). Run all commands from that directory unless stated otherwise.
- Upstream legacy source is **not** vendored here. Obtain it with: `git clone https://github.com/aws-samples/aws-mainframe-modernization-carddemo.git upstream && git -C upstream checkout 59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e` (Apache-2.0). All `path:line` references below are relative to that checkout and are linked to the exact commit.
- Analysis tooling (read-only, deterministic): `tools/legacy-analysis/` (README there). Pre-computed outputs: `analysis/` (`deps.json`, `partition.json`, `test-groups.json`, `nondeterminism.json`).
- Rules for every issue: amounts are `BigDecimal` (never `double`/`float`); keep the COBOL behaviour, do not invent idempotency or validations; stay inside the files named in this issue; if the COBOL contradicts a contract written here, stop and comment on the issue instead of guessing.
- Status label: this issue carries `todo`. Replace it with `in-progress` when you start and `done` when all acceptance criteria pass.

## Bounded context reference
- Context: `messaging` (anchor entity `messaging`), definition file [`contexts/messaging/context.yaml`](../context.yaml)
- Context hash (sha256 of `messaging` in `analysis/partition.json`, canonical JSON, reproduce with `python3 scripts/context_hash.py messaging`): `fd2c8fc474c23c3bcd3e8e33dd596fa7bcb281a700ac6286c6f80c5a62d3e1a1`
- `analysis/partition.json` sha256 `54b42fa669bbccc1c49a14fd2512dc87a91c28360e19d9303a4a2971ef70cb47`; `analysis/deps.json` sha256 `2ae1832e0fb86ebc6bd44deaccf61e76027ec347ba6ad1761812f17b8348f946`; `analysis/test-groups.json` sha256 `1de48d339f225374ffe8fe2f503472ecb74f8e916fd16c0b29f59e23771424f0`
- Owned entities: none; programs in the context: `COACCT01`, `CODATE01`.

## Dependency-graph nodes and edges
Node ids: `CTX:` context, `PGM:` program, `ENT:` data entity, `CPY:` copybook, `TRN:` CICS transaction, `JOB:` JCL job/step. Edge kinds follow the method document (`CALL`, `XCTL`, `LINK`, `DATA-R`, `DATA-W`, `COPY`, `EXEC`). Source: `analysis/deps.json`, `analysis/partition.json`.
- Node `PGM:COACCT01` (online, 601 lines, `app/app-vsam-mq/cbl/COACCT01.cbl`) in `CTX:messaging` (rule `R0b`).
- Edge `CALL`: `PGM:COACCT01` -> `PGM:MQCLOSE` (`external`, line 557).
- Edge `CALL`: `PGM:COACCT01` -> `PGM:MQGET` (`external`, line 352).
- Edge `CALL`: `PGM:COACCT01` -> `PGM:MQOPEN` (`external`, line 233).
- Edge `CALL`: `PGM:COACCT01` -> `PGM:MQPUT` (`external`, line 479).
- Edge `DATA-R`: `PGM:COACCT01` -> `ENT:ACCTDATA` (owner `accounts`; **cross-context**).
  - evidence `DATA-R` messaging->ACCTDATA: `app/app-vsam-mq/cbl/COACCT01.cbl:396`
- Edge `COPY`: `PGM:COACCT01` -> `CPY:CMQGMOV` (class `private`, line 71).
- Edge `COPY`: `PGM:COACCT01` -> `CPY:CMQMDV` (class `private`, line 79).
- Edge `COPY`: `PGM:COACCT01` -> `CPY:CMQODV` (class `private`, line 83).
- Edge `COPY`: `PGM:COACCT01` -> `CPY:CMQPMOV` (class `private`, line 75).
- Edge `COPY`: `PGM:COACCT01` -> `CPY:CMQTML` (class `private`, line 90).
- Edge `COPY`: `PGM:COACCT01` -> `CPY:CMQV` (class `private`, line 87).
- Edge `COPY`: `PGM:COACCT01` -> `CPY:CVACT01Y` (class `kernel`, line 171).
- Node `TRN:CDRA` -> `PGM:COACCT01` (CSD).
- MQ API calls: `MQCLOSE`, `MQGET`, `MQOPEN`, `MQPUT` (see `docs/mq-analysis.md`).

## Cut rules applied
Rule ids are those of `docs/bounded-context-method.md` §2.2 (evidence per program in `analysis/partition-report.md`):
- `R0b` - Messaging promotion: programs calling the MQ API form the autonomous messaging context.
- `R14` - Cross-context read: edge DATA-R.

## Acceptance (execution compliance)
- **Acceptance command:** `acceptance/run-all.sh --issue messaging/03` (from the repository root; the issue is `done` only when it exits 0).
- Execution compliance = the Java system must reproduce, for the same inputs, what the legacy COBOL produced: (a) program output / screens, (b) resulting state of the data entities, (c) MQ messages put on the queues. The oracle is the golden recorded from the legacy program (GnuCOBOL for batch), never a hand-written expectation.
- Oracle class **C - static oracle (online program)**: GnuCOBOL cannot run `EXEC CICS`; until a CICS runtime or recorded 3270 sessions exist, the oracle is the BMS map definition (no map; field names, positions, lengths from `app/bms`) and the message texts in the COBOL (method document §6.5).
- Characterization command: `acceptance/run-all.sh --issue messaging/03`; expected result: every BMS field of the map(s) exists in the Java response with the same length, the PF-key transitions match the XCTL/RETURN edges above, data state: no entity written (read-only). Behavioural equivalence on recorded screens stays an open point until the CICS oracle exists (see open decisions).

## Acceptance

- Test id: `messaging/03` (type `golden-mq`, status `ready`)
- Command: `acceptance/run-all.sh --issue messaging/03`
- Oracle: `acceptance/golden/COACCT01/manifest.json` (golden version `a7c1e374d8dd`)
- Compares: stdout, return_code, mq
- Decisions: D2, D3, D7 (see docs/open-decisions.md)
- Done when the command exits 0 with result `PASS`; `PENDING`/`BLOCKED` results always exit non-zero.

(Snippet generated by `acceptance/tools/build_manifest.py` from `acceptance/issue-links.json`.)

## Required reading
Read these before writing code (paths relative to the repository root):
- `docs/migration-plan.md` - overall plan, target architecture, issue order (rule: every issue is verified by its characterization test, see `acceptance/README.md`).
- `docs/bounded-context-method.md` - §2.2 cut rules; §6.1-6.2 test layers; §6.4 masks.
- `contexts/messaging/context.yaml` and `contexts/messaging/README.md` - this context's definition and minimal contract.
- `docs/inconsistencies.md` - register of legacy inconsistencies (do not replicate silently): INC-MQ-01 — Different MQ transactional semantics between the two modules; INC-MQ-06 — Different numeric formats in reply messages; INC-MQ-07 — MSGID and CORRELID copied differently; INC-MQ-08 — CODATE01/COACCT01 ignore MQMD-REPLYTOQ; COPAUA0C uses it; INC-MQ-09 — Different error channel: application MQ queue versus CICS TD queue; INC-MQ-13 — IBM CMQ* copybooks are included but not present in the repository; INC-DOC-01 — app-vsam-mq README: queue names differ from the code; INC-DOC-02 — app-vsam-mq README: message format differs from the code; INC-DOC-03 — Module `app-transaction-type-db2-mq` does not exist; module labels in the README differ from the directories; INC-DOC-07 — Copied CSD description: COACCT01 and CODATE01 described as 'LIST CARDS'; INC-MQ-02 — COPAUA0C: 'approved' reply sent before the IMS write, without a coordinated syncpoint; INC-MQ-03 — COPAUA0C: GET without syncpoint; request lost if the task fails and no reply on critical error.
- `docs/open-decisions.md` - decisions D1-D18 (see next section).
- `acceptance/README.md` - how the acceptance apparatus (execution compliance) works.
- `docs/mq-analysis.md` - static analysis of the MQ modules (queues, syncpoint semantics, risks); mandatory for this issue.

## Open decisions
Decisions recorded in `docs/open-decisions.md`. All of them are decided; those marked **relevant** change how this issue is implemented and must be respected. Where a decision is not yet applied to `analysis/partition.json` (D1/R16, D6), follow the official partition and the contract stated in the decision, and comment on the issue if they conflict.
- **D2** XA versus transactional outbox versus hybrid (point 10) - **relevant** (see `docs/open-decisions.md#d2` and the ADR in `docs/decisions/`)
- **D5** CICS screens: characterization and parity rewrite in Java + Angular (point 11) - **relevant** (see `docs/open-decisions.md#d5` and the ADR in `docs/decisions/`)
- **D3** MQ input queue name absent from the repo (point 9) - **relevant** (see `docs/open-decisions.md#d3` and the ADR in `docs/decisions/`)
- **D7** `S9(10)V99` overpunch and message code page (point 17, signs part) - **relevant** (see `docs/open-decisions.md#d7` and the ADR in `docs/decisions/`)
- **D13** COPAUA0C out of scope (point 8) - **relevant** (see `docs/open-decisions.md#d13` and the ADR in `docs/decisions/`)
- **D16** REST and event names derived from a template (point 15) - **relevant** (see `docs/open-decisions.md#d16` and the ADR in `docs/decisions/`)
- Other decisions (not flagged for this issue): D1, D4, D6, D8, D9, D10, D11, D12, D14, D15, D17, D18.

## Worktree and labels
- Create your isolated worktree: `git worktree add ../wt/messaging-03 -b agent/messaging/03` (one worktree per agent and per issue; never share state between agents).
- Labels: `todo`, `ctx:messaging`, `kind:mq`. `locked:<contract or table>` labels mean only one open issue may hold that lock at a time.

## Partial skeleton coverage
- A tested skeleton already implements part of this program in `contexts/messaging/` (see `SKELETON.md`, section on what remains). The issue stays `todo`: finish the remaining behaviour listed there (tracked retroactively: deviation from method, issues before code, §9.2).

## Dependencies (must be `done` first)
- {{dep:messaging/01}} - Bootstrap the `messaging` module on the shared core
- {{dep:accounts/02}} - Data model for `ACCTDATA` (CVACT01Y): table, keys, record mapping
- {{dep:messaging/02}} - Golden fixtures for `messaging` (generated once from the COBOL)

## Status
Label `todo` (states: `todo` / `in-progress` / `done`; special: `pending-golden`, `blocked`, `close-on-publish`).
