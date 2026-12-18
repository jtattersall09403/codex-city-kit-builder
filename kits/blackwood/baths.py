"""Two-storey Nibenese mud baths and inn. Metres. Bay zero on the boiler end.
Survey at survey/interiors.json, Bathhouse. Services in plans/interiors.json.
See docs/research/new-art/interiors-by-kind.md, inn sample. Furniture, doors,
pot, mud and interactive references are independent from the fixed masonry.
"""
from fabric import *
from functools import partial
from shopfloor import bay,deck,rail,hearth,bloom
from fittings import lantern
import settled_flags

def layout(p):
 n=p['bays'];left=-6.4;right=left+n*3.2
 def centre(i):return left+1.6+i*3.2
 assert n>=4 and len(p['rear'])==2 and all(len(r)==n and not set(r)-set('WS') for r in p['rear']) and p['rear'][0][:2]=='WS'
 assert 2<=p['entryBay']<n and 0<=p['galleryBay']<n and -2.6<p['split']<-2.37
 assert .441<p['basinDepth']<.665
 last=-2.64
 for a,b in p['pools']:
  assert a-last>.35 and 1.28<b-a<2.43 and b<2.28
  last=b
 return left,right,centre,right-3.91

def plaster_band(f,x,y,w,z,m):
 B=f.box
 B('patina',x,y,z,w,.069,.124,.008)
 if f.lod:return
 n=round(w/.18)
 for i in range(n):
  a=x+(i+.5-n/2)*w/n
  f.slab('ivory' if i%3 else m,[(a-.072,z),(a,z-.052),(a+.072,z),(a,z+.052)],y-.044,.031)
 for s in [-1,1]:B('bronze',x,y-.04,z+.076*s,w,.022,.022,.003)

