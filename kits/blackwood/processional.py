"""Two pitched stone flights around a measured, mitred landing.

Positive local Y climbs. Distances are metres. The abutments are backed
by the existing earthwork and their relieving arches retain a solid web.
"""
from math import atan2,cos,sin,pi,hypot,ceil,tan
import numpy as np
from fabric import around

CENTRE=2.265
BAY=1.8
RISE=.795
FLARE=.445

def tread(f,phase):
    # Alternating bond and a projecting bullnose keep every riser legible
    # through the far mesh. The top bearing surface is the collision datum.
    f.hit(0,0,-.301,4.82,.364,.602)
    B=f.box
    B('oldstone',0,.005,-.647,4.81,.358,1.137)
    # Recessed bed under the lip. Dress the exposed joint returns only.
    for j in range(6):
        x=(j-2.5)*.802
        f.slab('basalt',[(x-.401,-.166),(x+.401,-.166),(x+.401,-.068),
                         (x+.395,-.054),(x-.394,-.054),(x-.401,-.066)],-.143,.082)
    widths=[.805]*6 if not phase else [.4025]+[.805]*5+[.4025]
    x=-2.415
    for j,w in enumerate(widths):
        x+=w/2
        B('worn' if (j+phase)%4==1 else 'patina',x,.017,-.046,w-.004,.331,.092,.009)
        B('freestone',x,-.158,-.031,w-.003,.092,.062,.008)
        x+=w/2

def cheek(f,splay=0):
    # Each section carries five pitches. The bearing stones run continuously
    # over the stepped support, including through both splayed returns.
    slope=RISE/BAY
    x0=splay*FLARE
    # Hull centres stay on the retaining line instead of shearing Havok boxes.
    for j in range(5 if splay else 1):
        count=5 if splay else 1
        u=(j+.5)/count
        h=RISE*u+.757
        f.hit(x0*(1-u),BAY*u,(h-8.93)/2,.489,BAY/count,h+8.93)
    axes=np.array([[1.,-x0/BAY,0.],[0.,1.,0.],[0.,slope,1.]])
    with f.at(x0,0,0,axes=axes):
        B=f.box
        B('oldstone',0,.9,-4.46,.483,1.807,9.812,.011)
        B('ashlar',0,.9,.39,.5,1.798,.471,.01)
        for i in range(3):
            B('basalt',0,.3+.6*i,.614,.531,.601,.059,.008)
            B('patina',0,.3+.6*i,.112,.546,.601,.15,.01)
            B('patina',0,.3+.6*i,.69,.597,.597,.137,.012)
            B('freestone',0,.3+.6*i,.782,.633,.596,.079,.011)

def relieving(f):
    # Bed the voussoirs against an unbroken stone web. Two courses project
    # from it to form a shadowed recess rather than a traversable tunnel.
    B=f.box
    f.arch('patina',0,-.062,1.538,1.296,.231,.227,13,1.056)
    f.arch('freestone',0,-.087,1.538,1.534,.068,.194,15,1.287,False)
    for s in (-1,1):
        B('oldstone',1.432*s,-.037,.665,.341,.259,1.783,.014)
        B('patina',1.432*s,-.083,1.47,.437,.297,.193,.012)
        B('basalt',1.432*s,-.051,.192,.452,.356,.561,.018)
        B('patina',1.432*s,-.092,.511,.454,.343,.114,.012)
        f.hit(1.432*s,-.07,.692,.352,.282,1.865)

def beacon(f):
    B=f.box
    f.hit(0,0,.698,.672,.672,1.697)
    for m,w,h,z in [('basalt',.756,.318,-.011),('patina',.701,.119,.19),
                    ('ashlar',.606,.714,.557),('basalt',.68,.092,.918),
                    ('patina',.767,.117,1.003),('freestone',.692,.082,1.088)]:
        B(m,0,0,z,w,w,h,.015)
    for m,w,h,z in [('bronze',.467,.053,1.149),('iron',.402,.106,1.202),
                    ('amber',.323,.402,1.446),('iron',.444,.057,1.663)]:
        B(m,0,0,z,w,w,h,.008)
    for j in range(4):
        with f.at(a=j*pi/2):
            B('iron',.171,-.17,1.447,.039,.039,.454,.004)
            if not f.lod:
                for d in [-1,1]:
                    f.beam('iron',(-.151,-.172,1.446+d*.197),(.151,-.172,1.446-d*.197),.021,.019,.003)
    f.turn('iron',0,0,[(1.685,.325),(1.724,.342),(1.887,.099),(1.91,.067)],4,pi/4)
    f.turn('bronze',0,0,[(1.872,.041),(1.938,.073),(2.018,.023)],8)
    f.socket('light',0,0,1.445)

def threshold(f):
    f.box('oldstone',0,0,-.316,5.459,1.17,.632,hit=True)
    for j in range(8):
        x=(j-3.5)*.682
        f.box('patina',x,0,-.038,.679,1.159,.074,.009)
        for s in (-1,1):f.box('freestone',x,.459*s,.001,.677,.077,.025,.004)

