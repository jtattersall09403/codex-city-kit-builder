"""Run from the source checkout, with the full approved concept set present."""
import copy
from pathlib import Path
import sys
import unittest

from PIL import Image

INTAKE = Path(__file__).resolve().parents[1]
SITE = INTAKE.parents[1]
sys.path.insert(0, str(INTAKE))
import tsonac_intake as survey


class IntakeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sizes = survey.sources(SITE)
        cls.plan = survey.read(SITE / "plan.json")
        cls.views = survey.read(SITE / "views.json")
        cls.district = survey.read(SITE / cls.plan["allocation"])

    def test_compass_references(self):
        root = SITE / "concepts"
        with Image.open(root / "Tsonac-Four-Views.png") as image:
            w, h = image.width // 2, image.height // 2
            for i, label in enumerate(("north", "east", "south", "west")):
                x, y = i % 2 * w, i // 2 * h
                with Image.open(root / "crops" / (label + ".png")) as panel:
                    self.assertEqual(panel.size, (w, h))
                    self.assertEqual(image.crop((x, y, x+w, y+h)).convert("RGBA").tobytes(),
                                     panel.convert("RGBA").tobytes(), label)

    def test_door_must_stay_on_site(self):
        survey.check_allocation(self.plan, self.district)
        moved = copy.deepcopy(self.plan)
        moved["points"]["Door"][0] += 1
        with self.assertRaisesRegex(ValueError, "changed entrance Xanmeer"):
            survey.check_allocation(moved, self.district)

    def test_observer_swap(self):
        swapped = dict(self.views, East=self.views["West"])
        with self.assertRaisesRegex(ValueError, "reversed observer East"):
            survey.measurements(self.plan, swapped, self.sizes)

    def test_mirrored_quay(self):
        flipped = copy.deepcopy(self.plan)
        flipped["observations"]["North"]["Quay"][0] = self.sizes["North"][0] - 1
        with self.assertRaisesRegex(ValueError, "wrong water side North"):
            survey.measurements(flipped, self.views, self.sizes)

    def test_holdouts_cannot_steer_fit(self):
        changed = copy.deepcopy(self.plan)
        for observations in changed["observations"].values():
            for name in changed["holdout"]:
                observations[name] = [1, 1]
        fit = survey.solve(self.plan, self.sizes)
        self.assertEqual(fit, survey.solve(changed, self.sizes))
        a = survey.measurements(self.plan, fit, self.sizes)
        b = survey.measurements(changed, fit, self.sizes)
        for view in survey.AXES:
            self.assertEqual(a[view]["controlRmsPx"], b[view]["controlRmsPx"])
            self.assertNotEqual(a[view]["holdoutRmsPx"], b[view]["holdoutRmsPx"])


if __name__ == "__main__":
    unittest.main()
