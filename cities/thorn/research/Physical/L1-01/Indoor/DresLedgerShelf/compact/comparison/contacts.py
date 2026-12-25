"""Test direct intersections along face normal of apparently inset metal and glass."""
from pathlib import Path
import sys,json,numpy as np
root=Path(sys.argv[1]);model=json.loads((root/'city.json').read_text());k=next(iter(model['pieces']))
def materials(level):
 raw=np.fromfile(root/f'city{level}.bin',dtype=np.float32)
 return {mat:raw[start//4:start//4+count*8].reshape(-1,3,8)[:,:,:3].astype(float) for mat,start,count in model['pieces'][k][level]}
def ys(T,x,z):
 A=T[:,0][:,[0,2]];B=T[:,1][:,[0,2]]-A;C=T[:,2][:,[0,2]]-A
 P=np.array([x,z])-A
 det=B[:,0]*C[:,1]-B[:,1]*C[:,0];valid=np.abs(det)>1e-10
 U=np.divide(P[:,0]*C[:,1]-P[:,1]*C[:,0],det,out=np.zeros_like(det),where=valid)
 V=np.divide(B[:,0]*P[:,1]-B[:,1]*P[:,0],det,out=np.zeros_like(det),where=valid)
 I=valid&(U>=-1e-6)&(V>=-1e-6)&(U+V<=1.000001)
 return sorted(set(np.round(T[I,0,1]+U[I]*(T[I,1,1]-T[I,0,1])+V[I]*(T[I,2,1]-T[I,0,1]),7)))
def check(m,label,points,front,receiver,band):
 out=[]
 for x,z in points:
  a=[v for v in ys(m[front],x,z) if band[0]<v<band[1]]
  b=[v for v in ys(m[receiver],x,z) if v>band[0]-.010]
  if len(a)<2 or not b: out.append((float(x),float(z),None));continue
  # receiver may have coincident decorative plate; nearest relevant surface.
  out.append((float(x),float(z),float(min(b)-max(a))))
 vals=[p[2] for p in out if p[2] is not None]
 return dict(label=label,points=len(out),measured=len(vals),missing=[p[:2] for p in out if p[2] is None],maxGap=max(vals,default=None),minGap=min(vals,default=None),positiveGaps=[p for p in out if p[2] is not None and p[2]>.0001])
def horizontal(span,z,scale):
 nodes=[(-span/2,0),(-.21,0),(-.21,.009),(-.10,.009),(-.10,.019),(-.038,.019)]
 nodes += [(-x,h) for x,h in nodes[::-1]]
 return [(a[0]+(b[0]-a[0])*t,z+(a[1]+(b[1]-a[1])*t)*scale) for a,b in zip(nodes,nodes[1:]) if a!=b for t in (.23,.5,.77)]
w=1.08;out={}
for lod in ('0','1'):
 m=materials(lod)
 r=[check(m,'base metal to stone',horizontal(w-.39,.109,2.4),'bronze','patina',(-.208,-.186)),check(m,'crown metal to head',horizontal(w-.17,1.916,2),'bronze','cedar',(-.25,-.226))]
 r += [check(m,f'board-{z} metal to rail',horizontal((w-.51)*.8,z-.054,1),'bronze','cedar',(-.243,-.22)) for z in (.34,.86,1.40)]
 out[lod]=r
print(json.dumps(out,indent=2))
