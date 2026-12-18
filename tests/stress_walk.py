"""Run python -B tests/stress_walk.py result.json to audit cut paths in 224 layouts."""
import math,sys,hashlib,random
from pathlib import Path as P
for d in ("kits/core","kits/blackwood","kits/materials","cities/gideon"):
 sys.path.insert(0,str(P(__file__).resolve().parents[1]/d))
import twyllbek as t
import numpy as np,json,shapely as sh
from fabric import Fabric
from shapely.affinity import affine_transform
plan={'well': [0, 0, 1.58, 4.71, 16], 'stoop': [-14, 0, 0.63, 4.19, 3.2], 'paths': [[2.8, [[-13, 0], [0, 0]]], [2.4, [[0, -14], [0, 0], [0, 14]]]], 'arches': [['Crown', 0, -8.52, 0], ['Scar', -7.6, 0, -1.5707963267948966]], 'walls': [[[-12, -11], [-12, -6], [2]], [[12, -5], [12, 5], [3, 2]]], 'shutters': [[8.1, -7.5, 0]], 'springers': [[-8.08, -8.1, 0, 4], [8.08, 7.49, 0, 6], [-10.55, 9.42, 0, 8]], 'returns': [[5.22, -2.13, 5.22, 3.24, 0.531, 4]]}
def ref(spec):
 x,y,i,r,n=spec['well']
 paths=spec['paths']
 run=sh.union_all([sh.LineString(pts).buffer(w*.5,cap_style='flat',join_style='bevel')for w,pts in paths])-sh.Point(x,y).buffer(r-.014,quad_segs=15)
 sx,sy,h,l,w=spec['stoop']
 return run-sh.box(sx-1,sy-w*.5-.03,sx+l,sy+w*.5+.03)
def poly(row):
 x,y,z,w,d,h,*r=row
 return affine_transform(sh.box(-w/2,-d/2,w/2,d/2),[r[0],r[1],r[3],r[4],x,y])

