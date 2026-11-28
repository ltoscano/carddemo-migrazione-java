# ROADMAP (all contexts)

Recommended execution order (topological: every issue appears after all its dependencies). An issue can start when all its dependencies are `done`. Issues of the same wave and different contexts can run in parallel (never two `in-progress` issues on the same table or contract: see the `locked:*` labels).

## Rule: execution compliance

Every issue is verified by its characterization test, run as `acceptance/run-all.sh --issue <id>` (see `acceptance/README.md`, section *Execution compliance*). The oracle is a **golden recorded from the legacy COBOL** (GnuCOBOL for batch): the Java system must reproduce, for the same inputs, (a) the program output, (b) the resulting state of the data entities and (c) the MQ messages put on the queues. Where a golden cannot be generated (write-batch programs without a verified run, CICS screens, MQ programs) the issue is labelled `pending-golden` or `blocked`: no golden is ever invented. An issue is `done` only when its acceptance command exits 0.


## Wave 0 - shared core

| # | Key | Context | Title | Depends on |
|---|---|---|---|---|
| 1 | `kernel/01` | `kernel` | Shared core library: COBOL codecs, COMMAREA session model, shared texts | - |

## Wave 1 - bootstrap, data model, golden fixtures (parallel across contexts)

| # | Key | Context | Title | Depends on |
|---|---|---|---|---|
| 2 | `kernel/06` | `kernel` | Golden fixture for batch program `COBSWAIT` (blocked) | - |
| 3 | `accounts/01` | `accounts` | Bootstrap the `accounts` module on the shared core | kernel/01 |
| 4 | `accounts/02` | `accounts` | Data model for `ACCTDATA` (CVACT01Y): table, keys, record mapping | accounts/01 |
| 5 | `accounts/03` | `accounts` | Data model for `CUSTDATA` (CUSTREC): table, keys, record mapping | accounts/01 |
| 6 | `accounts/04` | `accounts` | Data model for `DISCGRP` (CVTRA02Y): table, keys, record mapping | accounts/01 |
| 7 | `accounts/05` | `accounts` | Golden fixtures for `accounts` (generated once from the COBOL) | accounts/01 |
| 8 | `accounts/24` | `accounts` | Golden fixture for batch program `CBACT01C` (done) | accounts/01, accounts/05 |
| 9 | `accounts/25` | `accounts` | Golden fixture for batch program `CBACT04C` (done) | accounts/01, accounts/05, accounts/02 |
| 10 | `accounts/26` | `accounts` | Golden fixture for batch program `CBCUS01C` (done) | accounts/01, accounts/05 |
| 11 | `accounts/27` | `accounts` | Golden fixture for batch program `CBSTM03A` (pending-golden) | accounts/01, accounts/05 |
| 12 | `accounts/28` | `accounts` | Golden fixture for batch program `CBSTM03B` (pending-golden) | accounts/01, accounts/05 |
| 13 | `accounts/29` | `accounts` | Golden screens for `accounts` (CICS capture, blocked) | accounts/01 |
| 14 | `branch-migration/01` | `branch-migration` | Bootstrap the `branch-migration` module on the shared core | kernel/01 |
| 15 | `branch-migration/02` | `branch-migration` | Data model for `EXPORT` (CVEXPORT): table, keys, record mapping | branch-migration/01 |
| 16 | `branch-migration/03` | `branch-migration` | Golden fixtures for `branch-migration` (generated once from the COBOL) | branch-migration/01 |
| 17 | `branch-migration/12` | `branch-migration` | Golden fixture for batch program `CBEXPORT` (pending-golden) | branch-migration/01, branch-migration/03, branch-migration/02 |
| 18 | `branch-migration/13` | `branch-migration` | Golden fixture for batch program `CBIMPORT` (pending-golden) | branch-migration/01, branch-migration/03 |
| 19 | `cards/01` | `cards` | Bootstrap the `cards` module on the shared core | kernel/01 |
| 20 | `cards/02` | `cards` | Data model for `CARDDATA` (CVACT02Y): table, keys, record mapping | cards/01 |
| 21 | `cards/03` | `cards` | Golden fixtures for `cards` (generated once from the COBOL) | cards/01 |
| 22 | `cards/13` | `cards` | Golden fixture for batch program `CBACT02C` (done) | cards/01, cards/03 |
| 23 | `cards/14` | `cards` | Golden screens for `cards` (CICS capture, blocked) | cards/01 |
| 24 | `messaging/01` | `messaging` | Bootstrap the `messaging` module on the shared core | kernel/01 |
| 25 | `messaging/02` | `messaging` | Golden fixtures for `messaging` (generated once from the COBOL) | messaging/01 |
| 26 | `messaging/09` | `messaging` | Golden MQ messages for `messaging` (pending-golden) | messaging/01 |
| 27 | `navigation/01` | `navigation` | Bootstrap the `navigation` module on the shared core | kernel/01 |
| 28 | `navigation/02` | `navigation` | Golden fixtures for `navigation` (generated once from the COBOL) | navigation/01 |
| 29 | `navigation/13` | `navigation` | Golden screens for `navigation` (CICS capture, blocked) | navigation/01 |
| 30 | `statements-consumers/01` | `statements-consumers` | Bootstrap the `statements-consumers` module on the shared core | kernel/01 |
| 31 | `statements-consumers/02` | `statements-consumers` | Golden fixtures for `statements-consumers` (generated once from the COBOL) | statements-consumers/01 |
| 32 | `statements-consumers/07` | `statements-consumers` | Golden fixture for batch program `CBTRN01C` (pending-golden) | statements-consumers/01, statements-consumers/02 |
| 33 | `transactions/01` | `transactions` | Bootstrap the `transactions` module on the shared core | kernel/01 |
| 34 | `transactions/02` | `transactions` | Data model for `CARDXREF` (CVACT03Y): table, keys, record mapping | transactions/01 |
| 35 | `transactions/03` | `transactions` | Data model for `TCATBALF` (CVTRA01Y): table, keys, record mapping | transactions/01 |
| 36 | `transactions/04` | `transactions` | Data model for `TRANCATG` (CVTRA04Y): table, keys, record mapping | transactions/01 |
| 37 | `transactions/05` | `transactions` | Data model for `TRANSACT` (CVTRA05Y): table, keys, record mapping | transactions/01 |
| 38 | `accounts/30` | `accounts` | Staging dataset `TRXFL` for the statement job: table and load step | accounts/01, transactions/05 |
| 39 | `transactions/06` | `transactions` | Data model for `TRANTYPE` (CVTRA03Y): table, keys, record mapping | transactions/01 |
| 40 | `transactions/07` | `transactions` | Golden fixtures for `transactions` (generated once from the COBOL) | transactions/01 |
| 41 | `transactions/22` | `transactions` | Golden fixture for batch program `CBACT03C` (done) | transactions/01, transactions/07 |
| 42 | `transactions/23` | `transactions` | Golden fixture for batch program `CBTRN02C` (done) | transactions/01, transactions/07, accounts/02, transactions/03, transactions/05 |
| 43 | `transactions/24` | `transactions` | Golden fixture for batch program `CBTRN03C` (pending-golden) | transactions/01, transactions/07 |
| 44 | `transactions/25` | `transactions` | Golden screens for `transactions` (CICS capture, blocked) | transactions/01 |
| 45 | `users-security/01` | `users-security` | Bootstrap the `users-security` module on the shared core | kernel/01 |
| 46 | `users-security/02` | `users-security` | Data model for `USRSEC` (CSUSR01Y): table, keys, record mapping | users-security/01 |
| 47 | `users-security/03` | `users-security` | Golden fixtures for `users-security` (generated once from the COBOL) | users-security/01 |
| 48 | `users-security/11` | `users-security` | Golden screens for `users-security` (CICS capture, blocked) | users-security/01 |

