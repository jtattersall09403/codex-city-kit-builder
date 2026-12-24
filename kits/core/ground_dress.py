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
 wet=zone.get('wet') or zone.get('material')=='damp' or any(w in zone.get('purpose','') for w in ('water','drain','runoff','basin'))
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

# Permanent public furniture and the planning envelopes beside it. Sizes
# are the stock's own footprint: half width, depth in front of the wall
# socket, and the standing room an actor needs before it.
RADIUS=32/70
# Half width and run-out kept empty before each arcade bay.
THROAT=(1.3,2.2)
# Furthest wall face behind a tether post.
TETHER=2.
FURNITURE={'StoneSeat':dict(kind='seat',half=1.09,depth=.75,back=.022,out=.239,stand=.62),
           'RingBitt':dict(kind='tether',radius=.55),
           'WallLamp':dict(kind='light',half=.35,out=.3,back=.03,height=3.05,reach=1.)}
# Wall fittings a lamp bracket keeps 1.2 m clear of.
FITTED=('WallLamp','ProcessionLamp','Shade','ReedSign','GuildBoard','Medallion','Mark','Ivy','Creeper','ShutterFold','GalleryBay','SpoutRun','WallFont','Leaf','Throat','RimBanner','Standard','PassageArch','Casement')

def rectangle(x,y,a,half,near,far):
 # Local X follows the wall and -Y faces the open ground, as for a facade.
 return sh.Polygon([offset(x,y,a,u,d) for u,d in ((-half,near),(half,near),(half,far),(-half,far))])

def reach(scene,path,origins,directions,limit,*,facing=False):
 """Distance in metres to the first face along each world ray, or infinity past the limit.

 With facing, also whether that face was struck from behind, as from inside a solid.
 """
 import zones
 from contextlib import nullcontext
 from embreex.rtcore_scene import EmbreeScene
 from embreex.mesh_construction import TriangleMesh
 origins=np.asarray(origins,float);directions=np.asarray(directions,float)
 best=np.full(len(origins),np.inf);behind=np.zeros(len(origins),bool)
 ends=origins+directions*limit
 lo=np.minimum(origins,ends);hi=np.maximum(origins,ends)
 bykey={}
 for i,row in enumerate(scene['layout']):bykey.setdefault(row[0],[]).append(i)
 with (nullcontext(path) if callable(path) else Path(path).open('rb')) as src:
  for key,ids in bykey.items():
   near=[i for i in ids if ((lo[:,:2]<=np.array(scene['layout'][i][1:3])+60)&(hi[:,:2]>=np.array(scene['layout'][i][1:3])-60)).all(1).any()]
   if not near or key in ('Land','Water'):continue
   tri=src(key) if callable(src) else zones.positions(src,scene['pieces'][key])
   if not len(tri):continue
   a0=tri.reshape(-1,3).min(0);a1=tri.reshape(-1,3).max(0)
   mid=(a0+a1)*.5;rtc=None
   for i in near:
    _,x,y,z,a,_,sx,sy,sz=scene['layout'][i]
    c,s=math.cos(a),math.sin(a)
    centre=np.array([x+mid[0]*sx*c-mid[1]*sy*s,y+mid[0]*sx*s+mid[1]*sy*c])
    radius=np.linalg.norm((a1[:2]-a0[:2])*[sx,sy])*.5+.001
    ok=((lo[:,:2]<=centre+radius)&(hi[:,:2]>=centre-radius)).all(1)&(lo[:,2]<=z+a1[2]*sz)&(hi[:,2]>=z+a0[2]*sz)
    if not ok.any():continue
    def local(v):return np.column_stack(((c*v[:,0]+s*v[:,1])/sx,(c*v[:,1]-s*v[:,0])/sy,v[:,2]/sz))
    if rtc is None:
     rtc=EmbreeScene();TriangleMesh(rtc,np.ascontiguousarray(tri,'f'))
    aim=local(directions[ok]).astype('f')
    h=rtc.run(local(origins[ok]-[x,y,z]).astype('f'),aim,output=1)
    t=np.where(h['geomID']>=0,h['tfar'],np.inf)
    t[t>limit]=np.inf
    k=np.flatnonzero(ok);nearer=t<best[k]
    best[k[nearer]]=t[nearer];behind[k[nearer]]=(h['Ng'][nearer]*aim[nearer]).sum(1)>0
 return (best,behind) if facing else best

