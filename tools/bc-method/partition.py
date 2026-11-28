#!/usr/bin/env python3
"""partition.py - derives the bounded-context partition of a COBOL/CICS/JCL app
applying the rules R0..R14 of the method (see docs/bounded-context-method.md).
Usage:  python3 partition.py --repo <repo> --config configs/carddemo.yaml --out <outdir>
Read-only on the repo. Deterministic (sorted) outputs in <outdir>:
  access.tsv  entities.tsv  units.tsv  contexts.json  violations.tsv  metrics.tsv
"""
import re, os, sys, json, glob, collections, hashlib
import yaml, argparse
ap = argparse.ArgumentParser(); ap.add_argument('--repo', required=True); ap.add_argument('--config', required=True); ap.add_argument('--out', required=True)
A_ = ap.parse_args(); REPO, OUT = A_.repo, A_.out; CFG = yaml.safe_load(open(A_.config))
KMIN = CFG['rules']['kernel_min_readers']; os.makedirs(OUT, exist_ok=True)
P_ = {k: f'{REPO}/{v}' for k, v in CFG['paths'].items()}
rd = lambda p: open(p, encoding='latin-1').read()
def code(text):                       # columns 7-72, without comments (col.7 in '*/')
    return [l[6:72].rstrip() for l in text.splitlines() if len(l) > 7 and l[6] not in '*/']
norm = lambda ls: re.sub(r'\s+', ' ', ' '.join(ls))
PS_ENTITIES = set(CFG['dataset']['ps_entities']); DERIVED = dict(CFG['dataset']['derived'])

# ---------- E1 inventario ----------
progs = {}                            # name -> normalized text
for f in sorted(glob.glob(P_['programs'] + '/*')):
    n = os.path.splitext(os.path.basename(f))[0].upper(); progs[n] = (f, norm(code(rd(f))), code(rd(f)))
cpy = {os.path.splitext(os.path.basename(f))[0].upper(): f for f in glob.glob(P_['copybooks'] + '/*')}
bmsc = {os.path.splitext(os.path.basename(f))[0].upper() for f in glob.glob(P_['symbolic_maps'] + '/*')}

# ---------- E2 CSD ----------
csd = rd(P_['csd'])
csd_file = {m.group(1): (re.search(r'DSNAME\(([^)]+)\)', m.group(2)) or [None, None])[1]
            for m in re.finditer(r'DEFINE FILE\((\w+)\)(.*?)(?=\n DEFINE |\Z)', csd, re.S)}
csd_tran = {m.group(1): (re.search(r'PROGRAM\((\w+)\)', m.group(2)) or [None, None])[1]
            for m in re.finditer(r'DEFINE TRANSACTION\((\w+)\)(.*?)(?=\n DEFINE |\Z)', csd, re.S)}
tran_prog = set(csd_tran.values())
def token(dsn):                       # AWS.M2.CARDDEMO.<TOKEN>.xxx -> TOKEN
    m = re.match(CFG['dataset']['token_regex'], dsn or ''); return DERIVED.get(m.group(1), m.group(1)) if m else None
def is_vsam(dsn): return bool(re.search(CFG['dataset']['vsam_regex'], dsn or ''))

# ---------- E3 JCL: step -> PGM -> DD -> DSN ----------
jcl_dd = collections.defaultdict(dict)    # PGM -> {ddname: dsn}
jcl_of = collections.defaultdict(set)     # PGM -> {job}
for f in sorted(glob.glob(P_['jcl'] + '/*')):
    job = os.path.splitext(os.path.basename(f))[0].upper(); pgm = dd = None
    for ln in rd(f).splitlines():
        if not ln.startswith('//') or ln.startswith('//*'): continue
        m = re.match(r'//(\S*)\s+EXEC\s+PGM=([A-Z0-9]+)', ln)
        if m: pgm = m.group(2); jcl_of[pgm].add(job); continue
        if re.match(r'//\S*\s+EXEC\s+PROC=', ln): pgm = None; continue
        m = re.match(r'//([A-Z0-9$#@]+)\s+DD\b', ln)
        if m: dd = m.group(1)
        d = re.search(r'DSN=([A-Z0-9.$#@]+)', ln)
        if d and pgm and dd: jcl_dd[pgm].setdefault(dd, d.group(1))
