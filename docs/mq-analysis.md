# CardDemo – Presence and use of MQ (IBM MQ / MQSeries) – read-only report

> English translation of the original Italian report `docs/mq-analysis.md`. Content is unchanged; literal COBOL/JCL quotations are kept as in the source.

- Repo: aws-samples/aws-mainframe-modernization-carddemo, existing clone `<upstream-clone>` (used read-only; `git status --short` = 0 lines before and after)
- Analysed commit: `59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e` (commit date 2025-10-16 14:14:30 -0500)
- All `file:line` references are relative to `<upstream-clone>` and use the real line number of the file (not the COBOL sequence column 1-6).
- Raw evidence saved next to the original report: `rg-broad-raw.txt` (689 lines), `rg-broad-counts.txt`, `rg-readme.txt` (see `analysis/mq/` in this repository).

## 1. Short answer

**Yes, MQ is present, but only in two optional modules.** The core (app/cbl, app/jcl, app/cpy, app/bms, app/csd, app/proc, app/ctl) contains no reference to MQ (`rg -il '\bMQ|MQPUT|MQGET|CMQ' app/cbl app/jcl app/cpy app/bms app/csd app/proc app/ctl` → no results).

| Module | MQ? | MQ programs |
|---|---|---|
| `app/app-vsam-mq` | yes | CODATE01 (trans. CDRD), COACCT01 (trans. CDRA) |
| `app/app-authorization-ims-db2-mq` | yes | COPAUA0C (trans. CP00); the others (COPAUS0C/1C/2C, CBPAUP0C) do NOT use MQ |
| `app/app-transaction-type-db2` | **no** | none (only DB2 + CICS SYNCPOINT) |

**The module `app-transaction-type-db2-mq` does NOT exist.** The real names under `app/` are: `app-authorization-ims-db2-mq`, `app-transaction-type-db2`, `app-vsam-mq` (plus the base part). The README of the transaction-type-db2 module does not mention MQ (`app/app-transaction-type-db2/README.md:131` only talks about CICS commit/rollback with SQLCA).

There are no MQ definition files (`.mqsc`, DEFINE QLOCAL, trigger, backout queue) in the repo, apart from the README fragments (see §6). The IBM copybooks `CMQV, CMQMDV, CMQODV, CMQGMOV, CMQPMOV, CMQTML` are included with `COPY` but are NOT in the repo (`rg -il CMQ` finds only the 3 programs). There is also a sample JCL to compile CICS+IMS+MQ programs: `samples/jcl/IMSMQCMP.jcl:19` ("Sample IMS MQ CICS COBOL Compile JCL"), which refers to a program `IMSMQPGM` (line 30) that is not in the repo.

## 2. Module `app-vsam-mq` (CODATE01, COACCT01)

### What it does
MQ request/reply handled by CICS programs started by an MQ **trigger** (`EXEC CICS RETRIEVE INTO(MQTM)` reads the trigger message and derives the queue name from it, `CODATE01.cbl:140-147`, `COACCT01.cbl:191-198`).
- CDRD / CODATE01: for each input message it replies with the system date/time (`CODATE01.cbl:343-356`, string `'SYSTEM DATE : '`…). It does not inspect the request content (no `IF WS-FUNC` in the program).
- CDRA / COACCT01: if the request has `WS-FUNC = 'INQA'` and `WS-KEY > ZEROES` (`COACCT01.cbl:393`) it does `EXEC CICS READ DATASET('ACCTDAT ')` (VSAM, `COACCT01.cbl:396-404`) and replies with the account data; NOTFND → text message 'INVALID REQUEST PARAMETERS' (428-435); any other error → error queue and end (437-445). **VSAM read-only: no REWRITE/WRITE.**

### Queues (real names from the code)
| Role | Name | Source |
|---|---|---|
| Input | not fixed: `MQTM-QNAME` from the trigger message | `CODATE01.cbl:146`, `COACCT01.cbl:197` |
| Reply CODATE01 | `CARD.DEMO.REPLY.DATE` (hardcoded) | `CODATE01.cbl:147` |
| Reply COACCT01 | `CARD.DEMO.REPLY.ACCT` (hardcoded) | `COACCT01.cbl:198` |
| Errors | `CARD.DEMO.ERROR` (hardcoded) | `CODATE01.cbl:243`, `COACCT01.cbl:294` |

