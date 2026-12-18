"""Portable reed settlements, including stepped collision and stilt deck laps."""
from pathlib import Path
import math,sys,unittest
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
for sub in ('kits/core','kits/materials','kits/blackwood','cities/gideon','targets/skyrim-se','review','viewer'):
    sys.path.append(str(ROOT/sub))

from fabric import Fabric,frame
import reed_set as kit


def stock(lib,key,lod):
    f=Fabric(key,lod,profile='game')
    lib[key](f)
    return f


class ReedSet(unittest.TestCase):
    def test_rakes_and_door(self):
        for count in (1,2,3,5):
            for w in (5.68,5.731,7.012,8.7):
                for height in (.95,1.24):
                    for porch in (True,False):
                        for abut in (False,True):
                            rows=[]
                            start,front,rear=kit.hamlet.assemble(kit.compose.Group(rows),count,w,porch,2,height,abut)
                            keys=[r[0] for r in rows]
                            self.assertEqual(keys.count('ReedFloor'),count)
                            self.assertEqual(keys.count('RidgeFork'),2-abut)
                            self.assertEqual(keys.count('ReedAbutment'),abut)
                            self.assertEqual(rows[keys.index('Leaf')][1:5],[0,front-.081,.54,0])
                            self.assertEqual(rows[keys.index('ReedEnd')][4],math.pi)
                            self.assertAlmostEqual(rear-start,2.4*count+1.44*porch)
                            for k,_,_,z,_,_,u,v,t in rows:
                                if k in ('ReedVent','ReedSide'):
                                    self.assertLessEqual(z+.457*t,.496)
                                    self.assertAlmostEqual(z+2.349*t,2.349*height)

    def test_stairs_have_continuous_bearing(self):
        lib={}
        kit.hamlet.register_parts(lib)
        for w,d,r,b,cheek in ((5.084,4.138,1.93,1,False),(5.02,3.372,1.613,0,False),
                              (4.948,3.288,1.578,-1,True),(8.2,7.2,4.392,1,False)):
            key=kit.reedcourt.house(kit.compose.Group([]),w,d,r,b,cheek,lib)
            for lod in (0,1):
                for shape,front in ((key,-d),('HutStep',0),('HutPorch',0)):
                    f=stock(lib,shape,lod)
                    steps=sorted((y-D/2-front,y+D/2-front,z+H/2) for x,y,z,W,D,H,*_ in f.hulls
                                 if abs(x)<.01 and W>1.95 and .15<H<.18)
                    self.assertEqual(len(steps),3 if shape==key else 4)
                    self.assertLess(steps[0][0],-1.15)
                    self.assertGreaterEqual(steps[-1][1],0.)
                    self.assertAlmostEqual(steps[-1][2],.54,delta=.003)
                    for (a,b,z),(c,e,t) in zip(steps,steps[1:]):
                        self.assertLessEqual(c,b)
                        self.assertLessEqual(t-z,.181)

    def test_court_doors_vents_and_liners(self):
        spec=dict(pose=[-12.771,14.1,1.8,27],houses=[
            dict(id='A',x=-13,type='hut',width=7.113,count=3,height=1.24,hearth=True,ruin=dict(height=8,depth=1.2)),
            dict(id='B',x=3,type='outshut',width=5.13,depth=4.17,rise=1.96,hearth=True,cheek=True)])
        rows,lib,jobs,site=kit.design(spec)
        for host,job in jobs.items():
            ext=rows[job['exteriorOrdinal']]
            self.assertEqual((ext[0],ext[5]),('Leaf',host))
            np.testing.assert_allclose(job['exteriorPose'],ext[1:5])
            self.assertIn(host+'Rear',site['stations'])
            M=frame(ext[4])
            origin=ext[1:4]-M@job['transform'][:3]
            for lod in (0,1):
                f=stock(lib,job['shell'],lod)
                flue=next(q for q in f.sockets if q[0]=='flue')
                p=origin+M@flue[1:4]
                cap=next(q for q in rows if q[0]=='SmokeHat' and q[5]==host)
                np.testing.assert_allclose(cap[1:3],p[:2])
                shaft=stock(lib,cap[0],lod)
                self.assertLess(min(t[:,2].min() for t,_,_ in shaft.faces['fired'])+cap[3],p[2]-.08)
                if host=='A':
                    screens=[(M.T@(q[1:4]-origin))[1:].copy() for q in rows if q[0]=='ReedVent']
                    s=next(q for q in stock(lib,'ReedVent',lod).sockets if q[0]=='screen')
                    for p,q in zip(screens,[q for q in rows if q[0]=='ReedVent']):p[1]+=s[3]*q[-1]
                    openings=[q[2:4] for q in f.sockets if q[0]=='daylight']
                    np.testing.assert_allclose(sorted(screens,key=lambda r:r[0]),sorted(openings),atol=1e-6)

    def test_round_street(self):
        spec=dict(water=[-3.14,-1.85,-6.71],houses=[
            dict(id='North',type='lodge',x=-12,pitch=.86,trim='lozenge',reach=4.7,offset=2),
            dict(id='South',type='lodge',x=0,pitch=1.177,trim='straw',reach=9.083,hearth=True)])
        rows,lib,jobs,site=kit.design(spec)
        rotated=kit.design(dict(spec,pose=[-22,111,2,193]))[0]
        for r,q in zip(rows,rotated):
            self.assertEqual(r[0],q[0])
            np.testing.assert_allclose(frame(math.radians(193))@r[1:4]+[-22,111,2],q[1:4])
        self.assertEqual(sum(q[0]=='Turn' for q in rows),2)
        self.assertIn('SouthLink',site['paths'])
        for lod in (0,1):
            for key in lib:
                if key.startswith(('WalkBed','PadBed','DryFloor')):
                    f=stock(lib,key,lod)
                    pts=np.concatenate([v for v,*_ in f.faces['drift']])
                    if key.startswith('PadBed'):self.assertGreater(pts[:,0].max(),1.66)
                    if key.startswith('DryFloor'):self.assertGreater(pts[:,1].max(),4)
                    if key.startswith('WalkBed'):self.assertGreater(pts[:,0].max(),1.54)
                    self.assertTrue(-.13<pts[:,2].max()<-.035)
                if key in ('Trestle','Ropewalk','Turn'):
                    f=stock(lib,key,lod)
                    self.assertLess(min(v[:,2].min() for v,*_ in f.faces['drift']),-7.77)

    def test_reject_impossible_sites(self):
        h=dict(id='House',x=0,type='hut',width=5.68,count=1)
        l=dict(id='Home',x=0,type='lodge',reach=4)
        for spec in [dict(houses=[dict(h,hearth=True)]),dict(houses=[h,dict(h,id='Next',x=4)]),
                     dict(houses=[dict(h,ruin=dict(height=4,depth=1))]),dict(houses=[dict(h,height=.72)]),
                     dict(houses=[dict(h,type='outshut',depth=4,rise=1.47)]),
                     dict(houses=[l]),dict(water=[-2,-1,-8],houses=[l]),
                     dict(water=[-1,.1,-6],houses=[l])]:
            with self.subTest(spec=spec),self.assertRaises(ValueError):kit.design(spec)


if __name__=='__main__':
    unittest.main()
