"""Open-sided service roofs. X along the house, Y uphill from its back wall.
The high ledger follows a surveyed straight cut in a battered retaining wall.
"""
import hashlib
import shapely as sh
from fabric import *
from curtain_panel import is_panel

@lru_cache(None)
def settlement_plan():return site_plan('backing.json')

def occupied(index):
 return any(t['chords'][0]<=index<=t['chords'][1] for t in settlement_plan())

def covered(name,bay,level):
 # Keep lights under the high version. The lower fold tucks below a one-storey
 # eave, crossing the arched heads, and needs a solid bearing bay instead.
 return level==0 and any(t['house']==name and t.get('low') and t['bays'][0]<=bay<t['bays'][1] for t in settlement_plan())

def runoff(f,W,H):
 """Return flashing, pitched bronze valley and a shoe draining to a grated gulley."""
 B=f.box
 # 1:80 to the left-hand stop. The first fold is let into the plaster.
 def bottom(x):return H-.174+(x-W)*.0125
 for i,j in [(0,.289),(.289,.471),(.471,W)]:
  def section(x):
   z=bottom(x)
   return [(x,y,h) for y,h in [(-.074,H+.263),(.075,H+.24),(.242,H+.134),(.295,z+.041),(.355,z),(.502,z+.004),(.555,z+.045),(.56,H-.037)]]
  a,b=section(i),section(j)
  for k in range(1,len(a)):
   if i==.289 and k==5:continue
   f.face('bronze',[a[k-1],b[k-1],b[k],a[k]])
   f.face('bronze',[(x,y,z-.019) for x,y,z in [a[k],b[k],b[k-1],a[k-1]]])
 for x in [0,W]:
  f.beam('bronze',(x,.517,bottom(x)),(x,.517,H-.029),.042,rounds=6)
  f.box('bronze',x,.387,(H+bottom(x))/2,.025,.337,H-bottom(x)+.017,.005)
 f.beam('iron',(0,.557,H-.047),(W,.557,H-.047),.045,rounds=7)
 x=.38;y=.43;z=bottom(x)
 stem=.392 # clear the edges of shutters and dressings
 # Open bell and neck, with a flared rolled lip below the cut.
 profile=[(z-.234,.069),(z-.14,.081),(z-.05,.143),(z-.02,.169),(z+.01,.165),(z+.01,.144),(z-.048,.126),(z-.158,.051)]
 f.loft('bronze',[[(x+r*cos(a),y+r*sin(a),h) for a in np.arange(10)*tau/10] for h,r in profile],cap=False)
 f.beam('iron',(x,y,z-.194),(x,stem,z-.574),.121,rounds=9)
 f.turn('iron',x,stem,[(-.174,.066),(.132,.061),(z-.519,.061)],10)
 f.beam('bronze',(x,stem,-.133),(x,.422,-.284),.142,rounds=9)
 f.socket('drain',x,.422,-.28)
 if f.lod:return
 # Cast collars, flared bells and two peened wall dogs per collar.
 for b in [.114,1.212,z-.572]:
  B('iron',x,stem-.028,b,.336,.081,.084,.009)
  f.turn('bronze',x,stem,[(b-.059,.066),(b-.042,.085),(b+.036,.08),(b+.067,.07)],10)
  for j in [-1,1]:
   p=x+j*.133
   f.beam('iron',(p,-.012,b),(p,stem-.031,b),.034,rounds=6)
   f.beam('bronze',(p,stem-.006,b),(p,stem+.033,b),.035,rounds=6)
 # Datum sits on the low paved yard, 455 mm below the raised house sill.
 B('basalt',x,.323,-.562,.341,.392,.332,.022)
 for j in [-1,1]:
  B('patina',x+.144*j,.323,-.417,.064,.378,.128,.011)
  B('patina',x,.323+j*.163,-.414,.237,.061,.127,.008)
 for j in range(-2,3):
  f.beam('iron',(x+.044*j,.172,-.363),(x+.044*j,.472,-.363),.025,.029,.005)