def wet_room(f,p):
 B=f.box
 split=p['split'];a=-6.1;b=split;w=b-a;m=(a+b)/2
 # Independent lime-lined vault bears on the thick party wall and the portico.
 from lining import barrel
 crosswall=.257
 barrel(f,m,2.337,w/2,.653,.135,5.689,
        ('ivory' if i%5 else 'freestone' for i in range(20)),right_bed=crosswall*.5-.014)
 for y in [-2.558,0,2.558]:
  f.arch('patina',m,y,2.307,w/2-.167,.215,.205,17,.573,True)
  if not f.lod:
   f.arch('ivory',m,y-.093,2.307,w/2-.143,.039,.039,17,.592,False)
   f.arch('ivory',m,y+.093,2.307,w/2-.143,.039,.039,17,.592,False)
 # In the crosswall the roof thrust is carried over a dry central opening.
 with f.at(b,0,0,pi/2):
  f.arch('freestone',0,0,2.057,.986,.216,.453,15,.592)
  for s in [-1,1]:
   B('brick',s*1.927,0,1.61,1.816,crosswall,3.22,hit=True)
   for j in range(6):B('splash' if j<2 else 'ivory',s*1.1,0,.174+j*.339,.265,.398,.335,.012)
   for h in (.142,1.946,2.055):B('patina',s*1.103,0,h,.337,.478,.111,.01)
   for t in [-1,1]:
    B('damp',s*1.976,t*.128,.4,1.773,.062,.81,.01)
    with f.at(s*1.963,t*.167,.85,0 if t<0 else pi):plaster_band(f,0,0,1.735,0,'ochre')
  for i in range(12):
   def v(j):
    x=(j-6)*.17
    return x,2.061+.645*sqrt(1-(x/1.071)**2)
   lo,hi=v(i),v(i+1)
   f.slab('plaster',[lo,hi,(hi[0],3.238),(lo[0],3.238)],0,.25)
  f.hit(0,0,2.708,2.093,.252,1.134)
 # Ground-bearing troughs. The three steps are open at the aisle side.
 depth=p['basinDepth'];l=-5.716;r=-3.879
 def paving(x0,x1,y0,y1):
  x=(x0+x1)*.5;y=(y0+y1)*.5
  B('wash',x,y,-.151,x1-x0+.005,y1-y0+.003,.302,hit=True)
 last=-2.845
 paving(a-.047,l,-2.845,2.845)
 paving(r,b,-2.845,2.845)
 for i,(u,v) in enumerate(p['pools']):
  D=v-u;y=(v+u)*.5
  paving(l,r,last,u);last=v
  B('splash',(l+r)/2,y,-depth-.159,r-l+.064,D+.064,.318,hit=True)
  for j in range(2):
   z=-(j+1)*depth/3;x=r-(j+.5)*.317
   B('damp',x,y,z-.5*(depth+z+.123),.324,D+.034,depth+z+.123,hit=True)
   B('ivory',x-.148,y,z-.031,.039,D,.068,.006)
  for edge,t in [(u,-1),(v,1)]:
   B('damp',(l+r)/2,edge+t*.074,-depth/2,r-l+.094,.151,depth,hit=True)
   n=6
   for j in range(n):
    x=l+(r-l)*(j+.5)/n
    B('patina',x,edge+t*.076,.031,(r-l)/n-.004,.194,.101,.012)
    if not f.lod:B('ivory' if j%3 else settled_flags.single('damp'),x,edge+t*.083,.08,.121 if j%3 else .207,.026,.018,.004)
   B('glaze',(l+r)/2,edge-t*.002,-.143,r-l,.027,.057,.004)
  B('damp',l-.061,y,-.338,.137,D+.035,.764,hit=True)
  for j in range(7):B('patina',l-.079,u+(j+.5)*D/7,.025,.196,D/7-.008,.11,.012)
  # One shouldered hot inlet through a tiled splashback, with separate low overflow.
  with f.at(a,y,0,pi/2):
   B('splash',0,.028,.754,D+.013,.105,1.523,.012)
   B('patina',0,-.077,.201,D+.066,.207,.258,.023)
   B('glaze',0,-.058,1.021,1.014,.076,1.117,.011)
   f.arch('ivory',0,-.08,1.357,.501,.135,.129,13,.487)
   for s in [-1,1]:
    B('ivory',s*.559,-.084,.824,.121,.147,1.107,.009)
    B('patina',s*.559,-.102,1.31,.184,.192,.083,.008)
    B('patina',s*.559,-.096,.413,.179,.182,.121,.009)
   B('ivory',0,-.101,.711,.531,.176,.589,.026)
   with f.at(0,-.159,.788,axes=np.array([[1,0,0],[0,0,-1],[0,1,0]])):
    f.turn('bronze',0,0,[(0,.197),(.045,.206),(.098,.158),(.113,.103),(.153,.099),(.166,.063),(.532,.051),(.552,.072),(.599,.069)],12)
   f.beam('shadow',(0,-.748,.788),(0,-.766,.788),.094,rounds=10)
   for j in range(-3,4):
    f.beam('bronze',(j*.035,-.12,1.014),(j*.061,-.118,1.323+.245*cos(j*pi/7)),.037,rounds=5)
   for z in (.184,.247):
    B('iron',0,-.188,z,.312,.046,.038,.006)
   f.socket('hot-inlet',0,-.751,.738)
  f.socket('mud-bed',l+.61,y,-depth+.012)
  # Bronze slot drain along the aisle with a stone fall lip on either side.
  B('shadow',r+.334,y,.002,.112,D,.018)
  if not f.lod:
   for z in np.arange(u+.026,v,.083):
    B('bronze',r+.333,z,.016,.14,.026,.022,.003)
  for s in [-1,1]:B('ivory',r+.333+s*.089,y,.013,.044,D,.038,.005)
  f.socket('drain',r+.333,y,.014)
 paving(l,r,last,2.845)
 # Boiler access and smoke shaft, separated from the high steam vents.
 with f.at(a,0,0,pi/2):
  B('brick',0,-.043,1.662,.594,.353,3.365,.014,True)
  for z in [.156,.602,1.51,2.075]:B('patina',0,-.137,z,.693,.301,.114,.009)
  B('shadow',0,-.231,.93,.441,.077,.594,.013)
  f.arch('bronze',0,-.243,1.252,.214,.064,.083,9,.129)
  for j in range(-2,3):B('iron',j*.077,-.282,.953,.038,.067,.648,.006)
  for z in [.327,.481]:
   f.beam('bronze',(-2.239,-.131,z),(2.239,-.131,z),.063,rounds=9)
   for y in (-2.18,-.729,.729,2.18):
    f.beam('iron',(y-.051,-.131,z),(y+.051,-.131,z),.089,rounds=8)
    B('iron',y,-.092,z,.066,.177,.098,.008)
  for s in [-1,1]:
   B('shadow',s*1.307,-.021,2.113,.603,.093,.246,.008)
   for j in [-1,0,1]:B('bronze',s*1.307,-.088,2.104+.066*j,.631,.071,.028,.005)
   f.socket('steam',s*1.307,-.117,2.129)
 f.socket('boiler',a+.211,0,.93)

