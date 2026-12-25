"""Opt-in merchant cistern gravity overflow to a lower rill catchpit.
Local dimensions only, no game binding. A final downstream gravity discharge
below the catchpit is required; conventional shallow rill outfall fails.
"""
from math import pi,tan,atan2
from dataclasses import dataclass
import numpy as np
import shapely as sh
from shapely.geometry import Polygon,box,LineString
from fabric import frame
import cistern_court as cc
import market_flags as mf

PX=.52
PORT_W=.18
PORT_LO=.395
PORT_HI=.485
SHAFT_OUT=.28
SHAFT_IN=.17
SOUTH=-2.075
NORTH=-2.40
BACK_IN=-2.35
PIPE_W=.16
PIPE_H=.12
T=.05
START_INVERT=-.500
GRADE=.015
SUMP_FLOOR=-.74
SUMP_OUT=-.69

def notched_band(f,mat,r,R,z,Z):
    # Same original stone envelope, cut a real through-opening, preserving
    # the above lintel and below solid masonry. Slots only on one rear facet.
    def whole(lo,hi,x0=None,x1=None):
        if hi-lo<=1e-8:return
        def ring(h):
            return [(max(-R*tan(pi/8),x0) if x0 is not None else -R*tan(pi/8),-R,h),
                    (min(R*tan(pi/8),x1) if x1 is not None else R*tan(pi/8),-R,h),
                    (min(r*tan(pi/8),x1) if x1 is not None else r*tan(pi/8),-r,h),
                    (max(-r*tan(pi/8),x0) if x0 is not None else -r*tan(pi/8),-r,h)]
        f.loft(mat,[ring(lo),ring(hi)],wrap=False)
    a,b=max(z,PORT_LO),min(Z,PORT_HI)
    if b<=a:whole(z,Z);return
    whole(z,a)
    whole(b,Z)
    whole(a,b,x1=PX-PORT_W/2)
    whole(a,b,x0=PX+PORT_W/2)

def rear_chute(f):
    b=f.box
    # Matching split wall collision; actual 18cm x 9cm through opening.
    def wallseg(x0,x1,z0,z1):
        if z1-z0>1e-8 and x1-x0>1e-8:
            f.hit((x0+x1)/2,-1.95,(z0+z1)/2,x1-x0,.35,z1-z0)
    width=1.716/2
    wallseg(-width,width,-.012,PORT_LO)
    wallseg(-width,width,PORT_HI,.518)
    wallseg(-width,PX-PORT_W/2,PORT_LO,PORT_HI)
    wallseg(PX+PORT_W/2,width,PORT_LO,PORT_HI)
    # Vertical bronze bars fit the recessed opening; leave fluid free between.
    for x in (PX-.06,PX-.03,PX,PX+.03,PX+.06):
        b('bronze',x,-1.787,(PORT_LO+PORT_HI)/2,.008,.020,PORT_HI-PORT_LO,.001)
    for z in (PORT_LO+.006,PORT_HI-.006):
        b('bronze',PX,-1.787,z,.19,.02,.012,.002)
    f.socket('overflow-in',PX,-1.775,.431)
    f.socket('overflow-drop',PX,-2.24,.431)
    # Outer rearward masonry inspection housing: capped chute, side piers,
    # lower basin-side return and a true outflow space below the deck.
    side=(SHAFT_OUT-SHAFT_IN)/2
    for s in (-1,1):
        b('splash',PX+s*(SHAFT_IN+side)/2,(SOUTH+NORTH)/2,(PORT_HI+START_INVERT)/2,side,SOUTH-NORTH,PORT_HI-START_INVERT,0,True)
    b('splash',PX,SOUTH+.018,(.15+START_INVERT)/2,SHAFT_OUT,.045,.15-START_INVERT,0,True)
    # Rear face stops just above the below-grade pipe throat.
    b('splash',PX,NORTH+.025,(PORT_HI+START_INVERT+PIPE_H)/2,SHAFT_OUT,.05,PORT_HI-START_INVERT-PIPE_H,0,True)
    b('patina',PX,(-2.123+NORTH)/2,(PORT_HI+.532)/2,SHAFT_OUT,2.40-2.123,.532-PORT_HI,.005,True)
    b('basalt',PX,(SOUTH+NORTH)/2,START_INVERT-T/2,SHAFT_OUT,SOUTH-NORTH,T,0,True)
    f.socket('overflow-pipe',PX,BACK_IN,START_INVERT,0)

def fixture(f):
    import market_cistern
    market_cistern.cistern(f,carved=True,overflow=True)

