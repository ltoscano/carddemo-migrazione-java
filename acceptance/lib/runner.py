#!/usr/bin/env python3
"""Acceptance harness runner (called by acceptance/run-all.sh; see acceptance/README.md).

Results per test: PASS, FAIL, ERROR, NOT-IMPLEMENTED, PENDING, BLOCKED, SKIPPED.
Exit code: 0 = no ready test FAILed/ERRORed and the harness checks passed; 1 = at least one FAIL/ERROR;
2 = harness/usage error (manifest drift, corrupted golden); 3 = only with --issue/--strict: something selected
is PENDING/BLOCKED/NOT-IMPLEMENTED/SKIPPED (an issue is done only when its test PASSes).
"""
import argparse, datetime, json, os, shutil, subprocess, sys, tempfile, time
from xml.sax.saxutils import escape

LIB = os.path.dirname(os.path.abspath(__file__))
ACC = os.path.dirname(LIB)
ROOT = os.path.dirname(ACC)
sys.path.insert(0, LIB)
import compare as C  # noqa: E402

ADAPTER_NOT_IMPLEMENTED = 3


def now():
    return datetime.datetime.now().astimezone()


class Ctx:
    def __init__(self, a):
        self.a = a
        self.impl = os.path.abspath(a.impl_path) if a.impl_path else ROOT
        self.adapter = a.adapter or os.environ.get('ACCEPTANCE_ADAPTER') or (
            os.path.join(self.impl, 'acceptance-adapter.sh') if os.path.exists(os.path.join(self.impl, 'acceptance-adapter.sh'))
            else os.path.join(ACC, 'adapters', 'repo-contexts', 'adapter.sh'))
        self.adapter = os.path.abspath(self.adapter)
        self.work = tempfile.mkdtemp(prefix='acceptance-')
        self.cache = {}
        self.part = json.load(open(os.path.join(ROOT, 'analysis', 'partition.json')))

    def owner(self, entity):
        for c, v in self.part['contexts'].items():
            if entity in v['owned_entities']:
                return c
        return ''

    def call_adapter(self, args, log, context=''):
        env = dict(os.environ, IMPL_PATH=self.impl, ACCEPTANCE_DIR=ACC, ACCEPTANCE_ROOT=ROOT, ACCEPTANCE_CONTEXT=context)
        t = time.time()
        with open(log, 'wb') as lf:
            r = subprocess.run([self.adapter] + args, stdout=lf, stderr=subprocess.STDOUT, env=env, cwd=self.impl)
        return r.returncode, time.time() - t


def golden_dir(prog):
    return os.path.join(ACC, 'golden', prog)


def op_integrity(ctx, t, programs):
    diffs = []
    for p in programs:
        man, bad, extra = C.verify_golden(golden_dir(p))
        diffs += [{'what': f'golden:{p}', 'kind': 'sha256', 'file': b} for b in bad]
        diffs += [{'what': f'golden:{p}', 'kind': 'unlisted-file', 'file': x} for x in extra]
        if ctx.a.verify_golden:
            d = regen(ctx, p)
            diffs += d
    return ('FAIL' if diffs else 'PASS'), diffs, [f'integrity:{p}' for p in programs] + (['regenerated-from-COBOL'] if ctx.a.verify_golden else [])


def regen(ctx, prog):
    key = ('regen', prog)
    if key in ctx.cache:
        return ctx.cache[key]
    legacy = ctx.a.legacy_repo or os.environ.get('LEGACY_REPO') or os.path.join(ROOT, 'upstream')
    out = os.path.join(ctx.work, 'regen')
    r = subprocess.run([os.path.join(ACC, 'tools', 'golden', 'gen-golden.sh'), '--legacy-repo', legacy, '--out', out, '--program', prog], capture_output=True, text=True)
    if r.returncode:
        res = [{'what': f'regen:{prog}', 'kind': 'error', 'detail': (r.stdout + r.stderr)[-400:]}]
    else:
        exp = json.load(open(os.path.join(golden_dir(prog), 'manifest.json')))
        got = json.load(open(os.path.join(out, prog, 'manifest.json')))
        res = [] if exp['expected_sha256'] == got['expected_sha256'] else [{'what': f'regen:{prog}', 'kind': 'hash-mismatch', 'expected': exp['golden_version'], 'actual': got['golden_version']}]
    ctx.cache[key] = res
    return res


