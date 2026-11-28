---
key: kernel/01
title: Shared core library: COBOL codecs, COMMAREA session model, shared texts
labels: todo, ctx:kernel, kind:library, locked:contract-kernel
depends: 
order: 1
---
# Shared core library: COBOL codecs, COMMAREA session model, shared texts

## Objective
Create the **shared core library** (`contexts/kernel`, artifact `carddemo-kernel`) that every other bounded context depends on: COBOL data-type codecs, the CICS COMMAREA/session model, and the shared message/title/date constants.

## Context
Shared-kernel copybooks are those used by at least 3 different contexts (rule R13 of the partition method, `KERNEL_COPYBOOK_MIN_CONTEXTS=3`). Evidence: `analysis/partition.json` → `copybook_class`.

| Shared-kernel copybook | Used by contexts |
|---|---|
| `COCOM01Y` | accounts, cards, transactions, users-security, navigation |
| `COTTL01Y` | accounts, cards, transactions, users-security, navigation |
| `CSDAT01Y` | accounts, cards, transactions, users-security, navigation |
| `CSMSG01Y` | accounts, cards, transactions, users-security, navigation |
| `CSUSR01Y` | accounts, cards, users-security, navigation |
| `CVACT01Y` | accounts, branch-migration, transactions, statements-consumers, messaging |
| `CVACT02Y` | accounts, cards, branch-migration, statements-consumers |
| `CVACT03Y` | accounts, branch-migration, transactions, statements-consumers |
| `CVCUS01Y` | accounts, cards, branch-migration, statements-consumers |
| `CVTRA05Y` | accounts, branch-migration, transactions, statements-consumers |

Key facts (verified in the upstream sources):
- Amounts are `PIC S9(n)V99` in zoned DISPLAY with sign overpunch in the ASCII data files (e.g. `{` as last char of `ACCT-CURR-BAL` in `app/data/ASCII/acctdata.txt`); `COMP`/`COMP-3` appear in `CVEXPORT` and in the optional modules.
- `COCOM01Y` = `CARDDEMO-COMMAREA` (pseudo-conversational state: `CDEMO-PGM-ENTER` vs `CDEMO-PGM-REENTER`, from/to transaction and program, user id, user type `A`/`U`, current account/card ids).
- Record files: fixed-length records; the ASCII fixtures mix LF and CRLF line endings and are shorter than the declared `RECORDSIZE` (padding rule must be explicit).

## Suggested steps
1. Package `dev.migration.kernel.codec`: `ZonedDecimal` (decode/encode with overpunch, scale from the PIC, `BigDecimal`), `PackedDecimal` (`COMP-3`), `Binary` (`COMP`), `FixedRecord` (offset/length field reader driven by a copybook field table).
2. Package `dev.migration.kernel.session`: `CardDemoCommarea` mirroring `COCOM01Y` field by field, with serialization (JSON) so the conversation state is persisted between calls, not kept in thread state.
3. Package `dev.migration.kernel.text`: constants of `COTTL01Y`, `CSMSG01Y`, `CSMSG02Y`, `CSDAT01Y` (titles, messages, date layouts).
4. Add unit tests with the overpunch table (`{`=+0, `A`..`I`=+1..+9, `}`=-0, `J`..`R`=-1..-9) and boundary values.

## Acceptance criteria
- [ ] `cd contexts/kernel && mvn -q verify` is green.
- [ ] Codec test: decoding every numeric field of `app/data/ASCII/acctdata.txt` (`CVACT01Y`) and re-encoding it gives the identical bytes (round trip), and no `double`/`float` is used (`rg -n "double|float" contexts/kernel/src/main` returns nothing).
- [ ] `CardDemoCommarea` JSON round-trip test keeps all fields of `COCOM01Y` (field list from `analysis/deps.json` → `copybooks.COCOM01Y.fields`).
- [ ] Public API documented in `contexts/kernel/README.md`.

### How to work on this issue (self-contained)
- Repository: `ltoscano/carddemo-migrazione-java`. Java module of this context: `contexts/kernel/` (Maven, Java 21, Spring Boot 3.5.16). Run all commands from that directory unless stated otherwise.
- Upstream legacy source is **not** vendored here. Obtain it with: `git clone https://github.com/aws-samples/aws-mainframe-modernization-carddemo.git upstream && git -C upstream checkout 59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e` (Apache-2.0). All `path:line` references below are relative to that checkout and are linked to the exact commit.
- Analysis tooling (read-only, deterministic): `tools/legacy-analysis/` (README there). Pre-computed outputs: `analysis/` (`deps.json`, `partition.json`, `test-groups.json`, `nondeterminism.json`).
- Rules for every issue: amounts are `BigDecimal` (never `double`/`float`); keep the COBOL behaviour, do not invent idempotency or validations; stay inside the files named in this issue; if the COBOL contradicts a contract written here, stop and comment on the issue instead of guessing.
- Status label: this issue carries `todo`. Replace it with `in-progress` when you start and `done` when all acceptance criteria pass.

