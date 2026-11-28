# Bounded contexts

One Maven module per bounded context (Java 21, Spring Boot 3.5.16); `kernel` is the shared core.

| Context | COBOL programs | Owned entities | Issues |
|---|---|---|---|
| [`kernel`](kernel/README.md) | 2 | - | 19 |
| [`accounts`](accounts/README.md) | 7 | `ACCTDATA`, `CUSTDATA`, `DISCGRP` | 41 |
| [`branch-migration`](branch-migration/README.md) | 2 | `EXPORT` | 15 |
| [`cards`](cards/README.md) | 4 | `CARDDATA` | 22 |
| [`messaging`](messaging/README.md) | 2 | - | 9 |
| [`navigation`](navigation/README.md) | 2 | - | 18 |
| [`statements-consumers`](statements-consumers/README.md) | 1 | - | 7 |
| [`transactions`](transactions/README.md) | 8 | `CARDXREF`, `TCATBALF`, `TRANCATG`, `TRANSACT`, `TRANTYPE` | 49 |
| [`users-security`](users-security/README.md) | 5 | `USRSEC` | 23 |
