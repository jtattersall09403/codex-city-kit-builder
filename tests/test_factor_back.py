"""Measured packed mesh tests for the new Dres back, independent of any city."""
import json
from itertools import product
from pathlib import Path
import sys
import unittest

import numpy as np
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
from thorn_paths import WORKSHOP

ROOT=Path(__file__).resolve().parents[1]
for folder in ('kits/core','kits/materials','kits/blackwood','kits/thornmarsh',*WORKSHOP,'review'):
    sys.path.insert(0,str(ROOT/folder))
from fabric import Fabric
from factor_back import back, REAR, BAY, RISE, TOP, SILL, DRAIN
from dres_bay import factor
from streets import leaf
import headroom

SCALES=json.loads((ROOT/'kits/materials/scales.json').read_bytes())
BAYS=[(6.4,None,5.6),(5.6,6.4,4.0),(4.0,5.6,None)]
CUBE=np.asarray(list(product([-.5,.5],repeat=3)))
FACES=np.array([[a,b,c] for a,b,c,d in [(0,2,6,4),(1,5,7,3),(2,3,7,6),
                    (0,4,5,1),(0,1,3,2),(4,6,7,5)] for a,b,c in [(a,b,c),(c,d,a)]])


def streams(fn, *args, key='TestFactor'):
    near,mid = Fabric(key,0,profile='game'),Fabric(key,1,profile='game')
    result={}
    for label,f in [('near',near),('mid',mid)]:
        fn(f,*args)
        result[label]=np.concatenate(list(f.pack(SCALES).values()))[:,:3].reshape(-1,3,3)
    result['collision']=np.concatenate([
        (CUBE*h[3:6]@np.reshape(h[6:],(3,3)).T+h[:3])[FACES]
        for h in near.hulls])
    return result


def cast(tri,pts,direction):
    scene=EmbreeScene()
    handle=TriangleMesh(scene,np.ascontiguousarray(tri,'f'))
    pts=np.ascontiguousarray(pts,'f').reshape(-1,3)
    d=np.ascontiguousarray(np.broadcast_to(direction,pts.shape),'f')
    hit=scene.run(pts,d,output=1)
    return np.where(hit['geomID']>=0,hit['tfar'],np.inf)


