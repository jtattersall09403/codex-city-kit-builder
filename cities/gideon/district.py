from land import *
from landmarks import install
from paving import viaduct
from shapely.affinity import rotate,translate
from shapely.ops import nearest_points
import shapely as sh
def rect(x,y,w,d,a):
 return translate(rotate(sh.box(-w/2,-d/2,w/2,d/2),a,origin=(0,0),use_radians=True),x,y)
def heading(p,q):return atan2(q[1]-p[1],q[0]-p[0])
def point(x,y,a,u,v):
 i,j=around(u,v,a);return x+i,y+j

# The level street above the head of North Rise, from the terrace wall's last pier to the fork.
HEAD=[[31.14,6.95,11.3],[31.46,12.4,11.3],[31.0,14.6,11.3],[30.7,16.8,11.3]]
def rise_walk(f):
 """Level flags from that street's kerb to the back of its wall. The two streets' shoulders meet there in one slope."""
 import roadway
 q,n=roadway.along(np.array(HEAD),np.linspace(0,roadway.chain(np.array(HEAD))[-1],8));half=width('North Rise')/2;z=11.3+.09
 edge=[np.c_[q[:,:2]+o*side*n,np.full(len(q),z)] for side in (_east(q,n),) for o in (half+.1,half+roadway.SHOULDER+.02)]
 for a,b,c,d in zip(edge[0],edge[1],edge[1][1:],edge[0][1:]):
  ring=[a,b,c,d];up=np.cross(b-a,d-a)[2]>0;f.face('wash',ring if up else ring[::-1])
  m=(a+b+c+d)/4;run=d-a
  with f.at(m[0],m[1],z,atan2(run[1],run[0])):f.hit(0,0,-.1,np.linalg.norm(run)+.05,np.linalg.norm(b-a),.2)
FACE=35.42;FOOT=-5.02                       # the terrace's own wall in x; where the street's retaining wall takes over in y
def rise_ledge(f,line):
 """The climb's footway carried across to the terrace wall. A slot 0.4 to 2.5 m wide and 6 m deep lay open between them."""
 import roadway
 p=np.asarray(line,float);s=np.linspace(0,roadway.chain(p)[-1],400);q,n=roadway.along(p,s);half=width('North Rise')/2+roadway.SHOULDER
 e=min((q[:,:2]+o*half*n for o in (1,-1)),key=lambda v:v[:,0].mean());z=q[:,2]+.092+.016*roadway.SHOULDER
 k=(e[:,1]>FOOT-1)&(e[:,1]<8)&(e[:,0]>FACE)&(e[:,0]<40);o=np.argsort(e[k,1]);y=np.r_[FOOT,-4.5,-4,-3.5,np.linspace(-3,7.05,7)]
 x,z=(np.interp(y,e[k,1][o],v[k][o]) for v in (e[:,0]+.07,z-.006))   # tucked under the footway's edge
 z[:4]=np.array([7.013,7.103,7.203,7.425])-.006;x[1:3]+=.02      # the street eases onto the level here: heights measured on its paving
 end=x[0];x[0]+=.3             # under the corner where the street's own wall turns in
 for i in range(len(y)-1):
  a,b=(x[i],y[i],z[i]),(x[i+1],y[i+1],z[i+1]);c,d=(FACE,y[i+1],z[i+1]),(FACE,y[i],z[i])
  f.face('wash',[a,b,c,d]);m=np.mean([a,b,c,d],axis=0);w=(x[i]+x[i+1])/2-FACE;run=np.subtract(b,a);t=atan2(run[2],run[1])
  with f.at(*m,axes=np.array([[1,0,0],[0,cos(t),-sin(t)],[0,sin(t),cos(t)]])):f.hit(0,0,-.15,w+.06,np.hypot(run[1],run[2])+.04,.3)
 # The low end stands on a wall of its own with the same coping as the street's.
 w=end-FACE;m=(end+FACE)/2;top=z[0]+.134;foot=2.1
 f.box('splash',m,FOOT-.2,(top-.13+foot)/2,w,.5,top-.13-foot,0);f.box('patina',m,FOOT-.21,top-.075,w+.04,.6,.15,.02)
 f.hit(m,FOOT-.21,(top+foot)/2,w,.56,top-foot)
