"""A modular, walkable undercroft with a separate load hatch.
Each vault owns half of each shared wall. +Z is up. Grid pitch in metres.
"""
from fabric import *
from functools import partial
plan=site_plan('gaol.json')
P=5.6
half=P/2
names='SENW'
step=.18
drop=step*16
directions=dict(S=(0,-1),E=(1,0),N=(0,1),W=(-1,0))

def validate(spec):
 nodes={tuple(r['bay']):r for r in spec['rooms']}
 if len(nodes)!=len(spec['rooms']):raise ValueError('duplicate dungeon bay')
 start=(0,0)
 if nodes[start]['kind']!='shaft':raise ValueError('place shaft under hatch')
 seen=set();queue=[start]
 while queue:
  key=queue.pop()
  if key in seen:continue
  seen.add(key)
  r=nodes[key]
  if 'lamp' in r and r['lamp'] in r['exits']:raise ValueError('lamp in passage')
  if r['kind']=='flight':
   if r['down'] not in ('E','N') or set(r['exits'])!=set('EW' if r['down']=='E' else 'SN'):
    raise ValueError('bad stair axis')
  for side in r['exits']:
   dx,dy=directions[side];other=(key[0]+dx,key[1]+dy)
   back=names[(names.index(side)+2)%4]
   if other not in nodes or back not in nodes[other]['exits']:raise ValueError('open passage '+r['name'])
   def upper(node,face):
    return node['kind']=='shaft' or (node['kind']=='flight' and node['down']!=face)
   if upper(r,side)!=upper(nodes[other],back):raise ValueError('level mismatch')
   queue.append(other)
 if len(seen)!=len(nodes):raise ValueError('inaccessible vault')
 return nodes

def wallframe(f,side):
 # Stand at the wall looking inward along local +Y.
 a=names.index(side)*pi/2
 return f.at(*around(0,-half,a),0,a)

def pier(f,x,y,h):
 B=f.box
 for z,w,t,m in [(.171,.567,.343,'splash'),(.386,.516,.099,'patina'),(h-.232,.517,.141,'patina'),(h-.101,.578,.157,'freestone')]:
  B(m,x,y,z,w,w,t,.013)
 for j in range(5):
  t=(h-.714)/5
  B('oldstone',x,y,.421+(j+.5)*t,.431,.431,t-.004,.011)
 f.hit(x,y,h/2,.468,.468,h)

def archwall(f,openway,material,high):
 B=f.box
 h=3.59 if high else 4.47
 R=1.18 if openway else 0
 if not R:
  B(material,0,.119,h*.5,5.632,.274,h+.09,hit=True)
 else:
  # An uninterrupted solid spandrel sits over a true segmental opening.
  spring=2.117;rise=.779
  for s in (-1,1):B(material,s*(half+R)*.5,.12,h*.5,half-R+.017,.27,h+.086,hit=True)
  B(material,0,.121,(h+spring+rise)/2,2*R+.034,.266,h-spring-rise+.055,hit=True)
  for i in range(16):
   a,b=[v*pi/16 for v in (i,i+1)]
   x,y=R*cos(a),R*cos(b)
   f.slab(material,[(y,spring+rise*sin(b)),(x,spring+rise*sin(a)),(x,2.943),(y,2.943)],.113,.251)
  with f.at(a=pi):f.arch('patina',0,-.188,spring,R,.245,.402,15,rise)
  for s in (-1,1):
   for j in range(5):B('patina',s*1.288,.183,.211+.421*j,.249,.412,.417,.011)
   B('freestone',s*1.281,.172,2.054,.387,.504,.146,.013)
   B('splash',s*1.271,.18,.165,.351,.453,.337,.018)
   B('basalt',s*1.285,.18,.374,.291,.46,.091,.008)
  f.socket('passage',0,0,0)
 for s in (-1,1):
  a=1.42 if R else .002
  width=half-a
  for z,d,h,m in [(.266,.324,.544,'splash'),(.563,.353,.098,'basalt'),(3.044,.331,.174,'patina')]:
   B(m,s*(half+a)/2,d*.5-.012,z,width-.004,d,h,.009)

