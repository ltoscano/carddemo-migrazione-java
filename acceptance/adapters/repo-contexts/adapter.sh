#!/usr/bin/env bash
# Default adapter for the migration repository layout: contexts/<ctx>/ Maven modules.
#   test <ctx> <selector|->  : mvn test on a temporary copy of contexts/<ctx> (nothing written into the repo)
#   run|roundtrip|contract   : delegated to contexts/<ctx>/acceptance-adapter.sh if present, else exit 3 (not implemented)
# Env: IMPL_PATH (repo root), ACCEPTANCE_CONTEXT, MVN_OFFLINE=1 (adds -o), ACCEPTANCE_BUILD_IN_PLACE=1 (no copy).
set -uo pipefail
op="${1:-}"; shift || true
IMPL="${IMPL_PATH:-$(pwd)}"
ctx="${ACCEPTANCE_CONTEXT:-}"
case "$op" in
  test)
    ctx="$1"; sel="${2:--}"; mod="$IMPL/contexts/$ctx"
    [ -f "$mod/pom.xml" ] || { echo "no Maven module at contexts/$ctx"; exit 3; }
    if [ "${ACCEPTANCE_BUILD_IN_PLACE:-0}" = 1 ]; then work="$mod"; else
      work="$(mktemp -d)/$ctx"; mkdir -p "$work"
      (cd "$mod" && tar --exclude=./target -cf - .) | (cd "$work" && tar -xf -)
    fi
    args=(-B -q test); [ "${MVN_OFFLINE:-0}" = 1 ] && args=(-o "${args[@]}")
    [ "$sel" != "-" ] && args+=("-Dtest=$sel" -Dsurefire.failIfNoSpecifiedTests=false)
    (cd "$work" && mvn "${args[@]}"); rc=$?
    [ "${ACCEPTANCE_BUILD_IN_PLACE:-0}" = 1 ] || rm -rf "$(dirname "$work")"
    exit $rc;;
  run|roundtrip|contract)
    [ "$op" = contract ] && ctx="$1"
    a="$IMPL/contexts/$ctx/acceptance-adapter.sh"
    [ -n "$ctx" ] && [ -x "$a" ] || { echo "contexts/$ctx/acceptance-adapter.sh not provided: $op $* is not implemented"; exit 3; }
    exec "$a" "$op" "$@";;
  *) echo "usage: adapter.sh run|roundtrip|contract|test ..."; exit 2;;
esac
