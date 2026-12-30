"""The game export's own cut: fewer faces, closed and facing out, and never on a door."""
import sys, unittest
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(ROOT/p) for p in ('cities/gideon', 'kits/blackwood', 'kits/core', 'kits/materials')]
from fabric import Fabric, lean_path, lean_profile


def cut(key='Piece', lean=True):
    old = Fabric.__dict__['LEAN']; Fabric.LEAN = staticmethod(lambda k: lean)
    try: f = Fabric(key)
    finally: Fabric.LEAN = old
    f.profile = 'game'; f.lean = lean; return f


def tris(f): return [(np.asarray(p, float)[[0, i, i+1]]) for rows in f.faces.values() for p, *_ in rows for i in range(1, len(p)-1)]


def volume(f): return sum(np.dot(a, np.cross(b, c)) for a, b, c in tris(f))/6


class Lean(unittest.TestCase):
    def test_a_box_is_closed_faces_out_and_is_twelve(self):
        f = cut(); f.box('patina', 0, 0, .5, .6, .5, 1., .012); self.assertEqual(len(tris(f)), 12); self.assertAlmostEqual(volume(f), .3, 2)

    def test_a_step_keeps_the_edge_that_catches_the_light(self):
        f = cut(); f.box('worn', 0, 0, 0, 2.7, .4, .2, .015); self.assertGreater(len(tris(f)), 12); self.assertGreater(volume(f), 0)

    def test_a_turned_post_faces_out(self):
        a, b = cut(), cut(lean=False)
        for f in (a, b): f.turn('freestone', 0, 0, [(0, .12), (.2, .1), (.5, .07), (.8, .12)], 12)
        self.assertLess(len(tris(a)), len(tris(b))); self.assertAlmostEqual(volume(a)/volume(b), 1, delta=.25)

    def test_an_arch_faces_out(self):
        f = cut(); f.arch('patina', 0, 0, 0, 1., .3, .4); self.assertGreater(volume(f), 0); self.assertLess(len(tris(f)), 160)

    def test_a_line_keeps_its_ends_and_its_bends(self):
        p = [(0, 0, 0), (1, 0, 0), (2, 0, 0), (2, 0, 1)]; q = lean_path(p, .01); self.assertEqual(q[0].tolist(), [0, 0, 0]); self.assertEqual(len(q), 3)
        self.assertEqual(lean_profile([(0, 1), (1, 1), (2, 1), (3, 2)], .01), [(0, 1), (2, 1), (3, 2)])

    def test_doors_are_never_cut(self):
        text = (ROOT/'cities/gideon/district.py').read_text(); line = next((x for x in text.splitlines() if 'Fabric.LEAN' in x), None)
        if line is None: self.skipTest('Gideon has not set Fabric.LEAN on this branch')
        f = eval(line.split('staticmethod(')[1].rstrip()[:-1])
        for k in ('Leaf', 'ochreentry', 'Portal', 'Hatch', 'Casement', 'DucalGate'): self.assertFalse(f(k))
        self.assertTrue(f('Belvedere'))


class Unseen(unittest.TestCase):
    """What is dropped lies wholly inside one solid block, also after a wall has been raised."""
    @staticmethod
    def packed(f): return {m: np.concatenate([np.pad(np.asarray(p, float)[[0, i, i+1]], ((0, 0), (0, 5))) for p, *_ in rows for i in range(1, len(p)-1)]) for m, rows in f.faces.items()}

    def test_only_the_buried_pin_goes(self):
        f = cut(); f.box('oldstone', 0, 0, 1, 2, 2, 2, .01); f.box('iron', 0, 0, 1, .2, .2, .2); f.box('bronze', 0, -1, 1, .2, .4, .2)
        out = f.unseen(self.packed(f)); self.assertNotIn('iron', out); self.assertIn('oldstone', out); self.assertGreaterEqual(len(out['bronze'])//3, 10)

    def test_a_gate_keeps_its_bars_when_its_wall_is_raised(self):
        from base_stock import fit_defences
        f = cut('Throat'); f.box('oldstone', 0, 0, 8.3, 5.2, 2, 2, .01); f.box('iron', 0, -.5, 4.9, 4.4, .1, .08)
        fit_defences('Throat', f); self.assertEqual(len(f.unseen(self.packed(f)).get('iron', ()))//3, 12)


if __name__ == '__main__': unittest.main()
