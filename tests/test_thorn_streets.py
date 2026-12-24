"""Thorn's paving has no slit between two streets."""
import sys
import unittest
from pathlib import Path
import shapely as sh
ROOT = Path(__file__).resolve().parents[1]


class Closed(unittest.TestCase):
    def setUp(self):
        self.old = list(sys.path); sys.path[:0] = [str(ROOT/'cities/thorn/build'), str(ROOT/'kits/core')]
        import streets; self.closed = streets.closed

    def tearDown(self): sys.path[:] = self.old

    def test_a_slit_is_paved_and_a_gap_is_left(self):
        slit = self.closed(sh.box(0, 0, 2, 5) | sh.box(2.1, 0, 4, 5), sh.Polygon()); self.assertAlmostEqual(slit.area, 20, 2)
        gap = self.closed(sh.box(0, 0, 2, 5) | sh.box(2.6, 0, 4, 5), sh.Polygon()); self.assertAlmostEqual(gap.area, 17, 2)

    def test_never_over_another_paving(self): self.assertAlmostEqual(self.closed(sh.box(0, 0, 2, 5) | sh.box(2.1, 0, 4, 5), sh.box(2, 0, 2.1, 5)).area, 19.5, 2)


if __name__ == '__main__': unittest.main()
