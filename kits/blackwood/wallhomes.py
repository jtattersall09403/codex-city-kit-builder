"""Two-storey curtain houses. Walls and lean-tos are fitted from an existing run.
Front is -Y. Frame origin lies at the street sill. The actual curtain is the back wall."""
from functools import partial
import json,math
from pathlib import Path
import numpy as np
from fabric import around,pi,cos,sin,site_plan
import roofing
from curtain_panel import is_panel

def lancets(f):
 # Two open reveals and real leaded glass panels, with one daylight socket per light.
 B=f.box
 w=.76;centres=(-.509,.509);sill=.63;spring=1.795;rise=.472;top=2.89
 B('ochre',0,.19,sill/2,3.2,.38,sill,.009,True)
 B('ochre',0,.19,(spring+rise+top)*.5,3.2,.38,top-spring-rise,.009,True)
 for x,span in ((0,.258),(-1.2445,.711),(1.2445,.711)):
  B('ochre',x,.19,sill+(spring+rise-sill)*.5,span,.38,spring+rise-sill,.009,True)
 B('patina',0,-.042,sill-.096,2.31,.521,.19,.021)
 B('freestone',0,-.084,sill-.026,2.452,.541,.086,.011)
 for x in centres:
  f.socket('light',x,0,sill)
  arc=[(x+w/2*cos(q),spring+rise*sin(q))for q in np.linspace(0,pi,13)]
  f.slab('quarry',[(x-w/2,sill),(x+w/2,sill),*arc],.183,.046)
  for a,b in zip(arc,arc[1:]):
   fill=[b,a]
   if a[1]<spring+rise-1e-5:fill.append((a[0],spring+rise))
   if b[1]<spring+rise-1e-5:fill.append((b[0],spring+rise))
   f.slab('ochre',fill,.19,.38)
  f.arch('freestone',x,-.083,spring,.385,.130,.251,11,rise=.475)
  f.arch('patina',x,-.052,spring,.515,.063,.205,13,rise=.602,key=False)
  for d in (-.186,0,.186):
   end=spring+rise*math.sqrt(1-(d/.38)**2)
   B('iron',x+d,.086,(end+sill)*.5,.028,.052,end-sill,.004)
  for z in (sill+.346,sill+.712,spring):B('oak',x,.059,z,w,.075,.043,.005)
 for x in (-1.021,0,1.021):
  f.turn('freestone',x,-.101,[(.624,.134),(.759,.13),(.827,.079),(1.608,.072),(1.684,.121),(1.732,.124)],10)
  B('patina',x,-.106,1.756,.287,.31,.094,.009)
  B('freestone',x,.042,1.14,.246,.219,1.043,.008)
 for s in (-1,1):
  B('freestone',s*.889,-.073,.268,.144,.269,.377,.018)
 B('patina',0,-.014,.055,3.2,.44,.107,.012)