## Wave 2 - port programs (sequential inside a context, parallel across contexts)

| # | Key | Context | Title | Depends on |
|---|---|---|---|---|
| 49 | `kernel/02` | `kernel` | Port `COBSWAIT` - UTILITY PROGRAM TO WAIT | kernel/01, kernel/06 |
| 50 | `kernel/03` | `kernel` | Port `CSUTLDTC` (batch program) | kernel/01 |
| 51 | `kernel/07` | `kernel` | JCL job `CBADMCDJ` as a Spring Batch job | - |
| 52 | `kernel/08` | `kernel` | JCL job `CLOSEFIL` as a Spring Batch job | - |
| 53 | `kernel/09` | `kernel` | JCL job `DALYREJS` as a Spring Batch job | - |
| 54 | `kernel/10` | `kernel` | JCL job `DEFCUST` as a Spring Batch job | - |
| 55 | `kernel/11` | `kernel` | JCL job `DEFGDGB` as a Spring Batch job | - |
| 56 | `kernel/12` | `kernel` | JCL job `FTPJCL` as a Spring Batch job | - |
| 57 | `kernel/13` | `kernel` | JCL job `INTRDRJ1` as a Spring Batch job | - |
| 58 | `kernel/14` | `kernel` | JCL job `INTRDRJ2` as a Spring Batch job | - |
| 59 | `kernel/15` | `kernel` | JCL job `OPENFIL` as a Spring Batch job | - |
| 60 | `kernel/16` | `kernel` | JCL job `REPROC(proc)` as a Spring Batch job | - |
| 61 | `kernel/17` | `kernel` | JCL job `REPTFILE` as a Spring Batch job | - |
| 62 | `kernel/18` | `kernel` | JCL job `TXT2PDF1` as a Spring Batch job | - |
| 63 | `kernel/19` | `kernel` | JCL job `WAITSTEP` as a Spring Batch job | kernel/02, kernel/06 |
| 64 | `accounts/06` | `accounts` | Port `COACTVWC` - Accept and process Account View request          * | accounts/01, accounts/02, transactions/02, accounts/03, accounts/05 |
| 65 | `accounts/07` | `accounts` | Port `CBACT01C` - READ THE ACCOUNT FILE AND WRITE INTO FILES | accounts/01, accounts/02, accounts/05, accounts/24 |
| 66 | `accounts/08` | `accounts` | Port `CBCUS01C` - Read and print customer data file | accounts/01, accounts/03, accounts/05, accounts/26 |
| 67 | `accounts/09` | `accounts` | Port `CBSTM03B` - Does file processing related to Transact Report | accounts/01, accounts/02, transactions/02, accounts/03, accounts/05, accounts/28 |
| 68 | `accounts/10` | `accounts` | Port `CBSTM03A` - Print Account Statements from Transaction data in two f | accounts/01, accounts/09, accounts/05, accounts/27 |
| 69 | `accounts/11` | `accounts` | Port `COACTUPC` - Accept and process ACCOUNT UPDATE                * | accounts/01, accounts/02, transactions/02, accounts/03, accounts/05 |
| 70 | `accounts/12` | `accounts` | Port `CBACT04C` - This is a interest calculator program | accounts/01, accounts/02, transactions/02, accounts/04, transactions/03, accounts/05, accounts/25 |
| 71 | `accounts/31` | `accounts` | JCL job `ACCTFILE` as a Spring Batch job | accounts/02, accounts/01 |
| 72 | `accounts/32` | `accounts` | JCL job `CREASTMT` as a Spring Batch job | accounts/10, transactions/05, accounts/30, transactions/02, accounts/02, accounts/03, accounts/01, accounts/27 |
| 73 | `accounts/33` | `accounts` | JCL job `CUSTFILE` as a Spring Batch job | accounts/03, accounts/01 |
| 74 | `accounts/34` | `accounts` | JCL job `DISCGRP` as a Spring Batch job | accounts/04, accounts/01 |
| 75 | `accounts/35` | `accounts` | JCL job `INTCALC` as a Spring Batch job | accounts/12, transactions/03, transactions/02, accounts/02, accounts/04, accounts/01, accounts/25 |
| 76 | `accounts/36` | `accounts` | JCL job `READACCT` as a Spring Batch job | accounts/07, accounts/02, accounts/01, accounts/24 |
| 77 | `accounts/37` | `accounts` | JCL job `READCUST` as a Spring Batch job | accounts/08, accounts/03, accounts/01, accounts/26 |
| 78 | `branch-migration/04` | `branch-migration` | Port `CBIMPORT` - Import Customer Data from Branch Migration Export Reads | branch-migration/01, branch-migration/02, branch-migration/03, branch-migration/13 |
| 79 | `branch-migration/05` | `branch-migration` | Port `CBEXPORT` - Export Customer Data for Branch Migration Reads normali | branch-migration/01, accounts/02, cards/02, transactions/02, accounts/03, branch-migration/02, transactions/05, branch-migration/03, branch-migration/12 |
| 80 | `branch-migration/14` | `branch-migration` | JCL job `CBEXPORT` as a Spring Batch job | branch-migration/05, accounts/03, accounts/02, transactions/02, transactions/05, cards/02, branch-migration/02, branch-migration/01, branch-migration/12 |
| 81 | `branch-migration/15` | `branch-migration` | JCL job `CBIMPORT` as a Spring Batch job | branch-migration/04, branch-migration/02, accounts/03, accounts/02, transactions/02, transactions/05, branch-migration/01, branch-migration/13 |
| 82 | `cards/04` | `cards` | Port `COCRDLIC` - List Credit Cards a) All cards if no context passed and | cards/01, cards/02, cards/03 |
| 83 | `cards/05` | `cards` | Port `COCRDSLC` - Accept and process credit card detail request    * | cards/01, cards/02, cards/03 |
| 84 | `cards/06` | `cards` | Port `CBACT02C` - Read and print card data file | cards/01, cards/02, cards/03, cards/13 |
| 85 | `cards/07` | `cards` | Port `COCRDUPC` - Accept and process credit card detail request    * | cards/01, cards/02, cards/03 |
| 86 | `cards/15` | `cards` | JCL job `CARDFILE` as a Spring Batch job | cards/02, cards/01 |
| 87 | `cards/16` | `cards` | JCL job `READCARD` as a Spring Batch job | cards/06, cards/02, cards/01, cards/13 |
| 88 | `messaging/03` | `messaging` | Port `COACCT01` (MQ-triggered CICS program) | messaging/01, accounts/02, messaging/02 |
| 89 | `messaging/04` | `messaging` | Port `CODATE01` (MQ-triggered CICS program) | messaging/01, messaging/02 |
| 90 | `messaging/05` | `messaging` | Spring JMS + ActiveMQ Artemis + PostgreSQL in Docker Compose for `messaging` | messaging/01 |
| 91 | `messaging/06` | `messaging` | Atomic queue PUT + PostgreSQL UPDATE: JTA/XA vs outbox test for `messaging` | messaging/05, messaging/03, messaging/04 |
| 92 | `navigation/03` | `navigation` | Port `COADM01C` - Admin Menu for Admin users | navigation/01, navigation/02 |
| 93 | `navigation/04` | `navigation` | Port `COMEN01C` - Main Menu for the Regular users | navigation/01, navigation/02 |
| 94 | `navigation/14` | `navigation` | Angular shell: workspace, routing, session store and PF-key service | navigation/01, kernel/01 |
| 95 | `statements-consumers/03` | `statements-consumers` | Port `CBTRN01C` - Post the records from daily transaction file | statements-consumers/01, accounts/02, cards/02, transactions/02, accounts/03, transactions/05, statements-consumers/02, statements-consumers/07 |
| 96 | `transactions/08` | `transactions` | Port `CORPT00C` - Print Transaction reports by submitting batch job from | transactions/01, kernel/03, transactions/07 |
| 97 | `transactions/09` | `transactions` | Port `COTRN00C` - List Transactions from TRANSACT file | transactions/01, transactions/05, transactions/07 |
| 98 | `transactions/10` | `transactions` | Port `COTRN01C` - View a Transaction from TRANSACT file | transactions/01, transactions/05, transactions/07 |
| 99 | `transactions/11` | `transactions` | Port `CBACT03C` - Read and print account cross reference data file | transactions/01, transactions/02, transactions/07, transactions/22 |
| 100 | `transactions/12` | `transactions` | Port `CBTRN03C` - Print the transaction detail report | transactions/01, transactions/02, transactions/04, transactions/06, transactions/07, transactions/24 |
| 101 | `transactions/13` | `transactions` | Port `COBIL00C` - Bill Payment | transactions/01, accounts/02, transactions/02, transactions/05, transactions/07 |
| 102 | `transactions/14` | `transactions` | Port `COTRN02C` - Add a new Transaction to TRANSACT file | transactions/01, transactions/02, transactions/05, kernel/03, transactions/07 |
| 103 | `transactions/15` | `transactions` | Port `CBTRN02C` - Post the records from daily transaction file | transactions/01, accounts/02, transactions/02, transactions/03, transactions/05, transactions/07, transactions/23 |
| 104 | `transactions/26` | `transactions` | JCL job `COMBTRAN` as a Spring Batch job | transactions/05, transactions/01 |
| 105 | `transactions/27` | `transactions` | JCL job `DEFGDGD` as a Spring Batch job | transactions/06, transactions/04, accounts/04, transactions/01 |
| 106 | `transactions/28` | `transactions` | JCL job `POSTTRAN` as a Spring Batch job | transactions/15, transactions/05, transactions/02, accounts/02, transactions/03, transactions/01, transactions/23 |
| 107 | `transactions/29` | `transactions` | JCL job `PRTCATBL` as a Spring Batch job | transactions/03, transactions/01 |
| 108 | `transactions/30` | `transactions` | JCL job `READXREF` as a Spring Batch job | transactions/11, transactions/02, transactions/01, transactions/22 |
| 109 | `transactions/31` | `transactions` | JCL job `TCATBALF` as a Spring Batch job | transactions/03, transactions/01 |
| 110 | `transactions/32` | `transactions` | JCL job `TRANBKP` as a Spring Batch job | transactions/05, transactions/01 |
| 111 | `transactions/33` | `transactions` | JCL job `TRANCATG` as a Spring Batch job | transactions/04, transactions/01 |
| 112 | `transactions/34` | `transactions` | JCL job `TRANFILE` as a Spring Batch job | transactions/05, transactions/01 |
| 113 | `transactions/35` | `transactions` | JCL job `TRANIDX` as a Spring Batch job | transactions/05, transactions/01 |
| 114 | `transactions/36` | `transactions` | JCL job `TRANREPT` as a Spring Batch job | transactions/12, transactions/05, transactions/02, transactions/06, transactions/04, transactions/01, transactions/24 |
| 115 | `transactions/37` | `transactions` | JCL job `TRANREPT(proc)` as a Spring Batch job | transactions/12, transactions/05, transactions/02, transactions/06, transactions/04, transactions/01, transactions/24 |
| 116 | `transactions/38` | `transactions` | JCL job `TRANTYPE` as a Spring Batch job | transactions/06, transactions/01 |
| 117 | `transactions/39` | `transactions` | JCL job `XREFFILE` as a Spring Batch job | transactions/02, transactions/01 |
| 118 | `users-security/04` | `users-security` | Port `COSGN00C` - Signon Screen for the CardDemo Application | users-security/01, users-security/02, users-security/03 |
| 119 | `users-security/05` | `users-security` | Port `COUSR00C` - List all users from USRSEC file | users-security/01, users-security/02, users-security/03 |
| 120 | `users-security/06` | `users-security` | Port `COUSR01C` - Add a new Regular/Admin user to USRSEC file | users-security/01, users-security/02, users-security/03 |
| 121 | `users-security/07` | `users-security` | Port `COUSR02C` - Update a user in USRSEC file | users-security/01, users-security/02, users-security/03 |
| 122 | `users-security/08` | `users-security` | Port `COUSR03C` - Delete a user from USRSEC file | users-security/01, users-security/02, users-security/03 |
| 123 | `users-security/12` | `users-security` | JCL job `DUSRSECJ` as a Spring Batch job | users-security/02, users-security/01 |
| 124 | `users-security/13` | `users-security` | JCL job `ESDSRRDS` as a Spring Batch job | users-security/02, users-security/01 |

