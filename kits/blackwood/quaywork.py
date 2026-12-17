"""Western quay and lodge dressings. Metres. Front is -Y, sea wall datum is coping."""
from fabric import *
from fittings import dockbay
from functools import partial


def sea_wall(at):
 plan=site_plan('quaywork.json')
 # Solve each rise from the pier axis. Preserve full 4.8 m bays around every flight.
 stairs=[]
 for j,(l,r,role) in enumerate(zip(plan['bank_edges'],plan['bank_edges'][1:],plan['roles'])):
  y=.5*(l+r);k=(l-r)/4.8
  A=at(-84.915,y,-pi/2,'Port',2.61)
  A('Bank',sx=k)
  if role=='stairs':
   assert abs(k-1)<.00001
   n=len(stairs)
   stairs.append((y,plan['spans'][n],n in plan['pier_heads']))
   continue
  # Only change pitch. Machinery, projecting rubbers and bolts retain their sizes.
  def socket(name,x=0,*args):A(name,x*k,*args)
  dockbay(socket,role,j%3!=0,j%3!=1)
  if j in plan['ring_slots']:
   A('WarpEye',-1.933*k,-3.7215,-.535)
  if role!='gauge' and j:
   A('WearSill',-1.923*k,-3.352)
 return stairs

def stair_frame(f):
 # Stringers otherwise terminate in mid air beside the planks. Knee to rear corbel.
 for s in (-1,1):
  x=s*1.381
  f.turn('drift',x,-1.65,[(-7,.215),(-.531,.19),(-.401,.184)],10)
  f.beam('drift',(x,-1.65,-1.192),(x,.017,.201),.168,.225,.012)
  f.box('splash',x,1.61,.601,.487,.641,1.142,.03)
  f.beam('splash',(x,1.79,.121),(x,1.217,1.029),.346,.415,.028)
  for i in range(3):
   Z=.592+.736*i;v=(i-1)*1.691
   f.box('iron',s*1.376,v,Z-.369,.164,.167,.138,.009)
   f.box('bronze',s*1.376,v,Z+.398,.151,.156,.056,.006)
   if not f.lod:
    f.beam('bronze',(s*1.321,v,Z-.369),(s*1.277,v,Z-.369),.052,rounds=7)
  slope=atan2(1.588,3.634)
  c,t=cos(slope),sin(slope)
  with f.at(s*1.376,0,1.421,axes=np.array([[1,0,0],[0,c,-t],[0,t,c]])):
   f.hit(0,0,0,.146,3.697,.974)
 f.box('drift',0,-1.65,-.346,3.314,.294,.214,.014)
 # Bed under the lower step.
 f.box('splash',0,-1.65,-.105,3.234,.324,.253,.018)
 f.box('splash',0,1.755,1.338,3.267,.488,.304,.018)

def sheave(f):
 # Anchor the two stays through the cheeks and pick up the line at the heel.
 for s in (-1,1):
  f.beam('iron',(s*.125,.095,5.528),(s*.294,.095,5.528),.117,rounds=8)
  f.beam('bronze',(s*.229,-3.397,5.8),(s*.322,-3.397,5.8),.134,rounds=8)
  f.box('iron',s*.579,.809,.608,.213,.266,.109,.009)
  for v in (-3.29,-3.53):
   f.box('iron',s*.163,v,5.776,.049,.082,.374,.012)
  if f.lod:continue
  # Pin ends on windlass rims
  for i in range(10):
   a=i*tau/10
   v=-.044+.484*sin(a);z=1.313+.484*cos(a)
   f.beam('bronze',(s*.741,v,z),(s*.781,v,z),.032,rounds=6)
 f.beam('iron',(-.397,.173,5.538),(.397,.173,5.538),.11,rounds=8)

