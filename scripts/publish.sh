#!/usr/bin/env bash
# Publish this repository on GitHub: create the public repo, push the tree, upsert labels, open the issues in
# topological order (the order of issues-index.json) and close the "close-on-publish" ones with a comment that
# links the commit. Idempotent: issues are matched by the hidden marker "<!-- carddemo-key: KEY -->".
#
# NEVER run it without the explicit confirmation of the repository owner. Always start with --dry-run.
#
# Requirements: gh (authenticated, scope repo), git, python3, jq.
# Usage: scripts/publish.sh [--dry-run] [--repo OWNER/NAME] [--pause SECONDS] [--include-acceptance | --exclude-acceptance]
#   --dry-run              print what would happen; no repository, push, label, issue or comment is created.
#   acceptance/            INCLUDED by default (--include-acceptance is accepted as an explicit alias). Refused unless
#                          acceptance/README.md exists and contains the section "Execution compliance".
#                          acceptance/reports/, target/ and __pycache__/ are never committed.
#   --exclude-acceptance   leave acceptance/ out of the commit.
set -euo pipefail
REPO="ltoscano/carddemo-migrazione-java"; PAUSE=3; DRY=0; ACC=1
DESC="Java migration of the AWS CardDemo COBOL application, split into bounded contexts: method, analysis, backlog and tested skeletons"
while [ $# -gt 0 ]; do
  case "$1" in
    --repo) REPO="$2"; shift 2;;
    --pause) PAUSE="$2"; shift 2;;
    --dry-run) DRY=1; shift;;
    --include-acceptance) ACC=1; shift;;
    --exclude-acceptance) ACC=0; shift;;
    *) echo "unknown option $1" >&2; exit 2;;
  esac
done
# gh with retries: transient network errors (TLS timeouts) must not abort a long run; issues are matched by their hidden key, so a re-run is safe.
gh() { local n=0; until command gh "$@"; do n=$((n+1)); [ "$n" -ge 6 ] && return 1; echo "[publish] gh retry $n: $1 $2" >&2; sleep $((n*8)); done; }
HERE="$(cd "$(dirname "$0")" && pwd)"; ROOT="$(dirname "$HERE")"; cd "$ROOT"
PLAN="python3 $HERE/publish_plan.py"
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
say() { printf '[publish]%s %s\n' "$([ "$DRY" = 1 ] && echo ' (dry-run)')" "$*"; }
run() { if [ "$DRY" = 1 ]; then say "would run: $*"; else "$@"; fi; }

# --- guard on acceptance/
if [ "$ACC" = 1 ]; then
  if [ ! -f acceptance/README.md ] || ! grep -qi '^#\{1,4\} .*Execution compliance' acceptance/README.md; then
    echo "refused: --include-acceptance needs acceptance/README.md with a section 'Execution compliance'" >&2; exit 3
  fi
  say "acceptance/ INCLUDED"
else
  say "acceptance/ EXCLUDED (--exclude-acceptance)"
fi

# --- repository, commit, push
say "repository $REPO (public)"
if [ "$DRY" = 1 ]; then
  say "would create public repo $REPO if missing, with description: $DESC"
else
  gh repo view "$REPO" >/dev/null 2>&1 || gh repo create "$REPO" --public --description "$DESC"
fi
say "commit and push"
if [ "$DRY" = 1 ]; then
  EXCL=(-not -path './.git/*' -not -path './acceptance/reports/*' -not -path '*/target/*' -not -path '*/__pycache__/*' -not -name '*.pyc')
  [ "$ACC" = 1 ] || EXCL+=(-not -path './acceptance/*')
  n=$(find . -type f "${EXCL[@]}" | wc -l)
  say "acceptance files in the commit: $(find ./acceptance -type f "${EXCL[@]}" 2>/dev/null | wc -l) (reports/, target/, __pycache__ excluded)"
  say "would commit $n files on branch main and push to https://github.com/$REPO"
  COMMIT="<commit-sha>"
else
  [ -d .git ] || git init -b main >/dev/null
  git remote get-url origin >/dev/null 2>&1 || git remote add origin "https://github.com/$REPO.git"
  PATHSPEC=(.)   # acceptance/reports/, target/ and __pycache__/ are excluded by .gitignore
  [ "$ACC" = 1 ] || PATHSPEC+=(':!acceptance')
  git add -A -- "${PATHSPEC[@]}"
  git diff --cached --quiet || git commit -q -m "Add migration backlog, analysis, method documents and tested skeletons"
  git push -u origin main
  COMMIT="$(git rev-parse HEAD)"
