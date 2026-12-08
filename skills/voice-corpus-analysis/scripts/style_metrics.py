"""Style metrics per text and per group, plus keyness (log-likelihood) per group vs the rest.
Usage: python3 -I style_metrics.py texts.json out_dir [group_field]
texts.json: list of {id, author, genre, include, text}
"""
import json, math, re, statistics as st, sys, csv
from collections import Counter

src, out = sys.argv[1], sys.argv[2]
field = sys.argv[3] if len(sys.argv) > 3 else "author"
recs = [r for r in json.load(open(src, encoding="utf-8")) if r.get("include", True)]

WORD = re.compile(r"[A-Za-z][A-Za-z'’\-]*")
HEDGES = r"\b(may|might|could|perhaps|probably|possibly|likely|unlikely|seems?|appears?|arguably|roughly|somewhat|i think|i suspect|i believe|i'd guess|in my view|maybe|suggests?|tend to|kind of|sort of)\b"
BOOSTERS = r"\b(clearly|obviously|certainly|definitely|undoubtedly|of course|always|never|really|very|extremely|absolutely|in fact|indeed|precisely|exactly)\b"
ANALOGY = r"\b(like a|like an|think of|imagine|as if|akin to|the equivalent of|is basically|metaphor)\b"
ADDRESS = r"\b(you|your|you're|yours|yourself)\b"
STOP = set("""the a an and or but of to in on for with at by from as is are was were be been being it its this that
these those there here i you we they he she them his her our your their my me us not no so if then than
which who whom what when where why how all any some can will would should could may might do does did
have has had just also more most very into out up about over such only other one two""".split())

def sents(t):
    t = re.sub(r"\n\s*[-•*]\s+", "\n", t)
    parts = re.split(r"(?<=[.!?…])[\"”’)\]]*\s+(?=[\"“‘(\[]?[A-Z0-9$])|\n{2,}|\n(?=[A-Z0-9$])", t)
    return [p.strip() for p in parts if len(WORD.findall(p)) >= 2]

def syll(w):
    w = w.lower().strip("'’-")
    g = re.findall(r"[aeiouy]+", w)
    n = len(g) - (1 if w.endswith("e") and len(g) > 1 else 0)
    return max(n, 1)

def mattr(toks, win=500):
    if len(toks) <= win: return len(set(toks)) / max(len(toks), 1)
    return st.mean(len(set(toks[i:i + win])) / win for i in range(0, len(toks) - win, 50))

def per1k(n, w): return round(1000 * n / max(w, 1), 2)

