"""Isolated, portable regression. No city bake, plans or graphics needed."""
import math, sys, unittest
from pathlib import Path
from copy import deepcopy
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
for sub in ('kits/core','kits/materials','kits/blackwood','cities/gideon','targets/skyrim-argonia','src'):
    sys.path.append(str(ROOT/sub))
import compose, curtain_band
from fabric import Fabric,around
from streets import leaf

def fixture(degrees=26,depth=3.36,pitch=3.60):
    return [dict(spans=[6.4]*3,turn=i*degrees,depth=depth,pitch=pitch,
        homes=[dict(name='Home'+str(i*2+j),face=m,door=j,gallery=i)
            for j,m in enumerate(('brick','ochre'))]) for i in range(2)]

def assemble(runs,guards=()):
    rows=[]
    homes,fits,rooms,report=curtain_band.article(compose.Group(rows),runs,guards=guards)
    return rows,homes,fits,rooms,report

def visual(f):
    return np.asarray([p[[0,i,i+1]] for group in f.faces.values()
        for p,uv,shift in group for i in range(1,len(p)-1)],dtype='f')

class TestCurtain(unittest.TestCase):
    def test_turns(self):
        for deg,d,p in ((26,3.36,3.60),(-17,3.2,3.56),(0,3.53,3.74)):
            rows,homes,fits,rooms,info=assemble(fixture(deg,d,p))
            self.assertLess(info['joinError'],1e-6)
            self.assertAlmostEqual(info['area'],info['nominal'])
            self.assertEqual(len(rooms),4)
            count=lambda name:sum(r[0].startswith(name) for r in rows)
            self.assertEqual(count('WardParty'),2)
            self.assertEqual(count('WardReturn'),4)
            self.assertEqual(count('WardBond'),int(bool(deg)))
            self.assertEqual(count('Leaf'),4)
            for fit,r in zip(fits,rooms):
                self.assertEqual(r.name,fit['host'])
                key,x,y,z,yaw,*_=next(q for q in rows if q[0]=='Leaf' and q[5]==fit['host'])
                X,Y,Z,a=fit['frame']
                np.testing.assert_allclose([x,y,z],[*(np.asarray([X,Y])+around(*r.entry[:2],a)),Z])
                self.assertAlmostEqual(math.cos(yaw-a-r.entry[3]),-1)
                f=Fabric(r.shell,1,profile='game');r.build(f)
                self.assertEqual(len(r.reserves),4)
                # A berth turned onto the rear ledge stays in front of the party pier.
                berth=r.reserves[0]
                if not berth['position'][3]:self.assertLessEqual(berth['position'][1]+berth['extent'][1]/2,d-.374-.019)
                self.assertEqual(sum(p[0]=='load' for p in f.sockets),1)
                for fit_end in fit['returns']:
                    k=fit_end['key'];component=Fabric(k,1,profile='game')
                    curtain_band.fitted(k)(component)
                    inside=np.array([q[1:4] for q in f.sockets if q[0]=='daylight'])
                    for typ,x,y,z,b in component.sockets:
                        if typ=='daylight':
                            self.assertLess(np.linalg.norm(inside-[x+p*fit_end['side'],y,z],axis=1).min(),1.e-7)
                    self.assertTrue(all(abs(np.linalg.det(np.reshape(q[6:],(3,3)))-1)<1e-6 for q in component.hulls))
    def test_replay(self):
        runs=fixture()
        spec=dict(site=[dict(id='Guard',recipe='curtain-band',pose=[-7,5,3,19],parameters=dict(runs=runs))])
        before=deepcopy(spec)
        rows=compose.compile_plan(spec)
        self.assertEqual(before,spec)
        self.assertEqual(rows,compose.compile_plan(spec))
        library=compose.variants(rows,{q[0] for q in rows if not q[0].startswith('Ward')})
        self.assertTrue(all(k in library for k,*_ in rows if k.startswith('Ward')))
        for key,make in library.items():
            f=Fabric(key,1,profile='game');make(f)
            self.assertTrue(f.faces)
            self.assertTrue(np.isfinite(visual(f)).all())
    def test_limits(self):
        guards=[[(18,-8),(20,-8),(20,-2),(18,-2)]]
        with self.assertRaisesRegex(ValueError,'Protected route'):assemble(fixture(),guards)
        for bad in (fixture(63),fixture(-36),fixture(2,3.77),fixture(3,3.53,3.51)):
            with self.assertRaises(ValueError):assemble(bad)
        for name,value in [('trim',[0,.4]),('spans',[3]),('pitch',3.6011),('homes',[])]:
            runs=fixture();runs[0][name]=value
            with self.assertRaises(ValueError):assemble(runs)
        for bad in ['WardBondN9000000','WardReturnLJ336050000001500000','WardReturnRF335012000001200000']:
            with self.assertRaises(ValueError):curtain_band.fitted(bad)
    def test_gate(self):
        unit=dict(spans=[18.13/3]*3,homes=[dict(name='Tally',occupation='clerk')],trim=[.91,.91])
        rows,homes,fits,rooms,report=assemble([unit],[[(-4,3),(.73,3),(.73,-9),(-4,-9)]])
        self.assertEqual(len(rooms[0].returns),2)
        self.assertEqual(len(fits[0]['returns']),2)
        self.assertEqual(len(rooms[0].routes),5)
        self.assertAlmostEqual(report['area'],(18.13-1.82)*3.36)
    def test_first_hits(self):
        try:
            from roomcheck import direct
            from embreex.rtcore_scene import EmbreeScene
            from embreex.mesh_construction import TriangleMesh
        except ImportError:self.skipTest('Ray suite requires roomcheck dependencies')
        i=np.arange(4096);z=1-(i+.5)/2048;t=i*math.pi*(3-math.sqrt(5))
        radius=np.sqrt(1-z*z)
        rays=np.column_stack([radius*np.cos(t),radius*np.sin(t),z]).astype('f')
        for r in assemble(fixture())[3][1:3]:
            f=Fabric(r.shell,1,profile='game')
            r.build(f)
            with f.at(*r.entry):leaf(f)
            v=visual(f)
            result=direct(v,r.routes)
            self.assertTrue(all(q['clear'] and q['supported'] for q in result.values()),result)
            sc=EmbreeScene();keep=TriangleMesh(sc,v)
            for k,v in r.checks.items():
                origins=np.tile(np.array(v)+[0,0,1.53],(len(i),1)).astype('f')
                hits=sc.run(origins,rays,output=1)
                self.assertFalse((hits['geomID']<0).any(),k)
if __name__=='__main__':unittest.main()
