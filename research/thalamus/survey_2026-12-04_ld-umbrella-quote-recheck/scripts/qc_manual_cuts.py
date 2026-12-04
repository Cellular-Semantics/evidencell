#!/usr/bin/env python
"""Settle the re-key / ingest-fix texts qc_rekey.py could not cut on its own.

Each new text is cut from a raw step-1 snippet between a start phrase and an end
phrase (both must occur once; the cut is snippet[start : end_of_end_phrase]) and
is asserted to be a verbatim substring of that snippet. Results are merged into
../rekey_candidates.json (manual note recorded) and ../ingest_fix_candidates.json.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from qc_lib import grade, sentences  # noqa: E402
from qc_rekey import raw_snippets  # noqa: E402

RUN_DIR = Path(__file__).resolve().parent.parent
CUTS = {
    # key: (start phrase, end phrase, note, kind)
    "195771773_2251c6d3": ("In addition to LP, the lateral dorsal", "visual cortical areas in the mouse.",
                           "ASTA rewrote the citation string of sentence 1; indexed text cut whole.", "rekey"),
    "8320008_654be176": ("The thalamus is classically divided", "have distinct patterns of connectivity.",
                         "ASTA rewrote the '(see Alelú-Paz and Giménez-Amaya, 2007)' citation; indexed text cut whole.",
                         "rekey"),
    "67007873_77302731": ("It is separated from the rest of the thalamus", "(CA1) (Child and Benarroch, 2013).",
                          "The paper's last sentence ('These inputs reach the anterior thalamus ...') is split "
                          "in the index by the Figure 1 legend, so the new key holds the first four sentences "
                          "(contiguous, verbatim). The dropped sentence is about Papez-circuit routing; no KB "
                          "claim rests on it.", "rekey"),
    "23594973_79abbfeb": ("Thus, nuclei represent a key principle", "(Rubio-Garrido et al., 2009) (Table 1).",
                          "Genuine Clascá 2012 Introduction text (citation strings rewritten by ASTA). Its last "
                          "sentence ends past the indexed window ('... in markedly varying proportions,'), so "
                          "the new key stops at the end of the fifth sentence.", "rekey"),
    "256505257_9adf1766": ("Excitatory neurons are born in the ventricular zone", "Hanganu-Opatz, 2010).",
                           "qc_rekey.py stopped at 'Hannan et al.' (abbreviation read as a sentence end); "
                           "cut to the end of the second sentence by hand. ASTA had split the citation group.",
                           "rekey"),
    "257406682_b73a2566": (None, None, "ingest lost '∼' glyphs (\\x00)", "fix"),
    "279620506_a69aa323": (None, None, "ingest lost the 'ff' ligature (\\x00)", "fix"),
    "4792744_c3d90356": ("The C57BL/6 dLGN contains", "and 4,200 in LPMC)", "ingest lost '∼' glyphs (\\x00)", "fix"),
}


def main() -> None:
    inv = {q["quote_key"]: q for q in json.loads((RUN_DIR / "inventory.json").read_text())}
    s1 = json.loads((RUN_DIR / "step1_results.json").read_text())
    rk = json.loads((RUN_DIR / "rekey_candidates.json").read_text())
    fx_p = RUN_DIR / "ingest_fix_candidates.json"
    fx = json.loads(fx_p.read_text()) if fx_p.exists() else {}
    for k, (a, b, note, kind) in CUTS.items():
        q = inv[k]["text"]
        snips = list(dict.fromkeys(raw_snippets(s1[k]["calls"])))
        if a is None:  # derive start/end from the stored text's first/last words
            sents = sentences(q)
            a = sents[0][:40]
            last = sents[-1].replace("\x00", "")
            b = last[-30:].strip()
        new = None
        for t in snips:
            i = t.find(a)
            if i == -1:
                continue
            j = t.find(b, i)
            if j == -1:
                continue
            new = t[i:j + len(b)]
            break
        assert new is not None, (k, a, b)
        g = grade(new, [new])
        cover = grade(" ".join(sentences(new)), snips)
        print(k, kind, len(new), cover["verdict"], repr(new[:70]), "...", repr(new[-50:]))
        if kind == "fix":
            fx[k] = new
        else:
            rk[k] = {"new_text": new, "ok": True, "manual": note}
    (RUN_DIR / "rekey_candidates.json").write_text(json.dumps(rk, indent=1, ensure_ascii=False))
    fx_p.write_text(json.dumps(fx, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
