# messaging - bounded context "messaging" (Spring Boot 3.5.16, Spring JMS, Artemis, JTA/XA with Narayana)

Separate context by rule **R0b** (programs that call the MQ API in the `app-vsam-mq` module): **COACCT01** (transaction CDRA) and **CODATE01** (CDRD). Sources: `app/app-vsam-mq/cbl/`. MQ facts cross-checked with `docs/mq-analysis.md` (no `.mqsc`/trigger/backout file in the repo; the module README is inconsistent with the code, §6 of the report).

## MQ contract (from `analysis/partition-report.md`, section "Messaging contract")
| Element | Value | Evidence |
|---|---|---|
| Input queue | not in the code: name from the trigger message (`EXEC CICS RETRIEVE INTO(MQTM)` -> `MQTM-QNAME`). Only the README: `CARDDEMO.REQUEST.QUEUE` (inconsistent with the code) | COACCT01.cbl:191, CODATE01.cbl:140; mq-analysis.md §6 |
| Reply COACCT01 / CODATE01 | `CARD.DEMO.REPLY.ACCT` / `CARD.DEMO.REPLY.DATE` (constants) | COACCT01.cbl:198, CODATE01.cbl:147 |
| Errors | `CARD.DEMO.ERROR` (application queue, not a DLQ) | COACCT01.cbl:294, CODATE01.cbl:243 |
| Request | `REQUEST-MSG-COPY` 1000 bytes: `WS-FUNC X(04)`, `WS-KEY 9(11)`, `WS-FILLER X(985)`; COACCT01 replies if `WS-FUNC='INQA'` and `WS-KEY>0` | COACCT01.cbl:110-113, :393 |
| Account reply | `WS-ACCT-RESPONSE` (labels + values; amounts `S9(10)V99`), padded to 1000; `CURR-CYC-CREDIT/DEBIT` not populated (stay 0) | COACCT01.cbl:131-169, MOVE :402-421 |
| Date reply | `'SYSTEM DATE : ' mm-dd-yyyy 'SYSTEM TIME : ' hh:mm:ss` | CODATE01.cbl (paragraph 4000) |
| Missing account / invalid request | text `INVALID REQUEST PARAMETERS ACCT ID : <key>` (+ `FUNCTION : <func>`) on the reply queue | COACCT01.cbl:~415-440 |
| MQ options | GET: `MQGMO-SYNCPOINT + MQGMO-CONVERT + MQGMO-WAIT`, wait 5000 ms; PUT: `MQPMO-SYNCPOINT + MQPMO-DEFAULT-CONTEXT`; `EXEC CICS SYNCPOINT` | COACCT01.cbl:347,337,475,326 |
| Data | ACCTDAT read, **never written** (consumes ACCTDATA of the accounts context) | partition.json `contracts.messaging` |
| Backout / poison | not handled | mq-analysis.md §3 |

## IMPORTANT: the XA test is a TARGET PATTERN, not an equivalence with the legacy
In `app-vsam-mq` **there is no UPDATE to tie to the PUT** (COACCT01/CODATE01 only read; the PUT is the reply). The test `XaAtomicityTargetPatternTest` therefore verifies a *target* pattern ("GET request + INSERT on PostgreSQL + PUT reply = one XA transaction"), applicable for example to a modernized COPAUA0C (reply + authorization update, today not atomic because of `NO-SYNCPOINT` and the reply being sent before the IMS write: mq-analysis.md). The equivalent legacy here is limited to GET/PUT in SYNCPOINT, reproduced by the transactional listener; the table `processed_request` is an addition of the target pattern.

## Structure
```
pom.xml                  Boot 3.5.16, starter-artemis, starter-jdbc, dev.snowdrop:narayana-spring-boot-starter:3.5.0, postgresql
docker-compose.yml       apache/activemq-artemis:2.44.0 + postgres:17 (max_prepared_transactions=20)   [EXECUTED unchanged on 2026-11-28 12:18-12:20: see "Test outcome"]
scripts/start-local-infra.sh | stop-local-infra.sh   alternative without Docker (EXECUTED): PostgreSQL 17 (apt) + Artemis 2.44.0 (Apache tarball) ; the tools directory is `$TOOLS` (default `$HOME/messaging-tools`, else `/workspace/messaging-tools`)
src/main/java/dev/migration/messaging/
  contract/        RequestMessage, AccountReply, DateReply, InvalidRequestReply, ErrorMessage (layouts from the COBOL sources)
  application/     AccountInquiryHandler, port/AccountReadPort, ProcessedRequestLog (target pattern)
  infrastructure/  AccountRequestListener (COACCT01), DateRequestListener (CODATE01), XaConfig, Jdbc* adapter (STUB read-model), FailureInjector (tests only)
src/main/resources/{application.yml,schema.sql}
src/test/java/.../ContractTest (unit), XaAtomicityTargetPatternTest (real XA integration), XaInfra
```

