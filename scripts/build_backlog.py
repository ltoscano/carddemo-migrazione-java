#!/usr/bin/env python3
"""Generate the per-context skeletons, READMEs, ROADMAPs and issue files of this repository.

Deterministic: reads only the analysis outputs (deps.json, partition.json, test-groups.json,
nondeterminism.json) and, optionally, the upstream clone (to quote the "Function" header of each
COBOL program) and the inconsistency register.  Same inputs -> same output.

Usage:
  python3 scripts/build_backlog.py --analysis analysis --upstream /path/to/upstream-clone \
      [--inconsistencies docs/inconsistencies.md] --out .
"""
import argparse, json, os, re, shutil, sys
import enrich as enrich_mod, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from collections import defaultdict

KIND_TEXT = {"online": "CICS transaction program", "batch": "batch program", "mq": "MQ-triggered CICS program"}
UPSTREAM = "https://github.com/aws-samples/aws-mainframe-modernization-carddemo"
COMMIT = "59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e"
REPO = "ltoscano/carddemo-migrazione-java"
BOOT = "3.5.16"

def up(path, line=None):
    u = f"{UPSTREAM}/blob/{COMMIT}/{path}"
    if line: u += f"#L{line}"
    label = path + (f":{line}" if line else "")
    return f"[`{label}`]({u})"

def slug(s): return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
def pkg(ctx): return re.sub(r"[^a-z0-9]", "", ctx.lower())

class Ctx:
    pass

def load(a):
    J = lambda f: json.load(open(os.path.join(a.analysis, f)))
    D, P, T = J("deps.json"), J("partition.json"), J("test-groups.json")
    N = J("nondeterminism.json") if os.path.exists(os.path.join(a.analysis, "nondeterminism.json")) else {}
    return D, P, T, N

def header_function(upstream, path):
    if not upstream: return None
    fp = os.path.join(upstream, path)
    if not os.path.exists(fp): return None
    out, cur = [], False
    for ln in open(fp, encoding="latin-1").read().splitlines()[:40]:
        t = ln[6:72].strip().lstrip("*").strip() if len(ln) > 6 else ""
        m = re.match(r"(?i)function\s*:\s*(.*)", t)
        if m: out.append(m.group(1).strip()); cur = True; continue
        if cur:
            if t and not re.match(r"(?i)(type|application|program|author|date)\s*:", t) and not t.startswith("*") and not set(t) <= {"*", "-"} :
                out.append(t)
            else: break
    return " ".join(out) if out else None

def fieldlist(D, cb):
    c = D["copybooks"].get(cb)
    if not c: return []
    res = []
    for f in c["fields"]:
        if f["name"] == "FILLER": continue
        res.append(f)
    return res

