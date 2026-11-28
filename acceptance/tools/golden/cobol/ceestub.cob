      * Stub for the Language Environment service CEE3ABD (abend).
      * The real abend is NOT reproduced: the stub prints a line and
      * ends the run with RETURN-CODE 16. Only reached on error paths.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. CEE3ABD.
       DATA DIVISION.
       LINKAGE SECTION.
       01 A PIC X.
       01 B PIC X.
       PROCEDURE DIVISION USING OPTIONAL A OPTIONAL B.
           DISPLAY 'CEE3ABD called (ABEND stub)'
           MOVE 16 TO RETURN-CODE
           STOP RUN.
