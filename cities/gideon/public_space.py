"""Grade-matched cover under the whole walled district. Keep a separate open-space programme."""
from fabric import *
import shapely as sh
from scipy.spatial import cKDTree
from lite.collide import bed
# Yards where water stands or is thrown: more drains, whatever they are paved with.
WET={'Bathhouse steam court','Quay backwalk','Fish court','Pilgrim court','Jail lane','Herbalists yard','Governor garden walk'}
def arrival(pg,seed,fixtures,clearance=.436):
 # Keep the original seed for paving and the full zone polygon for reporting.
 # A destination is a place to stand facing a fixture, never its centre.
 from shapely.ops import nearest_points
 target=sh.Point(*seed)
 rim=pg.buffer(-clearance)
 if rim.is_empty:rim=pg
 blocked=[(slot,shape) for slot,shape in fixtures if shape.intersects(pg)]
 if blocked:
  safe=rim.difference(sh.union_all([shape for slot,shape in blocked]).buffer(clearance))
  if safe.is_empty:raise ValueError(('No clear approach to zone',seed))
  rim=safe
 return nearest_points(target,rim)[1],[i for i,_ in blocked]

def obstacles(scene,rect):
 # Envelope of the projecting bowl and seat, from the wall socket.
 stock={'WallFont':(2.45,1.69,-.752),'StoneSeat':(2.18,.79,-.362),'Pronaos':(10.8,5.726,-.51)}
 for i,(key,x,y,z,a,_,sx,sy,sz) in enumerate(scene):
  if key not in stock:continue
  w,d,cy=stock[key];dx,dy=around(0,cy*sy,a)
  yield i,rect(x+dx,y+dy,w*abs(sx),d*abs(sy),a)

