# Open decisions of the CardDemo migration

English translation of the self-contained decision document produced by the analysis workstream (Italian source). Every decision has a description with `file:line` evidence, options with pros and cons, the choice, the full reasoning (criteria, discarded options, assumptions, thresholds, risks, review criterion) and the impact on the issues.

- **Time zone:** Europe/Rome (CET, UTC+1).
- **Drafting:** started 2026-11-28 12:18:12 CET; extended to 7 blocking decisions at 12:23:03; extended to all 18 open points plus Angular at 12:27:48; finished 12:33:57 CET (see the colophon at the end).
- **Constraints respected:** no issue/PR/push at the time of writing; the original method document, the tracking file, the upstream clone, `partition.json` and the official outputs of `run.sh` were not modified.
- **Upstream clone:** commit `59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e` (2025-10-16). Paths `app/...` are relative to that commit.
- **Reference hashes (sha256), verified in the analysis session:**
  - `partition.json` (official, `run.sh`): `54b42fa669bbccc1c49a14fd2512dc87a91c28360e19d9303a4a2971ef70cb47`
  - `deps.json`: `2ae1832e0fb86ebc6bd44deaccf61e76027ec347ba6ad1761812f17b8348f946`
  - `bc-method/out/contexts.json`: `f7c16d2fd7ee1b04b8ea36f67f3d7973806ead003ba56100654e4949f5fdfdd1`
  - golden CBACT02C `expected.stdout`: `49fee7f32ca60ee73a9a518f5db3422e94c2553256b09423b3fd60e48cab15dd`
  - `MANIFEST.sha256` of the bc-method goldens (POSTTRAN/INTCALC/READCARD, two identical runs): `e6fa6207a04b3d40c5ac489d5a988be4e2f4ffdbd06f4315e97bf1d3eaf5600c`

What was executed and what is only proposed is declared in each decision. No number was invented: every figure has a source (analysed file, Surefire report, `date`, mtime, or cited document).

**Repository note.** In this repository the official `analysis/partition.json` is unchanged; the decisions below that change the partition (D1/R16, D6) are recorded as decided but are **not applied** to `partition.json` until an explicit, numbered recalculation run is made. Issue bodies carry the relevant decisions in their "Open decisions" section. Paths such as `/workspace/...` in the translated text refer to the analysis workstream's machine and are kept as written for traceability. Names such as `messaging/06` in the impact sections refer to the issue numbering of an earlier draft; use `issues-index.json` for the current numbering.

Map: **Dn** is the stable identifier of this document; **Point N** is the number in section 8 of `docs/bounded-contexts.md`.

## Index

| ID | Point §8 | Status | Choice (one line) |
|---|---|---|---|
| **D1** | 5 (and 6) | decided | Tie-break **R16** (threshold `N_write_owners >= 2`, batch only): of the 5 divergent programs only **CBTRN02C** moves to `cross-context-writers`; the other 4 stay with the data owner. The official `partition.json` was **not** rewritten. |
| **D2** | 10 | decided | **Hybrid:** local JMS for COACCT01/CODATE01 (no UPDATE to bind to the PUT); **outbox** as default for write+publish flows (COPAUA0C); XA is a **proven** target pattern (H2, local PG, and Docker Compose 12:25-12:26) but **not** the delivery standard. |
| **D3** | 9 | decided | The input queue name is **not in the code**; it is configurable. Provisional default `CARDDEMO.REQUEST.QUEUE` (README only), declared inconsistent with the code. No "true" name is invented. |
| **D4** | 12 | decided | Version the goldens **already produced** by `bc-method` for POSTTRAN (CBTRN02C) and INTCALC (CBACT04C), hashes verified; CREASTMT and the other batch programs remain to be generated. |
| **D5** | 11 | decided | Parity rewrite: **Java REST backend + Angular frontend**. 3270/BMS characterization still without oracle (stub). Discarded: staying on CICS, thin 3270, Vaadin, React as default. |
| **D6** | 1 | decided | **CARDXREF** (and the CXACAIX path) is a **shared read-only reference** (`XrefLookup`), not owned by `transactions`. The official `partition.json` keeps R6 until recomputed in an explicit run. |
| **D7** | 17 (signs and code page) | decided | `S9(10)V99` DISPLAY amounts use **trailing EBCDIC overpunch** (verified on `acctdata.txt` and with GnuCOBOL `-fsign=EBCDIC`). The Java format `%012d` is **not** equivalent. CCSID is absent from the repo: configurable. |
| **D8** | 2 | decided | **TRXFL** stays a derived entity **without owner**; it is not merged with TRANSACT (the JCL step is a sorted copy). |
| **D9** | 3 | decided | **CBTRN01C** stays in `statements-consumers` (R8x). Its header is identical to CBTRN02C, but the program is **read-only** (all OPENs are INPUT). |
| **D10** | 4 | decided | Keep the defaults (`THETA_READ_SHARE=0.60`, `W_REWRITE=1`, `NAV_MIN_FANOUT=5`). Sensitivity is documented; thresholds are not changed to force agreement. |
| **D11** | 6 | decided | "Batch/report" is **not a context** by itself (consistent with D1/R16b-c). Jobs stay processes of the owning contexts, except R16a. |
| **D12** | 7 | decided | **COCRDSEC/CDV1** out of scope until the source appears. Behaviour is not invented. |
| **D13** | 8 | decided | **COPAUA0C** stays out of scope (R0). The D2/D3 patterns apply when the authorization module is ported. |
| **D14** | 13 | decided | Assembler and CEE*: **do not translate** the assembler; replace in the kernel with Java equivalents (date, wait, abend -> exception). |
| **D15** | 14 | decided | The global ddname->DSN inference is a **documented hypothesis**. If two JCLs give different DSNs for the same ddname, the ambiguity is reported, not guessed. |
| **D16** | 15 | decided | REST/event names stay **derived from a template**, stable per context. They change only with an explicit contract revision. |
| **D17** | 16 | decided | Operational scheduler source = **Control-M** (already parsed). CA7 is compared in an issue; not used until there is a diff. |
| **D18** | 18 | decided | In `cards`, the validations and authorization of COCRDUPC/COCOM01Y must be ported **before go-live**; session/event adapters remain stubs only in the skeleton. |
| **D7b-d** | 17 (rest of messaging) | decided | `CARD.DEMO.ERROR` must be implemented; `MQMD-MSGID` is not reproducible in standard JMS (the correlation id is preserved); the CODATE01 listener stays off until `date-input` is configured (D3). |

---

<a id="d1"></a>

## D1 — Five batch programs on which the two partitioners disagree (point 5; links point 6)

### 1. Problem and evidence

Of 31 programs of the base module, `legacyscan partition` and `bc-method/partition.py` agree on **26**, with a manual mapping of the labels (script `compare-bc-method.py`). They differ on **five**, all batch, all placed by bc-method in `CTX-BATCH` (rule R10: *a batch that writes, or touches >= 2 groups, or touches no group*):

