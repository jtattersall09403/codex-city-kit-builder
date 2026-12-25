"""Thorn's paving has no slit between two streets."""
import importlib.util
import sys
import unittest
from pathlib import Path
import shapely as sh
ROOT = Path(__file__).resolve().parents[1]


class Closed(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """By its path: another kit has a streets.py too."""
        old, had = list(sys.path), {k: sys.modules.pop(k, None) for k in ('ground', 'plan', 'streets')}
        sys.path[:0] = [str(ROOT/'cities/thorn/build'), str(ROOT/'kits/core')]
        try:
            spec = importlib.util.spec_from_file_location('thorn_streets', ROOT/'cities/thorn/build/streets.py'); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
        finally:
            sys.path[:] = old
            for k, v in had.items():
                sys.modules.pop(k, None)
                if v is not None: sys.modules[k] = v
        cls.closed = staticmethod(m.closed); cls.m = m

    def test_a_slit_is_paved_and_a_gap_is_left(self):
        slit = self.closed(sh.box(0, 0, 2, 5) | sh.box(2.1, 0, 4, 5), sh.Polygon()); self.assertAlmostEqual(slit.area, 20, 2)
        gap = self.closed(sh.box(0, 0, 2, 5) | sh.box(2.6, 0, 4, 5), sh.Polygon()); self.assertAlmostEqual(gap.area, 17, 2)

    def test_never_over_another_paving(self): self.assertAlmostEqual(self.closed(sh.box(0, 0, 2, 5) | sh.box(2.1, 0, 4, 5), sh.box(2, 0, 2.1, 5)).area, 19.5, 2)

    def test_a_retaining_wall_has_sides(self):
        """The cut end of a bank is closed by a side face, or it stands as a sheet past a house's corner."""
        import numpy as np
        g, e = self.m.G, dict(self.m._edge); self.m.G = lambda x, y: 10+4*np.asarray(x, float); self.m._edge['solid'] = sh.box(50, 50, 51, 51)
        try: m = self.m.Mesh(); self.m.bank(m, sh.box(0, 0, 2, 4))
        finally: self.m.G = g; self.m._edge.clear(); self.m._edge.update(e)
        P = np.concatenate([r[0] for r in m.parts['ashlar']]); n = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None]+1e-9
        self.assertGreater(int((np.abs(n[:, 2]) < .01).sum()), 6)


class Boats(unittest.TestCase):
    def test_no_water_shows_through_a_ship(self):
        """The deck once ended short of the bow, and a slit ran under the rail: the sea showed there from the quay."""
        import numpy as np
        old, names = list(sys.path), ('props', 'rigging', 'wares', 'walls', 'rig', 'skins', 'ground', 'plan', 'settle', 'lime', 'paint'); had = {k: sys.modules.pop(k, None) for k in names}
        sys.path[:0] = [str(ROOT/'cities/thorn/build'), str(ROOT/'kits/core')]
        try: from lite import faces; import props
        finally:
            sys.path[:] = old
            for k, v in had.items():
                sys.modules.pop(k, None)
                if v is not None: sys.modules[k] = v
        for L, B, D, rig in ((13.5, 4., 1.9, 1), (5.2, 1.35, .55, 0)):
            T = np.concatenate([r[0] for k, rows in props.boat(L, B, D, rig).parts.items() if k != 'wares' for r in rows])          # the hull, not what lies in it
            S = faces._scene(T)
            X, Y = np.meshgrid(np.linspace(-L/2, L/2, 200), np.linspace(-B/2, B/2, 80)); o = np.stack([X.ravel(), Y.ravel(), np.full(X.size, 30.)], 1).astype('f4')
            s = np.linspace(-1, 1, 9); o = o[abs(o[:, 1]) < np.interp(o[:, 0]/(L/2), s, B/2*(1-abs(s)**2.6)**.7)*.97]; h = S.run(o, np.tile([0, 0, -1.], (len(o), 1)).astype('f4'))
            up = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0])[:, 2]; self.assertFalse(((h < 0) | ((up[h] <= 0) & (T[h, :, 2].mean(1) < D*1.1))).any())


