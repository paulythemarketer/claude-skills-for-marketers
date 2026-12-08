---
name: linkedin-carousel-builder
description: Use when writing LinkedIn carousels card by card (kicker, headline, body, visual brief, alt text) and the caption that goes with them, so a designer can lay them out without rewriting. Includes 7 archetypes, card word budgets and a linter.
---

# LinkedIn carousel builder

Most B2B carousels read as one card repeated six times: same length, same slogan rhythm, product on every slide. This skill writes carousels a designer can lay out without rewriting, with card lengths and patterns taken from a corpus study, not taste. Use it with `copy-linter` for the caption.

## Where the numbers come from

A corpus study of about 90 LinkedIn posts and 7 carousels (36 cards) from B2B brands, compared with one company page's own posts over a year. Method: the `voice-corpus-analysis` skill. Hooks and CTAs were coded by hand, word counts by script. There was no engagement data, so these numbers describe how strong brands write, not what performs.

Cards:
- Words per card: median 22, middle half 14 to 33, max 47. The cards over 40 words were overloaded last slides.
- Headline: median 4 words; 93% are 8 words or fewer.
- Body: median 2 sentences.
- By role (median words): cover 13.5, proof 25, step 26, bridge+CTA 20, feature and summary 33.
- Length variation inside one carousel (CV of words per card): template carousels sit at 0.09 to 0.19 and read as one card repeated; the strongest guide sits at 0.32; above 0.5 one card does too much.
- 60% of cards carry a kicker above the headline: a step number, a series tag or a label.
- Every proof card leads with its number as the headline.
- All carousels were 4:5 portrait (1080×1350).
- In the best guide the product appears on 1 card of 8, the last. In launch carousels it's on every card.
- In the strongest carousels every card has one visual that shows the card's own figure.

Posts:
- About 4 in 10 posts open with an announcement. Reader-first hooks (question, pain, scene, number, contrarian line) are the ones worth copying.
- Hashtags were rare among the strongest brands.
- "At <Brand>, we…" openers and closers mark the most monotone brand in the set.

## 1. Brief (fill before writing)

- Goal: awareness, lead, hiring, proof, event.
- Reader: segment and role.
- The one thought, in one sentence: what the reader should understand and why it matters this week. No thought, no carousel.
- Proof in hand: a client figure confirmed in writing, an approved figure, a scene from sales calls. Missing proof becomes a `[placeholder]`, never an invented number.
- Anything the brand can't say publicly (legal, regional or product limits): list it before writing.

## 2. Pick the format

- Single post: one thought, no steps.
- Carousel: the thought needs steps, a comparison, several proofs or a before/after. If the cards would only repeat the caption, write a post.

## 3. Archetypes

1. **Guide** (6 to 9 cards). Cover promise → 4 to 6 numbered steps → optional decision card ("Continue if… Adapt if… Stop if…") → bridge+CTA. Step headlines share one grammar, usually imperatives. The product appears only on the last card or two.
2. **Case** (3 to 5). Number cover (the client's result) → second number or before/after → one mechanism card → bridge+CTA. Client figures need written confirmation.
3. **Update** (4 to 7). A series kicker on every card. Proof cards lead with the number; feature cards end with the consequence for the reader.
4. **Explainer** (4 to 7). Cover in the reader's words → why it happens, in the reader's world → what to do → bridge.
5. **Compare** (4 to 6). "Today / With us" per card, one difference per card. No competitor names.
6. **Launch** (4 to 6). Cover names the problem the product removes, not "Introducing…" → one card per reader outcome → how to start. No slogan pairs.
7. **People / hiring** (2 to 8). Humour allowed here, and only here: role + one verb fragment that shows the job.

## 4. Card spec

Write every card in this exact block, so the designer and the linter can read it:

```
CARD n · role            (cover | step | proof | feature | explain | compare | summary | item | bridge)
Kicker:                  (step number, series tag or label; may be empty)
Headline:                (max 8 words; must make sense read alone)
Body:                    (1 to 3 sentences)
CTA:                     (only on the cover swipe cue or the last card)
Visual:                  (type + exactly what it shows, with the card's own figure)
Alt:                     (one sentence for screen readers)
```

Word budgets (kicker + headline + body + CTA):
- Cover: 6 to 16 words, headline 3 to 8.
- Step, explain, compare: 12 to 35.
- Proof: headline is the number; body up to 12 words.
- Feature, summary: up to 35.
- Bridge+CTA: 12 to 25.
- Hard ceiling: 40 words on any card.
- Vary the length: target CV 0.25 to 0.45. A short card after a dense one reads as a breath. Don't pad a short card to match its neighbours.

Card rules:
- One idea per card. If a card needs "and also", split it.
- No question headlines on cards. A question can open the caption.
- People swipe reading headlines only: the headlines alone must tell the story.
- The headline states; the body proves or shows (a number, a scene, an example).
- No slogan pairs or triplets ("One app. Endless possibilities.", "Simple. Fast. Reliable."). They are the most common pattern in weak carousels and an AI tell.
- No long dashes, no arrows in copy, no exclamation marks. Swipe cues go in the Visual line.
- One acronym per card at most.

Visual brief vocabulary (pick one per card, then say what it shows):
- UI mock: a screen or widget showing the card's own figure. Best for steps and proof.
- Data viz: donut, bar or line with one number highlighted.
- Receipt or document with real-looking numbers.
- Object: one 3D object that stands for the idea. Use sparingly.
- Photo: a person in the reader's job, with a UI chip on top.
- Type only: brand colour and large type, for cover statements and figures.
- Comparison: two columns or two stacked panels.

The visual repeats no words from the body; it shows the number or the moment. No generic imagery (globe, handshake, rocket). Swipe cue on the cover: "swipe arrow bottom right".

## 5. Caption

- 30 to 150 words. Hook in the first ~210 characters: the reader's situation, a number or a scene, never "We're excited".
- Say what the cards don't: why this matters now, or the story behind the steps. Don't list the card headlines.
- End with one low-friction line ("Swipe through, and keep the last card if…" or a question about their setup). One link at most.
- No hashtags by default.
- Run the `copy-linter` on the caption with channel `linkedin`.

## 6. Process

1. Brief. Write the one thought.
2. Pick format and archetype; write the role sequence (for example cover, step×5, bridge) before any copy.
3. Write the headlines only, in order, and read them as a story. Fix the story here.
4. Write bodies, CTAs and visual briefs.
5. Write the caption.
6. Save the carousel in the card format with a `CAPTION` block at the end and run:
   `python3 -I scripts/carousel_lint.py <guide|case|update|explainer|compare|launch|people> carousel.txt --brand "<Brand>"`
   Fix every HARD line. Read every WARN and fix it or say why not.
7. Run the copy linter's bounded rewrite loop on the caption and on the card text read top to bottom.
8. Output in chat in the card format, paste-ready. Flag figures that need confirmation.

## 7. Example

A full guide carousel for a fictional shift-scheduling app is in `examples/carousel-guide.txt` in this repo. Linter result: 0 hard fails, 0 warnings; words per card 15, 25, 22, 11, 28, 15, 28 (CV 0.31).
