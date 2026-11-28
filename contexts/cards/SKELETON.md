# cards - bounded context "cards" (Java 21 + Spring Boot 3.5.16 skeleton)

Why this context: it has the **minimum isolation metric** among the eligible contexts (non-shell, with at least one owned entity): `M_domain(cards)=6` against 7 (branch-migration), 10 (users-security), 21 (accounts), 26 (transactions). Metric and rule R15 in `docs/bounded-contexts.md` (recomputable with `tools/legacy-analysis`, see `analysis/`).

## Programs covered (from `partition.json`, rules R5/R8)
| COBOL program | Transaction (CSD) | Endpoint / Java class | Evidence |
|---|---|---|---|
| COCRDLIC | CCLI | `GET /card` (paged by 7: `cards.page-size`, `WS-MAX-SCREEN-LINES`) -> `CardQueryService.listForward/listBackward` | STARTBR app/cbl/COCRDLIC.cbl:1129, READNEXT :1146, READPREV :1294, page of 7 :177-178 |
| COCRDSLC | CCDL | `GET /card/{cardNum}`, `GET /card?cardAcctId=` -> `CardQueryService.byNumber/byAccount` | READ CARDDAT app/cbl/COCRDSLC.cbl:742, READ CARDAIX :783 |
| COCRDUPC | CCUP | `PUT /card/{cardNum}` -> `CardUpdateService.update` + `CardValidation` | READ UPDATE app/cbl/COCRDUPC.cbl:1427, REWRITE :1477, validations :762-945 |
| CBACT02C | batch (CARDFILE.jcl) | `POST /card/export` -> `CardExportJob` | READ CARDFILE app/cbl/CBACT02C.cbl:93; DISPLAY of CARD-RECORD |

COCRDSEC/CDV1 is defined in the CSD without a source in `app/cbl`: not covered (open point in `docs/bounded-contexts.md`).

## Structure
```
pom.xml
src/main/java/dev/migration/cards/
  domain/          Card (from CVACT02Y), CardRepository (port), CardValidation, exceptions
  application/     CardQueryService, CardUpdateService, CardExportJob; port/SessionContextPort (COMMAREA COCOM01Y), port/CardEventPublisher
  api/             CardController, ApiExceptionHandler, dto/{CardResponse,CardUpdateRequest,CardPage}
  infrastructure/  CardRecordCodec (150-byte record), memory/InMemoryCardRepository, jpa/{CardEntity,SpringDataCardJpa,JpaCardRepositoryAdapter}, session/{HeaderSessionContextAdapter,LoggingCardEventPublisher} (STUB)
src/main/resources/{application.yml,schema.sql}
src/test/java/.../unit | integration | characterization
src/test/resources/golden/CBACT02C/   (fixtures generated from the COBOL: expected.stdout, case.json, manifest.json, input-carddata.txt, SHA256SUMS)
scripts/gen-golden.sh
```

## How it connects to the shared core
- **Session**: `SessionContextPort` exposes the subset of the COMMAREA `CARDDEMO-COMMAREA` (app/cpy/COCOM01Y.cpy) used by this context: `CDEMO-USER-ID`, `CDEMO-USER-TYPE` ('A' admin / 'U' user), `CDEMO-ACCT-ID`, `CDEMO-CARD-NUM`. The stub reads the `X-Cdemo-*` headers; in production it must be replaced by an adapter of the core (token/session).
- **Events**: `CardEventPublisher.cardUpdated(before, after)` -> event `CardUpdated` (name derived from a template, not present in the code). The stub writes to the log.
- **Data read by other contexts** (from `partition.json`, `contracts`): CBEXPORT (branch-migration) and CBTRN01C (statements-consumers) read CARDDATA: they must be served by `GET /card/{cardNum}` or by a read-model/event, no longer by direct file access.
- **Navigation**: the XCTLs of COCRDLIC to COCRDSLC/COCRDUPC/COMEN01C are links between screens; in the new world they become front-end calls (they are not APIs of the context).

