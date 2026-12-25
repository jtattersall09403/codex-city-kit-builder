"""Gideon's numbered row houses. Plans use local metres at lower-floor centre.
Wall masks run counterclockwise, beginning at the street and viewed from outside.
D is the loading door. C faces an upper gallery. W is glazed. S is blind.
"""
from fabric import *
import shopfloor
import settled_flags
H=3.4

class House:
 open_guard=False
 def __init__(self,k,spec):
  self.k=k;self.spec=spec;self.name='Tenement '+k if k.isdigit() else k;self.shell='Home'+k
  masks=spec['walls']
  n,d=map(len,masks[0][:2]);self.n=n;self.d=d
  self.levels=len(masks)
  if any(list(map(len,p))!=[n,d,n,d] or set(''.join(p))-set('SDCWG') for p in masks):raise ValueError('invalid wall schedule')
  W=self.W=n*1.6;D=self.D=d*1.6
  self.thin=d==1
  self.gallery=None
  self.checks={};self.reserves=[];self.views={}
  self.routes={}
  for i,p in enumerate(masks):
   for j,c in enumerate(p[0]):
    x=-W+1.6+j*3.2
    if c=='D':
     self.entry=[x,-D+.103,i*H,pi];self.arrival=[x,-D+(.89 if d==1 else 1.172),.032,0]
    if c=='C':
     self.gallery=[x,-D+.103,i*H,pi]
     self.checks['gallery']=[x,-D+1.103,i*H]
  self.flight=(19,4.461) if n==2 else (19,4.727)
  self.stairy=D-(1.715 if d==1 else 2.297)
  self.depth=D-self.stairy-(.129 if d==1 else .198)
  self.left=-self.flight[1]/2-(.069 if n==2 else 0)
  self.right=self.left+self.flight[1]
  for j in range(self.levels-1):
   # Narrow plans start the route at the centre of the first tread.
   # Keep the inspection foot off the nosing, measured from the flight.
   risers,run=self.flight
   first=self.left+run/(2*(risers-1)) if n==2 else max(-W+.917,self.left-.721)
   self.checks['foot'+str(j)]=[first,self.stairy+self.depth/2,H*j+(H/risers if n==2 else 0)]
   self.checks['landing'+str(j)]=[min(W-.917,self.right+.721),self.stairy+self.depth/2,H*(j+1)]
   a=self.checks['foot'+str(j)];b=self.checks['landing'+str(j)]
   self.routes['rise'+str(j)]=[a,*([] if n==2 else [[self.left,a[1],H*j+.095]]),[self.right,b[1],H*j+3.318],b]
  self.wing=spec.get('wing')
  self.openSide=None
  if self.wing:
   ring=np.array(self.wing['polygon'])
   self.openSide=3 if np.mean(ring[:,0])<0 else 1
   for j in range(self.wing['first'],self.wing['levels']):
    self.checks['return'+str(j)]=[*ring.mean(0),H*j]
   eye=ring.mean(0)*.92
   self.views['Return']=[[*eye,H*self.wing['first']+1.631],[W if self.openSide==1 else -W,0,H*self.wing['first']+1.401],18]
  if not self.thin or self.n!=2 or self.levels==1:
   self.views['Hearth']=[[-W+2.253,-.723 if self.thin else -1.544,1.454],[-W+.374,-.166 if self.n>2 or self.thin else -1.252,1.276],17]
  if self.levels>1:
   self.views['Rise']=[[max(-W+.837,self.left-1.202),-.682 if d==1 else -.513,1.365],[self.left+1.358,self.stairy+.264,1.593],20]
  # A one-bay plan is 2.93 m clear. Stand on its centre line, so a glazed street
  # bay beside the eye cannot fill the frame.
  self.views['Work']=[[W-.68,0 if d==1 else -.877,1.55],[-W+.802,.175,1.449],19]
  self.views['Entry']=[[-W+1.091,-.676 if d==1 else -1.502,1.66],[W-.788,-.475,1.446],20]
  self.programme()
  if 'occupancyFit' in spec:self.fit_occupancy(spec['occupancyFit'])
  if self.levels>1:self.views['Loft']=[[W-.885,-.718 if d==1 else -1.667,H+1.585],[-W+.681,.122,H+1.413],20]
 def fit_occupancy(self,data):
  """Adjust measured use points without moving structural door or stair datums.

  A check is a standing approach. A reserved object or actor keeps its role
  and complete dimensions. Re-run bearing and occupied travel on both meshes.
  """
  if not isinstance(data,dict) or set(data)-{'checks','places'}:raise ValueError('occupancy fields')
  def pose(v,size):
   if (not isinstance(v,list) or len(v)!=size or any(type(n) not in (int,float) for n in v)
       or not np.isfinite(v).all() or not 0<=v[2]<self.levels*H
       or abs(v[0])>self.W or abs(v[1])>self.D):raise ValueError('occupancy pose')
   return list(v)
  for key,v in data.get('checks',{}).items():
   if key not in self.checks or key.startswith(('foot','landing','return','gallery')):
    raise ValueError('unknown or structural approach '+key)
   self.checks[key]=pose(v,3)
  for role,v in data.get('places',{}).items():
   matches=[q for q in self.reserves if q['role']==role]
   if len(matches)!=1:raise ValueError('expected unique reservation '+role)
   matches[0]['position']=pose(v,4)
 def room(self):
  return dict(services=self.spec.get('services',[]),exposure=.065 if self.levels>1 else .31,shell=self.shell,exterior=self.name,door='Leaf',transform=self.entry,arrival=self.arrival,
              views=self.views,reserves=self.reserves,checks=self.checks,routes=self.routes,
              parts=[['Casement',*self.gallery]] if self.gallery else [])
 def crossed(self,j,l):
  """Whether the flight of storey j climbs over the glass of rear bay l: that bay is built blind, whatever the wall schedule says.
  Asked for by the city (`plain_stair`): Thorn's homes, on the same frame, keep their light there."""
  if not getattr(self,'plain_stair',False) or j+1>=self.levels:return False
  x=((self.n-1)/2-l)*3.2;run=self.flight[1]
  if x+.58<=self.left or x-.58>=self.right:return False
  low,high=(max(0,min(1,(x+s*.58-self.left)/run))*H for s in (-1,1))
  return high>1.01 and low-.35<2.45
 def blind(self,f,c,mat,bayof):
  """A plain bay in place of a glazed one. The glazed bay's share of the wear is still drawn from the stream, so no other part of the house changes."""
  own=f.r;ghost=type(f)(f.key,f.lod);ghost.r=own
  bay(ghost,c,mat,rank=self.spec['rank'],wooden_sill_brackets=getattr(self,'wooden_sill_brackets',True))
  f.r=type(own)(f'{f.key} blind {bayof}')
  try:bay(f,'S',mat,rank=self.spec['rank'])
  finally:f.r=own
 def build(self,f):
  B=f.box;W,D=self.W,self.D
  f.socket('arrival',*self.arrival)
  for j,p in enumerate(self.spec['walls']):
   with f.at(z=H*j):
    for i,m in enumerate(p):
     angle=i*pi/2;depth=W if i%2 else D
     mat=self.spec['style'][min(len(self.spec['style'])-1,j)]
     if not j and i==1 and self.trade=='loom':mat='ochre'
     if not j and i in (0,3) and mat in ('ashlar','brick'):mat='plaster' if self.spec['rank']>1 else 'ochre'
     if i==3 and self.levels>1 and self.n>2 and self.spec.get('wing',{}).get('name')!='North walk 2':mat='ochre'
     with f.at(*around(0,-depth,angle),0,angle):
      if i==self.openSide and self.wing['first']<=j<self.wing['levels']:
       passage(f,D,self.trade=='factor')
       continue
      for l,c in enumerate(m):
       with f.at((l-(len(m)-1)/2)*3.2,0):
        if i==2 and getattr(self,'rear',None) and self.rear(f,j,l,c,mat):continue
        if i==2 and c in 'WG' and self.crossed(j,l):self.blind(f,c,mat,(j,l));continue
        bay(f,c,mat,rank=self.spec['rank'],brace=i==0,
            wooden_sill_brackets=getattr(self,'wooden_sill_brackets',True))
    for x in np.arange(-W+3.2,W-.1,3.2):
     far=self.stairy if j+1<self.levels else D-.083
     B('oak',x,(far-D)/2,3.026,.191,far+D-.193,.213,.011)
    if j==0:paving(f,W,D,self.spec['paving'],
                   stable_mid=getattr(self,'stable_paving_mid',False))
    else:
     shopfloor.deck(f,-W+.069,W-.069,-D+.067,self.stairy,H*0)
     for start,end in [(-W+.069,self.left+(.907 if self.n==2 else 0)),(self.right,W-.069)]:
      shopfloor.deck(f,start,end,self.stairy,D-.067,0)
    if j+1<self.levels:
     with f.at(self.left,self.stairy):stair(f,*self.flight,self.depth,j+2==self.levels,open_guard=self.open_guard)
  shopfloor.deck(f,-W+.069,W-.069,-D+.067,D-.067,self.levels*H,ceiling=True)

  self.fitting(f)
  if self.wing:wing(f,self.wing,self.openSide)
  if getattr(self,'extension',None):self.extension(f)
 def programme(self):
  W,D=self.W,self.D
  rank=self.spec['rank'];s=self.spec
  upper=(self.levels-1)*H
  self.trade=s['trade']
  self.bench=-W+1.645
  if self.thin and self.n==2 and self.levels>1:self.bench=1.339
  if self.trade in ('gut','wrap','ink','dispatch','leather','wash','rinse'):self.bench=W-1.67 if self.n>2 else self.bench
  if self.trade in ('loom','vat'):self.bench=W-1.476
  if self.trade=='saddler' and self.n==4:self.bench=-1.59
  # The marker base lies at the actual working side. Activation spaces stay open.
  q=self.bench
  inside=self.thin and self.n==2 and self.levels>1
  self.under=inside
  y=-.606 if self.thin else -D+1.431
  if self.thin and self.n>2 and q<0:q+=.26
  if inside:q=1.03;y=-.637
  if self.trade=='vat':q=2.063;y=-.674
  self.checks['work']=[q,y,.019]
  if not self.thin:self.checks['central']=[.21,-.141,.021]
  if upper:
   self.checks['private']=[0,-D+(.814 if self.thin else 1.524),upper]
  if not inside:self.views['Craft']=[[min(W-1.06,max(-W+1.11,q+(2.358 if q<0 else -2.358))),-.44 if self.thin else .074,1.492],[self.bench,-D+.273,1.231],22]
  def reserve(role,x,y,z,w,d,h,a=0):
   self.reserves.append(dict(role=role,position=[x,y,z,a],extent=[w,d,h]))
  # Furniture is placed in game. Reserve floor space, paired activations
  # and the gap between the sleeping zone and the stair guard.
  if self.levels>1 or self.k!='39':
   bx=-W+1.708
   by=-D+.784
   if self.thin and self.n==2:bx=-1.472
   if self.gallery and abs(self.gallery[0]-bx)<1.873:bx+=2.953
   if not upper:bx=W-1.694 if self.n!=4 else -W+1.693;by=D-.785
   if self.k=='40':bx=W-1.686
   if self.k=='22':bx=W-1.794
   if self.k=='35':bx=-1.572
   role=next((r for r in self.spec['functions'] if 'bed' in r or 'bunk' in r),'berth')
   reserve(role,bx,by,upper+.018,2.053,.858,1.249)
   ax,ay=(bx+(1.564 if bx<0 else -1.564),by) if self.thin else (bx,by+(.979 if upper else -.979))
   self.checks['wake']=[ax,ay,upper+.018]
   reserve('wake',ax,ay,upper+.018,.921,.921,1.86)
  if self.trade in ('factor','herbs'):
   self.checks.pop('work');self.views.pop('Craft')
   self.services(reserve)
   return
  funcs=self.spec['functions']
  for i,role in enumerate(funcs):
   if 'bed' in role or 'bunk' in role:continue
   if 'container' in role or 'chest' in role:
    if self.thin:
     cx=W-.648;cy=-.749;zz=upper if self.levels>1 else 0
     if not upper:cx=-W+1.341;cy=.782
    else:cx=(.869 if self.gallery else W-1.189);cy=-D+.746;zz=upper if upper and ('storage' in role or 'armour' in role) else H if self.k=='25' else 0
    reserve(role,cx,cy,zz+.019,.562,.722,.972)
    self.checks['storage']=[cx-.875 if cx>0 else cx+.875,-.856 if self.n==2 and self.thin and upper else cy,zz+.019]
    # Approach the store past the projecting nose of the folding board.
    if self.trade=='vat':self.checks['storage'][1]=cy+.133
   elif self.k in ('19','25','36'):
    reserve(role,1.252 if i else -.627,-D+(.816 if self.thin else 1.571),H+.01,.782,.743,1.87)
   else:
    reserve(role,q+(1.06 if i and q<0 else -1.06 if i else 0),y,.021,.773,.731,1.841,pi)
  if self.trade in ('loom','vat'):
   self.views['Trade']=([[.825,-.722,1.476],[3.131,-.684,.653],20] if self.trade=='vat' else
                        [[1.172,-.688,1.406],[4.349,-.189,1.346],20])
   self.views['Workshop']=[[W-.511,.318,1.576],[.423,-.886,1.267],18]
   self.checks['finish']=[3.155,-.678,H]
   if self.trade=='loom':
    reserve('loom',3.315,.454,.021,1.352,1.036,1.835)
    self.checks['shuttle']=[2.335,-.632,.019]
   else:
    reserve('kettle',3.432,-.729,.339,.488,.488,.481)
    self.checks['helper']=[1.239,-.739,.021]
 def services(self,reserve):
  if self.trade=='factor':
   self.checks.update(mage=[2.615,-2.351,.021],client=[2.567,-.658,.021],
    vault=[-2.633,-1.903,.021],guard=[-.673,-1.573,.037],
    inventory=[3.565,-2.31,.021],factor=[-.573,-1.779,H],ledger=[.774,-1.217,H])
   reserve('Company mage',2.615,-2.351,.021,.891,.879,1.831)
   reserve('client',2.567,-.658,.021,.921,.92,1.831,pi)
   reserve('spell inventory',4.284,-2.421,.021,.569,.658,.879,pi/2)
   reserve('vault door',-1.65,-1.903,.049,1.472,.159,2.149,-pi/2)
   reserve('evidence chest',-3.819,-1.902,.026,1.067,.639,.857,-pi/2)
   # The guard stands across the raised stone returns of the inlaid band.
   reserve('guard',-.673,-1.573,.037,.881,.881,1.831)
   self.views['Hall']=[[.124,-2.478,1.58],[1.104,1.282,1.474],18]
   self.views['Vault']=[[.685,-.472,1.527],[-1.961,-1.868,1.448],20]
   self.views['Factor']=[[-.498,-.436,1.541],[2.966,-1.813,1.479],21]
   self.views['Link']=[[1.671,.123,1.671],[5.996,-.207,1.461],21]
   self.views['Hearth']=[[-1.168,.343,1.393],[-4.484,.064,1.396],19]
   self.views['Entry']=[[.86,-2.379,1.517],[-2.613,.893,1.399],19]
  else:
   self.checks.update(seller=[-1.558,-.301,.021],buyer=[-1.517,-2.246,.021],
    lab=[4.032,-1.136,.021],observer=[3.124,.117,.021],sink=[5.017,1.669,.021],
    inventory=[-3.572,-1.371,.021],dry=[3.723,-.347,H],privateStore=[-.086,-1.652,H])
   reserve('herbalist vendor',-1.558,-.301,.021,.879,.884,1.839,pi)
   reserve('buyer',-1.517,-2.246,.021,.928,.917,1.839)
   reserve('vendor inventory container',-3.84,-2.371,.024,1.07,.716,.966)
   reserve('alchemy laboratory station',5.321,-1.179,.03,2.021,1.089,2.011,pi/2)
   reserve('alchemist',4.032,-1.136,.021,.912,.91,1.836,-pi/2)
   reserve('observer',3.124,.117,.021,.921,.921,1.836)
   reserve('private container',.137,-2.526,H+.018,1.078,.654,.871)
   self.reserves[0]['role']='single bed'
   self.views['Seller']=[[1.139,-2.56,1.536],[-2.37,-.511,1.272],18]
   self.views['Drying']=[[.42,-1.136,H+1.56],[4.823,-.411,H+1.594],19]
   self.views['Lab']=[[1.413,-1.517,1.539],[5.329,-.182,1.274],18]
 def fitting(self,f):
  W,D=self.W,self.D
  if self.spec['flue'] is not None:
   x,y=self.spec['flue']
   if self.n==2 and self.thin and self.levels>1:vent(f,x,y)
   else:
    v=0 if self.thin else -1.249 if self.n==2 else (.167 if self.trade=='factor' else -.165)
    with f.at(-W,v,0,-pi/2):hearth(f,W+x,y-v,self.levels,self.spec['trade']=='bake')
   f.socket('flue',x,y,H*self.levels)
  for r in self.reserves:f.socket('reserve-'+r['role'].replace(' ','-'),*r['position'])
  with f.at(self.bench,-D if not self.under else .906,0,0 if not self.under else pi):
   if self.trade in ('herbs','factor'):pass
   elif self.trade=='vat':dyehouse(f)
   elif self.trade=='loom':warp(f)
   else:craft(f,self.trade,self.thin,self.spec['rank'],self.under)
  if self.trade in ('loom','vat'):
   with f.at(3.216,-D,H):craft(f,'scribe',True,2,False)
  if self.trade=='herbs':apothecary(f)
  if self.trade=='factor':company(f)
  if self.spec['rank']>=2 and not self.thin and self.n>2:
   with f.at(1.596 if self.trade=='herbs' else -1.537,0,H):screen(f,D,1.327)

