"""Working civic lockup in the Garrison row. Local +Y points indoors.
Fixed bars, portals and guard desk. Moving gates stay separate references.
"""
from fabric import *
from fittings import lantern
from tribunal import bay, guard, rack
from functools import partial

PLAN=site_plan('jail.json')
H=3.4
Q=-.765
C=.764
S=-2.684
X=-3.562

def reserves():
 def slot(role,x,y,z,w,d,h,a=0):
  item=dict(role=role,position=[x,y,z,a],extent=[w,d,h])
  # Raised stone thresholds share the portal reference plane. Leave
  # clearance for the gate bottom when selecting each hinged record.
  if role in ('search gate','left gate','right gate'):item['sillLift']=.035
  return item
 out=[slot('desk wicket',2.419,Q,.012,1.243,.088,2.25),slot('search gate',0,Q,.012,1.795,.107,2.062),
      slot('staff gate',-1.422,-2.008,.016,1.261,.103,2.32,pi/2),
      slot('evidence gate',1.8,0,H+.014,1.426,.102,2.165,pi/2)]
 for side in [-1,1]:
  out.append(slot(('left' if side<0 else 'right')+' gate',side*1.04,C,.013,1.413,.096,2.027))
  out.append(slot('warder bunk '+str(side),0,side*2.263,H+.01,2.06,.772,1.193))
  out.append(slot('evidence '+('STOL' if side<0 else 'PLCN'),3.76,side*1.234,H+.015,1.11,.651,.897,pi/2))
 out+=[slot('left prison bed',-1.359,2.36,.014,1.96,.716,.724),
       slot('right prison bed',3.734,1.832,.014,.715,1.773,.724)]
 for key in ['guard','prisoner','release','sentence']:
  out.append(slot(key,*PLAN['checks'][key],64/70,64/70,128/70))
 return out

def panel(f,width,height=3.036,base=0):
 # Paired straps riveted through the bar. Flattened shanks at the joints.
 B=f.box
 f.hit(0,0,base+height/2,width,.106,height)
 for s in (-1,1):
  B('oak',s*(width/2-.06),0,base+height/2,.13,.194,height,.014)
 for j in range(5):
  h=base+.104+j*(height-.221)/4
  for side in (-1,1):B('iron',0,.043*side,h,width-.082,.03,.069,.006)
 n=round(width/.192)
 for i in range(1,n):
  x=(i/n-.5)*(width-.091)
  B('iron',x,0,base+height/2,.043,.067,height,.007)
  if f.lod:continue
  for j in range(5):
   z=base+.104+j*(height-.221)/4
   f.beam('iron',(x,-.077,z),(x,.077,z),.043,rounds=7)
  for j in (1,3):
   z=base+.104+(j-.5)*(height-.221)/4
   f.turn('iron',x,0,[(z-.033,.036),(z-.022,.056),(z+.022,.054),(z+.037,.035)],7)
   f.turn('bronze',x,0,[(z-.009,.057),(z+.009,.057)],7)

def wall(f,kind):
 if kind!='G':return bay(f,kind)
 B=f.box
 for x in (-1.087,1.087):B('ashlar',x,.189,1.699,1.042,.382,3.427,hit=True)
 for z,h in [(.501,1.027),(2.927,.982)]:
  B('ashlar',0,.189,z,1.191,.382,h,hit=True)
 B('quarry',0,.115,1.736,1.219,.068,1.518,hit=True)
 for x in np.linspace(-.443,.443,6):
  B('iron',x,.229,1.731,.039,.065,1.508,.006)
 for z in (1.372,2.11):B('iron',0,.269,z,1.208,.046,.057,.006)
 for s in (-1,1):
  for j in range(4):
   B('patina',.663*s,.389,1.185+j*.352,.207,.183,.351,.014)
 B('patina',0,.33,.943,1.62,.481,.14,.018)
 B('damp',0,.374,.291,3.216,.106,.601,.015)
 B('splash',0,.407,.607,3.22,.104,.113,.008)
 B('patina',0,.32,2.499,1.63,.384,.127,.012)
 f.arch('oldstone',0,.378,2.558,.574,.153,.148,11,.215)
 f.socket('daylight',0,.51,1.78)

