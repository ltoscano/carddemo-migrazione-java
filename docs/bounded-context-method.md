# Splitting a legacy application into bounded contexts: a repeatable method, with CardDemo as a case study

Status: working revision of 2026-11-28 (Europe/Rome time zone). Subject: `aws-samples/aws-mainframe-modernization-carddemo`, commit `59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e` (working clone `/tmp/cd/repo`; all `app/...` paths are relative to the repo root). Starting inventory: `docs/migration-plan.md`.

## 0. How to read this document

- **Every statement about the code has evidence**: `file:line` or the command that produces it. Line numbers are the physical lines of the file (not the COBOL sequence columns 73-80).
- **Decisions are numbered rules** (R0-R14 for the cut, C1-C3 for copybooks, S1-S6 for vertical scalability, T1-T8 for tests, Q1-Q4 for MQ). Each rule has a precedence order and a tie-break. Another AI applying the same rules to the same inputs must obtain the same partition. The outcome is verifiable with a hash: `sha256(contexts.json) = f7c16d2fd7ee1b04b8ea36f67f3d7973806ead003ba56100654e4949f5fdfdd1` (section 10).
- **Thresholds are numbers**, kept in `configs/carddemo.yaml` and in the tables of this document. Where a threshold is a design choice and not a datum derived from the repo, it is marked *[parameter]* and must be calibrated.
- **What has not been verified is declared** in section 11 (Open points) and flagged inline with *[not verified]*.
- The tools are executable scripts in `tools/bc-method/` (partitioner, extractors, golden fixture generator, screen comparator). In parallel there is the package `legacyscan` in `tools/legacy-analysis/` (sections 8 and 10.3). The two implementations do not produce the same partition: the difference is documented in open point P1.

### 0.1 Summary table

| Question | One-line answer | Where |
|---|---|---|
| How many contexts? | 5 domain + 2 kernel + 3 optional modules (44 programs: 31 base + 13 optional) | 2.5 |
| Who owns a piece of data? | The only online program that writes it; otherwise rules R2-R5, R11 | 2.2 |
| What is shared? | 14 copybooks used by >= 3 contexts, `COMMAREA` (`COCOM01Y`), key and decimal conventions, 3 domain events | 3 |
| Parallelism between agents | Each context = one folder, one package, one set of tables, a single writer; contracts changed in sequence | 4 |
| Scaling to 3000 programs | Recursive hierarchy domain > subdomain > context > module, with thresholds S1-S6 | 5 |
| Functional equivalence | Golden fixtures generated once with GnuCOBOL (batch); CICS requires an emulator *[not verified]* | 6 |
| MQ | Autonomous context `messaging`; the two legacy semantics (syncpoint / no-syncpoint) are different | 7 |

## 1. Minimal vocabulary

- **Data entity**: a VSAM dataset (cluster or AIX) with a domain layout, identified by the *token* of its name (`AWS.M2.CARDDEMO.<TOKEN>.VSAM.KSDS` -> `<TOKEN>`).
- **Online program**: a COBOL program with a `DEFINE TRANSACTION` in `app/csd/CARDDEMO.CSD` (18 transactions).
- **Batch program**: a COBOL program run with `EXEC PGM=` in a JCL (`app/jcl`, 38 files) or without any JCL.
- **Context**: a set of programs, copybooks, BMS maps, JCL and data entities, with **a single write owner** for each entity.
- **Ownership violation**: a program that writes an entity whose owner is another context. It is not hidden: it is listed (`violations.tsv`) and becomes an explicit contract.

## 2. Cut criteria

### 2.1 Actual inventory (commands and results)

```bash
cd /tmp/cd/repo/app
for d in cbl cpy cpy-bms bms jcl proc csd ctl scheduler data/ASCII data/EBCDIC; do echo "$d $(ls $d | wc -l)"; done
rg -c "DEFINE TRANSACTION" csd/CARDDEMO.CSD     # 18
rg -c "DEFINE FILE"        csd/CARDDEMO.CSD     # 8
ls -d app-*                                      # app-authorization-ims-db2-mq app-transaction-type-db2 app-vsam-mq
```

Expected result: `cbl 31, cpy 30, cpy-bms 17, bms 17, jcl 38, proc 2, csd 1, ctl 1, scheduler 2, data/ASCII 9, data/EBCDIC 13`; 20,650 lines in the 31 base programs. The online VSAM files are 8 (`ACCTDAT`, `CARDAIX`, `CARDDAT`, `CCXREF`, `CUSTDAT`, `CXACAIX`, `TRANSACT`, `USRSEC`: `app/csd/CARDDEMO.CSD:1,13,25,37,50,63,76,88`). Three optional modules: `app-authorization-ims-db2-mq`, `app-transaction-type-db2`, `app-vsam-mq` (module `app-transaction-type-db2-mq` **does not exist**: `ls app | rg mq` shows only the other two; verification in `docs/mq-analysis.md` §1).

### 2.2 The cut rules (precedence and tie-break)

The rules apply **in this order**. A rule assigns a program or an entity only if no earlier rule has already assigned it. The tie-break common to all of them is: **ascending lexicographic order of the identifier** (`CTX-<min entity name>`, or program name). The implementation is `partition.py`; each rule cites the function/line of `partition.py` that applies it.

| Rule | Deterministic statement | Evidence that triggers it | Tie-break |
|---|---|---|---|
| **R0** Scope and normalization of datasets | (a) A data entity is a dataset whose name matches `dataset.vsam_regex` (`\.VSAM\.(KSDS\|AIX\.PATH)$`) and whose token is derived from `dataset.token_regex`. (b) A PS with a domain layout is an entity if listed in `dataset.ps_entities` (`DALYTRAN`, layout `CVTRA06Y`). (c) A derived copy is an alias of its source if listed in `dataset.derived` (`TRXFL` -> `TRANSACT`, `app/jcl/CREASTMT.JCL` STEP010, `SORTIN` = `TRANSACT.VSAM.KSDS`). (d) A write to a non-VSAM dataset (GDG, derived PS, `*.IMPORT`) is **not** a write of the entity. (e) A program without JCL inherits the entity from the alias of the `DD` (same ddname in other JCL). | `partition.py` lines 56-84 | alias: the most frequent token (`most_common`) |
| **R1b** Subprogram | A program called with a static `CALL` by **a single** caller, and not a CICS transaction, belongs to the caller's context. | `CBSTM03B` called 5 times only by `CBSTM03A` (`app/cbl/CBSTM03A.CBL:351,377,401,734,746`) | n/a (a single caller by definition) |
| **R2** Entity group | Two entities belong to the same group if an **online** program writes both and is the **only** online writer of at least one of the two. Transitive closure (union-find). | `COACTUPC` writes `ACCTDAT` (`app/cbl/COACTUPC.cbl:4065`) and `CUSTDAT` (`:4085`) and is the only online writer of `CUSTDATA` -> group `{ACCTDATA, CUSTDATA}` | n/a |
| **R3** Context name | The context of a group is named `CTX-<nome minimo del gruppo>`. | `CTX-ACCTDATA`, `CTX-CARDDATA`, `CTX-TRANSACT`, `CTX-USRSEC` | alphabetical order |
| **R4** Owner | Owner of an entity = the context of the group that contains it (only for entities with at least one online writer). | `out/entities.tsv` | n/a |
| **R5** Program with online writes | An online program that writes entities of **one** group belongs to that context. | `COUSR01C/02C/03C` -> `CTX-USRSEC` | n/a |
| **R5b** | If it writes entities of more than one group, it belongs to the group in which it does `EXEC CICS WRITE` (insert). | `COBIL00C`: `WRITE TRANSACT` (`app/cbl/COBIL00C.cbl:512`) and `REWRITE ACCTDAT` (`:379`) -> `CTX-TRANSACT` | R5c: group with the lower id |
| **R6** Read-only online | Belongs to the group with the largest number of **distinct entities** read (only entities with an online writer). | `COSGN00C` reads only `USRSEC` (`app/cbl/COSGN00C.cbl:211`) -> `CTX-USRSEC` | lower id |
| **R8** Online without data access | Belongs to the group of the entity bound to the domain copybooks it uses (binding `INTO/FROM` -> record `01` of the copybook), maximum count. | `CORPT00C` -> `CTX-TRANSACT` (copybook `CVTRA05Y`/`CVTRA03Y`) | lower id |
| **R7** Dispatcher | Online program, zero entities, `XCTL` to >= `rules.dispatcher_min_targets` (3) distinct programs (menus included: `OPT-PGMNAME` tables in the menu copybooks): belongs to the context of the program reached by the entry transaction (`rules.entry_transaction` = `CC00`). | `COMEN01C` (11 destinations), `COADM01C` (6) -> `CTX-USRSEC` (context of `COSGN00C`, `app/csd/CARDDEMO.CSD:378`) | n/a |
| **R1** Platform | Non-online program, without entities, without BMS maps, without domain copybooks: `KERNEL-PLATFORM`. | `COBSWAIT` (13 lines), `CSUTLDTC` (127 lines) | n/a |
| **R9** Single-group read-only batch | A batch that does not write and touches entities of only **one** group follows the data. | `CBACT01C` -> `CTX-ACCTDATA`; `CBACT02C` -> `CTX-CARDDATA`; `CBCUS01C` -> `CTX-ACCTDATA` | n/a |
| **R10** Other batch | Every other batch (writes, or touches >= 2 groups, or no group) goes to `CTX-BATCH` (daily/monthly cycle). | `CBTRN02C`, `CBACT04C`, `CBEXPORT`, `CBTRN01C` ... | n/a |
| **R11** Entity without online writer | (a) written only by batch -> the batch's context; (b) read by >= `rules.kernel_min_readers` (3) distinct contexts (excluding `KERNEL-PLATFORM`) -> `KERNEL-REFDATA`; (c) otherwise the context with the most reader programs. | `TCATBALF` (11a), `CARDXREF` (11b), `TRANCATG`/`TRANTYPE`/`DISCGRP`/`DALYTRAN` (11c) | context with lower id |
| **R12** Optional module | Each directory `app/app-*` is a context `CTX-OPT-<NAME>` with all the programs of `cbl/`. | `ls app/app-*/cbl` | n/a |
| **R13** Cross-context write | A program that writes an entity whose owner is another context is recorded as a violation `WRITE-CROSS` (it becomes an edge `DATA-W`). | `out/violations.tsv`: 4 rows | n/a |
| **R14** Cross-context read | Read of entities of another context: edge `DATA-R`. | `out/violations.tsv`: 24 rows `READ-CROSS` | n/a |

Reading notes:

- **Why R8 comes after R6 but R7 applies after R8**: dispatchers must be excluded from R8 (they would be attracted by the menu copybooks), but they inherit the login context already fixed by R6. The *evaluation* order in the code is R2, R5, R6, R8, R7, R1, R9/R10, R1b, R11, R12, R13/R14.
- **R4, R13, R14** do not assign programs: they define ownership and edges.
- **Why «single online writer»**: in CICS systems the online transactions are the point where data integrity is guaranteed by the domain program; a batch that rewrites the same data (R13) is a violation that must be brought into a contract, not a reason to merge contexts. This prevents `CBTRN02C` (which writes `ACCTDATA`, `TRANSACT`, `TCATBALF`) from merging everything into a single context.

### 2.3 Rules for copybooks (C1-C3)

Implemented in `tools/ownership.py`, threshold in `configs/carddemo.yaml` (`rules.copybook_kernel_min_contexts: 3`).

| Rule | Statement | Outcome on CardDemo (command: `tools/ownership.py` -> `out/copybooks.tsv`) |
|---|---|---|
| **C1** | Copybook included (`COPY`) by programs of **a single** context: private to that context. | 27 private |
| **C2** | Included by >= 3 contexts: `KERNEL-DOMAIN` (shared core, section 3). | 14: `COCOM01Y`, `COTTL01Y`, `CSDAT01Y`, `CSMSG01Y`, `CSMSG02Y`, `CSSTRPFY`, `CSUSR01Y`, `CVACT01Y`, `CVACT02Y`, `CVACT03Y`, `CVCRD01Y`, `CVCUS01Y`, `DFHAID`, `DFHBMSCA` |
| **C3** | Included by exactly 2 contexts: *pair-shared* (bilateral contract, not kernel). | 9, among them `CVTRA05Y` (record `TRANSACTION`: `CTX-BATCH` and `CTX-TRANSACT`) and the six `CMQ*` (two MQ modules) |
| (BMS) | Copybook in `app/cpy-bms` (symbolic map): belongs to the context of the program that includes it. | 17 maps |

Note: the `CMQ*` copybooks are included (`COPY CMQV` etc.) but **are not in the repo** (`rg -il CMQ app` finds only the 3 MQ programs: `docs/mq-analysis.md` §1).

### 2.4 Program x file matrix (R/W)

Generated by `out/access.tsv` (command in 10.2). `R` = read (`EXEC CICS READ/STARTBR/READNEXT/READPREV` or `OPEN INPUT`), `W` = write (`WRITE/REWRITE/DELETE` or `OPEN OUTPUT/I-O/EXTEND` on VSAM), `·` = no access. For programs with subprograms (`CBSTM03A` -> `CBSTM03B`) the accesses are reported on the subprogram that opens the files (rule R1b attributes them to the unit).