def op_run(ctx, t, prog):
    key = ('run', prog)
    if key in ctx.cache:
        return ctx.cache[key]
    g = golden_dir(prog)
    man, bad, _ = C.verify_golden(g)
    if bad:
        res = ('ERROR', [{'what': 'golden', 'kind': 'corrupted', 'files': bad}], [])
    else:
        w = os.path.join(ctx.work, 'run', prog); inp = os.path.join(w, 'input'); out = os.path.join(w, 'out')
        shutil.copytree(os.path.join(g, 'input'), inp)
        os.makedirs(os.path.join(out, 'data')); os.makedirs(os.path.join(out, 'mq'))
        shutil.copy(os.path.join(g, 'manifest.json'), os.path.join(w, 'golden-manifest.json'))
        rc, _ = ctx.call_adapter(['run', prog, inp, out, os.path.join(w, 'golden-manifest.json')], os.path.join(w, 'adapter.log'), man['context'])
        if rc == ADAPTER_NOT_IMPLEMENTED:
            res = ('NOT-IMPLEMENTED', [], [])
        elif rc != 0:
            res = ('ERROR', [{'what': 'adapter', 'kind': 'exit', 'rc': rc, 'log': tail(os.path.join(w, 'adapter.log'))}], [])
        else:
            compared, diffs = C.compare_golden(g, out)
            res = ('FAIL' if diffs else 'PASS', diffs, compared)
    ctx.cache[key] = res
    return res


def op_roundtrip(ctx, t, ent):
    key = ('rt', ent)
    if key in ctx.cache:
        return ctx.cache[key]
    dsm = json.load(open(os.path.join(ACC, 'golden', '_datasets', 'manifest.json')))['entities'][ent]
    src = os.path.join(ACC, 'golden', '_datasets', dsm['file'])
    if C.sha(src) != dsm['sha256']:
        res = ('ERROR', [{'what': 'dataset', 'kind': 'corrupted', 'file': dsm['file']}], [])
    else:
        w = os.path.join(ctx.work, 'roundtrip', ent); os.makedirs(w)
        inp = os.path.join(w, f'{ent}.in.txt'); shutil.copy(src, inp); out = os.path.join(w, f'{ent}.out.txt')
        rc, _ = ctx.call_adapter(['roundtrip', ent, inp, out], os.path.join(w, 'adapter.log'), ctx.owner(ent))
        if rc == ADAPTER_NOT_IMPLEMENTED:
            res = ('NOT-IMPLEMENTED', [], [])
        elif rc:
            res = ('ERROR', [{'what': 'adapter', 'kind': 'exit', 'rc': rc, 'log': tail(os.path.join(w, 'adapter.log'))}], [])
        else:
            d = C.compare_files_exact(src, out, f'data:{ent}', dsm['reclen'])
            res = ('FAIL' if d else 'PASS', d, [f'data:{ent} (load + export, {dsm["records"]} records)'])
    ctx.cache[key] = res
    return res


def op_contract(ctx, t, c):
    w = os.path.join(ctx.work, 'contract', c); os.makedirs(w, exist_ok=True); out = os.path.join(w, 'contract.json')
    rc, _ = ctx.call_adapter(['contract', c, out], os.path.join(w, 'adapter.log'), c)
    if rc == ADAPTER_NOT_IMPLEMENTED:
        return 'NOT-IMPLEMENTED', [], []
    if rc:
        return 'ERROR', [{'what': 'adapter', 'kind': 'exit', 'rc': rc, 'log': tail(os.path.join(w, 'adapter.log'))}], []
    d = C.compare_contract(ctx.part['contracts'].get(c, {}), out)
    return ('FAIL' if d else 'PASS'), d, ['contract entities', 'published fields']