class Edges(unittest.TestCase):
    def setUp(self):
        self.old, names = list(sys.path), ('paddies', 'walls', 'plan', 'ground', 'skins', 'lime', 'harbour', 'streets', 'props', 'wares', 'rig', 'rigging', 'uses', 'shell', 'scene', 'fort', 'settle', 'landmarks', 'nature'); self.had = {k: sys.modules.pop(k, None) for k in names}
        sys.path[:0] = [str(ROOT/'cities/thorn/build'), str(ROOT/'kits/core')]

    def tearDown(self):
        sys.path[:] = self.old
        for k, v in self.had.items():
            sys.modules.pop(k, None)
            if v is not None: sys.modules[k] = v

    def test_no_land_climbs_the_face_of_the_wall(self):
        """The north wall had green spikes 5 m up its face: the hill behind it, one post of the land's grid away."""
        import numpy as np, paddies
        z = np.array([[1., 1, 1, 1], [1, 1.2, 1, 1], [12, 14, 11, 9], [20, 20, 20, 20]]); out = paddies.beside(z, z > 5); self.assertTrue((out[2] <= 1.5+1e-9).all()); self.assertTrue((out[[0, 1, 3]] == z[[0, 1, 3]]).all())

    def test_no_field_water_hangs_over_the_field_below(self):
        """Two rice terraces a step apart: the upper one's water once ran past its bank, with a black gap under it."""
        import numpy as np, paddies
        bank = lambda d: np.interp(d, [-1.2, .8, 2.4, 4.4], [-.32, .34, .34, -1.5])          # metres out from the edge of the bed: bed, bank, the fall to the next field
        q = sh.box(0, 0, 14, 10); land = lambda x, y: 5+bank(np.where(sh.contains_xy(q, x, y), -1, 1)*sh.distance(q.exterior, sh.points(x, y))); rows = [(q.buffer(1.1), 5., 'full')]
        self.assertLess(paddies.hanging(paddies.shored(rows, land), land), 2.); self.assertGreater(paddies.hanging([(q.buffer(4.), 5., 'full')], land), 40)          # of 48 m of edge: the corners

    def test_the_lining_of_a_gate_faces_its_passage(self):
        import numpy as np, walls
        from lite import faces
        m = walls.pylon(13.2, 7.4, 17.5, .62, 1.6, arch=(4.6, 7.4), through=True, cap=1.25); T = np.concatenate([r[0] for k, rows in m.parts.items() if k != 'worn' for r in rows]); S = faces._scene(T); a = np.linspace(0, 6.28, 90); d = np.stack([np.cos(a), .3*np.sin(a), .5*np.sin(a)+.2], 1); d = d[abs(d[:, 0]) > .5]
        hit = S.run(np.tile([0, 0, 2.5], (len(d), 1)).astype('f4'), d.astype('f4')); self.assertTrue((hit >= 0).all()); N = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); self.assertTrue(((N[hit]*d).sum(1) < 0).all())

    def test_a_parapet_over_a_very_short_side_stays_inside_the_house(self):
        """The granary's corner: a side of two centimetres came out the other way round, and a yard of parapet hung over the street."""
        import numpy as np, shell
        P = np.array([[-44.08, -106.42], [-36.99, -102.92], [-36.48, -102.0], [-39.0, -102.0], [-39.0, -93.93], [-39.02, -93.92]]); I = shell.tuck(P, .34)
        for i in range(len(P)): self.assertGreaterEqual((I[(i+1) % 6]-I[i]) @ (P[(i+1) % 6]-P[i]), -1e-9, i)

    def test_no_stall_stands_in_a_lamp_or_a_wall(self):
        """A buyer's stall in the Market stood with a lamp post through its table."""
        import plan, scene as m
        from lite.mesh import Mesh
        class P: pass
        p = P(); at = (-49., -52.); z = float(plan.street_level(*at)); wall = Mesh(); wall.box('plaster', (0, 0, 0), (6, .3, 3), 0); stall = Mesh(); stall.box('wood', (0, 0, 0), (3.6, 2.9, 2.2), 0)
        p.pieces = dict(Stall=stall, Wall=wall); p.refs = [('Stall', (*at, z), 0., 1.), ('Wall', (at[0], at[1]+1.45, z), 0., 1.)]; m.RILL.clear(); m.free(p); self.assertLess(p.refs[0][1][1], at[1]-.1); self.assertLess(abs(p.refs[0][1][1]-at[1]), 1.3)

    def test_no_tread_climbs_across_a_door(self):
        """Four doors on the stair lanes stood up to 90 cm behind the treads, and a cheek of the claims stair crossed a fifth."""
        import numpy as np, streets
        from lite import faces
        out = streets.build(); out = out[0] if isinstance(out, tuple) else out; S = faces._scene(np.concatenate([r[0] for m in out.values() for rows in m.parts.values() for r in rows])); at = list(streets.sills()); self.assertGreaterEqual(len(at), 4)
        for _, z, q, f, n, w in at:
            P = np.array([[*(q+n*o+f*s), z+2.] for o in (.15, .5, .9) for s in (-.6, 0, .6)], 'f4'); np.testing.assert_allclose(2.-np.asarray(S.run(P, np.tile([[0, 0, -1.]], (9, 1)).astype('f4'), query='DISTANCE')), 0, atol=.01)
        for a, b, z in streets.crossed(1):
            m = streets.ascent()[0]; T = np.concatenate([r[0] for rows in m.parts.values() for r in rows]); h = faces._scene(T).run(np.array([[-56.6, (a+b)/2, z+2.]], 'f4'), np.array([[0, 0, -1.]], 'f4'), query='DISTANCE'); self.assertAlmostEqual(float(h[0]), 2., 2)

    def test_thorn_leaves_the_fort_to_its_own_session(self):
        import plan
        self.assertFalse([k for k, b in plan.city().items() if b['district'] == 'FortThornmoth']); self.assertTrue(plan.away((-245, -35))); self.assertFalse(plan.away((-170, -55)))


if __name__ == '__main__': unittest.main()