def _east(q,n):return 1 if n[0][0]>0 else -1
def build(lib,put):
 install(lib)
 import arena_blocks,backing,quaywork,streetcraft
 scene=getattr(put,'__globals__',{}).get('scene')
 put=streetcraft.install(lib,put)
 geometry()
 rng=random.Random(49);pads=[];lots=[];homes=[];layout=[]
 def repeat(k,p,q,z,span,group,turn=0,depth=1,ht=1,variant=None):
  a=heading(p,q)
  n=max(1,round(math.dist(p,q)/span))
  for i in range(n):
   t=(i+.5)/n
   x=p[0]+(q[0]-p[0])*t;y=p[1]+(q[1]-p[1])*t
   scale=math.dist(p,q)/(n*span)
   put(variant(x,y,a,scale) if variant else k,x,y,z,a+turn,group,scale if not turn else depth,depth if not turn else scale,ht)
 def at(x,y,a,group,z=2.6):
  def add(k,u=0,v=0,w=0,b=0,sx=1,sy=1,sz=1):put(k,*point(x,y,a,u,v),z+w,a+b,group,sx,sy,sz)
  return add
 def reserve(poly,z=None):
  lots.append(poly)
  if z!=None:pads.append((poly,z))
 import blocks,footway,cityblocks
 footway.register(lib)
 blocks.register(lib)
 runs=json.loads((Path(__file__).parents[1]/'plans/streets.json').read_text())
 joined=blocks.plots(runs)
 import homestead
 stairs=homestead.dark()          # the bays a flight climbs over inside: solid outside too
 def house(name,x,y,a,n=3,d=2,storeys=2,m='brick',upper='plaster',z=2.6,door=True,chim=True):
  group=name
  slot=43 if name=='Weaver' else 44 if name=='Dyer' else len(homes)
  fit=joined.get(slot)
  if fit:x,y,a,n,d,storeys=[fit[k] for k in ('x','y','a','w','d','h')]
  if slot in (8,9,27,35):
   x,y,b,n,d={8:(-40.5,25.37,217,4,2),9:(-66.4,19.67,31,3,2),27:(-58.85,29.31,61,3,2),35:(-44.72,43.27,23,2,2)}[slot];a=math.radians(b)
  adjacent=cityblocks.side(slot)
  man=name.startswith('Governor');wing='wing' in name;step=4.08 if man else 3.4
  w=n*3.2;length=d*3.2
  reserve(rect(x,y,w,length,a),z)
  stepped=z==2.6 and name!='Dibellaseum'
  if stepped:z+=footway.RISE
  A=at(x,y,a,name,z)
  for i in range(n):
   for j in range(d):A('Plinth',(i-(n-1)/2)*3.2,(j-(d-1)/2)*3.2)
  base=[(0,-length/2,n),(w/2,0,d),(0,length/2,n),(-w/2,0,d)]
  from domestic import gallery
  gb=gallery(len(homes),name,n,storeys)
  portals=[];galleries=[]
  for side,(u,v,count) in enumerate(base):
   if fit and ((side==1 and fit['right']) or (side==3 and fit['left'])):continue
   b=side*pi/2
   for i in range(count):
    U,V=point(u,v,b,(i-(count-1)/2)*3.2,0)
    for lvl in range(storeys):
     entry=door and side==lvl==0 and i==count//2 or (name=='Courthouse' and side==1 and lvl==0 and i==1)
     balcony=side==0 and lvl==1 and i==gb
     if balcony:entry=True
     k=(m if not lvl else upper)+('entry' if entry else 'solid' if side!=0 and (i+side+lvl)%3==1 else 'light')
     if name=='Dibellaseum' and side==0 and not lvl and i in [0,4]:k='ochresolid'
     if not entry and name in ['Jail','Company'] and not lvl:k='Grille'
     if side==2 and backing.covered(name,n-1-i,lvl):k=(m if not lvl else upper)+'solid'
     if side==2 and (lvl,i) in stairs.get(name,()):k=(m if not lvl else upper)+'solid'
     if side in adjacent or arena_blocks.party(name,side,i,lvl):k='Party'
     if wing and side==0 and not entry:k='ochresolid'
     if man and not wing and side==0 and not entry and 3<=i<=7:k='Paired'
     if side==3 and name in ('Governor','Governor wing -1') and not entry:
      # Index along the entire west frontage from north to south.
      bay=i+(3 if wing else 0)
      if lvl:k='ochresolid' if bay in (0,3) else 'Paired'
      elif bay==4:k='ochresolid'
     from joinery import select
     k=select(k,i,lvl,side)
     if k=='Party':A(k,*point(U,V,b,0,.15),lvl*step,b)
     else:A(k,U,V,lvl*step,b,1,1,step/3.4)
     if man and lvl==1:A('Cornice',U,V,step*2-.174,b)
     if entry:
      A('Casement' if balcony else 'Leaf',*point(U,V,b,0,.103),lvl*step,b,1,1,step/3.4)
      if balcony:
       if not man:A('GalleryBay',U,V-.097,step-.041)
       galleries.append([*point(x,y,a,U,V),z+step,a+b])
       continue
      portals.append([*point(x,y,a,U,V),z,a+b])
      if stepped:A('Stoop',U,V,0,b)
      elif name!='Courthouse':A('Apron',*point(U,V,b,0,-1.53),-.017,b)
      if not man and side==0:pads.append((rect(*point(x,y,a,U,V-1.53),3.2,3.2,a),z-footway.RISE if stepped else z))
  pitch=name in ('General store','Company','Tenement 15','Tenement 17','Tenement 19','Tenement 23','Tenement 26','Tenement 27','Tenement 29','Tenement 32','Tenement 34','Tenement 36','Tenement 38','Tenement 40','Tenement 41')
  if fit:blocks.roof(A,n,d,storeys,fit['left'],fit['right'])
  elif adjacent:blocks.roof(A,n,d,storeys,0,0)
  else:A('Gable' if wing else f'Pitch{n}x{d}' if pitch else f'Hip{n}x{d}',0,0,storeys*step)
  if chim:A('Chimney',-w*.332,.511,storeys*3.4+(.19*d if not (fit or adjacent) else .82*d))
  if not man and name in plan['growth']:A('Creeper',w*(-.36 if gb==n-1 or name=='Tenement 39' else .36),-length/2-.324,storeys*3.4-.179,0,.72,1,plan['growth'][name])
  homes.append(dict(name=name,centre=[x,y,z],yaw=a,bays=[n,d],levels=storeys,party=fit,galleries=galleries,doors=portals,style=[m,upper]))
 # The wall has individual chords at survey bends. Gate axes follow the road, not the other gates.
 offsets=[]
 for i,(x,y) in enumerate(wall):
  a=heading(wall[i-1],wall[(i+1)%len(wall)])
  name=gates.get(i)
  if name=='South':a=.075
  if name=='North':a=pi-.79
  if name=='East':a=1.179
  if name in ('Water','Quay'):a=-pi/2
  A=at(x,y,a,name or 'Curtain')
  if name:
   A('Throat')
   A('Ivy',-3.67,-1.878,12.676,0,.724,1,.848)
   for s in (-1,1):
    A('Belvedere' if name not in ['Water','Quay'] else 'Bastion',s*7.27,0)
    A('Standard',s*7.27,-2.885,10.915)
    A('Creeper',s*3.144,-1.986,12.278,0,.772,1,rng.uniform(.71,1.41))
    A('Ivy',s*7.27+1.282,-2.981,12.13,0,.829,1,1.48)
   pad=7.27
   reserve(rect(x,y,20.29,5.76,a))
  else:
   A('Belvedere' if i%3 else 'Bastion')
   if i%2:A('Standard',0,-2.89,10.93)
   pad=0
   reserve(rect(x,y,6.14,6.14,a))
  offsets.append([point(x,y,a,-pad,0),point(x,y,a,pad,0)])
 # A panel end at a joint named in curtain.json "trim" takes the inner-trimmed pilaster base.
 from fabric import site_plan
 joints=[tuple(t['joint']) for t in site_plan('curtain.json').get('trim',())]
 def trimmed(x,y,a,scale):
  ends=[s for s in (-1,1) if any(math.dist((x+s*3.2*scale*cos(a),y+s*3.2*scale*sin(a)),j)<.3 for j in joints)]
  if len(ends)>1:raise ValueError('both ends of one panel trimmed')
  return 'Curtain' if not ends else 'CurtainTrim'+('L' if ends[0]<0 else 'R')
 for i,o in enumerate(offsets):
  p,q=offsets[i-1][1],o[0];a=heading(p,q)
  p=point(*p,a,2.165,0);q=point(*q,a,-2.165,0)
  repeat('Curtain',p,q,2.6,6.4,'Curtain',variant=trimmed)
  for j in range(int(math.dist(p,q)/6)):
   u,v=point(*p,a,rng.uniform(0,math.dist(p,q)),-1.473)
   put('Creeper',u,v,12.174,a,'Curtain',rng.uniform(.41,1.12),1,rng.uniform(.4,1.71))
 # Governor's court and civic acropolis
 from civic import palace
 palace(lib,put,at,house,reserve,sh.box)
 house('Courthouse',21,8,-pi/2,8,3,2,'ashlar','ashlar',12.696,False,False)
 import records
 records.install(lib,put)
 house('Records',21,25.39,pi,3,2,1,'ashlar','plaster',11.3)
 for x in np.arange(12,27,3.2):
  if abs(x-21)>5.5:put('Rail',x,-9,11.3,0,'Court')
 # west foot
 house('Dibellaseum',-65,-7,pi/2,5,3,2,'ochre','plaster')
 import chapel
 chapel.register(lib)
 from kit import hip
 def smallroof(f):
  with f.at(a=pi/2):hip(f,7.44,4.24,0,1.46,4.42)
 lib['Hip1x2']=smallroof
 chapel.court(at(-60.2,-7,pi/2,'Temple',2.6))
 reserve(rect(-57,-7,6.4,3.2,0),2.6)
 for s in [-1,1]:
  name='Cloister '+str(s)
  chapel.assemble(at(-60.2,-7,pi/2,name,2.6),2,s,s<0)
  reserve(rect(-56.75,-7+4.8*s,6.4,6.4,0),2.6)
  homes.append(dict(name=name,centre=[-57,-7+4.8*s,2.6],yaw=pi/2,bays=[2,2],levels=1,doors=[[-58.6,-7+4.8*s,2.664,pi/2-s*pi/2]],style=['ochre','ochre']))
 house('Bathhouse',-39.63,25.085,pi+.36,5,3,2,'brick','plaster')
 house('Company',-66,19,-.12,3,2,2,'ashlar','ochre')
 house('Jail',42.4,25.1,2.44,3,2,2,'ashlar','ashlar')
 put('Arena',-43,-40,2.6,0,'Arena')
 reserve(sh.Point(-43,-40).buffer(14.39),2.6)
 house('Smithy',-22.95,-48.31,1.71,3,2,1)
 # Keep the solved parcel plan stable when a landmark changes.
 for plot in plan['lots']:
  x,y,z=plot['centre']
  house(plot['name'],x,y,plot['yaw'],*plot['bays'],plot['levels'],*plot['style'],z)
 house('Weaver',0,0,0,m='brick',upper='ochre')
 house('Dyer',0,0,0,m='ashlar',upper='plaster')
 extra,closed=cityblocks.fill(lib,at,homes,reserve,roads,width)
 closed.extend(arena_blocks.fill(lib,at,homes,reserve,roads,width))
 from terrace import place,service
 retaining=place(lib,put,at,roads)
 closed.extend(backing.place(lib,at,homes,retaining,roads,width,reserve))
 service(at)
 # Twyllbek plaza, public and ruined gardens
 for i in range(7):
  for j in range(4):
   put('Apron',10+i*3.2,-46-j*3.2,2.565,0,'Plaza')
 import twyllbek
 for key,x,y,z,a in twyllbek.plaza_ruins(homes):put(key,x,y,z,a,'Plaza')
 reserve(sh.box(7,-57,31,-44),2.6)
 twyllbek.install(lib,at)
 reserve(sh.box(4,-115,37,-85),1.81)
 # Castle Giovesse and watch
 for x,y,z,name in [(104,34,18.,'Giovesse'),(139,-171,7.16,'Watch')]:
  x,y=register.place(x,y,name)
  A=at(x,y,0,name,z)
  if name=='Giovesse':
   import castle
   castle.build(A,lib)
   reserve(sh.box(x-19.2,y-10,x+19.2,y+16.4),z)
   from terrace import flight
   flight(at(0,0,0,'Giovesse stair',0),*roads['Giovesse'][-3:-1],0,0)
   castle.flanks(at(x,y-19.6,0,'Giovesse stair',13.2))
  else:
   reserve(sh.box(x-9,y-8,x+9,y+8),z)
 from outposts import rebuild
 rebuild(lib,house,at,put)
 from hamlet import hamlet
 hamlet(lib,put,at,reserve,homes,rect)
 # landings and stilt homes
 from port import harbour
 harbour(lib,put,repeat,at,homes)
 from boats import launch
 launch(lib,put,at)
 quaywork.install(lib,put,at,homes,scene)
 from domestic import dress
 dress(lib,homes,at)
 import arcades
 from fabric import site_plan
 arcades.install(lib,at,homes,site_plan("ties.json"))
 # Curtain households follow every numbered plot so no existing slot moves.
 import curtain_homes
 closed.extend(curtain_homes.place(lib,at,scene,homes,reserve))
 curtain_homes.shelter(lib,at,scene,homes)
 support=curtain_support(wall,offsets)
 # The curtain axis through every tower shoulder: the bank is held below the plinth along its foot.
 sample=field(pads,retaining,support=support,foot=[p for pair in offsets for p in pair])
 # Spans, seats and piers over every crossing the outbound survey found, on the sampled bed.
 import roadway
 outbound=('east','south','Watch track')
 span_width=lambda name:width({'Causeway':'Blackwood Way','Watch Track':'Watch track','South Road':'south'}.get(name,'east'))
 # North Rise stands on a cheek wall on both sides: west above the level court and hill walk as far as the terrace,
 # east from its foot to the plateau, where the terrace wall takes over.
 # Castle Road is retained from the north gate to the common. The streets inside the walls keep their own edges.
 # No wall may stand in another carriageway or shoulder where two routes meet.
 retain={'North Rise':dict(stations=rising(),crossings=(),least=.3,close=.05,clear=0,piece=.9,skip=[sh.LineString(np.array(rising()[3:])[:,:2]).buffer(12,single_sided=True)]),
         **{k:{} for k in outbound},'Castle Road':dict(stations=roads['Castle Road'][4:])}
 # The walls wait for the streets, which take the span cut.
 works=roadway.install(lib,put,crossings,sample,width=width,span_width=span_width,network=roads,retain=retain,later=True)
 piers=works['piers']
 import public_space
 public_space.install(lib,put,sample,support,triangulation,homes,roads,width,rect,closed)
 lib['Land']=lambda f:terrain(f,sample)
 lib['Water']=lambda f:f.face('glaze',[(-2500,-2500,0),(2500,-2500,0),(2500,2500,0),(-2500,2500,0)])
 import lanes
 cut=works['cut']
 cx,cy=register.place(104,34,'Giovesse')
 cut=sh.union_all([cut,sh.box(cx-17.894,cy-13.47-10.52,cx-3.925,cy-13.47)])
 start,end=roads['Giovesse'][-3:-1]
 cut=sh.union_all([cut,sh.LineString([start[:2],end[:2]]).buffer(3.616,cap_style='flat')])
 # Remove the full road and both raised shoulders beneath the entire
 # ceremonial stair. The turning landing uses its own mitred paving.
 axis=sh.LineString([p[:2] for p in roads['Triumph'][1:6]])
 cut=sh.union_all([cut,axis.buffer(width('Triumph')/2+1.49,cap_style='flat')])
 # Beyond the skew head the east shoulder would oversail the retaining face by 0.75 m.
 cut=sh.union_all([cut,sh.box(3.6,-21,6,-19.25)])
 extensions=extra+[sh.box(-53.84,-14.24,-49.81,1.421),sh.box(-45.08,-7.08,-43.86,1)]
 # Pave the corner between the east gate's south tower and the shoulder of the outbound apron.
 extensions.append(sh.box(55.2,-43.2,56.6,-42.2))
 for h in homes:
  if h['name'].startswith(('Tenement','Cloister','General store','Company','Jail','Herbalist','Bathhouse','Smithy','Weaver','Dyer')):
   x,y,z=h['centre'];a=h['yaw'];n,d=h['bays']
   center=point(x,y,a,0,-1.6*d-1.034)
   apron=rect(*center,n*3.2+.157,2.297,a)
   extensions.append(apron)
 # Carry the Toll Lane pavement to the gate tower and west return of the
 # factor's house. The yard beyond falls back to the surveyed lower setts.
 toll=lanes.Apron((-80.12,14.97,2.7192),(-68.12,14.97,2.7192),2.6,.265,1.97)
 edges=json.loads(Path('plans/road-edges.json').read_text())
 lanes.install(lib,put,roads,width,grade,cut,extensions,apron_z=2.6,aprons=[toll],bends=outbound,open_under=edges['open'],walled=edges['walled'])
 # The cheek wall first, then each outbound shoulder that stands above its sampled bank.
 works['retain']()
 # The terrace wall stops at its last pier, two paces short of where the climb meets the level street. The street's
 # edge stands on a wall of its own from there to the fork, where an earth bank ran down between the two pavements.
 head,rows,_=roadway.revet(HEAD,width('North Rise'),sample,least=.2)
 lib.update(head)
 for key,x,y,z in rows:put(key,x,y,z,0,'Road walls')
 lib['RiseWalk']=rise_walk;put('RiseWalk',0,0,0,0,'Road walls')
 walls={k:works['walls'][k] for k in (*outbound,'Castle Road')}
 # One record for every installation beyond a gate, with the two roads that begin inside the walls.
 routes={k:dict(stations=roads[k],width=width(k)) for k in outbound}
 # The south gate throat is 5.43 m between its jambs and the garden stair lands on the east margin of the far seat.
 routes['Causeway']=dict(stations=roads['Blackwood Way'][2::-1],width=width('Blackwood Way'),reach=1.8)
 routes['Castle Road']=dict(stations=roads['Castle Road'][4:],width=width('Castle Road'))
 Path('survey/outbound.json').write_text(json.dumps(dict(routes=routes,crossings=crossings,piers=piers,walls=walls),indent=1))
 for k in ['Land','Water']:put(k,0,0,0,0,'Landscape')
 from portcraft import install as portwork
 portwork(lib,put,scene or [])
 Path('survey/district.json').write_text(json.dumps(dict(homes=homes,roads=roads,pads=[(list(p.exterior.coords),z) for p,z in pads]),indent=1))
 import ground_fittings
 ground_fittings.register(lib)
 import promenade
 promenade.register(lib)
 promenade.west(at)
 # What the people of the castle and the Watch built in their yards. outdoors.py works out where each stands.
 import yardwares
 yardwares.register(lib)
 for made in ('outdoors-made','market-stalls'):
  for key,x,y,z,yaw,section in json.loads(Path(f'plans/{made}.json').read_text()):put(key,x,y,z,yaw,section)
 public_space.finalise(scene or (),rect,sample,roads,width)
 if scene is not None:
  import edging
  lib['RiseLedge']=lambda f,line=rising():rise_ledge(f,line);put('RiseLedge',0,0,0,0,'Road walls')
  edging.install(lib,put,[r for r in scene if r[0][:5] in ('LaneE','LaneW','YardE','YardW')],ends=[roads[k][0][:2] for k in ('Bath approach','Forge approach','Common entry')])
 if scene is not None:
  import drumwear,ivygrowth,lodgewares,potware
  lodgewares.install(lib,put,[r[1:5] for r in scene if r[0]=='Saxhleel'])
  potware.install(lib,put);drumwear.install(lib,put)
  ivygrowth.install(lib,put,scene)
  # The wall is walked all the way round, through every tower and over every gate.
  import towerwalk;towerwalk.install(lib,scene)
  lib.update({k:promenade.fitting(k) for k,*_ in scene if k.startswith('MarchJoint')})
 import roofing
 # The outside is exported with KIT_PROFILE=game (docs/cost.md). The rooms do not pass here: roomkit.light_cut asks the same of them.
 roofing.SLENDER=os.environ.get('KIT_PROFILE')=='game'
 lib.update({k:roofing.fitted(k) for k,*_ in scene if k.startswith('Soaker')} if scene is not None else roofing.variants)
 if roofing.SLENDER:
  from fabric import Fabric
  # Every piece at Skyrim's cost but the doors, which stay as they were taken in.
  Fabric.LEAN=staticmethod(lambda k:not any(w in k for w in ('Leaf','entry','Portal','Gate','Hatch','Casement','Cheek')))
  Fabric.AROUND=staticmethod(lambda key:key.endswith('entry'))
  Fabric.EASED=staticmethod(lambda key:key.startswith(('Ogive','Barred','Keep','Ruin','Delta','Ducal','UrnPier')))         # the castle's ruins: worn blocks
  if scene is not None:
   import coats;coats.install(lib,scene)
  import dressing;dressing.install(lib)
 print('Buildings',len(homes),flush=True)
