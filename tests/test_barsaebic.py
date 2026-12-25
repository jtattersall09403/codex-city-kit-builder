"""Independent physical tests for the Barsaebic founded remnant module."""
import unittest
import numpy as np
from fabric import Fabric,frame
from test_factor_back import streams,cast
from barsaebic import foundation,OPEN,SPAN,TOP,FOOT,SILL,SLOPE,SPRING,RISE,BASE
from headroom import test as sweep

def proof(tri,drain=True):
    v=tri.reshape(-1,3)
    assert np.allclose(v.min(0),[-3.2,-.74,BASE],atol=.011),v.min(0)
    assert np.allclose(v.max(0),[3.2,.74,TOP],atol=.011),v.max(0)
    # Roof/overbuilding has 1.0 m depth of available seated masonry.
    x,y=np.meshgrid(np.linspace(-3.185,3.185,51),np.linspace(-.505,.505,17))
    pts=np.column_stack([x.ravel(),y.ravel(),np.ones(x.size)*(TOP+.30)])
    h=TOP+.30-cast(tri,pts,[0,0,-1])
    assert abs(h-TOP).max()<.010
    low=pts.copy();low[:,2]=BASE-.1
    b=BASE-.1+cast(tri,low,[0,0,1])
    assert abs(b-BASE).max()<.010
    # A retaining wall is closed outside its drain in both projection
    # directions; body volume clear on either side of it.
    xs=np.arange(-3.185,3.185,.143)
    x,z=np.meshgrid(xs,[.25,.52,.82,1.07,1.22,1.73,2.315,2.615])
    keep=(abs(x)>.72)|(z>=1.22)|not_drain(drain,x.shape)
    out=np.column_stack([x[keep],np.full(keep.sum(),-1.1),z[keep]])
    assert np.isfinite(cast(tri,out,[0,1,0])).all()
    assert np.isfinite(cast(tri,out*[1,-1,1],[0,-1,0])).all()
    bore_pts=np.array([[x,-1.,z] for x in [-.35,-.18,0.,.18,.35] for z in [.13,.40,.59]]+
                      [[x,-1.,z] for x in [-.13,0.,.13] for z in [.78,.91,.99]]+
                      [[0,-1.,1.075]])
    bore=cast(tri,bore_pts,[0,1,0])
    reverse=cast(tri,bore_pts*[1,-1,1],[0,-1,0])
    if drain:
        assert np.isinf(bore).all(),bore
        assert np.isinf(reverse).all(),reverse
        # Real invert slope in the visual streams; collision planar and at
        # most 33mm over the lowest edge. The socket elevations give the
        # authored hydraulic contact, not a guessed runtime water depth.
        pts=np.array([[0,y,.13] for y in np.linspace(-.72,.72,29)])
        invert=.13-cast(tri,pts,[0,0,-1])
        expect=SILL+(pts[:,1]+FOOT)*SLOPE
        assert abs(expect-invert).max()<.035
        invert_range=[float(invert.min()),float(invert.max())]
    else:
        assert np.isfinite(bore).all() and np.isfinite(reverse).all()
        invert_range=[]
    plane=np.array([[[-8,-4,0],[8,-4,0],[8,4,0]],[[-8,-4,0],[8,4,0],[-8,4,0]]])
    allgeo=np.concatenate((tri,plane))
    routes=0
    for s in (-1,1):
        route=np.array([[-4,s*1.4,0],[0,s*1.4,0],[4,s*1.4,0]])
        for p,q in zip(route,route[1:]):
            assert not sweep(allgeo,p,q)
            routes+=1
    assert sweep(allgeo,np.array([0,-1.4,0]),np.array([0,1.4,0]))
    return dict(triangles=len(tri),bounds=[v.min(0).tolist(),v.max(0).tolist()],topProbes=len(h),
                bearingError_mm=float(abs(TOP-h).max()*1e3),gradeProbes=len(b),bedError_mm=float(abs(BASE-b).max()*1e3),
                wallClosureRays=int(2*keep.sum()),boreRays=int(2*len(bore)),
                invertRange=invert_range,routeSweeps=routes,drainStopsActor=True)

def not_drain(drain,shape):return np.full(shape,not drain,dtype=bool)

class BarsaebicFoundation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.drains=streams(foundation,key='OldFoundationDrain')
        cls.plain=streams(lambda f:foundation(f,drain=False),key='OldFoundationPlain')
    def test_real_bore_and_sections(self):
        for mode in self.drains:
            with self.subTest(mode=mode):
                a=proof(self.drains[mode]);b=proof(self.plain[mode],False)
                print(mode,a,b)
                assert a['triangles']<6700 and b['triangles']<4100
                if mode=='mid':assert a['triangles']<4000 and b['triangles']<2700
    def test_joined_alternates(self):
        # Both panels are in the same rotated local frame; check their join
        # independent of global axes. This is an actual two-element assembly.
        for mode in self.drains:
            tri=np.concatenate((self.drains[mode], self.plain[mode]+[SPAN,0,0]))
            a=.67;R=frame(a);origin=np.array([11.,-37.,5.1])
            q=tri@R.T+origin
            x,y=np.meshgrid([3.168,3.185,3.2,3.215,3.232],np.linspace(-.50,.50,17))
            pts=np.column_stack((x.ravel(),y.ravel(),np.full(x.size,TOP+.3)))@R.T+origin
            assert np.allclose(cast(q,pts,[0,0,-1]),.30,atol=.009)
            x,z=np.meshgrid([3.17,3.19,3.2,3.21,3.23],[.35,.92,1.37,1.75,2.21])
            p=np.column_stack([x.ravel(),np.full(x.size,-1.2),z.ravel()])@R.T+origin
            assert (cast(q,p,R@[0,1,0])<.71).all()
    def test_socket_geometry(self):
        for lod in (0,1):
            f=Fabric('OldFoundationDrain',lod,profile='game');foundation(f)
            s={row[0]:row[1:4] for row in f.sockets}
            assert s['left'][0]==-3.2 and s['right'][0]==3.2 and s['bearing'][2]==TOP
            assert abs(s['inflow'][2]-s['outflow'][2]-2*FOOT*SLOPE)<1e-6

if __name__=='__main__':unittest.main()
