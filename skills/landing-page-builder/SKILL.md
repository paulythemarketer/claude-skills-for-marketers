---
name: landing-page-builder
description: Use when building or iterating a B2B landing page for one vertical or segment (for example "scheduling software for dental clinics"): data first, sourced figures, verified product facts, copy before design, a default block flow and a measured build.
---

# Vertical landing page builder

A landing page for one segment fails in two predictable ways: it repeats the generic homepage with a new headline, or it makes claims nobody inside the company has checked. This skill fixes both with a fixed order of work. Load it together with `copy-linter` and your design system or frontend design skill, and apply them through the whole session.

## Process

1. **Data first.** Pull the segment's numbers from the CRM: deals, won deals, time to first value, top countries or regions, typical company size. Only aggregates go on the page. Lost reasons and anything about a single customer stay internal.
2. **Research.** Find third-party figures for block headlines. Prefer neutral sources (government statistics, industry associations, large independent surveys). Competitor research is internal only and never named on the page. Every on-page figure gets a source line next to it.
3. **Product facts.** Before writing a claim about the product (speed, limits, integrations, coverage), send the product owner a numbered question list and wait for answers in writing. Never fill gaps from memory. Keep a "not confirmed, keep off the page" list.
4. **Copy in chat first, then build.** Show headline and block copy as text; offer variants only where the user asks. Run the copy linter before building.
5. **Build.** Build on a design canvas or in code. Measure each version with a headless browser and real web fonts, check 1440, 768 and 390 px widths for clipping and horizontal overflow, then publish.
6. **Live edits.** When the user edits the live page, always re-read the current version right before changing it, and edit that version rather than an old copy.

## Default block flow

Header → hero (H1 with the segment's problem or outcome, lead, two buttons, one visual tied to the segment, one stat from your own data, trust strip) → "X companies like yours already use us" with segment cards → main product block for this segment → second product block → other features in short rows → a short self-check quiz → 3 steps to start → FAQ in the buyer's words → 3 real blog posts → final CTA → footer.

Reorder when the segment's main problem sits lower in the flow. Don't add blocks to fill space.

## Copy rules

- Headline states the outcome or the problem. No question headlines.
- No em dashes, no final periods in headings, leads or buttons.
- First-person buttons and FAQ questions in the buyer's voice: "Get my quote", "How long does setup take?"
- No competitor names. Certifications and awards go in the trust strip, not in the hook.
- Flags inside drafts for anything not yet confirmed: `[→ confirm with sales]` for figures, `[→ legal]` for legal or timing claims.

## Design rules

- The brand's design system wins over any default.
- One corner radius family across buttons, chips and cards. Never mix square and round.
- At most one highlighted phrase per heading.
- No eyebrows above every heading, no hero-metric template, no invented reviews, logos or figures. Use dashed placeholders until official assets arrive.
- When showing alternatives, make them differ in visual language (for example editorial, bold color blocks, dark technical), not only in colour. Keep the same copy and block order so the comparison is fair.
