---
key: navigation/12
title: PF-key sequence simulator and BMS-vs-REST screen comparison
labels: todo, ctx:navigation, kind:test
depends: messaging/03, accounts/11, accounts/06, navigation/03, transactions/13, cards/04, cards/05, cards/07, messaging/04, navigation/04, transactions/08, users-security/04, transactions/09, transactions/10, transactions/14, users-security/05, users-security/06, users-security/07, users-security/08
order: 181
---
# PF-key sequence simulator and BMS-vs-REST screen comparison

## Objective
Create the PF-key sequence simulator and compare the BMS screens produced by the legacy transactions with the REST responses of the Java services.

## Context
- Online programs (19): `COACCT01`, `COACTUPC`, `COACTVWC`, `COADM01C`, `COBIL00C`, `COCRDLIC`, `COCRDSLC`, `COCRDUPC`, `CODATE01`, `COMEN01C`, `CORPT00C`, `COSGN00C`, `COTRN00C`, `COTRN01C`, `COTRN02C`, `COUSR00C`, `COUSR01C`, `COUSR02C`, `COUSR03C`; transactions: `CA00`→`COADM01C`, `CAUP`→`COACTUPC`, `CAVW`→`COACTVWC`, `CB00`→`COBIL00C`, `CC00`→`COSGN00C`, `CCDL`→`COCRDSLC`, `CCLI`→`COCRDLIC`, `CCUP`→`COCRDUPC`, `CDRA`→`COACCT01`, `CDRD`→`CODATE01`, `CDV1`→`COCRDSEC`, `CM00`→`COMEN01C`, `CPVD`→`COPAUS1C`, `CR00`→`CORPT00C`, `CT00`→`COTRN00C`, `CT01`→`COTRN01C`, `CT02`→`COTRN02C`, `CTLI`→`COTRTLIC`, `CU00`→`COUSR00C`, `CU01`→`COUSR01C`, `CU02`→`COUSR02C`, `CU03`→`COUSR03C`.
- A sequence is a list of (transaction id, aid key, input fields); the expected screen is a map name + field values. BMS maps: [`app/bms`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/bms); map copybooks in [`app/cpy-bms`](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cpy-bms).
- The CICS online side cannot be run with GnuCOBOL alone: the legacy screens must come from a CICS emulator or from recorded sessions (open point; do not fabricate expected screens).

## Suggested steps
1. Define the sequence format (JSON) and a Java runner `PfKeyScript` that calls `POST /api/v1/cics/<transid>` for each step, carrying the `commarea`.
2. Define the screen format: map name + field → value, from the `…O` fields of the map copybook.
3. If recorded legacy screens are available, compare field by field; otherwise commit the script with the sequence list and mark the comparison `@Disabled("legacy screens missing")`.

## Acceptance criteria
- [ ] `mvn -q -Dtest='PfKeyScript*Test' test` is green on at least the sign-on → menu → logout sequence executed against the Java services.
- [ ] The sequence file and runner are versioned and runnable with one documented command.

### How to work on this issue (self-contained)
- Repository: `ltoscano/carddemo-migrazione-java`. Java module of this context: `contexts/navigation/` (Maven, Java 21, Spring Boot 3.5.16). Run all commands from that directory unless stated otherwise.
- Upstream legacy source is **not** vendored here. Obtain it with: `git clone https://github.com/aws-samples/aws-mainframe-modernization-carddemo.git upstream && git -C upstream checkout 59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e` (Apache-2.0). All `path:line` references below are relative to that checkout and are linked to the exact commit.
- Analysis tooling (read-only, deterministic): `tools/legacy-analysis/` (README there). Pre-computed outputs: `analysis/` (`deps.json`, `partition.json`, `test-groups.json`, `nondeterminism.json`).
- Rules for every issue: amounts are `BigDecimal` (never `double`/`float`); keep the COBOL behaviour, do not invent idempotency or validations; stay inside the files named in this issue; if the COBOL contradicts a contract written here, stop and comment on the issue instead of guessing.
- Status label: this issue carries `todo`. Replace it with `in-progress` when you start and `done` when all acceptance criteria pass.

