"""Control-M scheduler extractor (XML): job, folder, INCOND/OUTCOND(+)."""
import re
from ..plugins import Extractor
from .. import config as C

class ControlMExtractor(Extractor):
    kind = 'scheduler'; name = 'controlm'
    def extract_all(self, repo, cfg, ctx):
        jobs = {}
        for mod in cfg['modules']:
            for p in C.list_files(cfg, repo, mod, 'scheduler'):
                if not p.endswith(tuple(cfg.get('scheduler', {}).get('controlm_extensions', ['controlm', 'xml']))): continue
                t = C.read(cfg, p)
                for m in re.finditer(r'<JOB [^>]*JOBNAME="([^"]+)"[^>]*PARENT_FOLDER="([^"]*)"[^>]*>(.*?)</JOB>', t, re.S):
                    jobs[m.group(1)] = {'folder': m.group(2), 'in': re.findall(r'<INCOND NAME="([^"]+)"', m.group(3)),
                                        'out': re.findall(r'<OUTCOND NAME="([^"]+)"[^>]*SIGN="\+"', m.group(3))}
        return {'scheduler_jobs': jobs}
