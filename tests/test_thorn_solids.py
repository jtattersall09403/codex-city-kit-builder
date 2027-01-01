"""Thorn's solids stand where its stones are drawn: no unseen wall, no floor a foot goes through, no tall block round low goods."""
import importlib, math, sys, unittest
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; HERE = ROOT/'cities/thorn/build'


def tris(m): return np.concatenate([np.asarray(p)[:, [0, 1, 2, 0, 2, 3]].reshape(-1, 3, 3) if np.shape(p)[1] == 4 else np.asarray(p) for v in m.merged().values() for p in (np.asarray(v[0]).reshape(-1, *np.shape(v[0])[-2:]),)]).astype('f4')


class Solids(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """Thorn's own modules, and the names given back: other kits have files of the same names."""
        names = [p.stem for p in HERE.glob('*.py')]; old, had = list(sys.path), {k: sys.modules.pop(k, None) for k in names}; sys.path[:0] = [str(HERE), str(ROOT/'kits/core')]
        try: cls.marks, cls.dress, cls.streets = (importlib.import_module(k) for k in ('landmarks', 'dress', 'streets')); cls.stair = cls.streets.ascent()[0]; cls.paved = [m for k, m in cls.streets.build()[0].items() if k.startswith('Pave')]; cls.nature, cls.wares, cls.scene, cls.bridge = importlib.import_module('nature'), importlib.import_module('wares'), importlib.import_module('scene'), importlib.import_module('harbour').bridge()[0]
        finally:
            sys.path[:] = old
            for k, v in had.items():
                sys.modules.pop(k, None)
                if v is not None: sys.modules[k] = v

    def tops(self, m, P, solid=True):
        """Height of the first thing under each point, among the solids or among what is drawn."""
        from lite import collide, faces
        T = np.concatenate(collide.surface(m.boxes, m.hulls)).astype('f4') if solid else tris(m); P = np.array([[*p, 30.] for p in P], 'f4')
        d = faces._scene(T).run(P, np.tile(np.array([0, 0, -1], 'f4'), (len(P), 1)), query='DISTANCE'); return np.where(d < 60, 30-d, -99.)

    def test_the_cistern_has_no_unseen_corners(self):
        m = self.marks.cistern(); P = [(x, y) for x in (-3.1, 3.1) for y in (-3.1, 3.1)]; self.assertTrue((self.tops(m, P) < 0).all()); self.assertAlmostEqual(self.tops(m, [(3.1, 0)])[0], .8, 1)

    def test_the_pool_has_a_floor_and_a_rim(self):
        m = self.marks.pool(); A = np.arange(.4, 6.2, .7); A = A[np.abs(np.sin(A)*5) > 1.5]
        z = self.tops(m, [(4*math.cos(a), 4*math.sin(a)) for a in A]); self.assertTrue(((z > -.2) & (z < .12)).all(), z)          # ankle deep in water at .12
        z = self.tops(m, [(5.75*math.cos(a), 5.75*math.sin(a)) for a in A]); self.assertTrue((np.abs(z-.42) < .05).all(), z)

    def test_no_ground_comes_through_the_flags_by_the_pool(self):
        q = np.load(ROOT/'cities/thorn/draft/land.npz'); from scipy.interpolate import RegularGridInterpolator as R; G = R((q['y'][::-1], q['x']), q['z'][::-1]/70); m = self.marks.pool(); at = np.array([-35.1, -54.4])
        P = np.array([(x, y) for x in np.arange(-42.1, -41, .15) for y in np.arange(-58.2, -55.7, .25)]); land = G((P[:, 1]*70+170762.2, P[:, 0]*70+213176.3)); top = np.maximum(9.05, 9+self.tops(m, P-at, False)); self.assertTrue((land < top).all(), P[land >= top])

    def test_a_parapet_and_a_cart_are_solid_no_further_than_they_are_drawn(self):
        q = {k: m for k, m in self.bridge.items()}; P = [(x, y) for x in np.arange(-12, 36, 1.3) for y in (-97.08, -90.92)]; n = 0
        for i, m in q.items():
            s, d = self.tops(m, P), self.tops(m, P, False); k = (s > 2) & (d > 2) & (d < 4.6); n += k.sum(); self.assertLess((s-d)[k].max(), .12, i)
        self.assertGreater(n, 30); m = self.wares.cart(); self.assertLess(self.tops(m, [(0, -1.)])[0], 0); self.assertGreater(self.tops(m, [(.373, -1.)])[0], .4)

    def test_no_wall_of_the_hill_is_smeared(self):
        """A sheet drawn across a face that looks another way is pulled into streaks: under a third of its stone's own size."""
        bad = 0.
        for m in self.paved:
            for v in [m.merged()['ashlar']] if 'ashlar' in m.parts else ():
                P, U = (np.asarray(q)[:, [0, 1, 2, 0, 2, 3]].reshape(-1, 3, np.shape(q)[-1]) if np.shape(q)[1] == 4 else np.asarray(q) for q in v[:2]); a, b, u, w = P[:, 1]-P[:, 0], P[:, 2]-P[:, 0], U[:, 1]-U[:, 0], U[:, 2]-U[:, 0]
                A, B = np.linalg.norm(np.cross(a, b), axis=1)/2, abs(u[:, 0]*w[:, 1]-u[:, 1]*w[:, 0])/2*self.streets.TILE['ashlar']**2; bad += A[(B < .35*A) & (A > .02)].sum()
        self.assertLess(bad, 1.)

    def test_nothing_stands_on_the_pools_water(self):
        import json
        rows = [b for s in json.loads((ROOT/'cities/thorn/draft/dressing.json').read_text())['spaces'] for b in s['built']]; self.assertGreater(len(rows), 200)
        self.assertEqual([b['id'] for b in rows if math.dist(b['at'][:2], (-35.1*70+213176.3, -54.4*70+170762.2)) < 6.*70], [])          # its floor is solid, and is no paving

    def test_a_root_is_one_skin(self):
        """Pieces of root set end to end opened black notches at each bend: every edge but the two end rings is shared."""
        from collections import Counter
        nature = self.nature; m = type(self.wares.cart())(); nature.limb(m, [(0, 0, 2), (2, 0, 2.2), (4, 1, 1), (6, 3, -1)], [1., .8, .5, .2], 7, knots=.15)
        P = np.asarray(m.merged()['bark'][0]); P = np.round(np.asarray([t for q in P for t in ((q,) if len(q) == 3 else (q[[0, 1, 2]], q[[0, 2, 3]]))]), 3)
        E = Counter(tuple(sorted((tuple(t[i]), tuple(t[(i+1) % 3])))) for t in P for i in range(3)); self.assertEqual(sum(v == 1 for v in E.values()), 14); C = P.mean((0, 1)); n = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]); first = np.abs(P.mean(1)[:, 0]) < 1.4
        self.assertGreater(((n*(P.mean(1)-[1, 0, 2.1])).sum(1)[first] > 0).mean(), .9)          # and looks outward

    def test_finer_shapes_move_no_goods(self):
        """A finer step once shifted 35 sets of goods in eight spaces: what is fitted afterwards is unseen by whatever looks for free ground, and leaves no part of an odd name behind."""
        scene = self.scene; from lite import faces
        m = type(self.wares.cart())(); q = lambda k, z: m.quad(k, (0, 0, z), (1, 0, z), (1, 1, z), (0, 1, z)); [q(k, z) for k, z in (('trim', 0), ('trim-', 1), ('trim+', 2))]; seen = lambda: sorted({float(t[0, 2]) for t in faces.world({'a': m}, [('a', (0, 0, 0), 0., 1., '')], ())[0]})
        self.assertEqual(seen(), [0, 1]); scene.fitted(m); self.assertEqual(seen(), [0, 2]); self.assertEqual(list(m.parts), ['trim'])

    def test_what_a_basket_holds_stays_inside_it(self):
        for r, h in ((.3, .4), (.27, .34), (.2, .26)):
            for seed in range(6):
                q = self.wares.basket('salt', r, h, False, seed).merged(); P = np.asarray(q['wares'][0]).reshape(-1, 3); W = np.asarray(q['wicker'][0]).reshape(-1, 3) if 'wicker' in q else P[:0]
                low = P[(P[:, 2] > h*.7) & (P[:, 2] < h*.95)]; self.assertLess(np.hypot(*low[:, :2].T).max(), r*(.91 if r > .22 else .83), (r, seed))

    def test_a_cheek_of_the_claims_stair_is_no_higher_than_it_is_drawn(self):
        m = self.stair; P = [(x, y) for x in (-65.5, -56.6) for y in np.arange(-97.6, -66, .7)]; s, d = self.tops(m, P), self.tops(m, P, False); self.assertGreater((d > 0).sum(), 40); self.assertLess((s-d)[d > 0].max(), .12)

    def test_goods_behind_a_stall_are_carried_at_every_step(self):
        for trade in ('general', 'pots', 'cook'):
            m, _ = self.dress.stock(trade, np.random.default_rng(3))
            for i in range(3): self.assertAlmostEqual(self.tops(m, [(-.62, .86-.30+i*.30-.05)])[0], .235+i*.24, 1, trade)
        m, _ = self.dress.stock('rope', np.random.default_rng(3)); self.assertLess(self.tops(m, [(-.62, .86)])[0], .4)          # coils on the paving: no block as high as a table


if __name__ == '__main__': unittest.main()
