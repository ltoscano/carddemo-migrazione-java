#!/usr/bin/env python3
"""Generate golden fixtures by running the ORIGINAL CardDemo COBOL with GnuCOBOL.

Usage:
  gen_golden.py --repo <carddemo checkout> --out <golden dir> [--program P ...] [--work DIR]

Run it ONCE per legacy commit / cobc version and commit the result. Tests never call this script;
changing a committed golden requires a `golden-change` issue (see acceptance/README.md).

Output per program (golden/<PROGRAM>/):
  input/<ENTITY or DD>.txt   normalized fixed-width inputs (one record per line, latin-1, padded to RECLEN)
  expected/stdout            program stdout (masked where nondeterministic)
  expected/rc                program return code
  expected/data/<DD>.txt|hex  output datasets after the run, one record per line, masked (hex for binary/COMP-3 data)
  expected/mq/               MQ messages (only for MQ programs, see gen_mq_golden.py)
  manifest.json              provenance: legacy commit, cobc version, flags, source/stub/input/output sha256, masks, command
The manifest contains no timestamps, so two generations from the same inputs are byte-identical.
"""
import argparse, hashlib, json, os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
COB = os.path.join(HERE, 'cobol')


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for ch in iter(lambda: f.read(1 << 16), b''):
            h.update(ch)
    return h.hexdigest()


def run(cmd, env=None, cwd=None, check=True):
    r = subprocess.run(cmd, capture_output=True, env=env, cwd=cwd)
    if check and r.returncode != 0:
        sys.exit(f'command failed ({r.returncode}): {" ".join(cmd)}\n{r.stdout.decode("latin-1")}\n{r.stderr.decode("latin-1")}')
    return r


def cobc_version():
    return subprocess.run(['cobc', '--version'], capture_output=True, text=True).stdout.splitlines()[0]


def build_tpl(work, name, tpl, reclen, key, alt=None):
    ko, kl = key
    src = open(os.path.join(COB, tpl)).read()
    pre = f'          05 FD-PRE PIC X({ko}).\n' if ko else ''
    if tpl == 'loader.tpl':
        if alt:
            ao, al = alt
            gap = ao - ko - kl
            fields = (f'          05 FD-GAP PIC X({gap}).\n' if gap else '') + f'          05 FD-ALT PIC X({al}).\n'
            rest = reclen - ao - al
            fields += f'          05 FD-REST PIC X({rest}).' if rest else ''
            altdecl = '              ALTERNATE RECORD KEY IS FD-ALT WITH DUPLICATES\n'
        else:
            rest = reclen - ko - kl
            fields = f'          05 FD-REST PIC X({rest}).' if rest else ''
            altdecl = ''
        src = src.replace('@ALTDECL@', altdecl).replace('@ALTFIELDS@', fields.rstrip('\n'))
    else:
        rest = reclen - ko - kl
        src = src.replace('@RESTFIELD@', f'          05 FD-REST PIC X({rest}).' if rest else '')
    src = src.replace('@PREFIELD@', pre).replace('@RECLEN@', str(reclen)).replace('@KEYLEN@', str(kl))
    path = os.path.join(work, name + '.cob')
    open(path, 'w').write(src)
    run(['cobc', '-x', '-o', os.path.join(work, name), path])
    return os.path.join(work, name)


def normalize_input(repo, spec, dest):
    """ASCII fixture -> one record per line, CR removed, padded to RECLEN (LINE SEQUENTIAL drops trailing spaces)."""
    lines = [l.rstrip('\r') for l in open(os.path.join(repo, spec['source']), encoding='latin-1').read().split('\n') if l.rstrip('\r')]
    for l in lines:
        if len(l) > spec['reclen']:
            sys.exit(f'{spec["source"]}: record longer than {spec["reclen"]}')
    open(dest, 'w', encoding='latin-1', newline='\n').write(''.join(l.ljust(spec['reclen']) + '\n' for l in lines))
    return lines


def apply_mask(rec, mask):
    for m in mask:
        o, l = m[0], m[1]
        rec = rec[:o] + b'#' * l + rec[o + l:]
    return rec


def write_records(recs, fmt, dest):
    with open(dest, 'w', encoding='latin-1', newline='\n') as f:
        for r in recs:
            f.write((r.hex() if fmt == 'hex' else r.decode('latin-1')) + '\n')


def read_seq(path, reclen):
    d = open(path, 'rb').read() if os.path.exists(path) else b''
    if len(d) % reclen:
        sys.exit(f'{path}: size {len(d)} not a multiple of {reclen}')
    return [d[i:i + reclen] for i in range(0, len(d), reclen)]


