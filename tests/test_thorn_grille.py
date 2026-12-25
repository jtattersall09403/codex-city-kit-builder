"""The aisle slots must pass rays even when the cell is secure."""
from pathlib import Path
import sys
import tempfile
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tests'))
from thorn_paths import WORKSHOP
sys.path[:0] = [str(folder) for folder in WORKSHOP]
from test_thorn_returns import streams, thorn_rooms, roomkit, fixture, watchproof
from grille_trial import mask, compare


class PrisonScreens(unittest.TestCase):
    def test_slots_and_rails(self):
        plot = next(b for b in roomkit.read(ROOT/'tests/fixtures/thorn-compact.json')['buildings']
                    if b['service']=='bond')
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cell = thorn_rooms.bake_one(root,plot,fixture(plot),
                                        roomkit.read(ROOT/'kits/materials/scales.json'))
            for mode,tri in streams(root/cell['shell']/'atlas'):
                scene,mesh = watchproof.scene(tri)
                for sign in (-1,1):
                    with self.subTest(mode=mode,sign=sign):
                        # Probe three clear spaces, their uprights, the mid rail
                        # and the continuous plate over the cell front.
                        pitch = 3.349/19
                        for index in (-6,0,6):
                            mid = 3.0075 + index*pitch
                            front = np.array([[(sign*x,-.494,z) for x,z in (
                                (mid,1.4),(mid-pitch/2,1.4),(mid+pitch/2,1.4),
                                (mid,1.581),(mid,3.16))]])
                            hits = mask(scene,front,np.array([0,1,0]))
                            self.assertEqual(hits.tolist(),[[False,True,True,True,True]])
                        end = np.array([[(sign*1.34,-1.78,z) for z in (1.4,2.32,3.16)]])
                        self.assertEqual(mask(scene,end,np.array([sign,0,0])).tolist(),
                                         [[False,False,True]])

    def test_difference_direction(self):
        visual = np.array([False,False,False,True,True])
        solid = np.array([True,True,False,True,False])
        self.assertEqual(compare(visual,solid),
                         dict(samples=5,commonSolid=1,commonOpen=1,
                              invisibleBlock=2,missingBlock=1))
        with self.assertRaises(ValueError):
            compare(visual,solid[:1])


if __name__=='__main__':
    unittest.main()
