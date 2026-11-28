"""Comparators between a golden (legacy COBOL run) and the output of the new implementation.

All comparisons work on the normalized forms documented in acceptance/README.md ("Execution compliance"):
  stdout      : bytes split into lines (LF); trailing spaces significant except that a missing trailing space run at
                end of line is tolerated only when the golden line is space-padded the same way (no tolerance by default)
  return code : integer equality
  data        : one record per line, latin-1, right-padded to RECLEN (text) or hex (binary/COMP-3); masks from the golden
                manifest are applied to BOTH sides at the same offsets before comparing; record order = file order
                (KSDS: ascending primary key)
  mq          : PUT events only: (queue, correlation id, 1000-byte payload) in order; GET/SYNC lines are informative
"""
import hashlib, json, os

MAX_DIFFS = 10


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for ch in iter(lambda: f.read(1 << 16), b''):
            h.update(ch)
    return h.hexdigest()


def verify_golden(gdir):
    """Integrity: every expected/ file matches manifest.expected_sha256 and inputs match their sha256."""
    man = json.load(open(os.path.join(gdir, 'manifest.json')))
    bad = []
    for rel_, h in man.get('expected_sha256', {}).items():
        p = os.path.join(gdir, rel_)
        if not os.path.exists(p) or sha(p) != h:
            bad.append(rel_)
    for dd, inp in man.get('inputs', {}).items():
        p = os.path.join(gdir, inp['file'])
        if not os.path.exists(p) or sha(p) != inp['sha256']:
            bad.append(inp['file'])
    present = set()
    for root, _, fs in os.walk(os.path.join(gdir, 'expected')):
        for f in fs:
            present.add(os.path.relpath(os.path.join(root, f), gdir))
    extra = sorted(present - set(man.get('expected_sha256', {})))
    return man, bad, extra


def _lines(path):
    if not os.path.exists(path):
        return None
    d = open(path, 'rb').read().decode('latin-1')
    if d == '':
        return []
    return d[:-1].split('\n') if d.endswith('\n') else d.split('\n')


def compare_lines(exp, act, what):
    diffs = []
    if act is None:
        return [{'what': what, 'kind': 'missing', 'detail': 'actual output not produced'}]
    if len(exp) != len(act):
        diffs.append({'what': what, 'kind': 'line-count', 'expected': len(exp), 'actual': len(act)})
    for i, (e, a) in enumerate(zip(exp, act)):
        if e != a:
            off = next((k for k in range(min(len(e), len(a))) if e[k] != a[k]), min(len(e), len(a)))
            diffs.append({'what': what, 'kind': 'line', 'line': i + 1, 'offset': off, 'expected': e[max(0, off - 10):off + 30], 'actual': a[max(0, off - 10):off + 30]})
            if len(diffs) >= MAX_DIFFS:
                break
    return diffs


def mask_record(rec, masks, fmt):
    for m in masks:
        o, l = m['offset'], m['length']
        if fmt == 'hex':
            o, l = 2 * o, 2 * l
            rep = '23' * (l // 2)
        else:
            rep = '#' * l
        rec = rec[:o] + rep + rec[o + l:]
    return rec


def compare_golden(gdir, outdir):
    """Compare an implementation run (outdir/{stdout,rc,data/,mq/}) with golden gdir. Returns (compared, diffs)."""
    man = json.load(open(os.path.join(gdir, 'manifest.json')))
    diffs, compared = [], []
    exp_out = _lines(os.path.join(gdir, 'expected', 'stdout'))
    compared.append('stdout'); diffs += compare_lines(exp_out, _lines(os.path.join(outdir, 'stdout')), 'stdout')
    compared.append('return_code')
    rc_p = os.path.join(outdir, 'rc')
    act_rc = open(rc_p).read().strip() if os.path.exists(rc_p) else None
    if act_rc != str(man['return_code']):
        diffs.append({'what': 'return_code', 'kind': 'value', 'expected': man['return_code'], 'actual': act_rc})
    for dd, o in sorted(man.get('outputs', {}).items()):
        compared.append(f'data:{dd}')
        exp = [mask_record(r, o['mask'], o['format']) for r in _lines(os.path.join(gdir, o['file']))]
        act_l = _lines(os.path.join(outdir, 'data', os.path.basename(o['file'])))
        if act_l is not None:
            if o['format'] == 'text' and o.get('reclen'):
                act_l = [r.ljust(o['reclen']) for r in act_l]
            act_l = [mask_record(r, o['mask'], o['format']) for r in act_l]
        diffs += compare_lines(exp, act_l, f'data:{dd}')
    if man.get('mq'):
        compared.append('mq')
        def puts(path):
            ls = _lines(path)
            if ls is None:
                return None
            out = []
            for l in ls:
                l = l.ljust(1104)
                if l[0:4] == 'PUT ':
                    out.append(f'{l[5:53].rstrip()}|{l[79:103].rstrip()}|{l[104:1104]}')
            return out
        diffs += compare_lines(puts(os.path.join(gdir, 'expected', 'mq', 'journal.txt')), puts(os.path.join(outdir, 'mq', 'journal.txt')), 'mq:PUT')
    return compared, diffs


def compare_files_exact(exp_path, act_path, what, reclen=None):
    exp = _lines(exp_path); act = _lines(act_path)
    if act is not None and reclen:
        act = [r.ljust(reclen) for r in act]
    return compare_lines(exp, act, what)


def compare_contract(expected, actual_path):
    """expected = partition.json contracts[ctx]; actual = JSON {publishes:[{entity, fields:[...]}], consumes:[{entity}]}"""
    if not os.path.exists(actual_path):
        return [{'what': 'contract', 'kind': 'missing', 'detail': 'adapter produced no contract JSON'}]
    act = json.load(open(actual_path)); diffs = []
    for side in ('publishes', 'consumes'):
        e = {x['entity']: x.get('fields') for x in expected.get(side, [])}
        a = {x['entity']: x.get('fields') for x in act.get(side, [])}
        if set(e) != set(a):
            diffs.append({'what': f'contract:{side}', 'kind': 'entities', 'expected': sorted(e), 'actual': sorted(a)})
        for ent in sorted(set(e) & set(a)):
            if side == 'publishes' and e[ent] and a[ent] != e[ent]:
                diffs.append({'what': f'contract:{side}:{ent}', 'kind': 'fields', 'expected': e[ent], 'actual': a[ent]})
    return diffs