def bay(f,c,m,w=3.2,rank=1,brace=False,wooden_sill_brackets=True):
 B=f.box
 door=c in 'DC'
 def wall(x,z,a,h):B(m,x,.067,z,a,.134,h,hit=True)
 if c=='S':wall(0,H/2,w,H)
 else:
  r=.75 if door else .58*w/3.2
  base,head=(0,2.29) if door else (1.01,2.45)
  for s in (-1,1):wall(s*(w*.5+r)*.5,H/2,w*.5-r,H)
  wall(0,(head+H)/2,2*r,H-head)
  if base:wall(0,base/2,2*r,base)
  f.bedding(m,.061,2*r,head,base,H)
  if door:
   f.socket('gallery' if c=='C' else 'load',0,.103,0,pi)
   if c=='C':f.socket('daylight',0,.247,1.612)
   B('patina',0,.126,.006,1.733,.231,.052,.006)
   # An inner planted stop overlaps all four moving leaf edges.
   for s in (-1,1):B('oak',s*.737,.143,1.139,.074,.068,2.278,.006)
   B('oak',0,.137,2.272,1.527,.104,.081,.007)
  else:
   f.socket('daylight',0,.254,1.73)
   B('quarry',0,.041,1.73,r*2+.04,.038,1.47,hit=True)
   B('patina',0,.118,.982,r*2+.337,.292,.106,.01)
   for x in (-r*.5,0,r*.5):B('oak',x,.083,1.744,.045,.059,1.464,.006)
   for z in (1.481,1.961):B('oak',0,.097,z,r*2,.067,.048,.006)
   if not f.lod:
    for j in range(3):
     for i in range(4):
      x=(i-1.5)*r/2;z=1.251+j*.48
      for s in (-1,1):f.beam('iron',(x-r*.25,.067,z-s*.237),(x+r*.25,.067,z+s*.237),.011)
  for s in (-1,1):
   B('oak',s*(r+.024),.12,(base+head)/2,.119,.147,head-base,.007)
  B('oak',0,.121,head+.043,2*r+.377,.157,.128,.009)
  B('cedar',0,.132,head+.127,2*r+.42,.177,.046,.007)
 for s in (-1,1):
  B('oak',s*(w/2-.056),.127,1.621,.111,.164,3.242,.01)
  a=.788 if door else .003
  B('oak',s*(w/2+a)/2,.137,.102,w/2-a,.08,.203,.008)
 B('oak',0,.123,3.181,w,.18,.203,.01)
 if m in ('plaster','ochre'):
  for h in (2.811,2.878):
   B('umber' if rank<2 else 'clay',0,.136,h,w-.125,.014,.043 if h<2.82 else .016,.002)
  for s in (-1,1):
   a=.806 if door else .015
   B('clay',s*(w*.5+a)*.5,.136,.341,w*.5-a,.017,.066,.002)
   B('umber',s*(w*.5-.148),.136,1.574,.045,.017,2.504,.002)
 if brace:
  with f.at(w/2,.091,0):knee(f,rank)
 if c=='G':
  for i in range(-3,4):
   B('iron',i*.157,.169,1.723,.038,.045,1.459,.004)
   for z in (1.268,2.183):f.beam('bronze',(i*.157,.163,z),(i*.157,.249,z),.033,rounds=6)
  for z in (1.268,2.183):B('iron',0,.186,z,1.249,.054,.073,.007)
 if c in ('W','G'):
  for s in (-1,1):
   if wooden_sill_brackets:
    B('oak',s*r*.787,.173,.855,.109,.136,.181,.008)
    f.beam('cedar',(s*r*.787,.142,.606),(s*r*.787,.234,.891),.071,.102,.006)
    if rank>1:
     for j in (-1,1):
      with f.at(s*r*.787+j*.036,.185,.753,j*pi/2):shopfloor.bloom(f,0,0,0,.088,.112,'patina')
   if not f.lod:
    for z in (1.184,2.288):f.beam('iron',(s*(r+.049),.185,z),(s*(r+.049),.205,z),.032,rounds=7)

