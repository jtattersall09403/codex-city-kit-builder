"""Pack a built city the Skyrim way and gate the result. Run from a built site root.

python src/pack.py --check
python src/pack.py OUT --anchor X Y
python src/pack.py OUT --anchor X Y --adopt

--check plans the groups, counts every offline economy and applies the gates
without writing a mesh. Review runs it. With OUT, run after export.py has
written the modular meshes. The stage writes the packed site into the new
folder OUT, exports it, reads both exports back with packcheck.py and stops
on any difference. --adopt then replaces the exported products of this
disposable staging root with the packed ones and keeps the modular layout
under modular/. Never adopt in the editable survey.

Policy is DEFAULT below. plans/pack.json (cities/<city>/pack.json) overrides
single keys. limit is the weighted extra stored triangles accepted per saved
near shape and span the widest group in metres. A camera counts as worse when
shapes or triangles rise by more than both the fraction and the count in
view. Groups that make a camera worse, or that put a merged shape within
reach of more lamps than lights.limit, are split again. budget holds recorded
values. A metric above its record by more than tolerance fails. Print a fresh
record with --record after an accepted rebuild.

Lamps keep a proposed radius each, never under lights.floor, so that no near
shape is lit by more than lights.limit, and at most lights.shadows shadow
casters reach any lamp. Review/lamps.json holds the proposals for the light
records downstream. lod plans object LOD with objectlod.py: every static over
lod.smallUnits gets k-DOP massing, and each LOD block must fit its budget.
The stage writes them as LOD/meshes/<mesh>_lod_0.nif (LOD4) and _lod_1.nif
(LOD8) beside Data, reads each back and lists them in LOD/lod.json.

Counts are planning estimates. Frame time, shadows and occlusion need the game.
"""
from collections import Counter, defaultdict
from math import ceil, cos, floor, sin
from pathlib import Path
import argparse, csv, json, os, re, shutil, subprocess, sys
import numpy as np
import budget, consolidate, objectlod, reservations

DEFAULT=dict(
 # Measured on Gideon. See docs/performance.md for the comparison behind each value.
 limit=2000,span=10,member=40000,dense=6000,total=150000,
 separate=[],
 view=dict(shapes=[.05,10],triangles=[.10,20000],floor=.5),
 # radius is a planning reach in game units until the downstream light record exists.
 # floor is the smallest radius proposed for a lamp: below it a wall lamp no longer lights the frontage it hangs on.
 # cut lists near grids tried, smallest first. midCut opts into independent mid grids and a hard mid light limit.
 # Mid uses the same proposals as near. [] keeps every part of that level whole.
 lights=dict(socket='light',roles={},pieces='(Lamp|Lantern|Torch|Brazier|Light)$',radius=512,floor=256,limit=4,shadows=4,cut=[2,3,4],midCut=[]),
 # Downstream docs/design/lod.md: the 90th percentile LOD4 and LOD8 object blocks of Skyrim, and the size below which
 # nothing gets object LOD. massing lists [face directions beyond the six axes, split depth] options per level, best first.
 lod=dict(objectlod.DEFAULT),
 # The guide's planning range for a four-metre architectural piece. Heavier near stock is listed, not failed.
 near=dict(pieceTriangles=8000),
 tolerance=.05,budget={})
UNIT,CELL,CORNERS=70,4096,60000
GATED=('references','nearShapes','nearTriangles','distantShapes','distantTriangles','viewShapes95','viewTriangles95',
       'collisionBoxes','texturePairsCell','lod4BlockTriangles','lod8BlockTriangles','shapesOverLightLimit')

def policy(path=None):
 """Kit defaults with a city's recorded overrides. Unknown keys are mistakes."""
 result=json.loads(json.dumps(DEFAULT))
 path=Path('plans/pack.json') if path is None else Path(path)
 if not path.is_file():return result
 for key,value in json.loads(path.read_text()).items():
  if key=='note':continue
  if key not in result:raise ValueError('Unknown packing policy key '+key)
  if isinstance(result[key],dict) and key!='budget':
   if set(value)-set(result[key])-(set(('profiles','exclude','profileCaps')) if key=='lod' else set()):raise ValueError('Unknown packing policy key in '+key)
   result[key].update(value)
  else:result[key]=value
 if set(result['budget'])-set(GATED):raise ValueError('Unknown budget metric')
 return result

def stream(path):
 return np.memmap(path,mode='r',dtype='<f4').reshape(-1,8) if path.stat().st_size else np.empty((0,8),'<f4')

