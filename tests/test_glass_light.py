"""The rolled foil must remain a ring. Cames follow both mirrored UV fields."""
from pathlib import Path
import sys, unittest
import numpy as np
for part in ('targets/skyrim-se','kits/core','kits/materials','kits/blackwood','cities/gideon'):
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/part))
from fabric import Fabric
from light_stock import reflector
from fittings import lamp
from quarries import pane, _runs
from uvpack import pack_uv

class GlassTest(unittest.TestCase):
    def test_came(self):
        for side in (-1,1):
            for uv in ((0.,0.),(.395,.501),(.1,-.18)):
                runs=list(_runs(0,1.73,1.16,1.44,1.62,uv))
                if uv==(0.,0.):self.assertEqual(len(runs),16)
                for a,b,sign in runs:
                    for x,z in (a,b):
                        q=7*(x/1.62+uv[0])+sign*4*(z/1.62+uv[1])
                        self.assertAlmostEqual(q,round(q))
                        self.assertLessEqual(abs(x),.58001)
                        self.assertLessEqual(abs(z-1.73),.72001)
                f=Fabric('Came',profile='game')
                pane(f,0.,.183,1.73,1.16,.045,1.44,shift=uv,visible=side,hit=True)
                v=f.pack({'quarry':[1.62]})['quarry']
                self.assertEqual(len(v)//3,16+8*len(runs))
                self.assertGreater(pack_uv(v[:,6:].copy().reshape(-1,3,2),'Came'),0.)
                self.assertGreater((side*(v[:,1]-.183)).max(),.0275)
                self.assertLess((side*(v[:,1]-.183)).max(),.0295)
                front=v[v[:,4]*side>.35]
                ideal=np.stack([-side*(front[:,0]/1.62+uv[0]),front[:,2]/1.62+uv[1]],axis=1)
                # Allow the keyed relief displacement, up to 1/16 of a came width.
                self.assertLess(np.linalg.norm(front[:,6:]-ideal,axis=1).max()*1.62,.013/16)
                self.assertTrue(f.hulls)

    def test_foil(self):
        for pf in ('game','source'):
            for n in (4,6):
                f=Fabric('Foil',profile=pf)
                reflector(f,n)
                v=f.pack({'bronze':[1.]})['bronze']
                self.assertGreater(pack_uv(v[:,6:].copy().reshape(-1,3,2),'Foil'),0.)
                xyz,indices=np.unique(v[:,:3].astype(float),axis=0,return_inverse=True)
                tri=indices.reshape(-1,3)
                edges=np.stack([tri,np.roll(tri,1,axis=1)],axis=2).reshape(-1,2)
                self.assertTrue((np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)[1]==2).all())
                self.assertEqual(len(np.unique(edges,axis=0)),len(edges))
                self.assertGreater(np.linalg.det(xyz[tri]-xyz.mean(0)).sum(),0.)
                # Nearest point to the axis on each projected edge.
                a,b=xyz[edges[:,0],:2],xyz[edges[:,1],:2]
                d=b-a
                t=np.clip(-(a*d).sum(axis=1)/np.maximum((d*d).sum(axis=1),1.e-16),0.,1.)
                throat=np.linalg.norm(a+t[:,None]*d,axis=1).min()
                self.assertGreater(throat,.155 if n==4 else .127)
                self.assertLess(throat,.172 if n==4 else .143)
                if pf=='game':self.assertLessEqual(len(tri),100)

    def test_wall_wick(self):
        for pf,lod in [('game',0),('source',0),('game',1)]:
            f=Fabric('WallLamp',lod,profile=pf)
            lamp(f)
            point,=[s[1:4] for s in f.sockets if s[0]=='light']
            np.testing.assert_allclose(point,[0.,-.964,-.46])
            self.assertFalse(f.hulls)
            if not lod and pf=='game':
                mesh=f.pack({m:[1.] for m in f.faces})
                self.assertEqual(set(mesh),{'iron','bronze','amber'})
                self.assertLessEqual(sum(len(v)//3 for v in mesh.values()),2020)
if __name__=='__main__':unittest.main()