def tilefield(f,W,end,H,pitch):
 """Rolled caps taper up the fall. The first lip overhangs the gutter."""
 import random
 from roofing import _roll
 # Preserve the host cut sequence. The chipped arris and kiln phase
 # are local to this roll and cannot shift subsequent roofs or bracing.
 n=round((W-.16)/.248)
 from roofing import sheeted,sheet_field
 if sheeted(f):return sheet_field(f,W,end,H,pitch,n)
 for j in range(n):
  x=.08+(j+.5)*(W-.16)/n
  foot=f.r.uniform(.437,.488)
  m=max(2,round((end(x)-.57)*hypot(1,pitch)/.443))
  fired=f.r.uniform(.08,.38)
  phase=f.r.uniform(-.036,.036)
  last=None
  for i in range(m+1):
   t=i/m
   y=foot+t*(end(x)-foot)+phase*sin(t*pi)
   mat='smoked' if f.r.random()<fired else 'fired'
   for lip in ([True] if i==0 else [False] if i==m else [False,True]):
    v=y+(-.011 if not lip and i<m else 0)
    r=(.087 if lip else .058)+f.r.uniform(-.004,.005)
    if lip:
     last=(v,H+pitch*(v-.5)+.018,r)
    else:
     start,h,r0=last
     rise=H+pitch*(v-.5)+.006-h
     dy=v-start
     span=hypot(dy,rise)
     axis=np.array([[1,0,0],[0,dy/span,-rise/span],[0,rise/span,dy/span]])
     run=(i-1)*.443
     # The roll is cut between two developed stations. Bring its frame
     # back by the same run or every course creeps up through the wall.
     with f.at(x,start,h,axes=axis),f.at(0,-run,0):
      lap=.04 if i<m else 0.
      _roll(f,0,run,run+span+lap,0,r0,mat,starter=i==1,tail_radius=r,
            stream=random.Random(f'{x:.4f}/{start:.4f}/{r0:.5f}'))
 # Cover pans in running courses. Scribe and clip every course on the skew abutment.
 shape=sh.Polygon([(0,.482),(W,.482),(W,end(W)-.34),(0,end(0)-.34)])
 rise=.361/hypot(1,pitch)
 for i in range(math.ceil((max(end(W),end(0))-.82)/rise)):
  y=.482+i*rise
  cut=shape.intersection(sh.box(-.02,y,W+.02,y+rise+.024))
  if cut.area<.004:continue
  xy=list(sh.orient_polygons(cut).exterior.coords)[:-1]
  h=f.r.uniform(.028,.039)
  skin=[(x,v,H+pitch*(v-.5)+h-.021*(v-y)/rise) for x,v in xy]
  f.face('fired',skin,uv=[(x,(v-.482)*hypot(1,pitch)) for x,v in xy])
  for k,(x,v) in enumerate(xy):
   if abs(v-y)<.001 and abs(xy[k-1][1]-v)<.001:
    a,b=skin[k-1],skin[k]
    f.face('smoked',[(a[0],v,a[2]-.032),(b[0],v,b[2]-.032),b,a])