def paving(f,wet=False):
 B=f.box
 B('basalt',0,0,-.157,P+.027,P+.027,.286)
 f.hit(0,0,-.135,P+.01,P+.01,.266)
 if f.lod:return
 for j in range(8):
  n=7 if j%2 else 8
  for i in range(n):
   x=(i+.5)*P/n-half;y=(j+.5)*.7-half
   m='basalt' if wet and j in (1,2,5,6) else 'patina' if f.r.random()<.35 else 'damp'
   B(m,x,y,f.r.uniform(-.054,-.046),P/n-.009,.691,.105,.012)

def vault(f):
 # Barrel vault coursed across the span and deep transverse stone ribs.
 def p(i,r,x):return (x,(2.672+r)*cos(i),3.124+(1.045+r)*sin(i))
 n=8 if f.lod else 20
 for j in range(n):
  a,b=j*pi/n,(j+1)*pi/n
  section=[(a,0),(b,0),(b,.151),(a,.151)]
  # Interior and exterior skins, thick spring and end caps.
  f.loft('oldstone',[[p(i,r,x) for i,r in section[::-1]] for x in (-2.823,2.823)])
 for x in [-2.35,0,2.35]:
  with f.at(x,0,0,pi/2):
   f.arch('patina',0,0,3.108,2.346,.32,.283,21,.834)
 for x in (-2.351,2.351):
  for y in (-2.345,2.345):pier(f,x,y,3.129)
 for s in (-1,1):
  # A rib terminates over the keystone if there is a passage below.
  B=f.box
  B('freestone',0,s*2.408,3.099,.48,.523,.169,.014)
  B('patina',0,s*2.471,2.981,.32,.351,.112,.011)

def lantern(f,u=0,z=2.114):
 # Fixed, barred light niche on a bolted plate. No takeable torch.
 B=f.box
 B('iron',u,.291,z,.265,.139,.764,.012)
 for t in (-1,1):
  f.beam('bronze',(u,.353,z+t*.315),(u,.399,z+t*.315),.046,rounds=8)
  B('iron',u,.451,z+t*.195,.069,.316,.049,.007)
 for a in range(6):
  t=a*pi/3
  B('iron',u+.129*cos(t),.603+.129*sin(t),z,.02,.02,.41,.003)
 f.turn('amber',u,.603,[(z-.168,.103),(z+.154,.109)],8)
 for t in (-1,1):f.turn('iron',u,.603,[(z+t*.185-.027,.147),(z+t*.185+.024,.15)],8)
 f.turn('bronze',u,.603,[(z+.205,.171),(z+.236,.149),(z+.308,.046)],8)
 f.socket('light',u,.861,z-.09)

def ladder(f,H):
 B=f.box
 # Rectangular masonry reveal beds under the 2.326 x 1.949 hatch.
 for s in (-1,1):
  B('oldstone',s*2.026,0,H-.25,1.899,5.65,.449,hit=True)
  B('oldstone',0,s*1.844,H-.25,2.201,1.979,.449,hit=True)
  B('oak',s*1.147,0,H-.313,.174,2.137,.568,.011)
  B('oak',0,s*.944,H-.308,2.21,.196,.552,.012)
  B('iron',s*.943,.914,H-.585,.358,.244,.049,.006)
  for j in range(2):B('oak',s*(1.374+j*.97),0,H-.564,.203,5.129,.244,.013)
 for s in (-1,1):
  x=s*.541
  f.beam('oak',(x,-.316,.012),(x,.604,H-.058),.135,.122,.009,True)
  B('iron',x,.692,H-.258,.176,.429,.157,.013)
  B('patina',x,-.275,.105,.287,.322,.231,.014)
  B('iron',x,-.252,.264,.159,.172,.151,.011)
 for i in range(12):
  z=.254+i*.296;y=-.318+.92*z/H
  f.beam('cedar',(-.598,y,z),(.598,y,z),.083,.094,.009)
  for s in (-1,1):f.beam('iron',(s*.519,y-.044,z),(s*.519,y-.094,z),.039,rounds=7)
 f.hit(0,.144,(H-.16)*.5,1.005,.311,H-.16)
 f.socket('trap',0,0,H)
 f.socket('arrival',0,-1.074,.041)
 # Catch the shaft light at the bottom of the coaming.
 f.socket('well',0,-.262,H-.703)

