# Register of inconsistencies in the CardDemo legacy code (with Java solution)

- **Repository analysed:** the upstream clone (aws-samples/aws-mainframe-modernization-carddemo), commit `59cc6c2` (read-only: `git status --short` = 0 lines before and after)
- **Evidence and scripts:** `analysis/inconsistency-evidence/` (regenerate with `bash run.sh`)
- **Sources used:** sources of the clone, `docs/mq-analysis.md` (re-verified line by line with `rg`/`sed`), `docs/migration-plan.md` (context), `analysis/` (read only; the data used here are recomputed with dedicated scripts)
- **Type of analysis:** static; no COBOL program and no job was executed. Line numbers = physical line of the file (not the COBOL sequence column).
- **Total entries:** 44 verified + 9 open points.

## Severity criteria (deterministic)

The first rule that applies is assigned, in this order:

1. **High** — there is a reachable path, with ordinary faults or inputs, in which the legacy loses or corrupts data, or produces a financial result inconsistent with the persistent state.
2. **Medium** — divergent behaviour between equivalent components; missing dependency or definition that blocks build, execution or characterization tests; data risk only with boundary values.
3. **Low** — documentation, comments, naming, duplication or dead code only, with no runtime effect.

Evidence is considered **verified** only if it is cited with `file:line` and the command that produces it is in `run.sh`. Everything else is in *Open points*.

## Summary table

| ID | Severity | Category | Title |
|---|---|---|---|
| INC-MQ-01 | Medium | MQ | Different MQ transactional semantics between the two modules |
| INC-MQ-02 | High | MQ | COPAUA0C: 'approved' reply sent before the IMS write, without a coordinated syncpoint |
| INC-MQ-03 | High | MQ | COPAUA0C: GET without syncpoint; request lost if the task fails and no reply on critical error |
| INC-MQ-04 | Medium | MQ | No backout queue, no retry count, no poison message handling |
| INC-MQ-05 | Medium | MQ | COPAUA0C: CSV parsing without validation or ON OVERFLOW |
| INC-MQ-06 | Medium | MQ | Different numeric formats in reply messages |
| INC-MQ-07 | Medium | MQ | MSGID and CORRELID copied differently |
| INC-MQ-08 | Medium | MQ | CODATE01/COACCT01 ignore MQMD-REPLYTOQ; COPAUA0C uses it |
| INC-MQ-09 | Medium | MQ | Different error channel: application MQ queue versus CICS TD queue |
| INC-MQ-10 | Low | MQ | COPAUA0C classifies an MQ error as ERR-CICS |
| INC-MQ-11 | Medium | MQ | Real queue, trigger and connection definitions are missing from the repository |
| INC-MQ-12 | Medium | MQ | Client that sends the requests is not in the repository |
| INC-MQ-13 | Medium | MQ | IBM CMQ* copybooks are included but not present in the repository |
| INC-MQ-14 | Low | MQ | Program IMSMQPGM cited by a sample JCL and absent |
| INC-DOC-01 | Low | Documentation | app-vsam-mq README: queue names differ from the code |
| INC-DOC-02 | Low | Documentation | app-vsam-mq README: message format differs from the code |
| INC-DOC-03 | Low | Documentation | Module `app-transaction-type-db2-mq` does not exist; module labels in the README differ from the directories |
| INC-DOC-04 | Low | Documentation | README says IEFBR14 for CLOSEFIL/OPENFIL, the JCL run SDSF |
| INC-DOC-05 | Low | Documentation | Inconsistent comments in the menu copybooks |
| INC-DOC-06 | Low | Documentation | Twenty JCL not cited in the README |
| INC-DOC-07 | Low | Documentation | Copied CSD description: COACCT01 and CODATE01 described as 'LIST CARDS' |
| INC-DOC-08 | Low | Documentation | README: the base admin menu (COADM01C) is labelled as an optional Db2 module |
| INC-DEP-01 | Medium | Dependencies/Build | CBTRN01C has no JCL and no callers |
| INC-DEP-02 | Medium | Dependencies/Build | CBIMPORT.jcl does not define the DD CARDOUT used by the program |
| INC-DEP-03 | Medium | Dependencies/Build | COCRDSEC and transaction CDV1 defined in the CSD but without source |
| INC-DEP-04 | Medium | Dependencies/Build | Duplicate step names in two JCL |
| INC-DEP-05 | Medium | Dependencies/Build | DEFCUST.jcl: dataset and key differ from CUSTFILE.jcl |
| INC-DEP-06 | Medium | Dependencies/Build | TRANREPT.prc: declares `REPROC` as REPROC.prc and runs PROC=REPROC |
| INC-DEP-07 | Low | Dependencies/Build | Vendor copybooks (DFHAID, DFHBMSCA, SQLCA) not in the repo |
| INC-DEP-08 | Medium | Dependencies/Build | The admin menu performs XCTL to optional programs without an installation check |
| INC-DEP-09 | Low | Dependencies/Build | Menu tables: OCCURS larger than the number of entries |
| INC-DEP-10 | Low | Dependencies/Build | CSD: same TRANSID on multiple DEFINE PROGRAM |
| INC-LAY-01 | Medium | Layout/PIC | CDEMO-CARD-NUM numeric 9(16) while the card number is alphanumeric X(16) |
| INC-LAY-02 | Medium | Layout/PIC | COPAUA0C: amounts with 10 integer digits moved into 9-digit fields without ON SIZE ERROR |
| INC-LAY-03 | Medium | Layout/PIC | COTRN02C: amount with 9 integer digits displayed in an 8-digit field |
| INC-LAY-04 | Low | Layout/PIC | Export record: same fields in COMP/COMP-3, in DISPLAY in the master |
| INC-DAT-01 | Low | Data/Fixtures | Duplicate EBCDIC dataset, not referenced |
| INC-DAT-02 | Medium | Data/Fixtures | Non-uniform ASCII fixtures: cardxref without filler and CRLF lines in three files |
| INC-NAM-01 | Low | Naming/Duplicates | WS-PGMNAME 'IMSUNLOD' differs from the PROGRAM-ID in three programs |
| INC-NAM-02 | Low | Naming/Duplicates | Naming prefixes not respected |
| INC-NAM-03 | Low | Naming/Duplicates | Typo EXPIRAION in field names |
| INC-NAM-04 | Low | Naming/Duplicates | Two copybooks define CUSTOMER-RECORD (CUSTREC and CVCUS01Y) |
| INC-NAM-05 | Low | Naming/Duplicates | Same VSAM files with different DD names across programs |
| INC-NAM-06 | Low | Naming/Duplicates | Copybook UNUSED1Y never included and duplicate of CSUSR01Y |

### Conteggi

| Severity | Entries |
|---|---|
| High | 2 |
| Medium | 21 |
| Low | 21 |
| **Total** | **44** |

| Category | High | Medium | Low | Total |
|---|---|---|---|---|
| MQ | 2 | 10 | 2 | 14 |
| Documentation | 0 | 0 | 8 | 8 |
| Dependencies/Build | 0 | 7 | 3 | 10 |
| Layout/PIC | 0 | 3 | 1 | 4 |
| Data/Fixtures | 0 | 1 | 1 | 2 |
| Naming/Duplicates | 0 | 0 | 6 | 6 |

## Entries

Fixed format: ID · severity · category · description · evidence (`file:line`) · command · migration risk · Java solution · acceptance test. Source paths are relative to the upstream clone (aws-samples/aws-mainframe-modernization-carddemo); `COPAUA0C`, `CODATE01`, `COACCT01` without a prefix are in the folders `app/app-authorization-ims-db2-mq/cbl` and `app/app-vsam-mq/cbl`. The commands `python3 ...`/`bash ...` are run from `analysis/inconsistency-evidence/`.

### INC-MQ-01 — Different MQ transactional semantics between the two modules

- **Severity:** Medium  
- **Category:** MQ
- **Description:** app-vsam-mq (CODATE01, COACCT01) performs GET and PUT under SYNCPOINT (same CICS unit of work); app-authorization-ims-db2-mq (COPAUA0C) performs GET and PUT1 with NO-SYNCPOINT (outside the unit of work).
- **Evidence:**
  - app/app-vsam-mq/cbl/CODATE01.cbl:296 — `COMPUTE MQGMO-OPTIONS = MQGMO-SYNCPOINT`
  - app/app-vsam-mq/cbl/CODATE01.cbl:379 — `COMPUTE MQPMO-OPTIONS = MQPMO-SYNCPOINT`
  - app/app-vsam-mq/cbl/COACCT01.cbl:347 and :475 — idem
  - app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:389 — `MQGMO-NO-SYNCPOINT + MQGMO-WAIT`
  - app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:753 — `MQPMO-NO-SYNCPOINT +`
- **Command that found it:** `bash mq_checks.sh` section MQ-01: `rg -n 'MQGMO-(NO-)?SYNCPOINT|MQPMO-(NO-)?SYNCPOINT' app/app-vsam-mq/cbl app/app-authorization-ims-db2-mq/cbl`
- **Migration risk:** Migrating literally changes the observable behaviour: ack-after-commit (JMS transacted) would give duplicates and reply after commit; the COPAUA0C legacy is at-most-once, the vsam-mq one at-least-once.
- **Proposed Java solution:** ADR-MQ-01: single target semantics = transactional JMS listener (`@JmsListener` + session `SESSION_TRANSACTED`), ack after database commit; the difference from COPAUA0C is documented as an intended correction. The 'consume and lose' behaviour is not replicated.
- **Acceptance test:** Characterization test on the legacy (GnuCOBOL/MQ stub) that records the outcome with a fault after GET; Java test `MqDeliverySemanticsIT`: with an exception after the GET the message stays in the queue (rollback) and is redelivered.

### INC-MQ-02 — COPAUA0C: 'approved' reply sent before the IMS write, without a coordinated syncpoint

