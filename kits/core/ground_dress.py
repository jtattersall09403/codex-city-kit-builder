"""Edge fittings for surveyed streets. Measure after baking both geometry streams.

Register ground_fittings.register(lib) before baking. Call place(scene, index,
root/'city0.bin') before serialising the final layout and counting instances.
plan() accepts other metre-based site surveys, a width function and a kit.
The stock pivot sits on the highest point in its padded footprint.
"""
from collections import Counter
from pathlib import Path
import hashlib,json,math
import numpy as np
import shapely as sh

def number(*parts):
 # Independent addressable choices. No dependence on dict order or world pose.
 tag=json.dumps(parts,ensure_ascii=False,separators=(',',':')).encode()
 return (int.from_bytes(hashlib.blake2b(tag,digest_size=6).digest(),'big')+.5)/2**48

def offset(x,y,a,u,d):
 return x+u*math.cos(a)+d*math.sin(a),y+u*math.sin(a)-d*math.cos(a)

def exclusions(site,spaces,layout,walks,width):
 """Named spine, full cartway, entrance fan and standing clearances in metres."""
 for key,line in site['roads'].items():
  yield 'road/'+key,sh.LineString([p[:2] for p in line]),max(1.17,width(key)*.5)
 for key,line in walks.items():
  if line:yield 'walk/'+key,sh.LineString([p[:2] for p in line]) if len(line)>1 else sh.Point(line[0][:2]),1.17
 for zone in spaces:
  yield 'arrival/'+zone['name'],sh.Point(zone['centre'][:2]),1.17
 for h in site['homes']:
  name=h['name']
  if 'bays' in h:
   x,y=h['centre'][:2];w,d=np.array(h['bays'])*1.6
   yield 'house/'+name,sh.Polygon([offset(x,y,h['yaw'],i*w,j*d) for i,j in [(-1,1),(1,1),(1,-1),(-1,-1)]]),.245
  for i,(x,y,z,a) in enumerate(h['doors']):
   yield f'entrance/{name}/{i}',sh.LineString([(x,y),offset(x,y,a,0,3.35)]),1.21
 for i,(key,x,y,z,a,group,*_) in enumerate(layout):
  label=f'{group}/{key}/{i}'
  if key in ('Leaf','Throat','WallFont','StoneSeat','Strongbox','Pronaos'):
   span,depth={'Throat':(3.,5.),'StoneSeat':(1.25,1.65),'WallFont':(1.5,2.6),'Pronaos':(5.5,4.2)}.get(key,(1.17,2.4))
   yield label,sh.LineString([offset(x,y,a,0,-depth if key=='Throat' else 0),offset(x,y,a,0,depth)]),span
  if key.startswith(('Catch','RainShoe','Scupper','Grate','Hatch','SessionBell','WritFrame')):
   yield label,sh.Point(x,y),1.24

def anchors(site,width,seed):
 # X follows the facade or kerb, -Y faces the street. A corner guard
 # needs a real house to protect. A road edge can take only flush stock.
 for h in site['homes']:
  if 'bays' not in h:continue
  w,d=np.array(h['bays'])*3.2
  x,y,z=h['centre']
  for side in range(4):
   a=h['yaw']+side*math.pi/2
   length,depth=(w,d) if side%2==0 else (d,w)
   count=max(1,round(length/2.6))
   for j in range(count):
    slot=f"wall/{h['name']}/{side}/{j}"
    u=((j+.29+.42*number(seed,slot,'u'))/count-.5)*length
    guard=abs(u)>length/2-2 and number(seed,slot,'guard')<.48
    reach=.556 if guard else .826+.27*number(seed,slot,'out')
    yield slot,(*offset(x,y,a,u,depth*.5+reach),z),a,('corner' if guard else 'wall')
 for key,line in site['roads'].items():
  for i,(p,q) in enumerate(zip(line,line[1:])):
   length=math.dist(p[:2],q[:2])
   if length<1.8:continue
   heading=math.atan2(q[1]-p[1],q[0]-p[0])
   for s in (-1,1):
    count=max(1,round(length/3.8))
    for j in range(count):
     slot=f'kerb/{key}/{i}/{s}/{j}'
     t=(j+.16+.68*number(seed,slot,'along'))/count
     x,y,z=(1-t)*np.array(p)+t*np.array(q)
     a=heading+(math.pi if s<0 else 0)
     yield slot,(*offset(x,y,a,0,-width(key)/2-.71-.11*number(seed,slot,'kerb')),z),a,'kerb'