def stair(f,n,run,depth,top,*,open_guard=False):
 B=f.box;step=H/n;tread=run/(n-1)
 for j in range(n-1):
  x=(j+.5)*tread;z=(j+1)*step
  B('cedar',x,depth/2,z-.032,tread+.022,depth,.064,.007)
  B('oak',x-.5*tread+.021,depth*.5,z-step*.58,.045,depth-.023,step*.89,.006)
  f.hit(x,depth/2,z-step*.52,tread+.004,depth,step*1.04)
 for y in (.021,depth-.041):
  f.beam('oak',((.42 if y<.1 else -.049),y,step+(.135 if y<.1 else -.166)),(run+.045,y,H-.166),.178,.08,.01)
 B('oak',run+.021,depth/2,H-step*.5,.055,depth+.033,step+.062,.008)
 short=run<4.7
 start=.865 if short else .123
 shopfloor.rail(f,start,step+start*.711,run-.71,H-.54,.004,open_guard=open_guard)
 if not short:
  for h in (.11,.224):B('oak',start,.004,h,.172,.168,.134,.009)
  f.beam('oak',(-.008,.017,.059),(.601,.017,.463),.151,.111,.011)
 for j in range(n-1):
  if not f.lod:
   z=step*(j+1)
   for t in (.113,depth-.119):f.turn('iron',tread*(j+.287),t,[(z-.005,.013),(z+.001,.014)],6)
 corner=.855 if run!=4.727 else 0
 shopfloor.rail(f,corner,H,run-.553,H,.015,open_guard=open_guard)
 if top:
  with f.at(corner,.015,H,pi/2):shopfloor.rail(f,0,0,depth-.015,0,0,start=False,open_guard=open_guard)
 B('oak',run/2,-.056,H-.164,run+.192,.137,.271,.008,hit=open_guard)