def op_test(ctx, t, c, selector):
    key = ('test', c, selector)
    if key in ctx.cache:
        return ctx.cache[key]
    w = os.path.join(ctx.work, 'test', c); os.makedirs(w, exist_ok=True)
    rc, _ = ctx.call_adapter(['test', c, selector or '-'], os.path.join(w, 'adapter.log'), c)
    if rc == ADAPTER_NOT_IMPLEMENTED:
        res = ('NOT-IMPLEMENTED', [], [])
    else:
        res = ('PASS' if rc == 0 else 'FAIL', [] if rc == 0 else [{'what': 'module-tests', 'kind': 'exit', 'rc': rc, 'log': tail(os.path.join(w, 'adapter.log'))}], ['module build + tests'])
    ctx.cache[key] = res
    return res


def op_ui_layout(ctx, t, bms_map, definition):
    """Layout of a screen: the screen definition file of the implementation must list exactly the named fields of
    the BMS map as extracted in analysis/bms_fields.tsv (name, row, col, length, attributes, mode). No adapter:
    the file is read directly. Missing file = NOT-IMPLEMENTED."""
    import csv
    want = [r for r in csv.DictReader(open(os.path.join(ROOT, 'analysis', 'bms_fields.tsv'), encoding='utf-8'), delimiter='\t')
            if r['map'] == bms_map]
    if not want:
        return 'ERROR', [{'what': 'oracle', 'kind': 'map-not-in-bms-fields', 'detail': bms_map}], []
    path = os.path.join(ctx.impl, definition)
    if not os.path.exists(path):
        return 'NOT-IMPLEMENTED', [], []
    try:
        got = json.load(open(path, encoding='utf-8'))
        fields = got['fields']
        if got.get('map') != bms_map:
            return 'FAIL', [{'what': definition, 'kind': 'map', 'expected': bms_map, 'actual': got.get('map')}], []
        have = {}
        for f in fields:
            if f['name'] in have:
                return 'FAIL', [{'what': definition, 'kind': 'duplicate-field', 'field': f['name']}], []
            a = f['attrb']
            have[f['name']] = {'row': str(f['row']), 'col': str(f['col']), 'length': str(f['length']),
                               'attrb': ','.join(sorted(a if isinstance(a, list) else str(a).split(','))), 'mode': f['mode']}
    except (ValueError, KeyError, TypeError) as ex:
        return 'FAIL', [{'what': definition, 'kind': 'malformed-definition', 'detail': f'{type(ex).__name__}: {ex}'}], []
    diffs = []
    for r in want:
        h = have.pop(r['field'], None)
        if h is None:
            diffs.append({'what': definition, 'kind': 'missing-field', 'field': r['field']}); continue
        exp = {'row': r['row'], 'col': r['col'], 'length': r['length'], 'attrb': ','.join(sorted(r['attrb'].split(','))), 'mode': r['mode']}
        for k in ('row', 'col', 'length', 'attrb', 'mode'):
            if h[k] != exp[k]:
                diffs.append({'what': definition, 'kind': k, 'field': r['field'], 'expected': exp[k], 'actual': h[k]})
    for name in sorted(have):
        diffs.append({'what': definition, 'kind': 'extra-field', 'field': name})
    return ('FAIL' if diffs else 'PASS'), diffs[:20], [f'{len(want)} BMS fields of {bms_map}']


