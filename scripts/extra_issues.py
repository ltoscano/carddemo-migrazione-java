"""Additional issue families: per-program golden fixtures, JCL jobs, staging datasets, golden screens, Angular UI parity.

Called from build_backlog.main() with the local namespace. Everything is derived from the analysis outputs and the
upstream clone; no content is invented: where an oracle cannot be produced the issue says so and carries the label
`pending-golden` (batch) or `blocked` (CICS screens)."""
import csv, glob, json, os, re
from collections import defaultdict

# programs whose COBOL golden was recorded and reproduced (same sha256 over two runs) in the method work (docs/bounded-context-method.md §6.0, §8.1)
GOLDEN_VERIFIED = {"CBACT02C": "READCARD", "CBTRN02C": "POSTTRAN", "CBACT04C": "INTCALC"}
# golden already stored in a skeleton under _skel (retroactive)
GOLDEN_STORED = {"CBACT02C"}

def src_lines(upstream, path):
    f = os.path.join(upstream, path) if upstream else None
    return open(f, encoding="utf-8", errors="ignore").read().split("\n") if f and os.path.exists(f) else []

def aid_keys(upstream, path):
    res = {}
    for n, l in enumerate(src_lines(upstream, path), 1):
        if l[6:7] == "*": continue
        for m in re.finditer(r"\b(DFHENTER|DFHCLEAR|DFHPF\d+|DFHPA\d|CCARD-AID-[A-Z0-9]+)\b", l):
            res.setdefault(m.group(1), []).append(n)
    return res

def edit_paragraphs(upstream, path):
    res = []
    for n, l in enumerate(src_lines(upstream, path), 1):
        m = re.match(r"^ {7}([0-9A-Z]+-[A-Z0-9-]*(?:EDIT|VALID|CHECK)[A-Z0-9-]*)\.\s*$", l)
        if m and not m.group(1).endswith("-EXIT"): res.append((m.group(1), n))
    return res

