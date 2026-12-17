"""No external atlas needed. Check winding, supports, authored ends and clean LODs."""
from pathlib import Path
import sys
import unittest
from collections import Counter
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
for rel in ('kits/core','kits/blackwood','kits/materials','cities/gideon','targets/skyrim-argonia'):
    sys.path.insert(0,str(ROOT/rel))
from fabric import Fabric
import kit,civic,fittings,estuary,portcraft,thatching,fibre_stock


def tris(part,mats):
    return np.array([p[[0,j-1,j]] for m in mats for p,_,_ in part.faces[m]
                     for j in range(2,len(p))])


def source(*args):
    f=Fabric(*args)
    f.profile='source'
    return f


class FormedFibre(unittest.TestCase):
    def verify(self,part,mats):
        p=tris(part,mats)
        self.assertGreater(len(p),0)
        self.assertTrue(np.isfinite(p).all())
        _,ids=np.unique(p.reshape(-1,3),axis=0,return_inverse=True)
        ids=ids.reshape(-1,3)
        self.assertEqual(len(np.unique(np.sort(ids,axis=1),axis=0)),len(ids))
        edges=Counter(zip(ids.ravel(),ids[:,[1,2,0]].ravel()))
        self.assertTrue(all(n==1 and edges[b,a]==1 for (a,b),n in edges.items()))
        self.assertGreater(np.linalg.det(p-p.mean(axis=(0,1))).sum(),0.)
        return p

    def test_game_cost(self):
        for name,op,mats,budget in [
             ('Ivy',civic.planted,['moss','leaf'],3800),
             ('Creeper',kit.garland,['moss','leaf'],2300),
             ('RailCord',estuary.rope,['cord'],1100),
             ('Shade',fittings.hood,['madder','straw'],2200),
             ('ThatchHem',thatching.hem,['rush','straw','moss'],16100),
             ('Ferry',lambda f:portcraft.ferry(f,True),['rush'],1700)]:
            part=Fabric(name)
            part.profile='game'
            op(part)
            p=self.verify(part,mats)
            self.assertLess(len(p),budget,name)
            if name=='RailCord':
                end=[c.mean(axis=0) for c,_,_ in part.faces['cord'] if len(c)>4]
                self.assertEqual(len(end),4)
                np.testing.assert_allclose(np.abs(end),np.tile([1.465,2.,.781],(4,1)))

    def test_transport(self):
        for path in [[(0,0,0),(0,0,2)],[(1,0,0),(.2,0,0),(0,0,.2),(0,0,.8)]]:
            f=source('Binding')
            fibre_stock.strand(f,path,.014)
            p=self.verify(f,['cord'])
            self.assertEqual(len(p),18*(len(path)-1)+14)
        with self.assertRaises(ValueError):
            fibre_stock.strand(f,[(0,0,0)]*2,.02)

    def test_rail(self):
        for lod in (0,1):
            f=source('RailCord',lod)
            estuary.rope(f)
            self.assertEqual([row[:6] for row in f.hulls],
                             [[s*1.465,0,.357,.088,4,.714] for s in (-1,1)])
            if lod:continue
            p=self.verify(f,['cord'])
            self.assertLess(len(p),8000)
            rings=0
            for side in (-1,1):
                for end in (-2.,2.):
                    a=(side*1.465,end,.781)
                    cap=[q for q,_,_ in f.faces['cord'] if len(q)>4 and
                         np.linalg.norm(q.mean(axis=0)-a)<1.e-6]
                    self.assertEqual(len(cap),1)
                    rings+=len(cap)
            self.assertEqual(rings,sum(len(q)>4 for q,_,_ in f.faces['cord']))

    def test_growth(self):
        for name,op in [('Ivy',civic.planted),('Creeper',kit.garland),('ThatchHem',thatching.hem)]:
            f=source(name)
            op(f)
            p=self.verify(f,list(f.faces))
            if name!='ThatchHem':
                self.assertLess(len(p),12000)
                self.assertFalse(f.hulls)
            else:
                self.assertLess(len(p),36000)
                # The root enters at the twelve-sided bell. Keep an eave
                # behind every timber hip, over every installation angle.
                root=np.unique(p.reshape(-1,3),axis=0)
                root=root[np.hypot(root[:,0],root[:,1])<4.67]
                cap=[v.mean(axis=0) for fs in f.faces.values() for v,_,_ in fs
                     if abs(np.linalg.norm(v.mean(axis=0)[:2])-4.638)<1.e-7]
                self.assertEqual(len(cap),382+123)
                self.assertGreater(root[:,2].min(),3.27)
                self.assertLess(root[:,2].max(),3.52)
        for broad in (True,False):
            for s in (-1,1):
                f=source('LeafTest')
                fibre_stock.blade(f,'leaf',s,.073,1.78,broad=broad)
                self.verify(f,['leaf'])

    def test_selvage(self):
        f=source('Shade')
        fittings.hood(f)
        self.assertEqual(f.sockets,[['wall',0.,0.,0.,0.]])
        self.assertNotIn('ivory',f.faces)
        p=self.verify(f,['madder','straw'])
        self.assertAlmostEqual(np.ptp(p[:,:,0]),2.398)
        self.assertLess(p[:,:,2].min(),-.749)
        self.assertGreater(p[:,:,2].min(),-.80)
        self.assertLess(len(p),9000)
        f=source('Ferry')
        portcraft.ferry(f,True)
        self.verify(f,['rush'])
        self.assertGreater(len(f.faces['rush']),1800)


if __name__=='__main__':
    unittest.main()
