"""Occupied returns between a straight party line and a faceted drum.
The two ends are independent. Floor, pane, weathering and access all use
the same cut, in metres at the host centre. Increase floors by H, never scale.
The ring (sector count, gates, half chord K and drum shift d) is rings.yard() of
the arena plan, Gideon's 36 sectors by default.
"""
from fabric import *
from functools import partial
from hashlib import sha256
import shapely as sh
import settled_flags as paving
import rings

H=3.4
def lerp(p,q,t):return p+(q-p)*t
def yaw(p,q):return atan2(*(q-p)[::-1])
def tag(*fields):
 return 'RimLink'+sha256(json.dumps(fields,sort_keys=True).encode()).hexdigest()[:12]

class Cut:
 def __init__(self,name,spec,seq,bounds,centre,ends,ring=None):
  ring=ring or rings.YARD;r=13.31+ring['d']
  self.name=name;self.use=spec['use'];self.levels=spec['levels']
  self.start=1 if self.use=='wrap' else 0
  self.open=self.use in ('forge','wrap')
  self.window=spec['window'];self.ends=ends;self.sectors=seq
  self.pose=x,y,z,a=spec['pose'];self.delta=z-centre[2]
  self.w,self.d=np.array(spec['bays'])*1.6
  self.l,self.r=bounds
  self.front=np.array([[u,self.d] for u in np.linspace(*bounds,len(seq)+1)])
  if not (-self.w-.0001<=self.l<self.r<=self.w+.0001 and self.levels in (1,2)):raise ValueError('check rear wall')
  if self.use not in ('forge','ice','smoke','wrap') or self.start>=self.levels:raise ValueError('wrong occupied level')
  if self.window is not None and not (self.levels==2 and 0<=self.window<len(seq)):raise ValueError('window outside drum cut')
  # The builder and the interior must agree on the exact surveyed chord.
  pts=[]
  for i,j in enumerate(seq):
   for s in ([-1,1] if i==0 else [1]):
    p=np.array(centre[:2])+around(s*r*ring['K'],-r,j*pi/(ring['n']/2))
    pts.append((p-[x,y])@frame(a)[:2,:2])
  self.back=np.array(pts)
  self.cells=[np.array([u,v,q,p])for u,v,p,q in zip(self.front,self.front[1:],self.back,self.back[1:])]
  self.plan=sh.Polygon([self.front[0],self.front[-1],*self.back[::-1]])
  if not self.plan.is_valid or not self.plan.exterior.is_ccw:raise ValueError('inverted chamber')
  for cell in self.cells:
   pg=sh.Polygon(cell)
   if not pg.equals(pg.convex_hull) or not pg.exterior.is_ccw:raise ValueError('folded room')
   if not 1.56<=math.dist(*cell[:2])<=4.5:raise ValueError('check bearing length')
   for p,q in (cell[[0,3]],cell[[1,2]]):
    if not 1.6<=math.dist(p,q)<=8.55:raise ValueError('unsupported span')
  if abs(sum(sh.Polygon(c).area for c in self.cells)-self.plan.area)>1e-6:raise ValueError('cell union mismatch')
  self.passX=self.w-1.6
  self.dx={'ice':-.383,'wrap':.233,'smoke':.709,'forge':0}[self.use]
  self.half=.638 if self.use=='smoke' else .793
  if self.passX-self.half+self.dx<self.l or self.passX+self.half+self.dx>self.r:raise ValueError('passage outside seat')
  self.portal=self.passX+self.dx
  self.high=(self.levels-1)*H
  self.reserve=spec.get('cheek',0.)
  if self.reserve:
   if self.open or self.levels!=2 or not ends[1] or not .22<=self.reserve<=.61:raise ValueError('invalid stair cheek')
  self.key=tag(self.front.round(7).tolist(),self.back.round(7).tolist(),self.use,self.levels,self.window,ends,self.delta,self.reserve,float(self.w))
 def foot(self):
  # A cellar rising obliquely into the bearing takes a triangular bite
  # out of the ground storey only. The upper deck spans to the original
  # chord. Harvest the full upper footprint above the vault extrados.
  if not self.reserve:return self
  from copy import copy
  c=copy(self);c.back=self.back.copy()
  c.dx-=.19;c.half+=.19;c.portal=c.passX+c.dx
  u,v=self.back[-2:];c.back[-1]=lerp(v,u,self.reserve/math.dist(u,v))
  c.cells=[np.array([a,b,q,p])for a,b,p,q in zip(c.front,c.front[1:],c.back,c.back[1:])]
  c.plan=sh.Polygon([c.front[0],c.front[-1],*c.back[::-1]])
  if not c.plan.is_valid or not sh.Polygon(c.cells[-1]).equals(sh.Polygon(c.cells[-1]).convex_hull):raise ValueError('stair cheek collapses bay')
  return c
 def survey(self):
  return dict(host=self.name,use=self.use,area=self.plan.area,outline=list(self.plan.exterior.coords)[:-1],levels=self.levels,
              groundArea=self.foot().plan.area,groundOutline=list(self.foot().plan.exterior.coords)[:-1],first=self.start,lowPass=self.foot().portal,passX=self.portal,upperLight=self.window,sectors=self.sectors,pose=self.pose)