def shed(f,W,left,right,pitch,low):
 H=2.627 if low else 3.736
 end=lambda x:left+(right-left)*x/W
 roof=lambda y:H+pitch*(y-.5)
 def P(x,y,dz=0):return x,y,roof(y)+dz
 def back(x,inset,dz):return P(x,end(x)-inset,dz)
 # Sloped sarking. Bearing and flashing penetrate the backing below the rail.
 ring=[P(0,.505),P(W,.505),back(W,.122,0),back(0,.122,0)]
 f.loft('clay' if f.lod else 'smoked',[np.array(ring)-[0,0,.087],ring])
 length=hypot(1,pitch)
 axis=np.array([[1,0,0],[0,1/length,-pitch/length],[0,pitch/length,1/length]])
 count=math.ceil(W/.618)
 deep=max(left,right)>5.26
 depth=.317 if deep else .218
 for j in range(count):
  x0=W*j/count;x1=W*(j+1)/count
  # Stepped proxy ends inside retaining work. Exclude the gutter from the walkable roof.
  span=length*(min(end(x0),end(x1))-.762)
  with f.at(*P((x0+x1)/2,.46,-.113),axes=axis):
   f.hit(0,span/2,0,x1-x0,span,.242)
 if not f.lod:
  tilefield(f,W,end,H,pitch)
  # Laid boarding visible in the shadow of the gallery.
  n=math.ceil(W/.246)
  for j in range(n):
   a=j*W/n;b=(j+1)*W/n-.006
   r=[P(a,.547,-.053),P(b,.547,-.053),back(b,.215,-.053),back(a,.215,-.053)]
   f.loft('cedar',[np.array(r)-[0,0,f.r.uniform(.058,.071)],r],(f.r.random(),f.r.random()))
 # Rebated verge, counterflashing and rolled top edge.
 for x in [0,W]:
  f.beam('oak',P(x,.493,-.082),back(x,.156,-.082),.134,.222,.011)
  f.beam('umber' if f.lod else 'smoked',P(x,.464,.029),back(x,.21,.029),.158,rounds=8)
  f.socket('lowSeat',x,0,H-.646)
  f.socket('highSeat',*back(x,.21,-.388))
 # Broad return reaches through projecting masonry strips into both courses.
 def line(m,s,t,w,d):
  f.beam(m,back(0,s,t),back(W,s,t),w,d,.011)
 q=[back(0,.799,.087),back(W,.799,.087),back(W,.152,.225),back(0,.152,.225)]
 f.loft('iron',[np.array(q)-[0,0,.045],q])
 line('iron',.81,.079,.042,.062)
 if not f.lod:
  for x in np.linspace(.055,W-.055,round(W/.63)+1):
   f.beam('iron',back(x,.812,.092),back(x,.149,.239),.037,rounds=6)
   f.beam('bronze',back(x,.714,.084),back(x,.714,.126),.029,rounds=7)
 line('iron',.226,.173,.115,.123)
 # Principal wall plates. The uphill member takes the slope of the splayed cut.
 seat=.075+depth
 f.box('oak',W*.5,.149,roof(.32)-seat-.112,W,.358,.262,.014)
 line('oak',.525,-seat-.091,.294,.332)
 n=max(1,round(W/3.2))
 for j in range(n+1):
  x=.121+(W-.242)*j/n
  # Stepped corbels with broad bearing tails and smaller drip mould below.
  for y,sgn in [(0,1),(end(x),-1)]:
   base=roof(y+.319 if sgn>0 else y-.53)-seat-.222
   with f.at(x,y,base,0 if sgn==1 else pi):
    f.box('patina',0,.169,-.209,.257,.671,.227,.019)
    f.box('freestone',0,.228,-.064,.313,.851,.153,.017)
    if deep:
     f.beam('oak',(0,.073,-.261),(0,1.174,.372+pitch*.87*sgn),.162,.198,.013)
     if not f.lod:
      for side in [-1,1]:
       f.beam('iron',(0,.361,-.114),(.143*side,.361,-.114),.038,rounds=7)
 # Separate the gutter bed from the first rafter tails, tying them to the plate.
 for j in range(count+1):
  x=.121+j*(W-.242)/count
  if j==1:x=max(.646,x)
  dz=-.089-depth*.5
  f.beam('oak',P(x,.287,dz),back(x,.137,dz),.146,depth,.009)
  if not f.lod:
   f.beam('iron',P(x,.378,-seat-.065),P(x,.638,-.077),.054,.048,.005)
   f.beam('bronze',P(x,.332,-seat+.027),P(x,.332,-seat-.023),.047,rounds=7)
 runoff(f,W,H)
 # Hang from a measured rafter, including the hook and the sightline below it.
 if not f.lod:
  from fittings import lantern
  x=.121+round(.56*count)*(W-.242)/count
  y=.5+(end(x)-.98)*.54
  with f.at(*P(x,y,dz-.5-depth*.5)):lantern(f)