## JTA/XA: verified choice
- **Spring Boot 3.0 removed its own support for Atomikos** (Migration Guide 3.0, "Removed Support": Apache ActiveMQ [the embedded broker], Atomikos, EhCache 2, Hazelcast 3; verified on 2026-11-28). Atomikos now publishes its own starter (`com.atomikos:transactions-spring-boot3-starter`): an alternative not tried here. Narayana was chosen.
- Spring Boot has no JTA starter of its own for Boot 3; the community starter **`dev.snowdrop:narayana-spring-boot-starter`** is used (verified on Maven Central on 2026-11-28: series 3.5.0 built on Spring Boot 3.5.5 + Narayana 7.2.2.Final; 4.x for Boot 4; the old groupId `me.snowdrop` stops at Boot 2.4). In the pom: `3.5.0` with Boot parent 3.5.16.
- Boot auto-configures `JtaTransactionManager`, `ActiveMQXAConnectionFactory` (Artemis) and `PGXADataSource` (`spring.datasource.xa.*`) wrapped for enlistment and recovery; `XaConfig` connects the listener container to the JTA TM.
- PostgreSQL requires `max_prepared_transactions > 0` (default 0): set in compose and in the script.

## Test outcome (REALLY EXECUTED, see "How to repeat")
- `mvn test`: 9 tests, 0 failures (6 unit tests on the layouts + 3 XA tests with real Artemis 2.44.0 and PostgreSQL 17, without Docker).
- `commitPublishesReplyAndWritesRow`: reply received (correlation id preserved) and 1 row in `processed_request`.
- `rollbackAfterDbWrite...` (exception after the INSERT) and `rollbackAfterSend...` (exception after the PUT): 0 rows, 0 visible replies, request still in the queue (GET rolled back).
- **Negative control**: with `-Dmessaging.xa.enabled=false` (local JMS session only, DB not coordinated) the 2 rollback tests FAIL (row written or reply published): the test really distinguishes XA from non-XA.
- **`docker-compose.yml` EXECUTED unchanged on 2026-11-28 (12:18-12:20 Europe/Rome)**: containers `postgres:17` (17.12, digest 97fb5337…) and `apache/activemq-artemis:2.44.0` (digest 0305c26f…). With XA on: 9/9 tests pass. With XA off: the 2 rollback tests fail (3 and 7 leftover rows).
- NOT verified: recovery after a crash between prepare and commit, XA throughput/latency, broker with persistence/HA.

## Alternative without XA (open decision D2): transactional outbox + idempotent consumer
| | XA (Narayana) | Outbox + idempotent consumer |
|---|---|---|
| DB+message atomicity | 2PC: a single transaction | local DB: business row + outbox row; a relay publishes at-least-once |
| Pros | simple semantics, no logical duplicates, code almost identical to the MQ syncpoint | no 2PC (less latency, no `max_prepared_transactions`, no XA recovery), more portable (broker without XA) |
| Cons | XA recovery to operate (transaction log, in-doubt), PG with prepared transactions, lower throughput, longer locks, community starter | duplicate delivery possible: idempotency needed (key = message/correlation id), relay/CDC to manage, publication delay |
| When | few critical low-volume flows where the same semantics as SYNCPOINT is wanted | high volumes, several services, managed broker without XA |
The choice is not made: it depends on volumes and on the target broker (open point no. 4).

## Open points (messaging)
1. Name of the real input queue: not in the repo (trigger + `MQTM-QNAME`); inconsistent README (`CARDDEMO.REQUEST.QUEUE`, `CARDREQ/CARDRES`, format `ACCT`+`REQUEST-ID`). The CODATE01 listener is off until `messaging.queues.date-input` is configured.
2. XA pattern = target, not legacy (see above); whether an UPDATE to tie to the PUT exists must be decided in the context that owns it (e.g. authorization, outside the perimeter).
3. Sign overpunch of the `S9(10)V99` amounts in the text reply and codepage conversion (`MQGMO-CONVERT`, `MQCCSI-Q-MGR`) not verified: needs a real message; negatives are rejected.
4. XA vs outbox: open decision (table above).
5. `MQMD-MSGID` of the reply (= request msgid in COBOL) cannot be set through standard JMS; only the correlation id is preserved.
6. No backout/dead-letter in the legacy: with Artemis, poison messages go to the DLQ after `max-delivery-attempts` (broker default 10): behaviour to be defined.
7. Account read: `AccountReadPort` is a stub on a local read-model; the real source is the accounts context.

## How to repeat
```
cd contexts/messaging
# 0) prerequisites: Java 21, Maven 3.9, postgresql (apt), Artemis 2.44.0 in a local tools folder (curl command in the script)
# 1) infrastructure WITHOUT Docker (executed)
scripts/start-local-infra.sh
# 1b) alternative with Docker (executed unchanged on 2026-11-28, same results): docker compose up -d     # then the same tests
# 2) tests (unit + real XA)
mvn test
# 3) negative control: without XA the rollback tests must FAIL
mvn test -Dtest=XaAtomicityTargetPatternTest -DargLine="-Dmessaging.xa.enabled=false"
# 4) stop
scripts/stop-local-infra.sh
# contract: section "Messaging contract" of analysis/partition-report.md (regenerated by tools/legacy-analysis)
# message layouts: python3 -c "import json;d=json.load(open('analysis/deps.json'));print(d['programs']['COACCT01']['layouts'])"
```
If Artemis (61616) or PostgreSQL (5433) are not reachable, the XA tests are **skipped** (`@EnabledIf`), not simulated.