## Bounded context reference
- Context: `navigation` (anchor entity `navigation`), definition file [`contexts/navigation/context.yaml`](../context.yaml)
- Context hash (sha256 of `navigation` in `analysis/partition.json`, canonical JSON, reproduce with `python3 scripts/context_hash.py navigation`): `334aac6dd5b86fb238bc3f8656d90b58dbe32432979eee394bb1774c107dca2d`
- `analysis/partition.json` sha256 `54b42fa669bbccc1c49a14fd2512dc87a91c28360e19d9303a4a2971ef70cb47`; `analysis/deps.json` sha256 `2ae1832e0fb86ebc6bd44deaccf61e76027ec347ba6ad1761812f17b8348f946`; `analysis/test-groups.json` sha256 `1de48d339f225374ffe8fe2f503472ecb74f8e916fd16c0b29f59e23771424f0`
- Owned entities: none; programs in the context: `COADM01C`, `COMEN01C`.

## Dependency-graph nodes and edges
Node ids: `CTX:` context, `PGM:` program, `ENT:` data entity, `CPY:` copybook, `TRN:` CICS transaction, `JOB:` JCL job/step. Edge kinds follow the method document (`CALL`, `XCTL`, `LINK`, `DATA-R`, `DATA-W`, `COPY`, `EXEC`). Source: `analysis/deps.json`, `analysis/partition.json`.
- Node `CTX:navigation` with 2 program nodes: `PGM:COADM01C`, `PGM:COMEN01C`.
- Cross-context edge `XCTL`: `PGM:COACTUPC` (`CTX:accounts`) -> `PGM:COMEN01C` (`CTX:navigation`), `app/cbl/COACTUPC.cbl:956`.
- Cross-context edge `XCTL`: `PGM:COACTVWC` (`CTX:accounts`) -> `PGM:COMEN01C` (`CTX:navigation`), `app/cbl/COACTVWC.cbl:349`.
- Cross-context edge `XCTL`: `PGM:COADM01C` (`CTX:navigation`) -> `PGM:COSGN00C` (`CTX:users-security`), `app/cbl/COADM01C.cbl:145`.
- Cross-context edge `XCTL`: `PGM:COADM01C` (`CTX:navigation`) -> `PGM:COUSR00C` (`CTX:users-security`), `app/cbl/COADM01C.cbl:145`.
- Cross-context edge `XCTL`: `PGM:COADM01C` (`CTX:navigation`) -> `PGM:COUSR01C` (`CTX:users-security`), `app/cbl/COADM01C.cbl:145`.
- Cross-context edge `XCTL`: `PGM:COADM01C` (`CTX:navigation`) -> `PGM:COUSR02C` (`CTX:users-security`), `app/cbl/COADM01C.cbl:145`.
- Cross-context edge `XCTL`: `PGM:COADM01C` (`CTX:navigation`) -> `PGM:COUSR03C` (`CTX:users-security`), `app/cbl/COADM01C.cbl:145`.
- Cross-context edge `XCTL`: `PGM:COBIL00C` (`CTX:transactions`) -> `PGM:COMEN01C` (`CTX:navigation`), `app/cbl/COBIL00C.cbl:281`.
- Cross-context edge `XCTL`: `PGM:COCRDLIC` (`CTX:cards`) -> `PGM:COMEN01C` (`CTX:navigation`), `app/cbl/COCRDLIC.cbl:402`.
- Cross-context edge `XCTL`: `PGM:COCRDSLC` (`CTX:cards`) -> `PGM:COMEN01C` (`CTX:navigation`), `app/cbl/COCRDSLC.cbl:331`.
- Cross-context edge `XCTL`: `PGM:COCRDUPC` (`CTX:cards`) -> `PGM:COMEN01C` (`CTX:navigation`), `app/cbl/COCRDUPC.cbl:473`.
- Cross-context edge `XCTL`: `PGM:COMEN01C` (`CTX:navigation`) -> `PGM:COACTUPC` (`CTX:accounts`), `app/cbl/COMEN01C.cbl:156`.
- Cross-context edge `XCTL`: `PGM:COMEN01C` (`CTX:navigation`) -> `PGM:COACTVWC` (`CTX:accounts`), `app/cbl/COMEN01C.cbl:156`.
- Cross-context edge `XCTL`: `PGM:COMEN01C` (`CTX:navigation`) -> `PGM:COBIL00C` (`CTX:transactions`), `app/cbl/COMEN01C.cbl:156`.
- Cross-context edge `XCTL`: `PGM:COMEN01C` (`CTX:navigation`) -> `PGM:COCRDLIC` (`CTX:cards`), `app/cbl/COMEN01C.cbl:156`.
- Cross-context edge `XCTL`: `PGM:COMEN01C` (`CTX:navigation`) -> `PGM:COCRDSLC` (`CTX:cards`), `app/cbl/COMEN01C.cbl:156`.
- Cross-context edge `XCTL`: `PGM:COMEN01C` (`CTX:navigation`) -> `PGM:COCRDUPC` (`CTX:cards`), `app/cbl/COMEN01C.cbl:156`.
- Cross-context edge `XCTL`: `PGM:COMEN01C` (`CTX:navigation`) -> `PGM:CORPT00C` (`CTX:transactions`), `app/cbl/COMEN01C.cbl:156`.
- Cross-context edge `XCTL`: `PGM:COMEN01C` (`CTX:navigation`) -> `PGM:COSGN00C` (`CTX:users-security`), `app/cbl/COMEN01C.cbl:156`.
- Cross-context edge `XCTL`: `PGM:COMEN01C` (`CTX:navigation`) -> `PGM:COTRN00C` (`CTX:transactions`), `app/cbl/COMEN01C.cbl:156`.
- Cross-context edge `XCTL`: `PGM:COMEN01C` (`CTX:navigation`) -> `PGM:COTRN01C` (`CTX:transactions`), `app/cbl/COMEN01C.cbl:156`.
- Cross-context edge `XCTL`: `PGM:COMEN01C` (`CTX:navigation`) -> `PGM:COTRN02C` (`CTX:transactions`), `app/cbl/COMEN01C.cbl:156`.
- Cross-context edge `XCTL`: `PGM:CORPT00C` (`CTX:transactions`) -> `PGM:COMEN01C` (`CTX:navigation`), `app/cbl/CORPT00C.cbl:548`.
- Cross-context edge `XCTL`: `PGM:COSGN00C` (`CTX:users-security`) -> `PGM:COADM01C` (`CTX:navigation`), `app/cbl/COSGN00C.cbl:231`.
- Cross-context edge `XCTL`: `PGM:COSGN00C` (`CTX:users-security`) -> `PGM:COMEN01C` (`CTX:navigation`), `app/cbl/COSGN00C.cbl:231`.
- Cross-context edge `XCTL`: `PGM:COTRN00C` (`CTX:transactions`) -> `PGM:COMEN01C` (`CTX:navigation`), `app/cbl/COTRN00C.cbl:192`.
- Cross-context edge `XCTL`: `PGM:COTRN01C` (`CTX:transactions`) -> `PGM:COMEN01C` (`CTX:navigation`), `app/cbl/COTRN01C.cbl:205`.
- Cross-context edge `XCTL`: `PGM:COTRN02C` (`CTX:transactions`) -> `PGM:COMEN01C` (`CTX:navigation`), `app/cbl/COTRN02C.cbl:508`.
- Cross-context edge `XCTL`: `PGM:COUSR00C` (`CTX:users-security`) -> `PGM:COADM01C` (`CTX:navigation`), `app/cbl/COUSR00C.cbl:196`.
- Cross-context edge `XCTL`: `PGM:COUSR01C` (`CTX:users-security`) -> `PGM:COADM01C` (`CTX:navigation`), `app/cbl/COUSR01C.cbl:175`.
- Cross-context edge `XCTL`: `PGM:COUSR02C` (`CTX:users-security`) -> `PGM:COADM01C` (`CTX:navigation`), `app/cbl/COUSR02C.cbl:258`.
- Cross-context edge `XCTL`: `PGM:COUSR03C` (`CTX:users-security`) -> `PGM:COADM01C` (`CTX:navigation`), `app/cbl/COUSR03C.cbl:205`.