@dataclass(frozen=True)
class Plan:
    # Exact sample placement; only cardinal rotation currently supported
    # for axis-aligned deck collision excavation.
    x:float=8.8
    y:float=-10.2
    a:float=0.
    def __post_init__(self):
        assert abs(self.a/(pi/2)-round(self.a/(pi/2)))<1e-8
    def world(self,local):
        return np.array([self.x,self.y])+frame(self.a+pi)[:2,:2]@local
    @property
    def start(self):return self.world([PX,BACK_IN])
    @property
    def forward(self):return frame(self.a+pi)[:2,:2]@np.array([0,-1])
    @property
    def station(self):
        r=cc.Run();s=np.linspace(0,r.length,10001)
        p=np.array(r.xy(s,0)).T
        return float(s[np.argmin(np.linalg.norm(p-[self.x,self.y],axis=1))])
    @property
    def target(self):return np.array(cc.Run().xy(self.station,0))
    @property
    def route(self):
        B=self.start+self.forward*.35
        u=self.target-B;u=u/np.linalg.norm(u)
        assert u@self.forward>.6,'Route returns under basin'
        E=self.target-u*.25 # inner pit entry face
        return np.array([self.start,B,E])
    @property
    def length(self):return float(np.linalg.norm(np.diff(self.route,axis=0),axis=1).sum())
    @property
    def end_invert(self):return START_INVERT-GRADE*self.length
    @property
    def shaft_hole(self):
        p=[self.world([u,v]) for u in (PX-SHAFT_IN/2,PX+SHAFT_IN/2) for v in (SOUTH,BACK_IN)]
        x,y=np.array(p).T
        return box(x.min(),y.min(),x.max(),y.max())
    @property
    def pit_hole(self):
        x,y=self.target
        return box(x-.45,y-.45,x+.45,y+.45)

def _deck(f,plan):
    # Preserve every collision bed except exact shaft excavation and
    # collector footprint. Thin load-bearing cover below existing plateau.
    holes=[plan.shaft_hole,plan.pit_hole]
    xs=sorted({-24.,24.,*(v for p in holes for v in (p.bounds[0],p.bounds[2]))})
    ys=sorted({-20.,0.,*(v for p in holes for v in (p.bounds[1],p.bounds[3]))})
    for x,X in zip(xs,xs[1:]):
        for y,Y in zip(ys,ys[1:]):
            if any(h.covers(sh.Point((x+X)/2,(y+Y)/2)) for h in holes):continue
            f.hit((x+X)/2,(y+Y)/2,-.15,X-x,Y-y,.3)
    x,y=plan.target
    f.hit(x,y,-.015,.9,.9,.03) # sealed walking grate/stone top only

def _cut_surface(f,hole):
    # Cut only flat ground tiles; reject any accidental collision with other
    # constructions or a curved rill/kerb. Preserve chart phase via XY UV.
    for mat,faces in list(f.faces.items()):
        rebuilt=[]
        for vertices,uv,shift in faces:
            poly=Polygon(np.asarray(vertices)[:,:2])
            if poly.area<1e-10 or not poly.intersects(hole) or poly.intersection(hole).area<1e-10:
                rebuilt.append((vertices,uv,shift));continue
            if not np.allclose(np.asarray(vertices)[:,2],0):
                raise ValueError(('shaft excavation met nonflat stock',mat))
            for tri in sh.get_parts(sh.constrained_delaunay_triangles(poly.difference(hole))):
                xy=np.asarray(tri.exterior.coords)[:3]
                xy=xy if tri.exterior.is_ccw else xy[::-1]
                rebuilt.append((np.column_stack((xy,np.zeros(3))),np.column_stack((xy,np.zeros(3))),shift))
        f.faces[mat]=rebuilt

def _align(route):
    s=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(route,axis=0),axis=1))]
    dirs=np.diff(route,axis=0)/np.diff(s)[:,None]
    normals=np.array([[-u[1],u[0]] for u in dirs])
    N=np.vstack((normals[0], (normals[0]+normals[1])/(1+normals[0]@normals[1]),normals[-1]))
    return s,dirs,N

def _pipe(f,plan):
    route=plan.route
    dist,dirs,N=_align(route)
    for mat,v0,v1,z0,z1 in (
        ('splash',-PIPE_W/2-T,PIPE_W/2+T,-T,0),
        ('splash',-PIPE_W/2-T,-PIPE_W/2,0,PIPE_H),
        ('splash',PIPE_W/2,PIPE_W/2+T,0,PIPE_H),
        ('patina',-PIPE_W/2-T,PIPE_W/2+T,PIPE_H,PIPE_H+T)):
        rings=[]
        for P,n,d in zip(route,N,dist):
            z=START_INVERT-GRADE*d
            rings.append([(*tuple(P+n*v),z+q) for v,q in ((v0,z0),(v1,z0),(v1,z1),(v0,z1))])
        f.loft(mat,rings,wrap=True)
    # The roof cover is not a walking plane; identical simple hulls for
    # physical pipe walls. Slight overlap at the concealed mitre only.
    for i,(A,B) in enumerate(zip(route,route[1:])):
        C=(A+B)/2;d=dist[i+1]-dist[i];u=dirs[i]
        # Align collision to the physical descending conduit. The first
        # horizontal-box trial crossed the protected bore in the longer
        # alternate placement. Pitch every hull with the measured grade.
        z=START_INVERT-GRADE*(dist[i]+d/2)
        X=np.array([-u[1],u[0],0.])
        Y=np.array([-u[0],-u[1],GRADE]);Y/=np.linalg.norm(Y)
        Z=np.cross(X,Y)
        length=d*np.hypot(1.,GRADE)+.035
        with f.at(*C,z,axes=np.column_stack((X,Y,Z))):
            f.hit(0,0,-T/2,PIPE_W+2*T,length,T)
            for side in (-1,1):f.hit(side*(PIPE_W/2+T/2),0,PIPE_H/2,T,length,PIPE_H)
            f.hit(0,0,PIPE_H+T/2,PIPE_W+2*T,length,T)
    f.socket('overflow-conduit-end',*plan.route[-1],plan.end_invert)

