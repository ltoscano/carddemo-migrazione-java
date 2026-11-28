# Implementation adapters

The harness never calls Java code directly. It calls an **adapter** executable with one of these operations
(working directory = the implementation root, env: `IMPL_PATH`, `ACCEPTANCE_DIR`, `ACCEPTANCE_ROOT`, `ACCEPTANCE_CONTEXT`):

| Operation | Arguments | Must produce |
|---|---|---|
| `run` | `<PROGRAM> <input-dir> <out-dir> <golden-manifest.json>` | `out/stdout`, `out/rc`, `out/data/<DD>.txt` or `.hex` for each output DD of the golden, `out/mq/journal.txt` for MQ programs |
| `roundtrip` | `<ENTITY> <in-file> <out-file>` | load the records of `in-file` into the new store (table) and export them back, one record per line, primary-key order |
| `contract` | `<CONTEXT> <out.json>` | `{"publishes":[{"entity":..,"fields":[..]}],"consumes":[{"entity":..}]}` as implemented |
| `test` | `<CONTEXT> <selector or ->` | build the context module and run its tests (selector = test-name filter) |

Exit codes: `0` done (results are then compared by the harness), `3` **not implemented** (the program/entity/context is not
ported yet), anything else = error. Input formats are the golden ones: `input/<ENTITY>.txt` (one fixed-width record per
line, latin-1), `input/mq-requests.txt` (one 1000-byte payload per line). See `acceptance/README.md`, "Execution compliance".

Adapter resolution (first match): `--adapter FILE`, env `ACCEPTANCE_ADAPTER`, `<impl-path>/acceptance-adapter.sh`,
`acceptance/adapters/repo-contexts/adapter.sh` (default for this repository).

| Adapter | For | Notes |
|---|---|---|
| `repo-contexts/adapter.sh` | this repository (`contexts/<ctx>/` Maven modules) | `test` runs Maven on a temporary copy of the module; `run`/`roundtrip`/`contract` are delegated to `contexts/<ctx>/acceptance-adapter.sh` when the module provides one, otherwise `3` |
| `devmigration-skeleton/adapter.sh` | the `dev.migration.*` skeleton layout (`<impl>/cards`, `<impl>/messaging`) | real Java run of `CBACT02C` and `CARDDATA` round-trip through `CardExportJob`/`CardRecordCodec` (compiled classes only, nothing is written into the implementation) |
| `legacy-cobol/adapter.sh` | harness self-test | the "implementation" is the legacy COBOL itself (GnuCOBOL): every ready golden/round-trip test must PASS; proves goldens are reproducible and comparators are sound |