def warp_eye(f):
 # Forged U staple through the stone. A loose alternating link lies against the pier.
 f.socket('wall',0,0,0)
 f.box('iron',0,-.011,0,.312,.054,.141,.011)
 for x in (-.116,.116):
  f.beam('bronze',(x,-.022,0),(x,-.061,0),.05,rounds=8)
 for z in (.062,-.062):f.beam('iron',(0,.065,z),(0,-.157,z),.041,rounds=8)
 f.beam('iron',(0,-.151,.073),(0,-.151,-.071),.047,rounds=8)
 # The inside crown bears against the bar. Forge weld on the lower cheek.
 n,m=(10,5) if f.lod else (36,9)
 rings=[]
 for j in range(n):
  a=tau*j/n;r=.162+.0018*cos(3*a)+.0011*sin(7*a)
  d=.023+.004*max(0,cos(a*2))+.002*sin(a*4)
  def pt(b):
   R=r+cos(b)*d
   return (R*sin(a),-.099+d*sin(b)+.029*cos(a),-.201+R*cos(a))
  rings.append([pt(-tau*i/m) for i in range(m)])
 f.loft('iron',rings+rings[:1],cap=False)

def wear_sill(f):
 # Split fender head with riveted turned-over strap.
 f.socket('base',0,0,0)
 f.box('drift',0,0,.088,.454,.298,.144,.015)
 f.box('oak',0,-.117,.099,.45,.114,.16,.011)
 for s in (-1,1):
  x=.136*s
  f.box('iron',x,-.011,.175,.069,.336,.023,.006)
  for y in (-.177,.149):f.box('iron',x,y,.068,.063,.021,.219,.005)
  if not f.lod:
   for y in (-.112,.079):f.turn('bronze',x,y,[(.178,.018),(.191,.019),(.197,.012)],7)

def sister(f):
 # Outside brace fitted to the pile face, interrupted and eased around the railing.
 f.socket('pile',0,0,0)
 f.box('oak',0,-.166,-.533,.198,.138,2.173,.014)
 f.beam('oak',(0,-.169,-1.294),(.807,.232,-.207),.128,.135,.009)
 for z in (-1.435,-.661,.359):
  f.box('iron',0,-.235,z,.203,.036,.123,.008)
  f.beam('iron',(0,-.264,z),(0,.193,z),.062,rounds=9)
  if not f.lod:
   f.beam('bronze',(0,.151,z),(0,.195,z),.097,rounds=9)
   f.beam('bronze',(0,-.251,z),(0,-.279,z),.083,rounds=9)
 if f.lod:return
 # Twisted cord bears around both timber profiles, with tucked ends and crossing lock.
 for i in range(3):
  p=[(-.095,-.235),(.095,-.235),(.128,-.168),(.168,.005),(.129,.112),(0,.174),(-.129,.112),(-.168,.005),(-.128,-.168)]
  for j,(a,b) in enumerate(zip(p,p[1:]+p[:1])):
   h=.139+i*.038+.004*sin(j)
   f.beam('cord',(*a,h),(*b,h+.009),.039,rounds=6)
 f.beam('cord',(-.082,.149,.124),(.061,.177,.268),.037,rounds=6)