The README declares different queues (`CARDDEMO.REQUEST.QUEUE`, `CARDDEMO.RESPONSE.QUEUE`, `DEFINE MQQUEUE(CARDREQ/CARDRES)`: `app/app-vsam-mq/README.md:53-54,70-72`). **The README does not match the code**: the `CARD.DEMO.*` names appear only in the sources, and `CARDREQ/CARDRES` are not referenced by any program.

### Pattern
Request/reply via trigger: GET (with WAIT) → process → PUT reply → loop until NO_MSG_AVAILABLE. `MQPUT1` is not used, but `MQOPEN`+`MQPUT`. No explicit `MQCONN`/`MQDISC` (`MQ-HCONN` stays 0, `CODATE01.cbl:44`): the connection is implicit (CICS-MQ adapter) – this is known from IBM documentation, not proven by the repo.

### Sync options
- GET: `MQGMO-SYNCPOINT + MQGMO-FAIL-IF-QUIESCING + MQGMO-CONVERT + MQGMO-WAIT`, WAITINTERVAL 5000 ms (`CODATE01.cbl:286,296-299`; `COACCT01.cbl:337,347-350`).
- PUT reply and PUT error: `MQPMO-SYNCPOINT + MQPMO-DEFAULT-CONTEXT + MQPMO-FAIL-IF-QUIESCING` (`CODATE01.cbl:379-381,416-418`; `COACCT01.cbl:475-477,512-514`).
- OPEN: input `MQOO-INPUT-SHARED + SAVE-ALL-CONTEXT`, output `MQOO-OUTPUT + PASS-ALL-CONTEXT` (`CODATE01.cbl:178-180,212-214,247-249`).

### Commit / rollback
- The only explicit commit: `EXEC CICS SYNCPOINT` at the start of each iteration of `4000-MAIN-PROCESS` (`CODATE01.cbl:275-277`, `COACCT01.cbl:326-328`), i.e. GET+PUT of the previous message are in the same UOW and are committed before the next GET. The first message is read before the loop (`3000-GET-REQUEST` called from `1000-CONTROL`); the last one is committed by `EXEC CICS RETURN` (`CODATE01.cbl:453`, `COACCT01.cbl:549`).
- **No `SYNCPOINT ROLLBACK`, no MQBACK/MQCMIT in these programs** (`rg -n 'ROLLBACK|MQCMIT|MQBACK' app/app-vsam-mq/cbl` → no results).
- Errors go to `9000-ERROR` (PUT on the error queue with SYNCPOINT) and then `8000-TERMINATION` → `EXEC CICS RETURN` (`CODATE01.cbl:405-454`). Since the task ends normally, the UOW is normally committed (inference on CICS semantics, see §7).

### Backout queue / backout count
**Not handled.** `rg -in 'BACKOUTCOUNT|BOQ|BOTHRESH|DEADQ|POISON' app/app-vsam-mq app/app-authorization-ims-db2-mq` finds nothing (the only occurrences of "BACKOUT" in the repo are `ACTION(BACKOUT)` in the CSD definitions of the transactions, e.g. `app/app-vsam-mq/csd/CRDDEMOM.csd`, which concerns the abend of the CICS task, not MQ). The only analogous mechanism is the application queue `CARD.DEMO.ERROR` with a text error message (it is not an MQ backout/dead-letter queue).

## 3. Module `app-authorization-ims-db2-mq` (COPAUA0C)

### What it does
Card authorization processing (emulated POS → MQ → CICS): trigger CP00 (`app/app-authorization-ims-db2-mq/csd/CRDDEMO2.csd`, TRANSACTION(CP00) PROGRAM(COPAUA0C)); README: `README.md:71-75`, `README.md:285` (root) "MQ trigger, request and response". Diagram: `diagrams/auth_flow.png` (Lambda → request queue → trigger → CICS COBOL → reply queue; writes IMS; reads VSAM).

