"""Hollow wall towers: the wall walk goes in at one side and out at the other, and a stair climbs to the tower top.

A key is the tower's name, 'Walk' and two letters, its left (-X) and right (+X) side:
  S  a door in the side, where a length of wall meets the tower square on
  N  a door in the town face, where the wall turns in to the tower's inner corner
  O  a door low in the side, where the wall turns in to its outer corner
  G  the tower top is open toward the arch of a gate, one step below it
  H  the harbour watch: its own steps come down on the tower top, and there is no room below
Metres, piece axes: +X along the wall, +Y the town side. The heights here are those of the finished piece.
"""
from math import pi
import numpy as np

FLOOR,HEAD,TOP=9.62,11.58,13.70              # the room's floor (2 cm over the wall walk), the door heads, the tower top
IN,OUT=2.015,2.515                           # the inner and outer face of the shaft
CEIL=13.50
RISE,RUN=(TOP-FLOOR)/22,.23
FOOT,TURN=1.235,-1.065                       # the stair's two ends along the outer wall
MID,EDGE=-.96,.09                          # between the flights; the well's town side
DOOR=dict(S=(.18,1.33),O=(-1.75,-.70),N=(.60,1.65))
BAY=.82                                      # half the opening toward a gate

def raw(z):
    """The height before base_stock.fit_defences draws the shaft out."""
    return z-2.25 if z>=9.65 else 2.46+(z-2.46)/(1+2.25/4.94)

def split(key):
    """(tower, left, right) of a key, or None for any other piece."""
    name,_,sides=key.partition('Walk')
    if name not in ('Belvedere','Bastion') or len(sides)!=2 or set(sides)-set('SNOGH'):return None
    return name,sides[0],sides[1]

class Mirror:
    """A fabric seen in a glass: left for right, every face still turned outward."""
    def __init__(self,f):self.f=f;self.r=f.r
    def box(self,m,x,*a,**k):self.f.box(m,-x,*a,**k)
    def hit(self,x,*a):self.f.hit(-x,*a)
    def beam(self,m,a,b,*r):self.f.beam(m,(-a[0],*a[1:]),(-b[0],*b[1:]),*r)
    def face(self,m,p,s):self.f.face(m,[(-x,y,z) for x,y,z in p][::-1],s)
    def guard(self,a,b,z):
        from watchwalk import guard;guard(self.f,(-a[0],a[1]),(-b[0],b[1]),z,rail='oak')

