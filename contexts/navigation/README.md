# carddemo-navigation

Bounded context **`navigation`** of the CardDemo COBOL → Java migration. Java 21 + Spring Boot 3.5.16 (Maven).

Upstream legacy code (not included): [aws-samples/aws-mainframe-modernization-carddemo](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/tree/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e) at commit `59cc6c2` (Apache-2.0).

## Description
Owned entities: none. Partition anchor: `navigation`. The context was produced by deterministic rules (see `docs/bounded-context-method.md`).

## COBOL programs covered
| Program | Type | Transaction | Source | Declared function |
|---|---|---|---|---|
| `COADM01C` | online | CA00 | [`app/cbl/COADM01C.cbl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COADM01C.cbl) | Admin Menu for Admin users |
| `COMEN01C` | online | CM00 | [`app/cbl/COMEN01C.cbl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COMEN01C.cbl) | Main Menu for the Regular users |

## Dependencies on the shared core
- Maven artifact `carddemo-kernel` (`contexts/kernel`), see issue `kernel/01`.
- Shared-kernel copybooks used here: `COCOM01Y`, `COTTL01Y`, `CSDAT01Y`, `CSMSG01Y`, `CSUSR01Y`.
- Cross-context data consumed:
- none

## Minimal contract
(this context publishes no entity)

## Evidence
Partition rule per program (full evidence with `file:line` in `analysis/partition-report.md`):
- `COADM01C`: rule `R7`
- `COMEN01C`: rule `R7`

## Backlog
See [`ROADMAP.md`](ROADMAP.md) and the `issues/` folder (16 issues). Issues are published on GitHub by `scripts/publish.sh`.

## Build
```bash
cd contexts/navigation
mvn -q verify
```
