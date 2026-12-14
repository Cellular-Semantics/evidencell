"""Atlas-side mean expression (log2 CPM, WMBv1 stats via TaxonomyDB.expression) of
marker genes on the WMBv1 targets each question involves."""
from evidencell.paths import taxonomy_db_path
from evidencell.taxonomy_db import TaxonomyDB

C = lambda *ids: [f"CS20230722_CLUS_{i}" for i in ids]
S = lambda *ids: [f"CS20230722_SUPT_{i}" for i in ids]
SETS = {
    "dLGN vs LP vs LD vs VPM/PO (clusters)": (["Pvalb", "Calb1", "Necab1", "Scnn1a", "Calb2"],
                                              C(2650, 2664, 2660, 2655, 2649, 2648, 2663)),
    "dLGN interneuron targets": (["Hcn3", "Otx2", "Sox14", "Grm5", "Gad1"], S("0872", "0837", "0840")),
    "ATN": (["Htr2a", "C1ql2", "Sox2", "Cadm1", "Tnnt1", "Calb1"], S("0641", "0642", "0662")),
    "TRN": (["Spp1", "Ecel1", "Sst", "Pvalb", "Gabra4", "Gabrd"], C(1604, 1601, 1593, 1602)),
    "PVT3/PVT4": (["Npffr1", "Insrr", "Hcrtr1", "Npsr1", "Cadps2", "Glis3", "Dlgap1", "Thsd7b"], C(2624, 2626, 2621)),
    "LGv/IGL": (["Npy", "Penk", "Sox14", "Htr1a", "Dlx5"], S("0835", "0836", "0837", "0838", "0840", "0500")),
}
db = TaxonomyDB(taxonomy_db_path("CCN20230722"))
for k, (genes, acc) in SETS.items():
    r = db.expression(genes, accessions=acc)
    print(f"== {k}" + (f"  not measured: {r.not_measured}" if r.not_measured else ""))
    print(f"  {'':10s} " + " ".join(f"{g:>7s}" for g in genes))
    for a in acc:
        v = r.for_node(a)
        print(f"  {a[11:]:10s} " + " ".join(f"{v.get(g, float('nan')):7.2f}" for g in genes))