def wall_slots(site,spec,step=.8,corner=1.3):
 for h in site['homes']:
  if 'bays' not in h:continue
  w,d=np.array(h['bays'])*3.2
  x,y,z=h['centre']
  for side in range(4):
   a=h['yaw']+side*math.pi/2
   length,depth=(w,d) if side%2==0 else (d,w)
   for j in range(max(0,int((length-2*corner-2*spec['half'])/step)+1)):
    u=-length/2+corner+spec['half']+j*step
    yield f"seat/{h['name']}/{side}/{j}",'house/'+h['name'],offset(x,y,a,u,depth*.5+spec['out']),a

def edge_slots(area,name,inset=.95,step=1.6):
 for n,poly in enumerate(sh.get_parts(area)):
  poly=sh.orient_polygons(poly,exterior_cw=True)
  # The space lies to the right of travel on the outline and on the ring round every enclosed building.
  for h,loop in enumerate([poly.exterior,*poly.interiors]):
   for j in range(int(loop.length/step)):
    l,c,r=[loop.interpolate((j*step+dt)%loop.length) for dt in (-.48,0,.48)]
    if l.distance(r)<.925:continue
    a=math.atan2(r.y-l.y,r.x-l.x)
    yield f"post/{name}/{n}{'.%d'%h if h else ''}/{j}",offset(c.x,c.y,a,0,inset),a

