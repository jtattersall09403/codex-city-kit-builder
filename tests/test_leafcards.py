"""Check card UV, attachment, face direction, game stock and the opt-in path."""
import sys,unittest
from pathlib import Path
from unittest.mock import patch
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
for rel in ('targets/skyrim-se','kits/core','kits/blackwood','kits/materials','cities/gideon','targets/skyrim-argonia'):
    sys.path.append(str(ROOT/rel))
from fabric import Fabric
import leafcards,civic,kit,twyllbek
from uvpack import pack_uv,area2
META={'leafcards':[2.73], 'leaf':[2.], 'moss':[2.]}


def winding(stems,root):
    """Signed solid angle as turns. Intersecting stems can enclose the same root."""
    r=stems.astype(float)-root
    a,b,c=(r/np.linalg.norm(r,axis=2,keepdims=True)).transpose(1,0,2)
    numer=(np.cross(a,b)*c).sum(1)
    denom=1+(a*b+b*c+c*a).sum(1)
    return np.arctan2(numer,denom).sum()/(2*np.pi)


class Card(unittest.TestCase):
    def test_axes(self):
        for tile in (None,0,1,2,3):
            for pair in (True,False):
                f=Fabric('Sprig',profile='game')
                origin=np.array([8.1,-7.,1.24])
                with f.at(*origin,a=1.219):
                    leafcards.sprig(f,[0,0,0],[0,0,.6],.4,tile=tile,pair=pair)
                row=f.pack(META,detail='master')['leafcards']
                self.assertEqual(len(row),24 if pair else 12)
                self.assertFalse(f.hulls)
                np.testing.assert_allclose(np.linalg.norm(row[:,3:6],axis=1),1,atol=1.e-6)
                self.assertEqual(len(np.unique(row[:,3:6],axis=0)),4 if pair else 2)
                uvs=row[:,6:].copy()
                uvs[:,1]=1-uvs[:,1]
                uv=uvs.reshape(-1,3,2)
                before=uv.copy()
                self.assertGreater(pack_uv(uv,'Sprig',atlas=True),.1)
                np.testing.assert_array_equal(uv,before)
                self.assertTrue((area2(uv.astype('f2'))<0).all())
                scale=.5 if tile is not None else 1.
                off=np.array([tile%2,tile//2])*.5 if tile is not None else np.zeros(2)
                actual=(uvs.astype('f2').astype(float)-off)/scale
                self.assertTrue(np.all((actual>0)&(actual<1)))
                centre=actual[:,0]==.5
                for z,v in ((0,.98),(.6,.02)):
                    match=centre & np.isclose(row[:,2],origin[2]+z)
                    self.assertTrue(match.any())
                    np.testing.assert_allclose(actual[match,1],v,atol=.0005)
                    self.assertLess(np.max(np.abs(row[match,:3]-(origin+[0.,0.,z]))),1.e-6)

    def test_placement(self):
        fern=lambda f:twyllbek.brake(f,0,0,0,47)
        for k,build in [('Ivy',civic.planted),('Creeper',kit.garland),('Fern',fern)]:
            def sample(active,profile='game',lod=0):
                f=Fabric(k,lod,profile=profile)
                with patch('leafsheet.enabled',return_value=active):
                    build(f)
                return f
            self.assertNotIn('leafcards',sample(True,'source').faces)
            self.assertFalse(sample(False,lod=1).faces)
            self.assertFalse(sample(True,"source",1).faces)
            original=sample(False)
            game=sample(True)
            self.assertFalse(game.hulls)
            self.assertNotIn('leafcards',original.faces)
            self.assertEqual(original.r.getstate(),game.r.getstate())
            self.assertEqual(set(game.faces),{'leafcards','moss'})
            a=original.pack(META,detail='master')
            b=game.pack(META,detail='master')
            self.assertLess(sum(map(len,b.values())),.52*sum(map(len,a.values())))
            uv=b['leafcards'][:,6:]
            ids=(2*np.floor(2*(1-uv[:,1]))+np.floor(2*uv[:,0])).astype(int)
            self.assertEqual(set(ids),{'Ivy':{1},'Creeper':{3},'Fern':{0}}[k])

            # Test after the shared fibre displacement, not only the centreline plan.
            which=np.isclose(uv[:,0]%.5,.25) & np.isclose(uv[:,1]%.5,.01)
            origins=np.unique(b['leafcards'][which,:3],axis=0)
            self.assertEqual(len(origins),{'Ivy':48,'Creeper':37,'Fern':6}[k])
            stems=b['moss'][:,:3].reshape(-1,3,3)
            for root in origins:self.assertGreater(winding(stems,root),.99)

    def test_distant_sprigs(self):
        for key,fn,tris in [('Ivy',civic.planted,122),('Creeper',kit.garland,92)]:
            close=Fabric(key,0,profile='game')
            far=Fabric(key,1,profile='game')
            with patch('leafsheet.enabled',return_value=True):
                fn(close)
                fn(far)
            self.assertEqual(set(far.faces),{'leafcards'})
            self.assertFalse(far.hulls)
            self.assertFalse(far.sockets)
            self.assertEqual(far.r.getstate(),close.r.getstate())
            pairs=close.faces['leafcards']
            self.assertEqual(len(pairs),tris)
            leads=[r for r in far.faces['leafcards'] if r[1][0,0]<.25]
            self.assertEqual(len(leads),48 if key=='Ivy' else 37)
            sprays=[r for r in far.faces['leafcards'] if r[1][0,0]>.5]
            centres=np.array([.5*(c[0]+c[1]) for c,_,_ in sprays])
            # Every base has a stem. Only the wall ends are unpaired.
            ends=np.array([[c[3],c[2]] for c,_,_ in leads])
            starts=np.array([c[:2] for c,_,_ in leads])
            error=np.linalg.norm(starts[:,None]-ends[None,:],axis=3).max(2).min(1)
            self.assertEqual((error>1.e-7).sum(),18 if key=='Ivy' else 10)
            for point in centres:
                self.assertLess(np.min(np.linalg.norm(ends.mean(1)-point,axis=1)),1.e-7)
            for c,_,_ in leads:
                endpoint=.5*(c[2]+c[3])
                self.assertLess(np.min(np.linalg.norm(centres-endpoint,axis=1)),1.e-7)
            self.assertEqual(len(sprays)*2,tris)
            for (a,ua,_),(b,ub,_),(c,uc,_) in zip(pairs[::2],pairs[1::2],sprays,strict=True):
                # A single distant quad spans both near flanks.
                np.testing.assert_array_equal(uc, [ua[0],ub[1],ub[2],ua[3]])
                np.testing.assert_allclose(.5*(c[0]+c[1]),a[1],atol=1.e-8)
                np.testing.assert_allclose(.5*(c[2]+c[3]),a[2],atol=1.e-8)
                np.testing.assert_allclose(c[1]-c[0],b[1]-a[0],atol=1.e-8)
            rows=far.pack(META)['leafcards']
            self.assertEqual(len(rows)//3,tris+2*len(leads))
            uv=rows[:,6:].reshape(-1,3,2).copy()
            uv[:,:,1]=1-uv[:,:,1]
            self.assertGreater(pack_uv(uv,key,atlas=True),.003)
            self.assertTrue((area2(uv.astype('f2'))<0).all())

    def test_broad_lances(self):
        import random
        for lod in (0,1):
            for seed in (1,19,211):
                f=Fabric('IvyMat0',lod,profile='game')
                with patch('leafsheet.enabled',return_value=True):
                    twyllbek.underleaf(f,0,0,0,.43,.81,random.Random(seed))
                self.assertEqual(set(f.faces),{'leafcards'})
                self.assertFalse(f.hulls)
                rows=f.pack(META,detail='master')['leafcards']
                self.assertEqual(len(rows)//3,20 if lod else 88)
                uv=rows[:,6:].reshape(-1,3,2).copy()
                uv[:,:,1]=1-uv[:,:,1]
                self.assertGreater(pack_uv(uv,'IvyMat0',atlas=True),.02)
                self.assertTrue((area2(uv.astype('f2'))<0).all())
                self.assertTrue(((uv[:,:,1]>.5)&(uv[:,:,1]<1)).all())
                # Every triangle samples one complete strip, even after SSE quantisation.
                strip=np.floor(4*uv[:,:,0].astype('f2')).astype(int)
                self.assertTrue((strip==strip[:,:1]).all())
                self.assertEqual(set(strip[:,0]),{0,1})
                self.assertEqual(int(np.sum(strip[:,0])),4 if lod else 24)
                t=rows[:,:3].reshape(-1,3,3).astype(float)
                cross=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
                self.assertTrue(((cross*rows[::3,3:6]).sum(1)>.0001).all())

    def test_faults(self):
        f=Fabric('Sprig')
        for tile,width,z in ((-1,.3,1),(4,.3,1),(0,0,1),(0,.2,0),(1,.2,np.nan)):
            with self.assertRaises(ValueError):
                leafcards.sprig(f,(0,0,0),(0,0,z),width,tile=tile)
        self.assertFalse(f.faces)
        with self.assertRaises(ValueError):
            pack_uv(np.array([[[.1,.1],[.2,.5],[.9,1.1]]]),'Sprig',atlas=True)

if __name__=='__main__':unittest.main()