class Walk:
    """What kit.tower asks while it draws one hollow tower. Faces are numbered as there: 0 outside, 1 right, 2 town, 3 left."""
    def __init__(self,left,right):
        self.left,self.right=left,right
        self.room='H' not in (left,right)
        self.open={face for face,k in ((3,left),(1,right)) if k=='G'}
        self.doors={j:[] for j in range(4)}                                 # face: [(u0, u1)] along that face
        for k,s in ((left,-1),(right,1)):
            if k in 'SO':
                a,b=DOOR[k];self.doors[1 if s>0 else 3].append((a,b) if s>0 else (-b,-a))
            if k=='N':a,b=DOOR['N'];self.doors[2].append((-b,-a) if s>0 else (a,b))
        # The stair stands along the outer wall, or along the town wall where the outer corner has a door.
        self.turn=pi if 'O' in (left,right) else 0.
        # It comes up beside the gate, never across the way to it.
        self.flip=left=='G' and not self.turn
        # A spout that would hang over the way in is left out.
        self.dry={j for j,on in ((1,right=='O'),(2,right=='N'),(3,left in 'SN')) if on}
        self.loops={0:[-1.2,1.2],2:[] if self.doors[2] else [-1.2,1.2]} if self.room else {0:[],2:[]}

    def meets(self,face,x):
        return any(a-.45<x<b+.45 for a,b in self.doors[face])

    def shell(self,f,rows):
        """The solid shaft up to the floor, then four walls, the crown, the floor, the stair and the top."""
        B=f.box
        for z,h,w,m in rows[:3]:B(m,0,0,z,w,w,h,.025,h>.7)
        if not self.room:
            for z,h,w,m in rows[3:]:B(m,0,0,z,w,w,h,.025,h>.7)
            return
        foot,floor=1.45,raw(FLOOR-.06)
        B('oldstone',0,0,(foot+floor)/2,2*OUT,2*OUT,floor-foot,.025,True)
        B('freestone',0,0,raw(9.36),5.25,5.25,.13,.025)                     # a string course marks the floor outside
        shaft=(f.r.random(),f.r.random());s=(f.r.random(),f.r.random());crown=raw(TOP)
        for j in range(4):
            with f.at(a=j*pi/2):
                holes=[(a,b,floor,raw(HEAD)) for a,b in self.doors[j]]+[(x-.09,x+.09,raw(10.0),raw(11.05)) for x in self.loops.get(j,())]
                self._wall(f,'oldstone',-OUT,OUT,floor,10.0,-OUT,holes,shaft)
                self._wall(f,'oldstone',-IN,IN,floor,raw(CEIL),-IN,holes,s,back=True)
                for a,b,lo,hi in holes:self._reveal(f,a,b,lo,hi,s)
                for a,b,lo,hi in holes:
                    if b-a<.5:
                        for e in (-1,1):B('freestone',(a+b)/2+e*.16,-2.538,(lo+hi)/2,.143,.18,hi-lo+.05,.009)
                        for z in (hi+.055,lo-.06):B('freestone',(a+b)/2,-2.55,z,.54,.19,.12,.017)
                    else:self._frame(f,a,b,lo,hi)
                # The string between the corbels stops at a door.
                at=-2.625
                for a,b in [*self.doors[j],(2.625,2.625)]:
                    a_=a-.2 if b-a else a
                    if a_-at>.1:self._strip(f,'freestone',at,a_,8.885,9.035,2.625,s)
                    at=b+.2
                for m,o,lo,hi in (('freestone',2.845,9.995,10.365),('ivory',2.97,10.355,10.565),('oldstone',2.82,10.545,11.295),('freestone',2.905,11.29,crown)):
                    self._strip(f,m,-o,o,lo,hi,o,s)
                walls=[(-OUT,OUT)]
                for a,b in self.doors[j]:walls=[p for u,v in walls for p in ((u,a),(b,v))]
                for u,v in walls:f.hit((u+v)/2,-(IN+OUT)/2,(floor+raw(HEAD))/2,v-u,OUT-IN,raw(HEAD)-floor)
                f.hit(0,-(IN+OUT)/2,(raw(HEAD)+crown)/2,2*OUT,OUT-IN,crown-raw(HEAD))
        self._floor(f,floor)
        with f.at(a=self.turn):
            g=Mirror(f) if self.flip else f;self._stair(g);self._top(g,crown)

    def _wall(self,f,m,x0,x1,z0,z1,y,holes,s,back=False):
        """A wall face about its openings. It is seen from -Y, or from +Y with back."""
        xs=sorted({x0,x1,*(h[k] for h in holes for k in (0,1))})
        for a,b in zip(xs,xs[1:]):
            here=sorted((h[2],h[3]) for h in holes if h[0]<(a+b)/2<h[1]);lo=z0
            for p,q in [*here,(z1,z1)]:
                if p-lo>1e-4:
                    # Three millimetres over each other, or a line of daylight shows where two only meet.
                    A,Z=a if a==x0 and not back else a-.003,b if b==x1 and not back else b+.003
                    r=[(A,y,lo),(Z,y,lo),(Z,y,p),(A,y,p)];f.face(m,r[::-1] if back else r,s)
                lo=q

    def _reveal(self,f,a,b,lo,hi,s):
        p,q=-OUT,-IN
        f.face('oldstone',[(a,q,lo),(a,p,lo),(a,p,hi),(a,q,hi)][::-1],s);f.face('oldstone',[(b,p,lo),(b,q,lo),(b,q,hi),(b,p,hi)][::-1],s)
        f.face('oldstone',[(a,p,hi),(b,p,hi),(b,q,hi),(a,q,hi)][::-1],s);f.face('freestone',[(a,p,lo),(b,p,lo),(b,q,lo),(a,q,lo)],s)

    def _strip(self,f,m,a,b,lo,hi,out,s):
        """One side of a course that runs round the shaft: its bed, its face and its top."""
        t=OUT-.02;c=lambda x:max(-t,min(t,x));g=lambda *p:f.face(m,p,s)
        g((a,-out,lo),(b,-out,lo),(b,-out,hi),(a,-out,hi))
        g((c(a),-t,lo),(c(b),-t,lo),(b,-out,lo),(a,-out,lo));g((a,-out,hi),(b,-out,hi),(c(b),-t,hi),(c(a),-t,hi))
        if a>-out:g((a,-t,lo),(a,-out,lo),(a,-out,hi),(a,-t,hi))
        if b<out:g((b,-out,lo),(b,-t,lo),(b,-t,hi),(b,-out,hi))

    def _frame(self,f,a,b,lo,hi):
        """A door's dressed stones, outside and in, and the ledge that carries the walk to it."""
        B=f.box;c=(a+b)/2;w=b-a
        for y,d,n in ((-OUT-.03,.14,3),(-IN+.02,.10,1)):
            for x in (a-.09,b+.09):
                for k in range(n):B('freestone',x+(.02 if x>c else -.02)*(k%2),y,lo+(hi-lo)*(k+.5)/n,.18+.04*(k%2),d,(hi-lo)/n-.008,.012)
            B('freestone',c,y,hi+.10,w+.5,d+.02,.20,.014)
        B('freestone',c,-(IN+OUT)/2,raw(FLOOR)-.03,w-.004,OUT-IN+.12,.06)
        B('freestone',c,-OUT-.40,raw(FLOOR)-.085,w+.5,.86,.17,.014,True)
        for x in (c-w*.36,c+w*.36):
            B('freestone',x,-OUT-.24,raw(FLOOR)-.27,.26,.5,.2,.014);B('freestone',x,-OUT-.13,raw(FLOOR)-.43,.22,.28,.14,.014)

    def _floor(self,f,floor):
        z=raw(FLOOR);f.face('freestone',[(-IN,-IN,z),(IN,-IN,z),(IN,IN,z),(-IN,IN,z)],(f.r.random(),f.r.random()))
        f.hit(0,0,raw(FLOOR)-.1,2*OUT,2*OUT,.2)

    def _stair(self,f):
        B=f.box;z=lambda k:raw(FLOOR)+RISE*k;s=(f.r.random(),f.r.random())
        def riser(x,a,b,t):
            """One board, seen from the foot of its step and from beneath."""
            q=[(x,a,t-RISE-.03),(x,b,t-RISE-.03),(x,b,t-.03),(x,a,t-.03)]
            for p in (q,q[::-1]):f.face('oak',p,s)
        for k in range(1,11):
            x=FOOT-RUN*(k-.5);B('oak',x,(MID+EDGE)/2,z(k)-.03,RUN+.03,EDGE-MID-.04,.06,.006);riser(x+RUN/2-.01,MID+.03,EDGE-.03,z(k))
            f.hit(x,(MID+EDGE)/2,z(k)-.1,RUN,EDGE-MID,.2)
        B('oak',(TURN-IN)/2,(EDGE-IN)/2,z(11)-.04,TURN+IN,EDGE+IN,.08,.006);f.hit((TURN-IN)/2,(EDGE-IN)/2,z(11)-.1,TURN+IN,EDGE+IN,.2)
        for y in (-IN+.12,MID,EDGE-.09):B('oak',(TURN-IN)/2,y,z(11)-.17,TURN+IN,.13,.18)
        for k in range(12,22):
            x=TURN+RUN*(k-11.5);B('oak',x,(MID-IN)/2,z(k)-.03,RUN+.03,MID+IN-.02,.06,.006);riser(x-RUN/2+.01,-IN+.02,MID-.02,z(k))
            f.hit(x,(MID-IN)/2,z(k)-.1,RUN,MID+IN,.2)
        for y in (MID+.05,EDGE-.05):f.beam('oak',(FOOT+.02,y,z(0)-.02+.1),(TURN,y,z(11)-.17),.07,.24)
        f.beam('oak',(TURN,MID-.05,z(11)-.10),(FOOT,MID-.05,z(22)-.17),.07,.24)
        # Posts at the foot, the turn and the head, with a rail between them.
        for x,y,a,b in ((FOOT-.05,EDGE,z(0),z(1)+.98),(TURN,EDGE,z(0),z(11)+1.),(TURN,MID,z(0),raw(CEIL)),(FOOT,MID,z(0),raw(CEIL))):B('oak',x,y,(a+b)/2,.12,.12,b-a,.01)
        f.beam('oak',(FOOT-.05,EDGE,z(1)+.88),(TURN,EDGE,z(11)+.9),.08,.08)
        for k in (3,5,7,9):x=FOOT-RUN*(k-.5);B('oak',x,EDGE,z(k)+.42,.05,.05,.86)
        # A plank bench on the wall across from the stair, where no door comes in there.
        if not self.doors[2] and not self.turn:
            B('oak',0,IN-.19,z(0)+.44,1.9,.36,.06,.008)
            for x in (-.75,.75):B('oak',x,IN-.19,z(0)+.21,.08,.3,.42,.006)
            B('oak',0,IN-.03,z(0)+1.66,2.2,.05,.13,.006)
            for i in range(4):B('oak',-.9+.6*i,IN-.11,z(0)+1.67,.035,.14,.035)

    def _top(self,f,crown):
        """The ceiling of the room, the stair's well and the paving over them."""
        lo,o=raw(CEIL),2.905;s=(f.r.random(),f.r.random())
        def rects(e):
            for a,b,c,d in ((-e,e,EDGE,e),(TURN+.115,e,MID,EDGE),(FOOT,e,-IN,MID)):yield a,b,c,d
            if e>IN:yield from ((-e,-IN,-IN,EDGE),(-e,e,-e,-IN))
        for a,b,c,d in rects(IN):f.face('oak',[(a,d,lo),(b,d,lo),(b,c,lo),(a,c,lo)],s)
        for a,b,c,d in rects(o):
            f.face('freestone',[(a,c,crown),(b,c,crown),(b,d,crown),(a,d,crown)],s);f.hit((a+b)/2,(c+d)/2,crown-.1,b-a,d-c,.2)
        well=[(-IN,-IN),(FOOT,-IN),(FOOT,MID),(TURN+.115,MID),(TURN+.115,EDGE),(-IN,EDGE)]
        for (a,b),(c,d) in zip(well,well[1:]+well[:1]):f.face('oldstone',[(a,b,lo),(a,b,crown),(c,d,crown),(c,d,lo)],s)
        for x in (-.3,.55,1.4):f.box('oak',x,(IN+EDGE)/2,lo-.08,.15,IN-EDGE,.17)
        from watchwalk import guard
        rail=f.guard if self.flip else lambda *a:guard(f,*a,rail='oak')
        rail((-IN+.03,EDGE+.06),(TURN+.175,EDGE+.06),crown);rail((TURN+.175,EDGE),(TURN+.175,MID+.06),crown);rail((TURN+.175,MID+.06),(FOOT-.03,MID+.06),crown)

    def sill(self,f,face):
        """One step from the tower top down to the arch of the gate, on the pier between them."""
        f.box('patina',0,-3.13,raw(12.98),2*BAY+.4,.60,1.22,.014,True)

