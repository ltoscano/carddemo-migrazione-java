---
key: messaging/06
title: Atomic queue PUT + PostgreSQL UPDATE: JTA/XA vs outbox test for `messaging`
labels: done, close-on-publish, ctx:messaging, kind:mq
depends: messaging/05, messaging/03, messaging/04
order: 91
---
# Atomic queue PUT + PostgreSQL UPDATE: JTA/XA vs outbox test for `messaging`

## Objective
Show, with an automated test, how a **JTA/XA transaction binds the queue PUT and the PostgreSQL UPDATE in one commit/rollback**, replacing the coordinated CICS syncpoint, and record the decision between XA and transactional outbox.

## Context
- Legacy facts (see `docs/mq-analysis.md` §3-§5): in the VSAM+MQ module, GET and PUT reply share one CICS unit of work (syncpoint) and VSAM is only read; in the authorization module the reply is sent before the IMS write with `NO-SYNCPOINT` (T1, T2) so a reply "approved" can be followed by a failed write.
- This is a **pattern for the Java version**, not legacy behaviour: the legacy VSAM+MQ code has no update to couple with MQ.
- Candidate transaction manager for Spring Boot 3.x: Narayana (`narayana-spring-boot-starter`); Atomikos is not assumed (open point: verify support before choosing).
- Alternative without distributed transactions: outbox table written in the same PostgreSQL transaction + publisher + idempotent consumer keyed by the transaction/message id.

## Suggested steps
1. Configure an XA `ConnectionFactory` (Artemis) and XA `DataSource` (PostgreSQL) under a JTA manager.
2. Service method `@Transactional`: UPDATE a row, then send a message; throw after the send in the failure test.
3. Implement the outbox variant behind the same interface and compare behaviour in the same tests.
4. Write the decision (XA vs outbox, with measured behaviour) in `contexts/messaging/README.md`.

## Acceptance criteria
- [ ] `mvn -q -Dtest='*AtomicPutUpdateIT' verify` (Docker required): after a forced failure post-send, **neither** the message is on the queue **nor** the row changed; after a success, both are visible.
- [ ] A crash-between-phases test (kill after PostgreSQL prepare, before Artemis commit) leaves a recoverable state, or the outbox variant shows no loss and a duplicate-tolerant consumer.
- [ ] The decision record exists in the README with the commands to reproduce the tests.

### How to work on this issue (self-contained)
- Repository: `ltoscano/carddemo-migrazione-java`. Java module of this context: `contexts/messaging/` (Maven, Java 21, Spring Boot 3.5.16). Run all commands from that directory unless stated otherwise.
- Upstream legacy source is **not** vendored here. Obtain it with: `git clone https://github.com/aws-samples/aws-mainframe-modernization-carddemo.git upstream && git -C upstream checkout 59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e` (Apache-2.0). All `path:line` references below are relative to that checkout and are linked to the exact commit.
- Analysis tooling (read-only, deterministic): `tools/legacy-analysis/` (README there). Pre-computed outputs: `analysis/` (`deps.json`, `partition.json`, `test-groups.json`, `nondeterminism.json`).
- Rules for every issue: amounts are `BigDecimal` (never `double`/`float`); keep the COBOL behaviour, do not invent idempotency or validations; stay inside the files named in this issue; if the COBOL contradicts a contract written here, stop and comment on the issue instead of guessing.
- Status label: this issue carries `todo`. Replace it with `in-progress` when you start and `done` when all acceptance criteria pass.

## Bounded context reference
- Context: `messaging` (anchor entity `messaging`), definition file [`contexts/messaging/context.yaml`](../context.yaml)
- Context hash (sha256 of `messaging` in `analysis/partition.json`, canonical JSON, reproduce with `python3 scripts/context_hash.py messaging`): `fd2c8fc474c23c3bcd3e8e33dd596fa7bcb281a700ac6286c6f80c5a62d3e1a1`
- `analysis/partition.json` sha256 `54b42fa669bbccc1c49a14fd2512dc87a91c28360e19d9303a4a2971ef70cb47`; `analysis/deps.json` sha256 `2ae1832e0fb86ebc6bd44deaccf61e76027ec347ba6ad1761812f17b8348f946`; `analysis/test-groups.json` sha256 `1de48d339f225374ffe8fe2f503472ecb74f8e916fd16c0b29f59e23771424f0`
- Owned entities: none; programs in the context: `COACCT01`, `CODATE01`.

