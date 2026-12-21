"""Optional measured sloping invert for Thorn's field crossing.
Existing level stock is untouched. +Y is downstream; pitch follows true
world-local channel Y (including skew), not the oblique deck coordinate.
The grade record is an attachment envelope; native water remains a binding.
"""
from dataclasses import dataclass
from math import atan,cos,sin,ceil,pi,isfinite
import numpy as np
from field_culvert import Crossing,prism,hull

@dataclass(frozen=True)
class Grade:
    crossing: Crossing
    in_z: float
    out_z: float
    def __post_init__(self):
        if not all(isfinite(v) for v in (self.in_z,self.out_z)):
            raise ValueError("non-finite mouth grade")
        if abs(self.in_z+self.out_z)>1e-7:
            raise ValueError("mouth elevations must be relative to their mean")
        if self.in_z < self.out_z-1e-9:
            raise ValueError("downstream rises; reverse the measured direction")
        if self.extreme>.155:
            raise ValueError("graded stock exceeds tested water headroom envelope")
    @property
    def slope(self):
        return (self.out_z-self.in_z)/(2*self.crossing.half)
    @property
    def extreme(self):
        c=self.crossing
        return abs(self.slope)*(c.half+abs(c.k)*c.span+.03)
    def water(self,y):
        return self.slope*y
    def envelope(self):
        c=self.crossing;H,w=c.half,c.water/2
        xy=[c.pos(x,y,0.)[:2] for x,y in ((-w,-H),(w,-H),(w,H),(-w,H))]
        return dict(surface=[[x,y,self.water(y)] for x,y in xy],
                    invert=[[x,y,self.water(y)-.20] for x,y in xy],
                    slope=self.slope,depth=.20,headroomMin=.22-self.extreme,
                    binding="native flowing water/mesh; unresolved; no simulated surface")

def graded_prism(f,g,m,x,X,y,Y,low,high,b=0):
    """Plan parallelogram with independent lower/upper planes.
    The third axis remains vertical. Low/high callables accept true local Y.
    """
    c=g.crossing
    interval=min(high(v)-low(v) for v in (y+c.k*x,y+c.k*X,Y+c.k*x,Y+c.k*X))
    if interval<=0:raise ValueError("invalid graded masonry height")
    b=0 if f.lod else min(b,(X-x)/4,(Y-y)/4,interval/3)
    def ring(a,A,d,D,surface,shift):
        return [c.pos(q,r,surface(r+c.k*q)+shift) for q,r in ((a,d),(A,d),(A,D),(a,D))]
    rings=[ring(x,X,y,Y,low,0),ring(x,X,y,Y,high,0)] if not b else [
        ring(x+b,X-b,y+b,Y-b,low,0),ring(x,X,y,Y,low,b),
        ring(x,X,y,Y,high,-b),ring(x+b,X-b,y+b,Y-b,high,0)]
    f.loft(m,rings,wrap=False)

def inclined_hull(f,g,x,X,y,Y,z,Z):
    """True pitch-aligned box hulls. The top's horizontal footprint matches
    the skew strip bounds. Bottom shift from the rotated face is buried.
    Max horizontal strip allowance remains the stock's 25 mm.
    """
    c=g.crossing
    n=1 if abs(c.k)<1e-9 else ceil((X-x)*abs(c.k)/.025)
    theta=atan(g.slope);C,S=cos(theta),sin(theta)
    axes=np.array([[1,0,0],[0,C,-S],[0,S,C]])
    stops=np.linspace(x,X,n+1)
    for a,b in zip(stops[:-1],stops[1:]):
        mid=(a+b)/2;my=(y+Y)/2+c.k*mid
        # Width/depth describe the top plane in XY. Subtract normal half
        # height from its true top centre so the top hits grade*Y + Z exactly.
        h=(Z-z)*C;d=(Y-y+abs(c.k)*(b-a))/C
        top=np.array([mid,my,g.water(my)+Z]);center=top-axes[:,2]*h/2
        # An angled collision shape also shifts minY on its underside.
        # This remains below the surveyed water invert/support volume.
        with f.at(*center,axes=axes):
            f.hit(0,0,0,b-a,d,h)

