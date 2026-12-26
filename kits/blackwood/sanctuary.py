"""Gideon. Dorcia Martius manor and the enclosed ends of the side ranges.
Local metres, ground level at the sill. Each occupied cell has one real Leaf.
The open approach, the covered walks and their arcade columns stay outside.
"""
import settled_flags
from functools import partial
from math import pi,tau,sin,cos,radians,ceil
import numpy as np
from fabric import site_plan
from shopfloor import bay,deck,stair,hearth
from tribunal import arcade,pier
from fittings import lantern
PLAN=site_plan('sanctuary.json')['rooms']
PITCH=3.2
Z=3.4

def flower(f,x,y,z,w,h,m='bronze'):
 # Broad folded lily. The keel is proud of the edges and catches side light.
 def petal(x0,z0,x1,z1,dx,dz,width):
  def pt(t,i):
   X=x0*(1-t)+x1*t+dx*sin(t*pi)
   Z=z0*(1-t)+z1*t+dz*sin(t*pi)
   sx=x1-x0+pi*dx*cos(t*pi);sz=z1-z0+pi*dz*cos(t*pi)
   r=(sx*sx+sz*sz)**.5
   k=i*width*(.046+sin(t*pi)**.84)/r
   return (x+w*(X+sz*k),y-min(.048,w*.087)*sin(pi*t)*(1.19-abs(i)),z+h*(Z-sx*k))
  n=3 if f.lod else 8
  for j in range(n):
   for i in (-1,0):f.face(m,[pt(j/n,i),pt(j/n,i+1),pt((j+1)/n,i+1),pt((j+1)/n,i)])
 petal(0,.323,0,1,0,0,.084)
 for s in (-1,1):
  petal(0,.419,.328*s,.687,-.048*s,.134,.071)
  petal(.025*s,.071,.476*s,.417,-.026*s,.043,.042)
  petal(.194*s,.283,.301*s,.51,.042*s,-.005,.049)
 f.beam(m,(x,y,z),(x,y,z+.631*h),min(w*.071,.066),rounds=7)
 f.box(m,x,y,z+.432*h,w*.235,.044,.044*h,.008)
def standard(f,w,h,notch):
 # Two independently bowed halves keep a real swallowtail silhouette.
 B=f.box
 f.beam('bronze',(-w*.634,0,0),(w*.634,0,0),.041,rounds=8)
 for s in (-1,1):
  f.beam('iron',(s*w*.531,.172,.022),(s*w*.531,-.046,.012),.053,rounds=7)
  f.beam('bronze',(s*w*.612,0,0),(s*w*.679,0,0),.083,rounds=8)
  B('madder',s*w*.334,0,-.047,.084,.061,.147,.006)
 n=6 if f.lod else 16
 def pt(t,v):
  d=1-notch*(1-abs(2*t-1))
  return (w*(t-.5),-.014-.028*(cos(t*tau*3+.14*v)+1)*(.51+.46*v),-h*(.046+d*v*.954))
 for j in range(n):
  a,b=j/n,(j+1)/n
  q=[pt(a,1),pt(b,1),pt(b,0),pt(a,0)]
  f.sheet('madder',q)
  for t in (.022,.965):f.beam('bronze',pt(a,t),pt(b,t),.021)
 for s in (.028,.972):f.beam('bronze',pt(s,.027),pt(s,.983),.014)
 flower(f,0,-.084,-.696*h,w*.834,h*.544)
def lamp(f):
 f.box('iron',0,.025,.172,.096,.092,.471,.012)
 f.beam('bronze',(0,.016,.364),(0,-.315,.364),.047,rounds=7)
 f.beam('iron',(0,-.014,.183),(0,-.194,.356),.027)
 with f.at(0,-.288,-.049):lantern(f,True)
