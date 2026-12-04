#!/usr/bin/env python
"""One snippet_search call, compact print. Usage: q.py TAG "query" [paper_ids] [limit]"""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import asta
tag, query = sys.argv[1], sys.argv[2]
pids = sys.argv[3] if len(sys.argv) > 3 else ""
lim = int(sys.argv[4]) if len(sys.argv) > 4 else 10
res = asta.snippet_search(query, tag, pids, lim)
for r in res:
    print(f"## {r['corpus_id']} | {(r['title'] or '')[:90]} | {r['kind']} | {r['section']}")
    print("   ", r["text"][:700].replace("\n", " "))
