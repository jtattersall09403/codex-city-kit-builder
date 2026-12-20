"""Test continuous dry travel through the whole 600 m site on Recast compact spans."""
from pathlib import Path
import numpy as np,struct,subprocess,json,math,sys,tempfile,os
from scipy.spatial import cKDTree
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components,breadth_first_order
from fabric import frame,site_plan
def read(path,default):
 # A site without this survey part (no boardwalks, no fleet, no open spaces) walks without it.
 return json.loads(Path(path).read_text()) if Path(path).is_file() else default
def site_goals():
 try:return site_plan('route-goals.json')
 except FileNotFoundError:return {}
# Site walking goals that the layout cannot supply.
fixed=site_goals();W,E,S,N=fixed.get('bounds',[-math.inf,math.inf,-math.inf,math.inf])
site=read('survey/district.json',{'homes':[],'roads':{}});city=read('atlas/city.json',{'layout':[],'pieces':{}})
stream=np.memmap('atlas/city0.bin',dtype='<f4',mode='r').reshape(-1,8) if Path('atlas/city0.bin').is_file() else np.zeros((0,8),'<f4')
exe=Path(os.environ.get('KIT_BINARY_CACHE',Path(__file__).resolve().parents[2]/'scratch'))/'reach'
from itertools import product
cube=np.array(list(product([-.5,.5],repeat=3)))
def mesh(k,vis):
 info=city['pieces'][k]
 if vis or k=='Land':
  return np.concatenate([stream[i//32:i//32+n,:3] for m,i,n in info['0']]) if info['0'] else np.empty((0,3))
 parts=[]
 for H in info['hulls']:
  p=cube*H[3:6]@np.array(H[6:]).reshape(3,3).T+H[:3]
  for a,b,c,d in [(0,2,6,4),(1,5,7,3),(2,3,7,6),(0,4,5,1),(0,1,3,2),(4,6,7,5)]:
   parts.extend(p[[a,b,c,c,d,a]])
 return np.array(parts).reshape(-1,3)
# Recast grid box, bmin then bmax in Recast axes (east, height, south), as reach.cpp takes it.
GIDEON=(-312.,-12.,-260.,294.,46.,347.)
def bounds():
 """The grid box reach.cpp and metres() share. REACH_BOUNDS (six numbers) when set; otherwise Gideon's
 box while every surveyed home and road point lies inside it, else that survey extent with a 40 m
 margin across and 14 m below to 28 m above, out to whole metres."""
 given=os.environ.get('REACH_BOUNDS','').replace(',',' ').split()
 if given:
  box=tuple(float(np.float32(v)) for v in given)  # reach.cpp reads single precision
  if len(box)!=6 or not all(a<b for a,b in zip(box[:3],box[3:])):raise ValueError('REACH_BOUNDS takes bmin then bmax, east height south')
  return box
 p=[h['centre'][:3] for h in site['homes']]+[q[:3] for line in site['roads'].values() for q in line]
 if not p:return GIDEON
 p=np.array(p,float);x,y,z=p[:,0],p[:,1],p[:,2]
 lo=np.array([x.min(),z.min(),-y.max()]);hi=np.array([x.max(),z.max(),-y.min()])
 if (lo>=GIDEON[:3]).all() and (hi<=GIDEON[3:]).all():return GIDEON
 return (*np.floor(lo-[40,14,40]).tolist(),*np.ceil(hi+[40,28,40]).tolist())
def metres(rows,box=None):
 """Span centres of grid() rows in survey metres: reach.cpp's 16/70 m cells and 8/70 m layers from bmin of the grid box."""
 b=box or bounds()
 v=rows[:,1:4].astype('f')
 v*=np.array([16,-16,8])/70;v+=np.array([b[0]+8/70,-b[2]-8/70,b[1]])
 return v
def grid(vis):
 lib={k:mesh(k,vis) for k in city['pieces']}
 with tempfile.TemporaryFile() as out:
  proc=subprocess.Popen([exe,*map(str,bounds())],stdin=subprocess.PIPE,stdout=out)
  for k,x,y,z,a,g,u,v,w in city['layout']:
   if k=='Water' or not lib[k].size:continue
   p=(lib[k]*[u,v,w])@frame(a).T+[x,y,z]
   p=p[:,[0,2,1]].astype('<f4');p[:,2]*=-1
   proc.stdin.write(struct.pack('<i',len(p)//3));proc.stdin.write(p.tobytes())
  proc.stdin.close()
  if proc.wait():raise RuntimeError('Recast failed')
  out.seek(0);return np.fromfile(out,'<i4').reshape(-1,8)
def targets():
 from southwatch import world_routes
 for name,points in world_routes(city['layout']):
  for j,p in enumerate(points):yield f'{name} station {j+1}',p
 if any(k=='WatchFoot' for k,*_ in city['layout']):
  from watchwalk import routes as harbour_paths
  for name,points in harbour_paths().items():
   for j,p in enumerate(points):yield f'{name} station {j+1}',p
 # The goals that anchor each walking group come first.
 for k,p in fixed.get('entry',[]):yield k,p
 for h in site['homes']:
  for j,(x,y,z,a) in enumerate(h['doors']):yield h['name']+(f' entrance {j+1}' if j else ''),[x+.97*math.sin(a),y-.97*math.cos(a),z]
 for k,line in {**site['roads'],**read('survey/walks.json',{})}.items():
  for i,p in enumerate(line):
   if not (W<p[0]<E and S<p[1]<N):continue
   yield f'{k} turn {i}',p
 for zone in read('survey/spaces.json',{'zones':[]})['zones']:
  if zone['kind']!='arena':yield 'Ground '+zone['name'],zone['centre']
 ledger=Path('survey/ground-dressing.json')
 if ledger.exists():
  # Stand at every public seat and tether, and where each stall or cart attendant will stand.
  stations=json.loads(ledger.read_text()).get('stations',{})
  for r in stations.get('fixtures',[]):
   # A wall lamp hangs overhead; nobody stands at it.
   if r['key']=='WallLamp':continue
   x,y,z,a=r['pose'];d=1.37 if r['key']=='StoneSeat' else 1.
   yield 'Station '+r['slot'],[x+d*math.sin(a),y-d*math.cos(a),z]
  for r in stations.get('reserved',[]):yield 'Station '+r['slot'],r['actor']
 for k,p in fixed.get('goals',[]):yield k,p
 if 'piers' in fixed:
  piers=fixed['piers'];x0,z0=piers['goalTip']
  for i,(y,L) in enumerate(piers['rows']):
   for x,z,k in [*piers['goals'],(x0-L,z0,'tip')]:yield f'Pier {i+1} {k}',[x,y,z]
 for b in read('survey/fleet.json',[]):
  if 'landing' in b:yield b['name']+' slip',b['landing']
  if 'boarding' in b:yield b['name']+' boarding',b['boarding']
  if 'door' in b:
   x,y,z,a=b['door']
   yield b['name']+' cabin',[x+1.01*math.sin(a),y-1.01*math.cos(a),z]
 spans={}
 for k,x,y,z,a,g,u,v,w in city['layout']:
  if k.startswith('PassageArch'):
   # Both mouths of every covered alley, so a blocked arch cannot hide behind a street detour.
   spans[g]=spans.get(g,0)+1
   # Half the 0.72 m arch and one body radius: the walker stands just clear of the bay and may turn along the wall behind.
   for d,side in ((-.82,'rear'),(.82,'front')):yield f'{g} arch {spans[g]} {side}',[x+d*math.sin(a),y-d*math.cos(a),z-.36]
  if k=='KeepWard':
   from breach import ascent
   for i,position in enumerate(ascent()):
    yield f'{g} tower climb {i+1}',(frame(a)@(np.array(position)*[u,v,w])+[x,y,z]).tolist()
  if k=='Strongbox':yield g+' deposit',[x+1.242*math.sin(a),y-1.242*math.cos(a),z-.534]
  if k=='WatchDrum':yield 'Watch ground',(frame(a)@[0,-6*v,0]+[x,y,z]).tolist();yield 'Watch interior court',[x,y,z]
  for rule in pieces(k,g):
   if 'goal' in rule:yield rule['goal'].format(group=g,key=k),[x+rule['at'][0],y+rule['at'][1],z+rule['at'][2]]
def pieces(key,group):
 """Site rules for a placed piece of one named group: a goal offset in world axes and an optional walking line."""
 return [r for r in fixed.get('pieces',[]) if key in r['keys'] and group==r['group']]
def groups():
 """Walking groups: each starts at a goal and owns the goals its prefix or list names. The last open group takes the rest.
 A group with graph "all" may cross the activity ring, so it is walked on the whole graph."""
 return fixed.get('anchors') or {'City':{'at':next(iter(dict(targets())))}}
def member(name,spec,specs):
 owned=lambda s:name.startswith(tuple(s.get('prefix',[])) or ('\0',)) or name in s.get('goals',[])
 if spec.get('prefix') or spec.get('goals'):return owned(spec)
 return not any(owned(s) for s in specs.values())
def run(vis,*,walks=None,anchor=None):
 rows=grid(vis);n=len(rows);assert n>0
 v=metres(rows)
 to=np.zeros(rows[-1,0]+1,'i');to[rows[:,0]]=np.arange(n)
 neighbours=rows[:,4:];p,q=np.where(neighbours>=0)
 # The sand is an activity space. Validate its own access, never use it to route through town.
 if 'sand' in fixed:sx,sy,sr=fixed['sand'];ring=(v[:,0]-sx)**2+(v[:,1]-sy)**2<=sr**2
 else:ring=np.zeros(len(v),bool)
 valid=~(ring[p]|ring[to[neighbours[p,q]]])
 adj=csr_matrix((np.ones(len(p),'b'),(p,to[neighbours[p,q]])),shape=(n,n))
 public=csr_matrix((np.ones(valid.sum(),'b'),(p[valid],to[neighbours[p[valid],q[valid]]])),shape=(n,n))
 del p,q,to,neighbours,rows,valid,ring
 if walks is None:
  keys,points=zip(*targets())
 else:
  if not walks or any(len(line)<2 for line in walks.values()) or anchor not in walks:
   raise ValueError('Expected named nonempty paths and an origin path')
  keys,points=zip(*((f'{name} turn {i}',pt) for name,line in walks.items() for i,pt in enumerate(line)))
 assert len(set(keys))==len(keys)
 tree=cKDTree(v);dist,idx=tree.query(points)
 components,cl=connected_components(public,directed=True,connection='strong')
 specs=groups() if walks is None else {'City':{'at':anchor+' turn 0'}}
 anchors={group:int(idx[keys.index(spec['at'])]) for group,spec in specs.items() if spec['at'] in keys}
 routes={}
 for group,root in anchors.items():
  whole=specs[group].get('graph')=='all'
  if whole:_,cl=connected_components(adj,directed=True,connection='strong')
  graph=adj if whole else public
  order,pre=breadth_first_order(graph,root,directed=True)
  # The transpose gives each goal's own way back to the anchor.
  _,home=breadth_first_order(graph.T.tocsr(),root,directed=True)
  for name,d,i,aim in zip(keys,dist,idx,points):
   if not member(name,specs[group],specs):continue
   ok=bool(cl[i]==cl[root] and d<=.54)
   path=[]
   if ok:
    while i!=root:path.append(i);i=pre[i]
    path.append(root)
   length=np.linalg.norm(np.diff(v[path],axis=0),axis=1).sum() if path else 0.
   back=[]
   if ok:
    i=path[0]
    while i!=root:back.append(i);i=home[i]
    back.append(root)
   returning=np.linalg.norm(np.diff(v[back],axis=0),axis=1).sum() if back else 0.
   routes[name]=dict(group=group,passable=ok,error=round(float(d),3),aim=aim,distance=round(float(length),1),returnDistance=round(float(returning),1),path=v[path[::-5]].round(2).astype(float).round(2).tolist())
 tag='render' if vis else 'collision'
 import direct
 direct.run(site,tag,tree,v,public,walks=walks)
 uneven=[(k,r['distance'],r['returnDistance']) for k,r in routes.items() if abs(r['distance']-r['returnDistance'])>max(3.,.05*r['distance'])]
 print(tag,n,'dry spans',components,'islands',len(routes),'goals',[(k,r['error']) for k,r in routes.items() if not r['passable']],'uneven returns',uneven,flush=True)
 Path('Review/nav-'+tag+'.json').write_text(json.dumps(routes,separators=(',',':')))
if __name__=='__main__':
 for vis in [False,True]:run(vis)
