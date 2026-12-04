#!/usr/bin/env python
"""Hand-set re-key texts where qc_rekey.py's cut was unsettled or ran into a
truncated trailing citation. Each text must be a verbatim substring of a
step-1 snippet of the same paper; asserted here. Updates ../rekey_candidates.json.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from qc_rekey import raw_snippets  # noqa: E402

RUN_DIR = Path(__file__).resolve().parent.parent
rk = json.loads((RUN_DIR / "rekey_candidates.json").read_text())
s1 = json.loads((RUN_DIR / "step1_results.json").read_text())
MANUAL = {
    "247085323_b0f2fa03": (
        "most neurons in vLGN are GABAergic and appear to represent a heterogeneous group of cell "
        "types with distinct morphologies, projections, and functions (Ciftcioglu et al., "
        "2020;Crombie and Busse, 2021;Harrington, 1997;Yuge et al., 2011).",
        "qc_rekey left it unsettled (quote opens mid-sentence); cut by hand from the Introduction snippet"),
    "247085323_76931098": (
        "ventral lateral geniculate nucleus (vLGN)",
        "fragment; the indexed text reads 'and ventral lateral geniculate nucleus (vLGN)'"),
}
TRIM = {  # cut ends inside a citation that the snippet window truncates
    "255502436_f64915a5": "across the lateral-medial axis of the nucleus",
    "4601077_b2845e93": "and the zona limitans interthalamica (ZLI)",
}
for k, (t, why) in MANUAL.items():
    assert any(t in s for s in raw_snippets(s1[k]["calls"])), k
    rk[k] = {"new_text": t, "ok": True, "manual": why}
for k, end in TRIM.items():
    t = rk[k]["new_text"]
    t = t[:t.index(end) + len(end)]
    assert any(t in s for s in raw_snippets(s1[k]["calls"])), k
    rk[k] = {"new_text": t, "ok": True,
             "manual": "trimmed before a trailing citation the snippet window cuts off"}
(RUN_DIR / "rekey_candidates.json").write_text(json.dumps(rk, indent=1, ensure_ascii=False))
print({k: v["new_text"][-60:] for k, v in rk.items()})