def graded_crossing(f,g,*,reveal=.008):
    """Variant with open inclined 0.20 m invert and flat 0.45 m deck.
    The base and side supports overlap beneath the deck; no deck pitch.
    """
    if not 0<=reveal<=.010:raise ValueError("jamb reveal must be 0-10 mm")
    c=g.crossing;H,R,w=c.half,c.span,c.water/2
    p=lambda mat,x,X,y,Y,low,high,b=0:graded_prism(f,g,mat,x,X,y,Y,low,high,b)
    flat=lambda z:lambda _:z
    grade=lambda z:lambda y:z+g.water(y)
    # Real sloped foundation and wet dressed channel invert.
    p('basalt',-R,R,-H,H,grade(-.42),grade(-.22))
    p('wet',-w,w,-H,H,grade(-.22),grade(-.20))
    # Colliding invert only covers the waterway; abutment hulls incorporate
    # their own footing. This avoids duplicate base strips at skew supports.
    inclined_hull(f,g,-w,w,-H,H,-.42,-.20)
    course=lambda t:lambda y:(1-t)*(-.22+g.water(y))+t*.24
    for s in (-1,1):
        x,X=sorted((s*w,s*R))
        p('oldstone',x+.012,X-.012,-H+.012,H-.012,course(0),course(1))
        # End blocks project 8 mm beyond the course's mouth. Keep their
        # inner width inside the jamb. No coincident outward face.
        for end in (-1,1):
            a,A=sorted((end*(H-.13),end*(H+reveal)))
            for j,(lo,hi) in enumerate(((.04,.34),(.34,.66),(.66,.96))):
                boundary=np.linspace(x+.008,X-.008,3) if j%2==0 else np.array([x+.008,(x+X)/2+.045,X-.008])
                for b,B in zip(boundary[:-1],boundary[1:]):
                    p('splash' if j==0 else 'patina',b+.002,B-.002,a,A,
                      lambda y,lo=lo:course(lo)(y)+.003,
                      lambda y,hi=hi:course(hi)(y)-.003,.012)
        # Masonry bedding courses taper into the level deck bearing.
        for i,(lo,hi) in enumerate(((.03,.42),(.42,.76),(.76,1.))):
            mat='splash' if i<2 else 'patina'
            n=ceil(2*H/(.42 if not f.lod else .72));stops=np.linspace(-H,H,n+1)
            if i==1:stops=np.r_[-H,(stops[:-1]+stops[1:])/2,H]
            for j,(a,b) in enumerate(zip(stops[:-1],stops[1:])):
                p(mat,x,X,a+(0 if j==0 else .005),b-(0 if j==len(stops)-2 else .005),
                  lambda y,lo=lo:course(lo)(y)+.003,
                  lambda y,hi=hi:course(hi)(y)-.003,.008)
        # The exposed wall face must stay vertical. Pitching a thick side
        # hull shifted its downstream low edge and failed the foot rays in
        # the first trial. Keep vertical abutments, incorporating their own
        # foundation thickness. Subdivide along flow only when needed so
        # lower bounds lie within the sloped foundation and below the invert.
        n=max(1,ceil((2*H*abs(g.slope))/max(.01,.19-abs(c.k)*(X-x)*abs(g.slope))))
        cuts=np.linspace(-H,H,n+1)
        for a,b in zip(cuts[:-1],cuts[1:]):
            v=[g.water(y+c.k*q) for y in (a,b) for q in (x,X)]
            lower=max(v)-.42+.001
            assert lower<=min(v)-.21
            hull(f,c,x,X,a,b,lower,.24)
    # Exact old deck, its mesh and collision remain level.
    prism(f,c,'oldstone',-R,R,-H,H,.22,.436)
    hull(f,c,-R,R,-H,H,.22,.45)
    N=max(2,ceil(2*H/.78))
    for i,(a,b) in enumerate(zip(np.linspace(-H,H,N+1)[:-1],np.linspace(-H,H,N+1)[1:])):
        prism(f,c,'patina' if i%3 else 'oldstone',-R,R,a+.004,b-.004,.405,.45,.012)
    for s in (-1,1):
        y=s*H
        f.socket('water-in' if s<0 else 'water-out',*c.pos(0,y,g.water(y)),pi*(s>0))
        f.socket('invert-in' if s<0 else 'invert-out',*c.pos(0,y,g.water(y)-.20),pi*(s>0))
        f.socket('way-in' if s<0 else 'way-out',*c.pos(s*R,0,.45),s*pi/2+c.skew)