variants={}
def gallery(A,span,left,right,pitch=.47,low=False,registry=None):
 """Local origin at the house wall below the left verge. Distances to wall axes."""
 sizes=np.array([span,left,right,pitch],float)
 if sizes.shape!=(4,) or not np.isfinite(sizes).all() or type(low)!=bool:raise ValueError('finite metres and a boolean low eave')
 if not (2<=span<=10 and 1.95<=min(left,right)<=max(left,right)<=8.71 and .35<=pitch<=.65):raise ValueError('service roof outside stock range')
 if abs(left-right)>1.21*span:raise ValueError('skew beyond bearing range')
 if (2.627 if low else 3.736)+pitch*(max(left,right)-.5)+.22>7.61:raise ValueError('high seat crowds parapet')
 key='LeanTo'+hashlib.sha256(sizes.round(7).tobytes()+bytes([low])).hexdigest()[:12]
 reg=variants if registry is None else registry
 reg[key]=lambda f:shed(f,span,left,right,pitch,low)
 A(key)
 return key

def guards(scene,sizes):
 """Keep-out plans for protected pieces. sizes maps a piece key to its [along, across] metres."""
 from shapely.affinity import rotate,translate
 out=[]
 for k,x,y,z,a,*_ in scene:
  size=sizes.get(k)
  if size:out.append(translate(rotate(sh.box(-size[0]/2,-size[1]/2,size[0]/2,size[1]/2),a,origin=(0,0),use_radians=True),x,y))
 return out

def shelter(lib,at,scene,homes,specs,wall,blocks=()):
 """Continuous lean-to cover from a house back to a straight wall row behind it.

 wall names the row piece, its inner face offset from the piece axis and the
 panel length at unit scale, in metres. Bays count from the local left. The
 high ledger seats on that face. A bent row, a block or another house refuses.
 """
 half=wall['panel']/2;faces=[]
 for k,x,y,z,a,n,sx,*_ in scene:
  if not is_panel(k,wall['piece']):continue
  p=np.array([x,y])+around(0,wall['face'],a)
  faces.append(sh.LineString([p+around(s*half*sx,0,a) for s in (-1,1)]))
 edge=sh.union_all(faces);keep=sh.union_all(list(blocks))
 others={h['name']:h for h in homes if 'bays' in h}
 records=[]
 for spec in specs:
  h=others[spec['house']];x,y,z=h['centre'];a=h['yaw'];n,d=h['bays']
  i,j=spec['bays'];a0,a1=spec.get('inset',[.08,.08])
  if not 0<=i<j<=n or h['levels']<2:raise ValueError((h['name'],'check rear bays'))
  W=(j-i)*3.2-a0-a1
  origin=np.array([x,y])+around((i-n/2)*3.2+a0,1.6*d,a)
  across=np.array(around(1,0,a));up=np.array(around(0,1,a))
  def measure(X):
   p=origin+across*X;q=sh.LineString([p,p+up*9]).intersection(edge)
   if q.geom_type!='Point':raise ValueError((h['name'],X,'unseated'))
   return q.distance(sh.Point(p))
  depths=[measure(X) for X in (0,W)]
  back=[origin+across*X+up*t for X,t in zip((0,W),depths)]
  seam=sh.LineString(back)
  if max(seam.interpolate(t,normalized=True).distance(edge) for t in np.linspace(0,1,41))>.002:raise ValueError((h['name'],'bent curtain'))
  pg=sh.Polygon([origin,origin+across*W,*back[::-1]])
  if pg.intersects(keep):raise ValueError((h['name'],'tower'))
  for name,o in others.items():
   q=sh.Polygon([(o['centre'][0]+u,o['centre'][1]+v) for u,v in (around(s*1.6*o['bays'][0],t*1.6*o['bays'][1],o['yaw']) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1)))])
   if name!=h['name'] and pg.intersection(q).area>.01:raise ValueError((h['name'],'conflict with',name))
  key=gallery(at(*origin,a,h['name'],z),W,*depths,spec['pitch'],False,lib)
  records.append(dict(key=key,**spec,origin=[*origin,z],yaw=a,coverage=pg.area,front=W,depths=depths,
   footprint=[list(c) for c in pg.exterior.coords][:-1],clearUnder=3.736-.087-.33))
 return records

