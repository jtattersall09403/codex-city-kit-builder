"""Dressed stones along the outer edge of a raised footway, wherever the ground beside it lies lower. Metres.

lanes.install closes a footway's outer edge with a bare dark skirt, which is right behind a wall. Where a yard
or a passage lies open beside it that skirt is seen. install() finds those edges from the finished lanes and
yards, and lays a course of stones on them. Call it once every Lane and Yard is placed.
"""
import math,random
import numpy as np
import shapely as sh
from collections import defaultdict
from fabric import Fabric
WIDE=.19;PROUD=.009
def _faces(lib,key,o):
 f=Fabric(key,1);lib[key](f)
 for m,rows in f.faces.items():
  for p,*_ in rows:
   p=np.asarray(p,float)[:,:3]+o
   for i in range(1,len(p)-1):yield m,p[[0,i,i+1]]
 # Yards keep their paving as finished vertices, not as faces: without these a footway beside a yard seems to have nothing beside it.
 for m,v in f.raw.items():
  for t in np.asarray(v,float)[:,:3].reshape(-1,3,3):yield m,t+o
def survey(lib,rows,*,least=.045,most=.65,ends=()):
 """[(p, q, outward normal, depth)] for each edge that drops to open ground. ends: road ends that have no kerb."""
 ground=[];skirt=[];kerb=[]
 for r in rows:
  got=defaultdict(list)
  for m,t in _faces(lib,r[0],np.array(r[1:4],float)):got[m].append(t)
  for m,t in got.items():
   t=np.array(t);n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);s=np.linalg.norm(n,axis=1);n/=s[:,None]+1e-12;ok=s>1e-7
   # Kerb stones are pale, one in nine of them basalt.
   if m in ('patina','basalt') and r[0].startswith('Lane'):kerb+=list(t[ok&(n[:,2]>.7)])
   if m=='patina':continue
   if m=='basalt':k=ok&(abs(n[:,2])<.02);skirt+=zip(t[k],n[k])
   else:ground+=[(v,m=='setts' and r[0].startswith('Lane')) for v in t[ok&(n[:,2]>.7)]]
 T=np.array([t for t,_ in ground]);tree=sh.STRtree(sh.polygons(T[:,:,:2]))
 K=np.array(kerb).reshape(-1,3,3);stones=sh.STRtree(sh.polygons(K[:,:,:2]));high=K[:,:,2].max(1)
 def bare(p,q,out,least=.05):
  # A kerb can stop part way along an edge: the lengths of it, as fractions, with no kerb stone on them.
  n=max(2,math.ceil(math.dist(p[:2],q[:2])/.015));free=[]
  for i in range(n):
   v=p+(q-p)*(i+.5)/n;across=sh.LineString([v[:2]-out*.1,v[:2]+out*.1]);free.append(not any(-.045<high[j]-v[2]<.25 for j in stones.query(across,'intersects')))
  runs=[];i=0
  while i<n:
   j=i
   while j<n and free[j]:j+=1
   if j>i and (j-i)/n*math.dist(p[:2],q[:2])>=least:runs.append((i/n,j/n))
   i=j+1
  return runs
 def level(x,y,z):
  best=None
  for i in tree.query(sh.Point(x,y)):
   a,b,c=ground[i][0];d=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
   if abs(d)<1e-9:continue
   u=((b[1]-c[1])*(x-c[0])+(c[0]-b[0])*(y-c[1]))/d;v=((c[1]-a[1])*(x-c[0])+(a[0]-c[0])*(y-c[1]))/d;h=u*a[2]+v*b[2]+(1-u-v)*c[2]
   if min(u,v,1-u-v)<-1e-6:continue
   if h<z+.6 and (best is None or h>best[0]):best=(h,ground[i][1])
  return best
 edges={}
 # A panel comes as two halves, cut either way. Its top corner at each end is the higher point the halves have there.
 ends_=lambda t:sorted({tuple(np.round(p[:2],2)+0.) for p in t})
 half=lambda t,n:(*ends_(t),*(np.round(n[:2],1)+0.));panel=defaultdict(list)
 for t,n in skirt:panel[half(t,n)].extend(t)
 for t,n in skirt:
  # Half of a skirt panel: one upright side of its full height, and the panel's top or its foot. Falling streets have leaning tops.
  up=[k for k in range(3) if np.hypot(*(t[k]-t[(k+1)%3])[:2])<.004 and abs(abs(t[k,2]-t[(k+1)%3,2])-.377)<.03]
  if not up:continue
  a,b,v=t[up[0]],t[(up[0]+1)%3],t[(up[0]+2)%3];head,foot=(a,b) if a[2]>b[2] else (b,a)
  there=[w for w in panel[half(t,n)] if np.hypot(*(w-v)[:2])<.012];low,high_=min(w[2] for w in there),max(w[2] for w in there)
  if high_-low>.3:v=np.array([v[0],v[1],high_])
  elif abs(v[2]-head[2])>=abs(v[2]-foot[2]):continue
  if np.hypot(*(v-head)[:2])<.02:continue
  p,q=head,v;key=tuple(sorted((tuple(np.round(p,2)),tuple(np.round(q,2)))))
  if key in edges:continue
  m=(p+q)/2;sides=[level(*(m[:2]+n[:2]*o),m[2]) for o in (.07,-.07)]
  if None in sides:continue
  low=0 if sides[0][0]<sides[1][0] else 1;drop=m[2]-sides[low][0]
  # A carriageway beside it has its own kerb, but for the ends that go without.
  if not least<drop<most or abs(sides[1-low][0]-m[2])>.04 or sides[1-low][1]:continue
  out=n[:2]*(1 if low==0 else -1);out/=np.linalg.norm(out)
  if (q-p)[0]*out[1]-(q-p)[1]*out[0]>0:p,q=q,p
  # Only now that p and q are in order: the lengths are measured from p.
  runs=[(0.,1.)]
  if sides[low][1] and not any(math.dist(m[:2],e)<1.75 for e in ends):runs=bare(p,q,out)
  edges[key]=[(p+(q-p)*a,p+(q-p)*b,out,drop) for a,b in runs]
 return [e for v in edges.values() for e in v]