def read_varseq(path):
    """GnuCOBOL variable record sequential (GnuCOBOL 3.2 default): 2-byte big-endian length + 2 zero bytes, then data."""
    d = open(path, 'rb').read() if os.path.exists(path) else b''
    out, i = [], 0
    while i < len(d):
        n = int.from_bytes(d[i:i + 2], 'big'); i += 4
        out.append(d[i:i + n]); i += n
    return out


def split_journal(jr, dest):
    """Journal (event X4, queue X48, msgid X24, correlid X24, payload X1000, single-space separated) ->
    expected/mq/journal.txt (all events, payload padded to 1000), events.txt (no payload) and put.<queue>.txt (payloads per queue)."""
    lines = [l.rstrip('\n') for l in open(jr, encoding='latin-1')]
    full, ev, perq = [], [], {}
    for l in lines:
        l = l.ljust(1104)
        e, q, mid, cid, pay = l[0:4].strip(), l[5:53].rstrip(), l[54:78].rstrip(), l[79:103].rstrip(), l[104:1104]
        full.append(l); ev.append(f'{e:<4} {q:<48} {cid}'.rstrip() if e != 'SYNC' else 'SYNC')
        if e == 'PUT':
            perq.setdefault(q, []).append(pay)
    def w(name, rows):
        open(os.path.join(dest, name), 'w', encoding='latin-1', newline='\n').write(''.join(r + '\n' for r in rows))
    w('journal.txt', full); w('events.txt', ev)
    for q, rows in perq.items():
        w(f'put.{q}.txt', rows)
    return {'events': len(ev), 'puts_by_queue': {q: len(v) for q, v in perq.items()}, 'gets': sum(1 for x in ev if x.startswith('GET')),
            'syncpoints': sum(1 for x in ev if x == 'SYNC'), 'payload_length': 1000,
            'files': sorted(['journal.txt', 'events.txt'] + [f'put.{q}.txt' for q in perq])}


