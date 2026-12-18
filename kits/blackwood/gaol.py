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
 if len({key_for(r) for r in spec['rooms']})!=len(nodes):raise ValueError('duplicate chamber name or shaft')
 if start not in nodes or nodes[start]['kind']!='shaft':raise ValueError('place shaft under hatch')
 seen=set();queue=[start]
 while queue:
  key=queue.pop()
  if key in seen:continue
  seen.add(key)
  r=nodes[key]
  kind=r['kind']
  if kind not in ('shaft','flight','bridge','guard','archive','gallery','hall','release','sluice','cell','state','vault'):
   raise ValueError('unknown bay type')
  if kind!='flight' and r.get('lamp') not in directions:raise ValueError('need a free lamp wall')
  if kind in ('archive','cell','state') and r['exits']!='W':raise ValueError('west-facing gate required')
  if kind=='bridge' and set(r['exits'])!=set('EW'):raise ValueError('east-west crossing required')
  if kind in ('hall','release') and 'N' in r['exits'] or kind in ('gallery','sluice') and 'W' in r['exits'] or kind in ('guard','shaft') and 'S' in r['exits']:
   raise ValueError('blocked passage')
  if 'lamp' in r and r['lamp'] in r['exits']:raise ValueError('lamp in passage')
  if kind=='state' and r['lamp']!='N':raise ValueError('the south wall carries the strongbox seat')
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
 if sum(r['kind']=='state' for r in nodes.values())>1:raise ValueError('one state cell')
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
   B('patina',s*1.542,.188,2.976,.353,.337,.146,.009)
   B('basalt',s*1.542,.183,2.861,.249,.293,.122,.009)
  if material=='brick':
   # Imperial clamp over a castellated arch.
   B('patina',0,.284,3.048,.437,.365,.282,.021)
   if not f.lod:
    for i in (-2,-1,0,1,2):
     f.beam('bronze',(0,.459,2.958),(i*.079,.463,3.149-abs(i)*.031),.031,.043,.004)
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
   offset=.081*sin(j*41)
   l=-half+i*P/n+(offset if i else 0)
   r=-half+(i+1)*P/n+(offset if i<n-1 else 0)
   x=(l+r)/2;y=(j+.5)*.7-half
   m='basalt' if wet and j in (1,2,5,6) else 'patina' if f.r.random()<.35 else 'worn'
   B(m,x,y,f.r.uniform(-.054,-.046),r-l-.009,.691,.105,.012)

def vault(f):
 # Barrel vault coursed across the span and deep transverse stone ribs.
 def p(i,r,x):return (x,(2.672+r)*cos(i),3.124+(1.045+r)*sin(i))
 n=8 if f.lod else 20
 for j in range(n):
  a,b=j*pi/n,(j+1)*pi/n
  section=[(a,0),(b,0),(b,.151),(a,.151)]
  # Interior and exterior skins, thick spring and end caps.
  # Shared cut edges remain open inside the stone.
  for (i,r),(u,v) in [(section[0],section[1]),(section[2],section[3])]:
   f.face('oldstone',[p(i,r,-2.823),p(i,r,2.823),p(u,v,2.823),p(u,v,-2.823)])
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

def remnant(f,u,seed,z=2.114):
 # Pin holes and a broken forged arm where the keepers' lamps once hung.
 B=f.box
 for j in (-1,1):
  for k in (-1,1):
   a=u+.092*j
   f.beam('shadow',(a,.247,z+k*.253),(a,.27,z+k*.253),.042,rounds=9)
   if (seed+j+2*k)%3:
    f.beam('iron',(a,.25,z+k*.253),(a,.331,z+k*.253-.012),.026,rounds=7)
 if seed%3==1:return
 B('iron',u,.28,z,.235,.052,.59,.009)
 for j in (-1,1):B('bronze',u,.312,z+j*.253,.223,.023,.048,.005)
 seg=[(u,.295,z+.07),(u,.399,z+.076),(u+.022,.516,z+.034),(u+.051,.581,z-.093)]
 for a,b in zip(seg,seg[1:]):f.beam('iron',a,b,.046,.041,.004)
 if seed%2:
  f.beam('iron',(u,.293,z-.214),seg[2],.028,.035,.003)
 f.socket('empty-bracket',u,.6,z)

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
  B('oldstone',s*2.026,0,H-.313,1.899,5.65,.317,hit=True)
  B('oldstone',0,s*1.844,H-.313,2.201,1.979,.317,hit=True)
  B('oak',s*1.147,0,H-.313,.174,2.137,.568,.011)
  B('oak',0,s*.944,H-.308,2.21,.196,.552,.012)
  B('iron',s*.943,.914,H-.585,.358,.244,.049,.006)
  # Attach the underside bead to the coaming, leave the hatch independent.
  for t in (-1,1):
   B('iron',s*1.032,t*.809,H-.586,.341,.188,.052,.007)
   for x in (.953,1.117):f.turn('bronze',s*x,t*.809,[(H-.637,.019),(H-.615,.032),(H-.591,.034)],7)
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

