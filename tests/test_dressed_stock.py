"""Stringcourse datums, continuous stock and automatic selection."""
from pathlib import Path
import json
import sys
import unittest
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'kits/core'))
from fabric import Fabric
from dressed_stock import course, eligible

META = json.loads((ROOT/'kits/materials/scales.json').read_text())


class DressedStock(unittest.TestCase):
    def test_selection(self):
        self.assertTrue(eligible('ivory', 1.78, .40, .082))
        self.assertTrue(eligible('freestone', .381, 3.2, .144))
        for m, size in [('brick', (3.2,.38,.144)), ('oak', (3.2,.38,.144)),
                        ('freestone', (.218,.263,3.285)), ('patina', (.70,.70,.09))]:
            self.assertFalse(eligible(m, *size))
        f = Fabric('Grille', 1)
        self.assertFalse(course(f, 'ivory', 0,0,0,1.78,.4,.082,.009,(0,0)))
        self.assertFalse(f.faces)

    def test_dressed_ledge(self):
        # Check the exact shape of the capped window stock in both plan axes.
        for w,d in [(1.78,.4),(.4,1.78)]:
            f = Fabric('Grille')
            g = Fabric('Grille')
            shifts = (g.r.random(), g.r.random())
            f.box('ivory', 0,0,0,w,d,.082,.009,True)
            self.assertTrue(course(g, 'ivory', 0,0,0,w,d,.082,.009,shifts))
            self.assertEqual(g.r.getstate(), f.r.getstate())
            self.assertEqual(len(f.hulls), 1)
            self.assertEqual(f.hulls[0][3:6], [w,d,.082])
            self.assertEqual(len(g.faces['ivory']), len(f.faces['ivory']))
            xyz = np.vstack([p for p,uv,s in f.faces['ivory']])
            np.testing.assert_allclose(np.max(abs(xyz),axis=0),[w/2,d/2,.041])
            front = xyz[:,int(w>d)]
            lip = xyz[(front<-.19)&(xyz[:,2]>.006)]
            self.assertGreater(np.ptp(lip[:,2]), .006)
            self.assertGreater(len(np.unique(lip[:,int(w<d)])),40)
            rows = f.pack(META)['ivory']
            self.assertTrue(np.isfinite(rows).all())
            p = rows[:,:3].reshape(-1,3,3).astype(float)
            normal = np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
            self.assertGreater(np.sum(normal*p[:,0]), 0)
            self.assertGreater(np.linalg.norm(normal,axis=1).min(),1e-10)
            # Check opposite half-edges including the seam and the end fans.
            ids = np.unique(rows[:,:3],axis=0,return_inverse=True)[1].reshape(-1,3)
            a = ids.astype('i8').ravel()
            b = np.roll(ids,-1,axis=1).astype('i8').ravel()
            stride = a.max()+1
            np.testing.assert_array_equal(np.sort(a*stride+b),np.sort(b*stride+a))
            self.assertEqual(len(np.unique(a*stride+b)),len(a))

    def test_weather_drip(self):
        # A 35 mm exposed return used to stretch down to the centre bed.
        # Test all of its broad lower surfaces, including the slopes that
        # disappear into the bearing. Rotate the long axis independently.
        for w,d in ((1.78,.4),(.4,1.78)):
            with self.subTest(width=w):
                params=('ivory',0,0,2.646,w,d,.082,.009,True)
                wet=Fabric('Grille')
                dry=Fabric('Grille')
                wet.box(*params,drip=True)
                dry.box(*params)
                self.assertEqual(wet.hulls,dry.hulls)
                self.assertEqual(wet.r.getstate(),dry.r.getstate())
                raw=np.vstack([p for p,_,_ in wet.faces['ivory']])
                u=raw[:,1] if w>d else -raw[:,0]
                stations=raw[(u>-.18)&(u<-.155)&(raw[:,2]<2.621)]
                self.assertGreater(len(stations),30)
                self.assertGreater(np.median(stations[:,2]),2.609)
                data=wet.pack(META,detail='assembly')['ivory']
                self.assertTrue(np.isfinite(data).all())
                tri=data[:,:3].reshape(-1,3,3)
                span=tri[:,:,0] if w>d else tri[:,:,1]
                face=tri[:,:,1] if w>d else -tri[:,:,0]
                mask=((face.min(1)<-.16)&(tri[:,:,2].max(1)<2.622)
                      &(abs(span).max(1)<.831))
                panel=tri[mask]
                self.assertGreater(len(panel),200)
                self.assertLess(np.linalg.norm(panel-np.roll(panel,1,axis=1),axis=2).max(),.055)
                self.assertLess(len(tri),len(dry.pack(META,detail='assembly')['ivory'])/3*1.25)
                # Opposed directed edges close the cut through each end.
                ids=np.unique(data[:,:3],axis=0,return_inverse=True)[1].reshape(-1,3)
                x=ids.astype('i8').ravel()
                y=np.roll(ids,-1,axis=1).astype('i8').ravel()
                stride=x.max()+1
                np.testing.assert_array_equal(np.sort(x*stride+y),np.sort(y*stride+x))
                self.assertEqual(len(np.unique(x*stride+y)),len(x))
                far=Fabric('Grille',1)
                far.box(*params,drip=True)
                self.assertEqual(far.hulls,wet.hulls)
                self.assertEqual(len(far.pack(META)['ivory']),36)
        with self.assertRaises(ValueError):
            Fabric('Drip').box('ivory',0,0,1,.71,.14,.065,drip=True)

    def test_exposed_lip_development(self):
        # Face grain runs across the eased returns. Bound the ratio of
        # physical lengths represented by each UV basis, in metres.
        for w,d in ((1.78,.40),(.40,1.78)):
            with self.subTest(width=w):
                f=Fabric('Grille')
                f.box('ivory',0,0,2.646,w,d,.082,.009,True,drip=True,exposed=True)
                raw=np.vstack([p for p,q,s in f.faces['ivory']])
                np.testing.assert_allclose(np.abs(raw-[0,0,2.646]).max(0),[w/2,d/2,.041])
                t=f.pack(META,detail='assembly')['ivory'].reshape(-1,3,8).astype(float)
                self.assertLess(len(t),3500)
                p=t[:,:,:3]
                uv=t[:,:,6:]*META['ivory'][0]
                self.assertTrue(np.isfinite(t).all())
                grad=np.linalg.solve(np.diff(uv,axis=1),np.diff(p,axis=1))
                scale=np.linalg.svd(grad,compute_uv=False)
                stretch=scale[:,0]/scale[:,1]
                u,v,z=p.mean(1).T
                a,b=(u,v) if w>d else (v,-u)
                near=(abs(a)<.861)&(b<-.158)
                length=np.linalg.norm(p-np.roll(p,1,axis=1),axis=2).max(1)
                self.assertGreater(near.sum(),1400)
                self.assertLess(np.percentile(stretch[near],95),1.28)
                self.assertLess(np.percentile(length[near],95),.04)
                self.closed(p)

    def closed(self,p):
        ids=np.unique(p.reshape(-1,3),axis=0,return_inverse=True)[1].reshape(-1,3)
        a=ids.astype('i8').ravel()
        b=np.roll(ids,-1,axis=1).astype('i8').ravel()
        stride=a.max()+1
        np.testing.assert_array_equal(np.sort(a*stride+b),np.sort(b*stride+a))
        self.assertEqual(len(np.unique(a*stride+b)),len(a))

    def test_exposed_returns(self):
        for dims in ((.218,.263,3.285,.009),(3.2,.381,.144,.016),(1.67,.338,.159,.017)):
            with self.subTest(dims=dims):
                f=Fabric('Rebate')
                g=Fabric('Rebate')
                params=('freestone',0,0,1.66,*dims,True)
                f.box(*params,exposed=True)
                g.box(*params)
                self.assertEqual(f.hulls,g.hulls)
                self.assertEqual(f.r.getstate(),g.r.getstate())
                raw=np.vstack([p for p,q,s in f.faces['freestone']])
                np.testing.assert_allclose(np.ptp(raw,0),dims[:3])
                p=f.pack(META,detail='assembly')['freestone'][:,:3].reshape(-1,3,3)
                self.closed(p)
                for wet in [True,False]:
                    far=Fabric('Rebate',1)
                    far.box(*params,exposed=wet)
                    if wet:previous=far.pack(META)['freestone']
                    else:np.testing.assert_array_equal(far.pack(META)['freestone'],previous)

    def test_socket_pads(self):
        f = Fabric('SignWall')
        course(f,'freestone',0,0,0,3.2,.381,.144,.016,(.15,.32))
        v = np.vstack([p for p,uv,s in f.faces['freestone']])
        seat = v[(abs(abs(v[:,0])-1.187)<.123)&(v[:,1]<0)&(abs(v[:,2])<.037)]
        self.assertGreater(len(seat), 8)
        np.testing.assert_allclose(seat[:,1],-.381/2)


if __name__=='__main__':
    unittest.main()
