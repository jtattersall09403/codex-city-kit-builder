"""The hood over a hearth stays in its outline, and no mortar covers a brick."""
import sys, unittest
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(ROOT/p) for p in ('cities/gideon', 'kits/blackwood', 'kits/core', 'kits/materials')]
from fabric import Fabric
import homestead


class Hood(unittest.TestCase):
    def test_every_brick_stands_proud_of_its_mortar(self):
        for run, cross in ((1.08, .5), (1.61, .676), (2.15, .676)):
            f = Fabric('Home14', profile='game'); homestead.hood(f, run, cross); front = lambda m: [np.asarray(p) for p, *_ in f.faces[m] if len(p) == 4]
            bricks = [p for m in ('smoked', 'fired') for p in front(m) if np.ptp(p[:, 2]) > .05 and np.ptp(p[:, 0]) > .1 and abs(np.cross(p[1]-p[0], p[2]-p[0])[1]) > .8*np.linalg.norm(np.cross(p[1]-p[0], p[2]-p[0]))]
            self.assertGreater(len(bricks), 30)
            bed = [p for p in front('patina') if np.ptp(p[:, 2]) > .04 and np.cross(p[1]-p[0], p[2]-p[0])[1] > 0 and p[:, 2].min() < 2.35 and np.ptp(p[:, 0]) > .5]
            for b in bricks:
                x, y, z = b.mean(0)
                for q in bed:
                    n = np.cross(q[1]-q[0], q[2]-q[0])
                    if q[:, 2].min() < z < q[:, 2].max() and np.ptp(q[:, 2]) > .1: self.assertGreater(y, q[0][1]-((x-q[0][0])*n[0]+(z-q[0][2])*n[2])/n[1])

    def test_nothing_on_the_hearth_side_leaves_the_outline(self):
        f = Fabric('Home14', profile='game'); homestead.hood(f, 1.61, .676); P = np.concatenate([np.asarray(p) for p, *_ in f.faces['smoked']]); self.assertLess(P[:, 1].max(), .76); self.assertLess(abs(P[:, 0]).max(), .73)


if __name__ == '__main__': unittest.main()
