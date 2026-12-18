"""Site fit of curtain households between askew towers. No city bake needed."""
import json, math, os, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
import numpy as np
import shapely as sh
ROOT=Path(__file__).resolve().parents[1]
for sub in ('kits/core','kits/materials','kits/blackwood','cities/gideon','review'):
    sys.path.append(str(ROOT/sub))
import curtain_homes,backing
RULES=json.loads((ROOT/'cities/gideon/curtain.json').read_text())
from fabric import around

def site(angle=19.,span=7.,count=3,skew=(-15.,21.),trim=(1.7,1.5)):
    a=math.radians(angle);u=np.array(around(1,0,a));L=span*count
    start=np.array([31.,-12.]);end=start+u*(L+4.33)
    scene=[['Belvedere',*start,2.6,a+math.radians(skew[0]),'Curtain',1,1,1]]
    for i in range(count):
        scene.append(['Curtain',*(start+u*(2.165+span*(i+.5))),2.6,a,'Curtain',span/6.4,1,1])
    scene.append(['Bastion',*end,2.6,a+math.radians(skew[1]),'Curtain',1,1,1])
    spec=[dict(id='T1',axis=[start.tolist(),end.tolist()],pitch=3.56,depth=3.2,level=2.75,trim=list(trim),
        homes=[dict(name='Left',occupation='household',use='residence',door=1,gallery=0,face='ochre'),
               dict(name='Right',occupation='clerk',use='residence',door=0,gallery=1,face='brick')])]
    return scene,spec

class TestCurtainHomes(unittest.TestCase):
    def run_site(self,**kw):
        scene,spec=site(**kw);rows=[];lots=[];homes=[dict(name='Old')]
        def at(x,y,a,name,z=2.6):
            def add(k,*v):rows.append((k,name))
            return add
        with tempfile.TemporaryDirectory() as d,patch.object(curtain_homes,'site_plan',lambda n:RULES if n=='curtain.json' else spec):
            cwd=os.getcwd();os.chdir(d);os.mkdir('survey')
            try:
                closed=curtain_homes.place({},at,scene,homes,lambda p,z=None:lots.append((p,z)))
                doc=json.loads(Path('survey/wallhomes.json').read_text())
            finally:os.chdir(cwd)
        return scene,rows,lots,homes,closed,doc
    def test_between_towers(self):
        scene,rows,lots,homes,closed,doc=self.run_site()
        self.assertEqual([h['name'] for h in homes],['Old','Left','Right'])
        self.assertEqual(sum(k=='Leaf' for k,_ in rows),2)
        self.assertEqual(len(closed),2)
        towers=sh.union_all(curtain_homes.guards(scene))
        for poly,z in lots:
            self.assertAlmostEqual(z,2.6)
            self.assertLess(poly.intersection(towers).area,1e-9)
        built=sh.union_all([sh.Polygon(f['footprint']) for f in doc['fits']])
        self.assertAlmostEqual(built.area,doc['report']['area'],6)
        self.assertEqual({r['shell'] for r in doc['rooms']},{'HomeLeft','HomeRight'})
        # Both exposed ends remain wider than a standing body and reach the host.
        for fit,side in zip(doc['fits'],(-1,1)):
            self.assertEqual([r['side'] for r in fit['returns']],[side])
            self.assertGreater(built.distance(towers),.05)
    def test_tower_guard(self):
        with self.assertRaisesRegex(ValueError,'Protected route or tower'):self.run_site(trim=(0,0))
    def shelter(self,bays,skew=7.):
        # A three-bay house whose back runs askew to the wall behind it.
        a=math.radians(180.+skew);u=np.array(around(1,0,a));mid=np.array([18.,6.6])
        scene=[['Curtain',*(mid+u*6.4*i),2.6,a,'Curtain',1,1,1] for i in (-1,0,1)]
        scene.append(['Belvedere',*(mid+u*11.765),2.6,a,'Curtain',1,1,1])
        house=dict(name='Row',centre=[18.,-1.,2.96],yaw=0.,bays=[3,2],levels=2)
        spec=[dict(house='Row',bays=bays,pitch=.42,use='walk')];rows=[];lib={}
        def at(x,y,a,name,z=2.6):
            return lambda k,*v:rows.append((k,x,y,z,a,name))
        with tempfile.TemporaryDirectory() as d,patch.object(curtain_homes,'site_plan',lambda n:RULES if n=='curtain.json' else spec):
            cwd=os.getcwd();os.chdir(d);os.mkdir('survey')
            try:return curtain_homes.shelter(lib,at,scene,[house]),rows,lib,scene
            finally:os.chdir(cwd)
    def test_walk_roof(self):
        records,rows,lib,scene=self.shelter([0,3])
        [r]=records;[(key,x,y,z,a,name)]=rows
        self.assertEqual((key,name,z),(r['key'],'Row',2.96))
        self.assertIn(key,lib)
        self.assertAlmostEqual(r['front'],9.44)
        left,right=r['depths']
        self.assertAlmostEqual((right-left)/r['front'],math.tan(math.radians(7)),5)
        self.assertGreater(min(left,right),1.95)
        self.assertGreater(r['clearUnder'],2.1)
        # The high edge lies on the inner face, 1.05 m inside the wall axis.
        k,cx,cy,_,ca,*_=next(q for q in scene if q[0]=='Curtain')
        for (px,py),t in zip(r['footprint'][2:],(1,0)):
            off=-(px-cx)*math.sin(ca)+(py-cy)*math.cos(ca)
            self.assertAlmostEqual(abs(off),1.05,5)
    def test_walk_refuses_tower(self):
        with self.assertRaises(ValueError):self.shelter([0,3],skew=-31.)
    def test_kit_walk_on_other_wall(self):
        # Another kit's wall: 5 m panels at 1.5 scale, face 0.8 m inside the axis, one keep.
        wall=dict(piece='Rampart',face=.8,panel=5.);a=math.radians(33.);u=np.array(around(1,0,a+math.pi))
        back=np.array([40.,9.])+np.array(around(0,6.4+3.1+.8,a))
        scene=[['Rampart',*(back+u*7.5*i),0.,a+math.pi,'Rampart',1.5,1,1] for i in (-1,0,1)]
        scene.append(['Keep',*(back+u*14.),0.,a,'Rampart',1,1,1])
        house=dict(name='Inn',centre=[40.,9.,.3],yaw=a,bays=[5,4],levels=3);rows=[];lib={}
        at=lambda x,y,a,name,z=0.:lambda k,*v:rows.append((k,name,z))
        blocks=backing.guards(scene,{'Keep':[6.,4.]})
        self.assertAlmostEqual(blocks[0].area,24.)
        [r]=backing.shelter(lib,at,scene,[house],[dict(house='Inn',bays=[1,4],pitch=.5)],wall,blocks)
        self.assertEqual(rows,[(r['key'],'Inn',.3)])
        np.testing.assert_allclose(r['depths'],[3.1,3.1],atol=1e-9)
        self.assertAlmostEqual(r['coverage'],9.44*3.1)
        with self.assertRaisesRegex(ValueError,'tower'):
            backing.shelter(lib,at,scene,[house],[dict(house='Inn',bays=[1,4],pitch=.5)],wall,backing.guards(scene,{'Keep':[22.,4.]}))
        with self.assertRaisesRegex(ValueError,'unseated'):
            backing.shelter(lib,at,scene,[house],[dict(house='Inn',bays=[1,4],pitch=.5)],dict(wall,piece='Curtain'))
    def test_no_scene(self):
        self.assertEqual(curtain_homes.place({},None,None,[],None),[])

if __name__=='__main__':unittest.main()