def install(lib,put,rows,*,chunk=24,section='Street surfaces',**kw):
 """One piece FootEdge<cell> a ground cell, never for a cell without such an edge. Returns metres laid."""
 # A sliver under 3 cm takes no stone, and a cell with nothing else must not get an empty piece.
 found=[e for e in survey(lib,rows,**kw) if np.linalg.norm(e[1]-e[0])>=.03];at=defaultdict(list)
 for i,(p,q,n,_) in enumerate(found):
  for v in (p,q):at[tuple(np.round(v[:2],1))].append(i)
 def back(v,i):
  # Neighbours share one mitre, so the course turns a corner without a gap or an overlap.
  n=found[i][2]
  for j in at[tuple(np.round(v[:2],1))]:
   w=found[j][2];c=1+n@w
   if j!=i and c>.5:return (n+w)/c
  return n
 bins=defaultdict(list)
 for i,(p,q,n,drop) in enumerate(found):bins[tuple(np.floor((p+q)[:2]/2/chunk).astype(int))].append((p,q,back(p,i),back(q,i),n,drop))
 for (i,j),course in sorted(bins.items()):
  o=np.array([(i+.5)*chunk,(j+.5)*chunk,0]);name='FootEdge'+('W' if i<0 else 'E')+str(abs(i))+('S' if j<0 else 'N')+str(abs(j))
  def build(f,o=o,course=course):
   for p,q,a,b,n,drop in course:
    r=random.Random(repr(np.round(p,2).tolist()));L=np.linalg.norm(q-p)
    u=(q-p)/L;gap=min(.004,L*.1);p=p+u*gap-o;q=q-u*gap-o;lift=PROUD+r.uniform(-.003,.004);c=r.uniform(.014,.026)
    ring=[]
    for v,m in ((p,a),(q,b)):
     m=np.r_[m,0];up=np.array([0,0,1.]);s=v+m*.03
     ring.append([v-m*(WIDE-.03)+up*lift,s-m*c+up*lift,s-up*(c-lift),s+m*.004-up*(drop+.05)])
    A,B=ring
    for k in range(3):f.face('patina',[A[k],A[k+1],B[k+1],B[k]])
    for e in (A[::-1],B):f.face('patina',e)
  lib[name]=build;put(name,*o,0,section)
 return sum(np.linalg.norm(q-p) for p,q,*_ in found)
