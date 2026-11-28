"""JCL/PROC extractor: job, step (EXEC PGM=/PROC=, PARM), DD (DSN, DISP), IDCAMS definitions (DEFINE CLUSTER/ALTERNATEINDEX with KEYS/RECORDSIZE/RELATE).
Schema: schemas/deps.md#jcl"""
import os, re
from ..plugins import Extractor
from .. import config as C

class JclExtractor(Extractor):
    kind = 'jcl'; name = 'jcl'
    def extract_all(self, repo, cfg, ctx):
        suffix = cfg.get('jcl', {}).get('proc_suffix', '(proc)')
        jcls = {}
        for mod in cfg['modules']:
            files = [(p, '') for p in C.list_files(cfg, repo, mod, 'jcl')] + [(p, suffix) for p in C.list_files(cfg, repo, mod, 'proc')]
            for path, suf in files:
                name = os.path.splitext(os.path.basename(path))[0].upper() + suf
                jcls[name] = self._one(repo, cfg, path, mod)
        return {'jcl': jcls}

    def _one(self, repo, cfg, path, mod):
        raw0 = [l[:72] for l in C.read(cfg, path).splitlines()]
        raw = []
        for l in raw0:   # joins continuation lines ("//   " after a line ending with ',')
            if l.startswith('//*'): raw.append(l); continue
            if raw and l.startswith('//') and l[2:3] == ' ' and raw[-1].startswith('//') and not raw[-1].startswith('//*') and raw[-1].rstrip().endswith(','):
                raw[-1] = raw[-1].rstrip() + l[2:].strip(); continue
            raw.append(l)
        steps = []; cur = None; job = None
        for ln in raw:
            if ln.startswith('//*'): continue
            m = re.match(r'//(\S*)\s+JOB\b', ln)
            if m: job = m.group(1); continue
            m = re.match(r'//(\S*)\s+EXEC\s+(.*)', ln)
            if m:
                body = m.group(2)
                pg = re.search(r'PGM=([A-Z0-9#@$]+)', body); pc = re.match(r'(?:PROC=)?([A-Z0-9]+)', body)
                cur = {'step': m.group(1), 'pgm': pg.group(1) if pg else None, 'proc': (pc.group(1) if (not pg and pc) else None),
                       'parm': (re.search(r"PARM='?([^',\s]+)", body).group(1) if re.search(r'PARM=', body) else None), 'dds': []}
                steps.append(cur); continue
            if cur is None: continue
            m = re.match(r'//([A-Z0-9#@$]*)\s+DD\s+(.*)', ln)
            if m:
                dd = m.group(1) or '(cont)'; body = m.group(2)
                dsn = re.search(r'DSN=([^,\s]+)', body); disp = re.search(r'DISP=(\([^)]*\)|[A-Z]+)', body)
                cur['dds'].append({'dd': dd, 'dsn': dsn.group(1) if dsn else ('*inline*' if body.startswith('*') else ('SYSOUT' if 'SYSOUT' in body else ('DUMMY' if body.startswith('DUMMY') else body[:50]))),
                                   'disp': disp.group(1) if disp else None})
        full = re.sub(r'\s+', ' ', ' '.join(l[2:] if l.startswith('//') else l for l in raw))
        defs = []
        for m in re.finditer(r'DEFINE (CLUSTER|ALTERNATEINDEX) \( ?NAME\(([^)]+)\)(.*?)(?=DEFINE |REPRO |LISTCAT|BLDINDEX|/\*|$)', full):
            k = re.search(r'KEYS\(([^)]+)\)', m.group(3)); rs = re.search(r'RECORDSIZE\(([^)]+)\)', m.group(3)); rl = re.search(r'RELATE\(([^)]+)\)', m.group(3))
            defs.append({'kind': m.group(1), 'name': m.group(2).strip(), 'keys': k.group(1) if k else None, 'recordsize': rs.group(1) if rs else None,
                         'relate': rl.group(1).strip() if rl else None})
        return {'module': mod['id'], 'path': os.path.relpath(path, repo), 'job': job, 'steps': steps, 'idcams_defs': defs}
