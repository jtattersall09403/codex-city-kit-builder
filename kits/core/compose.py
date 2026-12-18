"""Compile site-independent JSON assemblies into local metre placements. No main district edits."""
from fabric import *
import sys, re
from hamlet import assemble
from fittings import frontage,dockbay,customs
from kit import hip
from collections import Counter
import shutil
def house(A,bays=(3,2),levels=2,style=('brick','plaster'),entry=None,blank=(),chimney=True,shop=None,dormers=(),balcony=(),roof="hip",neighbours=None,raised=False,party=(),underpass=(),court=None):
 n,d=bays
 if min(n,d,levels)<1 or not all(type(q)==int for q in [n,d,levels]):raise ValueError('positive bay and storey counts required')
 if court is not None and (not isinstance(court,terrace_row.Bay) or d!=1 or n not in (3,4) or levels!=2 or not neighbours or abs(n*3.2-court.width)>.00001):
  raise ValueError('a terrace court requires the two-storey row builder')
 if entry==None:entry=n//2
 if not 0<=entry<n:raise ValueError('entrance index outside frontage')
 balconies={tuple(p) for p in balcony}
 if len(balconies)!=len(balcony):raise ValueError('duplicated gallery')
 for i in range(n):
  for j in range(d):A('Plinth',(i-(n-1)/2)*3.2,(j-(d-1)/2)*3.2)
 for side,(w,length) in enumerate([(n,d),(d,n),(n,d),(d,n)]):
  if neighbours and ((side==1 and neighbours[1]) or (side==3 and neighbours[0])):continue
  a=side*pi/2
  for i in range(w):
   u,v=around((i-(w-1)*.5)*3.2,-1.6*length,a)
   for j in range(levels):
    if court and side==2 and j:continue
    if side in party:
     if side not in (1,3):raise ValueError('party ends only')
     if side in underpass and j==0:
      A('bricksolid',u,v,0,a)
     else:
      # Bury 6 mm past internal joints to cover the two relieved edges.
      # Preserve terminal limits and keep the exterior gable bed level.
      lo=.006*(i>0);hi=.006*(i<w-1)
      bottom=.006*(j>0);top=.006*(j<levels-1)
      x,y=around((hi-lo)/2,.15,a)
      sz=(3.4+bottom+top)/3.398
      A('Party',u+x,v+y,3.4*j-bottom-.001*sz,a,(3.2+lo+hi)/3.199,1,sz)
     continue
    opening='entry' if side==0 and ((not j and i==entry) or (i,j) in balconies) else 'solid' if side in blank else 'light'
    from joinery import select
    A(select(style[min(j,len(style)-1)]+opening,i,j,side),u,v,3.4*j,a)
    if opening=='entry':A('Casement' if j else 'Leaf',u,v+.103,3.4*j)
 if raised:A('Stoop',(entry-(n-1)*.5)*3.2,-1.6*d)
 if shop is not None:
  if entry!=n//2 or n<2:raise ValueError('frontage recipe expects a central entry and a second bay')
  frontage(A,n,d,levels,raised=raised,roof_type='pan' if neighbours else roof,timber_face=style[0]=='plaster',**shop)
 for i,z in balcony:
  if not 0<=i<n or not 1<=z<levels:raise ValueError('balcony needs upper floor and valid bay')
  # The terrace row connects to a continuous deck supplied by the arcade.
  if court is None:A('GalleryBay',(i-(n-1)*.5)*3.2,-1.6*d-.097,3.4*z-.041)
 if roof not in ['hip','pitch']:raise ValueError('unknown roof type')
 if neighbours:blocks.roof(A,n,d,levels,*neighbours,cap=not court)
 else:A(roof.title()+'%dx%d'%(n,d),0,0,3.4*levels)
 if chimney:A('Chimney',-n*1.012,.511,3.4*levels+(.82*d if neighbours else .19*d))
 for x in dormers:
  if abs(x)>1.6*n-1.256:raise ValueError('dormer beyond edge of roof')
  from roofing import dormer_pose
  dormer_pose(A,x,d,3.4*levels,'pan' if neighbours else roof,n)
