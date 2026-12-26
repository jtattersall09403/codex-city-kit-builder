"""A pier against a house has a stone head and foot, not two bare ends: three readers named the bare one."""
import sys
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]


class Piers(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        old, had = list(sys.path), {k: sys.modules.pop(k) for k in ('shell', 'skins', 'lime', 'plan', 'wares') if k in sys.modules}; sys.path[:0] = [str(ROOT/'cities/thorn/build'), str(ROOT/'kits/core')]
        try:
            import shell; from lite.mesh import Face, Mesh; cls.shell, cls.Mesh = shell, Mesh; cls.face = Face
        finally:
            sys.path[:] = old
            for k in ('shell', 'skins', 'lime', 'plan', 'wares'): sys.modules.pop(k, None)
            sys.modules.update(had)

    def test_a_band_under_the_top_of_a_leaning_wall_stands_before_it(self):
        m = self.Mesh(); T = np.array([(0., 0.), (6., 0.), (6., 6.), (0., 6.)]); self.shell.frieze(m, T, 10., .78, .50, .035, (0., .1), None, .08)
        self.assertEqual(set(m.parts), {'trim+', 'trim-'})
        self.shell.frieze(self.Mesh(), T, 10., .78, .50, .035, (0., .1), [False]*4, .08)          # a house with no open side has none
        P = np.concatenate([np.asarray(q[0]).reshape(-1, 3) for q in m.parts['trim+']]); front = P[np.abs(P[:, 0]-3) < 3.2]; front = front[front[:, 1] < 1]; wall = -.08*(10-front[:, 2])
        np.testing.assert_allclose(wall-front[:, 1], .035, atol=1e-6)

    def test_a_great_wall_wears_to_its_stone_along_the_stair(self):
        code = """
import numpy as np, plan, landmarks
l = [x for b in plan.buildings().values() for x in b['lots'] if x['id'] == 'ConclaveOne.0'][0]; m, _ = landmarks.shrine('ConclaveOne', l); P = np.concatenate([q[0] for q in m.parts['worn+']]); low = P[P[:, :, 2].argmin(1) == 0][:, 0]
z = np.array([float(plan.street_level(*p[:2])) for p in low]); assert np.ptp(low[:, 2]) > 3, np.ptp(low[:, 2]); assert (np.abs(low[:, 2]-z) < .5).sum() > 12, np.sort(np.abs(low[:, 2]-z))[:20]
"""
        import os, subprocess
        r = subprocess.run([sys.executable, '-c', code], cwd=ROOT/'cities/thorn/build', env={**os.environ, 'PYTHONPATH': f".:{ROOT/'kits/core'}"}, capture_output=True, text=True); self.assertEqual(r.returncode, 0, r.stderr[-900:])

    def test_a_hall_with_its_back_to_a_high_lane_is_not_blank(self):
        code = """
import numpy as np, plan, shell
l = plan.buildings()['MerchantHall']['lots'][0]; m, _ = shell.shell(l); P = np.concatenate([q[0].reshape(-1, 3) for k, v in m.parts.items() if k[-1] == '+' for q in v]); P = P[(P[:, 1] > -91.5) & (P[:, 2] > l['floor']+4.6)]
assert len(np.unique(np.round(P[:, 0]/3.3))) >= 5, len(P); assert P[:, 2].min() > float(plan.street_level(-75., -90.5))+.5
"""
        import os, subprocess
        r = subprocess.run([sys.executable, '-c', code], cwd=ROOT/'cities/thorn/build', env={**os.environ, 'PYTHONPATH': f".:{ROOT/'kits/core'}"}, capture_output=True, text=True); self.assertEqual(r.returncode, 0, r.stderr[-900:])

    def test_a_pier_has_a_head_and_a_foot(self):
        class Wall:
            def at(self, s, h, o=0.): return np.array([s, -o, h])
        m = self.Mesh(); self.shell.leaner(m, Wall(), 0., .62, .42, -.5, 3., .12, 0.); P = np.concatenate([np.asarray(q[0]).reshape(-1, 3) for q in m.parts['ashlar+']]); L = np.concatenate([np.asarray(q[0]).reshape(-1, 3) for q in m.parts['plaster']])
        self.assertGreater(P[:, 2].max(), L[:, 2].max()+.2)                                                       # the head covers its top
        for z in (L[:, 2].max(), .2):                                                                             # and stands proud of it, as the foot does
            near = P[np.abs(P[:, 2]-z) < .25]; self.assertGreater(np.ptp(near[:, 0]), .72*.62)
        N = [np.cross(np.subtract(t[1], t[0]), np.subtract(t[2], t[0])) for q in m.parts['ashlar+'] for t in np.asarray(q[0]).reshape(-1, 3, 3)]; C = [np.asarray(t).mean(0) for q in m.parts['ashlar+'] for t in np.asarray(q[0]).reshape(-1, 3, 3)]
        self.assertTrue(all(n @ (c-np.array([0, .3, c[2]-.05 if n[2] >= 0 else c[2]+.05])) > 0 for n, c in zip(N, C)))  # every face looks out



    def test_road_stones_touch_the_paving(self):
        """Alone on the grass a metre out they read as dropped slabs: three readers named them."""
        src = (ROOT/'cities/thorn/build/harbour.py').read_text(); self.assertIn("('setts+', w*.37+min(out_, .24))", src)

    def test_a_gable_is_framed_to_its_rafters_and_no_higher(self):
        """The back of the merchants' hall was one blank sheet over a lane; a skewed gable must not have a post through its roof."""
        for Q in ([(0, 0), (8, 0), (8, 6), (0, 6)], [(0, 0), (9, 1.5), (8, 7), (0, 6)]):
            Q = np.array(Q, float); sec = lambda d: .8*d; m = self.Mesh(); self.shell.framed(m, Q, 0, (0, 2), .65, sec, 5.); P = np.concatenate([np.asarray(q[0]).reshape(-1, 3) for q in m.parts['wood']]); roof = self.shell.under(Q, 0, (0, 2), .65, sec); a, u = Q[0], (Q[1]-Q[0])/np.hypot(*(Q[1]-Q[0])); s = (P[:, :2]-a) @ u
            self.assertGreater(P[:, 2].max(), 6.5); self.assertTrue(all(z < 5+roof(x)-.03 for x, z in zip(s, P[:, 2])))

    def test_the_solid_of_a_house_starts_from_its_foot(self):
        """A toe went into the stone course of every house: the solid stood a hand behind what is drawn, and the walk's check named five."""
        import subprocess          # apart: scene brings the whole city's modules with it, and other kits have their like
        r = subprocess.run([sys.executable, '-c', FEET], cwd=ROOT/'cities/thorn/build', env={**__import__('os').environ, 'PYTHONPATH': f"{ROOT/'cities/thorn/build'}:{ROOT/'kits/core'}"}, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr[-600:]); n, bare = r.stdout.split(maxsplit=1); self.assertGreater(int(n), 150); self.assertEqual(bare.strip(), '[]')


FEET = """
import numpy as np, plan, scene, shell
from lite.mesh import Mesh
from scipy.spatial import ConvexHull
n = 0; bare = []
for l in [l for b in plan.buildings().values() for l in b['lots']]:
    m = Mesh(); scene.solid(m, l); O, knee = shell.footed(l); H = [ConvexHull(np.asarray(h), qhull_options='QJ').equations for h in m.hulls]
    for i, e in enumerate(l['edges']):
        a, b = O[i], O[(i+1) % len(O)]; L = np.hypot(*(b-a))
        if L < 1 or shell.beside(l, e) is not None or any(d['edge'] == i for d in l['doors']): continue
        out = np.array([(b-a)[1], -(b-a)[0]])/L; p = np.array([*((a+b)/2-out*.03), l['base']-.5]); n += 1
        if not any((q[:, :3]@p+q[:, 3] < .02).all() for q in H): bare.append(l['id'])
print(n, bare)
"""


if __name__ == '__main__': unittest.main()
