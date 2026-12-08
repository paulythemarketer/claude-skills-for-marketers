# Claude skills for marketers

Most marketers use Claude through prompts they retype every time, and get copy that sounds like everyone else's AI copy. Skills fix both: a skill is a folder of instructions (and scripts) that Claude loads when the task calls for it, so the method stays the same every time.

These four skills cover jobs that come up in most B2B marketing teams: building a brand tone of voice from a corpus of human writers, checking copy for AI tells before it ships, writing LinkedIn carousels a designer can lay out as is, and building segment landing pages that don't make unchecked claims.

**[Try the copy linter in your browser →](https://paulythemarketer.github.io/claude-skills-for-marketers/)**

## The skills

| Skill | Use it when | What's inside |
|---|---|---|
| [`voice-corpus-analysis`](skills/voice-corpus-analysis) | You need a tone of voice grounded in evidence, not adjectives | Corpus method (register analysis, stylometry, brand-voice frameworks) and `style_metrics.py`: 30+ style metrics and keyword analysis per author or genre |
| [`copy-linter`](skills/copy-linter) | You write or review copy with Claude and want it to read as written by a person | Rules for sounding human, a bounded 3-pass rewrite loop, and `copy_lint.py` with per-brand rules in JSON |
| [`linkedin-carousel-builder`](skills/linkedin-carousel-builder) | You write LinkedIn carousels and want them to stop reading like one card repeated | 7 archetypes, card format with visual briefs, word budgets from a corpus study, and `carousel_lint.py` |
| [`landing-page-builder`](skills/landing-page-builder) | You build a landing page for one vertical or segment | Order of work (CRM data → sourced figures → verified product facts → copy → build), a default block flow, copy and design rules |

They work together: `voice-corpus-analysis` measures how the writers you admire actually write, `copy-linter` turns those measurements into checks, and `linkedin-carousel-builder` and `landing-page-builder` run the linter on everything they write.

## What the linter catches

Run on a typical AI draft, it flags things like:

```
✗ negative parallelism: 'Our app is not just a scheduling tool, it's a complete solution.'
✗ three short sentences in a row: 'Fast. Simple. Reliable.'
✗ AI vocabulary x5: additionally, highlighting, pivotal, showcases, testament
✗ trailing -ing clause: '...it streamlines your rota, ensuring every shift is covered on time...'
✗ chatbot residue or vague authority: 'studies show'
✗ uniform sentence rhythm: length variation 0.33 (human writers about 0.65, floor 0.50)
```

A human-written draft of the same message passes with zero hard fails. Both are in [`examples/`](examples).

## Install

**Claude apps (claude.ai, desktop):** zip a skill folder (for example `skills/copy-linter`) and upload it as a skill in your Claude settings.

**Claude Code:** copy the folders into your skills directory.

```bash
git clone https://github.com/paulythemarketer/claude-skills-for-marketers.git
cp -r claude-skills-for-marketers/skills/* ~/.claude/skills/
```

Then ask in plain words: "analyze the voice of these 20 articles", "lint this LinkedIn post", "write a 6-card guide carousel about onboarding", "build a landing page for dental clinics".

## Run the scripts without Claude

Python 3.8+, no dependencies.

```bash
# copy linter: channel is landing, blog, linkedin, x, email or ads
python3 skills/copy-linter/scripts/copy_lint.py blog examples/ai-draft.txt
python3 skills/copy-linter/scripts/copy_lint.py linkedin post.txt --rules my-brand.json --json

# carousel linter: archetype is guide, case, update, explainer, compare, launch or people
python3 skills/linkedin-carousel-builder/scripts/carousel_lint.py guide examples/carousel-guide.txt --brand "Acme"

# style metrics: texts.json is a list of {id, author, genre, text}
python3 skills/voice-corpus-analysis/scripts/style_metrics.py texts.json out/ author
```

The linter exits with code 1 when it finds hard fails, so you can run it in CI on a content repo.

## Make it yours

Copy `skills/copy-linter/rules/default.json` to `rules/<brand>.json` and fill in:

- `brand_name`: flags copy that opens with the brand instead of the reader's problem
- `banned_words`: your own list on top of the generic one
- `competitors`: names that must not appear in copy
- `known_acronyms`: terms your readers know, so they aren't flagged
- `corridors`: target ranges per channel. The defaults were measured on human writers in one B2B niche; recalibrate them on your best texts with `voice-corpus-analysis`.

## Repo layout

```
skills/                  the four skills, ready to install
docs/                    browser demo of the linter (GitHub Pages)
examples/                sample drafts
tests/                   python3 -m unittest discover -s tests
tools/export_rules.py    syncs default.json into the demo
```

## License

MIT
