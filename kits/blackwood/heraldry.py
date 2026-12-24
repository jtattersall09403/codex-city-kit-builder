"""Double-sided repoussé and painted signs. Design coordinates are 10 mm."""
from fabric import *
# All commercial vendor types plus distinct walk-up services. Hidden services deliberately have no public badge.
groups={
 'Scales':'trader-general trade trader market moneylender',
 'Anvil':'trader-blacksmith smith anvil forge grindstone armour-workbench smelter repair',
 'Herb':'trader-apothecary apothecary alchemy-lab healer cure',
 'Cup':'trader-innkeeper tavern cooking-pot oven',
 'Key':'inn-room lodging beds free-bed player-home',
 'Spells':'trader-spells spells spell-tome arcane-enchanter staff-enchanter altar-power standing-stone atronach-forge',
 'Fletch':'trader-fletcher',
 'Shears':'trader-clothier trader-tailor clothier',
 'Jewel':'trader-jeweller',
 'Book':'trader-bookseller skill-book',
 'Antlers':'trader-hunter tanning-rack',
 'Oar':'boat-stop boat ferry boatwright',
 'Wheel':'coach-stop',
 'Root':'rootworm-stop',
 'Laurel':'trainer train teach guild-hall follower',
 'Lily':'shrine-blessing shrine temple communion blessing word-wall',
 'Tower':'council court licence-office customs',
 'Sail':'company factor',
 'Shuttle':'weaver',
 'Drop':'dyer'}
service={k:n for n,v in groups.items() for k in v.split()}
silent={'fence','trader-fence','home'}
def mark_for(service_id,marks=None):
 """An explicit local vocabulary replaces the complete default. None is quiet."""
 if service_id in silent:return None
 if marks is None:
  if service_id not in service:raise ValueError('No public sign assignment for '+str(service_id))
  return 'Mark'+service[service_id]
 import re
 if not isinstance(marks,dict) or service_id not in marks:
  raise ValueError('No local sign assignment for '+str(service_id))
 key=marks[service_id]
 if key is not None and (not isinstance(key,str) or not re.fullmatch('Mark[A-Za-z0-9_]+',key)):
  raise ValueError('Expected a separate Mark piece or null')
 return key
def signboard(A,service_id='trader-general',x=0,y=0,z=3.327,yaw=0,board='shield',*,marks=None):
 mark=mark_for(service_id,marks)
 if mark is None:return
 if board not in boards:raise ValueError('unknown board '+board)
 if mark=='MarkTopal' and board!='bound':raise ValueError('Topal insert fits GuildBoard only')
 A(boards[board],x,y,z,yaw)
 A(mark,x,y,z,yaw)