def wall(f,k,level):
 B=f.box
 # Inner reveals and the skin overlap the separate moving leaf. An outer
 # stop across the leaf backs the hinge clearances, never the room face.
 bay(f,'D' if k=='D' else 'S' if k=='S' else 'W','plaster' if level else 'ochre')
 B('oak',0,.219,3.39,3.216,.399,.094,.009)
 B('oak',0,.193,.009,3.226,.364,.051)
 for x in (-1.585,1.585):B('oak',x,.204,1.692,.101,.359,3.405)
 if k=='D':
  B('shadow',0,-.035,1.148,1.619,.076,2.401)
  B('oak',0,.316,2.297,1.971,.273,.108,.011)
  for s in (-1,1):B('oak',s*.777,.29,1.146,.111,.265,2.33,.012)
 if k in ('L','G'):
  if k=='G':
   B('shadow',0,.327,1.734,1.166,.037,1.43)
   for i in range(-2,3):
    x=i*.219
    f.beam('bronze',(x,.381,1.013),(x,.381,2.462),.029,rounds=6)
    if i%2==0:
     with f.at(0,0,0,pi):flower(f,-x,-.406,1.281,.35,.748)
    if abs(i)<2:
     with f.at(a=pi):f.arch('bronze',-x-.105,-.393,2.136,.097,.023,.026,7,.214,False)
  else:
   # Set in the reveal, a hand before the casement: every end is let into jamb, sill or head.
   rise=1/.702
   for j in range(-3,4):
    for s in (-1,1):
     o=j*.302
     u=sorted(o+s*(z-1.739)/rise for z in (1.02,2.42))
     a,b=max(-.565,u[0]),min(.565,u[1])
     if b-a>.021:f.beam('iron',*((x,.158,1.739+s*(x-o)*rise) for x in (a,b)),.013)
def envelope(f,h):
 nx,ny=h['size'];W=nx*1.6;D=ny*1.6;n=len(h['walls']);B=f.box
 for j,walls in enumerate(h['walls']):
  for i,(parts,u,v) in enumerate(zip(walls,[0,W,0,-W],[-D,0,D,0])):
   if len(parts)!=(ny if i%2 else nx):raise ValueError(h['shell'],'incorrect bay count')
   with f.at(u,v,j*Z,i*pi/2):
    for p,k in enumerate(parts):
     with f.at(PITCH*(p+.5-len(parts)/2)):wall(f,k,j)
 # Flag pavement with staggered headers over continuous bedding.
 B('basalt',0,0,-.109,2*W+.051,2*D+.051,.18,hit=True)
 f.hit(0,0,-.047,2*W,2*D,.095)
 for i in range(ny*4):
  count=nx*4+(i%2)
  for j in range(count):
   x=(j+.5-count/2)*2*W/count
   y=(i+.5-ny*2)*.8
   tile='flags' if (i+5*j)%9 else 'patina'
   if f.lod:B(tile,x,y,-.021,2*W/count-.007,.795,.045,.005)
   else:settled_flags.fitted(f,tile,(i,j),x,y,-.021,2*W/count-.007,.795,.045,.005)
 H=n*Z
 joists=[(j+.5-nx*3)*2*W/(nx*6) for j in range(nx*6)]
 B('oak',0,0,H-.063,2*W+.041,2*D+.041,.159,lining=joists[2::5])
 for x in joists:
  B('oak',x,0,H-.167,.114,2*D-.478,.176,.008)
 for j in range(ny+1):
  y=(j-ny/2)*PITCH
  B('oak',0,y,H-.239,2*W-.284,.226,.298,.016)
  for s in (-1,1):
   f.beam('oak',(s*(W-.421),y,H-1.106),(s*(W-1.16),y,H-.238),.146,.163,.013)