| Program | loc | JCL job | legacyscan | bc-method | Why they differ (causes are **not homogeneous**) |
|---|---|---|---|---|---|
| CBACT03C | 145 | READXREF | `transactions` (R8) | CTX-BATCH | Reads only CARDXREF (`app/cbl/CBACT03C.cbl:93`). In legacyscan CARDXREF belongs to `transactions` by R6 vote (3-2-1, see D6), share 1.0. In bc-method CARDXREF is `KERNEL-REFDATA`, hence "no group" -> R10. |
| CBACT04C | 599 | INTCALC | `accounts` (R5) | CTX-BATCH | Only VSAM writer: `REWRITE ACCTDATA` `app/cbl/CBACT04C.cbl:356`. bc-method sends **every batch that writes** to CTX-BATCH, even with a single group. It also writes a sequential file `TRANSACT` that is **not** the VSAM TRANSACT: `DSN=AWS.M2.CARDDEMO.SYSTRAN(+1)` (`app/jcl/INTCALC.jcl:37-46`, `ORGANIZATION IS SEQUENTIAL` in `CBACT04C.cbl:53-56`). Both partitioners do **not** count this write as TRANSACT. |
| CBSTM03A | 784 | CREASTMT | `accounts` (R8), share 0.667 | CTX-BATCH | VSAM read-only, via the callee. Share `{'ACCTDATA': 0.667, 'TRANSACT': 0.333}` >= 0.60. 13 `CALL 'CBSTM03B'` (not 5): `CBSTM03A.CBL:351,377,401,734,746,769,787,805,835,860,877,893,909` (counted with `rg -c`). The bc-method document lists 5: an underestimate, verified. |
| CBSTM03B | 162 | (none; callee) | `accounts` (R12) | CTX-BATCH (R1b: follows the caller) | Same context as the caller in **both** methods; the divergence is only that of CBSTM03A. Accesses: ACCTDATA, CARDXREF, CUSTDATA and `TRNXFILE` -> DSN `AWS.M2.CARDDEMO.TRXFL.VSAM.KSDS` (`CREASTMT.JCL:83`), a sorted copy of TRANSACT (`CREASTMT.JCL:42-45`). legacyscan maps it to **TRXFL** (no owner, D8); bc-method attributes it to **TRANSACT** and thus counts two groups (`CTX-ACCTDATA`, `CTX-TRANSACT`). Part of the divergence is entity **mapping**, not only philosophy. |
| CBTRN02C | 672 | POSTTRAN | `transactions` (R5) | CTX-BATCH | Weighted R5 score: `TRANSACT=7`, `ACCTDATA=1`. The 7 is `WRITE TRANSACT` `:564` (weight 3) + `WRITE TCATBALF` `:510` (weight 3, TCATBALF absorbed into TRANSACT by R4) + `REWRITE TCATBALF` `:528` (weight 1). Also `REWRITE ACCTDATA` `:554` (weight 1) — a **write in a second context**. Job `app/jcl/POSTTRAN.jcl:23`. |

CARDXREF, related note (developed in D6): no writer; 11 readers; R6 vote `{"ACCTDATA": 2, "EXPORT": 1, "TRANSACT": 3}` (R5 voters: CBACT04C and COACTUPC; CBEXPORT; CBTRN02C, COBIL00C, COTRN02C). bc-method: `KERNEL-REFDATA`.

bc-method's `CTX-BATCH` has **8** programs, loc **3614**, and exceeds threshold S4: **20** cross data edges (3 `DATA-W` + 17 `DATA-R`) > 15. With the legacyscan partition, in+out data edges (counted from `partition.json` `cross_edges`) are at most **14** (`accounts`) and **13** (`transactions`), both <= 15. Criterion V2 of the method (*if a split lowers the maximum below 15, prefer it*) is satisfied by the per-owner partition, not by `CTX-BATCH`.

The two `partition.py` do **not import each other**. How to reconcile them is in `tools/legacy-analysis/README.md`. Tabular detail: `divergence-bc-method.md` of the analysis workstream.

### 2. Options

**(a) Keep the result of a single partitioner.**
- Pro (legacyscan): already the official output of this work; better `M_domain` and S4; the 26 agreements stay; reproducible with `run.sh`.
- Con (legacyscan): leaves CBTRN02C in `transactions` while it **also writes ACCTDATA** (`:554`), i.e. an ownership violation that bc-method wanted to isolate in a batch context.
- Pro (bc-method): one bucket for the daily/monthly cycle; avoids a multi-writer job fusing two aggregates.
- Con (bc-method): `CTX-BATCH` is an aggregator above threshold S4 (20>15); it also swallows export/import and CBTRN01C, which legacyscan has already separated with agreement on the mapping; the five divergences **do not share the same cause** (D6, TRXFL mapping, "every batch that writes", write on two owners).

**(b) Manual review of the five.**
- Pro: can treat different causes case by case.
- Con: not repeatable by another AI without the same judgement; violates the replicability constraint of this work.

**(c) Explicit deterministic tie-break rule (R16), applied in an artefact **separate** from `run.sh`.**
- Pro: replicable; does not force agreement with the single bucket; intervenes only where there is a real write on two owners.
- Con: introduces a new label (`cross-context-writers`) absent from both official outputs; must be communicated as a **proposal executed on a side file**, not as a new truth of `partition.json`.

### 3. Choice

**(c) Rule R16**, executed with `apply-r16.py` -> `r16-esito.json` / `r16-esito.md`. `partition.json` **unchanged** (`cmp` identical to `run-1/partition.json`).

Definitions (after R0-R15, without reassigning entity owners):
- A program is **batch** if no CSD `DEFINE TRANSACTION` points to it.
- `N_write_owners(P)` = number of domain (non-shell) owner contexts of the entities on which P does WRITE/REWRITE/DELETE, after R4/R6 (TCATBALF counts as `transactions`). R12 callees merge their accesses into the caller.
- `N_read_owners(P)` = analogous for reads; entities without owner (TRXFL) and shells do not increase the count.
- **R16a.** If batch and `N_write_owners >= 2` -> context `cross-context-writers`.
- **R16b.** If batch and `N_write_owners = 1` -> confirm the R5 assignment (follows the single written owner).
- **R16c.** If `N_write_owners = 0` -> confirm R8/R8x/R12. theta stays 0.60 (D10).
- **R16d.** R16 does **not** reassign CARDXREF (that is D6).

Executed outcome (2026-11-28 12:22 and, after the "batch only" correction, 12:25 CET):

| Program | N_write_owners | N_read_owners | R16 | After |
|---|---|---|---|---|
| CBACT03C | 0 | 1 (CARDXREF->transactions) | R16c | transactions (unchanged) |
| CBACT04C | 1 (ACCTDATA) | 2 | R16b | accounts (unchanged) |
| CBSTM03A/B | 0 | 2 (accounts + transactions; TRXFL does not count) | R16c | accounts (unchanged) |
| CBTRN02C | 2 (ACCTDATA + TRANSACT/TCATBALF) | 2 | R16a | **cross-context-writers** |

The only program moved: **CBTRN02C**. COBIL00C also has `N_write_owners=2` (`REWRITE ACCTDATA` `:379`, `WRITE TRANSACT` `:512`) but it is the CICS transaction **CB00**: R16, restricted to batch, does **not** move it (it stays `transactions`, with a DATA-W contract towards accounts, already in `partition-report.md`).

### 4. Full reasoning

Criteria, in order: (1) replicability; (2) do not force agreement between two different philosophies; (3) isolate ownership violations on writes, not mere readers; (4) do not worsen S4 by building an aggregator; (5) do not touch the official outputs of `run.sh` in this session.

**(a) was discarded** because "keep bc-method" recreates a context above threshold and mixes four causes in one bucket; "keep legacyscan as is" leaves CBTRN02C as owner of TRANSACT and hidden writer of ACCTDATA, exactly the case bc-method wanted not to fuse contexts. **(b) was discarded** because it is not deterministic. **R16a-c** distinguish the causes: CBACT03C depends on D6, CBSTM03A/B also on the TRXFL mapping (D8) and on theta (D10), CBACT04C is a legitimate single-writer batch of accounts, CBTRN02C is the only one of the five that writes two aggregates.

Assumptions: the R5 weights (`W_WRITE=3`, `W_REWRITE=1`) stay those of D10; TCATBALF stays absorbed into TRANSACT; "batch" = absence of a CSD transaction (no job without CSD is online). Risk: a future CICS program that writes two aggregates is not covered by R16 (this is the COBIL00C case: handled with a contract, not a new context). Another risk: `cross-context-writers` is a working label, not a domain bounded context to grow.

**Review criterion:** R16 is reviewed if (i) D6 moves CARDXREF (then recompute CBACT03C: it would have no domain owner and go to R11/consumers, not transactions); (ii) TRXFL is decided to be treated as TRANSACT (discouraged, D8); (iii) a domain expert demands that every writing batch live in a "cycle" context — then it is done with a new numbered rule and a dedicated run, not by silently changing `partition.json`.

### 5. Impact on the issues

- An issue for context `cross-context-writers` / job POSTTRAN is created (or relabelled): port CBTRN02C as an orchestrator that calls the internal APIs of `accounts` (REWRITE balance, `:554`) and `transactions` (WRITE TRANSACT / TCATBALF). Labels: `context:cross-context-writers`, `kind:program`, `decision:D1`. Depends on the `DebitAccount`/`PostTransaction` contracts and on the POSTTRAN goldens (D4).
- The `transactions` issues must **no longer** assume that CBTRN02C is an internal program of the context for the writes on ACCTDATA.
- COBIL00C stays in `transactions` with the acceptance criterion: the REWRITE on ACCTDATA goes through the contract, not through direct table access.
- Executable acceptance (POSTTRAN): compare stdout, rc=`RETURN-CODE=4`, masked TRANSACT (262 rows), after-files, with the D4 goldens (`sha256sum -c MANIFEST.sha256`; `legacyscan characterize` / bc-method `mask.py`). Command and hashes: see D4.
- Cite: `partition.json` (hash above), `r16-esito.json`, `divergence-bc-method.md`, `cross_edges`, rules R5/R8/R12/R16, D6 and D8.

