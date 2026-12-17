"""Pavement height and collision stay together after a rotation or reflection."""
from pathlib import Path
import math,sys,unittest
import numpy as np
import shapely as sh
ROOT=Path(__file__).resolve().parents[1]
for path in ['kits/core','kits/blackwood']:
    sys.path.append(str(ROOT/path))
from lanes import Apron,install
from fabric import Fabric,frame

class Landing(unittest.TestCase):
    def test_apron_profile(self):
        for yaw in [0.,.431,-1.42,math.pi/2]:
            for side in [1,-1]:
                pt=np.array([5.,-8.,3.])
                a=Apron(pt,pt+frame(yaw)@[4.,0.,0.],2.6,.265,1.97,side=side)
                x,y,z=(pt+a.u*1.5+a.v*np.array([-.4,0,1.3,2.6,2.8])[:,None]).T
                np.testing.assert_allclose(a.height(x,y,np.full_like(y,2.5)),[2.5,3,2.8675,2.735,2.5])
                first,second=a.supports()
                np.testing.assert_allclose(first[1],second[0])
                self.assertAlmostEqual(second[1][2],2.735)
                self.assertAlmostEqual(a.shape.area,4*4.57)
                self.assertAlmostEqual(second[2],4)

    def test_excessive_grade(self):
        for run,drop in [(2,.4),(0,.2),(-2,.2),(2,-.1)]:
            with self.assertRaises(ValueError):Apron((0,0,1),(2,0,1),run,drop,.5)

    def test_real_strip(self):
        a=Apron((1.,3.4,.1192),(5.,3.4,.1192),2,.2,1.6)
        roads={'A':[[0.,0.,0.],[8.,0.,0.]]}
        def grade(x,y):return abs(y)-1,np.zeros_like(y)
        lib={};layout=[]
        install(lib,lambda *args:layout.append(args),roads,lambda _:2.,grade,sh.Polygon(),
                aprons=[a],apron_z=0.,flat=(),detailed=lambda x,y:False)
        points=[];hits=[]
        for key,x,y,z,*_ in layout:
            f=Fabric(key,1)
            lib[key](f)
            points.extend(p+[x,y,z] for p,_,_ in f.faces['wash'])
            hits.extend(t for t in f.hulls if abs(t[4]-4.07)<.0001)
        self.assertEqual(len(hits),2)
        pts=np.vstack(points)
        for y,z in [(3.4,.1192),(5.4,-.0808)]:
            end=pts[(np.abs(pts[:,1]-y)<.00001)&(pts[:,0]>1.1)&(pts[:,0]<4.9)]
            self.assertGreater(len(end),1)
            np.testing.assert_allclose(end[:,2],z)
        with self.assertRaises(ValueError):
            install({},lambda *a:None,roads,lambda _:2.,grade,sh.Polygon(),
                    aprons=[Apron((0,0,0),(4,0,0),2,.2,1.)])

    def test_water_gate_regression(self):
        import json
        sys.path.append(str(ROOT/'review'))
        import aproncheck
        root=ROOT/'cities/gideon'
        limits=json.loads((root/'toll-walk.json').read_bytes())['limitsMM']
        for rev in ['before','after']:
            result=json.loads((root/f'research/toll-{rev}.json').read_bytes())
            if rev=='before':
                with self.assertRaises(ValueError):aproncheck.check(result,limits)
            else:aproncheck.check(result,limits)
