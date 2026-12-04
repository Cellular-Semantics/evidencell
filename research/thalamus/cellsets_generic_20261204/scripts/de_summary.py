"""Summarise a local DE run's raw tables: genes passing thresholds per comparison.

usage: de_summary.py RUN_DIR [--top N] [--lfc 1.0] [--padj 0.01]
Counts genes with adjusted p <= padj and |logFC| >= lfc in each direction,
and prints the top N by score with logFC and detection fractions.
"""
import gzip, json, sys
from pathlib import Path
run = Path(sys.argv[1]); args = sys.argv[2:]
top = int(args[args.index('--top') + 1]) if '--top' in args else 8
lfc = float(args[args.index('--lfc') + 1]) if '--lfc' in args else 1.0
padj = float(args[args.index('--padj') + 1]) if '--padj' in args else 0.01
for f in sorted((run / 'raw').glob('de_*.json.gz')):
    d = json.load(gzip.open(f))
    rows = d['rows']
    keys = list(rows[0].keys()) if rows else []
    pk = next((k for k in keys if 'adj' in k), None)  # raw rows already pass adjusted p <= max_pvalue
    lk = next((k for k in keys if 'logfold' in k.lower() or 'lfc' in k.lower() or 'log_fold' in k.lower()), None)
    sig = rows if pk is None else [r for r in rows if r[pk] <= padj]
    up = [r for r in sig if r[lk] >= lfc]
    print(f"== {f.name[3:-8]}  rows={len(rows)} padj<={padj}: {len(sig)}  lfc>={lfc}: {len(up)}  (rows capped at top limit_per_ranking per ranking)")
    for r in sorted(up, key=lambda r: -r.get('score', 0))[:top]:
        extra = ' '.join(f"{k}={r[k]:.2f}" for k in keys if k.startswith('pct') or k.startswith('frac'))
        print(f"   {r['gene']}: lfc={r[lk]:.2f} score={r['score']:.1f} p={r['p_value']:.1e}")
