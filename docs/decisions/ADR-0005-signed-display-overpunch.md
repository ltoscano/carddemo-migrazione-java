# ADR-0005: Signed DISPLAY amounts use trailing EBCDIC overpunch (D7)

- Status: **accepted** (decision D7 of `docs/open-decisions.md`).
- Date: 2026-11-28

## Context
`PIC S9(10)V99` DISPLAY fields (e.g. `CVACT01Y.cpy`) appear in `app/data/ASCII/acctdata.txt` with a trailing `{` (250 occurrences at the last digit of five fields). GnuCOBOL with `-fsign=EBCDIC` reproduces it (0 -> `...{`, 123.45 -> `...E`, -123.45 -> `...N`, 1940.00 -> `...{`). The messaging skeleton formats with `%012d`, which is not equivalent.

## Decision
A kernel codec parses/emits the trailing EBCDIC overpunch on 12 characters, with `BigDecimal` (never `double`). The golden is the `signdump` output plus the fields of `acctdata.txt`. The MQ format is assumed equal until a captured message disproves it; the CCSID stays configurable (no numeric CCSID in the repo). `CARD.DEMO.ERROR` must be implemented; the correlation id is preserved while `MQMD-MSGID` is not forced; the CODATE01 listener stays off until `date-input` is configured (D3).

## Alternatives
Keep `%012d`; implement the IBM table "on paper" without goldens.

## Consequences
Messaging and accounts issues use the codec, not `%012d`. Acceptance: round trip 0 / 123.45 / -123.45 / 1940.00 -> bytes `...{` / `...E` / `...N` / `...{`.
