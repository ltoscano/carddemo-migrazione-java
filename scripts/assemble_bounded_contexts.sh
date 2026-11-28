#!/usr/bin/env bash
# Assembles docs/bounded-contexts.md = static head + generated analysis/partition-report.md + static tail.
set -euo pipefail
cd "$(dirname "$0")/.."
cat docs/bc-src/head.md analysis/partition-report.md docs/bc-src/tail.md > docs/bounded-contexts.md
echo "wrote docs/bounded-contexts.md ($(wc -l < docs/bounded-contexts.md) lines)"
