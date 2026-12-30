"""Z up, metres. Local fronts face -Y. Mesh faces wind outwards."""
import json,random,math,os
from math import sin,cos,pi,hypot,atan2,sqrt,ceil,tau
from contextlib import contextmanager
from pathlib import Path
import numpy as np
from relief import WOOD, STAINS, substrate
from collections import defaultdict
from functools import lru_cache

def turn_sides(profile,error):
 """Even angular spacing with a bounded sagitta. Preserve every axial cut."""
 if not 0<error<=.003:raise ValueError('Expected a radial error in metres')
 radius=max(r for _,r in profile)
 return max(10,ceil(pi/math.acos(1-min(.5,error/max(radius,1.e-6)))))

def unit(v):
 return v/np.linalg.norm(v)
def frame(a):
 return np.array(((cos(a),-sin(a),0),(sin(a),cos(a),0),(0.,0.,1.)))
def around(x,y,a):
 return x*cos(a)-y*sin(a),x*sin(a)+y*cos(a)
LEAN_EDGE=.03          # a smaller knocked edge belongs to the normal map
def lean_sides(r):
 """Cuts round a turned thing at Skyrim's cost. A thin one has its light rolled round it (polish.rolled_normals)."""
 return 5 if r<.012 else 6 if r<.06 else 8 if r<.25 else max(9,min(20,ceil(pi/math.acos(1-min(.3,.004/r)))))
def lean_profile(profile,slack):
 """The stations of a turned outline that stand out more than the slack from the line between their neighbours."""
 p=[tuple(q) for q in profile];keep=[0,len(p)-1]
 def split(a,b):
  (z,r),(Z,R)=p[a],p[b];l=max(hypot(Z-z,R-r),1e-9);off=[abs((q[0]-z)*(R-r)-(q[1]-r)*(Z-z))/l for q in p[a+1:b]]
  if off and max(off)>slack:c=a+1+off.index(max(off));keep.append(c);split(a,c);split(c,b)
 split(0,len(p)-1);return [p[i] for i in sorted(keep)]
def lean_path(path,slack):
 """The stations of a run that bend it by more than the slack."""
 p=np.asarray(path,float);keep=[0,len(p)-1]
 def split(a,b):
  if b-a<2:return
  d=p[b]-p[a];q=p[a+1:b]-p[a];t=np.clip(q@d/max(d@d,1e-12),0,1);off=np.linalg.norm(q-t[:,None]*d,axis=1);c=int(off.argmax())
  if off[c]>slack:keep.append(a+1+c);split(a,a+1+c);split(a+1+c,b)
 split(0,len(p)-1);return p[sorted(set(keep))]