def hinge(f,half,l,r):
    # Developed width X follows each end tangent. V interpolates between
    # the two mitres. No superposed rectangular seats at the inside corner.
    c=cos(half);s=sin(half)
    def xy(x,v):
        return (c*x+s*(l+(r-l)*v),-c*l+s*x+v*((r+l)*c-2*s*x))
    def slab(m,u,w,v,t,z,h):
        ring=[xy(x,y) for x,y in [(u,v),(w,v),(w,t),(u,t)]]
        f.loft(m,[[(x,y,q) for x,y in ring] for q in [z-h,z]])
    slab('oldstone',-2.479,2.479,0,1,-.062,4.548)
    slab('basalt',-2.46,2.46,0,1,-.023,.128)
    for i in range(14):
        for j in range(10):
            m='freestone' if i in (1,12) or j in (0,9) else (
                'fired' if i in (2,11) or j in (1,8) else ('worn' if (i+j)%2 else 'patina'))
            slab(m,(i-7)*.35+.002,(i-6)*.35-.002,j*.1+.001,(j+1)*.1-.001,0,.046)
    # End strips overlap the central collision slab. All three share Z.
    for side,d in [(-1,l),(1,r)]:
        with f.at(*xy(0,0 if side<0 else 1),0,-side*half):
            f.hit(0,-side*d*.5,-.359,4.94,d,.718)
    f.hit(0,0,-.36,4.598,1.165,.72)
    for sign in (-1,1):
        p=np.array(xy(sign*CENTRE,0))
        q=np.array(xy(sign*CENTRE,1))
        d=np.linalg.norm(q-p);v=(q+p)*.5
        with f.at(*v,0,atan2(*(q-p)[::-1])-pi/2):
            f.box('ashlar',0,0,-1.688,.509,d,4.677,.01,True)
            f.box('basalt',0,0,.643,.536,d,.071,.007)
            for k in range(4):
                y=d*(k-1.5)/4
                f.box('patina',0,y,.705,.596,d/4-.004,.134,.013)
                f.box('freestone',0,y,.793,.628,d/4-.005,.079,.009)

def register(lib):
    lib.update(ProcessionTread=lambda f:tread(f,0),ProcessionBond=lambda f:tread(f,1),
               ProcessionCheek=cheek,ProcessionLeft=lambda f:cheek(f,-1),
               ProcessionRight=lambda f:cheek(f,1),ProcessionLamp=beacon,
               ProcessionArch=relieving,ProcessionSeat=threshold)

variants={}
def from_plan(A,axis):
    """Foot, lower flight end, bend, upper flight start, head, in local XYZ."""
    axis=np.asarray(axis,float)
    if axis.shape!=(5,3) or not np.isfinite(axis).all():raise ValueError('Five 3D stations required')
    if np.ptp(axis[1:4,2])>.0001:raise ValueError('Landing must be level')
    segments=np.diff(axis[:,:2],axis=0)
    lengths=np.linalg.norm(segments,axis=1)
    if min(lengths)<1.2 or max(lengths[1:3])>2.4:raise ValueError('Check landing approaches')
    unit=segments/lengths[:,None]
    if min(unit[0]@unit[1],unit[2]@unit[3])<.9999 or unit[1]@unit[2]<.77:
        raise ValueError('Approaches must be tangent to their flights and turn under 39 degrees')
    build(variants,A,[axis[0],*axis,axis[-1]])

def build(lib,A,points):
    register(lib)
    bearings=[]
    bottom=points[1][2]
    for tier,i in enumerate((1,4)):
        p,q=map(np.asarray,points[i:i+2])
        dx,dy,H=q-p
        L=hypot(dx,dy);a=atan2(dy,dx)-pi/2
        bearings.append(a)
        if H<=0:raise ValueError('Climb must rise')
        count=ceil(H/.81)
        n=5*count;d=L/n;h=H/n
        if not .12<h<.18 or not .302<d<.46:raise ValueError('Check processional flight pitch')
        def at(k,u,v,z,b=0,*scale):
            x,y=around(u,v,a)
            A(k,p[0]+x,p[1]+y,p[2]+z,a+b,*scale)
        for j in range(n):
            spread=FLARE*max(0,1-(j+.5)/5) if not tier else 0
            at('ProcessionTread' if j%2==0 else 'ProcessionBond',0,(j+.5)*d,
               (j+1)*h+.026,0,1+spread/2.415,d/.36,1)
        for sign in [-1,1]:
            for j in range(count):
                k='ProcessionCheek'
                if j==0 and not tier:k='ProcessionLeft' if sign<0 else 'ProcessionRight'
                at(k,sign*CENTRE,5*d*j,5*h*j+.04,0,1,5*d/BAY,5*h/RISE)
            at('ProcessionLamp',sign*(CENTRE+(0 if tier else FLARE)),0,.024)
            at('ProcessionLamp',sign*CENTRE,L,H+.024)
            for j in ([2.5,4.45] if tier else [3.7]):
                if j+1>count or (not tier and j*5*h<2.78):continue
                at('ProcessionArch',sign*(CENTRE+.248),j*d*5,
                   (.033 if not tier else bottom-p[2]+.01),sign*pi/2)
        at('ProcessionSeat',0,L+.545 if tier else -.545,(H if tier else 0)+.022,0,.916 if tier else 1.061)
    a,b=bearings
    l,r=[np.linalg.norm(np.subtract(points[j],points[3])[:2]) for j in (2,4)]
    from hashlib import sha256
    turn=atan2(sin(a-b),cos(a-b))
    key='ProcessionHinge'+sha256(np.round([turn,l,r],7).astype('<f8').tobytes()).hexdigest()[:10]
    lib[key]=lambda f:hinge(f,turn/2,l,r)
    x,y,z=points[3]
    A(key,x,y,z+.027,a-turn/2)