---

<a id="d2"></a>

## D2 — XA versus transactional outbox versus hybrid (point 10)

### 1. Problem and evidence

In `app-vsam-mq` **there is no UPDATE to bind to the PUT**. COACCT01 and CODATE01 do GET and PUT under SYNCPOINT: `MQGMO-SYNCPOINT` / `MQPMO-SYNCPOINT` and `EXEC CICS SYNCPOINT` (`app/app-vsam-mq/cbl/COACCT01.cbl:347,475-479,326-329`; `CODATE01.cbl:296,379,275-276`). Only COACCT01 reads ACCTDAT (`EXEC CICS READ` `:396`); CODATE01 defines `LIT-ACCTFILENAME VALUE 'ACCTDAT '` (`:115-116`) but does not use it (only occurrence in the file). The test "GET + INSERT + PUT atomic" is a **target pattern**, not an equivalence with the legacy. This must be stated in every issue and in the README (already written in `contexts/messaging/README.md`).

The legacy case that *would need* write+reply atomicity is **COPAUA0C** (out of scope, D13), inconsistencies INC-MQ-02 and INC-MQ-03 (`docs/inconsistencies.md`):

- INC-MQ-02 (High): `PERFORM 7100-SEND-RESPONSE` in `app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:461` **precedes** `PERFORM 8000-WRITE-AUTH-TO-DB` in `:464`; PUT1 with `MQPMO-NO-SYNCPOINT` `:753`; `EXEC CICS SYNCPOINT` in `:334-336` commits only IMS. Risk: "approved" reply without a persisted authorization.
- INC-MQ-03 (High): GET with `MQGMO-NO-SYNCPOINT` `:389`; on critical error (`:501-504`, `PERFORM 9990-END-ROUTINE` in `:1009`) it goes to `9990-END-ROUTINE` (`:1016`) and `EXEC CICS RETURN` (`:1021`) with no reply and no rollback: the request is consumed and lost.

INC-MQ-02 already proposes two ways: **A (preferred there) outbox**; **B XA/JTA**. The method document, rule Q4 (§7.6), in the absence of conditions 1-5 (broker/DB without XA, >2 resources, several processes, Narayana log not guaranteed, load > 200 msg/s not measured) would choose XA for COPAUA0C *if* `max_prepared_transactions > 0`, otherwise outbox, and declares open the verification of conditions 1 and 5 on the real target.

**XA proofs executed (all on the target pattern, not on COPAUA0C):**

1. **PoC** (`bc-method/mq-poc`): Spring Boot **3.4.1**, Java 21, `dev.snowdrop:narayana-spring-boot-starter:3.4.0` -> `narayana-jta 7.2.1.Final`, **embedded** Artemis (`artemis-jakarta-server`, managed version **2.37.0**), **H2 2.3.232**. Test `poc.XaTest`: `@Transactional` does an INSERT and `convertAndSend("CARD.DEMO.REPLY.ACCT")`; exception after both. Surefire: `Tests run: 1, Failures: 0, Errors: 0, Time elapsed: 2.688 s`. **Declared limit:** H2 + embedded broker, crash recovery not proven.

2. **Messaging module, local infrastructure without Docker** (analysis session, ~12:07-12:08 CET): PostgreSQL **17.12** (apt, `Debian 17.12-0+deb13u1`) on `127.0.0.1:5433` with `max_prepared_transactions=20`, Artemis **2.44.0** (Apache tarball). `mvn test`: **9 tests, 0 failures** (6 `ContractTest` + 3 `XaAtomicityTargetPatternTest`). Negative control `-Dmessaging.xa.enabled=false`: **2 expected failures** on the two rollback tests (the commit test still passes). Narayana: the module is on Boot **3.5.16**; `dev.snowdrop:narayana-spring-boot-starter:3.5.0` (the starter parent pins `narayana.version=7.2.2.Final` and `spring-boot.version=3.5.5`). Spring Boot 3 removed support for Atomikos (Migration Guide 3.0); Atomikos has its own starter, not tried.

3. **Docker Compose, executed and verified.** First Docker installation on the box: start 12:17:03, daemon ready 12:18:13, `hello-world` 12:18:22. Automatic repetition `./run-xa-check.sh` on **2026-11-28 12:25:51-12:26:18 CET**: images `postgres@sha256:97fb53376be3e4fb1a8a61421daa69dcc3bf2fa39bda3259f5245f9a455af1a9` (server **17.12 (Debian 17.12-1.pgdg13+1)**, `max_prepared_transactions=20`) and `apache/activemq-artemis@sha256:0305c26f19eda00c0506d0953cfe265600a72ac1b17f7934412120c01a595cff` (2.44.0). `mvn test` with XA on: **9 tests, 0 failures, BUILD SUCCESS, 8.596 s**. XA off: **3 tests, 2 failures** on the rollbacks `rollbackAfterDbWrite...` and `rollbackAfterSend...`, commit passed. `verify-surefire.py` on `last-run/`: **OK** for `xa-on` and `xa-off` (exit 0). Compose then brought down; local infrastructure restored. (In this repository, `contexts/messaging/docker-compose.yml` was executed unchanged on 2026-11-28 12:18-12:20 with the same result; `acceptance/xa/` carries the pinned-digest compose.)

**Not executed:** XA recovery after a kill between prepare and commit; outbox (not implemented); Atomikos; test on a cloud managed broker.

### 2. Options

**(a) XA/JTA (Narayana) as standard.** Pro: semantics close to CICS SYNCPOINT; proven three times, including real PostgreSQL and Compose; the negative control shows the test distinguishes XA from non-XA. Con: crash recovery not proven; `max_prepared_transactions` is 0 by default on many managed PostgreSQL (condition Q4.1); needs a persistent Narayana log and a unique `node-identifier` (Q4.4); 2PC operations (in-doubt, throughput); cloud brokers often lack XA; for vsam-mq it is **oversized** (no second resource).

**(b) Outbox + idempotent consumer as standard.** Pro: a single local DB transaction; portable; it is option A already preferred by INC-MQ-02; at-least-once with a natural key (`PA-RQ-TRANSACTION-ID` / message id). Con: not implemented here; publication delay, relay and idempotency needed; not the SYNCPOINT semantics; publisher and table to be designed.

**(c) Hybrid, distinct per flow class.** Pro: does not apply 2PC where not needed; reserves the outbox for the write+publish case (COPAUA0C and the target pattern); keeps XA as an **already demonstrated** alternative, to be used only after recovery tests and on a broker that supports XA. Con: two patterns to document; risk that teams pick one "by feel" if the application rules are not sharp.

### 3. Choice

**(c) Hybrid**, with mandatory application rules:

1. **COACCT01 / CODATE01:** **local JMS** transaction (transacted session: GET+PUT). Neither XA nor outbox: there is no UPDATE.
2. **DB write + publish flows** (COPAUA0C and every target equivalent): **transactional outbox + idempotent consumer** as the default architecture.
3. **XA/Narayana:** documented and proven alternative (three environments), **not** the delivery standard until crash recovery is proven and a broker/DB with XA is chosen in production. The XA tests stay in CI as characterization of the 2PC pattern and as negative control.

### 4. Full reasoning

Criteria: (1) do not pass off a target pattern as a legacy equivalence; (2) apply the simplest mechanism that gives the *necessary* atomicity; (3) do not depend on 2PC in environments where condition Q4.1 may become true (managed PG with `max_prepared_transactions=0`); (4) keep the proofs already made as an asset, do not throw them away.

**(a) as default** is discarded because the vsam-mq case has no second resource, recovery was not proven, and INC-MQ-02 already preferred the outbox for the case that matters (authorization). Q4 of the method document, applied literally with local PG (`max_prepared_transactions=20`), would give XA for COPAUA0C: we **deliberately depart from it**, because conditions 1 and 5 "on the real target" are still open (text of §7.6 itself) and because an outbox default stays valid even when the production target offers no XA. **(b) as the only standard** is discarded because imposing an outbox on COACCT01 (GET+PUT without DB) adds useless parts, and because the XA proofs exist and must remain a measured plan B, not a memory.