def folded(f):
 # Compact turning flight. Bearing wall behind the upper flight.
 B=f.box
 for s in [-1,1]:
  for i in range(9):
   x=(i+.5)*.251;z=.17*(i+1) if s<0 else 3.4-.17*(i+1)
   B('oak',x,s*.677,z-.044,.274,1.344,.088,.009)
   B('cedar',x+s*.11,s*.677,z-.122,.049,1.344,.154,.005)
   f.hit(x,s*.677,z-.116,.254,1.341,.232)
   for t in [-1,1]:
    if not f.lod:f.turn('iron',x,s*.677+t*.55,[(z-.015,.017),(z+.003,.013)],7)
  z0,z1=(.17,1.7) if s<0 else (3.4,1.87)
  B('oak',2.25 if s<0 else .018,s*.677,1.611 if s<0 else 3.313,.052,1.349,.177,.006)
  for t in [0,1]:f.beam('oak',(-.046,t*s*1.336,z0-.172),(2.278,t*s*1.336,z1-.172),.26,.106,.011)
  rail(f,0,z0,2.259,z1,s*1.348)
  for j in (2.331,3.536):B('oak',j,s*1.252,.829,.146,.138,1.671,.01,True)
  B('oak',1.816,s*1.343,3.185,3.657,.151,.213,.008)
  rail(f,0,3.4,3.563,3.4,s*1.348,start=s<0)
 B('oak',1.14,0,1.681,2.28,.114,3.362,.009,True)
 for z in (.131,1.574,3.26):
  B('cedar',1.14,0,z,2.298,.156,.147,.007)
 for x in (.067,1.14,2.212):B('oak',x,0,1.718,.114,.144,3.421,.01)
 deck(f,2.259,3.657,-1.348,1.348,1.7)
 with f.at(0,-1.348,0,pi/2):rail(f,0,3.4,1.339,3.4,0,start=False)
 with f.at(3.563,-1.348,0,pi/2):rail(f,0,3.4,2.696,3.4,0,start=False,end=False)

def screen(f,x):
 B=f.box
 with f.at(x,.353,3.4):
  for s in [-1,1]:
   u=s*1.179
   B('plaster',u,0,1.483,.854,.14,2.966,hit=True)
   for d in [.796,1.534]:B('oak',s*d,0,1.532,.117,.182,3.07,.008)
   for z in [.126,.814,2.312,2.956]:B('oak',u,0,z,.76,.184,.128,.009)
   f.beam('cedar',(s*.815,-.03,.857),(s*1.515,-.03,2.223),.11,.161,.008)
   B('redcedar',u,-.101,.464,.607,.072,.481,.009)
   for i in range(3):bloom(f,u+(i-1)*.182,-.143,.272,.151,.354,'bronze')
  B('oak',0,0,2.31,1.716,.211,.208,.012,True)
  B('plaster',0,0,2.765,1.58,.143,.72,hit=True)
  B('cedar',0,-.008,2.441,1.962,.244,.071,.012)
  f.socket('room-leaf',0,0,0)
  for z in (.252,1.813):B('iron',.713,-.087,z,.085,.065,.125,.007)

