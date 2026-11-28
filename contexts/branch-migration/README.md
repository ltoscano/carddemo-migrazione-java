# carddemo-branch-migration

Bounded context **`branch-migration`** of the CardDemo COBOL → Java migration. Java 21 + Spring Boot 3.5.16 (Maven).

Upstream legacy code (not included): [aws-samples/aws-mainframe-modernization-carddemo](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/tree/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e) at commit `59cc6c2` (Apache-2.0).

## Description
Owned entities: `EXPORT`. Partition anchor: `EXPORT`. The context was produced by deterministic rules (see `docs/bounded-context-method.md`).

## COBOL programs covered
| Program | Type | Transaction | Source | Declared function |
|---|---|---|---|---|
| `CBEXPORT` | batch | - | [`app/cbl/CBEXPORT.cbl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBEXPORT.cbl) | Export Customer Data for Branch Migration Reads normalized CardDemo fi |
| `CBIMPORT` | batch | - | [`app/cbl/CBIMPORT.cbl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBIMPORT.cbl) | Import Customer Data from Branch Migration Export Reads multi-record e |

## Dependencies on the shared core
- Maven artifact `carddemo-kernel` (`contexts/kernel`), see issue `kernel/01`.
- Shared-kernel copybooks used here: `CVACT01Y`, `CVACT02Y`, `CVACT03Y`, `CVCUS01Y`, `CVTRA05Y`.
- Cross-context data consumed:
- `ACCTDATA` owned by `ACCTDATA` (read)
- `CUSTDATA` owned by `ACCTDATA` (read)
- `CARDDATA` owned by `CARDDATA` (read)
- `CARDXREF` owned by `TRANSACT` (read)
- `TRANSACT` owned by `TRANSACT` (read)

## Minimal contract
### `EXPORT` - copybook `CVEXPORT`, record `EXPORT-RECORD`
- `EXPORT-REC-TYPE PIC X(1)`
- `EXPORT-TIMESTAMP PIC X(26)`
- `EXPORT-DATE PIC X(10)`
- `EXPORT-DATE-TIME-SEP PIC X(1)`
- `EXPORT-TIME PIC X(15)`
- `EXPORT-SEQUENCE-NUM PIC 9(9) COMP`
- `EXPORT-BRANCH-ID PIC X(4)`
- `EXPORT-REGION-CODE PIC X(5)`
- `EXPORT-RECORD-DATA PIC X(460)`
- `EXP-CUST-ID PIC 9(09) COMP`
- `EXP-CUST-FIRST-NAME PIC X(25)`
- `EXP-CUST-MIDDLE-NAME PIC X(25)`
- `EXP-CUST-LAST-NAME PIC X(25)`
- `EXP-CUST-ADDR-LINE PIC X(50)`
- `EXP-CUST-ADDR-STATE-CD PIC X(02)`
- `EXP-CUST-ADDR-COUNTRY-CD PIC X(03)`
- `EXP-CUST-ADDR-ZIP PIC X(10)`
- `EXP-CUST-PHONE-NUM PIC X(15)`
- `EXP-CUST-SSN PIC 9(09)`
- `EXP-CUST-GOVT-ISSUED-ID PIC X(20)`
- `EXP-CUST-DOB-YYYY-MM-DD PIC X(10)`
- `EXP-CUST-EFT-ACCOUNT-ID PIC X(10)`
- `EXP-CUST-PRI-CARD-HOLDER-IND PIC X(01)`
- `EXP-CUST-FICO-CREDIT-SCORE PIC 9(03) COMP-3`
- `EXP-ACCT-ID PIC 9(11)`
- `EXP-ACCT-ACTIVE-STATUS PIC X(01)`
- `EXP-ACCT-CURR-BAL PIC S9(10)V99 COMP-3`
- `EXP-ACCT-CREDIT-LIMIT PIC S9(10)V99`
- `EXP-ACCT-CASH-CREDIT-LIMIT PIC S9(10)V99 COMP-3`
- `EXP-ACCT-OPEN-DATE PIC X(10)`
- `EXP-ACCT-EXPIRAION-DATE PIC X(10)`
- `EXP-ACCT-REISSUE-DATE PIC X(10)`
- `EXP-ACCT-CURR-CYC-CREDIT PIC S9(10)V99`
- `EXP-ACCT-CURR-CYC-DEBIT PIC S9(10)V99 COMP`
- `EXP-ACCT-ADDR-ZIP PIC X(10)`
- `EXP-ACCT-GROUP-ID PIC X(10)`
- `EXP-TRAN-ID PIC X(16)`
- `EXP-TRAN-TYPE-CD PIC X(02)`
- `EXP-TRAN-CAT-CD PIC 9(04)`
- `EXP-TRAN-SOURCE PIC X(10)`
- `EXP-TRAN-DESC PIC X(100)`
- `EXP-TRAN-AMT PIC S9(09)V99 COMP-3`
- `EXP-TRAN-MERCHANT-ID PIC 9(09) COMP`
- `EXP-TRAN-MERCHANT-NAME PIC X(50)`
- `EXP-TRAN-MERCHANT-CITY PIC X(50)`
- `EXP-TRAN-MERCHANT-ZIP PIC X(10)`
- `EXP-TRAN-CARD-NUM PIC X(16)`
- `EXP-TRAN-ORIG-TS PIC X(26)`
- `EXP-TRAN-PROC-TS PIC X(26)`
- `EXP-XREF-CARD-NUM PIC X(16)`
- `EXP-XREF-CUST-ID PIC 9(09)`
- `EXP-XREF-ACCT-ID PIC 9(11) COMP`
- `EXP-CARD-NUM PIC X(16)`
- `EXP-CARD-ACCT-ID PIC 9(11) COMP`
- `EXP-CARD-CVV-CD PIC 9(03) COMP`
- `EXP-CARD-EMBOSSED-NAME PIC X(50)`
- `EXP-CARD-EXPIRAION-DATE PIC X(10)`
- `EXP-CARD-ACTIVE-STATUS PIC X(01)`
- Events: Created


## Evidence
Partition rule per program (full evidence with `file:line` in `analysis/partition-report.md`):
- `CBEXPORT`: rule `R5`
- `CBIMPORT`: rule `R8`

## Backlog
See [`ROADMAP.md`](ROADMAP.md) and the `issues/` folder (15 issues). Issues are published on GitHub by `scripts/publish.sh`.

## Build
```bash
cd contexts/branch-migration
mvn -q verify
```