def port(f,r,spring,rise,thick):
 # Torn mortar margins are recessed behind true wedge-shaped voussoirs.
 B=f.box
 f.arch('patina',0,0,spring,r,thick,.366,13,rise)
 for s in (-1,1):
  x=s*(r+thick/2)
  for i in range(5):
   B('patina' if i else 'splash',x,0,(i+.5)*spring/5,thick+f.r.uniform(-.008,.01),
     f.r.uniform(.344,.382),spring/5-.005,.013)
  f.hit(x,0,spring/2,thick,.34,spring)
  B('oldstone',x,0,.104,thick+.079,.405,.214,.018)
  B('ivory',x,0,spring-.09,thick+.064,.424,.098,.011)
  B('patina',x,0,spring-.021,thick+.106,.458,.079,.012)
  for z in (.455,1.847):
   B('iron',s*(r+.033),-.189,z,.11,.042,.239,.008)
   f.turn('iron',s*(r-.012),-.201,[(z-.077,.041),(z+.077,.041)],8)
 rr=r+thick*.71
 for i in range(18):
  def p(k):
   a=pi*k/18
   return (rr*cos(a),spring+(rise+.71*thick)*sin(a))
  a,b=p(i),p(i+1)
  f.slab('oldstone',[b,a,(a[0],3.177),(b[0],3.177)],0,.204)
 f.hit(0,0,2.843,2*(r+thick),.248,.744)
 B('patina',0,0,.006,2*r+.117,.511,.054,.012)

def pavers(f):
 # Lay two complementary bonds in a 4-square repeat, then trim on site.
 B=f.box
 B('oldstone',0,0,-.131,9.34,6.21,.244,hit=True)
 if f.lod:
  B('fired',0,0,-.008,8.96,5.789,.033)
  return
 for i in range(-33,34):
  for j in range(-33,34):
   k=(i-j)%4
   if k not in [0,3]:continue
   w,d=(2,1) if k==0 else (1,2)
   ring=[around(.177*(i+a),.177*(j+b),pi/4) for a,b in [(0,0),(w,0),(w,d),(0,d)]]
   for axis,sign,limit in [(0,1,4.467),(0,-1,4.467),(1,1,2.872),(1,-1,2.872)]:
    cut=[]
    for p,q in zip(ring,ring[1:]+ring[:1]):
     u=limit-sign*p[axis];v=limit-sign*q[axis]
     if u>=0:cut.append(p)
     if u*v<0:cut.append(tuple(x+(y-x)*u/(u-v) for x,y in zip(p,q)))
    ring=cut
   if len(ring)<3:continue
   x,y=np.mean(ring,axis=0)
   top=f.r.uniform(.001,.008)
   def layer(t,z):return [(x+(a-x)*t,y+(b-y)*t,z) for a,b in ring]
   f.loft('fired' if f.r.random()<.76 else 'clay',[layer(.995,-.024),layer(.995,top-.006),layer(.958,top)],(f.r.random(),f.r.random()))

def desk(f):
 B=f.box
 B('oak',0,0,.501,1.647,.549,.979,.018,True)
 for z,w,d,h,m in [(.142,1.724,.608,.168,'oak'),(.229,1.707,.617,.052,'cedar'),
   (.899,1.711,.62,.137,'oak'),(.975,1.733,.639,.043,'bronze'),(1.035,1.728,.633,.091,'cedar')]:
  B(m,0,0,z,w,d,h,.011)
 for j in range(4):
  x=(j-1.5)*.518
  B('cedar',x,0,.482,.124,.637,.962,.012)
  for z in (.134,.842,.977):
   f.beam('iron',(x,-.329,z),(x,.329,z),.047,rounds=7)
  if j==3:continue
  for s in (-1,1):
   with f.at(x+.259,0,0,pi if s==1 else 0):
    B('cedar',0,-.27,.511,.382,.035,.604,.009)
    for a in (-1,1):
     B('oak',a*.138,-.294,.479,.041,.038,.431,.006)
     B('oak',a*.051,-.294,.451,.048,.043,.419,.009)
    f.arch('oak',0,-.294,.651,.116,.035,.048,9,.072,False)

