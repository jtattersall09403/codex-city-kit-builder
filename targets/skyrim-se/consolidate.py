"""Pack static SSE assemblies into a NEW directory. Run from a built city root.

python src/consolidate.py ../trial --anchor -242503.7 -450.6 --export
python src/packcheck.py ../trial

For repeated clean runs supply --repeat-stock KEY --step DX DY DZ --batch 2
and any additional --also-anchor X Y offsets. Review the static for independent
uses, lights and culling before replacing references. This mode preserves the
unrelated kit and bypasses automatic weighting and span selection.

Supply --batch-stock KEY once per reviewed static for weighted grouping
within an explicit list. Tune --span and --limit against instrumented views.
Review reference migration separately. Merge only before plugin registration.

Keep dynamic marks, banners and their rails separate. With a local
plans/motifs.json, historical carriers and proposed attachment stock are
also excluded. --motifs PATH overrides it. Pass --separate KEY for other
replaceable items in a custom kit. These protections apply in both modes.

Use the actual stage.py site anchor. A lower --limit favours smaller mesh payload.
Rerun after changing the atlas, anchor or placement transforms. The input kit,
interactive order and material files are untouched. No game archives required.
"""
from collections import Counter, defaultdict
from itertools import combinations
from math import ceil, cos, floor, sin
from pathlib import Path
import argparse, hashlib, json, os, re, shutil, subprocess, sys
import numpy as np

from reservations import NO_MESH as LAND, BAYS
KEEP=LAND|set(BAYS)|{'Leaf','Hatch','Casement','WallLamp','GuildBoard',
           'Medallion','ReedSign','Ivy','Creeper','Standard','RimBanner','RimValance',
           'Shade','Lily','DucalGate','DucalPlain','DucalBase','WritFrame','SessionBell'}

def protected(lib,*,separate=(),motifs=None):
 # Replacement, historical attribution and mounting all need carrier IDs.
 if isinstance(separate,str):raise ValueError('Use an iterable of stock keys')
 separate=set(separate)
 if separate-lib.keys():
  raise ValueError('Expected existing separate stock keys')
 keys=KEEP|separate
 for k,piece in lib.items():
  if k.startswith(('Mark','Lane','Yard')) or any(
      s[0] in ('banner','through-bolt','hacked-arms')for s in piece.get('sockets',())):
   keys.add(k)
 if motifs is not None:
  for key in motifs.get('protected',()):keys.add(key)
  for row in motifs['records']:
   for k in row['exterior']:
    if k.endswith('*'):keys.update(n for n in lib if n.startswith(k[:-1]))
    else:keys.add(k)
   if 'attachment' in row:keys.add(row['attachment']['piece'])
 return keys

SOIL_MESSAGE = ('Merged static assemblies cannot recover their members’ local soil fields. '
                'Use SOILING=0 for a clean assembly export or SOILING=1 with export.py '
                'on the original unmerged atlas.')

def require_local_frame(key,info):
 # Older atlases used the same reserved Fixed name, without the marker.
 if info.get('mergedStatic') or re.fullmatch(r'Fixed[0-9a-f]{16}',key):
  raise ValueError(SOIL_MESSAGE+' Piece '+key)

def cell(row,origin):
 return tuple(floor(round(q*70+b,4)/4096) for q,b in zip(row[1:3],origin))

def rotation(a):
 return np.array([[cos(a),-sin(a),0],[sin(a),cos(a),0],[0,0,1]])

def signature(rows,group):
 # Compare in the first member's local frame. A repeated pattern may face
 # another direction. Only the matching keys are rounded, never the geometry.
 _,x,y,z,a,*_=rows[group[0]]
 c,s=cos(a),sin(a)
 result=[]
 for i in group:
  k,X,Y,Z,A,_,u,v,w=rows[i]
  result.append([k,u,v,w,round((X-x)*c+(Y-y)*s,8),round((Y-y)*c-(X-x)*s,8),
                 round(Z-z,8),round(cos(A-a),10),round(sin(A-a),10)])
 return tuple(map(tuple,result))