def metrics(text):
    low = text.lower().replace("’", "'")
    toks = [w.lower().replace("’", "'") for w in WORD.findall(text)]
    W = len(toks); ss = sents(text); L = [len(WORD.findall(s)) for s in ss]
    paras = [p for p in re.split(r"\n\s*\n", text) if len(WORD.findall(p)) >= 3]
    bullets = len(re.findall(r"(?m)^\s*[-•*]\s+\S", text))
    m = dict(words=W, sentences=len(ss),
        sent_len_mean=round(st.mean(L), 1), sent_len_median=st.median(L),
        sent_len_sd=round(st.pstdev(L), 1), sent_len_cv=round(st.pstdev(L) / st.mean(L), 2),
        pct_short_le8=round(100 * sum(x <= 8 for x in L) / len(L), 1),
        pct_long_ge30=round(100 * sum(x >= 30 for x in L) / len(L), 1),
        para_len_sents=round(len(ss) / max(len(paras), 1), 1),
        bullets_per1k=per1k(bullets, W),
        word_len=round(st.mean(len(t) for t in toks), 2),
        pct_long_words_7plus=round(100 * sum(len(t) >= 7 for t in toks) / W, 1),
        mattr500=round(mattr(toks), 3),
        flesch=round(206.835 - 1.015 * W / len(ss) - 84.6 * sum(syll(t) for t in toks) / W, 1),
        i_per1k=per1k(sum(t in ("i", "me", "my", "mine", "myself", "i'm", "i've", "i'd", "i'll") for t in toks), W),
        we_per1k=per1k(sum(t in ("we", "us", "our", "ours", "we're", "we've", "we'll", "let's") for t in toks), W),
        you_per1k=per1k(len(re.findall(ADDRESS, low)), W),
        contractions_per1k=per1k(len(re.findall(r"\b\w+'(s|re|ve|ll|d|t|m)\b", low)) - len(re.findall(r"\b\w+'s\b(?! (been|a|the|not|going|got))", low)) // 2, W),
        questions_per1k=per1k(text.count("?"), W),
        exclam_per1k=per1k(text.count("!"), W),
        dash_per1k=per1k(len(re.findall(r"—|–| -- | - ", text)), W),
        paren_per1k=per1k(text.count("("), W),
        semicolon_per1k=per1k(text.count(";"), W),
        colon_per1k=per1k(text.count(":"), W),
        hedges_per1k=per1k(len(re.findall(HEDGES, low)), W),
        boosters_per1k=per1k(len(re.findall(BOOSTERS, low)), W),
        analogy_per1k=per1k(len(re.findall(ANALOGY, low)), W),
        numbers_per1k=per1k(len(re.findall(r"[$€£]?\d[\d,.]*\s?(%|bn|b|m|k|billion|million|trillion)?", text)), W),
        nominal_per1k=per1k(sum(bool(re.search(r"(tion|sion|ment|ness|ity|ance|ence)s?$", t)) and len(t) > 6 for t in toks), W),
        passive_per1k=per1k(len(re.findall(r"\b(is|are|was|were|be|been|being|gets?|got)\s+(\w+ly\s+)?\w+(ed|en)\b", low)), W),
        acronyms_per1k=per1k(len(re.findall(r"\b[A-Z]{2,6}s?\b", text)), W),
        and_but_so_openers_pct=round(100 * sum(bool(re.match(r"[\"“(]?(And|But|So|Or|Yet)\b", s)) for s in ss) / len(ss), 1),
        fragments_pct=round(100 * sum(x <= 4 for x in L) / len(L), 1),
    )
    return m, toks

rows, groups = [], {}
for r in recs:
    m, toks = metrics(r["text"])
    rows.append(dict(id=r["id"], author=r["author"], genre=r["genre"], title=r.get("title", "")[:60], **m))
    groups.setdefault(r[field], []).append((m, toks))

keys = [k for k in rows[0] if k not in ("id", "author", "genre", "title")]
with open(f"{out}/per_text.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

agg = []
for g, items in groups.items():
    tot = sum(m["words"] for m, _ in items)
    a = {field: g, "texts": len(items), "words": tot}
    for k in keys:
        if k in ("words", "sentences"): continue
        a[k] = round(sum(m[k] * m["words"] for m, _ in items) / tot, 2)  # word-weighted mean
        a[k + "_range"] = f"{min(m[k] for m, _ in items)}–{max(m[k] for m, _ in items)}"
    agg.append(a)
with open(f"{out}/per_{field}.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(agg[0])); w.writeheader(); w.writerows(agg)

# keyness: log-likelihood (Rayson & Garside 2000), group vs rest, content words, min freq 5
allc = Counter(t for items in groups.values() for _, toks in items for t in toks)
N = sum(allc.values()); kw = {}
for g, items in groups.items():
    c = Counter(t for _, toks in items for t in toks); n1 = sum(c.values()); n2 = N - n1
    res = []
    for t, a in c.items():
        b = allc[t] - a
        if a < 5 or t in STOP or len(t) < 3: continue
        e1 = n1 * (a + b) / N; e2 = n2 * (a + b) / N
        ll = 2 * (a * math.log(a / e1) + (b * math.log(b / e2) if b else 0))
        if a / n1 > b / max(n2, 1): res.append((t, round(ll, 1), a))
    kw[g] = sorted(res, key=lambda x: -x[1])[:30]
json.dump(kw, open(f"{out}/keyness_{field}.json", "w"), indent=1)
print(f"{len(rows)} texts, {len(agg)} groups → {out}")
