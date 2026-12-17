"""Exposed vertical ashlar and splash stock. Dimensions are metres."""
from functools import lru_cache
from math import floor,ceil,sin,cos
import numpy as np

@lru_cache(None)
def bond(m):
 # Centre lines of the existing, periodically wrapped stone repeats. The
 # PNG origin is at the top of a course. The chart has +V towards the sky.
 if m=='ashlar':
  # surfaces.py draws its stagger and joint jitter after surface_core's
  # isotropic grain fields. Replay the native source seed once per build.
  r=np.random.default_rng(73082)
  draws=sum(n*n for n in (4,9,21,37,81,157,286,580,2048))
  for start in range(0,draws,65536):
   r.standard_normal(min(65536,draws-start),dtype='f')
  offset=r.uniform(-.12,.12,6)+.5*(np.arange(6)%2)
  jog=r.normal(0,.04,(6,3))
  return 2.,((np.arange(3)-offset[:,None]-jog)*2/3)%2
 if m=='splash':
  r=np.random.default_rng(453)
  offset=r.random(12,dtype='f')
  jog=r.uniform(-.125,.125,(12,7))
  return 4.,((np.arange(7)-offset[:,None]-jog)*4/7)%4
 raise ValueError(m)

def shoulders(f,m,points):
 # A narrow bevel must not shade half a block as if it were rounded.
 # Keep part of the actual slope and the ordinary relief on the beds.
 # Use the weld keys before displacement, including inside rotated hosts.
 if not hasattr(f,'course_guides'):
  guides=f.course_guides={}
  def apply(material,before,v):
   if material not in guides:return
   from tooling import identify
   pts,axes=zip(*guides[material])
   xyz=np.concatenate(pts).astype('f')
   normals=np.repeat(np.asarray(axes),list(map(len,pts)),axis=0)
   unique,ids=identify(np.vstack((xyz,before.reshape(-1,3))).astype('f'))
   field=np.zeros_like(unique)
   field[ids[:len(xyz)]]=normals
   goal=field[ids[len(xyz):]]
   use=np.any(goal,axis=1)
   n=.71*goal[use]+.29*v[use,3:6]
   v[use,3:6]=n/np.linalg.norm(n,axis=1,keepdims=True)
  vars(f).setdefault('normal_guides',[]).append(apply)
 f.course_guides.setdefault(m,[]).append((np.asarray(points)@f.R.T+f.org,-f.R[:,1]))

def wall(f,m,left,right,front,base,top,shift,*,wide=False):
 repeat,centres=bond(m)
 ox,oz=np.array(shift)*repeat
 rise=repeat/len(centres)
 # Retain the old outer edges. The surrounding collar dies back into
 # the existing contact face without introducing extra boundary vertices.
 # Tall partitions need a wider return. Long collar triangles otherwise
 # distort the mortar after displacement. Keep mid-height arrises on
 # alternate courses and use the continuous bed for the other heads.
 inset=min(.17,.1*(right-left)) if wide else .061
 end=min(.14,.1*(top-base)) if wide else .039
 a,b=left+inset,right-inset
 c,d=base+end,top-end
 margin=.042
 levels=[c]+[j*rise-oz for j in range(ceil((c+margin+oz)/rise),floor((d-margin+oz)/rise)+1)]+[d]
 rows=[]
 for low,high in zip(levels,levels[1:]):
  course=floor((-(low+high)/2-oz)/rise)%len(centres)
  cuts=[]
  for u in centres[course]-ox:
   cuts.extend(u+i*repeat for i in range(ceil((a+margin-u)/repeat),floor((b-margin-u)/repeat)+1))
  rows.append([a,*sorted(cuts),b])

 def paint(p):
  f.face(m,[(x,front-y,z) for x,z,y in p],shift,uv=[(x,z) for x,z,y in p])
 def strip(edge,p,q):
  # Use both endpoints to avoid dragging a chip across a whole stone.
  i=min(range(len(edge)),key=lambda i:sum((2*t-x-y)**2 for t,x,y in zip(edge[i][:2],p,q)))
  for j,(v,w) in enumerate(zip(edge,edge[1:])):paint([v,w,p if j<i else q])
  paint([edge[i],q,p])
 def bed(x,z):
  h=0. if x in (a,b) or z in (c,d) else -.0046+.00098*sin(x*29-z*41)
  return x,z,h
 marks=[]
 for i,(low,high) in enumerate(zip(levels,levels[1:])):
  for l,r in zip(rows[i],rows[i][1:]):
   # Keep a common bed through staggered head joints. Insert the offset
   # head of the neighbouring course on both sides of each shared edge.
   x=(l+r)/2;z=(low+high)/2
   def cheek(X,Z):
    offset=.0004+.0012*sin(17*x+9*z)+.0007*cos(29*x-11*z)
    crown=offset+.00087*sin(X*39-Z*61)+.00052*cos(X*76+Z*54)
    cut=(.018 if wide else .0155)+.0013*sin(X*33+Z*47)
    return (X+(cut if X==l else -cut),
            Z+(cut if Z==low else -cut),
            crown)
   # An inset of zero duplicates vertices at the collar. Keep a distinct
   # support row there so the remaining edge is attached to both sides.
   corners=[(l,low),(r,low),(r,high),(l,high)]
   inset=[cheek(X,Z) for X,Z in corners]
   marks.extend(inset)
   pivot=(x,z,.0026+.0013*sin(x*31.-z*16))
   for j,(X,Z) in enumerate(corners):
    k=(j+1)%4;U,V=corners[k]
    edge=[bed(X,Z)]
    rounded=False
    if Z==V:
     near=i+(-1 if j==0 else 1)
     if 0<=near<len(rows):
      knots=[t for t in rows[near] if l<t<r]
      if l==a and (knots or [r])[0]-l>.045:knots.insert(0,l+.024)
      if r==b and r-(knots or [l])[-1]>.045:knots.append(r-.024)
      edge.extend(bed(t,Z) for t in knots[::1 if j==0 else -1])
    elif a<X<b:
     knots=[]
     taper=min(.44*(high-low),margin+.002)
     if low==c:knots.append(bed(X,low+taper))
     if high-low>.17 and (not wide or i%2):
      rounded=True
      knots.append(bed(X,z))
     if high==d:knots.append(bed(X,high-taper))
     edge.extend(knots[::1 if j==1 else -1])
    edge.append(bed(U,V))
    p,q=inset[j],inset[k]
    if rounded:
     # Let the exposed return wander between arrises. Colour registration
     # stays on the common centreline and the shoulders take the wear.
     relief=.011+.0018*sin(X*64+z*34)
     mid=(X+(relief if X==l else -relief),z,.00054+.0011*sin(X*81-z*54))
     marks.append(mid)
     split=next(i for i,v in enumerate(edge) if v[1]==z)
     strip(edge[:split+1],p,mid)
     strip(edge[split:],mid,q)
     paint([p,mid,pivot]);paint([mid,q,pivot])
    else:
     strip(edge,p,q)
     paint([p,q,pivot])
 outer=[(left,base,0),(right,base,0),(right,top,0),(left,top,0)]
 sides=[[(x,c,0) for x in rows[0]],[(b,z,0) for z in levels],
        [(x,d,0) for x in rows[-1][::-1]],[(a,z,0) for z in levels[::-1]]]
 for j,side in enumerate(sides):
  p=outer[j];q=outer[(j+1)%4]
  strip(side[::-1],q,p)
 shoulders(f,m,[(x,front-y,z) for x,z,y in marks])