class Fabric:
 # Which pieces are cut as Skyrim cuts its own: LEAN(key) says yes. A city asks for it on its game export (docs/cost.md); a door never.
 EASED=staticmethod(lambda key:False)
 LEAN=staticmethod(lambda key:False)
 AROUND=staticmethod(lambda key:False)          # a doorway whose wall is cut lean while the door's own frame stays as designed
 def __init__(self,key,lod=0,*,profile=None):
  self.profile=os.getenv('KIT_PROFILE','source') if profile is None else profile
  if self.profile not in ('game','source'):raise ValueError('Unknown fabrication profile')
  # Height over the piece's own zero above which a stone's knocked edge is left to the normal map. None: never.
  self.plain_above=None
  self.eased=self.EASED(key)         # where the worn edges of the blocks are what draws the courses
  self.lean=not lod and self.profile=='game' and bool(self.LEAN(key))
  self.around=not lod and self.profile=='game' and bool(self.AROUND(key))
  self.raw={};self.key=key; self.lod=lod;self.faces=defaultdict(list);self.r=random.Random(key)
  self.org=np.zeros(3);self.R=frame(0);self.hulls=[];self.sockets=[];self.stock=[]
 @contextmanager
 def at(self,x=0,y=0,z=0,a=0,axes=None):
  old=self.org,self.R
  self.org=self.org+self.R@[x,y,z]
  self.R=self.R@(frame(a) if axes is None else axes)
  try:yield
  finally:self.org,self.R=old
 def socket(self,name,x,y,z,a=0):
  self.sockets.append([name,*(self.R@[x,y,z]+self.org),a+atan2(self.R[1,0],self.R[0,0])])
 def hit(self,x,y,z,w,d,h):
  self.hulls.append([*(self.org+self.R@[x,y,z]),w,d,h,*self.R.flatten()])
 def face(self,m,p,shift=(0,0),uv=None):
  p=np.asarray(p,dtype=float)
  if len(p)<3:return
  self.faces[m].append((p@self.R.T+self.org,p if uv is None else np.column_stack((uv,np.zeros(len(p)))),shift))
 def sheet(self,m,p,shift=(0,0),uv=None,*,register=True):
  """Zero-thickness sheet on both sides of one triangle fan.

  Use face() chart units and a perimeter visible from vertex zero.
  Use bound stock for a real hem. Omit the reverse for materials with
  shader-side double-sided rendering. Use register=False for independent
  front and rear projection on wall closures.
  """
  p=np.asarray(p,dtype=float)
  if p.ndim!=2 or p.shape[1]!=3 or len(p)<3 or not np.isfinite(p).all():
   raise ValueError('Expected a finite sheet perimeter with at least three corners')
  if uv is not None:
   uv=np.asarray(uv,dtype=float)
   if uv.shape!=(len(p),2) or not np.isfinite(uv).all():
    raise ValueError('Expected one finite UV pair per sheet corner')
  order=[0,*range(len(p)-1,0,-1)]
  self.face(m,p,shift,uv)
  self.face(m,p[order],shift,None if uv is None else uv[order])
  if not register:return
  # Project both sides in the front fan frame. Only the normal flips.
  if not hasattr(self,'_sheet_backs'):self._sheet_backs=set()
  self._sheet_backs.add(id(self.faces[m][-1][0]))
 def _long(self,m,x,y,z,w,d,h,b=0):
  turn=d>w;L,B,H=max(w,d)/2,min(w,d)/2,h/2;shift=(self.r.random(),self.r.random()) if m!='patina' else ((x*.381+y*.77+z*.137)%1,(y*.403+z*.891+x*.62)%1)
  at=lambda t,u,v:(x-u,y+t,z+v) if turn else (x+t,y+u,z+v);s=0.
  ring=[(-B,-H),(-B,H),(B,H),(B,-H)]                    # front, top, back, bed
  if b:
   # The long edges are what catches the light on a sill or a step: they are cut, the two ends are sawn square.
   ring=[(-B,b-H),(-B,H-b),(b-B,H),(B-b,H),(B,H-b),(B,b-H),(B-b,-H),(b-B,-H)]
  for (u,v),(i,k) in zip(ring,ring[1:]+ring[:1]):
   e=s+math.hypot(i-u,k-v);self.face(m,[at(-L,u,v),at(L,u,v),at(L,i,k),at(-L,i,k)],shift,[(s,-L),(s,L),(e,L),(e,-L)]);s=e
  for t in (-L,L):
   q=(ring[::-1] if b else [(-B,-H),(B,-H),(B,H),(-B,H)])[::1 if t>0 else -1];self.face(m,[at(t,u,v) for u,v in q],shift,[(v,u) for u,v in q])
 def box(self,m,x,y,z,w,d,h,b=0,hit=False,*,drip=False,exposed=False,max_recess=None,lining=None,as_course=True):
  if exposed=='crosscut' and m not in WOOD:raise ValueError('A timber crosscut needs solid wood')
  if exposed=='both' and m not in ('ashlar','splash'):
   raise ValueError('Two-sided courses need masonry')
  if min(w,d,h)<1e-5:return
  if hit:self.hit(x,y,z,w,d,h)
  if self.lean and min(w,d,h)>.1 and m not in ('shadow','quarry','amber','moss','leaf'):self.stock.append((self.org+self.R@[x,y,z],self.R,np.array((w,d,h))/2-.012-b/2))
  step=b>0 and m not in WOOD and .1<h<.32 and max(w,d)>1.5 and .2<min(w,d)<.75
  if self.lean and (step or b>0 and self.eased and m not in WOOD):b=max(b,LEAN_EDGE);as_course=as_course and self.eased
  if self.lean and b>=LEAN_EDGE and not self.eased and exposed!='both' and max(w,d)>=h and m in ('freestone','ivory','patina','basalt'):return self._long(m,x,y,z,w,d,h,min(b,.42*min(w,d,h)))
  if self.lean and b<LEAN_EDGE:
   if m in WOOD:
    from worked import distant
    shift=((x*.317+y*.284+z*.13+self.org@[.41,.27,.63])%1,(x*.738+y*.97+z*.543+self.org@[.23,.57,.19])%1)
    return distant(self,m,x,y,z,w,d,h,shift,crosscut=exposed=='crosscut')
   # A long stone's picture runs along it, as its full modelling has it: across, a stair's repeated treads make one striped sheet.
   if as_course and not exposed and m in ('freestone','ivory','patina','basalt') and max(w,d)>=h:return self._long(m,x,y,z,w,d,h)
   as_course=False
  high=self.lean and b<LEAN_EDGE or not self.lod and self.plain_above is not None and self.profile=='game' and m not in WOOD and self.org[2]+(self.R@[x,y,z])[2]>self.plain_above
  if high:as_course=False
  if self.lod or high:b=0
  else:
   from polish import edge
   b=edge(m,b,min(w,d,h))
  b=min(b,.42*min(w,d,h));x1=x-w/2;x2=x+w/2;y1=y-d/2;y2=y+d/2;z1=z-h/2;z2=z+h/2
  shift=(self.r.random(),self.r.random()) if m in ('freestone','ivory','basalt','cedar','oak','moss') else (0,0)
  if m in ('fired','worn','wet','smoked','plaster','ochre','dreslime','dresochre','ashlar','splash','oldstone','brick') and self.key!='Datum':
   # Preserve bond courses through neighbouring openings, change weather on each return.
   a=self.R@[x,y,z]+self.org
   scale=3.6 if m in ('plaster','ochre','dreslime','dresochre') else 3.2 if m=='brick' else 4 if m in ('oldstone','splash') else 2
   if m in ('fired','smoked','worn','wet'):shift=((a[0]*.634+a[1]*.371+a[2]*1.34)%1,(a[0]*.347-a[1]*.118+a[2]*.838)%1)
   else:shift=(((self.org@self.R[:,0])+.359*self.org[1])/scale%1,self.org[2]/scale%1)
  if m in STAINS:
   # Avoid advancing the host's random stream when adding a stain.
   shift=((x*.381+y*.77+z*.137)%1,(y*.403+z*.891+x*.62)%1)
  if self.lod and m in WOOD and max(w,d,h)>.143:
   from worked import distant
   return distant(self,m,x,y,z,w,d,h,shift,crosscut=exposed=='crosscut')
  if as_course and not self.lod and m in ('freestone','ivory','patina','basalt'):
   from dressed_stock import course
   if course(self,m,x,y,z,w,d,h,b,shift,drip=drip,exposed=exposed):return
  if not self.lod and m in WOOD :
   from worked import timber
   if m=='drift':shift=(abs((x*.317+y*.284+z*.13)%1),abs((x*.738+y*.97+z*.543)%1))
   if lining is not None and self.profile=='game':
    from boardfield import panel
    return panel(self,m,x,y,z,w,d,h,shift,lining)
   return timber(self,m,x,y,z,w,d,h,b,shift,exposed=exposed)
  if not b:
   ring=[(x1,y1),(x2,y1),(x2,y2),(x1,y2)]
   self.loft(m,[[(*p,z1) for p in ring],[(*p,z2) for p in ring]],shift,wrap=False)
   return
  A=[(x1+b,y1+b),(x2-b,y1+b),(x2-b,y2-b),(x1+b,y2-b)]
  B=[(x1,y1+b),(x1+b,y1),(x2-b,y1),(x2,y1+b),(x2,y2-b),(x2-b,y2),(x1+b,y2),(x1,y2-b)]
  if exposed and self.profile=='game' and m in ('ashlar','splash') and w-2*b>.28 and h-2*b>.18:
   from courses import wall
   wall(self,m,x1+b,x2-b,y1,z1+b,z2-b,shift,wide=exposed=="both")
   if exposed=='both':
    with self.at(a=pi):wall(self,m,-x2+b,-x1-b,-y2,z1+b,z2-b,shift,wide=True)
   for i in (0,1,3,4,5,6,7):
    if i==6 and exposed=='both':continue
    self.face(m,[(*B[i-1],z1+b),(*B[i],z1+b),(*B[i],z2-b),(*B[i-1],z2-b)],shift)
  else:
   self.loft(m,[[(*p,z1+b) for p in B],[(*p,z2-b) for p in B]],shift,False,wrap=False)
  for s,z0 in [(1,z2),(-1,z1)]:
   if s==1 and exposed and self.profile=='game' and m=='flags' and min(w,d)-2*b>2.45:
    from flag_beds import field
    field(self,A,z0,shift,max_recess=max_recess)
   else:self.face(m,[(*p,z0) for p in A[::s]],shift)
   for i in range(4):
    a=(*A[i],z0);a2=(*A[(i+1)%4],z0)
    p,q,r=[(*B[j%8],z0-b*s) for j in range(i*2,i*2+3)]
    self.face(m,[p,q,a][::s],shift);self.face(m,[q,r,a2,a][::s],shift)
 def loft(self,m,rings,shift=(0,0),cap=True,*,wrap=None):
  if m in WOOD and (not self.lod or len(rings)>3 and len(rings[0])==4):
   from worked import loft_grain
   if loft_grain(self,m,rings,shift,cap):return
  if cap:
   self.face(m,rings[0][::-1],shift);self.face(m,rings[-1],shift)
  # A single chart follows the circumference of pitched or curved stock.
  # Leave rectangular walls and dressed bevels on their bonding planes.
  if wrap is None:wrap=len(rings)>1 and len(rings[0])>=5
  if wrap and m not in ('signpaint','brocade') and not (self.key.startswith('Lane') and m in ('wash','setts')):
   from development import panels
   from itertools import repeat
   p,q=panels(rings)
   self.faces[m].extend(zip(p@self.R.T+self.org,q,repeat(shift)))
   return
  for l,h in zip(rings,rings[1:]):
   for i in range(len(l)):self.face(m,[l[i-1],l[i],h[i],h[i-1]],shift)
 def turn(self,m,x,y,profile,n=12,a=0,*,game_error=None):
  if self.lean:
   R=max(r for _,r in profile);high=self.plain_above is not None and self.org[2]+profile[0][0]>self.plain_above
   if R<=.024 and profile[-1][0]-profile[0][0]<.07:
    # A nail head: five sides and a flat top. Its foot is in the wood.
    ring=lambda q,z:[(x+q*cos(i*tau/5+a),y+q*sin(i*tau/5+a),z) for i in range(5)];top=ring(max(profile[-1][1],.6*R),profile[-1][0])
    self.loft(m,[ring(R,profile[0][0]),top],cap=False,wrap=False);return self.face(m,top)
   profile=lean_profile(profile,max(.002,R*(.15 if high else .06)));n=7 if high else min(lean_sides(R),max(n,9))
   if n<9:
    from polish import rolled_normals
    rings=[[(x+r*cos(i*tau/n+a),y+r*sin(i*tau/n+a),z) for i in range(n)] for z,r in profile];rolled_normals(self,m,rings);return self.loft(m,rings)
  elif self.lod:n=max(5,n//2)
  else:
   from polish import circle, turned
   if self.profile=='game' and m in ('patina','freestone','ivory','basalt','ashlar','oldstone','worn','wet','splash','damp'):
    from game_stock import stone_turn
    return stone_turn(self,m,x,y,profile,a)
   if self.profile=='game' and m in ('iron','bronze') and max(r for _,r in profile)<=.022 and profile[-1][0]-profile[0][0]<.07:
    # A nail head. Five sides and a flat top are all that shows.
    from polish import nail
    return nail(self,m,x,y,profile[0][0],profile[-1][0],max(r for _,r in profile),profile[-1][1],a)
   if self.profile=='game' and m=='iron':
    from polish import spike_profile
    stock=spike_profile(profile)
    if stock is not None:
     from polish import peened_spike
     return peened_spike(self,x,y,stock,n,a)
   if self.profile=='game' and game_error is not None:
    if m not in ('iron','bronze'):raise ValueError('Expected forged stock')
    n=turn_sides(profile,game_error)
   else:n=circle(max(r for _,r in profile),n,m)
   if m in WOOD:
    from worked import finial
    return finial(self,m,x,y,profile,n,a)
   return turned(self,m,x,y,profile,n,a)
  self.loft(m,[[(x+r*cos(i*tau/n+a),y+r*sin(i*tau/n+a),z) for i in range(n)] for z,r in profile])
 @staticmethod
 def _beam_frame(a,b):
  p=np.array(a);v=np.array(b)-p;h=np.linalg.norm(v)
  if h<.0001:return
  z=v/h;x=unit(np.cross([0,1,0] if abs(z[1])<.95 else [1,0,0],z))
  return p,h,np.stack([x,np.cross(z,x),z],1)
 def hit_beam(self,a,b,w,d=None):
  """Box collision on the same axes as beam(), with no surface or RNG draws."""
  basis=self._beam_frame(a,b)
  if basis is None or min(w,d or w)<1e-5:return
  p,h,axes=basis
  with self.at(*p,axes=axes):
   self.hit(0,0,h/2,w,d or w,h)
 def beam(self,m,a,b,w,d=None,bevel=0,hit=False,rounds=0,*,exposed=False):
  basis=self._beam_frame(a,b)
  if basis is None:return
  p,h,axes=basis
  with self.at(*p,axes=axes):
   if rounds:self.turn(m,0,0,[(0,w/2),(h,w/2)],rounds)
   else:self.box(m,0,0,h/2,w,d or w,h,bevel,hit,exposed=exposed)
 def bedding(self,m,y,clear,head,base=0,height=3.4,seat=.092,*,flush_ends=False):
  # A recessed continuous bed behind the seam between the returned jambs
  # and the infill. Keep collision, stop, reveal and clear opening intact.
  if min(clear,seat,head-base,height-head)<=0 or base<0:raise ValueError('invalid wall opening')
  for a,b in ((head,height),(0,base)):
   if b-a<.016:continue
   w=clear/2+seat
   lo,hi=a+.003,b-.003
   if flush_ends:
    # Close only the outside course joints. Keep the reveal clear.
    lo=0. if a==0 else lo
    hi=height if b==height else hi
    end=self.org+self.R@[0,y,lo if a==0 else hi]
    vars(self).setdefault('_bed_ends',[]).append((m,end,self.R.copy(),w))
   q=[(-w,y,lo),(w,y,lo),(w,y,hi),(-w,y,hi)]
   self.sheet(m,q,register=False)
 def slab(self,m,outline,y,d):
  # outline CCW in X,Z
  self.loft(m,[[(x,y+d/2,z) for x,z in outline],[(x,y-d/2,z) for x,z in outline]])
 def arch(self,m,x,y,z,r,t,d,n=13,rise=None,key=True):
  rise=rise or r
  if self.lean:
   # One ring of stones, each its own colour: front, back, soffit and top. The joints between them are drawn by that change.
   n=(5 if r<.3 else 7) if self.plain_above is not None and self.org[2]+z>self.plain_above else max(9 if m in WOOD else 7,min(n,11 if r<.9 else min(16,ceil(pi*r/.42))));h=d/2;key=key and m not in WOOD          # a bent timber has no keystone
   for i in range(n):
    a,b=i*pi/n,(i+1)*pi/n;v=t*(1.28 if i==n//2 and key else 1);k=0*self.r.random() if d>.1 else 0;s=(self.r.random(),self.r.random())
    p=lambda q,u,y_:(x+(r+q)*cos(u),y_,z+(rise+q)*sin(u));f_,g=y-h-k,y+h+k;run=r*(b-a)
    self.face(m,[p(0,b,f_),p(0,a,f_),p(v,a,f_),p(v,b,f_)],s);self.face(m,[p(0,a,g),p(0,b,g),p(v,b,g),p(v,a,g)],s)
    self.face(m,[p(0,a,f_),p(0,b,f_),p(0,b,g),p(0,a,g)],s,[(0,0),(run,0),(run,d),(0,d)]);self.face(m,[p(v,b,f_),p(v,a,f_),p(v,a,g),p(v,b,g)],s,[(run,0),(0,0),(0,d),(run,d)])
    if i and r>.5 and m not in WOOD and m not in ('iron','bronze'):
     # The mortar joint, drawn on the front in the stained stone.
     w=.0065/(r+t);line=lambda q,e_:self.face('splash',[(x+(r+e)*cos(a+o),q,z+(rise+e)*sin(a+o)) for e,o in ((.004,w),(.004,-w),(t-.004,-w),(t-.004,w))][::e_],s);line(y-h-.0075,1)
     if r>1.2:line(y+h+.0075,-1)          # a gate is seen from both its sides
    if i in(0,n-1) or v>t:
     for u,e in ((a,-1),(b,1)):self.face(m,[p(0,u,f_),p(v,u,f_),p(v,u,g),p(0,u,g)][::e],s)
   return
  if self.lod:n=7
  elif (getattr(self,'profile','source')=='game' and m in ('iron','bronze')
        and not key and d<=.1):
   from polish import iron_arch
   return iron_arch(self,m,x,y,z,r,t,d,rise)
  elif m in WOOD:
   from worked import arc
   return arc(self,m,x,y,z,r,t,d,n,rise,key)
  for i in range(n):
   a=i*pi/n+.0018;b=(i+1)*pi/n-.0018
   v=t*(1.28 if i==n//2 and key else 1)
   pts=[(x+(r+q)*cos(j),z+(rise+q)*sin(j)) for j,q in [(a,0),(a,v),(b,v),(b,0)]]
   depth=d+(self.r.uniform(-.022,.022) if d>.1 else 0)
   if self.lod or self.plain_above is not None and self.profile=='game' and self.org[2]+z>self.plain_above:self.slab(m,pts,y,depth)
   else:
    from polish import voussoir
    voussoir(self,m,x,y,z,r,v,depth,a,b,rise)
 def unseen(self,out):
  """Drop each triangle that lies wholly inside one of the piece's own solid blocks: the back of a sill, the root of a corbel."""
  c,R,half=map(np.array,zip(*self.stock));kept={}
  for m,v in out.items():
   p=v.reshape(-1,3,8)[:,:,:3].astype(float);low,high=p.min(1),p.max(1);gone=np.zeros(len(p),bool)
   for o,r,h in zip(c,R,half):
    if (h<=0).any():continue
    reach=abs(r)@h;near=np.flatnonzero(~gone&(low>o-reach).all(1)&(high<o+reach).all(1))
    if len(near):gone[near]=(abs((p[near]-o)@r)<h).all((1,2))
   v=v.reshape(-1,3,8)[~gone].reshape(-1,8)
   if len(v):kept[m]=v
  return kept
 def pack(self,meta,*,detail="site",seal=False):
  out=self.raw.copy()
  tiles=defaultdict(list)
  pavers=getattr(self,'paver_faces',None)
  for mat,faces in self.faces.items():
   groups=defaultdict(list)
   for p,q,s in faces:
    kind=1+int(id(p) in self.paver_crowns) if pavers and id(p) in pavers else 0
    groups[len(p),kind].append((p,q,s))
   parts=[]
   for (size,kind),rows in groups.items():
    p,q,sh=map(np.array,zip(*rows))
    tri=np.array([[0,i-1,i] for i in range(2,size)])
    p=p[:,tri].reshape(-1,3,3);q=q[:,tri].reshape(-1,3,3)
    sh=np.repeat(sh,size-2,axis=0)
    N=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);L=np.linalg.norm(N,axis=1)
    keep=L>1e-9
    p,q,N,L,sh=p[keep],q[keep],N[keep],L[keep],sh[keep]
    N/=L[:,None]
    l=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);l/=np.linalg.norm(l,axis=1)[:,None]
    if hasattr(self,'_sheet_backs'):
     backs=np.fromiter((id(row[0]) in self._sheet_backs for row in rows),bool,count=len(rows))
     if backs.any():l[np.repeat(backs,size-2)[keep]]*=-1
    a=np.zeros_like(l);a[:,2]=1
    a[abs(l[:,2])>.94]=[0,1,0]
    U=np.cross(a,l);U/=np.linalg.norm(U,axis=1)[:,None]
    V=np.cross(l,U)
    uv=q@np.stack([U,V],axis=2)/meta[substrate(mat)][0]+sh[:,None,:]
    if self.key.startswith("Lane") and mat in ("wash","setts"):uv=q[:,:,:2]/meta[mat][0]
    if mat in ("brocade","signpaint","leafcards","ricecards"):uv=q[:,:,:2]
    block=np.concatenate((p,np.repeat(N[:,None,:],3,axis=1),uv),2).reshape(-1,8)
    if kind:tiles[mat].append((kind==2,block.astype('<f4')))
    else:parts.append(block)
   if parts:out[mat]=np.concatenate(parts).astype('<f4')
  from relief import form
  form(self.key,self.lod,out,detail,meta=meta,origin=getattr(self,'surface_origin',None),seal=seal,profile=self.profile,guides=getattr(self,"normal_guides",()),bed_ends=getattr(self,"_bed_ends",()))
  if tiles:
   from pavers import finish_tiles
   finish_tiles(self,tiles,meta)
   for mat,pairs in tiles.items():
    out[mat]=np.concatenate(([out[mat]] if mat in out else [])+[v for _,v in pairs])
  # Reduce only complete triangles buried inside independent closed stock.
  # Doors, scenery and moving objects stay separate at every scale.
  self.reduction={}
  if not self.lod and self.key not in ('Land','Water','Datum') and detail!='master' and os.getenv('KEEP_BURIED','0')!='1':
   from solids import exterior
   out=exterior(out,audit=self.reduction)
   if self.stock:out=self.unseen(out)
  if not self.lod and hasattr(self,"losses"):
   from weathering import apply
   out=apply(out,*self.losses)
  if not self.lod and hasattr(self,"dressed"):
   from weathering import soften
   soften(out,self.dressed)
  if hasattr(self,'shears'):
   from fracture import sharpen
   sharpen(out,self.shears)
  if self.profile=='game' and detail!='master':
   import doorsheet,baked
   if baked.has(doorsheet.NAME):out=(doorsheet.join if self.key in doorsheet.PIECES else doorsheet.small)(out,meta)
  return out

def site_plan(name):
 """Resolve a prepared working copy or importable source checkout."""
 root=Path(__file__).resolve().parents[1]
 path=root/'plans'/name
 # A source checkout reads the site folder tools/city.py names, Gideon by default.
 if not path.is_file():path=Path(os.environ.get('CITY_SITE',root.parent/'cities/gideon'))/name
 return json.loads(path.read_text())