def cuts(fit,centre,y=None):
 y=y or rings.YARD;start=0;result=[]
 if len(fit['rooms'])!=len(fit['rear']):raise ValueError('one schedule per bearing')
 for i,(name,row) in enumerate(zip(fit['rear'],fit['rooms'])):
  n=row['count'];left=i==0;right=i==len(fit['rooms'])-1;W=row['bays'][0]*1.6
  limits=[fit['cut'][0] if left else -W,fit['cut'][1] if right else W]
  seq=fit['sectors'][start:start+n];start+=n
  if len(seq)!=n or n<1 or any(j in y['gates'] for j in seq):raise ValueError('keep gates open')
  result.append(Cut(name,row,seq,limits,centre,(left,right),y))
 if start!=len(fit['sectors']):raise ValueError('unassigned drum chord')
 return result
@lru_cache(None)
def schedule():
 a=site_plan('arena.json');y=rings.yard(a)
 return {b.name:b for r in a['abutments']if r.get('rooms')for b in cuts(r,a['centre'],y)}
def replaces(name,side,index,level):
 c=schedule().get(name)
 return c is not None and side==2 and index==0 and level>=c.start and c.use!='forge'
def throat(f,c):
 # Local +Y faces into the extension. Weather stop and header remain under the lead valley.
 x=c.dx;w=c.half;B=f.box
 for sign in (-1,1):
  u=x+sign*w;v=1.6*sign
  B('brick',(u+v)/2,0,H*.5,abs(v-u),.174,H,.006,True)
  B('oak',u+sign*.067,0,1.22,.136,.263,2.443,.011)
  B('patina',u+sign*.079,0,.137,.173,.318,.274,.011)
  for z in (.364,2.106):B('iron',u+sign*.063,0,z,.156,.279,.042,.004)
 B('brick',x,0,2.856,w*2,.181,1.114,.007,True)
 B('oak',x,0,2.365,2*w+.385,.304,.17,.009,True)
 B('patina',x,0,.002,2*w+.081,.356,.038,.007)
 f.socket('pass',x,0,.021)
def floor(f,c,upper=False,openair=False):
 # The floor is a union of exact, closed splayed cells. Split collision
 # along horizontal stations rather than enclosing the splay in one box.
 for j,cell in enumerate(c.cells):
  if upper:
   p,q,a,b=cell
   f.loft('oak',[[(*u,z)for u in cell]for z in [-.188,-.039]])
   n=max(4,round(math.dist(p,q)/.218))
   for k in range(n):
    t=k/n;u=(k+1)/n
    quad=[lerp(p,q,t),lerp(p,q,u),lerp(b,a,u),lerp(b,a,t)]
    f.loft('cedar',[[(*pt,z) for pt in quad]for z in [-.046,.006]])
  else:
   paving.splayed(f,cell,.211,stone='worn' if openair else 'wet',pitch=(.748,.568),seed=str(j),rise=.007)
 x0,y0,x1,y1=c.plan.bounds
 n=math.ceil((y1-y0)/.1)
 for i in range(n):
  lo,hi=np.linspace(y0,y1,n+1)[i:i+2]
  for poly in sh.get_parts(c.plan.intersection(sh.box(x0-1,lo,x1+1,hi))):
   if poly.area<1e-9:continue
   l,a,r,b=poly.bounds
   f.hit((l+r)/2,(a+b)/2,-.092,r-l+.012,b-a+.005,.185)

