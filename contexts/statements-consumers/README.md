# carddemo-statements-consumers

Bounded context **`statements-consumers`** of the CardDemo COBOL → Java migration. Java 21 + Spring Boot 3.5.16 (Maven).

Upstream legacy code (not included): [aws-samples/aws-mainframe-modernization-carddemo](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/tree/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e) at commit `59cc6c2` (Apache-2.0).

## Description
Owned entities: none. Partition anchor: `cross-context-consumers`. The context was produced by deterministic rules (see `docs/bounded-context-method.md`).

## COBOL programs covered
| Program | Type | Transaction | Source | Declared function |
|---|---|---|---|---|
| `CBTRN01C` | batch | - | [`app/cbl/CBTRN01C.cbl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBTRN01C.cbl) | Post the records from daily transaction file. |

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
(this context publishes no entity)

## Evidence
Partition rule per program (full evidence with `file:line` in `analysis/partition-report.md`):
- `CBTRN01C`: rule `R8x`

## Backlog
See [`ROADMAP.md`](ROADMAP.md) and the `issues/` folder (7 issues). Issues are published on GitHub by `scripts/publish.sh`.

## Build
```bash
cd contexts/statements-consumers
mvn -q verify
```