def furnish(scene,path,site,spaces,walks,width,programme,*,fitted=(),stock=FURNITURE,seed=129,trace=trace_floor,sight=reach):
 """Seat, tether and reserve each programmed space on probed paving.

 A fixture is permanent stock. An envelope is an empty rectangle kept for
 a separate stall, cart or attendant. Unmet items are returned, never forced.
 """
 spaces=sorted((v for v in spaces if v['name'] in programme),key=lambda v:v['name'])
 blocks=list(exclusions(site,spaces,scene['layout'],walks,width))
 blocks+=[('fitting/'+r['slot'],sh.Point(r['pose'][:2]),r['radius']+.2) for r in fitted]
 # Low wall fittings the street survey does not reserve.
 blocks+=[(f'{g}/{k}/{i}',sh.Point(x,y),1.3) for i,(k,x,y,z,a,g,*_) in enumerate(scene['layout']) if k.startswith(('Cistern','Grille','UrnPier'))]
 # Every bay of a covered arcade stays open for a body on both sides of its arch.
 blocks+=[(f'{g}/arch/{i}',rectangle(x,y,a,THROAT[0],-THROAT[1],THROAT[1]),.05) for i,(k,x,y,z,a,g,*_) in enumerate(scene['layout']) if k.startswith('PassageArch')]
 index=sh.STRtree([b[1] for b in blocks])
 lamps=sh.STRtree([sh.Point(r[1],r[2]) for r in scene['layout'] if r[0].startswith(FITTED)] or [sh.Point(1e9,1e9)])
 far=max(b[2] for b in blocks)+3
 def room(shape,own=None):
  near=index.query(shape,predicate='dwithin',distance=far)
  return min((blocks[i][1].distance(shape)-blocks[i][2] for i in near if blocks[i][0]!=own),default=far)
 def grid(x,y,z,a,half,near,to,nu=5,nd=3):
  return [(*offset(x,y,a,u,d),z) for u in np.linspace(-half,half,nu) for d in np.linspace(near,to,nd)]
 found=[];points=[];rays=[];reject=Counter()
 def propose(slot,key,zone,p,a,shape,floor,beams,gap):
  found.append((slot,key,zone,p,a,shape,len(points),len(points)+len(floor),len(rays),len(rays)+len(beams),gap))
  points.extend(floor);rays.extend(beams)
 for zone in spaces:
  area=sh.geometry.shape(zone['geometry']).buffer(0)
  want=programme[zone['name']];level=zone['centre'][2]
  if want.get('seats'):
   spec=stock['StoneSeat'];depth=spec['depth']+spec['stand']
   # House walls first, then any edge of the space: a curtain, rim or terrace face found by the rays.
   edges=[('seat/'+slot[5:],None,p,a) for slot,p,a in edge_slots(area,zone['name'],inset=.3,step=.8)]
   for slot,own,p,a in [*wall_slots(site,spec),*edges]:
    shape=rectangle(*p,a,spec['half'],0,depth)
    if not area.buffer(.01).covers(shape):continue
    gap=room(shape,own)
    if gap<0:
     reject[zone['name'],'StoneSeat','clearance']+=1;continue
    # Six rays find the wall behind. Nine more sweep the standing room.
    back=[((*offset(*p,a,u,.3),level+h),(-math.sin(a),math.cos(a),0),.9) for u in (-.7,0,.7) for h in (.25,.95)]
    front=[((*offset(*p,a,u,.04),level+h),(math.sin(a),-math.cos(a),0),depth+RADIUS) for u in (-.9,0,.9) for h in (.75,1.2,1.7)]
    propose(slot,'StoneSeat',zone,p,a,shape,grid(*p,level,a,spec['half'],.08,depth),back+front,gap)
  if want.get('tethers'):
   spec=stock['RingBitt']
   for slot,p,a in edge_slots(area,zone['name']):
    shape=sh.Point(p).buffer(spec['radius'])
    gap=min(room(shape),area.boundary.distance(sh.Point(p))-spec['radius'])
    if gap<0:
     reject[zone['name'],'RingBitt','clearance']+=1;continue
    ring=[(p[0]+spec['radius']*f*math.cos(t),p[1]+spec['radius']*f*math.sin(t),level) for f in (0,.5,1) for t in np.linspace(0,math.tau,9)[:-1]]
    spokes=[((*p,level+.5),(math.cos(t),math.sin(t),0),.9) for t in np.linspace(0,math.tau,9)[:-1]]
    # A survey edge may be only a line between two spaces. Two rays look for the wall a post is set beside.
    behind=[((*p,level+h),(-math.sin(a),math.cos(a),0),TETHER) for h in (.5,1.2)]
    propose(slot,'RingBitt',zone,p,a,shape,ring,spokes+behind,gap)
  if want.get('lights'):
   spec=stock['WallLamp'];head=level+spec['height']
   edges=[('lamp/'+slot[5:],p,a) for slot,p,a in edge_slots(area,zone['name'],inset=spec['out'],step=.8)]
   for slot,p,a in [('lamp/'+s[5:],p,a) for s,_,p,a in wall_slots(site,spec)]+edges:
    shape=rectangle(*p,a,spec['half'],-spec['out'],spec['reach'])
    if not area.buffer(spec['out']+.05).covers(shape):continue
    if lamps.query(sh.Point(p),predicate='dwithin',distance=1.2).size:
     reject[zone['name'],'WallLamp','clearance']+=1;continue
    # Six rays find flat masonry behind the bracket, never a window or door head.
    # Six more keep the lantern's reach and the bracket's height free of eaves, sheets, signs and the next house.
    back=[((*offset(*p,a,u,.3),head+h),(-math.sin(a),math.cos(a),0),.9) for u in (-.25,.25) for h in (-.2,0,.2)]
    front=[((*offset(*p,a,u,.05),head+h),(math.sin(a),-math.cos(a),0),spec['reach']+.2) for u in (-.3,.3) for h in (-.75,0)]
    front+=[((*offset(*p,a,0,d),head-.8),(0,0,1),1.) for d in (.5,.95)]
    # The bracket hangs above head height, so walks and entrances below do not bar it.
    propose(slot,'WallLamp',zone,p,a,shape,[(*p,level)],back+front,far)
  for k,(role,w,d) in enumerate(want.get('pitches',())):
   inner=area.buffer(-(min(w,d)/2+.15))
   if inner.is_empty:continue
   l,b,r,t=inner.bounds
   for i,x in enumerate(np.arange(l,r,.7)):
    for j,y in enumerate(np.arange(b,t,.7)):
     c=sh.Point(x,y)
     if not inner.covers(c):continue
     q=area.boundary.interpolate(area.boundary.project(c))
     # Back to the nearest edge. The attendant stands on the open side.
     a=math.atan2(c.y-q.y,c.x-q.x)+math.pi/2
     shape=rectangle(x,y,a,w/2,-d/2,d/2+.62+RADIUS)
     if not area.covers(shape):continue
     gap=room(shape)
     if gap<0:
      reject[zone['name'],role,'clearance']+=1;continue
     posts=[((*offset(x,y,a,u,v),level+1.),(0,0,1),1.4) for u in (-w/2,w/2) for v in (-d/2,d/2)]
     propose(f"pitch/{zone['name']}/{k}/{i}.{j}",role,zone,(x,y),a,shape,grid(x,y,level,a,w/2,-d/2,d/2+.62),posts,gap)
 z=np.empty(0);hit=np.empty(0)
 if points:z,_=trace(scene,path,np.array(points))
 if rays:hit=sight(scene,path,[r[0] for r in rays],[r[1] for r in rays],max(r[2] for r in rays))
 ready=[]
 for slot,key,zone,p,a,shape,start,end,first,last,gap in found:
  floor=z[start:end];span=hit[first:last];limit=np.array([r[2] for r in rays[first:last]])
  if not np.isfinite(floor).all():
   reject[zone['name'],key,'bedding']+=1;continue
  # Fixed stock needs a level bed. A stall or cart tolerates a 6% fall.
  if np.ptp(floor)>(.045 if key in stock else .06*math.dist(*shape.exterior.coords[:3:2])):
   reject[zone['name'],key,'grade']+=1;continue
  shift=0.
  if key=='StoneSeat':
   wall,span,limit=span[:6]-.3,span[6:],limit[6:]
   # Standing masonry within 0.6 m of the socket and flat to 40 mm.
   if not np.isfinite(wall).all() or wall.min()<-.05 or wall.max()>.6 or np.ptp(wall)>.04:
    reject[zone['name'],key,'backing']+=1;continue
   shift=float(wall.min())-stock[key]['back']
   p=offset(*p,a,0,-shift)
   shape=rectangle(*p,a,stock[key]['half'],0,stock[key]['depth']+stock[key]['stand'])
  if key=='WallLamp':
   wall=span[:6]-.3
   if not np.isfinite(wall).all() or wall.min()<-.05 or wall.max()>.6 or np.ptp(wall)>.04:
    reject[zone['name'],key,'backing']+=1;continue
   if (span[6:]<=limit[6:]).any():
    reject[zone['name'],key,'obstructed']+=1;continue
   shift=float(wall.min())-stock[key]['back']
   p=offset(*p,a,0,-shift)
   ready.append(dict(slot=slot,key=key,zone=zone['name'],pose=[*map(float,p),float(floor.max())+stock[key]['height'],float(a)],
      margin=float(gap),delta=0.,seated=round(shift,4),footprint=[list(map(float,c)) for c in rectangle(*p,a,stock[key]['half'],0,stock[key]['reach']).exterior.coords[:-1]]))
   continue
  if key=='RingBitt':
   if not (span[8:]<=limit[8:]).all():
    reject[zone['name'],key,'backing']+=1;continue
   span,limit=span[:8],limit[:8]
  if (span<=limit).any():
   reject[zone['name'],key,'obstructed']+=1;continue
  ready.append(dict(slot=slot,key=key,zone=zone['name'],pose=[*map(float,p),float(floor.max()),float(a)],
     margin=float(gap),delta=float(np.ptp(floor)),seated=round(shift,4),footprint=[list(map(float,c)) for c in shape.exterior.coords[:-1]]))
 if ready:
  # A paved bed can run on under a solid tower. The first face overhead is then seen from inside.
  heads=[(*offset(*r['pose'][:2],r['pose'][3],0,.4 if r['key']=='StoneSeat' else 0),r['pose'][2]+.5) for r in ready]
  _,inside=sight(scene,path,heads,[(0,0,1)]*len(heads),60.,facing=True)
  for r in np.array(ready,object)[inside]:reject[r['zone'],r['key'],'enclosed']+=1
  ready=[r for r,b in zip(ready,inside) if not b]
 fixtures=[];reserved=[];taken=[]
 quota={(z,k):programme[z].get(n,0) for z in programme for k,n in (('StoneSeat','seats'),('RingBitt','tethers'),('WallLamp','lights'))}
 # Fixed stock first, each by an independent draw. Envelopes then take
 # the roomiest remaining station, so a stall never straddles a bench.
 for r in sorted((r for r in ready if r['key'] in stock),key=lambda r:number(seed,r['slot'],'priority')):
  shape=sh.Polygon(r['footprint'])
  # A lamp bracket hangs overhead and spaces only against other lamps.
  if not quota[r['zone'],r['key']] or any(shape.distance(q)<(6 if k==r['key'] else 1.2) for k,q in taken if (k=='WallLamp')==(r['key']=='WallLamp')):continue
  quota[r['zone'],r['key']]-=1;taken.append((r['key'],shape));fixtures.append(r)
 for zone,want in sorted(programme.items()):
  for k,(role,w,d) in enumerate(want.get('pitches',())):
   options=[r for r in ready if r['slot'].startswith(f'pitch/{zone}/{k}/') and all(sh.Polygon(r['footprint']).distance(q)>=.6 for k,q in taken if k!='WallLamp')]
   if not options:continue
   r=max(options,key=lambda r:(round(min(r['margin'],1.5),1),number(seed,r['slot'],'priority')))
   x,y,_,a=r['pose']
   r.update(slot=f'pitch/{zone}/{k}',role=role,size=[w,d],actor=[*offset(x,y,a,0,d/2+.62),r['pose'][2]],status='reserved')
   del r['key'],r['seated'];taken.append((role,sh.Polygon(r['footprint'])));reserved.append(r)
 unmet=[[z,k,n] for (z,k),n in sorted(quota.items()) if n]
 unmet+=[[z,role,1] for z,v in sorted(programme.items()) for k,(role,*_) in enumerate(v.get('pitches',())) if not any(r['slot']==f'pitch/{z}/{k}' for r in reserved)]
 return dict(fixtures=fixtures,reserved=reserved,unmet=unmet,candidates=len(found),rejected=[[*k,n] for k,n in sorted(reject.items())])