| Program | Context | ACCTDATA | CUSTDATA | CARDDATA | CARDXREF | TRANSACT | TCATBALF | TRANCATG | TRANTYPE | DISCGRP | DALYTRAN | USRSEC |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CBACT01C | ACCTDATA | R | · | · | · | · | · | · | · | · | · | · |
| CBACT02C | CARDDATA | · | · | R | · | · | · | · | · | · | · | · |
| CBACT03C | BATCH | · | · | · | R | · | · | · | · | · | · | · |
| CBACT04C | BATCH | W | · | · | R | · | R | · | · | R | · | · |
| CBCUS01C | ACCTDATA | · | R | · | · | · | · | · | · | · | · | · |
| CBEXPORT | BATCH | R | R | R | R | R | · | · | · | · | · | · |
| CBIMPORT | BATCH | · | · | · | · | · | · | · | · | · | · | · |
| CBSTM03A | BATCH | · | · | · | · | · | · | · | · | · | · | · |
| CBSTM03B | BATCH | R | R | · | R | R | · | · | · | · | · | · |
| CBTRN01C | BATCH | R | R | R | R | R | · | · | · | · | R | · |
| CBTRN02C | BATCH | W | · | · | R | W | W | · | · | · | R | · |
| CBTRN03C | TRANSACT | · | · | · | R | R | · | R | R | · | · | · |
| COACTUPC | ACCTDATA | RW | RW | · | R | · | · | · | · | · | · | · |
| COACTVWC | ACCTDATA | R | R | · | R | · | · | · | · | · | · | · |
| COADM01C | USRSEC | · | · | · | · | · | · | · | · | · | · | · |
| COBIL00C | TRANSACT | RW | · | · | R | RW | · | · | · | · | · | · |
| COBSWAIT | KERNEL-PLATFORM | · | · | · | · | · | · | · | · | · | · | · |
| COCRDLIC | CARDDATA | · | · | R | · | · | · | · | · | · | · | · |
| COCRDSLC | CARDDATA | · | · | R | · | · | · | · | · | · | · | · |
| COCRDUPC | CARDDATA | · | · | RW | · | · | · | · | · | · | · | · |
| COMEN01C | USRSEC | · | · | · | · | · | · | · | · | · | · | · |
| CORPT00C | TRANSACT | · | · | · | · | · | · | · | · | · | · | · |
| COSGN00C | USRSEC | · | · | · | · | · | · | · | · | · | · | R |
| COTRN00C | TRANSACT | · | · | · | · | R | · | · | · | · | · | · |
| COTRN01C | TRANSACT | · | · | · | · | R | · | · | · | · | · | · |
| COTRN02C | TRANSACT | · | · | · | R | RW | · | · | · | · | · | · |
| COUSR00C | USRSEC | · | · | · | · | · | · | · | · | · | · | R |
| COUSR01C | USRSEC | · | · | · | · | · | · | · | · | · | · | W |
| COUSR02C | USRSEC | · | · | · | · | · | · | · | · | · | · | RW |
| COUSR03C | USRSEC | · | · | · | · | · | · | · | · | · | · | RW |
| CSUTLDTC | KERNEL-PLATFORM | · | · | · | · | · | · | · | · | · | · | · |

Rows to read with caution (limits of the extraction, not errors of the matrix):

- `CBIMPORT` does not write any VSAM entity: its outputs are `*.IMPORT` (`app/jcl/CBIMPORT.jcl:33-49`, `DSN=...CUSTDATA.IMPORT` etc.), derived PS excluded by R0(d). It reads `EXPORT.DATA`, which does not satisfy `vsam_regex` (name without `.VSAM.KSDS`): see P4.
- `CBSTM03A`: the file accesses happen in `CBSTM03B` (`CALL` to `app/cbl/CBSTM03A.CBL:351`).
- `CORPT00C` and the dispatchers do not access files: they are assigned by R8/R7.
- `app/cbl/CBTRN01C.cbl` does not appear in any JCL (`rg -l CBTRN01C app/jcl app/proc` -> no results): it is code not executed by the repo; see 2.6.

### 2.5 Outcome: context -> programs, copybooks, BMS, JCL, entities

Source: `out/ownership.tsv` (hash `fd37f8168f5e0b35...`), generated by `tools/ownership.py`. «Private copybooks» excludes the kernel (14, table C2) and the pairs (9, C3).

| Context | Programs (LOC) | Private copybooks | BMS maps | JCL | Owned data entities |
|---|---|---|---|---|---|
| **CTX-USRSEC** (users, security, navigation) | COSGN00C, COMEN01C, COADM01C, COUSR00C, COUSR01C, COUSR02C, COUSR03C (1,897 lines, 7 programs) | COADM02Y, COMEN02Y, (CSUSR01Y is kernel) | COSGN00, COMEN01, COADM01, COUSR00-03 | - | USRSEC |
| **CTX-ACCTDATA** (accounts and customers) | COACTVWC, COACTUPC, CBACT01C, CBCUS01C (4,666 lines, 4) | CODATECN, CSLKPCDY, CSUTLDPY | COACTVW, COACTUP | READACCT, READCUST | ACCTDATA, CUSTDATA |
| **CTX-CARDDATA** (cards) | COCRDLIC, COCRDSLC, COCRDUPC, CBACT02C (3,521 lines, 4) | - | COCRDLI, COCRDSL, COCRDUP | READCARD | CARDDATA |
| **CTX-TRANSACT** (transactions, payments, reports) | COTRN00C, COTRN01C, COTRN02C, COBIL00C, CORPT00C, CBTRN03C (2,888 lines, 6) | CVTRA03Y, CVTRA04Y, CVTRA07Y | COTRN00-02, COBIL00, CORPT00 | TRANREPT | TRANSACT, TRANCATG, TRANTYPE |
| **CTX-BATCH** (batch cycle) | CBTRN02C, CBACT04C, CBSTM03A, CBSTM03B, CBEXPORT, CBIMPORT, CBTRN01C, CBACT03C (3,614 lines, 8) | COSTM01, CUSTREC, CVEXPORT, CVTRA01Y, CVTRA02Y, CVTRA06Y | - | POSTTRAN, INTCALC, CREASTMT, CBEXPORT, CBIMPORT, READXREF | TCATBALF, DISCGRP, DALYTRAN |
| **KERNEL-PLATFORM** | COBSWAIT, CSUTLDTC (140 lines) | - | - | WAITSTEP | - |
| **KERNEL-REFDATA** | none | - | - | - | CARDXREF (read-only) |
| **CTX-OPT-VSAM-MQ** | COACCT01, CODATE01 | - | - | - | none (reads `ACCTDAT`) |
| **CTX-OPT-AUTHORIZATION-IMS-DB2-MQ** | COPAUA0C, COPAUS0C, COPAUS1C, COPAUS2C, CBPAUP0C, DBUNLDGS, PAUDBLOD, PAUDBUNL | 11 copybooks `CCPAU*`, `CIPAU*`, `COPAU0*`, PCB | (module maps) | module jobs | IMS/DB2 tables (outside VSAM) |
| **CTX-OPT-TRANSACTION-TYPE-DB2** | COTRTLIC, COTRTUPC, COBTUPDT | COTRTLI, COTRTUP | (module maps) | module jobs | DB2 tables |

«LOC» = non-comment lines of code (columns 7-72); the values are in `out/metrics.tsv`. No base program is left without a context (`awk` on `out/units.tsv`: 31 rows, no `CTX-?`).

**Edges between contexts** (`tools/ctx_edges.py out`; source `out/archi.tsv`):

```
CTX-BATCH     -> CTX-ACCTDATA  DATA-W 2 (CBACT04C, CBTRN02C)      DATA-R 6
CTX-BATCH     -> CTX-TRANSACT  DATA-W 1 (CBTRN02C->TRANSACT)      DATA-R 3
CTX-BATCH     -> CTX-CARDDATA  DATA-R 2     CTX-BATCH -> KERNEL-REFDATA DATA-R 6
CTX-TRANSACT  -> CTX-ACCTDATA  DATA-W 1 (COBIL00C->ACCTDATA)      DATA-R 1
CTX-TRANSACT  -> KERNEL-REFDATA DATA-R 4    CTX-ACCTDATA -> KERNEL-REFDATA DATA-R 2
CTX-USRSEC    -> {ACCTDATA 2, CARDDATA 3, TRANSACT 5}  NAV (XCTL from the menu)
```

Coupling (`out/metrics.tsv`): `CTX-USRSEC` has 0 outgoing and 0 incoming data edges; `CTX-CARDDATA` 0 outgoing, 2 incoming; `CTX-ACCTDATA` 10 incoming (most of them from `CTX-BATCH`).

### 2.6 Edge cases: resolution rules

| Case | Verifiable fact | Rule and decision |
|---|---|---|
| **`CVACT03Y` / `CARDXREF`** (card-account xref) | The copybook is included by 10 programs (`rg -n "COPY CVACT03Y" app/cbl`: `CBACT03C.cbl:45`, `CBACT04C.cbl:102`, `CBEXPORT.cbl:81`, `CBIMPORT.cbl:94`, `CBTRN01C.cbl:109`, `CBTRN02C.cbl:112`, `CBTRN03C.cbl:98`, `COACTUPC.cbl:643`, `COACTVWC.cbl:251`, `COBIL00C.cbl:81`; in `COCRDSLC.cbl:237` and `COCRDUPC.cbl:356` the line is commented out). No program writes it (`out/access.tsv`: only `R`). Read by 3+ contexts. | **R11b + C2**: the entity `CARDXREF` and the copybook are `KERNEL-REFDATA`, read-only. The new code exposes a read-only `XrefLookup` (read API). Whoever wants to write it in the future must open a contract (section 3.5). |
| **`COBIL00C` writes several entities** | `REWRITE ACCTDAT` (`app/cbl/COBIL00C.cbl:379`) and `WRITE TRANSACT` (`:512`). `ACCTDATA` is owned by `CTX-ACCTDATA` (writer `COACTUPC`). | **R5b**: goes to `CTX-TRANSACT` (inserts `TRANSACT`). The write on `ACCTDATA` is an R13 violation and becomes the **contract `DebitAccount`** (synchronous command towards `CTX-ACCTDATA`, same DB transaction: section 3.3). |
| **`CORPT00C` launches a batch** | It builds a JCL in memory (`app/cbl/CORPT00C.cbl:81-94`, `"//STEP10 EXEC PROC=TRANREPT"`) and submits it (`PERFORM SUBMIT-JOB-TO-INTRDR`, `:238,255,435`). `TRANREPT` runs `CBTRN03C` (`app/jcl/TRANREPT.jcl:59`). | **R8** assigns `CORPT00C` to `CTX-TRANSACT`; `CBTRN03C` is in `CTX-TRANSACT` (reads `TRANSACT`, `TRANCATG`, `TRANTYPE`). The invocation is internal to the context: no edge. In the new system `POST /reports` enqueues a job in the same context. |
| **`CBTRN01C` without JCL** | `rg -l "CBTRN01C" app/jcl app/proc app/scheduler` returns nothing. It reads 5 entities of 3 contexts. | **R10**: `CTX-BATCH`, marked `non-schedulato`. No end-to-end test is written for a flow that the repo does not run; the unit test remains. Open point P6. |
| **`CBSTM03B` (subprogram)** | Called only by `CBSTM03A` (5 `CALL`). | **R1b**: same context as the caller. |
| **`CBEXPORT` / `CBIMPORT`** | `CBEXPORT` reads 5 entities of 3 contexts (`app/jcl/CBEXPORT.jcl:49-54`); `CBIMPORT` writes only PS `*.IMPORT`. | **R10** for both (branch migration in the batch cycle). No cross-context write; only `DATA-R`. |
| **Login and menu** | `COSGN00C` (trans. `CC00`) reads `USRSEC`; `COMEN01C`/`COADM01C` do not touch data and do `XCTL` towards 11 and 6 programs. | **R6/R7**: all in `CTX-USRSEC`. The only relationship with the other contexts is the navigation `XCTL` (edge `NAV`), which generates no data dependency. |
| **`DALYTRAN`, `TRXFL`, PS** | `DALYTRAN` is PS but has layout `CVTRA06Y`; `TRXFL` is a copy of `TRANSACT` (`CREASTMT.JCL`). | **R0(b)(c)**: the first is an entity, the second an alias. |
| **Optional modules** | Directory `app/app-*`. | **R12**: one context per module; MQ treated in section 7. |

## 3. Shared core (Shared Kernel)

The shared core is the small set of contracts that lets separate contexts behave like **a single application**. It contains no domain logic: it contains types, conventions, events, session, pipeline and parity tests. It is a versioned module (`carddemo-kernel`) that no context owns and that is changed only with procedure 3.7.

### 3.1 Data contracts (domain types)

The kernel contains the 14 copybooks classified C2 (2.3), translated once into Java types. Records involving several contexts pairwise (C3, e.g. `CVTRA05Y` = `TRANSACTION`) live in the pair's contract, not in the kernel.

| Kernel type | Source (`file:line`) | Translation rule |
|---|---|---|
| `AccountId` | `ACCT-ID PIC 9(11)` (`app/cpy/CVACT01Y.cpy:5`) | `String` of 11 digits with leading zeros; never `long` (the zeros are lost) |
| `Money` | `ACCT-CURR-BAL PIC S9(10)V99` (`CVACT01Y.cpy:7`), `TRAN-AMT PIC S9(09)V99` (`app/cpy/CVTRA05Y.cpy`, line after `TRAN-DESC`; `rg -n "TRAN-AMT" app/cpy/CVTRA05Y.cpy`), `DIS-INT-RATE PIC S9(04)V99` (`CVTRA02Y.cpy:9`) | `BigDecimal` with scale 2 and explicit `RoundingMode` per operation; `PostgreSQL NUMERIC(p,2)` with `p` = integer digits + 2 (12, 11, 6). `float`/`double` forbidden |
| `CardNumber` | `TRAN-CARD-NUM PIC X(16)` | `String` of 16 characters |
| `TranId` | `TRAN-ID PIC X(16)` (`CVTRA05Y.cpy`); generation `ADD 1 TO WS-TRAN-ID-NUM` (`app/cbl/COBIL00C.cbl:216-219`, `COTRN02C.cbl:449`) | `String` of 16 digits, monotonic sequence (section 6.5) |
| `UserId` | `SEC-USR-ID PIC X(08)` (`app/cpy/CSUSR01Y.cpy:18`) | `String` of <= 8 |
| Record layouts | The `PIC` of the 14 C2 copybooks | One Java record per copybook, generated from the copybook (not written by hand) |

**Key conventions** (verifiable in `app/jcl/*FILE.jcl`, `KEYS(lunghezza offset)`): `ACCTFILE` 11 (`ACCTFILE.jcl:40`), `CARDFILE` 16 (`:54`) with AIX on account `KEYS(11 16)` (`:85`), `XREFFILE` 16 (`:43`) with AIX `KEYS(11,25)` (`:74`), `TRANFILE` 16 (`:53`) with AIX `KEYS(26 304)` (`:84`: the alternate key is `TRAN-PROC-TS`). Rule K1: every VSAM primary key becomes a PostgreSQL primary key with the same textual type; every AIX becomes a secondary index with the same logical name. Rule K2: browses (`STARTBR/READNEXT`) become explicit `ORDER BY <chiave>` (category N7 of `nondeterminism.md`: 35 occurrences in 5 files).