def shape(name,*,refine=False):
 import shapely as sh
 from shapely import affinity
 def disk(x,z,r):return sh.Point(x,z).buffer(r,quad_segs=6)
 def ring(x,z,r,w=2.3):return disk(x,z,r).difference(disk(x,z,r-w))
 def slab(*pts):return sh.Polygon(pts)
 def ln(*pts,w=2.4):return sh.LineString(pts).buffer(w*.5,quad_segs=3)
 def arc(x,y,r,start,end,w=2.4):
  return ln(*[(x+r*cos(a),y+r*sin(a)) for a in np.linspace(math.radians(start),math.radians(end),max(13,1+round(abs(end-start)*.16)) if refine else 13)],w=w)
 def twin(p):return sh.union_all([p,affinity.scale(p,-1,1,origin=(0,0))])
 def leaf(x,y,a,w=3,h=10):
  p=slab((0,0),(-w,.4*h),(-w*.76,h*.67),(0,h),(w*.76,h*.67),(w,h*.4))
  return affinity.translate(affinity.rotate(p,a,origin=(0,0)),x,y)
 def star(x,y,r,n=4):
  return slab(*[(x+r*cos(j*pi/n)*(1 if j%2==0 else .31),y+r*sin(j*pi/n)*(1 if j%2==0 else .31)) for j in range(n*2)])
 def book():
  return twin(slab((0,-16),(5,-12),(16,-11),(21,-12),(21,12),(15,13),(6,12),(0,8),(0,5),(7,9),(18,10),(18,-8),(7,-9),(0,-12)))
 def laurel():
  return twin(sh.union_all([arc(0,0,23,-70,28,1.25)]+[leaf(22*cos(t),22*sin(t),math.degrees(t)+31,2.44,7.34) for t in np.linspace(-1.14,.29,6)]))
 if name=='Scales':
  a=[ln((0,-18),(0,16)),ln((-10,-19),(10,-19),w=3.4),ring(0,20,4),twin(ln((0,10),(11,14),(18,12),(21,15))),twin(ln((8,-3),(16,12),(24,-3),w=1.61)),twin(slab((6,-2),(26,-2),(23,-7),(19,-9),(13,-9),(9,-7)))]
 elif name=='Anvil':
  a=[slab((-27,9),(-15,9),(-14,13),(22,13),(22,6),(16,5),(12,1),(9,-6),(12,-13),(18,-14),(18,-18),(-15,-18),(-15,-14),(-9,-12),(-6,-6),(-9,0),(-18,2),(-23,5)),ln((-12,17),(19,17),w=1.6),star(-21,21,5)]
 elif name=='Herb':
  a=[slab((-19,1),(19,1),(17,-5),(14,-10),(6,-15),(7,-18),(-7,-18),(-6,-15),(-15,-9)),ln((-21,4),(21,4)),ln((9,7),(20,21),w=4),disk(20,21,3.6),leaf(-6,8,57,4.4,16),leaf(-4,7,-8,4,18)]
 elif name=='Cup':
  a=[slab((-17,12),(12,12),(10,-13),(7,-17),(-12,-17),(-16,-12)).difference(slab((-12,8),(6,8),(6,-11),(-10,-11))),arc(12,1,10,-95,96,3.8),ln((-13,18),(-6,21),(4,17),(10,20)),ln((-3,5),(-3,-8))]
 elif name=='Key':
  a=[ring(-7,10,11,4),ln((-2,1),(10,-21),w=4),ln((4,-9),(10,-6),(12,-9)),ln((9,-18),(16,-14),(18,-17)),star(-7,10,5)]
 elif name=='Book':
  a=[book(),twin(ln((0,-20),(8,-16),(24,-15),(24,6),w=1.7)),twin(ln((5,4),(14,6),w=1.45)),twin(ln((5,-1),(14,1),w=1.45)),ln((0,-13),(0,7))]
 elif name=='Spells':a=[star(0,4,16,6),arc(1,4,22,80,281,3.6),star(17,19,6),star(18,-8,4)]
 elif name=='Fletch':
  a=[twin(sh.union_all([ln((-13,-17),(14,19)),slab((5,14),(19,25),(15,9),(13,15)),ln((-14,-10),(-18,-21),(-8,-20))])),star(0,19,4)]
 elif name=='Shears':
  a=[twin(ring(10,-11,8,3.1)),twin(slab((-7,-5),(-4,-7),(15,24),(8,19))),disk(0,2,3)]
 elif name=='Jewel':
  a=[ring(0,-5,15,4.4),slab((-12,16),(-7,23),(7,23),(12,16),(0,7)),twin(star(20,12,5))]
 elif name=='Antlers':
  a=[twin(ln((0,-11),(14,-3),(21,6),(21,24),w=3.7)),twin(ln((17,2),(9,8),(8,19))),twin(ln((21,12),(27,19))),leaf(0,-21,0,5,15)]
 elif name=='Oar':
  a=[slab((-26,4),(25,4),(17,-8),(-14,-8),(-22,-3)),ln((-19,-14),(-8,-11),(4,-15),(14,-12),(20,-14)),ln((-13,5),(17,23),w=3.3),leaf(6,17,-58,3.68,16)]
 elif name=='Wheel':
  a=[ring(0,2,21,3.5),disk(0,2,5)]+[ln((0,2),(19*cos(j*pi/4),2+19*sin(j*pi/4)),w=1.6) for j in range(8)]
 elif name=='Root':
  a=[ln((-18,-6),(-11,2),(-7,13),(-1,21),(8,21),(14,16),(12,10),(6,9),(6,14),w=5),twin(ln((0,-20),(3,-12),(13,-10),(19,-3),w=3)),twin(leaf(8,-12,-54,3,11))]
 elif name=='Laurel':a=[laurel(),star(0,4,14,5),ln((-7,-13),(7,-13))]
 elif name=='Lily':
  a=[leaf(0,-6,0,4,30),twin(leaf(0,-8,-40,4,29)),twin(arc(15,-10,9,0,122,2)),ln((0,-20),(0,7)),twin(leaf(0,-18,-67,2.5,13))]
 elif name=='Tower':
  a=[slab((-16,-18),(-13,11),(-18,14),(-18,22),(-11,22),(-11,17),(-4,17),(-4,22),(4,22),(4,17),(11,17),(11,22),(18,22),(18,14),(13,11),(16,-18)).difference(sh.union_all([disk(0,-8,5),sh.box(-5,-22,5,-8),sh.box(-2,4,2,11)]))]
 elif name=='Sail':
  a=[ln((0,-5),(0,25)),slab((3,22),(20,0),(4,-2),(7,9)),slab((-4,16),(-19,0),(-3,-2)),slab((-24,-5),(24,-5),(14,-14),(-14,-14)),star(-16,20,5)]
 elif name=='Shuttle':a=[slab((-26,1),(-14,10),(14,10),(26,1),(14,-9),(-14,-9)).difference(sh.box(-11,-5,11,6)),twin(ln((5,-15),(16,-20))),ln((-8,-1),(8,-1)),star(0,21,6)]
 elif name=='Drop':a=[leaf(0,-6,0,10,31),arc(0,3,19,201,339,3.7),ln((-7,-20),(7,-20))]
 else:raise KeyError(name)
 return sh.union_all(a).buffer(.39,quad_segs=2).buffer(-.3,quad_segs=2).simplify(.16,preserve_topology=True)
