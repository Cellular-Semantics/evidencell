"""Text grading for the quote check: per-sentence match of a quote against
snippet texts. Normalisation folds case/accents/punctuation; a second, looser
form also drops in-text citations (author-year and numbered), so a quote the
report re-wrote with author-year citations still matches the paper's text."""
import difflib, re, unicodedata

CIT = re.compile(r"\((?:[^()]*?(?:et al\.?|\d{4}[a-z]?)[^()]*?)\)|\[[\d,\s\-–]+\]")


def fold(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9]+", " ", s)).strip()


def fold_nocite(s):
    return fold(CIT.sub(" ", s))


def sentences(text):
    t = text.strip().lstrip(".").strip()
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z(])", t)
    return [p for p in parts if len(fold(p)) >= 25] or [t]


def coverage(a, b):
    """Fraction of a's characters matched, in order, within b."""
    if not a:
        return 0.0
    if a in b:
        return 1.0
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    # restrict b to the best window around the longest block, for speed/precision
    m = sm.find_longest_match(0, len(a), 0, len(b))
    lo = max(0, m.b - m.a - 50); hi = min(len(b), m.b + (len(a) - m.a) + 50)
    sm = difflib.SequenceMatcher(None, a, b[lo:hi], autojunk=False)
    return sum(x.size for x in sm.get_matching_blocks()) / len(a)


def grade_sentence(sent, texts):
    a, a2 = fold(sent), fold_nocite(sent)
    best = (0.0, None, False)
    for i, t in enumerate(texts):
        b, b2 = fold(t), fold_nocite(t)
        if a in b:
            return (1.0, i, True)
        c = max(coverage(a, b), coverage(a2, b2) if a2 else 0)
        if a2 and a2 in b2:
            c = max(c, 0.999)
        if c > best[0]:
            best = (c, i, False)
    return best


def grade(text, texts):
    """Return dict(verdict, per_sentence=[...], min_cov, mean_cov)."""
    per = []
    for s in sentences(text):
        c, i, exact = grade_sentence(s, texts)
        per.append({"sentence": s, "coverage": round(c, 3), "snippet_idx": i, "exact": exact})
    covs = [p["coverage"] for p in per]
    if all(p["exact"] for p in per):
        v = "VERBATIM"
    elif min(covs) >= 0.85:
        v = "CLOSE"
    elif max(covs) >= 0.85:
        v = "PARTIAL"
    else:
        v = "NOT_FOUND"
    return {"verdict": v, "min_cov": min(covs), "mean_cov": round(sum(covs) / len(covs), 3), "per_sentence": per}
