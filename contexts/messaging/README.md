# carddemo-messaging

Bounded context **`messaging`** of the CardDemo COBOL → Java migration. Java 21 + Spring Boot 3.5.16 (Maven).

Upstream legacy code (not included): [aws-samples/aws-mainframe-modernization-carddemo](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/tree/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e) at commit `59cc6c2` (Apache-2.0).

## Description
Owned entities: none. Partition anchor: `messaging`. The context was produced by deterministic rules (see `docs/bounded-context-method.md`).

## COBOL programs covered
| Program | Type | Transaction | Source | Declared function |
|---|---|---|---|---|
| `COACCT01` | online | CDRA | [`app/app-vsam-mq/cbl/COACCT01.cbl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/app-vsam-mq/cbl/COACCT01.cbl) |  |
| `CODATE01` | online | CDRD | [`app/app-vsam-mq/cbl/CODATE01.cbl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/app-vsam-mq/cbl/CODATE01.cbl) |  |

## Dependencies on the shared core
- Maven artifact `carddemo-kernel` (`contexts/kernel`), see issue `kernel/01`.
- Shared-kernel copybooks used here: `CVACT01Y`.
- Cross-context data consumed:
- `ACCTDATA` owned by `ACCTDATA` (read)

## Minimal contract
(this context publishes no entity)

## Evidence
Partition rule per program (full evidence with `file:line` in `analysis/partition-report.md`):
- `COACCT01`: rule `R0b`
- `CODATE01`: rule `R0b`

## Backlog
See [`ROADMAP.md`](ROADMAP.md) and the `issues/` folder (9 issues). Issues are published on GitHub by `scripts/publish.sh`.

## Build
```bash
cd contexts/messaging
mvn -q verify
```