def stair(f):
 B=f.box
 # Four return treads, a fifth rise to a turning landing and twelve
 # treads up to the final upper-floor rise. 18 equal risers at 70u/m.
 step=H/18
 def tread(x,y,w,d,z):
  B('oldstone',x,y,z*.5-.027,w+.006,d+.006,z-.036)
  # Project a full tread nose beyond the stone riser. The upper run
  # faces south and the short lower flight faces east.
  run=1 if d<.5 else -1 if w<.5 else 0
  B('oak',x+.009*(run<0),y-.009*(run>0),z-.023,w+.013+.018*(run<0),d+.012+.018*(run>0),.049,.007)
  f.hit(x,y,z*.5,w+.003,d+.003,z)
 for i in range(4):tread(-1.64-(i+.5)*.26,-2.069,.26,1.385,step*(i+1))
 tread(X,-2.083,1.779,1.388,step*5)
 for i in range(12):
  y=-1.462+(i+.5)*.252
  tread(X,y,1.792,.252,(i+6)*step)
  B('cedar',X,y-.109,(i+6)*step-.075,1.78,.051,.058,.008)
 for s in (-1,1):
  x=X+s*.799
  f.beam('oak',(x,-1.407,1.186),(x,1.513,3.415),.117,.171,.012)
  f.beam('cedar',(x,-1.39,2.054),(x,1.487,4.298),.097,.088,.009)
  for i in range(0,13,2):
   z=step*(i+6)
   B('oak',x,-1.474+i*.242,z+.405,.093,.093,1.076,.008)
 B('ashlar',S,.833,1.594,.162,4.474,3.212,hit=True)
 B('oldstone',-2.093,-1.218,.55,1.329,.286,1.109,hit=True)
 with f.at(-2.093,-1.218):panel(f,1.343,2.119,1.064)
 B('oak',-1.422,-2.76,1.588,.157,.157,3.197,.012,True)
 B('oak',-1.422,-1.262,1.588,.157,.157,3.197,.012,True)
 B('oak',-1.422,-2.008,2.781,.185,1.601,.807,.015,True)
 with f.at(S,-.64,H,pi/2):guard(f,4.254)

def upper(f):
 B=f.box
 # The return slot ends at the final riser, with a full-width top landing.
 for x,y,w,d in [(.941,0,7.267,5.911),(X,2.269,1.818,1.414)]:
  B('oak',x,y,H-.124,w,d,.259,hit=True)
  for t in np.linspace(-w/2+.291,w/2-.291,max(2,round(w/.634))):
   B('oak',x+t,y,H-.321,.159,d,.196,.015)
 B('plaster',0,0,6.746,9.298,6.101,.226,hit=True)
 for x in np.linspace(-4.31,4.31,14):
  B('oak',x,0,6.528,.145,5.82,.224,.014)
 for y in (-1.363,1.462):B('oak',0,y,6.442,9.105,.207,.264,.012)
 for s in (-1,1):
  B('ashlar',1.8,s*1.836,4.989,.21,2.116,3.191,hit=True)
  B('oak',1.8,.802*s,4.976,.27,.124,3.171,.01,True)
  for z in (3.647,4.056,5.719):
   B('oak',1.8,s*1.839,z,.257,2.089,.112,.012)
  with f.at(3.06,s*2.468,H,pi if s<0 else 0):rack(f,1.872)
 B('oak',1.8,0,6.066,.24,1.64,.909,.011,True)
 B('bronze',1.8,0,5.629,.271,1.719,.051,.008)
 # Framed side supports leave the bunk positions empty for separate records.
 for s in (-1,1):
  for x in (-1.204,1.204):
   B('oak',x,2.494*s,4.538,.136,.519,2.263,.014,True)
   B('bronze',x,2.494*s,5.524,.16,.559,.065,.009)
  B('cedar',0,2.549*s,5.694,2.496,.556,.122,.013)

