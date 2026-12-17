"""Fit the independently registered gratings, covers and cart guards to paving."""
from pathlib import Path
import json
import sys
import unittest

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
for path in ('kits/core','kits/materials','kits/blackwood','cities/gideon'):
    sys.path.insert(0,str(ROOT/path))
from fabric import Fabric
import ground_fittings as fittings

META=json.loads((ROOT/'kits/materials/scales.json').read_text())

def surface(mesh,x,y):
    """Find the first visible solid below this position in piece space."""
    found=[]
    for material,vertices in mesh.items():
        a,b,c=vertices[:,:3].astype(float).reshape(-1,3,3).transpose(1,0,2)
        u=b-a
        v=c-a
        d=u[:,0]*v[:,1]-u[:,1]*v[:,0]
        ids=np.flatnonzero(d>1.e-10)
        dx,dy=x-a[ids,0],y-a[ids,1]
        p=(dx*v[ids,1]-dy*v[ids,0])/d[ids]
        q=(dy*u[ids,0]-dx*u[ids,1])/d[ids]
        hits=(p>=0)&(q>=0)&(p+q<=1)
        if hits.any():
            z=a[ids,2]+p*u[ids,2]+q*v[ids,2]
            found.append((z[hits].max(),material))
    return max(found)

class PavingFixtures(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        lib={}
        cls.spec=fittings.register(lib)
        cls.mesh={}
        cls.boxes={}
        for key,make in lib.items():
            for level in (0,1):
                f=Fabric(key,level)
                make(f)
                cls.mesh[key,level]=f.pack(META,detail='assembly')
                cls.boxes[key,level]=f.hulls

    def test_keepouts_match_finished_mesh(self):
        self.assertEqual(set(self.spec),{key for key,_ in self.mesh})
        for (key,level),mesh in self.mesh.items():
            with self.subTest(key=key,level=level):
                v=np.vstack(list(mesh.values()))
                spec=self.spec[key]
                self.assertTrue(np.isfinite(v).all())
                self.assertLessEqual(np.linalg.norm(v[:,:2],axis=1).max(),spec['radius'])
                self.assertLessEqual(v[:,2].max(),spec['height'])
                self.assertLessEqual(v[:,2].min(),-spec['embed'])
                self.assertGreater(spec['embed'],spec['max_delta']+.02)
                self.assertLess(len(v)//3,5400 if not level else 580)

    def test_preserve_walk_and_guard_collision(self):
        for key,spec in self.spec.items():
            boxes=self.boxes[key,0]
            self.assertEqual(boxes,self.boxes[key,1])
            if spec['kind']=='guard':
                self.assertTrue(boxes)
                self.assertLess(min(h[2]-h[5]/2 for h in boxes),0.)
                self.assertGreater(max(h[2]+h[5]/2 for h in boxes),.4)
            else:
                self.assertFalse(boxes)
                self.assertLessEqual(spec['height'],.04)

    def test_gratings_open_onto_recesses(self):
        # Test the actual finished surfaces away from bar edges. A blank plate
        # or a layer of paving across the opening would fail these probes.
        for key,inlet,bar in [('DrainSlot',(0,.038),(.021,.038)),
                              ('DrainShell',(.049,.1),(0,.1)),
                              ('CoverGrid',(.022,.022),(0,.022)),
                              ('QuayScupper',(.029,.052),(.055,.052))]:
            with self.subTest(key=key):
                mesh=self.mesh[key,0]
                lo,base=surface(mesh,*inlet)
                hi,metal=surface(mesh,*bar)
                self.assertEqual((base,metal),('shadow','iron'))
                self.assertGreater(hi-lo,.003)
                self.assertGreater(lo,0)

    def test_round_rebates(self):
        # At low detail the 16-sided stone shoulder and 12-sided iron
        # rebate recede by different amounts at mid-chord. Sample both
        # sides of every corner, including the tapered underside.
        for key,radius in [('DrainShell',.264),('CoverRound',.273)]:
            with self.subTest(key=key):
                mesh=self.mesh[key,1]
                minimum=min(surface(mesh,r*np.cos(a),r*np.sin(a))[0]
                            for a in np.arange(16)*np.pi/8
                            for r in radius-np.linspace(.006,.014,17))
                self.assertGreater(minimum,.002)

    def test_cover_has_closed_panel(self):
        z,mat=surface(self.mesh['CoverRound',0],.092,.047)
        self.assertEqual(mat,'iron')
        self.assertGreater(z,0.)

if __name__=='__main__':
    unittest.main()