def gallery(f):
 B=f.box
 # Braced projecting timber gallery, with a single domestic light through the back.
 b=.724;top=2.164
 for s in (-1,1):
  B('ochre',s*1.09,.19,1.445,1.02,.38,2.89,.01,True)
 B('ochre',0,.19,b/2,1.16,.38,b,.004,True)
 B('ochre',0,.19,(top+2.89)/2,1.16,.38,2.89-top,.004,True)
 B('quarry',0,.183,b+.72,1.16,.045,1.44)
 f.socket('light',0,0,b)
 for s in (-1,1):
  B('oak',s*.629,-.022,b+.72,.137,.265,1.474,.012)
  for j in range(4):B('cedar',s*(.78+.136*j),-.078,b+.72,.133,.082,1.46,.006)
  for z in (b+.165,top-.165):B('drift',s*.987,-.138,z,.554,.057,.093,.008)
  f.beam('drift',(s*.783,-.139,b+.177),(s*1.186,-.139,top-.177),.068,.055,.007)
 for x in (-.29,0,.29):B('oak',x,.07,b+.72,.042,.073,1.44,.006)
 for z in (b+.48,b+.96):B('oak',0,.045,z,1.16,.063,.047,.006)
 for z in (b-.068,top+.066):B('oak',0,-.044,z,1.527,.378,.135,.014)
 for x in (-1.395,0,1.395):
  f.beam('oak',(x,-.911,-.011),(x,.32,-.011),.188,.179,.014)
  # Bear the central floor joist on the header. The diagonal knees must
  # load solid jambs, clear of both door fanlight and window hood below.
  if not x:continue
  f.beam('oak',(x,-.037,-.689),(x,-.736,-.086),.151,.143,.016)
  B('oak',x,-.052,-.367,.177,.191,.846,.012)
  B('oak',x,-.796,1.326,.172,.164,2.696,.013)
 for i in range(5):B('drift',0,-.092-.169*i,.106,3.05,.164,.085,.009)
 B('oak',0,-.784,-.104,2.941,.188,.167,.014)
 B('oak',0,-.797,.954,2.89,.168,.124,.012)
 B('oak',0,-.803,.221,2.89,.145,.122,.011)
 for x in (-.462,.462):B('oak',x,-.804,.579,.102,.107,.681,.009)
 for x in (-.924,0,.924):
  for s in (-1,1):f.beam('cedar',(x-.447,-.794+s*.032,.587-.32*s),(x+.447,-.794+s*.032,.587+.32*s),.082,.063,.008)
 for x in (-1.4,1.4):
  for z in (.218,.95):B('oak',x,-.359,z,.123,.832,.111,.011)
  f.beam('oak',(x,-.766,.292),(x,-.046,.903),.064,.069,.006)
  f.beam('oak',(x,-.794,2.096),(x*.628,-.794,2.598),.124,.104,.011)
  for z in (.231,.958,2.214):B('iron',x,-.796,z,.193,.195,.062,.005)
 B('oak',0,-.804,2.598,3.08,.188,.173,.011)
 f.hit(0,-.479,.482,3.036,.834,1.058)
 for x in (-1.397,1.397):f.hit(x,-.797,1.804,.174,.167,1.687)

def buttress(f,pitch,depth,*,party=False):
 B=f.box
 # Battered outer pier carrying the low eave, stair-stepped masonry to the high seat.
 w=pitch-3.2
 B('oldstone',0,.196,2.72,w+.008,.41,7.061,.008,True)
 B('splash',0,-.068,.087,w+.128,.727,.914,.018)
 B('patina',0,-.09,.598,w+.162,.764,.112,.013)
 for j in range(6):B('freestone',0,-.071,.865+j*.427,w+.094,.661,.422,.014)
 f.loft('patina',[[(-a,-d,z),(a,-d,z),(a,.168,z),(-a,.168,z)] for a,d,z in [(.286,.447,3.213),(.28,.449,3.305),(.222,.169,3.742)]])
 B('freestone',0,-.068,3.755,w+.107,.394,.141,.012)
 for j in range(6):B('patina',0,.024,3.998+j*.389,w+.067,.357,.385,.012)
 B('freestone',0,-.036,6.122,w+.142,.502,.154,.009)
 f.hit(0,-.177,1.446,w+.075,.401,3.636)
 # Party and outside cheeks close the triangular volume below a sloping roof.
 if party:
  B('brick',0,depth*.5,2.722,w,depth+.022,7.01,.012,True)
  with f.at(0,0,0,pi/2):
   f.slab('oldstone',[(0,6.2),(depth+.025,6.2),(depth+.025,6.32+.374*depth),(0,6.32)],0,w)
  for y in (.36,depth-.324):
   for j in range(6):B('oldstone',0,y,.241+1.014*j,w+.065,.39,1.009,.017)
 # Grounded rear wall spur. Tie into the fort fabric from plinth to cap.
 B('oldstone',0,depth-.114,3.56,w+.096,.522,8.355,.009,True)
 for j in range(3):B('freestone',0,depth-.342,7.605+j*.377,w+.082,.536,.376,.014)
 f.loft('patina',[[(-a,depth-d,z),(a,depth-d,z),(a,depth+.059,z),(-a,depth+.059,z)] for a,d,z in [(.315,.647,7.598),(.289,.612,7.813),(.207,.259,8.318)]])
 B('freestone',0,depth-.144,8.736,w+.176,.557,.155,.013)
 f.socket('foot',0,0,0);f.socket('return',0,depth,0)

