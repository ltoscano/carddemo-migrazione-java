      * Driver that passes the JCL PARM to CBACT04C, as INTCALC.jcl
      * does (PARM='2022071800'): halfword length + 10 characters.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. DRV04.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 P.
          05 PL PIC S9(04) COMP VALUE 10.
          05 PD PIC X(10) VALUE '2022071800'.
       PROCEDURE DIVISION.
           CALL 'CBACT04C' USING P
           STOP RUN.