alias = collections.defaultdict(collections.Counter)   # ddname -> token (from all JCL, VSAM/PS entities only)
for pgm, dds in jcl_dd.items():
    for dd, dsn in dds.items():
        t = token(dsn)
        if t and (is_vsam(dsn) or t in PS_ENTITIES): alias[dd][t] += 1
VSAM_TOK = {token(d) for dds in jcl_dd.values() for d in dds.values() if is_vsam(d)} | PS_ENTITIES
def ent_of_dsn(dsn):                 # R0: VSAM dataset, or derived GDG/PS with the same token as a VSAM entity (e.g. TRANSACT.DALY)
    t = token(dsn)
    return t if t in VSAM_TOK else None

# ---------- E4 accesses (program, entity, R|W, evidence) ----------
access = collections.defaultdict(set)     # prog -> {(entity, mode, how)}
artifact_out = collections.defaultdict(set)
for p, (f, txt, _) in progs.items():
    vals = {m.group(1): m.group(2) for m in re.finditer(r"([A-Z0-9-]+) PIC X\(\d+\) VALUE '([^']*)'", txt)}
    for m in re.finditer(r'EXEC CICS (READ|WRITE|REWRITE|DELETE|STARTBR|READNEXT|READPREV|ENDBR)\b(.*?)END-EXEC', txt):
        v, body = m.groups(); fm = re.search(r'(?:DATASET|FILE)\s*\(\s*([^)\s]+)\s*\)', body)
        if not fm: continue
        name = fm.group(1).strip("'"); lf = vals.get(name, name).strip()
        ent = token(csd_file.get(lf)) if lf in csd_file else None
        if ent: access[p].add((ent, 'W' if v in ('WRITE', 'REWRITE', 'DELETE') else 'R', f'CICS {v} {lf}'))
    sel = {m.group(1): m.group(2) for m in re.finditer(r'SELECT ([A-Z0-9-]+) ASSIGN TO ([A-Z0-9-]+)', txt)}
    opn = {}
    for m in re.finditer(r'OPEN (INPUT|OUTPUT|I-O|EXTEND) ((?:[A-Z0-9-]+ ?)+?)(?=\.| OPEN | READ | PERFORM | MOVE | IF |$)', txt):
        for fn in m.group(2).split(): opn[fn] = m.group(1)
    for fn, dd in sel.items():
        dsn = jcl_dd.get(p, {}).get(dd); ent = ent_of_dsn(dsn) if dsn else None
        if not ent and not dsn and alias.get(dd): ent = alias[dd].most_common(1)[0][0]       # R0: program without JCL -> ddname alias
        mode = opn.get(fn)
        if ent and mode and mode != 'INPUT' and dsn and not is_vsam(dsn): ent = None      # R0: write to a derived GDG/PS = artifact, not a write of the entity
        if ent and mode: access[p].add((ent, 'R' if mode == 'INPUT' else 'W', f'OPEN {mode} {fn} DD={dd}'))
        elif mode in ('OUTPUT', 'I-O', 'EXTEND'): artifact_out[p].add(dd)
# static CALL propagation between programs of the app (R0)
calls = {p: set(re.findall(r"CALL '([A-Z0-9]+)'", t[1])) & set(progs) for p, t in progs.items()}
callers = collections.defaultdict(set)
for p, cs in calls.items():
    for c in cs: callers[c].add(p)
def unit_of(p):                          # R1b: subprogram with a single caller -> unit of the caller
    while len(callers[p]) == 1 and p in callers and not (p in tran_prog): p = next(iter(callers[p]))
    return p