def dry(f,p):
 B=f.box
 left,right,c,step=layout(p)
 x=p['split']
 if f.lod:B('flags',(right+x)/2,0,-.128,right-x+.023,5.732,.256,hit=True)
 else:
  with f.at((right+x)/2,0):
   settled_flags.floor(f,right-x+.023,5.732,.256,stone='freestone',seed='dry',camber=lambda u,v:.005)
 B('oldstone',(left+x)/2,0,-.866,x-left+.014,5.706,.247)
 with f.at(step,1.284,0):folded(f)
 # Ground vault shell, sealed masonry floor above with a separate dry walking surface.
 B('brick',(left+x)/2,0,3.224,x-left+.116,5.722,.28)
 B('flags',(left+x)/2,0,3.365,x-left+.021,5.743,.071,hit=True)
 deck(f,x,step,-2.862,2.869,3.4)
 deck(f,step,right-.137,-2.862,-.043,3.4)
 deck(f,step,right-.137,2.609,2.872,3.4)
 deck(f,left+.178,right-.178,-2.881,2.872,6.8)
 for j in range(2):
  z=j*3.4
  for i in range(p['bays']):
   for s in [-1,1]:
    kind=('D' if i==p['entryBay' if not j else 'galleryBay'] else 'W') if s<0 else p['rear'][j][i]
    with f.at(c(i),s*3.2,z,0 if s<0 else pi):
     n=len(f.sockets)
     bay(f,kind,'plaster' if j else 'ivory' if not i else 'brick')
     if kind=='D':
      if j:f.sockets[n][0]='gallery'
      # The stop closes the clearance around the independent leaf.
      B('shadow',0,.001,1.162,1.574,.025,2.367)
     elif kind=='W':
      B('shadow',0,.118,1.763,1.256,.031,1.517)
  for a in [left+.143,right-.143]:
   B('oldstone' if not j else 'plaster',a,0,z+1.697,.328,5.783,3.415,hit=True)
   if j:
    for y in [-2.527,0,2.527]:
     B('oak',a+.157*(1 if a<0 else -1),y,4.914,.185,.186,3.07,.015)
 # Continuous loading beams across the dry span, with a framed stair throat.
 for a in [step-.074,x+.062]:
  B('oak',a,0,3.124,.158,5.671,.319,.009)
 for y in [-1.36,1.338]:
  B('oak',(x+step)/2,y,3.013,step-x+.055,.191,.192,.013)
  B('oak',(left+right)/2,y,6.389,right-left-.391,.227,.291,.013)
 # Private bays, host and guest doors left open pending separate gameplay leaves.
 for i in [0,1]:screen(f,c(i))
 for u in [-3.2,0]:
  B('plaster',u,1.631,4.931,.158,2.509,3.081,hit=True)
  for z in [3.528,4.219,6.333]:B('oak',u,1.631,z,.196,2.484,.127,.007)
  for y in [.438,2.748]:B('oak',u,y,4.974,.173,.167,3.159,.009)
 # Firebox faces the room. Smoke and steam risers are deliberately distinct.
 with f.at(-1.34,2.436,0):hearth(f);hearth_cheeks(f)
 # Fixed serving hatch built between load piers. No till or stock.
 B('brick',.43,1.274,.428,1.478,.476,.862,.011,True)
 B('basalt',.43,1.274,.108,1.562,.567,.21,.014)
 for z in [.257,.86]:B('freestone',.43,1.25,z,1.635,.595,.124,.011)
 B('oak',.43,1.237,.971,1.636,.621,.114,.014,True)
 plaster_band(f,.43,1.058,1.51,.586,'ochre')
 for a in [-.32,1.096]:
  B('oak',a,1.239,1.49,.133,.179,2.989,.012,True)
  for z in [1.121,2.626]:B('bronze',a,1.239,z,.168,.198,.074,.005)
  f.beam('cedar',(a,1.244,2.483),(.43,1.244,2.968),.118,.139,.007)
 # Changing alcoves. Slab and packing only, no seat or storage object.
 for a in [-1.948,-1.338,-.728]:
  with f.at(a,-2.589,0,pi):
   B('oak',0,.056,.597,.619,.164,1.196,.006)
   B('redcedar',0,-.045,.726,.531,.061,.798,.005)
   for s in [-1,1]:B('oak',s*.291,-.063,.729,.053,.078,.863,.006)
   B('cedar',0,-.077,1.137,.644,.182,.092,.013)
   for s in [-1,1]:
    f.beam('bronze',(s*.121,-.091,1.013),(s*.121,-.206,1.086),.036,rounds=8)
 for y in (-2.541,-.392):
  for z in (.138,.914,2.942):B('oak',right-.344,y,z,.167,.188,.151,.009)
 B('oak',right-.345,-1.472,1.622,.144,2.478,.181,.008)
 # Ventilated built-in linen drying rails between supported posts over the warm landing.
 for y in (-2.538,-.424):
  for a in (right-1.352,right-.408):B('cedar',a,y,4.859,.121,.117,2.933,.011)
  B('oak',right-.882,y,5.481,1.123,.168,.155,.009)
 for i in range(4):
  a=right-1.276+i*.273
  f.beam('bronze',(a,-2.574,5.547),(a,-.38,5.547),.044,rounds=7)
 for u,v,h in lamp_sites(p):
  with f.at(u,v,h):
   lantern(f)
   f.beam('iron',(0,0,.581),(0,0,.958),.038,rounds=7)
   B('iron',0,0,.904,.191,.186,.077,.009)

