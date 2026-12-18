"""Conservative SSE planning counts for this specific export. No engine timing assumptions."""
import csv, json, math, argparse
from pathlib import Path
from collections import Counter,defaultdict
import numpy as np
from consolidate import chunks
def unit(v):return v/np.linalg.norm(v)
def stock(data,geo):
 """Local bounds and [near triangles, near shapes, distant triangles, distant shapes] for each meshed piece."""
 boxes={};cost={}
 for k,info in data['pieces'].items():
  if k in ('Water','Land'):continue
  parts=[];cost[k]=[]
  for l in (0,1):
   g=info[str(l)]
   # A merged mesh breaks its parts between members, which can add a shape.
   seams=info.get('seams',{}).get(str(l),{})
   cost[k].extend([sum(n for _,_,n in g)//3,sum(len(chunks(n,seams.get(m),info.get('cut',False))) for m,_,n in g)])
   for _,i,n in g:
    p=geo[l][i//32:i//32+n,:3]
    if n:parts.extend([p.min(0),p.max(0)])
  if not parts:continue
  lo,hi=np.min(parts,0),np.max(parts,0)
  boxes[k]=((hi+lo)*.5,(hi-lo)*.5)
 return boxes,cost
def frustum(eye,aim,lens,p,r):
 """Boxes with centres p and half sizes r that touch a 4:3 view. Negative lens is an orthographic width."""
 f=unit(np.subtract(aim,eye))
 u=unit(np.cross(f,[0,0,1] if abs(f[2])<.999999 else [0,1,0]))
 v=np.cross(u,f)
 tangents=np.array([u,-u,v,-v]);width=abs(lens)/2 if lens<0 else 18/lens
 spans=width*np.array([1,1,.75,.75])
 planes=np.vstack([f,tangents if lens<0 else tangents+np.outer(spans,f)])
 d=(p-eye)@planes.T+r@np.abs(planes.T)
 if lens<0:d[:,1:]+=spans
 return (d>=0).all(1)
def cameras(folder='survey'):
 views=json.loads((Path(folder)/'views.json').read_text())
 checks=Path(folder)/'checks.json'
 if checks.is_file():views.update(json.loads(checks.read_text()))
 return views
def run(anchor=(0,0)):
 data=json.load(open('atlas/city.json'))
 geo=[np.memmap(f'atlas/city{i}.bin',dtype='<f4',mode='r').reshape(-1,8) for i in (0,1)]
 boxes,cost=stock(data,geo)
 rows=[];count=Counter();sections=defaultdict(Counter);bysection=Counter()
 for k,x,y,z,a,g,u,v,w in data['layout']:
  if k not in boxes:continue
  count[k]+=1;bysection[g]+=1
  c,s=math.cos(a),math.sin(a)
  R=np.array([[c*u,-s*v,0],[s*u,c*v,0],[0,0,w]])
  center,half=boxes[k]
  origin=R@center+[x,y,z]
  rows.append([*origin,*(np.abs(R)@half),*cost[k]])
  sections[g].update(dict(zip(('near','shapes','far','farShapes'),cost[k])))
 a=np.array(rows)
 p,r=a[:,:3],a[:,3:6]
 def cell(x):return np.floor((x*70+anchor)/4096)
 lo=cell(p[:,:2]-r[:,:2]);hi=cell(p[:,:2]+r[:,:2])
 def total(mask):return a[mask,6:].sum(0).astype(int).tolist()
 views=cameras()
 estimates=[]
 for name,(eye,aim,lens) in views.items():
  if np.linalg.norm(np.subtract(aim,eye))<1e-5:raise ValueError(name)
  inside=frustum(eye,aim,lens,p,r)
  centre=cell(np.array(eye[:2]))
  loaded=((hi>=centre-2)&(lo<=centre+2)).all(1)
  near,shapes,_,_=total(loaded&inside)
  _,_,far,lod_shapes=total(~loaded&inside)
  estimates.append([name,*total(inside)[:2],near,shapes,far,lod_shapes,near+far,shapes+lod_shapes])
 estimates.sort(key=lambda a:-a[-1])
 def save(name,head,rows):
  with open('Review/'+name+'.csv','w') as w:
   writer=csv.writer(w);writer.writerow(head.split());writer.writerows(rows)
 save('views-cost','view fullTris fullShapes nearTris nearShapes distantSourceTris distantSourceShapes combinedTris combinedShapes',estimates)
 save('section-cost','section instances nearTris shapes farTris farShapes',([g,bysection[g],*v.values()] for g,v in sorted(sections.items(),key=lambda t:-t[1]['shapes'])))
 save('part-cost','piece instances nearTris shapes farTris farShapes placedTris placedShapes',([k,n,*cost[k],n*cost[k][0],n*cost[k][1]] for k,n in count.most_common()))
 dds=list(Path('Data/textures/Argonia/Gideon').glob('*.dds'))
 summary=dict(whole=total(slice(None)),order='near triangles / source shapes / distant triangles / distant shapes',anchor=list(anchor),placements=len(a),views=len(estimates),ddsFiles=len(dds),ddsPayloadMiB=sum(p.stat().st_size-128 for p in dds)/2**20,percentiles=[50,95,100],combinedTriangles=np.percentile([e[-2] for e in estimates],[50,95,100]).tolist(),sourceShapes=np.percentile([e[-1] for e in estimates],[50,95,100]).tolist(),scope='4:3 frustum conservative AABBs, 5x5 cells touching bounds, all distant source shapes assumed present. No occlusion, fade, batching, other actors, terrain, shadow or shader passes. DDS on disk may predate export.')
 Path('Review/cost.json').write_text(json.dumps(summary,indent=2))
 print(summary)
if __name__=='__main__':
 arg=argparse.ArgumentParser();arg.add_argument('--anchor',type=float,nargs=2,default=[0,0],help='world origin of this city in game units')
 run(arg.parse_args().anchor)