def fmt_fields(fields, limit=80):
    rows = []
    for f in fields[:limit]:
        pic = f.get("pic") or "(group)"
        u = f.get("usage")
        rows.append(f"| {f['level']:02d} | `{f['name']}` | `{pic}`{(' ' + u) if u else ''} | {f['line']} |")
    s = "| Level | Field | PIC / USAGE | Line |\n|---|---|---|---|\n" + "\n".join(rows)
    if len(fields) > limit: s += f"\n\n(+{len(fields)-limit} more fields: see the copybook)"
    return s

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--analysis", required=True); ap.add_argument("--upstream"); ap.add_argument("--inconsistencies")
    ap.add_argument("--skeleton", help="directory with a ready Maven skeleton to copy (default: minimal generated)")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    D, P, T, N = load(a)
    out = a.out
    progs = D["programs"]
    ctxs = P["contexts"]
    anchor2ctx = {v["anchor"]: k for k, v in ctxs.items()}
    ent_owner = {e: anchor2ctx.get(o, o) for e, o in P["entity_owner"].items()}
    trans_of = defaultdict(list)
    for t, v in D["csd_transactions"].items(): trans_of[v["program"]].append(t)
    jobs_of = defaultdict(list)
    for j, v in D["jcl"].items():
        for s in v["steps"]:
            if s.get("pgm"): jobs_of[s["pgm"]].append((j, s["step"], v["path"]))
    ent_cb = P["entity_copybook"]
    keyf = P["key_fields"]
    contracts = P["contracts"]
    # shell/kernel contexts
    kernel = "kernel" if "kernel" in ctxs else None
    ctx_order = sorted(ctxs, key=lambda c: (c != kernel, c))
    prog2ctx = {p: ctxs_name for ctxs_name, v in ctxs.items() for p in v["programs"]}
    # entity -> csd/jcl names touched by program
    def entities_touched(p):
        res = {}
        for e, ws in P["entity_writers"].items():
            if p in ws: res.setdefault(e, set()).add("W")
        for e, rs in P["entity_readers"].items():
            if p in rs: res.setdefault(e, set()).add("R")
        return res
    def prog_kind(p): return "online" if progs[p].get("is_cics") else "batch"
    def ordered_programs(c):
        ps = list(ctxs[c]["programs"])
        def writes(p): return any("W" in v for v in entities_touched(p).values())
        # callee-before-caller inside the context
        callees = {p: [q for q in progs[p].get("calls", []) if q in ps] for p in ps}
        done, order = set(), []
        base = sorted(ps, key=lambda p: (writes(p), prog_kind(p) != "online", p))
        def visit(p, stack=()):
            if p in done or p in stack: return
            for q in sorted(callees[p]): visit(q, stack + (p,))
            done.add(p); order.append(p)
        for p in base: visit(p)
        return order

    issues = []   # dicts
    by_key = {}
    def add(ctx, phase, kind, title, labels, deps, body, prog=None):
        n = sum(1 for i in issues if i["ctx"] == ctx) + 1
        key = f"{ctx}/{n:02d}"
        i = dict(key=key, ctx=ctx, nn=n, phase=phase, kind=kind, title=title, labels=labels, deps=[d for d in deps if d], body=body, prog=prog)
        issues.append(i); by_key[key] = i
        return key

    COMMON = f"""
### How to work on this issue (self-contained)
- Repository: `{REPO}`. Java module of this context: `contexts/{{ctx}}/` (Maven, Java 21, Spring Boot {BOOT}). Run all commands from that directory unless stated otherwise.
- Upstream legacy source is **not** vendored here. Obtain it with: `git clone {UPSTREAM}.git upstream && git -C upstream checkout {COMMIT}` (Apache-2.0). All `path:line` references below are relative to that checkout and are linked to the exact commit.
- Analysis tooling (read-only, deterministic): `tools/legacy-analysis/` (README there). Pre-computed outputs: `analysis/` (`deps.json`, `partition.json`, `test-groups.json`, `nondeterminism.json`).
- Rules for every issue: amounts are `BigDecimal` (never `double`/`float`); keep the COBOL behaviour, do not invent idempotency or validations; stay inside the files named in this issue; if the COBOL contradicts a contract written here, stop and comment on the issue instead of guessing.
- Status label: this issue carries `todo`. Replace it with `in-progress` when you start and `done` when all acceptance criteria pass.
"""

    # ---------------- kernel / shared core ----------------
    def kernel_lib():
        kc = sorted(k for k, v in P["copybook_class"].items() if v["class"] == "kernel")
        rows = "\n".join(f"| `{k}` | {', '.join(P['copybook_class'][k]['contexts'])} |" for k in kc)
        body = f"""## Objective
Create the **shared core library** (`contexts/kernel`, artifact `carddemo-kernel`) that every other bounded context depends on: COBOL data-type codecs, the CICS COMMAREA/session model, and the shared message/title/date constants.

## Context
Shared-kernel copybooks are those used by at least {P['params']['KERNEL_COPYBOOK_MIN_CONTEXTS']} different contexts (rule R13 of the partition method, `KERNEL_COPYBOOK_MIN_CONTEXTS={P['params']['KERNEL_COPYBOOK_MIN_CONTEXTS']}`). Evidence: `analysis/partition.json` → `copybook_class`.

| Shared-kernel copybook | Used by contexts |
|---|---|
{rows}

Key facts (verified in the upstream sources):
- Amounts are `PIC S9(n)V99` in zoned DISPLAY with sign overpunch in the ASCII data files (e.g. `{{` as last char of `ACCT-CURR-BAL` in `app/data/ASCII/acctdata.txt`); `COMP`/`COMP-3` appear in `CVEXPORT` and in the optional modules.
- `COCOM01Y` = `CARDDEMO-COMMAREA` (pseudo-conversational state: `CDEMO-PGM-ENTER` vs `CDEMO-PGM-REENTER`, from/to transaction and program, user id, user type `A`/`U`, current account/card ids).
- Record files: fixed-length records; the ASCII fixtures mix LF and CRLF line endings and are shorter than the declared `RECORDSIZE` (padding rule must be explicit).

## Suggested steps
1. Package `dev.migration.kernel.codec`: `ZonedDecimal` (decode/encode with overpunch, scale from the PIC, `BigDecimal`), `PackedDecimal` (`COMP-3`), `Binary` (`COMP`), `FixedRecord` (offset/length field reader driven by a copybook field table).
2. Package `dev.migration.kernel.session`: `CardDemoCommarea` mirroring `COCOM01Y` field by field, with serialization (JSON) so the conversation state is persisted between calls, not kept in thread state.
3. Package `dev.migration.kernel.text`: constants of `COTTL01Y`, `CSMSG01Y`, `CSMSG02Y`, `CSDAT01Y` (titles, messages, date layouts).
4. Add unit tests with the overpunch table (`{{`=+0, `A`..`I`=+1..+9, `}}`=-0, `J`..`R`=-1..-9) and boundary values.

## Acceptance criteria
- [ ] `cd contexts/kernel && mvn -q verify` is green.
- [ ] Codec test: decoding every numeric field of `app/data/ASCII/acctdata.txt` (`CVACT01Y`) and re-encoding it gives the identical bytes (round trip), and no `double`/`float` is used (`rg -n "double|float" contexts/kernel/src/main` returns nothing).
- [ ] `CardDemoCommarea` JSON round-trip test keeps all fields of `COCOM01Y` (field list from `analysis/deps.json` → `copybooks.COCOM01Y.fields`).
- [ ] Public API documented in `contexts/kernel/README.md`.
{COMMON}"""
        return body
    # create kernel lib issue first
    if kernel:
        add(kernel, 0, "lib", "Shared core library: COBOL codecs, COMMAREA session model, shared texts",
            ["todo", f"ctx:{kernel}", "kind:library"], [], kernel_lib().replace("{ctx}", kernel))
    KLIB = f"{kernel}/01" if kernel else None

    # ---------------- per context ----------------
    schema_key = {}   # entity -> issue key
    for c in ctx_order:
        info = ctxs[c]
        deps0 = [KLIB] if c != kernel else []
        # bootstrap
        if c != kernel:
            body = f"""## Objective
Make the Java module of the bounded context **`{c}`** build and run an empty Spring Boot application with the agreed package layout, so that the following issues of this context only add code.

## Context
- COBOL programs of this context ({len(info['programs'])}): {', '.join('`'+p+'`' for p in info['programs'])}.
- Owned data entities: {', '.join('`'+e+'`' for e in info['owned_entities']) or 'none (this context owns no VSAM entity)'}.
- The skeleton already exists in `contexts/{c}/` (Maven, Java 21, Spring Boot {BOOT}); packages `dev.migration.{pkg(c)}.{{domain,application,api,infrastructure}}`.
- Dependency on the shared core: artifact `carddemo-kernel` (see issue {{{{dep:{KLIB}}}}}).

## Suggested steps
1. Add `carddemo-kernel` as a Maven dependency (local install of `contexts/kernel` or a multi-module parent, your choice; document it in `contexts/{c}/README.md`).
2. Keep the four packages; add an `ArchUnit`-style test (or a simple package test) asserting that `domain` imports nothing from `api` or `infrastructure`.
3. Add a `/actuator/health` smoke test with Spring Boot test support.

## Acceptance criteria
- [ ] `cd contexts/{c} && mvn -q verify` is green.
- [ ] `mvn -q spring-boot:run` starts and `curl -s localhost:8080/actuator/health` returns `{{"status":"UP"}}` (stop afterwards).
- [ ] The package-layout test passes.
{COMMON}"""
            add(c, 1, "bootstrap", f"Bootstrap the `{c}` module on the shared core", ["todo", f"ctx:{c}", "kind:bootstrap"], deps0, body.replace("{ctx}", c))
        boot_key = f"{c}/{sum(1 for i in issues if i['ctx']==c):02d}" if c != kernel else KLIB
        # schemas per owned entity
        for e in info["owned_entities"]:
            cb = ent_cb.get(e)
            fl = fieldlist(D, cb) if cb else []
            kf = keyf.get(e, {})
            keys = []
            for kind, k in sorted(kf.items()):
                keys.append(f"- {kind.upper()} key: " + (f"field `{k['field']}`, " if k.get('field') else "") + f"offset {k['off']} length {k['len']} — from {k['src']}")
            absorbed = [x for x, y in P["absorbed"].items() if y == e]
            rec = ", ".join(D["copybooks"][cb]["records"]) if cb and cb in D["copybooks"] else "?"
            fixtures = {"ACCTDATA":"app/data/ASCII/acctdata.txt","CARDDATA":"app/data/ASCII/carddata.txt","CARDXREF":"app/data/ASCII/cardxref.txt","CUSTDATA":"app/data/ASCII/custdata.txt","TRANSACT":"app/data/ASCII/dailytran.txt","USRSEC":"(seed from app/jcl/DUSRSECJ.jcl)","DISCGRP":"app/data/ASCII/discgrp.txt","TCATBALF":"app/data/ASCII/tcatbal.txt","TRANTYPE":"app/data/ASCII/trantype.txt","TRANCATG":"app/data/ASCII/trancatg.txt"}
            fx = fixtures.get(e, "(none in app/data; derive from the COBOL program that writes it)")
            fxpath = fx.split()[0]
            fx_exists = bool(a.upstream and os.path.exists(os.path.join(a.upstream, fxpath)))
            body = f"""## Objective
Create the PostgreSQL table (Flyway migration) and the Java persistence model for the legacy VSAM entity **`{e}`** (copybook `{cb}`), owned by the `{c}` context.

## Context
- Owner: `{c}` (partition rule evidence: `analysis/partition.json` → `entity_owner.{e}`; writers: {', '.join('`'+w+'`' for w in P['entity_writers'].get(e, [])) or 'none'}; readers: {', '.join('`'+r+'`' for r in P['entity_readers'].get(e, []))}).
- Copybook: {up('app/cpy/'+cb+'.cpy') if cb else '?'} — record(s): `{rec}`.
{chr(10).join(keys) or '- Keys: see `analysis/partition.json` → key_fields (none recorded: derive the key from the `DEFINE CLUSTER` in the JCL that defines the dataset).'}
{('- Absorbed entities (same owner, rule R4): ' + ', '.join('`'+x+'`' for x in absorbed)) if absorbed else ''}
- Golden source data: `{fx}`{'' if fx_exists or not a.upstream else ' (**file not found in the clone — check the path**)'}.

### Field table (from the copybook)
{fmt_fields(fl)}

## Suggested steps
1. Flyway migration `contexts/{c}/src/main/resources/db/migration/V1_{pkg(e)}__create_{slug(e).replace('-', '_')}.sql`: one column per elementary field; numeric `PIC S9(n)V99` → `NUMERIC(n+2,2)`; `PIC X(n)` → `CHAR(n)`/`VARCHAR(n)` keeping the declared length; PK = primary key field above; unique/non-unique index for each alternate index above.
2. Java record/entity in `dev.migration.{pkg(c)}.domain` and a repository in `infrastructure` (Spring Data JDBC or JPA, your choice, but keep `BigDecimal` for every decimal).
3. A fixed-width reader using the kernel `FixedRecord` that maps one fixture line to the entity.

## Acceptance criteria
- [ ] `cd contexts/{c} && mvn -q -Dtest='*{pkg(e).capitalize()}SchemaTest' test` is green: starts PostgreSQL via Testcontainers (Docker required), applies Flyway, and asserts PK and index definitions in `information_schema`/`pg_indexes`.
- [ ] Every line of the golden file parses into the entity; the count of parsed rows equals the count of non-empty lines of the file (`wc -l`, ignoring a trailing empty line).
- [ ] No `double`/`float`: `rg -n "double|float" contexts/{c}/src/main` is empty.
{COMMON}"""
            k = add(c, 1, "schema", f"Data model for `{e}` ({cb}): table, keys, record mapping", ["todo", f"ctx:{c}", "kind:schema"], [boot_key], body.replace("{ctx}", c))
            schema_key[e] = k
    # propagate absorbed entities
    for e, o in P["absorbed"].items(): schema_key.setdefault(e, schema_key.get(o))
    for e in P["vsam_entities"] if isinstance(P["vsam_entities"], list) else list(P["vsam_entities"]):
        if e not in schema_key: schema_key[e] = None

    # golden fixtures issue per context (non-kernel) – one per context
    golden_key = {}
    gcfg = "tools/legacy-analysis/configs/carddemo.yaml"
    for c in ctx_order:
        if c == kernel or not ctxs[c]["programs"]: continue
        info = ctxs[c]
        boot = f"{c}/01"
        bprogs = [p for p in info["programs"] if prog_kind(p) == "batch"]
        body = f"""## Objective
Generate and store, **once**, the golden fixtures that all tests of the `{c}` context reuse: the input data files, and the COBOL outputs used as oracle.

## Context
- Programs of this context: {', '.join('`'+p+'`' for p in info['programs'])}.
- Input data: the sample files in {up('app/data/ASCII')} and {up('app/data/EBCDIC')} of the upstream repository (not vendored; see "How to work").
- Oracle: output of the original COBOL. Batch programs can be compiled and run with GnuCOBOL (`cobc`) only when the program and its files are configured in `{gcfg}` under `golden`. At the time of writing only `CBACT02C` is configured; for the other programs the oracle is **not available yet** (open point: needs either extra configs or a CICS/VSAM emulator).
- Tool: `python3 -m legacyscan golden --repo upstream --config {gcfg} --out contexts/{c}/src/test/resources/golden` (exit code 2 when `cobc` is missing). Fixture schema: `tools/legacy-analysis/schemas/golden.md`.
- Non-deterministic parts of the COBOL (clock, sequence numbers, ...) are listed per program in `analysis/nondeterminism.json`; fixtures must mask them and the tests must assert them separately.

## Suggested steps
1. Install GnuCOBOL (`cobc --version`), then run the tool command above for the programs configured; commit the resulting `golden/<PROGRAM>/` directories.
2. For programs without an oracle, create `golden/<PROGRAM>/README.md` stating "oracle missing", and copy the relevant input lines from the upstream data files (checksummed with `sha256sum`) so that later work can plug the oracle in.
3. Add `contexts/{c}/src/test/resources/golden/MANIFEST.sha256` and a test that fails when a fixture changes (fixtures are generated once and never edited by hand).

## Acceptance criteria
- [ ] `sha256sum -c contexts/{c}/src/test/resources/golden/MANIFEST.sha256` passes.
- [ ] For every batch program of the context ({', '.join(bprogs) or 'none'}) there is a `golden/<PROGRAM>/` directory with either a real COBOL output or an explicit `oracle missing` note.
- [ ] Running the generation command twice yields identical files (`diff -r`).
{COMMON}"""
        golden_key[c] = add(c, 1, "golden", f"Golden fixtures for `{c}` (generated once from the COBOL)", ["todo", f"ctx:{c}", "kind:test"], [boot], body.replace("{ctx}", c))

    # ---------------- programs ----------------
    prog_key = {}
    cross_edges = defaultdict(list)
    for e in P["cross_edges"]:
        cross_edges[e[1]].append(e)
    nd = defaultdict(list)
    for row in (N.get("findings") or N.get("rows") or []):
        pass
    def nd_rows(p):
        path = progs[p]["path"]
        res = []
        for ln in open(os.path.join(a.analysis, "nondeterminism.raw.tsv"), encoding="utf-8") if os.path.exists(os.path.join(a.analysis, "nondeterminism.raw.tsv")) else []:
            f = ln.rstrip("\n").split("\t")
            if len(f) >= 4 and f[1] == path: res.append((f[0], f[2], f[3]))
        return res
    for c in ctx_order:
        info = ctxs[c]
        for p in ordered_programs(c):
            x = progs[p]; kind = prog_kind(p)
            func = header_function(a.upstream, x["path"]) or "(no function header found)"
            touched = entities_touched(p)
            deps = []
            if c == kernel: deps.append(KLIB)
            else: deps.append(f"{c}/01")
            for e, rw in sorted(touched.items()):
                sk = schema_key.get(e)
                if sk: deps.append(sk)
            for q in x.get("calls", []):
                if q in prog_key and prog2ctx.get(q): deps.append(prog_key[q])
            for q in sorted(set(D.get("link", {}).get(p, []) + [y for y in x.get("calls", [])])):
                if q in prog_key: deps.append(prog_key[q])
            if c in golden_key: deps.append(golden_key[c])
            deps = list(dict.fromkeys(deps))
            tr = ", ".join(trans_of.get(p, [])) or "—"
            jb = jobs_of.get(p, [])
            # data access table
            rows = []
            if kind == "online":
                for cics in x["cics"]:
                    if cics.get("file_resolved") or cics["verb"] in ("XCTL","LINK","RETURN","SEND","RECEIVE","START"):
                        what = ", ".join(cics.get("file_resolved", [])) or ", ".join(cics.get("program_resolved", [])) or cics.get("map","") or ""
                        rows.append(f"| `EXEC CICS {cics['verb']}` | {what.replace(chr(39),'')} | {up(x['path'], cics['line'])} |")
            else:
                for f, ops in sorted(x.get("file_io", {}).items()):
                    dd = next((s['ddname'] for s in x.get('selects', []) if s['file'] == f), "")
                    for op, ln in sorted(ops.items(), key=lambda kv: kv[1]):
                        if op.startswith("open:"): continue
                        rows.append(f"| `{op}` | `{f}` (DD `{dd}`) | {up(x['path'], ln)} |")
            acc = "| Operation | Target | Source |\n|---|---|---|\n" + "\n".join(rows[:60]) if rows else "(no file/CICS operations found by the scanner)"
            cps = "\n".join(f"- `{cb}` — {up(D['copybooks'][cb]['path'] if cb in D['copybooks'] else 'app/cpy/'+cb+'.cpy')} (COPY at {up(x['path'], x['copies_line'].get(cb))}) — class: {P['copybook_class'].get(cb, {}).get('class','system')}" for cb in x.get("copies", []))
            foreign = []
            for e, rw in sorted(touched.items()):
                o = ent_owner.get(e)
                if o and o != c: foreign.append(f"- `{e}` ({'write' if 'W' in rw else 'read'}) is owned by context `{o}` → use that context's published contract (see its issue {{{{dep:{schema_key.get(e)}}}}})")
            # contract
            if x.get("mq"):
                kind = "mq"
                mf = x.get("mq_facts") or {}
                ql = "; ".join(f"`{q['literal']}` as `{q['target']}` ({up(x['path'], q['line'])})" for q in mf.get("queue_literals", [])) or "none hardcoded: names come from the trigger message or from the request `MQMD-REPLYTOQ`"
                lay = ""
                for ln_, lf in sorted(x.get("layouts", {}).items()):
                    if lf and ln_ in ("REQUEST-MSG-COPY", "WS-ACCT-RESPONSE", "WS-DATE-TIME"):
                        lay += f"\n`{ln_}` (message/working layout):\n" + ", ".join(f"`{f['name']}` {f.get('pic') or ''}" for f in lf if f['name'] != 'FILLER') + "\n"
                contract = f"""**Messaging contract (explicit "publish event X on queue Y").** The program is started by an MQ trigger (`EXEC CICS RETRIEVE INTO(MQTM)` at {', '.join(up(x['path'], l) for l in mf.get('trigger_retrieve', []))}), reads request messages, and publishes one reply message per request.
- Queues with literal names: {ql}.
- Syncpoint: `EXEC CICS SYNCPOINT` at {', '.join(up(x['path'], l) for l in mf.get('syncpoint', [])) or 'none'}; GET wait interval: {', '.join(str(w['value']) + ' ms (' + up(x['path'], w['line']) + ')' for w in mf.get('wait_interval', [])) or 'n/a'}.
- Java contract: JMS destination `{(trans_of.get(p) or [p])[0].lower()}.request` (consumed), `{(trans_of.get(p) or [p])[0].lower()}.reply` (published), `{(trans_of.get(p) or [p])[0].lower()}.error` (published on failure); message bodies keep the legacy layouts below; legacy MQMD fields map to JMS headers (`JMSCorrelationID`, `JMSReplyTo`, `JMSDeliveryMode`, `JMSExpiration`) — see `docs/mq-analysis.md` §5.{lay}"""
            elif kind == "online":
                maps = sorted({cc['mapset'].strip("'") for cc in x["cics"] if cc.get("mapset")})
                mapfields = ""
                for m in maps:
                    cb = D["copybooks"].get(m)
                    if cb:
                        fi = [f for f in cb["fields"] if f["name"].endswith("I") and f["level"] >= 2 and f.get("pic") and not f["name"].endswith("LI")]
                        fo = [f for f in cb["fields"] if f["name"].endswith("O") and f["level"] >= 2 and f.get("pic")]
                        mapfields += f"\nBMS map `{m}` ({up(D['bms_maps'].get(m, 'app/bms/'+m+'.bms'))}, copybook {up(cb['path'])}): {len(fi)} input data fields (`…I`), {len(fo)} output fields (`…O`).\n\nInput fields: " + ", ".join(f"`{f['name']}` {f['pic']}" for f in fi[:60]) + "\n"
                tid = (trans_of.get(p) or ["TRANSID"])[0]
                contract = f"""**Online contract (REST equivalent of the BMS screen).** `POST /api/v1/cics/{tid.lower()}` with body
`{{"aid":"ENTER|PF3|PF4|PF5|PF7|PF8|PF12", "commarea":{{…COCOM01Y fields…}}, "input":{{…map input fields…}}}}`
and response `{{"commarea":{{…}}, "output":{{…map output fields…}}, "message":"…"}}`.
`aid` replaces the attention key (`DFHENTER`, `DFHPF3`, … from `DFHAID`); `commarea` replaces `DFHCOMMAREA` and must be persisted by the service between the two CICS phases (`CDEMO-PGM-ENTER` first call → present screen; `CDEMO-PGM-REENTER` second call → process input).{mapfields}
Transaction id: `{tr}`. Programs reached by `XCTL`: {', '.join('`'+q+'`' for q in sorted(set(D['xctl'].get(p, [])))) or 'none'} (navigation targets are returned in `commarea.toProgram`, the client decides)."""
            else:
                dds = []
                for j, st, jp in jb:
                    for s in D["jcl"][j]["steps"]:
                        if s["step"] == st:
                            dds = [f"`{d['dd']}` → `{d['dsn']}`" for d in s["dds"] if d["dd"] not in ("STEPLIB", "SYSPRINT", "SYSOUT")]
                contract = f"""**Batch contract.** Spring Batch job `{(jb[0][0] if jb else p).lower()}Job` (one step per `EXEC PGM=`; JCL: {', '.join(up(jp) + ' step `' + st + '`' for j, st, jp in jb) or 'none — no JCL in `app/jcl` runs this program'}).
Inputs/outputs (JCL DDs): {', '.join(dds) or 'n/a'}. Job parameters: the JCL `PARM` if any (see JCL). Exit status: 0 = success, non-zero when the COBOL would `CALL 'CEE3ABD'` (abend).
Scheduler context (Control-M / CA7): {', '.join(sorted({D['scheduler_jobs'][j]['folder'] for j, _, _ in jb if j in D['scheduler_jobs']})) or 'not scheduled'}."""
            mqf = x.get("mq_facts") or {}
            mqtxt = ""
            if x.get("mq"):
                calls = ", ".join(f"`{c_['name']}` {up(x['path'], c_['line'])}" for c_ in mqf.get("api_calls", [])[:20])
                opts = "\n".join(f"  - `{o['stmt']}` {up(x['path'], o['line'])}: {', '.join(o['flags'])}" for o in mqf.get("options", [])[:20] if o["flags"])
                mqtxt = f"## MQ operations (static facts from the scanner)\n- API calls: {calls}\n- Option flags:\n{opts}\n- Findings on queues, formats, syncpoint/commit behaviour and risks for this program: see `docs/mq-analysis.md` (sections 2-5). Java target: Spring JMS over ActiveMQ Artemis (Docker Compose); transactional coupling with PostgreSQL via JTA/XA or transactional outbox (open decision).\n\n"
            ndr = nd_rows(p)
            ndtxt = "\n".join(f"- `{cat}` at {up(x['path'], int(ln))}: `{txt[:90]}`" for cat, ln, txt in ndr[:15]) or "- none detected by `analysis/nondeterminism.raw.tsv` for this program"
            # inconsistencies hook
            inc = ""
            if a.inconsistencies and os.path.exists(a.inconsistencies):
                txt = open(a.inconsistencies, encoding="utf-8").read()
                ids = []
                for blk in re.split(r"\n(?=#{2,4} )", txt):
                    if re.search(r"\b" + p + r"\b", blk):
                        m = re.match(r"#{2,4} ((?:INC|IC)[-\w]*\d+)\b[^\n]*", blk)
                        if m: ids.append(m.group(0).lstrip("# ").strip())
                if ids: inc = "\n## Known inconsistencies touching this program\nSee `docs/inconsistencies.md` for the full entries (evidence, risk, proposed Java solution):\n" + "\n".join(f"- {i}" for i in ids[:12]) + "\n"
            steps_online = f"""1. Model the `commarea` and map input/output as Java records (`api` package) using the field tables of the copybooks listed above.
2. Implement the program logic as a Spring service in `application` (one method per COBOL paragraph that is a behavioural unit; keep paragraph names in comments).
3. Persist/restore the conversation state to reproduce the two CICS phases; the first call must not write any data.
4. Access to entities of other contexts goes only through the contracts of those contexts (client interface in `infrastructure`)."""
            steps_batch = f"""1. Create the job/step configuration with a reader per input DD and a writer per output DD; records are parsed with the kernel `FixedRecord` using the copybook layouts above.
2. Port the paragraph logic into a processor/tasklet (keep paragraph names in comments); keep the COBOL ordering of reads/writes (key order, sequential order).
3. Reproduce abnormal termination (`CEE3ABD` calls at {', '.join(str(v) for v in x.get('calls_line', {}).values())}) as a failed step with a non-zero exit code.
4. Access to entities of other contexts only through their published contracts."""
            steps_mq = f"""1. Implement a JMS listener (transacted session) for the request destination and a publisher for reply/error destinations as in the contract above.
2. Port the request parsing and the reply formatting field by field using the layouts above (including overpunch/implicit decimals of the DISPLAY fields).
3. Keep one unit of work per message: receive + reply (+ error reply) commit together, as the CICS `SYNCPOINT` does.
4. Reproduce the error paths (error queue message text) and document every intentional difference (no backout queue exists in the legacy)."""
            fixtures_note = (f"Fixtures: `contexts/{c}/src/test/resources/golden/` (issue {{{{dep:{golden_key[c]}}}}})." if c in golden_key else "Fixtures: inputs derived from the upstream data files; no golden directory for this context.")
            body = f"""## Objective
Port the COBOL {KIND_TEXT.get(kind, kind)} **`{p}`** (declared function: *{func}*) to Java inside the `{c}` bounded context, preserving its observable behaviour.

## Context
- Context: `{c}` — partition rule `{P['assignment'][p]['rule'] if p in P['assignment'] else '?'}`; evidence: see `analysis/bounded-contexts.md`/`analysis/partition-report.md`.
- Source: {up(x['path'])} ({x['loc']} lines). Type: {kind}. Transaction: `{tr}`. JCL: {', '.join(up(jp) for j, st, jp in jb) or '—'}.
- Calls: {', '.join('`'+q+'`' for q in x.get('calls', [])) or 'none'}. Called (CALL) by: {', '.join('`'+q+'`' for q, y in sorted(progs.items()) if p in y.get('calls', [])) or 'nobody'}. Reached by XCTL from: {', '.join('`'+q+'`' for q, tg in sorted(D['xctl'].items()) if p in tg) or 'nobody (entry transaction or batch)'}.
- Cross-context accesses:
{chr(10).join(foreign) or '- none (all data owned by this context)'}

### Data and control operations (with upstream line)
{acc}

### Copybooks used
{cps}

## Contract
{contract}

{mqtxt}## Non-deterministic parts (assert them separately)
{ndtxt}
{inc}
## Suggested steps
{steps_online if kind=='online' else (steps_mq if kind=='mq' else steps_batch)}

## Acceptance criteria
- [ ] `cd contexts/{c} && mvn -q -Dtest='{p.title().replace('_','')}*Test' test` is green and the test class exists.
- [ ] Characterization test(s) compare Java output with the golden fixture/oracle record by record; {fixtures_note} If the oracle is missing, the test is committed `@Disabled("oracle missing: <reason>")` and the reason is written in `contexts/{c}/README.md` (open point).
- [ ] Every decimal field uses `BigDecimal` with the PIC scale; `rg -n "double|float" contexts/{c}/src/main` is empty.
- [ ] {'Two-phase test: first call (`PGM-ENTER`) does not persist; second call (`PGM-REENTER`) applies the effect; invalid input leaves data untouched.' if kind=='online' else ('Request/reply test: for every request shape accepted by the COBOL the reply bytes/text equal the oracle; an invalid request produces the legacy error message on the error destination.' if kind=='mq' else 'Re-run test: running the job twice behaves as the COBOL does (no invented idempotency); rejects/abends reproduce the COBOL exit status.')}
- [ ] Non-deterministic outputs (timestamps, sequence numbers) are asserted in a separate test method from the deterministic content.
{COMMON}"""
            short = re.split(r"\s+-\s+|\.\s|\s*\(", func)[0].strip()[:55].rstrip(" .,;:")
            title = f"Port `{p}`" + (f" - {short}" if func != "(no function header found)" and short else f" ({KIND_TEXT.get(kind, kind)})")
            k = add(c, 2, "program", title, ["todo", f"ctx:{c}", f"kind:{kind}"], deps, body.replace("{ctx}", c), prog=p)
            prog_key[p] = k

    # ---------------- MQ-specific issues (contexts with MQ programs) ----------------
    for c in ctx_order:
        mqp = [p for p in ctxs[c]["programs"] if progs[p].get("mq")]
        if not mqp: continue
        pk = [prog_key[p] for p in mqp if p in prog_key]
        qlist = "\n".join(f"| `{p}` | {', '.join('`'+q['literal']+'`' for q in (progs[p].get('mq_facts') or {}).get('queue_literals', [])) or 'dynamic'} | {', '.join(up(progs[p]['path'], l) for l in (progs[p].get('mq_facts') or {}).get('syncpoint', [])) or '-'} |" for p in mqp)
        body = f"""## Objective
Run the messaging context on **Spring JMS over ActiveMQ Artemis**, with the broker and PostgreSQL started by Docker Compose, as the target implementation of the legacy MQ request/reply.

## Context
| Program | Queue literals in the code | Syncpoint lines |
|---|---|---|
{qlist}

- Findings (read-only, with evidence): `docs/mq-analysis.md`. Key points: no `MQCONN`/`MQDISC` in the code (implicit CICS-MQ adapter); no backout queue, no backout counter; real queue definitions and the request clients are not in the upstream repository (open points P1, P2, P5).
- Existing compose file: `docker-compose.yml` at the repository root (services `postgres`, `artemis`).

## Suggested steps
1. `docker compose up -d artemis postgres` (root) and verify the console/health.
2. In `contexts/{c}`: Spring Boot `spring-boot-starter-artemis`, one `@JmsListener` per request destination with a transacted session; a `JmsTemplate` for replies.
3. Externalize destination names (`carddemo.messaging.*` properties); legacy literals are only defaults and must be listed in the README.
4. Add a dead-letter address and a redelivery limit (the legacy has none: document it as an intentional difference).

## Acceptance criteria
- [ ] `docker compose up -d artemis postgres && cd contexts/{c} && mvn -q -Dtest='*JmsRoundTripIT' verify` is green: a request message produces exactly one reply with the expected correlation id.
- [ ] A poison message ends in the dead-letter address after the configured redeliveries (test).
- [ ] `docker compose down` leaves no containers running.
{COMMON}"""
        k1 = add(c, 2, "mq", f"Spring JMS + ActiveMQ Artemis + PostgreSQL in Docker Compose for `{c}`", ["todo", f"ctx:{c}", "kind:mq"], [f"{c}/01"], body.replace("{ctx}", c))
        body = f"""## Objective
Show, with an automated test, how a **JTA/XA transaction binds the queue PUT and the PostgreSQL UPDATE in one commit/rollback**, replacing the coordinated CICS syncpoint, and record the decision between XA and transactional outbox.

## Context
- Legacy facts (see `docs/mq-analysis.md` §3-§5): in the VSAM+MQ module, GET and PUT reply share one CICS unit of work (syncpoint) and VSAM is only read; in the authorization module the reply is sent before the IMS write with `NO-SYNCPOINT` (T1, T2) so a reply "approved" can be followed by a failed write.
- This is a **pattern for the Java version**, not legacy behaviour: the legacy VSAM+MQ code has no update to couple with MQ.
- Candidate transaction manager for Spring Boot 3.x: Narayana (`narayana-spring-boot-starter`); Atomikos is not assumed (open point: verify support before choosing).
- Alternative without distributed transactions: outbox table written in the same PostgreSQL transaction + publisher + idempotent consumer keyed by the transaction/message id.

## Suggested steps
1. Configure an XA `ConnectionFactory` (Artemis) and XA `DataSource` (PostgreSQL) under a JTA manager.
2. Service method `@Transactional`: UPDATE a row, then send a message; throw after the send in the failure test.
3. Implement the outbox variant behind the same interface and compare behaviour in the same tests.
4. Write the decision (XA vs outbox, with measured behaviour) in `contexts/{c}/README.md`.

## Acceptance criteria
- [ ] `mvn -q -Dtest='*AtomicPutUpdateIT' verify` (Docker required): after a forced failure post-send, **neither** the message is on the queue **nor** the row changed; after a success, both are visible.
- [ ] A crash-between-phases test (kill after PostgreSQL prepare, before Artemis commit) leaves a recoverable state, or the outbox variant shows no loss and a duplicate-tolerant consumer.
- [ ] The decision record exists in the README with the commands to reproduce the tests.
{COMMON}"""
        add(c, 2, "mq", f"Atomic queue PUT + PostgreSQL UPDATE: JTA/XA vs outbox test for `{c}`", ["todo", f"ctx:{c}", "kind:mq"], [k1] + pk, body.replace("{ctx}", c))

    # ---------------- contract / characterization / integration per context ----------------
    char_key = {}
    for c in ctx_order:
        info = ctxs[c]
        if not info["programs"]: continue
        pdeps = [prog_key[p] for p in info["programs"] if p in prog_key]
        ct = contracts.get(c, {"publishes": [], "consumes": []})
        pubs = ct["publishes"]
        mq = [p for p in info["programs"] if progs[p].get("mq")]
        pubtxt = ""
        for pb in pubs:
            ev = ", ".join(pb.get("events_from_own_writers", [])) or "none (no program of this context writes it)"
            pubtxt += f"\n### Entity `{pb['entity']}` (copybook `{pb['copybook']}`, record `{pb['record']}`)\n- REST: `GET /api/v1/{c}/{pb['slug']}/{{key}}` (+ list/search by the alternate key where one exists); `PUT`/`POST` only if the legacy has a writer in this context.\n- Events (derived from the context's own writers): {ev} → topic/queue `carddemo.{c}.{pb['slug']}.<event>`; payload = the fields below.\n- Foreign readers today: {', '.join(f'`{r}`→`{cx}`' for r, cx in pb.get('read_by_foreign', [])) or 'none'}; foreign writers today: {', '.join(f'`{r}`→`{cx}` ({v} {loc})' for r, cx, v, loc in pb.get('written_by_foreign', [])) or 'none'}.\n\n{fmt_fields([dict(level=5, name=f.split(' PIC ')[0], pic=(f.split(' PIC ')[1] if ' PIC ' in f else None), line='-') for f in pb['fields'] if not f.startswith('FILLER')])}\n"
        consumes = ", ".join(f"`{x['entity']}` from `{x['owner']}` ({'write' if x['write'] else 'read'})" for x in ct["consumes"]) or "nothing"
        body = f"""## Objective
Publish the **minimal contract** of the `{c}` context (REST API + events) as machine-readable files and verify it with contract tests, so other contexts can integrate without reading this context's code.

## Context
- Entities published by this context (owned): {', '.join('`'+x['entity']+'`' for x in pubs) or 'none'}.
- Entities consumed from other contexts: {consumes}.
- Derivation rule: rule R14 of the method (`tools/legacy-analysis/README.md`): published = owned entities, consumed = entities read/written by this context's programs but owned elsewhere; fields come from the copybook layouts.
{pubtxt}
{('- MQ programs in this context: ' + ', '.join('`'+p+'`' for p in mq) + '. See `docs/mq-analysis.md` for queues, formats and transactional findings; the Java target is Spring JMS over ActiveMQ Artemis (Docker Compose) with JTA/XA or an outbox (decision recorded as an open point).') if mq else ''}

## Suggested steps
1. Write `contexts/{c}/src/main/resources/openapi.yaml` (OpenAPI 3.1) and `contexts/{c}/src/main/resources/events/*.schema.json` (JSON Schema) for the entities above.
2. Add consumer-driven contract tests (e.g. Spring Cloud Contract or plain JSON-schema validation) that run against the implemented controllers.
3. Document the contract in `contexts/{c}/README.md` ("Minimal contract" section).

## Acceptance criteria
- [ ] `cd contexts/{c} && mvn -q -Dtest='*ContractTest' test` is green.
- [ ] `openapi.yaml` validates (`npx @redocly/cli lint contexts/{c}/src/main/resources/openapi.yaml` or equivalent) and every field of the tables above is present with the same name/scale.
- [ ] Every JSON schema validates a sample built from the golden fixtures.
{COMMON}"""
        add(c, 3, "contract", f"Publish and verify the minimal contract of `{c}` (API + events)", ["todo", f"ctx:{c}", "kind:contract"], pdeps, body.replace("{ctx}", c))
        ck = f"{c}/{sum(1 for i in issues if i['ctx']==c):02d}"
        # characterization suite
        grp = T["unit_groups"].get(c, info["programs"])
        body = f"""## Objective
Assemble the **isolated characterization suite** of the `{c}` context: tests that run (or replay) the original COBOL on the golden fixtures and record exact input/output, so adding a new context only adds its own tests (horizontal scaling) and tests run in three layers (vertical scaling).

## Context
- Unit group (from `analysis/test-groups.json` → `unit_groups.{c}`): {', '.join('`'+p+'`' for p in grp)}.
- Layer 1 (unit, fast): per program characterization tests already created by the program issues; this issue wires them under the Maven profile `unit` and checks that no test touches another context.
- Oracle and fixtures: `contexts/{c}/src/test/resources/golden/` (generated once, see the golden-fixtures issue); runner: `python3 -m legacyscan characterize --repo upstream --config {gcfg} --out build-notes/char --golden-dir <golden/PROGRAM> --actual <java-output-file>` (exit 0 equal / 1 differences / 2 corrupt fixture).
- Non-deterministic parts: list in `analysis/nondeterminism.md` for the programs above; asserted separately (masked in the comparison, checked by their own assertions: format and monotonicity for sequence numbers, plausibility window for timestamps).

## Suggested steps
1. Maven profile `unit` = `-Dgroups=unit`; tag all characterization tests with `@Tag("unit")`.
2. A script `contexts/{c}/scripts/run-unit.sh` running exactly `mvn -q -Punit test`.
3. A test that fails if any class in `contexts/{c}/src/test` imports another context's packages (isolation).

## Acceptance criteria
- [ ] `cd contexts/{c} && bash scripts/run-unit.sh` is green and finishes in under 60 seconds on a laptop (document the measured time).
- [ ] Each program of the unit group has at least one characterization test, or an explicit `@Disabled("oracle missing: …")` with the reason.
- [ ] The isolation test passes.
{COMMON}"""
        char_key[c] = add(c, 3, "characterization", f"Characterization test suite for `{c}` (layer 1: isolated unit tests)", ["todo", f"ctx:{c}", "kind:test"], pdeps + [golden_key.get(c)], body.replace("{ctx}", c))
    # integration issues per context pair (assigned to the first context alphabetically, kernel excluded as pair partner shell)
    seen = set()
    for pr in T.get("integration_pairs", []):
        cs = pr["contexts"]
        if len(cs) != 2: continue
        owner = cs[0]
        if owner == kernel and len(cs) > 1: owner = cs[1]
        edges = "\n".join(f"- `{e['kind']}` {e['direction']}: `{e['from']}` → `{e['to']}` — {up(e['evidence'].split(':')[0], e['evidence'].split(':')[1] if ':' in e['evidence'] else None)}" for e in pr["edges"][:20])
        body = f"""## Objective
Layer 2 (integration) test for the context pair **`{cs[0]}` ↔ `{cs[1]}`**: starting only these two contexts, verify the cross-context data/control edges found by static analysis.

## Context
- Edges (from `analysis/test-groups.json` → `integration_pairs`; {pr['edge_count']} edges):
{edges}
- Programs to start for the scenario: {', '.join('`'+p+'`' for p in pr['programs_to_start'])}.
- Integration set rule: contexts are connected when at least one `CALL`/`XCTL`/data-read-or-write edge crosses them (method doc, test layers).

## Suggested steps
1. Compose the two contexts with Testcontainers (PostgreSQL shared schema per context) and load the golden fixtures of both.
2. For each edge above, add a scenario that exercises it through the published API/events (not through internal classes).
3. Compare resulting state with the oracle/fixtures; mask non-deterministic fields.

## Acceptance criteria
- [ ] `cd contexts/{owner} && mvn -q -Dtest='*{pkg(cs[0]).capitalize()}{pkg(cs[1]).capitalize()}IT' verify` is green.
- [ ] Each edge in the list above is covered by at least one named test method (`edge_<from>_<to>`).
- [ ] The test starts at most the two contexts (no other module on the classpath except the kernel).
{COMMON}"""
        deps = [char_key.get(cs[0]), char_key.get(cs[1])]
        add(owner, 3, "integration", f"Integration test `{cs[0]}` ↔ `{cs[1]}` (layer 2)", ["todo", f"ctx:{owner}", "kind:test"], deps, body.replace("{ctx}", owner))

    # critical flows (layer 3) assigned to the first listed context, else to the first non-kernel context
    flows = []
    CF = T.get("critical_flows", {})
    for grp in ("batch_scheduler", "batch_standalone", "online_xctl"):
        for f in CF.get(grp, []):
            if f.get("contexts"): flows.append((grp, f))
    for grp, f in flows:
        cs = [x for x in f["contexts"] if x != kernel] or f["contexts"]
        owner = cs[0]
        online = grp == "online_xctl"
        progs_flow = sorted(set(f["path"]) if online else {p for l in f["cobol_programs"] for p in l})
        steps = f["transactions"] if online else f["jobs"]
        what = (f"transaction path {' → '.join(f['path'])} (transactions {', '.join(f['transactions'])}); persistent entities written: {', '.join('`'+w+'`' for w in f['writes'])}; selection rule: {f['why_critical']}" if online
                else f"jobs: {', '.join('`'+j+'`' for j in f['jobs'])}")
        body = f"""## Objective
Layer 3 (end-to-end) test of the critical flow **`{f['id']}`** instead of testing the whole system at once.

## Context
- Flow group: `{grp}`; {what}; contexts involved: {', '.join('`'+x+'`' for x in f['contexts'])}.
- COBOL programs in the flow: {', '.join('`'+p+'`' for p in progs_flow) or 'none (utility/IDCAMS/SORT steps only)'}.
- Source of the flow: {f.get('source', 'static analysis of XCTL edges (`analysis/test-groups.json`)') if not online else 'static analysis of XCTL edges from the entry program (`analysis/test-groups.json`, rule MAX_PATH=' + str(T.get('params', {}).get('MAX_PATH')) + ')'}.
- Oracle: COBOL output when available; otherwise the open point is recorded in `contexts/{owner}/README.md`. For online flows the legacy screens come from a CICS emulator or recorded sessions (not available from GnuCOBOL alone).

## Suggested steps
1. Compose the contexts listed above (Docker Compose profile `e2e`) and load the golden fixtures.
2. {'Drive the transactions in order through `POST /api/v1/cics/<transid>` carrying the commarea; assert persisted state of the written entities.' if online else 'Run the Spring Batch job(s) in the same order as the scheduler/JCL; compare output datasets/tables with the oracle.'}
3. Keep the scenario in `contexts/{owner}/src/test/java/e2e/` tagged `@Tag("e2e")`.

## Acceptance criteria
- [ ] `cd contexts/{owner} && mvn -q -Pe2e -Dtest='*{re.sub('[^A-Za-z0-9]', '', f['id'].title())}*' verify` is green (or `@Disabled` with the explicit missing-oracle reason).
- [ ] The scenario runs the steps in the order `{' → '.join(steps)}`.
{COMMON}"""
        deps = [prog_key[p] for p in progs_flow if p in prog_key]
        add(owner, 3, "e2e", f"End-to-end flow `{f['id']}` (layer 3)", ["todo", f"ctx:{owner}", "kind:test"], deps, body.replace("{ctx}", owner))

    # online critical flow: PF-key simulation
    onl = [c for c in ctx_order if any(prog_kind(p) == "online" for p in ctxs[c]["programs"])]
    if onl:
        owner = "navigation" if "navigation" in ctxs else onl[0]
        online_progs = sorted(p for c in onl for p in ctxs[c]["programs"] if prog_kind(p) == "online")
        body = f"""## Objective
Create the PF-key sequence simulator and compare the BMS screens produced by the legacy transactions with the REST responses of the Java services.

## Context
- Online programs ({len(online_progs)}): {', '.join('`'+p+'`' for p in online_progs)}; transactions: {', '.join('`'+t+'`→`'+v['program']+'`' for t, v in sorted(D['csd_transactions'].items()))}.
- A sequence is a list of (transaction id, aid key, input fields); the expected screen is a map name + field values. BMS maps: {up('app/bms')}; map copybooks in {up('app/cpy-bms')}.
- The CICS online side cannot be run with GnuCOBOL alone: the legacy screens must come from a CICS emulator or from recorded sessions (open point; do not fabricate expected screens).

## Suggested steps
1. Define the sequence format (JSON) and a Java runner `PfKeyScript` that calls `POST /api/v1/cics/<transid>` for each step, carrying the `commarea`.
2. Define the screen format: map name + field → value, from the `…O` fields of the map copybook.
3. If recorded legacy screens are available, compare field by field; otherwise commit the script with the sequence list and mark the comparison `@Disabled("legacy screens missing")`.

## Acceptance criteria
- [ ] `mvn -q -Dtest='PfKeyScript*Test' test` is green on at least the sign-on → menu → logout sequence executed against the Java services.
- [ ] The sequence file and runner are versioned and runnable with one documented command.
{COMMON}"""
        deps = [prog_key[p] for p in online_progs if p in prog_key]
        add(owner, 3, "e2e", "PF-key sequence simulator and BMS-vs-REST screen comparison", ["todo", f"ctx:{owner}", "kind:test"], deps, body.replace("{ctx}", owner))

    import extra_issues
    _env = dict(globals()); _env.update(locals())
    extra = extra_issues.run(_env)
    return D, P, T, issues, by_key, ctxs, ctx_order, a, dict(extra=extra, out=a.out, up=up, slug=slug, pkg=pkg, progs=progs, prog_kind=prog_kind, trans_of=trans_of, jobs_of=jobs_of, ent_owner=ent_owner, contracts=contracts, anchor2ctx=anchor2ctx, header_function=lambda p: header_function(a.upstream, progs[p]['path']), kernel=kernel)