def assemble(rows,lib,origin,limit,span,*,separate=(),motifs=None,member=7000,dense=1300,total=75000):
 """Prefer nearby, repeated pairs sharing materials. Recompute costs after each pass.

 member and dense cap a candidate's triangles and its triangles per shape.
 total caps a group.
 """
 keep=protected(lib,separate=separate,motifs=motifs)
 # Every door stays its own reference, a swing leaf found on its frame's socket included.
 from reservations import door_roles
 doors=door_roles(dict(layout=rows,pieces=lib))
 bins=defaultdict(list)
 groups={i:[i] for i in range(len(rows))}
 def stats(g):
  mat=Counter();h=0
  for j in g:
   piece=lib[rows[j][0]];h+=len(piece['hulls'])
   for m,p,n in piece['0']:mat[m]+=n
  return sum(mat.values())//3,h,sum(ceil(n/60000) for n in mat.values())
 for i,row in enumerate(rows):
  k,g=row[0],row[5]
  # Separate registration offsets can shift Watch. Keep it individually staged.
  if k in keep or k in doors or g.startswith('Watch'):continue
  t,_,n=stats([i])
  if t>member or t>dense*n:continue
  bins[g,cell(row,origin)].append(i)
 def info(g):
  return (*stats(g),signature(rows,g),[min(rows[j][l] for j in g) for l in (1,2,3)],
          [max(rows[j][l] for j in g) for l in (1,2,3)])
 for step in range(24):
  indices={j:info(groups[j]) for ids in bins.values() for j in ids if j in groups}
  counts=Counter(o[3] for o in indices.values())
  choices=defaultdict(list)
  for ids in bins.values():
   for i,j in combinations([i for i in ids if i in groups],2):
    t,h,n,key,p,q=indices[i];T,H,N,K,P,Q=indices[j]
    if t+T>total or h+H>86:continue
    diam=max(max(b,d)-min(a,c) for a,b,c,d in zip(p,q,P,Q))
    if diam>span or (not step and diam>6.5):continue
    choices[key,K,signature(rows,[i,j])].append((i,j,diam))
  def added(i,j,count):
   # Estimate extra stored triangles. Retiring an entire old variant costs
   # nothing. Repeated placements of the proposed new variant cost only once.
   t,_,_,key=indices[i][:4];T,_,_,K=indices[j][:4]
   return t+T-(t if count==counts[key] else 0)-(T if key!=K and count==counts[K] else 0)
  proposals=[]
  for pairs in choices.values():
   i,j,d=pairs[0]
   save=indices[i][2]+indices[j][2]-stats(groups[i]+groups[j])[2]
   if save<1:continue
   score=(added(i,j,len(pairs))+300)*(1+d/18)/(len(pairs)*save)
   if score<=limit:proposals.append((score,pairs,save))
  taken=set()
  for score,pairs,save in sorted(proposals):
   selected=[];seen=set()
   for i,j,d in pairs:
    if i in taken or j in taken or i in seen or j in seen:continue
    selected.append((i,j));seen.update([i,j])
   if not selected:continue
   if added(*selected[0],len(selected))>limit*len(selected)*save:continue
   for i,j in selected:groups[i]+=groups.pop(j)
   taken.update(seen)
  if not taken:break
 return list(groups.values())

def repeat_name(token):
 # Numeric equality must produce the same name despite 1 vs 1.0 and signed zero.
 canonical=[[key,*[float(v) if v else 0. for v in values]] for key,*values in token]
 return 'Fixed'+hashlib.sha256(json.dumps(canonical).encode()).hexdigest()[:16]