Flow (`COPAUA0C.cbl`):
1. `EXEC CICS RETRIEVE INTO(MQTM)` → request queue name and trigger data (233-240); WAIT 5000 ms (242).
2. `MQOPEN` input `MQOO-INPUT-SHARED` (260-262); error → ERR-CRITICAL `M001` and terminate (273-282).
3. Loop (`2000-MAIN-PROCESS`, 326-344): extracts CSV (UNSTRING on ',' 354-374), `5000-PROCESS-AUTH`, `SYNCPOINT`, then next GET; at most `WS-REQSTS-PROCESS-LIMIT` = 500 messages per task (40, 339).
4. `5000-PROCESS-AUTH` (438-466): reads VSAM (XREF `CCXREF`, ACCT `ACCTDAT`, CUST `CUSTDAT`, 5100-5300), reads IMS (summary/profile), `6000-MAKE-DECISION`, **`7100-SEND-RESPONSE` (461)** and only **after** `8000-WRITE-AUTH-TO-DB` (464): `REPL/ISRT` IMS summary (824-834) and `ISRT` IMS detail (913-919).

### Queues
| Role | Name | Source |
|---|---|---|
| Requests | from trigger (`MQTM-QNAME`); real name only in the README: `AWS.M2.CARDDEMO.PAUTH.REQUEST` | `COPAUA0C.cbl:238`; `app/app-authorization-ims-db2-mq/README.md` ("MQ Configuration" table) |
| Reply | from `MQMD-REPLYTOQ` of the request (dynamic, no fixed name in the code); README: `AWS.M2.CARDDEMO.PAUTH.REPLY` | `COPAUA0C.cbl:413-414,742` |
| Errors | no error queue: `EXEC CICS WRITEQ TD QUEUE('CSSL')` (CICS TD queue, not MQ) | `COPAUA0C.cbl:1001-1006` |

### Pattern
Trigger + request/reply with **correlation**: `MQMD-CORRELID` of the request copied into the reply (411-412, 745); `MQMD-MSGTYPE = MQMT-REPLY` (744); `MQMD-MSGID = MQMI-NONE` (new msgid, 746). Reply with **`MQPUT1`** (758), non-persistent (`MQPER-NOT-PERSISTENT`, 749), **expiry 50** (750, unit of tenths of a second = 5 s per MQ semantics: note external to the repo), format `MQFMT-STRING` (751).
Formats (CSV, fields in order): request 18 fields, see UNSTRING `COPAUA0C.cbl:354-373`; reply `CARD,TRANSACTION-ID,AUTH-ID,RESP-CODE,RESP-REASON,APPROVED-AMT,` (722-731; amount with picture `-zzzzzzzzz9.99`, line 66).

### Sync options
- GET: `MQGMO-NO-SYNCPOINT + MQGMO-WAIT + MQGMO-CONVERT + MQGMO-FAIL-IF-QUIESCING` (`COPAUA0C.cbl:389-391`).
- PUT reply: `MQPMO-NO-SYNCPOINT + MQPMO-DEFAULT-CONTEXT` (753-754).

**→ In this module the MQ operations are OUTSIDE the CICS unit of work** (immediate autocommit of GET and PUT1).

### Commit / rollback
- `EXEC CICS SYNCPOINT` after each message (334-336): commits only IMS (and VSAM reads; no VSAM update in the program). After the syncpoint `IMS-PSB-NOT-SCHD` is set (337) and the PSB is rescheduled for every message (`1200-SCHEDULE-PSB`, 443).
- No `EXEC SQL`, `MQCMIT`, `MQBACK`, `ROLLBACK`, `CHKP` in COPAUA0C (`rg -n 'EXEC SQL|ROLLBACK|MQCMIT|MQBACK|CHKP' COPAUA0C.cbl` → no results). DB2 is not touched by this program.
- Errors: `9500-LOG-ERROR` writes to TD `CSSL`; if `ERR-CRITICAL` → `9990-END-ROUTINE` → `9000-TERMINATE` (TERM PSB, MQCLOSE) → `EXEC CICS RETURN` (983-1023). No explicit rollback before.

### Backout / backout count
Not handled (no `BACKOUTCOUNT`, no backout/dead-letter queue, no `MQCMIT/MQBACK`). There is no CSD/MQSC with `BOQNAME/BOTHRESH` in the repo.

