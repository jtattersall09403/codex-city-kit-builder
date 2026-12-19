"""Joins between exposed house bays. No doors, flooring, or load records."""
import math, hashlib, numpy as np, shapely as sh
from fabric import frame,unit
from functools import partial

def section(homes,addr):
 name,side,bay,*w=addr
 h=homes[name]
 n,d=h['bays']
 if w and (len(w)!=2 or not -1.51<=w[0]<=-1.12 or not 1.12<=w[1]<=1.51):raise ValueError("Bearing outside bay")
 if side not in range(4) or bay not in range((d if side%2 else n)):raise ValueError(addr)
 width,deep=(d,n) if side%2 else (n,d)
 t=(bay-(width-1)*.5)*3.2
 return np.array(h['centre'][:2])+np.array([[t+s,-deep*1.6] for s in (w or [-1.35,1.35])])@frame(h['yaw']+side*math.pi/2)[:2,:2].T

def layout(homes,spec):
 h={v['name']:v for v in homes}
 p=section(h,spec['origin']);q=section(h,spec['target'])[::-1]
 seq=np.array([p,*spec.get('via',[]),q])
 prof=spec['profile']
 if prof=='arch':seq=seq[:,:1]
 return seq,prof

def bridge(A,seq,profile='tile',registry=None):
 if registry is None:
  import returns
  registry=returns.variants
 s=np.array(seq,float)
 if profile not in ('fall','arch','tile') or s.ndim!=3 or s.shape[1:]!=((1,2) if profile=='arch' else (2,2)) or len(s)<2 or not np.isfinite(s).all():raise ValueError('Invalid sections')
 if profile!='tile' and len(s)>2:raise ValueError('Only tiled walks have intermediate piers')
 if profile!='arch':
  pg=sh.Polygon(np.vstack((s[:,0],s[::-1,1])))
  if not pg.is_valid:raise ValueError('Self crossing')
  for q,r in zip(s,s[1:]):
   cut=sh.Polygon([q[0],r[0],r[1],q[1]])
   if not cut.exterior.is_ccw or not cut.equals(cut.convex_hull):raise ValueError('Reversed or concave')
  if np.any(abs(np.linalg.norm(s[:,1]-s[:,0],axis=1)-2.7)>.25):raise ValueError('check bay widths')
 spans=np.linalg.norm(np.diff(s,axis=0),axis=2)
 if not np.all((spans>2.31)&(spans<6.2)):raise ValueError('check spans')
 key='Tie'+profile.title()+hashlib.sha256((s.round(6)+0.).tobytes()).hexdigest()[:10]
 registry[key]=partial(make,seq=s,profile=profile)
 A(key)
 return key

def install(lib,at,homes,specs):
 result=[]
 for spec in specs:
  s,profile=layout(homes,spec)
  x,y=s[0,0];dx,dy=s[-1,0]-s[0,0];a=math.atan2(dy,dx)
  key=bridge(at(x,y,a,spec['name'],2.6),(s-[x,y])@frame(a)[:2,:2],profile,registry=lib)
  result.append((key,x,y,a))
 return result

def lerp(p,q,t):return (1-t)*p+t*q
def stone(f,p,q,base,crest,thick,w):
 # True voussoirs spring from bonded hanging corbels, leaving the full alley below.
 L=np.linalg.norm(q-p)
 with f.at(*p,0,math.atan2(*(q-p)[::-1])):
  for x in (0,L):
   sign=1 if not x else -1
   for i,(z,l,d) in enumerate([(-.158,.35,.132),(-.045,.51,.099)]):
    f.box('freestone',x+sign*(l*.5-.173),0,base+z,l,w+.038,d,.01)
   f.socket('springer',x,0,base)
  f.arch('freestone',L/2,0,base,L/2-.309,thick,w,max(11,2*round(L*1.69)+1),rise=crest-base-thick,key=False)
  if crest>base+thick+.155:
   # Shallow spandrel infill under the drip line.
   radius=L/2-.31+thick
   for i in range(16):
    x1=L/2-radius*math.cos(math.pi*i/16);x2=L/2-radius*math.cos(math.pi*(i+1)/16)
    h1=base+(crest-base)*math.sin(math.pi*i/16)-.024;h2=base+(crest-base)*math.sin(math.pi*(i+1)/16)-.024
    f.slab('brick',[(x1,h1),(x2,h2),(x2,crest+.04),(x1,crest+.04)],0,w-.061)
  f.box('freestone',L*.5,0,crest+.034,L+.122,w+.049,.113,.013,True,drip=True)