def flight(f):
 # Positive X descends. Rooms carry their jambs at both ends.
 B=f.box
 d=.302;run=15*d
 for s in (-1,1):
  B('patina',s*(run*.5+half)*.5,0,(-drop if s>0 else 0)-.174,half-run*.5+.054,5.683,.348,.009,True)
  B('oldstone',0,s*2.472,.192,5.69,.717,6.465,hit=True)
  for j in range(4):
   x=(j-1.5)*1.371
   B('splash',x,s*1.842,-.429-drop*(.5+x/P),1.377,.788,1.467,.014,True)
   B('patina',x,s*1.831,.274-drop*(.5+x/P),1.382,.841,.14,.012)
  f.beam('oak',(-2.39,s*1.619,.884),(2.39,s*1.619,.884-drop),.102,.114,.012)
  for j in range(5):
   x=(j-2)*1.188
   B('iron',x,s*1.62,.48-drop*(.5+x/4.78),.073,.073,.846,.006)
 for j in range(15):
  x=(j-7)*d;z=-(j+1)*step
  B('patina' if j%4 else 'basalt',x,0,z-.174,d+.028,3.281,.348,.013,True)
  B('splash',x,0,z-.484,d+.039,3.429,.482)
 # Continuous rising soffit with framed transverse timber at the ends.
 f.beam('oldstone',(-2.946,0,3.407),(2.946,0,3.407-drop),.393,5.667,.013)
 for j in range(5):
  x=(j-2)*1.227
  B('oak',x,0,3.068-drop*(.5+x/5.892),.197,4.397,.221,.012)
  for s in (-1,1):
   z=2.931-drop*(.5+x/5.892)
   B('patina',x,1.988*s,z,.388,.337,.178,.013)
   f.beam('oak',(x,1.521*s,z+.056),(x,2.12*s,z-.536),.187,.147,.008)
 with f.at(0,-2.373,-drop/2):lantern(f,0,1.965)

def key(r):return 'Gaol' if r['kind']=='shaft' else 'Gaol'+r['name'].replace(' ','')

def transform(r):
 i,j=r['bay'];k=r['kind']
 return [key(r),P*i,P*j,0 if k in ('flight','shaft') else -drop,pi/2 if r.get('down')=='N' else 0]

def register(lib):
 for r in validate(plan).values():lib[key(r)]=partial(chamber,r=r,H=plan['shaft'])

def rooms():
 H=plan['shaft']
 return {plan['name']:dict(exterior=plan['name'],shell='Gaol',door='Hatch',
    transform=[0,0,H,0],arrival=[0,-1.074,.041,0],
    parts=[transform(r) for r in validate(plan).values() if r['kind']!='shaft'],
    exposure=2.1,views={
    'Shaft':[[-1.567,-1.764,1.434],[.127,0,2.496],19],
    'Gatehouse':[[9.674,-1.712,-1.309],[11.84,1.57,-1.313],19],
    'Descent':[[1.893,-.342,1.64],[7.391,.129,-1.665],24],
    'Gallery':[[11.087,3.048,-1.297],[12.444,7.045,-1.323],20],
    'GaolCell':[[15.614,4.194,-1.39],[18.297,6.591,-1.448],21],
    'Sluice':[[-4.167,9.673,-1.253],[-7.251,11.881,-1.48],21],
    'Cistern':[[2.87,11.337,-1.26],[7.411,11.053,-1.625],18],
    'Return':[[.361,9.849,-1.294],[.002,4.027,1.34],23]})}

