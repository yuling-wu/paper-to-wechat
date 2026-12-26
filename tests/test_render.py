"""Offline checks for the small Markdown renderer and bundled example."""
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from scripts.render_wechat import parse, render

ROOT = Path(__file__).resolve().parents[1]


class RenderTest(unittest.TestCase):
    def test_separate_text(self):
        title, body = parse("# 题名\n\n## 引言\n\n两组**都听**了录音。\n\n> 图注")
        self.assertEqual(title, "题名")
        self.assertNotIn(title, body)
        self.assertIn("都听</strong>", body)
        self.assertIn("<h2", body)
        self.assertIn("图注</p>", body)
        self.assertNotIn("转发用", render("# 题名\n\n内容", "转发用").split("<main>")[1])

    def test_untrusted_text(self):
        page = render("# <img>\n\n<script>fail()</script>\n\n[x](javascript:fail)", "<a>")
        self.assertNotIn("<img>", page)
        self.assertIn("&lt;script&gt;fail()", page)
        self.assertNotIn('href="javascript:', page)
        self.assertEqual(page.count("<script>"), 1)
        with self.assertRaises(ValueError):
            parse("# x\n\n[链接](https://user:pass@example.org/file)")

    def test_no_notes_or_missing_content(self):
        for bad in ["", "正文", "# t", "# 【待补】\n正文", "# x\n【插图】",
                    "# x\n## 编辑备注", "# x\n![图](1.jpg)", "# 题名\n1. 项目"]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                parse(bad)

    def test_example_and_links(self):
        raw = (ROOT / "examples/article.md").read_text(encoding="utf-8")
        title, body = parse(raw)
        self.assertTrue(title)
        self.assertIn("https://proceedings.neurips.cc/", body)
        self.assertIn("DOI", body)
        for md in ROOT.rglob("*.md"):
            links = re.findall(r"\]\(([^()]+)\)", md.read_text(encoding="utf-8"))
            for link in links:
                if "://" not in link and not link.startswith("#"):
                    self.assertTrue((md.parent / link).is_file(), (md, link))

    def test_cli_keeps_existing_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "预览.html"
            cmd = [sys.executable, str(ROOT / "scripts/render_wechat.py"),
                   str(ROOT / "examples/article.md"), "--summary", "测试", "-o", str(output)]
            subprocess.run(cmd, check=True, capture_output=True)
            output.write_text("原文", encoding="utf-8")
            self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
            self.assertEqual(output.read_text(encoding="utf-8"), "原文")


if __name__ == "__main__":
    unittest.main()
