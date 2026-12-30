"""Measured reed courtyards or pile streets. All dimensions are local metres.

design(spec) returns exterior rows, a constructor registry, room jobs and
a route survey. Pass the rows to roomset.bake(interior=False). In each
separate room use its shell at the origin and the Leaf at transform.
pose = [east,north,floor datum,degrees]. The datum is ground on a court
and the walking platform on water. All homes face -Y. Give 'houses' in
ascending X with id, x, type, optional hearth and trim (madder, straw,
lozenge). The designer chooses silhouettes and spacing, never moves a door.

* hut: width, count (2.4 m bays), height (factor), porched, vent (period)
  and optional ruin={height,depth}. Use two or more bays for a hearth.
* outshut: width, depth, rise, bench (-1, 0, 1), ruin or cheek=True.
* lodge: reach (branch clear length), pitch (factor), offset (30° units).
  Use a separate group with water=[low,high,bed] relative to deck level.
  Supply terrain and water externally. The clear end of the spine is an
  attachment point for the caller's quays.
"""
from functools import partial
import hashlib,math
import numpy as np
from roomset import check,valid,exterior
import reedrooms as rooms
import compose,hamlet,reedcourt,estuary,quaywork,port,streets,settled_flags
from math import pi,ceil

def _raised(f,make,pitch,seat):
 """Vary the roof above the bearing ring. Leave door, vents and posts fixed."""
 make(f)
 if pitch==1:return
 for faces in f.faces.values():
  for xyz,_,_ in faces:
   xyz[:,2]+=np.maximum(xyz[:,2]-seat,0)*(pitch-1)
 f.stock=[]          # the blocks no longer stand where they were noted

def _wall(f,width,height,depth):
 """Structural scarp. Hold the face plane and break the coping independently."""
 f.socket('bearing',0,0,height)
 B=f.box
 B('oldstone',0,depth/2,height/2-.4,width,depth,height+.8,hit=True)
 n=ceil(width/.82)
 for i in range(n):
  x=(i+.5-n/2)*width/n
  h=1+f.r.randrange(4)
  for j in range(h):
   B('patina' if j==h-1 else 'oldstone',x,depth*.5,height+.162+.333*j,width/n-.007,depth+f.r.uniform(-.075,.054),.334,.018)
 for s in [-1,1]:
  x=s*(width/2-.382)
  B('splash',x,depth*.5,height*.46,.724,depth+.584,height*.94,.022,True)
  B('patina',x,depth*.5,height*.93,.85,depth+.714,.231,.013)

def _cap(f):
 # The clay liner enters the weather collar. Keep a real lateral opening
 # between four brackets below a rain hat above the baffled load cell.
 n=10 if f.lod else 18
 def ring(z,r):return [(r*math.cos(i*2*pi/n),r*math.sin(i*2*pi/n),z) for i in range(n)]
 f.loft('fired',[ring(z,r) for z,r in [(-.91,.265),(.624,.265),(.624,.194),(-.91,.194),(-.91,.265)]],cap=False)
 for z in (.292,.591):f.loft('smoked',[ring(z+y,r) for y,r in [(-.038,.255),(-.038,.281),(0,.291),(.031,.278),(.031,.255),(-.038,.255)]],cap=False)
 for i in range(4):
  with f.at(a=i*pi/2):f.box('iron',.225,0,.709,.063,.065,.227,.007)
 f.turn('smoked',0,0,[(.786,.437),(.846,.454),(1.061,.116),(1.078,.062)],n)
 f.socket('outlet',0,0,.705)

def _bed(f,width,length,level=-.13,step=False):
 # Keep drainage kerfs but interrupt direct sight to water at the walking
 # strip. The bed overlaps the lower joists and receives the riven ends.
 f.box('drift',0,0,level,width,length,.076)
 if step:f.hit(0,-length/2+.029,-.089,3.18,.074,.178)