def mosaic(f,r):
 # Axial leaf-and-wave rosette. Each pointed petal has a separately
 # following border rather than a circular decal over stock paving.
 n=16 if not f.lod else 8
 f.turn('basalt',0,0,[(-.035,r+.11),(.013,r+.11)],64)
 for j in range(8):
  with f.at(a=j*pi/4):
   for k in range(n):
    a=(k+.004)/n;b=(k+.996)/n
    def pt(t,u):
     # Angular width bounds every petal inside its own eighth of a turn.
     # Straight width would overlap its neighbours near the centre.
     a=.352*u*sin(pi*t)**.782;q=r*(.091+.893*t)
     return (q*sin(a),q*cos(a),.024)
    m='ivory' if j%2 else 'brick'
    f.face(m,[pt(a,-1),pt(a,1),pt(b,1),pt(b,-1)])
    for s in (-1,1):
     p=[pt(a,s),pt(a,1.043*s),pt(b,1.043*s),pt(b,s)][::s]
     f.face('patina',p)
    lo=a*pi/4;hi=b*pi/4
    f.face('ivory',[(d*cos(t),d*sin(t),.018) for d,t in ((r+.019,lo),(r+.067,lo),(r+.067,hi),(r+.019,hi))])
 f.turn('bronze',0,0,[(.009,r*.111),(.026,r*.106)],16)
 f.turn('basalt',0,0,[(.017,r*.092),(.032,r*.088)],16)
def choir_rail(f,w):
 B=f.box;n=round(w/.344);p=w/n
 B('oak',0,0,.096,w+.034,.168,.184,.012)
 B('oak',0,0,.997,w+.028,.164,.113,.014)
 f.hit(0,0,.526,w,.144,1.055)
 for j in range(n+1):
  x=-w*.5+p*j
  if j in (0,n):
   B('oak',x,0,.563,.15,.149,1.145,.011)
   B('bronze',x,0,1.098,.18,.177,.062,.009)
  else:
   B('oak',x,0,.573,.054,.076,.872,.006)
   f.turn('cedar',x,0,[(.142,.049),(.24,.052),(.305,.04),(.708,.039),(.741,.061),(.783,.043)],7)
   if j%3==1:
    flower(f,x,-.048,.396,.274,.435)
  if j<n:f.arch('oak',x+p/2,0,.717,p*.5-.025,.043,.079,7,.203,False)
def vine(f,w,z,y):
 if f.lod:return
 n=round(w/.238)
 for j in range(n):
  x=w*((j+.5)/n-.5)
  with f.at(x,y,z):
   for u in (-1,1):
    a=(u*.099,0,.013);b=(u*.054,-.013,.077)
    f.beam('patina',a,b,.021);f.beam('patina',b,(0,0,.016),.019)
def shrine(f):
 B=f.box
 # The former transverse partition has a single widened opening. Masonry
 # cheeks and a short elliptical barrel return the load to the old piers.
 for s in (-1,1):
  B('ochre',2.36*s,2.011,1.547,1.696,.432,3.121,.012,True)
  B('patina',s*2.349,1.79,.154,1.647,.129,.313,.013)
  for x in (1.503,3.079):
   with f.at(s*x,1.791):
    B('freestone',0,0,1.544,.168,.23,3.088,.013,True)
    for z in (.159,.287,1.977,2.871,3.024):B('ivory',0,0,z,.247,.326,.072,.008)
  with f.at(2.389*s,1.633,3.136):standard(f,.833,2.22,.302)
  with f.at(1.724*s,1.753,1.825):lamp(f)
  B('ochre',1.546*s,2.651,1.003,.191,1.754,2.093,.015,True)
 B('ochre',0,3.451,1.523,3.15,.21,3.127,.013,True)
 B('umber',0,3.336,1.472,2.88,.037,2.786)
 # Fill the spandrel precisely around the existing elliptical soffit.
 for i in range(20):
  a=pi*i/20;b=pi*(i+1)/20
  def edge(t):return (1.551*cos(t),1.983+.985*sin(t))
  l,v=edge(b);r,z=edge(a)
  f.slab('ochre',[(l,v),(r,z),(r,3.183),(l,3.183)],2.686,1.699)
 for i in (-1,1):
  with f.at(i*1.321,1.814,2.716):flower(f,0,0,0,.368,.256,'ivory')
 B('oldstone',0,4.012,1.562,2.921,1.081,3.119,.017,True)
 B('patina',0,3.332,.263,2.996,.21,.317,.011)
 f.arch('umber',0,2.621,1.983,1.425,.242,1.706,21,.913)
 f.arch('ivory',0,1.742,1.983,1.408,.14,.218,21,.907)
 f.arch('bronze',0,1.632,1.983,1.439,.025,.034,23,.935,False)
 B('ivory',0,1.891,3.046,6.33,.26,.146,.01)
 vine(f,6.044,2.979,1.746)
 flower(f,0,3.309,.792,1.623,1.707)
 # Twin curved risers on a deep level landing for a separate shrine.
 for z,r in ((.108,1.846),(.219,1.692)):
  pts=[(r*cos(t),1.912+.524*r*sin(t)) for t in np.linspace(pi,2*pi,23)]+[(r,3.367),(-r,3.367)]
  f.loft('freestone',[[(x,y,z-.126) for x,y in pts],[(x,y,z) for x,y in pts]])
  for j in range(22):f.beam('patina',(*pts[j],z-.022),(*pts[j+1],z-.022),.046,rounds=6)
 f.hit(0,2.273,.103,3.298,2.344,.211)