### Programs of the same module that do NOT use MQ but take part in the IMS+DB2 UOW
- `COPAUS1C` (CPVD) does `EXEC CICS LINK PROGRAM(WS-PGM-AUTH-FRAUD)` (248-252) → `COPAUS2C` does `INSERT/UPDATE CARDDEMO.AUTHFRDS` (DB2: `COPAUS2C.cbl:141-198,222-229`), then COPAUS1C does IMS `REPL` (525-528) and `EXEC CICS SYNCPOINT` (558) if ok, or `EXEC CICS SYNCPOINT ROLLBACK` (566-568) if DB2 or IMS fail (254-262, 539-540). Here IMS+DB2 are in the same CICS task, hence the same coordinated syncpoint. The README describes it as "Two-phase commit transactions across IMS DB and DB2" (`README.md:44`): the code confirms the use of a single CICS syncpoint; there is no explicit two-phase commit in the code (it is guaranteed by the environment).
- `CBPAUP0C` (batch purge): `EXEC DLI CHKP ID(WK-CHKPT-ID)` every N summaries (355; frequency from parameter, default 5 and 10: 201-205), no MQ.
- No program couples MQ and DB2 in the same unit: `rg -l 'EXEC SQL' app/app-authorization-ims-db2-mq/cbl` → only COPAUS2C (no MQ call).

## 4. Transactionality assessment (with evidence)

| # | Problem | Evidence | Assessment |
|---|---|---|---|
| T1 | **COPAUA0C: GET without syncpoint** → the message is removed from the queue immediately and is lost if the task fails after the GET (critical error, abend, crash) | `COPAUA0C.cbl:389` `MQGMO-NO-SYNCPOINT`; critical termination without rollback: 1008-1022 | Confirmed by the code. No recovery/re-read of the message. |
| T2 | **COPAUA0C: reply sent BEFORE writing to IMS, with NO-SYNCPOINT** → the requester may receive "approved" even if the IMS write fails or is not committed | `7100-SEND-RESPONSE` at line 461, `8000-WRITE-AUTH-TO-DB` at line 464; `MQPMO-NO-SYNCPOINT` 753; IMS errors `I003`/`I004` ERR-CRITICAL (840-846, 925-931) | Confirmed by the code (order of operations). |
| T3 | **COPAUA0C: partial IMS update possible** (summary updated, then detail fails) | `8400-UPDATE-SUMMARY` (790) then `8500-INSERT-AUTH` (791); failure → `9500-LOG-ERROR` → `EXEC CICS RETURN` (1008-1022), no `SYNCPOINT ROLLBACK` | The code does not roll back. Whether the outcome is commit or backout depends on the CICS semantics of `RETURN` at the normal end of a task (normally commit): **inference, not verified by execution** → open point P3. |
| T4 | **COPAUA0C: request consumed but no reply** when a critical error precedes `7100` (e.g. XREF read other than NOTFND) | `5100-READ-XREF-RECORD` WHEN OTHER → ERR-CRITICAL `C001` (501-512) → termination without reply | Confirmed; the requester times out, the message no longer exists (T1). |
| T5 | **Poison message without backout**: no backout count/threshold/backout queue, in any program. In COPAUA0C a malformed message does not cause repetition (already consumed), but is still processed with wrong fields: `UNSTRING` without `ON OVERFLOW` or validation | `COPAUA0C.cbl:354-374`; `rg 'BACKOUTCOUNT|BOQ|DEAD|POISON'` empty | Confirmed (absence). In CODATE01/COACCT01 the GET is under syncpoint but application errors go to the error queue and the task ends normally → the message is consumed anyway (no infinite loop, but no backout). |
| T6 | **VSAM-MQ**: GET + PUT reply in the same UOW (SYNCPOINT) | `CODATE01.cbl:296-299,379-381`; syncpoint `275-277` | Correct as an MQ UOW; there are no VSAM updates (COACCT01 only `READ`, 396), so there is no VSAM↔MQ coordination to protect. |
| T7 | **GET error other than NO_MSG_AVAILABLE**: error queue + terminate (CODATE01/COACCT01); CSSL log + terminate (COPAUA0C) | `CODATE01.cbl:330-335`; `COPAUA0C.cbl:419-429` | Handled, without retry. The error type in COPAUA0C is marked `ERR-CICS` even though it is an MQ error (421, copybook `CCPAUERY.cpy:35` has `ERR-MQ`) – classification inaccuracy. |
| T8 | **MQCC/MQRC return codes**: checked for MQOPEN/MQGET/MQPUT/MQCLOSE. Only `MQRC-NO-MSG-AVAILABLE` is distinguished; all other MQRCs are treated the same | `CODATE01.cbl:326-335`; `COPAUA0C.cbl:416-430`; in the PUTs only `MQCC-OK` is checked (`COPAUA0C.cbl:767`) | Confirmed. No specific handling of MQRC (e.g. queue full, quiescing, timeout). |
| T9 | **GET WAIT**: 5000 ms (`MQGMO-WAITINTERVAL`), fixed; the CICS task stays active 5 s after the last message; 500 msg/task limit only in COPAUA0C | `CODATE01.cbl:286`; `COPAUA0C.cbl:242,339` | Confirmed. |
| T10 | **Correlation id**: COPAUA0C copies request CORRELID → reply, new MSGID. CODATE01/COACCT01 copy **both MSGID and CORRELID** of the request into the reply (`MOVE SAVE-MSGID TO MQMD-MSGID`, `MOVE SAVE-CORELID TO MQMD-CORRELID`) | `COPAUA0C.cbl:745-746`; `CODATE01.cbl:373-374`; `COACCT01.cbl:469-470` | Different behaviours in the two modules. The pattern "CorrelId=MsgId of the request" is not implemented: the client must set the CORRELID itself. |
| T11 | **CODATE01/COACCT01 ignore `MQMD-REPLYTOQ`**: they read it and save it in `SAVE-REPLY2Q`, which is never used; the reply always goes to the hardcoded queue | `CODATE01.cbl:315,320,57` (only assignment, no read); `CODATE01.cbl:147` | Confirmed; coupling to fixed queue names. |

