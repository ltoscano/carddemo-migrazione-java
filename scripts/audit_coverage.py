#!/usr/bin/env python3
"""Coverage audit of the generated backlog against analysis/partition.json and analysis/deps.json.
Usage: python3 scripts/audit_coverage.py   (from the repository root). Exit code 1 if a gap is found."""
import json, glob, re, os, sys, collections
d = json.load(open("analysis/deps.json")); P = json.load(open("analysis/partition.json"))
issues = []
for f in sorted(glob.glob("contexts/*/issues/*.md")):
    t = open(f, encoding="utf-8").read()
    fm = dict(l.split(": ", 1) for l in t.split("---")[1].strip().splitlines() if ": " in l)
    fm["_body"] = t; fm["_file"] = f; issues.append(fm)
gaps = []
def has(pred): return [i for i in issues if pred(i)]
ctx_of = {p: c for c, v in P["contexts"].items() for p in v["programs"]}
# programs
for p in P["scope_programs"]:
    c = ctx_of.get(p)
    if not has(lambda i: i["title"].startswith(f"Port `{p}`") ): gaps.append(("program", p))
# entities
for e in P["vsam_entities"]:
    if not has(lambda i: i["labels"].find("kind:schema") >= 0 and f"`{e}`" in i["title"]): gaps.append(("table", e))
# contracts
for c in P["contexts"]:
    if not has(lambda i: i["key"].startswith(c + "/") and "kind:contract" in i["labels"]): gaps.append(("contract", c))
# copybooks: named in a lib/schema/program/contract issue of the owner context
for cp, v in P["copybook_class"].items():
    if not has(lambda i: cp in i["_body"] and ("kind:lib" in i["labels"] or "kind:schema" in i["labels"] or "kind:program" in i["labels"] or "kind:batch" in i["labels"] or "kind:online" in i["labels"] or "kind:contract" in i["labels"] or "kind:mq" in i["labels"])): gaps.append(("copybook", cp))
# JCL jobs (base module)
base = [j for j, v in d["jcl"].items() if v.get("module") == "base"]
for j in base:
    if not has(lambda i: "kind:job" in i["labels"] and f"`{j}`" in i["title"]): gaps.append(("jcl", j))
# Control-M / CA7 scheduler
out_of_scope_jobs = [j for j, v in d["jcl"].items() if v.get("module") not in P.get("scope_modules", d["scope_modules"])]
for j in d["scheduler_jobs"]:
    if j in out_of_scope_jobs: continue  # optional modules (transaction-type-db2, authorization-ims-db2-mq) are out of scope
    if not has(lambda i: j in i["_body"] and "Control-M" in i["_body"]): gaps.append(("scheduler", j))
# BMS maps
for m, path in d["bms_maps"].items():
    if "/app-" in path: continue
    if not has(lambda i: "kind:ui" in i["labels"] and m in i["_body"]): gaps.append(("bms", m))
# goldens: every standalone batch program (CSUTLDTC is a called subroutine: characterized through its callers' goldens)
for p in P["scope_programs"]:
    if p == "CSUTLDTC": continue
    if not has(lambda i: "kind:golden" in i["labels"] and f"`{p}`" in i["title"]) and p in d["programs"] and not d["programs"][p].get("is_cics") and not d["programs"][p].get("mq"):
        gaps.append(("golden", p))
# per-context counts and status
cnt = collections.Counter(i["key"].split("/")[0] for i in issues)
st = collections.Counter(); 
for i in issues:
    ls = [l.strip() for l in i["labels"].split(",")]
    for s in ("done", "close-on-publish", "pending-golden", "blocked", "todo"):
        if s in ls: st[s] += 1
req = {"context hash": "Context hash", "graph nodes/edges": "## Dependency-graph nodes and edges", "cut rules": "## Cut rules applied",
       "acceptance command": "acceptance/run-all.sh --issue", "required reading": "## Required reading", "open decisions": "## Open decisions",
       "worktree": "git worktree add ../wt/", "dependencies": "## Dependencies", "locks/labels": "ctx:"}
field = {k: sum(1 for i in issues if v in i["_body"]) for k, v in req.items()}
print("issues:", len(issues)); print("per context:", dict(cnt)); print("status labels:", dict(st))
print("fields present (of %d):" % len(issues), field)
print("gaps:", gaps if gaps else "none")
sys.exit(1 if gaps else 0)