def op_xa(ctx, t, mode):
    if ctx.a.skip_xa:
        return 'SKIPPED', [{'what': 'xa', 'kind': 'skipped', 'detail': '--skip-xa'}], []
    key = ('xa',)
    if key not in ctx.cache:
        w = os.path.join(ctx.work, 'xa'); os.makedirs(w, exist_ok=True)
        cmd = [os.path.join(ACC, 'xa', 'run-xa.sh'), '--report', os.path.join(w, 'xa-result.json')]
        if ctx.a.xa_module:
            cmd += ['--module', ctx.a.xa_module]
        elif ctx.a.impl_path:
            cmd += ['--impl-path', ctx.impl]
        with open(os.path.join(w, 'xa.log'), 'wb') as lf:
            r = subprocess.run(cmd, stdout=lf, stderr=subprocess.STDOUT)
        rp = os.path.join(w, 'xa-result.json')
        ctx.cache[key] = (r.returncode, json.load(open(rp)) if os.path.exists(rp) else {}, os.path.join(w, 'xa.log'))
    rc, rep, log = ctx.cache[key]
    if rc == ADAPTER_NOT_IMPLEMENTED:
        return 'NOT-IMPLEMENTED', [{'what': 'xa', 'kind': 'module-missing', 'detail': rep.get('error', '')}], []
    diffs = []
    on = rep.get('xa_on', {}); off = rep.get('xa_off', {})
    if not on.get('ok'):
        diffs.append({'what': 'xa-on', 'kind': 'counts', 'actual': on, 'log': tail(log)})
    if mode == 'xa-on+xa-off' and not off.get('ok'):
        diffs.append({'what': 'xa-off', 'kind': 'counts', 'actual': off})
    if rep.get('error'):
        diffs.append({'what': 'xa', 'kind': 'error', 'detail': rep['error'], 'log': tail(log)})
    compared = ['xa-on: run/failures'] + (['xa-off: exactly 2 failures on the rollback tests'] if mode == 'xa-on+xa-off' else [])
    return ('FAIL' if diffs else 'PASS'), diffs, compared


def tail(path, n=15):
    try:
        return ''.join(open(path, encoding='utf-8', errors='replace').readlines()[-n:])
    except OSError:
        return ''


def run_test(ctx, t):
    st = t['status']
    if st == 'pending-golden':
        return 'PENDING', [{'what': 'oracle', 'kind': 'pending', 'detail': t.get('reason') or 'oracle missing'}], []
    if st.startswith('blocked-by-'):
        return 'BLOCKED', [{'what': 'oracle', 'kind': st, 'detail': t.get('reason') or ''}], []
    ch = t['check']; op = ch['op']
    if op == 'integrity':
        return op_integrity(ctx, t, ch['programs'])
    if op == 'run':
        return op_run(ctx, t, ch['program'])
    if op == 'suite':
        results = [op_run(ctx, t, p) for p in ch['programs']]
        order = ['ERROR', 'FAIL', 'NOT-IMPLEMENTED', 'PASS']
        worst = min((r[0] for r in results), key=order.index)
        diffs = [dict(d, program=p) for p, r in zip(ch['programs'], results) for d in r[1]]
        return worst, diffs, [f'{p}:{c}' for p, r in zip(ch['programs'], results) for c in r[2]]
    if op == 'roundtrip':
        return op_roundtrip(ctx, t, ch['entity'])
    if op == 'contract':
        return op_contract(ctx, t, ch['context'])
    if op == 'test':
        return op_test(ctx, t, ch['context'], ch.get('selector'))
    if op == 'ui-layout':
        return op_ui_layout(ctx, t, ch['map'], ch['definition'])
    if op == 'xa':
        return op_xa(ctx, t, ch['mode'])
    return 'ERROR', [{'what': 'manifest', 'kind': 'unknown-op', 'detail': op}], []


def junit(results, path):
    by = {}
    for r in results:
        by.setdefault(r['test_type'], []).append(r)
    xs = ['<?xml version="1.0" encoding="UTF-8"?>', '<testsuites name="carddemo-acceptance">']
    for typ, rs in sorted(by.items()):
        f = sum(r['result'] == 'FAIL' for r in rs); e = sum(r['result'] == 'ERROR' for r in rs)
        s = sum(r['result'] in ('PENDING', 'BLOCKED', 'NOT-IMPLEMENTED', 'SKIPPED') for r in rs)
        xs.append(f'  <testsuite name="{typ}" tests="{len(rs)}" failures="{f}" errors="{e}" skipped="{s}" time="{sum(r["seconds"] for r in rs):.2f}">')
        for r in rs:
            xs.append(f'    <testcase classname="{escape(r["context"])}" name="{escape(r["id"])}" time="{r["seconds"]:.2f}">')
            msg = escape(json.dumps(r['diffs'][:3])[:2000], {'"': '&quot;'})
            if r['result'] == 'FAIL':
                xs.append(f'      <failure message="{msg}"/>')
            elif r['result'] == 'ERROR':
                xs.append(f'      <error message="{msg}"/>')
            elif r['result'] in ('PENDING', 'BLOCKED', 'NOT-IMPLEMENTED', 'SKIPPED'):
                xs.append(f'      <skipped message="{escape(r["result"])}: {msg}"/>')
            xs.append('    </testcase>')
        xs.append('  </testsuite>')
    xs.append('</testsuites>')
    open(path, 'w').write('\n'.join(xs) + '\n')


