"""Site-specific intersections and the reusable leaning tower contract."""
import math
from pathlib import Path
import sys
import unittest
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
for folder in ('kits/core','kits/materials','kits/blackwood','cities/gideon','targets/skyrim-argonia'):
    sys.path.insert(0,str(ROOT/folder))
from fabric import Fabric, frame
import twyllbek, compose, southwatch, worked

class Outposts(unittest.TestCase):
    def test_siting(self):
        for config in ({},dict(shore=False,cache=False),dict(shore=False,start=12),
                       dict(bays=1,start=9,depth=1.23,distance=25),dict(bays=8,start=23,cache=False)):
            for yaw in (0,53,94,237,311):
                xyz=[-211,138,5.848]
                rows=compose.compile_plan(dict(site=[dict(id='test',recipe='south-watch',pose=[*xyz,yaw],parameters=config)]))
                paths=dict(southwatch.world_routes(rows))
                local=southwatch.routes(**config)
                self.assertEqual(set(paths),{'test '+name for name in local})
                for name,v in local.items():
                    np.testing.assert_allclose(paths['test '+name],np.array(v)@frame(math.radians(yaw)).T+xyz,atol=1e-7,rtol=0)

    def test_lost_bays(self):
        # A longer landing on another bearing. The ruin adds no deck or route.
        config=dict(bays=5,start=14.2,cache=False,wreck=True)
        xyz=[77,-12,3.4];yaw=118
        rows=compose.compile_plan(dict(site=[dict(id='rot',recipe='south-watch',pose=[*xyz,yaw],parameters=config)]))
        lost=[r for r in rows if r[0]=='DeltaWreck'];tip=[r for r in rows if r[0]=='DeltaTip']
        self.assertEqual((len(lost),len(tip)),(1,1))
        self.assertAlmostEqual(math.dist(lost[0][1:4],tip[0][1:4]),southwatch.PITCH,places=6)
        paths=dict(southwatch.world_routes(rows))
        plain=southwatch.routes(bays=5,start=14.2,cache=False)
        np.testing.assert_allclose(paths['rot landing'],np.array(plain['landing'])@frame(math.radians(yaw)).T+xyz,atol=1e-7,rtol=0)
        for lod in (0,1):
            f=Fabric('DeltaWreck',lod);southwatch.wreck(f)
            # Collision is four piles and the fallen stringer. Nothing is wide enough to walk.
            self.assertEqual(len(f.hulls),5)
            self.assertLess(max(min(h[3:5]) for h in f.hulls),.34)
            self.assertLess(max(h[2]+h[5]/2 for h in f.hulls if h[3]>1),-.15)
        with self.assertRaises(ValueError):
            compose.compile_plan(dict(site=[dict(id='bad',recipe='south-watch',parameters=dict(bays=9,wreck=True))]))

    def test_tip_reservations(self):
        # Only the tip carries the planning sockets. Loads stay on the boards and off the walked band.
        for lod in (0,1):
            f=Fabric('DeltaTip',lod);southwatch.jetty(f,True)
            g=Fabric('DeltaPier',lod);southwatch.jetty(g)
            tip={k:v for k,*v in f.sockets};self.assertEqual({k for k,*_ in g.sockets},{'in','out'})
            self.assertEqual(set(tip),{'in','out','stow.1','stow.2','mooring'})
            deck=next(h for h in f.hulls if h[4]>2)
            for k in ('stow.1','stow.2'):
                x,y,z=tip[k][:3]
                self.assertGreater(abs(y)-.35,32/70);self.assertLess(abs(y)+.35,deck[4]/2)
                self.assertTrue(.35<x<southwatch.PITCH-.35 and z==0)
            self.assertLess(tip['stow.1'][1]*tip['stow.2'][1],0)
            self.assertAlmostEqual(abs(tip['mooring'][1]),1.312)

    def test_rear_occupancy(self):
        houses=[dict(centre=[4.571,-53.195,2.959],bays=[3,3],yaw=4.87,name='West'),
                dict(centre=[23.54,-42.84,2.959],bays=[4,2],yaw=math.pi,name='North')]
        self.assertEqual(len(twyllbek.plaza_ruins(houses)),8)
        houses[0]['centre']=[12,-50,2.959]
        with self.assertRaisesRegex(ValueError,'occupied rear'):
            twyllbek.plaza_ruins(houses)

    def test_stair_grip(self):
        f=Fabric('Grip')
        with self.assertRaises(ValueError):
            worked.handrail(f,0,0,0,3,0)
        worked.handrail(f,1.9,1.7,0,0,0)
        mesh=np.vstack([v for v,uv,shift in f.faces['oak']])
        for x,z in ((0,0),(1.9,1.7)):
            end=mesh[np.isclose(mesh[:,0],x)]
            self.assertGreater(len(end),30)
            self.assertTrue(.85 < end[:,2].min()-z < .86)
            self.assertTrue(.97 < end[:,2].max()-z < .98)
