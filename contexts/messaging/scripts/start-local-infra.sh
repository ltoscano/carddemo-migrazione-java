#!/usr/bin/env bash
# Start WITHOUT Docker: PostgreSQL 17 (port 5433, max_prepared_transactions=20) and Artemis 2.44.0 (port 61616).
# Requirements: postgresql (apt-get install postgresql), Artemis in $TOOLS/apache-artemis-2.44.0
#   (TOOLS=<dir> overrides; default: $HOME/messaging-tools, else /workspace/messaging-tools)
#   mkdir -p "$TOOLS" && cd "$TOOLS" && curl -sSfL -o artemis.tar.gz https://dlcdn.apache.org/activemq/activemq-artemis/2.44.0/apache-artemis-2.44.0-bin.tar.gz && tar xzf artemis.tar.gz
set -euo pipefail
# Tools directory: $TOOLS if set; otherwise the first existing of $HOME/messaging-tools and /workspace/messaging-tools;
# otherwise $HOME/messaging-tools (to be created, see the Artemis download hint in start-local-infra.sh).
if [ -z "${TOOLS:-}" ]; then
  TOOLS="$HOME/messaging-tools"
  for d in "$HOME/messaging-tools" /workspace/messaging-tools; do [ -d "$d" ] && { TOOLS="$d"; break; }; done
fi
[ -x "$TOOLS/apache-artemis-2.44.0/bin/artemis" ] || { echo "Artemis not found in $TOOLS/apache-artemis-2.44.0 (set TOOLS=<dir> or download it, see the header of this script)" >&2; exit 1; }
PGBIN=/usr/lib/postgresql/17/bin
PGDATA=$TOOLS/pgdata
if [ ! -d "$PGDATA" ]; then $PGBIN/initdb -D "$PGDATA" -U postgres --auth=trust >/dev/null; fi
$PGBIN/pg_ctl -D "$PGDATA" -o "-p 5433 -k /tmp -c max_prepared_transactions=20 -c listen_addresses=127.0.0.1" -l "$TOOLS/pg.log" -w start || true
psql -h 127.0.0.1 -p 5433 -U postgres -tc "select 1 from pg_database where datname='messaging'" | grep -q 1 || psql -h 127.0.0.1 -p 5433 -U postgres -c "create database messaging" >/dev/null
BROKER=$TOOLS/broker
if [ ! -d "$BROKER" ]; then "$TOOLS/apache-artemis-2.44.0/bin/artemis" create "$BROKER" --user artemis --password artemis --require-login --no-autotune >/dev/null; fi
"$BROKER/bin/artemis-service" start >/dev/null || true
for i in $(seq 1 60); do (echo > /dev/tcp/127.0.0.1/61616) 2>/dev/null && break; sleep 1; done
echo "PostgreSQL: $(psql -h 127.0.0.1 -p 5433 -U postgres -tAc 'show max_prepared_transactions') prepared tx max;  Artemis: porta 61616 $( (echo > /dev/tcp/127.0.0.1/61616) 2>/dev/null && echo UP || echo DOWN)"