def install(lib,put,sample,wall,mesh,homes,roads,width,rect,closed=()):
 specs=json.loads((Path(__file__).parents[1]/'plans/spaces.json').read_text())
 polygon=sh.Polygon(wall)
 # Include every triangle that touches the inside. Mating faces match the terrain mesh exactly.
 p=mesh(sample,False)
 near=(abs(p[:,:,0].mean(1))<89)&(abs(p[:,:,1].mean(1))<73)
 p=p[near];sh.prepare(polygon)
 hit=sh.intersects(polygon,sh.polygons(p[:,:,:2]));p=p[hit]
 xy=p[:,:,:2].mean(1)
 p[:,:,2]+=.047
 # Keep a space's visual identity across small changes in triangulation.
 seeds=np.array([t[2:4] for t in specs])
 tags=cKDTree(seeds).query(xy)[1]
 arena=sh.Point(-43,-40).buffer(13.4)
 # Restrict arena sand to the ring. At the edge of the pit the public processional paving continues.
 tags[np.linalg.norm(xy-[-43,-40],axis=1)<13.45]=11
 dz=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
 norms=dz/np.maximum(1e-9,np.linalg.norm(dz,axis=1)[:,None])
 # The shared UV phase runs across zones and between chunks. On slopes use masonry on a vertical projection.
 tiles=np.array([specs[i][4] for i in tags],dtype='<U12')
 tiles[tiles=='earth']='setts'
 steep=norms[:,2]<.78
 tiles[steep]='patina'
 meta=json.load(open('materials/index.json'))
 key=np.floor(xy/19).astype(int)
 cells=defaultdict(list)
 for j,pair in enumerate(key):cells[tuple(pair)].append(j)
 patches=[]
 for (i,j),indices in cells.items():
  id='Yard'+('W' if i<0 else 'E')+str(abs(i))+('S' if j<0 else 'N')+str(abs(j))
  o=np.array([(i+.5)*19,(j+.5)*19,0])
  def make(f,o=o,ix=np.array(indices)):
   f.surface_origin=o
   for mat in sorted(set(tiles[ix])):
    ids=ix[tiles[ix]==mat]
    pts=p[ids]
    ns=norms[ids]
    uv=pts[:,:,:2].copy()
    if mat=='patina':
     uv[:,:,0]=np.where((abs(ns[:,0])>abs(ns[:,1]))[:,None],pts[:,:,1],pts[:,:,0])
     uv[:,:,1]=pts[:,:,2]
    f.raw[mat]=np.concatenate([pts-o,np.repeat(ns[:,None,:],3,axis=1),uv/meta[mat][0]],axis=2).reshape(-1,8).astype('<f4')
   # The yard is drawn as one skin, so it carries its own floor.
   if not f.lod:bed(f,p[ix]-o)
  lib[id]=make;put(id,*o,0,'District pavement')
  patches.append((id,np.unique(tags[indices]).tolist()))
 # Measure actual XY coverage, including awkward corners. This is not an in-game visibility verdict.
 skin=sh.coverage_union_all(sh.polygons(p[:,:,:2]))
 missing=polygon.difference(skin)
 assert missing.area<1e-5,missing.area
 roofs=sh.union_all([*closed,*[rect(*h['centre'][:2],h['bays'][0]*3.2,h['bays'][1]*3.2,h['yaw']) for h in homes if 'bays' in h]])
 streets=sh.union_all([sh.LineString(np.array(a)[:,:2]).buffer(width(k)*.5) for k,a in roads.items()])
 openarea=polygon.difference(roofs).difference(streets)
 zones=sh.voronoi_polygons(sh.MultiPoint(seeds),extend_to=polygon,ordered=True)
 items=[]
 for i,((name,kind,x,y,m,job),zone) in enumerate(zip(specs,zones.geoms)):
  pg=openarea.intersection(zone)
  if i==11:pg=arena
  else:pg=pg.difference(arena)
  if pg.area<.01:continue
  pt,slots=arrival(pg,(x,y),())
  qx,qy=pt.x,pt.y
  z=float(sample(np.array([qx]),np.array([qy]))[0])+.047
  items.append(dict(name=name,kind=kind,pavingSeed=[x,y],fixtureSlots=slots,centre=[qx,qy,z],material=m,wet=name in WET,purpose=job,area=pg.area,geometry=sh.geometry.mapping(pg),keys=[k for k,zones in patches if i in zones],dressing='requires inspection',ground='intentional sand on arena mesh' if i==11 else 'stone or paved cover'))
 import register
 cx,cy=register.place(104,34,'Giovesse')
 shared=sh.box(cx-17.895,cy-23.99,cx-3.925,cy-13.47).difference(roofs)
 items.append(dict(name='Giovesse common',kind='court',centre=[cx-11.4,cy-19.54,13.232],material='earth',purpose='collect runoff, share water and work at the built-in tables',area=shared.area,geometry=sh.geometry.mapping(shared),keys=['ReedCourt','Runoff'],dressing='scarp catchment, log drains and wicker worktables',ground='red grit and reclaimed stones over a continuous foundation'))
 Path('survey/spaces.json').write_text(json.dumps(dict(inside=polygon.area,boundary=[list(c) for c in polygon.exterior.coords[:-1]],uncoveredPlanArea=missing.area,patches=len(cells),triangles=len(p),zones=items),indent=1))

def finalise(scene,rect,sample,roads,width):
 # Resolve after every street, pavement and late promenade is in place.
 path=Path('survey/spaces.json')
 data=json.loads(path.read_text())
 fixtures=list(obstacles(scene,rect))
 streets=sh.union_all([sh.LineString(np.array(a)[:,:2]).buffer(width(k)*.5) for k,a in roads.items()])
 for zone in data['zones']:
  if 'pavingSeed' not in zone:continue
  pg=sh.geometry.shape(zone['geometry'])
  seed=zone['pavingSeed']
  pt,slots=arrival(pg,seed,fixtures)
  zone['fixtureSlots']=slots
  if not slots:continue
  # If the seed is inside a fixture approach its usable front. A point
  # behind the bowl or tight against the house wall is not a water stop.
  for slot,shape in fixtures:
   if slot not in slots or not shape.covers(sh.Point(*seed)):continue
   key,x,y,z,a,group,sx,sy,sz=scene[slot]
   dx,dy=around(0,{'WallFont':-2.203,'StoneSeat':-1.41,'Pronaos':-4.28}[key]*sy,a)
   front=sh.Point(x+dx,y+dy)
   if pg.distance(front)>.436 or not sh.union(pg,streets,grid_size=.0001).buffer(-.436).covers(front) or any(front.distance(q)<.436 for _,q in fixtures):continue
   pt=front
   zone['facingSlot']=slot
   zone['arrivalOnStreet']=not pg.covers(pt)
   break
  z=float(sample(np.array([pt.x]),np.array([pt.y]))[0])+.047
  zone['centre']=[pt.x,pt.y,z]
 path.write_text(json.dumps(data,indent=1))