def reserve(scene,path,items,*,level=2.6):
 """Authored envelopes outside the surveyed spaces, each on whatever surface the probe finds."""
 import zones
 rows=[];points=[]
 for role,x,y,z,turn,w,d,note in items:
  a=math.radians(turn)
  shape=rectangle(x,y,a,w/2,-d/2,d/2+.62)
  points+=[(*offset(x,y,a,u,v),z) for u in np.linspace(-w/2,w/2,5) for v in np.linspace(-d/2,d/2+.62,5)]
  rows.append(dict(slot='outside/'+role,role=role,size=[w,d],pose=[x,y,z,a],actor=[*offset(x,y,a,0,d/2+.62),z],
     footprint=[list(map(float,c)) for c in shape.exterior.coords[:-1]],note=note,status='reserved'))
 if not rows:return rows
 points=np.array(points,float)
 top=np.full(len(points),-np.inf);ids=np.full(len(points),-1,int)
 for i,hits,heights,_ in zones.trace(scene,path,points):
  take=heights>top[hits]
  top[hits[take]]=heights[take];ids[hits[take]]=i
 for j,r in enumerate(rows):
  cut=slice(j*25,j*25+25)
  found=np.isfinite(top[cut])
  r['support']=sorted({scene['layout'][i][0] for i in ids[cut][found]})
  r['floor']=[float(top[cut][found].min()),float(top[cut][found].max())] if found.any() else None
  # Report an unsupported or tilted station. The author moves it, the probe never does.
  r['bedded']=bool(found.all() and np.ptp(top[cut])<=.06*math.hypot(r['size'][0],r['size'][1]+.62))
  if r['bedded']:r['pose'][2]=r['actor'][2]=r['floor'][1]
 return rows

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
 plan_file=Path(__file__).parents[1]/'plans/stations.json'
 if plan_file.exists():
  doc=json.loads(plan_file.read_text());programme=doc['zones']
  ledger['stations']=furnish(dict(layout=scene,pieces=index),path,read('district'),read('spaces')['zones'],walks,width,programme,fitted=ledger['placements'],seed=seed)
  ledger['stations']['outside']=reserve(dict(layout=scene,pieces=index),path,doc.get('outside',[]))
  # A separate section keeps the drain ledger's own audit unchanged.
  for r in ledger['stations']['fixtures']:
   r['placement']=len(scene)
   scene.append([r['key'],*r['pose'],'Public '+r['zone'],1,1,1])
 (root/'ground-dressing.json').write_text(json.dumps(ledger,indent=1))
 return ledger
