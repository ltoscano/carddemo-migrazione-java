      * Minimal stand-in for IBM MQ CMQV: the constants CardDemo uses,
      * with the values documented by IBM MQ.
           10 MQCC-OK                 PIC S9(9) BINARY VALUE 0.
           10 MQCCSI-Q-MGR            PIC S9(9) BINARY VALUE 0.
           10 MQCO-NONE               PIC S9(9) BINARY VALUE 0.
           10 MQCI-NONE               PIC X(24) VALUE LOW-VALUES.
           10 MQMI-NONE               PIC X(24) VALUE LOW-VALUES.
           10 MQFMT-STRING            PIC X(8)  VALUE 'MQSTR   '.
           10 MQGMO-WAIT              PIC S9(9) BINARY VALUE 1.
           10 MQGMO-SYNCPOINT         PIC S9(9) BINARY VALUE 2.
           10 MQGMO-FAIL-IF-QUIESCING PIC S9(9) BINARY VALUE 8192.
           10 MQGMO-CONVERT           PIC S9(9) BINARY VALUE 16384.
           10 MQOO-INPUT-SHARED       PIC S9(9) BINARY VALUE 2.
           10 MQOO-OUTPUT             PIC S9(9) BINARY VALUE 16.
           10 MQOO-SAVE-ALL-CONTEXT   PIC S9(9) BINARY VALUE 128.
           10 MQOO-PASS-ALL-CONTEXT   PIC S9(9) BINARY VALUE 512.
           10 MQOO-FAIL-IF-QUIESCING  PIC S9(9) BINARY VALUE 8192.
           10 MQPMO-SYNCPOINT         PIC S9(9) BINARY VALUE 2.
           10 MQPMO-DEFAULT-CONTEXT   PIC S9(9) BINARY VALUE 32.
           10 MQPMO-FAIL-IF-QUIESCING PIC S9(9) BINARY VALUE 8192.
           10 MQRC-NO-MSG-AVAILABLE   PIC S9(9) BINARY VALUE 2033.
