"""Closed mouths, open bores, roof cuts and seating, in metres."""
import os
from pathlib import Path
import sys,unittest
from unittest.mock import patch
import numpy as np
for part in ('kits/core','kits/materials','kits/blackwood','cities/gideon'):
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/part))
from fabric import Fabric
from uvpack import pack_uv
import fired_stock,roofing,streets,fittings

def geometry(key,fn,mode,lod=0):
    f=Fabric(key,lod,profile=mode)
    fn(f)
    return f.pack({m:[1.] for m in f.faces}),f.sockets

def closed(mesh):
    # Each geometric edge must appear twice with opposite direction.
    v=np.vstack(list(mesh.values()))
    assert np.isfinite(v).all()
    assert pack_uv(v[:,6:].reshape(-1,3,2),'Earthenware')>0
    p,ids=np.unique(v[:,:3].astype(float),axis=0,return_inverse=True)
    faces=ids.reshape(-1,3)
    edges=np.stack([faces,np.roll(faces,-1,axis=1)],axis=2).reshape(-1,2)
    assert len(np.unique(edges,axis=0))==len(edges)
    assert (np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)[1]==2).all()
    assert np.linalg.det(p[faces]-p.mean(axis=0)).sum()>0.
    return len(faces)

def throat(mesh,centre,floor,ceiling):
    # Every triangle incident on the axial interval clears the throat.
    # Nearest projected segment or axial origin inside a projected triangle.
    tri=np.vstack(list(mesh.values()))[:,:3].reshape(-1,3,3).astype(float)
    tri=tri[(tri[:,:,2].min(1)<ceiling)&(tri[:,:,2].max(1)>floor)]
    a=tri[:,:,:2]-centre
    b=np.roll(a,-1,axis=1)
    cross=a[:,:,0]*b[:,:,1]-a[:,:,1]*b[:,:,0]
    if np.any((cross>0).all(1)|(cross<0).all(1)):return 0.
    d=b-a
    t=np.clip(-(a*d).sum(2)/np.maximum(1.e-16,(d*d).sum(2)),0,1)
    return np.linalg.norm(a+d*t[:,:,None],axis=2).min()

@patch.dict(os.environ,{'KEEP_BURIED':'1'})
class FiredTests(unittest.TestCase):
    def test_sections(self):
        for mode in ('game','source'):
            for name,fn in [
                ('Pot',lambda f:fired_stock.flue(f,.177,0,3.22)),
                ('Pipe',lambda f:fired_stock.stack(f,0,-.195,0)),
                ('flat',lambda f:roofing._flat(f,-.26,.052,-.06,.35,.377,.033,'fired',True)),
                ('crest',lambda f:roofing._roll(f,0,-.033,.417,.031,.186,'fired',crest=True)),
                ('stop',lambda f:roofing._roll(f,0,-.033,.417,.031,.186,'fired',crest=True,starter=True,terminal=True)),
                ('eave',lambda f:roofing._roll(f,0,-.033,.417,.031,.081,'fired',starter=True)),
                ('radial',lambda f:roofing.cover_between(f,(1,-3,2.18),(1.1,-2.57,2.36),.063,'clay',starter=True))]:
                with self.subTest(mode=mode,name=name):
                    n=closed(geometry(name,fn,mode)[0])
                    if mode=='game':
                        self.assertLessEqual(n,{'Pot':520,'Pipe':1950}.get(name,270))

    def test_open_fittings(self):
        for mode in ('game','source'):
            for lod in (0,1):
                v,s=geometry('Chimney',streets.flue,mode,lod)
                for x in (-.177,.177):
                    self.assertGreater(throat(v,[x,0],3.29,3.8),.079)
                v,s=geometry('SpoutRun',fittings.chute,mode,lod)
                self.assertGreater(throat(v,[0,-.195],-.01,3.41),.064)
                self.assertEqual([q[0]for q in s],['base','top'])
                self.assertAlmostEqual(s[1][3],3.4)

    def test_invalid(self):
        f=Fabric('Pot')
        for a,b in [([(0,.02)],.026), ([(0,.07),(.25,.064)],.06),
                    ([(1,.07),(.5,.064)],.04), ([(0,.07),(.5,.08)],np.nan)]:
            with self.assertRaises(ValueError):fired_stock.vessel(f,0,0,a,b)
        with self.assertRaises(ValueError):fired_stock.stack(f,0,0,0,0)
if __name__=='__main__':unittest.main()