def place(lib,at,homes,retaining,roads,width,reserve):
 """Fit from the assembled back line and terrace trace. No supports on public paving."""
 from cityblocks import face
 obstacles={}
 for h in homes:
  if "bays" not in h:continue
  l,r=face(h,-1);x,y=face(h,1)
  obstacles[h['name']]=sh.Polygon([l,x,y,r])
 for wing in json.loads(Path('survey/blocks.json').read_text())['wings']:
  obstacles[wing['name']]=sh.Polygon(wing['footprint'])
 for k,line in roads.items():obstacles[k]=sh.LineString(np.array(line)[:,:2]).buffer(width(k)/2)
 records=[]
 for spec in settlement_plan():
  name=spec['house'];h=next(t for t in homes if t['name']==name)
  i,j=spec['bays'];l,r=spec['chords'];low=spec.get('low',False)
  x,y,z=h['centre'];a=h['yaw'];n,d=h['bays']
  if not 0<=i<j<=n or low!=(h['levels']==1):raise ValueError((name,'check rear openings'))
  a0,a1=spec.get('inset',[.368,.368])
  W=(j-i)*3.2-a0-a1
  origin=np.array([x,y])+around((i-n/2)*3.2+a0,1.6*d,a)
  across=np.array(around(1,0,a));up=np.array(around(0,1,a))
  lines=[]
  for u,v,t,b,L in retaining[l:r+1]:
   if abs(t-z-8.341)>.01:raise ValueError((name,'grade'))
   lines.append(sh.LineString([[u,v]+np.array(around(s*L/2,0,b)) for s in [-1,1]]))
  edge=sh.MultiLineString(lines)
  def measure(X):
   p=origin+across*X;ray=sh.LineString([p,p+up*11])
   q=ray.intersection(edge)
   if q.geom_type!='Point' or q.is_empty:raise ValueError((name,X,'unseated'))
   return q.distance(sh.Point(p))
  depths=[measure(X) for X in [0,W]]
  back=[origin+across*X+up*t for X,t in zip([0,W],depths)]
  seam=sh.LineString(back)
  if max(seam.interpolate(t,normalized=True).distance(edge) for t in np.linspace(0,1,81))>.002:raise ValueError((name,'bent backing'))
  pg=sh.Polygon([origin,origin+across*W,*back[::-1]])
  key=gallery(at(*origin,a,name,z),W,*depths,spec['pitch'],low,lib)
  for host,q in obstacles.items():
   if host!=name and pg.intersects(q):raise ValueError((name,'conflict with',host))
  obstacles[key]=pg
  records.append(dict(key=key,**spec,origin=[*origin,z],yaw=a,coverage=pg.area,front=W,back=seam.length,depths=depths,footprint=list(pg.exterior.coords)[:-1],passage=True,drain=[*(origin+.38*across+.422*up),z-.28]))
 Path('survey/backing.json').write_text(json.dumps(records,indent=1))
 print('Covered passages',len(records),'bearing m',round(sum(p['front'] for p in records),3),flush=True)
 return []