def piers(f):
 for s in (-1,1):
  for j in (-1,0,1):
   with f.at(s*3.2,j*3.2,0,s*pi/2):
    arcade(f)
    with f.at(a=pi):vine(f,3.076,3.052,-.254)
  for j in (-1,1):
   with f.at(s*3.2,j*1.6):
    pier(f)
    for k in range(8):
     with f.at(a=k*pi/4):flower(f,0,-.214,1.828,.151,.265,'ivory')
    for k in (-1,1):
     with f.at(a=k*pi/2):flower(f,0,-.175,2.412,.321,.514)
def study(f):
 B=f.box
 # Interior facing the entrance arcade. Keep the northern end of the
 # counter open so the trader can move between the two working areas.
 with f.at(-3.155,-.044,0,pi/2):
  B('oak',0,0,.447,2.073,.533,.886,.021,True)
  for x in (-.966,-.329,.329,.966):
   B('cedar',x,-.278,.46,.081,.083,.832,.009)
   for z in (.118,.774):B('bronze',x,-.284,z,.102,.101,.051,.006)
  for x in (-.649,0,.649):
   B('cedar',x,-.274,.401,.529,.017,.657,.006)
   f.arch('oak',x,-.301,.628,.237,.035,.043,9,.126,False)
   flower(f,x,-.309,.217,.397,.394)
  B('oak',0,0,.941,2.264,.733,.127,.016)
  B('bronze',0,-.333,.883,2.117,.039,.037,.007)
 f.hit(-3.155,-.044,.953,.739,2.264,.126)
 for s in (-1,1):
  with f.at(s*7.56,2.211,2.221,-s*pi/2):lamp(f)