Assumptions: the authorization module will be ported later (D13); the idempotency key for COPAUA0C is `PA-RQ-TRANSACTION-ID` (INC-MQ-02), to be confirmed on the copybook when the issue is opened. Risks: a badly built outbox loses or duplicates replies; an XA in production without a recovery test leaves in-doubt transactions. **Review criterion:** XA is adopted as default for a flow only if (i) recovery after a kill between prepare and commit is demonstrated on that broker/DB, (ii) the target has XA and `max_prepared_transactions>0` that cannot be removed, (iii) the volume is low and within one process. The outbox is abandoned on a flow only in the face of those three points, not by preference.

### 5. Impact on the issues

- The messaging XA/contract issue: update the decision to **hybrid** as above; the XA test stays, explicitly as "target pattern". Executable acceptance already available: `acceptance/xa/run-xa.sh` and/or `mvn test` + negative control. Cite `xa-expectations.json`, the image digests and the compose file.

- New issue (when authorization is ported): implement the outbox for COPAUA0C, the INC-MQ-02 test `AuthReplyAfterCommitIT` (fault on the second INSERT -> no "approved" reply, DB unchanged) and `PoisonOnReadErrorIT` of INC-MQ-03. Depends on D13, D3, D7.
- No `messaging` issue may require XA to "replicate the legacy" of COACCT01.
- Required reading: `docs/inconsistencies.md` INC-MQ-01/02/03, `docs/mq-analysis.md`, messaging README, method document §7.5-7.6, this D2.

---

<a id="d5"></a>

## D5 — CICS screens: characterization and parity rewrite in Java + Angular (point 11)

### 1. Problem and evidence

GnuCOBOL does **not execute** `EXEC CICS` nor BMS maps. The stub `PfKeyAndBmsCharacterizationStubTest` in the `cards` skeleton is `@Disabled` (1 skipped test, `BUILD SUCCESS` verified). The keys and maps are however in the code and must be ported to a new UI with parity of observable behaviour.

Evidence on PF keys and maps, example context `cards` (the other online contexts have the same pattern):
- Page of 7 rows: `WS-MAX-SCREEN-LINES VALUE 7` `COCRDLIC.cbl:177-178`.
- Key map: `PERFORM YYYY-STORE-PFKEY` `:349-350`, copybook `CSSTRPFY` included in `:1416`; `EIBAID` / `DFHPF1-24` in `app/cpy/CSSTRPFY.cpy:30-77` (PF13-24 remapped to PF1-12 in `:54-77`). `COPY DFHAID` in `COCRDLIC.cbl:268`.
- Use: PF3 exit `:372,384,458`; PF8 page forward `:374,410,486,905,910`; PF7 page back `:373,439,444,501,901`.
- BMS maps: `COCRDLI`, `COCRDSL`, `COCRDUP` (`deps.json` / `app/bms/`). Field inventory: `analysis/bms_fields.tsv` (441 fields in 17 maps, 0 not found in the symbolic map, per method document §10.2).
- CSD transactions: CCLI/CCDL/CCUP -> COCRDLIC/COCRDSLC/COCRDUPC.

The "3270 pixel" characterization is an open point; the **choice of UI platform** no longer is (explicit request of Lorenzo, motivated below).

### 2. Options

**(a) Stay on CICS / 3270 screens** (emulator or region). Pro: maximum fidelity, no redesign. Con: not a modernization; runtime and skills constraint; the Java backend would be squeezed onto a 3270 adapter.

**(b) Thin 3270 client to Java APIs** (same look, data from REST). Pro: strong visual parity; captures can be reused. Con: UX and accessibility frozen at 3270; double stack to maintain; poorly suited to a new product.

**(c) Server-side Java UI (Vaadin or similar).** Pro: a single language, enterprise forms. Con: strong coupling with the backend; narrower component ecosystem and JS/TS skills; harder to let a front-end team and the bounded contexts work in parallel.

**(d) React + Java REST.** Pro: huge ecosystem, often lighter bundles, gentler curve for many developers. Con: more choices to fix (state, form library, structure); fewer "batteries included" for enterprise forms than Angular; not the preference expressed for this work.

**(e) Angular + Java REST backend (parity of use cases, not of 3270 pixels).** Pro: suited to enterprise UI (tables, forms, validation); reusable components (one BMS field -> one component); declarative data binding (form <-> REST DTO, close to the field-map link); TypeScript and modules that can be aligned with the bounded contexts; clean detachment from the backend (contracts D16). Con: learning curve if the team does not know it; framework weight (bundle, ceremony, release cadence); does not reproduce the 3270 look.

### 3. Choice

**(e) Java 21 / Spring Boot REST backend + Angular frontend**, with **functional** parity (same fields, same key/validation rules, same 7-row pagination on COCRDLIC, same transaction codes translated into routes). CICS is not kept as the target UI. The 3270 characterization stays a stub until there is an oracle (emulator or captures); the UI acceptance tests use the field contracts (`bms_fields.tsv` + DTO) and the API tests, not a framebuffer comparison.

### 4. Full reasoning

Criteria: (1) leave 3270 as the user interface of the new system; (2) separate the bounded contexts (REST) from presentation; (3) have a framework suited to enterprise forms and tables, with components and declarative binding that reduce field invention; (4) do not block UI development waiting for a 3270 oracle that does not exist today.

(a) is discarded because it contradicts the migration goal. (b) because it keeps the UX debt. (c) because it ties presentation too much to the Java module and complicates parallel work on the per-context issues. (d) is discarded as default: it is a legitimate choice, but for this work **one** framework is fixed, and Angular covers better, with tighter conventions, the type of screens (paginated list, detail, update with COBOL validations). The cons (curve, weight) are accepted: mitigated with one Angular application per context or a monorepo with one module per context, and with shared components in the UI kernel, without multiplying styles.

Assumptions: the Angular skill level of the team was not measured (not invented: if it were zero, the curve is a real risk and the decision is revisited). Risk: "parity" misread as a visual clone of 3270; every issue must state that parity is on **behaviour and fields**, not on 3270 attributes. **Review criterion:** the framework is changed only with an explicit decision (same level as this D5), not issue by issue. A 3270 oracle is added only if a reproducible emulator becomes available; then additional characterization tests arise, without upsetting the API.

### 5. Impact on the issues

- UI bootstrap issue (one for the online contexts, or one `kernel-ui`): Angular scaffolding, minimal design system, binding to DTOs. Labels: `kind:ui`, decision D5 (see ADR-0001).
- Online program issues (e.g. the COCRDLIC port) have two acceptances: API (already planned) and Angular screen (equivalent fields and PF keys: PF7/PF8/PF3, page of 7). They depend on D16 (names) and on `bms_fields.tsv`.
- A "CICS oracle" issue stays open, low priority, without blocking the previous ones. Cite the Java stub and point 11.
- Out of scope for every UI issue: reimplementing BMS or a 3270 gateway, except by a new decision.

---

<a id="d3"></a>

## D3 — MQ input queue name absent from the repo (point 9)

### 1. Problem and evidence

COACCT01 and CODATE01 have no constant for the input queue: `EXEC CICS RETRIEVE` and `MOVE MQTM-QNAME TO INPUT-QUEUE-NAME` (`app/app-vsam-mq/cbl/COACCT01.cbl:191-197`, `CODATE01.cbl:140,146`; MQ report and `partition-report.md`, section "Messaging contract"). Replies and errors do, and they are code constants: `CARD.DEMO.REPLY.ACCT` (`COACCT01.cbl:198`), `CARD.DEMO.REPLY.DATE` (`CODATE01.cbl:147`), `CARD.DEMO.ERROR` (`COACCT01.cbl:294`, `CODATE01.cbl:243`).

The module README (`app/app-vsam-mq/README.md:53-54,70-72`) defines `CARDDEMO.REQUEST.QUEUE` / `CARDDEMO.RESPONSE.QUEUE` and CICS resources `CARDREQ`/`CARDRES`. **They do not appear in the programs.** The format declared in the README (`ACCT` + `REQUEST-ID`) differs from the real layout `REQUEST-MSG-COPY` (`WS-FUNC X(04)` + `WS-KEY 9(11)` + filler, `COACCT01.cbl:109-112`; `INQA` in `:393`). README `:116-118`. Source: also `docs/mq-analysis.md` §6 and `docs/inconsistencies.md`. There are no `.mqsc` files nor `DEFINE QLOCAL` in the repo.