def boss(f,x,y,z,r,metal='bronze'):
 # Peen a cut rivet into a raised square rose. The head grows from the
 # sunk shoulder and narrows to an off-centre struck flat.
 with f.at(x,y,z,axes=np.array([[1,0,0],[0,0,-1],[0,1,0]])):
  def cut(a):
   w=1+.115*cos(4*a)+.027*sin(3*a+4*x)+.022*cos(7*a+3*z)
   return r*w*cos(a),r*w*sin(a)
  count=8 if f.lod else 256
  section=[cut(j*tau/count+.132+.28*x+.23*z) for j in range(count)]
  if not f.lod:
   # The corners turn faster than the die flats. Price the largest ring
   # once, then use matching stations down to the narrower struck crown.
   from polish import die_outline
   game=getattr(f,'profile','source')=='game'
   section=die_outline(section,(.000412 if game else .00028)/1.12)
  rings=[]
  for h,w in ([(-.16,1.09)] if f.lod else [(-.16,1.11),(.13,1.12),(.355,1.024),(.635,.767),(.872,.346)]):
   rings.append([(u*w+r*.084*h,v*w,r*h) for u,v in section])
  if not f.lod:
   from polish import die_face
   return die_face(f,metal,rings,(.102*r,0,.926*r))
  # At distant range the entire rolled crown is sub-pixel. Keep all
  # eight silhouette stations, the offset tip and a closed bearing.
  seat=rings[0]
  f.face(metal,seat[::-1])
  for i,p in enumerate(seat):
   tri=[seat[i-1],p,(.102*r,0,.61*r)]
   f.face(metal,tri,uv=[(u*1.12,v*1.12) for u,v,h in tri])
