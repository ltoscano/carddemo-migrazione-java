#!/usr/bin/env bash
# Generates the golden fixtures ONCE from the legacy COBOL program (GnuCOBOL) and copies them into src/test/resources/golden/.
# Usage: scripts/gen-golden.sh <upstream-clone>
# Requirements: cobc (apt-get install gnucobol), python3+PyYAML, tools/legacy-analysis.  The clone is only read.
# After generation the fixtures are versioned and NOT regenerated at every build: the manifest (SHA-256) detects accidental changes.
set -euo pipefail
REPO="${1:?usage: gen-golden.sh <upstream-clone> (clone of aws-samples/aws-mainframe-modernization-carddemo at 59cc6c2)}"
HERE="$(cd "$(dirname "$0")/.." && pwd)"
TOOL="$HERE/../../tools/legacy-analysis"
OUT="$(mktemp -d)"
( cd "$TOOL" && python3 -m legacyscan golden --repo "$REPO" --config configs/carddemo.yaml --out "$OUT" )
DEST="$HERE/src/test/resources/golden/CBACT02C"
rm -rf "$DEST"; mkdir -p "$DEST"
cp "$OUT"/golden/CBACT02C/{expected.stdout,case.json,manifest.json,loader_CARDFILE.cbl} "$DEST/"
cp "$REPO/app/data/ASCII/carddata.txt" "$DEST/input-carddata.txt"      # same input used for the legacy run (sha256 in the manifest)
( cd "$DEST" && sha256sum expected.stdout case.json input-carddata.txt manifest.json > SHA256SUMS )
cat "$DEST/SHA256SUMS"