- **Severity:** High  
- **Category:** MQ
- **Description:** 7100-SEND-RESPONSE (uncoordinated PUT1) precedes 8000-WRITE-AUTH-TO-DB; the CICS SYNCPOINT commits only IMS. If 8400-UPDATE-SUMMARY/8500-INSERT-AUTH fail (I003/I004, ERR-CRITICAL) the program ends with EXEC CICS RETURN after the reply has already left: the requester may hold an 'approved' with no trace of the authorization.
- **Evidence:**
  - app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:461 — `PERFORM 7100-SEND-RESPONSE THRU 7100-EXIT`
  - :463-464 — `IF CARD-FOUND-XREF` / `PERFORM 8000-WRITE-AUTH-TO-DB`
  - :790-791 — `PERFORM 8400-UPDATE-SUMMARY` / `PERFORM 8500-INSERT-AUTH`
  - :840-841 and :925-926 — `MOVE 'I003'`/`'I004'` ... `SET ERR-CRITICAL TO TRUE`
  - :753 — `MQPMO-NO-SYNCPOINT +`
  - :334-336 — `EXEC CICS SYNCPOINT END-EXEC` (after every message)
- **Command that found it:** `bash mq_checks.sh` section MQ-02: `rg -n '7100-SEND-RESPONSE\s+THRU|8000-WRITE-AUTH-TO-DB\s+THRU|^\s+SYNCPOINT' COPAUA0C.cbl`
- **Migration risk:** Financial inconsistency: approval reply without a persisted authorization (limit/balance not updated). If ported 1:1 to Java with the PUT before the PostgreSQL commit, the defect is replicated.
- **Proposed Java solution:** Option A (preferred): transactional outbox. In the same PostgreSQL transaction write `authorization` + a row `outbox_reply`; a publisher sends the JMS reply (`JMSCorrelationID`, `JMSReplyTo`) after the commit; idempotent consumer on `PA-RQ-TRANSACTION-ID` (unique key). Option B: XA/JTA with Narayana (JMS PUT + UPDATE in a two-phase commit). Decision in ADR-MQ-02.
- **Acceptance test:** Acceptance test `AuthReplyAfterCommitIT`: (1) with fault injection on the second INSERT no 'approved' reply goes out and the DB does not change; (2) on success the reply and the row exist; (3) redelivery of the same `PA-RQ-TRANSACTION-ID` duplicates neither the row nor the reply.

### INC-MQ-03 — COPAUA0C: GET without syncpoint; request lost if the task fails and no reply on critical error

- **Severity:** High  
- **Category:** MQ
- **Description:** The message is removed from the queue at the GET (NO-SYNCPOINT). A critical error (e.g. XREF read other than NOTFND, C001, 501-512) leads to 9990-END-ROUTINE → EXEC CICS RETURN without reply and without rollback: the request is consumed and the requester times out.
- **Evidence:**
  - COPAUA0C.cbl:389 — `MQGMO-NO-SYNCPOINT`
  - :501-504 — `WHEN OTHER` / `MOVE 'C001'` / `SET ERR-CRITICAL TO TRUE`
  - :1008-1022 — `IF ERR-CRITICAL PERFORM 9990-END-ROUTINE` ... `EXEC CICS RETURN`
- **Command that found it:** `bash mq_checks.sh` sections MQ-01/MQ-03; `sed -n 499,512p`, `sed -n 1008,1022p` on COPAUA0C.cbl
- **Migration risk:** Loss of authorization requests (data) with no possibility of reprocessing.
- **Proposed Java solution:** Transactional JMS consumer: on exception rollback → redelivery with a counter (`JMSXDeliveryCount`); after the threshold the message goes to the DLQ (see INC-MQ-04); application error → explicit decline reply (reason code) instead of silence.
- **Acceptance test:** Test `PoisonOnReadErrorIT`: simulate an XREF error; expected: no loss (message redelivered, then in the DLQ) or a decline reply with reason code, never a silent timeout.

### INC-MQ-04 — No backout queue, no retry count, no poison message handling

- **Severity:** Medium  
- **Category:** MQ
- **Description:** BACKOUTCOUNT, BOQNAME, BOTHRESH, dead-letter queues or retry counters do not appear in the sources and copybooks. The only occurrences of BACKOUT in the CSDs are `ACTION(BACKOUT)` of the CICS transactions (action on task abend, not MQ). The only similar mechanism is the application queue `CARD.DEMO.ERROR` (vsam-mq), which is not a backout queue.
- **Evidence:**
  - `rg` without results on app/**/*.cbl,*.CBL,*.cpy for the backout/retry/poison pattern (see command)
  - app/app-vsam-mq/cbl/CODATE01.cbl:243 — `MOVE 'CARD.DEMO.ERROR' TO ERROR-QUEUE-NAME`
  - app/app-vsam-mq/csd/CRDDEMOM.csd — `ACTION(BACKOUT)` in the TRANSACTION attributes
- **Command that found it:** `bash mq_checks.sh` section MQ-03: `rg -n -i 'BACKOUTCOUNT|BOQNAME|BOTHRESH|BACKOUT-Q|DEADQ|DEAD-LETTER|POISON|RETRY-COUNT|HARDENBO' app --glob '*.cbl' --glob '*.CBL' --glob '*.cpy'` → rc=1
- **Migration risk:** A malformed message, or one that always makes the program fail, has no quarantine path; in Java the JMS default retries forever if not configured.
- **Proposed Java solution:** ActiveMQ Artemis: `redelivery-delay`, `max-delivery-attempts=5` and `dead-letter-address=DLQ.carddemo` per address; Spring: `DefaultErrorHandler` with backoff; the consumer reads `JMSXDeliveryCount` and records the event. Threshold and backoff in ADR-MQ-03.
- **Acceptance test:** Test `DlqThresholdIT` (Testcontainers Artemis): a message that always throws → after 5 deliveries it ends up in `DLQ.carddemo`, the main queue is empty, and a log with `JMSMessageID` exists.

### INC-MQ-05 — COPAUA0C: CSV parsing without validation or ON OVERFLOW

- **Severity:** Medium  
- **Category:** MQ
- **Description:** UNSTRING on ',' into 18 fields, without ON OVERFLOW/NOT ON OVERFLOW; the amount arrives in an X(13) field converted with NUMVAL without checks. With fewer fields than expected, the unset receivers keep the previous value (standard UNSTRING semantics).
- **Evidence:**
  - COPAUA0C.cbl:354-374 — `UNSTRING W01-GET-BUFFER(1:W01-DATALEN) DELIMITED BY ','` ... `END-UNSTRING`
  - :376-377 — `COMPUTE PA-RQ-TRANSACTION-AMT = FUNCTION NUMVAL(WS-TRANSACTION-AMT-AN)`
  - :63 — `WS-TRANSACTION-AMT-AN PIC X(13)`
- **Command that found it:** `bash mq_checks.sh` section MQ-12: `rg -n 'UNSTRING|ON OVERFLOW|END-UNSTRING' COPAUA0C.cbl`
- **Migration risk:** A malformed message processed with stale or wrong fields (amount, card) without any signal.
- **Proposed Java solution:** Explicit parser `AuthRequestParser` (Java record) with validation: exactly 18 fields, `BigDecimal` for the amount, date/time format; on error → decline reply with reason code and the message to the DLQ.
- **Acceptance test:** Parameterized test `AuthRequestParserTest`: 17 fields, 19 fields, non-numeric amount, empty field → all rejected with an error code; golden fixture with 18 valid fields → same values as the legacy.

### INC-MQ-06 — Different numeric formats in reply messages

- **Severity:** Medium  
- **Category:** MQ
- **Description:** COACCT01 builds the reply with `S9(10)V99` DISPLAY fields inside REPLY-MESSAGE (text with overpunched sign, no decimal separator); COPAUA0C replies with `-zzzzzzzzz9.99` (edited) while internally it also uses `+9(10).99` (PA-RL-APPROVED-AMT).
- **Evidence:**
  - app/app-vsam-mq/cbl/COACCT01.cbl:140,144,148 — `WS-ACCT-CURR-BAL / WS-ACCT-CREDIT-LIMIT / WS-ACCT-CASH-CREDIT-LIMIT PIC S9(10)V99`
  - COACCT01.cbl:467 — `MOVE REPLY-MESSAGE TO MQ-BUFFER`
  - COPAUA0C.cbl:66 — `WS-APPROVED-AMT-DIS PIC -zzzzzzzzz9.99`; :727 uses it in the reply STRING
  - app/app-authorization-ims-db2-mq/cpy/CCPAURLY.cpy:24 — `PA-RL-APPROVED-AMT PIC +9(10).99`
- **Command that found it:** `bash mq_checks.sh` section MQ-04; `python3 c6_field_families.py` → out/c6_field_families.tsv (AMT/BAL families)
- **Migration risk:** A client that reads the two services with the same parser gets amounts wrong (sign and decimals). In Java a per-message contract is needed.
- **Proposed Java solution:** Versioned JSON/CSV contracts for each message (amounts as a decimal string with a dot, `BigDecimal`); a compatibility adapter that reads/writes the overpunch only if the legacy client remains. Explicit EBCDIC conversion when the broker is not IBM MQ.
- **Acceptance test:** Golden fixtures for every message (values +12.34, -0.01, 0, maximum 9999999999.99) produced by the legacy; test `AmountCodecTest` verifies the legacy→Java→legacy round trip with `BigDecimal.compareTo`.

### INC-MQ-07 — MSGID and CORRELID copied differently

- **Severity:** Medium  
- **Category:** MQ
- **Description:** CODATE01/COACCT01 copy both MSGID and CORRELID of the request into the reply (MOVE SAVE-MSGID / SAVE-CORELID). COPAUA0C copies only the CORRELID and sets MSGID = MQMI-NONE (new id).
- **Evidence:**
  - CODATE01.cbl:373-374 — `MOVE SAVE-MSGID TO MQMD-MSGID` / `MOVE SAVE-CORELID TO MQMD-CORRELID`
  - COACCT01.cbl:469-470 — idem
  - COPAUA0C.cbl:745-746 — `MOVE WS-SAVE-CORRELID TO MQMD-CORRELID` / `MOVE MQMI-NONE TO MQMD-MSGID`
