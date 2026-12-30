"""The hole code of kits/core/lite/water.py: every size it offers fits, and its own lip and basin never stand in the water."""
import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'kits/core'))
import numpy as np
from lite import water, water_own

CASES = [(1.5, .6, 1.), (2., .3, .5), (3.5, .28, .9), (3.5, .9, 1.2), (6., 1.5, 2.), (12., 4., 6.), (12., 2., 3.), (30., 8., 4.), (60., 8., 3.)]


class Falls(unittest.TestCase):
    def test_fits(self):
        for a in CASES:
            f = water.fall(*a); h = f.hole; self.assertEqual(f.say, [], a); self.assertLess(h['under'], a[1], a); self.assertGreater(h['under'], 0, a); self.assertLess(h['notch'], h['sheet']); self.assertLessEqual(f.draws, 60)
            self.assertEqual(water.faults(f.put(), f.still), [], a)

    def test_stone_stands_clear(self):
        for a in CASES:
            f = water.fall(*a); m = f.lip('s'); m.add(f.basin('s')); self.assertEqual(f.through(m), [], a)

    def test_curtain_and_tiers(self):
        f = water.curtain(20, 3, 14); self.assertLessEqual(f.draws, 60); self.assertEqual(f.through(f.lip('s')), [])
        for t, _ in water.tiers([6, 7, 9], 1.5, 2): self.assertEqual(t.say, [])

    def test_stone_in_the_water_is_found(self):
        f = water.fall(3.5, .9, 1.2); m = f.basin('s'); m.box('s', (0, -.6, -2), (3, .8, .3)); self.assertTrue(f.through(m))
        self.assertTrue(f.through(m.__class__().add(m, (5, 5, 1), np.pi/2), (5, 5, 1), 90))

    def test_never_a_shut_piece(self):
        self.assertFalse([n for a in CASES for n, *_ in water.choices(*a) if water.HELD[n].get('shut')])

    def test_turned(self):
        f = water.fall(3.5, .9, 1.2); r = f.put((10, 20, 3), 90)[1]; self.assertAlmostEqual(r['at'][0], 10-f.rows[1]['at'][1], 3); self.assertAlmostEqual(r['at'][1], 20, 3)

    def test_speed_is_the_measured(self):
        """Tiles a second times metres a tile is the piece's measured speed, on the lattice itself."""
        for n in ('fxwaterfallthin512x128', 'fxwaterfallbodytall', 'fxwaterfallthinleak', 'fxrapids'):
            for s in water.lattices(water.row(n)):
                P, V = s['P'][:, 3], s['UV'][:, 3, 1]; d = np.linalg.norm(np.diff(P, axis=0), axis=1)[2:]/np.diff(V)[2:]; got = d*abs(s['v'][0])/s['v'][1]*water.U; self.assertLess(abs(np.median(got)/s['speed']-1), .05, (s['name'], np.median(got), s['speed']))

    def test_still(self):
        s = water.pool([(0, 0), (4, 0), (4, 4), (0, 4)], 0, 6); self.assertEqual(s['how'], 'plane'); self.assertFalse(s['deep_enough'] and s['wet'] < 6)
        r = water.rising([(0, 0), (4, 0), (4, 9), (0, 9)], -8, -6, -1, 30); self.assertGreaterEqual(r['wet'], 7); self.assertIn('way_out', r)


    def test_our_own(self):
        O = water_own; Z = (0, 0, 0)
        for c in (O.channel([Z, (0, -9, 0)], 1, .18, 'a'), O.channel([Z, (0, -5, 0), (4, -5, -.1)], 1, .3, 'b'), O.chute([Z, (0, -6, -3)], 1.2, .2, 'c')): self.assertEqual(c.through(c.trough('s')), [], c.rows[0]['model'])
        for c in (O.sap([Z, (0, -3, 0)], .3, 'e'), O.wet_wall([(0, 0, 3), Z], .6, 'g')):
            for s in c.rows[0]['sheets']: self.assertEqual(s['v'][0], 1)


class Files(unittest.TestCase):
    def test_written_and_read_back(self):
        import os, tempfile
        ny = Path(os.environ.get('NIFLY', Path(__file__).resolve().parents[1]/'work/scratch/nifly'))
        if not (ny/'build/libnifly.a').exists(): self.skipTest('nifly is not built')
        O = water_own; R = [c.rows[0] for c in (O.channel([(0, 0, 0), (0, -9, 0)], 2, .6, 'a'), O.chute([(0, 0, 0), (0, -6, -3)], 1.2, .2, 'c'), O.sap([(0, 0, 0), (0, -3, 0)], .3, 'e'), O.wet_wall([(0, 0, 3), (0, 0, 0)], .6, 'g'))]
        self.assertIn('wet', R[0])
        with tempfile.TemporaryDirectory() as d: got = O.write(R, d); self.assertEqual(len(list(Path(d).glob('*.nif'))), 4); self.assertEqual(got['a']['record'], 'ACTI'); self.assertEqual(got['e']['record'], 'MSTT')

    def test_tracks_close(self):
        for s in water_own.chute([(0, 0, 0), (0, -6, -3)], 1.2, .2, 'c').rows[0]['sheets']:
            for d, t, v, even in water_own.tracks(s): self.assertAlmostEqual((v[-1]-v[0]) % 1, 0)

    def test_a_trickle_starts_at_its_lip(self):
        for f in (water.leak(2.4), water.leak(3.9), water.fall(2.5, .5, 1.)):
            for q in water.lattices(f.rows[0]): self.assertGreater(q['P'][0][:, 1].min(), -.05); self.assertLess(q['P'][-1][:, 1].mean(), q['P'][0][:, 1].mean())

    def test_a_trickle_is_still_seen_where_it_lands(self):
        for d in (1.8, 2.7, 4.):
            f = water.leak(d); q = water.lattices(f.rows[0])[0]; Z = q['P'][:, 6, 2]; self.assertGreater(float(np.interp(d, -Z, q['A'].max(1))), .1, d)

    def test_a_drip_and_its_ring_are_one(self):
        D = water.drawn(water.drip(2., True, .5).put((4, 5, 3), 0.))['drops']; e = [d for d in D if d.get('pulse')]; self.assertEqual(len(e), 1); self.assertEqual(e[0]['drip']['at'], [d for d in D if d['kind'] == 'drip'][0]['at'])

    def test_what_falls_into_rising_water_ends_there(self):
        s = water.rising([(-1, -2), (1, -2), (1, 1), (-1, 1)], .05, .2, 1.3, 45.); ring = dict(water.row('fxdripssplash01', (0, -.9, .2)), rides=[1.1, 45.]); W = water.drawn([*water.leak(2.2, False).put((0, 0, 2.4), 0.), ring], [s])['sheets']
        self.assertTrue(any(w.get('over') == [.2, 1.1, 45.] for w in W)); self.assertTrue(any(w.get('rise') == [1.1, 45.] and 'over' not in w and 'splash' in w['name'] for w in W))


if __name__ == '__main__': unittest.main()
