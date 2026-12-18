"""Distance keeps the wearing stone on a cut band, with one closed bed."""
import json,sys,unittest
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
for folder in ('kits/core','kits/materials','kits/blackwood'):
    sys.path.append(str(ROOT/folder))
from fabric import Fabric
import paved_field

class DistantFields(unittest.TestCase):
    def test_single_group(self):
        p=ROOT/'kits/materials/scales.json'
        meta=json.loads((p if p.exists() else Path('materials/index.json')).read_bytes())
        for i,m in enumerate(paved_field.STONES):
            key=paved_field.key(m,2271,1488,782,702,i%2)
            def emit(lod,profile):
                f=Fabric(key,lod,profile=profile)
                paved_field.fitted(key)(f)
                return f.pack(meta),f.hulls
            near,h=emit(0,'game')
            far,hf=emit(1,'game')
            master,hm=emit(1,'source')
            self.assertEqual(h,hf)
            self.assertEqual(h,hm)
            self.assertEqual(set(near),{'flags',m})
            self.assertEqual(set(far),{m})
            self.assertEqual(set(master),{'flags'})
            self.assertEqual(len(far[m]),60)
            np.testing.assert_array_equal(far[m][:,:6],master['flags'][:,:6])
            np.testing.assert_allclose(far[m][:,6:]*meta[m][0],master['flags'][:,6:]*meta['flags'][0],atol=3e-6)
