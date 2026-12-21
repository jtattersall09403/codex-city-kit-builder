"""Physical proof for a three-bay Factor landing, stairs and ground joint."""
from functools import partial
from pathlib import Path
from itertools import product
from tempfile import TemporaryDirectory
import json
import os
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
import factor_landing as landing
import dres_bay, streets, roomcheck, roomkit, headroom

SCALES=json.loads((ROOT/'kits/materials/scales.json').read_bytes())
DEPTHS=(6.4,5.6,4.)
RISE=1.6148
CUBE=np.asarray(list(product([-.5,.5],repeat=3)))
FACES=np.array([[a,b,c] for a,b,c,d in [(0,2,6,4),(1,5,7,3),(2,3,7,6),
                    (0,4,5,1),(0,1,3,2),(4,6,7,5)] for a,b,c in [(a,b,c),(c,d,a)]])


def streams(fn, *, key='FactorLanding', meta=SCALES):
    result={}
    near,mid=Fabric(key,0,profile='game'),Fabric(key,1,profile='game')
    for name,f in [('near',near),('mid',mid)]:
        fn(f)
        result[name]=np.concatenate(list(f.pack(meta).values()))[:,:3].reshape(-1,3,3)
    result['collision']=np.concatenate([
        (CUBE*h[3:6]@np.reshape(h[6:],(3,3)).T+h[:3])[FACES]
        for h in near.hulls])
    return result


def downcast(tri,pts):
    scene=EmbreeScene()
    handle=TriangleMesh(scene,np.ascontiguousarray(tri,'f'))
    pts=np.ascontiguousarray(pts,'f').reshape(-1,3)
    d=np.ascontiguousarray(np.broadcast_to([0.,0.,-1.],pts.shape),'f')
    hit=scene.run(pts,d,output=1)
    return pts[:,2]-np.where(hit['geomID']>=0,hit['tfar'],np.inf)


def tread_probes(m):
    x,y,z=[],[],[]
    for i in range(m['count']):
        center=m['stairX'];yy=-m['apron']-(i+.5)*m['pitch']
        floor=-(i+1)*m['riseEach']
        for u in np.linspace(-.45,.45,9):
            for v in [-.1,0.,.1]:
                x.append(center+u);y.append(yy+v);z.append(floor)
    for u in np.linspace(-m['half']+.09,m['half']-.09,91):
        for v in [-1.05,-.65,-.13]:
            x.append(u);y.append(v);z.append(0.)
    for u in np.linspace(-.45,.45,9):
        x.append(m['stairX']+u);y.append(-m['apron']-m['run']-.65);z.append(-m['rise'])
    return np.column_stack([x,y,z]),np.asarray(z)


def proof(meshes,m):
    xyz,z=tread_probes(m)
    result={}
    for mode,tri in meshes.items():
        # Start just above the walk plane. Avoid reading a higher adjacent
        # tread as support and distinguish missing triangles from a high one.
        height=downcast(tri,xyz+[0.,0.,.14])
        err=max(abs(height-z),default=np.inf)
        if err>.016:raise AssertionError((mode,err))
        result[mode]=dict(triangles=len(tri),treadRays=len(z),maxFootError_m=float(err),
                          minXYZ=tri.reshape(-1,3).min(0).tolist(),
                          maxXYZ=tri.reshape(-1,3).max(0).tolist())
    return result


def site_fit(meshes):
    """Use actual projected geometry and the approved relief, not plan only."""
    import fold_fit as fold
    import shapely as sh
    from shapely.affinity import affine_transform
    from shapely.geometry import box
    east=json.loads((ROOT/'cities/thorn/research/Physical/merchant/lamps/east.json').read_bytes())
    a,M,p,_=fold.frame(east['eye'])
    yaw=np.radians(east['localYaw_deg'])
    rot=np.array([[np.cos(yaw),np.sin(yaw)],[-np.sin(yaw),np.cos(yaw)]])
    R=rot@M; origin=np.asarray(east['localMiddle'])@M+p(0,0)
    result={}
    for mode,tri in meshes.items():
        pts=tri[:,:,:2]
        u,v=pts[:,1]-pts[:,0],pts[:,2]-pts[:,0]
        area=abs(u[:,0]*v[:,1]-u[:,1]*v[:,0])
        poly=sh.union_all(sh.polygons(pts[area>1e-7]))
        world=affine_transform(poly,[*R.T.ravel(),*origin])
        # The full plinth and stair must protect reserves, road and city land.
        if not fold.CITY.contains_properly(world) or not fold.terrain.land.contains_properly(world):
            raise AssertionError((mode,'Outside land or city'))
        gap=world.distance(fold.hard)
        if gap<.05:raise AssertionError((mode,'Protected area',gap))
        x0,y0,x1,y1=world.bounds
        coords=np.mgrid[x0:x1:.12,y0:y1:.12].reshape(2,-1).T
        coords=coords[sh.contains_xy(world,*coords.T)]
        bed=fold.terrain(*coords.T)
        minz=float(tri[:,:,2].min()+east['deck_m'])
        # Plane contacts at actual lower approach and threshold samples.
        footloc=np.array([-4.8,-6.])@R+origin
        floor=float(fold.terrain(*footloc))
        result[mode]=dict(footprint_m2=float(world.area),bounds=list(world.bounds),
                          protectedGap_m=float(gap),southEdgeGap_m=float(y0+115),
                          groundRange_m=[float(bed.min()),float(bed.max())],
                          minimumFootingBurial_m=float(bed.min()-minz),
                          footTerrainError_m=float(east['deck_m']-RISE-floor))
        if bed.min()-minz<.15 or abs(result[mode]['footTerrainError_m'])>.02:
            raise AssertionError((mode,'Terrain bearing',result[mode]))
    return result