STATUSES = ('todo', 'in-progress', 'done', 'pending-golden', 'blocked')
PHASE_NAME = {0: "Wave 0 - shared core", 1: "Wave 1 - bootstrap, data model, golden fixtures (parallel across contexts)",
              2: "Wave 2 - port programs (sequential inside a context, parallel across contexts)",
              3: "Wave 3 - contracts and isolated characterization suites",
              4: "Wave 4 - integration (layer 2) and end-to-end (layer 3) tests"}

RETRO_EVIDENCE = {
 "cards": "`contexts/cards` (package `dev.migration.cards`, Spring Boot 3.5.16): 18 tests, 17 pass, 1 skipped (`@Disabled` PF-key/BMS characterization stub, no CICS oracle).",
 "messaging": "`contexts/messaging` (package `dev.migration.messaging`, Narayana 3.5.0 + Artemis 2.44.0 + PostgreSQL 17): 9/9 tests with XA on; with XA off the 2 rollback tests fail (3 and 7 leftover rows) = negative control. docker-compose.yml executed unchanged (postgres:17.12, apache/activemq-artemis:2.44.0).",
}

def mark_retro(issues, by_key, ctxs):
    """Issues fully satisfied by the tested skeletons (cards, messaging) are `done` + `close-on-publish`; partial coverage stays `todo` with a note."""
    def sel(c, pred): return [i for i in issues if i["ctx"] == c and pred(i)]
    full = []
    full += sel("cards", lambda i: i["kind"] == "bootstrap" or (i["kind"] == "schema" and "CARDDATA" in i["title"]) or (i["kind"] == "golden" and not i.get("prog")) or (i["kind"] == "program" and i.get("prog") == "CBACT02C"))
    full += sel("messaging", lambda i: i["kind"] == "bootstrap" or (i["kind"] == "mq"))
    for i in sel("messaging", lambda i: i["kind"] == "golden" and "Golden fixtures" in i["title"]):
        i["labels"] = ["pending-golden"] + [l for l in i["labels"] if l != "todo"]
        i["retro_md"] = "\n## Why `pending-golden`\n- The messaging programs are MQ-triggered CICS programs; GnuCOBOL has neither CICS nor MQ; the only golden is the stub-based one of `COACCT01` in `acceptance/golden/COACCT01/`. See the golden issue for MQ messages of this context. No fixture may be invented.\n"
    partial = {"cards": ("COCRDLIC", "COCRDSLC", "COCRDUPC"), "messaging": ("COACCT01", "CODATE01")}
    for i in full:
        if i["kind"] == "golden" and i.get("prog"): continue
        i["labels"] = ["done", "close-on-publish"] + [l for l in i["labels"] if l not in ("todo",)]
        i["retro"] = True
        i["title"] = i["title"].replace("(todo)", "(done)")
        i["retro_md"] = (f"\n## Retroactive tracking\n- **close-on-publish**: tracked retroactively: deviation from method (issues before code, §9.2). The work already exists in the tested skeleton: {RETRO_EVIDENCE[i['ctx']]}\n"
                         f"- The publish script opens this issue and closes it with a comment linking the commit that contains `contexts/{i['ctx']}/` (sha taken at publish time).\n")
    for i in issues:
        if i["kind"] == "golden" and i.get("prog") and "done" in i["labels"] and not i.get("retro") and not (i.get("prog") == "CBACT02C" and i["ctx"] == "cards"):
            i["labels"] = ["done", "close-on-publish"] + [l for l in i["labels"] if l not in ("done", "todo", "close-on-publish")]
            i["retro"] = True
            i["title"] = i["title"].replace("(todo)", "(done)").replace("(pending-golden)", "(done)")
            i["retro_md"] = f"\n## Retroactive tracking\n- **close-on-publish**: tracked retroactively: deviation from method (issues before code, §9.2). The golden of `{i['prog']}` is stored in `acceptance/golden/{i['prog']}/`; the issue is opened and closed at publish time with a comment linking the commit that contains it (publish with `--include-acceptance`).\n"
    for i in issues:
        if i.get("prog") in sum(partial.values(), ()) and i["kind"] == "program" and i["ctx"] in partial:
            i["retro_md"] = (f"\n## Partial skeleton coverage\n- A tested skeleton already implements part of this program in `contexts/{i['ctx']}/` (see `SKELETON.md`, section on what remains). The issue stays `todo`: finish the remaining behaviour listed there (tracked retroactively: deviation from method, issues before code, §9.2).\n")
        if i.get("prog") == "CBACT02C" and i["kind"] == "golden" and i["ctx"] == "cards":
            i["labels"] = ["done", "close-on-publish"] + [l for l in i["labels"] if l not in ("done", "todo", "close-on-publish")]
            i["retro"] = True
            i["title"] = i["title"].replace("(todo)", "(done)")
            i["retro_md"] = f"\n## Retroactive tracking\n- **close-on-publish**: tracked retroactively: deviation from method (issues before code, §9.2). Fixture stored in `contexts/cards/src/test/resources/golden/CBACT02C/` (sha256 of `expected.stdout` in `manifest.json`).\n"

