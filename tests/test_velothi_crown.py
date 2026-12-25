"""Regression proof for the staged Velothi physical crown family.

The tests read back triangles from both Fabric cuts and the actual
oriented collision hulls. They do not establish visual approval.
"""
from functools import partial
import unittest
import numpy as np
from test_factor_landing import streams, downcast, SCALES
import headroom
from velothi_crown import pavilion, dimensions
from fabric import Fabric
from math import tau

EXAMPLES={'VelothiBlue':(2.,6.,'blue'),
          'VelothiGold':(2.937755,4.8,'gold'),
          'VelothiTall':(3.3,9.1,'blue'),
          'VelothiGoldTall':(3.3,7.1,'gold')}

def proof(meta=SCALES):
    result={}
    for k,(r,h,c) in EXAMPLES.items():
        d=dimensions(r,h,c)
        mesh=streams(partial(pavilion,radius=r,shaft=h,cap=c,steps=True),key=k,meta=meta)
        datum=np.asarray([[x,y,1.] for x in np.linspace(-.45,.45,9)
                          for y in np.linspace(-d['base']+.14,.55,23)])
        # Low tread, upper tread, door floor. Prove the floor under the
        # feet; exclude tread edge and bevel from the sampling.
        steps=np.asarray([[x,y,1.] for x in np.linspace(-.45,.45,9)
                          for y in [-r-.4,-r-.32,-r-.25,
                                    -r-.075,-r+.015,-r+.10]])
        levels=np.tile([-.16,-.16,-.16,0.,0.,0.],9)
        # Ring of actual roof probes. Finial lies inside central
        # sample and is decorative; report rather than obscure its
        # intentional collision difference.
        xy=np.array([[x,y] for x in np.linspace(-d['dome']*.68,d['dome']*.68,17)
                    for y in np.linspace(-d['dome']*.68,d['dome']*.68,17)])
        pts=np.column_stack([xy,np.full(len(xy),h+d['rise']+2.)])
        reports={}
        for mode,tri in mesh.items():
            for x in (-.17,0.,.17):
                hit=headroom.test(tri,np.array([x,-r+.16,0.]),np.array([x,.2,0.]),bottom=.09)
                if hit:raise AssertionError((k,mode,'door route',x,hit))
                # A separate line rises from the approach to the
                # threshold; standard step tolerance for two treads.
                hit=headroom.test(tri,np.array([x,-r-.54,-.34]),np.array([x,-r+.17,0.]))
                if hit:raise AssertionError((k,mode,'approach route',x,hit))
            floor=downcast(tri,datum)
            if not np.isfinite(floor).all() or max(abs(floor))>.02:
                raise AssertionError((k,mode,'floor',float(max(abs(floor)))))
            tread=downcast(tri,steps)
            if not np.isfinite(tread).all() or max(abs(tread-levels))>.02:
                raise AssertionError((k,mode,'steps',float(max(abs(tread-levels)))))
            roof=downcast(tri,pts)
            if not np.isfinite(roof).all() or min(roof)<h-.07:
                raise AssertionError((k,mode,'missing roof cover',float(min(roof))))
            reports[mode]={'triangles':len(tri),'clearDoor':True,'clearApproach':True,'routeOffsets_m':[-.17,0.,.17],
                'floorRays':len(floor),'maxFloorError_m':float(max(abs(floor))),
                'stepRays':len(tread),'maxStepError_m':float(max(abs(tread-levels))),
                'roofRays':len(roof),'minRoofCover_m':float(min(roof)),
                'bounds_m':[tri.reshape(-1,3).min(0).tolist(),tri.reshape(-1,3).max(0).tolist()],
                'roofHeights_m':roof.tolist()}
        a=np.asarray(reports['near'].pop('roofHeights_m'));b=np.asarray(reports['mid'].pop('roofHeights_m'))
        c0=np.asarray(reports['collision'].pop('roofHeights_m'))
        reports['roofDelta']={'nearMidMax_m':float(max(abs(a-b))),
                              'nearCollisionMedian_m':float(np.median(abs(a-c0))),
                              'nearCollision95_m':float(np.percentile(abs(a-c0),95)),
                              'nearCollisionMax_m':float(max(abs(a-c0)))}
        if max(abs(a-b))>.02:raise AssertionError((k,'roof changed between cuts'))
        # Separate near/collision decorative finial displacement from
        # the roof field. Collision may vary in the non-walkable area,
        # but broadly tracks the roof envelope.
        if np.percentile(abs(a-c0),95)>.1:raise AssertionError((k,'roof collision field'))
        if reports['mid']['triangles']>=.75*reports['near']['triangles']:
            raise AssertionError((k,'mid budget'))
        f=Fabric(k,0,profile='game')
        pavilion(f,radius=r,shaft=h,cap=c,steps=True)
        reports['sockets']={name:list(p) for name,*p in f.sockets}
        assert reports['sockets']['bearing'][2]==h
        assert reports['sockets']['entry'][2]==0.
        result[k]=reports
    return result

class VelothiCrown(unittest.TestCase):
    def test_physical_scales(self):
        proof()

if __name__=='__main__':unittest.main()