## 5. Risks for the Java migration (only those tied to what was found)

1. **Different delivery semantics between the two modules.** `app-vsam-mq` is at-least-once-by-syncpoint (GET+PUT in one UOW); `COPAUA0C` is at-most-once (GET and PUT1 without syncpoint, T1/T2). In Java (JMS `Session.SESSION_TRANSACTED` / transactional Spring `@JmsListener`) the default would be ack-after-commit: migrating "literally" changes the observable behaviour (possible duplicates and reply after commit). The target semantics must be decided explicitly and the characterization tests adapted.
2. **CICS coordinated UOW (VSAM/IMS/DB2) → PostgreSQL.** In COPAUA0C the IMS write and the MQ reply are not atomic (T2/T3). With PostgreSQL + broker there is no implicit coordinated syncpoint: either XA/JTA (fragile, costly), or the **transactional outbox + idempotent consumer** pattern (natural key: `PA-RQ-TRANSACTION-ID`/`MQMD-MSGID`). It must be decided whether the reply must go out after commit (safer than the legacy, but different).
3. **No backout/poison handling in the legacy** (T5): in Java a DLQ, a retry threshold and idempotency are needed that the legacy does not have; the "consume and lose" behaviour must not be replicated by mistake, but must be documented as an intentional difference. The CSV validation (UNSTRING without ON OVERFLOW, `COPAUA0C.cbl:354-374`) must be made explicit.
4. **Message format, EBCDIC, MQMD.** `MQFMT-STRING` payload with `MQGMO-CONVERT` (`COPAUA0C.cbl:390`, `CODATE01.cbl:298`): the IBM MQ client for Java converts CCSIDs; with an alternative (non-MQ) broker the EBCDIC↔UTF-8 conversion must be done by hand. In COACCT01 the reply contains DISPLAY numeric fields with non-separate sign and implied decimal point (`WS-ACCT-CURR-BAL PIC S9(10)V99`, `COACCT01.cbl:140-149`, moved into the alphanumeric `REPLY-MESSAGE`): the text produced will contain digits with sign **overpunch** and **no decimal separator** → the Java parser must reproduce it (use `BigDecimal`). In COPAUA0C the amount in the reply is instead formatted `-zzzzzzzzz9.99` (line 66): two different formats.
5. **MQMD and metadata**: the programs depend on MSGID/CORRELID/REPLYTOQ/PERSISTENCE/EXPIRY (T10, T11; COPAUA0C 744-751: expiry 50, non-persistent). With an alternative broker they must be mapped to JMS headers (`JMSCorrelationID`, `JMSReplyTo`, `JMSExpiration`, `JMSDeliveryMode`); the 24-byte MQ CORRELID does not coincide with JMS strings (byte/hex mapping to be defined).
6. **MQ/CICS trigger.** Start via trigger monitor (`EXEC CICS RETRIEVE INTO(MQTM)`, `CODATE01.cbl:140`) and the `WAIT 5000 ms` read + 500 messages per task limit have no direct equivalent: in Spring it becomes an always-on listener; the limit and the polling must be redefined. The input queue name is not in the code (it comes from the trigger) and the names in the READMEs do not match those in the code (§2).

