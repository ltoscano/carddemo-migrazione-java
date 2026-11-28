# CardDemo bounded contexts: partition of the COBOL programs

> Document assembled by `scripts/assemble_bounded_contexts.sh` (static head `docs/bc-src/head.md` + generated section `analysis/partition-report.md` + static tail `docs/bc-src/tail.md`). The tables and file:line evidence of the middle part are **output** of `legacyscan partition` (rules R0..R15 and R0b); they must not be edited by hand.
> Clone: `aws-samples/aws-mainframe-modernization-carddemo`, branch `main`, `--depth 1`, commit `59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e` (2025-10-16), read-only, no file modified, no push.

## 1. Structure of the clone (counted with `find`, see `analysis/inventory.txt`)
Base module `app/`: **31** COBOL programs (`app/cbl`), 30 copybooks (`app/cpy`), 17 BMS copybooks (`app/cpy-bms`), 17 BMS maps (`app/bms`), 38 JCL (`app/jcl`), data: 9 ASCII and 13 EBCDIC files (`app/data`), 2 assembler sources (`app/asm`), 1 CSD (`app/csd`). Optional modules: `app-authorization-ims-db2-mq` (8 programs, including COPAUA0C), `app-transaction-type-db2` (COTRTLIC, COTRTUPC, COBTUPDT), `app-vsam-mq` (COACCT01, CODATE01; the only one that calls the MQ API together with COPAUA0C).

## 2. Method in brief
1. **Extraction** (`legacyscan scan`): regex parser on fixed-format COBOL (columns 7-72, physical line numbers): COPY, CALL, SELECT/ASSIGN, EXEC CICS (XCTL/LINK/START/RETURN TRANSID/READ/WRITE/REWRITE/DELETE/STARTBR/READNEXT/READPREV, file names resolved from VALUE and MOVE), EXEC SQL, MQ calls, JCL (EXEC PGM/PROC, DD, IDCAMS DEFINE CLUSTER with KEYS), CSD, scheduler. Output `deps.json`, `call-graph.txt`, `rw-matrix.md`, `jcl-steps.md`, `copybook-usage.md`, `inventory.txt`.
2. **Partition driven by data ownership** (`legacyscan partition`): every VSAM entity has an owner = the context of its writers; programs follow the data they write (R5) or read (R8). "Batch/report" is not a context by itself: batch programs follow the data owner.
3. **Isolation metric** `M_domain` (R15) to choose the context to start from (here `cards`).
4. **Minimal contracts** from the field names of the copybooks (REST and events with names derived from a template: they are not in the COBOL code).

## 3. Deterministic rules (order of precedence = order of application)
All inputs are sorted alphabetically and every tie-break is "lower name". Default parameters: `W_WRITE=3, W_DELETE=3, W_REWRITE=1, THETA_READ_SHARE=0.60, NAV_MIN_FANOUT=5, KERNEL_COPYBOOK_MIN_CONTEXTS=3` (config `partition.params`).

| Rule | Statement |
|---|---|
| **R0** | Perimeter: programs of the base module (`in_scope: true`) |
| **R0b** | Programs that call the MQ API (`^MQ(OPEN|CLOSE|GET|PUT|PUT1|CONN|CONNX|DISC|INQ|SET|CMIT|BACK)$`) in the `vsam-mq` module enter the perimeter and go to the `messaging` context; it precedes all the other rules. COPAUA0C (authorization module) is MQ but not promoted: outside the perimeter (open point) |
| **R1** | Data entities = VSAM datasets defined by CSD `DEFINE FILE` or IDCAMS `DEFINE CLUSTER`, canonical name without the `AWS.M2.CARDDEMO.` prefix and the VSAM/KSDS/AIX suffixes |
| **R2** | Program -> entity access via SELECT/ASSIGN + JCL DD, or CICS FILE + CSD; the accesses of CALLs go up to the caller |
| **R3** | Writers of an entity = programs with WRITE/REWRITE/DELETE |
| **R4** | Subsumption: E is absorbed into F if writers(E) is included in writers(F) (max Jaccard, then name; equal sets: the greater is absorbed into the lesser) |
| **R5** | Writer program -> context with the maximum score (WRITE=3, DELETE=3, REWRITE=1 per access) |
| **R6 / R6b** | Entities without a writer: owner = context most voted by the readers assigned with R5/R8 (R6b: after R8) |
| **R7** | No data access and XCTL to >= 5 distinct programs -> `navigation` |
| **R8 / R8x** | Read-only: read share per owner >= 0.60 and strictly dominant -> that context; otherwise R8x -> `statements-consumers` |
| **R9** | A program that submits a PROC (CORPT00C, COBOL line 94) follows the COBOL programs of the job |
| **R10 / R11** | No data, no map, no XCTL -> `kernel` (R10); remainder -> `statements-consumers` (R11) |
| **R12** | A callee with its own accesses follows the single assigned caller (CBSTM03B -> CBSTM03A) |
| **R13** | Copybook: shared-kernel if used by >= 3 contexts, otherwise local; system copybooks `DFH*` ignored |
| **R14** | Minimal contract per context: published (owned) and consumed (read from others) entities, fields from copybooks |
| **R15** | `M_domain = programs + outgoing XCTL edges + incoming/outgoing data edges` towards non-shell contexts; eligible = non-shell with >= 1 owned entity; choice = min `M_domain`, then min programs, then name |

## 4. Borderline cases (evidence from the rules)
- **COBIL00C** -> `transactions` by R5: it writes TRANSACT with WRITE (app/cbl/COBIL00C.cbl:512, weight 3) and ACCTDATA with REWRITE (:379, weight 1). If `W_REWRITE >= 3` it moves to `accounts` (sensitivity table): a fragile decision, to be confirmed with the domain (a payment that moves the account balance).
- **CORPT00C** -> `transactions` by R9: it does not access VSAM, it submits the PROC `TRANREPT` (app/cbl/CORPT00C.cbl:94) that runs CBTRN03C; with `NAV_MIN_FANOUT=2` it would become `navigation`.
- **CBTRN01C** -> `statements-consumers` by R8x: it reads 5 entities without a dominant share, and is an **orphan** (no JCL, no CSD transaction, no caller).
- **Owner of CARDXREF (xref)**: no writer; R6 by vote (transactions 3, accounts 2, export 1). Plausible alternatives: `cards` or shared reference data. CXACAIX (AIX in the CSD) follows the same entity.
- **CBSTM03A/B and COACTVWC**: share 0.667 close to THETA; with `THETA_READ_SHARE >= 0.7` they move to `statements-consumers`.

## 5. Test strategy: generated outputs
- `nondeterminism.md/.raw.tsv/.json` (`legacyscan nondeterminism`): 253 occurrences in 11 categories N1-N8 (clock, CICS ASKTIME/FORMATTIME, sequences/IDs, GDG `(+1)`, job symbols, browse by key, external config) with an indication of how to treat them (inject a Clock, mask, start from a known state).
- `test-groups.json` (`legacyscan test-groups`): unit groups per context, integration components between contexts (a single connected component: all domain contexts are linked by data edges), 9 pairs, critical flows: 7 online (XCTL path from the login entry to the writing programs), batch from the scheduler (chain CLOSEFIL>INTCALC>COMBTRAN>WAITSTEP>OPENFIL and MNTTRDB2>TRANEXTR), 9 isolated batch, 29 data dependencies between contexts.
- Test levels in the skeletons: **unit / integration / characterization**; golden fixture from GnuCOBOL with SHA-256 manifest (`golden/CBACT02C/`): see `contexts/cards/SKELETON.md`.