## Wave 3 - contracts and isolated characterization suites

| # | Key | Context | Title | Depends on |
|---|---|---|---|---|
| 125 | `kernel/04` | `kernel` | Publish and verify the minimal contract of `kernel` (API + events) | kernel/02, kernel/03 |
| 126 | `kernel/05` | `kernel` | Characterization test suite for `kernel` (layer 1: isolated unit tests) | kernel/02, kernel/03 |
| 127 | `accounts/13` | `accounts` | Publish and verify the minimal contract of `accounts` (API + events) | accounts/07, accounts/12, accounts/08, accounts/10, accounts/09, accounts/11, accounts/06 |
| 128 | `accounts/14` | `accounts` | Characterization test suite for `accounts` (layer 1: isolated unit tests) | accounts/07, accounts/12, accounts/08, accounts/10, accounts/09, accounts/11, accounts/06, accounts/05 |
| 129 | `accounts/40` | `accounts` | UI screen `COACTUP` / CAUP: Angular screen with the fields of the BMS map (layout) | navigation/14 |
| 130 | `accounts/38` | `accounts` | UI behaviour `COACTUP` / CAUP: messages, validations, PF keys and navigation (`COACTUPC`) | accounts/11, navigation/14, accounts/29, accounts/40 |
| 131 | `accounts/41` | `accounts` | UI screen `COACTVW` / CAVW: Angular screen with the fields of the BMS map (layout) | navigation/14 |
| 132 | `accounts/39` | `accounts` | UI behaviour `COACTVW` / CAVW: messages, validations, PF keys and navigation (`COACTVWC`) | accounts/06, navigation/14, accounts/29, accounts/41 |
| 133 | `branch-migration/06` | `branch-migration` | Publish and verify the minimal contract of `branch-migration` (API + events) | branch-migration/05, branch-migration/04 |
| 134 | `branch-migration/07` | `branch-migration` | Characterization test suite for `branch-migration` (layer 1: isolated unit tests) | branch-migration/05, branch-migration/04, branch-migration/03 |
| 135 | `cards/08` | `cards` | Publish and verify the minimal contract of `cards` (API + events) | cards/06, cards/04, cards/05, cards/07 |
| 136 | `cards/09` | `cards` | Characterization test suite for `cards` (layer 1: isolated unit tests) | cards/06, cards/04, cards/05, cards/07, cards/03 |
| 137 | `cards/20` | `cards` | UI screen `COCRDLI` / CCLI: Angular screen with the fields of the BMS map (layout) | navigation/14 |
| 138 | `cards/17` | `cards` | UI behaviour `COCRDLI` / CCLI: messages, validations, PF keys and navigation (`COCRDLIC`) | cards/04, navigation/14, cards/14, cards/20 |
| 139 | `cards/21` | `cards` | UI screen `COCRDSL` / CCDL: Angular screen with the fields of the BMS map (layout) | navigation/14 |
| 140 | `cards/18` | `cards` | UI behaviour `COCRDSL` / CCDL: messages, validations, PF keys and navigation (`COCRDSLC`) | cards/05, navigation/14, cards/14, cards/21 |
| 141 | `cards/22` | `cards` | UI screen `COCRDUP` / CCUP: Angular screen with the fields of the BMS map (layout) | navigation/14 |
| 142 | `cards/19` | `cards` | UI behaviour `COCRDUP` / CCUP: messages, validations, PF keys and navigation (`COCRDUPC`) | cards/07, navigation/14, cards/14, cards/22 |
| 143 | `messaging/07` | `messaging` | Publish and verify the minimal contract of `messaging` (API + events) | messaging/03, messaging/04 |
| 144 | `messaging/08` | `messaging` | Characterization test suite for `messaging` (layer 1: isolated unit tests) | messaging/03, messaging/04, messaging/02 |
| 145 | `navigation/05` | `navigation` | Publish and verify the minimal contract of `navigation` (API + events) | navigation/03, navigation/04 |
| 146 | `navigation/06` | `navigation` | Characterization test suite for `navigation` (layer 1: isolated unit tests) | navigation/03, navigation/04, navigation/02 |
| 147 | `navigation/17` | `navigation` | UI screen `COADM01` / CA00: Angular screen with the fields of the BMS map (layout) | navigation/14 |
| 148 | `navigation/15` | `navigation` | UI behaviour `COADM01` / CA00: messages, validations, PF keys and navigation (`COADM01C`) | navigation/03, navigation/14, navigation/13, navigation/17 |
| 149 | `navigation/18` | `navigation` | UI screen `COMEN01` / CM00: Angular screen with the fields of the BMS map (layout) | navigation/14 |
| 150 | `navigation/16` | `navigation` | UI behaviour `COMEN01` / CM00: messages, validations, PF keys and navigation (`COMEN01C`) | navigation/04, navigation/14, navigation/13, navigation/18 |
| 151 | `statements-consumers/04` | `statements-consumers` | Publish and verify the minimal contract of `statements-consumers` (API + events) | statements-consumers/03 |
| 152 | `statements-consumers/05` | `statements-consumers` | Characterization test suite for `statements-consumers` (layer 1: isolated unit tests) | statements-consumers/03, statements-consumers/02 |
| 153 | `transactions/16` | `transactions` | Publish and verify the minimal contract of `transactions` (API + events) | transactions/11, transactions/15, transactions/12, transactions/13, transactions/08, transactions/09, transactions/10, transactions/14 |
| 154 | `transactions/17` | `transactions` | Characterization test suite for `transactions` (layer 1: isolated unit tests) | transactions/11, transactions/15, transactions/12, transactions/13, transactions/08, transactions/09, transactions/10, transactions/14, transactions/07 |
| 155 | `transactions/45` | `transactions` | UI screen `COBIL00` / CB00: Angular screen with the fields of the BMS map (layout) | navigation/14 |
| 156 | `transactions/40` | `transactions` | UI behaviour `COBIL00` / CB00: messages, validations, PF keys and navigation (`COBIL00C`) | transactions/13, navigation/14, transactions/25, transactions/45 |
| 157 | `transactions/46` | `transactions` | UI screen `CORPT00` / CR00: Angular screen with the fields of the BMS map (layout) | navigation/14 |
| 158 | `transactions/41` | `transactions` | UI behaviour `CORPT00` / CR00: messages, validations, PF keys and navigation (`CORPT00C`) | transactions/08, navigation/14, transactions/25, transactions/46 |
| 159 | `transactions/47` | `transactions` | UI screen `COTRN00` / CT00: Angular screen with the fields of the BMS map (layout) | navigation/14 |
| 160 | `transactions/42` | `transactions` | UI behaviour `COTRN00` / CT00: messages, validations, PF keys and navigation (`COTRN00C`) | transactions/09, navigation/14, transactions/25, transactions/47 |
| 161 | `transactions/48` | `transactions` | UI screen `COTRN01` / CT01: Angular screen with the fields of the BMS map (layout) | navigation/14 |
| 162 | `transactions/43` | `transactions` | UI behaviour `COTRN01` / CT01: messages, validations, PF keys and navigation (`COTRN01C`) | transactions/10, navigation/14, transactions/25, transactions/48 |
| 163 | `transactions/49` | `transactions` | UI screen `COTRN02` / CT02: Angular screen with the fields of the BMS map (layout) | navigation/14 |
| 164 | `transactions/44` | `transactions` | UI behaviour `COTRN02` / CT02: messages, validations, PF keys and navigation (`COTRN02C`) | transactions/14, navigation/14, transactions/25, transactions/49 |
| 165 | `users-security/09` | `users-security` | Publish and verify the minimal contract of `users-security` (API + events) | users-security/04, users-security/05, users-security/06, users-security/07, users-security/08 |
| 166 | `users-security/10` | `users-security` | Characterization test suite for `users-security` (layer 1: isolated unit tests) | users-security/04, users-security/05, users-security/06, users-security/07, users-security/08, users-security/03 |
| 167 | `users-security/19` | `users-security` | UI screen `COSGN00` / CC00: Angular screen with the fields of the BMS map (layout) | navigation/14 |
| 168 | `users-security/14` | `users-security` | UI behaviour `COSGN00` / CC00: messages, validations, PF keys and navigation (`COSGN00C`) | users-security/04, navigation/14, users-security/11, users-security/19 |
| 169 | `users-security/20` | `users-security` | UI screen `COUSR00` / CU00: Angular screen with the fields of the BMS map (layout) | navigation/14 |
| 170 | `users-security/15` | `users-security` | UI behaviour `COUSR00` / CU00: messages, validations, PF keys and navigation (`COUSR00C`) | users-security/05, navigation/14, users-security/11, users-security/20 |
| 171 | `users-security/21` | `users-security` | UI screen `COUSR01` / CU01: Angular screen with the fields of the BMS map (layout) | navigation/14 |
| 172 | `users-security/16` | `users-security` | UI behaviour `COUSR01` / CU01: messages, validations, PF keys and navigation (`COUSR01C`) | users-security/06, navigation/14, users-security/11, users-security/21 |
| 173 | `users-security/22` | `users-security` | UI screen `COUSR02` / CU02: Angular screen with the fields of the BMS map (layout) | navigation/14 |
| 174 | `users-security/17` | `users-security` | UI behaviour `COUSR02` / CU02: messages, validations, PF keys and navigation (`COUSR02C`) | users-security/07, navigation/14, users-security/11, users-security/22 |
| 175 | `users-security/23` | `users-security` | UI screen `COUSR03` / CU03: Angular screen with the fields of the BMS map (layout) | navigation/14 |
| 176 | `users-security/18` | `users-security` | UI behaviour `COUSR03` / CU03: messages, validations, PF keys and navigation (`COUSR03C`) | users-security/08, navigation/14, users-security/11, users-security/23 |