## Cut rules applied
Rule ids are those of `docs/bounded-context-method.md` §2.2 (evidence per program in `analysis/partition-report.md`):
- `R7` - Dispatcher (zero entities, XCTL to >= 3 programs) belongs to the context of the program reached by the entry transaction.

## Acceptance (execution compliance)
- **Acceptance command:** `acceptance/run-all.sh --issue navigation/12` (from the repository root; the issue is `done` only when it exits 0).
- Execution compliance = the Java system must reproduce, for the same inputs, what the legacy COBOL produced: (a) program output / screens, (b) resulting state of the data entities, (c) MQ messages put on the queues. The oracle is the golden recorded from the legacy program (GnuCOBOL for batch), never a hand-written expectation.
- Oracle: the golden fixtures of the programs involved (see the dependencies of this issue); the test compares program output, data state (entities written by the programs involved) and MQ messages with the golden.
- Characterization command: `acceptance/run-all.sh --issue navigation/12`; expected result: exit 0 and a per-fixture report with no difference.

## Acceptance

- Test id: `navigation/12` (type `golden-online`, status `blocked-by-D5`)
- Command: `acceptance/run-all.sh --issue navigation/12`
- Oracle: `none yet`
- Note: online flow: needs CICS screen goldens (D5).
- Done when the command exits 0 with result `PASS`; `PENDING`/`BLOCKED` results always exit non-zero.

