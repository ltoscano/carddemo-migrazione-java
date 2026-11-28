#!/usr/bin/env python3
"""compare_screen.py --fields out/bms_fields.tsv --legacy legacy.json --new new.json [--mask masks.json]
Compares, field by field, a legacy BMS screen with the REST response of the new system.
Input format (same for both sides):  {"map":"COSGN0A","fields":{"USERID":"ADMIN001","ERRMSG":"..."},"cursor":[row,col]}
 - 'fields' uses the DFHMDF names of bms_fields.tsv (same names as the symbolic map: O/I suffix excluded).
Comparison rules (deterministic):
  C1 only the 'output' fields of bms_fields.tsv enter the content comparison; 'input' fields are compared only if present on the legacy side.
  C2 normalized value = rstrip of trailing spaces; empty string == absent field.
  C3 numeric field (edited picture): the value is compared after removing spaces and thousands separators, with Decimal (never float).
  C4 fields in masks.json ({"MAP.FIELD":"regex"}) -> the matching part is replaced by '#' before the comparison (non-deterministic fields only: date/time, id).
  C5 length > 'length' of bms_fields.tsv on the new side = difference ('truncation' not emulated).
  C6 cursor: compared if present on both sides.
Outcome: exit 0 if zero differences; otherwise prints 'MAP<TAB>FIELD<TAB>legacy<TAB>new<TAB>reason' and exit 1."""
import sys, json, csv, re, argparse
from decimal import Decimal, InvalidOperation
ap = argparse.ArgumentParser(); ap.add_argument('--fields', required=True); ap.add_argument('--legacy', required=True); ap.add_argument('--new', required=True); ap.add_argument('--mask')
a = ap.parse_args()
L, N = json.load(open(a.legacy)), json.load(open(a.new)); masks = json.load(open(a.mask)) if a.mask else {}
if L['map'] != N['map']: sys.exit(f"different maps: {L['map']} != {N['map']}")
meta = {r['field']: r for r in csv.DictReader(open(a.fields), delimiter='\t') if r['map'] == L['map']}
def norm(m, f, v):
    v = '' if v is None else str(v).rstrip()
    rx = masks.get(f'{m}.{f}')
    if rx: v = re.sub(rx, lambda x: '#' * len(x.group(0)), v)
    return v
def num(v):
    try: return Decimal(re.sub(r'[,\s]', '', v))
    except InvalidOperation: return None
diffs = []
for f in sorted(set(L['fields']) | set(N['fields'])):
    md = meta.get(f)
    if md is None: diffs.append((f, L['fields'].get(f), N['fields'].get(f), 'field not present in the BMS')); continue
    if md['mode'] == 'input' and f not in L['fields']: continue
    lv, nv = norm(L['map'], f, L['fields'].get(f)), norm(L['map'], f, N['fields'].get(f))
    if len(nv) > int(md['length']): diffs.append((f, lv, nv, f"C5 lunghezza {len(nv)} > {md['length']}")); continue
    if lv == nv: continue
    ln_, nn_ = num(lv), num(nv)
    if ln_ is not None and nn_ is not None and ln_ == nn_: continue
    diffs.append((f, lv, nv, 'different value'))
if L.get('cursor') and N.get('cursor') and L['cursor'] != N['cursor']: diffs.append(('<cursor>', L['cursor'], N['cursor'], 'C6 cursore'))
for f, lv, nv, why in diffs: print(f"{L['map']}\t{f}\t{lv}\t{nv}\t{why}")
print(f"# {L['map']}: {len(diffs)} differences over {len(set(L['fields']) | set(N['fields']))} fields", file=sys.stderr)
sys.exit(1 if diffs else 0)