### 2. Options

**(a)** Adopt the README names as truth. Pro: a default exists. Con: contradicts the code on replies (`CARD.DEMO.*` vs `CARDDEMO.RESPONSE.QUEUE`) and on format; risk of integrating the wrong queue.

**(b)** Leave the input name mandatory in configuration, **without default**. Pro: nobody is under an illusion. Con: the skeleton and local tests do not start without a value; the current listener default would be removed.

**(c)** **Configurable** name, documented provisional default `CARDDEMO.REQUEST.QUEUE` (the only input string in the repo, even if only in the README), and an explicit statement that reply/error names remain those of the **code**. CODATE01 listener off until `messaging.queues.date-input` is set (the README does not distinguish a second input queue).

### 3-4. Choice and reasoning

**(c).** Criterion: the code wins over the README when the two diverge; where the code is silent, configure and label the default as **provisional**. (a) is discarded because it would mix `CARDDEMO.RESPONSE.QUEUE` with `CARD.DEMO.REPLY.*`. (b) is discarded because the XA tests already use the skeleton default (`application.yml`); removing it without a real name blocks CI. Assumption: in an IBM installation the trigger queue can have any name (`MQTM-QNAME`). Risk: integrating against a test broker with the README name and discovering a different name in production — mitigated by making the name visible in config and logs. **Revision:** the default is replaced only when real MQ definitions arrive (mqsc, CSD MQQUEUE, or a documented environment).

### 5. Impact on the issues

- `messaging` config issue (and README): document the three code names + the provisional input default; acceptance: a startup test fails clearly if the queue does not exist; CODATE01 does not subscribe without `date-input`. Cite `docs/mq-analysis.md`, `app/app-vsam-mq/cbl/COACCT01.cbl:191-198,294`, README `:53-72`, D3.

---

<a id="d4"></a>

## D4 — Missing goldens for the batch programs that write (point 12)

### 1. Problem and evidence

In **this** analysis tree, `legacyscan golden` produced only **CBACT02C** (read-only, 52 lines, exit 0, hash `49fee7f3…15dd`, GnuCOBOL 3.2.0) — executed and characterized (equal / difference on mutation). The batch programs that **write** (POSTTRAN/CBTRN02C, INTCALC/CBACT04C, CREASTMT, CBEXPORT/CBIMPORT, ...) are not in `configs/carddemo.yaml` `golden.demo`.

The bc-method work, however, already executed `tools/gen_golden.sh` on READCARD, POSTTRAN and INTCALC (method document §6.3 and §10.4). **Verified in the analysis session** on two runs (identical `MANIFEST.sha256`, manifest sha256 `e6fa6207a04b3d40c5ac489d5a988be4e2f4ffdbd06f4315e97bf1d3eaf5600c`):

- `POSTTRAN.stdout.txt`: `TRANSACTIONS PROCESSED :000000300`, `REJECTED :000000038` (lines 52-53); `POSTTRAN.TRANSACT.masked.txt`: **262** rows (= 300-38); `POSTTRAN.rc.txt`: `RETURN-CODE=4` (consistent with `CBTRN02C.cbl:230`).
- `INTCALC.rc.txt`: `RETURN-CODE=0`.
- `cards/READCARD.stdout.txt`: same hash as `legacyscan` `49fee7f3…`.
- Masks: non-deterministic timestamps (`TRAN-PROC-TS` offset 304, 26 bytes in POSTTRAN; INTCALC also `TRAN-ORIG-TS` 278:26). Compiled with `cobc -fsign=EBCDIC` because the ASCII data already carries the overpunch (D7).

CREASTMT, CBEXPORT/CBIMPORT, CBTRN03C, CBTRN01C: **not executed**; the method document marks them *[unverified]*.

**Update in this repository:** `acceptance/golden/` now carries recorded goldens for `CBACT01C`, `CBACT02C`, `CBACT03C`, `CBACT04C`, `CBCUS01C`, `CBTRN02C` (GnuCOBOL 3.2.0) and `COACCT01` (stub-based), indexed by `acceptance/golden/GOLDEN.sha256`.

### 2. Options

**(a)** Regenerate everything only with `legacyscan golden` (extending the config). Pro: a single tool. Con: today the golden module covers one program at a time and no masks of VSAM output records; it would have to be extended before being used as the only source.

**(b)** Ignore the bc-method goldens and implement the Java writers without oracle. Pro: apparently faster. Con: no executable acceptance criterion for D1/POSTTRAN.

**(c)** **Adopt the bc-method goldens already reproducible** (POSTTRAN, INTCALC, READCARD) as versioned oracle, citing command, flags and hash; extend `legacyscan` and the missing jobs later.

### 3-4. Choice and reasoning

**(c).** Criterion: an oracle already reproduced twice, with matching hash on READCARD between the two tools, is worth more than a rewrite. (b) is discarded because writers without goldens are not characterizable. (a) is discarded as the *only* and immediate step: it can be done later, with an equality test against the same manifest. Assumption: the masks documented in the method document are the ones to use (not to be re-invented). Risk: the analysis-session temporary paths are not the official tree — issues must **copy and version** the fixtures in the migration repo, not depend on temporary directories. **Revision:** if a regeneration with the same `gen_golden.sh` and the same inputs produces a different manifest, everything stops and is investigated (data or masks); the oracle is not "updated by hand".

### 5. Impact on the issues

- Golden issues of `accounts` (INTCALC/CBACT04C) and of `cross-context-writers` or `transactions` (POSTTRAN): commit the fixtures, `sha256sum -c MANIFEST.sha256`, field-by-field characterization test with masks. They depend on D7 (overpunch) and D1. Command: `tools/bc-method/tools/gen_golden.sh <repo> <outdir>`; `cmp` of two runs. Expected manifest hash: `e6fa6207…560c` for the reference execution verified there (if regenerated in another environment it is recomputed and the issue updated, not invented).
- CREASTMT issue: explicitly "oracle missing" until the job is executed.

---

<a id="d6"></a>

## D6 — Owner of CARDXREF / CXACAIX (point 1)

### 1. Problem and evidence

No program writes CARDXREF (`entity_writers` empty; `access.tsv` / partition: only `R`). 11 readers (list in `partition-report.md`). Dataset `CSD:CCXREF=AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS`, AIX path `CXACAIX=...CARDXREF.VSAM.AIX.PATH`. Copybook `CVACT03Y` (included by those readers; in COCRDSLC/COCRDUPC the COPY is commented out, method document §3). R6 assigns `transactions` by a 3-2-1 vote among writers/readers already assigned with R5 (it is not ownership by writing). bc-method: `KERNEL-REFDATA` + contract `XrefLookup` (R11b+C2).

Side effect: CBACT03C sits in `transactions` **only** because it reads CARDXREF (D1).

### 2. Options

**(a)** Keep R6 (`transactions`). Pro: already in `partition.json`; no recalculation. Con: a 3-2-1 vote is not ownership; couples a card-account cross-reference to TRANSACT; unstable (changes if an R5 changes).

**(b)** Assign it to `cards`. Pro: the name "CARD". Con: no `cards` program writes it; COCRDSLC/COCRDUPC have the COPY commented out (`COCRDSLC.cbl:237`, `COCRDUPC.cbl:356`); the readers are mostly accounts/transactions/batch.

**(c)** Shared read-only reference (`XrefLookup` in the kernel or in a small reference-data context). Pro: zero writers; used by 3+ contexts; aligned with bc-method; a future write must open a contract. Con: the CBACT03C assignment must be recomputed (D1/R16c); the official `partition.json` stays temporarily misaligned unless a run is redone.

### 3-4. Choice and reasoning

**(c).** Ownership criterion: *who writes owns*; here nobody writes, so no owner is invented by majority of readers. (a) is discarded because the vote is a tie-break, not a fact of ownership, and produces the distorted effect on CBACT03C. (b) because there is no evidence of writers in `cards`. Assumption: the file stays read-only in the new system until an explicit issue introduces a writer. Risk: two "truths" (official partition vs decision) — mitigated by declaring that the recalculation must be done with a dedicated `run.sh` / flag, not by editing the JSON by hand. **Revision:** if a writer appears, the owner becomes the context of that program and `XrefLookup` remains the read API of the others.