- **Command that found it:** `bash mq_checks.sh` section MQ-05: `rg -n 'MQMD-MSGID|MQMD-CORRELID' app/app-vsam-mq/cbl app/app-authorization-ims-db2-mq/cbl`
- **Migration risk:** Non-uniform request/reply correlation: the client must know two conventions.
- **Proposed Java solution:** A single rule: `JMSCorrelationID` of the reply = `JMSMessageID` of the request if the CORRELID is absent, otherwise the received CORRELID; `JMSReplyTo` as destination. Mapping of the 24 bytes of the MQ CORRELID to a hexadecimal string `ID:` defined in ADR-MQ-04.
- **Acceptance test:** Test `CorrelationIT`: with CORRELID present, absent and a known MSGID, the reply arrives on `JMSReplyTo` with the expected correlation.

### INC-MQ-08 — CODATE01/COACCT01 ignore MQMD-REPLYTOQ; COPAUA0C uses it

- **Severity:** Medium  
- **Category:** MQ
- **Description:** The two vsam-mq programs read REPLYTOQ and save it in SAVE-REPLY2Q, which is never read again; the reply always goes to the hardwired queue. COPAUA0C uses the reply queue of the request.
- **Evidence:**
  - CODATE01.cbl:315,320 — `MOVE MQMD-REPLYTOQ TO MQ-QUEUE-REPLY` / `MOVE MQ-QUEUE-REPLY TO SAVE-REPLY2Q` (no later read)
  - CODATE01.cbl:147 — `MOVE 'CARD.DEMO.REPLY.DATE' TO REPLY-QUEUE-NAME`
  - COACCT01.cbl:198 — `MOVE 'CARD.DEMO.REPLY.ACCT' TO REPLY-QUEUE-NAME`
  - COPAUA0C.cbl:413-414,742 — `MOVE MQMD-REPLYTOQ ... TO WS-REPLY-QNAME` / `MOVE WS-REPLY-QNAME TO MQOD-OBJECTNAME`
- **Command that found it:** `bash mq_checks.sh` sections MQ-06 and MQ-07
- **Migration risk:** Coupling to fixed queue names; a client that specifies a different REPLYTOQ receives no reply.
- **Proposed Java solution:** Always use `message.getJMSReplyTo()`; the fixed queue only as a configurable fallback (`carddemo.mq.reply-default`).
- **Acceptance test:** Test `ReplyToHonouredIT`: request with `JMSReplyTo=Q.X` → reply on Q.X; without ReplyTo → default queue.

### INC-MQ-09 — Different error channel: application MQ queue versus CICS TD queue

- **Severity:** Medium  
- **Category:** MQ
- **Description:** vsam-mq writes errors to the MQ queue `CARD.DEMO.ERROR`; COPAUA0C writes to `EXEC CICS WRITEQ TD QUEUE('CSSL')`. Neither queue is defined in the repo CSDs (no DEFINE TDQUEUE CSSL; the MQ queue is not defined in any file).
- **Evidence:**
  - CODATE01.cbl:243-245 and COACCT01.cbl:294-296 — `ERROR-QUEUE-NAME` = `'CARD.DEMO.ERROR'`
  - COPAUA0C.cbl:1001-1002 — `EXEC CICS WRITEQ TD QUEUE('CSSL')`
  - out/c3_transid_file_queue_refs.tsv — QUEUE CSSL row: `CSD-TDQ-MISSING` (the base CSD defines only TDQUEUE JOBS: app/csd/CARDDEMO.CSD:499)
- **Command that found it:** `python3 c3_cics_csd_bms.py` → out/c3_transid_file_queue_refs.tsv; `bash mq_checks.sh` section MQ-11
- **Migration risk:** Errors do not converge on a single observability point; in Java there would be two different channels for the same purpose.
- **Proposed Java solution:** A single channel: structured log (JSON, `traceId = JMSMessageID`) + Micrometer metric `carddemo.mq.errors{module}` + DLQ for unprocessable messages; the queue `CARD.DEMO.ERROR` becomes an Artemis address `ERR.carddemo` only if compatibility is needed.
- **Acceptance test:** Test `ErrorChannelIT`: an application error in each module produces 1 log event with `module`, 1 metric increment and (if unprocessable) 1 message in the DLQ.

### INC-MQ-10 — COPAUA0C classifies an MQ error as ERR-CICS

- **Severity:** Low  
- **Category:** MQ
- **Description:** On a GET error other than NO_MSG_AVAILABLE the program sets ERR-CICS, even though the copybook defines ERR-MQ.
- **Evidence:**
  - COPAUA0C.cbl:421 — `SET  ERR-CICS              TO TRUE`
  - app/app-authorization-ims-db2-mq/cpy/CCPAUERY.cpy:35 — `88 ERR-MQ VALUE 'M'.`
- **Command that found it:** `bash extras.sh` section MQ-14
- **Migration risk:** Wrong metrics and logs about the source type of the error.
- **Proposed Java solution:** Enum `ErrorSource {IMS, DB2, MQ, FILE, CICS}`; the JMS listener classifies `JMSException` as MQ.
- **Acceptance test:** Unit test `ErrorClassifierTest`: `JMSException` → `MQ`; `DataAccessException` → `DB`.

### INC-MQ-11 — Real queue, trigger and connection definitions are missing from the repository

- **Severity:** Medium  
- **Category:** MQ
- **Description:** The repo contains no `.mqsc`, DEFINE QLOCAL, trigger/initiation queue definitions, MQCONN/MQQUEUE in the CSDs, nor backout queues. The only fragments are in the app-vsam-mq README, and they do not match the code (INC-DOC-01). The input queue name is not in the code: it comes from the trigger message.
- **Evidence:**
  - `rg -il 'DEFINE QLOCAL|INITQ|CKTI|MQQUEUE|BOQNAME' .` → only app/app-vsam-mq/README.md
  - CODATE01.cbl:140-146 — `EXEC CICS RETRIEVE` / `INTO(MQTM)` / `MOVE MQTM-QNAME  TO INPUT-QUEUE-NAME` (queue name from the trigger)
- **Command that found it:** `bash mq_checks.sh` section MQ-09
- **Migration risk:** Topology, persistence, MAXDEPTH, triggers and backout thresholds cannot be reconstructed: end-to-end tests are not repeatable.
- **Proposed Java solution:** Topology declared in code: versioned Artemis `broker.xml` (addresses `REQ.vsam`, `REPLY.date`, `REPLY.acct`, `REQ.auth`, `REPLY.auth`, `DLQ.carddemo`) and `docker-compose.yml`; the names derive from the constants of the legacy code (file:line) plus an ADR for the new names.
- **Acceptance test:** Test `BrokerTopologyIT`: at container start all expected addresses exist with the declared parameters (redelivery, DLQ).

### INC-MQ-12 — Client that sends the requests is not in the repository

- **Severity:** Medium  
- **Category:** MQ
- **Description:** The flow diagram shows a cloud client; the app-authorization README states that it is not included. The actual format of MSGID/CORRELID/REPLYTOQ, timeouts and the amount currency on the client side are unknown.
- **Evidence:**
  - app/app-authorization-ims-db2-mq/README.md:63 — `Note: The Cloud client component shown in the diagram is not included with the example code.`
- **Command that found it:** `bash extras.sh` section MQ-13
- **Migration risk:** The real contract cannot be verified; the requester-side tests have to be invented.
- **Proposed Java solution:** Client simulator in the Java repo (`mq-client-sim`) that produces requests according to the documented contract (ADR); contracts formalized as JSON Schema/CSV spec.
- **Acceptance test:** Test `ContractIT`: the simulator sends 18 valid fields and receives 6 fields in the reply, with amounts conforming to the contract.

### INC-MQ-13 — IBM CMQ* copybooks are included but not present in the repository

- **Severity:** Medium  
- **Category:** MQ
- **Description:** COPAUA0C, CODATE01 and COACCT01 include CMQV, CMQMDV, CMQODV, CMQGMOV, CMQPMOV, CMQTML (20 COPY statements): none is in the repo. The default values (persistence, structure versions) remain unknown.
- **Evidence:**
  - COPAUA0C.cbl:149-170 — `COPY CMQODV.` ... `COPY CMQGMOV.`
  - CODATE01.cbl:71-90 and COACCT01.cbl:71-90 — `COPY CMQGMOV.` ... `COPY CMQTML.`
  - out/c2_copy_missing.tsv — 20 rows CMQ*
- **Command that found it:** `python3 c1_copy_jcl.py` → out/c2_copy_missing.tsv; `bash mq_checks.sh` section MQ-08 (`find . -iname 'CMQ*'` empty)
- **Migration risk:** The COBOL neither compiles nor runs without the vendor copybooks: this blocks the characterization tests for the MQ side.
- **Proposed Java solution:** For characterization: an MQ stub (`MQ`-shim) with only the constants used, documented with a reference to the COBOL line that consumes them; for Java: standard JMS, no dependency on the copybooks.
- **Acceptance test:** Test `MqStubConstantsTest`: every MQ constant used in the COBOL (list obtained with rg `MQ[A-Z]+-[A-Z-]+`) has a value in the stub.

### INC-MQ-14 — Program IMSMQPGM cited by a sample JCL and absent

- **Severity:** Low  
- **Category:** MQ
- **Description:** samples/jcl/IMSMQCMP.jcl compiles and links IMSMQPGM (CICS+IMS+MQ) but the source is not in the repo.
- **Evidence:**
  - samples/jcl/IMSMQCMP.jcl:30 — `//SYSIN DD DSN=&HLQ..COBOL.SRC(IMSMQPGM),DISP=SHR`
  - samples/jcl/IMSMQCMP.jcl:74 — `ENTRY IMSMQPGM`
