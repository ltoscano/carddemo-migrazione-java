# carddemo-migrazione-java

Migration of the AWS **CardDemo** COBOL/CICS/VSAM mainframe application to Java, split into **bounded contexts**: method, reproducible analysis, an issue backlog meant to be executed by implementing agents, and two tested skeletons.

> Paper: forthcoming on Zenodo.

Status: **local draft, not yet published.** The GitHub repository and its issues are created only by `scripts/publish.sh`, after the explicit confirmation of the repository owner.

## Upstream

- Legacy application: [aws-samples/aws-mainframe-modernization-carddemo](https://github.com/aws-samples/aws-mainframe-modernization-carddemo), commit `59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e` (short `59cc6c2`, 2025-10-16). It is **not vendored** here: clone it next to this repository (`git clone https://github.com/aws-samples/aws-mainframe-modernization-carddemo upstream && git -C upstream checkout 59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e`; the folder `upstream/` is git-ignored).
- License: the upstream code is Apache-2.0; this repository is Apache-2.0 too (see `LICENSE`). Quotations of COBOL/JCL/BMS in the documents and in the test fixtures are taken from the upstream and keep its license and copyright (Amazon.com, Inc. or its affiliates).

## What is in the repository

| Path | Content |
|---|---|
| `docs/migration-plan.md` | Overall migration plan (target architecture, waves, risks). Section 2b states the execution-compliance rule. |
| `docs/bounded-context-method.md` | The method: how the COBOL application is split into bounded contexts (rules R0..R16, metrics, test strategy, how to repeat). |
| `docs/bounded-contexts.md` | Result of the partition on CardDemo (generated tables + open points). |
| `docs/mq-analysis.md` | Analysis of MQ usage in the repository (only two optional modules use it). |
| `docs/inconsistencies.md` | Register of the 44 legacy inconsistencies (`INC-*`); issues link the relevant ones. |
| `docs/open-decisions.md`, `docs/decisions/` | Decisions D1-D18 (translated decision document, all decided) and architecture decision records (ADR-0001..0005). |
| `analysis/` | Deterministic outputs of the analysis tool (`deps.json`, `partition.json`, `test-groups.json`, `nondeterminism.*`, reports). |
| `tools/legacy-analysis/` | `legacyscan`: static analyzer and partitioner (reusable on other legacy repositories). |
| `tools/bc-method/` | Independent first implementation of the method (partitioner, BMS field extractor, screen comparison, golden generator, `repeat.sh`). |
| `contexts/<context>/` | One folder per bounded context (9): `README.md`, `ROADMAP.md`, `context.yaml` (definition + hash), `issues/` (the backlog), and a Maven module. |
| `ROADMAP.md`, `issues-index.json` | Global execution order (topological) and machine-readable index of the issues. |
| `scripts/` | Backlog generator, coverage audit, `publish.sh` (creates repo, labels, issues). |
| `acceptance/` | Acceptance harness (`acceptance/run-all.sh --issue <id>`): one test per issue, 7 recorded goldens (`CBACT01C`, `CBACT02C`, `CBACT03C`, `CBACT04C`, `CBCUS01C`, `CBTRN02C`, `COACCT01`), XA/Artemis/PostgreSQL scenario, `issue-links.json` snippets. Included in the publication; `acceptance/reports/` is never committed. |

### The nine bounded contexts

`accounts`, `branch-migration`, `cards`, `kernel` (shared core), `messaging`, `navigation`, `statements-consumers`, `transactions`, `users-security`. Each folder `contexts/<context>/` is a Maven module (Java 21, Spring Boot 3.5.16, package `dev.migration.<context>`). The context definition is `contexts/<context>/context.yaml`; its `hash` is the sha256 of the canonical JSON of the context as in `analysis/partition.json` (`python3 scripts/context_hash.py <context>`), and every issue quotes it.

## Method in brief

1. **Extraction** of dependencies from COBOL, copybooks, BMS, JCL, CSD, Control-M (`tools/legacy-analysis`).
2. **Partition driven by data ownership**: a VSAM entity belongs to the context of its writers; programs follow the data they write or read; batch programs follow the data owner. Deterministic rules R0..R16, evidence as `file:line`.
3. **Minimal contracts** per context (published/consumed entities, fields from copybooks).
4. **Characterization tests** against golden fixtures recorded once from the legacy COBOL (GnuCOBOL), with masking of non-deterministic parts.
5. **Execution compliance**: every issue is accepted only if `acceptance/run-all.sh --issue <id>` exits 0, i.e. the Java system reproduces output, data state and MQ messages of the legacy golden. Goldens that cannot be generated (write-batch programs without a verified run, CICS screens, MQ programs) are `pending-golden` or `blocked` issues; no golden is invented.

Details: `docs/bounded-context-method.md`.

## How to repeat the analysis

```
git clone https://github.com/aws-samples/aws-mainframe-modernization-carddemo upstream
git -C upstream checkout 59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e
cd tools/legacy-analysis
python3 -m legacyscan all --repo ../../upstream --config configs/carddemo.yaml --out /tmp/out   # needs python3, PyYAML, ripgrep
cmp /tmp/out/partition.json ../../analysis/partition.json && cmp /tmp/out/deps.json ../../analysis/deps.json   # byte-identical
cd ../.. && bash tools/bc-method/repeat.sh upstream /tmp/bc-out        # all verifiable steps of the method (needs cobc, networkx)
python3 scripts/build_backlog.py --analysis analysis --upstream upstream --inconsistencies docs/inconsistencies.md --out .   # regenerates issues/, ROADMAPs, context.yaml
python3 scripts/audit_coverage.py                                       # coverage audit of the backlog (exit 1 if a gap exists)
```

## Backlog

203 issues (one file per issue under `contexts/<context>/issues/`), in topological order (`ROADMAP.md`, `issues-index.json`):

| Context | Issues |
|---|---:|
| kernel | 19 |
| accounts | 41 |
| branch-migration | 15 |
| cards | 22 |
| messaging | 9 |
| navigation | 18 |
| statements-consumers | 7 |
| transactions | 49 |
| users-security | 23 |

Every issue contains: bounded-context reference with hash, dependency-graph nodes and edges, cut rules applied, acceptance (command `acceptance/run-all.sh --issue <id>` and expected result), required reading, open decisions to respect, the worktree command (`git worktree add ../wt/<issue> -b agent/<ctx>/<issue>`), labels (`ctx:<id>`, `kind:*`, status, `locked:<contract or table>`) and dependencies. Status labels: `todo`, `in-progress`, `done`, `pending-golden`, `blocked`, `close-on-publish`.

Coverage: every one of the 31 base programs plus the two in-scope optional programs (`COACCT01`, `CODATE01`), every copybook, every VSAM entity (including `TRXFL`), every context contract, every base JCL job and scheduler entry, and every BMS map has an issue; `scripts/audit_coverage.py` checks it. CICS screens are parity-rewrite issues (Java REST back end + Angular front end, see ADR-0001), **two per BMS map**: a *screen* issue (fields and layout; oracle = the BMS map in `analysis/bms_fields.tsv`, acceptance test `ui-layout`, executable today) and a *behaviour* issue (messages, validations, PF keys, navigation; no oracle until the CICS programs can be run, `blocked-by-D5`).

## Java skeletons: tested ones kept, duplication flagged

Two independent Java skeletons were produced during the work: a first one generated by `scripts/build_backlog.py` (package `com.carddemo.*`, untested) and a **tested** one (package `dev.migration`) for `cards` and `messaging`. They duplicate each other for those two contexts. **This repository keeps the tested skeletons** (`contexts/cards`, `contexts/messaging`, described in their `SKELETON.md`); the generator now produces only a minimal module for the other seven contexts, with the same package convention. Nothing was deleted from the original working folders.

- `contexts/cards`: Spring Boot 3.5.16, 18 tests, 17 pass, 1 skipped (disabled PF-key/BMS characterization stub).
- `contexts/messaging`: Spring JMS, Narayana 3.5.0 (JTA/XA), Artemis 2.44.0, PostgreSQL 17: 9/9 tests with XA on. Its `docker-compose.yml` was **executed unchanged** on 2026-11-28 (12:18-12:20 Europe/Rome): `postgres:17` (17.12) and `apache/activemq-artemis:2.44.0`; with XA on 9/9 tests pass, with XA off the two rollback tests fail (3 and 7 leftover rows), which is the negative control. The XA test is a *target pattern*, not an equivalence with the legacy (the legacy MQ programs have no UPDATE to tie to the PUT).

## Declared deviation from the method

The method requires **issues before code** (`docs/bounded-context-method.md`, §9.2). The two skeletons above were written before their issues existed. They are tracked retroactively: the issues covered by the skeletons are labelled `close-on-publish` (and `done`); `scripts/publish.sh` opens and immediately closes them with a comment that links the commit, quoting *"tracked retroactively: deviation from method (issues before code, §9.2)"*. Issues for the parts that remain (online ports, contracts, characterization suites) stay `todo`.

## Publishing

`scripts/publish.sh --dry-run` prints everything that would happen (repository, push, labels, issues in topological order, issues to close) without changing anything. A real run needs the explicit confirmation of the owner. `acceptance/` is included (the script refuses if `acceptance/README.md` lacks the section *Execution compliance*; `--exclude-acceptance` leaves it out); `acceptance/reports/`, `target/` and `__pycache__/` are never committed. After any change of the backlog, `scripts/build_backlog.py` re-runs `python3 acceptance/tools/build_manifest.py` (otherwise `run-all.sh` reports drift and exits 1).

## Open points

- Decisions D1-D18 are decided (`docs/open-decisions.md`, ADR-0001..0005). D1 (rule R16 moves only `CBTRN02C` to `cross-context-writers`) and D6 (CARDXREF as shared read-only reference) are **not yet applied** to the official `analysis/partition.json`; applying them needs an explicit recalculation run and a regenerated backlog.
- Goldens: 7 are recorded under `acceptance/golden/` (`CBACT01C`, `CBACT02C`, `CBACT03C`, `CBACT04C`, `CBCUS01C`, `CBTRN02C` with GnuCOBOL 3.2.0; `COACCT01` with recorded CICS/MQ stubs, so it is a stub-based golden, not a real MQ capture). The other batch programs are `pending-golden`, the CICS screens and `CODATE01` are `pending-golden`/`blocked` (acceptance statuses: `ready` 88, `pending-golden` 65, `blocked-by-D5` 50 tests; backlog labels: see `ROADMAP.md`).
- Acceptance statuses in `acceptance/issue-links.json` (generated) and the backlog labels use different criteria (the harness counts a test `ready` when it can run now; the label describes the issue's own deliverable): they are not required to coincide.
- `analysis/partition.json` is the official output of the analysis; the experimental rule R16 is not applied to it (D1).