def install(lib,rows):
    """Give every wall tower the doors its place on the wall asks for. Run last: the placing code knows a tower by its plain name."""
    walls=[];towers=[]
    for r in rows:
        if r[0] in ('Belvedere','Bastion') and len(r)>5:towers.append(r)
        elif r[0].split('Trim')[0]=='Curtain':
            c,s=np.cos(r[4]),np.sin(r[4]);walls+=[(r[1]+e*3.2*r[6]*c,r[2]+e*3.2*r[6]*s,e,r[4]) for e in (-1,1)]
    arches=[r[1:3] for r in rows if r[0]=='Throat'];steps=[r[1:3] for r in rows if r[0]=='TowerStep']
    for t in towers:
        sides={}
        c,s=np.cos(t[4]),np.sin(t[4]);local=lambda x,y:((x-t[1])*c+(y-t[2])*s,-(x-t[1])*s+(y-t[2])*c)
        for x,y in arches:
            u,v=local(x,y)
            if np.hypot(u,v)<8:sides['L' if u<0 else 'R']='G'
        for x,y,e,yaw in walls:
            u,v=local(x,y)
            if np.hypot(u,v)<3.5:
                turn=np.arctan2(np.sin(yaw-t[4]),np.cos(yaw-t[4]))*-e
                sides['L' if u<0 else 'R']='S' if abs(turn)<.45 else 'N' if turn>0 else 'O'
        for x,y in steps:
            u,v=local(x,y)
            if np.hypot(u,v)<4:sides['L' if u<0 else 'R']='H'
        if len(sides)!=2:continue                                            # a tower that stands alone stays as it was
        k=f"{t[0]}Walk{sides['L']}{sides['R']}";t[0]=k
        if k not in lib:lib[k]=fitted(k)

def fitted(key):
    from functools import partial
    from kit import tower
    name,left,right=split(key)
    return partial(tower,roof=name=='Belvedere',design='delta',walk=Walk(left,right))