def gen(i):
 rng=random.Random(4199165+i)
 radius=rng.uniform(4.4,8);w=rng.uniform(1.34,4.7);u=rng.uniform(1.34,4.7);length=rng.uniform(11,21)
 base=rng.uniform(-math.pi,math.pi)
 eps=[0,1e-8,-1e-8,.0001,-.0001,.012,-.012][i//8%7]
 s=plan.copy()
 s['well']=[0,0,1.5,radius,20]
 s['stoop']=[-length-2,0,.63,4.19,3.2]
 p=[[2.4,[[-length-1,0],[0,0]]]]
 def angled(pts,a=base):
  c,y=math.cos(a),math.sin(a)
  return [[float(x*c-v*y),float(x*y+v*c)]for x,v in pts]
 j=i%8
 if j==0: # outside tangent to well, dogleg, adjacent return
  h=radius-.014+w*.5+eps
  p.append([w,angled([(-length,h),(length*.5,h),(length*.5,0),(length*.88,1)])])
 elif j==1: # parallel fringes touch
  h=(w+u)/2+eps
  p.extend([[w,angled([(0,0),(length,0),(length,4)])],[u,angled([(2,h),(length-.7,h),(length-1,8)])]])
 elif j==2: # acute backtracking
  p.append([u,angled([(0,0),(length,1),(length/2,.4+eps),(1,length*.85)])])
 elif j==3: # multiple crossings and shared angled origins
  p.extend([[w,angled([(-length,0),(length,0),(length-1,4)])],[u,angled([(-7,8),(5,0),(length,-8)])],[1.34,angled([(5,0),(4,-9)])]])
 elif j==4: # small bites w.r.t. stoop
  s['stoop'][1]=1.6+1.2+eps
  p.extend([[w,angled([(-length,-5),(2,0),(length,5)])],[u,angled([(0,-length),(0,length)])]])
 elif j==5: # tiny angled jog, nearly collinear next cut
  p.append([w,angled([(0,0),(radius+1,1),(radius+1.001,1+eps),(length,1),(length-2,6)])])
 elif j==6: # orthogonal step / circle tangencies
  p.append([u,[[-length,radius-.014+u/2+eps],[7,radius-.014+u/2+eps],[8,0]]])
 else: # 45–225 m runs, angled changes
  ext=length*rng.uniform(4,11)
  p.append([w,angled([(0,0),(ext,0),(ext+6,13)])])
 s['paths']=p
 return s
def verify(i,full=False):
 s=gen(i)
 lib={};t.compile_plan(lib,lambda *a:None,s);k=next(k for k in lib if k.startswith('PavementWalk'))
 f=Fabric(k,1,profile='game');run=ref(s)
 assert run.is_valid and not run.is_empty
 depth=0;calls=0
 def trace(frame,event,arg):
  nonlocal depth,calls
  if event=='call' and frame.f_code.co_name=='lay':
   d=1;parent=frame.f_back;calls+=1
   while parent and parent.f_code.co_name=='lay':parent=parent.f_back;d+=1
   depth=max(depth,d)
   if d>60 or calls>3000:raise RuntimeError('split runaway')
 try:
  sys.setprofile(trace)
  t.path_bearings(f,run,s['paths'],0,0,s['well'][3])
 finally:sys.setprofile(None)
 h=np.array(f.hulls)
 assert len(h)>0 and np.isfinite(h).all() and h[:,3:6].min()>=.045 and np.allclose(h[:,2]+h[:,5]/2,.032)
 axes=h[:,6:].reshape(-1,3,3);assert np.allclose(axes@axes.transpose(0,2,1),np.eye(3))and np.allclose(np.linalg.det(axes),1)
 p=sh.union_all([poly(v)for v in f.hulls]);r=s['well'][3]
 a=(run-p).area;b=(p-run.buffer(.1)-sh.Point(0,0).buffer(r)).area;inner=sh.Point(0,0).distance(p)
 assert a<1e-6 and b<1e-6 and inner>r-.7,(a,b,inner)
 if full:
  q=Fabric(k,1,profile='game');lib[k](q)
  assert q.faces
  if f.hulls!=q.hulls:
   # A clipped component whose area is under the area floor cannot
   # contain a visible whole or partial flag. Recheck the kept bed.
   kept=sh.union_all([c for c in sh.get_parts(run) if c.area>=.01])
   g=Fabric(k,1,profile='game')
   t.path_bearings(g,kept,s['paths'],0,0,s['well'][3])
   assert g.hulls==q.hulls and kept.area<run.area
   fixed=sh.union_all([poly(v) for v in g.hulls])
   assert (kept-fixed).area<1e-6 and (fixed-kept.buffer(.1)-sh.Point(0,0).buffer(r)).area<1e-6
   print('Discarded below-threshold component m²',i,run.area-kept.area,len(h),len(g.hulls))
 return [i,len(h),depth,calls,round(float(run.area),3),a,b,round(inner-r,4),round(float(h[:,3:5].max()),4),full]
if __name__=='__main__':
 result=[];bad=[]
 for i in range(224):
  try:result.append(verify(i,full=i<48 and i%8!=7))
  except Exception as e:
   bad.append([i,type(e).__name__,str(e)]);print('error',bad[-1],flush=True)
  if i%16==15:print('count',i+1,flush=True)
 out=dict(fields=['case','boxes','maxDepth','visits','areaM2','unsupportedM2','outsideAllowanceM2','innermostRelativeM','longestBoxM','constructedFar'],allowance='100 mm beyond run or within outer ring. Gap and overshoot checks by polygon area in square metres. No NIF test on randomized extremes.',source=hashlib.sha256(P(t.__file__).read_bytes()).hexdigest(),failures=bad,rows=result)
 P(sys.argv[1]).write_text(json.dumps(out))
 if bad:raise SystemExit(1)
 print(len(result),sum(r[-1]for r in result),np.max(result,axis=0),np.min(result,axis=0))