def chamber(f,r,H):
 kind=r['kind']
 if kind=='flight':return flight(f)
 wet=kind in ('bridge','release','sluice')
 if kind=='bridge':bridge(f)
 else:paving(f,wet)
 for side in names:
  with wallframe(f,side):
   archwall(f,side in r['exits'],'splash' if wet else 'brick' if kind in ('guard','archive') else 'oldstone',kind=='shaft')
   if side==r['lamp']:lantern(f,1.39 if wet else -.79)
 if kind=='shaft':ladder(f,H)
 else:vault(f)
 dress(f,kind)

def bridge(f):
 B=f.box
 # The reservoir is captive water in a lined tank, above the exterior tide.
 B('basalt',0,0,-1.491,5.652,5.652,.326,hit=True)
 B('glaze',0,0,-.734,5.606,5.608,.062)
 B('oldstone',0,0,-.246,5.667,2.763,.412,hit=True)
 for j in range(9):
  B('patina',(j-4)*.622,0,-.067,.616,2.798,.143,.015)
 f.hit(0,0,-.085,5.62,2.779,.164)
 for s in (-1,1):
  B('splash',s*2.675,0,-.694,.319,5.651,1.485)
  B('splash',0,s*2.675,-.694,5.651,.319,1.485)
  B('basalt',0,s*1.286,-.013,5.634,.212,.257,.021)
  B('iron',0,s*1.286,.918,5.324,.081,.091,.008)
  B('iron',0,s*1.286,.409,5.324,.048,.046,.006)
  f.hit(0,s*1.286,.434,5.644,.17,1.023)
  for j in range(-3,4):
   x=j*.78
   f.turn('patina',x,s*1.286,[(.073,.111),(.185,.117),(.245,.078)],8)
   B('iron',x,s*1.286,.554,.057,.057,.841,.005)
   f.turn('bronze',x,s*1.286,[(.931,.053),(.985,.066),(1.067,.019)],7)
  with wallframe(f,'N' if s>0 else 'S'):outlet(f)
 f.socket('well',.31,-1.876,.429)

def outlet(f):
 # Drain grate with a masonry mouth. Attached bars replace a door leaf.
 B=f.box
 B('shadow',0,.354,.341,1.604,.046,1.271)
 with f.at(a=pi):f.arch('patina',0,-.364,.865,.802,.192,.201,13,.536)
 for s in (-1,1):B('patina',s*.882,.379,.415,.218,.214,.983,.012)
 for i in range(-4,5):
  x=.172*i;h=.877+.542*sqrt(1-(x/.8)**2)
  B('iron',x,.415,h*.5,.044,.047,h,.006)
 for z in (.243,.778):B('iron',0,.428,z,1.718,.051,.052,.006)

def grate(f,width,height):
 # A permanent grille. Muntins split each span into unequal panels.
 B=f.box
 for x in (-width/2,width/2):B('iron',x,0,height/2,.093,.097,height,.008)
 n=round(width/.143)
 for j in range(1,n):
  x=width*(j/n-.5)
  B('iron',x,0,height*.5,.038,.042,height,.004)
  if not f.lod and j%2:
   for z in (.37,height-.37):
    f.turn('bronze',x,0,[(z-.056,.023),(z-.019,.043),(z+.024,.043),(z+.081,.023)],6)
 for z in (.15,.371,1.202,height-.373,height-.135):
  B('iron',0,0,z,width,.066,.063,.006)
  if not f.lod:
   for x in (-width*.5,width*.5):f.beam('bronze',(x,-.045,z),(x,.063,z),.035,rounds=7)
 f.hit(0,0,height*.5,width+.043,.095,height)

def breach(f):
 # Dressed iron returns on the jambs frame an open 2.10 m door seat.
 # The future movable cell gate is a marker only.
 for s in (-1,1):
  with f.at(s*1.752,1.168,0):grate(f,1.291,2.981)
  f.box('patina',s*1.102,1.168,.176,.247,.244,.352,.022)
  if s<0:
   for z in (.567,2.161):f.turn('iron',s*1.037,1.167,[(z-.116,.042),(z+.106,.042)],8)
 f.box('oak',0,1.168,2.956,5.012,.221,.233,.013)
 f.socket('gate',0,1.168,0)