## Generated output: partition (from `partition.py`)

> Generated by `partition.py` reading `deps.json` (commit `59cc6c2`). Parameters: `{"W_WRITE": 3, "W_DELETE": 3, "W_REWRITE": 1, "THETA_READ_SHARE": 0.6, "NAV_MIN_FANOUT": 5, "KERNEL_COPYBOOK_MIN_CONTEXTS": 3}`. Do not edit by hand: regenerate with `python3 -m legacyscan partition`.

### VSAM data entities and owners (R1-R4, R6)

| Entity (R1) | Dataset (evidence) | Writers (R3) | Readers | Absorbed into (R4) | Owner | How |
|---|---|---|---|---|---|---|
| ACCTDATA | CSD:ACCTDAT=AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS | CBACT04C, CBTRN02C, COACTUPC, COBIL00C | CBACT01C, CBEXPORT, CBSTM03B, CBTRN01C, COACCT01, COACTVWC |  | accounts | R3/R4: context of the writers |
| CARDDATA | CSD:CARDAIX=AWS.M2.CARDDEMO.CARDDATA.VSAM.AIX.PATH | COCRDUPC | CBACT02C, CBEXPORT, CBTRN01C, COCRDLIC, COCRDSLC |  | cards | R3/R4: context of the writers |
| CARDXREF | CSD:CCXREF=AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS | — | CBACT03C, CBACT04C, CBEXPORT, CBSTM03B, CBTRN01C, CBTRN02C, CBTRN03C, COACTUPC, COACTVWC, COBIL00C, COTRN02C |  | transactions | R6 votes {"ACCTDATA": 2, "EXPORT": 1, "TRANSACT": 3} |
| CUSTDATA | CSD:CUSTDAT=AWS.M2.CARDDEMO.CUSTDATA.VSAM.KSDS | COACTUPC | CBCUS01C, CBEXPORT, CBSTM03B, CBTRN01C, COACTVWC | ACCTDATA | accounts | R3/R4: context of the writers |
| DISCGRP | app/jcl/DISCGRP.jcl:CLUSTER AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS KEYS(16 0) | — | CBACT04C |  | accounts | R6 votes {"ACCTDATA": 1} |
| EXPORT | app/jcl/CBEXPORT.jcl:CLUSTER AWS.M2.CARDDEMO.EXPORT.DATA KEYS(4 28) | CBEXPORT | CBIMPORT |  | branch-migration | R3/R4: context of the writers |
| TCATBALF | app/jcl/TCATBALF.jcl:CLUSTER AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS KEYS(17 0) | CBTRN02C | CBACT04C | TRANSACT | transactions | R3/R4: context of the writers |
| TRANCATG | app/jcl/TRANCATG.jcl:CLUSTER AWS.M2.CARDDEMO.TRANCATG.VSAM.KSDS KEYS(6 0) | — | CBTRN03C |  | transactions | R6b votes {"TRANSACT": 1} |
| TRANSACT | CSD:TRANSACT=AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS | CBTRN02C, COBIL00C, COTRN02C | CBEXPORT, CBTRN01C, COTRN00C, COTRN01C |  | transactions | R3/R4: context of the writers |
| TRANTYPE | app/jcl/TRANTYPE.jcl:CLUSTER AWS.M2.CARDDEMO.TRANTYPE.VSAM.KSDS KEYS(2 0) | — | CBTRN03C |  | transactions | R6b votes {"TRANSACT": 1} |
| TRXFL | app/jcl/CREASTMT.JCL:CLUSTER AWS.M2.CARDDEMO.TRXFL.VSAM.KSDS KEYS(32 0) | — | CBSTM03B |  | — | — |
| USRSEC | CSD:USRSEC=AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS | COUSR01C, COUSR02C, COUSR03C | COSGN00C, COUSR00C |  | users-security | R3/R4: context of the writers |

### Partition of the 31 COBOL programs (base)