# ---------- E5 copybooks: record binding -> entity, bms, domains ----------
rec01 = collections.defaultdict(set)
for c, f in cpy.items(): rec01[c] = set(re.findall(r'^\s*(?:\d{6})?\s*01\s+([A-Z0-9-]+)', rd(f), re.M))
def used_cpy(p): return set(re.findall(r"COPY '?([A-Z0-9]+)", progs[p][1]))
bind = collections.defaultdict(collections.Counter)  # copybook -> entity (via INTO/FROM)
for p, (f, txt, _) in progs.items():
    vals = {m.group(1): m.group(2) for m in re.finditer(r"([A-Z0-9-]+) PIC X\(\d+\) VALUE '([^']*)'", txt)}
    for m in re.finditer(r'EXEC CICS (?:READ|WRITE|REWRITE|READNEXT|READPREV)\b(.*?)END-EXEC', txt):
        b = m.group(1); fm = re.search(r'(?:DATASET|FILE)\s*\(\s*([^)\s]+)', b); im = re.search(r'(?:INTO|FROM)\s*\(\s*([A-Z0-9-]+)', b)
        if fm and im:
            lf = vals.get(fm.group(1), fm.group(1)).strip(); ent = token(csd_file.get(lf, ''))
            for c in used_cpy(p):
                if ent and im.group(1) in rec01.get(c, ()): bind[c][ent] += 1
    sel = {m.group(1): m.group(2) for m in re.finditer(r'SELECT ([A-Z0-9-]+) ASSIGN TO ([A-Z0-9-]+)', txt)}
    for m in re.finditer(r'READ ([A-Z0-9-]+)(?: RECORD)? INTO ([A-Z0-9-]+)', txt):
        dd = sel.get(m.group(1)); dsn = jcl_dd.get(p, {}).get(dd); ent = ent_of_dsn(dsn) if dsn else (alias[dd].most_common(1)[0][0] if alias.get(dd) else None)
        for c in used_cpy(p):
            if ent and m.group(2) in rec01.get(c, ()): bind[c][ent] += 1
cpy_entity = {c: cnt.most_common(1)[0][0] for c, cnt in bind.items() if len(cnt) >= 1}

# ---------- E6 XCTL ----------
xctl = {p: set(re.findall(r"XCTL PROGRAM\s*\(\s*'([A-Z0-9]+)'", t[1])) for p, t in progs.items()}
for p, t in progs.items():                       # menu tables: VALUE 'PROGNAME' inside the menu COPY
    for c in used_cpy(p):
        if c in cpy and re.search(r'OPT-PGMNAME|OPT-NAME', rd(cpy[c])): xctl[p] |= set(re.findall(r"VALUE '(C[OB][A-Z0-9]{6})'", rd(cpy[c])))

# =================== PARTIZIONE ===================
online = {p for p in progs if p in tran_prog}
units = {p: unit_of(p) for p in progs}
uacc = collections.defaultdict(set)
for p in progs:
    for a in access.get(p, ()): uacc[units[p]].add(a)
ents = sorted({e for a in uacc.values() for e, _, _ in a})
W_on = {e: sorted({p for p in online for (x, m, _) in access.get(p, ()) if x == e and m == 'W'}) for e in ents}
# R2 entity groups: union of entities co-written by an online program that is the only online writer of at least one
parent = {e: e for e in ents}
def find(x):
    while parent[x] != x: x = parent[x]
    return x
for p in sorted(online):
    ws = sorted({x for (x, m, _) in access.get(p, ()) if m == 'W'})
    if len(ws) >= 2 and any(W_on[x] == [p] for x in ws):
        for x in ws[1:]: parent[find(x)] = find(ws[0])
groups = collections.defaultdict(list)
for e in ents:
    if W_on[e]: groups[find(e)].append(e)
# R3 context name: from the group (min entity name) -> context ID
ctx_of_group = {g: 'CTX-' + min(es) for g, es in groups.items()}
# R4 owner of an entity = context of the group that contains it (ent_ctx); R5b=inserter, see below
ent_ctx = {e: ctx_of_group[find(e)] for g, es in groups.items() for e in es}
# R5 programs with online writes -> context of the written group; several groups -> group of which it is the inserter (WRITE), then lower id
prog_ctx, why = {}, {}
def groups_written(p): return sorted({ent_ctx[x] for (x, m, _) in access.get(p, ()) if m == 'W' and x in ent_ctx})
for p in sorted(online):
    gw = groups_written(p)
    if len(gw) == 1: prog_ctx[p] = gw[0]; why[p] = 'R5 single group written'
    elif len(gw) > 1:
        ins = sorted({ent_ctx[x] for (x, m, h) in access[p] if m == 'W' and x in ent_ctx and h.startswith('CICS WRITE')})
        if len(ins) == 1: prog_ctx[p] = ins[0]; why[p] = f'R5b several groups written {gw}: inserter (WRITE) of {ins[0]}'
        else: prog_ctx[p] = gw[0]; why[p] = f'R5c tie-break id minore tra {gw}'
