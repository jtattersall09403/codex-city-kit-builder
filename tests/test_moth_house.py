"""Measure the four Thornmoth conversions without a staged site."""
import json
from pathlib import Path
import sys
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
for family in ('core', 'materials', 'blackwood', 'thornmarsh'):
    sys.path.insert(0, str(ROOT / 'kits' / family))

from fabric import Fabric, frame
import house
import moth_house


def specification(role):
    return dict(id=role, style='imperial', w=3, d=2, levels=2)


def additions(role):
    lib, poses = {}, []
    moth_house.dress(lib, lambda *pose: poses.append(pose), specification(role))
    return lib, poses


class MothBuildings(unittest.TestCase):
    def test_socket_and_grid(self):
        lib, old = {}, []
        house.assemble(lib, lambda *r: old.append(r), 'imperial', 3, 2, 2)
        original = lib.copy()
        for role in moth_house.ROLES:
            new = []
            moth_house.dress(lib, lambda *r: new.append(r), specification(role))
            for k,v in original.items():
                self.assertIs(v, lib[k])
            self.assertEqual(len(new), 28)
            except_returns = [row[1:] for row in new if row[0]!='TmFortReturn']
            self.assertCountEqual(except_returns, [row[1:] for row in old if row[0].endswith(('Entry','Light'))])
            self.assertEqual([row[1:] for row in new if row[0].endswith('Jamb')],
                             [(0.,-3.2,0.,0.)])
            self.assertEqual(sum(row[0]=='TmGaolBars' for row in new), 19 if role=='MothBond' else 0)

    def test_packed_and_collision(self):
        scales = json.loads((ROOT / 'kits/materials/scales.json').read_text())
        cache = {}
        for role in moth_house.ROLES:
            lib, poses = additions(role)
            for key, x, y, z, yaw in poses:
                R = frame(yaw)
                if key not in cache:
                    cuts = []
                    for lod in (0, 1):
                        f = Fabric(key, lod, profile='game')
                        lib[key](f)
                        self.assertTrue(f.hulls)
                        self.assertFalse(f.sockets)
                        p = np.concatenate(list(f.pack(scales).values()))
                        self.assertTrue(np.isfinite(p).all())
                        cuts.append((p[:,:3], f.hulls))
                    self.assertGreater(len(cuts[0][0]), len(cuts[1][0]))
                    cache[key] = cuts
                for vertices, hulls in cache[key]:
                    world = vertices @ R.T + [x,y,z]
                    # No addition exceeds the hip drip edge (+630 mm),
                    # the two-storey lift, or the approach to the inherited door.
                    self.assertTrue((abs(world[:,:2]) < [5.43,3.83]).all(), key)
                    self.assertLessEqual(world[:,2].max(), 6.81)
                    self.assertGreaterEqual(world[:,2].min(), -.01)
                    reach = world[(abs(world[:,0])<.75) & (world[:,1]<-2.75)]
                    if len(reach):
                        self.assertGreater(reach[:,2].min(), 2.28)
                    for h in hulls:
                        centre = R@h[:3]+[x,y,z]
                        axes = R@np.array(h[6:]).reshape(3,3)
                        extent = abs(axes)@np.array(h[3:6])*.5
                        self.assertTrue((abs(centre[:2])+extent[:2]<[5.43,3.83]).all())
                        if abs(centre[0])-extent[0] < .75 and centre[1]-extent[1] < -2.75:
                            self.assertGreater(centre[2]-extent[2], 2.28)
        self.assertEqual(len(cache), 7)

    def test_incompatible_host(self):
        for change in (dict(id='ThornPalace'),dict(style='dres'),dict(w=5),dict(d=3),dict(levels=1)):
            lib = {}
            with self.assertRaises(ValueError):
                moth_house.dress(lib, self.fail, specification('MothCaptain') | change)
            self.assertEqual(lib, {})


if __name__ == '__main__':
    unittest.main()
