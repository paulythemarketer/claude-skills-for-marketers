#!/usr/bin/env python3
"""LinkedIn carousel linter.

Usage:
  python3 -I carousel_lint.py <guide|case|update|explainer|compare|launch|people> carousel.txt [--brand "Acme"]

carousel.txt: blocks that start with a line 'CARD n · role', followed by lines
'Kicker:', 'Headline:', 'Body:', 'CTA:', 'Visual:', 'Alt:', then an optional block starting with 'CAPTION'.
Roles: cover, step, proof, feature, explain, compare, summary, item, bridge.

Prints HARD (fix before handing to design), WARN (fix or say why not) and INFO lines.
Exit code 1 when there are hard fails.
"""
import argparse
import re
import statistics as st
import sys

WORD = re.compile(r"[A-Za-z€£$\d][\w’'%.,+\-]*")
FIELDS = ("Kicker", "Headline", "Body", "CTA", "Visual", "Alt")
COPY = ("Kicker", "Headline", "Body", "CTA")
COUNT = dict(guide=(6, 9), case=(3, 5), update=(4, 7), explainer=(4, 7), compare=(4, 6), launch=(4, 6), people=(2, 8))
BANNED = r"\b(seamless(ly)?|unlock\w*|empower\w*|game.?changer|revolutioni\w*|cutting-edge|robust|streamline\w*|leverage|synergy|best-in-class|next-gen\w*)\b"


def wc(s):
    return len(WORD.findall(s or ""))


def parse(raw):
    cap = ""
    if re.search(r"(?m)^CAPTION", raw):
        raw, cap = re.split(r"(?m)^CAPTION.*$", raw, maxsplit=1)
    cards = []
    for blk in re.split(r"(?m)^(?=CARD\s+\d+)", raw):
        m = re.match(r"CARD\s+(\d+)\s*[·:\-]\s*(\w+)", blk)
        if not m:
            continue
        f = {k: (re.search(rf"(?m)^{k}:[ \t]*(.*)$", blk) or [None, ""])[1].strip() for k in FIELDS}
        f["n"], f["role"] = int(m.group(1)), m.group(2).lower()
        f["words"] = sum(wc(f[k]) for k in COPY)
        cards.append(f)
    return cards, cap