# R6 read-only online programs -> group with the most distinct entities read (only entities with an online writer); tie -> lower id
for p in sorted(online):
    if p in prog_ctx: continue
    cnt = collections.Counter(ent_ctx[x] for (x, m, _) in access.get(p, ()) if x in ent_ctx)
    if cnt:
        top = max(cnt.values()); best = sorted(c for c, v in cnt.items() if v == top)
        prog_ctx[p] = best[0]; why[p] = f'R6 predominant read {dict(cnt)}'
# R7 dispatcher: online, zero entities, >=3 distinct XCTL destinations -> context of the program that reaches them from the login (entry transaction)
entry = csd_tran.get(CFG['rules']['entry_transaction'])
dispatch = sorted(p for p in online if not access.get(p) and len(xctl.get(p, ())) >= CFG['rules']['dispatcher_min_targets'])
# R8 online without entities and not a dispatcher -> context of the entity tied to the domain copybooks it uses (cpy_entity), maximum, tie lower id
for p in sorted(online):
    if p in prog_ctx or p in dispatch or p == entry: continue
    cnt = collections.Counter(ent_ctx[cpy_entity[c]] for c in used_cpy(p) if c in cpy_entity and cpy_entity[c] in ent_ctx)
    if cnt: top = max(cnt.values()); prog_ctx[p] = sorted(c for c, v in cnt.items() if v == top)[0]; why[p] = f'R8 affinita copybook {dict(cnt)}'
# login/dispatcher: entry context (already assigned by R6: reads USRSEC)
for p in dispatch:
    prog_ctx[p] = prog_ctx.get(entry, 'CTX-?'); why[p] = f'R7 dispatcher (XCTL to {len(xctl[p])} programs) -> context of {entry}'
# R1 platform: no entity, no BMS map, no domain copybook, not online
for p in sorted(progs):
    if p in online or p in prog_ctx: continue
    if units[p] != p: continue
    if not uacc.get(p) and not (used_cpy(p) & bmsc) and not (used_cpy(p) & set(cpy_entity)):
        prog_ctx[p] = 'KERNEL-PLATFORM'; why[p] = 'R1 platform: 0 entities, 0 BMS, 0 domain copybooks'
# R9/R10 batch: 'owned' groups touched (only entities with an online writer)
for p in sorted(progs):
    if p in prog_ctx or units[p] != p: continue
    touched = {ent_ctx[x] for (x, m, _) in uacc.get(p, ()) if x in ent_ctx}
    writes = any(m == 'W' for (_, m, _) in uacc.get(p, ()))
    if len(touched) == 1 and not writes: prog_ctx[p] = next(iter(touched)); why[p] = 'R9 read-only single-group batch follows the data'
    else: prog_ctx[p] = 'CTX-BATCH'; why[p] = f'R10 multi-group/writing/no-group batch (groups touched={sorted(touched)}, writes={writes})'
for p in progs:                                        # R1b sottoprogrammi
    if units[p] != p: prog_ctx[p] = prog_ctx[units[p]]; why[p] = f'R1b sottoprogramma di {units[p]}'
# R11 entity without an online writer: kernel if read by >=KMIN distinct contexts; otherwise the context with the most reader programs (tie lower id); if written only by batch -> context of the batch
for e in ents:
    if e in ent_ctx: continue
    wb = sorted({prog_ctx[units[p]] for p in progs for (x, m, _) in access.get(p, ()) if x == e and m == 'W'})
    rd_ctx = collections.Counter(prog_ctx[p] for p in progs for (x, m, _) in access.get(p, ()) if x == e and m == 'R')
    if wb: ent_ctx[e] = wb[0]; why['E:' + e] = f'R11a written only by batch -> {wb[0]}'
    elif len([c for c in rd_ctx if c != 'KERNEL-PLATFORM']) >= KMIN: ent_ctx[e] = 'KERNEL-REFDATA'; why['E:' + e] = f'R11b no writer, read by {len(rd_ctx)} contexts >= {KMIN} -> kernel (read-only)'
    elif rd_ctx: top = max(rd_ctx.values()); ent_ctx[e] = sorted(c for c, v in rd_ctx.items() if v == top)[0]; why['E:' + e] = f'R11c no writer, readers {dict(rd_ctx)} -> context with the most readers'
for e in ents:
    if e in ent_ctx and ('E:' + e) not in why: why['E:' + e] = 'R2/R3 group with an online writer ' + ','.join(W_on[e])