def quay(A,bays,drains=(),rub=(),rings=(),wear=()):
 for j,kind in enumerate(bays):
  if kind not in ('stairs','bitt','hoist','warp','gauge','clear'):raise ValueError(kind)
  P=A.child([j*4.8,0,0,0],str(j+1))
  P('Bank');dockbay(P,kind,j in drains,j in rub)
  if kind=='stairs' and (j in rings or j in wear):raise ValueError('protect stair recess')
  if j in rings:P('WarpEye',-1.933,-3.7215,-.535)
  if j in wear:P('WearSill',-1.923,-3.352)
  if kind=='stairs':P('Landing',0,-5.232,-1.60)
def gate(A,left=1,right=1,roof=True,*,standard='Standard'):
 # Omit the cloth or select a registered cut with the same rail offset.
 if standard is not None and (not isinstance(standard,str) or not re.fullmatch('[A-Za-z][A-Za-z0-9_]*',standard)):
  raise ValueError('Expected a standard piece or null')
 A('Throat')
 for s,n in [(-1,left),(1,right)]:
  A('Belvedere' if roof else 'Bastion',s*7.27)
  if standard is not None:A(standard,s*7.27,-2.885,10.915)
  for j in range(n):A('Curtain',s*(13.227+j*6.4))
def repeat(A,piece,count,pitch):
 if count<1 or not any(pitch):raise ValueError('invalid array')
 for j in range(count):A(piece,*[j*v for v in pitch])
def reed(A,trim="Fork",offset=0):
 if trim not in ("Fork","Ripple","Spate"):raise ValueError("unknown eave trim")
 A("Eave"+trim);A("ThatchHem",0,0,0,offset*pi/6)
 A('Trestle');A('Saxhleel');A('Leaf',0,-3.204)
def twin(A):
 for s in [-1,1]:A('Float',0,s*1.58)
 A('TwinDeck');A('ReedCabin',-.314,0,.913,-pi/2);A('Leaf',-.413,0,.913,-pi/2);A('BoardStrip',-1.92,2.057,.936,0,1,.532)
def trader(A):
 A('Coaster');A('Rig',-1.527,0,1.39);A('HeadSpar',-1.527,0,1.39);A('Cabin',3.671,0,1.39,-pi/2);A('Leaf',3.635,0,1.39,-pi/2);A('Hatch',1.417,-.964,1.397);A('Gangway',0,2.213,1.02,0,1,.815)
def lighter(A):
 A('Lighter');A('Rig',-1.506,0,.917,0,.74,.74,.74);A('Hatch',1.93,0,.923);A('BoardStrip',0,1.625,.935,0,1,.511)
from waterside import gang,moor,reedberth
from terrace_parts import parapet,flight,pitched
def bridge(A,count=3,arched=True):
 if type(count)!=int or count<1:raise ValueError('positive span count')
 pitch=6.4 if arched else 4
 repeat(A,'Viaduct' if arched else 'Causeway',count,[0,pitch,0])
 for y in (-pitch/2-.51,pitch*(count-.5)+.51):A('Abutment',0,y,-.003)
def ruins(A,width=3,depth=3,growth=True,raised=False,damage='breach',phase=0):
 """6.4 m wall grid with loss states and an unobstructed central entrance.

 Choose damage='legacy' for the old intact corner posts. Advance the integer
 phase to move the opening in the curtain and change which corner stands high.
 """
 import breach
 from math import pi, sin, cos
 if type(width)!=int or type(depth)!=int or width%2!=1 or width<3 or depth<2:raise ValueError('central gate needs odd bays')
 if type(phase)!=int:raise ValueError('phase must be an integer')
 profiles={
   'legacy':(('Keep',),('Ruin',)),
   'breach':(('KeepRiven','KeepWard','KeepBeacon','KeepStub'),('RuinScarp','RuinFall','RuinRake','RuinLoophole','RuinTooth')),
   'fallen':(('KeepStub','KeepRiven','KeepStub','KeepOratory'),('RuinFall','RuinBreach','RuinRake','RuinBreach')),
 }
 if damage not in profiles:raise ValueError('damage is legacy, breach or fallen')
 towers,walls=profiles[damage]
 dx=(width+1)*3.2;dy=(depth+1)*3.2
 def curtain(i,x,y,a):
  A(walls[(i+phase)%len(walls)],x,y,0,a)
  if raised:A('Scarp',x,y,0,a)
 for s in (-1,1):
  for i in range(depth):
   curtain(i+(depth+1 if s<0 else 0),s*dx,(i-(depth-1)*.5)*6.4,s*pi/2)
 for i,(s,t) in enumerate(((-1,-1),(-1,1),(1,1),(1,-1))):
  kind=towers[(i+phase)%len(towers)]
  yaw = (pi/2,0,-pi/2,pi)[i] if kind=='KeepWard' else 0
  A(kind,s*dx,t*dy,0,yaw)
  if raised:
   for a in (0,pi/2,pi,3*pi/2):A('Scarp',s*dx+2.964*sin(a),t*dy-2.964*cos(a),0,a)
  if growth:
   bed=10.24 if kind=='KeepWard' else 9.84 if kind=='Keep' else breach.TOWERS[kind][0]
   offset=3.52 if kind=='KeepWard' else 3.548 if kind=='Keep' else 3.4
   A('Creeper',s*dx+sin(yaw)*offset,t*dy-cos(yaw)*offset,bed,yaw,1.37,1,min(3.17,bed*.428))
 for i in range(width):
  x=(i-(width-1)*.5)*6.4
  curtain(i+2,x,dy,pi)
  if x:curtain(i+width+3,x,-dy,0)
 A('Twyllbek',0,-dy,0,0,1.42,1.52,1.43)