## Bounded context reference
- Context: `kernel` (anchor entity `kernel`), definition file [`contexts/kernel/context.yaml`](../context.yaml)
- Context hash (sha256 of `kernel` in `analysis/partition.json`, canonical JSON, reproduce with `python3 scripts/context_hash.py kernel`): `51c642b3b5d088af0043b2dadf3da8db2fea1f961ee4c41e86a86e6e5761e0d6`
- `analysis/partition.json` sha256 `54b42fa669bbccc1c49a14fd2512dc87a91c28360e19d9303a4a2971ef70cb47`; `analysis/deps.json` sha256 `2ae1832e0fb86ebc6bd44deaccf61e76027ec347ba6ad1761812f17b8348f946`; `analysis/test-groups.json` sha256 `1de48d339f225374ffe8fe2f503472ecb74f8e916fd16c0b29f59e23771424f0`
- Owned entities: none; programs in the context: `COBSWAIT`, `CSUTLDTC`.

## Dependency-graph nodes and edges
Node ids: `CTX:` context, `PGM:` program, `ENT:` data entity, `CPY:` copybook, `TRN:` CICS transaction, `JOB:` JCL job/step. Edge kinds follow the method document (`CALL`, `XCTL`, `LINK`, `DATA-R`, `DATA-W`, `COPY`, `EXEC`). Source: `analysis/deps.json`, `analysis/partition.json`.
- Node `CTX:kernel` with 2 program nodes: `PGM:COBSWAIT`, `PGM:CSUTLDTC`.
- Cross-context edge `CALL`: `PGM:CORPT00C` (`CTX:transactions`) -> `PGM:CSUTLDTC` (`CTX:kernel`), `app/cbl/CORPT00C.cbl:392`.
- Cross-context edge `CALL`: `PGM:COTRN02C` (`CTX:transactions`) -> `PGM:CSUTLDTC` (`CTX:kernel`), `app/cbl/COTRN02C.cbl:393`.

## Cut rules applied
Rule ids are those of `docs/bounded-context-method.md` §2.2 (evidence per program in `analysis/partition-report.md`):
- `R10` - Other batch (writes, or touches >= 2 groups, or none) goes to the batch context.

## Acceptance (execution compliance)
- **Acceptance command:** `acceptance/run-all.sh --issue kernel/01` (from the repository root; the issue is `done` only when it exits 0).
- Execution compliance = the Java system must reproduce, for the same inputs, what the legacy COBOL produced: (a) program output / screens, (b) resulting state of the data entities, (c) MQ messages put on the queues. The oracle is the golden recorded from the legacy program (GnuCOBOL for batch), never a hand-written expectation.
- Oracle: structural (module builds, packages, tables/keys match the copybook layouts and the golden record lengths); no behavioural oracle needed for this issue kind (`lib`).
- Characterization command: `acceptance/run-all.sh --issue kernel/01`; expected result: exit 0.

## Acceptance

- Test id: `kernel/01` (type `unit`, status `ready`)
- Command: `acceptance/run-all.sh --issue kernel/01`
- Oracle: `none yet`
- Compares: module builds, module tests green
- Done when the command exits 0 with result `PASS`; `PENDING`/`BLOCKED` results always exit non-zero.

(Snippet generated by `acceptance/tools/build_manifest.py` from `acceptance/issue-links.json`.)

## Required reading
Read these before writing code (paths relative to the repository root):
- `docs/migration-plan.md` - overall plan, target architecture, issue order (rule: every issue is verified by its characterization test, see `acceptance/README.md`).
- `docs/bounded-context-method.md` - §3 Shared core; §3.1 data contracts; §3.2 session contract.
- `contexts/kernel/context.yaml` and `contexts/kernel/README.md` - this context's definition and minimal contract.
- `docs/inconsistencies.md` - register of legacy inconsistencies (do not replicate silently): INC-NAM-02 — Naming prefixes not respected.
- `docs/open-decisions.md` - decisions D1-D18 (see next section).
- `acceptance/README.md` - how the acceptance apparatus (execution compliance) works.

## Open decisions
Decisions recorded in `docs/open-decisions.md`. All of them are decided; those marked **relevant** change how this issue is implemented and must be respected. Where a decision is not yet applied to `analysis/partition.json` (D1/R16, D6), follow the official partition and the contract stated in the decision, and comment on the issue if they conflict.
- **D7** `S9(10)V99` overpunch and message code page (point 17, signs part) - **relevant** (see `docs/open-decisions.md#d7` and the ADR in `docs/decisions/`)
- **D11** "Batch/report" as a context? (point 6) - **relevant** (see `docs/open-decisions.md#d11` and the ADR in `docs/decisions/`)
- **D14** Assembler and external services (point 13) - **relevant** (see `docs/open-decisions.md#d14` and the ADR in `docs/decisions/`)
- Other decisions (not flagged for this issue): D1, D2, D3, D4, D5, D6, D8, D9, D10, D12, D13, D15, D16, D17, D18.

## Worktree and labels
- Create your isolated worktree: `git worktree add ../wt/kernel-01 -b agent/kernel/01` (one worktree per agent and per issue; never share state between agents).
- Labels: `todo`, `ctx:kernel`, `kind:library`, `locked:contract-kernel`. `locked:<contract or table>` labels mean only one open issue may hold that lock at a time.

## Dependencies (must be `done` first)
- none

## Status
Label `todo` (states: `todo` / `in-progress` / `done`; special: `pending-golden`, `blocked`, `close-on-publish`).
