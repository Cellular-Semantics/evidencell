"""Top MERFISH nuclei (thalamus-level anatomy rows) for WMBv1 nodes, by number.
Usage: uv run python -I wmb_anat.py CLUS 2648 2649 ... | SUPT 0654 ...
"""
import sqlite3, sys
con = sqlite3.connect("kb/taxonomy/CCN20230722/CCN20230722.db")
kind, ids = sys.argv[1], sys.argv[2:]
for i in ids:
    nid = f"CS20230722_{kind}_{i}"
    lab = con.execute("select label from nodes where node_id=?", (nid,)).fetchone()
    rows = con.execute(
        "select anat_label, max(cell_ratio) r, max(cell_count) from anat where node_id=? "
        "and anat_label not in ('Thalamus','Brain stem','Interbrain','Cerebrum','Hypothalamus','Midbrain','Hindbrain') "
        "group by anat_label order by r desc limit 6", (nid,)).fetchall()
    print(f"{i} {lab[0] if lab else '?'}: " + "; ".join(f"{a} {r:.2f} ({c})" for a, r, c in rows))
