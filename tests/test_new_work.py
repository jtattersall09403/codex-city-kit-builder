"""Check the starter from a clean site outside the checkout."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


ROOT = Path(__file__).resolve().parents[1]


class NewWork(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.site = Path(folder.name)
        self.plan = self.site / "plans/work.json"

    def create(self, name):
        return subprocess.run(
            [sys.executable, "-B", ROOT / "tools/new_work.py",
             "--place", name, "--out", "plans/work.json"],
            cwd=self.site, capture_output=True, text=True)

    def test_publish_fresh_site(self):
        result = self.create("  Sélène Bay  ")
        self.assertEqual(result.returncode, 0, result.stderr)
        source = self.plan.read_text(encoding="utf-8")
        self.assertNotIn("gideon", source.lower())
        doc = json.loads(source)
        self.assertEqual(doc["levels"]["3"], "Sélène Bay")
        ancestors = {}
        for row in doc["items"]:
            self.assertFalse(row["tested"])
            self.assertEqual(row["evidence"], [])
            self.assertEqual(row["links"], [])
            self.assertEqual(row["gates"], [])
            self.assertTrue({"milestone", "proof", "reviewReceipt"}.isdisjoint(row))
            deps = set(row["requires"])
            ancestors[row["id"]] = deps.union(*(ancestors[k] for k in deps))
        self.assertEqual(ancestors[doc["items"][-1]["id"]], set(ancestors) - {doc["items"][-1]["id"]})

        (self.site / "atlas").mkdir()
        subprocess.run([sys.executable, "-B", ROOT / "review/work.py", "--publish"],
                       cwd=self.site, check=True, capture_output=True)
        report = json.loads((self.site / "atlas/work.json").read_bytes())
        self.assertEqual(report["phase"], 1)
        self.assertEqual(report["achievements"], {"1": 0, "2": 0, "3": 0})
        for row in report["items"]:
            self.assertIsNone(row["earned"])
            self.assertIsNone(row["score"])
            self.assertEqual(row["deferred"], row["level"] > 1)
            self.assertIn(row["id"], report["belowTarget"][str(row["level"])])

    def test_never_overwrites_assessments(self):
        self.plan.parent.mkdir()
        self.plan.write_bytes(b"existing reviews")
        self.assertNotEqual(self.create("Other place").returncode, 0)
        self.assertEqual(self.plan.read_bytes(), b"existing reviews")

    def test_invalid_name_leaves_no_plan(self):
        for name in ("   ", "Two\nlines"):
            self.assertNotEqual(self.create(name).returncode, 0)
            self.assertFalse(self.plan.exists())


if __name__ == "__main__":
    unittest.main()
