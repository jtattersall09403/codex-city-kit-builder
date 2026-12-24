"""Fit full road sections around an arbitrary line network. All joints share the same grading function."""
from fabric import *
import shapely as sh
import kerbs as coping
from lite.collide import bare,bed
class Apron:
 """Drop a level walk into a lower yard, in the frame of a surveyed coping.
 Facing along the top edge a positive side falls to the left. All units m.
 """
 def __init__(self,start,end,run,drop,landing,*,side=1):
  self.a=np.array(start,float);self.b=np.array(end,float)
  self.width=np.linalg.norm(self.b-self.a)
  if (self.a.shape!=(3,) or self.b.shape!=(3,) or not np.isfinite([*self.a,*self.b,run,drop,landing]).all() or
      side not in (-1,1) or self.width<.5 or abs(self.a[2]-self.b[2])>.001 or
      run<=0 or drop<=0 or drop/run>.125 or landing<=0):raise ValueError('Invalid paved transition')
  self.u=(self.b-self.a)/self.width
  self.v=np.cross([0.,0.,1.],self.u)*side
  self.run=run;self.drop=drop;self.landing=landing
  self.top=self.a[2]
  self.shape=sh.Polygon([p[:2]for p in (self.a-self.v*landing,self.b-self.v*landing,self.b+self.v*run,self.a+self.v*run)])
 def section(self,x,y):
  return (x-self.a[0])*self.v[0]+(y-self.a[1])*self.v[1]
 def height(self,x,y,h):
  along=self.section(x,y)
  return np.where(sh.intersects_xy(self.shape.buffer(.0001),x,y)&(along>=-.001),
                  self.top-np.clip(along/self.run,0,1)*self.drop,h)
 def supports(self):
  p=(self.a+self.b)*.5
  return [(p-self.v*self.landing,p,self.width),(p,p+self.v*self.run-[0,0,self.drop],self.width)]

def _corner_decks(cut,road,pts,z):
 # The safe straight band leaves a wedge on either side of a flat
 # courtyard corner. Fit its two faces in their own horizontal frames.
 # Never synthesize a box across a recess or beyond the road edge.
 bite=sh.Polygon(pts)
 sides=[]
 for edge in sh.get_parts(cut.boundary.intersection(bite)):
  if edge.length<.03:continue
  vertices=np.asarray(edge.coords)
  sides.extend((c,d) for c,d in zip(vertices,vertices[1:]) if np.linalg.norm(d-c)>=.03)
 if len(sides)!=2:return
 for c,d in sides:
  run=unit(d-c);normal=np.array([-run[1],run[0]])
  if cut.covers(sh.Point((c+d)/2+.0001*normal)):normal=-normal
  uv=(pts-c)@np.column_stack((run,normal))
  i,j=uv[:,0].min(),uv[:,0].max()
  depth=max(.08,uv[:,1].max())
  box=sh.Polygon([c+run*t+normal*w for t,w in [(i,0),(j,0),(j,depth),(i,depth)]])
  if not road.covers(box) or box.intersection(cut).area>1.e-10:continue
  a,b=[np.r_[c+run*t+normal*depth*.5,z]for t in (i+.013,j-.013)]
  yield a,b,depth-.07

def _side_decks(p,q,cut,width):
 # A diagonal bite through the centreline can leave a wide strip of
 # road beside the opening. Keep a bearing only where the full box
 # clears the cut. A full transverse stair receives no deck.
 length=np.linalg.norm(q[:2]-p[:2])
 along=(q[:2]-p[:2])/length
 left=np.array([-along[1],along[0]])
 half=width/2+.035
 # Include the 13 mm end overlap, grade tilt of the 311 mm deep
 # support and a millimetre construction tolerance in the projection.
 pad=.014+.311*abs(q[2]-p[2])/np.linalg.norm(q-p)
 line=sh.LineString([p[:2],q[:2]])
 for gap in sh.get_parts(line.intersection(cut)):
  if gap.length<=.026:continue
  lo,hi=sorted((np.asarray(gap.coords)[[0,-1]]-p[:2])@along)
  if lo<=.001 or hi>=length-.001:continue
  rect=sh.Polygon([p[:2]+along*t+left*w for t,w in
                   [(lo-pad,-half),(hi+pad,-half),(hi+pad,half),(lo-pad,half)]])
  across=(sh.get_coordinates(rect.intersection(cut))-p[:2])@left
  for start,end in [(-half,across.min()-.001),(across.max()+.001,half)]:
   if end-start<=.071:continue
   mid=np.r_[left*((start+end)/2),0]
   a,b=p+mid+(q-p)*np.array([[lo],[hi]])/length
   # The routine fitting the box adds 35 mm on both sides.
   yield a,b,end-start-.07
   if p[2]==q[2] and hi-lo<=.5:
    rim=min((start,end),key=abs)
    pts=np.array([p[:2]+along*t+left*w for t,w in
                  [(lo+.013,rim),(hi-.013,rim),(hi-.013,0),(lo+.013,0)]])
    yield from _corner_decks(cut,line.buffer(half,cap_style='flat'),pts,p[2])

