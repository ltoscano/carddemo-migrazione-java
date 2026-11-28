# ADR-0003: XA vs transactional outbox for MQ + database (D2)

- Status: **accepted** (decision D2 of `docs/open-decisions.md`).
- Date: 2026-11-28

## Context
The legacy MQ programs rely on CICS syncpoint over MQ and VSAM, with several defects (INC-MQ-02, INC-MQ-03, INC-MQ-04 in `docs/inconsistencies.md`). In `app-vsam-mq` there is **no UPDATE to bind to the PUT**: COACCT01/CODATE01 only GET and PUT under syncpoint. The write+reply case that needs atomicity is COPAUA0C (out of scope, D13). The tested skeleton `contexts/messaging` implements the XA option (Narayana 3.5.0 + Artemis 2.44.0 + PostgreSQL 17). Evidence: `docker-compose.yml` executed unchanged on 2026-11-28 (postgres:17.12, apache/activemq-artemis:2.44.0): 9/9 tests with XA on; with XA off the two rollback tests fail with 3 and 7 leftover rows (negative control). Crash recovery after a kill between prepare and commit has **not** been proven; the outbox is not implemented.

## Decision
**Hybrid, with mandatory application rules:**
1. COACCT01 / CODATE01: local JMS transaction (transacted session GET+PUT). Neither XA nor outbox.
2. DB write + publish flows (COPAUA0C and any target equivalent): **transactional outbox + idempotent consumer** is the default.
3. XA/Narayana: documented and proven alternative, **not** the delivery standard until crash recovery is proven and a broker/DB with XA is chosen in production. The XA tests stay in CI as characterization of the 2PC target pattern and as negative control.

## Alternatives
- XA as standard (oversized for vsam-mq, recovery unproven, `max_prepared_transactions=0` on many managed PostgreSQL, cloud brokers without XA).
- Outbox as the only standard (useless parts for GET+PUT without DB; discards the XA proofs).

## Consequences
- The XA test is a **target pattern**, not an equivalence with the legacy; no messaging issue may require XA to "replicate the legacy".
- XA becomes the default of a flow only if recovery after kill is demonstrated on that broker/DB, the target has XA with `max_prepared_transactions>0` that cannot be removed, and the volume is low and in one process.
- New issue when authorization is ported: outbox for COPAUA0C with tests `AuthReplyAfterCommitIT` (INC-MQ-02) and `PoisonOnReadErrorIT` (INC-MQ-03).
