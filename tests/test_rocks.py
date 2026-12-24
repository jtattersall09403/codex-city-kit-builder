"""The seven rock kits: every way up can be walked over its solids, every piece keeps its budget, every end meets every other."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'cities/rocks'), str(ROOT / 'kits/core')]
DRAFT = ROOT / 'cities/rocks/draft'
try:
    import fast_simplification, scipy, skimage  # noqa: F401, E401
    import kit
    import walk
except ImportError:
    kit = None


@unittest.skipIf(kit is None, 'the sculptor needs scipy, scikit-image and fast-simplification')
class Ways(unittest.TestCase):
    def test_a_body_walks_up_every_way(self):
        lookout = {'rocks-mesa': 10.6, 'rocks-black-coast': 12.8, 'rocks-root-bank': 9.8, 'rocks-red-clay': 9.8, 'rocks-ridge': 9.8}
        for c in kit.countries.KINDS:
            for k, m in kit.pieces(c, [k for k in walk.UP if k in kit.names(c)]).items():
                want = lookout.get(c) if k == 'Landmark' else m.high - .35      # the river's fall is gone up from the land behind it
                if want: self.assertGreaterEqual(walk.reach(m)[0], want, f'{c} {k}')


class Draft(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.B = json.loads((DRAFT / 'bases.json').read_text()); cls.C = json.loads((DRAFT / 'cost.json').read_text()); cls.L = {r['model'] for r in json.loads((DRAFT / 'lod/lod.json').read_text())}

    def test_budget(self):
        rows = self.C.get('models', self.C)
        for k in self.B: self.assertLessEqual(rows[k]['triangles'], 40000 if k.endswith('Landmark') else 6000, k); self.assertLessEqual(len(rows[k]['sheets']), 2, k)

    def test_seat_ground_and_far(self):
        for k, b in self.B.items():
            self.assertGreaterEqual(b['seat'], 0, k)
            if max(b['obnd'][i + 3] - b['obnd'][i] for i in range(3)) > 7.1 * 70 and k.endswith(('High', 'Run16', 'Landmark')): self.assertIn(b['model'], self.L, k)


if __name__ == '__main__': unittest.main()
