# ADR-0004: CARDXREF is a shared read-only reference (D6)

- Status: **accepted** (decision D6 of `docs/open-decisions.md`); **not yet applied** to the official `analysis/partition.json`.
- Date: 2026-11-28

## Context
No program writes CARDXREF; 11 programs read it. R6 assigns it to `transactions` by a 3-2-1 vote, which is a tie-break and not ownership. bc-method treats it as `KERNEL-REFDATA` with an `XrefLookup` contract.

## Decision
CARDXREF (and the CXACAIX path) is a **shared read-only reference** exposed through `XrefLookup` (kernel or a small reference-data context). A future writer makes its context the owner; `XrefLookup` stays the read API of the others.

## Alternatives
Keep R6 (`transactions`); assign to `cards` (no writer there, COPY commented out in COCRDSLC/COCRDUPC).

## Consequences
CBACT03C (which only reads CARDXREF) loses its reason to be in `transactions`; this feeds the recalculation noted in ADR-0002. Issues that assume "CARDXREF belongs to transactions" must depend on `XrefLookup` instead of the TRANSACT schema. The backlog of this repository still follows `analysis/partition.json` until an explicit recalculation run.