Consequence on D1 (not applied to `partition.json` in this repository): CBACT03C, with no domain owner to follow, does not stay in `transactions`; it would be classified as a read-only batch on reference data (consumers or job READXREF), **not** pushed into `CTX-BATCH` by forced agreement.

### 5. Impact on the issues

- `XrefLookup` contract issue (kernel or refdata): read-only API by card/account key, layout `CVACT03Y`. Acceptance: lookup test on the ASCII data of CARDXREF; no write test. Labels: `kind:contract`, decision D6.
- Issues that today assume "CARDXREF belongs to transactions" (the draft index lists CARDXREF among the `transactions` entities) must be realigned: they depend on `XrefLookup`, not on the TRANSACT schema.
- Cite: `partition-report.md` CARDXREF row, CSD CCXREF/CXACAIX, R6 vote, D1.

---

<a id="d7"></a>

## D7 — `S9(10)V99` overpunch and message code page (point 17, signs part)

### 1. Problem and evidence

`PIC S9(10)V99` fields (default USAGE DISPLAY, no `SIGN IS SEPARATE` clause) in `app/cpy/CVACT01Y.cpy:7-9,13-14` and in `WS-ACCT-RESPONSE` (`app/app-vsam-mq/cbl/COACCT01.cbl:140,144,148,161,165`). ACCOUNT record length 300 (`field_layout`). In the data `app/data/ASCII/acctdata.txt`: **50** rows, character `{` in **250** occurrences, at positions **23, 35, 47, 89, 101** (50 times each), which coincide with the last digit of the five fields (offsets 12, 24, 36, 78, 90, length 12). No `}` in the sample (no negative example).

Proof **executed** in the analysis session (`sign-dump/`, GnuCOBOL 3.2.0, `REDEFINES` PIC X(12)):

| Value | cobc default | `cobc -fsign=EBCDIC` |
|---|---|---|
| 0 | `000000000000` | `00000000000{` |
| 123.45 | `000000012345` | `00000001234E` |
| -123.45 | `00000001234u` | `00000001234N` |
| 1940.00 | `000000194000` | `00000019400{` |

`-fsign=EBCDIC` reproduces the `{` of the ASCII files. The messaging skeleton today formats with `%012d` (digits without overpunch): aligned with the ASCII default on positives, **not** with EBCDIC overpunch, and zero is not `{`.

MQ code page: `MQGMO-CONVERT` `app/app-vsam-mq/cbl/COACCT01.cbl:349`, `CODATE01.cbl:298`; `MQMD-CODEDCHARSETID = MQCCSI-Q-MGR` `COACCT01.cbl:473,510`, `CODATE01.cbl:377,414`. **No numeric CCSID** in the repo. No real MQ body was captured.

### 2. Options

**(a)** Keep `%012d` as exchange format. Pro: simple, already in the skeleton code. Con: not equivalent to the VSAM records nor, probably, to the MOVE of the signed PIC into the MQ buffer.

**(b)** Implement the overpunch "on paper" (IBM table) without goldens. Pro: fast. Con: the mapping may be wrong; negatives are not in the sample.

**(c)** Codec in the kernel: parse/emit trailing EBCDIC overpunch at 12 characters, `BigDecimal` in Java (never `double`); golden = output of `signdump` + fields of `acctdata.txt`; MQ format treated as equal **until** a captured message disproves it. CCSID: configuration, no invented value.

### 3-4. Choice and reasoning

**(c).** Criterion: the bytes already present in the data and reproduced by GnuCOBOL with the same flag used by the bc-method goldens (`-fsign=EBCDIC`) are a sufficient oracle for the **VSAM record**. For MQ, the working hypothesis is the same PIC (MOVE into `REPLY-MESSAGE`), not a certainty about the wire format. (a) is discarded because it is already falsified on the account data and on zero. (b) would be discarded without a dump, but the dump was made: the `{`/`E`/`N` table is now evidence, not folklore. Assumption: the EBCDIC flag is the correct one for this repo (justified by the `{` in the ASCII files). Risk: a queue manager that converts the CCSID could change the glyphs — hence the CCSID stays configurable and an MQ golden can revise the choice. **Revision:** a captured MQ body, or a test on z/OS, showing 12 digits without overpunch, updates only the messaging codec, not necessarily the VSAM one.

### D7b-d (rest of point 17), in summary

- **D7b `CARD.DEMO.ERROR`:** the `MQ-ERR-DISPLAY` layout is in the source (`app/app-vsam-mq/cbl/COACCT01.cbl:58`) but the skeleton does not yet publish on the error queue. **Choice:** implement it, with the same SYNCPOINT options as the error PUT. Omitting it is discarded: it is in the extracted contract. Revision: none, except a layout change.
- **D7c `MQMD-MSGID`:** the COBOL copies MSGID and CORRELID of the request into the reply (`app/app-vsam-mq/cbl/COACCT01.cbl:469-470`, `CODATE01.cbl:373-374`); standard JMS does not allow setting the message id. **Choice:** the **correlation id** is preserved; the message id is not forced with non-portable APIs. Emulating MSGID via proprietary properties is discarded, unless a partner constraint requires it. Revision: if a legacy consumer requires MSGID equality, a dedicated issue is opened.
- **D7d CODATE01 listener:** off until `date-input` is configured (depends on D3). **Choice:** confirmed. No second input queue is invented.

### 5. Impact on the issues

- `kernel` issue "COBOL signed DISPLAY codec": overpunch table, tests on `signdump-ebcdic.out` and on 50 records of `acctdata.txt` (positions above). `BigDecimal`. Labels: `kind:lib`, decision D7.
- Messaging and accounts issues: use the codec, not `%012d`, not `double`. Acceptance: round trip 0 / 123.45 / -123.45 / 1940.00 -> bytes `…{` / `…E` / `…N` / `…{`.
- Issues D7b, D7c, D7d as above. Cite `CVACT01Y.cpy`, `COACCT01.cbl` lines cited, `sign-dump/`.

---

<a id="d8"></a>

## D8 — TRXFL without owner (point 2)

TRXFL is a cluster created and loaded in `CREASTMT.JCL` (`DEFINE CLUSTER` `:29`, sort from `TRANSACT.VSAM.KSDS` `:42-45`, load `:58-59`, DD `TRNXFILE` `:83`). No COBOL program writes it; CBSTM03B reads it (`READ TRNX-FILE` in `CBSTM03B.CBL:141`; `:165` is `READ XREF-FILE`). bc-method attributed it to TRANSACT (effect on D1).

Options: (a) merge it with TRANSACT; (b) assign it to accounts because the statements job reads it; (c) leave it a **derived entity without owner**, produced by the CREASTMT job and read as input of that process.

**Choice (c).** (a) is discarded because the DSN is another cluster (different key, `KEYS(32 0)` in the report) and a sorted copy is not the TRANSACT aggregate. (b) is discarded because "who reads" is not "who owns" (same criterion as D6). Assumption: the new system may replace TRXFL with a query/sort on TRANSACT, without a physical file. Risk: an operational job that expects the file. **Revision:** if a program starts writing TRXFL, an owner is born. Impact: the CREASTMT issue (D4, D1) describes TRXFL as an intermediate output, not as a `transactions` table. Cite `CREASTMT.JCL:42-83`.

---

<a id="d9"></a>

## D9 — Orphan CBTRN01C (point 3)

Header of `CBTRN01C.cbl:1-6`: "Post the records from daily transaction file" — the **same text** as `CBTRN02C.cbl:1-6`. But the I/O of CBTRN01C is all `OPEN INPUT` (ACCOUNT, CARD, CUSTOMER, DALYTRAN, TRANSACT, XREF; `deps.json` `file_io`); no CSD transaction, no JCL, no incoming XCTL/CALL; loc 415; R8x, shares 0.4 / 0.2 / 0.4 (accounts / cards / transactions). It is the orphan listed in `partition-report.md`.

Options: (a) treat it as alias/predecessor of CBTRN02C and port it as a writer; (b) discard it as dead code; (c) keep it in `statements-consumers` as a **reader** (R8x), and do not believe the header for writes.