def sight(f,w):
 import homestead
 homestead.bay(f,'W','ochre',w,rank=1)
def drum_face(f,lit,w=26.62*rings.K):
 # Facing the ring. Lift the sill above the header that carries the awnings.
 # w is the drum chord at the bearing, 2(13.31+d)K of the yard ring.
 B=f.box
 B('brick',0,.061,3.42,w+.032,.399,1.541,.008,True)
 B('patina',0,-.077,4.086,w+.079,.332,.121,.012)
 if lit:
  with f.at(z=4.15):sight(f,w)
 else:B('ochre',0,.082,5.849,w+.019,.229,3.432,.012,True)
 B('brick',0,.048,7.996,w+.031,.26,.945,.008,True)
 B('patina',0,-.059,7.638,w+.07,.206,.104,.011)
 for z in (5.108,7.202,8.062):
  B('oak',-w/2,-.087,z,.254,.327,.137,.008)
 B('brick',-w/2,.057,5.543,.196,.389,5.765,.009)
 B('patina',0,-.043,8.403,w+.055,.371,.164,.014)
def rake(f,p,q,high,low,full):
 import arena_parts as arena_blocks
 if full:
  arena_blocks.endwall(f,p,q,high,low)
  return
 # Open arcade supports leave a full crossing at both ends of a public passage.
 L=math.dist(p,q)
 with f.at(*p,a=yaw(p,q)):
  with f.at(z=H):
   f.slab('ochre',[(-.067,-.104),(L+.067,-.104),(L+.067,low-H-.042),(-.067,high-H-.042)],0,.227)
   f.hit(L*.5,0,1.55,L,.227,3.23)
   f.beam('patina',(0,0,high-H+.047),(L,0,low-H+.047),.123,.277,.012)
   f.box('oak',L*.5,0,.044,L+.066,.332,.221,.012)
   f.beam('oak',(0,0,high-H-.141),(L,0,low-H-.141),.183,.323,.009)
   for u,v in [(.083,.512),(.917,.512)]:
    f.beam('oak',(u*L,0,.117),(v*L,0,high+(low-high)*v-H-.203),.128,.287,.01)
   for t in (.083,.512,.917):
    z=high+(low-high)*t-H
    f.box('oak',L*t,0,z*.5,.136,.292,z,.01)
def brace(f,p,q,peak,foot,base):
 # Heads tenoned into an inclined verge beam or the flat loft sill.
 L=math.dist(p,q)
 with f.at(*p,a=yaw(p,q)):
  def head(u):return peak+(foot-peak)*u/L
  f.beam('oak',(0,0,peak-.126),(L,0,foot-.126),.252,.271,.009,True)
  for s in (1,-1):
   u=.234 if s==1 else L-.234;h=head(u);v=u+s*.743
   f.box('oak',u,0,h*.5,.214,.251,h,.009,True)
   f.box('patina',u,0,(.274+base)*.5,.297,.354,.274-base,.012,True)
   f.beam('oak',(u,0,h-.814),(v,0,head(v)-.187),.145,.183,.009)
   f.box('iron',u,0,h-.823,.24,.277,.081,.008)
   f.socket('pad',u,0,base)
   f.socket('shoulder',u,0,h)
def gully_offset(c):
 # Feed one end of the slot. Leave the grate centre and the approach
 # clear of both the projecting shoe and the collars on the downpipe.
 return (.188 if c.use=='forge' else -.188),.568