def set_locks(issues, P):
    for i in issues:
        locks = []
        if i["kind"] == "schema":
            m = re.search(r"`([A-Z0-9]+)`", i["title"]); locks.append("locked:table-" + m.group(1).lower())
        elif i["kind"] == "program" and i.get("prog"):
            for e, ws in P["entity_writers"].items():
                if i["prog"] in ws: locks.append("locked:table-" + e.lower())
        elif i["kind"] in ("contract", "lib"):
            locks.append("locked:contract-" + i["ctx"])
        elif i["kind"] == "ui" and not i.get("prog"):
            locks.append("locked:contract-ui-shell")
        i["labels"] = i["labels"] + [l for l in locks if l not in i["labels"]]

def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8").write(text)

def pom(ctx, lib, extra=""):
    deps = "" if lib else ("    <dependency><groupId>org.springframework.boot</groupId><artifactId>spring-boot-starter-web</artifactId></dependency>\n"
                           "    <dependency><groupId>org.springframework.boot</groupId><artifactId>spring-boot-starter-actuator</artifactId></dependency>\n")
    deps += extra
    deps += "    <dependency><groupId>org.springframework.boot</groupId><artifactId>spring-boot-starter-test</artifactId><scope>test</scope></dependency>\n"
    build = "" if lib else ("  <build>\n    <plugins>\n      <plugin><groupId>org.springframework.boot</groupId><artifactId>spring-boot-maven-plugin</artifactId></plugin>\n    </plugins>\n  </build>\n")
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
         xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 https://maven.apache.org/xsd/maven-4.0.0.xsd">
  <modelVersion>4.0.0</modelVersion>
  <parent>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-parent</artifactId>
    <version>{BOOT}</version>
    <relativePath/>
  </parent>
  <groupId>dev.migration</groupId>
  <artifactId>carddemo-{ctx}</artifactId>
  <version>0.1.0-SNAPSHOT</version>
  <name>carddemo-{ctx}</name>
  <description>CardDemo bounded context: {ctx}</description>
  <properties>
    <java.version>21</java.version>
  </properties>
  <dependencies>
{deps}  </dependencies>
{build}</project>
"""

def skeleton(out, ctx, kernel_ctx, has_mq):
    base = os.path.join(out, "contexts", ctx)
    p = pkg(ctx)
    extra = "    <dependency><groupId>org.springframework.boot</groupId><artifactId>spring-boot-starter-artemis</artifactId></dependency>\n" if has_mq else ""
    write(os.path.join(base, "pom.xml"), pom(ctx, ctx == kernel_ctx, extra))
    jroot = os.path.join(base, "src/main/java/dev/migration", p)
    layers = {"domain": "Pure domain model and rules ported from the COBOL (no framework imports).",
              "application": "Use cases / services: one method per behavioural COBOL paragraph.",
              "api": "REST controllers and DTOs (replacement of BMS maps) and published events.",
              "infrastructure": "Persistence, messaging and clients to other contexts."}
    for l, d in layers.items():
        write(os.path.join(jroot, l, "package-info.java"), f"/** {d} */\npackage dev.migration.{p}.{l};\n")
    if ctx == kernel_ctx:
        write(os.path.join(base, "src/test/java/dev/migration", p, "SkeletonTest.java"),
              f"package dev.migration.{p};\n\nimport static org.junit.jupiter.api.Assertions.assertEquals;\n\nimport org.junit.jupiter.api.Test;\n\nclass SkeletonTest {{\n    @Test\n    void modulePackageIsStable() {{\n        assertEquals(\"dev.migration.{p}\", SkeletonTest.class.getPackageName());\n    }}\n}}\n")
    else:
        cls = "".join(w.capitalize() for w in re.split(r"[^a-z0-9]+", ctx)) + "Application"
        write(os.path.join(jroot, cls + ".java"),
              f"package dev.migration.{p};\n\nimport org.springframework.boot.SpringApplication;\nimport org.springframework.boot.autoconfigure.SpringBootApplication;\n\n/** Entry point of the {ctx} bounded context. */\n@SpringBootApplication\npublic class {cls} {{\n    public static void main(String[] args) {{\n        SpringApplication.run({cls}.class, args);\n    }}\n}}\n")
        write(os.path.join(base, "src/test/java/dev/migration", p, cls + "Test.java"),
              f"package dev.migration.{p};\n\nimport org.junit.jupiter.api.Test;\nimport org.springframework.boot.test.context.SpringBootTest;\n\n@SpringBootTest\nclass {cls}Test {{\n    @Test\n    void contextLoads() {{\n    }}\n}}\n")
        write(os.path.join(base, "src/main/resources/application.properties"),
              f"spring.application.name=carddemo-{ctx}\nmanagement.endpoints.web.exposure.include=health\n" + ("spring.artemis.mode=native\nspring.artemis.broker-url=tcp://localhost:61616\n" if has_mq else ""))

def emit(D, P, T, issues, by_key, ctxs, ctx_order, a, G):
    out = a.out
    up, slug, progs, prog_kind, kernel = G["up"], G["slug"], G["progs"], G["prog_kind"], G["kernel"]
    # tested skeletons (contexts that already carry SKELETON.md) are preserved across regeneration
    keep = tempfile.mkdtemp(prefix="skel-")
    for c in os.listdir(os.path.join(out, "contexts")) if os.path.isdir(os.path.join(out, "contexts")) else []:
        src = os.path.join(out, "contexts", c)
        if os.path.exists(os.path.join(src, "SKELETON.md")):
            shutil.copytree(src, os.path.join(keep, c), ignore=shutil.ignore_patterns("issues", "ROADMAP.md", "context.yaml"))
    shutil.rmtree(os.path.join(out, "contexts"), ignore_errors=True)
    ph = lambda i: i["phase"] if i["kind"] not in ("integration", "e2e") else 4
    # retroactive tracking and locks
    mark_retro(issues, by_key, ctxs)
    set_locks(issues, P)
    base_key = lambda i: (ph(i), ctx_order.index(i["ctx"]), i["nn"])
    # stable topological order: smallest (phase, context, number) among the issues whose dependencies are placed
    remaining = sorted(issues, key=base_key); placed = []; done = set()
    while remaining:
        for j, i in enumerate(remaining):
            if all(d in done for d in i["deps"]):
                placed.append(i); done.add(i["key"]); remaining.pop(j); break
        else:
            raise SystemExit("dependency cycle: " + ", ".join(i["key"] for i in remaining[:5]))
    issues[:] = placed
    for pos, i in enumerate(issues, 1): i["order"] = pos
    ctxyaml_dir = tempfile.mkdtemp(prefix="ctxyaml-")
    decisions = enrich_mod.load_decisions(os.path.join(out, "docs", "open-decisions.md"))
    links = {}
    lp = os.path.join(out, "acceptance", "issue-links.json")
    if os.path.exists(lp): links = json.load(open(lp, encoding="utf-8")).get("links", {})
    inc_text = open(a.inconsistencies, encoding="utf-8").read() if a.inconsistencies and os.path.exists(a.inconsistencies) else ""
    ctx_of = {p: c for c, v in ctxs.items() for p in v["programs"]}
    for c in ctx_order:
        enrich_mod.write_context_yaml(os.path.join(ctxyaml_dir, c, "context.yaml"), P, D, c, G["jobs_of"], G["trans_of"])
    for c in ctx_order:
        info = ctxs[c]
        has_mq = any(progs[p].get("mq") for p in info["programs"])
        sk = os.path.join(out, "_skel", c)
        if os.path.isdir(os.path.join(keep, c)):
            shutil.copytree(os.path.join(keep, c), os.path.join(out, "contexts", c))
        elif os.path.isdir(sk):
            shutil.copytree(sk, os.path.join(out, "contexts", c))
            os.replace(os.path.join(out, "contexts", c, "README.md"), os.path.join(out, "contexts", c, "SKELETON.md"))
        else:
            skeleton(out, c, kernel, has_mq)
        base = os.path.join(out, "contexts", c)
        mine = sorted((i for i in issues if i["ctx"] == c), key=lambda i: i["nn"])
        for i in mine:
            fn = f"{i['nn']:02d}-{slug(i['title'])[:60].strip('-')}.md"
            i["file"] = f"contexts/{c}/issues/{fn}"
            fm = f"---\nkey: {i['key']}\ntitle: {i['title']}\nlabels: {', '.join(i['labels'])}\ndepends: {', '.join(i['deps'])}\norder: {i['order']}\n---\n"
            dep_lines = "\n".join(f"- {{{{dep:{d}}}}} - {by_key[d]['title']}" for d in i["deps"]) or "- none"
            status = next((l for l in i["labels"] if l in STATUSES), "todo")
            extra_md = enrich_mod.enrich(i, ctx_of, G, P, D, T, out, links, decisions, inc_text, None)
            wt = f"\n## Worktree and labels\n- Create your isolated worktree: `git worktree add ../wt/{c}-{i['nn']:02d} -b agent/{c}/{i['nn']:02d}` (one worktree per agent and per issue; never share state between agents).\n- Labels: " + ", ".join(f"`{l}`" for l in i["labels"]) + ". `locked:<contract or table>` labels mean only one open issue may hold that lock at a time.\n"
            retro = i.get("retro_md", "")
            body = i["body"] + extra_md + wt + retro + f"\n## Dependencies (must be `done` first)\n{dep_lines}\n\n## Status\nLabel `{status}` (states: `todo` / `in-progress` / `done`; special: `pending-golden`, `blocked`, `close-on-publish`).\n"
            write(os.path.join(out, i["file"]), fm + f"# {i['title']}\n\n" + body)
        progs_tbl = "\n".join(f"| `{p}` | {prog_kind(p)} | {', '.join(G['trans_of'].get(p, [])) or '-'} | {up(progs[p]['path'])} | {(G['header_function'](p) or '')[:70]} |" for p in info["programs"])
        ass = "\n".join(f"- `{p}`: rule `{P['assignment'][p]['rule']}`" for p in info["programs"] if p in P["assignment"])
        ct = G["contracts"].get(c, {"publishes": [], "consumes": []})
        cons = "\n".join(f"- `{x['entity']}` owned by `{x['owner']}` ({'write' if x['write'] else 'read'})" for x in ct["consumes"]) or "- none"
        pubs = "\n".join(f"### `{x['entity']}` - copybook `{x['copybook']}`, record `{x['record']}`\n" + "\n".join(f"- `{f}`" for f in x["fields"] if not f.startswith("FILLER")) + f"\n- Events: {', '.join(x.get('events_from_own_writers', [])) or 'none'}\n" for x in ct["publishes"]) or "(this context publishes no entity)"
        kc = sorted({cb for p in info["programs"] for cb in progs[p].get("copies", []) if P["copybook_class"].get(cb, {}).get("class") == "kernel"})
        cb_ = ", ".join(f"`{x}`" for x in kc) or "none"
        what = ("Shared core used by all other contexts (codecs, COMMAREA/session, texts and utility programs)." if c == kernel
                else "Owned entities: " + (", ".join("`" + e + "`" for e in info["owned_entities"]) or "none") + ".")
        readme = f"""# carddemo-{c}

