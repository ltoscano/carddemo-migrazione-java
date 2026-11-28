#!/usr/bin/env bash
# Harness self-test adapter: the "implementation" is the original COBOL run with GnuCOBOL.
# Requires cobc and the legacy checkout (LEGACY_REPO, default <repo>/upstream).
#   run <PROGRAM> <input-dir> <out-dir> <golden-manifest>  : runs the COBOL via tools/golden/gen_golden.py into a temp dir
#   roundtrip <ENTITY> <in> <out>                         : loads the records into a GnuCOBOL INDEXED file and dumps them back
#   contract|test                                          : exit 3 (not applicable)
set -uo pipefail
op="${1:-}"; shift || true
ACC="${ACCEPTANCE_DIR:?}"; LEGACY="${LEGACY_REPO:-${ACCEPTANCE_ROOT:?}/upstream}"
command -v cobc >/dev/null || { echo "cobc not found"; exit 2; }
case "$op" in
  run)
    prog="$1"; out="$3"; tmp="$(mktemp -d)"
    python3 "$ACC/tools/golden/gen_golden.py" --repo "$LEGACY" --out "$tmp/g" --program "$prog" >/dev/null || exit 2
    cp "$tmp/g/$prog/expected/stdout" "$tmp/g/$prog/expected/rc" "$out/"
    cp -r "$tmp/g/$prog/expected/data/." "$out/data/" 2>/dev/null || true
    cp -r "$tmp/g/$prog/expected/mq/." "$out/mq/" 2>/dev/null || true
    rm -rf "$tmp";;
  roundtrip)
    ent="$1"; in="$2"; out="$3"
    python3 - "$ACC" "$ent" "$in" "$out" <<'PY' || exit 2
import json, os, subprocess, sys, tempfile
acc, ent, inp, out = sys.argv[1:]
sys.path.insert(0, os.path.join(acc, 'tools', 'golden'))
import gen_golden as G
spec = json.load(open(os.path.join(acc, 'tools', 'golden', 'programs.json')))['datasets'][ent]
w = tempfile.mkdtemp()
if not spec.get('key'):
    open(out, 'w', encoding='latin-1').write(open(inp, encoding='latin-1').read()); sys.exit(0)
ld = G.build_tpl(w, 'ld', 'loader.tpl', spec['reclen'], spec['key'])
dp = G.build_tpl(w, 'dp', 'dumper.tpl', spec['reclen'], spec['key'])
env = dict(os.environ, LC_ALL='C')
subprocess.run([ld], env=dict(env, DD_INF=inp, DD_OUTF=os.path.join(w, 'f.idx')), check=True)
subprocess.run([dp], env=dict(env, DD_INF=os.path.join(w, 'f.idx'), DD_OUTF=os.path.join(w, 'f.seq')), check=True)
G.write_records(G.read_seq(os.path.join(w, 'f.seq'), spec['reclen']), 'text', out)
PY
    ;;
  contract|test) echo "not applicable to the legacy self-test"; exit 3;;
  *) exit 2;;
esac
