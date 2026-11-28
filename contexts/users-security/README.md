# carddemo-users-security

Bounded context **`users-security`** of the CardDemo COBOL → Java migration. Java 21 + Spring Boot 3.5.16 (Maven).

Upstream legacy code (not included): [aws-samples/aws-mainframe-modernization-carddemo](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/tree/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e) at commit `59cc6c2` (Apache-2.0).

## Description
Owned entities: `USRSEC`. Partition anchor: `USRSEC`. The context was produced by deterministic rules (see `docs/bounded-context-method.md`).

## COBOL programs covered
| Program | Type | Transaction | Source | Declared function |
|---|---|---|---|---|
| `COSGN00C` | online | CC00 | [`app/cbl/COSGN00C.cbl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COSGN00C.cbl) | Signon Screen for the CardDemo Application |
| `COUSR00C` | online | CU00 | [`app/cbl/COUSR00C.cbl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COUSR00C.cbl) | List all users from USRSEC file |
| `COUSR01C` | online | CU01 | [`app/cbl/COUSR01C.cbl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COUSR01C.cbl) | Add a new Regular/Admin user to USRSEC file |
| `COUSR02C` | online | CU02 | [`app/cbl/COUSR02C.cbl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COUSR02C.cbl) | Update a user in USRSEC file |
| `COUSR03C` | online | CU03 | [`app/cbl/COUSR03C.cbl`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/COUSR03C.cbl) | Delete a user from USRSEC file |

## Dependencies on the shared core
- Maven artifact `carddemo-kernel` (`contexts/kernel`), see issue `kernel/01`.
- Shared-kernel copybooks used here: `COCOM01Y`, `COTTL01Y`, `CSDAT01Y`, `CSMSG01Y`, `CSUSR01Y`.
- Cross-context data consumed:
- none

## Minimal contract
### `USRSEC` - copybook `CSUSR01Y`, record `SEC-USER-DATA`
- `SEC-USR-ID PIC X(08)`
- `SEC-USR-FNAME PIC X(20)`
- `SEC-USR-LNAME PIC X(20)`
- `SEC-USR-PWD PIC X(08)`
- `SEC-USR-TYPE PIC X(01)`
- `SEC-USR-FILLER PIC X(23)`
- Events: Deleted, Updated, Created


## Evidence
Partition rule per program (full evidence with `file:line` in `analysis/partition-report.md`):
- `COSGN00C`: rule `R8`
- `COUSR00C`: rule `R8`
- `COUSR01C`: rule `R5`
- `COUSR02C`: rule `R5`
- `COUSR03C`: rule `R5`

## Backlog
See [`ROADMAP.md`](ROADMAP.md) and the `issues/` folder (18 issues). Issues are published on GitHub by `scripts/publish.sh`.

## Build
```bash
cd contexts/users-security
mvn -q verify
```