def core(f):
 B=f.box
 pavers(f);upper(f);stair(f)
 with f.at(0,Q):port(f,.976,2.105,.627,.271)
 for s in [-1,1]:
  with f.at(s*1.04,C):
   port(f,.79,2.077,.379,.248)
   # Grilled fanlight and lock keeper stay in the jamb while the player
   # operates a separate lockable gate reference in the clear opening.
   B('iron',0,0,2.147,1.61,.139,.092,.009)
   for t in np.linspace(-.716,.716,9):
    top=2.089+.392*sqrt(1-(t/.79)**2)
    B('iron',t,0,(top+2.145)/2,.046,.052,top-2.145,.005)
   for a in (-1,1):
    B('iron',a*.75,-.129,1.067,.062,.084,2.19,.007)
    for h in (.374,1.455,1.942):
     f.turn('bronze',a*.75,-.129,[(h-.034,.052),(h-.012,.068),(h+.024,.067),(h+.034,.052)],8)
   u=-s*.716
   B('iron',u,-.186,1.083,.167,.092,.254,.012)
   B('bronze',u,-.231,1.083,.104,.022,.183,.008)
   B('iron',u,-.249,1.09,.044,.018,.087,.006)
   for h in (1.011,1.169):
    for t in (-.065,.065):f.beam('iron',(u+t,-.237,h),(u+t,-.252,h),.024,rounds=6)

 # Solid return and divider keep the two cells independent.
 B('ashlar',0,1.922,1.572,.302,2.313,3.186,hit=True)
 for i in range(7):
  B('damp' if i<2 else 'oldstone',0,1.927,.223+i*.444,.343,2.131,.431,.016)
 with f.at(-2.338,C):panel(f,.594,3.149)
 with f.at(3.261,C):panel(f,2.447,3.149)
 with f.at(-1.953,Q):panel(f,1.462,3.149)
 with f.at(1.503,Q):panel(f,.544,3.149)
 with f.at(3.786,Q):panel(f,1.446,3.149)
 with f.at(2.419,Q):panel(f,1.327,.841,2.294)
 B('oak',.896,Q,3.034,7.157,.335,.222,.014)
 B('oak',.896,C,3.021,7.157,.331,.256,.015)
 with f.at(1.398,-1.815,0,-pi/2):desk(f)
 for x,y,z in LAMPS:
  with f.at(x,y,z):lantern(f)
  f.beam('iron',(x,y,z+.467),(x,y,z+.877),.03,rounds=7)
 f.socket('arrival',*PLAN['arrival']);f.socket('load',*PLAN['transform'])
 for p in reserves():f.socket('reserve-'+p['role'].replace(' ','-'),*p['position'])

LAMPS=[(-.812,-1.121,2.392),(1.945,.231,2.426),(-3.649,.079,5.797),(.287,.036,5.941),(2.972,.151,5.832)]

def register(lib):
 lib['Custody']=core
 for c in 'GSDW':lib['Custody'+c]=partial(wall,kind=c)

def rooms():
 parts=[];lights=[]
 for floor,walls in enumerate(PLAN['walls']):
  for side,line in enumerate(walls):
   yaw=pi/2*side
   for i,c in enumerate(line):
    x,y=around(3.2*(i-(len(line)-1)/2),-4.8 if side%2 else -3.2,yaw)
    parts.append(['Custody'+c,x,y,H*floor,yaw])
    if c not in 'GW':continue
    p,q=around(0,.566,yaw)
    lights.append(dict(position=[x+p,y+q,H*floor+1.759],direction=[-sin(yaw),cos(yaw),-.338],
     color=[.652,.81,1],watts=67 if floor else (76 if side==2 else 50),size=.93,sizeY=1.111))
 for x,y,z in LAMPS:
  lights.append(dict(position=[x,y,z-.329],color=[1,.52,.217],watts=86,size=.287))
 lights.append(dict(position=[-.983,1.637,2.438],color=[.731,.821,1],watts=36,size=.365))
 return {'Jail':dict(**PLAN,parts=parts,lights=lights,reserves=reserves())}

def intersections(tri,box):
 # Separating axes of the reservation box, the triangle and the nine
 # edge cross products. Use a world-space bounding sphere for rejection.
 c,r,R=np.array(box[:3]),np.array(box[3:6])/2,np.reshape(box[6:],(3,3))
 extent=np.abs(R)@r
 v=tri[np.all((tri.max(1)>c-extent)&(tri.min(1)<c+extent),axis=1)]
 v=(v-c)@R
 v=v[np.all((v.max(1)>-r)&(v.min(1)<r),axis=1)]
 axes=[np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])]
 axes.extend(np.cross(v[:,i]-v[:,i-1],base) for base in np.eye(3) for i in range(3))
 keep=np.ones(len(v),bool)
 for axis in axes:
  projection=np.einsum('nk,njk->nj',axis,v)
  limit=np.abs(axis)@r
  keep&=(projection.min(1)<=limit)&(projection.max(1)>=-limit)
 return int(keep.sum())