def lamp_sites(p):return [(.346,-.511,2.389),(-3.616,-.764,5.672),(1.277,-1.339,5.622)]

def shell(f,p):
 dry(f,p);wet_room(f,p);enrich(f,p);tesserae(f,p)
 info=describe(p)
 f.socket('arrival',*info['arrival'])
 for v in info['reserves']:f.socket(v['role'],*v['position'])

def describe(p):
 left,right,c,step=layout(p);entry=c(p['entryBay']);gallery=c(p['galleryBay'])
 L=[]
 def add(pos,color,power,size,**kw):L.append(dict(position=pos,color=color,watts=power,size=size,**kw))
 for pos in lamp_sites(p):add([*pos[:2],pos[2]-.251],[1,.532,.227],79,.262)
 add([-1.312,1.818,.48],[1,.321,.072],55,.187)
 # Broad reflected light from the lime doorway reveal onto the side of the hood.
 add([-2.139,.708,2.376],[1,.784,.564],14,.765,sizeY=.724,direction=[.41,1,.203])
 for j in range(2):
  for i in range(p['bays']):
   for s in [-1,1]:
    if s>0 and p['rear'][j][i]=='S' or s<0 and i==p['entryBay'] and not j:continue
    add([c(i),2.612*s,j*3.4+1.765],[.64,.862,1] if s>0 else [1,.809,.579],82 if i else 111,1.03,sizeY=1.352,direction=[.106,-s,-.297])
 add([-4.257,.13,2.518],[.811,.891,1],25,.611)
 reserves=[]
 def place(name,x,y,z,w,d,h,angle=0):
  reserves.append(dict(role=name,position=[x,y,z,angle],extent=[w,d,h]))
 place('till',.42,1.296,1.034,.651,.362,.461)
 place('guest-bed',-2.574,1.589,3.411,2.068,.916,1.142,pi/2)
 place('host-bed',-4.837,2.017,3.411,2.075,1.033,1.092)
 place('changing-bench',-1.407,-2.078,.014,1.637,.484,.835)
 place('clothing-container',-.064,-2.218,.012,.611,.531,.894)
 place('linen-storage',right-.796,-1.417,3.417,.723,1.286,1.649)
 place('cooking-pot',-1.342,1.795,.141,.654,.489,.724)
 place('dining-table',right-1.782,-1.374,.012,1.47,.662,.82)
 for j in [-1,1]:place('chair',right-1.782+.994*j,-1.374,.012,.467,.522,1.214)
 checks=dict(innkeeper=[.423,2.093,0],customer=[.443,.342,0],cook=[-1.344,.871,0],bather=[-1.639,-1.234,0],attendant=[-.396,-1.279,0],pool=[-3.176,1.244,0],rinse=[-3.176,-1.258,0],boiler=[-4.824,0,0],stair=[step-.608,.603,0],turn=[step+2.936,1.282,1.7],landing=[step-.686,1.948,3.4],guest=[-1.614,.951,3.4],host=[-4.819,.951,3.4],gallery=[gallery,-1.963,3.4],linen=[right-2.051,-1.419,3.4],dining=[right-3.512,-1.261,0])
 for k in ['innkeeper','customer','cook','bather','attendant','guest','host','linen']:
  a,b,h=checks[k];place(k+'-access',a,b,h+.015,.921,.921,1.859)
 return dict(exterior='Bathhouse',shell=p['shell'],door='Leaf',transform=[entry,-3.097,0,pi],arrival=[entry,-1.965,.041,0],parts=[['Casement',gallery,-3.097,3.4,pi]],checks=checks,reserves=reserves,exposure=.242,lights=L,views=dict(
  BathPools=[[-3.678,-2.462,1.47],[-4.626,1.251,1.119],16],
  BathReturn=[[-3.261,2.228,1.456],[-5.023,-1.139,1.105],17],
  Fountain=[[-3.231,-.13,1.368],[-5.825,1.243,.876],24],
  Service=[[entry,-2.468,1.617],[-.353,1.493,1.258],19],
  Turn=[[.068,-1.972,1.572],[step+.826,.972,1.762],19],
  Gallery=[[step-.608,-1.899,4.981],[-4.287,-.389,4.798],19],
  Guest=[[-1.643,-.812,4.879],[-1.543,2.228,4.637],22]))