def manor(f,h):
 envelope(f,h);piers(f);shrine(f);study(f)
 with f.at(0,-1.035):mosaic(f,2.264)
 X,Y=h['stairs']
 # The right return is trimmed around the complete stair. The original
 # floor is retained on the left, at both ends and beyond the upper exit.
 deck(f,-7.787,-3.182,-4.572,4.572,Z)
 deck(f,-3.182,3.182,-4.572,-2.691,Z)
 deck(f,-3.182,3.182,1.763,4.572,Z)
 # Lower run faces the nave from behind the open arcade. The upper
 # flight steps directly onto the continuous back walk under the windows.
 if h.get('crossFlight'):
  deck(f,3.182,7.789,-4.572,Y-2.061,Z)
  deck(f,3.182,7.789,Y+2.061,4.572,Z)
  deck(f,X+4.119,7.789,Y-2.061,Y+2.061,Z)
  with f.at(X,Y):stair(f)
  with f.at(X+4.119,Y,Z,pi/2):choir_rail(f,4.167)
 else:
  deck(f,3.182,7.789,-4.572,Y,Z)
  deck(f,3.182,7.789,Y+4.119,4.572,Z)
  with f.at(X,Y,0,pi/2):stair(f)
  with f.at(X,Y+4.113,Z):choir_rail(f,4.261)
 for s in (-1,1):
  # The turned stair supplies the last 1.865 m of the east guard.
  # Two adjacent newels meet without a second rail through the posts.
  end=Y-1.893-.162 if s>0 and h.get('crossFlight') else 1.763
  with f.at(s*3.182,(end-2.691)*.5,Z,s*pi/2):choir_rail(f,end+2.691)
  with f.at(0,1.763 if s>0 else -2.691,Z,0 if s>0 else pi):choir_rail(f,6.364)
  f.box('oak',0,1.819 if s>0 else -2.783,3.157,6.437,.259,.321,.016)
  for x in (-3.2,3.2):
   y=1.792 if s>0 else -2.763
   f.box('oak',x,y,4.956,.183,.202,3.281,.014,True)
   f.beam('oak',(x,y,5.538),(.763*x,y,6.382),.143,.172,.015)
  # Wall hooks and upper choir lights are part of the fabric.
  with f.at(s*1.991,4.341,5.247):lamp(f)
  with f.at(s*2.236,-4.378,2.137,pi):lamp(f)
 # The flue socket tracks the retained stack on the hip. A carved
 # screen separates the private oratory from the public upper choir.
 x,y=h['chimney']
 with f.at(x-.421,y):hearth(f)
 with f.at(-5.282,4.052,3.4):oratory(f)
 # Return the screen across the western bay, clear of the back walk.
 for s in (-1,1):
  f.box('oak',-5.98+s*.977,1.403,4.784,.113,.119,2.762,.013)
 f.box('oak',-5.98,1.403,6.033,2.159,.152,.171,.009)
 f.box('oak',-5.98,1.403,4.332,2.074,.096,1.86,.017,True)
 with f.at(-5.98,1.335,5.923):standard(f,1.572,2.012,.128)
 for i in range(6):
  f.box('cedar',-5.98+(i-2.5)*.352,1.472,4.331,.073,.071,1.836,.006)
 for z in (3.536,5.196):f.box('oak',-5.98,1.488,z,2.122,.105,.105,.009)
def oratory(f):
 B=f.box
 B('patina',0,0,.68,1.828,.457,1.371,.012,True)
 B('ivory',0,-.076,.891,2.116,.581,.12,.019)
 f.arch('freestone',0,-.132,1.647,.689,.179,.274,15,.504)
 for s in (-1,1):
  B('ivory',s*.767,-.11,1.258,.155,.208,.855,.018)
 B('ochre',0,.119,1.443,1.436,.164,1.187,.021)
 flower(f,0,-.017,1.19,.784,.782)
def slots(h):
 out=[];checks=h['checks'].copy()
 for role,x,y,z,yaw,w,d,height,u,v,q in h['slots']:
  out.extend([dict(role=role,position=[x,y,z,radians(yaw)],extent=[w,d,height]),dict(role=role+'Access',position=[u,v,q,radians(yaw)],extent=[.922,.922,1.862])])
  checks[role]=[u,v,q]
 return out,checks
def positions(h):
 x=(h['walls'][0][0].index('D')+.5-h['size'][0]*.5)*PITCH
 y=-h['size'][1]*1.6
 return [x,y+.103,0,pi],[x,y+(1.299 if len(h['walls'])==2 else 1.421),.036,0]