def garden(A,bays=6,broken=(),openings=(),planted=True,truncated=False):
 if bays<4:raise ValueError('at least four bays')
 r=5.84/(2*math.tan(pi/bays))
 for j in range(bays):
  if j in openings:continue
  a=j*tau/bays
  A('Shard' if j in broken else 'Twyllbek',*around(0,-r,a),0,a)
  if planted:A('Ivy',*around(1.83,-r-.44,a),3.322,a,.66,.66,.72)
 A('SteleFoot' if truncated else 'Stele')
import watchwalk, southwatch
from commons import forecourt,portico,watercourt,council,lookout,shelter
import chapel
import keep_parts as castle
def cloister(A,count=2,fountain=-1):
 chapel.court(A,count)
 for s in (-1,1):chapel.assemble(A,count,s,s==fountain)
import blocks
import processional,arcades,returns,rings,backing,streetcraft,reedcourt
from heraldry import signboard
import arena_parts as arena_blocks
def common(A,drains=True):
 A('ReedCourt')
 if drains:
  A('Runoff',-5.608,2.018,.026)
  A('Runoff',-.392,2.018,.026,0,.677)
def pier_repair(A,side=1):
 if side not in (1,-1):raise ValueError('repair side')
 A('Ropewalk');A('PileSister',side*1.465,0,0,side*pi/2)
import promenade,portcraft,twyllbek
import ground_fittings
def kerb(A,slots,*,quay=False):
 """Place fittings on an existing paved edge. X follows it, traffic is on -Y.

 Each slot gives [part, station, lowest bed, highest bed] in local metres.
 Survey the padded footprint (KIT radius plus .035 m) on one continuous
 support. Leave a passing strip in front of each guarded corner. A new
 run needs its own survey at a turn or change of pavement.
 """
 if not isinstance(slots,(list,tuple)) or not slots or type(quay)!=bool:
  raise ValueError('kerb needs surveyed slots and a boolean quay flag')
 seats=[]
 for row in slots:
  if not isinstance(row,(list,tuple)) or len(row)!=4:raise ValueError('kerb slot needs part, station and bed extrema')
  key,x,lo,hi=row
  if not isinstance(key,str) or key not in ground_fittings.KIT:raise ValueError('unknown paving fitting')
  if any(type(v) not in (int,float) or not math.isfinite(v) for v in (x,lo,hi)):raise ValueError('invalid paving survey')
  if key=='QuayScupper' and not quay:raise ValueError('scupper needs a quay edge')
  if hi<lo or hi-lo>ground_fittings.KIT[key]['max_delta']+1e-9:raise ValueError('uneven fitting bed '+key)
  seats.append((x,key,hi))
 seats.sort()
 last={}
 for i,(x,key,z) in enumerate(seats):
  if i and x-seats[i-1][0]<4.4-1e-9:raise ValueError('paving fittings too close')
  if key in last and x-last[key]<10-1e-9:raise ValueError('repeated paving fitting too close')
  if 0<i<len(seats)-1 and ground_fittings.KIT[key]['kind']=='guard':raise ValueError('protect the ends only')
  last[key]=x
 for x,key,z in seats:A(key,x,0,z)
def writs(A,*,bell=1):
 if bell not in (-1,0,1):raise ValueError('Bell side')
 A('WritFrame')
 if bell:A('SessionBell',1.71*bell)