def flight(f,abandoned=False):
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
 with f.at(0,-2.373,-drop/2):
  if abandoned:remnant(f,0,2,1.965)
  else:lantern(f,0,1.965)

def key_for(r):return 'Gaol' if r['kind']=='shaft' else 'Gaol'+''.join(c for c in r['name'] if c.isalnum())

def transform(r):
 i,j=r['bay'];k=r['kind']
 return [key_for(r),P*i,P*j,0 if k in ('flight','shaft') else -drop,pi/2 if r.get('down')=='N' else 0]

def register(lib,spec=plan):
 for r in validate(spec).values():lib[key_for(r)]=partial(chamber,r=r,H=spec['shaft'],abandoned=spec.get('state')=='abandoned')

def programme(spec):
 # All station positions are relative to the bay floor. A marker describes
 # clear space for a future game reference. The abandoned keep has no staff.
 checks={};routes={};reserves=[];gates=[]
 options=spec.get('allowances',{})
 if not options:return {}
 def marker(name,x,y,z,a=0):
  checks[name]=[x,y,z]
  reserves.append(dict(role=name+' marker',position=[x,y,z,a],extent=[.916,.916,1.84]))
 for r in spec['rooms']:
  key,X,Y,Z,heading=transform(r);kind=r['kind']
  if kind=='shaft':
   marker('hatch return',X,Y-1.074,Z+.041)
   marker('hatch follower',X+1.263,Y-1.245,Z+.027)
  if kind in ('archive','cell'):
   # The closed leaf lies in the west iron screen. Its hinge pin sits
   # outside the bounding box of the leaf. Sweep inward towards the north.
   w,t,h=options['gateExtent']
   x=X-half+1.168;z=Z+.026
   role=r['name']+' rusted gate'
   reserves.append(dict(role=role,position=[x,Y,z,-pi/2],extent=[w,t,h]))
   gates.append(dict(role=role,hinge=[x,Y+1.037,z],swingDegrees=90,
                     open=[x+1.037,Y+1.037,z,0]))
   marker(key+' latch',x-.87,Y,z,-pi/2)
   marker(key+' visitor',X+1.089,Y+.552,z,pi/2)
   marker(key+' follower',X+1.089,Y-.782,z,pi/2)
   routes[key+' passage']=[[x-.87,Y,Z],[X+.374,Y,Z],[X+1.089,Y+.552,Z]]
  if kind=='state':
   # The leaf closes the walled-up arch. Its pin is on the north jamb and
   # it opens into the cell. The strongbox stands clear on the south plinth.
   w,t,h=options['doorExtent'];c,d,e=options['chestExtent']
   if not (.8<=w<=1.2 and 0<t<=.2 and 1.9<=h<=2.3 and 0<c<=1.5 and 0<d<=.68 and 0<e<=1.2):raise ValueError('door seat or strongbox seat')
   x=X-half+.466;z=Z+.026
   role=r['name']+' rusted door'
   reserves.append(dict(role=role,position=[x,Y,z,-pi/2],extent=[w,t,h]))
   gates.append(dict(role=role,hinge=[x,Y+w/2,z],swingDegrees=90,
                     open=[x+w/2,Y+w/2,z,0]))
   reserves.append(dict(role=options.get('chest','strongbox'),position=[X+.62,Y-half+.38+d/2,Z+.149,0],extent=[c,d,e],
                        access=[X+.62,Y-half+1.5,Z+.026]))
   marker(key+' latch',x-.99,Y,z,-pi/2)
   marker(key+' visitor',X+.2,Y+.75,z,pi/2)
   marker(key+' follower',X-1.02,Y-.52,z,pi/2)
   routes[key+' passage']=[[x-.99,Y,Z],[X-1.45,Y,Z],[X+.2,Y+.75,Z]]
  if kind in ('bridge','flight'):
   # Two paths 1.10 m apart, tested in addition to the centreline.
   for s in (-1,1):
    trace=([(-3.1,0),(-2.265,-step*.5),(2.265,-drop+step*.5),(3.1,-drop)]
           if kind=='flight' else [(-3.16,0),(3.16,0)])
    path=[]
    for u,h in trace:
     x,y=around(u,s*options['offset'],heading)
     path.append([X+x,Y+y,Z+h])
    routes[key+(' outbound' if s==1 else ' return')]=path[::s]
 return dict(reserves=reserves,checks=checks,routes=routes,gates=gates,state=spec['state'])

