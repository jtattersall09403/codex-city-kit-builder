"""Game collision under the road skirting a recessed stair or courtyard."""
import itertools, math, sys, unittest
from pathlib import Path
import numpy as np
import shapely as sh
ROOT=Path(__file__).resolve().parents[1]
for part in ('kits/core','kits/blackwood','kits/materials'):
    sys.path.append(str(ROOT/part))
import lanes
from fabric import Fabric,frame

def make(width,cut,slope=.0,yaw=.0):
    R=frame(yaw)
    world=sh.transform(cut,lambda p:p@R[:2,:2].T)
    def grade(x,y):
        u,v=(x*R[0,0]+y*R[1,0],x*R[0,1]+y*R[1,1])
        return np.abs(v)-width/2,u*slope
    lib={}
    lanes.install(lib,lambda *args:None,{'A':[(R@[x,0.,x*slope]).tolist() for x in (-6.,6.)]},
                  lambda name:width,grade,world,flat=('A',))
    solids=[];stone=[]
    for key,fn in lib.items():
        f=Fabric(key,1,profile='game')
        fn(f)
        stone.extend(sh.Polygon(((p+f.surface_origin)@R)[:,:2]) for p,_,_ in f.faces['setts'])
        for h in f.hulls:
            if abs(h[5]-.31)>.00001:continue
            vertices=np.array(list(itertools.product(*[(-w/2,w/2)for w in h[3:6]])))
            points=(vertices@np.reshape(h[6:],(3,3)).T+h[:3]+f.surface_origin)@R
            solids.append((sh.MultiPoint(points[:,:2]).convex_hull,points))
    return sh.union_all(stone),solids

class ClippedDeck(unittest.TestCase):
    def test_road_edges_look_out_and_open_ends_have_an_underside(self):
        grade=lambda x,y:(np.abs(y)-1.5,np.zeros_like(x))
        def faces(**kw):
            lib={};lanes.install(lib,lambda *a:None,{'A':[(-6.,0.,0.),(6.,0.,0.)]},lambda k:3.,grade,sh.Polygon(),flat=('A',),**kw)
            out=[]
            for key,fn in lib.items():
                f=Fabric(key,1,profile='game');fn(f)
                for p,_,_ in f.faces['basalt']:
                    p=p+f.surface_origin;n=np.cross(p[1]-p[0],p[2]-p[0]);out.append((p,n/np.linalg.norm(n)))
            return out
        side=[(p,n) for p,n in faces() if abs(n[2])<.01 and abs(np.ptp(p[:,2])-.377)<1e-6]
        self.assertGreater(len(side),20)
        for p,n in side:
            c=p.mean(axis=0)
            if abs(abs(c[1])-2.88)<.01:self.assertGreater(n[1]*c[1],0)
            if abs(abs(c[0])-7.38)<.01:self.assertGreater(n[0]*c[0],0)
        below=lambda **kw:[p for p,n in faces(**kw) if n[2]<-.9 and len(p)==3 and p[:,2].max()<-.2]      # a kerb stone has a bed of its own
        self.assertFalse(below());under=below(open_under=[(6,0,2.)])
        self.assertTrue(under);self.assertTrue(all(p[:,0].mean()>3.9 for p in under))
        c=side[0][0].mean(axis=0)[:2];left=[1 for p,n in faces(walled=[tuple(c)]) if np.allclose(p.mean(axis=0)[:2],c)]
        self.assertFalse(left)
    def test_one_sided_return(self):
        for sign in (-1,1):
            for width in (2.4,4.6):
                cut=sh.box(-.19,.2*sign,.34,-5*sign)
                for slope in (0.,sign*.12):
                    road,solids=make(width,cut,slope,.43)
                    tread=sh.Point(0.,.52*sign)
                    self.assertTrue(road.contains(tread))
                    kept=[(pg,pts)for pg,pts in solids if pg.contains(tread)]
                    self.assertEqual(len(kept),1)
                    pg,pts=kept[0]
                    self.assertTrue(pg.disjoint(cut))
                    self.assertAlmostEqual(pg.bounds[3]-pg.bounds[1],width/2+.035-.201)
                    self.assertAlmostEqual(max(pts[:,1]*sign),width/2+.035)
                    self.assertAlmostEqual(max(pts[:,2]-slope*pts[:,0]),-.001*math.hypot(1,slope))
                    self.assertFalse(any(pg.contains(sh.Point(0.,-.52*sign)) for pg,_ in solids))

    def test_true_stair_cut(self):
        for length in (.23,4.2):
            road,solids=make(3.7,sh.box(-length/2,-5,length/2,5))
            for y in (-1.74,-.52,0.,.52,1.74):
                p=sh.Point(0,y)
                self.assertFalse(road.covers(p))
                self.assertFalse(any(pg.covers(p) for pg,_ in solids))
    def test_diagonal_corner(self):
        p=np.array([120.,54.8,13.2])
        q=np.array([125.,58.18,13.2])
        corner=sh.box(107.105,55.39,121.075,65.91)
        decks=list(lanes._side_decks(p,q,corner,3.7))
        self.assertEqual(len(decks),3)
        slabs=[]
        for a,b,w in decks:
            u=(b-a)/np.linalg.norm(b-a);left=np.cross([0,0,1],u)
            half=w/2+.035
            slab=sh.Polygon([(pt+left*x)[:2]for pt,x in
                             [(a-.013*u,-half),(a-.013*u,half),(b+.013*u,half),(b+.013*u,-half)]])
            self.assertLess(slab.intersection(corner).area,1e-9)
            slabs.append(slab)
        edge=sh.LineString([p[:2],q[:2]])
        # Include both ordinary uncut supports with their 13 mm laps.
        for part in sh.get_parts(edge.difference(corner)):
            a,b=np.asarray(part.coords)[[0,-1]]
            lap=(b-a)/np.linalg.norm(b-a)*.013
            slabs.append(sh.LineString([a-lap,b+lap]).buffer(1.885,cap_style='flat'))
        void=edge.buffer(1.85,cap_style='flat').difference(corner)
        self.assertLess(void.difference(sh.union_all(slabs)).area,1e-9)
if __name__=='__main__':unittest.main()
