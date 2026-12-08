#!/usr/bin/env python3
"""Copy linter: catches the habits that make marketing copy read as AI-written or generic.

Usage:
  python3 -I copy_lint.py <channel> <file.txt> [--rules rules/default.json] [--json]
  channel: landing | blog | linkedin | x | email | ads

Prints hard fails (fix before publishing), corridor checks (measured vs target) and
items to check by hand. Rules, banned words and targets live in a JSON file so each
brand can keep its own.
"""
import argparse
import json
import os
import re
import statistics as st
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_RULES = os.path.join(HERE, "..", "rules", "default.json")
WORD = re.compile(r"[A-Za-z][A-Za-z'’\-]*")


def sents(t, min_words=2):
    parts = re.split(r"(?<=[.!?])[\"”’)]*\s+(?=[\"“(]?[A-Z0-9€£$])|\n+", t)
    return [p.strip() for p in parts if len(WORD.findall(p)) >= min_words]


def ctx(s, start, end, before=30, after=30):
    return "..." + s[max(0, start - before):end + after] + "..."


def lint(text, channel, rules):
    P = rules["patterns"]
    low = text.lower().replace("’", "'")
    toks = [w.lower() for w in WORD.findall(text)]
    W = max(len(toks), 1)
    per1k = lambda n: round(1000 * n / W, 1)
    S = sents(text)
    L = [len(WORD.findall(s)) for s in S] or [0]
    fails, checks, manual = [], [], []
    known = set(rules.get("known_acronyms", []))
    lines = [l for l in text.split("\n") if l.strip()]
    first = lines[:2]

    # punctuation and words
    dashes = text.count("—") + text.count(" – ")
    if dashes:
        fails.append(f"em/en dash used {dashes}x: use a comma, colon, brackets or two sentences")
    for w in rules.get("banned_words", []):
        n = len(re.findall(r"(?<![a-z])" + re.escape(w.lower()) + r"(?![a-z])", low))
        if n:
            fails.append(f"banned word '{w}' x{n}")
    for c in rules.get("competitors", []):
        if re.search(r"\b" + re.escape(c.lower()) + r"\b", low):
            fails.append(f"competitor name '{c}' in copy")

    # sentence-level patterns
    for s in S:
        sl = s.lower().replace("’", "'")
        for o in rules.get("banned_openers", []):
            if sl.startswith(o):
                fails.append(f"banned opener: '{s[:60]}'")
        if any(re.search(p, sl) for p in P["negative_parallelism"]):
            fails.append(f"negative parallelism: '{s[:80]}'")
        elif re.search(P["soft_contrast"], sl):
            manual.append(f"', not X' contrast: keep it only if readers really assume X: '{s[:80]}'")
        if re.search(P["rhetorical_answer"], sl):
            fails.append(f"rhetorical question answered at once: '{s[:60]}'")

    # channel rules
    if channel in ("landing", "ads") and first and first[0].strip().endswith("?"):
        fails.append("question headline: state the outcome or the problem")
    brand = rules.get("brand_name", "").strip().lower()
    if brand and re.search(r"\b(" + re.escape(brand) + r" is a|we are " + re.escape(brand) + r")\b", "\n".join(first).lower()):
        fails.append("opens with the brand, not the reader's problem")
    if channel in ("x", "linkedin") and len(re.findall(r"#\w+", text)) > (0 if channel == "x" else 3):
        fails.append("hashtags: none on X, three at most on LinkedIn, at the end")
    subj = re.search(r"(?im)^subject:\s*(.+)$", text)
    if channel == "email" and subj and not 30 <= len(subj.group(1).strip()) <= 55:
        manual.append(f"subject line is {len(subj.group(1).strip())} characters: aim for 36 to 50 with one specific detail")
    if channel in ("landing", "ads") and first:
        bad = [a for a in re.findall(r"\b[A-Z]{2,6}\b", first[0]) if a not in known]
        if bad:
            fails.append(f"acronym the reader may not know in the headline: {', '.join(bad)}")
    seen = set()
    for m in re.finditer(r"\b[A-Z]{2,6}s?\b", text):
        a = m.group().rstrip("s")
        if a in seen or a in known:
            continue
        seen.add(a)
        after = text[m.end():m.end() + 80].lower()
        if not (after.lstrip().startswith("(") or " means " in after or "stands for" in after):
            manual.append(f"acronym '{a}' not explained on first use: '{ctx(text, m.start(), m.end())}'")

    # AI tells
    tails = list(re.finditer(P["consequence_tail"], low))
    for m in tails:
        (fails if len(tails) > 1 else manual).append(f"consequence tail ', so ...': '{ctx(low, m.start(), m.end(), 40)}'")
    if channel != "landing":
        S1 = sents(text, 1)  # keep one-word sentences: "Fast. Simple. Reliable."
        L1 = [len(WORD.findall(s)) for s in S1]
        for i in range(len(L1) - 2):
            if L1[i] <= 5 and L1[i + 1] <= 5 and L1[i + 2] <= 5:
                fails.append(f"three short sentences in a row: '{S1[i]} {S1[i + 1]} {S1[i + 2]}'")
                break
    for p in P["neat_profundity"]:
        for m in re.finditer(p, low):
            fails.append(f"neat profundity or mirrored pair: '{ctx(low, m.start(), m.end())}'")
    if re.search(r";\s+(a|the|you|we|it)\b", low):
        manual.append("semicolon pair: check it isn't a mirrored 'X; Y'")
    paras = [x for x in re.split(r"\n\s*\n", text) if len(WORD.findall(x)) >= 25]
    kick = 0
    for x in paras:
        lens = [len(WORD.findall(y)) for y in sents(x)]
        if len(lens) >= 2 and lens[-1] <= 9 and max(lens[:-1]) >= 15:
            kick += 1
    if kick > max(1, round(0.15 * len(paras))):
        fails.append(f"{kick} of {len(paras)} paragraphs end on a short punchline (human writers: about 14%)")
    human = text.count("(") + len(re.findall(P["human_marker"], low))
    if W >= 60 and human == 0:
        manual.append("no human marker: add a real detail, a named person's experience or a plain limit; never a joke added just to sound human")

    voc = [m.group(0) for m in re.finditer(P["ai_vocab"], low)]
    voc += [m.group(1) for m in re.finditer(r"(?:^|[.!?]\s+)(additionally),", low)]
    if voc:
        (fails if len(voc) >= 3 else manual).append(f"AI vocabulary x{len(voc)}: {', '.join(sorted(set(voc)))}")
    for m in re.finditer(P["puffery"], low):
        fails.append(f"puffery: '{ctx(low, m.start(), m.end(), 25, 25)}'")
    ing = list(re.finditer(P["ing_tail"], low))
    for m in ing:
        (fails if len(ing) > 1 else manual).append(f"trailing -ing clause: '{ctx(low, m.start(), m.end())}'")
    for m in re.finditer(P["chatbot_residue"], low, re.M):
        fails.append(f"chatbot residue or vague authority: '{m.group(0)}'")
    if re.search(r"(?m)^\s*[-*•]\s+\*\*[^*]+:\*\*|^\s*[-*•]\s+\*\*[^*]+\*\*:", text):
        manual.append("bullets shaped '**Label:** text': write sentences or plain bullets")
    for h in re.findall(r"(?m)^#+\s+(.+)$", text):
        ws = [w for w in h.split() if len(w) > 3]
        if len(ws) >= 3 and all(w[0].isupper() for w in ws):
            manual.append(f"Title Case heading: '{h}' (use sentence case)")
    if re.search(r"\[[A-Z][a-z]+('s)? [A-Z][a-z]+\]|\d{4}-XX-XX", text):
        fails.append("placeholder left in the text")
    if len(L) >= 8:
        cv = round(st.pstdev(L) / max(st.mean(L), 1), 2)
        if cv < 0.5:
            fails.append(f"uniform sentence rhythm: length variation {cv} (human writers about 0.65, floor 0.50)")
    pl = [len(WORD.findall(p)) for p in re.split(r"\n\s*\n", text) if len(WORD.findall(p)) >= 8]
    if len(pl) >= 4 and st.pstdev(pl) / max(st.mean(pl), 1) < 0.25:
        manual.append("paragraphs all about the same length: vary them")
    starts = [s.split()[0].lower().strip('"“(') for s in S if s.split()]
    for i in range(len(starts) - 2):
        if starts[i] == starts[i + 1] == starts[i + 2]:
            manual.append(f"three sentences in a row start with '{starts[i]}'")
            break

    # corridors
    meas = dict(
        words=W,
        sent_mean=round(st.mean(L), 1),
        long_pct=round(100 * sum(x >= 30 for x in L) / len(L), 1),
        short_pct=round(100 * sum(x <= 8 for x in L) / len(L), 1),
        acronyms=per1k(len(re.findall(r"\b[A-Z]{2,6}s?\b", text))),
        nominal=per1k(sum(bool(re.search(r"(tion|sion|ment|ness|ity|ance|ence)s?$", t)) and len(t) > 6 for t in toks)),
        you=per1k(len(re.findall(r"\b(you|your|you're|yours|yourself)\b", low))),
        contractions=per1k(len(re.findall(r"\b\w+'(re|ve|ll|d|t|m)\b", low)) + len(re.findall(r"\b(it|that|there|here|what|who)'s\b", low))),
        hedges=per1k(len(re.findall(r"\b(usually|typically|often|most|may|might|can take|depends|in most cases|about|around|roughly)\b", low))),
    )
    for k, (lo, hi) in rules.get("corridors", {}).get(channel, {}).items():
        if W < 150 and k != "words":
            continue  # rates are noise on short texts
        v = meas[k]
        ok = (lo is None or v >= lo) and (hi is None or v <= hi)
        checks.append(dict(metric=k, value=v, low=lo, high=hi, ok=ok))

    manual += [
        "Opens with the reader's problem, a myth or a dated fact, in the reader's words",
        "Each claim has one concrete scene from the reader's own work",
        "At most one punchline in the whole text",
        "The reader or their team does the acting; products don't 'empower' or 'ensure'",
        "Every figure has its condition and its source",
        "One concrete call to action",
    ]
    return dict(channel=channel, words=W, fails=fails, corridors=checks, manual=manual, measures=meas)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Lint marketing copy for AI tells and off-voice habits.")
    ap.add_argument("channel", choices=["landing", "blog", "linkedin", "x", "email", "ads"])
    ap.add_argument("file")
    ap.add_argument("--rules", default=DEFAULT_RULES)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    rules = json.load(open(a.rules, encoding="utf-8"))
    text = open(a.file, encoding="utf-8").read()
    r = lint(text, a.channel, rules)
    if a.json:
        print(json.dumps(r, indent=2, ensure_ascii=False))
        return 1 if r["fails"] else 0
    print(f"== copy lint · {r['channel']} · {r['words']} words\n\nHARD FAILS ({len(r['fails'])})")
    print("\n".join("  ✗ " + f for f in r["fails"]) or "  none")
    if r["corridors"]:
        print("\nCORRIDORS")
        for c in r["corridors"]:
            lo = "-" if c["low"] is None else c["low"]
            hi = "-" if c["high"] is None else c["high"]
            print(f"  {'OK  ' if c['ok'] else 'MISS'} {c['metric']:13} {c['value']:>6}   target {lo}..{hi}")
    print("\nCHECK BY HAND")
    print("\n".join("  □ " + m for m in r["manual"]))
    return 1 if r["fails"] else 0


if __name__ == "__main__":
    sys.exit(main())
