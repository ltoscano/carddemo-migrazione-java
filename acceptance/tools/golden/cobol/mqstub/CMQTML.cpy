      * Minimal stand-in for IBM MQ CMQTML (trigger message MQTM).
           05 MQTM.
              10 MQTM-STRUCID      PIC X(4).
              10 MQTM-VERSION      PIC S9(9) BINARY.
              10 MQTM-QNAME        PIC X(48).
              10 MQTM-PROCESSNAME  PIC X(48).
              10 MQTM-TRIGGERDATA  PIC X(64).
              10 MQTM-APPLTYPE     PIC S9(9) BINARY.
              10 MQTM-APPLID       PIC X(256).
              10 MQTM-ENVDATA      PIC X(128).
              10 MQTM-USERDATA     PIC X(128).
