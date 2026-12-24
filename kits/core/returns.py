"""Fit a returning wing between two real gable sections. Coordinates are in the originating wall's frame."""
from fabric import *
import hashlib
variants={}
def length(u):return np.linalg.norm(u)
def mix(a,b,t):return a+(b-a)*t
def archway(f):
 b=f.box
 for s in (-1,1):
  b('oldstone',1.422*s,.129,1.357,.356,.539,3.42,.014,True)
  b('patina',1.416*s,.09,.036,.383,.641,.633,.018)
  b('freestone',1.418*s,.061,1.987,.418,.718,.199,.014)
 f.arch('freestone',0,.084,2.029,1.234,.284,.684,15,.946)
 for i in range(12):
  x=-1.601+i*3.202/12;u=x+3.202/12
  h=lambda q:2.03+1.116*sqrt(max(0,1-(q/1.481)**2))
  f.slab('brick',[(x,h(x)),(u,h(u)),(u,3.426),(x,3.426)],.173,.352)
 b('freestone',0,.094,3.277,3.202,.6,.187,.018)
 f.hit(0,.162,3.245,3.2,.424,.406)
def register(lib):lib['PassageArch']=archway
def saddle(f,r,levels,openway):
 from roofing import _roll,cover_between
 from fired_stock import fold,underlap
 p,q,a,b=r
 H=3.4*levels
 def V(v,h):return np.r_[v,h]
 if openway:
  f.loft('oak',[[V(t,h) for t in [p,a,b,q]] for h in [3.123,3.382]])
  # The collar ties, soffit and two portals all retain one clear passage.
  n=max(3,round((length(a-p)+length(b-q))/.962))
  for t in np.linspace(.047,.953,n):
   f.beam('oak',V(mix(p,a,t),3.088),V(mix(q,b,t),3.088),.145,.191,.007)
  from fittings import lantern
  centre=(p+q+a+b)/4
  with f.at(*centre,2.613):lantern(f)
  for j in range(5):
   t=(j+.5)/5;v=mix(p,q,t);w=mix(a,b,t)
   with f.at(*((V(v,3.247)+V(w,3.247))*.5),a=atan2(*(w-v)[::-1])):
    f.hit(0,0,0,length(w-v),min(length(q-p),length(b-a))*.2,.29)
 else:
  f.loft('oldstone',[[V(t,h) for t in [p,a,b,q]] for h in [-1.32,-.013]])
  f.loft('flags',[[V(t,h) for t in [p,a,b,q]] for h in [-.114,.008]])
 # Continuous splayed saddle. Equal stations on the two cuts produce the valley terminal and lead flashing.
 def top(p,q):return V((p+q)/2,H+.68+length(q-p)*1.18/3.2)
 L=top(p,q);R=top(a,b)
 for i,(x,y,u,v,hi,lo) in enumerate([(p,a,q,b,L,R),(b,q,a,p,R,L)]):
  A=V(x+.391*unit(x-u),H);B=V(y+.391*unit(y-v),H)
  n=max(4,round(length(B-A)/.248))
  m=1 if f.lod else max(4,round((length(A-hi)+length(B-lo))/.651))
  def P(t,h):return mix(mix(A,B,t),mix(hi,lo,t),h)
  # Never span a twisted roof with one planar soffit. Split each course on its actual slope.
  for t in [0.,1.]:
   x0=P(t,0);x1=P(t,1)
   f.face('oak',[x0,x1,x1-[0,0,.179],x0-[0,0,.179]])
  f.face('oak',[A,B,B-[0,0,.179],A-[0,0,.179]])
  for j in range(m):
   t=j/m;u=(j+1)/m
   pt=[P(0,t),P(1,t),P(1,u),P(0,u)]
   f.face('oak',np.array(pt[::-1])-[0,0,.164])
   if f.lod:
    f.face('clay',pt,uv=[(0,t*length(hi-A)),(length(pt[1]-pt[0]),t*length(lo-B)),(length(pt[2]-pt[3]),u*length(lo-B)),(0,u*length(hi-A))])
   else:fold(f,pt,starter=j==0)
  if not f.lod:
   state=f.r.getstate()
   for t in (np.arange(n)+.5)/n:
    # A closed starter and a continuous upper rib bed.
    # The lower cut follows the existing seat. Upper laps belong
    # to the same face as the pans across this twisted saddle.
    foot=P(t,-.016);seat=P(t,.09);limit=P(t,1)
    cover_between(f,foot,seat,.069,'fired',starter=True)
    axis=unit(limit-foot)
    x=unit(np.cross(axis,[0.,0.,1.]))
    stop=length(seat-foot)
    steps=max(1,round((length(limit-foot)-stop)/1.43))
    height=(length(limit-foot)-stop)/steps
    with f.at(*foot,axes=np.column_stack((x,axis,np.cross(x,axis)))):
     if getattr(f,'profile','source')=='game':
      underlap(f,stop-.031,length(limit-foot),steps,.047)
     else:
      for j in range(steps):
       start=stop+j*height-.031
       end=stop+(j+1)*height
       _roll(f,0,start,end,0,.054,'smoked',tail_radius=.044)
   f.r.setstate(state)
   for t in np.linspace(.04,.96,max(3,round(n/2))):
    f.beam('oak',P(t,.006)-[0,0,.226],P(t,.12)-[0,0,.25],.131,.162,.006)
  f.beam('oak',A-[0,0,.112],B-[0,0,.112],.192,.237,.013)
  f.beam('basalt',A-[0,0,.192],B-[0,0,.192],.133,rounds=8)
  for e,g in [(A,hi),(B,lo)]:
   f.beam('patina',e,g,.144,.338,.012)
 if f.lod:f.beam('clay',L,R,.261,rounds=10)
 else:
  # The ridge sockets are hard limits at the two host gables.
  y=unit(R-L);x=unit(np.cross(y,[0.,0.,1.]))
  span=length(R-L);cuts=max(1,round(span/.399))
  with f.at(*L,axes=np.column_stack((x,y,np.cross(x,y)))):
   for j in range(cuts):
    left=j*span/cuts-(.018 if j else 0.)
    right=(j+1)*span/cuts+(.018 if j+1<cuts else 0.)
    _roll(f,0,left,right,0,.131,'fired',starter=j==0,crest=True,terminal=j==cuts-1)
 for t in [0,1]:f.socket('ridge',*mix(L,R,t))
