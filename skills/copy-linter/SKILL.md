---
name: copy-linter
description: Use when writing, editing or reviewing marketing copy (landing pages, blog, LinkedIn, X, email, ads) so it doesn't read as AI-written. Holds rules for sounding human, a bounded rewrite loop and a linter script with per-brand rules.
---

# Copy linter

Readers now spot machine-written copy by a handful of habits, often before they notice any single banned word. This skill names those habits, gives the fix for each, and runs a script that flags them. It works for any brand: banned words, competitor names and targets live in `rules/<brand>.json`.

## 1. Write from the thought, not from the rules

The most important rule. Any text reads as machine-written when it follows a visible pattern, even if every single rule is respected. People write from a thought and let the form follow it; a model writes to a template and fills it.

1. Before drafting, say in one plain sentence what the reader should understand and why it matters to them today. If you can't, you don't have a text yet.
2. Write it the way you'd explain it to a colleague who asked, in the order the explanation naturally takes. Some points need a scene, some a number, some one plain sentence.
3. Only then check it against the rules and the linter. Never restructure a draft just to tick a rule.

What variety means in practice:
- Sentence length: mix long explanatory sentences (25 to 35 words) with medium ones and the occasional short one. Human writers in a B2B niche measured at a length variation (coefficient of variation) of about 0.65; model drafts sat at 0.50 to 0.56. The linter fails texts under 0.50.
- Paragraphs of different lengths; a one-sentence paragraph is fine once.
- Openings and endings: don't reuse the same move in consecutive texts of a series. Rotate: scene, dated fact, myth, number, plain question, a short story from the team.
- No more than two sentences in a row starting with the same word or shape.
- Devices (an aside, a scene, a hedge, a question) are tools, not quotas. A text with all of them reads assembled.
- Imperfection is allowed: a sentence that starts with And or But, an unbalanced list of two. Perfect symmetry is a tell.
- Don't fix a tell by swapping synonyms. Cycling synonyms for one thing ("account", "solution", "offering") is itself a tell.

## 2. Habits to avoid (the linter flags them)

- Consequence tails: "..., so the manager sees it at once". Say the second thing as its own sentence, or drop it.
- Three short sentences in a row: "Fast. Simple. Reliable."
- Negative parallelism: "not just X, it's Y", "less about X, more about Y", "days, not weeks".
- Mirrored pairs and neat profundity: "keeps the first and drops the second", "even when it isn't theirs", "Nobody lost the file".
- A punchline closing every paragraph. Human writers end about one paragraph in seven that way.
- Rhetorical question answered at once: "The result? ..."
- Model vocabulary: delve, pivotal, crucial, showcase, highlight (verb), underscore, landscape, tapestry, testament, foster, enhance, robust, seamless and similar. One is a warning; three is a fail.
- Puffery: "stands as", "serves as", "a testament to", "a pivotal role", "commitment to excellence".
- Trailing -ing clauses that add unearned meaning: ", ensuring...", ", highlighting...", ", enabling...".
- Vague authority: "studies show", "experts say", "industry reports" with no named source.
- Chatbot residue: "I hope this helps", "Let me know", "In conclusion", "It's worth noting".
- Formatting: em dashes, Title Case Headings, bullets shaped "**Label:** text", placeholders like "[Company Name]".

## 3. What human writers do instead

- An aside in brackets that adds a fact or a caveat.
- An opinion from experience, owned by someone: "In our experience...", "We'd read this section twice". Only where a real person can stand behind it.
- An odd, exact detail over a round claim: "on Thursday at 4 pm", "6 to 9 weeks". Never invent one. Real details come from sales, support and the people doing the work; leave a `[→ real example]` placeholder when you don't have one.
- Admitting a limit: "It won't stop someone calling in sick."
- Endings that stop, or hand the reader a question.

Warning from a blind test: a rater scored real writers' lines 4.6 of 5 for "written by a human" and model rewrites 2.5, whether or not jokes and casual asides were added. Decoration doesn't make copy human. A true detail, a real person's experience and plain sentences do.

## 4. Claims

- Concrete words ("rota", "order form", "Thursday at 4 pm") beat abstract ones ("solutions", "efficiency"). In real service conversations concrete language made customers feel heard and buy more (Packard & Berger 2021).
- Precise numbers read as confidence (Zhang & Schwarz 2013), but never make a figure more precise than its source.
- Hedge other parties' behaviour ("usually", "depends on"); give your own facts as numbers.
- Scenes carry the condition too: "usually within a day", not "tomorrow".

## 5. Run the linter

```bash
python3 -I scripts/copy_lint.py <channel> draft.txt --rules rules/default.json
```

Channels: landing, blog, linkedin, x, email, ads. Output: hard fails (fix them), corridors (measured vs target per 1,000 words; skipped under 150 words because rates are noise on short texts) and items to check by hand. Exit code 1 when there are hard fails, so it can run in CI.

To set it up for a brand, copy `rules/default.json` to `rules/<brand>.json` and fill `brand_name`, `banned_words`, `competitors` and `known_acronyms`. Recalibrate the corridors on the brand's best human-written texts with the `voice-corpus-analysis` skill.

## 6. Bounded rewrite loop

Run on every text you wrote or rewrote. The loop is capped so it can't cycle.

- Pass 1, check: run the linter and read the text against section 2. Fix only the flagged sentences, in place.
- Pass 2, re-check: run the linter again and reread once as the target reader. If it is clean and doesn't read as generated, stop.
- Pass 3, rethink (only if it still flags or still reads generated): don't patch again. Go back to section 1, decide the one point and the real detail that carries it, and rewrite with a different structure. Lint once more.

Stop after pass 3. Output the text and, under it, "Remaining flags:" with anything still flagged and why. Never run a fourth pass, never loop on the manual items, and never rewrite to chase a perfect score: a corridor miss on a short text is not a reason to rewrite.

Sources for the flag list: Wikipedia "Signs of AI writing" (WikiProject AI Cleanup), Kobak et al. on excess vocabulary in 15M PubMed abstracts, Juzek & Ward on "delve", plus a corpus comparison of model drafts against human B2B writers.