- **Command that found it:** `bash mq_checks.sh` section MQ-08: `rg -n 'IMSMQPGM' samples app`
- **Migration risk:** No runtime impact; it confuses whoever looks for the IMS+MQ reference program.
- **Proposed Java solution:** No porting: the IMS+MQ use case is covered by COPAUA0C. Note in an ADR that IMSMQPGM is a build example and not part of the domain.
- **Acceptance test:** CI check `check-no-dangling-refs`: rg of the PGM names in the sample JCL against the sources; it fails if a name does not exist (expected here as a documented exception).

### INC-DOC-01 — app-vsam-mq README: queue names differ from the code

- **Severity:** Low  
- **Category:** Documentation
- **Description:** The README declares `CARDDEMO.REQUEST.QUEUE`, `CARDDEMO.RESPONSE.QUEUE`, `MQQUEUE(CARDREQ/CARDRES)`; the code uses `CARD.DEMO.REPLY.DATE`, `CARD.DEMO.REPLY.ACCT`, `CARD.DEMO.ERROR` and the input queue from the trigger. CARDREQ/CARDRES do not appear in any program.
- **Evidence:**
  - app/app-vsam-mq/README.md:53-54 — `DEFINE QLOCAL('CARDDEMO.REQUEST.QUEUE')` / `...RESPONSE.QUEUE`
  - app/app-vsam-mq/README.md:71-72 — `DEFINE MQQUEUE(CARDREQ)` / `(CARDRES)`
  - CODATE01.cbl:147; COACCT01.cbl:198,294
- **Command that found it:** `bash mq_checks.sh` section MQ-06
- **Migration risk:** Whoever configures the broker from the README creates queues that the code does not use.
- **Proposed Java solution:** The Java documentation is generated from the configuration (`broker.xml`) and the contracts; an ADR records legacy → new names.
- **Acceptance test:** CI test `docs-match-config`: every queue name cited in the README exists in `broker.xml` and vice versa.

### INC-DOC-02 — app-vsam-mq README: message format differs from the code

- **Severity:** Low  
- **Category:** Documentation
- **Description:** README: request with `REQUEST-TYPE 'ACCT'` + `REQUEST-ID X(8)` and reply `ACCOUNT-DATA X(300)`. Code: COACCT01 expects `WS-FUNC X(4)` = 'INQA' + `WS-KEY 9(11)` and replies with labelled lines of text.
- **Evidence:**
  - app/app-vsam-mq/README.md:103,117-118,127 — `REQUEST-ID PIC X(8)`, `REQUEST-TYPE ... VALUE 'ACCT'`, `ACCOUNT-DATA PIC X(300)`
  - COACCT01.cbl:110-111 — `WS-FUNC PIC X(04)` / `WS-KEY PIC 9(11)`
  - COACCT01.cbl:393 — `IF WS-FUNC = 'INQA' AND WS-KEY > ZEROES`
- **Command that found it:** `bash mq_checks.sh` section MQ-13
- **Migration risk:** A client written from the README receives 'INVALID REQUEST PARAMETERS' (NOTFND/default branch of the program).
- **Proposed Java solution:** A single contract in JSON Schema + example; README regenerated from the contract.
- **Acceptance test:** Test `ContractExamplesTest`: the README examples validate against the schema and are accepted by the Java service.

### INC-DOC-03 — Module `app-transaction-type-db2-mq` does not exist; module labels in the README differ from the directories

- **Severity:** Low  
- **Category:** Documentation
- **Description:** The string `transaction-type-db2-mq` does not appear in any file of the repo. The real directories are app-vsam-mq, app-authorization-ims-db2-mq and app-transaction-type-db2 (the latter without MQ). The main README uses labels that differ from the directories: 'MQ Integration' for the app-vsam-mq programs, 'IMS-DB2-MQ: Pending Authorizations' for app-authorization-ims-db2-mq, 'Db2: Transaction Type Mgmt' for app-transaction-type-db2.
- **Evidence:**
  - `rg -n -i 'transaction-type-db2-mq' .` → no results (rc=1)
  - README.md:283-285 — `IMS-DB2-MQ: Pending Authorizations` (COPAUS0C/COPAUS1C/COPAUA0C)
  - README.md:291-292 — `Db2: Transaction Type Mgmt` (COTRTUPC/COTRTLIC)
  - README.md:293-294 — `MQ Integration` (CODATE01/COACCT01)
- **Command that found it:** `bash mq_checks.sh` section MQ-10 and `bash extras.sh` section DOC-01..03
- **Migration risk:** Risk of looking for/creating a module that does not exist and of mapping the contexts wrongly (MQ in transaction-type).
- **Proposed Java solution:** A correspondence table label ↔ directory ↔ bounded context in an ADR; Maven modules named exactly like the directories.
- **Acceptance test:** CI test: every 'Optional Module' label of the README corresponds to a module/directory declared in `modules.yaml`.

### INC-DOC-04 — README says IEFBR14 for CLOSEFIL/OPENFIL, the JCL run SDSF

- **Severity:** Low  
- **Category:** Documentation
- **Description:** In the table of batch components CLOSEFIL and OPENFIL appear as PGM=IEFBR14; the JCL run PGM=SDSF.
- **Evidence:**
  - README.md:313 and :318 — `| CLOSEFIL | IEFBR14 |`, `| OPENFIL  | IEFBR14 |`
  - app/jcl/CLOSEFIL.jcl:22 — `//CLCIFIL EXEC PGM=SDSF`
  - app/jcl/OPENFIL.jcl:22 — `//OPCIFIL EXEC PGM=SDSF`
- **Command that found it:** `python3 c7_readme.py` → out/c7_readme_tables.tsv (status DIFFERENT)
- **Migration risk:** Misleading documentation about the CICS file open/close mechanism (which does not exist in Java).
- **Proposed Java solution:** In Java the equivalent is the module availability state (health/readiness) without a dedicated job; an ADR explains its disappearance.
- **Acceptance test:** Test `ReadinessIT`: during the data migration the readiness endpoint is DOWN and the APIs reject writes.

### INC-DOC-05 — Inconsistent comments in the menu copybooks

- **Severity:** Low  
- **Category:** Documentation
- **Description:** COMEN02Y (main menu) has the heading 'Admin Menu Options'; entry 8 has the substitute comment 'Transaction Add (Admin Only)' but all options have user type 'U'.
- **Evidence:**
  - app/cpy/COMEN02Y.cpy:2 — `* CardDemo - Admin Menu Options`
  - app/cpy/COMEN02Y.cpy:69 — `*        'Transaction Add (Admin Only)       '.`
- **Command that found it:** `bash extras.sh` section DOC-05
- **Migration risk:** Doubt about the real permissions of the Transaction Add function.
- **Proposed Java solution:** An explicit permission matrix (role × function) in Spring Security, derived from the observed behaviour (all 'U') and confirmed by the product owner in an ADR.
- **Acceptance test:** Test `AccessMatrixTest`: for every function and role the access matches the approved matrix (golden from the 'U' options).

### INC-DOC-06 — Twenty JCL not cited in the README

- **Severity:** Low  
- **Category:** Documentation
- **Description:** CBADMCDJ, CBEXPORT, CBIMPORT, DALYREJS, DBPAUTP0, DEFCUST, FTPJCL, INTRDRJ1, INTRDRJ2, LOADPADB, PRTCATBL, READACCT, READCARD, READCUST, READXREF, REPROC, REPTFILE, TXT2PDF1, UNLDGSAM, UNLDPADB are JCL members not mentioned in the README.
- **Evidence:**
  - out/c7_jcl_not_in_readme.tsv — 20 rows
- **Command that found it:** `python3 c7_readme.py` → out/c7_jcl_not_in_readme.tsv
- **Migration risk:** Undocumented functions (export/import, reports): risk of losing them in the porting.
- **Proposed Java solution:** A complete job inventory in the migration plan, with a job → Spring Batch mapping.
- **Acceptance test:** CI test `job-inventory`: every JCL member has a row in `migration-inventory.csv` with a status (ported/excluded).

### INC-DOC-07 — Copied CSD description: COACCT01 and CODATE01 described as 'LIST CARDS'

- **Severity:** Low  
- **Category:** Documentation
- **Description:** In the app-vsam-mq CSD both programs have DESCRIPTION(LIST CARDS), but they serve the system date and the account detail.
- **Evidence:**
  - app/app-vsam-mq/csd/CRDDEMOM.csd:2 and :10 — ` DESCRIPTION(LIST CARDS)`
- **Command that found it:** `bash extras.sh` section DOC-01..03
- **Migration risk:** Documentation only.
- **Proposed Java solution:** Correct descriptions in the service metadata (OpenAPI/`@Operation`).
- **Acceptance test:** Test `OpenApiDescriptionsTest`: every operation has a non-empty description that differs from that of other operations.

### INC-DOC-08 — README: the base admin menu (COADM01C) is labelled as an optional Db2 module

- **Severity:** Low  
- **Category:** Documentation
- **Description:** In the transactions table, CA00/COADM01C ('Admin Menu') has the module column 'Db2: Transaction Type Mgmt', but COADM01C is in app/cbl (base) and the base CSD defines it.
- **Evidence:**
  - README.md:286 — `| CA00        | COADM01 | COADM01C | Admin Menu                      | Db2: Transaction Type Mgmt`
  - app/csd/CARDDEMO.CSD:327-328 — `DEFINE TRANSACTION(CA00)` / `PROGRAM(COADM01C)` (out/c3_csd_vs_sources.tsv)
- **Command that found it:** `python3 c7_readme.py` → out/c7_readme_tables.tsv; `rg -n 'COADM01C' README.md`
- **Migration risk:** Wrong bounded-context mapping (admin menu attributed to the optional module).
- **Proposed Java solution:** The menu is generated from `ModuleRegistry` (INC-DEP-08); the membership of each entry in the module is declared in the configuration file, not in the README.
- **Acceptance test:** Test `MenuOwnershipTest`: COADM01C belongs to module `core`; entries 5 and 6 to module `transaction-type`.

