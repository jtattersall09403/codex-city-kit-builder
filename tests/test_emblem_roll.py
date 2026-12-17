"""Checks for cast, unpainted trade marks. Run on the standard game profile."""
from pathlib import Path
import sys
import unittest,json
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
for folder in ('targets/skyrim-se','kits/core','kits/materials','kits/blackwood','cities/gideon'):
    sys.path.insert(0,str(ROOT/folder))
from fabric import Fabric
from uvpack import area2,pack_uv
from heraldry import emblem


class Castings(unittest.TestCase):
    def test_no_long_chords(self):
        meta=json.loads((ROOT/'kits/materials/scales.json').read_bytes())
        total=0
        for mark in ('Cup','Sail','Herb','Scales'):
            with self.subTest(mark=mark):
                stock=Fabric('Mark'+mark,profile='game')
                emblem(stock,mark)
                self.assertFalse(stock.hulls or stock.sockets)
                v=stock.pack(meta)['bronze']
                total+=len(v)//3
                self.assertLess(len(v)//3,5300 if mark=='Scales' else 4800)
                self.assertLess(len(np.unique(v,axis=0)),5200)
                p=v[:,:3].astype(float).reshape(-1,3,3)
                self.assertLess(np.linalg.norm(p-np.roll(p,1,axis=1),axis=2).max(),.083)
                for side in (1,-1):
                    self.assertGreater(np.sum(p[:,:,0]*side>.076),300)
                uv=v[:,6:].copy().reshape(-1,3,2)
                uv[:,:,1]=1-uv[:,:,1]
                original=area2(uv)
                pack_uv(uv,mark)
                uv=uv.astype('f2').astype(float)
                self.assertTrue((area2(uv)*original>0).all())
                # Measure the exposed rim and broad face independently of
                # the peened mounting buttons. Their shanks have separate charts.
                face=np.min(abs(p[:,:,0]),axis=1)>.072
                edges=(p[face,1:]-p[face,:1]).transpose(0,2,1)
                R=np.linalg.qr(edges,mode='r').transpose(0,2,1)
                A=np.linalg.solve(R,(uv[face,1:]-uv[face,:1])*meta['bronze'][0])
                s=np.linalg.svd(A,compute_uv=False)
                self.assertGreaterEqual(np.minimum(s[:,1],1/s[:,0]).min(),.65)

        self.assertLess(total,16200)


if __name__=='__main__':
    unittest.main()
