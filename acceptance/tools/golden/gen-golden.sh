#!/usr/bin/env bash
# Generate the golden fixtures by running the ORIGINAL CardDemo COBOL with GnuCOBOL.
#
#   acceptance/tools/golden/gen-golden.sh [--legacy-repo DIR] [--out DIR] [--program P]... [--golden-change ISSUE]
#
# Default --out is acceptance/golden. Writing into acceptance/golden is refused unless
# --golden-change <issue id> is given (rule golden-change, see acceptance/README.md).
# Without --program every program and the dataset oracles are regenerated and GOLDEN.sha256 is rewritten.
# Requirements: cobc (GnuCOBOL 3.2.0 was used), python3, git. The legacy checkout is only read.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ACC="$(cd "$HERE/../.." && pwd)"
LEGACY="${LEGACY_REPO:-$ACC/../upstream}"
OUT="$ACC/golden"
CHANGE=""
ARGS=()
while [ $# -gt 0 ]; do
  case "$1" in
    --legacy-repo) LEGACY="$2"; shift 2;;
    --out) OUT="$2"; shift 2;;
    --program) ARGS+=(--program "$2"); shift 2;;
    --golden-change) CHANGE="$2"; shift 2;;
    -h|--help) sed -n '2,10p' "$0"; exit 0;;
    *) echo "unknown option: $1" >&2; exit 2;;
  esac
done
[ -d "$LEGACY/app/cbl" ] || { echo "legacy checkout not found: $LEGACY (set LEGACY_REPO or --legacy-repo)" >&2; exit 2; }
OUT_ABS="$(mkdir -p "$OUT" && cd "$OUT" && pwd)"
if [ "$OUT_ABS" = "$ACC/golden" ] && [ -z "$CHANGE" ]; then
  echo "refusing to overwrite the committed goldens without --golden-change <issue id>" >&2; exit 2
fi
python3 "$HERE/gen_golden.py" --repo "$LEGACY" --out "$OUT_ABS" "${ARGS[@]}"
if [ ${#ARGS[@]} -gt 0 ] && [ -f "$OUT_ABS/GOLDEN.sha256" ]; then
  python3 -c "import sys; sys.path.insert(0, '$HERE'); import gen_golden; gen_golden.write_index('$OUT_ABS')"
fi
[ -n "$CHANGE" ] && echo "golden regenerated for golden-change issue: $CHANGE (commit GOLDEN.sha256 diff in the same PR)"
exit 0
