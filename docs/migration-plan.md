# Operating plan: from COBOL CardDemo to Java in containers

> English translation of the original Italian migration-plan document. Content is unchanged except section 2b (execution-compliance rule), added in this repository; identifiers and literal COBOL/JCL quotations are kept as in the source.

Read-only inspection of the repository [aws-samples/aws-mainframe-modernization-carddemo](https://github.com/aws-samples/aws-mainframe-modernization-carddemo), branch `main`, commit `59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e`. No issue, PR or change was created on the repository. All names of programs, copybooks, BMS maps, JCL and data files that follow were verified directly on the sources.

---

## Verified inventory (starting point)

Main structure under `app/`:

| Folder | Actual content |
| --- | --- |
| `app/cbl/` | 31 base COBOL programs (online CICS, batch and utilities) |
| `app/cpy/` | 30 data copybooks, COMMAREA, menus, messages and utilities |
| `app/cpy-bms/` | copybooks generated from the base BMS maps |
| `app/bms/` | 17 base BMS maps |
| `app/jcl/` | 38 base JCL jobs |
| `app/data/ASCII/` and `app/data/EBCDIC/` | sample files |
| `app/asm/`, `app/maclib/` | `COBDATFT.asm`, `MVSWAIT.asm` and related macros |
| `app/proc/`, `app/csd/`, `app/ctl/`, `app/catlg/`, `app/scheduler/` | procedures (`REPROC.prc`, `TRANREPT.prc`), CSD, catalog, CA7 and Control-M schedules |
| `app/app-authorization-ims-db2-mq/` | optional authorizations module (IMS, Db2, MQ) |
| `app/app-transaction-type-db2/` | optional transaction types module (Db2) |
| `app/app-vsam-mq/` | optional inquiry-via-MQ module |
| `samples/`, `scripts/`, `diagrams/` | compile JCL, AWS M2 sample runtime, batch scripts |

### Base CICS programs (`app/cbl/`)

| Transaction | BMS map | Program | Function declared in the source |
| --- | --- | --- | --- |
| CC00 | COSGN00 | `COSGN00C` | Signon |
| CM00 | COMEN01 | `COMEN01C` | User menu |
| CAVW | COACTVW | `COACTVWC` | Account View |
| CAUP | COACTUP | `COACTUPC` | Account Update |
| CCLI | COCRDLI | `COCRDLIC` | Credit Card List |
| CCDL | COCRDSL | `COCRDSLC` | Credit Card View |
| CCUP | COCRDUP | `COCRDUPC` | Credit Card Update |
| CT00 | COTRN00 | `COTRN00C` | Transaction List |
| CT01 | COTRN01 | `COTRN01C` | Transaction View |
| CT02 | COTRN02 | `COTRN02C` | Transaction Add |
| CR00 | CORPT00 | `CORPT00C` | Prints the transaction report by submitting a batch job |
| CB00 | COBIL00 | `COBIL00C` | Bill Payment (full balance + payment transaction) |
| CA00 | COADM01 | `COADM01C` | Admin Menu |
| CU00–CU03 | COUSR00–03 | `COUSR00C`–`COUSR03C` | List / Add / Update / Delete users on `USRSEC` |

Base utilities in the same tree: `CSUTLDTC` (date conversion via `CEEDAYS`, called by `COTRN02C` and `CORPT00C`) and `COBSWAIT` (wait in hundredths of a second, calls `MVSWAIT`; job `WAITSTEP`).

### Base batch programs (`app/cbl/`) and JCL

| Program | Function declared in the source | Verified JCL that launches it |
| --- | --- | --- |
| `CBTRN02C` | Posts records from the daily transaction file | `POSTTRAN.jcl` |
| `CBACT04C` | Interest calculator | `INTCALC.jcl` (`PARM='2022071800'`) |
| `CBSTM03A` + sub `CBSTM03B` | Statement from transactions; `CBSTM03A` calls `CBSTM03B` | `CREASTMT.JCL` |
| `CBTRN03C` | Transaction detail report | `TRANREPT.jcl` |
| `CBACT01C` | Reads the account file and writes output (also calls `COBDATFT`) | `READACCT.jcl` |
| `CBACT02C` | Reads and prints the card file | `READCARD.jcl` |
| `CBACT03C` | Reads and prints the cross-reference | `READXREF.jcl` |
| `CBCUS01C` | Reads and prints the customer file | `READCUST.jcl` |
| `CBEXPORT` / `CBIMPORT` | Customer data export/import for *branch migration* | `CBEXPORT.jcl` / `CBIMPORT.jcl` |
| `CBTRN01C` | Same declared function as `CBTRN02C` | No JCL in `app/jcl/` runs it — to be clarified in Wave 0 |

### Main domain copybooks (`app/cpy/`)

| Copybook | Entity | RECLN | VSAM key verified in the `DEFINE` JCL |
| --- | --- | --- | --- |
| `CSUSR01Y` | User security | 80 | `KEYS(8,0)` in `DUSRSECJ.jcl` (`SEC-USR-ID`) |
| `CVACT01Y` | Account | 300 | `KEYS(11 0)` in `ACCTFILE.jcl` (`ACCT-ID`) |
| `CVACT02Y` | Card | 150 | `KEYS(16 0)` + AIX `KEYS(11 16)` `NONUNIQUEKEY` in `CARDFILE.jcl` |
| `CVACT03Y` | Card/customer/account xref | 50 | `KEYS(16 0)` + AIX `KEYS(11,25)` `NONUNIQUEKEY` in `XREFFILE.jcl` |
| `CVCUS01Y` | Customer | 500 | `KEYS(9 0)` in `CUSTFILE.jcl` |
| `CVTRA05Y` | Online transaction (`TRAN-RECORD`) | 350 | `KEYS(16 0)` + AIX `KEYS(26 304)` on the processing timestamp (`TRANFILE.jcl` / `TRANIDX.jcl`) |
| `CVTRA06Y` | Daily transaction (`DALYTRAN-RECORD`) | 350 | PS file, not KSDS |
| `CVTRA01Y` | Transaction category balance | 50 | `KEYS(17 0)` in `TCATBALF.jcl` |
| `CVTRA02Y` | Disclosure group | 50 | `KEYS(16 0)` in `DISCGRP.jcl` |
| `CVTRA03Y` | Transaction type | 60 | `KEYS(2 0)` in `TRANTYPE.jcl` |
| `CVTRA04Y` | Transaction category type | 60 | `KEYS(6 0)` in `TRANCATG.jcl` |
| `COCOM01Y` | `CARDDEMO-COMMAREA` (CICS state) | — | not a VSAM file |
| `CVEXPORT` | Multi-record export layout (`COMP`/`COMP-3` and `REDEFINES`) | 500 | used by `CBEXPORT`/`CBIMPORT` |

---

## 1. Why this is a hybrid migration (brownfield → greenfield)

The behaviour to preserve already lives in COBOL, VSAM, JCL and BMS maps, while the target stack (**Java 21 + Spring Boot + Spring Batch + PostgreSQL + Docker Compose**) has to be founded from scratch. Therefore **two Phases 0** are needed before writing a single line of business logic:

- **Brownfield Phase 0 (read-only):** complete map of programs, copybooks, VSAM/AIX keys, JCL graph and *golden fixtures* derived from the files in `app/data/ASCII/` and `EBCDIC/` (plus the outputs of the COBOL jobs as oracle, if the `samples/m2/` package is run).
- **Greenfield Phase 0 (bootstrap):** Java repository skeleton, Docker Compose, PostgreSQL tables derived from the copybooks, shared contracts and green CI.

---

## 2. Target architecture in containers (1:1 mapping)

| Real piece of CardDemo | Java component in a container |
| --- | --- |
| CICS + maps `app/bms/` + `app/cpy-bms/` | REST API (and optional thin UI) per transaction (`CC00`, `CM00`, …); BMS fields → DTOs, PF-keys/AID (`CVCRD01Y`) → explicit commands. |
| CICS programs `CO*` (`COSGN00C`, `COACTVWC`, `COBIL00C`, …) | Spring domain services (1 program = 1 unit of work). |
| `CARDDEMO-COMMAREA` (`COCOM01Y`: `CDEMO-PGM-ENTER` / `REENTER`, user, type `A`/`U`, current IDs) | Conversation object persisted/serialized between calls, not thread state. |
| VSAM KSDS files + AIX (`CVACT01Y`…`CVTRA06Y`, `CSUSR01Y`) | 1:1 PostgreSQL tables with PKs aligned to the `KEYS(...)` of the `DEFINE CLUSTER` and indexes on the alternate indexes (`CARDFILE`, `XREFFILE`, `TRANFILE`/`TRANIDX`). |
| Batch COBOL `CB*` + JCL (`app/jcl/`) | Spring Batch jobs (1 business `EXEC PGM=` = 1 step; `SORT` → sorting step; `DEFINE`/`REPRO` `IDCAMS` → Wave 1 loader). |
| `CLOSEFIL` / `OPENFIL` (`SDSF` + CICS) | Batch *job fence* / lock that blocks online writes during the daily cycle. |
| GDG (`DEFGDGB`, `DALYREJS`, `SYSTRAN(+1)`, backup) | Tables or artifacts versioned by `jobExecutionId`. |
| RACF + `USRSEC` | Spring Security seeded from `DUSRSECJ.jcl` / `AWS.M2.CARDDEMO.USRSEC.PS`. |
| Assembler `COBDATFT`, `MVSWAIT` and utility `CSUTLDTC` | Equivalent Java utilities with parity tests before the callers (`CBACT01C`, `COBSWAIT`, `COTRN02C`, `CORPT00C`). |
| Optional modules (Db2, MQ, IMS) | Dedicated Postgres schema (`TRNTYPE.ddl`, `TRNTYCAT.ddl`, `AUTHFRDS.ddl`), MQ broker in Compose, relational/JSONB model for IMS DBD/PSB (Wave 4). |

---

## 2b. Execution-compliance rule (added in this repository)

Every issue of the backlog is verified by a **characterization test** run as `acceptance/run-all.sh --issue <id>` (see `acceptance/README.md`, section *Execution compliance*, ). The oracle is a **golden recorded from the legacy COBOL** (GnuCOBOL for batch programs), never a hand-written expectation. The Java system must reproduce, for the same inputs: (a) the program output or screens, (b) the resulting state of the data entities, (c) the MQ messages put on the queues. Goldens that cannot be generated today (write-batch programs without a verified run, CICS screens, MQ programs) are tracked as `pending-golden` or `blocked` issues; no fictitious golden is accepted. CICS screens become parity-rewrite issues (Java REST back end + Angular front end, see `docs/decisions/ADR-0001-ui-angular.md`) whose acceptance criterion is parity of fields, validations and PF keys.

---

## 3. Wave plan (GitHub Issues backlog)

Labels and roles unchanged (`bootstrap`, `ready`, `in-progress`, `in-review`, `blocked`, `needs-spec-update` + `wave-0`…`wave-4`; **Selector → Executor → Adversarial Validator → Human gate**).

```mermaid
flowchart LR
    W0A[Wave 0A Map and golden] --> W0B[Wave 0B Java bootstrap]
    W0B --> W1[Wave 1 Schema and loader]
    W1 --> W2[Wave 2 Online per domain]
    W1 --> W3[Wave 3 Daily batch]
    W2 --> W4[Wave 4 Optional modules and parity]
    W3 --> W4
```

### Wave 0 — Discovery & Golden Oracle + Java Bootstrap (sequential)

- **0.A (Brownfield):**
  1. Live inventory and `COPY` / `CALL` / `EXEC PGM=` graph. Here it is explicitly recorded that `CBTRN01C` declares the same function as `CBTRN02C` but no JCL in `app/jcl/` runs it: it must be clarified with `needs-spec-update` whether to port or exclude it.
  2. Field-by-field data contract from the copybooks: `DISPLAY`/`COMP`/`COMP-3`, `REDEFINES`/`OCCURS`, VSAM and AIX keys from the `DEFINE` JCL, padding (`cardxref.txt` has 36 useful characters against `RECORDSIZE(50)` of `CVACT03Y`).
  3. Parser and *golden fixtures* from `app/data/ASCII/` (handling mixed LF/CRLF newlines and zoned overpunch, e.g. `{` on `ACCT-CURR-BAL` in `acctdata.txt`) + `USRSEC` seed from `DUSRSECJ.jcl`.
  4. Daily-cycle graph aligned with the README and `app/scheduler/` (CA7 / Control-M).
- **0.B (Greenfield, after freezing 0.A):**
  5. Java 21 / Spring Boot / Spring Batch / PostgreSQL / Docker Compose skeleton + green CI.
  6. Empty but importable modules: `carddemo-domain`, `carddemo-loader`, `carddemo-online`, `carddemo-batch`, `carddemo-parity`.
  7. Security scaffolding and `COMMAREA`, plus `CLAUDE.md` with invariants (`BigDecimal` mandatory, no refactoring outside scope, single verification command).

### Wave 1 — Data model and fixture loader (parallelizable per copybook)

- One issue per layout/table (`account`, `card`, `card_xref`, `customer`, `transaction`, `daily_transaction`, `tran_cat_balance`, `disclosure_group`, `tran_type`, `tran_category`, `usrsec`) with exact PK and AIX indexes (`CARD-ACCT-ID` offset 16 len 11, `XREF-ACCT-ID` offset 25 len 11, `TRAN-PROC-TS` offset 304 len 26).
- Final integration issue: loader that loads `app/data/ASCII/*` + `USRSEC`, with checksums on numeric fields and round-trip tests. (`CVEXPORT`, which uses `COMP`/`COMP-3` and `REDEFINES`, stays with `CBEXPORT`/`CBIMPORT` in Wave 3.)

### Wave 2 — Online services (CICS `CO*` programs)

1. **Sequential base:** `COSGN00C` (CC00) + `COCOM01Y` + roles `A`/`U`, utility `CSUTLDTC`, menu `COMEN01C` and `COADM01C` (options from `COMEN02Y`/`COADM02Y`, with the Db2 entries disabled until Wave 4).
2. **Reads in parallel (disjoint folders):** `COACTVWC` (account), `COCRDLIC` / `COCRDSLC` (cards), `COTRN00C` / `COTRN01C` (transactions), `COUSR00C` (users).
3. **Writes (Selector rule: never two `in-progress` issues on the same table):** `COACTUPC` (also depends on `CSLKPCDY`, `CSSETATY`, `CSUTLDPY`), `COCRDUPC`, `COTRN02C`, `COBIL00C`, `COUSR01C`–`03C`, and `CORPT00C` (which launches `TRANREPT`: blocked until `CBTRN03C` or behind a job-queueing seam).

### Wave 3 — Batch jobs (`CB*` programs and JCL → Spring Batch)

1. **Daily cycle in strict sequence** (each step mutates the state read by the next):
   - Online/batch fence (equivalent of `CLOSEFIL`/`OPENFIL`)
   - `POSTTRAN` (`CBTRN02C`) → transaction posting + `DALYREJS` rejects
   - `INTCALC` (`CBACT04C`, with date `PARM` e.g. `2022071800`) → interest and `SYSTRAN`
   - `TRANBKP` → versioned snapshot/export
   - `COMBTRAN` → `SORT` + merge into the master
   - `CREASTMT` (`CBSTM03A` + `CBSTM03B`) → text and HTML statements
   - `TRANIDX` → index rebuild on `TRAN-PROC-TS`
   - `TRANREPT` (`CBTRN03C`) → detailed report, also invocable from `CORPT00C`
2. **Utilities and side I/O in parallel:** `READACCT`/`READCARD`/`READCUST`/`READXREF`, `WAITSTEP`/`COBSWAIT`, `CBEXPORT`/`CBIMPORT` (with packed decoder `CVEXPORT`), plus an explicit triage issue ("port / emulate / exclude") for the purely mainframe jobs (`FTPJCL`, `TXT2PDF1`, `INTRDRJ1/2`, `ESDSRRDS`, `CBADMCDJ`).

### Wave 4 — Real optional modules + end-to-end Parity testing

Three independent, parallelizable tracks:
- **Transaction Type Db2** (`app-transaction-type-db2`): `COTRTUPC`, `COTRTLIC`, `COBTUPDT` (`MNTTRDB2`), `TRANEXTR`, DDL `TRNTYPE.ddl` / `TRNTYCAT.ddl`.
- **VSAM + MQ** (`app-vsam-mq`): `CODATE01` (CDRD), `COACCT01` (CDRA).
- **Authorizations IMS/Db2/MQ** (`app-authorization-ims-db2-mq`): `COPAUA0C`, `COPAUS0C`, `COPAUS1C`, `COPAUS2C`, purge `CBPAUP0C`/`CBPAUP0J`, `AUTHFRDS.ddl`.

Closing with an end-to-end parity suite (login → update → add transaction → bill payment → complete batch cycle → statement/report) against the Wave 0 golden fixtures.

---

## 4. Two concrete examples of ready Issues

### Issue A — Online: `COBIL00C` (CB00, Bill Payment)

```markdown
## Objective
Translate the CICS program `COBIL00C` (transaction `CB00`, map `COBIL00`) into the
Java bill payment service: settle the account balance in full and insert the
related transaction with the same semantics as the COBOL.

## Dependencies and scope
- Depends on: Wave 0, Wave 1 (`account`, `card_xref`, `transaction`, loader),
  `COSGN00C`, `COMEN01C`, `COACTVWC`.
- Cannot run in parallel with issues that write `account` or `transaction`
  (`COACTUPC`, `COTRN02C`).
- Reference COBOL sources: `app/cbl/COBIL00C.cbl`, `app/bms/COBIL00.bms`,
  `app/cpy-bms/COBIL00.CPY`, `app/cpy/COCOM01Y.cpy`, `CVACT01Y.cpy`,
  `CVACT03Y.cpy`, `CVTRA05Y.cpy`, `CSDAT01Y.cpy`, `CSMSG01Y.cpy`, `COTTL01Y.cpy`.
- Java target: `carddemo-online` (bill payment), `carddemo-parity`.
- Out of scope: other CICS transactions, batch jobs, optional modules.

## Specification
- The authenticated user (`COCOM01Y`) requests payment of the balance.
- Applies the same rules as `COBIL00C` on account, balance, card/account xref and
  writing the transaction to `transaction` (`CVTRA05Y`).
- Reproduces the two CICS phases (`CDEMO-PGM-ENTER` / `CDEMO-PGM-REENTER`): first
  call = state presentation, second = confirmation and effect.

## Parity invariants
- Same effect on `account` and `transaction` given the same Wave 1 fixtures.
- Arithmetic exclusively with `BigDecimal`, identical to the cent.
- Transaction key conforming to `KEYS(16 0)` and AIX on `TRAN-PROC-TS`.
- No partial write in case of a non-existent account or validation error.

## Acceptance criteria (verifiable)
- [ ] Parity test on `acctdata.txt` and `cardxref.txt`: verifies final balance
      and inserted transaction record.
- [ ] Re-enter test: first call does not persist, confirmation does.
- [ ] Negative test on non-existent account / `COBIL00C` error condition.
- [ ] `./mvnw test` and lint green, no file outside scope.

## Limits for the agent
- If `COBIL00C` contradicts a Wave 1 contract, stop and apply
  `needs-spec-update`.
```

### Issue B — Batch: `POSTTRAN` / `CBTRN02C`

```markdown
## Objective
Translate the job `POSTTRAN` (`app/jcl/POSTTRAN.jcl`, `PGM=CBTRN02C`) into a
Spring Batch job (`posttranJob`) that posts the daily transactions
with the same acceptance and rejection semantics as the COBOL.

## Dependencies and scope
- Depends on: Wave 0, complete Wave 1.
- Must be merged before `INTCALC` (`CBACT04C`), `COMBTRAN` and `CREASTMT`.
- Reference sources: `app/jcl/POSTTRAN.jcl`, `app/cbl/CBTRN02C.cbl`,
  `CVACT01Y.cpy`, `CVACT03Y.cpy`, `CVTRA01Y.cpy`, `CVTRA05Y.cpy`, `CVTRA06Y.cpy`;
  data `app/data/ASCII/dailytran.txt` and `app/data/EBCDIC/AWS.M2.CARDDEMO.DALYTRAN.PS`.
- JCL DDs covered: `TRANFILE`, `DALYTRAN`, `XREFFILE`, `DALYREJS`, `ACCTFILE`, `TCATBALF`.
- Out of scope: `CBTRN01C`, `INTCALC`, `CREASTMT`, `CLOSEFIL`/`OPENFIL` (fence).

## Specification
- Reads the daily transactions (`CVTRA06Y`), resolves the account via `card_xref`
  (`CVACT03Y`), updates `transaction`, `account` and `tran_cat_balance` (`CVTRA01Y`),
  and writes the rejects to a dataset/table versioned equivalently to `DALYREJS(+1)`.

## Parity invariants
- Same set of posted and rejected transactions, same `TRAN-ID` and same
  balances to the cent with respect to the Wave 0 oracle (or reviewed matrix on `CBTRN02C`).
- Keys conforming to `KEYS(16 0)` and AIX `TRAN-PROC-TS`.
- Behaviour on re-run identical to the COBOL (no invented idempotency).

## Acceptance criteria (verifiable)
- [ ] Parity test on Wave 1 fixtures with record-by-record comparison on
      `account`, `transaction`, `tran_cat_balance` and `DALYREJS`.
- [ ] At least one verified reject case (e.g. missing xref key).
- [ ] Zero `double`/`float` on `PIC S9…V99` fields; only `BigDecimal`.
- [ ] `./mvnw test` and lint green, PR limited to `carddemo-batch` and `carddemo-parity`.

## Limits for the agent
- Do not merge `CBTRN01C` and `CBTRN02C`; on ambiguous branches stop with `needs-spec-update`.
```

---

## 5. The 4 COBOL → Java risks on which to calibrate the adversarial Validator

1. **Decimal arithmetic and overpunch (not only `COMP-3`).** In the base VSAM copybooks amounts are `PIC S9…V99` in *display* (zoned) with sign overpunch in the ASCII files (e.g. `{` in `acctdata.txt`), while `COMP`/`COMP-3` appear in `CVEXPORT.cpy`, in the working storage of `CBSTM03A` and in the optional modules. The Validator must reject any `double`/`float`, any parser that ignores overpunch/filler, and any deviation even of one cent on interest or balances (`BigDecimal` with explicit COBOL scale and rounding).
2. **CICS pseudo-conversational state (`COMMAREA`).** Almost all `CO*` programs copy `COCOM01Y` (`CDEMO-PGM-ENTER` vs `REENTER`, from/to transaction, user, current IDs). A "stateless" REST endpoint that writes on the first POST breaks the semantics of `COACTUPC`, `COBIL00C` and `COUSR01C`. The Validator requires explicit tests on the two phases and on the state passing between transactions.
3. **VSAM/AIX keys and ordering.** The listings (`COCRDLIC`, `COTRN00C`, `COUSR00C`) and the batches (`CBACT04C` on the AIX path of `XREFFILE`; `TRANIDX` on `TRAN-PROC-TS`) depend on key order (`STARTBR`/`READNEXT`), not on an unordered `SELECT`. The Validator rejects output "right in content but in a different order" or writes that misalign the AIX indexes.
4. **Logic hidden in `COPY`.** In CardDemo several copybooks contain behaviour, not just data: `COMEN02Y`/`COADM02Y` (menu routing), `CSLKPCDY` (area code/state validation in `COACTUPC`), `CSSETATY`/`CSSTRPFY` (map attributes and PF-keys), `CSUTLDPY` (utility used by `COACTUPC`), `CVCRD01Y` (AID and `REDEFINES`), `CVTRA07Y`/`COSTM01` (report/statement layout). For each PR the Validator verifies that all `COPY`s of the source program have a translated counterpart or are explicitly excluded.