### INC-DEP-01 — CBTRN01C has no JCL and no callers

- **Severity:** Medium  
- **Category:** Dependencies/Build
- **Description:** The batch program CBTRN01C (daily transaction verification) is not executed by any JCL, proc or scheduler, nor cited by the README; it is not called by other programs (unlike CBSTM03B, which is called by CBSTM03A).
- **Evidence:**
  - app/cbl/CBTRN01C.cbl:29-58 — SELECT with DD DALYTRAN, CUSTFILE, XREFFILE, CARDFILE, ACCTFILE, TRANFILE
  - out/c4_batch_programs_exec.tsv — `CBTRN01C NESSUNO-STEP-JCL`
- **Command that found it:** `bash extras.sh` section DEP-01; `python3 c4_dd_files.py` → out/c4_batch_programs_exec.tsv
- **Migration risk:** A characterization oracle cannot be built from the job (it does not exist); it is unclear whether the function must be ported.
- **Proposed Java solution:** ADR: port/discard decision. If ported: `CbTrn01Job` Spring Batch with a verification-only step and tests on the golden fixture of `dailytran`; otherwise mark it as unreachable code.
- **Acceptance test:** Test `Cbtrn01CharacterizationTest`: the COBOL stdout (compiled with GnuCOBOL) on the 300 lines of dailytran.txt matches the report of the Java job.

### INC-DEP-02 — CBIMPORT.jcl does not define the DD CARDOUT used by the program

- **Severity:** Medium  
- **Category:** Dependencies/Build
- **Description:** CBIMPORT assigns CARD-OUTPUT to the DD CARDOUT; the JCL defines CUSTOUT, ACCTOUT, XREFOUT, TRNXOUT, ERROUT but not CARDOUT.
- **Evidence:**
  - app/cbl/CBIMPORT.cbl:63 — `SELECT CARD-OUTPUT ASSIGN TO CARDOUT`
  - app/jcl/CBIMPORT.jcl:28-56 — DDs present: EXPFILE, CUSTOUT, ACCTOUT, XREFOUT, TRNXOUT, ERROUT (no CARDOUT)
- **Command that found it:** `python3 c4_dd_files.py` → out/c4_dd_vs_select.tsv (row `DD-MANCANTE-NEL-JCL`); `bash extras.sh` section DEP-02
- **Migration risk:** The job fails at OPEN (or discards the cards): the export/import round trip is not testable as it stands.
- **Proposed Java solution:** In the port the import writes all five entities; the JCL is not replicated. The round-trip test includes the cards.
- **Acceptance test:** Test `ExportImportRoundTripIT`: export of 50 cards, import, row-by-row comparison with `carddata.txt` (150 bytes per record).

### INC-DEP-03 — COCRDSEC and transaction CDV1 defined in the CSD but without source

- **Severity:** Medium  
- **Category:** Dependencies/Build
- **Description:** The base CSD defines DEFINE PROGRAM(COCRDSEC) and DEFINE TRANSACTION(CDV1) PROGRAM(COCRDSEC) ('DEVELOPER TRANSACTION - 1'); the repo has no COCRDSEC source and no program calls it; the README does not cite it either.
- **Evidence:**
  - app/csd/CARDDEMO.CSD:211 — `DEFINE PROGRAM(COCRDSEC) GROUP(CARDDEMO)`
  - app/csd/CARDDEMO.CSD:388-390 — `DEFINE TRANSACTION(CDV1)` ... `PROGRAM(COCRDSEC)`
- **Command that found it:** `bash extras.sh` section DEP-03; `python3 c3_cics_csd_bms.py` → out/c3_csd_vs_sources.tsv (`SORGENTE-ASSENTE`)
- **Migration risk:** An installable transaction that abends (PGMIDERR) on invocation; unknown function to port.
- **Proposed Java solution:** Do not port CDV1; ADR 'orphan transactions'. No corresponding endpoint in the Java gateway (explicit 404) and an entry in the exclusions register.
- **Acceptance test:** Test `OrphanTransactionTest`: the list of CSD transactions with a missing source is exactly {CDV1} (golden), otherwise CI fails.

### INC-DEP-04 — Duplicate step names in two JCL

- **Severity:** Medium  
- **Category:** Dependencies/Build
- **Description:** TRANREPT.jcl uses STEP05R twice (EXEC PROC=REPROC and EXEC PGM=SORT); DEFCUST.jcl uses STEP05 twice. Under the JCL rules (note external to the repo) a duplicate step name makes the job invalid.
- **Evidence:**
  - app/jcl/TRANREPT.jcl:23 and :37 — `//STEP05R EXEC PROC=REPROC` / `//STEP05R EXEC PGM=SORT`
  - app/jcl/DEFCUST.jcl:22 and :32 — `//STEP05 EXEC PGM=IDCAMS` (twice)
- **Command that found it:** `python3 c8_misc.py` → out/c8_jcl_structure.tsv (`STEP-DUPLICATO`); `bash extras.sh` section DEP-04
- **Migration risk:** The report and customer-definition jobs cannot run as written: the output cannot be used as an oracle without correction.
- **Proposed Java solution:** Spring Batch: steps with unique names (`reportBackupStep`, `reportSortStep`, `reportPrintStep`); in the test plan the oracle is generated after fixing the JCL (renaming steps) and documenting the change.
- **Acceptance test:** CI test `jcl-lint`: unique step names per job (script c8_misc.py) on corrected legacy JCL; test `TranReptJobIT` compares the report with the golden (`TRANREPT` 133 bytes/line).

### INC-DEP-05 — DEFCUST.jcl: dataset and key differ from CUSTFILE.jcl

- **Severity:** Medium  
- **Category:** Dependencies/Build
- **Description:** DEFCUST deletes `AWS.CCDA.CUSTDATA.CLUSTER` but defines `AWS.CUSTDATA.CLUSTER` with KEYS(10 0); CUSTFILE.jcl defines `AWS.M2.CARDDEMO.CUSTDATA.VSAM.KSDS` with KEYS(9 0), consistent with CUST-ID PIC 9(09). The names do not follow the AWS.M2.CARDDEMO prefix used elsewhere.
- **Evidence:**
  - app/jcl/DEFCUST.jcl:25 — `DELETE AWS.CCDA.CUSTDATA.CLUSTER -`
  - app/jcl/DEFCUST.jcl:35,37 — `DEFINE CLUSTER (NAME(AWS.CUSTDATA.CLUSTER)` / `KEYS(10 0)`
  - app/jcl/CUSTFILE.jcl:46,50 — `NAME(AWS.M2.CARDDEMO.CUSTDATA.VSAM.KSDS)` / `KEYS(9 0)`
  - app/cpy/CVCUS01Y.cpy:5 — `CUST-ID PIC 9(09)`
- **Command that found it:** `bash extras.sh` section DEP-05; `python3 c4_dd_files.py` → out/c6_idcams_defines.tsv
- **Migration risk:** Using DEFCUST produces a cluster with a 10-byte key (which includes the first byte of the name) inconsistent with the program.
- **Proposed Java solution:** PostgreSQL: `customer(id bigint primary key)`, constraint `CHECK (id BETWEEN 0 AND 999999999)`; DEFCUST is not ported (ADR).
- **Acceptance test:** Test `CustomerKeyTest`: a 9-digit id is accepted, a 10-digit one rejected; golden `custdata.txt` (50 records, 500 bytes) loaded with 50 unique rows.

### INC-DEP-06 — TRANREPT.prc: declares `REPROC` as REPROC.prc and runs PROC=REPROC

- **Severity:** Medium  
- **Category:** Dependencies/Build
- **Description:** The member app/proc/TRANREPT.prc declares `//REPROC PROC` (same name as the proc REPROC.prc, line 1) and inside it runs `EXEC PROC=REPROC` (line 21): the name does not match the member and the proc calls itself if installed under that name. TRANREPT.jcl contains the same body inline with step names STEP05R/STEP05R/STEP10R (the .prc uses STEP01R/STEP05R/STEP10R).
- **Evidence:**
  - app/proc/TRANREPT.prc:1 — `//REPROC PROC`
  - app/proc/TRANREPT.prc:21 — `//STEP01R EXEC PROC=REPROC,`
  - app/proc/TRANREPT.prc:35 — `//STEP05R  EXEC PGM=SORT`
  - app/proc/REPROC.prc:1 — `//REPROC PROC`
  - app/jcl/TRANREPT.jcl:23 — `//STEP05R EXEC PROC=REPROC,`
- **Command that found it:** `python3 c8_misc.py` → out/c8_jcl_structure.tsv (`PROC-NOME-DIVERSO-DAL-MEMBRO`, `PROC-AUTORICHIAMATA`)
- **Migration risk:** Ambiguity about which body is executed; risk of recursion if the member is installed in the PROCLIB.
- **Proposed Java solution:** The report is a single three-step Spring Batch job (backup→sort/filter by date→print) with parameters `startDate`/`endDate` (hardwired in the legacy to 2022-01-01/2022-07-06 in the SYSIN).
- **Acceptance test:** Test `TransactionReportParamsTest`: with the JCL dates (2022-01-01, 2022-07-06) the report matches the golden; with other dates it filters correctly.

### INC-DEP-07 — Vendor copybooks (DFHAID, DFHBMSCA, SQLCA) not in the repo

- **Severity:** Low  
- **Category:** Dependencies/Build
- **Description:** The CICS programs include DFHAID and DFHBMSCA (22 sources) and COTRTLIC includes SQLCA: they are supplied by CICS/DB2 (external note) and are not in the repo. They are the only missing COPYs besides CMQ* (INC-MQ-13).
- **Evidence:**
  - out/c2_copy_missing.tsv — rows DFHAID, DFHBMSCA, SQLCA
  - app-transaction-type-db2/cbl/COTRTLIC.cbl:331 — `EXEC SQL INCLUDE SQLCA END-EXEC`