def partywall(f,u,v,front,back,levels):
 # Close a hollow store where it meets an open passage at a bend. The wall stands inside
 # the closed part and is cut to the splay of its front and rear walls.
 L=length(v-u);x=unit(v-u);y=np.array([-x[1],x[0]])
 s=1 if (front-u)@y>0 else -1
 du,dv=[np.array([w@x,(w@y)*s]) for w in (front-u,back-v)]
 if min(du[1],dv[1])<.36:raise ValueError('party wall needs a square enough bend')
 H=3.4*levels
 def course(m,y0,y1,z0,z1):
  ring=[(y0*du[0]/du[1],y0),(L+y0*dv[0]/dv[1],y0),(L+y1*dv[0]/dv[1],y1),(y1*du[0]/du[1],y1)][::s]
  f.loft(m,[[(a,b*s,z) for a,b in ring] for z in (z0,z1)])
 with f.at(*u,0,atan2(x[1],x[0])):
  course('brick',0,.38,-.36,H)
  course('splash',-.04,.38,-.18,.44)
  course('patina',-.02,.38,.44,.54)
  course('freestone',-.025,.38,2.945,3.115)
  f.hit(L/2+.19*(du[0]/du[1]+dv[0]/dv[1])/2,s*.19,H/2-.18,L,.38,H+.36)
def throat(poly,mid,angle):
 # Clear depth behind a frontage bay. A skewed end wall can stand closer than a party wall
 # plus one body behind the face, so that bay is built solid rather than as a blind arch.
 import shapely as sh
 return sh.LineString([mid,mid+40*np.array([-sin(angle),cos(angle)])]).intersection(sh.Polygon(poly)).length
def seals(passages,part):
 """Seal flags (left, right) for one part of a wing from the passage flag of every part.
 A closed part is hollow, so wall it off wherever the next part of the same wing is an open passage."""
 beside=[passages[k] if 0<=k<len(passages) else False for k in (part-1,part+1)]
 return tuple(not passages[part] and other for other in beside)