def _pit(f,plan):
    C=plan.target;A=plan.route[-2];u=(C-A)/np.linalg.norm(C-A)
    # local +Y points to downstream; x transverse.
    a=atan2(-u[0],u[1])
    with f.at(*C,0,a):
        b=f.box
        ztop=-.335
        zi=plan.end_invert
        b('splash',0,0,SUMP_FLOOR-.05,.50,.60,.1,0,True)
        for side in (-1,1):
            b('oldstone',side*.225,0,(SUMP_FLOOR+ztop)/2,.05,.60,ztop-SUMP_FLOOR,0,True)
        # inlet face -Y at inner -.25; cap and sides only, exact bore.
        def wall(yy,lo,hi):
            for s in (-1,1):
                b('splash',s*(.08+.20)/2,yy,(SUMP_FLOOR+ztop)/2,.12,.05,ztop-SUMP_FLOOR,0,True)
            for z0,z1 in ((SUMP_FLOOR,lo),(hi,ztop)):
                b('splash',0,yy,(z0+z1)/2,PIPE_W,.05,z1-z0,0,True)
        wall(-.275,zi,zi+PIPE_H)
        wall(.275,SUMP_OUT,SUMP_OUT+PIPE_H)
        for side in (-1,1):
            b('patina',side*.1825,0,ztop+.025,.135,.60,.05,0,True)
            b('patina',0,side*.225,ztop+.025,.23,.15,.05,0,True)
        f.socket('overflow-collector-outlet',0,.30,SUMP_OUT,pi)
    # Vertical intake from actual rill centre slot to the cover aperture.
    # Match rotated ring ordering to the nearest corresponding bottom
    # vertex; the lining crosses the sloping stone sides below the surface.
    r=cc.Run();s=plan.station
    top=[(*r.xy(s+d,v),r.invert(s+d)) for d,v in ((-.18,-.084),(-.18,.084),(.18,.084),(.18,-.084))]
    R=frame(a)[:2,:2]
    bottom=[(*(C+R@np.array([x,y])),-.285) for x,y in ((-.115,-.15),(.115,-.15),(.115,.15),(-.115,.15))]
    if not Polygon(np.array(top)[:,:2]).exterior.is_ccw:top.reverse()
    if not Polygon(np.array(bottom)[:,:2]).exterior.is_ccw:bottom.reverse()
    choices=[bottom[i:]+bottom[:i] for i in range(4)]
    bottom=min(choices,key=lambda q:sum(np.linalg.norm(np.array(t)[:2]-np.array(b)[:2]) for t,b in zip(top,q)))
    f.loft('oldstone',[top,bottom],cap=False,wrap=True)
    # Actual top iron grille is set into the existing rill, bearing on its
    # stone shoulders. Outer frame flush; 8 mm bars and 15 mm gaps.
    C=plan.target
    v=np.asarray(r.xy(s+.01,0))-np.asarray(r.xy(s-.01,0))
    va=atan2(-v[0],v[1]);z=float(r.invert(s)+.015)
    with f.at(*C,z,va):
        for side in (-1,1):
            f.box('bronze',side*.091,0,0,.026,.375,.025,.002)
            f.box('bronze',0,side*.174,0,.202,.025,.025,.002)
        for y in np.linspace(-.147,.147,12):
            f.box('iron',0,float(y),0,.168,.009,.016,.001)
    f.socket('rill-collector-grate',*C,z)

def court(f,plan=Plan(), *, diagnostic=False):
    r=cc.Run()
    _deck(f,plan)
    f.socket('rill-head',12,0,r.invert(0),pi)
    f.socket('rill-outlet',-6,-20,r.invert(r.length))
    vars(f).setdefault('normal_guides',[]).append(cc._register)
    cc._course(f,r,plan.station)
    if not f.lod:
        cc._lips(f,r)
        cc._silt(f,r)
    mf.partition(f)
    _cut_surface(f,plan.shaft_hole)
    _pipe(f,plan);_pit(f,plan)
