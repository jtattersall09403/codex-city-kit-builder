"""Check separate room atlases using Recast and direct geometry. Run from a prepared site.

python src/roomcheck.py atlas/rooms --out Review/roomcheck --strict
Use --only SHELL ... to inspect a subset. Reuse the same review directory.
Requires the Recast checkout at ../scratch/recast or set RECAST to its root.
"""
from pathlib import Path
from itertools import product
import argparse, hashlib, json, math, os, subprocess, tempfile, time
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components, dijkstra
from scipy.spatial import cKDTree
from headroom import frame, test, RADIUS, STEP, HEIGHT
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh

ROOT=Path(__file__).resolve().parents[1]
# Same walkable angle, agent dimensions and compact span filters as reach.cpp.
# Use local bounds and keep low floors in holds and below-grade dungeons.
DRIVER=r"""
#include <Recast.h>
#include <vector>
#include <cstdio>
#include <numeric>
#include <cstdlib>
int main(int argc,char** argv){
 if(argc!=2)return 1;
 rcContext ctx(false);rcHeightfield hf;
 float lo[3],hi[3];
 if(fread(lo,4,3,stdin)!=3||fread(hi,4,3,stdin)!=3)return 2;
 int m=atoi(argv[1]),w,h,height=16*m,climb=4*m;
 float cs=16.f/(70*m),ch=cs*.5f;
 rcCalcGridSize(lo,hi,cs,&w,&h);
 if(!rcCreateHeightfield(&ctx,hf,w,h,lo,hi,cs,ch))return 3;
 int n;
 while(fread(&n,4,1,stdin)){
  std::vector<float> v(n*9);std::vector<int> ids(n*3);
  if(fread(v.data(),4,n*9,stdin)!=size_t(n*9))return 4;
  std::iota(ids.begin(),ids.end(),0);
  std::vector<unsigned char> area(n);
  rcMarkWalkableTriangles(&ctx,45.f,v.data(),n*3,ids.data(),n,area.data());
  if(!rcRasterizeTriangles(&ctx,v.data(),area.data(),n,hf,climb))return 5;
 }
 rcFilterLowHangingWalkableObstacles(&ctx,climb,hf);
 rcFilterLedgeSpans(&ctx,height,climb,hf);
 rcFilterWalkableLowHeightSpans(&ctx,height,hf);
 rcCompactHeightfield f;
 if(!rcBuildCompactHeightfield(&ctx,height,climb,hf,f))return 6;
 if(!rcErodeWalkableArea(&ctx,2*m,f))return 7;
 for(int z=0;z<h;z++)for(int x=0;x<w;x++){
  auto c=f.cells[x+z*w];
  for(int i=c.index;i<int(c.index+c.count);i++){
   if(!f.areas[i])continue;
   int r[8]={i,x,z,f.spans[i].y,-1,-1,-1,-1};
   for(int d=0;d<4;d++){
    int a=rcGetCon(f.spans[i],d);
    if(a==RC_NOT_CONNECTED)continue;
    int j=f.cells[x+rcGetDirOffsetX(d)+(z+rcGetDirOffsetY(d))*w].index+a;
    if(f.areas[j])r[4+d]=j;
   }
   if(fwrite(r,4,8,stdout)!=8)return 8;
  }
 }
}
"""
def read(p):return json.loads(p.read_text())
def save(p,obj):
 p.parent.mkdir(parents=True,exist_ok=True)
 with tempfile.NamedTemporaryFile('w',dir=p.parent,delete=False) as f:
  json.dump(obj,f,indent=1,allow_nan=False);f.write('\n')
 os.replace(f.name,p)
def digest(paths):
 h=hashlib.sha256()
 for path in paths:
  with path.open('rb') as f:
   for chunk in iter(lambda:f.read(1<<20),b''):h.update(chunk)
 return h.hexdigest()

def recast(base):
 rc=Path(os.getenv('RECAST',ROOT.parent/'scratch/recast'))/'Recast'
 src=[rc/'Source'/('Recast'+n+'.cpp') for n in ('','Alloc','Assert','Area','Filter','Rasterization')]
 key=digest([Path(__file__),Path(__file__).with_name('headroom.py'),*src,*sorted((rc/'Include').glob('*.h'))])
 exe=base.resolve()/'walk'
 def build():
  if not exe.exists():
   driver=base/'walk.cpp';driver.write_text(DRIVER)
   subprocess.run(['g++','-std=c++17','-O2','-I',rc/'Include',driver,*src,'-o',exe],check=True)
  return exe
 return key,build

