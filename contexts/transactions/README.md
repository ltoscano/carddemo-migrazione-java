# carddemo-transactions

Bounded context **`transactions`** of the CardDemo COBOL → Java migration. Java 21 + Spring Boot 3.5.16 (Maven).

Upstream legacy code (not included): [aws-samples/aws-mainframe-modernization-carddemo](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/tree/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e) at commit `59cc6c2` (Apache-2.0).

## Description
Owned entities: `CARDXREF`, `TCATBALF`, `TRANCATG`, `TRANSACT`, `TRANTYPE`. Partition anchor: `TRANSACT`. The context was produced by deterministic rules (see `docs/bounded-context-method.md`).

## COBOL programs covered
| Program | Type | Transaction | Source | Declared function |
|---|---|---|---|---|
| `CBACT03C` | batch | - | [`app/cbl/CBACT03C.cbl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBACT03C.cbl) | Read and print account cross reference data file. |
| `CBTRN02C` | batch | - | [`app/cbl/CBTRN02C.cbl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBTRN02C.cbl) | Post the records from daily transaction file. |
| `CBTRN03C` | batch | - | [`app/cbl/CBTRN03C.cbl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBTRN03C.cbl) | Print the transaction detail report. |
| `COBIL00C` | online | CB00 | [`app/cbl/COBIL00C.cbl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COBIL00C.cbl) | Bill Payment - Pay account balance in full and a tractionsaction for t |
| `CORPT00C` | online | CR00 | [`app/cbl/CORPT00C.cbl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CORPT00C.cbl) | Print Transaction reports by submitting batch job from online using ex |
| `COTRN00C` | online | CT00 | [`app/cbl/COTRN00C.cbl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COTRN00C.cbl) | List Transactions from TRANSACT file |
| `COTRN01C` | online | CT01 | [`app/cbl/COTRN01C.cbl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COTRN01C.cbl) | View a Transaction from TRANSACT file |
| `COTRN02C` | online | CT02 | [`app/cbl/COTRN02C.cbl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COTRN02C.cbl) | Add a new Transaction to TRANSACT file |

## Dependencies on the shared core
- Maven artifact `carddemo-kernel` (`contexts/kernel`), see issue `kernel/01`.
- Shared-kernel copybooks used here: `COCOM01Y`, `COTTL01Y`, `CSDAT01Y`, `CSMSG01Y`, `CVACT01Y`, `CVACT03Y`, `CVTRA05Y`.
- Cross-context data consumed:
- `ACCTDATA` owned by `ACCTDATA` (read)
- `ACCTDATA` owned by `ACCTDATA` (write)

## Minimal contract
### `CARDXREF` - copybook `CVACT03Y`, record `CARD-XREF-RECORD`
- `XREF-CARD-NUM PIC X(16)`
- `XREF-CUST-ID PIC 9(09)`
- `XREF-ACCT-ID PIC 9(11)`
- Events: none

### `TCATBALF` - copybook `CVTRA01Y`, record `TRAN-CAT-BAL-RECORD`
- `TRANCAT-ACCT-ID PIC 9(11)`
- `TRANCAT-TYPE-CD PIC X(02)`
- `TRANCAT-CD PIC 9(04)`
- `TRAN-CAT-BAL PIC S9(09)V99`
- Events: Updated, Created

### `TRANCATG` - copybook `CVTRA04Y`, record `TRAN-CAT-RECORD`
- `TRAN-TYPE-CD PIC X(02)`
- `TRAN-CAT-CD PIC 9(04)`
- `TRAN-CAT-TYPE-DESC PIC X(50)`
- Events: none

### `TRANSACT` - copybook `CVTRA05Y`, record `TRAN-RECORD`
- `TRAN-ID PIC X(16)`
- `TRAN-TYPE-CD PIC X(02)`
- `TRAN-CAT-CD PIC 9(04)`
- `TRAN-SOURCE PIC X(10)`
- `TRAN-DESC PIC X(100)`
- `TRAN-AMT PIC S9(09)V99`
- `TRAN-MERCHANT-ID PIC 9(09)`
- `TRAN-MERCHANT-NAME PIC X(50)`
- `TRAN-MERCHANT-CITY PIC X(50)`
- `TRAN-MERCHANT-ZIP PIC X(10)`
- `TRAN-CARD-NUM PIC X(16)`
- `TRAN-ORIG-TS PIC X(26)`
- `TRAN-PROC-TS PIC X(26)`
- Events: Created

### `TRANTYPE` - copybook `CVTRA03Y`, record `TRAN-TYPE-RECORD`
- `TRAN-TYPE PIC X(02)`
- `TRAN-TYPE-DESC PIC X(50)`
- Events: none


## Evidence
Partition rule per program (full evidence with `file:line` in `analysis/partition-report.md`):
- `CBACT03C`: rule `R8`
- `CBTRN02C`: rule `R5`
- `CBTRN03C`: rule `R8`
- `COBIL00C`: rule `R5`
- `CORPT00C`: rule `R9`
- `COTRN00C`: rule `R8`
- `COTRN01C`: rule `R8`
- `COTRN02C`: rule `R5`

## Backlog
See [`ROADMAP.md`](ROADMAP.md) and the `issues/` folder (44 issues). Issues are published on GitHub by `scripts/publish.sh`.

## Build
```bash
cd contexts/transactions
mvn -q verify
```
