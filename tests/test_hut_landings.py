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


def hamlet():
    rows, library, homes = [], {}, []

    def at(x, y, a, group, z=2.6):
        def add(key, u=0, v=0, w=0, b=0, sx=1, sy=1, sz=1):
            i, j = around(u, v, a)
            rows.append((key, x+i, y+j, z+w, a+b, sx, sy, sz))
        return add
    reedcourt.place(library, at, lambda *a: None, homes, lambda *a: None)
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
        first, second = [(u, w) for u, v, a, w, *_ in reedcourt.HUTS[:2]]
        gap = (second[0]-second[1]/2)-(first[0]+first[1]/2)
        self.assertLess(gap, -.08)
        self.assertGreater(gap, -.14)


if __name__ == '__main__':
    unittest.main()
