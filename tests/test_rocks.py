"""The seven rock kits: every way up can be walked over its solids, every piece keeps its budget, every end meets every other."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'cities/rocks'), str(ROOT / 'kits/core')]
DRAFT = ROOT / 'cities/rocks/draft'
OWN = [p.stem for p in (ROOT / 'cities/rocks').glob('*.py')]; HAD = {k: sys.modules.pop(k) for k in OWN if k in sys.modules}      # other kits have a kit.py and a walk.py too
try:
    import fast_simplification, scipy, skimage  # noqa: F401, E401
    import numpy as np
    import kit
    import parts
    import walk
except ImportError:
    kit = None
MINE = {k: sys.modules.pop(k) for k in OWN if k in sys.modules}; sys.modules.update(HAD)


def setUpModule():
    """The kit's own files under their own names while these tests run: it loads some late, and its workers look them up."""
    HAD.clear(); HAD.update({k: sys.modules.pop(k) for k in OWN if k in sys.modules}); sys.modules.update(MINE); sys.path[:0] = [str(ROOT / 'cities/rocks'), str(ROOT / 'kits/core')]


def tearDownModule():
    for k in OWN: sys.modules.pop(k, None)
    sys.modules.update(HAD); del sys.path[:2]


@unittest.skipIf(kit is None, 'the sculptor needs scipy, scikit-image and fast-simplification')
class Ways(unittest.TestCase):
    def test_a_body_walks_up_every_way(self):
        lookout = {'rocks-mesa': 10.6, 'rocks-black-coast': 12.8, 'rocks-root-bank': 9.8, 'rocks-red-clay': 9.8, 'rocks-ridge': 9.8}
        for c in kit.countries.KINDS:
            for k, m in kit.pieces(c, [k for k in walk.UP if k in kit.names(c)]).items():
                want = lookout.get(c) if k == 'Landmark' else m.high - .35      # the river's fall is gone up from the land behind it
                if want: self.assertGreaterEqual(walk.reach(m)[0], want, f'{c} {k}')

    def test_a_worn_way_has_no_ruled_edge(self):
        """Seen from the water a way up the mud bank ended in one straight ridge: its edge now goes up and down with wear."""
        P = np.concatenate([q[0].reshape(-1, 3) for rows in parts.bank_way(kit.countries.KINDS['banks-mud'], 151, 1.5, 'ramp').parts.values() for q in rows]); x = np.arange(2.2, 5.4, .4)
        top = [P[(abs(P[:, 0] - u) < .24) & (P[:, 1] > -.1) & (P[:, 1] < .6) & (P[:, 2] < (u - 1.5) / 3.3 + .35), 2].max() for u in x]
        self.assertGreater(np.std(top - np.polyval(np.polyfit(x, top, 1), x)), .05)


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
