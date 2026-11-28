# carddemo-accounts

Bounded context **`accounts`** of the CardDemo COBOL → Java migration. Java 21 + Spring Boot 3.5.16 (Maven).

Upstream legacy code (not included): [aws-samples/aws-mainframe-modernization-carddemo](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/tree/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e) at commit `59cc6c2` (Apache-2.0).

## Description
Owned entities: `ACCTDATA`, `CUSTDATA`, `DISCGRP`. Partition anchor: `ACCTDATA`. The context was produced by deterministic rules (see `docs/bounded-context-method.md`).

## COBOL programs covered
| Program | Type | Transaction | Source | Declared function |
|---|---|---|---|---|
| `CBACT01C` | batch | - | [`app/cbl/CBACT01C.cbl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBACT01C.cbl) | READ THE ACCOUNT FILE AND WRITE INTO FILES. |
| `CBACT04C` | batch | - | [`app/cbl/CBACT04C.cbl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBACT04C.cbl) | This is a interest calculator program. |
| `CBCUS01C` | batch | - | [`app/cbl/CBCUS01C.cbl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBCUS01C.cbl) | Read and print customer data file. |
| `CBSTM03A` | batch | - | [`app/cbl/CBSTM03A.CBL`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBSTM03A.CBL) | Print Account Statements from Transaction data in two formats : 1/plai |
| `CBSTM03B` | batch | - | [`app/cbl/CBSTM03B.CBL`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBSTM03B.CBL) | Does file processing related to Transact Report |
| `COACTUPC` | online | CAUP | [`app/cbl/COACTUPC.cbl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COACTUPC.cbl) | Accept and process ACCOUNT UPDATE                * |
| `COACTVWC` | online | CAVW | [`app/cbl/COACTVWC.cbl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COACTVWC.cbl) | Accept and process Account View request          * |

## Dependencies on the shared core
- Maven artifact `carddemo-kernel` (`contexts/kernel`), see issue `kernel/01`.
- Shared-kernel copybooks used here: `COCOM01Y`, `COTTL01Y`, `CSDAT01Y`, `CSMSG01Y`, `CSUSR01Y`, `CVACT01Y`, `CVACT02Y`, `CVACT03Y`, `CVCUS01Y`, `CVTRA05Y`.
- Cross-context data consumed:
- `CARDXREF` owned by `TRANSACT` (read)
- `TCATBALF` owned by `TRANSACT` (read)

## Minimal contract
### `ACCTDATA` - copybook `CVACT01Y`, record `ACCOUNT-RECORD`
- `ACCT-ID PIC 9(11)`
- `ACCT-ACTIVE-STATUS PIC X(01)`
- `ACCT-CURR-BAL PIC S9(10)V99`
- `ACCT-CREDIT-LIMIT PIC S9(10)V99`
- `ACCT-CASH-CREDIT-LIMIT PIC S9(10)V99`
- `ACCT-OPEN-DATE PIC X(10)`
- `ACCT-EXPIRAION-DATE PIC X(10)`
- `ACCT-REISSUE-DATE PIC X(10)`
- `ACCT-CURR-CYC-CREDIT PIC S9(10)V99`
- `ACCT-CURR-CYC-DEBIT PIC S9(10)V99`
- `ACCT-ADDR-ZIP PIC X(10)`
- `ACCT-GROUP-ID PIC X(10)`
- Events: Updated

### `CUSTDATA` - copybook `CUSTREC`, record `CUSTOMER-RECORD`
- `CUST-ID PIC 9(09)`
- `CUST-FIRST-NAME PIC X(25)`
- `CUST-MIDDLE-NAME PIC X(25)`
- `CUST-LAST-NAME PIC X(25)`
- `CUST-ADDR-LINE-1 PIC X(50)`
- `CUST-ADDR-LINE-2 PIC X(50)`
- `CUST-ADDR-LINE-3 PIC X(50)`
- `CUST-ADDR-STATE-CD PIC X(02)`
- `CUST-ADDR-COUNTRY-CD PIC X(03)`
- `CUST-ADDR-ZIP PIC X(10)`
- `CUST-PHONE-NUM-1 PIC X(15)`
- `CUST-PHONE-NUM-2 PIC X(15)`
- `CUST-SSN PIC 9(09)`
- `CUST-GOVT-ISSUED-ID PIC X(20)`
- `CUST-DOB-YYYYMMDD PIC X(10)`
- `CUST-EFT-ACCOUNT-ID PIC X(10)`
- `CUST-PRI-CARD-HOLDER-IND PIC X(01)`
- `CUST-FICO-CREDIT-SCORE PIC 9(03)`
- Events: Updated

### `DISCGRP` - copybook `CVTRA02Y`, record `DIS-GROUP-RECORD`
- `DIS-ACCT-GROUP-ID PIC X(10)`
- `DIS-TRAN-TYPE-CD PIC X(02)`
- `DIS-TRAN-CAT-CD PIC 9(04)`
- `DIS-INT-RATE PIC S9(04)V99`
- Events: none


## Evidence
Partition rule per program (full evidence with `file:line` in `analysis/partition-report.md`):
- `CBACT01C`: rule `R8`
- `CBACT04C`: rule `R5`
- `CBCUS01C`: rule `R8`
- `CBSTM03A`: rule `R8`
- `CBSTM03B`: rule `R12`
- `COACTUPC`: rule `R5`
- `COACTVWC`: rule `R8`

## Backlog
See [`ROADMAP.md`](ROADMAP.md) and the `issues/` folder (39 issues). Issues are published on GitHub by `scripts/publish.sh`.

## Build
```bash
cd contexts/accounts
mvn -q verify
```
