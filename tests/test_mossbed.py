"""Protect the two-metre repeat, periodic growth and keyed colour response."""
import sys
import unittest
from pathlib import Path
for name in ('kits/materials','kits/blackwood','kits/core'):
    sys.path.append(str(Path(__file__).resolve().parents[1]/name))
import numpy as np
from mossbed import recipe

class TestMossBed(unittest.TestCase):
    def test_repeat(self):
        k,base,h,tint,period,spec,rgb=recipe(512)
        self.assertEqual((k,period,spec),('moss',2,24))
        self.assertEqual(rgb.shape,(512,512,3))
        self.assertEqual(h.shape,(512,512))
        self.assertTrue(np.isfinite(h).all() and np.isfinite(rgb).all())
        self.assertGreater(float(h.std()),.45)
        self.assertLess(float(h.std()),5.)
        self.assertGreater(float(rgb[:,:,1].mean()),float(rgb[:,:,0].mean()))
        for field in (h,rgb):
            for axis in (0,1):
                rows=np.swapaxes(field,axis,0)
                interior=np.diff(rows,axis=0)
                edge=rows[-1]-rows[0]
                self.assertLess(np.mean(edge**2),np.mean(interior**2)*1.65)
        self.assertGreater(float(np.corrcoef(h.ravel(),rgb[:,:,1].ravel())[0,1]),.25)
if __name__=='__main__':unittest.main()
