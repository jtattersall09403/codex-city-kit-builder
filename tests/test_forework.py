"""The gate stair climbs between two first-build flank walls. A lean-to backs onto one."""
import json
import math
from pathlib import Path
import sys
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
for directory in ('kits/core', 'kits/blackwood', 'kits/materials', 'cities/gideon',
                  'targets/skyrim-argonia', 'review'):
    sys.path.insert(0, str(ROOT/directory))

import breach
import castle
import compose
import keep_parts
import reedcourt
from fabric import Fabric

SCALES = json.loads((ROOT/'kits/materials/scales.json').read_text())


def setUpModule():
    """`register` here is the target's, whatever test ran before: tools/ has another of the same name."""
    sys.modules.pop('register', None); sys.path.insert(0, str(ROOT/'targets/skyrim-argonia'))


def placed(rows, library, lod=0):
    stock = {}
    for key, x, y, z, a, group, *scale in rows:
        if key not in stock:
            part = Fabric(key, lod)
            library[key](part)
            stock[key] = np.vstack([v[:, :3] for v in part.pack(SCALES).values()])
        p = stock[key]*scale
        c, s = math.cos(a), math.sin(a)
        yield key, group, np.c_[p[:, 0]*c-p[:, 1]*s+x, p[:, 0]*s+p[:, 1]*c+y, p[:, 2]+z]


class Forework(unittest.TestCase):
    def test_unseen_run_hand_and_bay_count(self):
        library = {}
        keep_parts.register_parts(library)
        for run, rise, reach, west, east in (
                (11.2, 4.2, .6, ('RuinTooth', 'RuinFall'), ('RuinLoophole', 'RuinRake')),
                (14.9, 5.5, 2.3, ('RuinGate', 'RuinRake', 'RuinBreach'), ('RuinFall', 'RuinScarp', 'RuinTooth'))):
            rows = []
            keep_parts.forework(compose.Group(rows, 'Trial', (3, -7, 2)), run, rise, west, east, reach=reach)
            self.assertEqual(len(rows), 2*(len(west)+len(east)))
            self.assertEqual([r[0] for r in rows[::2]], [*west, *east])
            for lod in (0, 1):
                for side in (-1, 1):
                    spans = []
                    for key, _, p in placed(rows, library, lod):
                        p = p-[3, -7, 2]
                        if p[:, 0].mean()*side < 0:
                            continue
                        # Nothing enters the walk between the inner cheek faces.
                        self.assertGreater(abs(p[:, 0]).min(), 2.0055)
                        if key == 'Scarp':
                            self.assertAlmostEqual(p[:, 2].max(), rise, delta=.03)
                            self.assertLess(p[:, 2].min(), -.25)
                            spans.append((p[:, 1].min(), p[:, 1].max()))
                            # Battered face and pilasters look away from the flight.
                            self.assertGreater(abs(p[:, 0]).max(), 2.95+.9)
                        else:
                            self.assertGreater(p[:, 2].max(), rise+.99)
                            self.assertLess(p[:, 2].min(), rise-.7)
                    spans.sort()
                    self.assertAlmostEqual(spans[0][0], -reach, delta=.004)
                    self.assertAlmostEqual(spans[-1][1], run-.98, delta=.004)
                    for (_, b), (c, _) in zip(spans, spans[1:]):
                        # Bedded ends lap a few millimetres. They never open.
                        self.assertGreaterEqual(b, c)
                        self.assertLess(b-c, .012)
        for bad in (dict(rise=6.), dict(run=7.), dict(west=()), dict(west=('RuinFall',)), dict(offset=2.5), dict(thin=.6)):
            args = dict(run=9.6, rise=4.8, west=('RuinScarp', 'RuinBreach'), east=('RuinRake', 'RuinFall'))
            args.update(bad)
            with self.assertRaises(ValueError):
                keep_parts.forework(compose.Group([], 'Bad'), **args)

    def test_giovesse_hut_backs_onto_first_build(self):
        rows, library, homes = [], {}, []
        keep_parts.register_parts(library)

        def at(x, y, a, group, z=2.6):
            return compose.Group(rows, group, (x, y, z), a)
        castle.flanks(at(0, -19.6, 0, 'Giovesse stair', 13.2))
        import register
        cx, cy = register.place(104, 34, 'Giovesse')
        import hamlet
        hamlet.hamlet(library, None, lambda x, y, a, g, z=2.6: at(x-cx, y-cy, a, g, z), lambda *a: None, homes,
                      lambda *a: None)
        library.update(reedcourt.variants)
        hut = next(h for h in homes if h['name'] == 'Giovesse hut 3')
        self.assertFalse([r for r in rows if r[0] in ('StairWing', 'StairWingLeft')])
        parts = list(placed([r for r in rows if r[5] in ('Giovesse stair', 'Giovesse hut 3') and r[0] in library], library))
        scarp = np.vstack([p for k, g, p in parts if k == 'Scarp' and p[:, 0].mean() < 0])
        home = np.vstack([p for k, g, p in parts if g == 'Giovesse hut 3' and k.startswith('LeanReed')])
        back = hut['bearing'][0]-cx
        # The plate stands 0-40 mm off the pilaster face on its own posts.
        self.assertLess(back-.083, scarp[:, 0].min())
        self.assertGreater(back-.083, scarp[:, 0].min()-.04)
        # No masonry belongs to the hut. Its whole length lies on the flank wall.
        part = Fabric(hut['kit'], 0)
        library[hut['kit']](part)
        self.assertFalse({'oldstone', 'splash'} & set(part.faces))
        walls = [(k, p) for k, g, p in parts if k in breach.WALLS and p[:, 0].mean() < 0]
        low, high = home[:, 1].min(), home[:, 1].max()
        self.assertGreater(low, min(p[:, 1].min() for _, p in walls))
        self.assertLess(high, max(p[:, 1].max() for _, p in walls))
        ridge = home[home[:, 0] > back-.3][:, 2].max()
        for key, p in walls:
            n = len(breach.WALLS[key])
            edges = np.linspace(p[:, 1].max(), p[:, 1].min(), n+1)
            for top, a, b in zip(breach.WALLS[key], edges, edges[1:]):
                if b < high and a > low:
                    self.assertGreater(18+top, ridge)
        # The stair foot stays where the road meets it.
        self.assertEqual([round(v, 3) for v in hut['doors'][0][:2]],
                         [round(cx-3.798-3.288-.081, 3), round(cy-18.472, 3)])


if __name__ == '__main__':
    unittest.main()