def rooms():return {k:describe(p) for k,p in site_plan('baths.json').items()}
def register(lib):
 for p in site_plan('baths.json').values():lib[p['shell']]=partial(shell,p=p)

def enrich(f,p):
 B=f.box;b=p['split'];a=-6.1;w=b-a;m=(a+b)/2
 # Structurally distinct wet lining with lapped return at each side of the pool.
 for s in [-1,1]:
  B('damp',m,s*2.74,.402,w-.02,.138,.817,.014)
  with f.at(m,s*2.662,.814,pi if s<0 else 0):
   plaster_band(f,0,0,w-.027,0,'clay')
  for u in [-1,1]:
   with f.at(m+u*(w*.5-.194),s*2.528,0):
    B('freestone',0,0,.145,.382,.401,.304,.016)
    B('ivory',0,0,1.264,.269,.268,2.171,.014)
    for z,d,h in [(.323,.354,.123),(.401,.309,.052),(2.118,.315,.104),(2.239,.369,.131),(2.334,.396,.063)]:
     B('patina',0,0,z,d,d,h,.009)
    B('fired',0,-s*.133,1.255,.171,.041,1.557,.009)
    if not f.lod:
     with f.at(0,-s*.14,.532,pi if s<0 else 0):
      for j in range(6):bloom(f,0,-.026,.226*j,.139,.205,'ivory')
  for x in [a+.034,b-.13]:
   B('patina',x,1.346*s,2.275,.206,2.33,.127,.009)
   B('ivory',x,1.346*s,2.362,.235,2.332,.061,.008)
  with f.at(a+.018,s*1.37,0,pi/2):
   B('ivory',0,.007,1.624,2.224,.113,1.209,.009)
   B('patina',0,-.006,.544,2.221,.134,1.004,.006)
   plaster_band(f,0,-.056,2.241,1.068,'ochre')
 for u,v in p['pools']:
  y=(u+v)*.5
  with f.at(a,y,0,pi/2):
   f.slab('patina',[(.473*cos(t),1.354+.484*sin(t)) for t in np.linspace(0,pi,13)],-.103,.053)
   f.arch('bronze',0,-.15,1.35,.475,.043,.073,15,.479,False)
   for s in [-1,1]:B('bronze',s*.481,-.141,.911,.047,.072,.901,.005)
   B('bronze',0,-.144,.48,1.004,.075,.055,.005)
   if not f.lod:
    for j in range(-3,4):
     def edge(t,d):
      xx=j*.13*(1-(1-t)**1.8)+.053*d*sin(t*pi)
      z=.883+t*(.866-.031*j*j)
      return xx,-.2-.051*(1-abs(d))*sin(t*pi),z
     for k in range(5):
      l=k*.196+.006;r=l+.196
      for d in (-1,0):f.face('bronze',[edge(l,d),edge(l,d+1),edge(r,d+1),edge(r,d)])
    for s in [-1,1]:
     for h in np.linspace(.531,1.355,7):
      f.beam('bronze',(s*.486,-.169,h),(s*.486,-.195,h),.036,rounds=7)
   f.beam('bronze',(0,-.716,.783),(0,-.814,.676),.111,rounds=10)
   f.beam('shadow',(0,-.799,.691),(0,-.822,.669),.075,rounds=10)
 for y in (-2.538,0,2.538):
  f.arch('glaze',m,y,2.305,w/2-.168,.044,.228,17,.558,False)
 # Inlaid quatrefoils set along the clear edge of the drain in the dry footing.
 x=(b-3.606)/2
 B('ivory',x,0,.009,.545,5.076,.022)
 for s in [-1,1]:
  B('fired',x+s*.279,0,.011,.043,5.076,.024)
  B('patina',x+s*.317,0,.013,.033,5.076,.026)
 if f.lod:return
 for j in range(-5,6):
  y=j*.454
  with f.at(x,y,.027):
   for i in range(4):
    with f.at(a=i*pi/2):
     f.face('patina' if i%2 else 'umber',[(0,.021,0),(.085,.126,0),(0,.211,0),(-.085,.126,0)])
     f.face('ochre',[(0,.047,.004),(.051,.127,.004),(0,.163,.004),(-.051,.127,.004)])
   f.turn('bronze',0,0,[(-.014,.046),(.003,.033)],8)