def yard_edges(polygons,spaces,seed):
 # Service drains and inspection covers on the inside of a court or
 # passage. Follow the boundary from its nearest point to the arrival.
 for area,zone in zip(polygons,spaces):
  if zone['kind'] not in ('yard','court','alley'):continue
  for n,poly in enumerate(sh.get_parts(area)):
   if poly.area<9:continue
   loop=sh.orient_polygons(poly,exterior_cw=True).exterior
   start=loop.project(sh.Point(zone['centre'][:2]))
   count=max(1,min(round(loop.length/5),math.ceil(poly.area/32)))
   for j in range(count):
    slot=f"edge/{zone['name']}/{n}/{j}"
    t=start+loop.length*(j+number(seed,slot,'edge'))/count
    l,c,r=[loop.interpolate((t+dt)%loop.length) for dt in (-.48,0,.48)]
    if l.distance(r)<.925:continue
    a=math.atan2(r.y-l.y,r.x-l.x)
    x,y=offset(c.x,c.y,a,0,.74+.42*number(seed,slot,'out'))
    if poly.contains(sh.Point(x,y)):
     yield slot,(x,y,zone['centre'][2]),a,'edge'

def stock(kit,seed,slot,context,zone):
 wet=zone.get('material')=='damp' or any(w in zone.get('purpose','') for w in ('water','drain','runoff','basin'))
 dock=any(w in (zone['name']+' '+zone.get('purpose','')).lower() for w in ('quay','fish','landing','netmaker','offload'))
 weights={'drain':5 if wet or context=='kerb' else 1,'cover':3 if zone['kind'] in ('court','yard') else 1}
 choices=[]
 for key,item in kit.items():
  kind=item['kind']
  if (kind=='guard')!=(context=='corner'):continue
  if key=='QuayScupper' and not dock:continue
  weight=6 if key=='QuayScupper' else weights.get(kind,1)
  choices.append((-math.log(number(seed,slot,key))/weight,key))
 return [k for _,k in sorted(choices)]

def trace_floor(scene,path,points):
 import zones
 z=np.full(len(points),-np.inf);ids=np.full(len(points),-1,int);slopes=np.zeros(len(points))
 for i,hits,heights,nz in zones.trace(scene,path,points):
  take=heights>z[hits]
  k=hits[take];z[k]=heights[take];ids[k]=i;slopes[k]=nz[take]
 # An intervening fixture hides the bed even if a floor lies just below it.
 good=np.array([row[0].startswith(('Yard','Lane')) or row[0]=='Apron' for row in scene['layout']]+[False])
 z[~good[ids]|(slopes<.975)|(np.abs(z-points[:,2])>.67)]=np.nan
 return z,ids

