---
key: users-security/11
title: Golden screens for `users-security` (CICS capture, blocked)
labels: blocked, ctx:users-security, kind:golden
depends: users-security/01
order: 48
---
# Golden screens for `users-security` (CICS capture, blocked)

## Objective
Capture, when a CICS runtime becomes available, the legacy 3270 screens (BMS output per map) for the online transactions of `users-security` and store them as golden screens; until then this issue documents the gap.

## Context
- Online programs: `COSGN00C`, `COUSR00C`, `COUSR01C`, `COUSR02C`, `COUSR03C`; BMS maps: `COSGN00`, `COUSR00`, `COUSR01`, `COUSR02`, `COUSR03`.
- GnuCOBOL does not run `EXEC CICS` (method document §6.0/§6.5). Candidate runtimes: QWICS, OpenKicks, Rocket/Micro Focus Enterprise Server, UniKix, AWS Mainframe Modernization; none was tried with CardDemo. Acceptance criterion for the first attempt: transaction `CC00` (login) produces map `COSGN0A` with its 11 fields and an empty error message for a valid user.
- Status: **`blocked`** - no executable oracle exists. Do **not** write expected screens by hand. The UI-parity issues of this context use the static oracle (BMS definitions) until this issue is unblocked.

## Suggested steps
1. Decide the CICS runtime (open decision) and install it outside CI.
2. Record, per transaction, the sequences of (transid, AID key, input fields) and the resulting screens as JSON (`golden-screens/<MAP>/<scenario>.json`, same field names as `analysis/bms_fields.tsv`).
3. Commit with SHA-256 manifest; mask the date/time header fields (`CURDATE`, `CURTIME`) with an anchored regex.

## Acceptance criteria
- [ ] For each map in the list above there is at least one recorded scenario per PF key listed in the corresponding UI issue.
- [ ] `sha256sum -c` over the screen fixtures passes; the replay of the recording on the same runtime gives identical screens.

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
- **Acceptance command:** `acceptance/run-all.sh --issue users-security/11` (from the repository root; the issue is `done` only when it exits 0).
- Execution compliance = the Java system must reproduce, for the same inputs, what the legacy COBOL produced: (a) program output / screens, (b) resulting state of the data entities, (c) MQ messages put on the queues. The oracle is the golden recorded from the legacy program (GnuCOBOL for batch), never a hand-written expectation.
- Oracle class **B - golden creation issue**: record the COBOL output once with GnuCOBOL (`tools/legacy-analysis`: `python3 -m legacyscan golden --repo <upstream> --config tools/legacy-analysis/configs/carddemo.yaml --out <out>`); expected result: two consecutive runs give an identical `MANIFEST.sha256`; fixtures committed under `contexts/users-security/src/test/resources/golden/` and never regenerated by CI.
- Characterization command: `acceptance/run-all.sh --issue users-security/11`; expected result: manifest hash recomputed from the files equals the committed one.

## Acceptance

- Test id: `users-security/11` (type `golden-online`, status `blocked-by-D5`)
- Command: `acceptance/run-all.sh --issue users-security/11`
- Oracle: `none yet`
- Note: CICS screen capture (3270/emulator) not available; see decision D5.
- Done when the command exits 0 with result `PASS`; `PENDING`/`BLOCKED` results always exit non-zero.

(Snippet generated by `acceptance/tools/build_manifest.py` from `acceptance/issue-links.json`.)

## Required reading
Read these before writing code (paths relative to the repository root):
- `docs/migration-plan.md` - overall plan, target architecture, issue order (rule: every issue is verified by its characterization test, see `acceptance/README.md`).
- `docs/bounded-context-method.md` - §6.3 Golden fixtures; §6.4 non-deterministic parts and masks.
- `contexts/users-security/context.yaml` and `contexts/users-security/README.md` - this context's definition and minimal contract.
- `docs/inconsistencies.md` - register of legacy inconsistencies (do not replicate silently): INC-DEP-10 — CSD: same TRANSID on multiple DEFINE PROGRAM.
- `docs/open-decisions.md` - decisions D1-D18 (see next section).
- `acceptance/README.md` - how the acceptance apparatus (execution compliance) works.

## Open decisions
Decisions recorded in `docs/open-decisions.md`. All of them are decided; those marked **relevant** change how this issue is implemented and must be respected. Where a decision is not yet applied to `analysis/partition.json` (D1/R16, D6), follow the official partition and the contract stated in the decision, and comment on the issue if they conflict.
- **D5** CICS screens: characterization and parity rewrite in Java + Angular (point 11) - **relevant** (see `docs/open-decisions.md#d5` and the ADR in `docs/decisions/`)
- **D4** Missing goldens for the batch programs that write (point 12) - **relevant** (see `docs/open-decisions.md#d4` and the ADR in `docs/decisions/`)
- **D16** REST and event names derived from a template (point 15) - **relevant** (see `docs/open-decisions.md#d16` and the ADR in `docs/decisions/`)
- Other decisions (not flagged for this issue): D1, D2, D3, D6, D7, D8, D9, D10, D11, D12, D13, D14, D15, D17, D18.

## Worktree and labels
- Create your isolated worktree: `git worktree add ../wt/users-security-11 -b agent/users-security/11` (one worktree per agent and per issue; never share state between agents).
- Labels: `blocked`, `ctx:users-security`, `kind:golden`. `locked:<contract or table>` labels mean only one open issue may hold that lock at a time.

## Dependencies (must be `done` first)
- {{dep:users-security/01}} - Bootstrap the `users-security` module on the shared core

## Status
Label `blocked` (states: `todo` / `in-progress` / `done`; special: `pending-golden`, `blocked`, `close-on-publish`).