**Choice (c).** (a) is discarded because it contradicts the I/O facts (read-only). (b) is discarded until it is shown that no job launches it (a JCL outside the repo might be missing). Assumption: the header is an outdated copy. **Revision:** if a JCL `EXEC PGM=CBTRN01C` with output DDs appears, or a comparison shows writes missed by the parser, it is reassigned. Impact: issue in `statements-consumers`; acceptance = read/report, not post transactions; do not reuse the POSTTRAN goldens (D4) as the oracle of this program. Cite header `:1-6`, `file_io`, rule R8x.

---

<a id="d10"></a>

## D10 — Threshold sensitivity (point 4)

Defaults (config and `partition-report.md`): `THETA_READ_SHARE=0.60`, `W_REWRITE=1`, `NAV_MIN_FANOUT=5`, `W_WRITE=W_DELETE=3`. Sensitivity already recomputed in `partition-report.md`:

- `theta=0.7` or `0.8`: CBSTM03A, CBSTM03B, COACTVWC move from accounts to `statements-consumers` (share 0.667, 0.067 from the threshold).
- `W_REWRITE>=3`: COBIL00C and four other programs (CBACT03C, CBTRN01C, CBTRN03C, CORPT00C) change context — partly by **cascade** R6/R8/R9, not all are writers.
- `NAV_MIN_FANOUT=2`: CORPT00C -> navigation; `=8`: COADM01C leaves navigation; `=13`: the two menus leave too.

Options: (a) raise theta to 0.7 to "be stricter"; (b) raise `W_REWRITE` to move COBIL00C into accounts; (c) **keep the defaults** and treat the fragile cases as known points (COBIL00C already in D1 as a DATA-W contract; CBSTM03A in D1/R16c).

**Choice (c).** (a) and (b) are discarded because they would be changes made to obtain agreement or a preference, not for a new fact; the constraint was not to change the rules to force agreement (D1). Assumption: 0.60 / 1 / 5 stay the parameters published in `run.sh`. **Revision:** only with an explicit `--param` run and an update of this document. Impact: the COACTVWC/CBSTM03A issues stay in `accounts`; a note "fragile with respect to theta=0.7" goes in the issue body, not a silent change of context.

---

<a id="d11"></a>

## D11 — "Batch/report" as a context? (point 6)

legacyscan has no batch context: CBTRN03C sits in `transactions` (R8/R9 with CORPT00C), CBACT04C in `accounts` (R5), etc. bc-method has `CTX-BATCH` (8 programs, S4 violated). It is the same philosophy as D1.

Options: (a) introduce `CTX-BATCH` as in bc-method; (b) confirm that **batch follows the owner**, with the exception R16a (D1).

**Choice (b).** Reasoning: already in D1; a "report" context that crosses all aggregates is an orchestrator, not a bounded context, and worsens S4. Jobs stay processes, listed in `test-groups.json` (`BATCH-CLOSEFIL>INTCALC>COMBTRAN>WAITSTEP>OPENFIL`). **Revision:** only if R16 were replaced by an "all jobs in one operational context" policy. Impact: do not open a Java `batch` module that owns the data of accounts/transactions; any Spring Batch jobs live next to the owning context, or in `cross-context-writers` if R16a.

---

<a id="d12"></a>

## D12 — COCRDSEC / transaction CDV1 (point 7)

`DEFINE PROGRAM(COCRDSEC)` in `app/csd/CARDDEMO.CSD:211`; `DEFINE TRANSACTION(CDV1) … PROGRAM(COCRDSEC)` `:388-390`. No file `COCRDSEC` in `app/cbl` (inventory: 31 base programs, extra transaction without source). CSD description: "DEVELOPER TRANSACTION - 1".

Options: (a) invent a "security" service from the name; (b) **out of scope** until the source or an external specification exists.

**Choice (b).** (a) is discarded: inventing names and behaviours is forbidden. **Revision:** if the source appears, it is analysed with `legacyscan` and an issue is opened. Impact: no implementation issue; possibly a backlog issue "missing source CDV1", acceptance = find or declare absent the program. Cite `CARDDEMO.CSD:211,388-390`.

---

<a id="d13"></a>

## D13 — COPAUA0C out of scope (point 8)

The only other MQ user besides COACCT01/CODATE01. Module `app-authorization-ims-db2-mq`, `in_scope: false`. Behaviour: INC-MQ-02/03 (D2). It is not promoted by R0b (`only_modules: [vsam-mq]`).

Options: (a) promote it now into the messaging scope; (b) **leave it out**, applying D2/D3 when the authorization module is ported as its own context.

**Choice (b).** (a) is discarded because it mixes IMS/DB2/authorization with the inquiry-only messaging context, and the 31+2 perimeter is already the basis of `run.sh`. Assumption: the module will be a later context, with its own contracts. **Revision:** an explicit decision to widen R0. Impact: the authorization issues do not start in this batch, but the patterns (outbox, no-syncpoint not to be replicated) are already in D2 and must be cited. Reading: `docs/inconsistencies.md`, `docs/mq-analysis.md`.

---

<a id="d14"></a>

## D14 — Assembler and external services (point 13)

Sources: `app/asm/COBDATFT.asm`, `app/asm/MVSWAIT.asm`. Calls: `CALL 'COBDATFT'` in `CBACT01C.cbl:231`; `CALL 'MVSWAIT'` in `COBSWAIT.cbl:38` (kernel context, R10). `CALL "CEEDAYS"` in `CSUTLDTC.cbl:116` (called by CORPT00C and COTRN02C). `CALL 'CEE3ABD'` in 11 batch programs (including CBACT01C `:410`, CBACT02C `:158`, CBTRN02C `:711`, CBSTM03A `:923`, … — one occurrence per file in the base module).

Options: (a) translate the assembler; (b) ignore and leave a no-op; (c) **replace with Java equivalents in the kernel** (date conversion, sleep/wait, abend -> unchecked exception / application error) without claiming bit-for-bit equivalence with the assembler.

**Choice (c).** (a) is discarded as a step of the current batch (high cost, little domain value). (b) is discarded because INTCALC/date and WAITSTEP have an observable effect (Control-M chain). Assumption: CEEDAYS is a date conversion, CEE3ABD is an abend. **Revision:** if a characterization test (D4 INTCALC) fails on a calendar detail, the codec is refined, the assembler is not ported. Impact: `kernel` issue for clock/date/wait/abend; the calling programs depend on that, not on an `.asm` port. Cite the `CALL`s above.

---

<a id="d15"></a>

## D15 — Global ddname -> DSN inference (point 14)

For programs without JCL (e.g. many CICS ones, and CBTRN01C), `legacyscan` links CICS ddnames/FILEs to the DSNs seen in *any* JCL or in the CSD. It is a hypothesis: an `ACCTFILE` ddname in an online program rests on the CSD (`ACCTDAT`) or a batch JCL.

Options: (a) treat the inference as certainty; (b) **document it as a hypothesis**, and if two JCLs assign different DSNs to the same ddname, report the ambiguity and do not choose silently.

**Choice (b).** Criterion: a visible ambiguity is better than a wrong owner. **Revision:** a new CSD/JCL that contradicts the inference. Impact: the parser may emit a warning in the report; the schema issues cite the source CSD and JCL (`CARDDEMO.CSD`, jobs listed in `jcl-steps.md`).

---

<a id="d16"></a>

## D16 — REST and event names derived from a template (point 15)

The paths (`GET /card/{cardNum}`, event `CardUpdated`, etc.) are **not** in the COBOL. They come from the `partition.py` template (R14): `GET /{slug}/{key}`, `PUT/POST/DELETE /{slug}`, `{Slug}Updated`. Already used in the `cards` skeleton and in the report.

Options: (a) look for nicer "business" names and change them now; (b) **freeze the template names** as a stable contract, revisable only with a contract decision.

**Choice (b).** (a) is discarded because without a source in the legacy every "nicer" name is invented and breaks the issues already written (this backlog, 186 issues). Assumption: the slug is the label of the context or entity (`card`, `account`, …). **Revision:** an official API document from the customer. Impact: every API issue cites the "Minimal contract" paragraph of `partition-report.md` and this D16; do not rename in PRs without updating the contract.

---

<a id="d17"></a>

## D17 — Scheduler Control-M vs CA7 (point 16)