## Data mapping (CVACT02Y, RECLN 150)
| COBOL field | PIC | Java | SQL column |
|---|---|---|---|
| CARD-NUM | X(16) | `String cardNum` | `card_num VARCHAR(16)` PK (KEYS(16 0), app/jcl/CARDFILE.jcl) |
| CARD-ACCT-ID | 9(11) | `long cardAcctId` | `NUMERIC(11,0)` + index (AIX CARDAIX) |
| CARD-CVV-CD | 9(03) | `int cardCvvCd` | `NUMERIC(3,0)` |
| CARD-EMBOSSED-NAME | X(50) | `String cardEmbossedName` | `VARCHAR(50)` |
| CARD-EXPIRAION-DATE (spelling of the source) | X(10) | `String cardExpiraionDate` | `VARCHAR(10)` |
| CARD-ACTIVE-STATUS | X(01) | `String cardActiveStatus` | `VARCHAR(1)` |
| FILLER | X(59) | not mapped (only `CardRecordCodec.LAYOUT`) | - |
No field has decimals (no `V` in the PICs): `BigDecimal` is not needed in this context; fixed-width numeric fields are written with leading zeros by the codec.

## REST contract (naming derived from a template, not present in the COBOL code)
`GET /card[?startKey=|beforeKey=|cardAcctId=]`, `GET /card/{cardNum}`, `PUT /card/{cardNum}`, `POST /card/export`. Events: `CardUpdated`. Derivation: `legacyscan partition` (section "Minimal contract per context" of `partition-report.md`, template `GET /{slug}/{key-field}`, `POST|PUT|DELETE /{slug}`, event `{Slug}Updated`).

## Tests (three levels) - `mvn test`
1. `unit/` - domain rules without Spring (`CardValidationTest`, `CardRecordCodecTest`).
2. `integration/` - `@SpringBootTest` with a JPA adapter on H2 (schema.sql) and MockMvc (`CardApiIntegrationTest`).
3. `characterization/` - comparison with the **golden fixture** of the COBOL (`Cbact02cCharacterizationTest`): SHA-256 verification of the manifest, then **field-by-field** comparison (CVACT02Y layout) with masking of the fields in `case.json:mask` (empty: CBACT02C has no sources of non-determinism, cf. `nondeterminism.md`). `PfKeyAndBmsCharacterizationStubTest` is a disabled stub (open point).
Result: 18 tests, 17 pass, 1 skipped (the stub).

### How to repeat (schema and contract, golden)
```
# 0) full analysis and reproducibility check (two runs, diff/sha256): see tools/legacy-analysis/README.md
# 1) context contract: section "cards" in
sed -n '/^#### cards/,/^#### messaging/p' analysis/partition-report.md
#    derived from: python3 -m legacyscan partition --repo <upstream-clone> --config configs/carddemo.yaml --out OUT   (cwd tools/legacy-analysis)
# 2) SQL schema: fields = elements with PIC of app/cpy/CVACT02Y.cpy (deps.json -> copybooks.CVACT02Y.fields), key = KEYS(16 0) of app/jcl/CARDFILE.jcl
#    (partition.json -> key_fields.CARDDATA), AIX = RELATE/KEYS of CARDAIX in CARDFILE.jcl
python3 - <<'PY'
import json; d=json.load(open('analysis/deps.json')); print([(f['name'],f['pic']) for f in d['copybooks']['CVACT02Y']['fields'] if f['pic']])
print(json.load(open('analysis/partition.json'))['key_fields']['CARDDATA'])
PY
# 3) golden fixture (requires cobc/GnuCOBOL 3.2.0): ONCE, then versioned
scripts/gen-golden.sh <upstream-clone>
# 4) build and test
mvn -q test            # or: mvn test
```

## What remains to be done
- Port the missing validations of COCRDUPC: alphabetic-only name (1230-EDIT-NAME), checks on the card number, `DATA-WAS-CHANGED-BEFORE-UPDATE` (requires a version/ETag) and `COULD-NOT-LOCK-FOR-UPDATE`.
- Authorization by user type (`CDEMO-USRTYP-ADMIN/USER`) on the endpoints: not implemented (the session stub is not connected to rules).
- Real adapters for session and events (core); data migration CARDFILE -> `card_data`; PostgreSQL driver/Flyway (only H2 here).
- Online characterization (PF keys, BMS maps COCRDLI/COCRDSL/COCRDUP): needs a CICS emulator or a 3270 capture; stub only.
- Other golden fixtures (browse order of COCRDLIC, REWRITE of COCRDUPC) not generated: GnuCOBOL does not run EXEC CICS.