- **Command that found it:** `python3 c1_copy_jcl.py` → out/c2_copy_missing.tsv; `bash extras.sh` section DEP-07
- **Migration risk:** Compiling the legacy off the mainframe requires stubs (AID keys, BMS attributes, SQLCA).
- **Proposed Java solution:** For characterization: documented stubs; for Java: the PF keys become the field `action` of the API and the BMS attributes the field state (server-side validation).
- **Acceptance test:** Test `PfKeyMappingTest`: every key used (rg `DFHENTER|DFHPF[0-9]+`) has an equivalent action in the API.

### INC-DEP-08 — The admin menu performs XCTL to optional programs without an installation check

- **Severity:** Medium  
- **Category:** Dependencies/Build
- **Description:** COMEN01C protects the COPAUS0C option with EXEC CICS INQUIRE PROGRAM before XCTL. COADM01C performs a direct XCTL to the admin menu entries, including COTRTLIC and COTRTUPC, which exist only in the optional DB2 module; the 'is not installed' message is built after the XCTL (reachable only with DUMMY or a failed XCTL). The README states that options 5 and 6 are enabled only with the module installed.
- **Evidence:**
  - app/cbl/COMEN01C.cbl:147-156 — `WHEN ... = 'COPAUS0C'` / `EXEC CICS INQUIRE` / `EXEC CICS XCTL`
  - app/cbl/COADM01C.cbl:141-146 — `IF ... NOT = 'DUMMY'` / `XCTL PROGRAM(CDEMO-ADMIN-OPT-PGMNAME(WS-OPTION))`
  - app/cpy/COADM02Y.cpy:22 — `CDEMO-ADMIN-OPT-COUNT ... VALUE 6` (include COTRTLIC/COTRTUPC)
  - README.md:344 — `Options 5 and 6 will be enabled only if you install the Transaction Type Management with DB2 optional feature`
- **Command that found it:** `bash extras.sh` section DEP-08; out/c3_xctl_link.tsv (target COTRTLIC/COTRTUPC from COADM01C)
- **Migration risk:** Without the DB2 module, option 5/6 leads to PGMIDERR instead of the expected message: divergent behaviour between the two menus.
- **Proposed Java solution:** Menu entries generated from `ModuleRegistry` (feature flag per module): option not installed → 404/`not_installed` with a message, never an error.
- **Acceptance test:** Test `AdminMenuOptionalModulesTest`: with the DB2 module disabled entries 5 and 6 return `not_installed`; enabled, they navigate.

### INC-DEP-09 — Menu tables: OCCURS larger than the number of entries

- **Severity:** Low  
- **Category:** Dependencies/Build
- **Description:** COMEN02Y: 11 entries (COUNT=11) but REDEFINES with OCCURS 12 (552 bytes against 506 defined); COADM02Y: 6 entries (COUNT=6) with OCCURS 9 (405 bytes against 270). The COUNT limits access in the code.
- **Evidence:**
  - app/cpy/COMEN02Y.cpy:21 and :93-94 — `VALUE 11` / `REDEFINES ... OCCURS 12 TIMES`
  - app/cpy/COADM02Y.cpy:22 and :55-56 — `VALUE 6` / `REDEFINES ... OCCURS 9 TIMES`
- **Command that found it:** `bash extras.sh` section DEP-09 (row count `PIC X(08) VALUE` = 11 and 6)
- **Migration risk:** Reading beyond the data if an index exceeds the COUNT; documentation-only if the COUNT is respected.
- **Proposed Java solution:** Menu entries as an immutable Java list; no fixed size.
- **Acceptance test:** Test `MenuTableTest`: the list has 11 (user) and 6 (admin) elements; an out-of-range index → explicit error.

### INC-DEP-10 — CSD: same TRANSID on multiple DEFINE PROGRAM

- **Severity:** Low  
- **Category:** Dependencies/Build
- **Description:** COCRDLIC and COSGN00C both have TRANSID(CC00) in the program attribute, while transaction CCLI points to COCRDLIC and CC00 to COSGN00C. COPAUS1C and COPAUS2C both have TRANSID(CPVD) (COPAUS2C is reached with LINK). The effect of the attribute is not verified (open point).
- **Evidence:**
  - app/csd/CARDDEMO.CSD:207 and :253 — `TRANSID(CC00)` on COCRDLIC and COSGN00C
  - app/csd/CARDDEMO.CSD:358 — `PROGRAM(COCRDLIC)` of transaction CCLI
  - app/app-authorization-ims-db2-mq/csd/CRDDEMO2.csd:29 and :36 — `TRANSID(CPVD)` on COPAUS1C and COPAUS2C
- **Command that found it:** `python3 c3_cics_csd_bms.py` → out/c3_transid_duplicates.tsv; `bash extras.sh` section DEP-10
- **Migration risk:** Ambiguous transaction→program map for whoever rebuilds the routes from the CSD.
- **Proposed Java solution:** Explicit routes `route → servizio` in a versioned file derived from the TRANSACTION→PROGRAM pair, ignoring the program's TRANSID attribute (ADR).
- **Acceptance test:** Test `RouteTableTest`: the routes match the 25 TRANSACTION→PROGRAM pairs of the CSD (golden from `c3_csd_vs_sources.tsv`).

### INC-LAY-01 — CDEMO-CARD-NUM numeric 9(16) while the card number is alphanumeric X(16)

- **Severity:** Medium  
- **Category:** Layout/PIC
- **Description:** The COMMAREA declares CDEMO-CARD-NUM PIC 9(16); all records (CARD-NUM, XREF-CARD-NUM, TRAN-CARD-NUM...) declare it X(16). Several programs perform MOVE from alphanumeric to numeric.
- **Evidence:**
  - app/cpy/COCOM01Y.cpy:41 — `10 CDEMO-CARD-NUM PIC 9(16).`
  - app/cpy/CVACT03Y.cpy:5 — `XREF-CARD-NUM PIC X(16)`
  - app/cbl/COACTUPC.cbl:3667 and :3811, app/cbl/COACTVWC.cbl:740, app/app-authorization-ims-db2-mq/cbl/COPAUS0C.cbl:831 — `MOVE XREF-CARD-NUM TO CDEMO-CARD-NUM`
- **Command that found it:** `bash extras.sh` section LAY-01; `python3 c6_field_families.py` → out/c6_field_families.tsv (CARD-NUM family)
- **Migration risk:** A number with non-numeric characters would be altered or rejected in an undefined way; leading zeros must be preserved.
- **Proposed Java solution:** The card number is always a `String` of 16 characters with `^[0-9]{16}$` validation (never an integer); column `char(16)`.
- **Acceptance test:** Test `CardNumberTest`: '0500024453765740' round trip unchanged (leading zeros included); input with letters rejected with a validation error.

### INC-LAY-02 — COPAUA0C: amounts with 10 integer digits moved into 9-digit fields without ON SIZE ERROR

- **Severity:** Medium  
- **Category:** Layout/PIC
- **Description:** ACCT-CREDIT-LIMIT and WS-APPROVED-AMT have 10 integer digits (S9(10)V99); PA-CREDIT-LIMIT, PA-CASH-LIMIT, PA-CREDIT-BALANCE, PA-APPROVED-AUTH-AMT are S9(09)V99 COMP-3 (9 integer digits). MOVE and ADD happen without ON SIZE ERROR (0 occurrences in the program): above 999,999,999.99 the highest digit is lost.
- **Evidence:**
  - app/cpy/CVACT01Y.cpy:8 — `ACCT-CREDIT-LIMIT PIC S9(10)V99`
  - app/app-authorization-ims-db2-mq/cpy/CIPAUSMY.cpy:23-26,29 — `PIC S9(09)V99 COMP-3`
  - COPAUA0C.cbl:810-811 — `MOVE ACCT-CREDIT-LIMIT TO PA-CREDIT-LIMIT` / `MOVE ACCT-CASH-CREDIT-LIMIT TO PA-CASH-LIMIT`
  - COPAUA0C.cbl:815,817 — `ADD WS-APPROVED-AMT TO PA-APPROVED-AUTH-AMT` / `TO PA-CREDIT-BALANCE`
- **Command that found it:** `bash extras.sh` section LAY-02; `python3 c6_field_families.py`
- **Migration risk:** Silent truncation of financial amounts beyond the 9-digit limit (only with boundary values, hence Medium severity).
- **Proposed Java solution:** `NUMERIC(12,2)` for all amounts and `BigDecimal` with `setScale(2, RoundingMode.UNNECESSARY)`; `Math`-exact: overflow = exception, never truncation.
- **Acceptance test:** Boundary test `AmountBoundaryTest`: 999999999.99 and 1000000000.00 for credit limit and approved amount: the second is not truncated and the balance is exact.

### INC-LAY-03 — COTRN02C: amount with 9 integer digits displayed in an 8-digit field

- **Severity:** Medium  
- **Category:** Layout/PIC
- **Description:** TRAN-AMT is S9(09)V99 and WS-TRAN-AMT-N S9(9)V99, but the display field WS-TRAN-AMT-E is `+99999999.99` (8 integer digits): MOVE TRAN-AMT TO WS-TRAN-AMT-E loses the highest digit; the same editing `+99999999.99` is in COBIL00C and others.
- **Evidence:**
  - app/cbl/COTRN02C.cbl:58-59 — `WS-TRAN-AMT-N PIC S9(9)V99` / `WS-TRAN-AMT-E PIC +99999999.99`
  - app/cbl/COTRN02C.cbl:481 — `MOVE TRAN-AMT TO WS-TRAN-AMT-E`
  - app/cpy/CVTRA05Y.cpy:10 — `TRAN-AMT PIC S9(09)V99`