Two sources: `app/scheduler/CardDemo.controlm` (92 lines, parsed: chain `CLOSEFIL>INTCALC>COMBTRAN>WAITSTEP>OPENFIL`, in `test-groups.json`) and `app/scheduler/CardDemo.ca7` (570 lines, **not** parsed by `legacyscan`).

Options: (a) parse CA7 now and unify; (b) ignore CA7; (c) **keep Control-M as the operational source already used**, and open a CA7 comparison (dependency diff) before using it.

**Choice (c).** (a) is discarded as a prerequisite of this batch (a block without urgency: the chain used in the tests is already in Control-M). (b) is discarded because 570 lines might contradict the job order. **Revision:** a diff showing a different precedence edge. Impact: analysis issue (not Java code) "compare CA7 vs Control-M"; the F11 flow tests stay on the Control-M chain while the comparison is open. Cite the two files and `test-groups.json`.

---

<a id="d18"></a>

## D18 — Residuals of the `cards` context (point 18)

Missing with respect to COCRDUPC: alphabetic-only name (`1230-EDIT-NAME`, `:806-841`, `CONVERTING LIT-ALL-ALPHA-FROM`); `DATA-WAS-CHANGED-BEFORE-UPDATE` (`:207`, `:1455`) and `COULD-NOT-LOCK-FOR-UPDATE` (`:205`); authorization by `CDEMO-USRTYP-ADMIN/USER` (`COCOM01Y.cpy:25-28`). The session adapters (`X-Cdemo-*` headers) and event adapters (log) are **stubs** declared in the `cards` README. The skeleton `mvn test` was `BUILD SUCCESS` without these parts (count on the sources: 17 active `@Test` methods and 1 `@Disabled` in `PfKeyAndBmsCharacterizationStubTest`).

Options: (a) leave it so in production; (b) **require porting of the validations and authorization before go-live**, leaving the infrastructure stubs only in the skeleton.

**Choice (b).** (a) is discarded: observable COBOL behaviours (validation and lock) would be lost. The session/event stubs may stay until the kernel exposes the ports (contract D16, COMMAREA). **Revision:** none on the merits of the validations; they may be implemented incrementally as long as the issues list them. Impact: COCRDUPC issue with acceptance on paragraphs 1220-1260 and the two concurrency flags; auth issue on `CDEMO-USER-TYPE`. Cite `COCRDUPC.cbl` and `COCOM01Y.cpy` as above; D5 for the UI.

---

## Impact on the issues (overview)

Goal: a self-sufficient issue apparatus for another batch of agents. The 186 issues exist in this repository (index `issues-index.json`, one per file in `contexts/*/issues/`): they must be **updated** where they contradict D1-D18 (e.g. CARDXREF of `transactions`, XA as the only way, CBTRN02C only in `transactions`).

Cross-cutting rules for every new or updated issue:
- Cite the hash of `partition.json` / `deps.json` (or `contexts.json` when working with the bc method) and the decisions Dn that touch it.
- Acceptance criterion = executable characterization test (command, golden, hash) where the oracle exists (D4, D7, CBACT02C); otherwise API/unit test plus a line "oracle missing" (D5, CREASTMT, CDV1).
- Amounts: `BigDecimal` + D7 codec, never `double`.
- Do not invent idempotency, validations or MQ queues. If the COBOL contradicts the written contract, stop.
- Online frontend: Angular (D5), parity of fields and rules, not of 3270 pixels.

Typical dependencies: kernel (codec, COMMAREA, XrefLookup, date/wait) -> context schemas -> goldens -> program ports -> cross contracts (DATA-W) -> Angular UI -> E2E flows.

---

## Self-sufficient issue template

Consistent with method document §9.2 and with the issues in `contexts/*/issues/` (frontmatter `key`, `title`, `labels`, `depends`). **Mandatory** fields:

```markdown
---
key: <context>/NN
title: [<context>] <program or contract> -> <Java/Angular artefact>
labels: todo, ctx:<context>, kind:<program|contract|schema|test|ui|mq|lib|bootstrap>
depends: <key>, <key>
order: <n>
---

# <title>

## Context and hash
- Context: `<label>` (anchor `<ACCTDATA|…>`). Java module: `contexts/<label>/`. Frontend (if UI): Angular, D5.
- `partition.json` sha256: `54b42fa669bbccc1c49a14fd2512dc87a91c28360e19d9303a4a2971ef70cb47`
- `deps.json` sha256: `2ae1832e0fb86ebc6bd44deaccf61e76027ec347ba6ad1761812f17b8348f946`
- Upstream clone: `aws-samples/aws-mainframe-modernization-carddemo` @ `59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e` (not vendored in the migration repo).
- Possibly `r16-esito.json` / `contexts.json` (hash `f7c16d2f…fdd1`) if the issue deals with divergence or CARDXREF.

## Graph nodes and edges
- Programs: <list>  Entities read/written: <list, with owner>
- Edges: cite the rows of `partition.json` `cross_edges` (kind DATA-W|DATA-R|XCTL|NAV, from -> to, evidence file:line).
- Example DATA-W: CBTRN02C -> ACCTDATA @ `app/cbl/CBTRN02C.cbl:554` (D1).

## Cut rules applied
- R… (e.g. R5, R8, R16a) with one evidence line each, as in `partition-report.md`.
- Decisions D1-D18 to respect: <explicit list, not "all">.

## Programs and copybooks (file:line)
- Source: `app/cbl/<P>.cbl:<lines>`  Copybook: `app/cpy/<C>.cpy:<lines>`  JCL/CSD/BMS if relevant.
- Maps: `app/bms/<…>` and fields in `bms_fields.tsv`.

## Contract
- REST/event API according to D16 and the "Minimal contract" paragraph of `partition-report.md`.
- Contract version (v1). Writes on other contexts' entities: only through the owner's API (or `XrefLookup`, D6).

## Acceptance criteria (executable)
- Characterization: command, golden path, expected hash (e.g. `sha256sum -c MANIFEST.sha256`; `python3 -m legacyscan characterize --golden-dir … --actual …` expected EQUAL; or `gen_golden.sh` and hash `e6fa6207…560c` for the POSTTRAN/INTCALC/READCARD reference manifest).
- Masked fields (offset and reason, from `nondeterminism.md` / method document §6.3).
- Unit/integration tests: `mvn test -Dtest=…`.
- If UI (D5): tests on the fields and equivalent keys (PF3/7/8, page of 7), not on the 3270 framebuffer.
- If MQ (D2/D3/D7): `acceptance/xa/run-xa.sh` only for the target pattern; outbox for write+publish; no invented CCSID.

## Dependencies
- List of `key`s that must be `done`. Do not start before.

## Required reading
- This document (the cited Dn sections)
- `docs/bounded-contexts.md` (How to repeat + Open points)
- For MQ: `docs/inconsistencies.md`, `docs/mq-analysis.md`
- Copybooks and programs listed above, at the cited commit

## Definition of done
- A fact is only what has `file:line` in the clone at the indicated commit, or a hashed output of a documented command. The rest is hypothesis and must be labelled as such (D15).

## Out of scope
- Changes to other contexts or to the kernel not listed; invention of validations/idempotency/queues; API renaming (D16); porting of COCRDSEC (D12); silent promotion of COPAUA0C (D13); use of `double` for amounts; "XA = legacy vsam-mq" equivalence (D2).

## How to work
- As in the issues of this repository: commands from the module directory; Java 21, Spring Boot 3.5.16; amounts `BigDecimal`; if the COBOL contradicts the contract, stop and report.
```

---

## Colophon

- Start: 2026-11-28 12:18:12 CET. Drafting end: 2026-11-28 12:33:57 CET.
- Executed in the analysis session (beyond what is already in its `time-log.tsv`): `apply-r16.py` (outcome: only CBTRN02C moved); `signdump` GnuCOBOL default and `-fsign=EBCDIC`; golden hash verification; `verify-surefire.py` on `docker-xa/last-run` (xa-on and xa-off, exit 0); reading of `results-20261128T122551+0100.tsv` (Compose 12:25:51-12:26:18, 9/9 and 2 rollbacks).
- Only proposed / not executed there: official recalculation of `partition.json` with D6+R16; outbox implementation; XA recovery after crash; CREASTMT golden generation; 3270 oracle; CA7 comparison; Angular app; opening of GitHub issues.
