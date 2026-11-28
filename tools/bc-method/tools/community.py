#!/usr/bin/env python3
"""community.py <outdir> [--seed 42] [--resolution 1.0]: consistency check (does NOT replace rules R0-R16).
Bipartite program-entity graph (weights: W=3, R=1, from access.tsv) plus XCTL edges (weight 0.5 - from xctl.tsv). Louvain with a fixed seed.
Prints, for each community, the partition.py contexts it contains and the purity = max share of one context. Requires networkx>=3.1."""
import sys, csv, collections, networkx as nx, argparse
ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('--seed', type=int, default=42); ap.add_argument('--resolution', type=float, default=1.0); a = ap.parse_args()
G = nx.Graph(); ctx = {}
for r in csv.DictReader(open(f'{a.out}/units.tsv'), delimiter='\t'): ctx[r['program']] = r['context']; G.add_node(r['program'])
for r in csv.DictReader(open(f'{a.out}/access.tsv'), delimiter='\t'):
    w = 3 if r['mode'] == 'W' else 1; e = 'E:' + r['entity']
    if G.has_edge(r['program'], e): G[r['program']][e]['weight'] += w
    else: G.add_edge(r['program'], e, weight=w)
for r in csv.DictReader(open(f'{a.out}/xctl.tsv'), delimiter='\t'):
    if G.has_edge(r['from_program'], r['to_program']): G[r['from_program']][r['to_program']]['weight'] += .5
    else: G.add_edge(r['from_program'], r['to_program'], weight=.5)
cs = nx.community.louvain_communities(G, weight='weight', seed=a.seed, resolution=a.resolution)
tot = 0
for i, c in enumerate(sorted(cs, key=lambda s: sorted(s))):
    pr = sorted(p for p in c if p in ctx); cnt = collections.Counter(ctx[p] for p in pr)
    if not pr: continue
    top = cnt.most_common(1)[0]; tot += top[1]
    print(f'C{i}\t{len(pr)} prog\tpurezza={top[1]/len(pr):.2f}\t{dict(cnt)}')
print(f'# agreement with partition.py: {tot}/{len(ctx)} programs ({tot/len(ctx):.2f}); seed={a.seed} res={a.resolution}')
