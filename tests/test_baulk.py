"""One crosscut through clipped structural timber at both detail levels."""
import sys
from pathlib import Path
from collections import Counter
from unittest import TestCase
import numpy as np
for part in ('review','kits/core','kits/blackwood','kits/materials','cities/gideon','targets/skyrim-argonia'):
    sys.path.append(str(Path(__file__).resolve().parents[1]/part))
from fabric import Fabric
from stock_trace import TracedFabric
from uvpack import pack_uv

class Crosscut(TestCase):
    def test_heel_and_plain_panel(self):
        for exposed,cap in [(False,False),('crosscut',True)]:
            f=TracedFabric('Beam')
            f.profile='game'
            f.beam('drift',(0,.401,4.54896),(0,-4.252,6.22404),.35,.424,.027,exposed=exposed)
            self.assertEqual(f.finish()['rows'][0]['profile'].get('crosscut',False),cap)
            self.assertEqual('endgrain' in f.faces,cap)
        with self.assertRaises(ValueError):
            Fabric('Invalid').box('iron',0,0,0,.3,.4,3.,exposed='crosscut')

    def test_pith_and_weld(self):
        for w,d in ((.35,.424),(.436,.436),(.138,.47)):
            centres=[]
            for level in (0,1):
                f=Fabric('Heel',level,profile='game')
                f.beam('drift',(0,.401,4.54896),(0,-4.252,6.22404),w,d,.027,hit=True,exposed='crosscut')
                self.assertEqual(len(f.hulls),1)
                shifts={tuple(v)for _,_,v in f.faces['endgrain']}
                self.assertEqual(len(shifts),1)
                centres.extend(shifts)
                mesh=f.pack({'drift':[1.93],'endgrain':[.368]})
                p=np.concatenate(list(mesh.values()))[:,:3]
                self.assertLessEqual(len(p)//3,12 if level else 60)
                _,ids=np.unique(p,axis=0,return_inverse=True)
                t=ids.reshape(-1,3)
                edges=Counter(zip(t.ravel(),t[:,[1,2,0]].ravel()))
                self.assertTrue(all(n==1 and edges[b,a]==1 for (a,b),n in edges.items()))
                uv=mesh['endgrain'][:,6:].reshape(-1,3,2).copy()
                self.assertGreater(uv.min(),.02)
                self.assertLess(uv.max(),.98)
                self.assertGreater(pack_uv(uv,'Heel'),0)
            self.assertEqual(*centres)