## Dependency-graph nodes and edges
Node ids: `CTX:` context, `PGM:` program, `ENT:` data entity, `CPY:` copybook, `TRN:` CICS transaction, `JOB:` JCL job/step. Edge kinds follow the method document (`CALL`, `XCTL`, `LINK`, `DATA-R`, `DATA-W`, `COPY`, `EXEC`). Source: `analysis/deps.json`, `analysis/partition.json`.
- Node `CTX:messaging` with 2 program nodes: `PGM:COACCT01`, `PGM:CODATE01`.
- Cross-context edge `DATA-R`: `PGM:COACCT01` (`CTX:messaging`) -> `ENT:ACCTDATA` (`CTX:accounts`), `app/app-vsam-mq/cbl/COACCT01.cbl:396`.
- Contract edge: `CTX:messaging` consumes `ENT:ACCTDATA` from `CTX:accounts` (read).

## Cut rules applied
Rule ids are those of `docs/bounded-context-method.md` §2.2 (evidence per program in `analysis/partition-report.md`):
- `R0b` - Messaging promotion: programs calling the MQ API form the autonomous messaging context.
- `R14` - Cross-context read: edge DATA-R.

## Acceptance (execution compliance)
- **Acceptance command:** `acceptance/run-all.sh --issue messaging/06` (from the repository root; the issue is `done` only when it exits 0).
- Execution compliance = the Java system must reproduce, for the same inputs, what the legacy COBOL produced: (a) program output / screens, (b) resulting state of the data entities, (c) MQ messages put on the queues. The oracle is the golden recorded from the legacy program (GnuCOBOL for batch), never a hand-written expectation.
- Oracle: queue names and message layouts from the COBOL (`docs/mq-analysis.md`); atomicity oracle = the XA test: with XA enabled the rollback tests leave 0 rows and the request stays on the queue; with XA disabled the same tests must fail (negative control).
- Characterization command: `acceptance/run-all.sh --issue messaging/06`; expected result: exit 0 (reference run of the skeleton: XA on 9/9 tests pass; XA off the 2 rollback tests fail with 3 and 7 leftover rows).

## Acceptance

- Test id: `messaging/06` (type `xa`, status `ready`)
- Command: `acceptance/run-all.sh --issue messaging/06`
- Oracle: `acceptance/xa/xa-expectations.json`
- Compares: xa-on: 9 run / 0 failures, xa-off: exactly 2 failures (the two rollback tests)
- Decisions: D2 (see docs/open-decisions.md)
- Done when the command exits 0 with result `PASS`; `PENDING`/`BLOCKED` results always exit non-zero.

(Snippet generated by `acceptance/tools/build_manifest.py` from `acceptance/issue-links.json`.)

