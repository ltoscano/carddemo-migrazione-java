#!/usr/bin/env python3
"""ownership.py --repo R --config C --out DIR : table context -> programs, copybooks, BMS, JCL, entities (ownership.tsv, copybooks.tsv).
Rules: C1 copybook used by programs of one context only -> of that context (private); C2 used by >= kernel_min_contexts (config rules.copybook_kernel_min_contexts, default 3)
domain contexts -> KERNEL-DOMAIN; C3 used by 2 contexts -> 'shared-pair' (bilateral contract, not kernel). BMS: map -> context of the program that uses it (cpy-bms COPY).
JCL: job -> context of the EXEC PGM program (if several contexts: the job is attributed to all, column 'jobs_multi'). Reads out/units.tsv and out/contexts.json produced by partition.py."""
import re, os, sys, csv, json, glob, argparse, collections, yaml
ap = argparse.ArgumentParser(); ap.add_argument('--repo', required=True); ap.add_argument('--config', required=True); ap.add_argument('--out', required=True); a = ap.parse_args()
cfg = yaml.safe_load(open(a.config)); P = {k: f'{a.repo}/{v}' for k, v in cfg['paths'].items()}
KM = cfg['rules'].get('copybook_kernel_min_contexts', 3)
ctxs = json.load(open(f'{a.out}/contexts.json')); pc = {p: c for c, v in ctxs.items() for p in v['programs']}
rd = lambda f: open(f, encoding='latin-1').read()
cp = collections.defaultdict(set); bms = collections.defaultdict(set)
for f in glob.glob(P['programs'] + '/*') + glob.glob(a.repo + '/app/app-*/cbl/*'):
    p = os.path.splitext(os.path.basename(f))[0].upper(); c = pc.get(p)
    if not c: continue
    for ln in rd(f).splitlines():
        if len(ln) > 7 and ln[6] not in '*/':
            m = re.search(r"\bCOPY\s+'?(?!REPLACING\b)([A-Z0-9]+)", ln[6:72])
            if m: cp[m.group(1)].add(c)
symb = {os.path.splitext(os.path.basename(f))[0].upper() for f in glob.glob(P['symbolic_maps'] + '/*')}
rows = []
with open(f'{a.out}/copybooks.tsv', 'w') as o:
    o.write('copybook\tclass\tcontexts\n')
    for k in sorted(cp):
        cs = sorted(cp[k]); dom = [c for c in cs if not c.startswith('KERNEL')]
        cl = 'bms-symbolic' if k in symb else ('private' if len(cs) == 1 else ('shared-pair' if len(cs) == 2 else ('KERNEL-DOMAIN' if len(cs) >= KM else 'shared-pair')))
        o.write(f"{k}\t{cl}\t{','.join(cs)}\n")
        if k in symb: bms[cs[0]].add(k)
jobs = collections.defaultdict(set)
for r in csv.DictReader(open(f'{a.out}/units.tsv'), delimiter='\t'):
    for j in (r['jobs'] or '').split(','):
        if j and j != '-': jobs[r['context']].add(j)
cl = {r['copybook']: r for r in csv.DictReader(open(f'{a.out}/copybooks.tsv'), delimiter='\t')}
with open(f'{a.out}/ownership.tsv', 'w') as o:
    o.write('context\tprograms\tcopybooks_private\tbms_maps\tjcl_jobs\tentities\n')
    for c, v in sorted(ctxs.items()):
        priv = sorted(k for k, r in cl.items() if r['class'] == 'private' and r['contexts'] == c)
        o.write(f"{c}\t{','.join(v['programs'])}\t{','.join(priv)}\t{','.join(sorted(bms[c]))}\t{','.join(sorted(jobs[c]))}\t{','.join(v['entities'])}\n")
