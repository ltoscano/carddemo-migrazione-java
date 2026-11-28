      * Loader: LINE SEQUENTIAL fixed-width text -> INDEXED file (GnuCOBOL).
      * Placeholders are substituted by gen_golden.py.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. LOADER.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT IN-F ASSIGN TO INF ORGANIZATION IS LINE SEQUENTIAL.
           SELECT OUT-F ASSIGN TO OUTF ORGANIZATION IS INDEXED
              ACCESS MODE IS SEQUENTIAL
              RECORD KEY IS FD-KEY
@ALTDECL@              FILE STATUS IS ST.
       DATA DIVISION.
       FILE SECTION.
       FD IN-F.
       01 IN-REC PIC X(@RECLEN@).
       FD OUT-F.
       01 FD-REC.
@PREFIELD@          05 FD-KEY PIC X(@KEYLEN@).
@ALTFIELDS@
       WORKING-STORAGE SECTION.
       01 ST PIC XX.
       01 EOF PIC X VALUE 'N'.
       PROCEDURE DIVISION.
           OPEN INPUT IN-F OUTPUT OUT-F
           PERFORM UNTIL EOF = 'Y'
              READ IN-F AT END MOVE 'Y' TO EOF
                 NOT AT END
                    WRITE FD-REC FROM IN-REC
                    IF ST NOT = '00'
                       DISPLAY 'LOAD ERROR ' ST
                       MOVE 8 TO RETURN-CODE
                       STOP RUN
                    END-IF
              END-READ
           END-PERFORM
           CLOSE IN-F OUT-F
           STOP RUN.
