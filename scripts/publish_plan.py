#!/usr/bin/env python3
"""Helper of publish.sh: lists the issues in execution order and renders issue bodies.

  publish_plan.py list                      -> TSV: key, file, title, labels
  publish_plan.py labels                    -> TSV: name, colour, description
  publish_plan.py retro                     -> keys of the issues to close right after creation (label close-on-publish)
  publish_plan.py stats                     -> summary: issues per context, per status, labels, largest body
  publish_plan.py body KEY MAP.json         -> issue body with {{dep:KEY}} replaced by #number and a "Blocks" section
MAP.json maps issue keys to GitHub issue numbers (missing keys render as the key itself).
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IDX = json.load(open(os.path.join(ROOT, "issues-index.json")))
BY = {i["key"]: i for i in IDX}
MARK = "<!-- carddemo-key: {} -->"

def strip_front_matter(text):
    m = re.match(r"---\n.*?\n---\n(.*)", text, re.S)
    return m.group(1) if m else text

def main():
    cmd = sys.argv[1]
    if cmd == "list":
        for i in sorted(IDX, key=lambda i: i["order"]):
            print("\t".join([i["key"], i["file"], i["title"], ",".join(i["labels"])]))
    elif cmd == "labels":
        fixed = {"todo": ("fbca04", "Status: not started"), "in-progress": ("1d76db", "Status: being implemented"), "done": ("0e8a16", "Status: all acceptance criteria pass"),
                 "pending-golden": ("d93f0b", "Golden cannot be recorded yet: no fictitious golden is allowed"), "blocked": ("b60205", "Blocked by a missing oracle or runtime"),
                 "close-on-publish": ("ededed", "Already satisfied by the tested skeleton: closed right after publication (tracked retroactively)")}
        for n, (c, d) in fixed.items(): print(f"{n}\t{c}\t{d}")
        for ctx in sorted({i["ctx"] for i in IDX}): print(f"ctx:{ctx}\t5319e7\tBounded context {ctx}")
        for k in sorted({l for i in IDX for l in i["labels"] if l.startswith("kind:")}): print(f"{k}\tc5def5\tIssue kind")
        for k in sorted({l for i in IDX for l in i["labels"] if l.startswith("locked:")}): print(f"{k}\tf9d0c4\tOnly one open issue at a time may hold this contract/table")
    elif cmd == "retro":
        for i in sorted(IDX, key=lambda i: i["order"]):
            if "close-on-publish" in i["labels"]: print(i["key"])
    elif cmd == "stats":
        import collections
        per = collections.Counter(i["ctx"] for i in IDX)
        st = collections.Counter(l for i in IDX for l in i["labels"] if l in ("todo", "done", "pending-golden", "blocked", "close-on-publish"))
        big = max(IDX, key=lambda i: os.path.getsize(os.path.join(ROOT, i["file"])))
        lab = {l for i in IDX for l in i["labels"]}
        print(json.dumps({"issues": len(IDX), "per_context": dict(per), "status": dict(st), "distinct_labels": len(lab),
                          "largest_body_bytes": os.path.getsize(os.path.join(ROOT, big["file"])), "largest_issue": big["key"]}, indent=1))
    elif cmd == "body":
        key, mp = sys.argv[2], json.load(open(sys.argv[3]))
        i = BY[key]
        text = strip_front_matter(open(os.path.join(ROOT, i["file"]), encoding="utf-8").read())
        text = re.sub(r"\{\{dep:([^}]+)\}\}", lambda m: f"#{mp[m.group(1)]}" if m.group(1) in mp else m.group(1), text)
        blocks = [k for k, v in BY.items() if key in v["deps"]]
        if blocks:
            text += "\n## Blocks (issues waiting for this one)\n" + "\n".join(f"- #{mp[b]} - {BY[b]['title']}" if b in mp else f"- {b}" for b in sorted(blocks, key=lambda k: BY[k]["order"])) + "\n"
        text += "\n" + MARK.format(key) + "\n"
        sys.stdout.write(text)

main()