def repeated_stock(rows,lib,origin,repeat,step,batch=2,also=(),*,separate=(),motifs=None):
 """Opt-in repeated straight runs of one clean, fixed static.

 step is a local XYZ displacement in metres between adjacent origins.
 An incomplete tail or ambiguous run stays separate. Repeating across a
 cell boundary, a socket, a movable base or a local soil frame is unsafe.
 """
 if repeat not in lib or repeat in protected(lib,separate=separate,motifs=motifs):
  raise ValueError('Choose an existing fixed static without reservations')
 piece=lib[repeat]
 require_local_frame(repeat,piece)
 if piece['sockets'] or any(m in ('leafcards','ricecards','glaze','quarry','amber') for d in ('0','1') for m,_,_ in piece[d]):
  raise ValueError('Keep socket, masked and lamp assets independent')
 if batch not in (2,3) or not piece['0'] or len(piece['hulls'])*batch>86:
  raise ValueError('Expected two or three nonempty pieces within the collision budget')
 if not any(ceil(n*batch/60000)<batch*ceil(n/60000) for m,p,n in piece['0']):
  raise ValueError('No near shape reduction')
 pitch=np.asarray(step,dtype=float)
 if pitch.shape!=(3,) or not np.isfinite(pitch).all() or np.linalg.norm(pitch)<1.e-5:
  raise ValueError('A nonzero local XYZ step in metres is required')
 anchors=[origin,*also]
 bins=defaultdict(list)
 for i,row in enumerate(rows):
  k,x,y,z,a,g,u,v,w=row
  if k!=repeat or g.startswith('Watch'):continue
  if not np.isfinite([x,y,z,a,u,v,w]).all() or min(u,v,w)<=0:raise ValueError('Invalid placement')
  bins[g,a,u,v,w,tuple(cell(row,o) for o in anchors)].append(i)
 choices=defaultdict(list)
 for key,ids in bins.items():
  direction=rotation(key[1])@pitch
  xyz=np.array([rows[i][1:4] for i in ids])
  links={};parents={}
  for j,p in enumerate(xyz):
   hit=np.flatnonzero(np.max(abs(xyz-p-direction),axis=1)<1.e-8)
   if len(hit)>1 or (len(hit) and ids[hit[0]] in parents):
    raise ValueError('Ambiguous run of '+repeat)
   if len(hit):
    links[ids[j]]=ids[hit[0]]
    parents[ids[hit[0]]]=ids[j]
  for i in ids:
   if i in parents:continue
   run=[]
   while True:
    run.append(i)
    if i not in links:break
    i=links[i]
   for j in range(0,len(run)-batch+1,batch):
    group=run[j:j+batch]
    center=np.mean([rows[t][1:4] for t in group],axis=0)
    if tuple(cell([repeat,*center],o) for o in anchors)!=key[-1]:
     raise ValueError('The new centre crosses a registration boundary')
    choices[signature(rows,group)].append(group)
 groups={i:[i] for i in range(len(rows))}
 for token,sets in choices.items():
  if len(sets)<2:continue
  name=repeat_name(token)
  if name in lib:raise ValueError('Assembly name already used '+name)
  for group in sets:
   groups[group[0]]=group
   for i in group[1:]:del groups[i]
 if len(groups)==len(rows):raise ValueError('No complete repeated runs')
 return list(groups.values())

def chunks(n,seams=None,cut=False):
 """Corner ranges of the shapes export.py writes for one material part.

 A merged part breaks only between its members (seams lists their corner
 counts), so each member's vertices weld and take tangents exactly as in its
 own mesh. A member over one shape is cut where its own mesh is cut. A cut
 piece (cut=True) breaks at every seam: each run of its part is a shape."""
 if not seams:return [(s,min(s+60000,n)) for s in range(0,n,60000)]
 if cut:
  out=[];pos=0
  for size in seams:out+=[(pos+a,pos+b) for a,b in chunks(size)];pos+=size
  if pos!=n:raise ValueError('Seams do not cover the part')
  return out
 out=[];start=pos=0
 for size in seams:
  end=pos+size
  if end-start>60000 and pos>start:out.append((start,pos));start=pos
  while end-start>60000:out.append((start,start+60000));start+=60000
  pos=end
 if pos>start:out.append((start,pos))
 if pos!=n:raise ValueError('Seams do not cover the part')
 return out

