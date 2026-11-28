#!/usr/bin/env python3
"""Build acceptance/manifest.json and acceptance/issue-links.json from the issue index (one test per issue, same id).

  python3 acceptance/tools/build_manifest.py [--check]

Inputs (all relative to the repository root): issues-index.json, analysis/partition.json, analysis/deps.json,
acceptance/golden/**/manifest.json, acceptance/tools/decisions.json. Output is deterministic (sorted, no timestamps).
--check: exit 1 if the committed manifest.json / issue-links.json differ from what would be generated (drift guard,
run by run-all.sh), e.g. after a new issue was added to the index.
"""
import argparse, glob, json, os, re, sys

ACC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(ACC)


def rel(p):
    return os.path.relpath(p, ROOT)


def load(p):
    return json.load(open(os.path.join(ROOT, p)))


def program_of(title):
    m = re.search(r'`([^`]+)`', title)
    return m.group(1) if m else None


def build():
    issues = load('issues-index.json')
    part = load('analysis/partition.json')
    deps = load('analysis/deps.json')
    dec = json.load(open(os.path.join(ACC, 'tools', 'decisions.json')))
    goldens = {}
    for m in sorted(glob.glob(os.path.join(ACC, 'golden', '*', 'manifest.json'))):
        g = json.load(open(m))
        if g.get('program'):
            goldens[g['program']] = (rel(os.path.dirname(m)), g)
    datasets = json.load(open(os.path.join(ACC, 'golden', '_datasets', 'manifest.json')))['entities']
    ctx_entities = {c: set(v['owned_entities']) for c, v in part['contexts'].items()}
    owner_label = {e: c for c, es in ctx_entities.items() for e in es}
    progs = deps['programs']
    # contexts touched by each golden program: its own context + owners of the entities it reads/writes
    golden_ctx = {}
    for p, (path, g) in goldens.items():
        cs = {g['context']}
        for io in list(g['inputs'].values()) + list(g['outputs'].values()):
            if io.get('entity') in owner_label:
                cs.add(owner_label[io['entity']])
        golden_ctx[p] = cs
    job_program = {}
    for job, j in deps.get('jcl', {}).items():
        job_program[job] = [s['pgm'] for s in j.get('steps', []) if s.get('pgm')]

    def golden_oracle(p):
        path, g = goldens[p]
        compares = ['stdout', 'return_code'] + (['data'] if g['outputs'] else []) + (['mq'] if g.get('mq') else [])
        return {'type': 'golden', 'path': path, 'manifest': f'{path}/manifest.json', 'golden_version': g['golden_version'],
                'compares': compares}

    def decisions_for(p=None, ctx=None, kind=None, entity=None):
        out = []
        for d, v in dec['decisions'].items():
            if p and p in v.get('programs', []): out.append(d)
            elif entity and entity in v.get('entities', []): out.append(d)
            elif kind and kind in v.get('issue_kinds', []): out.append(d)
        return sorted(set(out))

    entries = []
    for it in issues:
        key, ctx, kind, title = it['key'], it['ctx'], it['kind'], it['title']
        prog = program_of(title)
        e = {'id': key, 'issue_ref': {'key': key, 'file': it['file'], 'title': title, 'github_issue': None},
             'context': ctx, 'issue_kind': kind, 'program': None, 'test_type': None, 'status': None, 'check': None,
             'oracle': None, 'decisions': [], 'reason': None}
        st = None
        if kind == 'program':
            e['program'] = prog
            info = progs.get(prog, {})
            if prog in goldens:
                g = goldens[prog][1]
                e['test_type'] = g['kind']; e['check'] = {'op': 'run', 'program': prog}; e['oracle'] = golden_oracle(prog); st = 'ready'
            elif info.get('is_cics') and prog not in dec['mq_programs']:
                e['test_type'] = 'golden-online'; st = 'blocked-by-D5'
                e['reason'] = 'CICS online program: no screen golden yet (EXEC CICS/BMS cannot run under GnuCOBOL); see decision D5.'
            elif prog in dec['mq_programs']:
                e['test_type'] = 'golden-mq'; st = 'pending-golden'; e['reason'] = dec['pending_reasons'].get(prog, 'MQ golden not generated yet.')
            else:
                e['test_type'] = 'golden-batch'; st = 'pending-golden'; e['reason'] = dec['pending_reasons'].get(prog, 'batch golden not generated yet.')
            e['decisions'] = decisions_for(p=prog)
        elif kind == 'job':
            e['program'] = prog
            pgms = [p for p in job_program.get(prog, []) if p in goldens]
            load_ent = dec['data_load_jobs'].get(prog)
            if pgms:
                p = pgms[0]
                e['test_type'] = 'golden-batch'; e['check'] = {'op': 'run', 'program': p, 'via_job': prog}; e['oracle'] = golden_oracle(p); st = 'ready'
                e['decisions'] = decisions_for(p=p)
            elif load_ent and load_ent in datasets:
                e['test_type'] = 'contract'; e['check'] = {'op': 'roundtrip', 'entity': load_ent, 'via_job': prog}
                e['oracle'] = {'type': 'dataset', 'path': f'acceptance/golden/_datasets/{load_ent}.txt', 'sha256': datasets[load_ent]['sha256'], 'compares': ['data']}
                st = 'ready'; e['decisions'] = decisions_for(entity=load_ent)
            else:
                e['test_type'] = 'golden-batch'; st = 'pending-golden'
                e['reason'] = dec['pending_reasons'].get(prog, f'no legacy oracle for job {prog}: utility/IDCAMS/SORT/FTP steps or programs without golden (steps: {", ".join(job_program.get(prog, [])) or "n/a"}).')
        elif kind == 'schema':
            ent = prog
            e['program'] = None; e['entity'] = ent
            if ent in datasets:
                e['test_type'] = 'contract'; e['check'] = {'op': 'roundtrip', 'entity': ent}
                e['oracle'] = {'type': 'dataset', 'path': f'acceptance/golden/_datasets/{ent}.txt', 'sha256': datasets[ent]['sha256'], 'compares': ['data']}; st = 'ready'
            else:
                e['test_type'] = 'contract'; st = 'pending-golden'; e['reason'] = dec['pending_reasons'].get(ent, f'no legacy data fixture for {ent} in app/data/ASCII.')
            e['decisions'] = decisions_for(entity=ent)
        elif kind == 'golden':
            low = title.lower()
            if 'screens' in low:
                e['test_type'] = 'golden-online'; st = 'blocked-by-D5'; e['reason'] = 'CICS screen capture (3270/emulator) not available; see decision D5.'
            elif 'mq messages' in low:
                mqg = [p for p in goldens if goldens[p][1]['kind'] == 'golden-mq' and goldens[p][1]['context'] == ctx]
                if mqg:
                    e['test_type'] = 'golden-mq'; e['check'] = {'op': 'integrity', 'programs': mqg}; e['oracle'] = {'type': 'golden-integrity', 'paths': [goldens[p][0] for p in mqg]}; st = 'ready'
                    e['reason'] = 'COACCT01 MQ golden exists; CODATE01 is still pending (clock-dependent reply, ASKTIME/FORMATTIME not stubbed).'
                else:
                    e['test_type'] = 'golden-mq'; st = 'pending-golden'
            elif prog and re.match(r'^[A-Z0-9]{4,8}$', prog) and 'batch program' in low:
                e['program'] = prog
                if prog in goldens:
                    e['test_type'] = goldens[prog][1]['kind']; e['check'] = {'op': 'integrity', 'programs': [prog]}
                    e['oracle'] = {'type': 'golden-integrity', 'paths': [goldens[prog][0]], 'golden_version': goldens[prog][1]['golden_version']}; st = 'ready'
                else:
                    e['test_type'] = 'golden-batch'; st = dec['blocked'].get(prog, 'pending-golden'); e['reason'] = dec['pending_reasons'].get(prog, 'golden not generated yet.')
            else:  # umbrella "Golden fixtures for <ctx>"
                cg = sorted(p for p in goldens if goldens[p][1]['context'] == ctx)
                e['test_type'] = 'golden-mq' if cg and all(goldens[p][1]['kind'] == 'golden-mq' for p in cg) else 'golden-batch'
                if cg:
                    e['check'] = {'op': 'integrity', 'programs': cg}; e['oracle'] = {'type': 'golden-integrity', 'paths': [goldens[p][0] for p in cg]}; st = 'ready'
                else:
                    st = 'pending-golden'; e['reason'] = f'no golden fixture yet for any program of context {ctx}.'
        elif kind == 'characterization':
            cg = sorted(p for p in goldens if goldens[p][1]['context'] == ctx)
            e['test_type'] = ('golden-mq' if all(goldens[p][1]['kind'] == 'golden-mq' for p in cg) else 'golden-batch') if cg else 'unit'
            if cg:
                e['check'] = {'op': 'suite', 'programs': cg}; e['oracle'] = {'type': 'golden-suite', 'paths': [goldens[p][0] for p in cg]}; st = 'ready'
            else:
                st = 'blocked-by-D5' if ctx in dec['online_only_contexts'] else 'pending-golden'
                e['reason'] = f'no executable golden for context {ctx} yet.'
        elif kind == 'integration':
            pair = re.findall(r'`([^`]+)`', title)[:2]
            cover = sorted(p for p, cs in golden_ctx.items() if set(pair) <= cs)
            e['test_type'] = 'golden-batch'; e['pair'] = pair
            if cover:
                e['check'] = {'op': 'suite', 'programs': cover}; e['oracle'] = {'type': 'golden-suite', 'paths': [goldens[p][0] for p in cover]}; st = 'ready'
                e['reason'] = f'covered by goldens whose data crosses {pair[0]} and {pair[1]}: {", ".join(cover)}.'
            else:
                st = 'pending-golden'; e['reason'] = f'no golden program reads/writes data owned by both {pair[0]} and {pair[1]}.'
        elif kind == 'e2e':
            flow = program_of(title) or ''
            jobs = flow.replace('BATCH-', '').split('>') if flow.startswith('BATCH-') else []
            e['flow'] = flow
            if flow.startswith('ONLINE-') or 'PF-key' in title:
                e['test_type'] = 'golden-online'; st = 'blocked-by-D5'; e['reason'] = 'online flow: needs CICS screen goldens (D5).'
            elif len(jobs) == 1 and any(p in goldens for p in job_program.get(jobs[0], [])):
                p = [p for p in job_program[jobs[0]] if p in goldens][0]
                e['test_type'] = 'golden-batch'; e['check'] = {'op': 'run', 'program': p, 'via_job': jobs[0]}; e['oracle'] = golden_oracle(p); st = 'ready'
                e['decisions'] = decisions_for(p=p)
            else:
                e['test_type'] = 'golden-batch'; st = 'pending-golden'
                e['reason'] = dec['pending_reasons'].get(flow, f'flow {flow}: not every step has a legacy golden (multi-step chain, SORT or CICS file open/close).')
        elif kind == 'contract':
            e['test_type'] = 'contract'; e['check'] = {'op': 'contract', 'context': ctx}
            e['oracle'] = {'type': 'partition-contract', 'path': f'analysis/partition.json#contracts.{ctx}', 'compares': ['entities', 'fields']}
            st = 'ready' if ctx in part['contracts'] else 'pending-golden'
        elif kind == 'mq':
            e['test_type'] = 'xa'
            neg = 'outbox' in title.lower() or 'xa vs' in title.lower()
            e['check'] = {'op': 'xa', 'mode': 'xa-on+xa-off' if neg else 'xa-on'}
            e['oracle'] = {'type': 'surefire-expectations', 'path': 'acceptance/xa/xa-expectations.json',
                           'compares': ['xa-on: 9 run / 0 failures'] + (['xa-off: exactly 2 failures (the two rollback tests)'] if neg else [])}
            st = 'ready'; e['decisions'] = ['D2']
        elif kind in ('bootstrap', 'lib'):
            e['test_type'] = 'unit'; e['check'] = {'op': 'test', 'context': ctx, 'selector': None}
            e['oracle'] = {'type': 'build', 'compares': ['module builds', 'module tests green']}; st = 'ready'
        elif kind == 'ui' and title.startswith('UI screen `'):
            # layout of a screen: the oracle is the BMS map (analysis/bms_fields.tsv), no CICS runtime needed
            m = re.match(r'UI screen `([A-Z0-9]+)`', title).group(1)
            body = open(os.path.join(ROOT, it['file']), encoding='utf-8').read()
            sdef = re.search(r'Screen definition file: `([^`]+)`', body).group(1)
            e['test_type'] = 'ui-layout'; e['check'] = {'op': 'ui-layout', 'map': m, 'definition': sdef}
            e['oracle'] = {'type': 'bms-fields', 'path': 'analysis/bms_fields.tsv', 'compares': ['field names', 'row', 'col', 'length', 'attributes', 'mode']}
            st = 'ready'
        elif kind == 'ui':
            e['test_type'] = 'golden-online'; st = 'blocked-by-D5'; e['reason'] = 'UI behaviour needs CICS screen goldens (D5).'
        else:
            e['test_type'] = 'unit'; st = 'pending-golden'; e['reason'] = f'issue kind {kind} has no harness mapping yet: add one in acceptance/tools/build_manifest.py.'
        e['status'] = st
        e['command'] = f'acceptance/run-all.sh --issue {key}'
        if e.get('entity') is None:
            e.pop('entity', None)
        entries.append(e)
    man = {'_doc': 'Generated by acceptance/tools/build_manifest.py from issues-index.json. One test per issue; test id = issue id. Do not edit by hand: change the generator or decisions.json.',
           'source_index': 'issues-index.json', 'issues': len(issues), 'golden_index': 'acceptance/golden/GOLDEN.sha256',
           'statuses': ['ready', 'pending-golden'] + [f'blocked-by-{d}' for d in sorted(dec['decisions'])],
           'test_types': ['golden-batch', 'golden-online', 'golden-mq', 'contract', 'xa', 'unit', 'ui-layout'], 'tests': entries}
    links = {}
    for e in entries:
        o = e['oracle'] or {}
        oracle_txt = o.get('manifest') or o.get('path') or ', '.join(o.get('paths', [])) or 'none yet'
        lines = ['## Acceptance', '', f'- Test id: `{e["id"]}` (type `{e["test_type"]}`, status `{e["status"]}`)',
                 f'- Command: `acceptance/run-all.sh --issue {e["id"]}`', f'- Oracle: `{oracle_txt}`' + (f' (golden version `{o["golden_version"][:12]}`)' if o.get('golden_version') else '')]
        if o.get('compares'):
            lines.append(f'- Compares: {", ".join(o["compares"])}')
        if e['decisions']:
            lines.append(f'- Decisions: {", ".join(e["decisions"])} (see docs/open-decisions.md)')
        if e['reason']:
            lines.append(f'- Note: {e["reason"]}')
        lines.append('- Done when the command exits 0 with result `PASS`; `PENDING`/`BLOCKED` results always exit non-zero.')
        links[e['id']] = {'status': e['status'], 'test_type': e['test_type'], 'command': e['command'], 'oracle': oracle_txt, 'snippet_markdown': '\n'.join(lines)}
    return man, {'_doc': 'Paste snippet_markdown into the body of the GitHub issue with the same key. Generated by acceptance/tools/build_manifest.py.', 'links': links}


def dump(obj):
    return json.dumps(obj, indent=1, sort_keys=False, ensure_ascii=False) + '\n'


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--check', action='store_true'); a = ap.parse_args()
    man, links = build()
    targets = [(os.path.join(ACC, 'manifest.json'), dump(man)), (os.path.join(ACC, 'issue-links.json'), dump(links))]
    if a.check:
        bad = [p for p, txt in targets if not os.path.exists(p) or open(p).read() != txt]
        if bad:
            print('manifest drift: regenerate with python3 acceptance/tools/build_manifest.py (' + ', '.join(rel(b) for b in bad) + ')'); sys.exit(1)
        print(f'manifest in sync with issues-index.json ({man["issues"]} issues)'); return
    for p, txt in targets:
        open(p, 'w').write(txt)
    from collections import Counter
    print(f'{len(man["tests"])} tests;', dict(Counter(t['status'] for t in man['tests'])), dict(Counter(t['test_type'] for t in man['tests'])))


if __name__ == '__main__':
    main()