def outlet(c):
 # Outlet and gully need a complete stone bed inside the splayed edge.
 u=c.l+1.42 if c.use=='forge' else c.r-.713
 for x in [u,*np.linspace(c.l+.63,c.r-.63,8)]:
  dx,dy=gully_offset(c)
  pt=sh.Point(x+dx,c.d+.154+dy)
  if c.plan.contains(pt)and c.plan.boundary.distance(pt)>.412 and (c.use!='forge'or abs(x-c.passX)>1.367):
   return x
 raise ValueError('no clear drain bed')

def gutter(f,c,h):
 import ground_fittings
 # The high cap is the vertical upstand. Both pale lips turn down into
 # a lead-lined trough which falls to a bowl and a collared iron leader.
 x=outlet(c);B=f.box;y=c.d+.154;base=.056-c.delta
 for end in (c.l,c.r):
  a=h-.084+abs(end-x)*.012;b=h-.084
  for u,v,w,d,m in [(0,-.039,.066,.241,'patina'),(0,0,.017,.134,'iron'),(-.089,.055,.181,.051,'patina'),(.089,.031,.081,.054,'patina')]:
   f.beam(m,(end,y+u,a+v),(x,y+u,b+v),w,d,.004)
  B('patina',end,y,a+.021,.066,.265,.212,.009)
 with f.at(x,y,0):
  f.turn('iron',0,0,[(base+.26,.067),(h-.24,.067),(h-.174,.103),(h-.099,.128)],10,game_error=.0026)
  for z in np.linspace(base+.423,h-.32,max(3,round((h-base)/1.1))):
   B('iron',0,-.122,z,.086,.267,.072,.005)
   f.turn('bronze',0,0,[(z-.043,.078),(z-.037,.088),(z+.037,.088),(z+.043,.078)],10,game_error=.0022)
  dx,dy=gully_offset(c)
  f.beam('iron',(0,0,base+.299),(0,dy-.058,base+.103),.145,rounds=9)
  B('shadow',0,dy-.054,base+.094,.089,.023,.084,.006)
  with f.at(dx,dy,base+.007):ground_fittings.slot(f)
  f.socket('gully',dx,dy,base+.007)
  f.socket('rainhead',0,0,h-.084)