def shapes(info,level):
 seams=info.get('seams',{}).get(str(level),{})
 return sum(len(chunks(n,seams.get(m),info.get('cut',False))) for m,_,n in info[str(level)])

def cut_order(data,grid,eps=.02):
 """Triangle order and run corner counts that cut one part (N,8 corners) into a grid by grid plan over its own
 extent. Positions, UVs and normals are untouched and triangles keep their order within a run. A run never crosses
 the part's own 60,000-corner shapes, and triangles meeting at a vertex whose faces disagree in tangent frame stay in
 one cell, so every written tangent is the one the whole part had."""
 from scipy.sparse import coo_matrix
 from scipy.sparse.csgraph import connected_components
 t=np.asarray(data,np.float64).reshape(-1,3,8);n=len(t)
 c=t[:,:,:2].mean(1);lo,hi=c.min(0),c.max(0)
 cell=np.clip(((c-lo)/np.maximum(hi-lo,1e-9)*grid).astype(int),0,grid-1);cell=cell[:,0]*grid+cell[:,1]
 shape=np.arange(n)//20000
 # Face tangent and bitangent from positions and UVs.
 e1,e2=t[:,1,:3]-t[:,0,:3],t[:,2,:3]-t[:,0,:3];d1,d2=t[:,1,6:8]-t[:,0,6:8],t[:,2,6:8]-t[:,0,6:8]
 det=d1[:,0]*d2[:,1]-d2[:,0]*d1[:,1];det=np.where(abs(det)<1e-12,1e-12,det)
 frame=np.hstack([(e1*d2[:,1:]-e2*d1[:,1:])/det[:,None],(e2*d1[:,:1]-e1*d2[:,:1])/det[:,None]])
 frame/=np.maximum(np.linalg.norm(frame.reshape(n,2,3),axis=2).repeat(3,1),1e-12)
 # Corners that weld in the export: same position, normal and UV within one shape.
 keys=np.column_stack([np.ascontiguousarray(np.asarray(data,'<f4')).view('<u4').reshape(-1,8),np.repeat(shape,3)])
 _,vertex=np.unique(keys,axis=0,return_inverse=True);vertex=vertex.ravel();owner=np.repeat(np.arange(n),3)
 order=np.argsort(vertex,kind='stable');v,o=vertex[order],owner[order]
 first=np.r_[0,np.flatnonzero(np.diff(v))+1];head=np.repeat(o[first],np.diff(np.r_[first,len(v)]))
 spread=np.zeros(len(first))
 np.maximum.at(spread,np.searchsorted(first,np.arange(len(v)),side='right')-1,np.abs(frame[o]-frame[head]).max(1))
 tight=np.repeat(spread>eps,np.diff(np.r_[first,len(v)]))
 graph=coo_matrix((np.ones(int(tight.sum())),(o[tight],head[tight])),shape=(n,n))
 _,component=connected_components(graph,directed=False)
 # A joined group takes the cell that holds most of it.
 votes=np.zeros((component.max()+1,grid*grid));np.add.at(votes,(component,cell),1)
 cell=votes.argmax(1)[component]
 index=shape*grid*grid+cell
 return np.argsort(index,kind='stable'),[int(r)*3 for r in np.bincount(index) if r]


def costs(rows,lib):
 result=Counter()
 for k,*_ in rows:
  if k in LAND:continue
  result['objects']+=1
  result['boxes']+=len(lib[k]['hulls'])
  result['sockets']+=len(lib[k]['sockets'])
  for d in '01':
   result['shapes'+d]+=shapes(lib[k],d)
   for m,p,n in lib[k][d]:result['triangles'+d]+=n//3
 return result