def _gabled(f,h):
 w,d,scale=h['span'];W=w*.5;D=d*.5;trim=h['trim']
 rooms.floorboards(f,w,d,False)
 top=5.342*scale-.54;side=2.413*scale-.54
 with f.at(y=-D+.087):rooms.entry(f,2.807,-.168)
 for sign in (-1,1):
  with f.at(sign*(W-.085),0,0,sign*pi/2):
   for i in range(h['count']):
    with f.at(sign*(-D+1.2+i*2.4),0):
     rooms.panel(f,2.4,side+.157,trim)
     if h['vent'] and (i+(sign==1))%h['vent']==0:
      height=h['ventZ']
      f.box('quarry',0,.074,height,1.024,.048,.617)
      for k in range(5):rooms.stick(f,((k-2)*.203,.122,height-.311),((k-2)*.203,.122,height+.313),.063)
      f.socket('daylight',0,.248,height)
  y=sign*(D-.082)
  # Triangular end closure above the independent door header.
  f.slab('wicker',[(-W,side-.09),(W,side-.09),(0,top+.088)],y,.188)
  if sign==1:
   with f.at(0,y,0,pi):rooms.panel(f,w,side+.021,trim,stone=False)
  else:
   for hand in (-1,1):
    with f.at(hand*(W+.87)*.5,y):rooms.panel(f,W-.87,side+.045,trim)
  profile=[(0,top),(sign*(W+.034),side),(sign*(W+.034),side+.176),(0,top+.176)]
  f.slab('rush',profile[::sign],0,d+.154)
  for i in range(h['count']+1):
   v=-D+.127+(d-.254)*i/h['count']
   rooms.stick(f,(sign*(W-.178),v,0),(sign*(W-.178),v,side+.222),.211)
   rooms.stick(f,(sign*(W-.116),v,side-.058),(0,v,top-.122),.175)
   rooms.lash(f,sign*(W-.178),v,side-.137,.124)
  for i in range(4):
   t=(i+.33)/4
   rooms.stick(f,(sign*W*t,-D,top*(1-t)+side*t-.052),(sign*W*t,D,top*(1-t)+side*t-.052),.115)
 # A flue interrupts the ridge pole, leaving two bound ends.
 tail=h.get('flue')
 for a,b in ([(-D,tail[1]-.217),(tail[1]+.217,D)] if tail else [(-D,D)]):
  rooms.stick(f,(0,a,top-.116),(0,b,top-.116),.207)

def _room(f,h):
 if h['type']=='hut':_gabled(f,h)
 elif h['type']=='outshut':rooms.outshut(f,h)
 else:_raised(f,lambda stock:rooms.lodge(stock,h),h['pitch'],3.5)
 if 'flue' in h:
  x,y=h['flue']
  wall=h['type']!='lodge'
  with f.at(x,y-.132*wall):
   rooms.hearth(f,'fireback' if wall else 'tray',1.217 if wall else 1.04,1.103,.229 if wall else .49,h)
 f.socket('load',*h['door'])
 f.socket('arrival',*h['arrival'])

def _job(n,h,rows):
 kind=h['type'];roundhouse=kind=='lodge'
 W,D=(3.21,3.21) if roundhouse else [i*.5 for i in h['span'][:2]]
 door=h['door']=[0,-3.204 if roundhouse else -D-.081,0,pi]
 arrival=h['arrival']=[0,-D+1.143,.017,0]
 # Keep stations separate from future inventory and idle objects.
 checks={'work':[-min(W*.46,1.292),-.21,0]}
 if 'flue' in h:
  x,y=h['flue'];checks['fire']=[x,y-1.241,0]
 if D>1.5:checks['rear']=[1.431 if kind=='hut' else .866,D-1.194,0]
 x=min(W-.957,2.126) if roundhouse else W-1.046
 bed=[x,0,.035 if roundhouse else .02,0]
 slots=[]
 if D>=1.2:
  access=[x-.984,0,bed[2]]
  checks['rest']=access[:3]
  slots=[dict(role='bedroll',position=bed,extent=[.813,2.015,.364]),
         dict(role='restAccess',position=access+[0],extent=[.916,.916,1.84])]
 views={'Entry':[[.053,-D+.54,1.567],[0,.712,1.213],17],
        'Back':[[.628,D-.715,1.57],[0,-D,1.362],18]}
 lights=rooms.lights(h) if kind!='hut' else [dict(position=[.324,-.136,2.752],color=[1,.804,.62],watts=81,size=1.168)]
 if 'flue' in h:
  lights.append(dict(position=[*h['flue'],.772],color=[1,.31,.102],watts=32,size=.184))
 job=dict(shell=h['shell'],operator='reedrooms',exterior=n,door='Leaf',transform=door,
          arrival=arrival,reserves=slots,checks=checks,views=views,lights=lights,exposure=.32)
 job.update(exterior({'layout':rows},job))
 return job