def rooms(spec=plan):
 H=spec['shaft']
 return {spec['name']:dict(exterior=spec['name'],shell='Gaol',door='Hatch',
    transform=[0,0,H,0],arrival=[0,-1.074,.041,0],
    parts=[transform(r) for r in validate(spec).values() if r['kind']!='shaft'],
    **programme(spec),exposure=1.55,views=spec.get("views",{}),**(dict(lights=ruin_light(spec)) if spec.get('state')=='abandoned' else {}))}

def ruin_light(spec):
 # Preview indirect bounce per vaulted bay, with directional keys at vents.
 lamps=[]
 for r in spec['rooms']:
  x,y=[v*P for v in r['bay']];k=r['kind']
  def put(a,b,c,w,col,size,**extra):
   lamps.append(dict(position=[x+a,y+b,c],watts=w,color=col,size=size,**extra))
  if k=='shaft':
   put(.3,-.28,spec['shaft']-.51,146,[1,.79,.54],.79,sizeY=.6,direction=[-.2,.05,-1])
  elif k=='flight':
   put(0,0,.8,25,[.54,.649,.74],.91)
  else:
   put(.44,-.12,-.54,17 if k in ('archive','cell','state') else 30,[.57,.699,.73],1.21)
   if k in ('cell','state'):put(2.16,0,-.62,85,[.43,.76,1],1.04,sizeY=.68,direction=[-1,.03,-.44])
   if k=='bridge':put(.28,-1.87,-2.42,55,[.32,.72,.71],.52)
   if k=='sluice':put(-1.87,.26,-1.18,128,[.42,.716,.9],.49)
   if k=='release':put(-.51,1.92,-1.86,96,[.51,.78,.81],.48)
   if k=='hall':put(.32,1.94,-.54,36,[.53,.76,.81],.57)
 return lamps


def chamber(f,r,H,abandoned=False):
 kind=r['kind']
 if kind=='flight':return flight(f,abandoned)
 wet=kind in ('bridge','release','sluice')
 if kind=='bridge':bridge(f)
 else:paving(f,wet or kind in ('cell','state'))
 if kind=='gallery':runnel(f)
 for side in names:
  with wallframe(f,side):
   archwall(f,side in r['exits'],'splash' if wet else 'brick' if kind in ('guard','archive') else 'oldstone',kind=='shaft')
   if abandoned and kind!='shaft':
    seed=r['bay'][0]+5*r['bay'][1]+names.index(side)
    for sign in (-1,1):
     u=1.95*sign
     if (seed+sign)%3:
      veil(f,u,.88,.264,.62+.2*(seed%5),2.914,'plaster',seed+sign)
     veil(f,u,.94,.266,.404,.838+.1*sin(seed*7+sign),'splash',seed+sign)
    if kind in ('gallery','hall','cell') and (side=='N' or side=='S'):
     roots(f,1.919 if side=='N' else -1.779)
     with f.at(0,.207,0):roots(f,-1.329 if side=='N' else 1.344)
   if side==r['lamp']:
    u=1.39 if wet else -.96 if kind!='hall' else -1.38
    if abandoned:remnant(f,u,r['bay'][0]+5*r['bay'][1])
    else:lantern(f,u)
 # Intrusive root fans in the damp joints. Keep both stairways dry.
 if kind in ('bridge','sluice','cell','gallery','release','state'):
  with wallframe(f,r['lamp']):roots(f,-1.44 if wet else 1.49)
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
 B('patina',0,.363,.031,2.079,.388,.164,.013)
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
  # Set the pin-side shoe back to clear the moving heel at floor level.
  if s<0:f.box('patina',-1.157,1.112,.176,.247,.208,.352,.022)
  else:f.box('patina',s*1.102,1.168,.176,.247,.244,.352,.022)
  if s<0:
   for z in (.567,2.161):f.turn('iron',s*1.037,1.167,[(z-.116,.042),(z+.106,.042)],8)
 f.box('oak',0,1.168,2.956,5.012,.221,.233,.013)
 f.socket('gate',0,1.168,0)