def batch_plan(rows,lib,origin,keys,limit,span,*,separate=(),motifs=None):
 """Limit automatic grouping to reviewed clean statics. Preserve both cell conventions."""
 if not __debug__:raise RuntimeError('Use Python without -O to check assemblies')
 if os.getenv('SOILING')=='1':raise ValueError(SOIL_MESSAGE)
 if isinstance(keys,str):raise ValueError('Expected an iterable of explicitly reviewed keys')
 chosen=set(keys)
 if not chosen or not chosen<={r[0] for r in rows} or not chosen<=lib.keys():
  raise ValueError('Review only stock used by this assembly')
 if (len(origin)!=2 or not np.isfinite([*origin,limit,span]).all() or limit<=0 or span<=0):
  raise ValueError('Invalid cell anchor or span/weight')
 denied=protected(lib,separate=separate,motifs=motifs)
 for key in sorted(chosen):
  piece=lib[key]
  require_local_frame(key,piece)
  if key in denied or piece.get('sockets') or not piece['0'] or not piece['1']:
   raise ValueError(('Expected independent static stock with both levels and no sockets',key))
  if any(m in ('leafcards','ricecards','glaze','quarry','amber') for d in ('0','1') for m,_,_ in piece[d]):
   raise ValueError(('Keep masked and lamp stock independent',key))
 for key,x,y,z,a,_,u,v,w in rows:
  if key in chosen and (not np.isfinite([x,y,z,a,u,v,w]).all() or min(u,v,w)<=0):
   raise ValueError(('Invalid placement',key))
 groups=assemble(rows,lib,origin,limit,span,separate=lib.keys()-chosen,motifs=motifs)
 def owner(xy):
  return tuple(floor((v*70+b)/4096) for v,b in zip(xy,origin))
 used=set()
 for group in groups:
  if len(group)==1:continue
  pivot=np.mean([rows[i][1:3] for i in group],axis=0)
  for i in group:
   used.add(rows[i][0])
   if owner(rows[i][1:3])!=owner(pivot):
    raise ValueError('Grouping would change placement ownership')
  if repeat_name(signature(rows,group)) in lib:
   raise ValueError('Assembly name already in use')
 if not used:raise ValueError('No eligible material batches. Retain independent references')
 if not used<=chosen:raise ValueError('Attempted to batch unreviewed stock')
 return groups