def outside(f,c):
 from fittings import lantern
 # One house owns a complete common boundary. At the roof step the taller
 # building owns its wall and both flashings meet masonry.
 l,r=c.ends;h=5.136-c.delta+c.high;g=3.159-c.delta+c.high
 if c.open:
  with f.at(z=.056-c.delta):floor(f,c,openair=True)
  gutter(f,c,g)
 if c.levels==2:
  with f.at(z=H):floor(f,c,upper=True)
 for i,(p,q) in enumerate(zip(c.back,c.back[1:])):
  f.beam('patina',(*p,h+.087),(*q,h+.087),.211,.253,.012)
  f.socket('bearing',*((p+q)/2),h,yaw(p,q))
 for i,(a,b)in enumerate(zip(c.front,c.front[1:])):
  f.beam('patina',(*a,g+.076),(*b,g+.076),.216,.254,.012)
  # Raked lead trough with a raised back against the wall.
  f.beam('patina',(*a,g+.124),(*b,g+.124),.099,.189,.008)
 for j,(p,q) in enumerate(((c.back[0],c.front[0]),(c.front[-1],c.back[-1]))):
  peak,foot=(h,g) if j==0 else (g,h)
  if c.use=='wrap':brace(f,p,q,H-.157,H-.157,-c.delta-.027)
  if c.use=='forge':brace(f,p,q,peak-.151,foot-.151,-c.delta-.027)
  if c.use=='wrap':rake(f,p,q,peak,foot,False)
  elif c.use=='forge':
   f.beam('patina',(*p,peak+.047),(*q,foot+.047),.137,.282,.012)
   if j==1:
    # The shared bench's wall lantern must land on timber. The vertical
    # service post also carries the longer span to the stone pier.
    u,v=lerp(p,q,.391);top=peak+.391*(foot-peak)-.177
    f.box('oak',u,v,top*.5,.211,.241,top,.012,True)
    f.box('patina',u,v,(.307-c.delta)*.5,.325,.316,.347+c.delta,.011,True)
    for z in (1.861,2.361):f.box('iron',u,v,z,.226,.267,.052,.004)
  elif j and c.reserve:
   # Load the cantilevered edge via outriggers instead of an unsupported
   # second wall running through the cellar stair.
   inner=c.foot().back[-1]
   rake(f,p,q,peak,foot,False)
   length=math.dist(p,inner)
   with f.at(*p,a=yaw(p,inner)):
    f.box('brick',length/2,0,1.593,length+.012,.226,3.674,.008,True)
    f.box('splash',length/2,0,.137,length,.294,1.016,.011)
    f.box('patina',length/2,0,.665,length,.311,.157,.012)
    f.box('oak',length/2,0,H-.228,length,.283,.21,.012)
   for t in (.389,.687,.923):
    x,y=lerp(p,inner,t);u,v=lerp(p,q,t)
    f.beam('oak',(x,y,H-.861),(u,v,H-.156),.167,.157,.009)
    f.beam('oak',(x,y,H-.173),(u,v,H-.173),.195,.206,.009)
  elif (l,r)[j] or j==0:rake(f,p,q,peak,foot,True)
  else:f.beam('patina',(*p,peak+.047),(*q,foot+.047),.157,.276,.012)
 if c.open:
  with f.at(*lerp(c.front[0],c.front[1],.68)):
   f.beam('oak',(0,-.22,2.796),(0,.68,2.796),.131,.111,.007)
   with f.at(0,.485,2.256):lantern(f)
  # Fixed stone ledge, never a stand-in for an interactive craft fixture.
  if c.use=='forge':
   with f.at(c.passX,c.d):
    f.box('basalt',0,.281,(.77-c.delta)/2,1.642,.404,.77+c.delta,.019,True)
    f.box('patina',0,.304,.816,1.778,.498,.122,.011,True)
    f.box('wet',0,.297,.636,1.706,.455,.082,.012)
    f.box('wet',0,.289,-.16,1.731,.461,.322,.014)
    for u in (-.654,.654):
     f.box('basalt',u,.413,.306,.166,.239,.616,.018)
     f.beam('patina',(u,.411,.385),(u,.509,.746),.124,.147,.012)
    for u in (-.657,.657):
     f.box('oak',u,.028,.332,.196,.249,.979,.013)
    for s in (-1,1):f.box('iron',s*.737,.295,.913,.055,.41,.065,.007)
    f.socket('station-handoff',0,1.226,-c.delta+.063)
  else:
   with f.at(*lerp(c.front[0],c.front[1],.303)):
    f.box('oak',0,.047,1.712,1.351,.268,.14,.006)
    for x in (-.44,0,.44):f.beam('iron',(x,.155,1.71),(x,.295,1.83),.038,rounds=7)
 else:
  for cell in c.foot().cells:
   f.loft('splash',[[(*u,z)for u in cell]for z in [-c.delta-.119,-.021]])
  with f.at(c.passX,c.d):throat(f,c.foot())
 if c.levels==2:
  with f.at(c.passX,c.d,H):throat(f,c)

def cover(f,xy,joined):
 from arena_parts import joint_spline
 p,q,a,b=np.c_[xy,[5.136,5.136,3.159,3.159]]
 rings.tiles(f,(p,q,a,b))
 if joined:joint_spline(f,q,b)