def strongroom(f):
 # The inspection arch was closed by a brick lining wall on the cell side for one prisoner. A stone
 # frame keeps a 1.22 m doorway for a 1.2 m leaf. The movable iron door is a marker only.
 B=f.box
 for s in (-1,1):
  B('brick',s*1.08,.466,1.52,.94,.418,3.04,hit=True)
  for j in range(7):B('patina' if j%2 else 'freestone',s*(.705+.04*(j%2)),.466,.166+j*.333,.19+.08*(j%2),.452,.33,.012)
  if not f.lod:
   for j in range(9):
    for i in range(2):
     # Proud headers stay inside the straight ends of the lining.
     if (i+j)%4:B('brick',s*(1.01+.31*i+.07*(j%2)),.466,.169+j*.338,.3,.446,.33,.013)
 B('brick',0,.466,2.83,1.224,.418,.42,hit=True)
 # A stone capping closes the lining below the vault, as a built wall and not a panel.
 B('patina',0,.466,3.092,3.2,.47,.104,.014)
 B('freestone',0,.466,2.475,1.78,.47,.29,.016)
 B('basalt',0,.466,0,1.21,.44,.05,.006)
 # Two pins on the north jamb and the keep for the bolt on the south.
 for z in (.52,1.86):
  f.turn('iron',-.57,.72,[(z-.09,.034),(z+.09,.034)],8)
  B('iron',-.69,.705,z,.25,.05,.07,.006)
 B('iron',.6,.7,1.08,.07,.06,.21,.006)
 f.socket('door',0,.466,0)

def dress(f,kind):
 B=f.box
 if kind=='shaft':
  for y in (-2.32,2.32):
   for x in (-2.32,2.32):pier(f,x,y,3.317)
  with wallframe(f,'S'):
   for s in (-1,1):B('oak',s*1.76,.322,1.711,.189,.261,3.415,.008)
   B('oak',0,.328,3.074,3.796,.242,.236,.011)
 elif kind in ('cell','archive','state'):
  with wallframe(f,'W'):
   if kind=='state':strongroom(f)
   else:breach(f)
  if kind=='state':
   with wallframe(f,'S'):
    # Raised seat for one strongbox, drained at the wall.
    B('patina',.62,.632,.071,1.62,.78,.142,.016,True)
    B('basalt',.62,.305,.19,1.62,.126,.38,.011)
   with wallframe(f,'N'):
    # A built bed place. The state prisoner had no pallet on the floor.
    B('oldstone',-.55,.652,.215,2.21,.82,.43,.014,True)
    B('freestone',-.55,.662,.468,2.27,.861,.085,.012,True)
    for s in (-1,1):B('patina',-.55+s*1.02,.662,.214,.185,.872,.428,.011)
  with wallframe(f,'E'):
   if kind in ('cell','state'):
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
    if kind=='cell':f.socket('pallet',1.694,2.156,.018,pi/2)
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
    f.socket('lost-oath',1.006,1.456,0)
   if kind=='hall':
    bricked(f)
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