def run(out,origin,limit=800,span=10,*,painted_export=False,batch_stock=None,repeat=None,step=None,batch=2,also=(),separate=(),motifs=None,groups=None,source='.',cuts=None,mid_cuts=None):
 # pack.py supplies its own checked partition as groups. source is the built site root.
 # cuts (near) and mid_cuts (mid) map kind to {material: grid}. Each cell starts a new shape.
 source=Path(source)
 src=json.loads((source/'atlas/city.json').read_text());lib=src['pieces'];rows=src['layout']
 if groups is not None and (batch_stock is not None or repeat is not None):
  raise ValueError('A supplied partition replaces the narrow modes')
 if batch_stock is not None:
  if repeat is not None:raise ValueError('Choose either weighted batches or fixed repetitions')
  if painted_export:raise ValueError(SOIL_MESSAGE)
  if isinstance(batch_stock,str):raise ValueError('Use an iterable of stock keys')
  batch_stock=tuple(batch_stock)
 if repeat is not None and not __debug__:
  raise RuntimeError('Use Python without -O to check assemblies')
 if repeat is None and (step is not None or also or batch!=2):
  raise ValueError('Repeat options require --repeat-stock')
 if repeat is not None and (painted_export or os.getenv('SOILING')=='1'):
  raise ValueError(SOIL_MESSAGE)
 if motifs is None and (source/'plans/motifs.json').is_file():
  motifs=json.loads((source/'plans/motifs.json').read_text())
 policy=dict(separate=tuple(separate) if not isinstance(separate,str) else separate,motifs=motifs)
 keep=protected(lib,**policy)
 groups=([list(g) for g in groups] if groups is not None else
         batch_plan(rows,lib,origin,batch_stock,limit,span,**policy) if batch_stock is not None else
         assemble(rows,lib,origin,limit,span,**policy) if repeat is None else
         repeated_stock(rows,lib,origin,repeat,step,batch,also,**policy))
 if any(rows[i][0] in keep for g in groups if len(g)>1 for i in g):
  raise ValueError('An independent carrier was merged')
 if sorted(i for g in groups for i in g)!=list(range(len(rows))):
  raise ValueError('Groups must hold every layout row once')
 if painted_export:
  if any(len(g)>1 for g in groups):raise ValueError(SOIL_MESSAGE)
  for row in rows:require_local_frame(row[0],lib[row[0]])
 out=Path(out).resolve();out.mkdir(parents=True,exist_ok=False)
 for p in ['atlas','survey','Review']:(out/p).mkdir()
 read=[np.memmap(f,mode='r',dtype='<f4').reshape(-1,8) if f.stat().st_size else np.empty((0,8),'<f4')
       for f in (source/f'atlas/city{i}.bin' for i in range(2))]
 new=[];pieces={};variants={}
 streams=[(out/f'atlas/city{i}.bin').open('wb') for i in range(2)]
 def write(k,d,m,v):
  pieces[k][str(d)].append([m,streams[d].tell(),len(v)])
  streams[d].write(v.astype('<f4',copy=False).tobytes())
 for group in groups:
  row=rows[group[0]]
  if len(group)==1:
   k=row[0];new.append(row)
   if k in pieces:continue
   pieces[k]={**lib[k],'0':[],'1':[]}
   grids=[(table or {}).get(k,{}) for table in (cuts,mid_cuts)]
   if any(grids):
    for d,grid in enumerate(grids):
     materials=[m for m,_,_ in lib[k][str(d)]]
     if grid and (len(set(materials))!=len(materials) or set(grid)-set(materials)):
      raise ValueError('A cut needs one part per material: '+k+' level '+str(d))
    pieces[k].update(cut=True,seams={'0':{},'1':{}})
   for d,grid in enumerate(grids):
    for m,p,n in lib[k][str(d)]:
     data=read[d][p//32:p//32+n]
     if any(grids):
      if m in grid:
       order,runs=cut_order(data,grid[m]);data=np.asarray(data).reshape(-1,3,8)[order].reshape(-1,8)
      else:runs=[n]
      pieces[k]['seams'][str(d)][m]=runs
     write(k,d,m,data)
   continue
  center=np.mean([rows[i][1:4] for i in group],axis=0)
  yaw=row[4]
  key=signature(rows,group)
  k=variants.setdefault(key,repeat_name(key) if repeat is not None or batch_stock is not None else 'Fixed'+hashlib.sha256(json.dumps(key).encode()).hexdigest()[:16])
  record=[k,*center,yaw,row[5],1,1,1]
  if not all(cell(rows[i],origin)==cell(record,origin) and rows[i][5]==row[5] for i in group):
   raise ValueError('A group crosses a cell or section')
  new.append(record)
  if k in pieces:continue
  pieces[k]=piece={'0':[],'1':[],'hulls':[],'sockets':[],'mergedStatic':True}
  for d in range(2):
   per=defaultdict(list)
   for i in group:
    name,x,y,z,a,_,u,v,w=rows[i];info=lib[name]
    R=rotation(a-yaw);move=rotation(-yaw)@([x,y,z]-center)
    # Match export.py's variant rounding and its oriented bhkBoxShape
    # dimensions even for non-uniform treads, walls and railings.
    scale=np.array([u,v,w]) if u==v==w else np.round([u,v,w],5)
    if d==0:
     for h in info['hulls']:
      basis=np.array(h[6:]).reshape(3,3)
      ext=h[3:6]*np.linalg.norm(np.diag(scale)@basis,axis=0)
      piece['hulls'].append([*(R@(scale*h[:3])+move),*ext,*(R@basis).ravel()])
     for role,X,Y,Z,b in info['sockets']:
      piece['sockets'].append([role,*(R@[X*u,Y*v,Z*w]+move),a+b-yaw])
    for mat,p,n in info[str(d)]:
     base=read[d][p//32:p//32+n]
     data=base.copy();target=base[:,:3]*scale@R.T+move;data[:,:3]=target
     assert np.max(abs(data[:,:3]-target))<.00001
     normal=base[:,3:6]/scale@R.T
     data[:,3:6]=normal/np.linalg.norm(normal,axis=1,keepdims=True)
     per[mat].append(data)
   for mat,parts in sorted(per.items()):
    write(k,d,mat,np.concatenate(parts))
    piece.setdefault('seams',{'0':{},'1':{}})[str(d)][mat]=[len(x) for x in parts]
 # Narrow mode changes only the selected placements. Preserve all unrelated
 # library exports, even when their authored stock has no current placements.
 if repeat is not None or batch_stock is not None:
  for k,entry in lib.items():
   if k==repeat or k in pieces or k in (batch_stock or ()):continue
   pieces[k]={**entry,'0':[],'1':[]}
   for d in range(2):
    for m,p,n in entry[str(d)]:write(k,d,m,read[d][p//32:p//32+n])
 for f in streams:f.close()
 before,after=costs(rows,lib),costs(new,pieces)
 assert len(variants)==len(set(variants.values()))
 for key in ('boxes','sockets','triangles0','triangles1'):assert before[key]==after[key]
 assert [r for r in rows if r[0] in keep]==[r for r in new if r[0] in keep]
 (out/'atlas/city.json').write_text(json.dumps({**src,'pieces':pieces,'layout':new},separators=(',',':')))
 (out/'survey/groups.json').write_text(json.dumps(groups))
 for f in ('views.json','checks.json'):
  if (source/'survey'/f).is_file():shutil.copyfile(source/'survey'/f,out/'survey'/f)
 report=dict(independent=sorted(keep & lib.keys()),origin=list(origin),limit=limit,span=span,clusters=sum(len(g)>1 for g in groups),
             assemblies=len(variants),before=before,after=after,bytes=sum(Path(f.name).stat().st_size for f in streams))
 if batch_stock is not None:
  report['batchStock']=sorted(set(batch_stock))
 if repeat is not None:
  report.update(repeat=repeat,localStep=list(step),batch=batch,otherAnchors=list(also))
 (out/'Review/packing.json').write_text(json.dumps(report,indent=1))
 print(report,flush=True)

if __name__=='__main__':
 cli=argparse.ArgumentParser(description=__doc__)
 cli.add_argument('output')
 cli.add_argument('--anchor',type=float,nargs=2,required=True,help='world x y in game units')
 cli.add_argument('--limit',type=int,default=800,help='weighted extra stored triangles per saved near shape')
 cli.add_argument('--span',type=float,default=10,help='maximum per-axis origin span in metres')
 cli.add_argument('--export',action='store_true')
 cli.add_argument('--batch-stock',action='append',metavar='KEY',help='Restrict weighted grouping to these reviewed clean statics. Repeat for more.')
 cli.add_argument('--repeat-stock',help='Restrict folding to this reviewed static. Use --step. Replaces weighted assembly.')
 cli.add_argument('--step',type=float,nargs=3,help='Local displacement in metres between adjacent instances')
 cli.add_argument('--batch',type=int,default=2,choices=(2,3))
 cli.add_argument('--also-anchor',type=float,nargs=2,action='append',default=[],help='Additional registration XY in game units')
 cli.add_argument('--separate',action='append',default=[],metavar='KEY',help='Keep this stock independent. Repeat for more.')
 cli.add_argument('--motifs',type=Path,help='Alternate motif dossier for historical carriers')
 cli.add_argument('--namespace',default='gideon',help='Reservation site ID for --export')
 args=cli.parse_args()
 run(args.output,args.anchor,args.limit,args.span,
     separate=args.separate,motifs=json.loads(args.motifs.read_text()) if args.motifs else None,
     batch_stock=args.batch_stock,repeat=args.repeat_stock,step=args.step,batch=args.batch,also=args.also_anchor,
     painted_export=args.export and os.environ.get('SOILING')=='1')
 if args.export:
  env={**os.environ,'MESH_OUT':'Data/meshes/Argonia/Gideon'}
  subprocess.run([sys.executable,str(Path(__file__).with_name('export.py').resolve()),'--namespace',args.namespace],cwd=args.output,env=env,check=True)
