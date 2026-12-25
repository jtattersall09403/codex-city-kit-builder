import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import finish_items as f


class Finish(unittest.TestCase):
    def setUp(self):
        self.doc = json.loads((ROOT / "cities/thorn/items.json").read_text())
        self.room = next(iter(self.doc["spaces"]))
        self.space = self.doc["spaces"][self.room]
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.out = Path(self.temp.name)
        self.cat = {s: dict(type="CONT", model=s+".nif", edid=s, plugin="fixture")
                    for s in ("chest", "strongbox")}
        self.cat["fake"] = dict(type="STAT", edid="chest", model="chest.nif")
        self.session = SimpleNamespace(catalogue=lambda: self.cat, markers=lambda _: [], verify=Mock())
        self.locks = {k: v[0] for k, v in f.discover(self.doc, self.cat, {}).items()}
        self.solver = SimpleNamespace(RELATIONS=("on","fills","at"), to_thing=lambda t:t,
                                      ref_id=lambda tag, k:tag+k, session_ops=lambda p:[], check=self.check)
        self.fail = False
        self.remove = False

    def check(self, place, room, req, path):
        ops = [dict(op="ref.add", space=room, ref=dict(id=room+"#"+req["name"]+t["id"],
                    layout=req["name"], base=t["base"])) for t in req["things"]]
        if self.remove:
            ops.append({"op":"ref.remove"})
        f.write(path/"ops.json", ops)
        return dict(verdict="clear", left_out=[], users_blocked=[], overlaps=[], unread=[], unchanged=0,
                    walking=dict(status="not run" if self.fail else "every station reached", issues=[], stations=2),
                    things=[dict(id=t["id"], result="PLACED", position=[0,0,0.61,0]) for t in req["things"]])

    def stage(self):
        f.validate(self.doc, "thorn", self.solver)
        f.write(self.out/"room.json", dict(reserves=[dict(role=t["fills"]) for t in self.space["things"] if "fills" in t]))
        f.stage(self.doc, self.locks, self.solver, self.out, self.session, lambda *_:self.out)

    def test_distinct_containers(self):
        self.stage()
        r = json.loads((self.out/"review.json").read_text())["spaces"][0]
        self.assertEqual(["chest","strongbox"], [o["ref"]["base"] for o in r["ops"]])
        self.assertEqual(r["bindings"][1]["owner"], "House Ulvarys")
        self.assertIn("400",r["bindings"][1]["after"])

    def test_changed_mesh_cannot_be_staged(self):
        self.session.verify.side_effect = ValueError("changed nif_sha256")
        self.solver.check = Mock()
        with self.assertRaisesRegex(ValueError, "nif_sha256"):
            self.stage()
        self.session.verify.assert_called_once_with(self.locks, self.cat)
        self.solver.check.assert_not_called()
        self.assertFalse((self.out / "review.json").exists())

    def test_stale_override(self):
        self.cat["chest"]["plugin"] = "override"
        with self.assertRaisesRegex(ValueError, "stale"):
            self.stage()

    def test_missing_marker(self):
        self.doc["assets"]["cash"].update(type="FURN", use="sleep")
        self.cat["strongbox"]["type"] = "FURN"
        self.locks["cash"]["record"] = f.digest(self.cat["strongbox"])
        with self.assertRaisesRegex(ValueError, "markers"):
            self.stage()

    def test_no_station_impostor(self):
        row = dict(type="FURN", model="forge.nif")
        spec = dict(type="FURN", keyword="CraftingSmithingForge")
        self.assertFalse(f.matches(row, spec))
        self.assertTrue(f.matches(dict(row,keywords=[spec["keyword"]]),spec))

    def test_duplicate_claim(self):
        self.space["things"][0]["fills"] = self.space["things"][1]["fills"]
        with self.assertRaisesRegex(ValueError,"duplicate"):
            self.stage()

    def test_session_change(self):
        self.solver.session_ops = Mock(side_effect=[[],[1]])
        with self.assertRaisesRegex(ValueError,"changed"):
            self.stage()
        self.assertFalse((self.out/"review.json").exists())

    def test_no_removals(self):
        self.remove = True
        with self.assertRaisesRegex(ValueError,"reconciliation"):
            self.stage()
        self.assertFalse((self.out/"review.json").exists())

    def test_exact_support_passed_to_solver(self):
        obj = self.space["things"][0]
        obj.pop("fills")
        obj.update(on="room", near="centre", height=0.607, support_z_m=0.607)
        self.stage()  # synthetic hit at support + .003
        request = json.loads((self.out/self.room/"layout.json").read_text())
        self.assertEqual(request["things"][0]["support_z_m"], 0.607)

    def test_wrong_shelf(self):
        obj = self.space["things"][0]
        obj.pop("fills")
        obj.update(on="room", near="centre", height=1.0, support_z_m=0.97)
        with self.assertRaisesRegex(ValueError, "wrong shelf"):
            self.stage()
        self.assertFalse((self.out/"review.json").exists())

    def test_failed_walk(self):
        self.fail = True
        with self.assertRaisesRegex(ValueError,"blocked"):
            self.stage()
        self.assertFalse((self.out/"review.json").exists())


if __name__ == "__main__":
    unittest.main()