## 6. Documentation / config: what it says and what cannot be verified

- `app/app-vsam-mq/README.md:50-73`: `DEFINE QLOCAL('CARDDEMO.REQUEST.QUEUE')`, `...RESPONSE.QUEUE`, `DEFINE MQCONN(MQ01)`, `DEFINE MQQUEUE(CARDREQ|CARDRES)`; message formats `DATE`/`ACCT` with `REQUEST-ID` (99-128). **Inconsistent with the code**: the code expects `WS-FUNC X(4)` (`'INQA'`) + `WS-KEY 9(11)` (`CODATE01.cbl`/`COACCT01.cbl`, group `REQUEST-MSG-COPY`), not `'ACCT'` + `REQUEST-ID`; and it replies with labelled text (`'ACCOUNT ID : '`…, `COACCT01.cbl:130-169`), not with `ACCOUNT-DATA X(300)`.
- `app/app-authorization-ims-db2-mq/README.md` ("MQ Configuration" and "MQ Message Formats" sections): request queue `AWS.M2.CARDDEMO.PAUTH.REQUEST`, reply `AWS.M2.CARDDEMO.PAUTH.REPLY`; the order of the CSV fields matches the UNSTRING of the code.
- No `.mqsc` file / `DEFINE QLOCAL` / CSD with MQCONN/MQQUEUE/PROCESS/trigger: `rg -il 'DEFINE QLOCAL|INITQ|CKTI|MQCONN|MQQUEUE|DEADQ|BOQNAME|BOTHRESH|HARDENBO'` → only `app/app-vsam-mq/README.md`. `app/scheduler/CardDemo.ca7` and `app/jcl/INTRDRJ1.JCL` contain "TRIGGER" but in the scheduler/JCL sense, not MQ.

## 7. Open points (not verifiable from the code alone)

- **P1** Content of the IBM `CMQ*` copybooks (default values of MQGMO/MQPMO/MQMD, including MQMD-PERSISTENCE of the request, structure version): they are not in the repo.
- **P2** Real queue definitions (trigger type, initiation queue, trigger process, CICS `MQCONN`/`MQQUEUE`, backout queue/threshold, persistence, MAXDEPTH): not in the repo; the READMEs are inconsistent with the code.
- **P3** Whether a critical error in COPAUA0C (`RETURN` without rollback) leads to commit or backout of the CICS UOW: it depends on CICS semantics and must be verified by execution; the code has no explicit rollback.
- **P4** The program `IMSMQPGM` cited by `samples/jcl/IMSMQCMP.jcl:30` does not exist in the repo.
- **P5** The client that sends the requests (Lambda/POS, `diagrams/auth_flow.png`) is not in the repo (README note: "The Cloud client component ... is not included"): format of MSGID/CORRELID/REPLYTOQ and client-side timeouts are unknown.
- **P6** MQ connection: no `MQCONN` in the code; assumed CICS-MQ adapter (external IBM note).
- **P7** No execution/test of the COBOL code: the whole analysis is static.

## 8. Commands used (repeatable)

All from `cd <upstream-clone>` (commit `59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e`); `rg` = ripgrep.