def lint(kind, raw, brand=""):
    cards, cap = parse(raw)
    hard, warn, info = [], [], []
    lo, hi = COUNT.get(kind, (3, 9))
    if not lo <= len(cards) <= hi:
        warn.append(f"{len(cards)} cards; {kind} target {lo}-{hi}")
    words = [c["words"] for c in cards] or [0]
    for c in cards:
        tag = f"card {c['n']} ({c['role']})"
        h, b = wc(c["Headline"]), c["Body"]
        if c["words"] > 40:
            hard.append(f"{tag}: {c['words']} words, max 40")
        if c["role"] == "cover" and c["words"] > 16:
            hard.append(f"{tag}: cover {c['words']} words, max 16")
        if h == 0 and c["role"] != "bridge":
            hard.append(f"{tag}: no headline")
        if h > 8:
            hard.append(f"{tag}: headline {h} words, max 8")
        nsent = len([s for s in re.split(r"(?<=[.!?])\s+", b) if wc(s)])
        if nsent > 3:
            warn.append(f"{tag}: body has {nsent} sentences, aim for 1-3")
        if c["role"] == "proof" and not re.match(r"^\W*[\d€£$]", c["Headline"]):
            warn.append(f"{tag}: proof card headline should lead with the number")
        if not c["Visual"]:
            hard.append(f"{tag}: no Visual line")
        if not c["Alt"]:
            warn.append(f"{tag}: no Alt text")
        if re.search(r"\b(ui mock|data viz|chart|screen)\b", c["Visual"], re.I) and not re.search(r"\d", c["Visual"] + c["Headline"] + b):
            warn.append(f"{tag}: UI or chart visual with no figure; show the card's own number")
        txt = " ".join(c[k] for k in COPY)
        if re.search(r"—|–", txt):
            hard.append(f"{tag}: long dash")
        if re.search(r"[→←↗↘⤵]", txt):
            hard.append(f"{tag}: arrow in copy; put swipe cues in the Visual line")
        if "!" in txt:
            warn.append(f"{tag}: exclamation mark")
        if re.search(r"\?\s*$", c["Headline"]):
            warn.append(f"{tag}: question headline; state it, and keep questions for the caption")
        frags = [s for s in re.split(r"(?<=\.)\s+", c["Headline"]) if s.strip()]
        if len(frags) >= 2 and all(wc(s) <= 3 for s in frags):
            hard.append(f"{tag}: slogan pair in headline ('One app. Endless possibilities.' pattern)")
        if re.search(r"(\b\w+\. ){2,}\w+\.", b) and all(wc(s) <= 3 for s in re.findall(r"[^.]+\.", b)[:3]):
            warn.append(f"{tag}: run of one-to-three-word fragments in body")
    if len(words) >= 4 and st.mean(words):
        cv = round(st.pstdev(words) / st.mean(words), 2)
        info.append(f"words per card {words}, CV {cv} (target 0.25-0.45)")
        if cv < 0.2:
            warn.append(f"card lengths too even (CV {cv}): reads as a template")
        if cv > 0.5:
            warn.append(f"card lengths too uneven (CV {cv}): one card is carrying too much")
    if brand and kind in ("guide", "explainer"):
        early = [c["n"] for c in cards[:-2] if re.search(r"\b" + re.escape(brand) + r"\b", " ".join(c[k] for k in COPY), re.I)]
        if early:
            warn.append(f"{brand} named on card(s) {early}; in guides and explainers keep the product to the last 1-2 cards")
    if kind == "guide":
        steps = [c for c in cards if c["role"] == "step"]
        if steps and not all(c["Kicker"] for c in steps):
            warn.append("step cards without a step number in Kicker")
        firsts = [c["Headline"].split()[0].lower() for c in steps if c["Headline"]]
        info.append(f"step headline openers: {firsts} (check they share one grammar, e.g. all imperatives)")
    if cards and not re.search(r"swipe|arrow", cards[0]["Visual"] + cards[0]["CTA"], re.I):
        warn.append("cover has no swipe cue in Visual or CTA")
    alltxt = " ".join(" ".join(c[k] for k in COPY) for c in cards) + " " + cap
    for w in sorted(set(m.group(0).lower() for m in re.finditer(BANNED, alltxt, re.I))):
        hard.append(f"banned word: {w}")
    if cap.strip():
        cw = wc(cap)
        first = cap.strip().split("\n")[0]
        if not 30 <= cw <= 150:
            warn.append(f"caption {cw} words, target 30-150")
        if len(first) > 210:
            warn.append(f"caption first line {len(first)} chars; the hook must fit in about 210")
        heads = [c["Headline"].lower() for c in cards if wc(c["Headline"]) >= 3]
        if len([h for h in heads if h and h in cap.lower()]) >= 2:
            warn.append("caption repeats card headlines; say what the cards don't")
        if re.search(r"#\w", cap):
            warn.append("hashtags in caption (default: none)")
    else:
        warn.append("no CAPTION block")
    return hard, warn, info


def main(argv=None):
    ap = argparse.ArgumentParser(description="Lint a LinkedIn carousel written in the card format.")
    ap.add_argument("kind", choices=sorted(COUNT))
    ap.add_argument("file")
    ap.add_argument("--brand", default="", help="brand or product name, to check it doesn't appear too early")
    a = ap.parse_args(argv)
    hard, warn, info = lint(a.kind, open(a.file, encoding="utf-8").read(), a.brand)
    for t, xs in (("HARD", hard), ("WARN", warn), ("INFO", info)):
        for x in xs:
            print(f"{t}: {x}")
    print(f"{len(hard)} hard fails, {len(warn)} warnings")
    return 1 if hard else 0


if __name__ == "__main__":
    sys.exit(main())
