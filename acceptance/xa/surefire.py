#!/usr/bin/env python3
"""surefire.py <xa_on|xa_off> <surefire-reports dir> <xa-expectations.json> -> JSON verdict on stdout, exit 0 if as expected."""
import glob, json, sys, xml.etree.ElementTree as ET

mode, d, exp = sys.argv[1], sys.argv[2], json.load(open(sys.argv[3]))[sys.argv[1]]
cases, classes = [], {}
for f in sorted(glob.glob(f'{d}/TEST-*.xml')):
    r = ET.parse(f).getroot(); classes[r.get('name')] = int(r.get('tests', 0))
    for c in r.iter('testcase'):
        st = 'FAIL' if c.find('failure') is not None else 'ERROR' if c.find('error') is not None else 'SKIP' if c.find('skipped') is not None else 'PASS'
        cases.append({'class': c.get('classname'), 'name': c.get('name'), 'status': st})
n = {k: sum(1 for c in cases if c['status'] == v) for k, v in (('failures', 'FAIL'), ('errors', 'ERROR'), ('skipped', 'SKIP'))}
got = {'tests': len(cases), **n, 'classes': classes, 'cases': cases}
problems = [f'{k}: expected {exp[k]} got {got[k]}' for k in ('tests', 'failures', 'errors') if k in exp and exp[k] != got[k]]
if mode == 'xa_on':
    problems += [f'class {k}: expected {v} tests got {classes.get(k)}' for k, v in exp.get('classes', {}).items() if classes.get(k) != v]
else:
    st = {c['name']: c['status'] for c in cases}
    problems += [f'{t} should FAIL with XA off, got {st.get(t)}' for t in exp['must_fail'] if st.get(t) != 'FAIL']
    problems += [f'{t} should PASS with XA off, got {st.get(t)}' for t in exp['must_pass'] if st.get(t) != 'PASS']
got['ok'] = not problems; got['problems'] = problems
print(json.dumps(got, indent=1)); sys.exit(0 if got['ok'] else 1)