def lights(h):
 out=[]
 def lamp(p,w=49,c=(1,.519,.219),r=.198,d=None):
  out.append(dict(position=p,color=list(c),watts=w,size=r,**(dict(direction=d,sizeY=1.422) if d else {})))
 nx,ny=h['size'];main=ny>1
 for lvl,walls in enumerate(h['walls']):
  for i,row in enumerate(walls):
   a=i*pi/2;s=sin(a);c=cos(a);r=(nx if i%2 else ny)*1.6-.617
   for j,k in enumerate(row):
    if k!='L':continue
    t=(j+.5-len(row)/2)*PITCH
    lamp([t*c+r*s,t*s-r*c,1.793+Z*lvl],99 if main else 84,(.796,.882,1) if i else (1,.846,.663),.987,[-s,c,-.292])
 if main:
  for s in (-1,1):
   lamp([s*1.718,1.194,1.784],48)
   lamp([s*1.968,3.831,5.193],67)
   lamp([s*2.223,-3.858,2.074],47)
   lamp([s*6.983,2.211,2.187],52)
  # Diffuse local backing over the glazing, without a global change
  # to other interiors or a new exterior window in the masonry.
  for u in (0,-3.2,6.4):
   lamp([u,4.128,5.138],47,(.874,.933,1),.774,[0,1,0])
  lamp([0,-.386,4.836],276,(1,.781,.536),1.341)
  lamp([0,.907,2.235],57,(1,.794,.574),1.145,[0,1,-.172])
  lamp([-5.721,-.175,.692],25)
  lamp([-5.552,2.187,5.462],55)
 else:
  s=1 if h['shell']=='Vesting' else -1
  lamp([-s*1.6,.959,1.763],31,(1,.902,.758),.828,[0,1,.028])
  lamp([s*1.193,.446,2.194],51)
  lamp([s*1.493,-.904,1.813],37,(.908,.843,.726),.644,[0,1,-.277])
  lamp([-.536*s,-.026,2.341],37,(1,.807,.573),.477)
 return out
def build(f,h):
 if len(h['walls'])==2:manor(f,h)
 else:wing(f,h)
 door,arrival=positions(h)
 f.socket('arrival',*arrival)
 for slot in slots(h)[0]:f.socket(slot['role'],*slot['position'])
def rooms():
 out={}
 for name,h in PLAN.items():
  d,a=positions(h);reserves,checks=slots(h)
  out[name]=dict(shell=h['shell'],exterior=name,door='Leaf',transform=d,arrival=a,checks=checks,reserves=reserves,lights=lights(h),views=h['views'],exposure=-.054 if 'stairs' in h else -.392)
 return out
def register(lib):
 for h in PLAN.values():lib[h['shell']]=partial(build,h=h)

def carved_knee(f,x,y,z,s):
 # Curved block below a window sill or tying a header back to a post.
 with f.at(x,y,z):
  n=8 if f.lod else 16
  for j in range(n):
   def edge(t,r):
    return (s*(.366-r*cos(t)),r*sin(t)-.366)
   a=j*pi*.5/n;b=(j+1)*pi*.5/n
   q=[edge(a,.295),edge(a,.404),edge(b,.404),edge(b,.295)][::-s]
   f.slab('oak',q,0,.116)
  for x0,z0 in ((.011,-.355),(.347,-.009)):
   f.beam('cedar',(s*x0,-.072,z0),(s*x0,.072,z0),.159,rounds=11)
   f.beam('bronze',(s*x0,-.083,z0),(s*x0,.083,z0),.033,rounds=7)
def stand(f,s):
 # A fitted stone shelf on volutes, shallow enough for the prayer aisle.
 B=f.box
 with f.at(-s*1.551,1.052):
  B('patina',0,-.116,.824,1.531,.427,.116,.018,True)
  B('ivory',0,.029,.966,1.448,.109,.186,.021)
  for d in (-1,1):
   with f.at(.574*d,0,.768,pi/2):
    carved_knee(f,0,0,0,-1)
   f.beam('patina',(.57*d,.031,.351),(.57*d,.019,.709),.161,.146,.015)
  vine(f,1.284,.909,-.046)
  flower(f,0,-.061,.882,.243,.187,'ivory')
def press(f):
 # Room for a separate Skyrim linen chest between the two outer legs.
 # Retain its complete lid sweep below the first shelf.
 B=f.box
 for x in (-.694,.694):
  f.turn('oak',x,0,[(0,.085),(.104,.089),(.167,.068),(.936,.064),(1.028,.094),(1.099,.068),(1.262,.073),(1.311,.092),(1.745,.064),(1.806,.09),(2.164,.066),(2.233,.101),(2.442,.083),(2.657,.069)],8)
  f.hit(x,0,1.295,.163,.154,2.59)
  B('cedar',x,.173,1.272,.079,.356,2.534,.012)
 for z in (1.116,1.496,1.882,2.599):
  B('oak',0,.134,z,1.398,.448,.084,.01,True)
  B('cedar',0,-.091,z-.026,1.297,.031,.047,.006)
 for i in (-1,0,1):
  x=i*.418
  f.arch('ivory',x,.048,2.238,.184,.061,.169,11,.186,False)
  for j in (-1,1):
   if i and j==-i:continue
   f.turn('freestone',x+j*.207,.049,[(1.899,.048),(1.978,.033),(2.161,.034),(2.235,.052)],8)
  flower(f,x,.269,2.036,.27,.298,'patina')
 B('ochre',0,.318,1.796,1.341,.068,1.594)
