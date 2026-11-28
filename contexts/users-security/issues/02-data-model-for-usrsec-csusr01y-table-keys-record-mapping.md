---
key: users-security/02
title: Data model for `USRSEC` (CSUSR01Y): table, keys, record mapping
labels: todo, ctx:users-security, kind:schema, locked:table-usrsec
depends: users-security/01
order: 46
---
# Data model for `USRSEC` (CSUSR01Y): table, keys, record mapping

## Objective
Create the PostgreSQL table (Flyway migration) and the Java persistence model for the legacy VSAM entity **`USRSEC`** (copybook `CSUSR01Y`), owned by the `users-security` context.

## Context
- Owner: `users-security` (partition rule evidence: `analysis/partition.json` → `entity_owner.USRSEC`; writers: `COUSR01C`, `COUSR02C`, `COUSR03C`; readers: `COSGN00C`, `COUSR00C`, `COUSR02C`, `COUSR03C`).
- Copybook: [`app/cpy/CSUSR01Y.cpy`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy/CSUSR01Y.cpy) — record(s): `SEC-USER-DATA`.
- PRIMARY key: field `SEC-USR-ID`, offset 0 length 8 — from app/jcl/DUSRSECJ.jcl CLUSTER AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS

- Golden source data: `(seed from app/jcl/DUSRSECJ.jcl)` (**file not found in the clone — check the path**).

### Field table (from the copybook)
| Level | Field | PIC / USAGE | Line |
|---|---|---|---|
| 01 | `SEC-USER-DATA` | `(group)` | 17 |
| 05 | `SEC-USR-ID` | `X(08)` | 18 |
| 05 | `SEC-USR-FNAME` | `X(20)` | 19 |
| 05 | `SEC-USR-LNAME` | `X(20)` | 20 |
| 05 | `SEC-USR-PWD` | `X(08)` | 21 |
| 05 | `SEC-USR-TYPE` | `X(01)` | 22 |
| 05 | `SEC-USR-FILLER` | `X(23)` | 23 |

## Suggested steps
1. Flyway migration `contexts/users-security/src/main/resources/db/migration/V1_usrsec__create_usrsec.sql`: one column per elementary field; numeric `PIC S9(n)V99` → `NUMERIC(n+2,2)`; `PIC X(n)` → `CHAR(n)`/`VARCHAR(n)` keeping the declared length; PK = primary key field above; unique/non-unique index for each alternate index above.
2. Java record/entity in `dev.migration.userssecurity.domain` and a repository in `infrastructure` (Spring Data JDBC or JPA, your choice, but keep `BigDecimal` for every decimal).
3. A fixed-width reader using the kernel `FixedRecord` that maps one fixture line to the entity.

## Acceptance criteria
- [ ] `cd contexts/users-security && mvn -q -Dtest='*UsrsecSchemaTest' test` is green: starts PostgreSQL via Testcontainers (Docker required), applies Flyway, and asserts PK and index definitions in `information_schema`/`pg_indexes`.
- [ ] Every line of the golden file parses into the entity; the count of parsed rows equals the count of non-empty lines of the file (`wc -l`, ignoring a trailing empty line).
- [ ] No `double`/`float`: `rg -n "double|float" contexts/users-security/src/main` is empty.

### How to work on this issue (self-contained)
- Repository: `ltoscano/carddemo-migrazione-java`. Java module of this context: `contexts/users-security/` (Maven, Java 21, Spring Boot 3.5.16). Run all commands from that directory unless stated otherwise.
- Upstream legacy source is **not** vendored here. Obtain it with: `git clone https://github.com/aws-samples/aws-mainframe-modernization-carddemo.git upstream && git -C upstream checkout 59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e` (Apache-2.0). All `path:line` references below are relative to that checkout and are linked to the exact commit.
- Analysis tooling (read-only, deterministic): `tools/legacy-analysis/` (README there). Pre-computed outputs: `analysis/` (`deps.json`, `partition.json`, `test-groups.json`, `nondeterminism.json`).
- Rules for every issue: amounts are `BigDecimal` (never `double`/`float`); keep the COBOL behaviour, do not invent idempotency or validations; stay inside the files named in this issue; if the COBOL contradicts a contract written here, stop and comment on the issue instead of guessing.
- Status label: this issue carries `todo`. Replace it with `in-progress` when you start and `done` when all acceptance criteria pass.

## Bounded context reference
- Context: `users-security` (anchor entity `USRSEC`), definition file [`contexts/users-security/context.yaml`](../context.yaml)
- Context hash (sha256 of `users-security` in `analysis/partition.json`, canonical JSON, reproduce with `python3 scripts/context_hash.py users-security`): `cc316710b790a872bac68c360a9f09285b32b4b3b1d5bb639ed3f785135c0c2f`
- `analysis/partition.json` sha256 `54b42fa669bbccc1c49a14fd2512dc87a91c28360e19d9303a4a2971ef70cb47`; `analysis/deps.json` sha256 `2ae1832e0fb86ebc6bd44deaccf61e76027ec347ba6ad1761812f17b8348f946`; `analysis/test-groups.json` sha256 `1de48d339f225374ffe8fe2f503472ecb74f8e916fd16c0b29f59e23771424f0`
- Owned entities: `USRSEC`; programs in the context: `COSGN00C`, `COUSR00C`, `COUSR01C`, `COUSR02C`, `COUSR03C`.

