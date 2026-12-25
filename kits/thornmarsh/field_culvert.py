"""Thorn saltrice bund crossing: local +Y downstream, water surface Z=0.

Physical design coupon. Author installed grade, banks and water independently.
Deck width perpendicular to walking direction. A skew preserves the channel
width, with a small stepped collision envelope for the oblique slab.
"""
from dataclasses import dataclass
from math import sin,cos,tan,ceil,pi
import numpy as np

@dataclass(frozen=True)
class Crossing:
    way:float=2.8
    water:float=.85
    skew:float=0.
    def __post_init__(self):
        if not 1.8<=self.way<=3.0 or not .48<=self.water<=.85 or abs(self.skew)>pi/5:
            raise ValueError('crossing dimensions outside measured family')
    @property
    def half(self):return self.way/(2*cos(self.skew))
    @property
    def k(self):return tan(self.skew)
    @property
    def span(self):return self.water/2+.52
    def pos(self,x,y,z):return x,y+self.k*x,z

def prism(f,c,m,x,X,y,Y,z,Z,bevel=0):
    """Solid on the actual skew faces, with metric UV returned by Fabric."""
    def ring(x,X,y,Y,h):
        return [c.pos(a,b,h) for a,b in ((x,y),(X,y),(X,Y),(x,Y))]
    b=0 if f.lod else min(bevel,(X-x)/4,(Y-y)/4,(Z-z)/3)
    rings=[ring(x,X,y,Y,z),ring(x,X,y,Y,Z)] if not b else [
        ring(x+b,X-b,y+b,Y-b,z),ring(x,X,y,Y,z+b),
        ring(x,X,y,Y,Z-b),ring(x+b,X-b,y+b,Y-b,Z)]
    f.loft(m,rings,wrap=False)

def hull(f,c,x,X,y,Y,z,Z):
    # Exact orthogonal hull. At the one skew crossing approximate the
    # slanted sides with short rectangular strips (<= 12.5 mm overhang).
    n=1 if abs(c.k)<1e-9 else ceil((X-x)*abs(c.k)/.025)
    for a,b in zip(np.linspace(x,X,n+1)[:-1],np.linspace(x,X,n+1)[1:]):
        mid=(a+b)/2
        f.hit(mid,(y+Y)/2+c.k*mid,(z+Z)/2,b-a,Y-y+abs(c.k)*(b-a),Z-z)

def crossing(f,c=Crossing()):
    p=lambda mat,x,X,y,Y,z,Z,b=0:prism(f,c,mat,x,X,y,Y,z,Z,b)
    H=c.half; R=c.span; w=c.water/2
    # Buried continuous bed, invert and abutment core. Keep all apertures
    # exactly bounded by real triangles as well as the simple hulls.
    p('basalt',-R,R,-H,H,-.42,-.22)
    hull(f,c,-R,R,-H,H,-.42,-.22)
    p('wet',-w,w,-H,H,-.22,-.20)
    for s in (-1,1):
        x,X=sorted((s*w,s*R))
        p('oldstone',x+.012,X-.012,-H+.012,H-.012,-.22,.24)
        for end in (-1,1):
            a,A=sorted((end*(H-.13),end*H))
            for j,(z,Z) in enumerate(((-.20,-.065),(-.065,.075),(.075,.22))):
                boundary=np.linspace(x+.008,X-.008,3) if j%2==0 else np.array([x+.008,(x+X)/2+.045,X-.008])
                for b,B in zip(boundary[:-1],boundary[1:]):
                    p('splash' if j==0 else 'patina',b+.002,B-.002,a,A,z+.003,Z-.003,.012)
        hull(f,c,x,X,-H,H,-.22,.24)
        # Raised bonded stone faces. Vertical courses use wet lower stone
        # and irregular upper freestone under the slab edge.
        for i,(z,Z) in enumerate(((-.20,-.025),(-.025,.13),(.13,.24))):
            mat='splash' if i<2 else 'patina'
            n=ceil(2*H/(.42 if not f.lod else .72))
            stops=np.linspace(-H,H,n+1)
            if i==1:
                stops=np.r_[-H,(stops[:-1]+stops[1:])/2,H]
            for j,(a,b) in enumerate(zip(stops[:-1],stops[1:])):
                p(mat,x,X,a+(0 if j==0 else .005),b-(0 if j==len(stops)-2 else .005),
                  z+.003,Z-.003,.008)
    # Real stone load slab spans the clear channel. Its low bed is
    # continuous; the lapped stone pieces on top retain shallow mortar seams.
    p('oldstone',-R,R,-H,H,.22,.436)
    hull(f,c,-R,R,-H,H,.22,.45)
    N=max(2,ceil(2*H/.78))
    for i,(a,b) in enumerate(zip(np.linspace(-H,H,N+1)[:-1],np.linspace(-H,H,N+1)[1:])):
        p('patina' if i%3 else 'oldstone',-R,R,a+.004,b-.004,.405,.45,.012)
    # Dry paths and watercourse extensions attach at these semantic datums.
    for s in (-1,1):
        f.socket('water-in' if s<0 else 'water-out',*c.pos(0,s*H,0),pi*(s>0))
        f.socket('way-in' if s<0 else 'way-out',*c.pos(s*R,0,.45),s*pi/2+c.skew)