def emblem(f,name):
 import shapely as sh
 design=shape(name,refine=not f.lod)
 if not f.lod:
  # Round the worked transitions with a corner-cutting subdivision. Tight tips keep a shorter shoulder.
  def roll(loop):
   a=np.asarray(loop.coords)[:-1]
   for i in range(2):
    b=np.roll(a,-1,axis=0)
    t=np.minimum(.248,(2.11 if not i else 1.17)/np.maximum(.001,np.linalg.norm(b-a,axis=1)))[:,None]
    a=np.stack([a+t*(b-a),b-t*(b-a)],1).reshape(-1,2)
   return a
  design=sh.union_all([sh.Polygon(roll(g.exterior),[roll(h) for h in g.interiors]).buffer(0).simplify(.039) for g in sh.get_parts(design)])

  # Interrupt long casts on the rolled lip. The extra stations take the
  # same doming and struck variation as the short returns.
  def ease(loop):
   p=np.asarray(loop.coords)[:-1]
   prev=np.roll(p,1,axis=0)-p
   nxt=np.roll(p,-1,axis=0)-p
   a=np.linalg.norm(prev,axis=1);b=np.linalg.norm(nxt,axis=1)
   corner=(a>1.1)&(b>1.1)&((prev*nxt).sum(axis=1)>-.4*a*b)
   before=p+.45*prev/a[:,None]
   after=p+.45*nxt/b[:,None]
   return [q for i,v in enumerate(p) for q in ([before[i],.75*v+.125*(before[i]+after[i]),after[i]] if corner[i] else [v])]
  design=sh.union_all([sh.Polygon(ease(pg.exterior),[ease(h) for h in pg.interiors]).buffer(0) for pg in sh.get_parts(design)])
  design=sh.segmentize(design,4.9)
  def struck(xy):
   x,z=xy.T
   return xy+np.stack((.084*np.sin(.65*x+.51*z),.069*np.sin(.61*x-.43*z)),axis=1)
  design=sh.transform(design,struck)
 # Chased, slightly domed cast brass. Chamfer actual boundaries, including holes.
 def station(p,depth):
  x,z=p
  return x*.01,-depth-.0016*cos(.09*x)*cos(.09*z),z*.01
 def cap(ring,depth):
  # The boundary already has 49 mm stations. Split only interior spans.
  # Adjacent faces reach the same midpoint independently.
  if not f.lod:
   edges=np.roll(ring,-1,axis=0)-ring
   length=np.linalg.norm(edges,axis=1)
   i=length.argmax()
   if length[i]>6.35:
    a,b,c=np.roll(ring,-i,axis=0)
    mid=.5*(a+b)
    cap(np.array([a,mid,c]),depth)
    cap(np.array([mid,b,c]),depth)
    return
  f.face('bronze',[station(p,depth) for p in ring],uv=ring*.01)
 def face(pg,depth):
  for t in sh.get_parts(sh.constrained_delaunay_triangles(pg)):
   cap(np.asarray(sh.orient_polygons(t).exterior.coords)[:3],depth)
 with f.at(0,-.692,-.604,pi/2):
  for s in (0,pi):
   with f.at(a=s):
    for pg in sh.get_parts(design):
     if pg.area<.06:continue
     pg=sh.orient_polygons(pg)
     if f.lod:
      face(pg.simplify(.9),.075)
      continue
     face(pg,.081)
     for loop in [pg.exterior,*pg.interiors]:
      pts=np.array(loop.coords);e=np.diff(pts,axis=0)
      n=e[:,::-1]*[1,-1];n/=np.maximum(1e-6,np.linalg.norm(n,axis=1)[:,None])
      avg=(n+np.roll(n,1,axis=0))*.5
      ring=pts[:-1];rim=ring+.43*avg
      # Carry the bronze grain along both bevels. One join on the
      # return, independent from the registered broad face.
      bands=[(rim,.057),(rim,.073),(ring+.24*avg,.07995),(ring,.081)]
      from development import panels
      quads,uv=panels([[station(pt,h) for pt in row] for row,h in bands])
      # At a tight inside corner a single rolled chart may pinch the
      # grain. Only there, go back to the natural plane of the metal.
      cuts=[[0,1,2],[0,2,3]]
      p=quads[:,cuts];u=uv[:,cuts,:2]
      r=np.linalg.qr((p[:,:,1:]-p[:,:,:1]).swapaxes(-1,-2),mode='r')
      scale=np.linalg.svd(np.linalg.pinv(r.swapaxes(-1,-2))@(u[:,:,1:]-u[:,:,:1]),compute_uv=False)
      good=((scale[:,:,0]<1.22)&(scale[:,:,1]>.815)).all(1)
      for panel,flat,ok in zip(quads,uv,good):
       f.face('bronze',panel,uv=flat[:,:2] if ok else None)
    for x,z in [(-30,0),(30,0),(0,-34)]:
     boss(f,x*.01,-.064,z*.01,.0171)
