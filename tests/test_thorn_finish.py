"""Controls for filtering, tangent orientation, mask and light discrimination."""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
import numpy as np
from PIL import Image
from tempfile import TemporaryDirectory
from contextlib import chdir

ROOT=Path(__file__).resolve().parents[1]
from thorn_paths import WORKSHOP
for d in ('kits/core','kits/materials','kits/blackwood','kits/thornmarsh',*WORKSHOP,'tools','review'):
    sys.path.insert(0,str(ROOT/d))

import finish_views as f


class Finish(unittest.TestCase):
    def test_wrap_and_mip(self):
        uv=np.array([[.25,.75],[1.25,-.25],[.75,.75]])
        out=np.zeros((3,1))
        levels=np.array([0.,.25,1.])
        f.accumulate(out,np.arange(4).reshape(2,2,1),uv,levels,0)
        f.accumulate(out,np.full((1,1,1),4.),uv,levels,1)
        np.testing.assert_allclose(out[:,0],[0,1,4])

    def test_light(self):
        data={k:np.eye(3,dtype='f')[[i]] for i,k in enumerate('TBN')}
        data.update(V=data['N'],pigment=np.ones((1,3)))
        q=np.array([[.2,.2,.2,.6,0,.8,0.]])
        def response():
            return list(f.shade(data,[0],q,np.array([[.6,0,.8],[-.6,0,.8]]),f.finish.profiles['bronze']))
        a,b=response()
        self.assertGreater(a[0,0],b[0,0])
        q[0,6]=1
        self.assertGreater(response()[0][0,0],a[0,0])

    def test_green_sign(self):
        with TemporaryDirectory() as t,chdir(t):
            Path('materials').mkdir()
            Image.new('RGB',(1,1),(111,111,111)).save('materials/oak.png')
            Image.new('RGB',(1,1),(128,197,226)).save('materials/oak_n.png')
            def fake(path,w,code=b'DXT5'):
                yield np.array([[[128,49,226,21] if code==b'DXT5' else [111,111,111,255]]],dtype='u1')
            with patch.object(f.bc,'unpack',fake),patch.object(f.finish,'game_mask',return_value=[[21]]):
                a,b,_=f.sample_chain('oak',Path('.'),np.array([[.5,.5]]),np.array([1.]))
            self.assertGreater(a[0,4],.5)
            self.assertGreater(b[0,4],.5)
            np.testing.assert_allclose(a[:,:3],b[:,:3])
            self.assertAlmostEqual(b[0,6],21/255,places=5)


if __name__=='__main__':
    unittest.main()