## Dependency-graph nodes and edges
Node ids: `CTX:` context, `PGM:` program, `ENT:` data entity, `CPY:` copybook, `TRN:` CICS transaction, `JOB:` JCL job/step. Edge kinds follow the method document (`CALL`, `XCTL`, `LINK`, `DATA-R`, `DATA-W`, `COPY`, `EXEC`). Source: `analysis/deps.json`, `analysis/partition.json`.
- Node `CTX:users-security` with 5 program nodes: `PGM:COSGN00C`, `PGM:COUSR00C`, `PGM:COUSR01C`, `PGM:COUSR02C`, `PGM:COUSR03C`.

## Cut rules applied
Rule ids are those of `docs/bounded-context-method.md` §2.2 (evidence per program in `analysis/partition-report.md`):
- `R8` - Online/batch program without owned-entity writes follows the entity bound to the domain copybooks it uses.
- `R5` - Online program writing entities of one group belongs to that context.
- `R2` - Entity group: entities written by the same online program, which is the only online writer of at least one, belong to the same group (transitive closure).
- `R4` - Owner of an entity = the context of the group that contains it (only entities with an online writer).

## Acceptance (execution compliance)
- **Acceptance command:** `acceptance/run-all.sh --issue users-security/02` (from the repository root; the issue is `done` only when it exits 0).
- Execution compliance = the Java system must reproduce, for the same inputs, what the legacy COBOL produced: (a) program output / screens, (b) resulting state of the data entities, (c) MQ messages put on the queues. The oracle is the golden recorded from the legacy program (GnuCOBOL for batch), never a hand-written expectation.
- Oracle: structural (module builds, packages, tables/keys match the copybook layouts and the golden record lengths); no behavioural oracle needed for this issue kind (`schema`).
- Characterization command: `acceptance/run-all.sh --issue users-security/02`; expected result: exit 0.

## Acceptance

- Test id: `users-security/02` (type `contract`, status `pending-golden`)
- Command: `acceptance/run-all.sh --issue users-security/02`
- Oracle: `none yet`
- Note: no ASCII fixture for USRSEC in app/data/ASCII (users are created online).
- Done when the command exits 0 with result `PASS`; `PENDING`/`BLOCKED` results always exit non-zero.

(Snippet generated by `acceptance/tools/build_manifest.py` from `acceptance/issue-links.json`.)

## Required reading
Read these before writing code (paths relative to the repository root):
- `docs/migration-plan.md` - overall plan, target architecture, issue order (rule: every issue is verified by its characterization test, see `acceptance/README.md`).
- `docs/bounded-context-method.md` - §3.1 key conventions (K1/K2); §2.3 copybook rules (C1-C3).
- `contexts/users-security/context.yaml` and `contexts/users-security/README.md` - this context's definition and minimal contract.
- `docs/inconsistencies.md` - register of legacy inconsistencies (do not replicate silently): INC-DEP-10 — CSD: same TRANSID on multiple DEFINE PROGRAM.
- `docs/open-decisions.md` - decisions D1-D18 (see next section).
- `acceptance/README.md` - how the acceptance apparatus (execution compliance) works.

## Open decisions
Decisions recorded in `docs/open-decisions.md`. All of them are decided; those marked **relevant** change how this issue is implemented and must be respected. Where a decision is not yet applied to `analysis/partition.json` (D1/R16, D6), follow the official partition and the contract stated in the decision, and comment on the issue if they conflict.
- **D5** CICS screens: characterization and parity rewrite in Java + Angular (point 11) - **relevant** (see `docs/open-decisions.md#d5` and the ADR in `docs/decisions/`)
- **D15** Global ddname -> DSN inference (point 14) - **relevant** (see `docs/open-decisions.md#d15` and the ADR in `docs/decisions/`)
- **D16** REST and event names derived from a template (point 15) - **relevant** (see `docs/open-decisions.md#d16` and the ADR in `docs/decisions/`)
- Other decisions (not flagged for this issue): D1, D2, D3, D4, D6, D7, D8, D9, D10, D11, D12, D13, D14, D17, D18.

## Worktree and labels
- Create your isolated worktree: `git worktree add ../wt/users-security-02 -b agent/users-security/02` (one worktree per agent and per issue; never share state between agents).
- Labels: `todo`, `ctx:users-security`, `kind:schema`, `locked:table-usrsec`. `locked:<contract or table>` labels mean only one open issue may hold that lock at a time.

## Dependencies (must be `done` first)
- {{dep:users-security/01}} - Bootstrap the `users-security` module on the shared core

## Status
Label `todo` (states: `todo` / `in-progress` / `done`; special: `pending-golden`, `blocked`, `close-on-publish`).