## Wave 4 - integration (layer 2) and end-to-end (layer 3) tests

| # | Key | Context | Title | Depends on |
|---|---|---|---|---|
| 177 | `accounts/15` | `accounts` | Integration test `accounts` ↔ `branch-migration` (layer 2) | accounts/14, branch-migration/07 |
| 178 | `accounts/16` | `accounts` | Integration test `accounts` ↔ `messaging` (layer 2) | accounts/14, messaging/08 |
| 179 | `accounts/17` | `accounts` | Integration test `accounts` ↔ `statements-consumers` (layer 2) | accounts/14, statements-consumers/05 |
| 180 | `accounts/18` | `accounts` | Integration test `accounts` ↔ `transactions` (layer 2) | accounts/14, transactions/17 |
| 181 | `accounts/19` | `accounts` | End-to-end flow `BATCH-CLOSEFIL>INTCALC>COMBTRAN>WAITSTEP>OPENFIL` (layer 3) | accounts/12, kernel/02 |
| 182 | `accounts/20` | `accounts` | End-to-end flow `BATCH-CREASTMT` (layer 3) | accounts/10 |
| 183 | `accounts/21` | `accounts` | End-to-end flow `BATCH-READACCT` (layer 3) | accounts/07 |
| 184 | `accounts/22` | `accounts` | End-to-end flow `BATCH-READCUST` (layer 3) | accounts/08 |
| 185 | `accounts/23` | `accounts` | End-to-end flow `ONLINE-CAUP` (layer 3) | accounts/11, navigation/04, users-security/04 |
| 186 | `branch-migration/08` | `branch-migration` | Integration test `branch-migration` ↔ `cards` (layer 2) | branch-migration/07, cards/09 |
| 187 | `branch-migration/09` | `branch-migration` | Integration test `branch-migration` ↔ `transactions` (layer 2) | branch-migration/07, transactions/17 |
| 188 | `branch-migration/10` | `branch-migration` | End-to-end flow `BATCH-CBEXPORT` (layer 3) | branch-migration/05 |
| 189 | `branch-migration/11` | `branch-migration` | End-to-end flow `BATCH-CBIMPORT` (layer 3) | branch-migration/04 |
| 190 | `cards/10` | `cards` | Integration test `cards` ↔ `statements-consumers` (layer 2) | cards/09, statements-consumers/05 |
| 191 | `cards/11` | `cards` | End-to-end flow `BATCH-READCARD` (layer 3) | cards/06 |
| 192 | `cards/12` | `cards` | End-to-end flow `ONLINE-CCUP` (layer 3) | cards/07, navigation/04, users-security/04 |
| 193 | `navigation/07` | `navigation` | End-to-end flow `ONLINE-CB00` (layer 3) | transactions/13, navigation/04, users-security/04 |
| 194 | `navigation/08` | `navigation` | End-to-end flow `ONLINE-CT02` (layer 3) | navigation/04, users-security/04, transactions/14 |
| 195 | `navigation/09` | `navigation` | End-to-end flow `ONLINE-CU01` (layer 3) | navigation/03, users-security/04, users-security/06 |
| 196 | `navigation/10` | `navigation` | End-to-end flow `ONLINE-CU02` (layer 3) | navigation/03, users-security/04, users-security/07 |
| 197 | `navigation/11` | `navigation` | End-to-end flow `ONLINE-CU03` (layer 3) | navigation/03, users-security/04, users-security/08 |
| 198 | `navigation/12` | `navigation` | PF-key sequence simulator and BMS-vs-REST screen comparison | messaging/03, accounts/11, accounts/06, navigation/03, transactions/13, cards/04, cards/05, cards/07, messaging/04, navigation/04, transactions/08, users-security/04, transactions/09, transactions/10, transactions/14, users-security/05, users-security/06, users-security/07, users-security/08 |
| 199 | `statements-consumers/06` | `statements-consumers` | Integration test `statements-consumers` ↔ `transactions` (layer 2) | statements-consumers/05, transactions/17 |
| 200 | `transactions/18` | `transactions` | Integration test `transactions` ↔ `users-security` (layer 2) | transactions/17, users-security/10 |
| 201 | `transactions/19` | `transactions` | End-to-end flow `BATCH-POSTTRAN` (layer 3) | transactions/15 |
| 202 | `transactions/20` | `transactions` | End-to-end flow `BATCH-READXREF` (layer 3) | transactions/11 |
| 203 | `transactions/21` | `transactions` | End-to-end flow `BATCH-TRANREPT` (layer 3) | transactions/12 |
