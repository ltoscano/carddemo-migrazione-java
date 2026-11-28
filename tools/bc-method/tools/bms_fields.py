#!/usr/bin/env python3
"""bms_fields.py <repo> [outdir]: extracts the named fields (DFHMDF) from the BMS maps and checks them against the symbolic map (cpy-bms).
Output: <outdir>/bms_fields.tsv  (map, field, row, col, length, attrb, input|output, in_symbolic_map)
The format is the one used by compare_screen.py. Read-only."""
import re, sys, os, glob
repo = sys.argv[1]; out = sys.argv[2] if len(sys.argv) > 2 else '.'
rows = []; bad = 0
for f in sorted(glob.glob(f'{repo}/app/bms/*.bms')):
    m = os.path.splitext(os.path.basename(f))[0].upper()
    stmts, cur = [], ''
    for ln in open(f, encoding='latin-1').read().splitlines():
        if ln.startswith('*') or not ln.strip(): continue
        cont = len(ln) >= 72 and ln[71] == '-'
        cur += (ln[:71] if cont else ln).rstrip() + ('' if cont else '\n')
        if not cont: stmts.append(cur); cur = ''
    sym = open(glob.glob(f'{repo}/app/cpy-bms/{m}.[Cc][Pp][Yy]')[0], encoding='latin-1').read()
    for s in stmts:
        mm = re.match(r'(\S+)\s+DFHMDF\s+(.*)', s.replace('\n', ' '))
        if not mm: continue
        name, ops = mm.groups()
        pos = re.search(r'POS=\((\d+),(\d+)\)', ops); ln_ = re.search(r'LENGTH=(\d+)', ops); at = re.search(r'ATTRB=\(([^)]*)\)', ops)
        attrs = at.group(1) if at else ''
        mode = 'input' if ('UNPROT' in attrs or not re.search(r'ASKIP|PROT', attrs)) else 'output'
        insym = bool(re.search(rf'\b{name}[IO]\b', sym))
        bad += (not insym)
        rows.append((m, name, pos.group(1), pos.group(2), ln_.group(1) if ln_ else '', attrs, mode, 'yes' if insym else 'NO'))
os.makedirs(out, exist_ok=True)
with open(f'{out}/bms_fields.tsv', 'w') as o:
    o.write('map\tfield\trow\tcol\tlength\tattrb\tmode\tin_symbolic_map\n')
    for r in rows: o.write('\t'.join(r) + '\n')
print(f'{len(rows)} named fields in {len(set(r[0] for r in rows))} maps; not found in the symbolic map: {bad}')