### 3.2 `COMMAREA` as a session contract

`CARDDEMO-COMMAREA` (`app/cpy/COCOM01Y.cpy`, 47 lines) is passed to every `XCTL` and `RETURN TRANSID` (`rg -n "COMMAREA\(CARDDEMO-COMMAREA\)" app/cbl`: e.g. `COBIL00C.cbl:148,283`). The fields (`COCOM01Y.cpy:21-44`): `CDEMO-FROM-TRANID`, `FROM-PROGRAM`, `TO-TRANID`, `TO-PROGRAM`, `USER-ID`, `USER-TYPE`, `PGM-CONTEXT`, `CUST-ID/FNAME/MNAME/LNAME`, `ACCT-ID`, `ACCT-STATUS`, `CARD-NUM`, `LAST-MAP`, `LAST-MAPSET`.

Rule S0 (session): the `COMMAREA` becomes the session token of the new system (`SessionContext`, defined in the kernel). It is serialized as JSON in the cookie/server session; each context reads only the fields it declares in `contract.yaml` (`reads_session: [USER-ID, USER-TYPE, ACCT-ID]`) and writes only its own. The parity test (3.6) verifies that, for every navigation sequence, the fields of the `COMMAREA` after each step coincide with the session of the new system. The `XCTL` between different contexts (edges `NAV` in 2.5) becomes a UI navigation between modules, with the session as the only shared datum.

### 3.3 Domain events between contexts

Events are the synchronous or asynchronous form of the `DATA-W` edges and of the temporal coordination points. Each event has **evidence** in the legacy.

| Event / command | Producer -> consumer | Legacy evidence | Target form |
|---|---|---|---|
| `PaymentRegistered{tranId, accountId, cardNum, amount}` | `CTX-TRANSACT` (`COBIL00C`) -> `CTX-ACCTDATA` | `WRITE TRANSACT` (`COBIL00C.cbl:512`) + `REWRITE ACCTDAT` (`:379`) in the same task | **Synchronous command** `DebitAccount` in the same DB transaction (not an asynchronous event: the legacy is atomic) |
| `TransactionPosted{tranId, accountId, categoryKey, amount}` | `CTX-BATCH` (`CBTRN02C`) -> `CTX-ACCTDATA`, `CTX-TRANSACT` | `REWRITE ACCTDATA` (`CBTRN02C.cbl:554`), `WRITE TRANSACT` (`:564`), `REWRITE/WRITE TCATBALF` (`:528,:510`) | Write to the owners' tables through their internal APIs; audit event |
| `DailyBatchStarted/Finished{job, date}` | `CTX-BATCH` -> all | Control-M chain `CLOSEFIL > INTCALC > COMBTRAN > WAITSTEP > OPENFIL` (`app/scheduler/CardDemo.controlm`, folder `MONTHLY-InterestCalculation`; source `test-groups.json`, `critical_flows.batch_scheduler`) | Event that suspends the online contexts that write (equivalent of `CLOSEFIL`/`OPENFIL`) |
| `AccountInquiryRequested/Replied` | Messaging context | `COACCT01.cbl:393-404`, see section 7 | JMS message |

Rule E1: an event that represents an existing `DATA-W` edge in the legacy is **synchronous** (same transaction) unless the legacy already decouples it with a queue. Rule E2: every event has a name, a version (`v1`), a JSON schema, a single producer. Events that are not new relative to the legacy (none, so far) require an explicit design decision.

### 3.4 A single CI pipeline and parity tests

- A single pipeline (`.github/workflows/ci.yml`) with three stages: (1) `build` (compiles the kernel and **all** contexts), (2) `contract-check` (generates the types from the copybooks and compares them with the committed types; fails if they differ), (3) `parity` (runs the characterization suites of every context, section 6). A context cannot be merged if a stage fails, even in a context it did not touch.
- **Parity test** = the same golden fixtures (6.3) run on the new system. They are what makes the contexts work as a single application: if the contract between two contexts diverges from the legacy, the other context's test fails.

### 3.5 How the core holds the contexts together

1. **Same types**: each context imports only `carddemo-kernel` for the shared types; it does not import other contexts (verifiable rule: `rg "import .*carddemo\.(accounts|cards|transactions|users|batch)" <contesto>` must give 0 rows outside its own package).
2. **Same session**: a single `SessionContext`.
3. **Same events**: a single schema per event.
4. **Same pipeline and the same parity tests**.
5. **Data**: a context does not read the tables of another; it uses the read API published by the owner (for `CARDXREF`, `XrefLookup` of the reference kernel).

### 3.6 Contract versioning rule

Every contract (`contracts/<nome>/vN/`) has `schema.json`, `contract.yaml` (producer, consumers, `reads_session`), and the SHA-256 hash of its schema in `contracts.lock`.

| Type of change | Version | Procedure |
|---|---|---|
| Addition of an **optional** field or a new event | minor (`v1.1`) | Issue `contract-change`; one context at a time (4.4); consumers do not need to change |
| Removal/rename of a field, change of type, scale or key | **major** (`v2`) | The two schemas coexist until all the consumers declared in `contract.yaml` have migrated (pipeline: fails if a consumer still declares `v1` after the removal date in `contracts.lock`) |
| Change to a C2 copybook | major | Regenerates the types (3.1), all contexts recompile and rerun the parity tests |

### 3.7 Size of the core (verifiable)

`out/copybooks.tsv`: 67 copybooks used = 27 private + 14 kernel + 9 pair-shared + 17 BMS (`cut -f2 out/copybooks.tsv | sort | uniq -c`). Excluding the 17 BMS, the kernel is 14/50 = 28% of the domain copybooks; two of the 14 are supplied by IBM (`DFHAID`, `DFHBMSCA`), so the kernel copybooks written by the project are 12/48 = 25%. Rule K3: if the kernel copybooks written by the project exceed 30% *[parameter, not calibrated]* the cuts are reviewed before growing. CardDemo is below the threshold, but close: the reason is the messaging and layout copybooks (`CSMSG01Y`, `CSDAT01Y`, `COTTL01Y`) used by all the online programs.

## 4. Horizontal scalability

### 4.1 Why the contexts are separated enough to be implemented in parallel

It is not a judgment: there are four measurable properties in `out/`.

| Property | Measure | CardDemo value |
|---|---|---|
| H1 A single writer per datum | number of entities with more than one writer context after R13 | 4 violations, all between `CTX-BATCH`/`CTX-TRANSACT` and an owner, all made explicit as contracts (3.3) |
| H2 Rare write data edges | `DATA-W` total | 4 (out of 24+4 data edges) |
| H3 Contexts without outgoing data edges | `cross_write_out = cross_read_out = 0` | `CTX-USRSEC` and `CTX-CARDDATA` can be implemented without waiting for any other context (only `XrefLookup` for reading, for cards, via the kernel) |
| H4 Clear static dependencies | acyclic graph `edges.tsv` on the edges `DATA-W` | `CTX-BATCH` -> {`CTX-ACCTDATA`, `CTX-TRANSACT`}; `CTX-TRANSACT` -> `CTX-ACCTDATA` (no cycles) |

The graph `DATA-W` is acyclic: recommended (topological) implementation order: `KERNEL-*` -> `CTX-USRSEC`, `CTX-CARDDATA` (no dependency) -> `CTX-ACCTDATA` -> `CTX-TRANSACT` -> `CTX-BATCH`. The first two are done in parallel with the kernel.

### 4.2 Anti-conflict rules (A1-A7)

| Rule | Statement | How it is verified |
|---|---|---|
| **A1** Folder ownership | A context = a folder `contexts/<id>/` (code, tests, migrations, `contract.yaml`). An agent writes only in the folder of the assigned context. | `CODEOWNERS` + CI check: `git diff --name-only origin/main...HEAD` allowed only under `contexts/<id>/` (+ contract file if the issue is `contract-change`) |
| **A2** Isolated worktrees | One `git worktree` per agent and per issue: `git worktree add ../wt/<issue> -b agent/<ctx>/<issue>` | no shared state between agents |
| **A3** A single writer per table | The migrations of a table live only in the owner context (`R4`). The tables of the other contexts are used only via API. | `rg "CREATE TABLE\|ALTER TABLE" contexts/*/db/migration` -> every table appears in a single folder |
| **A4** Contract changes in sequence | Only one `contract-change` issue open at a time per contract (lock on the `locked:<contratto>` label) | the selector (below) does not assign two issues with the same label |
| **A5** Issue lock by the selector | The selector assigns the issue by setting `assignee` and the `in-progress` label in an atomic operation; if the label is already present, it discards. | selector log; test `gh issue list --label in-progress` consistent with the worktrees |
| **A6** Merge queue | Merge queue: every PR is rebased (`rebase`) on `main` before the merge and reruns the CI. | branch protection `merge queue` |
| **A7** No shared file touched | `kernel/`, `contracts/`, `docker-compose.yml`, `ci.yml` can be modified only by issues `contract-change`/`platform`. | CODEOWNERS |

### 4.3 How contexts are assigned to agents

Deterministic procedure of the selector (part of the method: *selector, executor, adversarial validator*):

1. Sort the contexts by topological order (4.1); on ties, by ascending `M_domain` (sum of programs + outgoing edges + incoming edges in the domain) and then by name.
2. A context is **assignable** if (a) all the contexts it depends on in `DATA-W` are already `done`, or the contract with them is already published in `contracts/` (`status: published`), and (b) no other agent owns it.
3. Within the context, issues are ordered by: contracts > DB schema > characterization tests > programs in ascending order of LOC.
4. One agent = one context at a time, with several sequential issues in its worktree. With N agents, N assignable contexts are assigned. On CardDemo the maximum width of the graph is 3 (kernel + `CTX-USRSEC` + `CTX-CARDDATA`).

### 4.4 What happens when a contract change is needed

1. The agent that finds the need opens a `contract-change` issue with the proposed diff and stops at that point (state `blocked:contract`).
2. The selector applies `locked:<contratto>` (A4). **One** agent at a time works on the contract, in the kernel.
3. The change goes through procedure 3.6 (minor or major), regenerates the types and the CI (`contract-check`).
4. After the merge, all open worktrees receive a `rebase` (A6). Consumers with red tests automatically become child issues.
5. A major change requires a review of the parity tests: the golden fixtures **do not change** (they are produced by the COBOL); only the adapter changes.

### 4.5 Declared limits

Parallelism stops at two points, both visible in the data: (a) `CTX-BATCH` depends on four other contexts for reading (17 outgoing `DATA-R` edges) and for this reason goes last; (b) `COBIL00C` requires a synchronous contract between `CTX-TRANSACT` and `CTX-ACCTDATA`. No real throughput of parallel agents was measured *[not verified]*.

## 5. Vertical scalability

### 5.1 Why the same method holds from 30 to 3,000 programs

The method operates on **graphs**, not on programs: a program-data graph (R/W accesses, `access.tsv`), a control graph (`CALL/XCTL/START/SUBMIT`, `xctl.tsv`), a copybook graph. Rules R0-R14 are local (they look at a program and its neighbours) and ordered; the cost grows linearly with the lines of code. Measurement on CardDemo: `partition.py` ≈15 s for 20,650 lines of COBOL (unoptimized regex implementation); `python -m legacyscan all` 0.7 s (same repo, `time` on the shell). The extrapolation to 3,000 programs was not measured *[not verified]*; test proposed in 5.5.

### 5.2 Recursive hierarchy

```
domain             (e.g. "credit cards")              <- level 0: repo root
  └─ subdomain     (e.g. "authorizations", "issuing") <- level 1: cluster of contexts with internal DATA-W edges
       └─ context  (CTX-*, rules R0-R14)              <- level 2: unit of data ownership and of assignment to agents
            └─ module (group of programs/jobs)        <- level 3: subset that shares a private copybook
```

Rule V1 (recursion): apply R0-R14 at level 2. If a context exceeds a threshold S1-S5 (5.4), apply the same rules **inside** the context, treating the internal logical tables as entities (for CICS: the entities inside a file, by 01 record layout) and the edges to the outside as the «external boundary». The starting unit is always «the single writer»: subcontexts form around subsets of records with distinct writers.

### 5.3 Automatic partitioning

1. **Static graph analysis** (already done by R0-R14, `partition.py`).
2. **Community detection** as a check, not as a decision: `tools/community.py` builds the program-entity graph (weights: `W`=3, `R`=1) plus the `XCTL` (weight 0.5) and applies Louvain with a fixed seed. On CardDemo (31 programs) the agreement with `partition.py` is 24/31 (0.77) with seed 42 and 1, and 23/31 (0.74) with seed 7: the result **depends on the seed**, so it cannot decide a cut. It serves two purposes: to identify programs that the rules assign to one context but that the graph ties to another (candidates for review) and, at large scale, to propose initial groupings.
3. **Data ownership is a hard constraint**: no community may put two online writers of the same entity in different contexts (R2/R4), nor separate entities co-written by a single online program (R2). The groupings proposed by the communities apply only if they respect these constraints; otherwise the rule wins.

### 5.4 Explicit thresholds for splitting a context further (S1-S6)

Computed from `out/metrics.tsv` and `tools/ownership.py`. All *[parameter]*, to be calibrated with more repos; the current CardDemo values are reported to show that no threshold is chosen ad hoc without a datum.

| Threshold | Condition to **evaluate** the split | Maximum value on CardDemo (context) |
|---|---|---|
| S1 programs | > 12 programs in the context | 8 (`CTX-BATCH`) |
| S2 size | > 10,000 lines of code (non-comment) in the context | 4,666 (`CTX-ACCTDATA`) |
| S3 owned entities | > 4 data entities | 3 (`CTX-BATCH`, `CTX-TRANSACT`) |
| S4 coupling | cross-context data edges (in + out) > 15 | **20** (`CTX-BATCH`: 3 `DATA-W` + 17 `DATA-R` outgoing, 0 incoming) |
| S5 cohesion/coupling ratio | (edges internal to the context) / (internal + cross edges) < 0.5 | not computed for the base contexts *[not verified]* |
| S6 agent context | sources + copybooks of the context > 600,000 bytes *[parameter]* (≈150,000 tokens at 4 bytes/token: **unverified estimate**) | 382,766 bytes (`CTX-ACCTDATA`: 281,591 programs + 101,175 copybooks) |