def roots(f,x,*,growth='moss',height=3.21,wall=.172):
 # Gravity keeps the roots hanging. Vary the locations of bends
 # independently. Aim the heel and toe into the target masonry.
 if f.lod:return
 phase=f.r.uniform(0,tau)
 for i in (-2,-1,0,1,2):
  k=phase+1.23*i
  bottom=.397+abs(i)*.282+.302*(1+cos(2.34*k))*.5
  drop=height-bottom
  def pt(t):
   slide=sin(t*(5.1+.68*i)+k+.48*sin(13*t+phase))
   y=.113+.049*slide+.019*cos((17+1.81*i)*t+k)+.077*sin(pi*t)
   easing=min(1,max(0,10*t),max(0,13*(1-t)))
   y=wall-.044+y*easing*(2-easing)
   z=height-t*drop
   a=x+i*(.028+.131*t)+.072*sin(t*6.23+phase)+.04*slide+.014*cos(t*16.53+k)
   return np.array([a,y,z])
  rings=[]
  for t in np.linspace(0,1,max(27,int(np.ceil(drop/.066)))):
   p=pt(t);v=unit(pt(t+.0001)-pt(t-.0001));b=unit(np.cross(v,[0,1,0]));c=np.cross(v,b)
   r=(.048-.009*abs(i))*(1-t*.94)*(1+.109*sin(t*(23+2*i)+k)+.043*cos(t*40+phase))
   rings.append([p+r*(b*cos(a)+c*sin(a)) for a in np.arange(7)*tau/7])
  f.loft('drift' if i%2 else growth,rings)

def veil(f,u,w,y,b,t,m,seed):
 # Spalled render. Canted islands with chipped outliers and feathered margins.
 if f.lod:return
 rng=random.Random(seed)
 l=u-.5*w;h=w/18
 old=None
 for i in range(19):
  x=l+i*h
  a=b+.091*sin(i*.87)+rng.uniform(-.076,.087)
  c=t+.122*cos(i*.728)+rng.uniform(-.084,.064)
  if old and i%7!=seed%5:
   X,A,C=old
   with f.at(a=pi):f.slab(m,[(-x,a),(-X,A),(-X,C),(-x,c)],-y,.017)
  old=x,a,c
  if i%3: f.box(m,x,y,a-.049,.054,.025,.056,.007)
def runnel(f):
 B=f.box
 from settled_flags import single
 edge='splash' if f.lod else single('splash')
 for side in (-1,1):
  x=side*1.54
  for i in range(-4,5):
   y=.59*i
   B('basalt',x,y,.013,.408,.595,.048,.006)
   B('glaze',x,y,.039,.299,.588,.009)
   for j in (-1,1):B(edge,x+j*.199,y,.039,.106,.585,.106,.009)
   if side==1 and abs(i)<=2:
    B('shadow',x,y,.042,.302,.581,.012)
    for j in range(7):B('iron',x,y+(j-3)*.084,.063,.336,.036,.041,.005)
    for j in (-1,1):B('iron',x+j*.12,y,.059,.031,.584,.055,.004)
 with wallframe(f,'W'):
  for i in (-1,1):
   with f.at(1.28*i,.334):
    B('shadow',0,.026,.203,.452,.048,.412)
    with f.at(a=pi):f.arch(edge,0,-.071,.285,.226,.114,.156,11,.196)
    for j in (-1,1):B(edge,j*.284,.08,.141,.114,.167,.29,.012)
    for j in range(-2,3):B('iron',j*.08,.071,.187,.025,.041,.434-.019*abs(j),.004)
    B('basalt',0,.485,.027,.39,.833,.05,.006)
    B('glaze',0,.482,.055,.321,.81,.012)
    for j in (-1,1):B(edge,j*.19,.481,.049,.071,.823,.11,.008)
def bricked(f):
 B=f.box
 B('shadow',0,.31,1.534,2.37,.095,2.51)
 with f.at(a=pi):f.arch('oldstone',0,-.438,2.141,1.137,.202,.397,17,.638)
 for i in range(-5,6):
  x=i*.198;z=2.141+.612*sqrt(1-(x/1.14)**2)
  B('iron',x,.519,(z+1.377)/2,.048,.061,z-1.377,.006)
 B('iron',0,.547,2.088,2.285,.059,.047,.005)
 for side in (-1,1):
  for j in range(5):B('oldstone',side*1.234,.418,.22+j*.426,.208,.456,.422,.016)
  B('patina',side*1.226,.438,2.08,.322,.537,.134,.011)
 B('brick',0,.441,.89,2.286,.298,1.701)
 for j in range(5):
  n=5+(j%2)
  for i in range(n):
   z=.18+j*.345
   B('brick' if (i+2*j)%5 else 'splash',((i+.5)/n-.5)*2.274,.586,z,2.274/n-.009,.083,.338,.015)