def gather(core,shoulder,cut,grade,gap=1.25):
 """The slivers of lower ground a turning pavement leaves inside its outline, to be paved with it.

 Where a kerb turns and the apron of a house runs straight on, the two outlines part and meet again.
 The ground between them stays a step down, as a long thin triangle. Everything narrower than twice
 the gap is filled, never over a stair or a cut, and never where the levels either side differ.
 """
 paved=sh.union_all([core,shoulder])
 filled=paved.buffer(gap,quad_segs=2).buffer(-gap,quad_segs=2).difference(paved.buffer(.004)).difference(cut)
 out=[]
 for pg in sh.get_parts(filled.buffer(-.02,quad_segs=1).buffer(.04,join_style='mitre')):
  if pg.area<.05:continue
  ring=np.asarray(sh.segmentize(pg.exterior,.4).coords);h=np.asarray(grade(*ring.T)[1],float)
  if abs(np.diff(h)).max()<.15:out.append(pg)
 return out

def install(lib,put,roads,width,grade,cut,extensions=(),origin=(0,0),chunk=24,apron_z=None,*,aprons=(),breaks=(),flat=('Bath approach','Forge approach','Common entry'),detailed=lambda x,y:abs(x)<87 and abs(y)<73,bends=(),open_under=(),walled=()):
 # open_under: (x, y, reach) where the road has air below it and gets an underside. walled: (x, y) on an
 # edge that stands inside a wall and is not drawn.
 extensions=[*extensions,*(a.shape for a in aprons)]
 areas=[sh.LineString(np.array(p)[:,:2]).buffer(width(k)/2,quad_segs=4,cap_style='flat' if k in flat else 'round') for k,p in roads.items()]
 core=sh.union_all(areas)
 road=core.difference(cut)
 # One continuous crown, a rough strip of smaller setts and a separate raised pavement beyond.
 shoulder=sh.union_all([core.buffer(1.38,quad_segs=2),*extensions]).difference(core).difference(cut)
 closed=gather(core,shoulder,cut,grade)
 if closed:
  # Beside an apron the filling takes the apron's own level.
  beside=[pg for pg in closed if any(pg.distance(e)<.05 for e in extensions)]
  extensions=[*extensions,*beside]
  shoulder=sh.union_all([shoulder,*closed]).difference(core).difference(cut)
 pieces=defaultdict(list);kerbs=defaultdict(list);decks=defaultdict(list);wide=defaultdict(list)
 def key(p):return tuple(np.floor((p[:2]-origin)/chunk).astype(int))
 def record(m,p):pieces[key(p.mean(axis=0))].append((m,p))
 def add_deck(a,b,w):
  points=np.linspace(a,b,math.ceil(np.linalg.norm(b-a)/3.6)+1)
  for u,v in zip(points,points[1:]):decks[key((u+v)/2)].append((u,v,w))
 # Build collision strips from the original centrelines and grade. Clip at stairs and decks.
 for k,line in roads.items():
  for p,q in zip(line,line[1:]):
   p,q=np.array(p),np.array(q)
   axis=q[:2]-p[:2];length=axis@axis
   if length<.0001:continue
   # Split in plan first. A midpoint decision can leave almost half a
   # collision box under a bridge, or remove that much of its approach.
   for segment in sh.get_parts(sh.LineString([p[:2],q[:2]]).difference(cut)):
    if segment.length<.001:continue
    t=(np.asarray(segment.coords)[[0,-1]]-p[:2])@axis/length
    a,b=p+t[:,None]*(q-p)
    add_deck(a,b,width(k))
   for a,b,w in _side_decks(p,q,cut,width(k)):add_deck(a,b,w)
 # A straight strip leaves an open wedge outside every bend. Bear the
 # named routes on the bisector, clear of every cut, at the mean grade.
 for k in bends:
  line=np.array(roads[k],float);half=width(k)/2
  for o,p,q in zip(line,line[1:],line[2:]):
   u=(p-o)/np.linalg.norm((p-o)[:2]);v=(q-p)/np.linalg.norm((q-p)[:2])
   turn=u[:2]@v[:2]
   if turn>.9995 or turn<.2:continue
   t=unit(u[:2]+v[:2]);reach=half*math.sqrt((1-turn)/(1+turn))
   a=np.r_[p[:2]-t*reach,p[2]-reach*(u[:2]@t)*u[2]];b=np.r_[p[:2]+t*reach,p[2]+reach*(v[:2]@t)*v[2]]
   if sh.LineString([a[:2],b[:2]]).buffer(half+.05,cap_style='flat').intersects(cut):continue
   add_deck(a,b,width(k))
 # Insert break lines before triangulation. Each neighbour sees exactly
 # the same edge coordinates and elevation at the top of a fall.
 panels=[shoulder]
 for apron in aprons:
  ramp=sh.Polygon([p[:2] for p in (apron.a,apron.b,apron.b+apron.v*apron.run,apron.a+apron.v*apron.run)])
  if core.intersection(ramp).area>1e-6 or cut.intersection(ramp).area>1e-6:raise ValueError('Yard fall enters road or cut')
  panels=[v for pg in panels for v in (pg.difference(ramp),pg.intersection(ramp)) if v.area>1.e-6]
  for a,b,w in apron.supports():decks[key((a+b)/2)].append((a,b,w))
 # Optional transverse survey lines across the full section. The break
 # must cross both pavement edges. Preserve kerb mitres and omit skirts
 # at these internal cuts, even at a level-to-gradient transition.
 sections=[(0,road),*((1,pg) for pg in panels)]
 if breaks:
  from shapely.ops import split
  for line in breaks:
   line=sh.LineString(line)
   sections=[(band,p) for band,pg in sections if not pg.is_empty
             for p in sh.get_parts(split(pg,line)) if p.area>1.e-6]
 for band,pgs in sections:
  for pg in sh.get_parts(pgs):
   if pg.area<.00001:continue
   pg=sh.orient_polygons(sh.segmentize(pg,1.09 if band else 1.37))
   tris=sh.get_parts(sh.constrained_delaunay_triangles(pg))
   xy=np.array([list(t.exterior.coords)[:3] for t in tris])
   if not len(xy):continue
   md,h=grade(xy[:,:,0],xy[:,:,1])
   # A large jump across a short apron means an unrelated upper road won the nearest-XY query.
   if band and extensions and apron_z is not None:
    for e in extensions:
     mask=sh.intersects_xy(e.buffer(.01),xy[:,:,0],xy[:,:,1])&(md>1.38)
     h[mask]=apron_z
   h+=band*(.092+.016*np.clip(md,0,1.7))
   if band:
    for apron in aprons:h=apron.height(xy[:,:,0],xy[:,:,1],h)
   for t,z,far in zip(xy,h,md.max(axis=1)):
    p=np.column_stack([t,z])
    # A skew cut can leave three collinear points. Such a face has no area and no texture frame.
    if abs(np.cross(p[1]-p[0],p[2]-p[0])[2])<2e-5:continue
    if np.cross(p[1]-p[0],p[2]-p[0])[2]<0:p=p[::-1]
    record('wash' if band else 'setts',p)
    if any(math.dist(p[:,:2].mean(axis=0),v[:2])<v[2] for v in open_under):record('basalt',p[::-1]-[0,0,.377])
    # The kerb's own box carries the ordinary footway. An apron or a filled corner reaches past it.
    if band and far>1.2:wide[key(p.mean(axis=0))].append(p)
   for boundary in [pg.exterior,*pg.interiors]:
    pts=np.array(boundary.coords);md,dz=grade(*pts.T);dz+=band*(.092+.016*np.clip(md,0,1.7))
    if band and extensions and apron_z is not None:
     for e in extensions:
      mask=sh.intersects_xy(e.buffer(.01),*pts.T)&(md>1.38)
      dz[mask]=apron_z+.092+.016*np.clip(md[mask],0,1.7)
    if band:
     for apron in aprons:dz=apron.height(*pts.T,dz)
    for j,(a,b,c,d) in enumerate(zip(pts,pts[1:],dz,dz[1:])):
     edge=shoulder if band else road
     p=np.array([*a,c]);q=np.array([*b,d])
     if (breaks or (band and aprons)) and edge.boundary.distance(sh.Point((a+b)*.5))>.0001:
      # A pair of independently packed chunk origins can differ by a
      # fraction of a millimetre. Bed the cut once, below both grades.
      if breaks and tuple(a)<tuple(b) and math.dist(a,b)>.02:
       u=unit(q-p);v=np.cross([0,0,1],u)*.041
       p=p-.006*u-[0,0,.021];q=q+.006*u-[0,0,.021]
       record('basalt',np.array([p-v,q-v,q+v,p+v]))
      continue
     if walled and min(math.dist(v,a+(b-a)*np.clip((v-a)@(b-a)/((b-a)@(b-a)+1e-12),0,1)) for v in np.asarray(walled,float))<.02:continue
     # The outline runs with the road on its left, so the side that is seen looks to the right of p to q.
     record('basalt',np.array([q,p,p-[0,0,.377],q-[0,0,.377]]))
     if not band and np.linalg.norm(q-p)>.177 and (cut.is_empty or cut.distance(sh.Point((a+b)/2))>.32):
      last=pts[(j-1)%(len(pts)-1)];nxt=pts[(j+2)%(len(pts)-1)]
      if breaks:
       if road.boundary.distance(sh.Point((a+last)*.5))>.0001:last=a-(b-a)
       if road.boundary.distance(sh.Point((b+nxt)*.5))>.0001:nxt=b+(b-a)
      kerbs[key((p+q)/2)].append((p,q,coping.corner(a-last,b-a),coping.corner(b-a,nxt-b,-1)))
 # A support or kerb can have its centre in an otherwise empty chunk.
 # Bind it to the nearest rendered chunk rather than dropping collisions
 # or creating a placement with no visual geometry.
 for bins in (kerbs,decks):
  for empty in sorted(bins.keys()-pieces.keys()):
   dst=min(pieces,key=lambda k:math.dist(k,empty))
   bins[dst].extend(bins.pop(empty))
 # Where two roads part on a slope the straight strip of the upper one hangs over the lower one's paving.
 # Such a box is dropped and the paving under it carries itself.
 middle={k:np.array([p.mean(axis=0) for m,p in v]) for k,v in pieces.items()}
 for bin,rows in decks.items():
  kept=[]
  for a,b,w in rows:
   run=np.linalg.norm((b-a)[:2]);u=(b-a)[:2]/run;n=np.array([-u[1],u[0]])
   s,t=[v.ravel() for v in np.meshgrid(np.linspace(0,1,5),np.linspace(-w/2,w/2,5))]
   x,y=a[:2,None]+u[:,None]*s*run+n[:,None]*t
   d,h=grade(x,y)
   if (abs(a[2]+(b[2]-a[2])*s-h)[np.asarray(d)<-.05]>.1).any():
    for k,c in middle.items():
     v=c[:,:2]-a[:2];near=(v@u>-.8)&(v@u<run+.8)&(abs(v@n)<w/2+.8)
     wide[k].extend(pieces[k][q][1] for q in np.flatnonzero(near) if pieces[k][q][0]=='setts')
   else:kept.append((a,b,w))
  decks[bin]=kept
 for (i,j),faces in pieces.items():
  o=np.r_[np.array(origin)+np.array([i+.5,j+.5])*chunk,0]
  name='Lane'+('W' if i<0 else 'E')+str(abs(i))+('S' if j<0 else 'N')+str(abs(j))
  def build(f,o=o,faces=faces,stones=kerbs[i,j],supports=decks[i,j],floor=wide[i,j]):
   f.surface_origin=o
   for a,b,w in supports:
    axis=unit(b-a);left=unit(np.cross([0,0,1],axis));normal=np.cross(axis,left)
    with f.at(*((a+b)/2-o),axes=np.stack([axis,left,normal],axis=1)):
     f.hit(0,0,-.156,np.linalg.norm(b-a)+.026,w+.07,.31)
   if not f.lod:
    if floor:bed(f,np.array(floor)-o)
    # Whatever paving neither the crown's boxes nor those carry: forks, ends and roads cut short.
    left=bare(np.array([p for m,p in faces if len(p)==3 and m in ('setts','wash')]).reshape(-1,3,3)-o,f.hulls)
    if len(left):bed(f,left)
   for m,p in faces:
    q=p-o
    if m=='basalt':f.face(m,q)
    else:f.face(m,q,uv=p[:,:2])
   for p,q,start,end in stones:
    if any(math.dist((p[:2]+q[:2])*.5,roads[name][0][:2])<1.68 for name in flat if name in roads):continue
    if np.linalg.norm(q-p)<.16 or abs(p[2]-q[2])>.45:continue
    v=q-p;axis=unit(v);left=unit(np.cross([0,0,1],axis));normal=np.cross(axis,left)
    with f.at(*((p+q)/2-o),axes=np.stack([axis,left,normal],axis=1)):
     f.hit(0,-.597,-.051,np.linalg.norm(v)+.013,1.312,.293)
     coping.bedding(f,p,q,np.linalg.norm(v),start,end)
     coping.fit(f,p,q,np.linalg.norm(v),detailed(*p[:2]),start,end)
  lib[name]=build
  put(name,*o,0,'Street surfaces')
