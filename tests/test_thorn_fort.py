"""Check the actual packed cuts, including passages through all three portals."""
from pathlib import Path
import json
import sys
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
for folder in ('core', 'blackwood', 'materials', 'thornmarsh'):
    sys.path.insert(0, str(ROOT/'kits'/folder))

from fabric import Fabric, frame
import watchfort


class Fort(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lib,cls.rows = {},[]
        watchfort.assemble(cls.lib,lambda *r:cls.rows.append(r))

    def test_toll_states(self):
        # Check both actual arm poses, including the far fork and passage.
        for closed in (False,True):
            stock={}
            watchfort.assemble(stock,lambda *row:None,closed=closed)
            for cut in (0,1):
                f=Fabric('MothBar',cut,profile='game')
                stock['MothBar'](f)
                arm=next(h for h in f.hulls if h[5]>8)
                centre=np.asarray(arm[:3])
                half=np.abs(np.asarray(arm[6:]).reshape(3,3))@np.asarray(arm[3:6])/2
                lower,upper=centre-half,centre+half
                if closed:
                    self.assertAlmostEqual(lower[2],1.007)
                    self.assertGreater(upper[1],3.85)
                    self.assertLess(lower[1],-3.85)
                else:
                    self.assertLess(upper[1],-3.3)
                    self.assertGreater(upper[2],8.8)

    def test_sockets(self):
        self.assertEqual(set(self.lib),{r[0] for r in self.rows})
        markers={}
        for k,x,y,z,a,owner in self.rows:
            f=Fabric(k,1,profile='game')
            self.lib[k](f)
            for role,u,v,h,b in f.sockets:
                markers.setdefault(role,[]).append(frame(a)@[u,v,h]+[x,y,z])
        for role,pt in {
            'toll_guard':(-16.2,-4.45,0),'pivot':(-23.3,-3.85,1.116),
            'catch':(-23.3,3.85,1.116),'shrine':(-4,4.25,0),
            'workbench':(6.4,-5.8,0),'grindstone':(3.8,-5.8,0),
            'quartermaster':(7.75,-4.62,0),'captain':(6.15,4.75,0)
        }.items():
            self.assertEqual(len(markers[role]),1,role)
            np.testing.assert_allclose(markers[role][0],pt,atol=1e-6)
        self.assertEqual(len(markers['passage']),3)

    def test_routes_and_plots(self):
        # Half widths account for shoulders. Upper bounds include cart
        # clearance. Check the full north approach up to the boat landing.
        boxes=[((-26,-3.30,.001),(26,3.30,3.55)),
               ((-2,-16,.001),(2,26,2.42))]
        # The four inward-facing 3 x 2 houses include a 960 mm eave margin.
        for sx in (-10,10):
            for sy in (-12,12):
                boxes.append(((sx-5.76,sy-4.16,-.07),(sx+5.76,sy+4.16,11)))
        meta=json.loads((ROOT/'kits/materials/scales.json').read_text())
        for cut in (0,1):
            parts={}
            for k,make in self.lib.items():
                f=Fabric(k,cut,profile='game')
                make(f)
                batches=f.pack(meta)
                packed=np.concatenate(list(batches.values()))
                self.assertTrue(np.isfinite(packed).all(),k)
                parts[k]=packed[:,:3].reshape(-1,3,3),f.hulls
            for k,x,y,z,a,owner in self.rows:
                mesh,hulls=parts[k]
                matrix=frame(a)
                world=mesh@matrix.T+[x,y,z]
                lo,hi=world.min(1),world.max(1)
                feet,heads=[],[]
                for h in hulls:
                    centre=matrix@h[:3]+[x,y,z]
                    extent=np.abs(matrix@np.array(h[6:]).reshape(3,3))@h[3:6]*.5
                    feet.append(centre-extent)
                    heads.append(centre+extent)
                for low,high in boxes:
                    with self.subTest(part=k,location=(x,y),cut=cut,low=low):
                        self.assertFalse(np.any(np.all((lo<high)&(hi>low),axis=1)))
                        if feet:
                            self.assertFalse(np.any(np.all((np.asarray(feet)<high)&
                                                           (np.asarray(heads)>low),axis=1)))


if __name__=='__main__':
    unittest.main()