def tesserae(f,p):
 if f.lod:return
 B=f.box;a=-6.1;b=p['split'];m=(a+b)/2;x=(b-3.606)/2
 rng=random.Random(1935)
 # Slightly individual joints on the two tiled waterproof dados.
 for s in [-1,1]:
  for i in range(13):
   for j in range(3):
    B(settled_flags.single('damp') if (i+3*j)%4 else 'patina',m+(i-6)*.229,s*2.668,.149+j*.232,.224,.053,.225,.004)
  for i in range(9):
   for j in range(4):
    B('patina' if (i-j)%5 else settled_flags.single('damp'),a+.088,s*(.5+i*.23),.154+j*.244,.069,.226,.239,.004)
  for j in range(37):
   y=(j-18)*.135
   for k in (0,1):
    with f.at(x+(.192+.12*k)*s,y,.027):
     d=.023 if k else .033
     f.face('ochre' if (j+k)%3 else 'patina',[(-d,0,0),(0,-.047,0),(d,0,0),(0,.047,0)])
 for i in range(11):
  with f.at(x,(i-5)*.454,.028):
   for u in range(4):
    with f.at(a=u*pi/2):
     for t in [-1,1]:
      r=.109+rng.uniform(-.005,.006)
      B('umber',r*t,.13,0,.017,.051,.015,.002)
      B('patina',r*t,.175,0,.021,.027,.015,.002)
      f.face('clay',[(.087*t,.04,0),(.124*t,.091,0),(.079*t,.066,0)][::t])

def hearth_cheeks(f):
 # Ashlar spandrels sit behind the outer half of the voussoirs.
 # A stone seam follows each changing arris of the corbelled hood.
 B=f.box
 for s in (-1,1):
  for i in range(4):
   def point(j):
    x=.349+.119*j
    return (s*x,1.098+.474*sqrt(max(0,1-(x/.701)**2)))
   a,b=point(i),point(i+1)
   f.slab('freestone',[a,b,(b[0],1.621),(a[0],1.621)][::s],-.451,.466)
  p=(s*.805,-.748,1.786);q=(s*.496+.371,-.515,2.663)
  f.beam('freestone',p,q,.103,.101,.011)
  if not f.lod:
   for t in (.227,.509,.797):
    x,y,z=np.array(p)*(1-t)+np.array(q)*t
    f.beam('bronze',(x,y,z),(x,y-.075,z),.042,rounds=7)
 # Flue coursing terminates above the concealed flue collar, under the decking.
 for j in range(2):
  B('oldstone',.421,.09,2.799+j*.159,.767,.642,.153,.011)