class Site:
 """Per-row world boxes, shape boxes and costs of one built atlas."""
 def __init__(self,root='.',anchor=(0,0)):
  root=Path(root)
  src=json.loads((root/'atlas/city.json').read_text())
  self.lib=src['pieces'];self.rows=src['layout'];self.anchor=np.asarray(anchor,float)
  geo=[stream(root/f'atlas/city{i}.bin') for i in (0,1)]
  self.stock=objectlod.Stock(src,geo)
  # Cut pieces {kind: {material: grid}}: per-level parts split into grid cells, one shape a cell (consolidate.cut_order).
  self.cuts={};self.mid_cuts={};self._runs={}
  self.chunks={}
  for k in {r[0] for r in self.rows}-consolidate.LAND:
   self.chunks[k]=[[(m,*((p.min(0),p.max(0)) if n else (np.zeros(3),np.zeros(3))),n)
                    for m,i,n in self.lib[k].get(str(l),()) for p in [geo[l][i//32:i//32+n,:3]]] for l in (0,1)]
  self.ids=[i for i,r in enumerate(self.rows) if r[0] not in consolidate.LAND and any(n for l in self.chunks[r[0]] for *_,n in l)]
  self.box=np.array([self.world(i,*self.local(self.rows[i][0])) for i in self.ids]).reshape(-1,2,3)
 def local(self,k):
  parts=[b for l in self.chunks[k] for _,lo,hi,n in l if n for b in (lo,hi)]
  return np.min(parts,0),np.max(parts,0)
 def frame(self,i):
  k,x,y,z,a,g,u,v,w=self.rows[i]
  c,s=cos(a),sin(a)
  return np.array([[c*u,-s*v,0],[s*u,c*v,0],[0,0,w]]),np.array([x,y,z])
 def world(self,i,lo,hi):
  R,t=self.frame(i)
  centre,half=R@((hi+lo)*.5)+t,np.abs(R)@((hi-lo)*.5)
  return centre-half,centre+half
 def cell(self,xy):
  return np.floor((np.asarray(xy)*UNIT+self.anchor)/CELL).astype(int)
 def corners(self,group,level):
  """Corner counts of each member part by material, in the order consolidate.py writes them."""
  per=defaultdict(list)
  for i in group:
   for m,_,_,n in self.chunks[self.rows[i][0]][level]:per[m].append(n)
  return per
 def runs(self,k,c,grid,level=0):
  """Local [lo, hi, corners] of each cell of part c of kind k cut by grid."""
  if (k,c,grid,level) not in self._runs:
   m,i,n=self.lib[k][str(level)][c];data=np.asarray(self.stock.geo[level][i//32:i//32+n])
   order,sizes=consolidate.cut_order(data,grid);t=data[:,:3].reshape(-1,3,3)[order].reshape(-1,3);out=[];pos=0
   for size in sizes:out.append((t[pos:pos+size].min(0),t[pos:pos+size].max(0),size));pos+=size
   self._runs[k,c,grid,level]=out
  return self._runs[k,c,grid,level]
 def parts(self,k,level,cut=True):
  """(material, entry, [corner counts of its shapes' runs]) of one unmerged kind, with any cut."""
  grid=(self.cuts,self.mid_cuts)[level].get(k,{}) if cut else {}
  return [(m,c,[r[2] for r in self.runs(k,c,grid[m],level)] if m in grid else None)
          for c,(m,_,_,_) in enumerate(self.chunks[k][level])]
 def table(self,groups,cut=True):
  """Boxes [lo,hi] and [near triangles, near shapes, distant triangles, distant shapes] for each meshed group."""
  at={i:j for j,i in enumerate(self.ids)}
  boxes=[];costs=[];owners=[]
  for g in groups:
   members=[at[i] for i in g if i in at]
   if not members:continue
   b=self.box[members];row=[]
   for level in (0,1):
    per=self.corners(g,level) if len(g)>1 else None
    if per is None:
     k=self.rows[g[0]][0];per=[n for *_,n in self.chunks[k][level]]
     row+=[sum(per)//3,sum(ceil(n/CORNERS) if seams is None else len(consolidate.chunks(n,seams,True))
                           for n,(_,_,seams) in zip(per,self.parts(k,level,cut)))]
    else:row+=[sum(map(sum,per.values()))//3,sum(len(consolidate.chunks(sum(n),n)) for n in per.values())]
   boxes.append([b[:,0].min(0),b[:,1].max(0)]);costs.append(row);owners.append(g)
  return np.array(boxes).reshape(-1,2,3),np.array(costs,float).reshape(-1,4),owners

def view_cost(site,boxes,costs,views,keep=None):
 """Planning [triangles, shapes] per camera: near in the 5x5 cells round the eye, distant beyond."""
 p,r=(boxes[:,1]+boxes[:,0])*.5,(boxes[:,1]-boxes[:,0])*.5
 lo,hi=site.cell(boxes[:,0,:2]),site.cell(boxes[:,1,:2])
 result=np.zeros((len(views),2));masks={}
 for n,(name,(eye,aim,lens)) in enumerate(views.items()):
  inside=budget.frustum(eye,aim,lens,p,r)
  centre=site.cell(eye[:2])
  near=inside&((hi>=centre-2)&(lo<=centre+2)).all(1);far=inside&~near
  result[n]=costs[near,0].sum()+costs[far,2].sum(),costs[near,1].sum()+costs[far,3].sum()
  if keep is not None and n in keep:masks[n]=np.where(near[:,None],costs[:,:2],0)+np.where(far[:,None],costs[:,2:],0)
 return (result,masks) if keep is not None else result

def door_views(site):
 """Without registered cameras, stand 6 m in front of each door at eye height and look both ways."""
 views={}
 doors=reservations.door_roles(dict(layout=site.rows,pieces=site.lib))
 for i,(k,x,y,z,a,g,*_) in enumerate(site.rows):
  if k not in doors:continue
  eye=[x+6*sin(a),y-6*cos(a),z+1.7]
  views[f'{g}/{k}.{i}/in']=[eye,[x,y,z+1.2],28]
  views[f'{g}/{k}.{i}/out']=[eye,[x+12*sin(a),y-12*cos(a),z+1.7],28]
 return views

def allowed(before,rule):
 """Rise each camera may take, for [triangles, shapes]: the larger of the fraction and the count, and anything
 that still ends below the floor quantile of the modular cameras. A cheap view has that much room by definition."""
 if not len(before):return before
 room=np.column_stack([np.maximum(rule[name][1],rule[name][0]*before[:,k]) for k,name in enumerate(('triangles','shapes'))])
 return np.maximum(room,np.quantile(before,rule['floor'],axis=0)-before)

def worse(before,after,rule):
 """Rows where a camera rises by more than it is allowed, for triangles or shapes."""
 return after-before>allowed(before,rule)

def lamp_sockets(site,pol):
 """Per-stock overrides select an emitter role or null for an aperture."""
 pattern=re.compile(pol['pieces'])
 roles=pol.get('roles',{})
 if not isinstance(roles,dict) or any(not isinstance(k,str) or not k.strip() or
     (v is not None and (not isinstance(v,str) or not v.strip())) for k,v in roles.items()):
  raise ValueError('Expected lights.roles mapping stock names to socket names or null')
 unknown=set(roles)-site.lib.keys()
 if unknown:raise ValueError('Unknown light stock: '+str(sorted(unknown)))
 for i,row in enumerate(site.rows):
  k=row[0]
  role=roles.get(k,pol['socket'] if pattern.search(k) else None)
  if role is None:continue
  found=False
  for tag,X,Y,Z,_ in site.lib[k]['sockets']:
   if tag==role:
    found=True
    yield i,row,(X,Y,Z)
  if not found and k in roles:raise ValueError('Missing emitter socket '+role+' on '+k)

def lamps(site,pol):
 points=[]
 for i,row,xyz in lamp_sockets(site,pol):
  R,t=site.frame(i)
  points.append(R@xyz+t)
 return np.array(points).reshape(-1,3)

def reach(points,lo,hi,radius):
 """Indices of sphere centres within radius (one or one per centre) of an axis-aligned box."""
 gap=np.maximum(lo-points,0)+np.maximum(points-hi,0)
 return np.flatnonzero((gap**2).sum(1)<=np.square(radius))

def shapes(site,groups,points,radius,level=0):
 """Group, material and box of every shape any lamp can reach. A merged shape boxes its members' shapes."""
 at={i:j for j,i in enumerate(site.ids)};result=[]
 far=np.max(radius,initial=0)
 for n,g in enumerate(groups):
  parts=defaultdict(list)
  for i in g:
   if i not in at or not len(reach(points,*site.box[at[i]],far)):continue
   k=site.rows[i][0];grid=(site.cuts,site.mid_cuts)[level].get(k,{}) if len(g)==1 else {}
   for c,(m,lo,hi,count) in enumerate(site.chunks[k][level]):
    if not count:continue
    if m in grid:
     for r,(a,b,_) in enumerate(site.runs(k,c,grid[m],level)):parts[(m,c,r)].append(site.world(i,a,b))
    else:parts[m if len(g)>1 else (m,c)].append(site.world(i,lo,hi))
  for m,boxes in parts.items():
   b=np.array(boxes);result.append((n,m,b[:,0].min(0),b[:,1].max(0)))
 return result

def gaps(points,boxes):
 """Distance from every lamp to every box, [box, lamp]."""
 if not boxes:return np.zeros((0,len(points)))
 lo=np.array([b[2] for b in boxes]);hi=np.array([b[3] for b in boxes])
 return np.linalg.norm(np.maximum(lo[:,None]-points,0)+np.maximum(points-hi[:,None],0),axis=2)

def lit(site,groups,points,radius,level=0):
 """Lamps reaching each shape, with one radius or one per lamp."""
 radius=np.broadcast_to(np.asarray(radius,float),(len(points),))
 found=shapes(site,groups,points,radius,level);d=gaps(points,found)
 counts=(d<=radius).sum(1)
 return [(n,m,int(c)) for (n,m,_,_),c in zip(found,counts) if c]

def radii(site,groups,points,pol):
 """Proposed radius per lamp, in metres: the largest at most radius that leaves no near shape reached by more than
 limit lamps, never below floor. A shape that a lamp touches inside the floor stays over and is reported."""
 r=np.full(len(points),pol['radius']/UNIT);least=pol['floor']/UNIT;limit=pol['limit']
 found=shapes(site,groups,points,r);d=gaps(points,found)
 for step in range(100):
  changed=False
  for k in np.flatnonzero(((d<=r).sum(1))>limit):
   near=[l for l in np.argsort(d[k],kind='stable') if d[k,l]<=r[l]]
   for l in near[limit:]:
    # Stop just short of the box, unless that is under the floor.
    new=max(least,d[k,l]-1e-3)
    if new<r[l]-1e-9:r[l]=new;changed=True
  if not changed:break
 return r

def shadows(points,r,cap):
 """Shadow-casting proposals: the widest lamps first, while no lamp position is reached by more than cap casters."""
 chosen=np.zeros(len(points),bool)
 d=np.linalg.norm(points[:,None]-points[None],axis=2) if len(points) else np.zeros((0,0))
 for l in sorted(range(len(points)),key=lambda l:(-r[l],l)):
  trial=chosen.copy();trial[l]=True
  if ((d<=r[None,:])&trial[None,:]).sum(1).max()<=cap:chosen=trial
 return chosen

def economies(site,groups,pol,points,radius=None):
 """Offline counts the export cannot change by merging. Each is reported and budgeted, none is a frame time."""
 try:
  from finish import substrate
 except ImportError:
  def substrate(m):return m
 rows,lib=site.rows,site.lib
 pairs=defaultdict(lambda:[set(),set()]);blocks=Counter();boxes=0;cut=0;widest=0
 for g in groups:
  hulls=sum(len(lib[rows[i][0]]['hulls']) for i in g if rows[i][0] not in consolidate.LAND)
  boxes+=hulls;widest=max(widest,hulls)
  for i in g:
   k=rows[i][0]
   if k not in site.chunks:continue
   cell=tuple(site.cell(rows[i][1:3]))
   for level in (0,1):
    for m,_,_,n in site.chunks[k][level]:
     if not n:continue
     pairs[cell][level].add(substrate(m))
     if m in ('leafcards','ricecards'):cut+=n//3
     if level:blocks[tuple(c//4 for c in cell)]+=n//3
 small=pol['lod']['smallUnits']/UNIT;bare=[];needless=[]
 used=Counter(r[0] for r in rows)
 for k in sorted(site.chunks):
  lo,hi=site.local(k) if any(n for l in site.chunks[k] for *_,n in l) else (np.zeros(3),np.zeros(3))
  size=float(np.linalg.norm(hi-lo));far=any(n for *_,n in site.chunks[k][1])
  if not far and size>=small:bare.append([k,used[k],round(size*UNIT)])
  if far and size<small:needless.append([k,used[k],round(size*UNIT)])
 growth=[]
 at={i:j for j,i in enumerate(site.ids)}
 for g in groups:
  members=[at[i] for i in g if i in at]
  if len(members)<2:continue
  b=site.box[members];whole=np.linalg.norm(b[:,1].max(0)-b[:,0].min(0))
  growth.append(float(whole/np.linalg.norm(b[:,1]-b[:,0],axis=1).max()))
 cells=sorted(pairs,key=lambda c:-len(pairs[c][0]|pairs[c][1]))
 cap=pol['near']['pieceTriangles']
 weight={k:sum(n for *_,n in site.chunks[k][0])//3 for k in site.chunks}
 heavy=sorted(((weight[k]*used[k],k,used[k],weight[k]) for k in weight if weight[k]>cap),reverse=True)
 placed=sum(weight[k]*used[k] for k in weight)
 shadow=pol['lights']['shadows']
 radius=np.full(len(points),pol['lights']['radius']/UNIT) if radius is None else np.asarray(radius,float)
 return dict(
  collision=dict(boxes=boxes,triangles=12*boxes,mostInOneMesh=widest,note='Oriented boxes only. No triangle collision is written.'),
  texturePairs=dict(cells=len(pairs),most=len(pairs[cells[0]][0]|pairs[cells[0]][1]) if cells else 0,
   perCell=[dict(cell=list(map(int,c)),near=len(pairs[c][0]),distant=len(pairs[c][1]),distantOnly=sorted(pairs[c][1]-pairs[c][0])) for c in cells[:12]]),
  # The distant tier is the explorer's and renderer's far cut. Object LOD comes from the massing below.
  distant=dict(midTierLod4Blocks={','.join(map(str,map(int,b))):n for b,n in sorted(blocks.items())},midTierMost=max(blocks.values(),default=0),
   largeWithoutDistant=bare,smallWithDistant=len(needless)),
  cutoutTriangles=cut,
  nearStock=dict(pieceTriangles=cap,piecesOver=len(heavy),placedShare=round(sum(h[0] for h in heavy)/placed,4) if placed else 0.,
   heaviest=[dict(piece=k,placements=n,triangles=t,placedTriangles=total) for total,k,n,t in heavy[:12]]),
  bounds=dict(groups=len(growth),medianGrowth=float(np.median(growth)) if growth else 1.,mostGrowth=max(growth,default=1.)),
  lamps=dict(count=len(points),radiusUnits=pol['lights']['radius'],shadowCap=shadow,
   crowded=int(((np.linalg.norm(points[:,None]-points[None],axis=2)<=radius[None,:]).sum(1)>shadow).sum()) if len(points) else 0))

def cut_mid(site,single,points,radius,policy):
 """Reuse near lamp proposals. Choose one grid per material for every instance of its stock."""
 grids=policy.get('midCut',[])
 if not isinstance(grids,list) or any(type(n)!=int or n<2 for n in grids):
  raise ValueError('lights.midCut must list grid sizes of at least two')
 if not grids or not len(points):return
 limit=policy['limit']
 crowded=defaultdict(list)
 for i,(m,c),n in lit(site,single,points,radius,1):
  if n>limit:crowded[site.rows[i][0],m,c].append(i)
 for (k,m,c),indices in crowded.items():
  # Bounds of cells are subsets of the full part. Instances already below the cap remain clear.
  if len({e[0] for e in site.lib[k]['1']})!=len(site.lib[k]['1']):continue
  for grid in sorted(set(grids)):
   cells=site.runs(k,c,grid,1)
   if all(len(reach(points,*site.world(i,a,b),radius))<=limit for i in indices for a,b,_ in cells):
    site.mid_cuts.setdefault(k,{})[m]=grid
    break

def plan(site,pol,views,motifs=None):
 """Group, then split every group that makes a camera worse or newly crowds a shape with lamps."""
 rows,lib=site.rows,site.lib
 site.cuts.clear();site.mid_cuts.clear()
 for i,row,_ in lamp_sockets(site,pol['lights']):
  if row[0] in pol['lights'].get('roles',{}) and row[0] not in pol['separate']:
   raise ValueError('Keep explicit emitter host separate: '+row[0])
 groups=consolidate.assemble(rows,lib,list(site.anchor),pol['limit'],pol['span'],separate=pol['separate'],motifs=motifs,
                             member=pol['member'],dense=pol['dense'],total=pol['total'])
 groups=sorted(groups,key=min)
 single=[[i] for i in range(len(rows))]
 mb,mc,_=site.table(single)
 before=view_cost(site,mb,mc,views) if views else np.zeros((0,2))
 points=lamps(site,pol['lights']);uniform=pol['lights']['radius']/UNIT;limit=pol['lights']['limit']
 # Lamps keep the proposed radii on the modular shapes, and packing must not crowd any merged shape beyond them.
 radius=radii(site,single,points,pol['lights']) if len(points) else np.zeros(0)
 planning=lit(site,single,points,uniform) if len(points) else []
 uncut=lit(site,single,points,radius) if len(points) else []
 # A large unmerged part still over the limit is cut into grid cells, one shape each: the smallest grid that brings
 # every cell within the limit, else the one with the fewest lamps on a cell. Then the radii are proposed again.
 floor=pol['lights']['floor']/UNIT
 for n,key,count in uncut:
  if count<=limit or not pol['lights']['cut']:continue
  i=single[n][0];k=rows[i][0];m,c=key
  if len({e[0] for e in lib[k]['0']})!=len(lib[k]['0']):continue
  best=(count,None)
  for grid in pol['lights']['cut']:
   boxes=[(0,0,*site.world(i,a,b)) for a,b,_ in site.runs(k,c,grid)]
   # Judged at the floor radius, the shortest reach the radii proposed next can give each lamp.
   most=int((gaps(points,boxes)<=floor).sum(1).max())
   if most<best[0]:best=(most,grid)
   if most<=limit:break
  if best[1]:site.cuts.setdefault(k,{})[m]=max(best[1],site.cuts.get(k,{}).get(m,0))
 if site.cuts:radius=radii(site,single,points,pol['lights'])
 cut_mid(site,single,points,radius,pol['lights'])
 base=lit(site,single,points,radius) if len(points) else []
 split=Counter();first=None
 at={i:j for j,i in enumerate(site.ids)}
 for step in range(40):
  drop=set()
  for n,m,count in lit(site,groups,points,radius) if len(points) else ():
   if count>limit and len(groups[n])>1:drop.add(n)
  if pol['lights'].get('midCut') and len(points):
   for n,m,count in lit(site,groups,points,radius,1):
    if count>limit and len(groups[n])>1:drop.add(n)
  split['lights']+=len(drop)
  pb,pc,owners=site.table(groups)
  index={min(g):n for n,g in enumerate(groups)}
  if views and not drop:
   after=view_cost(site,pb,pc,views)
   room=allowed(before,pol['view'])
   bad=after-before>room
   if first is None:first=after
   hot=set(np.flatnonzero(bad.any(1)).tolist())
   if hot:
    _,pm=view_cost(site,pb,pc,views,hot);_,mm=view_cost(site,mb,mc,views,hot)
    owner=np.zeros(len(site.ids),int)
    for j,g in enumerate(owners):
     for i in g:
      if i in at:owner[at[i]]=j
    for v in sorted(hot):
     for k in (0,1):
      if not bad[v,k]:continue
      gain=pm[v][:,k]-np.bincount(owner,weights=mm[v][:,k],minlength=len(owners))
      excess=after[v,k]-before[v,k]-room[v,k]
      for j in np.argsort(-gain,kind='stable'):
       if excess<0 or gain[j]<=0:break
       if len(owners[j])>1:drop.add(index[min(owners[j])]);excess-=gain[j]
    split['views']+=len(drop)
  if not drop:break
  groups=sorted([g for n,g in enumerate(groups) if n not in drop]+[[i] for n in drop for i in groups[n]],key=min)
 else:raise ValueError('Packing repair did not settle')
 pb,pc,_=site.table(groups)
 after=view_cost(site,pb,pc,views) if views else before
 return groups,dict(before=before,after=after,first=before if first is None else first,split=dict(split),
                    lit=dict(planning=planning,uncut=uncut,modular=base,packed=lit(site,groups,points,radius) if len(points) else []),
                    points=points,radius=radius)

def spread(values):
 return np.percentile(values,[50,95,100],axis=0).T.tolist() if len(values) else [[0,0,0],[0,0,0]]

def measure(site,groups,pol,views,trace):
 """One comparable summary for review, transfer and the recorded budget."""
 rows,lib=site.rows,site.lib
 single=[[i] for i in range(len(rows))]
 keep=consolidate.protected(lib,separate=pol['separate'],motifs=trace.get('motifs'))
 doors=reservations.door_roles(dict(layout=rows,pieces=lib))
 def totals(part):
  _,c,owners=site.table(part,cut=part is groups)
  return dict(references=len(owners),nearTriangles=int(c[:,0].sum()),nearShapes=int(c[:,1].sum()),
              distantTriangles=int(c[:,2].sum()),distantShapes=int(c[:,3].sum()))
 limit=pol['lights']['limit']
 over={name:[c for _,_,c in trace['lit'][name] if c>limit] for name in ('planning','uncut','modular','packed')}
 points,radius=trace['points'],trace['radius']
 eco=economies(site,groups,pol,points,radius)
 lamprows=[(i,row) for i,row,_ in lamp_sockets(site,pol['lights'])]
 if len(lamprows)!=len(points):raise ValueError('Light selection changed after planning')
 cast=shadows(points,radius,pol['lights']['shadows'])
 proposals=[dict(row=i,piece=r[0],section=r[5],position=[round(float(c)*UNIT,2) for c in p],radiusUnits=round(float(q)*UNIT,1),shadow=bool(c))
            for (i,r),p,q,c in zip(lamprows,points,radius,cast)]
 lod,candidates=objectlod.blocks(site.stock,rows,site.anchor,pol['lod'],groups)
 variants=Counter();stored=0
 for g in groups:
  if len(g)<2:continue
  key=consolidate.signature(rows,g)
  # A repeated arrangement stores its near triangles once.
  if key not in variants:stored+=sum(n for i in g for _,_,n in lib[rows[i][0]]['0'])//3
  variants[key]+=1
 delta=trace['after']-trace['before']
 bad=worse(trace['before'],trace['after'],pol['view'])
 names=list(views)
 order=np.argsort(-delta[:,1],kind='stable')[:8] if len(names) else []
 result=dict(
  policy={k:v for k,v in pol.items() if k!='budget'},anchor=site.anchor.tolist(),
  modular=totals(single),packed=totals(groups),
  groups=dict(merged=sum(len(g)>1 for g in groups),members=sum(len(g) for g in groups if len(g)>1),largest=max(map(len,groups),default=1),
              sharedMeshes=len(variants),repeatedPlacements=sum(variants.values())-len(variants),addedStoredTriangles=int(stored),split=trace['split']),
  independent=dict(Counter(r[0] for r in rows if r[0] in keep and r[0] not in consolidate.LAND).most_common()),
  doors=sum(r[0] in doors for r in rows),
  sockets=dict(Counter(s[0] for r in rows for s in lib[r[0]].get('sockets',())).most_common()),
  cameras=dict(count=len(names),order='[median, 95th, most] of [triangles, shapes]',
   modular=spread(trace['before']),unrepaired=spread(trace['first']),packed=spread(trace['after']),
   fewerShapes=int((delta[:,1]<0).sum()),moreShapes=int((delta[:,1]>0).sum()),moreTriangles=int((delta[:,0]>0).sum()),
   worse=int(bad.any(1).sum()),
   worst=[dict(view=names[v],shapes=[int(trace['before'][v,1]),int(trace['after'][v,1])],
               triangles=[int(trace['before'][v,0]),int(trace['after'][v,0])]) for v in order if delta[v,1]>0],
   scope='4:3 frustum on axis-aligned boxes, near stock in the 5x5 cells round the eye and distant stock beyond. No occlusion, fade, terrain, actors, shadows or timing.'),
  lights=dict(limit=limit,planningShapesOver=len(over['planning']),uncutShapesOver=len(over['uncut']),
              modularShapesOver=len(over['modular']),packedShapesOver=len(over['packed']),
              most=[max(over[k],default=0) for k in ('planning','uncut','modular','packed')],
              order='[uniform planning radius, proposed radii before cuts, proposed radii on modular shapes with cuts, on packed shapes]',
              cuts={k:dict(v) for k,v in sorted(site.cuts.items())},
              cutShapes=int(site.table(single,cut=True)[1][:,1].sum()-site.table(single,cut=False)[1][:,1].sum()),
              shortened=int((radius<pol['lights']['radius']/UNIT-1e-9).sum()),atFloor=int((radius<=pol['lights']['floor']/UNIT+1e-9).sum()),
              shadowCasters=int(cast.sum()),proposals=proposals,**eco.pop('lamps')),
  objectLod=dict(candidates=len(candidates),levels=lod,
   scope='k-DOP massing of every static over smallUnits in the frame of its packed model, staged as <model>_lod_0.nif (LOD4) and _lod_1.nif (LOD8). Block totals by placement position.'),
  **eco)
 if pol['lights'].get('midCut'):
  mid=lit(site,groups,points,radius,1) if len(points) else []
  result['lights'].update(midCuts={k:dict(v) for k,v in sorted(site.mid_cuts.items())},
   midShapesOver=sum(n>limit for _,_,n in mid),
   midCutShapes=int(site.table(single,cut=True)[1][:,3].sum()-site.table(single,cut=False)[1][:,3].sum()))
 packed=result['packed']
 result['metrics']=dict(references=packed['references'],nearShapes=packed['nearShapes'],nearTriangles=packed['nearTriangles'],
  distantShapes=packed['distantShapes'],distantTriangles=packed['distantTriangles'],
  viewShapes95=result['cameras']['packed'][1][1],viewTriangles95=result['cameras']['packed'][0][1],
  collisionBoxes=result['collision']['boxes'],texturePairsCell=result['texturePairs']['most'],
  lod4BlockTriangles=lod[0]['worst'],lod8BlockTriangles=lod[1]['worst'] if len(lod)>1 else 0,shapesOverLightLimit=len(over['packed']))
 return result

def gates(result,pol,site,groups,motifs=None):
 """Every reason this build must not ship packed, as text."""
 rows,lib=site.rows,site.lib
 keep=consolidate.protected(lib,separate=pol['separate'],motifs=motifs)
 doors=reservations.door_roles(dict(layout=rows,pieces=lib))
 fails=[]
 if sorted(i for g in groups for i in g)!=list(range(len(rows))):fails.append('groups do not hold every placement once')
 for g in groups:
  if len(g)<2:continue
  if any(rows[i][0] in keep or rows[i][0] in doors for i in g):fails.append(f'independent stock merged at row {g[0]}')
  if len({(rows[i][5],*consolidate.cell(rows[i],list(site.anchor))) for i in g})>1:fails.append(f'group at row {g[0]} crosses a cell or section')
 if result['cameras']['worse']:fails.append(f"{result['cameras']['worse']} cameras are worse than modular")
 if result['lights'].get('midShapesOver',0):fails.append('mid shapes exceed the light limit')
 if result['lights']['packedShapesOver']>result['lights']['modularShapesOver']:fails.append('packing put more shapes over the light limit')
 if result['lights']['most'][2]>result['lights']['most'][1]:fails.append('lamp cuts put more lamps on a shape')
 for level in result['objectLod']['levels']:
  if not level['fits']:fails.append(f"LOD{level['level']} block holds {level['worst']} triangles, over the {level['budget']} budget even as boxes")
 for key in ('nearTriangles','distantTriangles'):
  if result['packed'][key]!=result['modular'][key]:fails.append(key+' changed')
 for key,record in pol['budget'].items():
  if result['metrics'][key]>record*(1+pol['tolerance'])+1e-9:
   fails.append(f"budget {key} {result['metrics'][key]:g} exceeds the recorded {record:g} by more than {pol['tolerance']:.0%}")
 return fails

def survey(root,anchor,pol,cameras=None):
 site=Site(root,anchor)
 folder=Path(root)/'survey' if cameras is None else Path(cameras)
 views=budget.cameras(folder) if (folder/'views.json').is_file() else door_views(site)
 motifs=json.loads((Path(root)/'plans/motifs.json').read_text()) if (Path(root)/'plans/motifs.json').is_file() else None
 groups,trace=plan(site,pol,views,motifs)
 trace['motifs']=motifs
 result=measure(site,groups,pol,views,trace)
 result['fails']=gates(result,pol,site,groups,motifs)
 return site,groups,views,trace,result

def save(result,views,trace,folder):
 folder.mkdir(parents=True,exist_ok=True)
 lamp=dict(result['lights'])
 (folder/'lamps.json').write_text(json.dumps(dict(note='Proposals for the downstream light records: radius in game units and whether to cast shadows. Nothing here is a game record.',
   limit=lamp['limit'],radiusUnits=lamp['radiusUnits'],shadowCap=lamp['shadowCap'],lamps=lamp['proposals']),indent=1)+'\n')
 result=dict(result,lights={k:v for k,v in lamp.items() if k!='proposals'})
 (folder/'pack.json').write_text(json.dumps(result,indent=1)+'\n')
 with (folder/'pack-views.csv').open('w') as f:
  w=csv.writer(f);w.writerow('view modularTris modularShapes packedTris packedShapes deltaTris deltaShapes'.split())
  for name,a,b in zip(views,trace['before'].astype(int).tolist(),trace['after'].astype(int).tolist()):
   w.writerow([name,*a,*b,b[0]-a[0],b[1]-a[1]])

def report(result):
 m,p,c=result['modular'],result['packed'],result['cameras']
 print(f"pack: references {m['references']} -> {p['references']}, near shapes {m['nearShapes']} -> {p['nearShapes']}, "
       f"distant shapes {m['distantShapes']} -> {p['distantShapes']}, {result['groups']['merged']} groups, split {result['groups']['split']}")
 print(f"pack: {c['count']} cameras, median shapes {c['modular'][1][0]:g} -> {c['packed'][1][0]:g}, 95th {c['modular'][1][1]:g} -> {c['packed'][1][1]:g}, "
       f"95th triangles {c['modular'][0][1]:g} -> {c['packed'][0][1]:g}, worse {c['worse']}")
 l=result['lights']
 print(f"pack: shapes over {l['limit']} lamps {l['planningShapesOver']} at a uniform {l['radiusUnits']} units (most {l['most'][0]}), "
       f"{l['modularShapesOver']} modular and {l['packedShapesOver']} packed with proposed radii (most {l['most'][2]}), {l['shortened']} lamps shortened, {l['shadowCasters']} shadow casters")
 for level in result['objectLod']['levels']:
  print(f"pack: object LOD{level['level']} worst block {level['worst']} of {level['budget']} triangles, [planes, depth, kinds] {level['massing']}")
 for line in result['fails']:print('PACK FAILED:',line,file=sys.stderr)

def mesh_folder(namespace):
 """Packed meshes live under the mod's folder for the site namespace (gideon -> Data/meshes/Argonia/Gideon)."""
 return Path('Data/meshes/Argonia',namespace.capitalize())

EVIDENCE=('nav-collision.json','nav-render.json','direct-collision.json','direct-render.json','support.json','texels.csv')

def stage(out,anchor,pol,*,namespace='gideon',meshes=None,adopt=False,cameras=None,exporter=None):
 """Write, export and read back the packed site. Any difference raises before anything is replaced."""
 import packcheck
 out=Path(out).resolve();packed=mesh_folder(namespace);meshes=Path(meshes or packed)
 site,groups,views,trace,result=survey('.',anchor,pol,cameras)
 save(result,views,trace,Path('Review'))
 report(result)
 if result['fails']:raise SystemExit('Packing gate failed. See Review/pack.json')
 consolidate.run(out,list(anchor),pol['limit'],pol['span'],separate=pol['separate'],motifs=trace['motifs'],groups=groups,cuts=site.cuts,mid_cuts=site.mid_cuts)
 if exporter is None:
  def exporter(folder):
   # The export runs inside the new folder, so relative reader paths must be resolved here.
   paths=os.pathsep.join(str(Path(p).resolve()) for p in os.environ.get('PYTHONPATH','').split(os.pathsep) if p)
   env={**os.environ,'MESH_OUT':str(packed),'PYTHONPATH':paths}
   subprocess.run([sys.executable,str(Path(__file__).with_name('export.py').resolve()),'--namespace',namespace],cwd=folder,env=env,check=True)
 exporter(out)
 try:
  check=packcheck.run(out,None,root=meshes)
 except (AssertionError,ValueError,KeyError,OSError) as error:
  raise SystemExit(f'PACK FAILED: readback differs from the modular export: {error!r}')
 for key in ('boxes','sockets','triangles0','triangles1'):
  if check['before'][key]!=check['after'][key]:raise SystemExit('PACK FAILED: '+key+' changed')
 result['readback']=dict(verified=check['verified'],before=check['before'],after=check['after'],units=check['units'])
 import export
 writer=Path(os.environ.get('NIF_WRITER',export.writer))
 if writer.is_file():
  lod=objectlod.stage(site.stock,site.rows,groups,json.loads((out/'atlas/city.json').read_text()),result['objectLod']['levels'],
                      pol['lod']['smallUnits'],out/'LOD/meshes'/Path(*meshes.parts[2:]),writer)
  (out/'LOD').mkdir(exist_ok=True);(out/'LOD/lod.json').write_text(json.dumps(lod,indent=1)+'\n')
  result['objectLod']['staged']={k:v for k,v in lod.items() if k!='meshes'}
  print(f"pack: object LOD {lod['models']} models, {lod['files']} files read back, triangles {lod['triangles']}")
 else:
  result['objectLod']['staged']=dict(skipped=f'no NIF writer at {writer}')
  print('pack: object LOD not written, no NIF writer',file=sys.stderr)
 save(result,views,trace,out/'Review')
 shutil.copyfile(out/'Review/pack.json','Review/pack.json')
 shutil.copyfile(out/'Review/lamps.json','Review/lamps.json')
 for name in EVIDENCE:
  if Path('Review',name).is_file():shutil.copyfile(Path('Review',name),out/'Review'/name)
 if adopt:
  # A staging root is rebuilt for every transfer, so its modular layout only needs to stay inspectable.
  old=Path('modular');old.mkdir()
  for name in ('atlas/city.json','atlas/city0.bin','atlas/city1.bin','survey/placements.json','survey/reservations.json','Review/readback.csv'):
   (old/Path(name).parent).mkdir(exist_ok=True)
   Path(name).rename(old/name);(out/name).rename(name)
  for name in ('survey/groups.json','Review/packcheck.json','Review/packing.json','Review/pack-views.csv'):
   shutil.copyfile(out/name,name)
  meshes.rename(old/'meshes');(out/packed).rename(meshes)
  if (out/'LOD').is_dir():
   if Path('LOD').exists():shutil.rmtree('LOD')
   (out/'LOD').rename('LOD')
 print('pack: readback verified',json.dumps(check['verified']))
 return result

if __name__=='__main__':
 cli=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
 cli.add_argument('output',nargs='?',type=Path)
 cli.add_argument('--check',action='store_true',help='plan, count and gate without writing meshes')
 cli.add_argument('--anchor',type=float,nargs=2,help='world x y of the site in game units. Defaults to the downstream anchor of --namespace when ../project exists, else 0 0')
 cli.add_argument('--policy',type=Path,help='alternate policy file')
 cli.add_argument('--cameras',type=Path,help='directory with views.json and optional checks.json')
 cli.add_argument('--namespace',default=os.environ.get('SITE_NAMESPACE','gideon'),help='site namespace (default SITE_NAMESPACE, set by transfer.sh, else gideon): the downstream place id for the default anchor, reservation IDs and the mesh folder Data/meshes/Argonia/<Namespace>')
 cli.add_argument('--meshes',type=Path,default=Path(os.environ['MESH_OUT']) if 'MESH_OUT' in os.environ else None,help='modular mesh folder written by export.py (default Data/meshes/Argonia/<Namespace>)')
 cli.add_argument('--adopt',action='store_true',help='replace this staging root with the verified pack')
 cli.add_argument('--record',action='store_true',help='print the budget block for the city policy file')
 args=cli.parse_args()
 if not __debug__:raise RuntimeError('Packing checks require Python assertions')
 if args.check==bool(args.output):cli.error('Give either --check or an output folder')
 pol=policy(args.policy)
 anchor=args.anchor
 if anchor is None:
  try:
   import stage as registered
   anchor=registered.anchor(args.namespace)[:2].tolist()
  except Exception as error:
   # Cells, and so groups, follow the anchor. A new site is its own origin.
   print(f'pack: no registered anchor ({error!r}). Using 0 0',file=sys.stderr)
   anchor=[0,0]
 if args.check:
  site,groups,views,trace,result=survey('.',anchor,pol,args.cameras)
  save(result,views,trace,Path('Review'))
  report(result)
  if args.record:print(json.dumps(dict(budget=result['metrics']),indent=1))
  if result['fails']:raise SystemExit(1)
 else:
  stage(args.output,anchor,pol,namespace=args.namespace,meshes=args.meshes,adopt=args.adopt,cameras=args.cameras)
