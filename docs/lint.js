// Browser port of skills/copy-linter/scripts/copy_lint.py. Keep the two in sync (tests/test_parity.py checks it).
(function (root) {
  const WORD = /[A-Za-z][A-Za-z'’\-]*/g;
  const words = s => s.match(WORD) || [];
  const count = (s, rx) => (s.match(rx) || []).length;
  const mean = a => a.reduce((x, y) => x + y, 0) / a.length;
  const pstdev = a => { const m = mean(a); return Math.sqrt(mean(a.map(x => (x - m) ** 2))); };
  const r1 = x => Math.round(x * 10) / 10;
  const r2 = x => Math.round(x * 100) / 100;
  const esc = s => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  const ctx = (s, a, b, before = 30, after = 30) => "..." + s.slice(Math.max(0, a - before), b + after) + "...";
  function sents(t, minWords = 2) {
    return t.split(/(?<=[.!?])["”’)]*\s+(?=["“(]?[A-Z0-9€£$])|\n+/).map(p => (p || "").trim()).filter(p => words(p).length >= minWords);
  }
  function* matches(s, src, flags = "g") { const rx = new RegExp(src, flags); let m; while ((m = rx.exec(s))) { if (m[0] === "") rx.lastIndex++; yield m; } }

  function lint(text, channel, rules) {
    const P = rules.patterns;
    const low = text.toLowerCase().replace(/’/g, "'");
    const toks = words(text).map(w => w.toLowerCase());
    const W = Math.max(toks.length, 1);
    const per1k = n => r1(1000 * n / W);
    const S = sents(text);
    let L = S.map(s => words(s).length); if (!L.length) L = [0];
    const fails = [], checks = [], manual = [];
    const known = new Set(rules.known_acronyms || []);
    const lines = text.split("\n").filter(l => l.trim());
    const first = lines.slice(0, 2);

    const dashes = (text.split("—").length - 1) + (text.split(" – ").length - 1);
    if (dashes) fails.push(`em/en dash used ${dashes}x: use a comma, colon, brackets or two sentences`);
    for (const w of rules.banned_words || []) {
      const n = count(low, new RegExp("(?<![a-z])" + esc(w.toLowerCase()) + "(?![a-z])", "g"));
      if (n) fails.push(`banned word '${w}' x${n}`);
    }
    for (const c of rules.competitors || []) if (new RegExp("\\b" + esc(c.toLowerCase()) + "\\b").test(low)) fails.push(`competitor name '${c}' in copy`);

    for (const s of S) {
      const sl = s.toLowerCase().replace(/’/g, "'");
      for (const o of rules.banned_openers || []) if (sl.startsWith(o)) fails.push(`banned opener: '${s.slice(0, 60)}'`);
      if (P.negative_parallelism.some(p => new RegExp(p).test(sl))) fails.push(`negative parallelism: '${s.slice(0, 80)}'`);
      else if (new RegExp(P.soft_contrast).test(sl)) manual.push(`', not X' contrast: keep it only if readers really assume X: '${s.slice(0, 80)}'`);
      if (new RegExp(P.rhetorical_answer).test(sl)) fails.push(`rhetorical question answered at once: '${s.slice(0, 60)}'`);
    }

    if ((channel === "landing" || channel === "ads") && first.length && first[0].trim().endsWith("?")) fails.push("question headline: state the outcome or the problem");
    const brand = (rules.brand_name || "").trim().toLowerCase();
    if (brand && new RegExp("\\b(" + esc(brand) + " is a|we are " + esc(brand) + ")\\b").test(first.join("\n").toLowerCase())) fails.push("opens with the brand, not the reader's problem");
    if ((channel === "x" || channel === "linkedin") && count(text, /#\w+/g) > (channel === "x" ? 0 : 3)) fails.push("hashtags: none on X, three at most on LinkedIn, at the end");
    const subj = text.match(/^subject:\s*(.+)$/im);
    if (channel === "email" && subj) { const n = subj[1].trim().length; if (n < 30 || n > 55) manual.push(`subject line is ${n} characters: aim for 36 to 50 with one specific detail`); }
    if ((channel === "landing" || channel === "ads") && first.length) {
      const bad = (first[0].match(/\b[A-Z]{2,6}\b/g) || []).filter(a => !known.has(a));
      if (bad.length) fails.push(`acronym the reader may not know in the headline: ${bad.join(", ")}`);
    }
    const seen = new Set();
    for (const m of matches(text, "\\b[A-Z]{2,6}s?\\b")) {
      const a = m[0].replace(/s+$/, "");
      if (seen.has(a) || known.has(a)) continue;
      seen.add(a);
      const end = m.index + m[0].length;
      const after = text.slice(end, end + 80).toLowerCase();
      if (!(after.trimStart().startsWith("(") || after.includes(" means ") || after.includes("stands for"))) manual.push(`acronym '${a}' not explained on first use: '${ctx(text, m.index, end)}'`);
    }

    const tails = [...matches(low, P.consequence_tail)];
    for (const m of tails) (tails.length > 1 ? fails : manual).push(`consequence tail ', so ...': '${ctx(low, m.index, m.index + m[0].length, 40)}'`);
    if (channel !== "landing") {
      const S1 = sents(text, 1), L1 = S1.map(s => words(s).length);
      for (let i = 0; i < L1.length - 2; i++) if (L1[i] <= 5 && L1[i + 1] <= 5 && L1[i + 2] <= 5) { fails.push(`three short sentences in a row: '${S1[i]} ${S1[i + 1]} ${S1[i + 2]}'`); break; }
    }
    for (const p of P.neat_profundity) for (const m of matches(low, p)) fails.push(`neat profundity or mirrored pair: '${ctx(low, m.index, m.index + m[0].length)}'`);
    if (/;\s+(a|the|you|we|it)\b/.test(low)) manual.push("semicolon pair: check it isn't a mirrored 'X; Y'");
    const paras = text.split(/\n\s*\n/).filter(x => words(x).length >= 25);
    let kick = 0;
    for (const x of paras) { const lens = sents(x).map(y => words(y).length); if (lens.length >= 2 && lens[lens.length - 1] <= 9 && Math.max(...lens.slice(0, -1)) >= 15) kick++; }
    if (kick > Math.max(1, Math.round(0.15 * paras.length))) fails.push(`${kick} of ${paras.length} paragraphs end on a short punchline (human writers: about 14%)`);
    const human = (text.split("(").length - 1) + count(low, new RegExp(P.human_marker, "g"));
    if (W >= 60 && human === 0) manual.push("no human marker: add a real detail, a named person's experience or a plain limit; never a joke added just to sound human");

    const voc = [...matches(low, P.ai_vocab)].map(m => m[0]).concat([...matches(low, "(?:^|[.!?]\\s+)(additionally),")].map(m => m[1]));
    if (voc.length) (voc.length >= 3 ? fails : manual).push(`AI vocabulary x${voc.length}: ${[...new Set(voc)].sort().join(", ")}`);
    for (const m of matches(low, P.puffery)) fails.push(`puffery: '${ctx(low, m.index, m.index + m[0].length, 25, 25)}'`);
    const ing = [...matches(low, P.ing_tail)];
    for (const m of ing) (ing.length > 1 ? fails : manual).push(`trailing -ing clause: '${ctx(low, m.index, m.index + m[0].length)}'`);
    for (const m of matches(low, P.chatbot_residue, "gm")) fails.push(`chatbot residue or vague authority: '${m[0]}'`);
    if (/^\s*[-*•]\s+\*\*[^*]+:\*\*|^\s*[-*•]\s+\*\*[^*]+\*\*:/m.test(text)) manual.push("bullets shaped '**Label:** text': write sentences or plain bullets");
    for (const m of matches(text, "^#+\\s+(.+)$", "gm")) { const ws = m[1].split(/\s+/).filter(w => w.length > 3); if (ws.length >= 3 && ws.every(w => w[0] === w[0].toUpperCase() && w[0] !== w[0].toLowerCase())) manual.push(`Title Case heading: '${m[1]}' (use sentence case)`); }
    if (/\[[A-Z][a-z]+('s)? [A-Z][a-z]+\]|\d{4}-XX-XX/.test(text)) fails.push("placeholder left in the text");
    if (L.length >= 8) { const cv = r2(pstdev(L) / Math.max(mean(L), 1)); if (cv < 0.5) fails.push(`uniform sentence rhythm: length variation ${cv} (human writers about 0.65, floor 0.50)`); }
    const pl = text.split(/\n\s*\n/).map(p => words(p).length).filter(n => n >= 8);
    if (pl.length >= 4 && pstdev(pl) / Math.max(mean(pl), 1) < 0.25) manual.push("paragraphs all about the same length: vary them");
    const starts = S.map(s => s.split(/\s+/)[0]).filter(Boolean).map(w => w.toLowerCase().replace(/^["“(]+|["“(]+$/g, ""));
    for (let i = 0; i < starts.length - 2; i++) if (starts[i] === starts[i + 1] && starts[i + 1] === starts[i + 2]) { manual.push(`three sentences in a row start with '${starts[i]}'`); break; }

    const meas = {
      words: W, sent_mean: r1(mean(L)),
      long_pct: r1(100 * L.filter(x => x >= 30).length / L.length),
      short_pct: r1(100 * L.filter(x => x <= 8).length / L.length),
      acronyms: per1k(count(text, /\b[A-Z]{2,6}s?\b/g)),
      nominal: per1k(toks.filter(t => /(tion|sion|ment|ness|ity|ance|ence)s?$/.test(t) && t.length > 6).length),
      you: per1k(count(low, /\b(you|your|you're|yours|yourself)\b/g)),
      contractions: per1k(count(low, /\b\w+'(re|ve|ll|d|t|m)\b/g) + count(low, /\b(it|that|there|here|what|who)'s\b/g)),
      hedges: per1k(count(low, /\b(usually|typically|often|most|may|might|can take|depends|in most cases|about|around|roughly)\b/g)),
    };
    for (const [k, [lo, hi]] of Object.entries((rules.corridors || {})[channel] || {})) {
      if (W < 150 && k !== "words") continue;
      const v = meas[k]; const ok = (lo === null || v >= lo) && (hi === null || v <= hi);
      checks.push({ metric: k, value: v, low: lo, high: hi, ok });
    }
    manual.push(
      "Opens with the reader's problem, a myth or a dated fact, in the reader's words",
      "Each claim has one concrete scene from the reader's own work",
      "At most one punchline in the whole text",
      "The reader or their team does the acting; products don't 'empower' or 'ensure'",
      "Every figure has its condition and its source",
      "One concrete call to action");
    return { channel, words: W, fails, corridors: checks, manual, measures: meas };
  }
  root.copyLint = lint;
})(typeof window !== "undefined" ? window : globalThis);