def assemble(lib,at,fit,hosts,centre,front,supplied,ring=None):
 # Ordinary stock remains independently available via arena_blocks.link.
 # Only rooms under this explicit schedule consume the matched fronts.
 # ring is the yard ring, rings.yard(plan); Gideon's by default.
 import arena_parts as arena_blocks
 ring=ring or rings.YARD;n=ring['n']
 gideon=n==36 and ring['K']==rings.K and not ring['d']
 width=26.62*rings.K if gideon else 2*(13.31+ring['d'])*ring['K']
 x,y,z=centre;origin=np.array(centre[:2]);result=[]
 A=at(x,y,0,fit['name'],z)
 for c,h in zip(cuts(fit,centre,ring),hosts):
  if not np.allclose(c.pose,[*h['centre'],h['yaw']],atol=1.e-6,rtol=0)or list(h['bays'])!=list([round(c.w/1.6),round(c.d/1.6)]) or c.levels!=h['levels']:raise ValueError('house and arena plan diverged '+c.name)
  U,V,Z,angle=c.pose;start,end=np.array([np.array([U,V])+around(t,c.d,angle) for t in (c.l,c.r)])-origin
  links=arena_blocks.link(lambda *args:None,c.sectors[0],len(c.sectors),[start,end],{},ring)
  lib[c.key]=partial(outside,c=c);A(c.key,U-x,V-y,c.delta,angle)
  for i,(j,k,pg) in enumerate(links):
   p,a,b,q=np.array(pg.exterior.coords)[:4]
   joined=i+1<len(links);key=tag(k,'roof',joined)
   lib[key]=partial(cover,xy=np.array([p,q,a,b])-p,joined=joined)
   A(key,*p,c.high)
   if c.levels==2:
    lit=i==c.window;face=tag('light',lit) if gideon else tag('light',lit,width)
    lib[face]=partial(drum_face,lit=lit) if gideon else partial(drum_face,lit=lit,w=width)
    at(x,y,0,c.name,z)(face,*((p+q)/2),0,j*pi/(n/2)+pi)
    supplied.add(j)
   proof=sh.Polygon(c.cells[i]@frame(angle)[:2,:2].T+[U-x,V-y])
   if proof.symmetric_difference(pg).area>.000001:raise ValueError('inner and outer cuts disagree')
   result.append((j,key,pg))
  front.append(c.survey())
 return result