| Context | Programs | Rule | Main evidence (file:line) |
|---|---|---|---|
| **accounts** | CBACT01C | R8 | R8 read-only; entities read ['ACCTDATA']; shares {'ACCTDATA': 1.0} >= 0.6 -> ACCTDATA; READ ACCTDATA @app/cbl/CBACT01C.cbl:166 |
| **accounts** | CBACT04C | R5 | R5 writes {'ACCTDATA': 1} -> context ACCTDATA; REWRITE ACCTDATA @app/cbl/CBACT04C.cbl:356 |
| **accounts** | CBCUS01C | R8 | R8 read-only; entities read ['CUSTDATA']; shares {'ACCTDATA': 1.0} >= 0.6 -> ACCTDATA; READ CUSTDATA @app/cbl/CBCUS01C.cbl:93 |
| **accounts** | CBSTM03A | R8 | R8 read-only; entities read ['ACCTDATA', 'CARDXREF', 'CUSTDATA', 'TRXFL']; shares {'ACCTDATA': 0.667, 'TRANSACT': 0.333} >= 0.6 -> ACCTDATA;  |
| **accounts** | CBSTM03B | R12 | R12 callee with its own VSAM accesses follows the caller CBSTM03A (app/cbl/CBSTM03A.CBL:351) -> ACCTDATA |
| **accounts** | COACTUPC | R5 | R5 writes {'ACCTDATA': 2} -> context ACCTDATA; REWRITE ACCTDATA @app/cbl/COACTUPC.cbl:4065; REWRITE CUSTDATA @app/cbl/COACTUPC.cbl:4085 |
| **accounts** | COACTVWC | R8 | R8 read-only; entities read ['ACCTDATA', 'CARDXREF', 'CUSTDATA']; shares {'ACCTDATA': 0.667, 'TRANSACT': 0.333} >= 0.6 -> ACCTDATA; READ CARDXREF @app/cbl/COACTVWC.cbl:727; READ ACCTDATA @app/cbl/COACTVWC.cbl:776; READ CUSTDATA @app/cbl/COACTVWC.cbl:826 |
| **branch-migration** | CBEXPORT | R5 | R5 writes {'EXPORT': 3} -> context EXPORT; WRITE EXPORT @app/cbl/CBEXPORT.cbl:301 |
| **branch-migration** | CBIMPORT | R8 | R8 read-only; entities read ['EXPORT']; shares {'EXPORT': 1.0} >= 0.6 -> EXPORT; READ EXPORT @app/cbl/CBIMPORT.cbl:261 |
| **cards** | CBACT02C | R8 | R8 read-only; entities read ['CARDDATA']; shares {'CARDDATA': 1.0} >= 0.6 -> CARDDATA; READ CARDDATA @app/cbl/CBACT02C.cbl:93 |
| **cards** | COCRDLIC | R8 | R8 read-only; entities read ['CARDDATA']; shares {'CARDDATA': 1.0} >= 0.6 -> CARDDATA; STARTBR CARDDATA @app/cbl/COCRDLIC.cbl:1129; READNEXT CARDDATA @app/cbl/COCRDLIC.cbl:1146; READNEXT CARDDATA @app/cbl/COCRDLIC.cbl:1197; STARTBR CARDDATA @app/cbl/COCRDLIC.cbl:1273; READPREV CARDDATA @app/cbl/COCRDLIC.cbl:1294; READPREV CARDDA |
| **cards** | COCRDSLC | R8 | R8 read-only; entities read ['CARDDATA']; shares {'CARDDATA': 1.0} >= 0.6 -> CARDDATA; READ CARDDATA @app/cbl/COCRDSLC.cbl:742; READ CARDDATA @app/cbl/COCRDSLC.cbl:783 |
| **cards** | COCRDUPC | R5 | R5 writes {'CARDDATA': 1} -> context CARDDATA; REWRITE CARDDATA @app/cbl/COCRDUPC.cbl:1477 |
| **messaging** | COACCT01 | R0b | R0b calls the MQ API (MQCLOSE, MQGET, MQOPEN, MQPUT; e.g. app/app-vsam-mq/cbl/COACCT01.cbl:557) -> context messaging |
| **messaging** | CODATE01 | R0b | R0b calls the MQ API (MQCLOSE, MQGET, MQOPEN, MQPUT; e.g. app/app-vsam-mq/cbl/CODATE01.cbl:461) -> context messaging |
| **transactions** | CBACT03C | R8 | R8 read-only; entities read ['CARDXREF']; shares {'TRANSACT': 1.0} >= 0.6 -> TRANSACT; READ CARDXREF @app/cbl/CBACT03C.cbl:93 |
| **transactions** | CBTRN02C | R5 | R5 writes {'ACCTDATA': 1, 'TRANSACT': 7} -> context TRANSACT; WRITE TRANSACT @app/cbl/CBTRN02C.cbl:564; REWRITE ACCTDATA @app/cbl/CBTRN02C.cbl:554; REWRITE TCATBALF @app/cbl/CBTRN02C.cbl:528; WRITE TCATBALF @app/cbl/CBTRN02C.cbl:510 |
| **transactions** | CBTRN03C | R8 | R8 read-only; entities read ['CARDXREF', 'TRANCATG', 'TRANTYPE']; shares {'TRANSACT': 1.0} >= 0.6 -> TRANSACT; READ CARDXREF @app/cbl/CBTRN03C.cbl:485; READ TRANTYPE @app/cbl/CBTRN03C.cbl:495; READ TRANCATG @app/cbl/CBTRN03C.cbl:505 |
| **transactions** | COBIL00C | R5 | R5 writes {'ACCTDATA': 1, 'TRANSACT': 3} -> context TRANSACT; REWRITE ACCTDATA @app/cbl/COBIL00C.cbl:379; WRITE TRANSACT @app/cbl/COBIL00C.cbl:512 |
| **transactions** | CORPT00C | R9 | R9 sottomette PROC=['TRANREPT'] (app/cbl/CORPT00C.cbl:94) che esegue ['CBTRN03C'] -> TRANSACT |
| **transactions** | COTRN00C | R8 | R8 read-only; entities read ['TRANSACT']; shares {'TRANSACT': 1.0} >= 0.6 -> TRANSACT; STARTBR TRANSACT @app/cbl/COTRN00C.cbl:593; READNEXT TRANSACT @app/cbl/COTRN00C.cbl:626; READPREV TRANSACT @app/cbl/COTRN00C.cbl:660 |
| **transactions** | COTRN01C | R8 | R8 read-only; entities read ['TRANSACT']; shares {'TRANSACT': 1.0} >= 0.6 -> TRANSACT; READ TRANSACT @app/cbl/COTRN01C.cbl:269 |
| **transactions** | COTRN02C | R5 | R5 writes {'TRANSACT': 3} -> context TRANSACT; WRITE TRANSACT @app/cbl/COTRN02C.cbl:713 |
| **users-security** | COSGN00C | R8 | R8 read-only; entities read ['USRSEC']; shares {'USRSEC': 1.0} >= 0.6 -> USRSEC; READ USRSEC @app/cbl/COSGN00C.cbl:211 |
| **users-security** | COUSR00C | R8 | R8 read-only; entities read ['USRSEC']; shares {'USRSEC': 1.0} >= 0.6 -> USRSEC; STARTBR USRSEC @app/cbl/COUSR00C.cbl:588; READNEXT USRSEC @app/cbl/COUSR00C.cbl:621; READPREV USRSEC @app/cbl/COUSR00C.cbl:655 |
| **users-security** | COUSR01C | R5 | R5 writes {'USRSEC': 3} -> context USRSEC; WRITE USRSEC @app/cbl/COUSR01C.cbl:240 |
| **users-security** | COUSR02C | R5 | R5 writes {'USRSEC': 1} -> context USRSEC; REWRITE USRSEC @app/cbl/COUSR02C.cbl:360 |
| **users-security** | COUSR03C | R5 | R5 writes {'USRSEC': 3} -> context USRSEC; DELETE USRSEC @app/cbl/COUSR03C.cbl:307 |
| **kernel** | COBSWAIT | R10 | R10 no VSAM access, no BMS map, no XCTL -> technical utility; callers=[], JCL=['WAITSTEP'] |
| **kernel** | CSUTLDTC | R10 | R10 no VSAM access, no BMS map, no XCTL -> technical utility; callers=['CORPT00C', 'COTRN02C'], JCL=[] |
| **navigation** | COADM01C | R7 | R7 no VSAM access, XCTL to 7 distinct programs: COSGN00C, COTRTLIC, COTRTUPC, COUSR00C, COUSR01C, COUSR02C, COUSR03C |
| **navigation** | COMEN01C | R7 | R7 no VSAM access, XCTL to 12 distinct programs: COACTUPC, COACTVWC, COBIL00C, COCRDLIC, COCRDSLC, COCRDUPC, COPAUS0C, CORPT00C, COSGN00C, COTRN00C, COTRN01C, COTRN02C |
| **statements-consumers** | CBTRN01C | R8x | R8x read-only; entities read ['ACCTDATA', 'CARDDATA', 'CARDXREF', 'CUSTDATA', 'TRANSACT']; shares {'ACCTDATA': 0.4, 'TRANSACT': 0.4, 'CARDDATA': 0.2}: no context with share >= 0.6 and strictly dominant -> cross-context-consumers |

### Isolation metric (R15) and choice of the context for the skeleton

`M_domain = #programs + #outgoing edges + #incoming edges`, only edges to/from domain contexts (navigation and kernel excluded). `M_total` includes them.

| Context | Programs | Edges out (domain) | Edges in (domain) | **M_domain** | M_total | Eligible |
|---|---|---|---|---|---|---|
| messaging | 2 | 1 | 0 | **3** | 3 | no |
| kernel | 2 | 0 | 2 | **4** | 4 | no |
| cards | 4 | 0 | 2 | **6** | 12 | yes |
| statements-consumers | 1 | 5 | 0 | **6** | 6 | no |
| branch-migration | 2 | 5 | 0 | **7** | 7 | yes |
| users-security | 5 | 0 | 5 | **10** | 22 | yes |
| accounts | 7 | 5 | 9 | **21** | 25 | yes |
| transactions | 8 | 9 | 9 | **26** | 38 | yes |
| navigation | 2 | 16 | 16 | **34** | 34 | no |

**Chosen: `cards`** (minimum M_domain among the eligible ones; tie-break: fewer programs, then name).

### Copybook condivisi (R13)

