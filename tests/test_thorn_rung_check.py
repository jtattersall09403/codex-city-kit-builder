"""Nominal rung and open slots from opposite directions."""
from pathlib import Path
import sys
import unittest

import numpy as np

from thorn_paths import WORKSHOP
sys.path[:0] = [str(folder) for folder in WORKSHOP]
from rung_check import grid,sections


class RungCheck(unittest.TestCase):
    def test_slab_closes_every_slot_even_with_a_small_bevel(self):
        for sign in (-1,1):
            with self.subTest(sign=sign):
                eye,ray,limit,edges=grid([1.4,sign*.252,0],[1.4,0,2.133],[1.4,-sign*.38,.03])
                self.assertEqual(ray.tolist(),[0,sign,0])
                self.assertTrue(np.all(np.diff(eye[0,:,0])*sign>0))
                material=np.zeros(limit.shape,bool)
                z=eye[:,:,2]
                for lo,hi in edges.reshape(-1,2):
                    material|=(z>=lo+.003)&(z<hi-.003)
                visual=np.where(material,limit-.18,limit+.8)
                slab=limit-.18
                old=sections(eye,edges,visual,slab,limit)
                new=sections(eye,edges,visual,visual,limit)
                self.assertEqual(len(new),13)
                for i,(before,after) in enumerate(zip(old,new)):
                    prior=before['inset5mm']
                    self.assertEqual(prior['solidOnly'],prior['samples'] if i%2 else 0)
                    self.assertEqual(prior['solidAhead100'],prior['solidOnly'])
                    self.assertEqual(after['whole']['absoluteMM'],[0.]*4)
                    self.assertEqual(after['whole']['solidOnly'],0)


if __name__=='__main__':
    unittest.main()