def houses():
 for k,spec in site_plan('homestead.json').items():
  h=House(k,spec);h.plain_stair=True
  yield h
def dark():
 """The rear bays built blind because a stair climbs over them, as (storey, bay) by exterior name. The street side builds
 the same bays solid, so no window shows from outside that is a plain wall within."""
 return {h.name:{(j,l) for j,storey in enumerate(h.spec['walls']) for l,c in enumerate(storey[2]) if c in 'WG' and h.crossed(j,l)} for h in houses()}
def register(lib):
 for h in houses():lib[h.shell]=h.build
def rooms():return {h.name:h.room() for h in houses()}

def knee(f,rank):
 # Short quadrant between the front post and the binding joist.
 B=f.box
 B('cedar',0,.128,2.447,.225,.162,.152,.009)
 B('oak',0,.356,2.903,.195,.604,.105,.006)
 pts=[(.074,2.382),(.132,2.382)]
 for t in np.linspace(0,pi/2,12):
  pts.append((.588-.438*cos(t),2.396+.455*sin(t)))
 pts.extend([(.603,2.871),(.074,2.871)])
 # Sweep one continuous timber around the quadrant. Separate closed
 # slices cut a chamfer into every interior joint and pinch the first turn.
 f.loft('oak',[[(-.083,y,z),(-.083,y,2.876),(.083,y,2.876),(.083,y,z)]
               for y,z in pts[1:-1]])
 B('oak',0,.124,2.658,.161,.093,.407,.006)
 for z,y in ((2.466,.153),(2.901,.511)):f.beam('iron',(-.119,y,z),(.119,y,z),.033,rounds=7)
 if rank>0:
  for s in (-1,1):
   with f.at(.087*s,.172,2.687,s*pi/2):shopfloor.bloom(f,0,0,0,.147,.148,'patina')

def paving(f,W,D,m,*,stable_mid=False):
 B=f.box
 B('flags',0,0,-.094,W*2,D*2,.188,hit=True)
 if f.lod and not stable_mid:return
 p=.4 if m=='clay' else .5333333333333333
 nx=round(W*2/p);ny=round(D*2/p)
 for j in range(ny):
  for i in range(nx):
   # Use a keyed tile draw in the opt-in family; changes to former
   # frame/detail RNG consumption never change the floor pattern across cuts.
   q=random.Random(f'{f.key}:paving:{i}:{j}') if stable_mid else f.r
   v=q.random();x=(i+.5)*p-W;y=(j+.5)*p-D
   def tile_face(mat,u,v,w,d,z):
    f.face(mat,[(u-w/2,v-d/2,z),(u+w/2,v-d/2,z),
                (u+w/2,v+d/2,z),(u-w/2,v+d/2,z)])
   if v<.041:
    # A salvaged line of old bricks in lieu of a cracked paving tile.
    for a in (-1,1):
     for b in (-1,0,1):
      mat='clay' if a*b!=1 else 'umber'
      u=x+a*p*.249;v=y+b*p/3;w=p*.5-.007;d=p/3-.006
      if f.lod:tile_face(mat,u,v,w,d,.012)
      else:B(mat,u,v,-.009,w,d,.042,.006)
   else:
    tile=m if v>.267 else ('umber' if m=='clay' else 'basalt' if m=='damp' else 'flags')
    z=q.uniform(-.013,-.007)
    if f.lod:tile_face(tile,x,y,p-.007,p-.007,z+.022)
    else:settled_flags.fitted(f,tile,(i,j),x,y,z,p-.007,p-.007,.044,.007)

def hood(f,run,cross):
 """The hood that carries the smoke from the mantel to the shaft: brick, inside the outline of its four rings.

 A lip stands on the mantel, the courses over the fire are black with soot, and a moulded band turns each bend.
 """
 rings=np.array([(0,.727,.287,.404,1.796),(cross*.23,.51,.273,.474,2.341),(cross*.523,.308,.258,run*.47,2.701),(cross,.261,.245,run,3.275)])
 def ring(z,inset=0.):
  """Four corners at a height, that much inside the outline at the front and at both sides. The back is in the wall."""
  t,w,d,c=(float(np.interp(z,rings[:,4],rings[:,i])) for i in range(4));w-=inset
  return np.array([(-t-w,c-d,z),(-t+w,c-d,z),(-t+w,c+d-inset,z),(-t-w,c+d-inset,z)])
 if f.lod:return f.loft('brick',[ring(z) for z in rings[:,4]])
 r=random.Random(f.key+' hood');S=(2,3,1)          # from outside, a side's left corner: the front, the left side, the right side
 def brick(m,side,a,b,z0,z1,out,back):
  """One brick on one side of the hood, from a to b along it, its face following the slope."""
  def at(e,z,inset):R=ring(z,inset);i=S[side];return R[i]+(R[(i+1)%4]-R[i])*e
  A,B,C,D=at(a,z0,out),at(b,z0,out),at(b,z1,out),at(a,z1,out);i,j,k,l=at(a,z0,back),at(b,z0,back),at(b,z1,back),at(a,z1,back);s=(r.random(),r.random())
  for q in ((A,B,C,D),(i,A,D,l),(B,j,k,C),(i,j,B,A),(D,C,k,l)):f.face(m,q,s)
 wide=lambda side,z:float(np.linalg.norm(np.subtract(*(ring(z)[(S[side]+i)%4] for i in (0,1)))))
 def band(z,h,lean=.026):f.loft('patina',[ring(z,lean),ring(z+.3*h,0),ring(z+.72*h,0),ring(z+h,lean)],cap=False,wrap=False)
 LIP,PITCH,JOINT=1.89,.0775,.008;BRICK=.022;BED=BRICK+.009;DEEP=.07;SOOTY,PLAIN=4,2
 BEND=LIP+PITCH*(SOOTY+PLAIN)
 f.loft('patina',[ring(z,BED) for z in (LIP-.03,2.341,BEND+.03)],cap=False,wrap=False)          # the mortar the bricks lie in
 band(1.822,LIP-1.822,.034);band(BEND-.012,.088,.03);band(2.701-.036,.076,.03);band(3.19,.082,.03)
 for k in range(SOOTY+PLAIN):
  # Seven stretchers across the front, in bond, and three back along each side: black over the fire, then the brick's own red.
  z=LIP+k*PITCH;top=z+PITCH-JOINT;bed=BRICK+r.uniform(-.002,.002);stock='smoked' if k<SOOTY else None
  for side,m in ((0,7),(1,3),(2,3)):
   cut=[0,*[(i+.5*(k%2))/m+r.uniform(-.008,.008) for i in range(1-k%2,m)],1]
   for a,b in zip(cut,cut[1:]):
    e=JOINT/2/wide(side,z);m_=stock or ('smoked' if k==SOOTY and r.random()<.45 else 'fired');brick(m_,side,a+(e if a else 0),b-(e if b<1 else 0),z,top,bed+(r.uniform(0,.005) if 0<a and b<1 else 0),DEEP)
 # From the first bend to the shaft the flue is laid in the shaft's own bond.
 f.loft('brick',[ring(z,BRICK) for z in (BEND+.03,2.701,3.275)],cap=False,wrap=False)
 # Where it leans out over the room it hangs from the joists: a strap round it, and a flat bar up from each side.
 z=2.94;f.loft('iron',[ring(z-.03,.02),ring(z-.03,.006),ring(z+.03,.006),ring(z+.03,.02)],cap=False,wrap=False)
 for i in (0,1,2,3):
  x,y,_=ring(z)[i]*.88+ring(z).mean(0)*.12;f.beam('iron',(x+(.05 if i in (1,2) else -.05),y,z-.02),(x+(.05 if i in (1,2) else -.05),y,3.36),.034,.011)

