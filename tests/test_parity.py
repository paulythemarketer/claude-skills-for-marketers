"""Checks that the Python linter and the browser port give the same flags. Needs node; skipped without it."""
import json, os, shutil, subprocess, sys, unittest
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "skills", "copy-linter", "scripts"))
from copy_lint import lint

RULES = json.load(open(os.path.join(ROOT, "skills", "copy-linter", "rules", "default.json"), encoding="utf-8"))
NODE = """
const fs=require('fs'); globalThis.window=globalThis;
eval(fs.readFileSync(process.argv[1]+'/docs/lint.js','utf8'));
const rules=JSON.parse(fs.readFileSync(process.argv[1]+'/skills/copy-linter/rules/default.json','utf8'));
const out={};
for (const f of fs.readdirSync(process.argv[1]+'/examples')) for (const ch of ['landing','blog','linkedin','x','email','ads']) {
  const r=copyLint(fs.readFileSync(process.argv[1]+'/examples/'+f,'utf8'), ch, rules);
  out[f+'|'+ch]={fails:r.fails, manual:r.manual, corridors:r.corridors.map(c=>c.metric+':'+c.ok)};
}
console.log(JSON.stringify(out));
"""

class Parity(unittest.TestCase):
    @unittest.skipUnless(shutil.which("node"), "node not installed")
    def test_same_flags(self):
        js = json.loads(subprocess.run(["node", "-e", NODE, ROOT], capture_output=True, text=True, check=True).stdout)
        for key, j in js.items():
            f, ch = key.split("|")
            p = lint(open(os.path.join(ROOT, "examples", f), encoding="utf-8").read(), ch, RULES)
            with self.subTest(key=key):
                self.assertEqual(p["fails"], j["fails"])
                self.assertEqual(p["manual"], j["manual"])
                self.assertEqual([c["metric"] + ":" + str(c["ok"]).lower() for c in p["corridors"]], j["corridors"])

class Basics(unittest.TestCase):
    def test_ai_draft_fails_human_passes(self):
        ai = lint(open(os.path.join(ROOT, "examples", "ai-draft.txt")).read(), "blog", RULES)
        hu = lint(open(os.path.join(ROOT, "examples", "human-draft.txt")).read(), "blog", RULES)
        self.assertGreater(len(ai["fails"]), 10)
        self.assertEqual(hu["fails"], [])

if __name__ == "__main__":
    unittest.main()