def pitch_bay(f,pitch,depth,*,porch=False):
 # Set the roof into the wall above the high plate. The lead tray turns up beneath the water table.
 B=f.box;drop=.374;lip=1.135 if porch else .446
 length=(depth+lip)*math.hypot(1,drop);width=pitch-.075
 a=math.atan(drop);R=np.array([[1,0,0],[0,cos(a),-sin(a)],[0,sin(a),cos(a)]])
 edge=6.39-lip*drop
 with f.at(0,-lip,edge,axes=R):
  roofing.sheet(f,width,length)
  for j in range(7):
   x=(j-3)*width/7
   f.beam('oak',(x,.032,-.201),(x,length,-.201),.123,.163,.013)
   if not f.lod:B('oak',x,.075,-.194,.126,.158,.177,.018)
  B('drift',0,.056,-.117,width,.13,.219,.014)
  for s in (-1,1):
   B('iron',s*(width/2-.053),length/2,.086,.18,length,.032,.003)
 B('oak',0,-.032,6.184,pitch-.14,.38,.214,.013)
 if porch:B('oak',0,-.813,5.995,3.061,.229,.222,.015)
 else:
  for x in (-1.348,1.348):
   f.beam('oak',(x,-.019,5.723),(x,-.389,6.067),.106,.107,.009)
   B('oak',x,-.036,5.862,.125,.148,.543,.012)
 B('oldstone',0,depth-.025,7.518,pitch-.022,.276,.534,.009)
 B('iron',0,depth-.178,7.791,pitch-.027,.142,.256,.009)
 B('patina',0,depth-.178,7.928,pitch-.066,.372,.094,.011)
 # Blind relieving arches remain below the existing parapet cornice.
 for s in (-1,1):
  B('patina',s*(pitch/2-.316),depth-.189,8.05,.294,.477,.478,.012)
  B('freestone',s*(pitch/2-.316),depth-.204,8.252,.356,.51,.098,.013)
 B('brick' if porch else 'ochre',0,depth-.011,8.316,pitch-.483,.215,.855,.007)
 f.arch('freestone',0,depth-.214,8.299,pitch/2-.383,.166,.381,13,rise=.551,key=False)
 if not f.lod:
  for j in range(6):B('patina',(j-2.5)*pitch/6,depth-.175,9.118,.161,.365,.279,.017)
 B('patina',0,depth-.102,9.182,pitch,.408,.116,.011)
 f.socket('drip',0,-lip,edge);f.socket('seat',0,depth,6.39+depth*drop)

def parapet(f,pitch,depth,*,long=False):
 # The raised fire stop seals the parting line through the pan and end caps.
 drop=.374;a=math.atan(drop);lip=.446
 with f.at(0,-lip,6.39-lip*drop,axes=np.array([[1,0,0],[0,cos(a),-sin(a)],[0,sin(a),cos(a)]])):
  L=(depth+lip)*math.hypot(1,drop)
  f.box('oak',0,L/2,-.133,.156,L,.224,.013)
  f.box('iron',0,L/2,.048,.192,L,.213,.009)
  for j in range(6):
   f.box('patina',0,(j+.5)*L/6,.176,.218,L/6-.005,.098,.011)
  if long:
   f.box('drift',0,-.319,-.124,.123,.679,.181,.012)
   f.box('iron',0,-.316,.027,.142,.668,.146,.007)

def foundation(f,pitch,depth):
 B=f.box
 B('oldstone',0,depth/2,-.414,pitch-.008,depth+.068,.833,.011,True)
 for j in range(5):
  x=(j-2)*pitch/5
  B('splash',x,-.027,-.328,pitch/5-.004,.426,.514,.016)
  B('patina',x,-.053,-.054,pitch/5-.002,.464,.109,.011)

def section(reg,pitch,depth):
 token=str(round(1000*pitch))+'x'+str(round(1000*depth))
 make=lambda fn,**kw:partial(fn,pitch=pitch,depth=depth,**kw)
 types={'Shoe':make(foundation),'Knee':make(buttress),'Party':make(buttress,party=True),
        'Coping':make(parapet),'Rake':make(parapet,long=True),
        'Tiles':make(pitch_bay),'Over':make(pitch_bay,porch=True)}
 keys={k:'Ward'+k+token for k in types}
 for k,fn in types.items():reg[keys[k]]=fn
 reg.update(WardLights=lancets,WardScreen=gallery,
            WardBrickPortal=partial(threshold,face='brick'),
            WardOchrePortal=partial(threshold,face='ochre'))
 return keys

