"""Test the two reset Barsaebic fragments after game packing, in metres."""
import json
from pathlib import Path
import sys
import unittest

from embreex.mesh_construction import TriangleMesh
from embreex.rtcore_scene import EmbreeScene
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
for family in ('core', 'materials', 'blackwood', 'thornmarsh'):
    sys.path.insert(0, str(ROOT / 'kits' / family))

from fabric import Fabric, frame
from thorn_paths import WORKSHOP
sys.path[:0] = [str(folder) for folder in WORKSHOP]
import precinct


def strips():
    # 1 mm rise. A ray that reached the back wall has passed through a joint.
    for side in (-1, 1):
        for name, x, w, bottom, top in [
            ('pier', .853, .141, .19, 1.786),
            ('spring', .697, .063, 1.700, 1.916),
            ('corbel', .398, .073, .19, .636),
        ]:
            z = np.arange(bottom+.0004, top, .001)
            yield name, np.concatenate([np.column_stack((side*(x+dx)*np.ones(len(z)), z))
                                        for dx in np.linspace(-w, w, 11)])
        # Independent of the generator's discretisation. Sweep along a
        # parabolic centreline with lateral offsets normal to each section.
        t = np.linspace(.075, 1, 1501)
        x, z = .68*(1-t*t), 1.75+1.1*t
        h = np.hypot(1.1, 1.36*t)
        yield 'arch', np.concatenate([np.column_stack((side*(x+1.1*d/h), z+1.36*t*d/h))
                                      for d in np.linspace(-.065, .065, 15)])
    z = np.arange(2.8, 2.924, .001)
    yield 'crown', np.column_stack((np.full(len(z), .0004), z))


def survey(parts, pose):
    R = frame(pose[4])
    def place(p):
        return p @ R.T + pose[1:4]
    scene = EmbreeScene()
    mesh = TriangleMesh(scene, place(np.vstack(list(parts.values()))[:,:3]).astype('f').reshape(-1,3,3))
    result = {}
    for name, xz in strips():
        origins = place(np.column_stack((xz[:,0], -np.ones(len(xz)), xz[:,1]))).astype('f')
        rays = np.tile(R[:,1], (len(xz),1)).astype('f')
        distance = scene.run(origins, rays, query='DISTANCE')
        defects, total = result.get(name, (0, 0))
        result[name] = defects + int(np.count_nonzero(distance>.92)), total + len(xz)
    # Probe the forward half of each corbel from the side. This distinguishes
    # a real bearing from pieces that merely line up when seen from the front.
    y, z = np.meshgrid(np.linspace(-.4,-.267,9), np.arange(.2334,.636,.001))
    misses = 0
    for side in (-1, 1):
        origins = place(np.column_stack((np.full(y.size, side*.645), y.ravel(), z.ravel()))).astype('f')
        rays = np.tile(-side*R[:,0], (len(origins),1)).astype('f')
        misses += int(np.count_nonzero(scene.run(origins, rays, query='DISTANCE') > .20))
    result['side'] = misses, 2*len(origins)
    return result


class ResetArch(unittest.TestCase):
    def test_seats(self):
        meta = json.loads((ROOT/'kits/materials/scales.json').read_text())
        plan = json.loads((ROOT/'tests/fixtures/thorn-compact.json').read_text())
        lib, rows = {}, []
        precinct.dress(lib, lambda *row: rows.append(row), lambda *args: lambda *r: None, plan)
        poses = [row for row in rows if row[0]=='OldNiche']
        self.assertCountEqual([pose[5] for pose in poses], ['First burning','Nine precinct'])
        for lod in (0,1):
            f = Fabric('OldNiche', lod, profile='game')
            lib['OldNiche'](f)
            self.assertEqual(len(f.hulls), 13)
            socket, = f.sockets
            self.assertEqual(socket[0], 'offering')
            np.testing.assert_allclose(socket[1:], [0., -.368, .853, 0.])
            parts = f.pack(meta)
            self.assertTrue(np.isfinite(np.vstack(list(parts.values()))).all())
            for pose in poses:
                with self.subTest(cut=lod, fragment=pose[5]):
                    result = survey(parts, pose)
                    print(pose[5], lod, result)
                    self.assertFalse(any(miss for miss, total in result.values()), result)


if __name__ == '__main__':
    unittest.main()