Outcome: **only one context exceeds a threshold: `CTX-BATCH` for S4**. The observation is consistent with open point P1: `CTX-BATCH` is an aggregator; it can (a) be split by job (`POSTTRAN`, `INTCALC`, `CREASTMT`, `CBEXPORT/CBIMPORT`), or (b) each batch can be assigned to the owner of the data (alternative of the `legacyscan` partitioner, section 8 and P1). The choice is decided with rule V2: if the split by job **reduces** the maximum number of cross edges per context below threshold S4, split; otherwise do not.

The program `COACTUPC` alone is worth 3,368 lines of code (columns 7-72 without comments, `out/units.tsv`; 4,236 physical lines with `wc -l app/cbl/COACTUPC.cbl`): this is the case where the bottleneck is a single program, not the context. S2 applies to the context; for a single program rule V3 is used: > 3,000 lines -> the program is a unit on its own (one issue per `PROCEDURE DIVISION` section, not one issue per program).

### 5.5 When NOT to split

- **N1** If the two proposed subsets share a write on the same entity (it would violate R2/R4), do not split.
- **N2** If after the split the cross edges are more than before (the number of contracts to maintain grows), do not split.
- **N3** If the context has < 4 programs and < 2,000 lines, do not split (cost of contracts > benefit): `CTX-CARDDATA` (4 programs, 3,521 lines, 0 outgoing edges) remains a context.
- **N4** If the split is needed only for size but the subsets have no entities of their own, split by **issue**, not by context.

Proposed scale test (not run): replicate the 31 base programs N times with renamed identifiers and distinct entities (`ACCTDATA_k`), run `partition.py`, verify that (i) the number of contexts is N x 5, (ii) the time grows linearly (±20%), (iii) no program changes context with respect to the single run.

## 6. Test strategy for functional equivalence legacy vs new

**Principle.** The oracle is the original COBOL run on fixed inputs, not a hand-written specification. The exact outputs are recorded only once (golden fixtures), masked where they are not deterministic, and compared with the new system. The test does not say that the new code is «right»: it says that it behaves like the old one on the recorded cases.

### 6.0 Feasibility: what was run and what was not

| Component | Status | Evidence |
|---|---|---|
| COBOL batch with GnuCOBOL 3.2.0 | **Verified**: `READCARD` (`CBACT02C`), `POSTTRAN` (`CBTRN02C`), `INTCALC` (`CBACT04C`) compile and run; reproducible output (two runs, same `MANIFEST.sha256`) | `tools/gen_golden.sh`; `repeat.sh` checks `manifest golden riproducibile` and `sha256 MANIFEST golden` |
| Programs that call `CEE3ABD` | They compile with a stub (`tools/cobol/ceestub.cob`): the Language Environment abend is **not** reproduced | stub written in this work |
| `CBSTM03A/B` (`CREASTMT`), `CBTRN03C` (`TRANREPT`), `CBTRN01C`, `CBEXPORT/CBIMPORT`, `COMBTRAN` (sort) | **Not run** *[not verified]* | -- |
| Online CICS transactions (`EXEC CICS`, BMS) | **Not run**. A `EXEC CICS` does not compile with `cobc` without a CICS runtime/preprocessor | -- |
| Equivalence with z/OS | **Not verified**: the repo contains input data (`app/data/ASCII`, `app/data/EBCDIC`) but no output of a real job. The golden files are produced by GnuCOBOL, not by a mainframe | `ls app/data` |
| EBCDIC fixtures | **Not used** *[not verified]*: the ASCII ones were used. The ASCII files already contain the sign characters in *overpunch* (`rg -c '[{}]' app/data/ASCII/acctdata.txt` = 50 rows), which is why the programs are compiled with `cobc -fsign=EBCDIC` | `tools/gen_golden.sh` line `build()` |

### 6.1 Horizontal: a characterization suite for every context

Each context has an **isolated** suite: it does not import fixtures, helpers or data of other contexts (except the types kernel). Adding a context = adding its folder `characterization/<contesto>/`; no other suite is modified.

```
characterization/
├── README.md                       # how to run (refers to "How to repeat")
├── tools/                          # shared scripts, not per context (versioned together)
│   ├── gen_golden.sh               # runs the COBOL and writes the goldens
│   ├── mask.py                     # deterministic masks (6.4)
│   ├── compare_screen.py           # BMS vs REST screen comparison (6.5)
│   └── cobol/                      # GnuCOBOL loader/dumper, CEE3ABD stub
├── golden/                         # generated once, immutable (6.3)
│   ├── MANIFEST.sha256  ENV.txt  INPUTS.sha256
│   ├── cards/READCARD.stdout.txt
│   └── batch/POSTTRAN.* INTCALC.*
├── users-security/                 # one context = one folder
│   ├── scenarios/                  # key sequences and inputs (JSON) for transactions CC00, CA00, CU00-CU03
│   ├── golden-screens/             # captured legacy screens (6.5)
│   ├── masks.json                  # context-specific masks
│   └── test_*.py|*.java            # tests of the context only
├── accounts/    cards/    transactions/    batch/    messaging/    # idem
└── integration/                    # subsets of contexts (6.2), only references to existing goldens
    └── subset-accounts-transactions-batch/
```

Rules:

- **T1 (isolation)**: a suite reads only `golden/` and its own folder. CI check: `rg "\.\./(accounts|cards|transactions|batch|users-security|messaging)/" characterization/<ctx>` must give 0 rows outside its own context.
- **T2 (addition)**: adding a context does not change the hash of any existing golden. Check: `sha256sum -c golden/MANIFEST.sha256` passes before and after.

### 6.2 Vertical: three levels

**Level 1, unit (seconds, per single context).** One test per program and per observable branch on the goldens of the context. Example: `CBACT02C` prints the card records (52 lines of stdout in `golden/cards/READCARD.stdout.txt`, hash `49fee7f3...`); the new `CardReader` produces the same text. Execution: only the touched context.

**Level 2, integration (for subsets of linked contexts).** The subsets derive from the edges of the matrix (`tools/ctx_edges.py`), with three rules:

| Rule | Statement | Subsets on CardDemo |
|---|---|---|
| **T3** | Connected components of the graph restricted to the `DATA-W` edges (kernels excluded): they are tested together, because a cross-context write has an observable effect only jointly | `{CTX-ACCTDATA, CTX-BATCH, CTX-TRANSACT}` (`SUBSET-W` in `out/subsets.txt`) |
| **T4** | Pairs with only `DATA-R` edges: pair test (the producer prepares the state, the consumer reads it) | `CTX-BATCH -> CTX-ACCTDATA`, `CTX-BATCH -> CTX-CARDDATA`, `CTX-BATCH -> CTX-TRANSACT`, `CTX-TRANSACT -> CTX-ACCTDATA` (`PAIR-R`) |
| **T5** | Contexts without data edges (only `NAV` towards the others or none): no data integration test; only navigation tests (screen sequence) | `CTX-USRSEC`, `CTX-CARDDATA`, `KERNEL-*` |

**Level 3, end-to-end per critical flow (not on the whole system).** A flow is a path with an entry (transaction or job) and an observable exit. The CardDemo flows, with the evidence:

| # | Flow | Entry | Contexts | Evidence | Oracle |
|---|---|---|---|---|---|
| F1 | Login | trans. `CC00` -> `COSGN00C` | USRSEC | `app/csd/CARDDEMO.CSD:378`; `READ USRSEC` `COSGN00C.cbl:211`; two `XCTL` (`:231,:236`) towards admin/user menu | screens (6.5) + `COMMAREA` |
| F2 | Menu | `COMEN01C`, `COADM01C` | USRSEC -> {ACCTDATA, CARDDATA, TRANSACT} | 11 and 6 destinations `XCTL` (`out/xctl.tsv`) | PF/ENTER sequence and `COMMAREA` |
| F3 | Account view | `COACTVWC` | ACCTDATA (+ read of `CARDXREF`) | `READ CXACAIX`, `ACCTDAT`, `CUSTDAT` (`out/access.tsv`) | map `COACTVW` field by field |
| F4 | Account update | `COACTUPC` | ACCTDATA | `REWRITE ACCTDAT/CUSTDAT` `COACTUPC.cbl:4065,4085` | file state after + map `COACTUP` |
| F5 | Bill payment | `COBIL00C` | TRANSACT -> ACCTDATA | `WRITE TRANSACT` `:512`, `REWRITE ACCTDAT` `:379`, id = last + 1 (`:212-219`) | record `TRANSACT` (with id) + account balance |
| F6 | Add transaction | `COTRN02C` | TRANSACT | `WRITE TRANSACT` `COTRN02C.cbl:713`; `ADD 1 TO WS-TRAN-ID-N` `:449` | record written |
| F7 | POSTTRAN | job `POSTTRAN`, `CBTRN02C` | BATCH -> ACCTDATA, TRANSACT | `app/jcl/POSTTRAN.jcl:23`; `rc=4` if rejects (`CBTRN02C.cbl:230`) | `ACCTFILE`, `TCATBALF`, `TRANSACT`, `DALYREJS` (6.3) |
| F8 | INTCALC | job `INTCALC`, `CBACT04C`, `PARM='2022071800'` | BATCH -> ACCTDATA | `app/jcl/INTCALC.jcl:22`; `REWRITE ACCTDATA` `CBACT04C.cbl:356` | interest transactions + `ACCTFILE` |
| F9 | CREASTMT | job `CREASTMT`, `CBSTM03A/B` | BATCH | `app/jcl/CREASTMT.JCL:79`; `CALL 'CBSTM03B'` `CBSTM03A.CBL:351` | statements *[not run]* |
| F10 | Transaction report | `CORPT00C` -> `TRANREPT` -> `CBTRN03C` | TRANSACT | `CORPT00C.cbl:94,238`; `TRANREPT.jcl:59` | report *[not run]* |
| F11 | Monthly cycle | Control-M chain `CLOSEFIL > INTCALC > COMBTRAN > WAITSTEP > OPENFIL` | BATCH + kernel | `app/scheduler/CardDemo.controlm` (`test-groups.json: critical_flows.batch_scheduler`) | order and return codes |
| F12 | User management | `COUSR00C-03C` | USRSEC | `WRITE/REWRITE/DELETE USRSEC` (`COUSR01C.cbl:240`, `COUSR02C.cbl:360`, `COUSR03C.cbl:307`) | state `USRSEC` |
| F13 | Cards | `COCRDLIC`, `COCRDSLC`, `COCRDUPC` | CARDDATA | `REWRITE CARDDAT` `COCRDUPC.cbl:1477` | maps + file state |
| F14 | MQ | `CODATE01`, `COACCT01` | messaging | section 7 | messages in/out |

Rule **T6** (coverage): every flow has at least one «happy path» case and one for each observable error branch (e.g. F7: the 38 rejections of the recorded run are 38 cases). The E2E test does not recheck the detail already covered at levels 1-2.

### 6.3 Golden fixtures: generation, hash, versioning

1. **One-off generation**: `tools/gen_golden.sh <repo> <outdir>` runs the COBOL on a working copy (`<outdir>/work`), starting from the data in `app/data/ASCII`, and writes `<outdir>/golden/`. The repo is not modified.
2. **Content**: `INPUTS.sha256` (hash of the inputs), `cards/`, `batch/` (stdout, return code, files after the run, already masked), `ENV.txt` (version of `cobc` and commit of the repo), `MANIFEST.sha256` (hash of every file in `golden/`).
3. **Where**: `characterization/golden/` in the repo of the new system, committed (208 KB in the reference run: `du -sk golden`), not regenerated by the CI.
4. **Hash**: SHA-256 per file, in `MANIFEST.sha256`; the manifest hash is the **version** of the golden. Value of the reference run: `sha256(MANIFEST.sha256) = e6fa6207a04b3d40c5ac489d5a988be4e2f4ffdbd06f4315e97bf1d3eaf5600c`.
5. **Versioning**: tag `golden-v<N>` in the git of the new system; a golden changes only if the input or the COBOL version changes (new commit of the legacy repo or new version of `cobc`), never because the new system produces a different result. The change requires an issue `golden-change` with the hash diff and the explanation; the tests of the new system cannot modify files in `golden/` (CODEOWNERS).
6. **Reuse**: all levels (unit, integration, E2E) read the same goldens.

Outcomes recorded by the reference run (`golden/batch`):

| Golden | Content | Verifiable fact |
|---|---|---|
| `POSTTRAN.stdout.txt` | `TRANSACTIONS PROCESSED :000000300`, `TRANSACTIONS REJECTED  :000000038` | 300 - 38 = 262 lines in `POSTTRAN.TRANSACT.masked.txt` (`wc -l`) |
| `POSTTRAN.rc.txt` | `RETURN-CODE=4` | `MOVE 4 TO RETURN-CODE` (`app/cbl/CBTRN02C.cbl:230`) |
| `POSTTRAN.DALYREJS.dat` | rejects | fixed-length format, not masked |
| `INTCALC.SYSTRAN.masked.txt` | 50 lines `YYYYMMDD` + suffix (e.g. `2022071800000001...`) | `PARM='2022071800'` (`INTCALC.jcl:22`) |
| `INTCALC.rc.txt` | `RETURN-CODE=0` | -- |

### 6.4 Non-deterministic parts and masks

Rule **M1**: every non-deterministic field has a **separate** assertion (format and range), and the content comparison happens on the masked value. Rule **M2**: the mask replaces exactly the length of the field with `#` (offset and length from the copybook), not a free regex; the only exception are the screen fields (`masks.json`, anchored regex).

Commands that list the real occurrences (outcome on CardDemo, `app/**/*.cbl`, optional modules included):

```bash
cd /tmp/cd/repo/app
rg -n 'FUNCTION CURRENT-DATE' -g '*.cbl' -g '*.CBL' .                 # 39 occurrences in 24 files
rg -n 'ASKTIME|FORMATTIME'    -g '*.cbl' .                             # ASKTIME 5, FORMATTIME 5
rg -n -i 'ACCEPT .* FROM (DATE|TIME|DAY)' -g '*.cbl' .                 # 4 (optional modules, e.g. CBPAUP0C.cbl:186-187)
rg -n 'ADD 1 TO [A-Z0-9-]*(TRAN-ID|SUFFIX|SEQ|COUNT|NUM)' -g '*.cbl' . # 23 (sequences)
rg -n 'EIB(DATE|TIME|TRNID|TASKN|TRMID)' -g '*.cbl' .                  # task identifiers
rg -n 'PARM=' app/jcl                                                  # process date passed via PARM
```