def resolve(axis,scene):
 abc=np.asarray(axis,float)
 if abc.shape!=(2,2) or not np.isfinite(abc).all() or np.linalg.norm(abc[1]-abc[0])<3:
  raise ValueError('Two distinct curtain stations required')
 p,q=abc;delta=q-p;span=np.linalg.norm(delta);u=delta/span;n=np.array([-u[1],u[0]])
 a=math.atan2(u[1],u[0])
 cuts=[]
 for i,(k,x,y,z,b,tag,sx,sy,sz) in enumerate(scene):
  if not is_panel(k):continue
  v=np.array([x,y])-p;t=v@u
  if abs(v@n)<.001 and 0<t<span and cos(a-b)>.999999:
   if sy!=1 or sz!=1:raise ValueError('Curtain profile differs')
   cuts.append((t-3.2*sx,t+3.2*sx,i,z))
 cuts.sort()
 if not cuts or any(abs(l[1]-r[0])>.002 or l[3]!=r[3] for l,r in zip(cuts,cuts[1:])):
  raise ValueError('House requires one continuous straight curtain')
 mid=(cuts[0][0]+cuts[-1][1])*.5
 return p+mid*u, a-pi, cuts[-1][1]-cuts[0][0],cuts[0][3],cuts

def install(lib,at,scene,specs=None):
 """Append after the existing door sequence. Returns home survey rows and fit details. No plot numbering or tower placement is changed."""
 if specs is None:
  local=Path(__file__).resolve().parents[1]/'plans/wallhomes.json'
  specs=json.loads(local.read_text()) if local.is_file() else site_plan('wallhomes.json')
 homes=[];fits=[];occupied=set()
 for data in specs:
  mid,a,L,grade,cuts=resolve(data['axis'],scene)
  pitch=data['pitch'];depth=data['depth'];z=data['level'];shift=data.get('along',0.)
  if not np.isfinite([pitch,depth,z,shift]).all() or any(abs(round(n,3)-n)>1e-7 for n in (pitch,depth)):
   raise ValueError('Use finite placements and whole millimetres for stock')
  plans=data['homes'];count=len(plans)*2
  if not (3.56<=pitch<=3.74 and 3.20<=depth<=3.53 and .11<=z-grade<=.31):
   raise ValueError('Outside the bearing range')
  if not plans or L-count*pitch<2*abs(shift)+2.90:raise ValueError('Too close to tower')
  if any(row[2] in occupied for row in cuts):raise ValueError('Double-booked curtain')
  occupied.update(row[2] for row in cuts)
  keys=section(lib,pitch,depth)
  # The inner ashlar core actually projects 1.05 m in the +Y of the existing curtain.
  start=mid+around(shift,-(depth+1.05),a)
  bays=[]
  for i,h in enumerate(plans):
   if h['door'] not in (0,1) or h['gallery'] not in (0,1) or h['face'] not in ('brick','ochre'):
    raise ValueError('Two bays, a door and a gallery required')
   name=h['name']
   if any(q['name']==name for q in homes):raise ValueError('Duplicate household')
   centre=start+around((2*i+1-count/2)*pitch,0,a)
   A=at(*centre,a,name,z)
   for b in (0,1):
    x=(b-.5)*pitch
    porch=h['gallery']==b;entry=h['door']==b
    A(keys['Shoe'],x)
    A('Ward'+h['face'].title()+'Portal' if entry else h['face']+'light',x)
    if entry:
     A('Leaf',x,.103)
     A('Stoop',x)
     if h.get('lamp'):A('WallLamp',x-.962,-.093,2.817)
    A('WardScreen' if porch else 'WardLights',x,0,3.4)
    A(keys['Over' if porch else 'Tiles'],x)
    bays.append((A,x,porch,entry))
   if h.get('ivy'):A('Ivy',0,-.481,3.275,0,.402,1,.749)
   x=(h['door']-.5)*pitch
   pose=lambda u,v:[*(centre+around(u,v,a)),z,a]
   homes.append(dict(name=name,centre=pose(0,depth/2)[:3],yaw=a,bays=[pitch/1.6,depth/3.2],levels=2,
                 party=None,galleries=[],doors=[pose(x,0)],style=[h['face'],'ochre'],ward=data['id']))
   fits.append(dict(host=name,role=h['use'],occupation=h['occupation'],slot=name+'/entry.1',door=pose(x,.103),
                    approach=pose(x,-1.49),frame=pose(0,0),width=2*pitch,depth=depth,pitch=pitch,
                    entryX=x,upperScreenX=(h['gallery']-.5)*pitch,curtain=[q[2] for q in cuts],
                    roofSeatZ=z+6.39+depth*.374,floorZ=[z,z+3.4],
                    footprint=[pose(px,py)[:2] for px,py in [(-pitch,0),(pitch,0),(pitch,depth),(-pitch,depth)]]))
  for j in range(count+1):
   A,x,_,_=bays[min(j,count-1)]
   x+=pitch*(.5 if j==count else -.5)
   A(keys['Party' if not j%2 else 'Knee'],x)
   A(keys['Rake' if 0<j<count and bays[j-1][2] and bays[j][2] else 'Coping'],x)
 return homes,fits