| Copybook | Class | Contexts that include it |
|---|---|---|
| CMQGMOV | private | messaging |
| CMQMDV | private | messaging |
| CMQODV | private | messaging |
| CMQPMOV | private | messaging |
| CMQTML | private | messaging |
| CMQV | private | messaging |
| COACTUP | private | accounts |
| COACTVW | private | accounts |
| COADM01 | private | navigation |
| COADM02Y | private | navigation |
| COBIL00 | private | transactions |
| COCOM01Y | kernel | accounts, cards, transactions, users-security, navigation |
| COCRDLI | private | cards |
| COCRDSL | private | cards |
| COCRDUP | private | cards |
| CODATECN | private | accounts |
| COMEN01 | private | navigation |
| COMEN02Y | private | navigation |
| CORPT00 | private | transactions |
| COSGN00 | private | users-security |
| COSTM01 | private | accounts |
| COTRN00 | private | transactions |
| COTRN01 | private | transactions |
| COTRN02 | private | transactions |
| COTTL01Y | kernel | accounts, cards, transactions, users-security, navigation |
| COUSR00 | private | users-security |
| COUSR01 | private | users-security |
| COUSR02 | private | users-security |
| COUSR03 | private | users-security |
| CSDAT01Y | kernel | accounts, cards, transactions, users-security, navigation |
| CSLKPCDY | private | accounts |
| CSMSG01Y | kernel | accounts, cards, transactions, users-security, navigation |
| CSMSG02Y | boundary | accounts, cards |
| CSSETATY | private | accounts |
| CSUSR01Y | kernel | accounts, cards, users-security, navigation |
| CSUTLDPY | private | accounts |
| CUSTREC | private | accounts |
| CVACT01Y | kernel | accounts, branch-migration, transactions, statements-consumers, messaging |
| CVACT02Y | kernel | accounts, cards, branch-migration, statements-consumers |
| CVACT03Y | kernel | accounts, branch-migration, transactions, statements-consumers |
| CVCRD01Y | boundary | accounts, cards |
| CVCUS01Y | kernel | accounts, cards, branch-migration, statements-consumers |
| CVEXPORT | private | branch-migration |
| CVTRA01Y | boundary | accounts, transactions |
| CVTRA02Y | private | accounts |
| CVTRA03Y | private | transactions |
| CVTRA04Y | private | transactions |
| CVTRA05Y | kernel | accounts, branch-migration, transactions, statements-consumers |
| CVTRA06Y | boundary | transactions, statements-consumers |
| CVTRA07Y | private | transactions |
| DFHAID | external-CICS | accounts, cards, transactions, users-security, navigation |
| DFHBMSCA | external-CICS | accounts, cards, transactions, users-security, navigation |

### Edges between contexts (XCTL / CALL / data access to an entity of another owner)

| Type | From (program, context) | To | Target context | Evidence |
|---|---|---|---|---|
| DATA-R | CBACT04C (accounts) | CARDXREF | transactions | app/cbl/CBACT04C.cbl:394 |
| DATA-R | CBACT04C (accounts) | TCATBALF | transactions | app/cbl/CBACT04C.cbl:326 |
| DATA-R | CBSTM03B (accounts) | CARDXREF | transactions | app/cbl/CBSTM03B.CBL:165 |
| DATA-R | COACTUPC (accounts) | CARDXREF | transactions | app/cbl/COACTUPC.cbl:3654 |
| DATA-R | COACTVWC (accounts) | CARDXREF | transactions | app/cbl/COACTVWC.cbl:727 |
| DATA-R | CBEXPORT (branch-migration) | ACCTDATA | accounts | app/cbl/CBEXPORT.cbl:329 |
| DATA-R | CBEXPORT (branch-migration) | CARDDATA | cards | app/cbl/CBEXPORT.cbl:513 |
| DATA-R | CBEXPORT (branch-migration) | CARDXREF | transactions | app/cbl/CBEXPORT.cbl:393 |
| DATA-R | CBEXPORT (branch-migration) | CUSTDATA | accounts | app/cbl/CBEXPORT.cbl:260 |
| DATA-R | CBEXPORT (branch-migration) | TRANSACT | transactions | app/cbl/CBEXPORT.cbl:448 |
| CALL | CORPT00C (transactions) | CSUTLDTC | kernel | app/cbl/CORPT00C.cbl:392 |
| CALL | COTRN02C (transactions) | CSUTLDTC | kernel | app/cbl/COTRN02C.cbl:393 |
| DATA-R | CBTRN02C (transactions) | ACCTDATA | accounts | app/cbl/CBTRN02C.cbl:395 |
| DATA-R | COBIL00C (transactions) | ACCTDATA | accounts | app/cbl/COBIL00C.cbl:345 |
| DATA-W | CBTRN02C (transactions) | ACCTDATA | accounts | app/cbl/CBTRN02C.cbl:554 |
| DATA-W | COBIL00C (transactions) | ACCTDATA | accounts | app/cbl/COBIL00C.cbl:379 |
| XCTL | COBIL00C (transactions) | COSGN00C | users-security | app/cbl/COBIL00C.cbl:281 |
| XCTL | CORPT00C (transactions) | COSGN00C | users-security | app/cbl/CORPT00C.cbl:548 |
| XCTL | COTRN00C (transactions) | COSGN00C | users-security | app/cbl/COTRN00C.cbl:192 |
| XCTL | COTRN01C (transactions) | COSGN00C | users-security | app/cbl/COTRN01C.cbl:205 |
| XCTL | COTRN02C (transactions) | COSGN00C | users-security | app/cbl/COTRN02C.cbl:508 |
| DATA-R | CBTRN01C (statements-consumers) | ACCTDATA | accounts | app/cbl/CBTRN01C.cbl:243 |
| DATA-R | CBTRN01C (statements-consumers) | CARDDATA | cards | app/cbl/CBTRN01C.cbl:309 |
| DATA-R | CBTRN01C (statements-consumers) | CARDXREF | transactions | app/cbl/CBTRN01C.cbl:229 |
| DATA-R | CBTRN01C (statements-consumers) | CUSTDATA | accounts | app/cbl/CBTRN01C.cbl:273 |
| DATA-R | CBTRN01C (statements-consumers) | TRANSACT | transactions | app/cbl/CBTRN01C.cbl:345 |
| DATA-R | COACCT01 (messaging) | ACCTDATA | accounts | app/app-vsam-mq/cbl/COACCT01.cbl:396 |
| XCTL | COADM01C (navigation) | COSGN00C | users-security | app/cbl/COADM01C.cbl:145 |
| XCTL | COADM01C (navigation) | COUSR00C | users-security | app/cbl/COADM01C.cbl:145 |
| XCTL | COADM01C (navigation) | COUSR01C | users-security | app/cbl/COADM01C.cbl:145 |
| XCTL | COADM01C (navigation) | COUSR02C | users-security | app/cbl/COADM01C.cbl:145 |
| XCTL | COADM01C (navigation) | COUSR03C | users-security | app/cbl/COADM01C.cbl:145 |
| XCTL | COMEN01C (navigation) | COACTUPC | accounts | app/cbl/COMEN01C.cbl:156 |
| XCTL | COMEN01C (navigation) | COACTVWC | accounts | app/cbl/COMEN01C.cbl:156 |
| XCTL | COMEN01C (navigation) | COBIL00C | transactions | app/cbl/COMEN01C.cbl:156 |
| XCTL | COMEN01C (navigation) | COCRDLIC | cards | app/cbl/COMEN01C.cbl:156 |
| XCTL | COMEN01C (navigation) | COCRDSLC | cards | app/cbl/COMEN01C.cbl:156 |
| XCTL | COMEN01C (navigation) | COCRDUPC | cards | app/cbl/COMEN01C.cbl:156 |
| XCTL | COMEN01C (navigation) | CORPT00C | transactions | app/cbl/COMEN01C.cbl:156 |
| XCTL | COMEN01C (navigation) | COSGN00C | users-security | app/cbl/COMEN01C.cbl:156 |
| XCTL | COMEN01C (navigation) | COTRN00C | transactions | app/cbl/COMEN01C.cbl:156 |
| XCTL | COMEN01C (navigation) | COTRN01C | transactions | app/cbl/COMEN01C.cbl:156 |
| XCTL | COMEN01C (navigation) | COTRN02C | transactions | app/cbl/COMEN01C.cbl:156 |

