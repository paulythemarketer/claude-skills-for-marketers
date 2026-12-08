---
name: voice-corpus-analysis
description: Analyze the writing style and tone of voice of a set of texts (authors, outlets, brands) with corpus metrics plus close reading, to extract transferable voice rules for a brand tone of voice.
---

# Voice corpus analysis

Turns a pile of texts into evidence-backed findings about how they sound and why, so the findings can feed a brand tone of voice (ToV). Two layers on every corpus: numbers computed by a script, and close reading of the texts. Never estimate a metric in prose: compute it.

Method sources: Biber's multi-dimensional register analysis (features only mean something compared with another register; genre drives style more than author), Grieve 2023 (stylometry works because authors write in slightly different registers), Pennebaker/LIWC (function words, pronouns, analytic vs narrative language), Delin 2005 "Brand Tone of Voice" (how the brand is named, which actions it takes, what it presupposes about the reader, conversationalisation), Nielsen Norman Group's four tone dimensions (funny–serious, casual–formal, irreverent–respectful, enthusiastic–matter-of-fact), Lakoff framing and Grice/Searle pragmatics. Research on LLM style imitation: models copy implicit style poorly from samples alone, and few-shot examples beat adjective lists by a wide margin, so findings must end in rules plus paired examples.

## 1. Scope (ask once, then proceed)
- What the analysis is for (e.g. a ToV for brand X, which channels).
- Target corpus and a comparison corpus. Without a comparison corpus, say every finding is relative to the rest of the target corpus only.

## 2. Prepare the corpus
- Convert to text (pandoc for .docx). Split into one record per text: id, outlet, author, title, url, genre, words, text.
- Tag genre by reading each opening: essay, newsletter_essay (essay + news roundup), news_report, show_notes, opinion_column, interview_qa / transcript, essay_preview (paywall teaser), stub.
- Exclude stubs (<150 words), transcripts and Q&A (the voice belongs to the interviewee). Strip noise lines: "Copy anchor link", subscribe/upgrade prompts, image captions repeated 2–3 times, share buttons. Note sponsor blurbs and paywall previews as limitations.
- Report the final sample: texts and words per author and per genre. Flag authors with 1 text or <1,500 words as low-confidence.

## 3. Quantitative layer
Run `scripts/style_metrics.py` per author and per genre:

```bash
python3 -I scripts/style_metrics.py texts.json out_dir author
python3 -I scripts/style_metrics.py texts.json out_dir genre
```

Metrics: sentence length mean and coefficient of variation (rhythm), % short (≤8 words) and long (≥30) sentences, sentences per paragraph, Flesch, word length, % words of 7+ letters, MATTR-500 lexical diversity, I / we / you per 1,000 words, contractions, questions, exclamations, dashes, parentheses, semicolons, colons, hedges, boosters, analogy markers, numbers, nominalisations, passives, acronyms, % sentences opening with And/But/So, bullets. Plus log-likelihood keywords per group vs the rest.

Rules: compare authors within the same genre first; treat hedge/booster/passive counts as heuristic (regex), good for ranking, not absolute values; always show the range next to the mean.

## 4. Qualitative layer
For each author with ≥3 texts, read every opening (~130 words), every closing (~70 words), and 2–3 mid-body explanatory passages. Record with short quotes (under 15 words each):
- Opening move: myth to correct, personal scene, customer case, news fact, quote, question.
- Explanation technique: how a mechanism is made concrete (everyday scene, analogy, dialogue, numbers, "follow the incentives").
- Stance: who the writer is to the reader (insider, guide, skeptic, reporter); how confidence is calibrated; disclosures.
- Jargon handling: defined on first use, left undefined, avoided.
- Humor and irony: type and frequency.
- Closing move: callback, one-line verdict, reader question/reply CTA, "read on".
- Framing: the dominant frame of the market or problem, and what it hides (Lakoff). Connotation of key terms.
- Pragmatics: what the text presupposes about the reader; implied claims.
- Brand layer (Delin + NN/g): how companies are named and what verbs they get; where the text sits on the four NN/g scales.

Count opening and closing types across texts; report counts, not impressions.

## 5. Synthesis
Three buckets, each with evidence (metric + example):
1. Genre norm: shared by most writers in the genre.
2. Individual signature: what only one author does.
3. Transfer to the brand: what the brand can adopt, adapt, or must not adopt, checked against the brand's own messaging and legal rules (for example first-person singular, snark at named competitors, topics the brand can't discuss publicly).

State limitations: sample size, genre imbalance, heuristic metrics, paywalled previews.

## 6. Output
Findings in chat first, unless asked for a file: sample, metrics table (authors as rows), top findings with evidence, transfer list, limitations. Then offer the ToV step: dimensions with scales, do/don't rules, before/after pairs per channel, few-shot examples, and a test (same brief written with and without the ToV, compared on the step-3 metrics). The `copy-linter` skill in this repo is one way to turn the findings into an automatic check.

## Quality gates
- Every claim has a number from the script or a counted pattern with at least 2 texts as evidence.
- Quotes under 15 words, one per source text.
- Don't mix genres in one comparison without saying so.
- Never present a regex-based count as exact.
