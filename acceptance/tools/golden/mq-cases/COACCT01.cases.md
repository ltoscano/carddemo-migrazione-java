# COACCT01 request cases (one 1000-byte payload per line in COACCT01.requests.txt)

Layout: `WS-FUNC X(04)` + `WS-KEY 9(11)` + `WS-FILLER X(985)` (COACCT01.cbl REQUEST-MSG-COPY).

| # | WS-FUNC | WS-KEY | Branch exercised |
|---|---|---|---|
| 1 | `INQA` | `00000000001` | existing account -> account reply |
| 2 | `INQA` | `00000000050` | existing account (last key) -> account reply |
| 3 | `INQA` | `99999999999` | missing account -> NOTFND text reply |
| 4 | `INQX` | `00000000001` | unknown function -> invalid request reply |
| 5 | `INQA` | `00000000000` | key zero -> invalid request reply |
