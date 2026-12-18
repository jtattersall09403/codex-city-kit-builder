"""The quest brief reads an unseen project layout and reports only what it records."""
from pathlib import Path
import json, sys, tempfile, unittest

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "review"))
import quest_brief as brief


def project(base):
    db = base / brief.TABLES
    db.mkdir(parents=True)
    (db / "place.jsonl").write_text("\n".join(json.dumps(r) for r in (
        {"id": "salt-crypt", "name": "Marrow Salt Crypt"}, {"id": "salt-pan", "name": "Marrow Salt Pan"})) + "\n")
    (db / "place_give.jsonl").write_text(json.dumps({"place_id": "salt-crypt", "detail": "a sealed reliquary"}) + "\n"
                                         + json.dumps({"place_id": "salt-pan", "detail": "brine"}) + "\n")
    quests = base / brief.DESIGN / "quests" / "lines"
    quests.mkdir(parents=True)
    (quests / "side.md").write_text("Intro.\n\n**3. The Brine Oath** The player enters Marrow Salt Crypt\nby the flooded stair.\n\n"
                                    "| Place | Thing |\n|---|---|\n| Marrow Salt Crypt | the reliquary |\n| Elsewhere | a boat |\n")
    world = base / brief.DESIGN / "world"
    world.mkdir(parents=True)
    (world / "region.md").write_text("A crypt cut under the pans. <!-- place:salt-crypt -->\n")
    tests = base / brief.DESIGN / "playtests"
    tests.mkdir()
    (tests / "run.md").write_text("Marrow Salt Crypt transcript noise.\n")
    return base


class QuestBrief(unittest.TestCase):
    def test_gathers_tables_quests_and_notes_for_one_place(self):
        with tempfile.TemporaryDirectory() as d:
            base = project(Path(d))
            self.assertEqual(brief.resolve(base, "marrow salt crypt"), [("salt-crypt", "Marrow Salt Crypt")])
            self.assertEqual(len(brief.resolve(base, "Marrow")), 2)
            text, quests, found = brief.brief(base, "salt-crypt", "Marrow Salt Crypt")
            self.assertTrue(quests and found)
            self.assertIn("flooded stair", text)
            self.assertIn("sealed reliquary", text)
            self.assertIn("region.md:1", text)
            self.assertNotIn("brine", text.split("## Place tables")[1])
            self.assertNotIn("a boat", text)
            self.assertNotIn("transcript noise", text)

    def test_reports_absence_without_inventing(self):
        with tempfile.TemporaryDirectory() as d:
            base = project(Path(d))
            text, quests, found = brief.brief(base, "salt-pan", "Marrow Salt Pan")
            self.assertFalse(quests)
            self.assertIn("No record found.", text)
            self.assertEqual(brief.main(["nowhere", "--project", str(base)]), 4)
            self.assertEqual(brief.main(["Marrow", "--project", str(base)]), 3)
            self.assertIsNone(brief.project(str(base / "missing")))


    def test_another_project_layout(self):
        # A project that keeps its tables in data/ and its notes in notes/ is read with --tables and --design.
        old = brief.TABLES, brief.DESIGN
        try:
            with tempfile.TemporaryDirectory() as d:
                brief.TABLES, brief.DESIGN = "data", "notes"
                base = project(Path(d))
                brief.TABLES, brief.DESIGN = old
                out = Path(d) / "brief.md"
                code = brief.main(["salt-crypt", "--project", d, "--tables", "data", "--design", "notes", "--out", str(out)])
                self.assertFalse(code)
                self.assertIn("flooded stair", out.read_text())
        finally:
            brief.TABLES, brief.DESIGN = old

if __name__ == "__main__":
    unittest.main()