def gen_program(repo, name, spec, flags, out, work):
    case = os.path.join(out, name)
    shutil.rmtree(case, ignore_errors=True)
    for sub in ('input', 'expected/data', 'expected/mq'):
        os.makedirs(os.path.join(case, sub), exist_ok=True)
    w = os.path.join(work, name); shutil.rmtree(w, ignore_errors=True); os.makedirs(w)
    env = dict(os.environ, LC_ALL='C')
    env.pop('COB_VARSEQ_FORMAT', None)  # explicit COB_VARSEQ_FORMAT=0 makes CBACT01C segfault at implicit CLOSE; default is the same format
    commands = []
    # 1) build the program (+ stubs/driver)
    exe = os.path.join(w, name)
    srcs = [os.path.join(repo, s) for s in spec['sources']]
    if spec.get('cics_prep'):
        prepped = []
        for s_ in srcs:
            dst = os.path.join(w, os.path.basename(s_))
            r = run([sys.executable, os.path.join(HERE, 'cics_prep.py'), s_, dst])
            open(os.path.join(w, 'cics_prep.log'), 'ab').write(r.stdout)
            prepped.append(dst)
            commands.append(f'python3 $TOOLS/cics_prep.py {s_.replace(repo, "$LEGACY_REPO")} $WORK/{os.path.basename(s_)}')
        srcs = prepped
    extra = [os.path.join(COB, s) for s in ([spec['driver']] if spec.get('driver') else []) + spec.get('stubs', [])]
    order = (extra[:1] + srcs + extra[1:]) if spec.get('driver') else (srcs + extra)
    incs = sum([['-I', os.path.join(COB, d)] for d in spec.get('copybook_dirs', [])], []) + ['-I', os.path.join(repo, 'app/cpy')]
    cmd = ['cobc'] + flags + spec.get('extra_cobc_flags', []) + incs + ['-o', exe] + order
    run(cmd, env=env); commands.append(' '.join(cmd).replace(repo, '$LEGACY_REPO').replace(COB, '$TOOLS/cobol').replace(w, '$WORK'))
    # 2) inputs
    inputs, dd_env = {}, {}
    for s in spec['inputs']:
        base = s.get('entity', s['dd'])
        norm = os.path.join(case, 'input', base + '.txt')
        lines = normalize_input(repo, s, norm)
        target = os.path.join(w, s['dd'] + '.dat')
        if s['org'] == 'indexed':
            ld = build_tpl(w, 'ld_' + s['dd'], 'loader.tpl', s['reclen'], s['key'], s.get('alt'))
            r = run([ld], env=dict(env, DD_INF=norm, DD_OUTF=target))
            if b'LOAD ERROR' in r.stdout:
                sys.exit(f'loader {s["dd"]}: {r.stdout}')
        elif s['org'] == 'sequential':
            open(target, 'wb').write(b''.join(l.ljust(s['reclen']).encode('latin-1') for l in lines))
        else:
            shutil.copy(norm, target)
        dd_env['DD_' + s['dd']] = target
        inputs[s['dd']] = {'entity': s.get('entity'), 'legacy_source': s['source'], 'legacy_sha256': sha(os.path.join(repo, s['source'])),
                           'file': f'input/{base}.txt', 'sha256': sha(norm), 'reclen': s['reclen'], 'organization': s['org'],
                           'key': s.get('key'), 'alternate_key': s.get('alt'), 'records': len(lines)}
    for o in spec['outputs']:
        dd_env.setdefault('DD_' + o['dd'], os.path.join(w, o['dd'] + '.dat'))
    mq = None
    if spec.get('mq_requests'):
        req = os.path.join(case, 'input', 'mq-requests.txt')
        shutil.copy(os.path.join(HERE, spec['mq_requests']), req)
        jr = os.path.join(w, 'mq-journal.txt'); open(jr, 'w').close()
        dd_env['DD_MQIN'] = req; dd_env['DD_MQLOG'] = jr
        inputs['MQIN'] = {'file': 'input/mq-requests.txt', 'sha256': sha(req), 'records': len(open(req).read().splitlines()),
                          'layout': 'one 1000-byte request payload per line', 'cases': spec['mq_requests'].replace('.requests.txt', '.cases.md')}
    # 3) run
    r = subprocess.run([exe], capture_output=True, env=dict(env, **spec.get('env', {}), **dd_env), cwd=w)
    commands.append(f'{" ".join(k + "=$WORK/" + os.path.basename(v) for k, v in sorted(dd_env.items()))} $WORK/{name}')
    stdout = r.stdout
    for m in spec.get('stdout_masks', []):
        import re
        stdout = re.sub(m['regex'].encode(), lambda x: b'#' * len(x.group(0)), stdout)
    open(os.path.join(case, 'expected', 'stdout'), 'wb').write(stdout)
    open(os.path.join(case, 'expected', 'rc'), 'w').write(f'{r.returncode}\n')
    # 4) outputs (state after the run)
    outputs = {}
    for o in spec['outputs']:
        path = dd_env['DD_' + o['dd']]
        if o['org'] == 'indexed':
            dp = build_tpl(w, 'dp_' + o['dd'], 'dumper.tpl', o['reclen'], o['key'])
            dump = path + '.seq'
            run([dp], env=dict(env, DD_INF=path, DD_OUTF=dump))
            recs = read_seq(dump, o['reclen'])
        elif o['org'] == 'sequential':
            recs = read_seq(path, o['reclen'])
        else:
            recs = read_varseq(path)
        recs = [apply_mask(x, o.get('mask', [])) for x in recs]
        ext = 'hex' if o['format'] == 'hex' else 'txt'
        dest = os.path.join(case, 'expected', 'data', f'{o["dd"]}.{ext}')
        write_records(recs, o['format'], dest)
        outputs[o['dd']] = {'entity': o.get('entity'), 'file': f'expected/data/{o["dd"]}.{ext}', 'format': o['format'],
                            'organization': o['org'], 'reclen': o.get('reclen'), 'key': o.get('key'), 'records': len(recs),
                            'mask': [{'offset': m[0], 'length': m[1], 'field': m[2], 'nondeterminism': m[3]} for m in o.get('mask', [])],
                            'sha256': sha(dest)}
    if spec.get('mq_requests'):
        mq = split_journal(jr, os.path.join(case, 'expected', 'mq'))
    else:
        open(os.path.join(case, 'expected', 'mq', '.none'), 'w').write('no MQ traffic for this program\n')
    files = {}
    for root, _, fs in os.walk(os.path.join(case, 'expected')):
        for f in sorted(fs):
            p = os.path.join(root, f); files[os.path.relpath(p, case)] = sha(p)
    man = {
        'program': name, 'kind': spec['kind'], 'context': spec['context'], 'jcl': spec.get('jcl'),
        'legacy_repo': 'https://github.com/aws-samples/aws-mainframe-modernization-carddemo',
        'legacy_commit': subprocess.run(['git', '-C', repo, 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip(),
        'cobc': cobc_version(), 'cobc_flags': flags + spec.get('extra_cobc_flags', []), 'env': {'LC_ALL': 'C'},
        'sources': {s: sha(os.path.join(repo, s)) for s in spec['sources']},
        'stubs': {s: sha(os.path.join(COB, s)) for s in ([spec['driver']] if spec.get('driver') else []) + spec.get('stubs', [])},
        'notes': spec.get('_note'),
        'inputs': inputs, 'outputs': outputs, 'mq': mq, 'run_env': spec.get('env'), 'stdout_lines': len(stdout.splitlines()), 'return_code': r.returncode,
        'stdout_masks': spec.get('stdout_masks', []), 'expected_sha256': files,
        'commands': commands,
        'regenerate': f'acceptance/tools/golden/gen-golden.sh --program {name}  # only with a golden-change issue',
    }
    man['golden_version'] = hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest()
    json.dump(man, open(os.path.join(case, 'manifest.json'), 'w'), indent=1, sort_keys=True)
    open(os.path.join(case, 'manifest.json'), 'a').write('\n')
    print(f'{name}: rc={r.returncode} stdout_lines={man["stdout_lines"]} outputs={ {k: v["records"] for k, v in outputs.items()} } version={man["golden_version"][:12]}')


def write_index(out):
    """golden/GOLDEN.sha256: sha256 of every golden file (sorted). sha256(GOLDEN.sha256) is the golden-set version."""
    rows = []
    for root, _, fs in os.walk(out):
        for f in fs:
            p = os.path.join(root, f); rel = os.path.relpath(p, out)
            if rel != 'GOLDEN.sha256':
                rows.append(f'{sha(p)}  {rel}')
    rows.sort(key=lambda r: r.split('  ', 1)[1])
    open(os.path.join(out, 'GOLDEN.sha256'), 'w').write('\n'.join(rows) + '\n')
    print(f'GOLDEN.sha256: {len(rows)} files, version {sha(os.path.join(out, "GOLDEN.sha256"))}')


def gen_datasets(repo, specs, out):
    """golden/_datasets/<ENTITY>.txt (normalized, sorted by primary key as a KSDS would return them) + manifest.json."""
    dest = os.path.join(out, '_datasets'); shutil.rmtree(dest, ignore_errors=True); os.makedirs(dest)
    man = {'kind': 'datasets', 'legacy_commit': subprocess.run(['git', '-C', repo, 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip(),
           'normalization': 'CR removed, one record per line, right-padded with spaces to RECLEN, latin-1; KSDS entities sorted by primary key bytes', 'entities': {}}
    for ent, sp in sorted(specs.items()):
        if ent.startswith('_'):
            continue
        lines = [l.rstrip('\r') for l in open(os.path.join(repo, sp['source']), encoding='latin-1').read().split('\n') if l.rstrip('\r')]
        recs = [l.ljust(sp['reclen']) for l in lines]
        if sp.get('key'):
            o, l = sp['key']; recs.sort(key=lambda r: r[o:o + l].encode('latin-1'))
        f = os.path.join(dest, ent + '.txt')
        open(f, 'w', encoding='latin-1', newline='\n').write(''.join(r + '\n' for r in recs))
        man['entities'][ent] = {'file': f'{ent}.txt', 'legacy_source': sp['source'], 'legacy_sha256': sha(os.path.join(repo, sp['source'])),
                                'reclen': sp['reclen'], 'key': sp.get('key'), 'copybook': sp.get('copybook'), 'records': len(recs), 'sha256': sha(f)}
    json.dump(man, open(os.path.join(dest, 'manifest.json'), 'w'), indent=1, sort_keys=True)
    open(os.path.join(dest, 'manifest.json'), 'a').write('\n')
    print(f'_datasets: {len(man["entities"])} entities')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--program', action='append'); ap.add_argument('--work')
    a = ap.parse_args()
    if not shutil.which('cobc'):
        sys.exit('cobc (GnuCOBOL) not found: install gnucobol (3.2.0 was used for the committed goldens)')
    cfg = json.load(open(os.path.join(HERE, 'programs.json')))
    repo = os.path.abspath(a.repo); out = os.path.abspath(a.out)
    work = a.work or tempfile.mkdtemp(prefix='golden-work-')
    if not a.program:
        gen_datasets(repo, cfg['datasets'], out)
    for name in a.program or sorted(cfg['programs']):
        gen_program(repo, name, cfg['programs'][name], cfg['cobc_flags'], out, work)
    if not a.program:
        write_index(out)
    if not a.work:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == '__main__':
    main()