```bash
# 0. state and commit
git log -1 --format='%H %ci'; git status --short            # (empty)
ls app; find app/app-vsam-mq app/app-authorization-ims-db2-mq app/app-transaction-type-db2 -type f | sort

# 1. broad case-insensitive search (689 lines -> rg-broad-raw.txt)
P='\bMQ|MQSeries|WebSphere MQ|MQPUT|MQGET|MQOPEN|MQCLOSE|MQCONN|MQCMIT|MQBACK|MQOD|MQMD|MQGMO|MQPMO|CMQV|BACKOUT|SYNCPOINT|ROLLBACK|COMMIT'
rg -in --no-heading -g '!.git' -g '!*.png' -g '!*.dat' -g '!*.drawio' "$P" .
rg -ic -g '!.git' -g '!*.png' -g '!*.dat' -g '!*.drawio' "$P" . | sort -t: -k2 -nr    # count per file
rg -il 'mq|syncpoint|backout' --glob '!*.png' . | grep -v '^./.git/' | sort           # candidate files

# 2. the core does not use MQ
rg -il '\bMQ|MQPUT|MQGET|CMQ' app/cbl app/jcl app/cpy app/bms app/csd app/proc app/ctl app/app-transaction-type-db2   # no results (rc=1)

# 3. per-program detail (options, queues, sync)
rg -n -i "CALL 'MQ|MQPMO-|MQGMO-|MQOO-|MQCO-|SYNCPOINT|ROLLBACK|BACKOUT|EXEC CICS|EXEC SQL|MQRC-|WAITINTERVAL|MQMD-|CORREL|REPLY-QUEUE-NAME|ERROR-QUEUE-NAME|INPUT-QUEUE-NAME" \
   app/app-vsam-mq/cbl/CODATE01.cbl app/app-vsam-mq/cbl/COACCT01.cbl app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl
rg -n -i 'CODEDCHARSETID|ENCODING|BACKOUTCOUNT|MQMD-PERSISTENCE|MQMD-EXPIRY|MQMD-REPLYTOQ|MQPER|UNSTRING|ON OVERFLOW|MQMT' app/app-vsam-mq/cbl app/app-authorization-ims-db2-mq/cbl
rg -n -i 'DEADQ|DEAD|POISON|RETRY|BOQ' app/app-vsam-mq app/app-authorization-ims-db2-mq -g '*.cbl' -g '*.md'
rg -n 'SAVE-REPLY2Q|MQ-QUEUE-REPLY|MQCONN|MQDISC' app/app-vsam-mq/cbl/CODATE01.cbl
rg -n -i 'EXEC SQL|CHKP|ROLB|SYNCPOINT|EXEC DLI' app/app-authorization-ims-db2-mq/cbl/COPAUS1C.cbl app/app-authorization-ims-db2-mq/cbl/COPAUS2C.cbl app/app-authorization-ims-db2-mq/cbl/CBPAUP0C.cbl
rg -n 'EXEC SQL|ROLLBACK|MQCMIT|MQBACK|CHKP' app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl   # no results

# 4. config/definitions/docs
find . -path ./.git -prune -o \( -iname '*.mqsc' -o -iname '*mq*' -o -iname '*queue*' \) -print
rg -il -g '!.git' -g '!*.png' -g '!*.dat' 'DEFINE QLOCAL|TRIGGER|INITQ|CKTI|MQCONN|MQQUEUE|CSQ|PROCESS\(|DEADQ|BOQNAME|BOTHRESH|HARDENBO' .
rg -n -i 'MQ|SYNCPOINT|BACKOUT|ROLLBACK|COMMIT|DEFINE|QNAME|QLOCAL' app/app-vsam-mq/README.md app/app-authorization-ims-db2-mq/README.md
rg -il 'CMQ' .                                    # CMQ* copybooks not present
cat app/app-vsam-mq/csd/CRDDEMOM.csd app/app-authorization-ims-db2-mq/csd/CRDDEMO2.csd   # transactions CDRD/CDRA/CP00

# 5. line numbers with code
sed -n 'A,Bp' file | cut -c1-72 | awk -v s=A '{printf "%d:%s\n", NR+s-1, $0}'
```

Note: the COBOL sequence column (columns 73-80) was excluded with `cut -c1-72` when computing line numbers, for readability; the cited line numbers are the physical ones of the file.