def topal_factor(f):
 from signpaint import facing
 facing(f,0)

def bathhouse_inn(f):
 from signpaint import facing
 facing(f,1)

def factor_design():
 """Blackwood Way. A square-rigged cog, three wave crests and a double ring.
 The existing blue-green glaze approximates the factor's blue pigment.
 """
 import shapely as sh
 def disc(r):return sh.Point(0,0).buffer(r,quad_segs=48)
 def stroke(*p,w=1.2):return sh.LineString(p).buffer(.5*w,quad_segs=2)
 # High aftercastle, curved clinker hull, projecting stem and open scuppers.
 hull=sh.Polygon([(-23,2),(-17,0),(-14,-3),(11,-3),(11,1),(21,1),(20,-4),
                  (17,-5),(14,-10),(-11,-10),(-16,-8),(-19,-4)])
 hull=hull.difference(sh.union_all([sh.Point(x,-6.3).buffer(.84,quad_segs=3) for x in range(-12,15,5)]))
 sail=sh.Polygon([(-12,15),(11,15),(8,10),(7.5,6),(9,0),(3,1),(-4,1),
                  (-15,-.6),(-13,5),(-12,10)])
 rig=[stroke((0,-4),(0,24),w=1.9),stroke((-13.6,15.6),(12.6,15.6),w=1.7),
      sh.Polygon([(0,24),(-5,24),(-12,21),(-7,21),(-10,18),(-4,20),(0,20)]),
      stroke((-19,-2),(-12,14)),stroke((11,15),(18,1))]
 waves=[]
 for i,half in enumerate((18,15,10)):
  z=-13-i*4.5
  waves.append(stroke(*[(x,z+1.05*sin(.51*x-.8*i)) for x in np.linspace(-half,half,17)],w=2.1))
 marks=sh.union_all([hull,sail,*rig,*waves])
 marks=marks.difference(stroke((-10.3,4.35),(-9,8),(-9,12.7),w=.86))
 # Carvers and painters use different line weights. Leave light through the aftercastle.
 cuts=[stroke((-14,-5.1),(-4,-6.5),(9,-6.35),(17,-4.9),w=.57),
       stroke((-13,-7.6),(-5,-8.6),(7,-8.45),(14,-7.2),w=.48)]
 cuts+=[sh.box(x,-2.6,x+1.26,-.47) for x in [12.3,15.4,18.4]]
 marks=marks.difference(sh.union_all(cuts))
 return disc(30.2),disc(27.45),[('glaze',marks)]

def inn_design():
 """A marsh fish above a red earthen cup on a scalloped timber cartouche."""
 import shapely as sh
 def stroke(*p,w=1.2):return sh.LineString(p).buffer(.5*w,quad_segs=3)
 def spot(x,z,r):return sh.Point(x,z).buffer(r,quad_segs=5)
 # A shallow arched head, clipped side lobes and a tapered lower foot.
 half=[(0,32),(9,31),(16,28),(21,23),(29,23),(31.5,17),(31.5,4),
       (29,-2),(24,-5),(21,-14),(19,-23),(15,-28),(9,-31),(0,-31)]
 field=sh.Polygon(half+[(-x,z) for x,z in half[-2:0:-1]]).buffer(.45,quad_segs=2)
 fish=sh.Polygon([(-26,12),(-22,16),(-16,19),(-8,20),(-4,24),(5,24),(10,18),
                  (16,13),(21,17),(26,18),(23,11),(26,3),(21,5),(16,9),
                  (7,5),(4,2),(-3,1),(-1,4),(-11,4),(-19,6),(-24,9),(-20,10)])
 cuts=[spot(-18,13.5,1.65),stroke((-13,16),(-11.5,12.4),(-12.6,9),(-14,7.6),w=1.45)]
 cuts.extend(stroke((x,15),(x+1.5,12.3),(x,9.75),w=.94) for x in (-7,-2,3,8))
 fish=fish.difference(sh.union_all(cuts))
 cup=sh.Polygon([(-15,-5),(11,-5),(10,-14),(7,-18),(.5,-20),(.5,-23),
                 (7,-24),(8,-26),(-12,-26),(-11,-24),(-4.5,-23),(-4.5,-20),(-10,-18),(-14,-13)])
 handle=stroke((10,-8),(14,-7),(16.4,-8.5),(16,-12),(12,-15),(8,-15),w=2.7)
 cup=sh.union_all([cup,handle,stroke((-16,-4),(12,-4),w=3.1)])
 cup=cup.difference(stroke((-11,-8),(-10,-12),(-7,-15),w=1.65))
 return field.buffer(-1.2),field.buffer(-3.35),[('glaze',fish),('madder',cup)]