(A complete list by category N1-N8, with file, line and context, is in `analysis/nondeterminism.md`; with the CLI `legacyscan`: `python -m legacyscan nondeterminism --repo <repo> --config configs/carddemo.yaml --out <out>`, 253 occurrences.)

| Source | Evidence | Field | Treatment |
|---|---|---|---|
| `FUNCTION CURRENT-DATE` -> record timestamp | `CBTRN02C.cbl:693`, `CBACT04C.cbl:614` | `TRAN-PROC-TS` (offset 304, 26 bytes) in `TRANSACT`; `TRAN-ORIG-TS` (offset 278, 26 bytes) in `INTCALC` | `mask.py --mask 304:26` (POSTTRAN); `--mask 278:26 --mask 304:26` (INTCALC). In POSTTRAN `TRAN-ORIG-TS` is **not** masked because it is copied from the input (in the golden it is `2022-06-10 19:27:53.000000`). Separate assertion: `^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}\.\d{6}$` and `ts >= test start date` |
| `TRAN-PROC-TS` is also an **alternate key** | `app/jcl/TRANFILE.jcl:84` (`KEYS(26 304)`) | AIX on `TRAN-PROC-TS` | The new index on `proc_ts` must be tested with injected timestamps, not with the real ones |
| `ASKTIME`/`FORMATTIME` (screens) | `COBIL00C.cbl:251,255`; `CURDATE`/`CURTIME` in every map (`COSGN00 CURDATE` row 1 col. 71 len 8, `CURTIME` row 2 col. 71 len 9) | screen header fields | `masks.json`: `{"COSGN00.CURDATE":".+","COSGN00.CURTIME":".+"}` plus format assertion `MM/DD/YY` and `HH:MM:SS` |
| Sequence number `TRAN-ID` (last + 1) | `COBIL00C.cbl:212-219`; `COTRN02C.cbl:449` | `TRAN-ID` | Do not mask: **fix the initial state** (same fixture `TRANSACT`), so the expected id is deterministic (`ultimo id + 1`). Additional test: two consecutive payments produce consecutive ids |
| ID generated by `PARM` (INTCALC) | `INTCALC.jcl:22` | `YYYYMMDD` + 6-digit counter | Fix `PARM='2022071800'` in the golden run and in the test (process date) |
| Name of the GDG datasets `(+1)` | `rg -n '\(\+1\)' app/jcl` | output dataset name | Compare by content, not by name |
| Order of VSAM browses | `STARTBR/READNEXT` | record order | The new system sorts by key (K2) |
| Batch stdout header | `TCATBAL record not found for key : ...` | text | Do not mask: it is deterministic given the state (it appears in the golden) |

### 6.5 Online CICS transactions: PF/ENTER sequence scripts and comparison with the REST APIs

**What is verified.** The comparison tool and the field extraction are verified on CardDemo: `tools/bms_fields.py` extracts **441 named fields in 17 maps** (`app/bms/*.bms`) and checks that each exists in the symbolic map (`app/cpy-bms`): 0 missing. `tools/compare_screen.py` was run only on **synthetic** data (`tests/screens/selftest_*.json`), which demonstrate the mechanism and have no equivalence value.

**What is NOT verified.** Running the original CICS transactions to capture the screens requires a CICS runtime. Real options (none tried with CardDemo *[not verified]*):

| Option | What it is (source) | Known limits |
|---|---|---|
| **QWICS** | Open source framework (GPL/LGPL) to run transactional COBOL with GnuCOBOL and PostgreSQL, including terminal map definitions; Linux, Docker (`github.com/pbrune1973/qwics`, `qwics.org`) | Compatibility with the `EXEC CICS` used by CardDemo (`STARTBR`, `READPREV`, `XCTL`, `ASSIGN`, `RETURN TRANSID`...) has not been tested |
| **BRICKS TS** | Open source CICS-compatible transaction server, written in Go, with 3270 and integrated KSDS (`github.com/moshix/BRICKS_TS`) | It has its **own COBOL interpreter** (not GnuCOBOL), with a limited subset: no `OCCURS`/`PERFORM VARYING`, arithmetic `float64` (thread `sourceforge.net/p/gnucobol/discussion/lounge`). CardDemo uses `OCCURS` and `COMP-3`: probable incompatibility. **Not recommended as an oracle** |
| **OpenKicks** | Transaction monitor for UNIX/Linux that implements the `EXEC CICS` API, tested with GnuCOBOL (`replatformtech.com/openkicks`) | It is not open source: available only on request (beta) according to the site |
| **Micro Focus / Rocket Enterprise Developer (Enterprise Server)**, **UniKix**, **AWS Mainframe Modernization (managed runtime)** | Commercial or managed CICS runtimes (real product names) | Licence and cost. The product documentation was not consulted in this work: suitability for CardDemo is **not verified**. The repo README does not cite them (`rg -n -i "Micro Focus\|UniKix\|Mainframe Modernization" README.md` without a result) |
| **Real z/OS with CICS** | It is the only oracle without doubts | Not available in this work |

**Recommended choice** (decision, not verified): try QWICS first (open source, same GnuCOBOL toolchain), with a deterministic acceptance criterion: the transaction `CC00` (login) must produce the map `COSGN00` with the 11 fields of Table `bms_fields.tsv` and an empty `ERRMSG` for a valid user; if it fails because of unsupported `EXEC CICS`, move to a commercial runtime. Until then the online test has no executable oracle: the oracle is only **static** (names, positions and lengths of the BMS fields; message texts in the COBOL, with `rg`).

**Sequence script** (`characterization/<ctx>/scenarios/*.json`):

```json
{"id":"F1-login-ok","start":"CC00",
 "steps":[
  {"send":{"map":"COSGN00","fields":{"USERID":"ADMIN001","PASSWD":"PASSWORD"},"aid":"ENTER"},
   "expect":{"map":"COADM01","fields_ref":"golden-screens/F1-login-ok.step1.json"}},
  {"send":{"map":"COADM01","fields":{"OPTION":"01"},"aid":"ENTER"},
   "expect":{"map":"COUSR00","fields_ref":"golden-screens/F1-login-ok.step2.json"}},
  {"send":{"aid":"PF3"},"expect":{"map":"COADM01"}}]}
```

(`USERID`, `PASSWD` and `OPTION` are real `input` fields of `COSGN00` and `COADM01` in `bms_fields.tsv`; the values `ADMIN001`/`PASSWORD` are placeholders: the test users must be taken from the data of `app/data` (`USRSEC`).)

The same scenario is run in two ways: (1) on the CICS runtime (if available) with a scripted 3270 terminal (`s3270`/`x3270`, a real tool, not tried here *[not verified]*), which produces the captured screen; (2) on the new system, translating every `send` into a REST call (`POST /api/<contesto>/<mappa>`) whose JSON response has the same shape.

**Field-by-field comparison format** (`tools/compare_screen.py`): both sides produce

```json
{"map":"COSGN00","fields":{"USERID":"","ERRMSG":"","CURDATE":"11/28/26"},"cursor":[19,43]}
```

with the field keys equal to the names `DFHMDF` in `out/bms_fields.tsv` (columns `map, field, row, col, length, attrb, mode, in_symbolic_map`). Rules C1-C6 (in the tool docstring): C1 only `output` fields (the `input` only if present in the legacy); C2 `rstrip` and empty = absent; C3 numbers with `Decimal` after removing spaces and separators (never `float`); C4 per-field masks from `masks.json`; C5 length > `length` of the BMS = difference; C6 cursor position. Outcome: exit 0 without differences; otherwise `MAP<TAB>FIELD<TAB>legacy<TAB>nuovo<TAB>motivo` rows and exit 1.

Result of the synthetic self-test (run): 1 difference out of 5 fields (`ERRMSG`), date and time masked; verified by `repeat.sh`.

### 6.6 Report line on this section

> Section «Test strategy for functional equivalence»: batch with GnuCOBOL verified (READCARD, POSTTRAN, INTCALC; reproducible goldens, manifest `e6fa6207...`); online CICS not run (no runtime tried: QWICS, OpenKicks, Rocket/Micro Focus, AWS M2 listed, BRICKS not recommended); screen comparison verified only on synthetic data; equivalence with z/OS not verified.

## 7. MQ Series as a separate bounded context

Primary source: `docs/mq-analysis.md` (read-only static analysis, same commit `59cc6c2`). All the `file:line` below are taken from that report and rechecked with the commands in 7.7. The report does not run the code (P7 of the report): the whole MQ analysis is static.

### 7.1 Where MQ is (verified facts)

| Fact | Evidence |
|---|---|
| MQ is present only in `app/app-vsam-mq` and `app/app-authorization-ims-db2-mq` | `rg -l "CALL 'MQ" app` -> `COACCT01.cbl`, `CODATE01.cbl`, `COPAUA0C.cbl` (verified in `repeat.sh`) |
| The core does not use MQ | `rg -il '\bMQ\|MQPUT\|MQGET\|CMQ' app/cbl app/jcl app/cpy app/bms app/csd app/proc app/ctl app/app-transaction-type-db2` -> 0 files (rc=1) |
| The module `app-transaction-type-db2-mq` **does not exist** | `ls app` shows `app-authorization-ims-db2-mq`, `app-transaction-type-db2`, `app-vsam-mq`; `app-transaction-type-db2` does not use MQ (`docs/mq-analysis.md` §1) |
| The IBM `CMQ*` copybooks are not in the repo | `rg -il CMQ app` finds only the 3 programs (`docs/mq-analysis.md` §1) |
| There are no queue definitions (`.mqsc`, `DEFINE QLOCAL`, trigger, backout queue) apart from the READMEs | `docs/mq-analysis.md` §1 and §6 |

### 7.2 The autonomous context

**Rule Q1.** The module `app-vsam-mq` (programs `CODATE01`, `COACCT01`) becomes the autonomous context **`messaging`** (in the partitioner of this document: `CTX-OPT-VSAM-MQ`, rule R12, 2 programs, 92,664 bytes of source; in the partitioner `legacyscan`: context `messaging` promoted by rule R0b because the programs call the MQ API, `tools/legacy-analysis/configs/carddemo.yaml`, module `vsam-mq`).

- **Data dependency**: `COACCT01` does `EXEC CICS READ DATASET('ACCTDAT ')` (`COACCT01.cbl:396-404`). It is the only data access: **read-only, no `REWRITE/WRITE`** (`docs/mq-analysis.md` §2). Therefore `messaging` has an edge `DATA-R` towards `CTX-ACCTDATA` and no write edge: it owns no table (A3).
- **`COPAUA0C`** (module `app-authorization-ims-db2-mq`) does **not** move to the context `messaging`: it writes IMS (`REPL/ISRT` summary `COPAUA0C.cbl:824-834`, detail `:913-919`) exactly like `COPAUS1C` (`REPL` IMS `:525-528`), that is, it shares data with the other programs of the module (rule R2: same writers). It stays in its own context, and its **listener** (the JMS adapter) declares its queues in the same MQ contract catalog. Open point P8: split the adapter or not.

### 7.3 Explicit contract: «publish event X on queue Y»

Each row is a verifiable contract; the queue name is **the one in the code**, not the one in the README (the README of `app-vsam-mq` declares different queues and does not match the code: `README.md:53-54,70-72`, `docs/mq-analysis.md` §2).

**Module `app-vsam-mq` (context `messaging`)**

| Program (trans.) | Event / message | Queue | Evidence (file:line) | Legacy sync |
|---|---|---|---|---|
| `CODATE01` (`CDRD`) | **receives** date/time request | name from trigger (`MQTM-QNAME`) | `CODATE01.cbl:140-147` (`EXEC CICS RETRIEVE INTO(MQTM)`) | GET `MQGMO-SYNCPOINT`+`WAIT`, 5000 ms (`:286,296-299`) |
| `CODATE01` | **publishes** `DateTimeReplied` (text `'SYSTEM DATE : '`...) | `CARD.DEMO.REPLY.DATE` | `CODATE01.cbl:147`; text `:343-356` | PUT `MQPMO-SYNCPOINT` (`:379-381`) |
| `CODATE01` | **publishes** `MessagingError` | `CARD.DEMO.ERROR` | `CODATE01.cbl:243` | PUT `MQPMO-SYNCPOINT` (`:416-418`) |
| `COACCT01` (`CDRA`) | **receives** `AccountInquiryRequested{func='INQA', key=9(11)}` | name from trigger | `COACCT01.cbl:191-198`; condition `WS-FUNC = 'INQA'` and `WS-KEY > ZEROES` (`:393`) | GET `MQGMO-SYNCPOINT` (`:337,347-350`) |
| `COACCT01` | **publishes** `AccountInquiryReplied` (labelled text `'ACCOUNT ID : '`..., `:130-169`) | `CARD.DEMO.REPLY.ACCT` | `COACCT01.cbl:198` | PUT `MQPMO-SYNCPOINT` (`:475-477`) |
| `COACCT01` | **publishes** textual reply `'INVALID REQUEST PARAMETERS'` if `NOTFND` | `CARD.DEMO.REPLY.ACCT` | `COACCT01.cbl:428-435` | same |
| `COACCT01` | **publishes** `MessagingError` for other errors and terminates | `CARD.DEMO.ERROR` | `COACCT01.cbl:294`, `437-445` | PUT `MQPMO-SYNCPOINT` (`:512-514`) |

**Module `app-authorization-ims-db2-mq` (`COPAUA0C`, trans. `CP00`)**

| Event / message | Queue | Evidence | Legacy sync |
|---|---|---|---|
| **receives** `AuthorizationRequested` (CSV, 18 fields) | from trigger; name only in the README: `AWS.M2.CARDDEMO.PAUTH.REQUEST` *[not in the code]* | `COPAUA0C.cbl:233-240` (RETRIEVE), `:238`; UNSTRING `:354-373` | GET `MQGMO-NO-SYNCPOINT` (`:389`) |
| **publishes** `AuthorizationDecided` (CSV: `CARD,TRANSACTION-ID,AUTH-ID,RESP-CODE,RESP-REASON,APPROVED-AMT,`; amount `-zzzzzzzzz9.99`, line 66) | name only in the README: `AWS.M2.CARDDEMO.PAUTH.REPLY` *[not in the code]* | `COPAUA0C.cbl:722-731`, `7100-SEND-RESPONSE` to `:461`; `MQPUT1` `:758`; not persistent (`:749`), expiry 50 (`:750`) | PUT `MQPMO-NO-SYNCPOINT` (`:753`) |

