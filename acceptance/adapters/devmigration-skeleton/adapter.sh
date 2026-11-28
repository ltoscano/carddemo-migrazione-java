#!/usr/bin/env bash
# Adapter for the dev.migration.* skeleton layout (<impl>/cards, <impl>/messaging Maven modules).
#   run CBACT02C ...           : real Java run through CardExportJob (needs <impl>/cards/target/classes)
#   roundtrip CARDDATA in out  : CardRecordCodec parse + format of every record
#   test cards|messaging <sel> : mvn test on a temporary copy of the module (MVN_OFFLINE=1 adds -o)
#   anything else              : exit 3 (not implemented in this skeleton)
# Nothing is written into the implementation directory.
set -uo pipefail
op="${1:-}"; shift || true
IMPL="${IMPL_PATH:?}"; HERE="$(cd "$(dirname "$0")" && pwd)"
classes="$IMPL/cards/target/classes"
bridge() {
  [ -d "$classes" ] || { echo "cards module not compiled ($classes missing)"; exit 3; }
  cp="$classes"
  for j in $(find "${HOME}/.m2/repository/org/springframework/spring-context" -name 'spring-context-*.jar' 2>/dev/null | head -1); do cp="$cp:$j"; done
  out="$(mktemp -d)"
  javac -nowarn -d "$out" -cp "$cp" "$HERE/AcceptanceRunner.java" 2>&1 | grep -v '^warning\|^Note' || true
  java -cp "$out:$cp" AcceptanceRunner "$@"; rc=$?; rm -rf "$out"; return $rc
}
case "$op" in
  run)
    prog="$1"; in="$2"; out="$3"
    case "$prog" in
      CBACT02C) bridge run-cbact02c "$in/CARDDATA.txt" "$out" || exit 2;;
      *) echo "$prog not implemented in the dev.migration skeleton"; exit 3;;
    esac;;
  roundtrip)
    ent="$1"
    case "$ent" in
      CARDDATA) bridge roundtrip-carddata "$2" "$3" || exit 2;;
      *) echo "$ent not implemented in the dev.migration skeleton"; exit 3;;
    esac;;
  test)
    ctx="$1"; sel="${2:--}"; mod="$IMPL/$ctx"
    [ -f "$mod/pom.xml" ] || { echo "no module $ctx in $IMPL"; exit 3; }
    work="$(mktemp -d)/$ctx"; mkdir -p "$work"
    (cd "$mod" && tar --exclude=./target -cf - .) | (cd "$work" && tar -xf -)
    args=(-B -q test); [ "${MVN_OFFLINE:-0}" = 1 ] && args=(-o "${args[@]}")
    [ "$sel" != "-" ] && args+=("-Dtest=$sel" -Dsurefire.failIfNoSpecifiedTests=false)
    (cd "$work" && mvn "${args[@]}"); rc=$?
    rm -rf "$(dirname "$work")"; exit $rc;;
  contract) echo "contract export not implemented in the dev.migration skeleton"; exit 3;;
  *) exit 2;;
esac
