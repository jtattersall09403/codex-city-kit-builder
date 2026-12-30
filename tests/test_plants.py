"""A kit's plants: what grows from earth is a row (lite/plants.py), what climbs or hangs is built in depth (lite/climber.py)."""
import json
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'kits/core'))
from lite import climber, plants  # noqa: E402
from lite.mesh import Face, Mesh  # noqa: E402
from sheets import leaf  # noqa: E402

FERN = dict(id='p1', kind='fern', at=[1., 2., .5], tall=.9, fixture='PlantPot')
POT = [('PlantPot', [1., 2., 0.], .4)]
LOOK = climber.Look(cells=leaf.cells(leaf.Leaf(plants=(*leaf.CLIMBER, 'bush', 'fern', 'ivy', 'bloom'))))


class Rows(unittest.TestCase):
    def test_a_whole_plant_passes(self): self.assertEqual(plants.faults([FERN], POT), [])

    def test_a_pot_with_no_plant_fails(self):
        self.assertIn('no plant in it', plants.faults([], POT)[0]); self.assertEqual(plants.faults([], [('PlantPotEmpty', [0, 0, 0], 1), ('CookPot', [0, 0, 0], 1), ('OilPot', [0, 0, 0], 1)]), [])

    def test_a_plant_of_the_kits_own_fails(self):
        for k in ('TreeWide', 'PotPalm', 'ARGThoShrub', 'IvyHang', 'BloomClimb', 'BananaPalm', 'ReedsTall', 'Hist'): self.assertEqual(plants.grown(k), k != 'PotPalm', k)
        for k in ('TreeRing', 'StreetWall', 'Palmette-Frieze', 'House_12', 'Trestle', 'Bushel', 'HistCarving', 'WestTrunk', 'HistPool'): self.assertFalse(plants.grown(k), k)
        self.assertIn('2 placed', plants.faults([], [('Shrub', [0, 0, 0], 1)]*2)[0])

    def test_kind_and_size(self):
        bad = lambda **k: plants.faults([FERN | k])[0]
        self.assertIn('not one of', bad(kind='rose')); self.assertIn('suits', bad(tall=1.8)); self.assertIn('how tall', bad(tall=None)); self.assertIn('narrower', bad(wide=.6)); self.assertIn('in a pot', bad(kind='tree', tall=5.))
        self.assertIn('`why`', bad(fixture='joint')); self.assertEqual(plants.faults([FERN | dict(fixture='joint', why='the old court, left to grow')]), [])

    def test_an_export_is_read_whole(self):
        with TemporaryDirectory() as d:
            d = Path(d)/'draft'; (d/'rooms/Inn').mkdir(parents=True); (d/'bases.json').write_text(json.dumps({'PlantPot': dict(obnd=[-20, -20, 0, 20, 20, 40])}))
            (d/'refs.jsonl').write_text(json.dumps(dict(key='PlantPot', pos=[700, 700, 0]))+'\n'); (d/'planting.jsonl').write_text(json.dumps(dict(base='X:Cypress', pos=[0, 0, 0]))+'\n')
            (d/'rooms/Inn/room.json').write_text(json.dumps(dict(arrival=[0, 0, 0, 0], refs=[], plants=[FERN | dict(kind='x')]))); self.assertEqual({s: len(b) for s, b in plants.export(d)}, {'outside': 2, 'Inn': 1})
            (d/'planting.jsonl').unlink(); (d/'plants.json').write_text(json.dumps([FERN | dict(at=[700, 700, 38])])); self.assertEqual(plants.export(d)[0], ('outside', []))

    def test_a_stand_in_is_as_big_as_its_row(self):
        for k, v in plants.KINDS.items():
            G, B = plants.stand_in(dict(kind=k, at=[70, 0, 0], tall=v['most']), 70.); P = np.concatenate([G, B]).reshape(-1, 3); self.assertLess(abs(P[:, 2].max()/v['most']-1), .35, k); self.assertLess(np.abs(P[:, 1]).max(), v['spread']*v['most']*.75, k)


