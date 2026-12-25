import unittest,json,os,sys
from pathlib import Path
from itertools import product
import numpy as np
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
ROOT=Path(os.environ.get('THORN_REPO',Path(__file__).resolve().parents[1]))
for folder in ('kits/core','kits/materials','kits/blackwood','kits/thornmarsh','review'):
    sys.path.append(str(ROOT/folder))
from fabric import Fabric
from reed_stilt import build,stations,_pile,_boards,EMBED
import headroom

CUBE=np.array(list(product([-.5,.5],repeat=3)))
FACES=np.array([[a,b,c] for a,b,c,d in [(0,2,6,4),(1,5,7,3),(2,3,7,6),
                    (0,4,5,1),(0,1,3,2),(4,6,7,5)] for a,b,c in [(a,b,c),(c,d,a)]])
META=json.loads((ROOT/'kits/materials/scales.json').read_text())
def stream(fn,lod,key='ReedStilt'):
    f=Fabric(key,lod,profile='game');fn(f)
    p=f.pack(META)
    tri=np.concatenate(list(p.values()))[:,:3].reshape(-1,3,3)
    hulls=[(CUBE*h[3:6]@np.reshape(h[6:],(3,3)).T+h[:3])[FACES] for h in f.hulls]
    return tri,np.concatenate(hulls) if hulls else np.zeros((0,3,3))
def cast(tri,pts,d):
    scene=EmbreeScene()
    handle=TriangleMesh(scene,np.ascontiguousarray(tri,'f'))
    pts=np.ascontiguousarray(pts,'f').reshape(-1,3)
    direction=np.ascontiguousarray(np.broadcast_to(d,pts.shape),'f')
    r=scene.run(pts,direction,output=1)
    return pts[:,2]+d[-1]*np.where(r['geomID']>=0,r['tfar'],np.inf)
EXAMPLES=[(8.5,6.5,2.6,[-2.15,-2.38,-2.86,-3.01]*3),
          (9.2,7.5,2.85,[-3.52,-3.31,-2.72,-2.04]*3)]
class Stilt(unittest.TestCase):
    def test_deck_ground_links(self):
        for w,l,walk,beds in EXAMPLES:
            fn=lambda f:build(f,width=w,length=l,walk=walk,beds=beds)
            for lod in (0,1):
                tri,hulls=stream(fn,lod)
                for mesh in (tri,hulls):
                    pts=np.array([(x,y,.3) for x in np.linspace(-w/2+.62,w/2-.25,119)
                        for y in np.linspace(-l/2+.008,l/2-.008,91)])
                    h=cast(mesh,pts,[0,0,-1])
                    self.assertTrue(np.isfinite(h).all())
                    self.assertLessEqual(abs(h).max(),.022)
                    # 1.6m continuous shared walk aisle, including arbitrary
                    # partial-traversal positions with .457m body radius.
                    for x in (-w/2+1.02,-w/2+walk*.53,-w/2+walk-.55):
                        p=np.array([x,-l/2+.47,0.]);q=np.array([x,l/2-.47,0.])
                        self.assertIsNone(headroom.test(mesh,p,q))
                self.assertLess(len(tri),40000 if lod==0 else 6500)
                for (x,y),bed in zip(stations(w,l,walk),beds):
                    for mesh in (tri,hulls):
                        z=cast(mesh,[(x,y,bed-EMBED-.3)],[0,0,1])[0]
                        self.assertAlmostEqual(z,bed-EMBED,delta=.025)
    def test_joined_public_boardwalk(self):
        w,l,walk,beds=EXAMPLES[0]
        # Adjacent physical units share a flat deck datum and boundary.
        # This is a joint coupon, not the four-unit site or a navmesh claim.
        for lod in (0,1):
            a=stream(lambda f:build(f,width=w,length=l,walk=walk,beds=beds),lod)
            b=stream(lambda f:build(f,width=w,length=l,walk=walk,beds=[z+.22 for z in beds]),lod)
            for aa,bb in zip(a,b):
                m=np.concatenate([aa+[0,-l/2,0],bb+[0,l/2,0]])
                q=np.array([(x,y,.14) for x in np.linspace(-3.19,-2.52,31)
                            for y in np.linspace(-.04,.04,81)])
                h=cast(m,q,[0,0,-1])
                self.assertTrue(np.isfinite(h).all())
                self.assertLessEqual(abs(h).max(),.022)
                for x in (-3.18,-2.91,-2.52):
                    self.assertIsNone(headroom.test(m,np.array([x,-.8,0.]),np.array([x,.8,0.])))

    def test_measured_bearing_chain(self):
        w,l,walk,beds=EXAMPLES[0]
        for lod in (0,1):
            # Measure independent actual mesh coupons at surfaces that
            # intersect inside each real assembled joint. The near relief
            # and mid geometry must both leave positive bearing.
            def beams(f):
                f.box('drift',0,0,-.245,.278,l,.230,.012,True)
            def header(f):
                f.box('drift',0,0,-.396,w-.068,.290,.224,.012,True)
            def pile(f):
                _pile(f,0,0,-2.8,-.272,-2.4,False)
            for b,m in zip(stream(beams,lod),stream(header,lod)):
                p=np.array([[0,0,.05]])
                cross_top=cast(m,p,[0,0,-1])[0]
                sill_bottom=cast(b,[(0,0,-.6)],[0,0,1])[0]
                self.assertGreater(cross_top-sill_bottom,.06)
                sill_top=cast(b,p,[0,0,-1])[0]
                self.assertGreater(sill_top-(-.142),.005)
            for t in stream(pile,lod):
                pile_top=cast(t,[(0,0,.05)],[0,0,-1])[0]
                self.assertGreater(pile_top-(-.508),.22)
                self.assertLessEqual(pile_top,-.265)
            # Board's measured underside is supported by the same sill.
            for b in stream(lambda f:_boards(f,w,l,walk),lod):
                under=cast(b,[(0,0,-.6)],[0,0,1])[0]
                self.assertAlmostEqual(float(under),-.142,delta=.005)

    def test_no_bad_beds(self):
        for bed in (float('nan'),0.,-7.5):
            with self.assertRaises(ValueError):
                stream(lambda f:build(f,width=8.5,length=6.5,walk=2.6,beds=[bed]*12),1)
    def test_reusable_section(self):
        for w,l,a,beds in EXAMPLES:
            self.assertEqual(len(stations(w,l,a)),12)
            self.assertEqual(len(set(stations(w,l,a))),12)
if __name__=='__main__':unittest.main()