Rule **Q2** (names): in the new system the Artemis queues are named **exactly** as in the code (`CARD.DEMO.REPLY.DATE`, `CARD.DEMO.REPLY.ACCT`, `CARD.DEMO.ERROR`); for `COPAUA0C` the README names are used and open point P2 is flagged (the real definitions are not in the repo). Rule **Q3** (form): every queue has `contracts/messaging/<evento>/v1/schema.json` with the legacy format (labelled text, CSV) **plus** a canonical JSON representation; the parity test compares the legacy format byte for byte (masking the fields of 6.4).

Legacy inconsistencies not to be replicated silently (from the report, §4): `CODATE01/COACCT01` copy `MSGID` **and** `CORRELID` of the request into the reply (`CODATE01.cbl:373-374`, `COACCT01.cbl:469-470`), `COPAUA0C` copies only `CORRELID` (`COPAUA0C.cbl:745-746`); `SAVE-REPLY2Q` is read and never used (`CODATE01.cbl:315,320,57`); all the `MQRC` other than `NO-MSG-AVAILABLE` are treated the same (`CODATE01.cbl:326-335`).

### 7.4 Target implementation: Spring JMS on ActiveMQ Artemis (Docker Compose)

```yaml
# docker-compose.yml (fragment) — NOT RUN: docker is not installed on the box (docker --version: command not found)
services:
  artemis:
    image: apache/activemq-artemis:latest      # [version to be pinned; image not downloaded in this work]
    environment: { ARTEMIS_USER: artemis, ARTEMIS_PASSWORD: artemis }
    ports: ["61616:61616", "8161:8161"]
    volumes: ["artemis-data:/var/lib/artemis-instance"]
  postgres:
    image: postgres:16
    command: ["postgres", "-c", "max_prepared_transactions=100"]   # required for XA (PREPARE TRANSACTION)
    environment: { POSTGRES_PASSWORD: carddemo }
volumes: { artemis-data: {} }
```

Maven dependencies of the context `messaging` (verified in `mq-poc/pom.xml`): `spring-boot-starter-artemis` (Spring JMS on Jakarta JMS), `dev.snowdrop:narayana-spring-boot-starter:3.4.0`. In production `spring.artemis.mode=native` and `spring.artemis.broker-url=tcp://artemis:61616`; in the trial below `embedded` was used (no Docker).

Mapping of the concepts:

| Legacy (CICS+MQ) | Target (Spring JMS + Artemis) | Verified note |
|---|---|---|
| Trigger `EXEC CICS RETRIEVE INTO(MQTM)` (`CODATE01.cbl:140`) | `@JmsListener(destination="...")` always active | the name of the input queue is not in the code (it comes from the trigger): it must be configured (P2) |
| `MQGET` with `WAIT` 5000 ms (`:286`) | consumer with `receiveTimeout` (no polling loop) | the limit of 500 messages per task (`COPAUA0C.cbl:339`) has no equivalent: to be decided (P3 of the report, risk 6) |
| `MQPUT` reply on hardcoded queue | `JmsTemplate.convertAndSend("CARD.DEMO.REPLY.ACCT", ...)` | |
| `MQMD-CORRELID/MSGID/REPLYTOQ` | `JMSCorrelationID`, `JMSMessageID`, `JMSReplyTo` | the MQ `CORRELID` is 24 bytes: hex mapping to be defined (risk 5 of the report) |
| Format `MQFMT-STRING` + `MQGMO-CONVERT` (EBCDIC) | `TextMessage` UTF-8, explicit conversion | risk 4 of the report: overpunch and implied comma in `COACCT01` (`WS-ACCT-CURR-BAL PIC S9(10)V99`, `:140-149`): use `BigDecimal` and reproduce the text in the parity tests |

### 7.5 Transactionality: JTA/XA for «PUT on the queue + UPDATE on PostgreSQL»

**What the legacy does** (from the report, §3-§4):

| Program | Legacy semantics | Evidence |
|---|---|---|
| `CODATE01`, `COACCT01` | GET and PUT in the **same unit of work**, committed by `EXEC CICS SYNCPOINT` at the start of every cycle (`CODATE01.cbl:275-277`, `COACCT01.cbl:326-328`); no `ROLLBACK`/`MQBACK`/`MQCMIT`; no VSAM update (`COACCT01` only `READ`, `:396`) -> there is no VSAM↔MQ coordination to protect (T6) | `docs/mq-analysis.md` §2, §4 T6 |
| `COPAUA0C` | `MQGMO-NO-SYNCPOINT` and `MQPMO-NO-SYNCPOINT` (`:389`, `:753`): GET and PUT1 **outside** the CICS unit of work; the reply goes out **before** the write on IMS (`7100-SEND-RESPONSE` `:461`, then `8000-WRITE-AUTH-TO-DB` `:464`); **no backout queue**, no backout count | `docs/mq-analysis.md` §3, §4 T1-T5 |
| `COPAUS1C`+`COPAUS2C` (without MQ) | IMS+DB2 in the same task: a single CICS syncpoint (`SYNCPOINT` `:558`, `SYNCPOINT ROLLBACK` `:566-568`); it is the only point of the repo with multi-resource coordination | `docs/mq-analysis.md` §3 |

**What this section is NOT.** The JTA/XA pattern below does **not replicate** the behaviour of `COPAUA0C`: it **corrects** it. `COPAUA0C` is at-most-once, may answer «approved» even if the IMS write fails (T2), loses the message if the task dies after the GET (T1) and may leave a partial IMS update (T3). The target does not repeat these defects: it is an explicit design choice (risk 1 of the report) and must be recorded as an **intended difference** in the characterization tests.

**Target pattern** (corresponding to the CICS *coordinated syncpoint*, not to the behaviour of COPAUA0C): a single JTA transaction that comprises, in order, (1) receipt of the message (transactional consumption), (2) `UPDATE` on PostgreSQL, (3) sending of the reply. The coordinator (Narayana) performs the two-phase commit: either all three operations are committed, or none (message put back on the queue, row not written, reply never visible). It corresponds to the `EXEC CICS SYNCPOINT` / `SYNCPOINT ROLLBACK` of CICS, where CICS is the resource coordinator (as in `COPAUS1C`). **Observable consequence**: the reply is visible only after the commit, so the «reply before the write» order of `COPAUA0C` (`:461` before `:464`) is no longer possible.

**Transaction manager: Narayana.** Verified in this session:

- `dev.snowdrop:narayana-spring-boot-starter:3.4.0` exists on Maven Central and depends on `jakarta.jms-api` (Jakarta, not `javax`); the issue «Support for Spring Boot 3» (`github.com/snowdrop/narayana-spring-boot/issues/95`) is closed with the PR «Adapt to SpringBoot 3, Camel 4 and Jakarta EE». The properties to configure are `narayana.node-identifier` (unique per instance) and `narayana.log-dir` (persistent volume for the recovery log), `README` of the project.
- **Trial run** (`tools/bc-method/mq-poc`, `mvn test`, Spring Boot 3.4.1, Java 21, `narayana-jta 7.2.1.Final`, embedded Artemis `artemis-jakarta-server 2.37.0`, H2 2.3.232): a method `@Transactional` does `INSERT` on the DB and `JmsTemplate.convertAndSend("CARD.DEMO.REPLY.ACCT", ...)`. Outcome: commit -> row present and message received; exception after both operations -> **row absent and no message** (`Tests run: 1, Failures: 0`). In the Artemis log the transaction appears as an XA transaction (`xid=...`, `state=COMMITTED`).
- **Limit of the trial**: it uses **H2**, not PostgreSQL, and an **embedded** Artemis, not a container. Compatibility with PostgreSQL requires `max_prepared_transactions > 0` and a PostgreSQL `XADataSource`; **it was not tried** *[not verified]*. Atomikos was not evaluated in this work: the statement «it is no longer supported in Boot 3» was not verified.

Risks, as in the report (§5): XA/JTA is «fragile, expensive»; it requires a persistent recovery log, a unique node-id per instance and the handling of in-doubt transactions. This is the reason for the comparison with the alternative 7.6.

### 7.6 Alternative: transactional outbox + idempotent consumer (open point P9)

- **Outbox**: in the same local PostgreSQL transaction, `UPDATE` and a row in `outbox(event_id, queue, payload, created_at)` are written; a relay publishes to Artemis and marks the row. Publication is *at-least-once*.
- **Idempotence**: the consumer discards duplicates with a natural key. The report indicates `PA-RQ-TRANSACTION-ID` and `MQMD-MSGID` (risk 2); in the new system the key is `event_id` (UUID) for new events and `(transactionId)` for `AuthorizationRequested`.

**Deterministic selection criteria (rule Q4).** Evaluate in order; the first true condition decides.

| # | Condition | Choice |
|---|---|---|
| 1 | The broker or the database does **not** support XA (for PostgreSQL: `SHOW max_prepared_transactions` = 0 and not modifiable) | outbox |
| 2 | More than 2 transactional resources in the same unit (beyond 1 DB and 1 broker) | outbox |
| 3 | The unit must cross more than one process/service (not a single context) | outbox |
| 4 | A persistent volume and a unique `node-identifier` for the Narayana log cannot be guaranteed | outbox |
| 5 | Load threshold: > 200 messages/s per instance *[parameter, not measured]* | outbox |
| 6 | Otherwise | **JTA/XA** with Narayana (same process, 1 DB + 1 broker, semantics closest to the CICS syncpoint) |

On CardDemo, today: `app-vsam-mq` updates no DB (T6) -> a **local JMS transaction** (GET+PUT) is enough, and neither XA nor outbox is needed; `COPAUA0C` writes IMS (in the target: PostgreSQL) and replies via MQ in the same process -> conditions 1-5 false -> JTA/XA (if PostgreSQL with `max_prepared_transactions` > 0), otherwise outbox. Verification of conditions 1 and 5 on the real target is open.

### 7.7 Repeatable steps (also in «How to repeat», 10.4)

```bash
cd /tmp/cd/repo
# 1. MQ only in the two modules; the core does not use MQ
rg -l "CALL 'MQ" app | sort                                  # COACCT01.cbl CODATE01.cbl COPAUA0C.cbl
rg -il '\bMQ|MQPUT|MQGET|CMQ' app/cbl app/jcl app/cpy app/bms app/csd app/proc app/ctl app/app-transaction-type-db2   # no result (rc=1)
# 2. queue names in the code
rg -n "CARD\.DEMO\.(REPLY|ERROR)" app --glob '*.cbl'          # CODATE01:147,243  COACCT01:198,294
# 3. sync: 6 SYNCPOINT occurrences in app-vsam-mq, 2 NO-SYNCPOINT in COPAUA0C
rg -n "MQPMO-SYNCPOINT|MQGMO-SYNCPOINT|MQPMO-NO-SYNCPOINT|MQGMO-NO-SYNCPOINT" app --glob '*.cbl'
# 4. order of reply/IMS write in COPAUA0C
rg -n "7100-SEND-RESPONSE|8000-WRITE-AUTH-TO-DB" app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl    # 461 before 464 (in the PERFORM)
# 5. XA trial (Java 21, Maven, access to Maven Central)
cd tools/bc-method/mq-poc && mvn -q test && cat target/surefire-reports/*.txt   # Tests run: 1, Failures: 0
```

Another AI must obtain: steps 1-3 identical to the reported values; step 5 `Failures: 0`. Step 4 must be read by hand (the line numbers 461/464 are the lines of the `PERFORM`, verified by the report).

### 7.8 MQ-specific open points (from the report, §7, plus two additions)

P1-P7 of the report (`docs/mq-analysis.md` §7): content of `CMQ*` (not in the repo); real queue definitions (trigger, backout, persistence: not in the repo, the READMEs are inconsistent with the code); whether a critical error in `COPAUA0C` is followed by a commit or a backout (depends on the CICS semantics of `RETURN`, must be verified by running); `IMSMQPGM` cited by `samples/jcl/IMSMQCMP.jcl:30` does not exist; the client that sends the requests is not in the repo; MQ connection assumed through a CICS-MQ adapter; no execution of the COBOL. Additions of this work: **P8** whether or not to split the MQ adapter of `COPAUA0C` from its context; **P9** choice of XA vs outbox on the real target (Q4 conditions, PostgreSQL not tried with XA).

## 8. Extending the method to a new language or a new repo structure

### 8.1 The analysis modules (independent and reusable)

Each module receives the repo path and a configuration file and writes JSON/TSV with a documented schema. The CardDemo conventions live in a configuration file, not in the code. There are **two implementations**, both run in this work:

| Function | `legacyscan` (`tools/legacy-analysis`, CLI `python -m legacyscan <comando>`) | `bc-method` (`tools/bc-method`) | Status |
|---|---|---|---|
| COBOL/CICS/SQL/MQ parser, copybooks | `extractors/cobol.py`, `copybooks.py` -> `deps.json` | extraction internal to `partition.py` | `legacyscan` verified (`scan`); `bc-method` uses its own regexes and does **not** reuse `legacyscan` (P10) |
| JCL / CSD / scheduler cross-reference | `extractors/jcl.py`, `cics_csd.py`, `controlm.py` | internal to `partition.py` | same |
| Dependency graph and R/W matrix | `graph.py` -> `deps.json`, `rw-matrix.md`, `call-graph.txt` | `access.tsv`, `xctl.tsv`, `edges.tsv` | both verified |
| Partitioner | `partition` (R0..R15, `partition.json`) | `partition.py --repo --config --out` (R0..R14, `contexts.json`) | **produce different partitions** (P1) |
| Ownership of copybooks/BMS/JCL | R13/R14 inside `partition` | `tools/ownership.py` | verified |
| Non-determinism | `nondeterminism` (253 occurrences) | `rg` in 6.4 | `legacyscan` verified |
| Test groups | `test-groups` (`test-groups.json`) | `tools/ctx_edges.py` (T3-T5) | verified |
| Golden fixture generator | `golden` (`golden/<program>/`, `CBACT02C`: 52 lines) | `tools/gen_golden.sh` (3 programs) | **verified; same hash on the output of `CBACT02C`**: `49fee7f32ca60ee7...` in both (`cmp` identical) |
| Characterization runner | `characterize` (exit 0 equal / 1 differences / 2 corrupted fixture) | `tools/compare_screen.py` (screens) | `characterize` verified: `EQUAL` on the golden of `CBACT02C` |

