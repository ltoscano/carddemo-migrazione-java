#!/usr/bin/env bash
# XA acceptance tests of the messaging context against PostgreSQL 17.12 + ActiveMQ Artemis 2.44.0 in Docker Compose.
#
#   acceptance/xa/run-xa.sh [--module DIR | --impl-path DIR] [--report FILE] [--keep-up]
#
# 1. checks Docker (docker or sudo -n docker), 2. frees ports 5433/61616/8161 if a local (non-Docker) infrastructure
# holds them (LOCAL_INFRA_STOP/LOCAL_INFRA_START, default <module>/scripts/{stop,start}-local-infra.sh) and restores it
# at exit, 3. compose up + readiness, 4. mvn test with XA on (expected 9 run / 0 failures), 5. negative control with
# XA off (expected exactly 2 failures: the two rollback tests), 6. compose down. The module is copied to a temporary
# directory: nothing is written into the implementation. Exit 0 = both expectations met, 1 = not met, 2 = setup error,
# 3 = no messaging module found. Timings of every phase go to the report (JSON) and to stdout.
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; ACC="$(cd "$HERE/.." && pwd)"; ROOT="$(cd "$ACC/.." && pwd)"
MODULE=""; IMPL="$ROOT"; REPORT="$(mktemp)"; KEEP=0
while [ $# -gt 0 ]; do case "$1" in
  --module) MODULE="$2"; shift 2;; --impl-path) IMPL="$2"; shift 2;; --report) REPORT="$2"; shift 2;; --keep-up) KEEP=1; shift;;
  -h|--help) sed -n '2,13p' "$0"; exit 0;; *) echo "unknown option $1"; exit 2;; esac; done
if [ -z "$MODULE" ]; then
  for c in "$IMPL/contexts/messaging" "$IMPL/messaging"; do [ -f "$c/pom.xml" ] && { MODULE="$c"; break; }; done
fi
export DOCKER_HOST="${DOCKER_HOST:-unix:///var/run/docker.sock}"
COMPOSE="$HERE/docker-compose.yml"; EXPECT="$HERE/xa-expectations.json"
WORK="$(mktemp -d)"; PH="$WORK/phases.tsv"; : > "$PH"
STOPPED_LOCAL=0; UP=0; ERR=""
log() { printf '%s %s\n' "$(date '+%H:%M:%S %Z')" "$*"; }
phase() { PH_NAME="$1"; PH_T0=$(date +%s.%N); PH_S=$(date '+%H:%M:%S'); log ">> $1"; }
endphase() { local t1; t1=$(date +%s.%N); printf '%s\t%s\t%s\t%.1f\t%s\n' "$PH_NAME" "$PH_S" "$(date '+%H:%M:%S')" "$(awk "BEGIN{print $t1-$PH_T0}")" "$1" >> "$PH"; log "<< $PH_NAME ($1)"; }
report() {
  python3 - "$REPORT" "$PH" "$WORK" "$ERR" "$MODULE" <<'PY'
import json, os, sys
rep, ph, work, err, module = sys.argv[1:]
phases = [dict(zip(['phase', 'start', 'end', 'seconds', 'result'], l.rstrip('\n').split('\t'))) for l in open(ph) if l.strip()]
out = {'module': module, 'timezone': 'Europe/Rome', 'phases': phases, 'error': err or None}
for m in ('xa_on', 'xa_off'):
    p = os.path.join(work, m + '.json')
    out[m] = json.load(open(p)) if os.path.exists(p) else {'ok': False, 'problems': ['not run']}
    out[m].pop('cases', None) if out[m].get('ok') else None
json.dump(out, open(rep, 'w'), indent=1)
PY
}
cleanup() {
  set +e
  if [ "$UP" = 1 ] && [ "$KEEP" = 0 ]; then phase compose_down; "${DK[@]}" compose -f "$COMPOSE" down -v >/dev/null 2>&1; endphase "rc=$?"; fi
  if [ "$STOPPED_LOCAL" = 1 ]; then phase restore_local_infra; bash -c "$LOCAL_START" >/dev/null 2>&1; endphase "rc=$?"; fi
  report; rm -rf "$WORK"
}
trap cleanup EXIT
[ -n "$MODULE" ] || { ERR="no messaging module (contexts/messaging or messaging) under $IMPL"; echo "$ERR"; exit 3; }
phase docker_check
if docker info >/dev/null 2>&1; then DK=(docker); elif sudo -n docker info >/dev/null 2>&1; then DK=(sudo -n docker); else
  ERR="docker not available (start dockerd; socket $DOCKER_HOST)"; endphase fail; exit 2; fi