- **Command that found it:** `bash extras.sh` section LAY-02/`rg -n 'WS-TRAN-AMT' app/cbl/COTRN02C.cbl app/cbl/COBIL00C.cbl`
- **Migration risk:** Displayed amount different from the recorded amount for values ≥ 100,000,000.00.
- **Proposed Java solution:** DTO with `BigDecimal` and locale-aware formatting; an explicit functional limit (e.g. max 9 integer digits) validated on input.
- **Acceptance test:** Test `TransactionAmountDisplayTest`: 123456789.01 displayed in full; 1000000000.00 rejected on input with a message.

### INC-LAY-04 — Export record: same fields in COMP/COMP-3, in DISPLAY in the master

- **Severity:** Low  
- **Category:** Layout/PIC
- **Description:** CVEXPORT uses COMP and COMP-3 (e.g. EXP-CUST-ID 9(9) COMP, EXP-ACCT-CURR-BAL S9(10)V99 COMP-3, EXP-SEQUENCE-NUM 9(9) COMP) where the master records use DISPLAY.
- **Evidence:**
  - app/cpy/CVEXPORT.cpy:25 — `EXP-CUST-ID ... COMP`
  - app/cpy/CVEXPORT.cpy:50 — `EXP-ACCT-CURR-BAL ... COMP-3`
  - app/cpy/CVACT01Y.cpy:7 — `ACCT-CURR-BAL PIC S9(10)V99`
- **Command that found it:** `python3 c6_field_families.py` → out/c6_field_families.tsv
- **Migration risk:** The export file is binary: goldens must be compared at byte level and value level.
- **Proposed Java solution:** Tested codec `PackedDecimalCodec`; export/import in Java as an explicit format (JSON/CSV) or a compatible binary with compatibility tests.
- **Acceptance test:** Test `ExportCodecTest`: 20 values (zero, negative, maximum) encoded and re-read with `BigDecimal.compareTo == 0`; bytes compared with the golden record of the EXPORT.DATA.PS file.

### INC-DAT-01 — Duplicate EBCDIC dataset, not referenced

- **Severity:** Low  
- **Category:** Data/Fixtures
- **Description:** AWS.M2.CARDDEMO.ACCDATA.PS is byte-for-byte identical to AWS.M2.CARDDEMO.ACCTDATA.PS (same SHA-256) and no file outside app/data cites it.
- **Evidence:**
  - app/data/EBCDIC/AWS.M2.CARDDEMO.ACCDATA.PS and ...ACCTDATA.PS — SHA-256 `23167cdff65ca6df...` (both, 15000 byte)
  - `rg -n 'ACCDATA' . --glob '!app/data/**'` → no results
- **Command that found it:** `bash extras.sh` section DAT-01; out/c8_data_duplicates.tsv
- **Migration risk:** Risk of loading the wrong dataset as an oracle by mistake.
- **Proposed Java solution:** A single fixture `accounts.golden` with a recorded hash; the duplicate excluded with a note.
- **Acceptance test:** Test `FixtureIntegrityTest`: the SHA-256 of every fixture matches the value versioned in `fixtures.sha256`.

### INC-DAT-02 — Non-uniform ASCII fixtures: cardxref without filler and CRLF lines in three files

- **Severity:** Medium  
- **Category:** Data/Fixtures
- **Description:** cardxref.txt has 36-character lines while the CARD-XREF-RECORD record is 50 bytes (the 14 bytes of FILLER are missing; the EBCDIC file is 2500 bytes = 50×50). tcatbal.txt (49 lines out of 50), trancatg.txt (18 out of 18) and trantype.txt (6 out of 7) end with CR+LF, the other files with LF only.
- **Evidence:**
  - app/cpy/CVACT03Y.cpy:5-8 — XREF 16+9+11+FILLER 14 = 50 byte
  - out/c8_data_ascii.tsv — `cardxref.txt 50 lines, length 36`; `tcatbal.txt CR=49`, `trancatg.txt CR=18`, `trantype.txt CR=6`
  - app/data/EBCDIC/AWS.M2.CARDDEMO.CARDXREF.PS — 2500 byte
- **Command that found it:** `bash extras.sh` section DAT-02; `python3 c8_misc.py` → out/c8_data_ascii.tsv
- **Migration risk:** A fixed-length loader misreads cardxref and includes `\r` in the final fields of the other three files; goldens from the ASCII files diverge from those from the EBCDIC ones.
- **Proposed Java solution:** A loader that normalizes line endings (`strip CR`) and pads with spaces up to the record length; goldens are generated from the COBOL (EBCDIC format) and not from the ASCII.
- **Acceptance test:** Test `FixtureLoaderTest`: every ASCII file after loading produces records of the layout length (300/150/50/500/350/50/60/60) and no `\r`.

### INC-NAM-01 — WS-PGMNAME 'IMSUNLOD' differs from the PROGRAM-ID in three programs

- **Severity:** Low  
- **Category:** Naming/Duplicates
- **Description:** PAUDBLOD, PAUDBUNL and DBUNLDGS declare WS-PGMNAME = 'IMSUNLOD' instead of their own name.
- **Evidence:**
  - app/app-authorization-ims-db2-mq/cbl/PAUDBLOD.CBL:54 e PAUDBUNL.CBL:54 — `WS-PGMNAME ... VALUE 'IMSUNLOD'.`
  - app/app-authorization-ims-db2-mq/cbl/DBUNLDGS.CBL:58 — idem
- **Command that found it:** `python3 c8_misc.py` → out/c8_naming_programs.tsv; `bash extras.sh` section NAM-01
- **Migration risk:** Logs and abends report a wrong program name.
- **Proposed Java solution:** The job name is taken from `spring.batch.job.name`, never from a constant.
- **Acceptance test:** Test `JobNameInLogsTest`: every job logs its own name.

### INC-NAM-02 — Naming prefixes not respected

- **Severity:** Low  
- **Category:** Naming/Duplicates
- **Description:** Empirical rule observed on the rest of the repo (not declared by the README: `rg -i 'naming|convention' README.md` empty): CICS programs = CO*, batch = CB*. Exceptions: COBSWAIT and COBTUPDT (batch with a CO prefix) and PAUDBLOD, PAUDBUNL, DBUNLDGS (IMS batch without the CB prefix).
- **Evidence:**
  - out/c8_naming_programs.tsv — 5 rows with outcome `batch senza prefisso CB/CS`
- **Command that found it:** `python3 c8_misc.py` → out/c8_naming_programs.tsv
- **Migration risk:** No functional impact: automatic classification by prefix (e.g. in the partitioning) gets these files wrong.
- **Proposed Java solution:** In the port the classification uses evidence (`EXEC CICS`, `SELECT ... ASSIGN`) and not prefixes.
- **Acceptance test:** Test `ProgramClassificationTest`: classification by evidence produces 5 batch programs in the exceptions.

### INC-NAM-03 — Typo EXPIRAION in field names

- **Severity:** Low  
- **Category:** Naming/Duplicates
- **Description:** The field is named ACCT-EXPIRAION-DATE / CARD-EXPIRAION-DATE (56 occurrences in 12 non-markdown files) instead of EXPIRATION; the correct form does not appear in the sources.
- **Evidence:**
  - app/cpy/CVACT01Y.cpy:11 — `ACCT-EXPIRAION-DATE PIC X(10)`
  - app/cpy/CVACT02Y.cpy:9 — `CARD-EXPIRAION-DATE PIC X(10)`
- **Command that found it:** `bash extras.sh` section NAM-03: `rg -c 'EXPIRAION' app --glob '!*.md'`
- **Migration risk:** No runtime impact; the names propagate to DTOs and columns if copied.
- **Proposed Java solution:** Corrected names (`expirationDate`, column `expiration_date`) with a legacy→new mapping table in `field-mapping.csv`.
- **Acceptance test:** Test `FieldMappingTest`: every legacy field has a new name; no Java name contains 'EXPIRAION'.

### INC-NAM-04 — Two copybooks define CUSTOMER-RECORD (CUSTREC and CVCUS01Y)

- **Severity:** Low  
- **Category:** Naming/Duplicates
- **Description:** Identical layout (500 bytes) except for the name of one field: CUST-DOB-YYYYMMDD in CUSTREC versus CUST-DOB-YYYY-MM-DD in CVCUS01Y. CBSTM03A uses CUSTREC, all the other 10 programs use CVCUS01Y. CUSTREC contains 36 TAB characters.
- **Evidence:**
  - app/cbl/CBSTM03A.CBL:55 — `COPY CUSTREC.`
  - app/cpy/CVCUS01Y.cpy:19 — `CUST-DOB-YYYY-MM-DD                     PIC X(10)`
  - app/cpy/CUSTREC.cpy:19 — `CUST-DOB-YYYYMMDD                       PIC X(10)`
  - out/c8_duplicate_01_names.tsv — `CUSTOMER-RECORD ... LAYOUT-DIVERSO`
- **Command that found it:** `python3 c8_misc.py` → out/c8_duplicate_01_names.tsv; `bash extras.sh` section NAM-04
- **Migration risk:** Future divergence of the two layouts; the TABs may break column-based parsing tools.
- **Proposed Java solution:** A single `CustomerRecord` generated from one source; mapping to `customer.date_of_birth (date)`.
- **Acceptance test:** Test `CustomerLayoutTest`: the 500 bytes of custdata.txt are read with a single layout; the date of birth is in the format YYYY-MM-DD.

### INC-NAM-05 — Same VSAM files with different DD names across programs

- **Severity:** Low  
- **Category:** Naming/Duplicates
- **Description:** Transactions: TRANFILE (CBTRN01C/02C/03C), TRANSACT (CBACT04C, CBEXPORT), TRNXFILE (CBSTM03B). Cross-reference: XREFFILE (6 programs) versus CARDXREF (CBTRN03C). The alternative DD XREFFIL1 in INTCALC.jcl instead follows the COBOL convention for the alternate-index path (it is not an inconsistency).
- **Evidence:**
  - app/cbl/CBTRN03C.cbl:29,33 — `ASSIGN TO TRANFILE` / `ASSIGN TO CARDXREF`
  - app/cbl/CBACT04C.cbl:53 — `ASSIGN TO TRANSACT`
  - app/cbl/CBSTM03B.CBL:31 — `ASSIGN TO TRNXFILE`
  - app/cbl/CBTRN02C.cbl:34,40 — `TRANFILE` / `XREFFILE`
