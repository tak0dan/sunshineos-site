"""Static checks for the one-shot SunshineOS logo animation."""
from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class AnimationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index = (ROOT / "index.html").read_text()
        cls.uk = (ROOT / "uk" / "index.html").read_text()

    def test_hero_sequence_does_not_use_the_idle_loop(self):
        self.assertNotIn("m.loop.file", self.index)
        self.assertIn("CUT_AT=4.7", self.index)
        self.assertIn("END_AT=7.4", self.index)
        self.assertIn("if(t<END_AT) requestAnimationFrame(tick)", self.index)
        self.assertIn("ray(i,g,0)", self.index)
        self.assertIn("if(t<7.4) requestAnimationFrame(tick)", self.index)

    def test_word_is_bounded_and_tool_driven(self):
        self.assertIn("MAX=15", self.index)
        self.assertIn("s.length>MAX?s.slice(0,MAX):s", self.index)
        self.assertIn("window.setSunshineWord=", self.index)
        self.assertIn("window.replaySunshineAnimation=", self.index)
        self.assertIn("if(L[1] && window.setSunshineWord)", self.index)
        for label in ("UPDATE", "VISUALS"):
            self.assertIn(f'["sun","{label}"]', self.index)
            self.assertIn(f'["sun","{label}"]', self.uk)

    def test_word_reveal_also_stops(self):
        self.assertIn("if(n-(window.SUNSHINE_T0||t0)<7600)raf=requestAnimationFrame(loop)", self.index)
        self.assertNotIn("gl>", self.index)

    def test_generated_mirror_matches_source_demos(self):
        demos = (ROOT / "tools" / "demos-uk.js").read_text()
        self.assertIn('["sun","UPDATE"]', demos)
        self.assertIn('["sun","VISUALS"]', demos)
        self.assertNotIn('["sun"]', demos)
        self.assertNotIn('["sun"]', self.index)

    def test_inline_javascript_parses(self):
        node = shutil_which("node")
        if not node:
            self.skipTest("node not available")
        import subprocess
        import tempfile
        scripts = re.findall(r"<script[^>]*>(.*?)</script>", self.index, re.S)
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False) as handle:
            handle.write("\n".join(scripts))
            path = handle.name
        proc = subprocess.run([node, "--check", path], capture_output=True, text=True)
        Path(path).unlink(missing_ok=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)


def shutil_which(name: str) -> str:
    import shutil
    return shutil.which(name) or ""


if __name__ == "__main__":
    unittest.main()