XCTL from domain contexts to navigation/kernel (return to menu / signon), not listed one by one: {"accounts": 2, "cards": 3, "transactions": 5, "users-security": 6}.

### Minimal contract per context (from the copybooks)

Naming conventions **derived from a template** (not present in the code): `GET /{slug}/{key-field}` for reads, `POST|PUT|DELETE /{slug}` for writes, event `{Slug}Created|Updated|Deleted`; `slug` = name of the copybook 01 record without `-RECORD`/`-DATA`, lower case. Field names, PICs, keys and offsets come from copybooks and IDCAMS.

#### accounts

- Programs: CBACT01C, CBACT04C, CBCUS01C, CBSTM03A, CBSTM03B, COACTUPC, COACTVWC
- Entity **ACCTDATA** — copybook `CVACT01Y` record `ACCOUNT-RECORD`, primary key `ACCT-ID` (KEYS len 11 off 0; app/jcl/ACCTFILE.jcl CLUSTER AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS)
  - Read API: `GET /account/{acct-id}`
  - Events published: `AccountUpdated`
  - Read by other contexts: CBEXPORT (branch-migration), CBTRN01C (statements-consumers), CBTRN02C (transactions), COACCT01 (messaging), COBIL00C (transactions)
  - **Written by other contexts (command to expose)**: CBTRN02C (transactions) REWRITE @app/cbl/CBTRN02C.cbl:554; COBIL00C (transactions) REWRITE @app/cbl/COBIL00C.cbl:379
- Entity **CUSTDATA** — copybook `CUSTREC` record `CUSTOMER-RECORD`, primary key `CUST-ID` (KEYS len 9 off 0; app/jcl/CUSTFILE.jcl CLUSTER AWS.M2.CARDDEMO.CUSTDATA.VSAM.KSDS)
  - Read API: `GET /customer/{cust-id}`
  - Events published: `CustomerUpdated`
  - Read by other contexts: CBEXPORT (branch-migration), CBTRN01C (statements-consumers)
- Entity **DISCGRP** — copybook `CVTRA02Y` record `DIS-GROUP-RECORD`, primary key `None` (KEYS len 16 off 0; app/jcl/DISCGRP.jcl CLUSTER AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS)
  - Read API: `GET /dis-group/{}`
- Consumes: CARDXREF (read) from transactions; TCATBALF (read) from transactions

#### branch-migration

- Programs: CBEXPORT, CBIMPORT
- Entity **EXPORT** — copybook `CVEXPORT` record `EXPORT-RECORD`, primary key `None` (KEYS len 4 off 28; app/jcl/CBEXPORT.jcl CLUSTER AWS.M2.CARDDEMO.EXPORT.DATA)
  - Read API: `GET /export/{}`
  - Events published: `ExportCreated`
- Consumes: ACCTDATA (read) from accounts; CUSTDATA (read) from accounts; CARDDATA (read) from cards; CARDXREF (read) from transactions; TRANSACT (read) from transactions

#### cards

- Programs: CBACT02C, COCRDLIC, COCRDSLC, COCRDUPC
- Entity **CARDDATA** — copybook `CVACT02Y` record `CARD-RECORD`, primary key `CARD-NUM` (KEYS len 16 off 0; app/jcl/CARDFILE.jcl CLUSTER AWS.M2.CARDDEMO.CARDDATA.VSAM.KSDS), AIX `CARD-ACCT-ID`
  - Read API: `GET /card/{card-num}`; by alternate key `GET /card?card-acct-id=`
  - Events published: `CardUpdated`
  - Read by other contexts: CBEXPORT (branch-migration), CBTRN01C (statements-consumers)

#### messaging

- Programs: COACCT01, CODATE01
- Owned entities: none
- Consumes: ACCTDATA (read) from accounts

#### transactions

- Programs: CBACT03C, CBTRN02C, CBTRN03C, COBIL00C, CORPT00C, COTRN00C, COTRN01C, COTRN02C
- Entity **CARDXREF** — copybook `CVACT03Y` record `CARD-XREF-RECORD`, primary key `XREF-CARD-NUM` (KEYS len 16 off 0; app/jcl/XREFFILE.jcl CLUSTER AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS), AIX `XREF-ACCT-ID`
  - Read API: `GET /card-xref/{xref-card-num}`; by alternate key `GET /card-xref?xref-acct-id=`
  - Read by other contexts: CBACT04C (accounts), CBEXPORT (branch-migration), CBSTM03B (accounts), CBTRN01C (statements-consumers), COACTUPC (accounts), COACTVWC (accounts)
- Entity **TCATBALF** — copybook `CVTRA01Y` record `TRAN-CAT-BAL-RECORD`, primary key `None` (KEYS len 17 off 0; app/jcl/TCATBALF.jcl CLUSTER AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS)
  - Read API: `GET /tran-cat-bal/{}`
  - Events published: `TranCatBalUpdated`, `TranCatBalCreated`
  - Read by other contexts: CBACT04C (accounts)
- Entity **TRANCATG** — copybook `CVTRA04Y` record `TRAN-CAT-RECORD`, primary key `None` (KEYS len 6 off 0; app/jcl/TRANCATG.jcl CLUSTER AWS.M2.CARDDEMO.TRANCATG.VSAM.KSDS)
  - Read API: `GET /tran-cat/{}`
- Entity **TRANSACT** — copybook `CVTRA05Y` record `TRAN-RECORD`, primary key `TRAN-ID` (KEYS len 16 off 0; app/jcl/TRANFILE.jcl CLUSTER AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS), AIX `TRAN-PROC-TS`
  - Read API: `GET /tran/{tran-id}`; by alternate key `GET /tran?tran-proc-ts=`
  - Events published: `TranCreated`
  - Read by other contexts: CBEXPORT (branch-migration), CBTRN01C (statements-consumers)
- Entity **TRANTYPE** — copybook `CVTRA03Y` record `TRAN-TYPE-RECORD`, primary key `TRAN-TYPE` (KEYS len 2 off 0; app/jcl/TRANTYPE.jcl CLUSTER AWS.M2.CARDDEMO.TRANTYPE.VSAM.KSDS)
  - Read API: `GET /tran-type/{tran-type}`
- Consumes: ACCTDATA (read) from accounts; ACCTDATA (write) from accounts

#### users-security

- Programs: COSGN00C, COUSR00C, COUSR01C, COUSR02C, COUSR03C
- Entity **USRSEC** — copybook `CSUSR01Y` record `SEC-USER-DATA`, primary key `SEC-USR-ID` (KEYS len 8 off 0; app/jcl/DUSRSECJ.jcl CLUSTER AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS)
  - Read API: `GET /sec-user/{sec-usr-id}`
  - Events published: `SecUserDeleted`, `SecUserUpdated`, `SecUserCreated`

#### kernel

- Programs: COBSWAIT, CSUTLDTC
- Owned entities: none

#### navigation

- Programs: COADM01C, COMEN01C
- Owned entities: none

#### statements-consumers

- Programs: CBTRN01C
- Owned entities: none
- Consumes: ACCTDATA (read) from accounts; CUSTDATA (read) from accounts; CARDDATA (read) from cards; CARDXREF (read) from transactions; TRANSACT (read) from transactions

