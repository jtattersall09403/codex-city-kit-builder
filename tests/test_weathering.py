"""Construction and export invariants for local losses in exposed masonry."""
from pathlib import Path
import sys
import unittest
import numpy as np

for folder in ('kits/core','kits/blackwood','kits/materials','cities/gideon','targets/skyrim-se'):
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/folder))
from fabric import Fabric
import watchwalk
from weathering import Loss, apply, variant
from uvpack import pack_uv

class Weather(unittest.TestCase):
    def test_emission(self):
        rows=[]
        watchwalk.article(lambda *a:rows.append(a),weather={'rail1':'rain','rail3':'rain','landing':'ruin'})
        refs=[r[0] for r in rows]
        self.assertEqual(refs.count('WatchGuardRain'),2)
        self.assertEqual(refs.count('QuayRespondRuin'),1)
        self.assertEqual(refs.count('WatchGuard'),7)
        self.assertTrue(all(r[2]<0 for r in rows if r[0].endswith(('Rain','Ruin'))))
        for bad in ({'rail5':'rain'},{'rail1':'unlisted'},{'landing':'rain'}):
            with self.assertRaises(ValueError):watchwalk.article(lambda *a:None,lower=False,weather=bad)

    def test_packed(self):
        signatures=watchwalk.wear_options()
        meta={m:[2] for m in ('freestone','patina','ivory')}
        def build(key,level,make):
            f=Fabric(key,level)
            make(f)
            return f,f.pack(meta)
        for name,maker in [('QuayRespond',watchwalk.gallery_order),('WatchGuard',watchwalk.watchguard)]:
            for level in (0,1):
                base,v=build(name,level,maker)
                for suffix in ('Rain','Ruin'):
                    key=name+suffix
                    host,out=build(key,level,signatures[key])
                    self.assertEqual(host.hulls,base.hulls)
                    self.assertEqual(host.sockets,base.sockets)
                    self.assertEqual(set(out),set(v))
                    extra=0
                    for m,src in v.items():
                        actual=out[m]
                        if level:
                            self.assertTrue(np.array_equal(src,actual))
                            continue
                        extra+=(len(actual)-len(src))//3
                        self.assertEqual((len(actual)+59999)//60000,(len(src)+59999)//60000)
                        self.assertTrue(np.isfinite(actual).all())
                        self.assertGreater(pack_uv(actual[:,6:].copy().reshape(-1,3,2),m),0)
                        np.testing.assert_allclose(np.linalg.norm(actual[:,3:6],axis=1),1,atol=1.e-5)
                    if not level:self.assertTrue(0<extra<=1000)

    def test_seam_and_limit(self):
        # Two triangles share a physical edge across a whole-repeat UV seam.
        p=np.array([[0,0,0],[1,0,0],[1,1,0],[0,0,0],[1,1,0],[0,1,0]],'f')
        v=np.column_stack((p,np.tile([0,0,1],(6,1)),p[:,:2])).astype('f')
        v[3:,6:]+=2
        stamp=Loss('freestone',(.5,.5,0),(0,0,-1),(.14,.14,.09),.024,.055)
        before={'freestone':v}
        with self.assertRaises(ValueError):apply(before,[stamp],10)
        actual=apply(before,[stamp],1400)['freestone']
        np.testing.assert_array_equal(v[:,:3],p)
        face=actual[:,:3].reshape(-1,3,3)
        winding=np.cross(face[:,1]-face[:,0],face[:,2]-face[:,0])
        self.assertGreater(winding[:,2].min(),0)
        self.assertLess(face[:,:,2].min(),-.018)
        self.assertLessEqual(face[:,:,2].max(),0)
        diag=actual[actual[:,0]==actual[:,1]]
        a,b=(diag[diag[:,6]<2],diag[diag[:,6]>=2])
        self.assertEqual(set(map(tuple,a[:,:3])),set(map(tuple,b[:,:3])))
        self.assertGreater(len(a),4)
        for m in ('glass','oak','unknown'):
            with self.assertRaises(ValueError):variant('Stone',lambda f:None,[Loss(m,stamp.centre,stamp.inward,stamp.radii,.02)])


class QuarriedStock(unittest.TestCase):
    def test_exposed_corner_winding_and_closure(self):
        from weathering import block
        import tooling
        for sx,sy in ((1,1),(-1,1),(-1,-1),(1,-1)):
            for pitch in (.049,.068,.086):
                f=Fabric('Test')
                with f.at(-sx*2.394,-sy*2.172,.34):
                    block(f,'worn',0,0,.571,.61,.63,.335,.017,(sx,sy),pitch=pitch)
                stream=f.pack({'worn':[1.701]})['worn']
                v=stream[:,:3].reshape(-1,3,3)
                self.assertLess(len(v),580)
                dot=np.sum((v.mean(axis=1)+[sx*2.394,sy*2.172,-.911])*
                    np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]),axis=1)
                self.assertTrue(np.all(dot>0))
                ids=tooling.identify(stream)[1].reshape(-1,3)
                e=np.stack([ids,np.roll(ids,1,axis=1)],axis=2).reshape(-1,2)
                _,counts=np.unique(np.sort(e,axis=1),axis=0,return_counts=True)
                self.assertTrue(np.all(counts==2))
                self.assertGreater(pack_uv(stream[:,6:].copy().reshape(-1,3,2),'worn'),0)


class Piers(unittest.TestCase):
    def test_support(self):
        from southcellar import spread, pier
        self.assertAlmostEqual(.61+2*spread(.412,.076),.762)
        self.assertEqual(spread(1.44,.076),0)
        for lod in (0,1):
            a,b=Fabric('Pier',lod),Fabric('Pier',lod)
            pier(a,2.394,2.172)
            pier(b,2.394,2.172,batter=.076)
            self.assertEqual(b.hulls[0],a.hulls[0])
            self.assertAlmostEqual(b.hulls[1][3],.824)
            self.assertAlmostEqual(b.hulls[2][3],.762)
            high=[]
            for f in (a,b):
                pts=np.concatenate([v for part in f.faces.values() for v,_,_ in part])
                high.append(pts[pts[:,2]>1.6])
            np.testing.assert_array_equal(*high)
        for bad in (-.02,.089,float('nan')):
            with self.assertRaises(ValueError):pier(Fabric('Pier'),2,2,batter=bad)

if __name__=='__main__':unittest.main()
