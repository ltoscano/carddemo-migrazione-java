      * Recording stubs for the IBM MQ API and for the three CICS
      * commands used by the CardDemo MQ programs. Not a queue manager:
      *  - MQGET reads the next request from DD MQIN (one 1000-byte
      *    payload per line) and returns MQRC 2033 at end of file;
      *  - MQPUT appends the message to the journal DD MQLOG;
      *  - CICSRETR (EXEC CICS RETRIEVE) returns a trigger message whose
      *    queue name is the value of env MQ_TRIGGER_QNAME;
      *  - CICSSYNC (EXEC CICS SYNCPOINT) writes a SYNC line;
      *  - CICSREAD (EXEC CICS READ DATASET ACCTDAT) reads DD ACCTDAT
      *    (indexed, key ACCT-ID 11) and returns RESP 0 or 13 (NOTFND).
      * Journal line layout (fixed, see acceptance/README.md):
      *   event X(4) ' ' queue X(48) ' ' msgid X(24) ' ' correlid X(24)
      *   ' ' payload X(1000)
       IDENTIFICATION DIVISION.
       PROGRAM-ID. MQOPEN.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 STUB-QTAB EXTERNAL.
          05 STUB-QN   PIC X(48) OCCURS 10.
          05 STUB-QCNT PIC 9(4) BINARY.
       LINKAGE SECTION.
       01 L-HCONN PIC S9(9) BINARY.
       01 L-OD.
          05 L-OBJNAME  PIC X(48).
          05 L-QMGR     PIC X(48).
       01 L-OPT  PIC S9(9) BINARY.
       01 L-HOBJ PIC S9(9) BINARY.
       01 L-CC   PIC S9(9) BINARY.
       01 L-RC   PIC S9(9) BINARY.
       PROCEDURE DIVISION USING L-HCONN L-OD L-OPT L-HOBJ L-CC L-RC.
           ADD 1 TO STUB-QCNT
           MOVE L-OBJNAME TO STUB-QN(STUB-QCNT)
           MOVE STUB-QCNT TO L-HOBJ
           MOVE 0 TO L-CC L-RC
           GOBACK.
       END PROGRAM MQOPEN.

       IDENTIFICATION DIVISION.
       PROGRAM-ID. MQCLOSE.
       DATA DIVISION.
       LINKAGE SECTION.
       01 L-HCONN PIC S9(9) BINARY.
       01 L-HOBJ PIC S9(9) BINARY.
       01 L-OPT  PIC S9(9) BINARY.
       01 L-CC   PIC S9(9) BINARY.
       01 L-RC   PIC S9(9) BINARY.
       PROCEDURE DIVISION USING L-HCONN L-HOBJ L-OPT L-CC L-RC.
           MOVE 0 TO L-CC L-RC
           GOBACK.
       END PROGRAM MQCLOSE.

       IDENTIFICATION DIVISION.
       PROGRAM-ID. MQJRNL.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT LOG-F ASSIGN TO 'MQLOG' ORGANIZATION LINE SEQUENTIAL.
       DATA DIVISION.
       FILE SECTION.
       FD LOG-F.
       01 LOG-REC PIC X(1104).
       WORKING-STORAGE SECTION.
       LINKAGE SECTION.
       01 L-LINE PIC X(1104).
       PROCEDURE DIVISION USING L-LINE.
      * Open/close per event: no file is left open when the legacy
      * program ends (the journal file must exist, empty, beforehand).
           OPEN EXTEND LOG-F
           WRITE LOG-REC FROM L-LINE
           CLOSE LOG-F
           GOBACK.
       END PROGRAM MQJRNL.

       IDENTIFICATION DIVISION.
       PROGRAM-ID. MQGET.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT IN-F ASSIGN TO 'MQIN' ORGANIZATION LINE SEQUENTIAL.
       DATA DIVISION.
       FILE SECTION.
       FD IN-F.
       01 IN-REC PIC X(1000).
       WORKING-STORAGE SECTION.
       01 IS-OPEN PIC X VALUE 'N'.
       01 EOF     PIC X VALUE 'N'.
       01 SEQ     PIC 9(8) VALUE 0.
       01 J-LINE.
          05 J-EVT  PIC X(4).
          05 FILLER PIC X VALUE SPACE.
          05 J-Q    PIC X(48).
          05 FILLER PIC X VALUE SPACE.
          05 J-MID  PIC X(24).
          05 FILLER PIC X VALUE SPACE.
          05 J-CID  PIC X(24).
          05 FILLER PIC X VALUE SPACE.
          05 J-PAY  PIC X(1000).
       01 STUB-QTAB EXTERNAL.
          05 STUB-QN   PIC X(48) OCCURS 10.
          05 STUB-QCNT PIC 9(4) BINARY.
       LINKAGE SECTION.
       01 L-HCONN PIC S9(9) BINARY.
       01 L-HOBJ  PIC S9(9) BINARY.
       01 L-MD.
          05 L-MSGID   PIC X(24).
          05 L-CORRID  PIC X(24).
          05 L-FORMAT  PIC X(8).
          05 L-CCSID   PIC S9(9) BINARY.
          05 L-REPLYQ  PIC X(48).
       01 L-GMO  PIC X(8).
       01 L-BLEN PIC S9(9) BINARY.
       01 L-BUF  PIC X(1000).
       01 L-DLEN PIC S9(9) BINARY.
       01 L-CC   PIC S9(9) BINARY.
       01 L-RC   PIC S9(9) BINARY.
       PROCEDURE DIVISION USING L-HCONN L-HOBJ L-MD L-GMO L-BLEN
                                L-BUF L-DLEN L-CC L-RC.
           IF IS-OPEN = 'N'
              OPEN INPUT IN-F
              MOVE 'Y' TO IS-OPEN
           END-IF
           IF EOF = 'N'
              READ IN-F AT END MOVE 'Y' TO EOF END-READ
              IF EOF = 'Y'
                 CLOSE IN-F
              END-IF
           END-IF
           IF EOF = 'Y'
              MOVE 2 TO L-CC
              MOVE 2033 TO L-RC
              MOVE 0 TO L-DLEN
              GOBACK
           END-IF
           ADD 1 TO SEQ
           MOVE SPACES TO L-MSGID L-CORRID
           STRING 'MSG' SEQ DELIMITED BY SIZE INTO L-MSGID
           STRING 'COR' SEQ DELIMITED BY SIZE INTO L-CORRID
           MOVE 'MQSTR   ' TO L-FORMAT
           MOVE 'ACCEPTANCE.REPLYTO' TO L-REPLYQ
           MOVE IN-REC TO L-BUF
           MOVE 1000 TO L-DLEN
           MOVE 0 TO L-CC L-RC
           MOVE 'GET ' TO J-EVT
           MOVE STUB-QN(L-HOBJ) TO J-Q
           MOVE L-MSGID TO J-MID
           MOVE L-CORRID TO J-CID
           MOVE IN-REC TO J-PAY
           CALL 'MQJRNL' USING J-LINE
           GOBACK.
       END PROGRAM MQGET.

       IDENTIFICATION DIVISION.
       PROGRAM-ID. MQPUT.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 J-LINE.
          05 J-EVT  PIC X(4).
          05 FILLER PIC X VALUE SPACE.
          05 J-Q    PIC X(48).
          05 FILLER PIC X VALUE SPACE.
          05 J-MID  PIC X(24).
          05 FILLER PIC X VALUE SPACE.
          05 J-CID  PIC X(24).
          05 FILLER PIC X VALUE SPACE.
          05 J-PAY  PIC X(1000).
       01 STUB-QTAB EXTERNAL.
          05 STUB-QN   PIC X(48) OCCURS 10.
          05 STUB-QCNT PIC 9(4) BINARY.
       LINKAGE SECTION.
       01 L-HCONN PIC S9(9) BINARY.
       01 L-HOBJ  PIC S9(9) BINARY.
       01 L-MD.
          05 L-MSGID   PIC X(24).
          05 L-CORRID  PIC X(24).
          05 L-FORMAT  PIC X(8).
          05 L-CCSID   PIC S9(9) BINARY.
          05 L-REPLYQ  PIC X(48).
       01 L-PMO  PIC X(4).
       01 L-BLEN PIC S9(9) BINARY.
       01 L-BUF  PIC X(1000).
       01 L-CC   PIC S9(9) BINARY.
       01 L-RC   PIC S9(9) BINARY.
       PROCEDURE DIVISION USING L-HCONN L-HOBJ L-MD L-PMO L-BLEN
                                L-BUF L-CC L-RC.
           MOVE 'PUT ' TO J-EVT
           MOVE STUB-QN(L-HOBJ) TO J-Q
           MOVE L-MSGID TO J-MID
           MOVE L-CORRID TO J-CID
           MOVE L-BUF TO J-PAY
           CALL 'MQJRNL' USING J-LINE
           MOVE 0 TO L-CC L-RC
           GOBACK.
       END PROGRAM MQPUT.

       IDENTIFICATION DIVISION.
       PROGRAM-ID. CICSSYNC.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 J-LINE PIC X(1104) VALUE 'SYNC'.
       PROCEDURE DIVISION.
           CALL 'MQJRNL' USING J-LINE
           GOBACK.
       END PROGRAM CICSSYNC.

       IDENTIFICATION DIVISION.
       PROGRAM-ID. CICSRETR.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 QN PIC X(48).
       LINKAGE SECTION.
       01 L-MQTM.
          05 L-STRUCID PIC X(4).
          05 L-VERSION PIC S9(9) BINARY.
          05 L-QNAME   PIC X(48).
          05 FILLER    PIC X(628).
       01 L-R1 PIC S9(8) COMP.
       01 L-R2 PIC S9(8) COMP.
       PROCEDURE DIVISION USING L-MQTM L-R1 L-R2.
           MOVE SPACES TO QN
           ACCEPT QN FROM ENVIRONMENT 'MQ_TRIGGER_QNAME'
           MOVE 'TM  ' TO L-STRUCID
           MOVE 1 TO L-VERSION
           MOVE QN TO L-QNAME
           MOVE 0 TO L-R1 L-R2
           GOBACK.
       END PROGRAM CICSRETR.

       IDENTIFICATION DIVISION.
       PROGRAM-ID. CICSREAD.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT A-F ASSIGN TO 'ACCTDAT' ORGANIZATION INDEXED
              ACCESS MODE RANDOM RECORD KEY A-KEY FILE STATUS A-ST.
       DATA DIVISION.
       FILE SECTION.
       FD A-F.
       01 A-REC.
          05 A-KEY  PIC X(11).
          05 A-REST PIC X(289).
       WORKING-STORAGE SECTION.
       01 A-ST PIC XX.
       LINKAGE SECTION.
       01 L-KEY  PIC X(11).
       01 L-REC  PIC X(300).
       01 L-RESP PIC S9(9) COMP.
       01 L-RES2 PIC S9(9) COMP.
       PROCEDURE DIVISION USING L-KEY L-REC L-RESP L-RES2.
           OPEN INPUT A-F
           MOVE L-KEY TO A-KEY
           READ A-F
              INVALID KEY
                 MOVE 13 TO L-RESP
                 MOVE 80 TO L-RES2
              NOT INVALID KEY
                 MOVE A-REC TO L-REC
                 MOVE 0 TO L-RESP L-RES2
           END-READ
           CLOSE A-F
           GOBACK.
       END PROGRAM CICSREAD.
