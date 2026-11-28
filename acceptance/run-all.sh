#!/usr/bin/env bash
# CardDemo acceptance harness: runs every test of acceptance/manifest.json (one per issue) against the implementation.
#
#   acceptance/run-all.sh [--issue ID]... [--context CTX]... [--type TYPE]... [--impl-path DIR] [--adapter FILE]
#                         [--skip-xa] [--xa-module DIR] [--strict] [--verify-golden [--legacy-repo DIR]]
#                         [--report-dir DIR] [--list] [--quiet]
#
# Exit 0 only if no 'ready' test fails. With --issue (or --strict) a selected test that is PENDING, BLOCKED,
# NOT-IMPLEMENTED or SKIPPED exits 3. Reports: acceptance/reports/<timestamp>/{results.json,junit.xml,summary.txt}.
# See acceptance/README.md.
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
case "${1:-}" in -h|--help) sed -n '2,11p' "$0"; exit 0;; esac
command -v python3 >/dev/null || { echo "python3 is required" >&2; exit 2; }
exec python3 "$HERE/lib/runner.py" "$@"