def wing(f,h):
 envelope(f,h);B=f.box
 s=1 if h['shell']=='Vesting' else -1
 stand(f,s)
 # The screened niche around the end of the press sits at the outer end.
 # The retreat uses a shorter screen across the sleeping bay instead.
 with f.at(s*1.236,1.109,2.327):lamp(f)
 for d in (-1,1):
  with f.at(0,d*1.111,0,pi/2):
   carved_knee(f,0,0,3.047,-d)
  B('oak',0,d*1.111,1.473,.153,.121,2.948,.011)
 B('oak',0,0,3.038,.192,2.444,.219,.014)
 for j in range(7):
  f.beam('iron',(-.115,(j-3)*.329,3.015),(.115,(j-3)*.329,3.015),.033,rounds=6)
 # Braced side studs carry the crown trimmer. The upper and lower
 # rails return into the load-bearing wall beside the covered passage.
 for y in (-1.107,1.107):
  B('oak',s*1.354,y,2.623,2.752,.087,.114,.012)
  B('oak',s*2.614,y,1.562,.137,.121,2.946,.016)
 B('oak',s*2.684,0,2.623,.143,2.282,.168,.017)
 f.beam('oak',(s*.119,1.099,2.574),(s*.945,1.099,1.638),.097,.096,.009)
 # An apron of alternate leaves and a continuous dark margin.
 for sgn in (-1,1):
  B('brick',0,sgn*.766,.009,5.413,.195,.013)
  for u in (-1,1):B('ivory',0,sgn*(.769+.105*u),.012,5.413,.021,.013)
  if not f.lod:
   for i in range(17):
    x=(i-8)*.308
    for u in (-1,1):
     q=[(x-.099,sgn*.763,.023),(x-.021,sgn*.77+u*.054,.023),(x+.105,sgn*.767,.023),(x+.018,sgn*.77-u*.026,.023)]
     f.face('patina',q[::-u])
 if s==1:
  with f.at(2.386,-.343,0,-pi/2):press(f)
  with f.at(2.481,.748,2.513,-pi/2):standard(f,.719,2.329,.019)
  f.hit(2.431,.738,1.306,.133,.797,2.533)
  for u in (-1,1):
   with f.at(2.494,.75+u*.383):
    f.turn('oak',0,0,[(.039,.074),(.123,.098),(.207,.067),(2.269,.062),(2.476,.101),(2.616,.065)],9)
 else:
  # Partial-height prayer screen. The clear end of the bed is deliberately
  # outside the door axis. The hanging is fixed, not an extra portal.
  with f.at(-2.608,-.341,2.411,pi/2):standard(f,1.097,1.877,.207)
  for x in (-2.506,-.458):
   f.turn('oak',x,1.033,[(.054,.067),(.217,.091),(.346,.067),(1.997,.06),(2.056,.086),(2.246,.057)],8)
  f.beam('bronze',(-2.543,1.027,2.116),(-.411,1.027,2.116),.038,rounds=7)
  with f.at(-.923,1.013,2.118):standard(f,.759,1.029,.064)
  with f.at(-.309,.852,0,pi/2):
   B('oak',0,0,.511,.592,.083,1.022,.011,True)
   B('cedar',0,0,1.039,.61,.118,.067,.011)
   for j in range(4):
    B('oak',(j-1.5)*.163,0,1.44,.063,.059,.778,.006)
   B('cedar',0,0,1.798,.612,.116,.064,.009)