def factor(A,*,height=3.327):
 if height<3.2:raise ValueError('Topal board headroom')
 A('GuildBoard',0,0,height)
 A('MarkTopal',0,0,height)
recipes={"ceremonial-stair":processional.from_plan,"street-tie":arcades.bridge,'ducal-pedestal':castle.stripped,'records-board':writs,'topal-factor':factor,'south-watch':southwatch.article,'ruin-gate':castle.gate,'watchwalk':watchwalk.article,'precinct':twyllbek.precinct,'landing':portcraft.landing,'promenade':promenade.gallery,'inlay':promenade.run,'common':common,'pier-repair':pier_repair,'arena':arena_blocks.court,'arena-join':arena_blocks.link,'outshut':reedcourt.house,'gallery':backing.gallery,'doorway':streetcraft.doorway,'stair-flanks':castle.flanks,'stalls':rings.stalls,'return':returns.wing,'sign':signboard,'row':blocks.row,'cloister':cloister,'shelter':shelter,'lookout':lookout,'council':council,'portico':portico,'forecourt':forecourt,'watercourt':watercourt,'pit':lambda A:A('Arena'),'garden':garden,'ruins':ruins,'bridge':bridge,'flight':flight,'terrace':parapet,'boardwalk':gang,'berth':moor,'slip':reedberth,'house':house,'hut':assemble,'quay':quay,'gate':gate,'repeat':repeat,'lodge':reed,'customs':customs}
recipes['kerb']=kerb
import curtain_band
recipes['curtain-band']=curtain_band.article
import terrace_row
import market_walk
import paved_field
recipes['paving-field']=paved_field.place
recipes["market-walk"]=market_walk.street
recipes["market-row"]=market_walk.row
import drumrooms
recipes["arena-house"]=drumrooms.article
recipes['terrace-row']=terrace_row.row
import roadway
recipes['roadway']=roadway.article

class Group:
 def __init__(self,rows,name='',origin=(0,0,0),angle=0):self.rows=rows;self.name=name;self.origin=np.array(origin);self.angle=angle
 def pos(self,x,y,z):return self.origin+frame(self.angle)@[x,y,z]
 def child(self,pose,name):
  x,y,z,a=pose
  if not np.isfinite(pose).all():raise ValueError(pose)
  return Group(self.rows,(self.name+'/'+name).strip('/'),self.pos(x,y,z),self.angle+math.radians(a))
 def __call__(self,key,x=0,y=0,z=0,a=0,sx=1,sy=1,sz=1):
  if key in ('Leaf','Casement','Hatch','Strongbox') and (sx,sy,sz)!=(1,1,1):raise ValueError('interaction scale')
  if not np.isfinite([x,y,z,a,sx,sy,sz]).all() or min(sx,sy,sz)<=0:raise ValueError(key)
  self.rows.append([key,*self.pos(x,y,z),self.angle+a,self.name,sx,sy,sz])
def compile_plan(spec):
 rows=[];groups=set()
 def walk(g,layers,chain=()):
  for item in layers:
   name=item['id']
   if not name or '/' in name:raise ValueError(name)
   sub=g.child(item.get('pose',[0,0,0,0]),name)
   if sub.name in groups:raise ValueError('duplicate slot '+sub.name)
   groups.add(sub.name)
   if 'use' in item:
    k=item['use']
    if k in chain:raise ValueError('cyclic blueprint')
    walk(sub,spec['definitions'][k],chain+(k,))
   elif 'piece' in item:sub(item['piece'],0,0,0,0,*item.get('scale',[1,1,1]))
   else:recipes[item['recipe']](sub,**item.get('parameters',{}))
   walk(sub,item.get('children',[]),chain)
 walk(Group(rows),spec['site'])
 return rows