# R12 optional modules: one context per module (directory structure)
mods = {}
for d in sorted(glob.glob(P_['optional_modules_glob'])):
    mods['CTX-OPT-' + os.path.basename(d)[4:].upper()] = sorted(os.path.splitext(os.path.basename(f))[0].upper() for f in glob.glob(f'{d}/cbl/*'))
# ownership violations (R13) and cross-context read dependencies (R14)
viol, xread = [], []
for p in sorted(progs):
    for (e, m, h) in sorted(access.get(p, ())):
        if ent_ctx.get(e) and prog_ctx[p] != ent_ctx[e]:
            (viol if m == 'W' else xread).append((p, prog_ctx[p], e, ent_ctx[e], h))
ctxs = collections.defaultdict(lambda: {'programs': [], 'entities': []})
for p, c in prog_ctx.items(): ctxs[c]['programs'].append(p)
for e, c in ent_ctx.items(): ctxs[c]['entities'].append(e)
res = {c: {'programs': sorted(v['programs']), 'entities': sorted(v['entities'])} for c, v in sorted(ctxs.items())}
res.update({c: {'programs': v, 'entities': [], 'module': True} for c, v in mods.items()})
json.dump(res, open(f'{OUT}/contexts.json', 'w'), indent=1, sort_keys=True, ensure_ascii=False)
with open(f'{OUT}/access.tsv', 'w') as o:
    o.write('program\tcontext\tentity\tmode\tevidence\n')
    for p in sorted(progs):
        for (e, m, h) in sorted(access.get(p, ())): o.write(f'{p}\t{prog_ctx[p]}\t{e}\t{m}\t{h}\n')
with open(f'{OUT}/entities.tsv', 'w') as o:
    o.write('entity\towner\twriters_online\twhy\n')
    for e in ents: o.write(f"{e}\t{ent_ctx[e]}\t{','.join(W_on[e]) or '-'}\t{why['E:'+e]}\n")
with open(f'{OUT}/units.tsv', 'w') as o:
    o.write('program\tcontext\twhy\tcpy_domain\tbms\tjobs\tloc\n')
    for p in sorted(progs):
        o.write(f"{p}\t{prog_ctx[p]}\t{why[p]}\t{','.join(sorted(c for c in used_cpy(p) if c in cpy_entity))}\t{','.join(sorted(used_cpy(p)&bmsc))}\t{','.join(sorted(jcl_of.get(p, ()))) or '-'}\t{len(progs[p][2])}\n")
with open(f'{OUT}/violations.tsv', 'w') as o:
    o.write('kind\tprogram\tprogram_ctx\tentity\towner_ctx\tevidence\n')
    for r in viol: o.write('WRITE-CROSS\t' + '\t'.join(r) + '\n')
    for r in xread: o.write('READ-CROSS\t' + '\t'.join(r) + '\n')
with open(f'{OUT}/xctl.tsv', 'w') as o:
    o.write('from_program\tfrom_ctx\tto_program\tto_ctx\n')
    for p in sorted(progs):
        for t in sorted(xctl.get(p, ())):
            if t in prog_ctx: o.write(f'{p}\t{prog_ctx[p]}\t{t}\t{prog_ctx[t]}\n')
    for p in sorted(progs):
        for t in sorted(calls.get(p, ())):
            if t in prog_ctx: o.write(f'{p}\t{prog_ctx[p]}\t{t}\t{prog_ctx[t]}\n')
tot = sum(1 for p in progs for _ in access.get(p, ()))
with open(f'{OUT}/metrics.tsv', 'w') as o:
    o.write('context\tprograms\tloc\tentities_owned\tcross_write_out\tcross_read_out\tcross_in\n')
    for c, v in res.items():
        if v.get('module'): continue
        ps = set(v['programs']); loc = sum(len(progs[p][2]) for p in ps)
        cw = sum(1 for r in viol if r[1] == c); cr = sum(1 for r in xread if r[1] == c); ci = sum(1 for r in viol + xread if r[3] == c and r[1] != c)
        o.write(f"{c}\t{len(ps)}\t{loc}\t{len(v['entities'])}\t{cw}\t{cr}\t{ci}\n")
print(hashlib.sha256(open(f'{OUT}/contexts.json', 'rb').read()).hexdigest())
