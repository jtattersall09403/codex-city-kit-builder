"""Fit full road sections around an arbitrary line network. All joints share the same grading function."""
from fabric import *
import shapely as sh
from footway import stone
def install(lib,put,roads,width,grade,cut,extensions=(),origin=(0,0),chunk=24,apron_z=None,*,flat=('Bath approach','Forge approach','Common entry'),detailed=lambda x,y:abs(x)<87 and abs(y)<73):
 areas=[sh.LineString(np.array(p)[:,:2]).buffer(width(k)/2,quad_segs=4,cap_style='flat' if k in flat else 'round') for k,p in roads.items()]
 core=sh.union_all(areas)
 road=core.difference(cut)
 # One continuous crown, a rough strip of smaller setts and a separate raised pavement beyond.
 shoulder=sh.union_all([core.buffer(1.38,quad_segs=2),*extensions]).difference(core).difference(cut)
 pieces=defaultdict(list);kerbs=defaultdict(list);decks=defaultdict(list)
 def key(p):return tuple(np.floor((p[:2]-origin)/chunk).astype(int))
 def record(m,p):pieces[key(p.mean(axis=0))].append((m,p))
 # Build collision strips from the original centrelines and grade. Clip at stairs and decks.
 for k,line in roads.items():
  for p,q in zip(line,line[1:]):
   p,q=np.array(p),np.array(q)
   d=np.linalg.norm(q-p)
   if d<.01:continue
   for a,b in zip(*[np.linspace(p,q,math.ceil(d/3.6)+1)[i:] for i in [0,1]]):
    mid=(a+b)/2
    if cut.distance(sh.Point(mid[:2]))<.14:continue
    decks[key(mid)].append((a,b,width(k)))
 for band,pgs in enumerate([road,shoulder]):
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
   for t,z in zip(xy,h):
    p=np.column_stack([t,z])
    if np.cross(p[1]-p[0],p[2]-p[0])[2]<0:p=p[::-1]
    record('wash' if band else 'setts',p)
   for boundary in [pg.exterior,*pg.interiors]:
    pts=np.array(boundary.coords);md,dz=grade(*pts.T);dz+=band*(.092+.016*np.clip(md,0,1.7))
    if band and extensions and apron_z is not None:
     for e in extensions:
      mask=sh.intersects_xy(e.buffer(.01),*pts.T)&(md>1.38)
      dz[mask]=apron_z+.092+.016*np.clip(md[mask],0,1.7)
    for a,b,c,d in zip(pts,pts[1:],dz,dz[1:]):
     p=np.array([*a,c]);q=np.array([*b,d])
     record('basalt',np.array([p,q,q-[0,0,.377],p-[0,0,.377]]))
     if not band and np.linalg.norm(q-p)>.177 and (cut.is_empty or cut.distance(sh.Point((a+b)/2))>.32):
      kerbs[key((p+q)/2)].append((p,q))
 for (i,j),faces in pieces.items():
  o=np.r_[np.array(origin)+np.array([i+.5,j+.5])*chunk,0]
  name='Lane'+('W' if i<0 else 'E')+str(abs(i))+('S' if j<0 else 'N')+str(abs(j))
  def build(f,o=o,faces=faces,stones=kerbs[i,j],supports=decks[i,j]):
   f.surface_origin=o
   for a,b,w in supports:
    axis=unit(b-a);left=unit(np.cross([0,0,1],axis));normal=np.cross(axis,left)
    with f.at(*((a+b)/2-o),axes=np.stack([axis,left,normal],axis=1)):
     f.hit(0,0,-.156,np.linalg.norm(b-a)+.026,w+.07,.31)

   for m,p in faces:
    q=p-o
    if m=='basalt':f.face(m,q)
    else:f.face(m,q,uv=p[:,:2])
   for p,q in stones:
    if any(math.dist((p[:2]+q[:2])*.5,roads[name][0][:2])<1.68 for name in flat if name in roads):continue
    if np.linalg.norm(q-p)<.16 or abs(p[2]-q[2])>.45:continue
    v=q-p;axis=unit(v);left=unit(np.cross([0,0,1],axis));normal=np.cross(axis,left)
    with f.at(*((p+q)/2-o),axes=np.stack([axis,left,normal],axis=1)):
     f.hit(0,-.597,-.051,np.linalg.norm(v)+.013,1.312,.293)
     if not f.lod:
      # Dished gutter on the wheel side, with a worn lip against the kerb.
      edge=[(.086,.012),(.139,.024),(.167,.018),(.221,.009),(.317,.006),(.38,.013),(.389,-.027)]
      for (y,z),(Y,Z) in zip(edge,edge[1:]):
       j=np.linalg.norm(v)*.5
       f.face('basalt',[(-j,y,z),(j,y,z),(j,Y,Z),(-j,Y,Z)],(.1,.31))
    v=q-p;length=np.linalg.norm(v);n=max(1,round(length/.67))
    if length<.15:continue
    for k in range(n):
     a=p+v*k/n-o;b=p+v*(k+1)/n-o
     rise=f.r.uniform(.107,.13);w=f.r.uniform(.23,.269)
     with f.at(*((a+b)/2+[0,0,rise]),axes=np.stack([axis,left,normal],axis=1)):
      with f.at(a=pi):
       mat='patina' if f.r.random()<.89 else 'basalt'
       if detailed(*p[:2]) and length/n>.184:
        stone(f,mat,length/n-.01,w,.238)
       else:f.box(mat,0,0,-.111,length/n-.01,w,.222,.012)
  lib[name]=build
  put(name,*o,0,'Street surfaces')