def firebox(f):
 """The box behind the arch: black back and splayed cheeks, set as deep as the wall allows, an iron plate where the fire leans.

 Its back stood near the arch's own face in clean brick, and from across the room it read as a doorway bricked up."""
 B=f.box;Y=.255;FRONT=.46;          # studs of the wall stand .21 out behind it, and a window's sill .28
 low,top=.15,1.42;inner,mouth=.352,.4855
 B('brick',0,.19,.764,1.251,.11,1.237)
 if f.lod:
  f.face('smoked',[(inner,Y,low),(-inner,Y,low),(-inner,Y,top),(inner,Y,top)])
  for s in (-1,1):
   q=[(s*mouth,FRONT,low),(s*inner,Y,low),(s*inner,Y,top),(s*mouth,FRONT,top)];f.face('smoked',q if s>0 else q[::-1])
  return
 # Soot is thickest at the back and low in the corners: the bricks there are black, and those by the mouth and the crown keep some red.
 r=random.Random(f.key+' firebox');inside='shadow'
 B('shadow',0,Y-.006,(low+top)/2,2*inner+.02,.012,top-low,.001)
 for j in range(7):
  z=low+.092+j*.18
  cut=[-1,*[(-1+2*(i+(.5 if j%2 else 0))/3) for i in range(1-j%2,3)],1]
  for a,b in zip(cut,cut[1:]):B('smoked' if j>5 or j==5 and r.random()<.5 else inside,(a+b)/2*inner,Y+.012+r.uniform(0,.006),z,(b-a)*inner-.007,.03,.172,.004)
  for s in (-1,1):
   for a,b in ((0,.5),(.5,1)) if j%2 else ((0,.28),(.28,.78),(.78,1)):
    m='smoked' if b==1 or j>4 and r.random()<.6 else inside
    P=lambda k:(s*(inner+(mouth-inner)*k),Y+(FRONT-Y)*k)
    q=[(*P(b),z-.09),(*P(a),z-.09),(*P(a),z+.09),(*P(b),z+.09)];f.face(m,q if s>0 else q[::-1])
 # A cast plate leans against the back, its rim moulded; soot lies on the hearthstone before it.
 with f.at(0,Y+.056,.158,axes=np.array([[1,0,0],[0,1,-.07],[0,.07,1.]])):
  B('iron',0,0,.29,.50,.022,.58,.004)
  for s in (-1,1):B('iron',s*.238,.014,.29,.03,.02,.58,.005)
  for z in (.015,.565):B('iron',0,.014,z,.50,.02,.03,.005)
  f.loft('iron',[[(u*k,y,.30+v*k) for u,v in ((0,-.15),(.11,0),(0,.15),(-.11,0))] for y,k in ((.010,1),(.022,.72))][::-1],cap=False,wrap=False);f.face('iron',[(u*.72,.022,.30+v*.72) for u,v in ((0,-.15),(.11,0),(0,.15),(-.11,0))][::-1])
 B('shadow',0,.45,.1535,.74,.34,.005)

def hearth(f,run,cross,levels,bread):
 # Wall-frame +Y faces into the room. Cross is measured towards local -X.
 B=f.box
 B('basalt',0,.459,.078,1.658,.902,.148,.014,True)
 firebox(f)
 for s in (-1,1):
  for i in range(5):
   B('fired',s*.61,.425,.244+.187*i,.251,.494,.184,.008)
  B('basalt',s*.61,.429,1.132,.29,.506,.094,.006)
  f.hit(s*.61,.431,.576,.248,.494,1.115)
 with f.at(a=pi):f.arch('fired',0,-.42,1.155,.483,.202,.479,13,.374)
 B('patina',0,.375,1.757,1.619,.609,.132,.012,True)
 B('smoked',0,.331,1.555,1.403,.337,.399,.009)
 B('oak' if not bread else 'basalt',0,.655,1.742,1.662,.134,.17,.008)
 for s in (-1,1):
  B('patina',s*.61,.414,1.41,.221,.381,.531,.008)
  B('iron',s*.61,.711,1.748,.062,.044,.176,.005)
 # Carry smoke in a corbelled chase to the actual surveyed chimney.
 hood(f,run,cross)
 B('brick',-cross,run,(levels*H+3.214)/2,.488,.491,levels*H-3.214,.01,True)
 for i in range(1,levels):
  B('patina',-cross,run,H*i+.141,.577,.572,.288,.012)
  if f.lod:continue
  # Upstairs the shaft stands in a moulded foot on the boards, and goes out through a collar under the joists.
  for z,w,h in ((.306,.541,.043),(.337,.513,.021),(H-.379,.513,.023),(H-.345,.545,.045),(H-.308,.574,.03)):B('patina',-cross,run,H*i+z,w,w,h,.008)
 if bread:
  for s in (-1,1):B('iron',s*.437,.646,1.067,.073,.073,.235,.008)
  f.socket('oven',0,.985,.025)

def vent(f,x,y,*,levels=2):
 # The narrow smoke room draws through a clay-lined rear exhaust into the loft.
 B=f.box
 B('brick',x,1.429,1.486,.766,.223,2.972,.007,True)
 B('shadow',x,1.301,1.593,.583,.059,.606,.005)
 for j in (-2,-1,0,1,2):B('iron',x+.112*j,1.257,1.592,.036,.061,.655,.004)
 for z in (1.285,1.902):B('patina',x,1.278,z,.816,.184,.104,.009)
 if levels>2:
  # Continue up the rear pier beside the intermediate flights. Turn
  # to the roof socket only above the highest occupied landing.
  u=x-.756
  z=levels*H-1.015
  f.beam('brick',(x,1.39,2.747),(u,1.346,3.221),.316,.306,.008)
  B('brick',u,1.346,(z+3.096)/2,.345,.313,z-3.096,.008,True)
  f.beam('brick',(u,1.346,z-.11),(x,y,z+.76),.323,.312,.008)
  B('brick',x,y,z+.831,.375,.331,.394,.01,True)
  return
 # The flue stands clear of the bed under the end wall, then turns back to its chimney above head height.
 u=x+.35
 f.beam('brick',(x,1.431,2.766),(u,y,3.294),.337,.333,.007)
 B('brick',u,y,4.482,.375,.331,2.475,.01,True)
 f.beam('brick',(u,y,5.63),(x,y,6.25),.352,.324,.008)
 B('brick',x,y,6.487,.375,.331,.653,.01,True)

def passage(f,D,formal=False):
 B=f.box
 for s in (-1,1):
  B('plaster' if formal else 'brick',s*(D+1.166)/2,.065,H*.5,D-1.166,.13,H,hit=True)
  B('oak',s*1.179,.072,1.37,.223,.39,2.745,.013,True)
  for z in (.189,2.374):
   B('patina',s*1.183,.067,z,.314,.445,.205,.01)
  for z in (.326,2.248):
   B('iron',s*1.177,.084,z,.268,.416,.051,.004)
  B('oak',s*(D-.042),.051,1.657,.192,.317,3.311,.006)
  f.beam('oak',(s*1.23,.175,1.654),(s*min(D-.111,2.141),.175,2.56),.159,.152,.011)
 B('oak',0,.052,2.538,D*2,.389,.221,.009,True)
 B('ochre',0,.062,2.996,D*2,.133,.808)
 B('patina',0,.018,.006,2.332,.492,.061,.008,True)
 f.socket('passage',0,0,.027)