## Required reading
Read these before writing code (paths relative to the repository root):
- `docs/migration-plan.md` - overall plan, target architecture, issue order (rule: every issue is verified by its characterization test, see `acceptance/README.md`).
- `docs/bounded-context-method.md` - §7 MQ as a bounded context (Q1-Q4); §7.5-7.6 JTA/XA vs outbox.
- `contexts/messaging/context.yaml` and `contexts/messaging/README.md` - this context's definition and minimal contract.
- `docs/inconsistencies.md` - register of legacy inconsistencies (do not replicate silently): INC-MQ-01 — Different MQ transactional semantics between the two modules; INC-MQ-04 — No backout queue, no retry count, no poison message handling; INC-MQ-06 — Different numeric formats in reply messages; INC-MQ-07 — MSGID and CORRELID copied differently; INC-MQ-08 — CODATE01/COACCT01 ignore MQMD-REPLYTOQ; COPAUA0C uses it; INC-MQ-09 — Different error channel: application MQ queue versus CICS TD queue; INC-MQ-11 — Real queue, trigger and connection definitions are missing from the repository; INC-MQ-13 — IBM CMQ* copybooks are included but not present in the repository; INC-DOC-01 — app-vsam-mq README: queue names differ from the code; INC-DOC-02 — app-vsam-mq README: message format differs from the code; INC-DOC-03 — Module `app-transaction-type-db2-mq` does not exist; module labels in the README differ from the directories; INC-DOC-07 — Copied CSD description: COACCT01 and CODATE01 described as 'LIST CARDS'.
- `docs/open-decisions.md` - decisions D1-D18 (see next section).
- `acceptance/README.md` - how the acceptance apparatus (execution compliance) works.
- `docs/mq-analysis.md` - static analysis of the MQ modules (queues, syncpoint semantics, risks); mandatory for this issue.

## Open decisions
Decisions recorded in `docs/open-decisions.md`. All of them are decided; those marked **relevant** change how this issue is implemented and must be respected. Where a decision is not yet applied to `analysis/partition.json` (D1/R16, D6), follow the official partition and the contract stated in the decision, and comment on the issue if they conflict.
- **D2** XA versus transactional outbox versus hybrid (point 10) - **relevant** (see `docs/open-decisions.md#d2` and the ADR in `docs/decisions/`)
- **D5** CICS screens: characterization and parity rewrite in Java + Angular (point 11) - **relevant** (see `docs/open-decisions.md#d5` and the ADR in `docs/decisions/`)
- **D3** MQ input queue name absent from the repo (point 9) - **relevant** (see `docs/open-decisions.md#d3` and the ADR in `docs/decisions/`)
- **D7** `S9(10)V99` overpunch and message code page (point 17, signs part) - **relevant** (see `docs/open-decisions.md#d7` and the ADR in `docs/decisions/`)
- **D13** COPAUA0C out of scope (point 8) - **relevant** (see `docs/open-decisions.md#d13` and the ADR in `docs/decisions/`)
- **D16** REST and event names derived from a template (point 15) - **relevant** (see `docs/open-decisions.md#d16` and the ADR in `docs/decisions/`)
- Other decisions (not flagged for this issue): D1, D4, D6, D8, D9, D10, D11, D12, D14, D15, D17, D18.

## Worktree and labels
- Create your isolated worktree: `git worktree add ../wt/messaging-06 -b agent/messaging/06` (one worktree per agent and per issue; never share state between agents).
- Labels: `done`, `close-on-publish`, `ctx:messaging`, `kind:mq`. `locked:<contract or table>` labels mean only one open issue may hold that lock at a time.

## Retroactive tracking
- **close-on-publish**: tracked retroactively: deviation from method (issues before code, §9.2). The work already exists in the tested skeleton: `contexts/messaging` (package `dev.migration.messaging`, Narayana 3.5.0 + Artemis 2.44.0 + PostgreSQL 17): 9/9 tests with XA on; with XA off the 2 rollback tests fail (3 and 7 leftover rows) = negative control. docker-compose.yml executed unchanged (postgres:17.12, apache/activemq-artemis:2.44.0).
- The publish script opens this issue and closes it with a comment linking the commit that contains `contexts/messaging/` (sha taken at publish time).

## Dependencies (must be `done` first)
- {{dep:messaging/05}} - Spring JMS + ActiveMQ Artemis + PostgreSQL in Docker Compose for `messaging`
- {{dep:messaging/03}} - Port `COACCT01` (MQ-triggered CICS program)
- {{dep:messaging/04}} - Port `CODATE01` (MQ-triggered CICS program)

## Status
Label `done` (states: `todo` / `in-progress` / `done`; special: `pending-golden`, `blocked`, `close-on-publish`).