def plan(scene,path,site,spaces,walks,width,kit,*,seed=129,trace=trace_floor):
 """Return a JSON-ready placement ledger. The scene is read-only here."""
 spaces=sorted((v for v in spaces if v['kind']!='arena'),key=lambda v:v['name'])
 polygons=[sh.geometry.shape(v['geometry']).buffer(0) for v in spaces]
 fields=sh.STRtree(polygons)
 blocks=list(exclusions(site,spaces,scene['layout'],walks,width))
 index=sh.STRtree([b[1] for b in blocks])
 search=max((b[2] for b in blocks),default=0)+max(k['radius'] for k in kit.values())+.035
 candidates=[];points=[];reject=Counter()
 for slot,p,a,context in sorted([*anchors(site,width,seed),*yard_edges(polygons,spaces,seed)]):
  xy=sh.Point(p[:2]);areas=fields.query(xy,predicate='within')
  if not len(areas):continue
  area=min(areas);zone=spaces[area]
  nearby=index.query(xy,predicate='dwithin',distance=search)
  room=min([polygons[area].boundary.distance(xy),*(blocks[i][1].distance(xy)-blocks[i][2] for i in nearby)])
  options=[k for k in stock(kit,seed,slot,context,zone) if kit[k]['radius']+.035<=room]
  if not options:
   reject['clearance']+=1;continue
  # Also require an unobstructed passing strip outside a wheel guard.
  if context=='corner':
   bypass=sh.Point(offset(*p[:2],a,0,.94))
   if not polygons[area].covers(bypass.buffer(.61)):
    reject['passing strip']+=1;continue
  for k in options:
   radius=kit[k]['radius']+.035;start=len(points)
   points.append(p)
   for n,f in ((8,.46),(16,1.)):
    for j in range(n):
     t=a+math.tau*j/n
     points.append((p[0]+radius*f*math.cos(t),p[1]+radius*f*math.sin(t),p[2]))
   if context=='corner':
    points.extend((*offset(*p[:2],a,u,v),p[2]) for u in (-.55,0,.55) for v in (.38,.94,1.5))
   candidates.append((slot,k,p,a,context,zone,start,len(points),room-radius))
 accepted=[];ready={}
 if points:
  z,ids=trace(scene,path,np.array(points))
  for slot,k,p,a,context,zone,start,end,gap in candidates:
   if slot in ready:continue
   sample=z[start:start+25];delta=float(np.ptp(sample))
   if not np.isfinite(z[start:end]).all() or delta>kit[k]['max_delta'] or np.ptp(z[start:end])>.145:continue
   # Lane and yard patch boundaries merely divide continuous meshes.
   # Each modular apron has a physical bevel on all four edges. Never
   # bridge two of those, or a change between different pavement types.
   support=sorted(set(ids[start:start+25].tolist()))
   floors=[scene['layout'][i][0] for i in support]
   if len(floors)>1 and not any(all(f.startswith(b) for f in floors) for b in ('Yard','Lane')):continue
   ready[slot]=dict(slot=slot,key=k,zone=zone['name'],context=context,
      pose=[*p[:2],float(max(sample)),float(a)],radius=kit[k]['radius'],delta=delta,margin=float(gap),
      support=support)
  reject['bedding']=len(set(v[0] for v in candidates))-len(ready)
 # Keep duplicates ten metres apart even across contiguous boundaries.
 for slot in sorted(ready,key=lambda k:number(seed,k,'priority')):
  row=ready[slot]
  if any(math.dist(row['pose'][:2],r['pose'][:2])<(10 if row['key']==r['key'] else 4.4) for r in accepted):
   reject['spacing']+=1;continue
  accepted.append(row)
 return dict(seed=seed,excluded=[b[0] for b in blocks],rejected=dict(reject),placements=accepted)

def place(scene,index,path,*,directory='survey',seed=129):
 """Append once to a district layout after its near stream is closed."""
 from ground_fittings import KIT
 from land import width
 if any(r[0] in KIT for r in scene):raise ValueError('ground fittings already placed')
 if set(KIT)-index.keys():raise ValueError('register ground_fittings before bake')
 root=Path(directory)
 def read(key):return json.loads((root/(key+'.json')).read_text())
 walks=read('walks')
 if (root/'arena.json').exists():
  walks.update({'arena/'+k:v for k,v in read('arena')['walks'].items()})
 ledger=plan(dict(layout=scene,pieces=index),path,read('district'),read('spaces')['zones'],walks,width,KIT,seed=seed)
 for r in ledger['placements']:
  r['placement']=len(scene)
  scene.append([r['key'],*r['pose'],'Ground '+r['zone'],1,1,1])
 (root/'ground-dressing.json').write_text(json.dumps(ledger,indent=1))
 return ledger
