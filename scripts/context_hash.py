#!/usr/bin/env python3
"""Print the sha256 of a bounded context definition: python3 scripts/context_hash.py <context> [analysis-dir]"""
import hashlib, json, sys, os
c = sys.argv[1]; ad = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(__file__), "..", "analysis")
P = json.load(open(os.path.join(ad, "partition.json")))
info = P["contexts"][c]
obj = {"name": c, "anchor": info["anchor"], "owned_entities": info["owned_entities"],
       "programs": {p: P["assignment"].get(p, {}).get("rule") for p in info["programs"]},
       "contract": P["contracts"].get(c, {"publishes": [], "consumes": []})}
print(hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()).hexdigest())
