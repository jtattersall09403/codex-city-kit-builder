"""Regression checks for the optional low cost forged bow, loop and scroll."""
from pathlib import Path
import math, sys, unittest
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
for d in ('kits/core','kits/materials','kits/blackwood','cities/gideon'):
    sys.path.insert(0,str(ROOT/d))
from fabric import Fabric
from polish import loop,scroll,bent_stations
from uvpack import pack_uv


def mesh(make,profile,material='iron'):
    f=Fabric('Grille')
    f.profile=profile
    make(f)
    v=f.pack({material:[1.]},detail='assembly')[material]
    assert np.isfinite(v).all()
    assert pack_uv(v[:,6:].reshape(-1,3,2),'Grille')>0
    xyz,ids=np.unique(v[:,:3].astype(float),axis=0,return_inverse=True)
    faces=ids.reshape(-1,3)
    edge=np.stack([faces,np.roll(faces,-1,axis=1)],axis=2).reshape(-1,2)
    assert (np.unique(np.sort(edge,axis=1),axis=0,return_counts=True)[1]==2).all()
    assert len(np.unique(edge,axis=0))==len(edge)
    assert np.linalg.det(xyz[faces]).sum()>0
    return v


class DrawnTests(unittest.TestCase):
    def test_arc(self):
        for r,rise,t,d in ((.166,.19,.021,.033),(.097,.214,.023,.026),(.475,.479,.043,.073),(1.439,.935,.025,.034)):
            v=mesh(lambda f:f.arch('iron',0,0,1.5,r,t,d,9,rise,False),'game')
            self.assertLess(len(v)//3,1800)
            self.assertAlmostEqual(v[:,0].max(),r+t,delta=.003)
            self.assertAlmostEqual(v[:,2].max(),1.5+rise+t,delta=.003)

    def test_loop(self):
        for r,w in ((.031,.010),(.066,.007),(.061,.0083),(.121,.013)):
            make=lambda f:loop(f,'bronze',.2,-.04,.63,r,w,.83)
            a=mesh(make,'source','bronze')
            b=mesh(make,'game','bronze')
            self.assertLess(len(b),.64*len(a))
            self.assertTrue(np.allclose(b[:,:3].min(0),a[:,:3].min(0),atol=.003))
            self.assertTrue(np.allclose(b[:,:3].max(0),a[:,:3].max(0),atol=.003))

    def test_scroll(self):
        path=[(.04*math.sin(t),.1,.33+.05*math.cos(t)) for t in np.linspace(0,math.pi*1.6,41)]
        fit=bent_stations(path)
        self.assertTrue(np.array_equal(fit[0],path[0]))
        self.assertTrue(np.array_equal(fit[-1],path[-1]))
        self.assertLess(len(fit),len(path))
        for p in path:
            ds=[]
            for a,b in zip(fit,fit[1:]):
                d=b-a
                q=a+d*np.clip((p-a)@d/(d@d),0,1)
                ds.append(np.linalg.norm(p-q))
            self.assertLessEqual(min(ds),.00068)
        make=lambda f:scroll(f,'iron',path,.015)
        self.assertLess(len(mesh(make,'game')),.75*len(mesh(make,'source')))
if __name__=='__main__':unittest.main()