def audit():
    """Rebuild the measured entrance fixture including all 3 load leaves."""
    if not (ROOT/'work/Thorn/materials/index.json').is_file():
        raise ValueError('Prepare Thorn for the working-site test')
    meta=roomkit.read(ROOT/'work/Thorn/materials/index.json')
    m=landing.measures(rise=RISE)
    measured=streams(partial(landing.landing,rise=RISE),meta=meta)
    result=dict(scope='Local physical coupon. Full projected landing bounds tested against actual district relief and protected reservations. The assembled sample contains only the three factors and shutter leaves; joins to the existing district remain separate.',
                measures=m,mesh=proof(measured,m),site=site_fit(measured))
    old=os.environ.get('KIT_PROFILE')
    os.environ['KIT_PROFILE']='game'
    try:
        with TemporaryDirectory() as t:
            root=Path(t)
            lib=dict(FactorLanding=partial(landing.landing,rise=RISE),
                     Factor=dres_bay.factor,Shutter=partial(streets.leaf,detailed=True))
            rows=[['FactorLanding',0,0,0,0,'row',1,1,1]]
            for x in [-6.4,0,6.4]:
                rows.extend([['Factor',x,0,0,0,'row',1,1,1],['Shutter',x,.455,0,0,'row',1,1,1]])
            model,counts=roomkit.bake(root,lib,rows,meta,interior=False)
            result['assembledTriangles']=counts
            token,driver=roomcheck.recast(root)
            result['recast']=token
            targets={'arrival':[-4.8,-6.,-RISE],'head':[-4.8,-1.35,0],
                     'left':[-6.4,-.65,0],'middle':[0,-.65,0],'right':[6.4,-.65,0]}
            lines={'stairs':[targets['arrival'],[-4.8,-5.35,-RISE],[-4.8,-2.1,0],targets['head']],
                   'fronts':[[-6.4,-.75,0],[6.4,-.75,0]]}
            for mode in ['collision','render']:
                closed=roomcheck.geometry(root/'atlas',model,mode)
                opened=roomcheck.geometry(root/'atlas',dict(model,layout=[r for r in rows if r[0]!='Shutter']),mode)
                doors=[]
                for x in [-6.4,0,6.4]:
                    a,b=np.array([x,-.75,0]),np.array([x,.85,0])
                    passed=headroom.test(opened,a,b,bottom=.055) is None
                    blocked=headroom.test(closed,a,b,bottom=.055) is not None
                    if not passed or not blocked:raise AssertionError((mode,x,passed,blocked))
                    doors.append(dict(x=x,open=passed,closed=blocked))
                walk=roomcheck.validate(closed,driver,4,targets,lines,'FactorLanding')
                if not walk['ok']:raise AssertionError((mode,walk['issues']))
                result[mode]=dict(doors=doors,**{k:walk[k] for k in ('ok','spans','issues','corridors','direct')})
    finally:
        if old is None:os.environ.pop('KIT_PROFILE',None)
        else:os.environ['KIT_PROFILE']=old
    return result


class FactorLanding(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m=landing.measures(rise=RISE)
        cls.mesh=streams(partial(landing.landing,rise=RISE))

    def test_grade_and_cost(self):
        m=self.m
        self.assertEqual(m['count'],10)
        self.assertAlmostEqual(m['riseEach'],.16148)
        self.assertAlmostEqual(m['stairBounds'][1],-6.65)
        self.assertAlmostEqual(m['stairClearWidth'],1.42)
        counts=proof(self.mesh,m)
        self.assertLess(counts['near']['triangles'],14000)
        self.assertLess(counts['mid']['triangles'],1000)

    def test_alternate_guard_and_bearings(self):
        # Reversed depth pattern and stair position with an exposed edge.
        args=dict(depths=DEPTHS[::-1],rise=1.05,apron=2.1,stair_x=4.8)
        m=landing.measures(**args)
        variants=streams(partial(landing.landing,guard=True,**args),key='FactorLandingB')
        proof(variants,m)
        for mesh in variants.values():
            pts=np.array([[4.8,-1.99,1.25],[0.,-1.99,1.25]])
            z=downcast(mesh,pts)
            self.assertAlmostEqual(z[0],0.,places=2)
            self.assertGreater(z[1],.88)

    def test_invalid_input(self):
        for args in [dict(depths=()),dict(stair_x=9.5),dict(rise=-2.),dict(apron=1.)]:
            with self.assertRaises(ValueError):landing.measures(**args)


if __name__=='__main__':
    if '--receipt' in sys.argv:
        print(json.dumps(audit(),indent=1,allow_nan=False))
    else:
        unittest.main()