def geometry(atlas,city,mode):
 v=np.memmap(atlas/'city0.bin',mode='r',dtype='<f4').reshape(-1,8)
 cube=np.array(list(product([-.5,.5],repeat=3)))
 faces=np.array([[a,b,c] for a,b,c,d in [(0,2,6,4),(1,5,7,3),(2,3,7,6),(0,4,5,1),(0,1,3,2),(4,6,7,5)] for a,b,c in [(a,b,c),(c,d,a)]])
 parts=[]
 for key,x,y,z,a,g,u,t,w in city['layout']:
  m=city['pieces'][key];M=(np.diag([u,t,w])@frame(a).T).astype('f');p=np.array([x,y,z],'f')
  if mode=='render':
   for _,i,n in m['0']:
    parts.append((v[i//32:i//32+n,:3]@M+p).reshape(-1,3,3))
  elif m['hulls']:
   boxes=[(cube*h[3:6]@np.reshape(h[6:],(3,3)).T+h[:3])[faces] for h in m['hulls']]
   parts.append(np.concatenate(boxes).astype('f')@M+p)
 if not parts:return np.empty((0,3,3),'f')
 return np.concatenate(parts)

def spans(tri,driver,scale):
 if not len(tri):return np.empty((0,3)),None
 cs=16/(70*scale);ch=cs/2
 # Recast axes east, elevation, minus north. Keep the voxel origin aligned
 # between collision and visible streams and away from integer floor planes.
 size=np.array([cs,ch,cs]);vertices=tri.reshape(-1,3)
 low=vertices.min(0);high=vertices.max(0)
 lo=(np.floor([low[0],low[2],-high[1]]/size)-4.5)*size
 hi=(np.ceil([high[0],high[2],-low[1]]/size)+4.5)*size
 if np.prod(((hi-lo)/size)[[0,2]])>5000000 or (hi[1]-lo[1])/ch>=8191:
  raise ValueError('Recast bounds exceed supported interior size')
 with tempfile.TemporaryFile() as f:
  f.write(np.asarray([lo,hi],'<f4').tobytes())
  for i in range(0,len(tri),65536):
   part=tri[i:i+65536,:,[0,2,1]];part[:,:,2]*=-1
   f.write(np.asarray(len(part),'<i4').tobytes());f.write(part.tobytes())
  f.seek(0)
  rows=np.frombuffer(subprocess.check_output([driver(),str(scale)],stdin=f),'<i4').reshape(-1,8)
 if not len(rows):return np.empty((0,3)),None
 points=rows[:,1:4]*[cs,-cs,ch]+[lo[0]+cs/2,-lo[2]-cs/2,lo[1]]
 ids=np.full(rows[:,0].max()+1,-1,dtype='i');ids[rows[:,0]]=np.arange(len(rows))
 p,q=np.where(rows[:,4:]>=0);q=ids[rows[p,4+q]]
 if np.any(q<0):raise ValueError('invalid Recast neighbour')
 graph=csr_matrix((np.linalg.norm(points[p]-points[q],axis=1),(p,q)),shape=(len(points),)*2)
 return points,graph

def programme(room,city):
 shell=room['shell'];targets={'arrival':room['arrival'][:3]};lines={}
 def add(name,p):
  p=np.asarray(p[:3],float)
  if p.shape!=(3,) or not np.isfinite(p).all():raise ValueError((shell,name,'invalid station'))
  if name in targets and not np.allclose(p,targets[name],atol=.001,rtol=0):raise ValueError((shell,name,'duplicate station'))
  targets[name]=p.tolist()
 for name,p in room.get('checks',{}).items():add(name,p)
 for key,x,y,z,a,group,*scale in city['layout']:
  def point(p):return frame(a)@(np.array(p[:3])*scale)+[x,y,z]
  for role,*pose in city['pieces'][key]['sockets']:
   if role.startswith('station-'):add(role[8:],point(pose))
   if shell=='Shopfloor' and role in ('foot','landing','loft','keeper','bedAccess','chestAccess','trade','private'):add(role,point(pose))
   if shell=='Gaol' and role=='lost-oath':add(role,point(pose))
  if shell=='Gaol' and key.startswith('Gaol') and key!='Gaol':
   add(key[4:],point([0,0,-1.44 if key.lower().endswith('stair') else 0]))
 for i,path in enumerate(room.get('paths',[]),1):
  line=[[*p,0.] if len(p)==2 else p[:3] for p in path]
  for j,p in enumerate(line):add(f'walk{i}.{j}',p)
  lines[f'walk{i}']=line
 for name,line in room.get('routes',{}).items():lines[name]=line
 if shell=='RuctionHall' and not lines:
  from undercroft import paths
  lines.update(dict(paths()))
 if shell=='Gaol':
  for key,x,y,z,a,*_ in city['layout']:
   if not key.lower().endswith('stair'):continue
   lines[key]=[(frame(a)@[u,0,h]+[x,y,z]).tolist() for u,h in [(-3.2,0),(-2.265,0),(2.265,-2.88),(3.2,-2.88)]]
 if shell=='Shopfloor':
  foot,landing,loft=(targets[k] for k in ('foot','landing','loft'))
  lines['stair']=[foot,[foot[0]+.646,foot[1],.085],[foot[0]+2.896,foot[1],1.615],[landing[0],foot[1],1.7],landing,
     [landing[0],loft[1],1.7],[foot[0]+2.896,loft[1],1.785],[foot[0]+.646,loft[1],3.315],loft]
 for i,g in enumerate(room.get('galleries',[]),1):
  x,y,z,a=g['transform']
  add('gallery' if i==1 else f'gallery{i}',targets.get('gallery' if i==1 else f'gallery{i}',[x+math.sin(a),y-math.cos(a),z]))
 return targets,lines

def samples(line):
 out=[line[0]]
 for a,b in zip(line,line[1:]):
  out.extend(np.linspace(a,b,max(1,math.ceil(math.dist(a,b)/.125))+1)[1:])
 return np.asarray(out,float)
def simplify(path):
 # Compress runs of nearly collinear grid cells. Keep turns, steps and landings.
 if len(path)<3:return path
 d=path[-1]-path[0];r=path-path[0]
 err=np.linalg.norm(r-np.outer(np.clip((r@d)/max(1e-12,d@d),0,1),d),axis=1)
 j=int(err.argmax())
 if err[j]<=.085:return path[[0,-1]]
 return np.vstack([simplify(path[:j+1])[:-1],simplify(path[j:])])

def direct(tri,lines):
 # Test the surveyed grade, independent of compact span erosion and occupancy.
 # Embree downward rays measure bearing. The prism test includes all intermediate
 # body positions and full end caps along each segment above climb height.
 if not len(tri):return {}
 scene=EmbreeScene();mesh=TriangleMesh(scene,tri)
 lo,hi=tri.min(1),tri.max(1)
 centres=(lo[:,:2]+hi[:,:2])*.5
 radius=np.linalg.norm(hi[:,:2]-lo[:,:2],axis=1)*.5
 groups=[]
 for level in np.unique(np.ceil(np.log2(np.maximum(.125,radius)))):
  size=2**level
  ids=np.flatnonzero((radius<=size)&((radius>size/2)|(size==.125)))
  if len(ids):groups.append((cKDTree(centres[ids]),ids,size))
 cache={}
 def hit(p,q):
  key=(tuple(p),tuple(q))
  if key in cache:return cache[key]
  if np.linalg.norm(q[:2]-p[:2])<1e-7:q=q+[1.e-6,0,0]
  bottom=min(p[2],q[2])+STEP;top=max(p[2],q[2])+HEIGHT
  mid=(p[:2]+q[:2])*.5;rangeXY=RADIUS+.5*np.linalg.norm(p[:2]-q[:2])
  pool=np.concatenate([ids[tree.query_ball_point(mid,rangeXY+sz)] for tree,ids,sz in groups])
  low=np.minimum(p[:2],q[:2])-RADIUS;high=np.maximum(p[:2],q[:2])+RADIUS
  pool=pool[(hi[pool,2]>bottom)&(lo[pool,2]<top)&(lo[pool,:2]<high).all(1)&(hi[pool,:2]>low).all(1)]
  result=test(tri[pool].astype(float),p,q) if len(pool) else None
  cache[key]=result
  return result
 out={}
 for name,line in lines.items():
  path=np.asarray(line,float)
  if len(path)==1:path=np.repeat(path,2,axis=0)
  stations=samples(path)
  rays=np.tile([0.,0.,-1.],(len(stations),1)).astype('f')
  hits=scene.run((stations+[0,0,STEP]).astype('f'),rays,output=1)
  delta=STEP-hits['tfar']
  missing=hits['geomID']<0
  delta[missing]=np.inf
  worst=int(abs(delta).argmax())
  contacts=[]
  for idx,(p,q) in enumerate(zip(path,path[1:])):
   issue=hit(p,q)
   if issue:contacts.append(dict(segment=idx,**issue))
  # Markers are foot datums, stair paths describe the nominal incline.
  limit=.16 if len(line)==1 else .24
  support=bool(np.max(abs(delta))<=limit)
  out[name]=dict(clear=not contacts,supported=support,contacts=contacts,stations=len(stations),
                 worst=stations[worst].round(4).tolist(),missing=int(missing.sum()),
                 floorError=None if missing.any() else round(float(delta[worst]),4))
 return out

def corridors(points,graph,tree,lines):
 # Each prescribed line must stay locally connected without a distant detour.
 out={}
 for name,line in lines.items():
  probes=samples(line)
  ids=np.unique(np.concatenate(tree.query_ball_point(probes,1.17)).astype('i'))
  if not len(ids):
   out[name]=dict(continuous=False,spans=0);continue
  _,labels=connected_components(graph[ids][:,ids],connection='strong')
  _,ends=cKDTree(points[ids]).query(probes[[0,-1]])
  nearest,_=cKDTree(points[ids[labels==labels[ends[0]]]]).query(probes)
  j=int(nearest.argmax())
  out[name]=dict(continuous=bool(labels[ends[0]]==labels[ends[1]] and nearest[j]<.38),
                 spans=len(ids),worst=probes[j].round(3).tolist(),offset=round(float(nearest[j]),4))
 return out

def validate(tri,driver,scale,targets,lines,shell):
 points,graph=spans(tri,driver,scale)
 stats=dict(triangles=len(tri),spans=len(points))
 if not len(points):return dict(**stats,ok=False,issues=['no walkable spans'])
 # Keep buyer and gallery paths out of the fighting area. Sand and yield are
 # checked on their own graph so they cannot give the public a shortcut.
 agents={'public':list(targets)}
 if shell=='RuctionHall':
  agents={'public':[k for k in targets if k not in ('sand','yield')],'fighters':['arrival','sand','yield']}
 routes={};checks={k:[v] for k,v in targets.items()}
 for group,names in agents.items():
  mask=np.ones(len(points),bool)
  if shell=='RuctionHall' and group=='public':mask=np.linalg.norm(points[:,:2],axis=1)>=6.48
  ids=np.flatnonzero(mask);local=points[ids];g=graph[ids][:,ids]
  if not len(local):return dict(**stats,ok=False,issues=['no public spans'])
  tree=cKDTree(local)
  dist,ix=tree.query([targets[k] for k in names])
  components,labels=connected_components(g,connection='strong')
  root=ix[0]
  # The shortest cardinal path hugs eroded corners. Prefer the central
  # part of each passage, still testing the resulting geometry exactly.
  edge=np.flatnonzero(np.diff(g.indptr)<4)
  clearance=dijkstra(g,indices=edge,min_only=True,limit=.4)
  weighted=g.copy();weighted.data*=1+3*np.maximum(0,1-clearance[g.indices]/.4)**2
  _,prev=dijkstra(weighted,indices=root,return_predecessors=True)
  stats[group]=dict(islands=components,arrivalSpans=int((labels==labels[root]).sum()))
  for name,d,j in zip(names,dist,ix):
   if name in routes:continue
   connected=bool(labels[j]==labels[root])
   reached=bool(connected and max(d,dist[0])<=.27)
   route=[]
   if reached:
    trace=[j]
    while trace[-1]!=root:trace.append(prev[trace[-1]])
    path=simplify(local[trace[::-1]])
    # Include the short connectors between the exact design markers
    # and their closest compact spans in the geometry sweep.
    if name!='arrival':path=np.vstack([targets['arrival'],path,targets[name]])
    route=path.round(5).tolist()
    if len(route)>1:checks['route/'+name]=route
   routes[name]=dict(reached=reached,connected=connected,error=round(float(d),4),
                     at=local[j].round(4).tolist(),path=route,group=group,
                     length=round(float(np.linalg.norm(np.diff(path,axis=0),axis=1).sum()),3) if reached else None)
 bands=corridors(points,graph,cKDTree(points),lines)
 checks.update({'line/'+k:v for k,v in lines.items()})
 swept=direct(tri,checks)
 issues=['reach/'+k for k,r in routes.items() if not r['reached']]
 issues+=['corridor/'+k for k,r in bands.items() if not r['continuous']]
 issues+=['body/'+k for k,r in swept.items() if not r['clear']]
 issues+=['floor/'+k for k,r in swept.items() if not r['supported']]
 return dict(**stats,ok=not issues,issues=issues,routes=routes,corridors=bands,direct=swept)

def run(root,out,scale=4,only=None,force=False):
 root=root.resolve();out=out.resolve()
 rooms=read(root/'index.json')
 shells={room['shell'] for room in rooms.values()}
 if not shells or set(only or [])-shells:raise ValueError('Unknown or missing room selection')
 report=dict(agent=dict(radius=RADIUS,height=HEIGHT,step=STEP,slopeDegrees=45,cell=16/(70*scale),cellHeight=8/(70*scale)),
    scope='Local metres. Arrival round trips on strongly connected Recast compact spans, separate visible and collision streams. Swept actor disk above step height with sampled floor bearing. Excludes future objects, animation, runtime navigation and external links.',
    rooms={})
 with tempfile.TemporaryDirectory() as td:
  version,driver=recast(Path(td))
  for name,room in rooms.items():
   start=time.monotonic()
   k=room['shell'];folder=root/k;atlas=folder/'atlas'
   if Path(k).name!=k or k in ('.','..'):raise ValueError('unsafe room key')
   sha=digest([atlas/file for file in ('city.json','city0.bin','city1.bin')])
   row=report['rooms'][k]=dict(name=name,slot=room['slot'],revision=sha)
   if sha!=room['revision'] or read(folder/'room.json')!=room:
    row.update(status='stale',ok=False);print(k,'stale atlas or room metadata');continue
   city=read(atlas/'city.json')
   targets,lines=programme(room,city)
   key=hashlib.sha256(json.dumps([version,k,sha,room['slot'],scale,targets,lines],sort_keys=True).encode()).hexdigest()
   path=out/'reports'/k/(key+'.json')
   row.update(stations=len(targets),lineCount=len(lines),key=key)
   selected=not only or k in only
   if path.is_file() and not (force and selected):
    result=read(path)
    if result['key']!=key or result['revision']!=sha:raise ValueError('invalid cache')
    cached=True
   elif not selected:
    row.update(status='untested',ok=False);continue
   else:
    result=dict(**row,targets=targets,lines=lines,agent=report['agent'],tests={})
    for mode in ('collision','render'):
     tri=geometry(atlas,city,mode)
     result['tests'][mode]=validate(tri,driver,scale,targets,lines,k)
     del tri
    result['ok']=len(targets)>1 and all(t['ok'] for t in result['tests'].values())
    result['seconds']=round(time.monotonic()-start,3)
    save(path,result);cached=False
   problems={m:v['issues'] for m,v in result['tests'].items()}
   row.update(ok=result['ok'],status='clear' if result['ok'] else 'review',issues=problems,
              report=str(path.relative_to(out)),seconds=result['seconds'])
   print(k,row['status'],'cached' if cached else row['seconds'],len(targets),'stations',problems,flush=True)
 report['tested']=sum(r['status'] in ('clear','review') for r in report['rooms'].values())
 report['clear']=sum(r['ok'] for r in report['rooms'].values())
 save(out/'index.json',report)
 return report

if __name__=='__main__':
 cli=argparse.ArgumentParser(description=__doc__)
 cli.add_argument('root',type=Path);cli.add_argument('--out',type=Path,default=Path('Review/roomcheck'))
 cli.add_argument('--only',nargs='+');cli.add_argument('--scale',type=int,choices=(1,2,4,8),default=4,
     help='subdivide each project voxel while preserving all physical agent dimensions')
 cli.add_argument('--force',action='store_true');cli.add_argument('--strict',action='store_true')
 args=cli.parse_args()
 result=run(args.root,args.out,args.scale,args.only,args.force)
 if args.strict and any(not r['ok'] for k,r in result['rooms'].items() if not args.only or k in args.only):raise SystemExit(1)
