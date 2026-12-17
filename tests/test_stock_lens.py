from pathlib import Path
import sys,unittest,tempfile
from unittest.mock import patch
import numpy as np
from PIL import Image
root=Path(__file__).resolve().parents[1]
for folder in ('review','kits/core','kits/materials','kits/blackwood','cities/gideon'):
    sys.path.insert(0,str(root/folder))
import stock_lens as lens

class StockLens(unittest.TestCase):
    def test_coverage_and_occluded_family(self):
        mat='iron'
        p=np.float32([[-1,0,-1,0,-1,0,0,0],[1,0,-1,0,-1,0,1,0],[0,0,1,0,-1,0,.5,1]])
        ids=np.array([0,1],dtype='i')
        parts=[dict(id=k,operator='test') for k in ['front','back']]
        q=p.copy()
        q[:,1]+=.1
        packed={mat:(np.vstack([p,q]),ids)}
        with tempfile.TemporaryDirectory() as td:
            folder=Path(td)
            Image.new('RGB',(16,16),(78,102,157)).save(folder/'iron.png')
            Image.new('RGB',(16,16),(128,128,255)).save(folder/'iron_n.png')
            for sign in (-1,1):
                image,data=lens.snapshot(packed,parts,folder,[0,sign*3,0],[0,0,0],36,96,[0,sign,.3],2)
                self.assertEqual(image.size,(192,72))
                self.assertEqual(len(data['exposed']),1)
                r=data['exposed'][0]
                self.assertEqual(r['family'],'front' if sign<0 else 'back')
                self.assertEqual(r['pixels'],data['covered'])
                self.assertGreater(r['pixels'],500)
                self.assertEqual(r['reversePixels'],0 if sign<0 else r['pixels'])
                self.assertAlmostEqual(r['largestDiscMM'],1236.07,places=1)
                self.assertEqual(r['peak'],[mat,int(sign>0)])
            with self.assertRaises(ValueError):
                lens.snapshot({'leafcards':packed[mat]},parts,folder,[0,0,1],[0,0,0],42,64,[0,0,1])

    def test_camera(self):
        rays=lens.camera([0,0,5],[0,0,0],38,5,5)
        np.testing.assert_allclose(rays[12],[0,0,-1])
        np.testing.assert_allclose(np.linalg.norm(rays,axis=1),1.,rtol=1e-6)
        with self.assertRaises(ValueError):lens.camera([0,0,0],[0,0,0],40,3,3)

    def test_bilinear_wrapping(self):
        tex=np.arange(12,dtype='u1').reshape(2,2,3)
        uv=np.array([[.25,.75],[1.25,-.25],[.75,.25],[0,0]])
        values=lens.sample(tex,uv)
        np.testing.assert_allclose(values,[tex[0,0],tex[0,0],tex[1,1],tex.mean(axis=(0,1))])