def custody(directory):
 """Test occupied and closed reference boxes alongside both built streams.

 python src/jail.py atlas/rooms/Custody > Review/custody.json
 The same open-state paths are also evaluated by roomcheck.py.
 """
 import roomcheck as nav
 import tempfile
 from scipy.sparse.csgraph import connected_components
 from scipy.spatial import cKDTree
 directory=Path(directory)
 room=nav.read(directory/'room.json');atlas=directory/'atlas'
 if room['shell']!='Custody' or room['revision']!=nav.digest([atlas/file for file in ('city.json','city0.bin','city1.bin')]):
  raise ValueError('Wrong or stale custody atlas')
 city=nav.read(atlas/'city.json')
 # Optional furnishings and the occupied desk remain present for each escort.
 # Gate extents use a base position and rotate in the local room plane.
 boxes={}
 for p in room['reserves']:
  x,y,z,a=p['position'];w,d,h=p['extent']
  boxes[p['role']]=[x,y,z+p.get('sillLift',0)+h/2,w,d,h,*frame(a).flatten()]
 def occupied(names):
  item=dict(pieces={'reserved':{'hulls':[boxes[name] for name in names]}},
            layout=[['reserved',0,0,0,0,'Jail',1,1,1]])
  return nav.geometry(atlas,item,'collision')
 gates={k for k in boxes if k.endswith((' gate',' wicket'))}
 fixed=sorted(set(boxes)-gates-{'sentence','release','prisoner'})
 tests={
  'escort right':(['search gate','right gate'],['inspection','sentence']),
  'escort left':(['search gate','left gate'],['inspection','prisoner']),
  'inspection':(['search gate'],['inspection']),
  'warder':(['staff gate'],['bunkOne','bunkTwo']),
  'evidence':(['staff gate','evidence gate'],['bunkOne','bunkTwo','stolen','inventory']),
  'closed':([],[])
 }
 names=['arrival','inspection','sentence','prisoner','bunkOne','bunkTwo','stolen','inventory']
 targets=np.array([room['arrival'][:3],*[room['checks'][n] for n in names[1:]]])
 result=dict(revision=room['revision'],scope='Reserved box tests with one posted guard and fixed furnishing envelopes. Access through compact spans under six door schedules. Animated operation, ownership and game references require separate validation.',fixed=fixed,tests={},fixedIntersections={},ok=True)
 with tempfile.TemporaryDirectory() as temp:
  version,driver=nav.recast(Path(temp))
  result['navigation']=version
  for mode in ('collision','render'):
   shell=nav.geometry(atlas,city,mode)
   # Actors make intentional floor contact. Evaluate their routes below.
   contacts={k:intersections(shell,box) for k,box in boxes.items() if k not in ('sentence','release','guard','prisoner')}
   result['fixedIntersections'][mode]=contacts
   result['ok']&=not any(contacts.values())
   tri=np.concatenate([shell,occupied(fixed)])
   cases=result['tests'][mode]={}
   for label,(opened,expected) in tests.items():
    blocked=sorted(gates-set(opened))
    scene=np.concatenate([tri,occupied(blocked)])
    points,graph=nav.spans(scene,driver,4)
    _,group=connected_components(graph,connection='strong')
    distance,index=cKDTree(points).query(targets)
    reached=[name for name,e,i in zip(names,distance,index) if e<=.27 and group[i]==group[index[0]]]
    checks={k:room['routes'][k] for k in {'escort right':['escort'],'escort left':['release'],'evidence':['staff','stair','evidence']}.get(label,[])}
    if checks:
     checks.update({k+' reverse':path[::-1] for k,path in checks.copy().items()})
    direct=nav.direct(scene,checks) if checks else {}
    valid=(max(distance)<=.27 and set(reached)==set(expected+['arrival']) and all(s['clear'] and s['supported'] for s in direct.values()))
    cases[label]=dict(open=opened,closed=blocked,reached=reached,maxStationError=round(float(max(distance)),4),sweeps=direct,ok=bool(valid))
    result['ok']&=bool(valid)
 return result

if __name__=='__main__':
 import sys
 if len(sys.argv)!=2:raise SystemExit('Usage: python src/jail.py atlas/rooms/Custody')
 audit=custody(sys.argv[1]);print(json.dumps(audit,indent=1))
 if not audit['ok']:raise SystemExit(1)
