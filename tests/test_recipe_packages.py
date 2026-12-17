"""Integrity of both distributed skills, without a city atlas."""
from pathlib import Path
import sys
import tempfile
import unittest

root = Path(__file__).resolve().parents[1]
authoring = root / "skills/authoring"
sys.path.insert(0, str(authoring))
import verify_recipes as checks


class RecipePackages(unittest.TestCase):
    def test_checked_in_packages(self):
        for name in checks.SKILLS:
            expected = checks.package(name)
            files, words = checks.verify(name, root / "skills" / name, expected)
            self.assertGreater(words, len(files["SKILL.md"].split()))
            with tempfile.TemporaryDirectory() as d:
                out = Path(d)
                a = checks.emit(name, files, out)
                self.assertEqual(a, checks.emit(name, dict(reversed(list(files.items()))), out))

    def test_detects_manual_changes_and_broken_links(self):
        name = "derive-architecture-kit"
        files = checks.package(name)
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)
            for key, data in files.items():
                (path / key).parent.mkdir(parents=True, exist_ok=True)
                (path / key).write_bytes(data)
            entry = path / "SKILL.md"
            entry.write_bytes(entry.read_bytes() + b"\n[broken](references/lost.md)\n")
            with self.assertRaisesRegex(ValueError, "differ"):
                checks.verify(name, path, files)
            with self.assertRaisesRegex(ValueError, "Missing"):
                checks.verify(name, path, {**files, "SKILL.md":entry.read_bytes()})
