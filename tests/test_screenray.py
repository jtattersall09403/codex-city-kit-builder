"""The inspection camera must recover actual local mesh hits across placements."""
from pathlib import Path
import json,sys,tempfile,unittest
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.extend([str(ROOT/'kits/core'),str(ROOT/'review')])
from screenray import trace,rays

class Pixels(unittest.TestCase):
    def test_packed_layers(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)
            v=np.zeros((3,8),dtype='<f4')
            v[:,:3]=[[-1,-1,0],[1,-1,0],[0,1,0]]
            v.tofile(p/'city0.bin')
            meta=dict(pieces={'Face':{'0':[['oak',0,3]]}},layout=[
              ['Face',0,0,1,1.0,'Far',.4,.6,2],
              ['Face',0,0,2,-.84,'Near',.5,.75,.4]])
            (p/'city.json').write_text(json.dumps(meta))
            for lens in (32,-8):
                camera=[[0,0,10],[0,0,0],lens]
                s=trace(p,camera,[[50,37],[100,74]],[101,75])
                self.assertEqual('Near',s[0]['hit']['host'])
                self.assertIsNone(s[1]['hit'])
                self.assertAlmostEqual(8,s[0]['hit']['distance'])
                self.assertFalse(s[0]['hit']['backface'])
                s=trace(p,camera,[[50,37]],[101,75],skip=[1])
                self.assertAlmostEqual(9,s[0]['hit']['distance'])

    def test_centre_and_bounds(self):
        view=[[1,2,3],[1,7,3],38]
        p,d=rays(view,[[50,37],[0,0]],[101,75])
        np.testing.assert_allclose(d[0],[0,1,0])
        self.assertLess(d[1,0],0)
        self.assertGreater(d[1,2],0)
        with self.assertRaises(ValueError):rays(view,[[101,37]],[101,75])
