#!/usr/bin/env bash
# Tools directory: $TOOLS if set; otherwise the first existing of $HOME/messaging-tools and /workspace/messaging-tools;
# otherwise $HOME/messaging-tools (to be created, see the Artemis download hint in start-local-infra.sh).
if [ -z "${TOOLS:-}" ]; then
  TOOLS="$HOME/messaging-tools"
  for d in "$HOME/messaging-tools" /workspace/messaging-tools; do [ -d "$d" ] && { TOOLS="$d"; break; }; done
fi
$TOOLS/broker/bin/artemis-service stop >/dev/null 2>&1 || true
/usr/lib/postgresql/17/bin/pg_ctl -D $TOOLS/pgdata -m fast stop >/dev/null 2>&1 || true
echo stopped