def dress(f,kind):
 B=f.box
 if kind=='shaft':
  for y in (-2.32,2.32):
   for x in (-2.32,2.32):pier(f,x,y,3.317)
  with wallframe(f,'S'):
   for s in (-1,1):B('oak',s*1.76,.322,1.711,.189,.261,3.415,.008)
   B('oak',0,.328,3.074,3.796,.242,.236,.011)
 elif kind in ('cell','archive'):
  with wallframe(f,'W'):breach(f)
  with wallframe(f,'E'):
   if kind=='cell':
    # A barred vent, a deep sill, and fixed iron eyes let into the lime.
    B('quarry',0,.269,2.222,1.21,.081,.952)
    for s in (-1,1):
     B('patina',s*.712,.352,2.227,.226,.307,1.203,.014)
     B('patina',0,.349,2.216+s*.516,1.344,.338,.167,.012)
    for i in range(-3,4):B('iron',i*.158,.424,2.26,.038,.042,1.091,.005)
    f.socket('well',0,.694,2.245)
    from fittings import hoop
    for s in (-1,1):
     B('iron',s*1.45,.28,1.371,.193,.104,.339,.015)
     f.beam('iron',(s*1.45,.313,1.39),(s*1.45,.481,1.39),.063,rounds=7)
     hoop(f,s*1.45,.451,1.288,.114,.024)
    f.socket('pallet',1.694,2.156,.018,pi/2)
   else:
    B('plaster',0,.265,1.578,3.878,.114,2.619,.018)
    for j in range(7):B('patina',(j-3)*.622,.478,1.494,.129,.386,2.167,.011)
    for z in (.402,.947,1.48,2.014,2.575):B('freestone',0,.49,z,3.928,.401,.085,.009)
    f.hit(0,.416,1.335,3.901,.456,2.662)
 elif kind in ('guard','hall','release'):
  where='S' if kind=='guard' else 'N'
  with wallframe(f,where):
   for side in (-1,1):
    B('oak',side*1.765,.321,1.491,.176,.211,2.965,.01)
    f.beam('oak',(side*1.773,.409,2.104),(side*.976,.426,2.914),.152,.163,.011)
   B('oak',0,.36,2.872,3.901,.209,.187,.009)
   if kind=='guard':
    f.socket('guard',1.006,1.456,0)
    f.socket('desk',.716,.897,.017)
   if kind=='hall':
    B('brick',.236,.254,1.684,2.815,.193,1.991,.01)
    for j in range(-3,4):
     B('iron',j*.31,.391,1.774,.038,.078,1.394,.004)
     B('iron',j*.31,.488,1.106,.052,.26,.047,.005)
    for z in (1.158,2.224):B('oak',0,.341,z,2.564,.171,.151,.011)
   if kind=='release':
    outlet(f)
    f.socket('well',-.45,.748,.838)
 elif kind=='gallery':
  with wallframe(f,'W'):
   # Failed plaster only remains behind the structural frame.
   B('plaster',0,.263,1.547,3.511,.125,2.554,.019)
   for i in (-1,1):
    B('oak',i*1.676,.359,1.656,.198,.195,3.291,.009)
   B('oak',0,.407,2.676,3.771,.224,.212,.008)
   B('iron',.808,.337,1.325,.65,.041,.858,.005)
   for j in range(5):B('bronze',.792,.374,.999+j*.156,.582-.061*j,.043,.041,.005)
 elif kind=='sluice':
  with wallframe(f,'W'):
   outlet(f)
   for s in (-1,1):
    B('splash',s*1.21,.333,1.714,.349,.433,3.414,.017,True)
    B('iron',s*.731,.511,1.857,.081,.084,2.248,.006)
   B('oak',0,.527,1.277,1.932,.124,.193,.009)
   B('oak',0,.361,2.973,3.391,.498,.316,.013)
   f.socket('well',0,.902,1.751)