def design(spec):
 houses=spec['houses'];water=spec.get('water')
 check(houses,'empty huddle')
 rows=[];lib={'Leaf':streets.leaf,'SmokeHat':_cap}
 for setup in (hamlet.register_parts,reedcourt.register_parts,quaywork.register_parts,port.register_parts):setup(lib)
 group=compose.Group(rows).child(spec.get('pose',[0,0,0,0]),'')
 survey=dict(stations={},paths={},homes={});jobs={};prior=None
 if water is not None:
  lo,hi,bed=map(float,water)
  check(-7.76<=bed<lo<=hi<=-.56,'bed, low water and freeboard outside pile range')
  survey['water']=water
  survey['landing']=group.pos(houses[0]['x']-1.66,0,0).tolist()
 def stock(base,make,*args):
  key=base+hashlib.sha256(repr(args).encode()).hexdigest()[:12]
  lib[key]=lambda f:make(f,*args)
  return key
 def board(A,length):
  count=max(1,round(length/4));pitch=length/count
  check(pitch>=2.41,'short landing span')
  withbed=stock('WalkBed',_bed,3.125,length+.024)
  A(withbed,0,length/2)
  for j in range(count):A('Ropewalk',0,pitch*(j+.5),0,0,1,pitch/4)
  for t in (0,length):A('EndTie',0,t)
  cuts=[0,*[(j+.5)*pitch for j in range(count)],length]
  for l,r in zip(cuts,cuts[1:]):A('RailCord',0,(l+r)/2,0,0,1,(r-l)/4)
 for p in houses:
  name=valid(p['id']);kind=p['type'];x=float(p['x'])
  check(name not in jobs and kind in ('hut','lodge','outshut') and ((kind=='lodge')==(water is not None)),'invalid home or ground type',name)
  trim=p.get('trim','madder')
  check(trim in ('madder','lozenge','straw'),'unknown trim')
  check(math.isfinite(x) and name!='arrival' and not name.endswith(('Rear','Link')),'invalid coordinate or route name')
  h=dict(type=kind,shell='ReedRoom'+name,trim=trim,work=[])
  ruin=p.get('ruin');hot=p.get('hearth',False)
  check(type(hot)==bool and not (water and ruin) and (ruin is None or isinstance(ruin,dict) and ruin),'invalid site fixture')
  if kind=='lodge':
   pitch=p.get('pitch',1.);check(.86<=pitch<=1.177,'invalid crown rise')
   check(type(p.get('offset',0))==int,'eave offset must use whole truss seats')
   h['pitch']=pitch
   radius=5.55;branch=p['reach']
   check(2.42<=branch<=28,'branch out of reach')
   y=1.66+branch+4
   A=group.child([x,y,0,0],name)
   A('Trestle');A(stock('DryFloor',_bed,7.356,8.024,-.135,True))
   def vary(f,part,scale):_raised(f,lib[part] if part!='Saxhleel' else estuary.lodge,scale,3.5)
   for key in ['Saxhleel',{'lozenge':'EaveRipple','madder':'EaveFork','straw':'EaveSpate'}[trim],'ThatchHem']:
    A(stock('LodgeTrim',vary,key,pitch),0,0,0,(p.get('offset',0)%12)*pi/6 if key=='ThatchHem' else 0)
   A('Leaf',0,-3.204)
   A('Turn',0,-y);A(stock('PadBed',_bed,3.346,3.341,-.14),0,-y)
   board(group.child([x,1.66,0,0],name),branch)
   if prior is not None:board(group.child([prior[0]+1.66,0,0,-90],name),x-prior[0]-3.32)
   if hot:h.update(flue=[0,0],flueZ=3.5+2.445*pitch)
   toe=[0,-3.864,0];approach=[[0,-y,0],toe]
   end=None
  else:
   w=float(p['width'])
   W=w/2
   if kind=='hut':
    c=p['count'];d=c*2.4;r=p.get('height',1.);porch=p.get('porched',True);vent=p.get('vent',2)
    y=3.9+d/2+1.44*porch
    A=group.child([x,y,0,0],name)
    hamlet.assemble(A,c,w,porch,vent,r,bool(ruin))
    radius=3.89*w/5.68
    lower,scale=hamlet.side_fit(r)
    h.update(count=c,vent=vent,ventZ=1.754*scale+lower-.54,span=[w,d,r])
    if hot:
     check(c>=2,'hearth needs two bays')
     h.update(flue=[0,d/2-1.236],flueZ=5.342*r-.571)
     A('SmokeHat',0,h['flue'][1],5.972*r)
    end=d/2;crest=6.253*r
    toe=[0,-d/2-.73,.54] if porch else [0,-d/2-.749,.36]
    approach=[[0,-y,0],[0,3.9-y-1.254,0],[0,3.9-y-.968,.18],*([[0,3.9-y-.638,.36],[0,3.9-y-.292,.54]] if porch else []),toe]
    for s in (-1,1):A('Runoff',s*(radius+.042),-d/2,0,pi/2,d/5.216)
   else:
    d=p['depth'];r=p['rise'];y=3.9+d
    A=group.child([x,y,0,0],name)
    cheek=p.get('cheek',False)
    check(type(cheek)==bool and (not p.get('bench') or w>4.796),'bench needs a wider jamb')
    check(bool(ruin)!=bool(cheek),'use a ruin or an independent cheek as the backing')
    reedcourt.house(A,w,d,r,p.get('bench',0),cheek,lib)
    h.update(span=[w,d,r]);radius=W+.42
    if hot:
     check(w>=4.85 and d>=3.8,'use a deeper outshut for a fireback')
     h.update(flue=[-W+1.17,d*.5-.923],flueZ=2.852+r*(1-.923/d)-.084)
     A('SmokeHat',h['flue'][0],-.923,3.392+r*(1-.923/d)+.184)
    end=0;crest=3.392+r+.595
    toe=[0,-d-.763,.36]
    approach=[[0,-y,0],[0,-d-1.363,0],[0,-d-1.12,.18],toe]
    for s in (-1,1):A('Runoff',s*1.22,-d-1.014,.003,pi if s<0 else 0,(W-.967)/5.216)
   if ruin:
    height=ruin['height'];thick=ruin['depth']
    check(crest<=height<=crest+6 and .58<=thick<=2,'insufficient wall seat')
    radius+=1.427
    A(stock('Scarp',_wall,radius*2-.256,height,thick),0,end+.069)
    h['contact']=A.pos(0,end+.185,crest-.27).tolist()
   # One continuous court to the step and a clear walk along each return.
   if prior is not None:
    start=prior[0]+prior[1]
   else:start=x-radius-1
   back=y+end+(ruin['depth']+2.37 if ruin else 1.78)
   radius+=.895
   A(stock('Court',_court,x+radius-start,back+1.53),(start-x+radius)/2,(back-1.53)/2-y)
  if prior is not None:
   check(x-prior[0]>=radius+prior[1]+.59,'crowded roofs',name)
   survey['paths'][name+'Link']=[group.pos(prior[0],0,0).tolist(),group.pos(x,0,0).tolist()]
  prior=x,radius
  survey['stations'].setdefault('arrival',group.pos(x,0,0).tolist())
  survey['stations'][name]=A.pos(*toe).tolist()
  survey['paths'][name]=[A.pos(*pt).tolist() for pt in approach]
  if ruin or kind=='outshut':
   point=A.pos(radius-.491,end+(ruin['depth'] if ruin else .52)+.817,0).tolist()
   survey['stations'][name+'Rear']=point
  jobs[name]=_job(name,h,rows)
  lib[h['shell']]=partial(_room,h=h)
  survey['homes'][name]=h
 return rows,lib,jobs,survey

def _court(f,w,d):
 settled_flags.floor(f,w,d,.232,stone='wet',pitch=(1.184,.861))
