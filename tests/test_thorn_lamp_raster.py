"""Independent checks on edge coverage and the culling comparison."""
from pathlib import Path
import sys
import unittest

import numpy as np

from thorn_paths import WORKSHOP
sys.path[:0] = [str(folder) for folder in WORKSHOP]
import lamp_raster as lamp


class Edge(unittest.TestCase):
    def test_double_precision_miss(self):
        # A back facing triangle one micron off the line, wall at two metres.
        faces=np.array([[[1e-6,-1,1],[1,-1,1],[1e-6,1,1]],
                        [[-1,-1,2],[0,1,2],[1,-1,2]]])
        result=lamp.trace64(faces,np.array([lamp.LAMP,2]),np.zeros(3),np.array([0,0,1]))
        self.assertEqual(result['both']['tag'],2)
        self.assertEqual(result['front']['metres'],2)
        self.assertLess(result['lamp']['margin'],0)
        self.assertFalse(result['lamp']['front'])

    def test_coordinates(self):
        self.assertEqual((lamp.X,lamp.Y),(63,312))
        a=np.zeros((lamp.H,lamp.W))
        b=a.copy()
        b[lamp.Y,lamp.X]=1.25
        b[0,1]=1.
        self.assertEqual(lamp.drift(a,b,a),[dict(x=63,y=312,tag=0,mm=1.25)])

    def test_culling_and_depth(self):
        try:
            raster=lamp.Raster()
        except OSError as exc:
            self.skipTest(str(exc))
        except RuntimeError as exc:
            if 'EGL surfaceless unavailable' in str(exc):
                self.skipTest(str(exc))
            raise
        try:
            # Cover the top half twice. The nearer primitive faces away.
            t=np.array([[-1,0,0,1,2],[1,0,0,1,2],[0,1,0,1,2]],float)
            back=t[::-1].copy()
            back[:,:4]*=.5
            back[:,2]=-.25
            back[:,4]=lamp.LAMP
            data=np.stack([t,back])
            front,fz=raster.draw(data)
            both,bz=raster.draw(data,False)
            point=lamp.H//4,lamp.W//2
            self.assertEqual((front[point],both[point]),(2,lamp.LAMP))
            self.assertEqual((fz[point],bz[point]),(1000.,500.))
            self.assertEqual(both[-1].sum(),0)
        finally:
            raster.close()


if __name__=='__main__':
    unittest.main()