### Messaging contract (from `mq_facts` and `layouts`, rule R0b)

| Program | Transaction (CSD) | Role | Queue | Evidence |
|---|---|---|---|---|
| COACCT01 | CDRA | INPUT (consumes request) | not fixed: name from the trigger message `MQTM-QNAME` (EXEC CICS RETRIEVE INTO(MQTM)) | app/app-vsam-mq/cbl/COACCT01.cbl:191 |
| COACCT01 | CDRA | REPLY (publishes reply) | `CARD.DEMO.REPLY.ACCT` (variable REPLY-QUEUE-NAME) | app/app-vsam-mq/cbl/COACCT01.cbl:198 |
| COACCT01 | CDRA | ERRORS (publishes) | `CARD.DEMO.ERROR` (variable ERROR-QUEUE-NAME) | app/app-vsam-mq/cbl/COACCT01.cbl:294 |
| CODATE01 | CDRD | INPUT (consumes request) | not fixed: name from the trigger message `MQTM-QNAME` (EXEC CICS RETRIEVE INTO(MQTM)) | app/app-vsam-mq/cbl/CODATE01.cbl:140 |
| CODATE01 | CDRD | REPLY (publishes reply) | `CARD.DEMO.REPLY.DATE` (variable REPLY-QUEUE-NAME) | app/app-vsam-mq/cbl/CODATE01.cbl:147 |
| CODATE01 | CDRD | ERRORS (publishes) | `CARD.DEMO.ERROR` (variable ERROR-QUEUE-NAME) | app/app-vsam-mq/cbl/CODATE01.cbl:243 |

| Program | MQ options (flag) | Line |
|---|---|---|
| COACCT01 | MQ-OPTIONS: MQOO-INPUT-SHARED + MQOO-SAVE-ALL-CONTEXT + MQOO-FAIL-IF-QUIESCING | app/app-vsam-mq/cbl/COACCT01.cbl:229 |
| COACCT01 | MQ-OPTIONS: MQOO-OUTPUT + MQOO-PASS-ALL-CONTEXT + MQOO-FAIL-IF-QUIESCING | app/app-vsam-mq/cbl/COACCT01.cbl:263 |
| COACCT01 | MQ-OPTIONS: MQOO-OUTPUT + MQOO-PASS-ALL-CONTEXT + MQOO-FAIL-IF-QUIESCING | app/app-vsam-mq/cbl/COACCT01.cbl:298 |
| COACCT01 | MQGMO-OPTIONS: MQGMO-SYNCPOINT + MQGMO-FAIL-IF-QUIESCING + MQGMO-CONVERT + MQGMO-WAIT | app/app-vsam-mq/cbl/COACCT01.cbl:347 |
| COACCT01 | MQPMO-OPTIONS: MQPMO-SYNCPOINT + MQPMO-DEFAULT-CONTEXT + MQPMO-FAIL-IF-QUIESCING | app/app-vsam-mq/cbl/COACCT01.cbl:475 |
| COACCT01 | MQPMO-OPTIONS: MQPMO-SYNCPOINT + MQPMO-DEFAULT-CONTEXT + MQPMO-FAIL-IF-QUIESCING | app/app-vsam-mq/cbl/COACCT01.cbl:512 |
| COACCT01 | MQGMO-WAITINTERVAL = 5000 ms | app/app-vsam-mq/cbl/COACCT01.cbl:337 |
| COACCT01 | EXEC CICS SYNCPOINT | app/app-vsam-mq/cbl/COACCT01.cbl:326 |
| CODATE01 | MQ-OPTIONS: MQOO-INPUT-SHARED + MQOO-SAVE-ALL-CONTEXT + MQOO-FAIL-IF-QUIESCING | app/app-vsam-mq/cbl/CODATE01.cbl:178 |
| CODATE01 | MQ-OPTIONS: MQOO-OUTPUT + MQOO-PASS-ALL-CONTEXT + MQOO-FAIL-IF-QUIESCING | app/app-vsam-mq/cbl/CODATE01.cbl:212 |
| CODATE01 | MQ-OPTIONS: MQOO-OUTPUT + MQOO-PASS-ALL-CONTEXT + MQOO-FAIL-IF-QUIESCING | app/app-vsam-mq/cbl/CODATE01.cbl:247 |
| CODATE01 | MQGMO-OPTIONS: MQGMO-SYNCPOINT + MQGMO-FAIL-IF-QUIESCING + MQGMO-CONVERT + MQGMO-WAIT | app/app-vsam-mq/cbl/CODATE01.cbl:296 |
| CODATE01 | MQPMO-OPTIONS: MQPMO-SYNCPOINT + MQPMO-DEFAULT-CONTEXT + MQPMO-FAIL-IF-QUIESCING | app/app-vsam-mq/cbl/CODATE01.cbl:379 |
| CODATE01 | MQPMO-OPTIONS: MQPMO-SYNCPOINT + MQPMO-DEFAULT-CONTEXT + MQPMO-FAIL-IF-QUIESCING | app/app-vsam-mq/cbl/CODATE01.cbl:416 |
| CODATE01 | MQGMO-WAITINTERVAL = 5000 ms | app/app-vsam-mq/cbl/CODATE01.cbl:286 |
| CODATE01 | EXEC CICS SYNCPOINT | app/app-vsam-mq/cbl/CODATE01.cbl:275 |