GUTTER=.23;PIPE=.25
def gutter(f,u,v,z):
 # Lead box gutter against the lower host. A downpipe beyond each side arch stands
 # clear of the host plinth and turns out at a shoe, so nothing ponds against the
 # wall or drips onto the covered way.
 row=np.asarray(v,float);across=row[1]-row[0];reach=.34/np.linalg.norm(across)
 away=unit(np.array([-across[1],across[0]]))
 if away@(np.asarray(u,float).mean(0)-row.mean(0))<0:away=-away
 def G(y,back,h):return np.r_[lerp(row[0],row[1],y)+away*back,z+h]
 for back,h,w,d in ((GUTTER/2,-.166,GUTTER,.03),(.015,-.03,.03,.3),(GUTTER-.015,-.1,.03,.16)):
  f.beam('patina',G(-reach,back,h),G(1+reach,back,h),w,d,.004)
 for y in (-reach,1+reach):
  f.beam('patina',G(y,GUTTER/2,-.17),G(y,PIPE,-.34),.09,rounds=8)
  f.beam('patina',G(y,PIPE,-.3),G(y,PIPE,.44-z),.09,rounds=8)
  f.beam('patina',G(y,PIPE,.5-z),G(y,PIPE+.2,.2-z),.09,rounds=8)
  for h in (.9-z,-.62):f.box('iron',*G(y,PIPE-.05,h),.13,.2,.035,.004)
  # The shoe mouth: outfalls.drain seats a drain under it, review/outfall_check.py audits a built site.
  f.socket('outfall',*G(y,PIPE+.2,.2-z))
def make(f,seq,profile):
 from roofing import cover_between
 if profile=='arch':
  stone(f,seq[0,0],seq[1,0],2.625,2.983,.185,.329)
  return
 fall=profile=='fall'
 for row in seq[1:-1]:
  a=math.atan2(*(row[1]-row[0])[::-1])
  for p in row:
   with f.at(*p,0,a):
    f.hit(0,0,1.056,.47,.47,3.164)
    f.box('freestone',0,0,-.107,.472,.472,.619,.022)
    f.turn('freestone',0,0,[(.145,.211),(.21,.228),(.256,.226),(.291,.171),(.349,.153),(2.175,.132),(2.22,.165),(2.287,.167),(2.391,.213)],14)
    f.box('freestone',0,0,2.432,.423,.423,.112,.008)
 for j,(u,v) in enumerate(zip(seq,seq[1:])):
  Z=lambda t:lerp(3.671,2.964,t) if fall else 3.456
  for p,q in zip(u,v):
   stone(f,p,q,2.496,2.835 if fall else 3.149,.162 if fall else .189,.292)
   if fall:
    with f.at(*p,0,math.atan2(*(q-p)[::-1])):
     l=np.linalg.norm(q-p)
     f.slab('brick',[(0,2.898),(l,2.898),(l,2.968),(0,3.66)],0,.186)
   else:
    f.beam('oak',np.r_[p,3.285],np.r_[q,3.285],.155,.203,.012)
  # Interpolate corresponding stations. Crossfall uses raised laps at each joint.
  if fall: halves=[(-.049,1.049)]
  else:halves=[(-.067,.5),(1.067,.5)]
  for l,r in halves:
   def P(t,y):
    row=lerp(u,v,t)
    return np.r_[lerp(row[0],row[1],lerp(l,r,y)),Z(t)+(0 if fall else .684*y)]
   t0=-.019 if j==0 else 0;t1=1.019 if j==len(seq)-2 else 1
   # A falling sheet stops at its box gutter. Only the lead upstand reaches the lower wall.
   if fall:t1=1-GUTTER/max(np.linalg.norm(v[i]-u[i]) for i in range(2))
   n=round(max(np.linalg.norm(v[i]-u[i]) for i in range(2))/.345)
   nz=1 if f.lod else n
   for k in range(nz):
    t=lerp(t0,t1,k/nz);e=lerp(t0,t1,(k+1)/nz)
    top=np.array([P(t,0),P(e,0),P(e,1),P(t,1)])
    if l>r:top=top[::-1]
    f.loft('patina' if fall else 'clay' if f.lod else 'fired',[top-[0,0,.096],top])
   if not f.lod:
    if fall:
     for y in np.linspace(0,1,9):
      f.beam('patina',P(t0,y),P(t1,y),.042,rounds=7)
    else:
     for t in np.linspace(t0+.013,t1-.013,n+1):
      for k in range(4):
       p=P(t,k/4-.024);q=P(t,(k+1)/4+.01)
       cover_between(f,p,q,.086,'fired' if f.r.random()>.24 else 'smoked',starter=k==0,run=k*.4)
   for t in np.linspace(t0+.018,t1-.018,1+max(3,n//2)):
    f.beam('oak',P(t,0)-[0,0,.121],P(t,1)-[0,0,.121],.103,.119,.007)
   f.beam('oak',P(t0,0)-[0,0,.072],P(t1,0)-[0,0,.072],.131,.175,.009)
   if not fall and l<r:f.beam('clay' if f.lod else 'fired',P(t0,1),P(t1,1),.218,rounds=12)
   if j==0 or j==len(seq)-2:
    for t in ([0] if j==0 else [])+([1] if j==len(seq)-2 else []):
     if fall and t:gutter(f,u,v,Z(1))
     else:f.beam('patina',P(t,0),P(t,1),.204,.24,.007)
     f.socket('bearing',*P(t,0))
  # Continuous high proxy across the canopy, split to fit the opposing skew.
  for k in range(8):
   p,q=[lerp(*row,(k+.5)/8) for row in [u,v]]
   with f.at(*((p+q)*.5),0,math.atan2(*(q-p)[::-1])):
    f.hit(0,0,2.858 if fall else 3.614,np.linalg.norm(p-q),.35,.186 if fall else .647)
