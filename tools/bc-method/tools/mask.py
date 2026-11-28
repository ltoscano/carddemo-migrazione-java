#!/usr/bin/env python3
"""mask.py --reclen N --mask OFFSET:LEN [--mask ...] < in.txt > out.txt
Replaces with '#' the non-deterministic fields (0-based offsets) of every fixed-length line. Masking rules: see section 'Non-deterministic parts'."""
import sys, argparse
ap = argparse.ArgumentParser(); ap.add_argument('--reclen', type=int, required=True); ap.add_argument('--mask', action='append', default=[])
a = ap.parse_args(); ms = [tuple(map(int, m.split(':'))) for m in a.mask]
for ln in sys.stdin.buffer.read().decode('latin-1').splitlines():
    if len(ln) > a.reclen: sys.exit(f'line of length {len(ln)} > {a.reclen}')
    ln = ln.ljust(a.reclen)   # LINE SEQUENTIAL strips trailing spaces
    for o, l in ms: ln = ln[:o] + '#' * l + ln[o + l:]
    sys.stdout.write(ln + '\n')
