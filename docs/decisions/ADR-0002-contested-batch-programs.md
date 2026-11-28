# ADR-0002: Contested batch programs (D1)

- Status: **accepted** (decision D1 of `docs/open-decisions.md`); the rule is **not yet applied** to the official `analysis/partition.json`.
- Date: 2026-11-28
- Scope: `CBACT03C`, `CBACT04C`, `CBSTM03A`, `CBSTM03B`, `CBTRN02C`.

## Context
The two partitioners (`tools/legacy-analysis` and `tools/bc-method`) agree on 26 of 31 programs and differ on these five batch programs, which bc-method puts in `CTX-BATCH` (20 cross data edges, above threshold S4 = 15). The causes are not homogeneous (CARDXREF ownership, TRXFL mapping, "every batch that writes", a write on two owners). The official partition keeps `CBTRN02C` in `transactions` although it also rewrites `ACCTDATA` (`app/cbl/CBTRN02C.cbl:554`), owned by `accounts`.

## Decision
Apply the deterministic tie-break **R16** in a separate artefact (`apply-r16.py`, outcome in `r16-esito.json`), batch programs only:
- R16a: `N_write_owners >= 2` -> context `cross-context-writers`;
- R16b: `N_write_owners = 1` -> keep the R5 assignment;
- R16c: `N_write_owners = 0` -> keep R8/R8x/R12 (theta stays 0.60, D10);
- R16d: R16 does not reassign CARDXREF (D6).

Outcome: only **`CBTRN02C`** moves to `cross-context-writers`; `CBACT03C`, `CBACT04C`, `CBSTM03A`, `CBSTM03B` stay with the data owner. `COBIL00C` (CICS transaction CB00, two write owners) is not moved: it stays in `transactions` with a DATA-W contract towards `accounts`. `analysis/partition.json` was **not** rewritten.

## Alternatives
- Keep one partitioner only (bc-method: aggregator above S4; legacyscan: leaves a hidden writer of ACCTDATA).
- Manual review of the five programs (not repeatable).

## Consequences
- The backlog in this repository still follows the official `analysis/partition.json` (CBTRN02C in `transactions`). Moving it requires an explicit, numbered recalculation run and a regenerated backlog; until then the `CBTRN02C` issues carry decision D1 as relevant and must route the `ACCTDATA` rewrite (`:554`) through an `accounts` contract, not a direct table access.
- A `cross-context-writers` issue (job POSTTRAN) is to be created when the recalculation is done.
- Review criterion: D6 moves CARDXREF; TRXFL treated as TRANSACT; a domain expert requires every writing batch in a "cycle" context (then a new numbered rule and a dedicated run).
