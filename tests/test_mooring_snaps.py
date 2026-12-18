"""Regenerate the fitted line even when there is no detached recipe cache."""
import json, sys, unittest
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
for path in ('kits/core','kits/blackwood','kits/materials','cities/gideon','review'):
    sys.path.append(str(ROOT/path))
from fabric import Fabric, frame
import compose, waterside, settlement, roomcheck

class Mooring(unittest.TestCase):
    def test_packed_lead(self):
        scales=ROOT/'kits/materials/scales.json'
        meta=json.loads((scales if scales.exists() else Path('materials/index.json')).read_text())
        for kind,craft in [('berth','lighter'),('landing','Ferry')]:
            rows=compose.compile_plan({'site':[dict(recipe=kind,id='lead',parameters=dict(craft=craft))]})
            lib=settlement.registry(rows)
            for lod in (0,1):
                obstacles=[];painters=[]
                for k,x,y,z,a,_,*scale in rows:
                    f=Fabric(k,lod,profile='game');lib[k](f)
                    R=frame(a)
                    t=np.vstack([data[:,:3] for data in f.pack(meta).values()])
                    tri=((t*scale)@R.T+[x,y,z]).reshape(-1,3,3)
                    if k.startswith('Painter_'):
                        p,q=[R@v[1:4]+[x,y,z] for v in f.sockets]
                        painters.append((p,q,tri))
                    else:obstacles.append(tri)
                scene=roomcheck.EmbreeScene()
                mesh=roomcheck.TriangleMesh(scene,np.concatenate(obstacles).astype('f'))
                for p,q,t in painters:
                    # Shoot a ray along each edge in both directions. Only
                    # the two 170 mm terminal seats may enter the assembly.
                    axis=(q-p)/np.linalg.norm(q-p)
                    a=t.reshape(-1,3)
                    for side in (-1,1):
                        d=(np.roll(t,side,axis=1)-t).reshape(-1,3)
                        hit=scene.run(a.astype('f'),d.astype('f'),output=1)
                        take=(hit['geomID']>=0)&(hit['tfar']<=1.)
                        points=a[take]+d[take]*hit['tfar'][take,None]
                        u=(points-p)@axis
                        self.assertGreater(len(u),0)
                        self.assertLess(u.min(),.17)
                        self.assertGreater(u.max(),np.linalg.norm(q-p)-.17)
                        self.assertFalse(((u>.17)&(u<np.linalg.norm(q-p)-.17)).any())

    def test_placement(self):
        for kind,craft in [('berth','coaster'),('berth','lighter'),('berth','twin'),
                            ('slip','Canoe'),('slip','TailRaft'),('landing','Wherry'),
                            ('landing','Ferry'),('landing','Canoe'),('landing','TailRaft')]:
            options=dict(craft=craft)
            if kind=='landing':options['host']=True
            rows=compose.compile_plan({'site':[dict(recipe=kind,id='snap',parameters=options,
                                                   pose=[28.,-107.,.563,143.])]})
            lib=settlement.registry(rows)
            eyes=[];anchors=[];mast=[];cabin=[]
            for k,x,y,z,a,_,*size in rows:
                if k not in ('Walk','Coaster','TwinDeck','Lighter','Rig','LowStage','Stake',craft) and not k.startswith('Painter_'):
                    continue
                f=Fabric(k,1,profile='game');lib[k](f)
                for name,u,v,w,_ in f.sockets:
                    p=np.array([x,y,z])+frame(a)@([u,v,w]*np.array(size))
                    if name=='eye':eyes.append(p)
                    if name in ('bitt','bitt'+craft):anchors.append(p)
                    if name=='mast':mast.append(p)
                    if name=='cabin':cabin.append(p)
            self.assertEqual(len(eyes),4,craft)
            matched=[]
            for p in eyes:
                distance=np.linalg.norm(p-np.array(anchors),axis=1)
                self.assertLess(distance.min(),.00072,craft)
                matched.append(distance.argmin())
            self.assertEqual(len(set(matched)),4)
            if craft in ('coaster','lighter'):
                self.assertEqual(len(mast),2)
                np.testing.assert_allclose(*mast,atol=1.e-6)
                self.assertEqual(len(cabin),int(craft=='coaster'))

    def test_measurements(self):
        for key in ('Painter_397_170_44','Painter_5384_701_50'):
            for lod in (0,1):
                f=Fabric(key,lod,profile='game')
                waterside.fitted(key)(f)
                run,fall,d,sag=waterside.dimensions(key)
                section=np.vstack([p for p,_,_ in f.faces['cord']])
                data=f.pack({'cord':[.471]})['cord']
                self.assertTrue(np.isfinite(data).all())
                self.assertLess(len(data)//3,420 if not lod else 35)
                # Y is normal to the vertical plane of either lead.
                self.assertAlmostEqual(np.ptp(section[:,1]),d,delta=.003)
                # Twisted yarn relief can add up to 3 mm on either edge.
                self.assertAlmostEqual(np.ptp(data[:,1]),d,delta=.006)
                p=np.asarray([e[1:4] for e in f.sockets])
                np.testing.assert_allclose(p,[[0,0,0],[run,0,-fall]],atol=.00001)
                self.assertGreater(sag,0)
        for bad in ('Painter_3_32_20','Painter_4000_28_600','Painter_4000_-2_36'):
            with self.assertRaises(ValueError):waterside.fitted(bad)
        rows=[]
        waterside.line(compose.Group(rows),[0,0,1.713],[4,0,1],legacy=True)
        self.assertEqual(rows[0][0],'Painter')
        np.testing.assert_allclose(rows[0][6:],np.ones(3))
if __name__=='__main__':unittest.main()
