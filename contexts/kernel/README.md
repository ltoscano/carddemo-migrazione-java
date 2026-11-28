# carddemo-kernel

Bounded context **`kernel`** of the CardDemo COBOL → Java migration. Java 21 + Spring Boot 3.5.16 (Maven).

Upstream legacy code (not included): [aws-samples/aws-mainframe-modernization-carddemo](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/tree/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e) at commit `59cc6c2` (Apache-2.0).

## Description
Shared core used by all other contexts (codecs, COMMAREA/session, texts and utility programs). Partition anchor: `kernel`. The context was produced by deterministic rules (see `docs/bounded-context-method.md`).

## COBOL programs covered
| Program | Type | Transaction | Source | Declared function |
|---|---|---|---|---|
| `COBSWAIT` | batch | - | [`app/cbl/COBSWAIT.cbl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COBSWAIT.cbl) | UTILITY PROGRAM TO WAIT (PARM IN CENTISECONDS) |
| `CSUTLDTC` | batch | - | [`app/cbl/CSUTLDTC.cbl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CSUTLDTC.cbl) |  |

## Dependencies on the shared core
- Maven artifact `carddemo-kernel` (`contexts/kernel`), see issue `kernel/01`.
- Shared-kernel copybooks used here: none.
- Cross-context data consumed:
- none

## Minimal contract
(this context publishes no entity)

## Evidence
Partition rule per program (full evidence with `file:line` in `analysis/partition-report.md`):
- `COBSWAIT`: rule `R10`
- `CSUTLDTC`: rule `R10`

## Backlog
See [`ROADMAP.md`](ROADMAP.md) and the `issues/` folder (19 issues). Issues are published on GitHub by `scripts/publish.sh`.

## Build
```bash
cd contexts/kernel
mvn -q verify
```