The fact that two independent implementations produce the same batch output (identical hash) is the only cross-check available; for the partition the agreement is partial (P1).

### 8.2 How to write a new configuration

Start from `configs/example-generic.yaml` (commented) and fill in, **in order**:

1. `name`, `encoding` (`latin-1` never fails; `cp037` only for EBCDIC files).
2. `modules[]`: one entry per source root: `id`, `root`, `in_scope` (true = within the partition perimeter), `dirs{type: [subdir]}` with types `cobol, copybook, jcl, proc, bms, csd, scheduler, data, asm, misc`. Verification: `python -m legacyscan scan ...` and a check of the count in `inventory.txt` (for CardDemo: 31 programs, 30 copybooks).
3. `cobol{extensions, copybook_extensions, fixed_format, system_copybook_prefixes, dynamic_target_tables}`: for CardDemo `fixed_format: {indicator_col: 7, text_end_col: 72}` and `dynamic_target_tables` for the menus (`OPT-PGMNAME` in `COMEN02Y`, `COADM02Y`).
4. `datasets{prefix, canon_suffix_regex}`: how the entity name is derived from the dataset name (CardDemo: prefix `AWS.M2.CARDDEMO.`). In the partitioner `bc-method` the same datum is `dataset.token_regex` and `dataset.vsam_regex` in `configs/carddemo.yaml`.
5. `partition{params, labels, shell, messaging}`: numeric thresholds (default `W_WRITE=3, W_DELETE=3, W_REWRITE=1, THETA_READ_SHARE=0.60, NAV_MIN_FANOUT=5, KERNEL_COPYBOOK_MIN_CONTEXTS=3`) and promotion of MQ programs to a separate context (`messaging.enabled`, `call_regex`, `only_modules`).
6. `nondeterminism.patterns[{cat, regex}]`, `test_groups{entry_program, max_path}`, `golden{...}`.
7. Acceptance test of the configuration (deterministic): (a) `scan` ends with exit 0; (b) the programs without a context are only the expected ones (`orphans` in `partition.json`; on CardDemo: `['CBTRN01C']`, the program without JCL or transaction, consistent with 2.6); (c) two consecutive runs give the same `sha256sum partition.json`; (d) no repo-specific constant in the code: `rg -n "CARDDEMO|COSGN|ACCTDAT" tools/legacy-analysis/legacyscan` finds nothing (run: no rows).

### 8.3 How to add an extractor for a new language

The real interface is in `legacyscan/plugins.py`: a class that inherits from `Extractor` with `kind` (`program | jcl | cics_def | scheduler | copybook`), `name` and `extract_all(repo, cfg, ctx) -> dict`. It is declared in the config: `extractors: [{module: my_pkg.my_mod, class: PliExtractor, replace: cobol}]` (`replace` replaces a built-in extractor). The facts go into `deps['programs'][NAME]` with **the same graph schema** (`schemas/deps.md`). The keys observed in `deps.json` for each program are: `path, module, program_id, loc, copies(+_line), calls(+_line), calls_dynamic, selects[], file_io{verb: line}, file_recs, fd_records, cics[], sql, sql_stmts, dli, mq[], mq_facts, submits_proc(+_line), is_cics, layouts`.

Minimum schema for a new language (**mandatory** fields for the partitioner to work):

| Field | Meaning | Used by |
|---|---|---|
| `path`, `module`, `loc` | file, owning module, lines of code | inventory, S1-S6 |
| `calls` / `calls_line` | called programs and line | R1b/R12 (callee with a single caller), control graph |
| `selects[]` / `file_io` | declared files (internal name, external name/DD) and verb -> access line | R2/R3/R5/R6 (R/W accesses), matrix |
| `cics[]` | verbs with file/program/transid/map | online accesses, `XCTL`, R7 dispatcher |
| `copies` | inclusions | copybook classification C1-C3 |
| `mq[]` | calls to the messaging API | messaging rule (R0b, Q1) |
| `submits_proc` | lancio di job | R9 |
| `is_cics` | online program | R5-R8 |

**Proposed correspondences for other languages** (*regex proposals, none implemented or tried in this work* [not verified]; the constructs are the known ones of each language, to be validated on a real repo):

| Language | `calls` | `copies` | data access (`selects`/`file_io`) | online |
|---|---|---|---|---|
| PL/I | `CALL nome` | `%INCLUDE nome` | `DECLARE f FILE`, `OPEN FILE(f)`, `READ/WRITE/REWRITE/DELETE FILE(f)`; `EXEC SQL` | `EXEC CICS` as COBOL |
| RPG | `CALL`, `CALLP` | `/COPY`, `/INCLUDE` | F specifications (file), `CHAIN/READ/WRITE/UPDATE/DELETE nomefile` | display file (`EXFMT`) |
| Natural | `CALLNAT`, `FETCH` | `INCLUDE` (copycode) | `READ/FIND/GET/STORE/UPDATE/DELETE` on a DDM | `INPUT USING MAP` |
| Legacy Java | `import`, calls to methods of other packages | (not applicable) | `@Entity`/JPA tables, `repository.save/delete/find*`, JDBC | `@Controller`/`@RequestMapping` |

### 8.4 Invariant rules and language-dependent rules

| Rule | Invariant | Depends on language/structure | What changes |
|---|---|---|---|
| R0 scope and dataset normalization | no | **yes** | dataset regex, config `datasets` |
| R1b/R12 subprogram with a single caller | yes | extraction `calls` | only the extractor |
| R2 groups of entities co-written by a single-writer online program | **yes** | -- | -- |
| R3/R4 name and owner | **yes** | -- | -- |
| R5/R5b/R5c online writes | **yes** | definition of «online» (CSD) | `is_cics` / transaction map |
| R6 prevalent read | **yes** | -- | -- |
| R7 dispatcher (>= 3 destinations) | yes (parameter) | `XCTL`/navigation | control-transfer extractor |
| R8 copybook affinity | **yes** | inclusion mechanism and record-entity binding | extractor `copies` and layout |
| R1/R9/R10 batch and platform | yes | JCL / other scheduler | extractor `jcl`/`scheduler` |
| R11 entity without online writer | **yes** (numeric threshold) | -- | -- |
| R13/R14 violations and edges | **yes** | -- | -- |
| C1-C3 copybooks, S1-S6, A1-A7, T1-T6 | **yes** | -- | -- |

Extension rule **X1**: a new extractor cannot change an invariant rule; if a repo requires changing one, the difference must be recorded as a new numbered rule with its evidence (not as a silent modification).

### 8.5 Reproducibility test of the extension

| # | Test | Expected outcome | Status |
|---|---|---|---|
| X-T1 | Idempotence: two consecutive runs produce the same `sha256sum` | `partition.json` = `54b42fa669bbccc1...` twice (`legacyscan`); `contexts.json` = `f7c16d2f...` (`bc-method`) | **run** (`repeat.sh`; `legacyscan partition` twice) |
| X-T2 | Synthetic repo with a known partition | `python3 -m unittest discover -s tests`: 3 tests, OK | **run** (`tools/legacy-analysis/tests/test_synthetic.py`) |
| X-T3 | Same input, file order permuted: same hash | equal | *[proposed, not run]*; the inputs are sorted alphabetically in the code (README of `legacyscan`) |
| X-T4 | Isomorphism: renaming all programs and entities with a fixed map produces the same partition up to the map | equal | *[proposed, not run]* |
| X-T5 | Cross-check between implementations | identical golden hash `CBACT02C` | **run**: `49fee7f32ca60ee7...` in `legacyscan golden` and in `tools/gen_golden.sh` |
| X-T6 | No repo name in the code (config-only) | `rg` empty (8.2, point 7d) | **run**: no rows |
| X-T7 | New extractor: the mandatory fields (8.3) are all present and of the correct type | validation against `schemas/deps.md` | *[to be written]*; the schema file exists, there is no automatic validator |

## 9. Step-by-step method (reusable on other projects)

Each step has an **input**, an **output** (file and format) and a verifiable **exit criterion**. Steps 1-6 are run on CardDemo in this document; 7-10 are the procedure for a new project.

| # | Step | Input | Output | Exit criterion |
|---|---|---|---|---|
| 1 | **Fix the repo and the environment** | URL, commit | `git rev-parse HEAD`, versions of `python3`, `rg`, `cobc` | commit noted in `ENV.txt`; clean repo (`git status --short` empty before and after) |
| 2 | **Inventory** | repo | counts by file type (2.1) | numbers of 2.1 reproduced; every directory assigned to a type (`modules[].dirs`) |
| 3 | **Write the configuration** (8.2) | step 2 | `configs/<repo>.yaml` | `scan` exit 0; no repo constant in the code (X-T6) |
| 4 | **Extract the graph** (programs, data, control, copybooks) | repo + config | `deps.json`, `access.tsv`, `xctl.tsv` | every data access has a `evidenza` with file:line; no access without an entity except those declared in R0 |
| 5 | **Apply the cut rules** (R0-R14, C1-C3) | graph + thresholds | `contexts.json`, `entities.tsv`, `units.tsv`, `violations.tsv`, `edges.tsv`, `ownership.tsv` | hash of `contexts.json` stable over two runs; every program has a row with the rule that assigned it; every R13 violation has a contract (step 6) |
| 6 | **Define the contracts** (3.1-3.6) | `violations.tsv`, `edges.tsv`, C2/C3 copybooks | `contracts/<nome>/v1/{schema.json,contract.yaml}`, `contracts.lock` | every `DATA-W` edge has a contract; every C2 copybook has a type; `contract-check` green |
| 7 | **Measure the thresholds S1-S6** (5.4) | `metrics.tsv`, `ownership.tsv` | threshold table per context | no context above threshold, or every overshoot has a documented V2 decision |
| 8 | **Generate the goldens and the suites** (6) | repo + fixture data | `golden/` + `MANIFEST.sha256`, `characterization/<ctx>/` | identical manifest over two runs; one test per flow F1..Fn executable |
| 9 | **Open the issues** from the template (9.2) in topological order (4.3) | `contexts.json`, `edges.tsv` | GitHub issues with labels `ctx:<id>`, `locked:<contratto>` | every issue has an executable acceptance criterion (characterization test) |
| 10 | **Repeat and compare** with a second partitioner or with a second AI | repo + config | table of differences | every difference is classified (different rule / extraction error / design choice) and ends up in «Open points» |

### 9.1 Template for the definition of a bounded context

```yaml
# contexts/<id>/context.yaml
id: CTX-TRANSACT
rule_trace: [R2, R3, R5b, R6, R8]            # rules that assigned the programs
owner_of_data:                                # entities with a single writer (R4)
  - {entity: TRANSACT, dataset: AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS, evidence: "app/csd/CARDDEMO.CSD:76"}
programs: [COTRN00C, COTRN01C, COTRN02C, COBIL00C, CORPT00C, CBTRN03C]
copybooks_private: [CVTRA03Y, CVTRA04Y, CVTRA07Y]
copybooks_kernel_used: [COCOM01Y, CVACT03Y, ...]
bms: [COTRN00, COTRN01, COTRN02, COBIL00, CORPT00]
jcl: [TRANREPT]
transactions: {COTRN00: CT00, ...}            # from the CSD
consumes:                                     # outgoing DATA-R/DATA-W edges, with contract
  - {to: CTX-ACCTDATA, kind: DATA-W, contract: contracts/DebitAccount/v1, evidence: "app/cbl/COBIL00C.cbl:379"}
  - {to: KERNEL-REFDATA, kind: DATA-R, contract: contracts/XrefLookup/v1}
publishes: [PaymentRegistered]
metrics: {programs: 6, loc: 2888, entities_owned: 3, cross_in: 4, cross_out: 6}
thresholds_exceeded: []
tests: {unit: characterization/transactions/, integration: [subset-accounts-transactions-batch]}
```

### 9.2 Issue template (one per specification, opened before the code)

```markdown
Title: [CTX-TRANSACT] COBIL00C -> PaymentController  (flow F5)
Labels: ctx:CTX-TRANSACT, kind:program, locked:DebitAccount
Context: contexts/CTX-TRANSACT/context.yaml (hash <sha256>)
Legacy source: app/cbl/COBIL00C.cbl (420 lines of code)  map: COBIL00
Assignment rule: R5b (inserter of TRANSACT, COBIL00C.cbl:512)
Contracts used: DebitAccount v1 (writes ACCTDATA, COBIL00C.cbl:379); XrefLookup v1 (read CARDXREF)
Specification: <observable behaviour, with file:line references>
Acceptance criteria (executable):
  - characterization/transactions/test_F5_*.py green on golden <MANIFEST sha256>
  - screen sequence scenarios/F5-*.json compared with compare_screen.py (exit 0)
  - transaction id = last + 1 (COBIL00C.cbl:212-219)
Out of scope: changes to kernel/ and contracts/ (open contract-change)
Depends on: #<issue of the DebitAccount contract>
```

### 9.3 Final checklist

- [ ] Repo commit and tool versions noted (`ENV.txt`).
- [ ] Inventory reproduced (2.1).
- [ ] Configuration without repo constants in the code (X-T6).
- [ ] `contexts.json` with a stable hash over 2 runs; every program with rule and evidence.
- [ ] Every R13 violation and every `DATA-W` edge has a versioned contract.
- [ ] Copybooks classified (C1-C3); kernel < 30% of the copybooks written by the project (K3).
- [ ] Thresholds S1-S6 computed; overshoots justified (V2).
- [ ] Goldens generated, hash in the manifest, `MANIFEST.sha256` reproducible; non-deterministic sources masked (M1-M2).
- [ ] Tests: unit per context, integration per subset (T3-T5), one E2E per critical flow (T6).
- [ ] CICS oracle: runtime chosen and tried, or an explicit open point.
- [ ] MQ (if present): queues and sync from the code with file:line; target semantics declared (Q1-Q4).
- [ ] Open points listed and assigned.

## 10. How to repeat

Everything is executable with `./repeat.sh <repo> <outdir>` (expected outcome: `---- 21 ok, 0 failed`; every check is named). Here are the single steps, with the commands and expected outcomes. Conventions: `REPO=/tmp/cd/repo` (clone of commit `59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e`), `BC=tools/bc-method`, `LS=tools/legacy-analysis`.

