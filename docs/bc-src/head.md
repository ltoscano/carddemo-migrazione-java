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