class Climbers(unittest.TestCase):
    """Held to what Skyrim's wall ivy measures (docs/plant-kit.md)."""
    def setUp(self):
        self.f = Face((0, 0, 0), (9, 0, 0), (0, 0, 4.5), (9, 0, 4.5)); self.hole = (3.2, 0, 4.3, 2.2)
        self.a, self.b = Mesh(), Mesh(); climber.climb(self.a, self.f, 2.4, LOOK, high=4.3, wide=3.2, holes=[self.hole], seed=4); climber.spill(self.b, self.f, 5., 8.4, LOOK, drop=2.2, seed=6)

    def leaf(self, m): return m.merged()['leaf'][0].reshape(-1, 3, 3)

    def test_it_stands_off_the_wall_in_depth(self):
        for m in (self.a, self.b):
            T = self.leaf(m); lo, hi = np.percentile(-T.reshape(-1, 3)[:, 1], (5, 95)); self.assertGreater(hi-lo, .2); self.assertLess(hi, .75)
            n = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]; tilt = np.degrees(np.arccos(np.abs(n[:, 1]))); self.assertGreater(np.percentile(tilt, 50), 14); self.assertGreater(np.percentile(tilt, 90), 40)

    def test_nothing_is_in_the_wall(self): self.assertLess(self.leaf(self.a).reshape(-1, 3)[:, 1].max(), .03)

    def test_it_costs_what_skyrims_does(self):
        self.assertLess(self.a.count, 2600); self.assertLess(self.b.count, 1900)

    def test_a_door_stays_clear(self):
        P = self.leaf(self.a).mean(1); s0, h0, s1, h1 = self.hole; self.assertLess(((P[:, 0] > s0+.3) & (P[:, 0] < s1-.3) & (P[:, 2] < h1-.35)).sum(), 6)

    def test_a_wall_is_read_as_built(self):
        w = Mesh(); lean = lambda x, z, d=0.: (x, .09*z-d, z); w.quad('plaster', lean(0, 0), lean(8, 0), lean(8, 4), lean(0, 4)); w.quad('door', lean(3.2, 0, .02), lean(4.2, 0, .02), lean(4.2, 2.1, .02), lean(3.2, 2.1, .02)); w.quad('plaster', lean(0, 3.8, .12), lean(8, 3.8, .12), lean(8, 4, .12), lean(0, 4, .12))
        P = {k: v[0].reshape(-1, 3, 3) for k, v in w.merged().items()}; T = np.concatenate(list(P.values())); door = np.concatenate([np.full(len(v), k == 'door') for k, v in P.items()])
        for foot, high in (((3., -.1, 0.), 4.), ((3., .3, 4.), -4.)):
            f, holes, over = climber.wall(T, foot, (0, -1, 0), 4., high, door); self.assertAlmostEqual(f.at(2, 3)[1], .27, delta=.02); self.assertLess(abs(f.at(0, 0)[0]-1.), .01); self.assertAlmostEqual(over, .12, delta=.03)
            self.assertEqual(len(holes), 1); self.assertLess(np.abs(np.array(holes[0])-(2.2, 0, 3.2, 2.1)).max(), .25)

    def test_the_same_seed_is_the_same_plant(self):
        m = Mesh(); climber.climb(m, self.f, 2.4, LOOK, high=4.3, wide=3.2, holes=[self.hole], seed=4); self.assertTrue(np.array_equal(self.leaf(m), self.leaf(self.a)))


    def test_a_plant_over_a_slot_and_a_reed_under_a_deck_are_found(self):
        flat = lambda x0, x1, z: [[(x0, 0, z), (x1, 0, z), (x1, 4, z)], [(x0, 0, z), (x1, 4, z), (x0, 4, z)]]
        T = np.array(flat(0, 2, 0.)+flat(2, 4, -1.)); rows = [dict(id='on', at=[1., 1.5, .05]), dict(id='over', at=[3., 1.5, 0.]), dict(id='off', at=[9., 1., 0.])]
        out = dict(plants.unfounded(rows, T)); self.assertEqual(set(out), {'over', 'off'}); self.assertAlmostEqual(out['over'], 1., places=3); self.assertIsNone(out['off'])
        over = plants.roofed(np.array(flat(0, 2, .5))); self.assertTrue(over(1, 2, 0)); self.assertTrue(over(2.2, 2, 0)); self.assertFalse(over(3, 2, 0)); self.assertFalse(over(1, 2, .6))


if __name__ == '__main__':
    unittest.main()