- Layout `MQ-ERR-DISPLAY` in COACCT01 (app/app-vsam-mq/cbl/COACCT01.cbl:59): `MQ-ERROR-PARA` PIC X(25), `FILLER` PIC X(02) VALUE SPACES, `MQ-APPL-RETURN-MESSAGE` PIC X(25), `FILLER` PIC X(02) VALUE SPACES, `MQ-APPL-CONDITION-CODE` PIC 9(02), `FILLER` PIC X(02) VALUE SPACES, `MQ-APPL-REASON-CODE` PIC 9(05), `FILLER` PIC X(02) VALUE SPACES, `MQ-APPL-QUEUE-NAME` PIC X(48)
- Layout `QUEUE-INFO` in COACCT01 (app/app-vsam-mq/cbl/COACCT01.cbl:93): `QMGR-NAME` PIC X(48) VALUE SPACES, `INPUT-QUEUE-NAME` PIC X(48) VALUE SPACES, `REPLY-QUEUE-NAME` PIC X(48) VALUE SPACES, `ERROR-QUEUE-NAME` PIC X(48) VALUE SPACES
- Layout `REQUEST-MSG-COPY` in COACCT01 (app/app-vsam-mq/cbl/COACCT01.cbl:110): `WS-FUNC` PIC X(04) VALUE SPACES, `WS-KEY` PIC 9(11) VALUE ZEROES, `WS-FILLER` PIC X(985) VALUE SPACES
- Layout `WS-ACCT-RESPONSE` in COACCT01 (app/app-vsam-mq/cbl/COACCT01.cbl:131): `WS-ACCT-LBL` PIC X(13) VALUE ACCOUNT ID : , `WS-ACCT-ID` PIC 9(11) VALUE ZEROES, `WS-STATUS-LBL` PIC X(17) VALUE ACCOUNT STATUS : , `WS-ACCT-ACTIVE-STATUS` PIC X(01) VALUE SPACES, `WS-CURR-BAL-LBL` PIC X(10) VALUE BALANCE : , `WS-ACCT-CURR-BAL` PIC S9(10)V99 VALUE ZEROES, `WS-CRDT-LMT-LBL` PIC X(15) VALUE CREDIT LIMIT : , `WS-ACCT-CREDIT-LIMIT` PIC S9(10)V99 VALUE ZEROES, `WS-CASH-LIMIT-LBL` PIC X(13) VALUE CASH LIMIT : , `WS-ACCT-CASH-CREDIT-LIMIT` PIC S9(10)V99 VALUE ZEROES, `WS-OPEN-DATE-LBL` PIC X(12) VALUE OPEN DATE : , `WS-ACCT-OPEN-DATE` PIC X(10) VALUE SPACES, `WS-EXPR-DATE-LBL` PIC X(12) VALUE EXPR DATE : , `WS-ACCT-EXPIRAION-DATE` PIC X(10) VALUE SPACES, `WS-REISSUE-DT-LBL` PIC X(12) VALUE REIS DATE : , `WS-ACCT-REISSUE-DATE` PIC X(10) VALUE SPACES, `WS-CURR-CYC-CREDIT-LBL` PIC X(13) VALUE CREDIT BAL : , `WS-ACCT-CURR-CYC-CREDIT` PIC S9(10)V99 VALUE ZEROES, `WS-CURR-CYC-DEBIT-LBL` PIC X(12) VALUE DEBIT BAL : , `WS-ACCT-CURR-CYC-DEBIT` PIC S9(10)V99 VALUE ZEROES, `WS-ACCT-GRP-LBL` PIC X(11) VALUE GROUP ID : , `WS-ACCT-GROUP-ID` PIC X(10) VALUE SPACES
- Layout `WS-DATE-TIME` in COACCT01 (app/app-vsam-mq/cbl/COACCT01.cbl:36): `WS-ABS-TIME` PIC S9(15) VALUE ZERO, `WS-MMDDYYYY` PIC X(10) VALUE SPACES, `WS-TIME` PIC X(8) VALUE SPACES
- Layout `MQ-ERR-DISPLAY` in CODATE01 (app/app-vsam-mq/cbl/CODATE01.cbl:59): `MQ-ERROR-PARA` PIC X(25), `FILLER` PIC X(02) VALUE SPACES, `MQ-APPL-RETURN-MESSAGE` PIC X(25), `FILLER` PIC X(02) VALUE SPACES, `MQ-APPL-CONDITION-CODE` PIC 9(02), `FILLER` PIC X(02) VALUE SPACES, `MQ-APPL-REASON-CODE` PIC 9(05), `FILLER` PIC X(02) VALUE SPACES, `MQ-APPL-QUEUE-NAME` PIC X(48)
- Layout `QUEUE-INFO` in CODATE01 (app/app-vsam-mq/cbl/CODATE01.cbl:93): `QMGR-NAME` PIC X(48) VALUE SPACES, `INPUT-QUEUE-NAME` PIC X(48) VALUE SPACES, `REPLY-QUEUE-NAME` PIC X(48) VALUE SPACES, `ERROR-QUEUE-NAME` PIC X(48) VALUE SPACES
- Layout `REQUEST-MSG-COPY` in CODATE01 (app/app-vsam-mq/cbl/CODATE01.cbl:110): `WS-FUNC` PIC X(04) VALUE SPACES, `WS-KEY` PIC 9(11) VALUE ZEROES, `WS-FILLER` PIC X(985) VALUE SPACES
- Layout `WS-DATE-TIME` in CODATE01 (app/app-vsam-mq/cbl/CODATE01.cbl:36): `WS-ABS-TIME` PIC S9(15) VALUE ZERO, `WS-MMDDYYYY` PIC X(10) VALUE SPACES, `WS-TIME` PIC X(8) VALUE SPACES

### Sensitivity to the parameters (full recomputation, one parameter at a time)

| Parameter | Value | Programs that change context |
|---|---|---|
| THETA_READ_SHARE | 0.5 (base 0.6) | none |
| THETA_READ_SHARE | 0.7 (base 0.6) | CBSTM03A: accounts->statements-consumers; CBSTM03B: accounts->statements-consumers; COACTVWC: accounts->statements-consumers |
| THETA_READ_SHARE | 0.8 (base 0.6) | CBSTM03A: accounts->statements-consumers; CBSTM03B: accounts->statements-consumers; COACTVWC: accounts->statements-consumers |
| NAV_MIN_FANOUT | 2 (base 5) | CORPT00C: transactions->navigation |
| NAV_MIN_FANOUT | 8 (base 5) | COADM01C: navigation->statements-consumers |
| NAV_MIN_FANOUT | 13 (base 5) | COADM01C: navigation->statements-consumers; COMEN01C: navigation->statements-consumers |
| W_REWRITE | 2 (base 1) | none |
| W_REWRITE | 3 (base 1) | CBACT03C: transactions->accounts; CBTRN01C: statements-consumers->accounts; CBTRN03C: transactions->accounts; COBIL00C: transactions->accounts; CORPT00C: transactions->accounts |
| W_REWRITE | 4 (base 1) | CBACT03C: transactions->accounts; CBTRN01C: statements-consumers->accounts; CBTRN03C: transactions->accounts; COBIL00C: transactions->accounts; CORPT00C: transactions->accounts |
| KERNEL_COPYBOOK_MIN_CONTEXTS | 2 (base 3) | none |
| KERNEL_COPYBOOK_MIN_CONTEXTS | 4 (base 3) | none |

### Elements not resolved by the rules (input for "Open points")

- VSAM entities accessed by programs but without an assigned owner: TRXFL
- Programs assigned by R8x (no dominant context): CBTRN01C
- Programs assigned by R12 (callee following its caller): CBSTM03B
- Programs with a dominant share within 0.10 of the THETA threshold: CBSTM03A (0.667), COACTVWC (0.667)
- Entities assigned by vote (R6/R6b), hence not by write: CARDXREF -> transactions {"ACCTDATA": 2, "EXPORT": 1, "TRANSACT": 3}; DISCGRP -> accounts {"ACCTDATA": 1}; TRANCATG -> transactions {"TRANSACT": 1}; TRANTYPE -> transactions {"TRANSACT": 1}

### Orphan programs / without entry point

CBTRN01C

(criterion: no CSD transaction, no JCL with `EXEC PGM=`, no incoming XCTL/CALL)

### Programs of the optional modules (outside the R0 perimeter)

CBPAUP0C, COBTUPDT, COPAUA0C, COPAUS0C, COPAUS1C, COPAUS2C, COTRTLIC, COTRTUPC, DBUNLDGS, PAUDBLOD, PAUDBUNL

## 6. Contracts and skeletons
- Minimal contracts: sections "Minimal contract per context" and "Messaging contract" above (generated).
- `cards` (most isolated context by R15): `contexts/cards/` - Java 21, Spring Boot 3.5.16, `mvn test`: 18 tests, 17 run OK, 1 skipped (PF-key/BMS stub).
- `messaging` (separate by R0b): `contexts/messaging/` - Spring JMS + Artemis + Narayana XA, `mvn test`: 9 tests OK with real Artemis 2.44.0 and PostgreSQL 17 (without Docker, and also with the unchanged `docker-compose.yml`, executed on 2026-11-28; with XA off the 2 rollback tests fail with 3 and 7 leftover rows); the XA test is a **target pattern**, it is not equivalent to the legacy (no UPDATE to tie to the PUT in app-vsam-mq).
- Note: `messaging` has the lowest `M_domain` metric (3) but is not eligible for R15 (it owns no data: it only reads ACCTDATA); it was built on explicit request as an exception to "a single skeleton".