class DresBack(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bays=[streams(back,d,l,r,key='FactorBack'+str(i))
                  for i,(d,l,r) in enumerate(BAYS)]
        cls.front=streams(factor,key='Factor')
        cls.leaf=streams(lambda f:leaf(f,detailed=True),key='Shutter')

    def test_reserved_envelopes(self):
        for (depth,_,_),meshes in zip(BAYS,self.bays):
            for mode,tri in meshes.items():
                with self.subTest(depth=depth,mode=mode):
                    v=tri.reshape(-1,3)
                    self.assertTrue(np.all(v.min(axis=0)>=[-3.2-.006,REAR-.006,-SILL-.006]))
                    self.assertTrue(np.all(v.max(axis=0)<=[3.2+.006,depth+.006,7.437+.006]))
                    # Near coping joints, bonded ashlar corner returns and
                    # an open scupper add actual construction. The long
                    # outer bay owns the most exposed surface.
                    self.assertLess(len(tri),7300)
                    if mode=='mid':
                        self.assertLess(len(tri),1750)
        for invalid in (float('nan'),3.2,13):
            with self.assertRaises(ValueError):
                back(Fabric('invalid'),invalid)

    def test_decks_and_roof(self):
        for (d,_,_),meshes in zip(BAYS,self.bays):
            for mode,tri in meshes.items():
                with self.subTest(depth=d,mode=mode):
                    # Sample interior use rectangles on both floors, clear
                    # of the deeper rear reveal and independent side piers.
                    x,y=np.meshgrid(np.linspace(-2.58,2.58,17),np.linspace(1.14,d-.78,15))
                    pts=np.column_stack((x.ravel(),y.ravel(),np.ones(x.size)*2.0))
                    lo=cast(tri,pts,[0,0,-1])
                    hi=cast(tri,pts+[0,0,RISE],[0,0,-1])
                    np.testing.assert_allclose(lo,2.,atol=.010)
                    np.testing.assert_allclose(hi,2.,atol=.010)
                    above=pts+[0,0,6]
                    roof=8.-cast(tri,above,[0,0,-1])
                    self.assertTrue((roof>TOP-.12).all())
                    self.assertTrue((roof<TOP+.12).all())

    def test_enclosed_back_and_through_entry(self):
        for (d,_,_),meshes in zip(BAYS,self.bays):
            for mode,tri in meshes.items():
                with self.subTest(depth=d,mode=mode):
                    # Entire rear wall reaches both lift surfaces, and the
                    # glazing stops through passage through either opening.
                    x,z=np.meshgrid(np.linspace(-2.95,2.95,41),[
                        .125,.7,1.25,1.74,2.19,2.71,3.52,4.65,5.24,5.9,6.44])
                    points=np.column_stack((x.ravel(),np.full(x.size,d+1.),z.ravel()))
                    self.assertTrue(np.isfinite(cast(tri,points,[0,-1,0])).all())
                    for sign in (-1,1):
                        y,z=np.meshgrid(np.linspace(REAR+.06,d-.68,31),[
                                .22,.68,1.37,2.23,3.56,4.43,5.8,6.54])
                        points=np.column_stack((np.full(y.size,sign*(BAY+1)),y.ravel(),z.ravel()))
                        hit=cast(tri,points,[-sign,0,0])
                        self.assertTrue(np.isfinite(hit).all())
                        self.assertLess(float(hit.max()),1.15)
                    opened=np.concatenate((tri,self.front[mode]))
                    closed=np.concatenate((opened,self.leaf[mode]+[0,.455,0]))
                    self.assertFalse(headroom.test(opened,np.array([0,-2.25,0.]),np.array([0,1.84,0.]),bottom=.055))
                    self.assertTrue(headroom.test(closed,np.array([0,-2.25,0.]),np.array([0,1.84,0.]),bottom=.055))

    def test_staggered_party_faces_and_ceiling_contacts(self):
        for mode in self.bays[0]:
            joins=[]
            for i in range(2):
                a=self.bays[i][mode]
                b=self.bays[i+1][mode]+[2*BAY,0,0]
                tri=np.concatenate((a,b))
                # Cap is present from both sides of the party line. The
                # roofs and the deeper exposed rear step should form solid
                # returns around both reserved backs.
                x,y=np.meshgrid([BAY-.025,BAY+.025],np.linspace(REAR+.1,BAYS[i+1][0]-.73,31))
                height=8.-cast(tri,np.column_stack((x.ravel(),y.ravel(),np.full(x.size,8.))),
                               [0,0,-1])
                self.assertTrue((abs(height-7.437)<.016).all())
                joins.append(float(height.min()))
            self.assertGreater(min(joins),7.42)

    def test_open_roof_scupper(self):
        for (d,_,_),meshes in zip(BAYS,self.bays):
            for mode,tri in meshes.items():
                with self.subTest(depth=d,mode=mode):
                    # Unbroken bore from inside the trough through the
                    # pierced parapet and split cornice bands. A ray
                    # started within the roof court must leave the bay.
                    u,v,lo,hi=DRAIN
                    pts=np.array([[x,d-.84,z] for x in [-.08,0.,.08]
                                  for z in [lo+.07,(lo+hi)/2,hi-.06]])
                    self.assertTrue((cast(tri,pts,[0,1,0])>.86).all())
                    # Either side remains a proper stone jamb/solid wall.
                    pts=np.array([[x,d-.84,(lo+hi)/2] for x in [-.25,.25]])
                    self.assertTrue((cast(tri,pts,[0,1,0])<.5).all())

    def test_seat_on_foundation_and_front_plane(self):
        for (d,_,_),meshes in zip(BAYS,self.bays):
            for mode,tri in meshes.items():
                with self.subTest(depth=d,mode=mode):
                    # Both adjoining floor slabs meet the Factor sill on
                    # the same plane. Probe 6 mm each side of the join.
                    y=np.array([REAR-.006,REAR+.006])
                    combined=np.concatenate((tri,self.front[mode]))
                    points=np.column_stack((np.zeros(len(y)),y,np.full(len(y),.5)))
                    height=.5-cast(combined,points,[0,0,-1])
                    np.testing.assert_allclose(height,0.,atol=.008)
                    # Foundation top at -0.10 overlaps the slab underside.
                    x,y=np.meshgrid(np.linspace(-3.,3.,9),np.linspace(REAR+.05,d-.05,13))
                    points=np.column_stack((x.ravel(),y.ravel(),np.full(x.size,-.25)))
                    top=-.25+cast(tri,points,[0,0,1])
                    np.testing.assert_allclose(top,-SILL,atol=.008)
                    self.assertTrue((top<-.1).all())


if __name__=='__main__':
    unittest.main()
