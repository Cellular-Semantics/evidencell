"""Cross-tabulate per-cell MapMyCells assignments against metadata columns.

usage: mmc_xtab.py MMC_CSV METADATA CELL_ID_COL LEVEL ROWCOL [ROWCOL2] [--filter COL=VAL ...] [--thr 0.8]
Rows: metadata column(s); columns: WMB target at LEVEL (bootstrap >= thr, else 'low-conf').
Exploration only; stored results go through `just at-score`.
"""
import sys, pandas as pd
args = [a for a in sys.argv[1:] if not a.startswith('--')]
opts = sys.argv[1:]
thr = 0.8
filters = []
i = 0
while i < len(opts):
    if opts[i] == '--thr': thr = float(opts[i+1]); i += 2; continue
    if opts[i] == '--filter': filters.append(opts[i+1].split('=', 1)); i += 2; continue
    i += 1
args = [a for a in args if a not in {f'{k}={v}' for k, v in filters} and a != str(thr)]
mmc, meta, idcol, level, *rows = args
m = pd.read_csv(mmc, comment='#').add_prefix('mmc_').rename(columns={'mmc_cell_id': 'cell_id'})
md = pd.read_csv(meta, sep=None, engine='python', dtype=str)
md = md.set_index(idcol if idcol != 'FIRST' else md.columns[0])
m = m.set_index('cell_id').join(md, how='inner')
for k, v in filters:
    m = m[m[k].astype(str) == v]
tgt = m[f'mmc_{level}_name'].where(m[f'mmc_{level}_bootstrapping_probability'] >= thr, 'low-conf')
t = pd.crosstab([m[r] for r in rows], tgt)
t = t.loc[:, t.sum().sort_values(ascending=False).index]
pd.set_option('display.width', 250); pd.set_option('display.max_columns', 14); pd.set_option('display.max_colwidth', 22)
print(t.iloc[:, :12].to_string())