def threshold(f,*,face):
 """The leaf sits on the street stock datum beneath a genuinely open fanlight."""
 from joinery import capital,course
 from polish import archline
 B=f.box
 # The bed above a square stock opening would block the fanlight of this dwelling.
 # Cut its backing to the same intrados and expose it to the chamber.
 arc=archline(0,2.29,.75,.48,'quarry')
 f.socket('load',0,.103,0)
 f.slab('quarry',arc,-.022,.076)
 for a,b in zip(arc,arc[1:]):
  f.slab(face,[b,a,(a[0],3.4),(b[0],3.4)],.19,.38)
 f.hit(0,.19,2.845,1.5,.38,1.11)
 for s in (-1,1):
  B(face,s*1.175,.19,1.7,.85,.38,3.4,.003,True)
  for j in range(5):B('freestone',s*.843,.009,2.29*(j+.5)/5,.193,.335,2.29/5-.006,.011)
 B('freestone',0,-.036,.002,1.86,.72,.07,.013)
 B('oak',0,.087,2.291,1.504,.238,.053,.007)
 f.arch('freestone',0,-.064,2.29,.75,.176,.22,11,.486)
 capital(f,'freestone')
 course(f,face,cut=True)
 B('patina',0,-.056,3.272,3.2,.36,.145,.013)
 B('freestone',0,-.085,3.366,3.2,.425,.073,.011)

def fitted(key):
 """Restore a generated component using its millimetre dimensions alone."""
 import re
 m=re.fullmatch(r'Ward(?:Shoe|Knee|Party|Coping|Rake|Tiles|Over)(\d{4})x(\d{4})',key)
 params=[int(v)/1000 for v in m.groups()] if m else [3.60,3.36]
 if not 3.56<=params[0]<=3.74 or not 3.20<=params[1]<=3.53:
  raise ValueError('Outside curtain section range')
 stock={};section(stock,*params)
 if key not in stock:raise ValueError('Unknown curtain housing component '+key)
 return stock[key]

def article(A,spans,homes,*,pitch=3.6,depth=3.36,rise=.15,along=0.,wall=True):
 """Centre the curtain on the local origin. The houses face local -Y.

 Spans are successive wall lengths in metres along +X. Set wall=False to
 register against an already placed matching wall. No tower or terrain is
 inserted. Each named home owns one door and five matching pane positions.
 """
 if not spans or any(type(v) not in (float,int) or not math.isfinite(v) or v<=0 for v in spans):
  raise ValueError('Positive wall spans required')
 if type(wall) is not bool:raise ValueError('Use a Boolean wall switch')
 panels=[];span=sum(spans);x=-span/2
 for width in spans:
  panels.append(['Curtain',x+width/2,0,0,pi,'Backing',width/6.4,1,1])
  x+=width
 houses=[]
 for i,h in enumerate(homes):
  if not isinstance(h,dict) or not isinstance(h.get('name'),str) or not h['name'].strip() or '/' in h['name']:
   raise ValueError('Give each house a local name')
  if set(h)-{'name','occupation','use','door','gallery','face','ivy','lamp'}:
   raise ValueError('Unknown house option')
  entry=dict(occupation='household',use='residence',door=i%2,gallery=0,face='ochre')
  entry.update(h)
  if any(type(entry[k]) is not int for k in ('door','gallery')) or any(type(entry.get(k,False)) is not bool for k in ('ivy','lamp')):
   raise ValueError('Use integer bay numbers and Boolean attachments')
  houses.append(entry)
 spec=dict(id='Curtain',axis=[[span/2,0],[-span/2,0]],pitch=pitch,depth=depth,level=rise,along=along,homes=houses)
 def at(x,y,a,owner,z):return A.child([x,y,z,math.degrees(a)],owner)
 if wall:
  for key,u,v,h,b,_,sx,sy,sz in panels:A(key,u,v,h,b,sx,sy,sz)
 return install({},at,panels,[spec])