Bounded context **`{c}`** of the CardDemo COBOL → Java migration. Java 21 + Spring Boot {BOOT} (Maven).

Upstream legacy code (not included): [{UPSTREAM.split('github.com/')[1]}]({UPSTREAM}/tree/{COMMIT}) at commit `{COMMIT[:7]}` (Apache-2.0).

## Description
{what} Partition anchor: `{info['anchor']}`. The context was produced by deterministic rules (see `docs/bounded-context-method.md`).

## COBOL programs covered
| Program | Type | Transaction | Source | Declared function |
|---|---|---|---|---|
{progs_tbl}

## Dependencies on the shared core
- Maven artifact `carddemo-{kernel}` (`contexts/{kernel}`), see issue `{kernel}/01`.
- Shared-kernel copybooks used here: {cb_}.
- Cross-context data consumed:
{cons}

## Minimal contract
{pubs}

## Evidence
Partition rule per program (full evidence with `file:line` in `analysis/partition-report.md`):
{ass}

## Backlog
See [`ROADMAP.md`](ROADMAP.md) and the `issues/` folder ({len(mine)} issues). Issues are published on GitHub by `scripts/publish.sh`.

## Build
```bash
cd contexts/{c}
mvn -q verify
```
"""
        shutil.copy(os.path.join(ctxyaml_dir, c, "context.yaml"), os.path.join(base, "context.yaml"))
        write(os.path.join(base, "README.md"), readme)
        rm = "\n".join(f"{n}. `{i['key']}` - {i['title']} - depends on: {', '.join(i['deps']) or 'none'} - file: [{os.path.basename(i['file'])}](issues/{os.path.basename(i['file'])})" for n, i in enumerate(mine, 1))
        write(os.path.join(base, "ROADMAP.md"), f"# Roadmap of `{c}`\n\nRecommended execution order (dependencies from other contexts are listed in each issue):\n\n{rm}\n")
    rows = "\n".join(f"| [`{c}`]({c}/README.md) | {len(ctxs[c]['programs'])} | {', '.join('`'+e+'`' for e in ctxs[c]['owned_entities']) or '-'} | {sum(1 for i in issues if i['ctx']==c)} |" for c in ctx_order)
    write(os.path.join(out, "contexts", "README.md"), f"# Bounded contexts\n\nOne Maven module per bounded context (Java 21, Spring Boot {BOOT}); `{kernel}` is the shared core.\n\n| Context | COBOL programs | Owned entities | Issues |\n|---|---|---|---|\n{rows}\n")
    lines = ["# ROADMAP (all contexts)", "", "Recommended execution order (topological: every issue appears after all its dependencies). An issue can start when all its dependencies are `done`. Issues of the same wave and different contexts can run in parallel (never two `in-progress` issues on the same table or contract: see the `locked:*` labels).", "",
             "## Rule: execution compliance", "",
             "Every issue is verified by its characterization test, run as `acceptance/run-all.sh --issue <id>` (see `acceptance/README.md`, section *Execution compliance*). The oracle is a **golden recorded from the legacy COBOL** (GnuCOBOL for batch): the Java system must reproduce, for the same inputs, (a) the program output, (b) the resulting state of the data entities and (c) the MQ messages put on the queues. Where a golden cannot be generated (write-batch programs without a verified run, CICS screens, MQ programs) the issue is labelled `pending-golden` or `blocked`: no golden is ever invented. An issue is `done` only when its acceptance command exits 0.", ""]
    cur = None
    for i in issues:
        if ph(i) != cur:
            cur = ph(i); lines += ["", f"## {PHASE_NAME[cur]}", "", "| # | Key | Context | Title | Depends on |", "|---|---|---|---|---|"]
        lines.append(f"| {i['order']} | `{i['key']}` | `{i['ctx']}` | {i['title']} | {', '.join(i['deps']) or '-'} |")
    write(os.path.join(out, "ROADMAP.md"), "\n".join(lines) + "\n")
    idx = [dict(order=i["order"], key=i["key"], ctx=i["ctx"], phase=ph(i), kind=i["kind"], title=i["title"], labels=i["labels"], deps=i["deps"], file=i["file"]) for i in issues]
    write(os.path.join(out, "issues-index.json"), json.dumps(idx, indent=1) + "\n")
    print(f"generated {len(issues)} issues in {len(ctx_order)} contexts")
    for c in ctx_order: print(" ", c, sum(1 for i in issues if i["ctx"] == c))

def refresh_acceptance(out):
    """Rebuild acceptance/manifest.json and acceptance/issue-links.json from the new issues-index.json (drift guard of run-all.sh).
    Returns True when issue-links.json changed (the issue bodies embed its snippets, so the backlog must be generated again)."""
    import hashlib, subprocess
    tool = os.path.join(out, "acceptance", "tools", "build_manifest.py")
    if not os.path.exists(tool): return False
    lp = os.path.join(out, "acceptance", "issue-links.json")
    h = lambda: hashlib.sha256(open(lp, "rb").read()).hexdigest() if os.path.exists(lp) else ""
    before = h()
    subprocess.run([sys.executable, tool], cwd=out, check=True)
    return h() != before

if __name__ == "__main__":
    D, P, T, issues, by_key, ctxs, ctx_order, a, G = main()
    emit(D, P, T, issues, by_key, ctxs, ctx_order, a, G)
    if refresh_acceptance(a.out):
        D, P, T, issues, by_key, ctxs, ctx_order, a, G = main()
        emit(D, P, T, issues, by_key, ctxs, ctx_order, a, G)
        refresh_acceptance(a.out)