def geometry(city,key,level):
 stream=np.memmap(f'atlas/city{level}.bin',dtype='<f4',mode='r').reshape(-1,8)
 return {m:stream[i//32:i//32+n] for m,i,n in city['pieces'][key][str(level)]}
def catalogue():
 city=json.load(open('atlas/city.json'))
 entries={}
 for key,v in city['pieces'].items():
  if key in ('Water','Land') or key.startswith(('Lane','Yard','BackCourt','TieFall','TieTile','TieArch','ProcessionHinge','Saddle','LeanTo','RimLink','LeanReed','Dormer','Soaker','MarchJoint','RoadWall','Pavement','TideSeat','Precinct')):continue
  g=geometry(city,key,0);pos=np.concatenate(list(g.values()))[:,:3]
  entries[key]=dict(bounds=[f(pos,0).astype(float).round(5).tolist() for f in (np.min,np.max)],materials=list(g),sockets=v['sockets'],proxies=len(v['hulls']),near=sum(n for _,i,n in v['0'])//3,far=sum(n for _,i,n in v['1'])//3)
  if key in ground_fittings.KIT:entries[key]['bedding']=ground_fittings.KIT[key].copy()
 Path('survey/catalogue.json').write_text(json.dumps(entries,indent=1))
 return entries
def publish(spec,folder):
 rows=compile_plan(spec)
 from streets import library
 city=json.load(open('atlas/city.json'));entries=catalogue()
 extras=variants(rows,entries)
 out=folder/'atlas';out.mkdir(parents=True,exist_ok=False)
 (folder/'survey').mkdir();(folder/'Review').mkdir()
 (folder/'survey/plan.json').write_text(json.dumps(spec,indent=1))
 meta=city['surfaces'];index={}
 for level in (0,1):
  with open(out/f'city{level}.bin','wb') as stream:
   for key in dict.fromkeys(r[0] for r in rows):
    if key in extras:
     f=Fabric(key,level);extras[key](f);buf=f.pack(meta);desc=dict(hulls=f.hulls,sockets=f.sockets)
    else:buf=geometry(city,key,level);desc=city['pieces'][key]
    if not level:index[key]=dict(hulls=desc['hulls'],sockets=desc['sockets'])
    groups=index[key][str(level)]=[]
    for m,data in buf.items():
     groups.append([m,stream.tell(),len(data)]);stream.write(data.tobytes())
 manifest=dict(pieces=index,layout=rows,surfaces=meta)
 (out/'city.json').write_text(json.dumps(manifest,separators=(',',':')))
 print(len(rows),'placements',len(index),'parts',len(extras),'built from source')
def variants(rows,entries):
 import roofing
 builders={}
 roofing.register_dormers(builders,40)
 castle.register_parts(builders)
 ground_fittings.register(builders)
 market_walk.register(builders)
 builders.update(watchwalk.wear_options())

 extras={}
 for key in dict.fromkeys(r[0] for r in rows):
  if key in entries:continue
  if key.startswith(paved_field.PREFIX):extras[key]=paved_field.fitted(key);continue
  if key.startswith('Painter_'):
   import waterside
   extras[key]=waterside.fitted(key);continue
  if key in ('WatchRoof','QuayCanopy') or key.startswith('ArcadeRoof'):
   extras[key]=watchwalk.fitted(key);continue
  if key.startswith('MarchJoint'):extras[key]=promenade.fitting(key);continue
  if key.startswith('Ward'):extras[key]=curtain_band.fitted(key);continue
  if key.startswith('Soaker'):extras[key]=roofing.fitted(key);continue
  if key in builders:extras[key]=builders[key];continue
  if key in roadway.variants:extras[key]=roadway.variants[key];continue
  if key.startswith(('RoadPier_','RoadWing_')) or key==roadway.POST:extras[key]=roadway.fitted(key);continue
  if key in twyllbek.variants:extras[key]=twyllbek.variants[key];continue
  if key in reedcourt.variants:extras[key]=reedcourt.variants[key];continue
  if key in terrace_row.variants:extras[key]=terrace_row.variants[key];continue
  if key in backing.variants:extras[key]=backing.variants[key];continue
  if key in processional.variants:extras[key]=processional.variants[key];continue
  if key in returns.variants:extras[key]=returns.variants[key];continue
  match=re.fullmatch(r'(?:Hip|Pitch)([1-9][0-9]*)x([1-9][0-9]*)',key)
  if not match:raise ValueError('unknown part '+key)
  n,d=map(int,match.groups())
  if max(n,d)>40:raise ValueError('split large roofs with independent wings')
  def roof(f,w=n,d=d):
   with f.at(a=pi/2 if w<d else 0):hip(f,max(w,d)*3.2+1.04,min(w,d)*3.2+1.04,0,1.46*min(w,d),max(.17,3.2*abs(w-d)+1.22))
  extras[key]=roof if key.startswith('Hip') else lambda f,n=n,d=d:pitched(f,n,d)
 return extras

if __name__=='__main__':
 if len(sys.argv)==1:print(len(catalogue()),'kit entries')
 else:publish(json.load(open(sys.argv[1])),Path(sys.argv[2]))
