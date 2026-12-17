"""Check the independent forged stock recipes without writing maps."""
from pathlib import Path
import sys
import unittest
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'kits/materials'))
import forgeskin


class ForgeSkin(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stock={k:forgeskin.recipe(k,256) for k in ('iron','bronze')}

    def test_distinct_and_repeatable(self):
        iron=self.stock['iron'][2]
        bronze=self.stock['bronze'][2]
        self.assertLess(abs(np.corrcoef(iron.ravel(),bronze.ravel())[0,1]),.18)
        for key,old in self.stock.items():
            np.testing.assert_array_equal(forgeskin.recipe(key,256)[2],old[2])

    def test_bounds_and_periodic_edges(self):
        for key,(material,color,h,tint,span,spec,oxide) in self.stock.items():
            self.assertEqual((material,span,spec),(key,1,123))
            self.assertTrue(.16<float(h.std())<.6)
            self.assertTrue(np.isfinite(h).all())
            self.assertEqual(oxide.shape,(256,256,3))
            for axis in (0,1):
                boundary=np.abs(np.take(h,-1,axis)-np.take(h,0,axis)).mean()
                self.assertLess(boundary,1.55*np.abs(np.diff(h,axis=axis)).mean())
            rgb=np.clip(tint[:,:,None]*color+oxide,1,252)
            self.assertTrue(np.isfinite(rgb).all())
            if key=='bronze':
                r,g,b=rgb.mean(axis=(0,1))
                self.assertGreater(r/g,1.35)
                self.assertGreater(g,b)

    def test_polish_response(self):
        for key in self.stock:
            sample=np.array([.0,.05,.18,.34,.46,.57,.72,1.])
            result=forgeskin.wear(key,sample,np.full_like(sample,.45))
            self.assertTrue(((result>=0)&(result<=1)).all())
            self.assertTrue((np.diff(result)>=0.).all())
            self.assertGreater(result[-1]-result[0],.3)

    def test_other_materials_cannot_be_overwritten(self):
        with self.assertRaises(KeyError):
            forgeskin.recipe('glaze',256)
        with self.assertRaises(KeyError):
            forgeskin.wear('glaze',0.,0.)


if __name__=='__main__':
    unittest.main()
