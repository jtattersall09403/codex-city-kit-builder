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

def build(lib,put):
 install(lib)
 import arena_blocks,backing,quaywork,streetcraft
 scene=getattr(put,'__globals__',{}).get('scene')
 put=streetcraft.install(lib,put)
 geometry()
 rng=random.Random(49);pads=[];lots=[];homes=[];layout=[]
 def repeat(k,p,q,z,span,group,turn=0,depth=1,ht=1):
  a=heading(p,q)
  n=max(1,round(math.dist(p,q)/span))
  for i in range(n):
   t=(i+.5)/n
   x=p[0]+(q[0]-p[0])*t;y=p[1]+(q[1]-p[1])*t
   scale=math.dist(p,q)/(n*span)
   put(k,x,y,z,a+turn,group,scale if not turn else depth,depth if not turn else scale,ht)
 def at(x,y,a,group,z=2.6):
  def add(k,u=0,v=0,w=0,b=0,sx=1,sy=1,sz=1):put(k,*point(x,y,a,u,v),z+w,a+b,group,sx,sy,sz)
  return add
 def reserve(poly,z=None):
  lots.append(poly)
  if z!=None:pads.append((poly,z))
 def platform(f):
  f.box('oldstone',0,0,-1.83,3.2,3.2,3.619,hit=True)
  f.box('flags',0,0,-.048,3.198,3.198,.091,.007)
 lib['Plinth']=platform
 lib['Apron']=lambda f:f.box('damp',0,0,-.086,3.2,3.2,.172,.016,True)
 import blocks,footway,cityblocks
 footway.register(lib)
 blocks.register(lib)
 runs=json.loads((Path(__file__).parents[1]/'plans/streets.json').read_text())
 joined=blocks.plots(runs)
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
     if side in adjacent or arena_blocks.party(name,side,i,lvl):k='Party'
     if wing and side==0 and not entry:k='ochresolid'
     if man and not wing and side==0 and not entry and 3<=i<=7:k='Paired'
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
      else:A('Apron',*point(U,V,b,0,-1.53),-.017,b)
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
 for i,o in enumerate(offsets):
  p,q=offsets[i-1][1],o[0];a=heading(p,q)
  p=point(*p,a,2.165,0);q=point(*q,a,-2.165,0)
  repeat('Curtain',p,q,2.6,6.4,'Curtain')
  for j in range(int(math.dist(p,q)/6)):
   u,v=point(*p,a,rng.uniform(0,math.dist(p,q)),-1.473)
   put('Creeper',u,v,12.174,a,'Curtain',rng.uniform(.41,1.12),1,rng.uniform(.4,1.71))
 # Governor's court and civic acropolis
 from civic import palace
 palace(lib,put,at,house,reserve,sh.box)
 house('Courthouse',21,8,-pi/2,8,3,2,'ashlar','ashlar',12.696,False,False)
 put('Pronaos',21,-6,11.3,0,'Courthouse')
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
 from terrace import place
 retaining=place(lib,put,at,roads)
 closed.extend(backing.place(lib,at,homes,retaining,roads,width,reserve))
 # Twyllbek plaza, public and ruined gardens
 for i in range(7):
  for j in range(4):
   put('Apron',10+i*3.2,-46-j*3.2,2.565,0,'Plaza')
 for i in range(4):put('Twyllbek' if i%2 else 'Shard',10+5.84*i,-55,2.59,0,'Plaza')
 for x in [8,28]:
  for y in [-46,-50]:put('Stele',x,y,2.6,0,'Plaza')
 reserve(sh.box(7,-57,31,-44),2.6)
 for row in range(9):
  for col in range(10):
   x=6+col*3.2;y=-87-row*3.2
   if row in (1,4,7) or col in (1,5,8):put('Apron',x,y,1.74,0,'Gardens')
   if col in (0,9) or row in (0,8):
    a=pi/2 if col in (0,9) else 0
    if (row,col) not in ((0,1),(8,5)):put('Rail',x,y,1.74,a,'Gardens')
    if (col+row)%3==1:put('Stele',x,y,1.74,0,'Gardens')
 # Garden courts. Preserve entry gap and trace the former sanctuary round an open court.
 G=at(20.681,-98.63,0,'Gardens',1.74)
 for j in [0,1,2,4,6]:
  a=j*tau/7+.21
  G('Twyllbek' if j in [0,2,4] else 'Shard',8.32*sin(a),-8.32*cos(a),0,a)
 for i,(x,y,a) in enumerate([(-11.422,7.5,-1.53),(-11.11,1.6,-1.53),(-10.844,-7.79,.03),(10.273,7.496,1.53)]):
  G('Shard',x,y,0,a,1,1,[.861,1,.879,1.039][i])
  G('Ivy',x+1.864*cos(a)+.5*sin(a),y+1.864*sin(a)-.5*cos(a),3.372,a,.683,1,.779)
 for a in np.arange(.13,tau,.7854):G('Stele',3.82*sin(a),-3.82*cos(a),0,a,.56,.56,.43+.22*cos(a))
 reserve(sh.box(4,-115,37,-85),1.81)
 # Bridge over the tidal cut
 lib['Viaduct']=viaduct
 repeat('Viaduct',(75.2,-44.4),(103,-42),2.601,6.4,'East Bridge',-pi/2)
 # The landing and its wing walls bridge the gap between the final pier and the LAND sampling grid.
 lib['Abutment']=lambda f:(f.box('splash',0,0,-1.462,4.93,3.262,2.883,hit=True),f.box('patina',0,0,-.071,4.915,3.26,.106,.009))
 for x,y,a in [(103.87,-41.619,-1.1624),(74.63,-44.463,-1.4823),(-1.48,-86.385,.076),(-3.2,-64.84,.076)]:put('Abutment',x,y,2.6,a,'Bridge seats')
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
 for j in range(5):put('Causeway',-3.02+j*.304,-67.598-3.99*j,2.6,.076,'Causeway')
 from boats import launch
 launch(lib,put,at)
 quaywork.install(lib,put,at,homes,scene)
 from domestic import dress
 dress(lib,homes,at)
 sample=field(pads,retaining)
 import public_space
 public_space.install(lib,put,sample,wall,triangulation,homes,roads,width,rect,closed)
 lib['Land']=lambda f:terrain(f,sample)
 lib['Water']=lambda f:f.face('glaze',[(-2500,-2500,0),(2500,-2500,0),(2500,2500,0),(-2500,2500,0)])
 import lanes
 cut=sh.union_all([sh.box(-10,-85.6,10,-65.6),sh.LineString([(75.2,-44.4),(103,-42)]).buffer(3.34,cap_style='flat')])
 cx,cy=register.place(104,34,'Giovesse')
 cut=sh.union_all([cut,sh.box(cx-17.894,cy-13.47-10.52,cx-3.925,cy-13.47)])
 for start,end in [roads['Giovesse'][-3:-1],roads['Triumph'][1:3],roads['Triumph'][4:6]]:
  cut=sh.union_all([cut,sh.LineString([start[:2],end[:2]]).buffer(3.616,cap_style='flat')])
 extensions=extra+[sh.box(-53.84,-14.24,-49.81,1.421),sh.box(-45.08,-7.08,-43.86,1)]
 for h in homes:
  if h['name'].startswith(('Tenement','Cloister','General store','Company','Jail','Herbalist','Bathhouse','Smithy','Weaver','Dyer')):
   x,y,z=h['centre'];a=h['yaw'];n,d=h['bays']
   center=point(x,y,a,0,-1.6*d-1.034)
   apron=rect(*center,n*3.2+.157,2.297,a)
   extensions.append(apron)
 lanes.install(lib,put,roads,width,grade,cut,extensions,apron_z=2.6)
 for k in ['Land','Water']:put(k,0,0,0,0,'Landscape')
 Path('survey/district.json').write_text(json.dumps(dict(homes=homes,roads=roads,pads=[(list(p.exterior.coords),z) for p,z in pads]),indent=1))
 print('Buildings',len(homes),flush=True)
