#!/usr/bin/env python3
"""ctx_edges.py <outdir>: aggregates the edges between contexts from violations.tsv and xctl.tsv (produced by partition.py).
Prints 'edges.tsv': from_ctx, to_ctx, kind (DATA-W|DATA-R|NAV), n, examples. Integration subsets = connected components
of the graph restricted to the DATA-W and NAV edges (rule T3); DATA-R pairs without a write give a pair test (T4)."""
import sys, csv, collections
o = sys.argv[1]; E = collections.defaultdict(list)
for r in csv.DictReader(open(f'{o}/violations.tsv'), delimiter='\t'):
    k = 'DATA-W' if r['kind'] == 'WRITE-CROSS' else 'DATA-R'
    if r['owner_ctx'] != r['program_ctx']: E[(r['program_ctx'], r['owner_ctx'], k)].append(f"{r['program']}->{r['entity']}")
for r in csv.DictReader(open(f'{o}/xctl.tsv'), delimiter='\t'):
    if r['from_ctx'] != r['to_ctx']: E[(r['from_ctx'], r['to_ctx'], 'NAV')].append(f"{r['from_program']}->{r['to_program']}")
with open(f'{o}/edges.tsv', 'w') as f:
    f.write('from_ctx\tto_ctx\tkind\tn\tesempi\n')
    for (a, b, k), v in sorted(E.items()): f.write(f"{a}\t{b}\t{k}\t{len(v)}\t{';'.join(sorted(set(v))[:6])}\n")
par = {}
def find(x):
    par.setdefault(x, x)
    while par[x] != x: x = par[x]
    return x
for (a, b, k) in E:
    if k == 'DATA-W' and 'KERNEL' not in a + b: par[find(a)] = find(b)
comp = collections.defaultdict(set)
for x in list(par): comp[find(x)].add(x)
ctxs = sorted({a for a, b, k in E} | {b for a, b, k in E})
for c in sorted(comp.values(), key=lambda s: sorted(s)): print('SUBSET-W', sorted(c))
print('SOLO-NAV/READ', sorted(set(ctxs) - set(par)))
for (a, b, k) in sorted(E):
    if k == 'DATA-R' and 'KERNEL' not in a + b: print('PAIR-R', a, '->', b)