def wing(f,w,side):
 B=f.box
 p,a,b,q=poly=np.array(w['polygon'])
 ls=[p,a,b,q];west=side==3
 def pos(a,b,t):return (1-t)*a+t*b
 def plank(m,z0,z1):
  if m=='flags':settled_flags.splayed(f,poly,z1-z0,stone='freestone',seed=w['name'])
  elif w.get('turn') and not f.lod:
   from street_turn import deck
   deck(f,poly,z0,z1)
  else:f.loft(m,[[(*v,z) for v in poly] for z in [z0,z1]])
  if w.get('turn'):
   from street_turn import support
   return support(f,poly,z0,z1)
  # A splayed room has no single rectangular collision box. The narrow
  # strips abut within the wall thickness and overlap at cut edges.
  n=ceil(np.ptp(poly[:,0])/.081)
  for i in range(n):
   strip=np.array([pos(a,b,t) for a,b in [(p,a),(q,b)] for t in (i/n,(i+1)/n)])
   lo=strip.min(0);hi=strip.max(0)
   Bx,By=hi-lo
   f.hit(*((lo+hi)/2),(z0+z1)/2,Bx+.021,By+.019,z1-z0)
 for j in range(w['first'],w['levels']):
  with f.at(z=j*H):
   plank('oak' if j else 'flags',-.174,0)
   for idx,(l,r) in enumerate([(p,a),(a,b),(b,q),(q,p)]):
    if idx==(1 if west else 3):continue
    dist=np.linalg.norm(r-l);n=max(1,round(dist/3.2))
    if w.get('turn') and idx in (0,2):n=w['counts'][idx//2]
    width=dist/n
    for i in range(n):
     with f.at(*pos(l,r,(i+.5)/n),0,atan2(*(r-l)[::-1])):
      kind='S' if idx%2 or (idx==2 and (i%2 or not j)) or width<2.22 else 'W'
      bay(f,kind,'plaster' if w['name']=='Guild link' else 'brick' if not j else 'ochre',width)
      if idx in (0,2) and kind=='S' and width>=2.1:rack(f,min(2.668,width-.382),w['name'])
   # Two bonded wedge joints at the corners of each face.
   for pt in poly:
    B('oak',*pt,1.69,.299,.302,3.377,.009,True)
   n=ceil(max(np.linalg.norm(q-b),np.linalg.norm(p-a))/.629)
   for i in range(n):
    t=(i+.5)/n
    f.beam('oak',(*pos(p,a,t),3.12),(*pos(q,b,t),3.12),.154,.199,.012)
   if w['name'] in ('Netmakers','North walk 1','East bend'):
    for v in (.182,.803):
     start=pos(pos(p,q,v),pos(a,b,v),.044)
     end=pos(pos(p,q,v),pos(a,b,v),.956)
     B('oak',*start,2.857,.165,.165,.728,.007)
     B('oak',*end,2.857,.165,.165,.728,.007)
     f.beam('oak',(*start,2.542),(*end,2.542),.093,.117,.007)
   f.socket('station-'+w['name'].replace(' ','-')+'-'+str(j),*poly.mean(0),0)
   if j==w['levels']-1:plank('oak',H-.202,H-.017)

def rack(f,w,t):
 B=f.box
 for s in (-1,1):
  B('oak',s*(w/2-.085),.218,1.581,.143,.178,2.581,.008)
  f.beam('cedar',(s*(w/2-.078),.236,.747),(s*(w/2-.078),.526,1.034),.08,.099,.006)
 for z in ([.812,1.541,2.149] if t in ('North walk 2','Bank turn') else [1.062,2.261]):
  B('cedar',0,.339,z,w,.438,.094,.008)
  for i in range(6):
   x=w*((i+.5)/6-.5)
   f.beam('iron',(x,.21,z-.193),(x,.393,z-.17),.039,rounds=6)
 f.hit(0,.326,1.456,w,.4,2.139)

def screen(f,D,portal):
 B=f.box
 for s in (-1,):
  l=D-portal-.066
  y=s*(portal+l/2)
  B('plaster',0,y,1.566,.123,l,3.132,hit=True)
  for a in (portal,D-.241):B('oak',0,s*a,1.549,.182,.139,3.099,.008)
  for z in (.144,.937,2.433):B('oak',0,y,z,.176,l,.133,.01)
  f.beam('oak',(0,s*(portal+.016),1.062),(0,s*(D-.265),2.382),.189,.136,.008)
 B('oak',0,-(D+portal)/2,2.967,.213,D-portal+.067,.211,.009)

def craft(f,t,narrow,rank,under):
 B=f.box;wet=t in ('wash','soak','smoke','ice','rinse','gut','oil','ink')
 w=1.417 if narrow else 1.959
 d=.254 if narrow else .691
 z=.843 if not wet else .742
 # Deeply fixed ledge at a working window. No loose station or seat.
 for s in (-1,1):
  x=s*(w*.5-.168)
  B('oak',x,.209,z*.5,.097,.148,z,.008)
  f.beam('oak',(x,.189,z*.44),(x,d+.043,z-.065),.107,.137,.008)
  if not f.lod:
   f.beam('iron',(x,.215,z*.463),(x,.337,z*.463),.033,rounds=7)
 if wet:
  B('patina',0,.139+d/2,z-.051,w,d,.122,.013,True)
  for s in (-1,1):B('basalt',s*(w-.089)/2,.139+d/2,z+.062,.089,d,.154,.009)
  for y in (.164,d+.108):B('basalt',0,y,z+.068,w-.156,.052,.144,.008)
  for x in (-.36,0,.36):B('iron',x,.29,z+.014,.022,.19,.039,.005)
  B('shadow',0,d+.227,.019,.887,.166,.029)
  for i in range(-9,10):
   B('iron',i*.045,d+.227,.034,.019,.179,.019,.003)
  for y in (d+.144,d+.309):B('iron',0,y,.034,.901,.026,.032,.003)
 elif t in ('splice','leather','wrap','repair','saddler','packing'):
  B('oak',0,.254,.479,w,.226,.921,.011,True)
  for i in range(4):B('cedar',0,.319+i*d*.18,.959,w+.051,d*.187,.098,.006)
  B('iron',0,.384,.732,w-.072,.061,.082,.005)
  for j in range(7):
   x=(j-3)*w/7.4
   f.beam('iron',(x,.394,.726),(x,.497,.753),.041,rounds=7)
 else:
  B('oak',0,.111+d/2,z-.054,w+.067,d,.114,.008,True)
  if t in ('scribe','ledger','samples','serve'):
   B('cedar',0,d+.108,z-.076,w+.151,.064,.151,.01)
   for i in range(6):shopfloor.bloom(f,(i-2.5)*w/6,d+.077,z-.134,.192,.124,'patina')
  if t in ('drying','seeds','dispatch','guard'):
   for j in range(6):B('cedar',(j-2.5)*w/5,.304,.467,.078,.264,.759,.006)
   for z0 in (.199,.482):B('cedar',0,.302,z0,w,.346,.064,.005)
  if t=='mill':B('basalt',0,.407,.416,w-.26,.494,.799,.013,True)
  if t=='wax':
   B('iron',0,.185,1.913,w+.266,.105,.071,.009)
   for i in (-2,-1,0,1,2):f.beam('iron',(i*w/5,.185,1.919),(i*w/5,.367,1.881),.036,rounds=6)

def warp(f,*,hand=1):
 # The weave interaction has its own floor envelope. Two posts carry the
 # winding rails at the blank end, clear of the shuttle and egress.
 B=f.box
 # On the left work bay the flue occupies the wall. Set the upright
 # inboard of the masonry and turn the winding rails toward the loom.
 with f.at(1.476 if hand>0 else -.725,1.682,0,hand*pi/2):
  for s in (-1,1):
   x=s*1.109
   B('oak',x,.257,1.581,.143,.208,3.171,.009,True)
   B('patina',x,.255,.118,.251,.329,.239,.014)
   # Wedges transfer the warp load to the plinth. Pin through the toe.
   B('cedar',x,.425,.148,.184,.392,.165,.012,True)
   B('patina',x,.472,.056,.197,.373,.091,.006)
   f.beam('oak',(x,.568,.175),(x,.327,.631),.117,.109,.008)
   f.beam('iron',(x-.106,.538,.183),(x+.106,.538,.183),.036,rounds=8)
   for z in (.391,1.442,2.486):
    B('iron',x,.259,z,.173,.241,.054,.006)
    f.beam('bronze',(x,.351,z),(x,.41,z),.051,rounds=6)
  for z in (.283,.813,2.069,2.363):
   B('cedar',0,.27,z,2.498,.113,.128,.011)
   for s in (-1,1):
    B('oak',s*1.126,.387,z,.067,.162,.078,.008)
  # Narrow winding cross with fixed bobbin pin holes in the upper band.
  for s in (-1,1):
   f.beam('oak',(-.362,.328,2.218+s*.134),(.362,.328,2.218-s*.134),.061,.049,.005)
  for j in range(-5,6):
   if not j:continue
   f.beam('cedar',(j*.173,.301,2.059),(j*.173,.446,2.08),.036,rounds=8)
  f.beam('bronze',(0,.305,2.218),(0,.378,2.218),.047,rounds=8)
  f.hit(0,.286,1.311,2.433,.173,2.284)
  f.socket('warp',0,.416,1.631)
 # A shallow board under the street light, with a cleated rear edge.
 B('cedar',0,.258,.817,1.815,.251,.097,.006,True)
 B('oak',0,.169,.43,1.759,.081,.769,.007)
 B('ochre',0,.25,.427,1.718,.109,.656,.006)
 B('cedar',0,.291,.107,1.783,.121,.124,.008)
 B('smoked',0,.304,.229,1.695,.014,.048,.003)
 B('cedar',0,.321,.724,1.803,.089,.101,.006)
 for x in (-.831,0,.831):
  B('oak',x,.289,.426,.104,.152,.679,.006)
  f.beam('iron',(x,.34,.174),(x,.383,.174),.035,rounds=7)
 for i in (-1,1):
  x=i*.674
  f.beam('cedar',(x,.148,.44),(x,.363,.781),.081,.079,.008)
  B('iron',x,.207,.412,.107,.127,.049,.003)

def dyehouse(f,*,hand=1):
 # An open masonry seat with an iron bearing ring, sized to receive a
 # separate copper kettle. A trapped stone drain follows the wet edge.
 B=f.box
 for j in range(3):
  z=.121+j*.213
  for k in range(13):
   def p(a,r,y):return (r*cos(a)+.108,r*sin(a)+.871,y)
   a=(k+.012+j*.499)*tau/13;b=a+.976*tau/13
   # Continuous inner mortar bed. Leave an open radial cavity for the pot.
   if j==0:
    u,v=k*tau/13,(k+1)*tau/13
    f.loft('basalt',[[p(u,.409,h),p(u,.562,h),p(v,.562,h),p(v,.409,h)] for h in (.021,.644)])
   f.loft('basalt' if j<2 else 'patina',[[p(a,.381,h),p(a,.603,h),p(b,.603,h),p(b,.381,h)] for h in (z-.104,z+.104)])
 B('shadow',.108,.871,.281,.813,.812,.055)
 f.turn('iron',.108,.871,[(.303,.374),(.337,.369)],16)
 f.hit(.108,.87,.152,1.066,1.065,.304)
 for sign in (-1,1):
  f.hit(.108+sign*.462,.87,.471,.244,.994,.334)
  f.hit(.108,.87+sign*.462,.471,.663,.244,.334)
 for i in range(22):
  a=i*tau/22;b=(i+1)*tau/22
  def p(t):return (.108+.392*cos(t),.871+.392*sin(t),.66)
  f.beam('iron',p(a),p(b),.056,.068,.004)
  if not i%2:
   x,y,z=p(a);f.turn('bronze',x,y,[(z-.018,.019),(z+.049,.017)],6)
 B('basalt',.11,.234,.282,1.538,.218,.536,.012,True)
 B('patina',.077,.234,.565,1.637,.247,.104,.017)
 # Turn only the wet channel toward the open side of the work bay.
 # Keep the copper seat and its registration socket at the same datum.
 if hand not in (-1,1):raise ValueError('dyer drain hand')
 def channel(x):return x if hand==1 else 2*.108-x
 B('shadow',channel(-.754),.946,.017,.191,1.487,.014)
 for s in (-1,1):B('iron',channel(-.754+s*.091),.946,.032,.021,1.524,.029,.004)
 for i in range(26):B('iron',channel(-.754),.246+i*.056,.031,.19,.018,.028,.004)
 # Turn the runoff channel along the toe of the step towards the yard.
 B('shadow',channel(-1.469),1.606,.017,1.229,.192,.014)
 for s in (-1,1):B('iron',channel(-1.469),1.606+s*.091,.032,1.238,.021,.029,.004)
 for i in range(22):B('iron',channel(-.888-i*.056),1.606,.031,.018,.19,.028,.004)
 for x,y in ((-.754,.275),(-.754,1.577),(-2.024,1.606)):
  for s in (-1,1):
   xx,yy=(x,y+.089*s) if x<-1 else (x+.089*s,y)
   f.turn('bronze',channel(xx),yy,[(.041,.017),(.054,.015)],6)
 f.socket('kettle',.108,.871,.339)

def sprig(f,x,y,z,size=.39,*,single_bud=False):
 # Small leaf and bud insets on the two faces of the merchant's dado.
 if f.lod:return
 for side in (-1,1):
  for leaf in range(3):
   def xy(t,k):
    return (x+size*side*((.112+.061*leaf)*t+.102*t*t+k*.047*sin(t*pi)),
            y-.009*(1-abs(k)),z+size*(t*(.724-.105*leaf)+.16*sin(t*pi)))
   for k in (-1,0):
    for a,b in zip((.024,.237,.524,.77),(.237,.524,.77,.998)):
     f.face('moss',[xy(a,k),xy(a,k+1),xy(b,k+1),xy(b,k)])
  # At i=0 both ends lie on the axis. Emit one copy on new counters.
  # Preserve the original stream for already packed sites.
  first = 1 if single_bud and side==1 else 0
  for i in range(first,3):f.beam('smoked',(x+.024*i*side,y,z+size*.687+i*.021),
                         (x+.036*i*side,y-.014,z+size*.712+i*.021),.022,rounds=6)

def counter(f,sections,decorated,*,single_bud=False):
 B=f.box
 for x,w,h in sections:
  B('ochre',x,0,(h-.095)/2,w,.448,h-.095,.016,True)
  B('patina',x,0,.101,w+.009,.512,.176,.012)
  B('cedar',x,0,h-.118,w+.017,.481,.114,.009)
  B('oak',x,0,h-.049,w+.026,.59,.108,.014,True)
  B('cedar',x,-.291,h-.072,w+.026,.042,.086,.006)
  if decorated:
   for z in (.287,h-.267):B('moss',x,-.225,z,w,.019,.026,.004)
   for i in range(3):sprig(f,x+(i-1)*w/3,-.236,.32,.34,single_bud=single_bud)
  for s in (-1,1):f.beam('bronze',(x+s*w*.377,-.316,h-.077),(x+s*w*.377,-.299,h-.077),.028,rounds=6)

 # The stencilled plaster wraps onto the exposed ends. Return the
 # moulded cap and tie each end down to the stone foot.
 for side,(x,w,h) in ((-1,sections[0]),(1,sections[-1])):
  with f.at(x+side*.5*w,0,0,side*pi/2):
   for z in (.287,h-.267):B('moss',0,-.002,z,.458,.019,.025,.003)
   sprig(f,0,-.014,.32,.357,single_bud=single_bud)
   B('cedar',0,-.014,h-.071,.581,.031,.081,.005)
   for i in (-1,1):
    B('oak',i*.202,-.011,h*.5,.042,.052,h-.18,.004)
    for z in (.243,h-.191):
     f.beam('bronze',(i*.202,-.049,z),(i*.202,-.028,z),.023,rounds=7)

def company(f):
 # Single controlled door seat, separating the evidence lockup from both
 # the public lobby and the trade counter. The door is a game reservation.
 B=f.box
 with f.at(-1.65,-1.903,0,-pi/2):
  for sign in (-1,1):
   x=sign*1.036
   B('oldstone',x,0,1.606,.505,.282,3.212,hit=True)
   for j in range(7):
    B('patina',sign*.851,.061,.166+j*.322,.168,.318,.313,.011)
    B('oldstone',sign*1.196,.118,.182+j*.426,.254 if j%2 else .199,.144,.357,.012)
   B('basalt',x,.041,.199,.503,.433,.399,.018)
  B('patina',0,.003,2.309,1.951,.404,.169,.015,True)
  f.hit(0,.009,2.624,1.577,.079,.522)
  # Open fanlight over the controlled door. Slab pieces above the
  # elliptical aperture close the spandrels on both sides.
  for i in range(13):
   a,b=i*pi/13,(i+1)*pi/13
   p,q=(.789*cos(t) for t in (b,a))
   f.slab('oldstone',[(p,2.388+.47*sin(b)),(q,2.388+.47*sin(a)),(q,2.934),(p,2.934)],-.003,.176)
  B('oldstone',0,.028,3.069,1.866,.233,.39,hit=True)
  with f.at(a=pi):f.arch('patina',0,-.118,2.406,.76,.156,.244,13,.444)
  for i in range(-6,7):
   x=i*.112
   f.beam('iron',(x,.081,2.374),(x,.079,2.434+.45*sqrt(1-(x/.783)**2)),.033,.041,.004)
  for j in range(16):
   def arc(t):return (.527*cos(t),.107,2.374+.251*sin(t))
   f.beam('iron',arc(j*pi/16),arc((j+1)*pi/16),.037,.046,.004)
  B('patina',0,.178,2.387,1.997,.114,.067,.008)
  B('iron',0,.12,2.423,1.614,.066,.037,.004)
  f.socket('vault',0,0,.031)
  B('patina',0,0,.021,1.798,.321,.047,.009)
 B('plaster',-3.156,-.714,1.583,3.153,.202,3.187,hit=True)
 B('oak',-3.132,-.597,2.881,3.174,.193,.246,.008)
 B('basalt',-3.101,-.627,.176,3.158,.274,.352,.009)
 f.socket('light',-.324,-1.016,2.938)
 # The perimeter band and tessellated entrance panel lie flush with the
 # walkable stone. The empty aisles carry the public and guard routes.
 for i in range(4):
  for j in range(7):
   B('smoked' if (i+j)%4==2 else 'fired',(i-1.5)*.273,(j-3)*.273-.209,.015,.266,.266,.021,.003)
 for y in (-2.073,1.582):B('smoked',0,y,.019,1.774,.076,.022,.003)
 with f.at(2.594,-1.466,0,pi):
  counter(f,[(-.613,1.226,1.062),(.613,1.226,1.062)],True)
 with f.at(-.122,-3.2,H):craft(f,'ledger',False,3,False)
 for x in (-.844,.844):
  B('smoked',x,-.244,.019,.083,3.614,.022,.003)
  for j in range(8):
   B('patina',x,-1.986+j*.437,.023,.095,.054,.021,.003)

def drying(f,n):
 B=f.box
 for x in (-1.073,1.073):
  B('oak',x,0,2.711,.096,1.258,.136,.006)
  for s in (-1,1):
   B('cedar',x,s*.482,2.933,.119,.114,.552,.007)
   B('iron',x,s*.482,2.818,.141,.148,.031,.003)
 for i in range(n):
  y=(i-(n-1)*.5)*.356
  f.beam('oak',(-1.239,y,2.612),(1.239,y,2.612),.079,rounds=10)
  for j in range(5):
   x=(j-2)*.438
   f.beam('iron',(x,y,2.617),(x,y,2.374),.019,rounds=6)
   for t in np.arange(5)*pi/5:
    def tip(a):return x+.046-.046*cos(a),y,2.375-.049*sin(a)
    f.beam('iron',tip(t),tip(t+pi/5),.018,rounds=5)

def apothecary(f):
 B=f.box
 # Floral band on the blind end wall and flanking the sink. Mirrored to
 # keep the inlay on the plaster surface, away from window and vent.
 for end,sgn in ((6.4,1),(-6.4,-1)):
  with f.at(end,0,0,-sgn*pi/2):
   for x in (-2.738,-2.193,-1.542,-.904,-.367,.361,.924,1.485,2.166,2.725):
    if (sgn>0 and -2.311<x<-.825) or (sgn<0 and abs(x)<1.145):continue
    sprig(f,x,-.143,1.952,.509)
    for z in (1.917,2.405):B('moss',x,-.14,z,.534,.015,.024,.003)
 with f.at(-1.631,-1.256):
  counter(f,[(-1.006,.832,.936),(-.083,1.014,1.041),(.907,.966,1.149)],True)
  B('oak',-1.416,.092,1.537,.157,.199,3.071,.009,True)
  B('ochre',-1.094,.144,1.873,.607,.178,1.912,.009)
  for s in (-1,1):B('cedar',-1.088+s*.278,.038,1.857,.046,.093,1.812,.004)
  B('oak',-1.088,.046,2.776,.658,.256,.092,.009)
  for i in range(4):
   z=1.029+.421*i
   B('smoked',-1.088,.047,z+.138,.413,.061,.32,.003)
   f.arch('patina',-1.088,-.014,z+.253,.199,.044,.139,9,.101)
   for s in (-1,1):B('patina',-1.088+s*.224,-.013,z+.129,.066,.162,.271,.006)
   B('patina',-1.088,-.011,z,.493,.174,.043,.004)
 with f.at(-.764,-1.224):drying(f,2)
 with f.at(3.632,-.391,H):drying(f,3)
 with f.at(6.4,1.608,0,pi/2):craft(f,'wash',False,2,False)
 # Exposed heat-resistant floor strip for separate laboratory equipment.
 for i in range(4):
  for j in (-1,1):
   B('smoked',5.311+j*.315,-1.234+(i-1.5)*.511,.011,.625,.504,.026,.004)
 for side in (-1,1):
  B('patina',5.311+side*.667,-1.234,.014,.066,2.182,.025,.004)
  B('patina',5.311,-1.234+side*1.057,.014,1.264,.064,.025,.004)
 with f.at(6.4,-1.522,0,pi/2):
  B('shadow',0,.149,2.648,.853,.097,.246,.005)
  for j in range(-4,5):B('iron',j*.089,.189,2.639,.028,.052,.268,.003)
  for z in (2.516,2.788):B('patina',0,.204,z,.987,.112,.069,.006)