(Snippet generated by `acceptance/tools/build_manifest.py` from `acceptance/issue-links.json`.)

## Required reading
Read these before writing code (paths relative to the repository root):
- `docs/migration-plan.md` - overall plan, target architecture, issue order (rule: every issue is verified by its characterization test, see `acceptance/README.md`).
- `docs/bounded-context-method.md` - §6.2 level 3 end-to-end flows (T6); §6.5 online transactions.
- `contexts/navigation/context.yaml` and `contexts/navigation/README.md` - this context's definition and minimal contract.
- `docs/inconsistencies.md` - register of legacy inconsistencies (do not replicate silently): INC-DOC-08 — README: the base admin menu (COADM01C) is labelled as an optional Db2 module; INC-DEP-08 — The admin menu performs XCTL to optional programs without an installation check.
- `docs/open-decisions.md` - decisions D1-D18 (see next section).
- `acceptance/README.md` - how the acceptance apparatus (execution compliance) works.

## Open decisions
Decisions recorded in `docs/open-decisions.md`. All of them are decided; those marked **relevant** change how this issue is implemented and must be respected. Where a decision is not yet applied to `analysis/partition.json` (D1/R16, D6), follow the official partition and the contract stated in the decision, and comment on the issue if they conflict.
- **D5** CICS screens: characterization and parity rewrite in Java + Angular (point 11) - **relevant** (see `docs/open-decisions.md#d5` and the ADR in `docs/decisions/`)
- **D10** Threshold sensitivity (point 4) - **relevant** (see `docs/open-decisions.md#d10` and the ADR in `docs/decisions/`)
- **D16** REST and event names derived from a template (point 15) - **relevant** (see `docs/open-decisions.md#d16` and the ADR in `docs/decisions/`)
- Other decisions (not flagged for this issue): D1, D2, D3, D4, D6, D7, D8, D9, D11, D12, D13, D14, D15, D17, D18.

## Worktree and labels
- Create your isolated worktree: `git worktree add ../wt/navigation-12 -b agent/navigation/12` (one worktree per agent and per issue; never share state between agents).
- Labels: `todo`, `ctx:navigation`, `kind:test`. `locked:<contract or table>` labels mean only one open issue may hold that lock at a time.

## Dependencies (must be `done` first)
- {{dep:messaging/03}} - Port `COACCT01` (MQ-triggered CICS program)
- {{dep:accounts/11}} - Port `COACTUPC` - Accept and process ACCOUNT UPDATE                *
- {{dep:accounts/06}} - Port `COACTVWC` - Accept and process Account View request          *
- {{dep:navigation/03}} - Port `COADM01C` - Admin Menu for Admin users
- {{dep:transactions/13}} - Port `COBIL00C` - Bill Payment
- {{dep:cards/04}} - Port `COCRDLIC` - List Credit Cards a) All cards if no context passed and
- {{dep:cards/05}} - Port `COCRDSLC` - Accept and process credit card detail request    *
- {{dep:cards/07}} - Port `COCRDUPC` - Accept and process credit card detail request    *
- {{dep:messaging/04}} - Port `CODATE01` (MQ-triggered CICS program)
- {{dep:navigation/04}} - Port `COMEN01C` - Main Menu for the Regular users
- {{dep:transactions/08}} - Port `CORPT00C` - Print Transaction reports by submitting batch job from
- {{dep:users-security/04}} - Port `COSGN00C` - Signon Screen for the CardDemo Application
- {{dep:transactions/09}} - Port `COTRN00C` - List Transactions from TRANSACT file
- {{dep:transactions/10}} - Port `COTRN01C` - View a Transaction from TRANSACT file
- {{dep:transactions/14}} - Port `COTRN02C` - Add a new Transaction to TRANSACT file
- {{dep:users-security/05}} - Port `COUSR00C` - List all users from USRSEC file
- {{dep:users-security/06}} - Port `COUSR01C` - Add a new Regular/Admin user to USRSEC file
- {{dep:users-security/07}} - Port `COUSR02C` - Update a user in USRSEC file
- {{dep:users-security/08}} - Port `COUSR03C` - Delete a user from USRSEC file

## Status
Label `todo` (states: `todo` / `in-progress` / `done`; special: `pending-golden`, `blocked`, `close-on-publish`).