fi

# --- labels
say "labels"
$PLAN labels | while IFS=$'\t' read -r name color desc; do
  if [ "$DRY" = 1 ]; then say "would upsert label $name"; continue; fi
  gh label create "$name" --repo "$REPO" --color "$color" --description "$desc" --force >/dev/null
done

# --- issues
say "reading existing issues"
if [ "$DRY" = 1 ]; then echo '[]' > "$TMP/existing.json"; else
  gh issue list --repo "$REPO" --state all --limit 1000 --json number,title,body > "$TMP/existing.json"
fi
echo '{}' > "$TMP/map.json"
jq -r '.[] | select(.body != null) | [(.body | capture("<!-- carddemo-key: (?<k>[^ ]+) -->").k? // empty), (.number|tostring)] | @tsv' "$TMP/existing.json" > "$TMP/known.tsv" || true
while IFS=$'\t' read -r k n; do [ -n "$k" ] && jq --arg k "$k" --argjson n "$n" '.[$k]=$n' "$TMP/map.json" > "$TMP/m2" && mv "$TMP/m2" "$TMP/map.json"; done < "$TMP/known.tsv"

say "pass 1: create missing issues in topological order"
$PLAN list > "$TMP/list.tsv"
n_new=0; i=0
while IFS=$'\t' read -r key file title labels; do
  i=$((i+1))
  if jq -e --arg k "$key" 'has($k)' "$TMP/map.json" >/dev/null; then say "exists: $key -> #$(jq -r --arg k "$key" '.[$k]' "$TMP/map.json")"; continue; fi
  if [ "$DRY" = 1 ]; then say "would create #$i $key [$labels]: $title"; n_new=$((n_new+1)); continue; fi
  $PLAN body "$key" "$TMP/map.json" > "$TMP/body.md"
  args=(); IFS=',' read -ra L <<< "$labels"; for l in "${L[@]}"; do args+=(--label "$l"); done
  url="$(gh issue create --repo "$REPO" --title "$title" --body-file "$TMP/body.md" "${args[@]}")"
  num="${url##*/}"
  jq --arg k "$key" --argjson n "$num" '.[$k]=$n' "$TMP/map.json" > "$TMP/m2" && mv "$TMP/m2" "$TMP/map.json"
  say "created $key -> $url"; n_new=$((n_new+1)); sleep "$PAUSE"
done < "$TMP/list.tsv"

say "pass 2: final bodies (resolved dependencies + Blocks cross-links)"
if [ "$DRY" = 1 ]; then
  say "would rewrite each body replacing {{dep:KEY}} with #number and adding the Blocks section"
else
  gh issue list --repo "$REPO" --state all --limit 1000 --json number,body > "$TMP/current.json"
  while IFS=$'\t' read -r key file title labels; do
    num="$(jq -r --arg k "$key" '.[$k]' "$TMP/map.json")"
    $PLAN body "$key" "$TMP/map.json" > "$TMP/final.md"
    jq -r --argjson n "$num" '.[] | select(.number==$n) | .body' "$TMP/current.json" > "$TMP/cur.md"
    if diff -q <(sed -e '$a\' "$TMP/cur.md" | tr -d '\r') <(sed -e '$a\' "$TMP/final.md") >/dev/null; then continue; fi
    gh issue edit "$num" --repo "$REPO" --body-file "$TMP/final.md" >/dev/null
    say "updated #$num ($key)"; sleep "$PAUSE"
  done < "$TMP/list.tsv"
fi

say "close the issues already satisfied by the skeletons (close-on-publish)"
n_closed=0
for key in $($PLAN retro); do
  note="Tracked retroactively: deviation from method (issues before code, §9.2). The work exists in the tested skeleton, commit $COMMIT (https://github.com/$REPO/commit/$COMMIT). Closing as done."
  if [ "$DRY" = 1 ]; then say "would close $key with comment: $note"; n_closed=$((n_closed+1)); continue; fi
  num="$(jq -r --arg k "$key" '.[$k]' "$TMP/map.json")"
  if [ "$(gh issue view "$num" --repo "$REPO" --json state -q .state)" = "OPEN" ]; then
    gh issue close "$num" --repo "$REPO" --comment "$note" >/dev/null; n_closed=$((n_closed+1)); say "closed #$num ($key)"; sleep "$PAUSE"
  fi
done
say "summary: $n_new issues to create/created, $n_closed closed on publish, acceptance included: $([ "$ACC" = 1 ] && echo yes || echo no)"
$PLAN stats
