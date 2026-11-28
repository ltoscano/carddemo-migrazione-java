#!/usr/bin/env bash
# repeat.sh <repo> <outdir> : runs all the verifiable steps of the method and checks the expected outcomes. Exit 0 = everything reproduces.
# Prerequisites: python3>=3.10 with pyyaml and networkx (uses .venv if it exists), ripgrep, cobc 3.2.x. The repo is only read.
set -uo pipefail
REPO=$(readlink -f "$1"); OUT=$(mkdir -p "$2" && readlink -f "$2"); H=$(dirname "$(readlink -f "$0")"); cd "$H"
PY=python3; [ -x .venv/bin/python ] && PY=.venv/bin/python
ok=0; ko=0; chk() { if [ "$2" = "$3" ]; then echo "OK   $1"; ok=$((ok+1)); else echo "FAIL $1: expected '$3' got '$2'"; ko=$((ko+1)); fi; }
chk "repo commit" "$(git -C "$REPO" rev-parse HEAD)" 59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e
# P1-P3: partizione (R0-R16)
$PY partition.py --repo "$REPO" --config configs/carddemo.yaml --out "$OUT/p" > "$OUT/p.log" 2>&1
chk "sha256 contexts.json" "$(sha256sum "$OUT/p/contexts.json" | cut -c1-64)" f7c16d2fd7ee1b04b8ea36f67f3d7973806ead003ba56100654e4949f5fdfdd1
chk "base programs assigned (units.tsv)" "$(tail -n +2 "$OUT/p/units.tsv" | wc -l)" 31
chk "total programs in the contexts (base+modules)" "$($PY -c "import json;print(sum(len(v[\"programs\"]) for v in json.load(open(\"$OUT/p/contexts.json\")).values()))")" 44
chk "data entities" "$(tail -n +2 "$OUT/p/entities.tsv" | wc -l)" 11
chk "ownership violations" "$(grep -c WRITE-CROSS "$OUT/p/violations.tsv")" 4
# P4: edges between contexts and integration subsets
$PY tools/ctx_edges.py "$OUT/p" > "$OUT/p/subsets.txt"
chk "integration subset (DATA-W)" "$(grep SUBSET-W "$OUT/p/subsets.txt")" "SUBSET-W ['CTX-ACCTDATA', 'CTX-BATCH', 'CTX-TRANSACT']"
# P5: BMS fields
$PY tools/bms_fields.py "$REPO" "$OUT/p" 2> "$OUT/p/bms.log"; chk "named BMS fields" "$(tail -n +2 "$OUT/p/bms_fields.tsv" | wc -l)" 441
chk "BMS fields not in symbolic map" "$(tail -n +2 "$OUT/p/bms_fields.tsv" | awk -F'\t' '$8!="yes"' | wc -l)" 0
# P5b: ownership of copybooks/BMS/JCL per context
$PY tools/ownership.py --repo "$REPO" --config configs/carddemo.yaml --out "$OUT/p"
chk "copybooks per class (private/kernel/pair/bms)" "$(tail -n +2 "$OUT/p/copybooks.tsv" | cut -f2 | sort | uniq -c | awk '{printf "%s=%s ",$2,$1}')" "KERNEL-DOMAIN=14 bms-symbolic=17 private=27 shared-pair=9 "
# P6: check with community detection (decides nothing)
chk "Louvain agreement seed 42" "$($PY tools/community.py "$OUT/p" --seed 42 | tail -1 | sed 's/ *(.*//')" "# agreement with partition.py: 24/31 programs"
# P6b: legacyscan (independent implementation), if present
if [ -d "$H/../legacy-analysis" ]; then
  ( cd "$H/../legacy-analysis" && python3 -m legacyscan all --repo "$REPO" --config configs/carddemo.yaml --out "$OUT/ls1" > /dev/null 2>&1 && python3 -m legacyscan partition --repo "$REPO" --config configs/carddemo.yaml --out "$OUT/ls1" > /dev/null 2>&1 )
  chk "legacyscan partition.json (sha256 16)" "$(sha256sum "$OUT/ls1/partition.json" | cut -c1-16)" 54b42fa669bbccc1
fi
# P7: golden fixtures twice, same manifest
tools/gen_golden.sh "$REPO" "$OUT/g1" > /dev/null 2>&1; tools/gen_golden.sh "$REPO" "$OUT/g2" > /dev/null 2>&1
chk "reproducible golden manifest" "$(cmp -s "$OUT/g1/golden/MANIFEST.sha256" "$OUT/g2/golden/MANIFEST.sha256" && echo equal || echo different)" equal
chk "sha256 MANIFEST golden" "$(sha256sum "$OUT/g1/golden/MANIFEST.sha256" | cut -c1-64)" 798393cfed352e4454b3fa3fcad34f9d634655b0882bd3102095ed8c9b9988f1
chk "POSTTRAN rejected" "$(grep 'REJECTED' "$OUT/g1/golden/batch/POSTTRAN.stdout.txt" | tr -d ' ')" "TRANSACTIONSREJECTED:000000038"
# P8: screen comparison (synthetic self-test: 1 difference expected on ERRMSG)
$PY tools/compare_screen.py --fields "$OUT/p/bms_fields.tsv" --legacy tests/screens/selftest_legacy.json --new tests/screens/selftest_new.json --mask tests/screens/selftest_masks.json > "$OUT/cmp.txt" 2>/dev/null
chk "compare_screen autotest (exit=1, ERRMSG)" "$? $(cut -f2 "$OUT/cmp.txt")" "1 ERRMSG"
# P8b: golden legacyscan == golden bc-method (READCARD)
if [ -d "$H/../legacy-analysis" ]; then
  ( cd "$H/../legacy-analysis" && python3 -m legacyscan golden --repo "$REPO" --config configs/carddemo.yaml --out "$OUT/ls1" > /dev/null 2>&1 )
  chk "READCARD: legacyscan = bc-method" "$(cmp -s "$OUT/ls1/golden/CBACT02C/expected.stdout" "$OUT/g1/golden/cards/READCARD.stdout.txt" && echo equal || echo different)" equal
fi
# P9: MQ (rg, read-only)
cd "$REPO"
chk "MQ in the core (0 files)" "$(rg -il '\bMQ|MQPUT|MQGET|CMQ' app/cbl app/jcl app/cpy app/bms app/csd app/proc app/ctl app/app-transaction-type-db2 | wc -l)" 0
chk "programs with CALL 'MQ" "$(rg -l "CALL 'MQ" app | xargs -n1 basename | sort | paste -sd,)" "COACCT01.cbl,CODATE01.cbl,COPAUA0C.cbl"
chk "PUT/GET in SYNCPOINT (6) / NO-SYNCPOINT (2)" "$(rg -c 'MQ[GP]MO-SYNCPOINT|MQPMO-SYNCPOINT' app/app-vsam-mq/cbl | awk -F: '{s+=$2} END{print s}') $(rg -c 'NO-SYNCPOINT' app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl)" "6 2"
# P10: the XA commit/rollback proof is not repeated here: see contexts/messaging (XaAtomicityTargetPatternTest, docker-compose.yml)
echo "---- $ok ok, $ko failed"; [ $ko -eq 0 ]