def register(lib):
 lib.update(Medallion=lambda f:hanger(f,True),GuildBoard=lambda f:hanger(f,False))
 for name in groups:lib['Mark'+name]=lambda f,n=name:emblem(f,n)

boards={'shield':'ReedSign','round':'Medallion','bound':'GuildBoard'}
def hanger(f,roundel):
 from fittings import blade_arm,links
 blade_arm(f)
 with f.at(0,-.692,-.604,pi/2):
  if roundel:
   profile=[(.463*cos(t),.419*sin(t)) for t in np.arange(80 if not f.lod else 20)*tau/(80 if not f.lod else 20)]
   field='basalt'
   straps=[-.207,.207]
  else:
   profile=[(-.461,-.272),(-.334,-.413),(.334,-.413),(.461,-.272),(.461,.278),(.359,.375),(-.359,.375),(-.461,.278)]
   field='oak';straps=[-.363,.363]
  for x in straps:
   links(f,x,'bronze' if roundel else 'iron')
  panel(f,profile,field,'bronze' if roundel else 'iron',roundel)
  for a in (0,pi):
   with f.at(a=a):
    if roundel:
     if f.lod:continue
     for j in range(28):
      t=tau*(j+.5)/28
      if abs(sin(t))>.978:continue
      x=.413*cos(t);z=.37*sin(t)
      f.beam('ivory',(x,-.062,z),(x,-.077,z),.015,rounds=6)
    else:
     for x in straps:
      f.box('iron',x,-.074,-.006,.059,.034,.728,.005)
      for z in [-.291,.008,.284]:boss(f,x,-.091,z,.019)


def panel(f,profile,field,trim,roundel=False):
 # Single substrate with two inset faces. Continuous rolled lip replaces capped fragments.
 from scipy.spatial import Delaunay
 profile=np.array(profile)
 points=[]
 for p,q in zip(profile,np.roll(profile,-1,axis=0)):
  n=max(1,ceil(np.linalg.norm(q-p)/(.17 if f.lod or f.lean and not roundel else .09 if f.lean else .037)))
  points.extend(p+(q-p)*u/n for u in range(n))
 P=np.array(points)
 def line(size,y):
  return [(x*size,y,z*size) for x,z in P]
 f.loft('cedar',[line(.989,.056),line(.989,-.056)],cap=False)
 for a in [0,pi]:
  with f.at(a=a):
   f.socket('face',0,-.063,0)
   section=[(1.009,-.039),(1.024,-.062),(1.012,-.078),(.985,-.081),(.971,-.078),(.962,-.061)]
   if f.lod or f.lean:section=[(1.01,-.038),(1.01,-.075),(.957,-.067)]
   f.loft(trim,[line(*x) for x in section],cap=False)
   if roundel and not f.lod and not f.lean:
    f.loft(trim,[line(*x) for x in [(.939,-.059),(.933,-.071),(.921,-.069),(.916,-.059)]],cap=False)
   M=P*.974
   if not f.lod and not f.lean:
    x,y=np.mgrid[-.47:.47:.036,-.44:.435:.031]
    x[:,::2]+=.018
    pts=np.stack([x,y],2).reshape(-1,2)
    D=np.roll(M,-1,axis=0)-M
    interior=((pts[:,None,1]-M[:,1])*D[:,0]-(pts[:,None,0]-M[:,0])*D[:,1])>.013*np.linalg.norm(D,axis=1)
    M=np.vstack([M,pts[interior.all(1)]])
   for ij in Delaunay(M).simplices:
    q=M[ij]
    if np.linalg.det(q[1:]-q[:1])<1e-9:continue
    f.face(field,[(x,-.063,z) for x,z in q],uv=q)
