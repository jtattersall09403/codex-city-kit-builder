"""Optional Thorn Velothi carved flank, adapted to the measured crown shell.

A shallow attached architectural finish; does not alter the chamber,
threshold, existing apertures, gilded crown, sockets or conservative
collision. Two geometrically identical reflected decorative panels.
All geometry has physical returned edges; no faction/religious icon.
"""
from math import pi
import numpy as np
import shapely as sh
from shapely.geometry import Polygon,LineString,box
from velothi_crown import pavilion as plain,dimensions,_outer,_xyz,_emit,_openings

# Profile in metres about a local angular axis. Preserve a clear sill
# over the stepped base collars and ample space below the side vents.
PROFILE=np.array([[-.43,1.04],[.43,1.04],[.43,1.84],
                  [.34,1.91],[.23,1.94],[.23,2.055],[0.,2.255],
                  [-.23,2.055],[-.23,1.94],[-.34,1.91],[-.43,1.84]])

def profile(d,sign):
    t=1.5*pi+sign*(1.02 if d['radius']>=2.4 else 1.24)
    radius=_outer(d,1.53)
    def chart(p):
        p=np.asarray(p);z=p[:,1]
        # The broad short crown's old lozenge is omitted by the
        # extant opening guard; remain below its actual vent. Narrow
        # stock keeps a compact panel and stronger door clearance.
        top=min(2.43,d['shaft']*.55-.13) if d['radius']>=2.4 else min(2.25,d['shaft']*.55-.17,d['shaft']*.47-.12)
        z=1.04+(z-1.04)*(top-1.04)/(2.255-1.04)
        return np.column_stack((t+p[:,0]/radius,z))
    q=chart(PROFILE)
    clear=sh.union_all(_openings(d)[:1]+tuple(_openings(d)[1]))
    # Real opening curves in a local metre-space angular chart.
    a=sh.affinity.scale(clear,xfact=radius,origin=(t,0))
    b=sh.affinity.scale(Polygon(q),xfact=radius,origin=(t,0))
    if a.distance(b)<.095:
        raise ValueError(('flank panel would block aperture',d,sign,a.distance(b)))
    return t,radius,chart

def ring(f,d,A,B,depth_a,depth_b,mat):
    """Corresponding perimeter facets; real profile bevel and side return."""
    for i in range(len(A)):
        j=(i+1)%len(A)
        steps=max(1,int(np.ceil(max(abs(A[j,0]-A[i,0]),abs(B[j,0]-B[i,0]))/.06)))
        for u,v in zip(np.linspace(0,1,steps+1)[:-1],np.linspace(0,1,steps+1)[1:]):
            a=A[i]+(A[j]-A[i])*u;b=A[i]+(A[j]-A[i])*v
            c=B[i]+(B[j]-B[i])*v;e=B[i]+(B[j]-B[i])*u
            p=[_xyz(d,*a,depth_a),_xyz(d,*b,depth_a),
               _xyz(d,*c,depth_b),_xyz(d,*e,depth_b)]
            f.face(mat,p)

def field(f,d,poly,depth,mat):
    """Curved stone field; short angular facets prevent broad chord sag."""
    lo,_,hi,_=poly.bounds
    n=max(1,int(np.ceil((hi-lo)/.055)))
    for a,b in zip(np.linspace(lo,hi,n+1)[:-1],np.linspace(lo,hi,n+1)[1:]):
        s=poly.intersection(box(a,0,b,d['shaft']))
        _emit(f,d,mat,s,offset=depth)

def stroke(f,d,chart,p,width,depth,mat,back=.018,interior=None):
    xy=np.asarray(p)
    s=LineString(xy).buffer(width/2,cap_style='flat',join_style='mitre',mitre_limit=2.)
    # Narrow bright ridge cradled by bevel to the carved stone bed.
    outer=Polygon(chart(np.asarray(s.exterior.coords)),[chart(np.asarray(h.coords)) for h in s.interiors])
    if interior is not None and not interior.contains_properly(outer):
        raise ValueError('sculpted stroke leaves recessed field')
    field(f,d,outer,depth,mat)
    for loop in (outer.exterior,*outer.interiors):
        q=np.asarray(loop.coords)[:-1]
        ring(f,d,q,q,back,depth,mat)
    return outer

def relief(f,d,sign):
    t,radius,chart=profile(d,sign)
    centre=np.array([0.,1.6475])
    def size(s):return chart(centre+(PROFILE-centre)*s)
    A,B,C,D=(size(i) for i in (1.,.90,.78,.66))
    # Ashlar cut bed: 40mm shell penetration allows a conservative
    # curved bearing; raised chamfer, narrow weathered blue/gold trim
    # and inward bevel partition the single physical plate.
    ring(f,d,A,A,-.045,.032,'oldstone')
    ring(f,d,A,B,.032,.071,'freestone')
    ring(f,d,B,C,.071,.061,'patina')
    ring(f,d,C,D,.061,.018,'oldstone')
    field(f,d,Polygon(D),.018,'basalt')
    # Thin overlapping enamel strips are seated in the trim face.
    U,V=size(.85),size(.79)
    ring(f,d,U,V,.075,.074,'glaze')
    U,V=size(.79),size(.76)
    ring(f,d,U,V,.076,.072,'gilt')
    # Base moulding and two short stone corbels attached to the wall.
    # Keep the full panel and sill inside the original plinth envelope.
    for z,depth,mat in ((1.005,.09,'oldstone'),(1.04,.103,'freestone')):
        outer=Polygon(chart(np.array([[-.47,z-.018],[.47,z-.018],
                                      [.47,z+.018],[-.47,z+.018]])))
        field(f,d,outer,depth,mat)
        q=np.asarray(outer.exterior.coords)[:-1];ring(f,d,q,q,-.045,depth,mat)
    for x in (-.35,.35):
        q=chart(np.array([[x-.065,.92],[x+.065,.92],[x+.065,1.00],[x-.065,1.00]]))
        field(f,d,Polygon(q),.06,'oldstone');ring(f,d,q,q,-.045,.06,'oldstone')
    # Sculpted pattern on the recessed bed: purely geometric.
    stroke(f,d,chart,[(0,1.92),(.145,1.74),(0,1.56),(-.145,1.74),(0,1.92)],
                  .046,.053,'gilt',interior=Polygon(D))
    stroke(f,d,chart,[(-.218,1.373),(0,1.503),(.218,1.373)],
                  .048,.044,'patina',interior=Polygon(D))
    stroke(f,d,chart,[(-.218,1.315),(0,1.445),(.218,1.315)],
                  .027,.046,'glaze',interior=Polygon(D))
    stroke(f,d,chart,[(-.218,1.277),(0,1.407),(.218,1.277)],
                  .022,.049,'gilt',interior=Polygon(D))

def pavilion(f,*,radius=2.,shaft=6.,cap='blue',steps=False):
    plain(f,radius=radius,shaft=shaft,cap=cap,steps=steps)
    d=dimensions(radius,shaft,cap)
    for sign in (-1,1):relief(f,d,sign)