- **Command that found it:** `bash extras.sh` section NAM-05; `python3 c4_dd_files.py` → out/c6_fd_stdout.txt (via c6_layouts.py) / out/c4_dd_vs_select.tsv
- **Migration risk:** The DD→dataset mapping must be kept per job; configuration errors if a single name is used.
- **Proposed Java solution:** Unique logical repository names (`TransactionRepository`, `CardXrefRepository`) and a DD→repository mapping in the migration plan.
- **Acceptance test:** Test `DdMappingTest`: every DD used by the JCL appears in `dd-mapping.csv` with repository and organization (VSAM/PS).

### INC-NAM-06 — Copybook UNUSED1Y never included and duplicate of CSUSR01Y

- **Severity:** Low  
- **Category:** Naming/Duplicates
- **Description:** UNUSED1Y (80 bytes) has the same field sequence X(8), X(20), X(20), X(8), X(1), X(23) as CSUSR01Y and is not included by any program (neither with COPY nor with EXEC SQL INCLUDE).
- **Evidence:**
  - app/cpy/UNUSED1Y.cpy:1-7 — `01 UNUSED-DATA.` ... `05 UNUSED-FILLER PIC X(23).`
  - app/cpy/CSUSR01Y.cpy:17-23 — `01 SEC-USER-DATA.` same fields
  - out/c8_copybooks_unused.tsv — only `UNUSED1Y`
- **Command that found it:** `python3 c8_misc.py` → out/c8_copybooks_unused.tsv
- **Migration risk:** Dead code; risk of mistaking it for the user layout.
- **Proposed Java solution:** Do not port UNUSED1Y; use only `UserSecurityRecord` derived from CSUSR01Y.
- **Acceptance test:** Test `DeadCopybookTest`: the list of copybooks that are not included is exactly {UNUSED1Y}.

## Open points (suspicions or not verifiable from the code alone)

- **PA-01** — COPAUA0C:63 receives the amount in an X(13) field, while the edited PA-RQ-TRANSACTION-AMT (`+9(10).99`) occupies 14 characters. The real format sent by the client is unknown (client absent, INC-MQ-12): it cannot be said whether truncation happens. To be verified with the client or with a sample message.
- **PA-02** — After a critical error, does `EXEC CICS RETURN` without an explicit rollback (COPAUA0C:1021) lead to a commit or a backout of the unit of work? It depends on CICS semantics and must be verified by execution; it affects the severity of the possible partial IMS update (summary updated at :790, detail at :791).
- **PA-03** — `CSSL` is used as a TD queue but is not defined in the repo CSDs; it is presumed to be a queue provided by CICS (external note, not verified).
- **PA-04** — Effect of the TRANSID attribute on a duplicated DEFINE PROGRAM (INC-DEP-10): not verifiable from the code alone.
- **PA-05** — The duplicate step names (INC-DEP-04) make the JCL invalid according to the JCL rules (external note); no job was executed here.
- **PA-06** — Default values of MQGMO/MQPMO/MQMD (request persistence, structure version, CCSID) in the CMQ* copybooks are not available (INC-MQ-13).
- **PA-07** — COPAUS1C:368 performs XCTL to CDEMO-TO-PROGRAM, a value that cannot be resolved statically (the only unresolved dynamic target); also 5 MAP/MAPSET references via CCARD-NEXT-MAP/-MAPSET are not resolved statically. To be verified with a trace or a characterization test.
- **PA-08** — The whole analysis is static: no COBOL program or job was executed; runtime effects (commit/backout, abend, actual message lengths) are inferences marked as such.
- **PA-09** — The naming rule of INC-NAM-02 is empirical (majority in the repo): the README does not declare a convention.

## Checks without inconsistencies

List of the requested checks that produced no entries (with the output that proves it):

- XCTL/LINK: all 135 targets resolved statically have status `OK/CSD` (source and DEFINE PROGRAM present); 1 dynamic row unresolved (out/c3_xctl_link.tsv, PA-07).
- COPY: all copybooks of the repo are resolved; the missing ones are only the vendor ones (INC-MQ-13, INC-DEP-07).
- BMS: 21 mapsets, all with `DFHMSD TYPE=FINAL`, symbolic copybook, DEFINE MAPSET in the CSD and a program that uses them (out/c5_bms.tsv); MAP/MAPSET names of SEND/RECEIVE consistent with DFHMSD/DFHMDI (out/c5_map_usage.tsv, except the 5 dynamic ones of PA-07).
- CICS files: all literal file names assigned (`rg -n "VALUE '(ACCTDAT|CARDDAT|CARDAIX|CCXREF|CXACAIX|CUSTDAT|TRANSACT|USRSEC)" app`) match the 8 `DEFINE FILE` of app/csd/CARDDEMO.CSD (ACCTDAT, CARDAIX, CARDDAT, CCXREF, CUSTDAT, CXACAIX, TRANSACT, USRSEC); the script resolves only the LIT-* variables (out/c3_transid_file_queue_refs.tsv), the rest is verified with rg.
- TRANSID/PROGRAM: for the 19 programs with WS-TRANID in the source the value matches the transaction defined in the CSD (out/c3_transid_vs_csd.tsv).
- Record lengths: for ACCT 300, CARD 150, XREF 50, CUST 500, TRAN 350, TCATBAL 50, DISCGRP 50, TRANTYPE 60, TRANCATG 60, USRSEC 80, EXPORT 500 the length computed from the copybooks matches the RECORDSIZE of the IDCAMS (out/c6_idcams_defines.tsv) and the size of the EBCDIC files is an exact multiple of the record (e.g. DALYTRAN 105000 = 300×350, EXPORT 250000 = 500×500).
- Keys and offsets: SORT symbols of TRANREPT (TRAN-CARD-NUM 263/16, TRAN-PROC-DT 305/10), transactions AIX KEYS(26 304), cards AIX KEYS(11 16), xref AIX KEYS(11,25) (XREFFILE.jcl:74, comma syntax not read by the script), EXPORT KEYS(4 28) match the offsets computed from the copybooks.
- Scheduler: all members cited by CardDemo.ca7 and CardDemo.controlm exist as JCL (out/c8_scheduler_vs_jcl.tsv).
- Batch programs without a direct JCL but not orphans: CBSTM03B (only CALL from CBSTM03A, DDs defined in CREASTMT STEP040), CSUTLDTC (CALL from CSUTLDPY), CBPAUP0C/PAUDBLOD/PAUDBUNL/DBUNLDGS (DFSRRC00 PARM), COBTUPDT (RUN PROGRAM in MNTTRDB2).
- DDs without SELECT that are not inconsistencies: STEPLIB/SYSPRINT/SYSOUT/SYSIN, IMS DDs (DFSVSAMP, IMSLOGR, IMSERR, DDPAUTP0/X0) and XREFFIL1 (AIX path for the alternate key).

## Check execution (log of the last `run.sh`)

```
start: 2026-11-28 12:09:36 CET
clone commit: 59cc6c2 | git status --short (lines): 0
c2 missing: 63 | jcl programs absent: 0
clone git status (lines) after the analysis: 0
end: 2026-11-28 12:09:41 CET
output-fingerprint: 888886d67ed2ec53
```

## How to repeat

```bash
cd analysis/inconsistency-evidence
bash run.sh                       # regenerates out/*.tsv, out/*.txt (read-only on the clone; optional: bash run.sh /path/to/clone)
```

Scripts and what they produce (all standard-library Python 3, except the ripgrep commands `rg` in `mq_checks.sh` and `extras.sh`):

| Script | Check | Output |
|---|---|---|
| `c1_copy_jcl.py` | missing COPYs, JCL→absent programs, programs without JCL | out/c2_copy_all.tsv, c2_copy_missing.tsv, c1_jcl_exec.tsv, c1_programs_vs_jcl.tsv |
| `c3_cics_csd_bms.py` | XCTL/LINK, TRANSID, file/TDQ CICS, CSD↔sorgenti, BMS | out/c3_*.tsv, c5_*.tsv |
| `c4_dd_files.py` | JCL DD↔SELECT, executed batch programs, IDCAMS KEYS/RECORDSIZE | out/c4_*.tsv, c6_idcams_defines.tsv |
| `cobol_layout.py + c6_layouts.py` | record lengths from copybooks and FDs | out/c6_copybook_01_lengths.tsv, c6_fd_records.tsv |
| `c6_pic_conflicts.py, c6_field_families.py` | different PICs for the same name / field family | out/c6_pic_conflicts.tsv, c6_field_families.tsv |
| `c7_readme.py` | README↔CSD/JCL tables, undocumented JCL | out/c7_*.tsv |
| `c8_misc.py` | duplicate JCL steps, procs, unused/duplicate copybooks, naming, scheduler, fixtures | out/c8_*.tsv |
| `mq_checks.sh` | exact rg for INC-MQ-* | out/mq_checks.txt |
| `extras.sh` | exact rg/sed for the other entries | out/extras.txt |
| `verify_evid.py` | checks that every file:line citation and text of this register exists in the clone (±1 line) | out/verify_evid.txt |

Thresholds and rules used: no statistical numeric threshold; the comparisons are exact equalities (name, length in bytes, normalized PIC). Record lengths are computed from `cobol_layout.py` (DISPLAY = 1 byte per PIC symbol, COMP-3 = ⌈(digits+1)/2⌉, COMP = 2/4/8 bytes; REDEFINES does not sum; OCCURS = maximum). Limits declared in the script: no SYNC, no OCCURS DEPENDING ON, COPY with REPLACING not expanded.

Reproducibility: two consecutive runs of `run.sh` produce the same fingerprint of the outputs (`impronta-output` printed at the end).
