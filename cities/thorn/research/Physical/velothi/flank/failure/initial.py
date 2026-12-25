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
PROFILE=np.array([[-.39,1.11],[-.35,1.04],[.35,1.04],[.39,1.11],
                  [.39,1.72],[.28,1.90],[0.,2.055],[-.28,1.90],[-.39,1.72]])

def profile(d,sign):
    t=1.5*pi+sign*1.16
    radius=_outer(d,1.53)
    def chart(p):
        return np.column_stack((t+np.asarray(p)[:,0]/radius,np.asarray(p)[:,1]))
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

def stroke(f,d,chart,p,width,depth,mat,back=.018):
    xy=np.asarray(p)
    s=LineString(xy).buffer(width/2,cap_style='flat',join_style='mitre',mitre_limit=2.)
    # Narrow bright ridge cradled by bevel to the carved stone bed.
    outer=Polygon(chart(np.asarray(s.exterior.coords)))
    field(f,d,outer,depth,mat)
    for loop in (outer.exterior,*outer.interiors):
        q=np.asarray(loop.coords)[:-1]
        ring(f,d,q,q,back,depth,mat)
    return outer

def relief(f,d,sign):
    t,radius,chart=profile(d,sign)
    centre=np.array([0.,1.545])
    def size(s):return chart(centre+(PROFILE-centre)*s)
    A,B,C,D=(size(i) for i in (1.,.91,.79,.69))
    # Ashlar cut bed: 40mm shell penetration allows a conservative
    # curved bearing; raised chamfer, narrow weathered blue/gold trim
    # and inward bevel partition the single physical plate.
    ring(f,d,A,A,-.045,.032,'oldstone')
    ring(f,d,A,B,.032,.071,'freestone')
    ring(f,d,B,C,.071,.061,'patina')
    ring(f,d,C,D,.061,.018,'oldstone')
    field(f,d,Polygon(D),.018,'worn')
    # Thin overlapping enamel strips are seated in the trim face.
    U,V=size(.84),size(.81)
    ring(f,d,U,V,.067,.066,'glaze')
    # Sculpted pattern on the recessed bed: purely geometric.
    stroke(f,d,chart,[(0,1.735),(.158,1.565),(0,1.395),
                        (-.158,1.565),(0,1.735)],.046,.053,'freestone')
    stroke(f,d,chart,[(-.195,1.775),(0,1.9),(.195,1.775)],
                  .034,.044,'patina')
    stroke(f,d,chart,[(-.2,1.35),(0,1.24),(.2,1.35)],.034,.044,'patina')
    # Restrained gilt diamond on the stone, no novel symbol or logo.
    p=chart(np.array([[0.,1.625],[.055,1.565],[0.,1.505],[-.055,1.565]]))
    field(f,d,Polygon(p),.048,'gilt')
    ring(f,d,p,p,.017,.048,'gilt')

def pavilion(f,*,radius=2.,shaft=6.,cap='blue',steps=False):
    plain(f,radius=radius,shaft=shaft,cap=cap,steps=steps)
    d=dimensions(radius,shaft,cap)
    for sign in (-1,1):relief(f,d,sign)