def run(env):
    g = env.__getitem__
    add, COMMON, issues, by_key = g("add"), g("COMMON"), g("issues"), g("by_key")
    P, D, T, a = g("P"), g("D"), g("T"), g("a")
    progs, ctxs, ctx_order, kernel = g("progs"), g("ctxs"), g("ctx_order"), g("kernel")
    prog_key, golden_key, schema_key = g("prog_key"), g("golden_key"), g("schema_key")
    prog_kind, up, slug, pkg = g("prog_kind"), g("up"), g("slug"), g("pkg")
    jobs_of, trans_of, prog2ctx, nd_rows = g("jobs_of"), g("trans_of"), g("prog2ctx"), g("nd_rows")
    up_ = a.upstream
    skel = {c for c in ("cards", "messaging") if os.path.isdir(os.path.join(a.out, "_skel", c))}
    # goldens recorded by the acceptance apparatus (acceptance/golden/<PROGRAM>/manifest.json)
    acc_gold = {}
    for m in sorted(glob.glob(os.path.join(a.out, "acceptance", "golden", "*", "manifest.json"))):
        gm = json.load(open(m, encoding="utf-8"))
        if gm.get("program") and gm.get("kind") != "golden-mq": acc_gold[gm["program"]] = gm
    new = []
    def first_key(ctx):  # bootstrap/lib key
        return f"{ctx}/01"

    # ---------- per-program golden fixtures (batch) ----------
    gold_prog = {}
    for c in ctx_order:
        for p in ctxs[c]["programs"]:
            if prog_kind(p) != "batch" or p == "CSUTLDTC": continue
            d = progs[p]
            jobs = jobs_of.get(p, [])
            files = []
            for s in d.get("selects", []):
                files.append(f"`{s.get('ddname')}` ({s.get('access')}, file `{s.get('file')}`)")
            w = [e for e in P["entity_writers"] if p in P["entity_writers"][e]]
            ndr = nd_rows(p)
            verified = p in GOLDEN_VERIFIED
            stored = (p in GOLDEN_STORED and c in skel) or p in acc_gold
            accg = acc_gold.get(p)
            if p == "COBSWAIT":
                status, why = "blocked", "the program calls the assembler routine `MVSWAIT` (`app/asm/MVSWAIT.asm`), which GnuCOBOL cannot execute; the only observable behaviour is the elapsed wait, to be asserted with an injected clock. No fabricated golden."
            elif accg:
                status, why = "done", f"golden recorded with {accg.get('cobc', 'GnuCOBOL')} and stored in `acceptance/golden/{p}/` (inputs, `expected/`, `manifest.json` with SHA-256, `golden_version` {accg.get('golden_version', '')[:12]}...; indexed by `acceptance/golden/GOLDEN.sha256`). Retroactive: the issue is closed on publish together with `acceptance/`." + (" The `cards` skeleton also carries a copy under `golden/CBACT02C/`." if p in GOLDEN_STORED and c in skel else "")
            elif stored:
                status, why = "done", "golden recorded with GnuCOBOL 3.2.0 and committed in the `cards` skeleton (`golden/CBACT02C/`, sha256 of `expected.stdout` in its `manifest.json`)."
            elif verified:
                status, why = "todo", f"the COBOL was compiled and run with GnuCOBOL 3.2.0 in the method work (job `{GOLDEN_VERIFIED[p]}`); the result was identical over two runs (`docs/bounded-context-method.md` §6.0). The fixture files are not stored in this repository yet: record them with the command below."
            elif not jobs:
                status, why = "pending-golden", "the program is in no JCL, proc or scheduler (open point P6): it is not executed by the upstream repository, so no job-level input exists; it has not been run with GnuCOBOL."
            else:
                status, why = "pending-golden", "the program has not been executed with GnuCOBOL in the analysis (`docs/bounded-context-method.md` §6.0 lists it as *not run*); the loader for its input datasets and any `CEE3ABD`/vendor stubs must be written first."
            labels = [("done" if status == "done" else status), f"ctx:{c}", "kind:golden"] + (["close-on-publish"] if status == "done" else [])
            ins = "\n".join(f"  - {f}" for f in files) or "- none declared"
            ndtxt = "\n".join(f"- `{cat}` at {up(d['path'], int(ln))}: `{txt[:90]}`" for cat, ln, txt in ndr[:12]) or "- none detected by `analysis/nondeterminism.raw.tsv`"
            jtxt = ", ".join(f"{up(pth)} (`{j}/{st}`)" for j, st, pth in jobs) or "none (not executed by any JCL)"
            if accg:
                steps_block = (f"The golden already exists in `acceptance/golden/{p}/`. Do not regenerate it (see `acceptance/README.md`).\n"
                               f"1. Verify the recorded fixture: `sha256sum -c` on the `{p}` lines of `acceptance/golden/GOLDEN.sha256` (the harness does it before every run).\n"
                               f"2. Regeneration is allowed only through a dedicated golden-change issue: `acceptance/tools/golden/gen-golden.sh --program {p}` (two runs must be byte-identical).")
                crit_block = (f"- [ ] the acceptance command of this issue (section *Acceptance* below) does not report golden drift (`GOLDEN.sha256` verified).\n"
                              f"- [ ] `acceptance/golden/{p}/manifest.json` lists the non-deterministic fields masked (`stdout_masks`).")
            else:
                steps_block = (f"1. Configure `{p}` under `golden:` in `tools/legacy-analysis/configs/carddemo.yaml` (loader for each input file, `cobc -x -I app/cpy`, `DD_<NAME>` environment) or use `tools/bc-method/tools/gen_golden.sh`.\n"
                               f"2. Run `python3 -m legacyscan golden --repo upstream --config tools/legacy-analysis/configs/carddemo.yaml --out contexts/{c}/src/test/resources/golden` twice; the two outputs must be identical.\n"
                               f"3. Commit `golden/{p}/` (inputs, `expected.stdout`, expected dataset dumps, `manifest.json` with SHA-256) and add it to `MANIFEST.sha256`.\n"
                               f"4. If the program cannot be run, keep this issue `{status if status != 'done' else 'pending-golden'}` and write the reason in `golden/{p}/README.md`; never create a hand-written expected output.")
                crit_block = (f"- [ ] `sha256sum -c contexts/{c}/src/test/resources/golden/MANIFEST.sha256` passes and lists `{p}`.\n"
                              "- [ ] Two consecutive generation runs give byte-identical fixtures (`diff -r`).\n"
                              "- [ ] Non-deterministic fields are listed in `manifest.json` with offset/length masks.")
            body = f"""## Objective
Record, **once**, the legacy output of the batch program **`{p}`** as a golden fixture (stdout, return code, resulting dataset state, masked non-deterministic fields) so that the Java port is verified by execution compliance.

## Context
- Program: {up(d['path'])} ({d.get('loc')} lines), context `{c}`; JCL steps that run it: {jtxt}.
- Files read/written (SELECT/DD):
{ins}
- Entities written: {', '.join('`'+e+'`' for e in w) or 'none'}.
- Golden status: **`{status}`** - {why}

### Non-deterministic parts (mask and assert separately)
{ndtxt}

## Suggested steps
{steps_block}

## Acceptance criteria
{crit_block}
{COMMON}"""
            deps = [first_key(c) if c != kernel else None, golden_key.get(c)]
            deps += [schema_key.get(e) for e in w]
            gk = add(c, 1, "golden", f"Golden fixture for batch program `{p}` ({status})", labels, deps, body.replace("{ctx}", c), prog=p)
            gold_prog[p] = gk
            by_key[gk]["status"] = status
            if p in prog_key:
                by_key[prog_key[p]]["deps"].append(gk)
    # ---------- golden screens (blocked) per context with online programs ----------
    gscreen = {}
    for c in ctx_order:
        on = [p for p in ctxs[c]["programs"] if prog_kind(p) == "online" and not progs[p].get("mq")]
        if not on: continue
        maps = sorted({m for m in D["bms_maps"] if (m + "C") in on})
        body = f"""## Objective
Capture, when a CICS runtime becomes available, the legacy 3270 screens (BMS output per map) for the online transactions of `{c}` and store them as golden screens; until then this issue documents the gap.

## Context
- Online programs: {', '.join('`'+p+'`' for p in on)}; BMS maps: {', '.join('`'+m+'`' for m in maps) or 'see programs'}.
- GnuCOBOL does not run `EXEC CICS` (method document §6.0/§6.5). Candidate runtimes: QWICS, OpenKicks, Rocket/Micro Focus Enterprise Server, UniKix, AWS Mainframe Modernization; none was tried with CardDemo. Acceptance criterion for the first attempt: transaction `CC00` (login) produces map `COSGN0A` with its 11 fields and an empty error message for a valid user.
- Status: **`blocked`** - no executable oracle exists. Do **not** write expected screens by hand. The UI-parity issues of this context use the static oracle (BMS definitions) until this issue is unblocked.

## Suggested steps
1. Decide the CICS runtime (open decision) and install it outside CI.
2. Record, per transaction, the sequences of (transid, AID key, input fields) and the resulting screens as JSON (`golden-screens/<MAP>/<scenario>.json`, same field names as `analysis/bms_fields.tsv`).
3. Commit with SHA-256 manifest; mask the date/time header fields (`CURDATE`, `CURTIME`) with an anchored regex.

## Acceptance criteria
- [ ] For each map in the list above there is at least one recorded scenario per PF key listed in the corresponding UI issue.
- [ ] `sha256sum -c` over the screen fixtures passes; the replay of the recording on the same runtime gives identical screens.
{COMMON}"""
        gscreen[c] = add(c, 1, "golden", f"Golden screens for `{c}` (CICS capture, blocked)", ["blocked", f"ctx:{c}", "kind:golden"], [first_key(c)], body.replace("{ctx}", c))
        by_key[gscreen[c]]["status"] = "blocked"

    # ---------- golden MQ messages (messaging) ----------
    if "messaging" in ctxs:
        mqp = [p for p in ctxs["messaging"]["programs"]]
        body = f"""## Objective
Record the legacy request/reply and error messages of the MQ programs {', '.join('`'+p+'`' for p in mqp)} as golden fixtures (message bodies, queue names, MQMD fields, syncpoint behaviour), to be compared byte for byte with the Java messaging context.

## Context
- The programs are MQ-triggered CICS programs: GnuCOBOL has neither CICS nor the IBM MQ API, and the `CMQ*` copybooks are not in the upstream repository (`docs/inconsistencies.md`, INC-MQ-13).
- **Partial coverage.** `COACCT01` has a golden recorded by the acceptance apparatus with the CICS calls and the MQ API replaced by recording stubs: `acceptance/golden/COACCT01/` (5 request cases, expected `events.txt`, `journal.txt` and reply payloads; the input queue name is a stand-in, decision D3; message ids are generated by the stub). It is *stubbed*, not a capture from a real MQ run. `CODATE01` has no recorded golden yet.
- Status: **`pending-golden`** (stays open until the `CODATE01` golden exists and the stub-based nature of the `COACCT01` golden is accepted or replaced by a real capture). Static oracle for the rest: queue names (`CARD.DEMO.REPLY.DATE`, `CARD.DEMO.REPLY.ACCT`, `CARD.DEMO.ERROR`), message layouts and texts from the COBOL (`docs/mq-analysis.md`); the skeleton in `contexts/messaging` has a `ContractTest` for the contract.
- Required reading: `docs/mq-analysis.md`; `docs/inconsistencies.md` INC-MQ-02, INC-MQ-03, INC-MQ-04 (legacy transactional defects not to be replicated silently).

## Suggested steps
1. Record the `CODATE01` golden with the same stub technique (`acceptance/tools/golden/gen-golden.sh`, see `acceptance/README.md`, section *MQ golden*), or obtain a request/reply capture from a real run for the date request.
2. Store each pair as `golden-mq/<case>.json` (queue, MQMD correlation id handling, body bytes) with SHA-256 manifest.
3. Never write expected messages by hand: if no capture exists the issue stays `pending-golden`.

## Acceptance criteria
- [ ] For every request shape accepted by `COACCT01` (`WS-FUNC = 'INQA'`, `WS-KEY > 0`) and by `CODATE01`, a recorded reply exists and the Java reply equals it byte for byte (masked date/time).
- [ ] `sha256sum -c` over the fixtures passes.
{COMMON}"""
        mk = add("messaging", 1, "golden", "Golden MQ messages for `messaging` (pending-golden)", ["pending-golden", "ctx:messaging", "kind:golden"], [first_key("messaging")], body.replace("{ctx}", "messaging"))
        by_key[mk]["status"] = "pending-golden"
        gscreen["messaging-mq"] = mk
    # ---------- staging dataset TRXFL ----------
    if "accounts" in ctxs and "TRXFL" in P.get("vsam_entities", {}):
        body = f"""## Objective
Model the intermediate dataset **`TRXFL`** (`AWS.M2.CARDDEMO.TRXFL.VSAM.KSDS`, KSDS key 32 bytes, record 350 bytes) used by the statement job `CREASTMT` (read by `CBSTM03B` through DD `TRNXFILE`) as a staging table of the `accounts` context.

## Context
- `TRXFL` has no owner in the partition (`analysis/partition.json` -> `vsam_entities.TRXFL`; `entity_owner` has no entry): it is a work file produced by `CREASTMT` STEP010 (SORT of `TRANSACT`) and loaded by STEP020 (IDCAMS REPRO) - see {up('app/jcl/CREASTMT.JCL')}.
- Record layout: same 350-byte layout as `TRANSACT` (`CVTRA05Y`) sorted by card number/transaction id; the key is defined by `DEFINE CLUSTER ... KEYS(32 0)`.
- Cross-context read of `TRANSACT` is a DATA-R edge to `transactions` (rule R14).

## Suggested steps
1. Flyway migration creating the staging table `trxfl` (same columns as `transact`, primary key = the 32-byte key) and a truncate-and-load step used by the statement job.
2. Document that it is transient: the table is refilled by every statement run.

## Acceptance criteria
- [ ] `cd contexts/accounts && mvn -q -Dtest='*TrxflSchemaTest' test` is green (PK of 32 characters asserted in `information_schema`).
- [ ] After the load step the row count equals the number of `TRANSACT` rows (same fixture).
{COMMON}"""
        tk = add("accounts", 1, "schema", "Staging dataset `TRXFL` for the statement job: table and load step", ["todo", "ctx:accounts", "kind:schema"], [first_key("accounts"), schema_key.get("TRANSACT")], body.replace("{ctx}", "accounts"))
        schema_key["TRXFL"] = tk

    # ---------- JCL jobs ----------
    ent_ds = {}
    for e, lst in P["vsam_entities"].items():
        for s in lst:
            m = re.search(r"(AWS\.M2\.CARDDEMO\.[A-Z0-9.]+)", s)
            if m: ent_ds[m.group(1).split(".VSAM")[0]] = e
    sched = D.get("scheduler_jobs", {})
    job_issue = {}
    for jname, jv in sorted(D["jcl"].items()):
        if jv.get("module") != "base": continue
        steps = jv["steps"]
        pgms = [s["pgm"] for s in steps if s.get("pgm") in prog2ctx]
        ctx = prog2ctx[pgms[0]] if pgms else None
        ents = []
        for s in steps:
            for dd in s.get("dds", []):
                n = dd.get("dsn") or ""
                for k, e in ent_ds.items():
                    if n.startswith(k) and e not in ents: ents.append(e)
        for dfn in jv.get("idcams_defs", []):
            for k, e in ent_ds.items():
                if (dfn.get("name") or "").startswith(k) and e not in ents: ents.append(e)
        if not ctx and ents:
            own = [P["entity_owner"].get(e) for e in ents if P["entity_owner"].get(e)]
            ctx = g("anchor2ctx").get(own[0], own[0]) if own else None
        if not ctx: ctx = kernel or ctx_order[0]
        step_rows = "\n".join(f"| `{s['step']}` | `{s.get('pgm') or s.get('proc') or '?'}` | {s.get('parm') or ''} | " + ", ".join(f"`{x['dd']}`→`{x['dsn']}`" for x in s.get('dds', []) if x['dsn'] not in ('SYSOUT', '*inline*'))[:230] + " |" for s in steps)
        sc = sched.get(jname.replace("(proc)", ""))
        sctxt = (f"Scheduler (Control-M / CA7): folder `{sc['folder']}`, waits for {', '.join('`'+x+'`' for x in sc['in']) or 'nothing'}, signals {', '.join('`'+x+'`' for x in sc['out']) or 'nothing'}." if sc else "Not present in the Control-M / CA7 definitions of the repository.")
        writes_prog = [p for p in pgms if any(p in P["entity_writers"].get(e, []) for e in P["entity_writers"])]
        dependency = [prog_key.get(p) for p in pgms] + [schema_key.get(e) for e in ents if e in schema_key] + [first_key(ctx) if ctx != kernel else None]
        gk = [gold_prog.get(p) for p in pgms if gold_prog.get(p)]
        pend = any(by_key[x].get("status") in ("pending-golden", "blocked") for x in gk)
        label = "pending-golden" if (pend and writes_prog) else "todo"
        body = f"""## Objective
Reproduce the JCL job **`{jname}`** ({jv['path']}) in the `{ctx}` context as a Spring Batch job (one step per `EXEC`), keeping the DD-to-dataset mapping, the order of the steps and the return-code behaviour.

## Context
- JCL: {up(jv['path'])}. Programs executed: {', '.join('`'+p+'`' for p in pgms) or 'none (utility steps only: IDCAMS/SORT/IEFBR14/FTP...)'}. Entities touched through DDs: {', '.join('`'+e+'`' for e in ents) or 'none'}.
- {sctxt}

| Step | Program / proc | PARM | DDs (dataset) |
|---|---|---|---|
{step_rows}

- Utility steps (IDCAMS DEFINE/REPRO, SORT, IEFBR14) have no COBOL oracle: they map to Flyway/SQL operations or a Spring Batch tasklet; keep the dataset names as logical repository names (see `docs/inconsistencies.md`, INC-NAM-05 for DD aliases).

## Suggested steps
1. One Spring Batch `Job` named `{slug(jname)}Job` with a `Step` per JCL step, in the same order; `PARM` becomes a job parameter.
2. Map each DD to a repository/table or a file resource through configuration, never hardcoded paths.
3. Translate the return codes (`COND` / abend) into the job exit status.

## Acceptance criteria
- [ ] `cd contexts/{ctx} && mvn -q -Dtest='*{re.sub('[^A-Za-z0-9]','',jname.title())}JobTest' test` is green.
- [ ] The job runs the steps in the JCL order (asserted from the step execution names).
- [ ] Output datasets/tables equal the golden of the programs executed (golden issues in the dependencies); utility-only jobs: row counts equal the input fixture line counts.
{COMMON}"""
        k = add(ctx, 2, "job", f"JCL job `{jname}` as a Spring Batch job", [label, f"ctx:{ctx}", "kind:job"], dependency + gk[:1], body.replace("{ctx}", ctx))
        job_issue[jname] = k
        by_key[k]["status"] = label

    # ---------- Angular UI ----------
    nav = "navigation" if "navigation" in ctxs else ctx_order[0]
    shell_body = f"""## Objective
Create the Angular application (`ui/`) that replaces the 3270/BMS front end: workspace, routing, session (COMMAREA) store, PF-key service and the shared screen components used by every screen-parity issue.

## Context
- Decision record: `docs/decisions/ADR-0001-ui-angular.md` (UI: Angular). The Java REST services of each context are the back end (issues of kind `program`).
- Session: `CARDDEMO-COMMAREA` from `COCOM01Y` (kernel session model) travels with every call; the UI keeps it in a store and sends it on each request (pseudo-conversational model, `CDEMO-PGM-ENTER`/`REENTER`).
- PF keys: the keys used by the programs are `ENTER`, `PF3` (exit/back), `PF4`, `PF5`, `PF7` (page up), `PF8` (page down), `PF12` (cancel) as recorded per screen in the UI issues; `CSSTRPFY` maps AID bytes to flags.
- Folder ownership (rule A1): `ui/src/app/<context>/` per context; shared code only under `ui/src/app/shared/` (changed only by this issue or a `contract-change`).

## Suggested steps
1. `ng new ui --standalone --routing --style=scss` (current Angular LTS; pin versions in `package.json`), strict TypeScript.
2. `SessionStore` (signals) holding the COMMAREA; `PfKeyService` mapping keyboard F-keys/ENTER/Escape and on-screen buttons to AID names; `ScreenFormComponent` rendering a field list (name, row/col, length, protected/unprotected, numeric) from a typed `ScreenDefinition`.
3. HTTP interceptor adding the session and mapping REST validation errors to the screen error line.

## Acceptance criteria
- [ ] `cd ui && npm ci && npm test -- --watch=false && npm run build` is green.
- [ ] `PfKeyService` unit test: every AID name used in the UI issues of all contexts is mapped.
- [ ] `ScreenFormComponent` test: a `ScreenDefinition` field of length N rejects input longer than N and renders protected fields read-only.
{COMMON}"""
    shell_key = add(nav, 2, "ui", "Angular shell: workspace, routing, session store and PF-key service", ["todo", f"ctx:{nav}", "kind:ui"], [first_key(nav), f"{kernel}/01" if kernel else None], shell_body.replace("{ctx}", nav))
    rows_by_map = defaultdict(list)
    bms = os.path.join(a.analysis, "bms_fields.tsv")
    if os.path.exists(bms):
        for r in csv.DictReader(open(bms, encoding="utf-8"), delimiter="\t"): rows_by_map[r["map"]].append(r)
    ui_keys = {}
    ui_screen_todo = []
    for m in sorted(D["bms_maps"]):
        pr = m + "C"
        if pr not in progs or prog2ctx.get(pr) is None: continue
        c = prog2ctx[pr]
        d = progs[pr]; trs = trans_of.get(pr, [])
        flds = rows_by_map.get(m, [])
        ftab = "\n".join(f"| `{r['field']}` | {r['row']} | {r['col']} | {r['length']} | {r['attrb']} | {r['mode']} | {r['in_symbolic_map']} |" for r in flds)
        aids = aid_keys(up_, d["path"]); par = edit_paragraphs(up_, d["path"])
        aidtxt = "\n".join(f"- `{k}` at {up(d['path'], v[0])}" + (f" (+{len(v)-1} more)" if len(v) > 1 else "") for k, v in sorted(aids.items())) or "- none found by static scan (keys come through `CSSTRPFY`; check the program)"
        ptxt = "\n".join(f"- `{n}` at {up(d['path'], ln)}" for n, ln in par) or "- no EDIT/VALID/CHECK paragraph; validations (if any) are inline in the program"
        body = f"""## Objective
Give the Angular screen of **`{m}`** (transaction {', '.join('`'+t+'`' for t in trs) or '-'}, program `{pr}`) the **behaviour** of the legacy screen: bind it to the REST back end (the `{pr}` port, issue {{{{dep:{prog_key.get(pr)}}}}}) so that messages, validations, PF keys and navigation are those of the COBOL program. The screen itself (fields and layout) is a separate issue that does not wait for this one: see "Split" below.

## Context
- BMS definition: {up('app/bms/'+m+'.bms')}; symbolic map: {up('app/cpy-bms/'+m+'.CPY')}; program {up(d['path'])}.
- **Split (screen / behaviour).** The appearance of a screen is fully defined by its BMS map; its behaviour lives in the COBOL program. The two are separate issues: the *screen* issue (fields, positions, lengths, protection; oracle = the BMS map, executable today) and this *behaviour* issue.
- Behaviour parity means: every validation message of the COBOL program is produced for the same input; every PF key listed below has the same effect; the same fields are filled, the cursor and the next screen are the same.
- Oracle: **missing**. Behaviour needs the legacy screens recorded case by case, which requires running the CICS program (see {{{{dep:{gscreen.get(c)}}}}}); until then this issue carries `pending-golden` and its acceptance test reports `BLOCKED`. Tests written from the COBOL text alone are useful but are not an oracle: nobody checks that they describe what the program does.

### BMS fields ({len(flds)})
| Field | Row | Col | Length | Attributes | Mode | In symbolic map |
|---|---|---|---|---|---|---|
{ftab}

### PF/AID keys referenced by the program
{aidtxt}

### Validation paragraphs (behaviour to reproduce)
{ptxt}

## Suggested steps
1. Start from the screen delivered by the screen issue (`ui/src/app/{pkg(c)}/{slug(m)}/`); do not change its field definition here.
2. Bind each action key to the REST call of the back-end issue; show the program messages on the error line exactly as in the COBOL (`WS-MESSAGE`).
3. Add one test per recorded legacy case (input, key pressed -> fields, message, next screen) once the screen goldens exist.

## Acceptance criteria
- [ ] `cd ui && npm test -- --watch=false --include='src/app/{pkg(c)}/{slug(m)}/**'` is green.
- [ ] Each PF key above is bound to the same action as in the COBOL (test per key).
- [ ] Validation messages: one test per EDIT/VALID/CHECK paragraph above with the message text taken from the COBOL source.
{COMMON}"""
        deps = [prog_key.get(pr), shell_key, gscreen.get(c)]
        k = add(c, 3, "ui", f"UI behaviour `{m}` / {', '.join(trs) or '-'}: messages, validations, PF keys and navigation (`{pr}`)", ["pending-golden", f"ctx:{c}", "kind:ui"], deps, body.replace("{ctx}", c), prog=pr)
        ui_keys[m] = k
        by_key[k]["status"] = "pending-golden"
        ui_screen_todo.append((m, pr, c, trs, flds, ftab, k))
    # ---------- UI screens (layout only): oracle = the BMS map, executable today ----------
    # Added after every behaviour issue so that the keys of the existing issues do not change.
    ui_screen_keys = {}
    for m, pr, c, trs, flds, ftab, beh in ui_screen_todo:
        d = progs[pr]
        sdef = f"ui/src/app/{pkg(c)}/{slug(m)}/{m}.screen.json"
        body = f"""## Objective
Build the Angular screen that replaces the 3270 screen **`{m}`** (transaction {', '.join('`'+t+'`' for t in trs) or '-'}, program `{pr}`): **the same fields as the BMS map**, in the same order, with the same lengths and the same protection. Layout only: no call to the back end, no validation, no PF-key effect (that is the behaviour issue {{{{dep:{beh}}}}}, which depends on this one).

## Context
- BMS definition: {up('app/bms/'+m+'.bms')}; symbolic map: {up('app/cpy-bms/'+m+'.CPY')}.
- **Split (screen / behaviour).** The appearance of a screen is fully defined by its BMS map, so this issue has an oracle today and does not wait for the CICS runtime, for the port of `{pr}` or for the golden screens. The behaviour (messages, validations, PF keys, navigation) lives in the COBOL program and is issue {{{{dep:{beh}}}}}.
- Oracle: **the BMS map**, as extracted in `analysis/bms_fields.tsv` ({len(flds)} named fields for this map).
- Screen definition file: `{sdef}`
- Parity means: every named BMS field exists with the same name, row, column, length, attributes and mode (`ASKIP`/`PROT` = read-only, `UNPROT` = editable, `NUM` = numeric, `DRK` = hidden input, `IC` = initial cursor). The screen is **not** a 3270 emulation (decision D5, ADR-0001): row and column give the order and grouping of the fields, not a 24x80 character grid.
- Not covered by the oracle yet: the literal labels of the map (unnamed `DFHMDF` with `INITIAL`, e.g. the captions next to the fields) are not in `analysis/bms_fields.tsv`. Copy them from the BMS source with their row/column and list them in the definition file under `labels`; they are not compared by the acceptance test (declared limit).

### BMS fields ({len(flds)})
| Field | Row | Col | Length | Attributes | Mode | In symbolic map |
|---|---|---|---|---|---|---|
{ftab}

## Suggested steps
1. Generate `{sdef}` from `analysis/bms_fields.tsv` (a script, not typed by hand). Format: `{{"map": "{m}", "fields": [{{"name": "...", "row": 1, "col": 1, "length": 1, "attrb": ["ASKIP", "NORM"], "mode": "output"}}, ...], "labels": [{{"row": 1, "col": 1, "text": "..."}}]}}`.
2. Write the component with the shared `ScreenFormComponent`; it reads the definition file and renders nothing that is not in it.
3. Add `{m}.screen.spec.ts`: the rendered form has exactly the fields of the definition, in row/column order, with `maxlength` = length, read-only for `ASKIP`/`PROT`, password input for `DRK`, initial focus on `IC`.

## Acceptance criteria
- [ ] `acceptance/run-all.sh --issue <this issue>` exits 0: `{sdef}` equals the rows of `{m}` in `analysis/bms_fields.tsv`, field by field (name, row, col, length, attributes, mode; no field missing, none added).
- [ ] `cd ui && npm test -- --watch=false --include='src/app/{pkg(c)}/{slug(m)}/**'` is green and includes the rendering test of step 3.
- [ ] The diff touches only `ui/src/app/{pkg(c)}/{slug(m)}/`.
{COMMON}"""
        ks = add(c, 3, "ui", f"UI screen `{m}` / {', '.join(trs) or '-'}: Angular screen with the fields of the BMS map (layout)", ["todo", f"ctx:{c}", "kind:ui"], [shell_key], body.replace("{ctx}", c), prog=pr)
        ui_screen_keys[m] = ks
        by_key[beh]["deps"].append(ks)
    return dict(golden_key=golden_key, gold_prog=gold_prog, gscreen=gscreen, job_issue=job_issue, ui_keys=ui_keys, ui_screen_keys=ui_screen_keys, shell_key=shell_key)