## 7. How to repeat
Everything from the repository root; the upstream clone is only read.

**Tools**: Python >= 3.10 with PyYAML; `rg` (ripgrep); Java 21 + Maven 3.9 (skeletons); `cobc` GnuCOBOL 3.2.0 (`apt-get install gnucobol`); for the XA test: PostgreSQL 17 (`apt-get install postgresql`) and the Artemis 2.44.0 tarball, or Docker (`contexts/messaging/docker-compose.yml`).

```
# 1. clone (as of 2026-11-28; expected commit 59cc6c2f...)
git clone --depth 1 -b main https://github.com/aws-samples/aws-mainframe-modernization-carddemo upstream
git -C upstream rev-parse HEAD
# 2. full analysis (from tools/legacy-analysis)
python3 -m legacyscan all    --repo ../../upstream --config configs/carddemo.yaml --out OUT   # scan + partition + nondeterminism + test-groups
python3 -m legacyscan golden --repo ../../upstream --config configs/carddemo.yaml --out OUT   # GnuCOBOL fixture (CBACT02C)
#    run it twice and compare: diff -r OUT1 OUT2 (excluding the golden/work binaries); partition.json and deps.json are byte-identical to analysis/
# 3. another method/parameter: --param THETA_READ_SHARE=0.7 ; --set partition.messaging.enabled=false
# 4. skeletons
cd contexts/cards     && scripts/gen-golden.sh ../../upstream && mvn test
cd contexts/messaging && scripts/start-local-infra.sh && mvn test && scripts/stop-local-infra.sh
```

**Regexes and thresholds** (config `configs/carddemo.yaml`): `datasets.prefix='AWS.M2.CARDDEMO.'`, `canon_suffix_regex='(\.VSAM)?(\.(KSDS|ESDS|RRDS|AIX\.PATH|AIX|DATA|INDEX))?$'`, `partition.messaging.call_regex='^MQ(OPEN|CLOSE|GET|PUT|PUT1|CONN|CONNX|DISC|INQ|SET|CMIT|BACK)$'`, thresholds in section 3, non-determinism patterns in `nondeterminism.patterns` (N1..N8). **Output formats**: `tools/legacy-analysis/schemas/*.md`.

**Reproducibility (measured)**: two independent runs: `diff -r` (excluding the binaries in `golden/work`) = no difference, identical sha256 manifest (16 files); `partition.json` with messaging disabled = identical to the pre-refactor baseline. Intended differences with respect to the baseline: new context `messaging` (COACCT01, CODATE01; R0b), additional fields in `deps.json` (`mq_facts`, `layouts`, `sql_stmts`, `scheduler_jobs`, `config_name`, `scope_modules`), module name of the CSDs (id from the config instead of the folder name), key `.GITKEEP` no longer counted as a copybook, `test-groups.json` (`controlm_jobs`->`scheduler_jobs`, `entry` without a transaction code), `nondeterminism.raw.tsv` with repo-relative paths (prefix `app/`).
Note on the English version of this repository: the tools' messages and report headings were translated; `deps.json` and `partition.json` stay byte-identical (sha256 `2ae1832e…` and `54b42fa6…`); `test-groups.json` and `nondeterminism.json`/`.raw.tsv` changed only in two translated strings (the category names `N5-timestamp-field`, `N7-key-ordering` and the `why_critical` text).

## 8. Open points
1. **Owner of CARDXREF (xref)/CXACAIX**: decided by vote (R6), not by write; alternatives: `cards` or shared reference data.
2. **TRXFL**: entity without an owner (derived from the sort job of CREASTMT, no program writes it in COBOL).
3. **CBTRN01C**: orphan, assigned by R8x to `statements-consumers`; declared function equal to CBTRN02C (to be confirmed).
4. **Sensitivity of the thresholds**: `THETA_READ_SHARE=0.7` moves CBSTM03A/B and COACTVWC; `W_REWRITE>=3` moves COBIL00C (and 4 others) to `accounts`; `NAV_MIN_FANOUT` moves CORPT00C/COADM01C/COMEN01C.
5. **Divergence with the partitioner of `tools/bc-method/`** (document `docs/bounded-context-method.md`, point P1): on 31 base programs they agree on 26 (with a manual mapping of the labels); **CBACT03C, CBACT04C, CBSTM03A, CBSTM03B, CBTRN02C** differ: bc-method puts them in `CTX-BATCH` (R10: batch that writes or touches several groups), legacyscan assigns them to the data owner (CBACT04C, CBSTM03A/B -> accounts; CBTRN02C, CBACT03C -> transactions). It is a project choice (batch as a context vs batch follows the owner), not an extraction error; **the rules were NOT changed to force agreement**. Other choices also diverge without changing the assignment of the 31: xref `CARDXREF` = read-only `KERNEL-REFDATA` (bc-method) against vote -> transactions (legacyscan); the R1..R15 numberings of the two methods do not coincide. How to reconcile: `tools/legacy-analysis/README.md`, section "Reconciling with bc-method". This is open decision D1 (`docs/open-decisions.md`).
6. **"Batch/report" is not a context**: by rule batch programs follow the data owner (CBTRN03C in `transactions`, CBACT04C in `accounts`); a partition by function is an unexplored alternative.
7. **COCRDSEC/CDV1**: transaction defined in the CSD without a source in `app/cbl`.
8. **COPAUA0C** (authorization module): the only other MQ user; GET/PUT1 without syncpoint, reply before the IMS write, no backout queue; outside the perimeter.
9. **MQ queues**: name of the input queue not in the repo (trigger/`MQTM-QNAME`); README (`CARDDEMO.REQUEST.QUEUE`, `CARDREQ/CARDRES`, format `ACCT`+`REQUEST-ID`) inconsistent with the code (`CARD.DEMO.*`, `INQA`+`WS-KEY`).
10. **XA test = target pattern**: in `app-vsam-mq` there is no UPDATE to tie to the PUT; equivalence with the legacy is not claimed. XA vs transactional outbox + idempotent consumer: open decision D2 (pros/cons in `contexts/messaging/SKELETON.md`).
11. **CICS characterization** (PF keys, BMS maps) only as a stub: GnuCOBOL does not run EXEC CICS; an emulator or 3270 captures are needed.
12. **Golden fixtures**: only one produced in this analysis (CBACT02C, read-only batch; the bc-method document declares other goldens for CBTRN02C/CBACT04C, reproduced in the method work); batch with writes and CICS programs not covered. The indexed input is loaded by a generated loader (`loader_CARDFILE.cbl`): the GnuCOBOL indexed file format (BDB) is not the VSAM one, but the DISPLAY output (which is the oracle) does not depend on it.
13. **Assembler and external services**: COBDATFT/MVSWAIT (asm), CEE3ABD/CEEDAYS not analysed; external calls remain in the graph.
14. **ddname -> DSN** for programs without JCL: inferred globally from all JCL.
15. **REST/event names**: derived from a template, not found in the code.
16. **Scheduler**: Control-M (`.controlm`) and CA7 (`CardDemo.ca7`): only Control-M parsed (INCOND/OUTCOND chains).
17. **messaging**: sign overpunch of `S9(10)V99` and codepage conversion not verified; `ErrorMessage` (MQ-ERR-DISPLAY) defined but not yet published on `CARD.DEMO.ERROR`; `MQMD-MSGID` cannot be set via JMS; `date-input` not configured (CODATE01 listener off).
18. **cards**: missing validations of COCRDUPC (alphabetic name, data-changed-before-update, lock), authorization by user type, real adapters for session/events.