def main():
    ap = argparse.ArgumentParser(prog='run-all.sh', description='CardDemo acceptance harness')
    ap.add_argument('--issue', action='append', default=[]); ap.add_argument('--context', action='append', default=[])
    ap.add_argument('--type', action='append', default=[], help='test type filter')
    ap.add_argument('--impl-path'); ap.add_argument('--adapter'); ap.add_argument('--skip-xa', action='store_true')
    ap.add_argument('--xa-module', help='path of the messaging Maven module for the XA tests (default: from --impl-path)')
    ap.add_argument('--strict', action='store_true'); ap.add_argument('--verify-golden', action='store_true')
    ap.add_argument('--legacy-repo'); ap.add_argument('--report-dir'); ap.add_argument('--list', action='store_true')
    ap.add_argument('--no-drift-check', action='store_true'); ap.add_argument('--quiet', action='store_true')
    a = ap.parse_args()
    t0 = time.time(); start = now()
    man = json.load(open(os.path.join(ACC, 'manifest.json')))
    harness = []
    if not a.no_drift_check:
        r = subprocess.run([sys.executable, os.path.join(ACC, 'tools', 'build_manifest.py'), '--check'], capture_output=True, text=True)
        harness.append({'check': 'manifest-in-sync-with-issues-index', 'ok': r.returncode == 0, 'detail': r.stdout.strip()})
    gi = os.path.join(ACC, 'golden', 'GOLDEN.sha256'); bad = []
    for line in open(gi):
        h, f = line.rstrip('\n').split('  ', 1)
        p = os.path.join(ACC, 'golden', f)
        if not os.path.exists(p) or C.sha(p) != h:
            bad.append(f)
    harness.append({'check': 'golden-index-sha256', 'ok': not bad, 'detail': f'{sum(1 for _ in open(gi))} files, version {C.sha(gi)}' + (f'; corrupted: {bad}' if bad else '')})
    tests = man['tests']
    known = {t['id'] for t in tests}
    for i in a.issue:
        if i not in known:
            print(f'unknown issue id: {i}', file=sys.stderr); sys.exit(2)
    if a.issue:
        tests = [t for t in tests if t['id'] in a.issue]
    if a.context:
        tests = [t for t in tests if t['context'] in a.context]
    if a.type:
        tests = [t for t in tests if t['test_type'] in a.type]
    if a.list:
        for t in tests:
            print(f'{t["id"]:<28} {t["test_type"]:<14} {t["status"]:<15} {t["command"]}')
        return 0
    ctx = Ctx(a)
    results = []
    for t in tests:
        ts = time.time()
        try:
            res, diffs, compared = run_test(ctx, t)
        except Exception as ex:  # a harness bug must never look like a pass
            res, diffs, compared = 'ERROR', [{'what': 'harness', 'kind': type(ex).__name__, 'detail': str(ex)}], []
        r = {'id': t['id'], 'context': t['context'], 'test_type': t['test_type'], 'status': t['status'], 'result': res,
             'compared': compared, 'diffs': diffs, 'seconds': round(time.time() - ts, 3), 'issue_file': t['issue_ref']['file']}
        results.append(r)
        if not a.quiet:
            print(f'  {res:<15} {t["id"]:<28} {t["test_type"]:<13} {t["status"]:<15} {r["seconds"]:7.2f}s', flush=True)
    end = now()
    harness_ok = all(h['ok'] for h in harness)
    failed = [r for r in results if r['status'] == 'ready' and r['result'] in ('FAIL', 'ERROR')]
    incomplete = [r for r in results if r['result'] in ('PENDING', 'BLOCKED', 'NOT-IMPLEMENTED', 'SKIPPED')]
    code = 2 if not harness_ok else 1 if failed else (3 if (a.issue or a.strict) and incomplete else 0)
    # reports
    rd = a.report_dir or os.path.join(ACC, 'reports', start.strftime('%Y%m%dT%H%M%S%z'))
    os.makedirs(rd, exist_ok=True)
    cats = {}
    for r in results:
        c = cats.setdefault(r['test_type'], {})
        c[r['result']] = c.get(r['result'], 0) + 1
    st_count = {}
    for r in results:
        st_count[r['status']] = st_count.get(r['status'], 0) + 1
    tot = {}
    for r in results:
        tot[r['result']] = tot.get(r['result'], 0) + 1
    summary = {'started': start.isoformat(timespec='seconds'), 'finished': end.isoformat(timespec='seconds'), 'seconds': round(time.time() - t0, 1),
               'impl_path': ctx.impl, 'adapter': os.path.relpath(ctx.adapter, ROOT) if ctx.adapter.startswith(ROOT) else ctx.adapter,
               'filters': {'issue': a.issue, 'context': a.context, 'type': a.type, 'skip_xa': a.skip_xa, 'verify_golden': a.verify_golden},
               'harness_checks': harness, 'tests_selected': len(results), 'by_status': st_count, 'by_result': tot, 'by_type': cats,
               'ready_failed': [r['id'] for r in failed], 'exit_code': code, 'results': results}
    json.dump(summary, open(os.path.join(rd, 'results.json'), 'w'), indent=1)
    junit(results, os.path.join(rd, 'junit.xml'))
    L = []
    L.append(f'CardDemo acceptance harness - {start.strftime("%Y-%m-%d %H:%M:%S %Z")} -> {end.strftime("%H:%M:%S %Z")} ({summary["seconds"]} s)')
    L.append(f'implementation: {ctx.impl}   adapter: {summary["adapter"]}')
    for h in harness:
        L.append(f'harness check {h["check"]}: {"OK" if h["ok"] else "FAILED"} - {h["detail"]}')
    L.append(f'selected tests: {len(results)}   by status: ' + ', '.join(f'{k}={v}' for k, v in sorted(st_count.items())))
    L.append('results: ' + ', '.join(f'{k}={v}' for k, v in sorted(tot.items())))
    L.append('')
    L.append(f'{"category":<14} {"PASS":>5} {"FAIL":>5} {"ERROR":>5} {"NOT-IMPL":>8} {"PENDING":>7} {"BLOCKED":>7} {"SKIPPED":>7}')
    for typ in sorted(cats):
        c = cats[typ]
        L.append(f'{typ:<14} {c.get("PASS", 0):>5} {c.get("FAIL", 0):>5} {c.get("ERROR", 0):>5} {c.get("NOT-IMPLEMENTED", 0):>8} {c.get("PENDING", 0):>7} {c.get("BLOCKED", 0):>7} {c.get("SKIPPED", 0):>7}')
    L.append('')
    L.append('per issue:')
    for r in results:
        extra = ''
        if r['result'] in ('FAIL', 'ERROR'):
            extra = ' <- ' + json.dumps(r['diffs'][:2])[:300]
        elif r['result'] in ('PENDING', 'BLOCKED'):
            extra = ' (' + (r['diffs'][0].get('detail', '') if r['diffs'] else '')[:110] + ')'
        L.append(f'  {r["result"]:<15} {r["id"]:<28} {r["test_type"]:<13} {r["status"]}{extra}')
    L.append('')
    L.append(f'exit code {code}: ' + {0: 'no ready test failed', 1: f'{len(failed)} ready test(s) failed: ' + ', '.join(r['id'] for r in failed),
                                     2: 'harness check failed (manifest drift or corrupted golden)', 3: 'selected test(s) not passing yet (pending/blocked/not implemented)'}[code])
    L.append(f'reports: {os.path.relpath(rd, ROOT)}/{{results.json,junit.xml,summary.txt}}')
    open(os.path.join(rd, 'summary.txt'), 'w').write('\n'.join(L) + '\n')
    print('\n'.join(L))
    shutil.rmtree(ctx.work, ignore_errors=True)
    return code


if __name__ == '__main__':
    sys.exit(main())
