"""Regression tests for the design-first Claude.ai skill package."""
from __future__ import annotations

import hashlib
import tempfile
import unittest
import zipfile
from pathlib import Path

from scripts import build_claude_skill as pkg

ROOT = Path(__file__).resolve().parents[1]


class ClaudePackageTests(unittest.TestCase):
    def test_description_and_reference_paths(self):
        sources = pkg.inspect_skill()
        text = sources[0].read_text(encoding="utf-8")
        description = next(line.split(": ", 1)[1] for line in text.splitlines() if line.startswith("description: "))
        self.assertLessEqual(len(description), 200)
        self.assertIn("Use when", description)
        self.assertIn("websites", description)
        self.assertIn("mobile apps", description)
        self.assertGreaterEqual(len(sources), 8)

    def test_archive_root_and_safe_markdown_only(self):
        with tempfile.TemporaryDirectory() as temp:
            out = pkg.build(Path(temp) / "claude.zip")
            with zipfile.ZipFile(out) as archive:
                names = archive.namelist()
                self.assertIn("kattour-guardian/SKILL.md", names)
                self.assertGreaterEqual(len(names), 8)
                self.assertTrue(all(path.startswith("kattour-guardian/") for path in names))
                self.assertTrue(all(path.endswith(".md") for path in names))
                self.assertFalse(any("../" in path or "__pycache__" in path for path in names))
                self.assertIsNone(archive.testzip())

    def test_project_claude_code_layout(self):
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / ".claude/skills"
            target.mkdir(parents=True)
            with zipfile.ZipFile(pkg.build(Path(temp) / "claude.zip")) as archive:
                archive.extractall(target)
            installed = target / "kattour-guardian"
            self.assertEqual(len(pkg.inspect_skill(installed)), len(pkg.inspect_skill()))

    def test_build_reproducibility(self):
        with tempfile.TemporaryDirectory() as temp:
            first = pkg.build(Path(temp) / "one.zip").read_bytes()
            second = pkg.build(Path(temp) / "two.zip").read_bytes()
            self.assertEqual(hashlib.sha256(first).digest(), hashlib.sha256(second).digest())

    def test_missing_reference_is_an_error(self):
        with tempfile.TemporaryDirectory() as temp:
            directory = Path(temp) / "kattour-guardian"
            directory.mkdir()
            main = (pkg.SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
            (directory / "SKILL.md").write_text(main, encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Missing or escaping"):
                pkg.inspect_skill(directory)

    def test_untrusted_symlink_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            directory = Path(temp) / "kattour-guardian"
            directory.mkdir()
            (directory / "SKILL.md").symlink_to(pkg.SKILL_DIR / "SKILL.md")
            with self.assertRaisesRegex(ValueError, "regular file"):
                pkg.inspect_skill(directory)

    def test_no_arabic_in_packaged_docs(self):
        for source in pkg.inspect_skill():
            self.assertFalse(any(0x0600 <= ord(ch) <= 0x06FF for ch in source.read_text(encoding="utf-8")))


if __name__ == "__main__":
    unittest.main()