### 10.0 Prerequisiti

```bash
python3 --version     # >= 3.10 (verified 3.13.5)
rg --version          # ripgrep (verified 14.1.1)
cobc --version        # GnuCOBOL 3.2.0 (verified); only for the goldens
python3 -m venv --system-site-packages $BC/.venv && $BC/.venv/bin/pip install networkx pyyaml   # networkx 3.7, only for community.py
java -version; mvn -v # Java 21 and Maven 3.9.9 (verified), only for the XA trial 7.5
git clone https://github.com/aws-samples/aws-mainframe-modernization-carddemo $REPO && git -C $REPO checkout 59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e
```

### 10.1 Format of the intermediate outputs

| File | Columns / structure | Produced by |
|---|---|---|
| `access.tsv` | `program, context, entity, mode(R\|W), evidence` | `partition.py` |
| `entities.tsv` | `entity, owner, writers_online, why` | `partition.py` |
| `units.tsv` | `program, context, why, cpy_domain, bms, jobs, loc` | `partition.py` |
| `contexts.json` | `{ctx: {programs[], entities[], module?}}`, sorted keys | `partition.py` |
| `violations.tsv` | `kind(WRITE-CROSS\|READ-CROSS), program, program_ctx, entity, owner_ctx, evidence` | `partition.py` |
| `metrics.tsv` | `context, programs, loc, entities_owned, cross_write_out, cross_read_out, cross_in` | `partition.py` |
| `xctl.tsv` | `from_program, from_ctx, to_program, to_ctx` | `partition.py` |
| `edges.tsv` | `from_ctx, to_ctx, kind(DATA-W\|DATA-R\|NAV), n, esempi` | `tools/ctx_edges.py` |
| `bms_fields.tsv` | `map, field, row, col, length, attrb, mode, in_symbolic_map` | `tools/bms_fields.py` |
| `copybooks.tsv`, `ownership.tsv` | class C1-C3; context -> programs, copybooks, BMS, JCL, entities | `tools/ownership.py` |
| `golden/**`, `MANIFEST.sha256` | masked output files and hashes | `tools/gen_golden.sh` |
| `deps.json`, `partition.json`, `test-groups.json`, `nondeterminism.json` | schemas in `$LS/schemas/*.md` | `python -m legacyscan` |

### 10.2 Partition (R0-R14) and ownership

```bash
cd $BC
python3 partition.py --repo $REPO --config configs/carddemo.yaml --out out
#   prints sha256 of contexts.json -> f7c16d2fd7ee1b04b8ea36f67f3d7973806ead003ba56100654e4949f5fdfdd1
python3 tools/ctx_edges.py out > out/subsets.txt     # SUBSET-W ['CTX-ACCTDATA','CTX-BATCH','CTX-TRANSACT']  + 4 PAIR-R
python3 tools/bms_fields.py $REPO out                # 441 named fields in 17 maps; not found in the symbolic map: 0
python3 tools/ownership.py --repo $REPO --config configs/carddemo.yaml --out out   # KERNEL-DOMAIN=14 private=27 pair-shared=9 bms-symbolic=17
python3 tools/community.py out --seed 42             # agreement 24/31 (check, does not decide)
```

Expected outcomes (`out/`): 31 rows in `units.tsv`; 11 entities; 4 `WRITE-CROSS` and 24 `READ-CROSS`; `contexts.json` with 10 keys (`CTX-ACCTDATA, CTX-BATCH, CTX-CARDDATA, CTX-OPT-AUTHORIZATION-IMS-DB2-MQ, CTX-OPT-TRANSACTION-TYPE-DB2, CTX-OPT-VSAM-MQ, CTX-TRANSACT, CTX-USRSEC, KERNEL-PLATFORM, KERNEL-REFDATA`).

### 10.3 With the independent modules `legacyscan` (same interface: `--repo <path> --config configs/carddemo.yaml`)

```bash
cd $LS
python3 -m legacyscan scan           --repo $REPO --config configs/carddemo.yaml --out out-ls   # deps.json, rw-matrix.md, call-graph.txt ...
python3 -m legacyscan partition      --repo $REPO --config configs/carddemo.yaml --out out-ls   # partition.json (sha256 54b42fa669bbccc1...)
python3 -m legacyscan nondeterminism --repo $REPO --config configs/carddemo.yaml --out out-ls   # 253 occurrences
python3 -m legacyscan test-groups    --repo $REPO --config configs/carddemo.yaml --out out-ls   # integration components
python3 -m legacyscan golden         --repo $REPO --config configs/carddemo.yaml --out out-ls   # golden/CBACT02C (52 lines)
python3 -m legacyscan characterize   --repo $REPO --config configs/carddemo.yaml --out out-ls --golden-dir out-ls/golden/CBACT02C --actual <file of the new system>   # EQUAL / N differences
python3 -m unittest discover -s tests                         # 3 test, OK
```

`bc-method/partition.py` and `legacyscan partition` have the same input interface (`--repo`, `--config`, `--out`) but **not the same output schema nor the same partition** (P1); until they are unified, always cite which of the two produced a datum.

### 10.4 Golden fixtures, non-determinism, screens

```bash
cd $BC
tools/gen_golden.sh $REPO out-g                      # 14 files in out-g/golden (11 golden + MANIFEST.sha256, ENV.txt, INPUTS.sha256); prints MANIFEST.sha256
sha256sum out-g/golden/MANIFEST.sha256               # 798393cfed352e4454b3fa3fcad34f9d634655b0882bd3102095ed8c9b9988f1 (the original run, with the folder named `carte/` instead of `cards/`, gave e6fa6207a04b3d40c5ac489d5a988be4e2f4ffdbd06f4315e97bf1d3eaf5600c)
cat out-g/golden/batch/POSTTRAN.rc.txt out-g/golden/batch/INTCALC.rc.txt   # RETURN-CODE=4 / RETURN-CODE=0
grep -E "PROCESSED|REJECTED" out-g/golden/batch/POSTTRAN.stdout.txt        # 300 / 38
python3 tools/mask.py --reclen 350 --mask 304:26 < <TRANSACT file> > <masked file>
python3 tools/compare_screen.py --fields out/bms_fields.tsv --legacy tests/screens/selftest_legacy.json --new tests/screens/selftest_new.json --mask tests/screens/selftest_masks.json   # exit 1, ERRMSG row
# non-deterministic occurrences: commands in 6.4
```

### 10.5 MQ

The commands are in 7.7 (steps 1-5). Expected outcomes: `COACCT01.cbl CODATE01.cbl COPAUA0C.cbl` (3 files), core without MQ (rc=1), 6 `SYNCPOINT` in `app-vsam-mq` and 2 `NO-SYNCPOINT` in `COPAUA0C`, XA trial `Tests run: 1, Failures: 0`. Reference report: `docs/mq-analysis.md` §8.

### 10.6 All together

```bash
cd $BC && ./repeat.sh $REPO /tmp/repeat-out     # ---- 21 ok, 0 failed   (about 25 s)
```

## 11. Open points

| # | Point | Why it is open | How to close it (criterion) |
|---|---|---|---|
| **P1** | **Two partitioners, two partitions.** Of the 31 base programs, 26 have the same context (up to the labels); 5 differ: `CBACT03C`, `CBACT04C`, `CBSTM03A`, `CBSTM03B`, `CBTRN02C`. `bc-method` puts them all in `CTX-BATCH` (R10: a batch that writes or touches > 1 group); `legacyscan` assigns them to the context of the most-written data (`CBACT04C`, `CBSTM03A/B` -> accounts; `CBTRN02C`, `CBACT03C` -> transactions) and has additional contexts (`branch-migration`, `statements-consumers`, `navigation` separate). The R1-R15 numberings of the two do not coincide | Difference of a design choice (batch as a context vs batch follows the owner), not of an extraction error. S4 (5.4) flags `CTX-BATCH` as a context with too many edges (20 > 15) | Decide with V2 (5.4): if the split by job reduces the maximum of cross edges below 15, choose `legacyscan`; otherwise `bc-method`. Then unify the two in a single implementation with a single numbering |
| **P2** | Real definitions of the MQ queues, trigger, backout, persistence: not in the repo; the `AWS.M2.CARDDEMO.PAUTH.*` names are only in the README; the READMEs of `app-vsam-mq` do not match the code | `docs/mq-analysis.md` §6-§7 (P1, P2) | Obtain the MQSC definitions from the real system |
| **P3** | Effect of a critical error in `COPAUA0C` (commit or backout of the CICS UOW at the `RETURN`) | depends on CICS semantics; no execution (`docs/mq-analysis.md` P3, P7) | Run on a CICS runtime |
| **P4** | `EXPORT.DATA` (`app/jcl/CBEXPORT.jcl`) does not satisfy `dataset.vsam_regex`: `CBEXPORT/CBIMPORT` do not write owned entities in the matrix; `legacyscan` instead treats it as entity `EXPORT` | `access.tsv`; the `bc-method` partition does not change (R10 assigns them to `CTX-BATCH` anyway) | Extend `vsam_regex` or `ps_entities` and verify the hash of `contexts.json` |
| **P5** | No CICS runtime was tried (QWICS, OpenKicks, Rocket/Micro Focus, UniKix, AWS M2; BRICKS excluded because of its own COBOL interpreter and arithmetic `float64`); the screen comparison is tried only on synthetic data | 6.5 | Acceptance criterion in 6.5: `CC00` produces `COSGN00` with 11 fields |
| **P6** | `CBTRN01C` is in no JCL, proc or scheduler: code not run by the repo; `legacyscan` reports it as an orphan | `rg -l CBTRN01C app/jcl app/proc app/scheduler app/ctl` -> no results | Ask whether it is a diagnostic program; if so, exclude it from the E2E test perimeter |
| **P7** | Goldens: produced by GnuCOBOL 3.2.0 on ASCII input, not by z/OS; EBCDIC fixtures not used; `CEE3ABD` replaced by a stub; programs `CREASTMT`, `TRANREPT`, `CBTRN01C`, `CBEXPORT/CBIMPORT` not run | 6.0 | Compare with the output of a real job on z/OS; run the other jobs with dedicated loaders |
| **P8** | Whether or not to split the MQ adapter of `COPAUA0C` from the authorization context | 7.2 (rule R2 keeps it together) | If `COPAUA0C` does not share IMS writes with the other programs of the module (static check), split |
| **P9** | XA vs outbox on the real target: the XA trial uses H2 + embedded Artemis; PostgreSQL with XA and Artemis in a container not tried (Docker absent on the box) | 7.5-7.6 | Run the 7.5 test on PostgreSQL with `max_prepared_transactions` > 0 and Artemis from Compose; decide with Q4 |
| **P10** | `bc-method/partition.py` does not use the package `legacyscan` (duplicated parsers). The requirement «`partition.py` uses the modules and a configuration file» is met for the configuration (`configs/carddemo.yaml`), **not** for the modules | 8.1 | Make `partition.py` read the `deps.json` of `legacyscan` and reproduce the hash `f7c16d2f...` |
| **P11** | The thresholds S1-S6, K3, Q4 are design parameters: they do not derive from a CardDemo datum (S5 not computed; S6 uses 4 bytes/token, unverified estimate). The extrapolation to 3,000 programs is not measured | 5.4 | Calibrate on other repos; run the scale test of 5.5 |
| **P12** | The test suite of `legacyscan` has 3 tests on a synthetic repo: the reproducibility tests X-T3, X-T4, X-T7 do not exist | 8.5 | Write the tests |
| **P13** | The behaviour of parallel agents (4.5) was not measured | -- | Experiment with 2+ agents on independent contexts |
| **P14** | The partitioner `bc-method` costs ≈15 s on 20,650 lines: not suitable for 3,000 programs without a rewrite (regex on normalized text) | 5.1 | Use `legacyscan` (0.7 s) or optimize |

## 12. List of rules

- **Cut**: R0, R1, R1b, R2, R3, R4, R5, R5b, R5c, R6, R7, R8, R9, R10, R11 (a/b/c), R12, R13, R14. Evaluation order: R0, R2, R3, R4, R5, R6, R8, R7, R1, R9/R10, R1b, R11, R12, R13/R14. Tie-break: alphabetical order of the identifier.
- **Copybooks**: C1 private, C2 kernel (>= 3 contexts), C3 pair (2 contexts); K1 keys, K2 explicit ordering, K3 kernel size (<= 30%).
- **Shared core**: S0 session (`COMMAREA`), E1-E2 events, minor/major versioning (3.6).
- **Horizontal**: H1-H4 (separation), A1-A7 (anti-conflict).
- **Vertical**: V1 recursion, V2 split decision, V3 program > 3,000 lines, S1-S6 thresholds, N1-N4 when not to split.
- **Test**: T1-T2 isolation, T3-T5 integration, T6 flow coverage, M1-M2 masks, C1-C6 screen comparison (in the tool).
- **MQ**: Q1 autonomous context, Q2 names from the queues in the code, Q3 message format, Q4 XA/outbox choice.
- **Extension**: X1 rule invariance; X-T1..X-T7 reproducibility tests.

*Numbering note*: the abbreviation `C1-C3` denotes copybooks in sections 2-3 and the screen-comparison rules `C1-C6` are a separate numbering, internal to `tools/compare_screen.py` (6.5); in the text they are distinguished by context.

## Appendix: files produced by this work

| Path | Content |
|---|---|
| `docs/bounded-context-method.md` | this document |
| `tools/bc-method/partition.py`, `configs/carddemo.yaml` | R0-R14 partitioner and configuration (no CardDemo convention in the code) |
| `tools/bc-method/tools/{ctx_edges,bms_fields,ownership,community,mask,compare_screen}.py`, `gen_golden.sh`, `tools/cobol/*` | analysis, golden and comparison tools |
| `tools/bc-method/tests/screens/selftest_*.json` | synthetic self-test of the screen comparison (no equivalence value) |
| `tools/bc-method/mq-poc/` | XA trial (Spring Boot 3.4.1, Narayana, Artemis embedded, H2) |
| `tools/bc-method/repeat.sh` | runs all the checks: `---- 21 ok, 0 failed` |
| `tools/bc-method/out/` | reference output of `partition.py` and of the tools (regenerable) |
