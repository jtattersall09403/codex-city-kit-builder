"""Packed game surfaces at the two walk junctions, plus a grazing edge."""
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

from fabric import Fabric
import house


def parts(entry, level):
    f = Fabric('TmPorch' if entry else 'TmWalk', level, profile='game')
    house._walk(f, entry)
    scales = json.loads((ROOT / 'kits/materials/scales.json').read_text())
    return {key: buf[:,:3].reshape(-1,3,3) for key,buf in f.pack(scales).items()}


class Roof(unittest.TestCase):
    def test_rain(self):
        # Cross the exposed seam at each millimetre, repeat down the slope
        # every centimetre. Keep rays above the lintel and below the high gable.
        p = np.mgrid[1.49:1.71:221j,-2.09:-.02:208j].reshape(2,-1).T
        start = np.column_stack((p,np.full(len(p),4.6))).astype('f')
        down = np.tile(np.array([[0,0,-1]],'f'),(len(p),1))
        for level in (0,1):
            walk = np.concatenate(list(parts(False,level).values()))
            for entry in (False,True):
                middle = np.concatenate(list(parts(True,level).values())) if entry else walk
                for side in (-1,1):
                    with self.subTest(level=level,entry=entry,side=side):
                        mesh = np.concatenate([middle,walk+[side*house.BAY,0,0]])
                        scene = EmbreeScene()
                        obj = TriangleMesh(scene,np.ascontiguousarray(mesh,'f'))
                        start[:,0] = side*p[:,0]
                        hits = scene.run(start,down,output=1)
                        leaks = (hits['geomID']<0) | (hits['tfar']>2.17)
                        self.assertEqual(int(leaks.sum()),0)
                        del obj

    def test_smoked_roll_winding(self):
        # Verify directed edges and signed volume of each separate distant
        # roll, where a two-sided ray can round onto the back face.
        tri = parts(False,1)['smoked'].astype(float)
        for x in (np.arange(10)-4.5)*.32:
            roll = tri[np.all(abs(tri[:,:,0]-x)<.075,axis=1)]
            self.assertGreater(len(roll),0)
            _,vertices = np.unique(roll.reshape(-1,3),axis=0,return_inverse=True)
            faces = vertices.reshape(-1,3)
            edges = sorted(zip(faces.ravel(),np.roll(faces,1,axis=1).ravel()))
            self.assertEqual(edges,sorted((j,i) for i,j in edges))
            self.assertEqual(len(edges),len(set(edges)))
            volume = np.linalg.det(roll-[x,-1,2.9]).sum()/6
            self.assertTrue(.015 < volume < .024, volume)


if __name__ == '__main__':
    unittest.main()
