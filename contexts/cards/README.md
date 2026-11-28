# carddemo-cards

Bounded context **`cards`** of the CardDemo COBOL → Java migration. Java 21 + Spring Boot 3.5.16 (Maven).

Upstream legacy code (not included): [aws-samples/aws-mainframe-modernization-carddemo](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/tree/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e) at commit `59cc6c2` (Apache-2.0).

## Description
Owned entities: `CARDDATA`. Partition anchor: `CARDDATA`. The context was produced by deterministic rules (see `docs/bounded-context-method.md`).

## COBOL programs covered
| Program | Type | Transaction | Source | Declared function |
|---|---|---|---|---|
| `CBACT02C` | batch | - | [`app/cbl/CBACT02C.cbl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBACT02C.cbl) | Read and print card data file. |
| `COCRDLIC` | online | CCLI | [`app/cbl/COCRDLIC.cbl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COCRDLIC.cbl) | List Credit Cards a) All cards if no context passed and admin user b)  |
| `COCRDSLC` | online | CCDL | [`app/cbl/COCRDSLC.cbl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COCRDSLC.cbl) | Accept and process credit card detail request    * |
| `COCRDUPC` | online | CCUP | [`app/cbl/COCRDUPC.cbl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COCRDUPC.cbl) | Accept and process credit card detail request    * |

## Dependencies on the shared core
- Maven artifact `carddemo-kernel` (`contexts/kernel`), see issue `kernel/01`.
- Shared-kernel copybooks used here: `COCOM01Y`, `COTTL01Y`, `CSDAT01Y`, `CSMSG01Y`, `CSUSR01Y`, `CVACT02Y`, `CVCUS01Y`.
- Cross-context data consumed:
- none

## Minimal contract
### `CARDDATA` - copybook `CVACT02Y`, record `CARD-RECORD`
- `CARD-NUM PIC X(16)`
- `CARD-ACCT-ID PIC 9(11)`
- `CARD-CVV-CD PIC 9(03)`
- `CARD-EMBOSSED-NAME PIC X(50)`
- `CARD-EXPIRAION-DATE PIC X(10)`
- `CARD-ACTIVE-STATUS PIC X(01)`
- Events: Updated


## Evidence
Partition rule per program (full evidence with `file:line` in `analysis/partition-report.md`):
- `CBACT02C`: rule `R8`
- `COCRDLIC`: rule `R8`
- `COCRDSLC`: rule `R8`
- `COCRDUPC`: rule `R5`

## Backlog
See [`ROADMAP.md`](ROADMAP.md) and the `issues/` folder (22 issues). Issues are published on GitHub by `scripts/publish.sh`.

## Build
```bash
cd contexts/cards
mvn -q verify
```