def tie_ring(f,name):
 # Rafter tips lap the outer bearer. Pressed-in stepped bands follow the courses of rushes.
 f.socket('base',0,0,0)
 for i in range(12):
  with f.at(a=pi*i/6):
   f.box('drift',0,-4.414,3.4,2.398,.147,.243,.013)
   p=(0,-4.66,3.142);q=(0,-5.118,2.786)
   f.beam('drift',p,q,.202,.213,.012)
   # Crown binding catches the tip outside the short fibres.
   for d,m in [(.609,'lozenge'),(.957,'cord')]:
    v=np.subtract(q,p)
    f.beam(m,np.add(p,d*v),np.add(p,(d+.066)*v),.238,rounds=9)
   if not f.lod:
    f.beam('bronze',(0,-5.091,2.797),(0,-5.145,2.767),.073,rounds=7)
    # Corner of rolled wall mat under the barge course.
    if i:
     f.beam('cord',(-.842,-3.341,3.23),(.842,-3.341,3.23),.077,rounds=7)
 n={'Spate':4,'Ripple':3,'Fork':2}[name]
 for i in range(0,12,2):
  with f.at(a=pi*i/6):
   for side in (-1,1):
    # At each riser, short split poles pass through bed and cap. Tie cords between.
    def point(r,u):
     z=4.435+(3.43-r)*.697 if r<3.43 else 4.435+(3.43-r)*.789
     return ((r+.124)*sin(u*side),-(r+.124)*cos(u),z+.076)
    for j in range(n):
     u=.43*j/n;v=.43*(j+1)/n
     r=2.615+1.342*j/n
     a,b,c=point(r,u),point(r,v),point(r+1.342/n,v)
     for p,q in [(a,b),(b,c)]:f.beam('lozenge',p,q,.098,.104,.007)
     for rad,t in [(r,u),(r,v)]:
      if j==0 and u==t and side<0:continue
      p=point(rad,t)
      f.beam('drift',np.multiply(p,[.909,.909,.955]),p,.083,rounds=6)
      if not f.lod:
       f.beam('cord',np.subtract(p,[0,0,.069]),np.add(p,[0,0,.073]),.122,rounds=7)
    f.beam('drift',np.multiply(c,[.909,.909,.955]),c,.09,rounds=6)
 # Lash the two uprights under load, and pin projecting threshold braces to the sleeves.
 for s in (-1,1):
  x=s*1.707
  f.beam('drift',(x,-2.956,.293),(s*2.905,-3.636,.044),.159,rounds=8)
  f.beam('drift',(x,-2.956,1.525),(s*2.905,-3.636,.044),.147,rounds=8)
  f.box('drift',s*2.896,-3.631,.056,.239,.224,.266,.011)
  if f.lod:continue
  for z in (.242,1.413):
   for j in range(3):
    h=z+.039*j
    f.turn('cord',x,-2.956,[(h,.158),(h+.016,.177),(h+.04,.162)],10)
  # First and last wall panels meet a built-up pair of door jambs.
  for z in (.32,1.81):
   f.box('iron',s*.718,-3.255,z,.144,.056,.079,.006)
   f.turn('bronze',s*.714,-3.269,[(z-.076,.023),(z-.064,.033),(z+.061,.032),(z+.068,.02)],9)
  f.box('oak',s*.983,-3.283,1.201,.103,.204,2.394,.009)
  for z in [.099,.823,1.514,2.202]:
   f.box('cord',s*.921,-3.387,z,.251,.062,.055,.012)

def split_ends(f):
 # Stitch the rafter hoop to the overhanging mat. A long and a short leg per split.
 if f.lod:
  f.loft('rush',[[(r*cos(j*pi/18),r*sin(j*pi/18),z) for j in range(36)] for r,z in [(4.927,2.94),(4.612,3.423)]],cap=False)
  return
 for j in range(181):
  with f.at(a=tau*(j+f.r.uniform(-.31,.31))/181):
   r=f.r.uniform(4.894,5.134)
   reach=f.r.uniform(.075,.318)
   for k in range(4):
    x=(k-1.5)*.043
    w=f.r.uniform(.009,.025)
    z=3.111-reach*f.r.uniform(.53,1.12)
    q=r+f.r.uniform(-.046,.033)
    p=[(x-.026,-4.543,3.518),(x-.031,-r,3.094),(x-w,-q,z),
       (x+w,-q-.007,z+.018),(x+.016,-r-.013,3.096),(x+.022,-4.534,3.511)]
    for a,b in [(0,1),(1,2)]:
     pts=[p[a],p[b],p[5-b],p[5-a]]
     for d in [1,-1]:f.face('rush' if k else 'straw',pts[::d])
def register_parts(lib):
 lib.update(ThatchHem=split_ends,WarpEye=warp_eye,WearSill=wear_sill,PileSister=sister)
 for name in ('Fork','Ripple','Spate'):
  lib['Eave'+name]=partial(tie_ring,name=name)
def install(lib,put,at,homes,scene):
 register_parts(lib)
 plan=site_plan('quaywork.json')
 for h in homes:
  if h['name'].startswith('Reed lodge '):
   slot=int(h['name'].split()[-1])-1
   put('ThatchHem',*h['centre'],h['yaw']+slot*pi/6,'Saxhleel')
   put('Eave'+plan['lodge_trim'][slot],*h['centre'],h['yaw'],'Saxhleel')
 # Also vary the old and new boards on each run by reversing the cut end for end.
 if scene is None:return
 spans=[r for r in scene if r[0]=='Ropewalk' and r[5]=='Saxhleel']
 for i,row in enumerate(spans):
  if i%5 in (1,3):row[4]+=pi
 for n,i in enumerate(plan['repair_spans']):
  _,x,y,z,a,_,*_=spans[i]
  s=(-1)**n
  at(x,y,a,'Saxhleel',z)('PileSister',1.465*s,0,0,s*pi/2)