def wing(A,ends,levels=2,passage=False,upper='plaster',registry=None,*,face=None,shades=None,folds=(),ivy=(),seal=(False,False),turn=None):
 r=np.array(ends,float)
 if r.shape!=(4,2) or not np.isfinite(r).all() or levels not in (1,2,3):raise ValueError('four section points and storey count')
 p,q,a,b=r
 poly=np.array([p,a,b,q]);v=np.roll(poly,-1,axis=0)-poly
 for u,w in zip(v,np.roll(v,-1,axis=0)):
  if u[0]*w[1]-u[1]*w[0]<.36:raise ValueError('nonconvex return or insufficient bearing')
 if min(map(length,v))<1.64:raise ValueError('narrow end')
 seal=tuple(map(bool,seal))
 if len(seal)!=2 or (passage and any(seal)):raise ValueError('Only a closed wing takes a party wall')
 stamp=r.round(6).tobytes()+bytes([levels,int(passage)])+(bytes(seal) if any(seal) else b'')
 if turn:stamp+=json.dumps(turn,sort_keys=True).encode()
 key='Saddle'+hashlib.sha256(stamp).hexdigest()[:12]
 feet=[]
 def build(f):
  saddle(f,r,levels,passage)
  # An arch brings its own piers down to the street. A wall bay in a passage has only air under it without this.
  for (x,y),angle,w in feet:
   with f.at(x,y,0,angle):f.box('ashlar',0,.17,-.23,w,.34,.47,hit=True)
  if seal[0]:partywall(f,p,q,a,b,levels)
  if seal[1]:partywall(f,a,b,p,q,levels)
  if turn:
   from street_turn import support
   support(f,np.asarray(turn['apron']),-.461,-.253)
 (variants if registry is None else registry)[key]=build
 A(key)
 from joinery import select
 for side,(o,e) in enumerate([(p,a),(b,q)]):
  L=length(e-o);angle=atan2(*(e-o)[::-1])
  bays=turn['counts'][side] if turn else max(1,round(L/3.2));spacing=L/bays
  if not side:
   # Explicit schedules use zero-based bays along the public frontage.
   # Keep corner lamps clear of projecting canvas and all passage arches open.
   hood=tuple(range(1,bays,2)) if shades is None and not passage else tuple(shades or ())
   for arr in (hood,folds,ivy):
    if len(set(arr))!=len(arr) or any(type(j) is not int or not 0<=j<bays for j in arr):
     raise ValueError('Invalid frontage bay')
   if hood and shades is not None and spacing<2.22:raise ValueError('Shade requires a window bay')
   if hood and (passage or 0 in hood):raise ValueError('Keep shades clear of lamps and passages')
   if face not in (None,'plaster','ochre','brick'):raise ValueError('Unknown upper wall')
   if folds and ((face or upper)!='ochre' or levels<2 or spacing<2.22):
    raise ValueError('Folded shutters require a bare upper light')
   if any(j==bays-1 for j in ivy):raise ValueError('Drape between adjacent lights')
  for j in range(bays):
   mid=mix(o,e,(j+.5)/bays)
   for lv in range(levels):
    wall=(face if face and not side else upper) if lv else 'brick'
    opening='solid' if (side and (j%2 or not lv)) or spacing<2.22 else 'light'
    if passage and not lv:k='PassageArch' if throat(poly,mid,angle)>=1.66 else 'bricksolid'
    else:k=select(wall+opening,j,lv,side)
    if passage and not lv and k=='bricksolid':feet.append((tuple(mid),angle,spacing))
    A(k,*mid,lv*3.4,angle,spacing/3.2)
   if not side:
    sx=spacing/3.2;inward=np.array([-sin(angle),cos(angle)])
    # The outer hinge knuckles enter the wall just inside the stone piers.
    # Centre the 2.35 m folded leaves on the 1.44 m domestic opening.
    if j in folds:
     A('ShutterFold',*(mid+.126*inward),4.021,angle,.815*sx,1,.614)
    if j in hood:
     # Widen the explicit hood to carry the lower braces outside both shutters.
     if shades is None:A('Shade',*mid,3.306,angle,min(1,sx))
     else:A('Shade',*(mid-.015*inward),3.226,angle,sx*1.102,1,.87)
    if j in ivy:
     edge=mix(o,e,(j+1)/bays)
     A('Ivy',*(edge-.245*inward),3.4*levels-.146,angle,.62*sx,1,1.165)
   if not side and j==0 and bays>1:
    A('WallLamp',*mix(o,e,.115/bays),3.103,angle)