"${DK[@]}" compose version >/dev/null 2>&1 || { ERR="docker compose plugin missing"; endphase fail; exit 2; }
endphase "$("${DK[@]}" version --format 'engine {{.Server.Version}}' 2>/dev/null)"
port_busy() { (echo > "/dev/tcp/127.0.0.1/$1") 2>/dev/null; }
phase free_ports
LOCAL_STOP="${LOCAL_INFRA_STOP:-$MODULE/scripts/stop-local-infra.sh}"; LOCAL_START="${LOCAL_INFRA_START:-$MODULE/scripts/start-local-infra.sh}"
if port_busy 5433 || port_busy 61616 || port_busy 8161; then
  if "${DK[@]}" ps --format '{{.Ports}}' | grep -qE ':(5433|61616|8161)->'; then ERR="ports held by another container: stop it first"; endphase fail; exit 2; fi
  [ -n "$LOCAL_STOP" ] && bash -c "$LOCAL_STOP" >/dev/null 2>&1 || { ERR="ports busy and LOCAL_INFRA_STOP failed: $LOCAL_STOP"; endphase fail; exit 2; }
  STOPPED_LOCAL=1
  for i in $(seq 1 40); do port_busy 5433 || port_busy 61616 || break; sleep 0.5; done
  if port_busy 5433 || port_busy 61616; then ERR="ports 5433/61616 still busy after $LOCAL_STOP (set LOCAL_INFRA_STOP/LOCAL_INFRA_START, or the TOOLS variable those scripts read, to the commands that stop/start your local PostgreSQL/Artemis)"; endphase fail; exit 2; fi
  endphase "local infrastructure stopped (restored at exit)"
else endphase "ports free"; fi
phase compose_up
"${DK[@]}" compose -f "$COMPOSE" up -d >"$WORK/up.log" 2>&1 || { ERR="compose up failed: $(tail -3 "$WORK/up.log")"; endphase fail; exit 2; }
UP=1; endphase ok
phase wait_ready
ok=0
for i in $(seq 1 90); do
  if "${DK[@]}" compose -f "$COMPOSE" exec -T postgres pg_isready -U postgres -d messaging >/dev/null 2>&1 \
     && "${DK[@]}" compose -f "$COMPOSE" logs artemis 2>&1 | grep -qE 'AMQ221007|Server is now active'; then ok=1; break; fi
  sleep 1
done
PGV=$("${DK[@]}" compose -f "$COMPOSE" exec -T postgres psql -U postgres -d messaging -tAc 'show server_version' 2>/dev/null | tr -d '\r' | cut -d' ' -f1)
[ "$ok" = 1 ] || { ERR="services not ready after 90 s"; endphase fail; exit 2; }
endphase "postgres $PGV, artemis ready"
MVN=(mvn -B); [ "${MVN_OFFLINE:-0}" = 1 ] && MVN+=(-o)
copy() { rm -rf "$WORK/mod"; mkdir -p "$WORK/mod"; (cd "$MODULE" && tar --exclude=./target -cf - .) | (cd "$WORK/mod" && tar -xf -); }
phase mvn_xa_on
copy; (cd "$WORK/mod" && "${MVN[@]}" test) > "$WORK/xa_on.log" 2>&1
python3 "$HERE/surefire.py" xa_on "$WORK/mod/target/surefire-reports" "$EXPECT" > "$WORK/xa_on.json"; on=$?
endphase "$(grep -E 'Tests run: [0-9]+, Failures: [0-9]+, Errors: [0-9]+, Skipped: [0-9]+$' "$WORK/xa_on.log" | tail -1 | sed 's/\[[A-Z]*\] //') expectation=$([ $on = 0 ] && echo met || echo NOT-met)"
phase mvn_xa_off
CLS=$(python3 -c "import json;print(json.load(open('$EXPECT'))['xa_off']['test_class'])"); PROP=$(python3 -c "import json;print(json.load(open('$EXPECT'))['xa_off']['disable_property'])")
copy; (cd "$WORK/mod" && "${MVN[@]}" test -Dtest="$CLS" -DargLine="-D$PROP=false") > "$WORK/xa_off.log" 2>&1
python3 "$HERE/surefire.py" xa_off "$WORK/mod/target/surefire-reports" "$EXPECT" > "$WORK/xa_off.json"; off=$?
endphase "$(grep -E 'Tests run: [0-9]+, Failures: [0-9]+, Errors: [0-9]+, Skipped: [0-9]+$' "$WORK/xa_off.log" | tail -1 | sed 's/\[[A-Z]*\] //') expectation=$([ $off = 0 ] && echo met || echo NOT-met)"
[ $on = 0 ] && [ $off = 0 ] && exit 0 || exit 1
