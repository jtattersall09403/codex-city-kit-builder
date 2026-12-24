"""Each Giovesse hut door has a level landing and a clear straight approach."""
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

import door_pairs
import reedcourt
import roomcheck
from fabric import Fabric, around
from headroom import STEP

SCALES = json.loads((ROOT/'kits/materials/scales.json').read_text())


def setUpModule():
    """`register` here is the target's, whatever test ran before: tools/ has another of the same name."""
    sys.modules.pop('register', None); sys.path.insert(0, str(ROOT/'targets/skyrim-argonia'))


def hamlet(layout=None):
    rows, library, homes = [], {}, []

    def at(x, y, a, group, z=2.6):
        def add(key, u=0, v=0, w=0, b=0, sx=1, sy=1, sz=1):
            i, j = around(u, v, a)
            rows.append((key, x+i, y+j, z+w, a+b, sx, sy, sz))
        return add
    reedcourt.place(library, at, lambda *a: None, homes, lambda *a: None, layout)
    if layout is not None:
        return rows, homes
    triangles = []
    for key, x, y, z, a, sx, sy, sz in rows:
        if key not in library:
            continue
        part = Fabric(key)
        library[key](part)
        p = np.vstack([v[:, :3] for v in part.pack(SCALES).values()])*[sx, sy, sz]
        c, s = math.cos(a), math.sin(a)
        triangles.append(np.c_[p[:, 0]*c-p[:, 1]*s+x, p[:, 0]*s+p[:, 1]*c+y, p[:, 2]+z])
    return np.concatenate(triangles).reshape(-1, 3, 3).astype('f'), homes


class HutLandings(unittest.TestCase):
    def test_three_doors_pass_the_street_side_sweep(self):
        triangles, homes = hamlet()
        self.assertEqual(len(homes), 3)
        lines = {h['name']: door_pairs.outside('Leaf', h['doors'][0])['approach'] for h in homes}
        body = roomcheck.direct(triangles, lines)
        floor = door_pairs.ground(triangles, lines)
        for name in lines:
            self.assertTrue(body[name]['clear'], (name, body[name]['contacts'][:1]))
            # Leave 40 mm in hand under one actor step for the uneven flags.
            self.assertLess(abs(floor[name]), STEP-.04, name)

    def test_neighbouring_screens_close_on_each_other(self):
        # Two outshuts on one wall share a party line. No slot is left between them.
        first, second = [(h['x'], h['width']) for h in reedcourt.huts()[:2]]
        gap = (second[0]-second[1]/2)-(first[0]+first[1]/2)
        self.assertLess(gap, -.08)
        self.assertGreater(gap, -.14)


class HutLayout(unittest.TestCase):
    """The hut table is site data. The kit places any layout it is given."""
    def test_gideon_reads_its_site_file(self):
        plan = json.loads((ROOT/'cities/gideon/reedcourt.json').read_text())['huts']
        self.assertEqual([h['name'] for h in reedcourt.huts()], [h['name'] for h in plan])
        self.assertEqual(reedcourt.huts()[2]['yaw'], -math.pi/2)
        self.assertIs(type(reedcourt.huts()[0]['yaw']), int)

    def test_unseen_arrangement(self):
        # Four huts: a pair packed on opposite outer sides, a quarter-turned hut packed behind and one bare.
        layout = [dict(name='Ash', x=-16, y=-11, yawDegrees=0, width=4.8, depth=3.6, rise=1.7, bench=1,
                       ivy=[1], ivyInset=.05, sidePacking=-1, party=dict(run='Wall', slot=0)),
                  dict(name='Birch', x=-11.2, y=-11, yawDegrees=0, width=4.8, depth=3.6, rise=1.7, bench=0,
                       sidePacking=1, party=dict(run='Wall', slot=1)),
                  dict(name='Cedar', x=2, y=-20, yawDegrees=90, width=4.4, depth=3.3, rise=1.6, bench=-1,
                       ivy=[-1, 1], ivyInset=.1, backPacking=True),
                  dict(name='Dock', x=6, y=-14, yawDegrees=180, width=4.4, depth=3.3, rise=1.5, bench=0)]
        rows, homes = hamlet(layout)
        self.assertEqual([h['name'] for h in homes], ['Ash', 'Birch', 'Cedar', 'Dock'])
        self.assertEqual([h.get('party') for h in homes], [dict(run='Wall', slot=0), dict(run='Wall', slot=1), None, None])
        for h, spec in zip(homes, layout):
            yaw = math.radians(spec['yawDegrees'])
            self.assertAlmostEqual(h['yaw'], yaw)
            # The door stands on the hut's front, depth plus the sill out from its back plate.
            self.assertAlmostEqual(math.dist(h['doors'][0][:2], h['bearing'][:2]), spec['depth']+.081)
        common = [r for r in rows if r[0] in ('HutPacking', 'HutSidePacking')]
        self.assertEqual([r[0] for r in common], ['HutPacking', 'HutSidePacking', 'HutSidePacking'])
        cx, cy = homes[0]['bearing'][0]+16, homes[0]['bearing'][1]+11
        back, left, right = [(r[1]-cx, r[2]-cy, r[4]) for r in common]
        self.assertAlmostEqual(back[0], 2-.398, places=3)
        self.assertAlmostEqual(back[2], math.pi)
        edge = -18.73+10.52/2
        self.assertAlmostEqual(left[0], -16-2.5, places=3)
        self.assertAlmostEqual(right[0], -11.2+2.5, places=3)
        self.assertAlmostEqual(left[1], round((edge-11)/2, 3), places=3)
        # Three ivies dress the common itself. The rest are the huts' flanks: one, none, two and none.
        self.assertEqual(sum(r[0] == 'Ivy' for r in rows)-3, 3)

    def test_rejects_bad_terms(self):
        bad = dict(name='X', x=0, y=0, yawDegrees=0, width=4, depth=3, rise=1.5, bench=0)
        for extra in (dict(sidePacking=0), dict(ivy=[2]), dict(bench=2), dict(colour='red')):
            with self.assertRaises(ValueError):
                reedcourt.huts([dict(bad, **extra)])


if __name__ == '__main__':
    unittest.main()
