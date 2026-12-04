"""Fraction detected / mean CPM per cell set for chosen genes, from an expr run.

usage: expr_table.py EXPR_RUN_DIR GENE[,GENE...] [SET,SET,...]
Cells show "frac (mean CPM)". Genes absent from the run are reported.
"""
import sys
from pathlib import Path
import yaml
run, genes = Path(sys.argv[1]), sys.argv[2].split(',')
sets = sys.argv[3].split(',') if len(sys.argv) > 3 else None
rows = yaml.safe_load((run / 'expr_results.yaml').read_text())['rows']
tab = {}
for r in rows:
    g = r.get('symbol') or r['name_in_run']
    if g in genes or r['name_in_run'] in genes:
        tab.setdefault(g, {})[r['cell_set']] = r
order = sets or sorted({s for d in tab.values() for s in d})
print('gene'.ljust(9) + ''.join(s[:18].rjust(19) for s in order))
for g in genes:
    d = tab.get(g)
    if not d:
        print(g.ljust(9) + '  (not in run)'); continue
    cells = []
    for s in order:
        r = d.get(s)
        cells.append('-' if not r else f"{r['n_detected']/r['n_cells']:.2f} ({r['sum_expr']/r['n_cells']:.0f})")
    print(g.ljust(9) + ''.join(c.rjust(19) for c in cells))
