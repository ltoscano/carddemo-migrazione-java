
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