def inside(f,c):
 import homestead
 from fittings import lantern
 B=f.box
 host=c
 for level in range(host.start,host.levels):
  c=host if level else host.foot()
  with f.at(z=level*H):
   floor(f,c,upper=level>0)
   pitched=level+1==c.levels
   hi,lo=(4.361,2.384)if pitched else (3.28,3.28)
   # The overhead boarding follows the rafter sections, anchored to the
   # knee posts at every facet. Hide cut edges behind a continuous fascia.
   for j,(a,b,q,p) in enumerate(c.cells):
    if pitched:
     def ring(t):
      z=lo+(hi-lo)*t
      return [(*lerp(r,s,t),z+h)for r,s,h in [(a,p,0),(b,q,0),(b,q,.116),(a,p,.116)]]
     f.loft('cedar',[ring(t) for t in np.linspace(-.014,1.014,9)])
    for k in range(4):
     t=k/4
     f.beam('oak',(*lerp(a,b,t),lo-.034),(*lerp(p,q,t),hi-.034),.113,.151,.008)
    if j+1==len(c.cells):f.beam('oak',(*b,lo-.034),(*q,hi-.034),.126,.163,.009)
    # Dry lining and masonry bearing behind the end of each bay.
    length=math.dist(q,p)
    with f.at(*((q+p)/2),0,yaw(q,p)):
     if level and j==c.window:
      B('brick',0,.078,.204,length+.073,.169,.416,.006,True)
      with f.at(z=.391):sight(f,length)
      B('brick',0,.077,(3.74+hi+.167)/2,length+.092,.187,hi+.167-3.74,.008,True)
     else:
      B('oldstone',0,.028,hi*.5,length+.101,.211,hi+.279,.007,True)
      B('patina',0,.145,.419,length,.152,.846,.011)
      B('freestone',0,.159,.865,length,.188,.113,.011)
      if c.use=='smoke' and not level and not j:
       # Ventilated curing wall behind the brining table.
       B('shadow',0,.141,2.286,1.314,.048,.543)
       for i in range(6):B('iron',0,.198,2.059+i*.091,1.36,.139,.035,.005)
      else:
       f.arch('freestone',0,.122,1.87,.713,.142,.237,11,.429)
       for s in (-1,1):B('freestone',s*.781,.143,1.364,.151,.211,1.002,.014)
       homestead.rack(f,1.317,c.use)
     B('oak',0,.078,hi-.064,length,.261,.163,.012)
   for p,q,h,g in [(c.back[0],c.front[0],hi,lo),(c.front[-1],c.back[-1],lo,hi)]:
    length=math.dist(p,q)
    with f.at(*p,a=yaw(p,q)):
     f.slab('ochre',[(-.11,-.136),(length+.11,-.136),(length+.11,g+.192),(-.11,h+.192)],0,.22)
     f.hit(length*.5,0,1.621,length+.134,.212,3.482)
     B('splash',length*.5,.094,.227,length,.148,.504,.008)
     B('patina',length*.5,.121,.501,length,.169,.101,.009)
     f.beam('oak',(0,.081,h-.05),(length,.081,g-.05),.168,.137,.012)
     n=max(1,round(length/1.83))
     for j in range(n+1):
      x=j*length/n;z=h+(g-h)*j/n
      B('oak',x,.055,z*.5,.174,.181,z+.054,.009)
      if j and c.use!='ice':
       f.beam('oak',(x,.091,1.828),(x-length/n,.091,z-.15),.105,.112,.008)
   for j,x in enumerate(c.back):
    if c.reserve and not level and j==len(c.back)-1:
     # Dress the stair-side pier square to the shortened chord. A square
     # set to the host grid would push its diagonal into the cellar vault.
     with f.at(*x,a=yaw(c.back[j-1],x)):
      B('basalt',0,0,hi/2,.375,.392,hi+.065,.008,True)
    else:B('basalt',*x,hi/2,.375,.392,hi+.065,.008,True)
   for x in c.front[[0,-1]]:B('oak',*x,lo/2,.179,.201,lo+.098,.009)
   B('oak',(c.l+c.r)/2,c.d,lo-.013,c.r-c.l+.098,.315,.151,.011)
   # Seat the hook at a known ceiling-rib station.
   a,b,q,p=c.cells[len(c.cells)//2]
   t=.408;xy=lerp(lerp(a,b,.5),lerp(p,q,.5),t)
   with f.at(*xy,lo+(hi-lo)*t-.562):lantern(f)
   if level==0:
    p,q=c.back[0],c.front[0]
    with f.at(*lerp(p,q,.495),0,yaw(p,q)):
     if c.use=='ice':
      # Drained, permanently built cooling bed, with a dry lip at the post.
      B('basalt',0,.471,.237,1.774,.704,.478,.011,True)
      B('wet',0,.468,.527,1.819,.761,.106,.008)
      for s in (-1,1):
       B('wet',s*.842,.468,.683,.119,.771,.271,.007)
       B('patina',0,.468+s*.332,.649,1.603,.098,.197,.01)
      B('shadow',0,.991,.011,1.231,.15,.019)
      for k in range(17):B('iron',(k-8)*.074,.991,.024,.021,.149,.017,.003)
     else:homestead.craft(f,'smoke',False,0,False)
   elif c.use=='wrap':
    p,q=c.front[-1],c.back[-1]
    with f.at(*lerp(p,q,.53),0,yaw(p,q)):homestead.craft(f,'wrap',True,1,False)
   else:
    p,q=c.back[0],c.front[0]
    with f.at(*lerp(p,q,.5),0,yaw(p,q)):homestead.craft(f,'drying',True,0,False)

def attach(h):
 c=schedule().get(h.name)
 if not c or c.use=='forge':return h
 if c.levels!=h.levels or abs(h.W-c.w)+abs(h.D-c.d)>.0001:raise ValueError('room does not fit host')
 def rear(f,j,l,ch,mat):
  if l or j<c.start:return False
  if (ch=='W')!=(j==1 and c.window is not None):raise ValueError('lost rear light')
  with f.at(a=pi):throat(f,c if j else c.foot())
  return True
 h.rear=rear;h.extension=partial(inside,c=c)
 if c.use=='smoke':
  h.bench-=.387
  h.checks['brine']=[-1.829,3.031,.017]
 if c.use=='ice':
  h.checks['cold']=[-1.875,3.508,.014]
  h.checks['storage']=[.749,2.758,.014]
  for r in h.reserves:
   if r['role']=='fish container':r['position']=[.749,3.65,.026,0]
 for i in range(c.start,c.levels):
  level=i*H
  u,v=(c if i else c.foot()).plan.centroid.coords[0]
  h.checks['return'+str(i)]=[u,v,level+.011]
  x=c.portal if i else c.foot().portal
  h.checks['portal'+str(i)]=[x,c.d,level+.012]
  h.views['Drum'+str(i)]=[[u,v,level+1.61],[x,c.d,level+1.45],21]
 return h

def article(A,*,start=2,count=2,depth=4.03,skew=0,use='smoke',bays=(2,1),levels=2,light=True,seating=None):
 """Place one full arena plus one house with an occupied back range.
 The arc starts south and advances one sector per step (ten degrees on the
 site's ring, or on `seating` terms as in arena.json when given). Depth is
 measured to the midpoint of the straight rear sill in plan. Skew in
 degrees rotates the house about that point. A single occupied chord
 attaches at the rightmost house bay. Both arena exits remain open.
 """
 from compose import house
 from returns import variants
 import arena_parts as arena_blocks
 ring=rings.yard(None if seating is None else dict(seating=seating));N=ring['n'];r=13.31+ring['d']
 if (type(start)!=int or type(count)!=int or not 0<=start<N or
     not 1<=count<=4 or start+count>N or not 2.75<=depth<=6 or not -20<=skew<=20):raise ValueError('check arc and rear bearing')
 if (len(bays)!=2 or not 1<=bays[0]<=4 or not 1<=bays[1]<=3 or
     (use in ('forge','ice') and levels!=1) or (use in ('wrap','smoke')and levels!=2)):raise ValueError('check rear programme')
 j=start+(count-1)*.5;normal=j*pi/(N/2);angle=normal+math.radians(skew)
 W,D=np.array(bays)*1.6;l=max(-W,W-3.2*count)
 x,y=np.subtract(around(0,-r-depth,normal),around((l+W)*.5,D,angle))
 pose=[x,y,.359,angle]
 spec=dict(pose=pose,use=use,bays=bays,levels=levels,count=count,window=0 if levels==2 and light else None)
 fit=dict(name='Rear',rear=['Host'],rooms=[spec],cut=[l,W],sectors=list(range(start,start+count)))
 c=cuts(fit,[0,0,0],ring)[0]
 pg=sh.Polygon([np.add([x,y],around(u,v,angle))for u,v in [(-W,-D),(W,-D),(W,D),(-W,D)]])
 body=sh.Polygon([np.add([x,y],around(u,v,angle))for u,v in c.plan.exterior.coords])
 # Each gate's approach: 3.12 m wide, from 12 to 27 m out on Gideon's ring, moved out with the drum.
 streets=[sh.Polygon([around(u,-v-ring['d'],g*pi/(N/2)) for u,v in [(-1.56,12),(1.56,12),(1.56,27),(-1.56,27)]]) for g in ring['gates']]
 if pg.distance(sh.Point(0,0))<r+.69 or any(street.intersection(pg.union(body)).area>1e-7 for street in streets):
  raise ValueError('keep gate approaches open')
 def frame_at(X,Y,a,g,z):
  def put(k,u=0,v=0,h=0,b=0,*scale):
   A(k,*np.add([X,Y],around(u,v,a)),z+h,a+b,*scale)
  return put
 place=frame_at(x,y,angle,'Host',.359)
 def host(k,u=0,v=0,h=0,b=0,*scale):
  if abs(v-D)<.001 and abs(b-pi)<.001:
   if abs(c.passX-u)<.001:
    if use=='forge':k='bricklight'
    elif h>=c.start*H:return
  place(k,u,v,h,b,*scale)
 house(host,bays=bays,levels=levels,blank=[2],raised=True)
 A('Arena')
 runs=[dict(start=i,uses=['gate'])for i in ring['gates']]
 for run in runs:rings.stalls(A,**run,y=ring)
 supplied=set()
 assemble(variants,frame_at,fit,[dict(centre=pose[:3],yaw=angle,bays=bays,levels=levels)],(0,0,0),[],supplied,ring)
 arena_blocks.finish(A,runs,{*ring['gates'],*c.sectors},supplied,y=ring)
 return c
