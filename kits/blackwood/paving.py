import settled_flags
from fabric import *

def _distant_sett(f,material,x,y,z,width):
 # Keep the same phase sequence as Fabric.box. Basalt draws two
 # offsets before the next stone is selected, patina uses its bed.
 phase=(f.r.random(),f.r.random()) if material=='basalt' else (0,0)
 # Keep the skirts inside the continuous basalt core even at the
 # crown of the camber. The buried underside needs no extra face.
 def rim(inset,height):
  return [(x+i*(width*.5-inset),y+j*(.197-inset),height)
          for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
 top=rim(.003,z)
 f.loft(material,[rim(0.,-.056),top],phase,cap=False,wrap=False)
 f.face(material,top,phase)


def causeway(f,*,laid=False):
 """Opt into matching distant stones and a keyed joint on repeated beds."""
 # 4 m run, tread width 5.6 m. Deck has slight camber and two dropped drainage gutters.
 B=f.box
 # Collide at tread height, not at the top of the buried deck core.
 f.hit(0,0,-.468,6.37,4,.936)
 B('splash',0,0,-.548,6.37,4,.776)
 B('basalt',0,0,-.107,4.87,4,.136)
 if f.lod and not (laid and f.profile=='game'):B('wet',0,0,-.045,4.86,4,.09)
 else:
  for j in range(10):
   y=-1.8+j*.4
   edges=[-2.43]+[i*.648+f.r.uniform(-.087,.087)+.24*(j%2) for i in range(-3,4)]+[2.43]
   for a,b in zip(edges,edges[1:]):
    x=(a+b)/2
    z=.019-.029*(abs(x)/2.45)**2-.019*math.exp(-((abs(x)-.943)/.314)**2)+f.r.uniform(-.008,.008)
    material=f.r.choice(['patina','basalt','basalt','basalt','basalt','basalt'])
    if f.lod:_distant_sett(f,material,x,y,z,b-a-.007)
    else:B(material,x,y,z-.079,b-a-.007,.394,.158,.012)
 for s in [-1,1]:
  if laid:
   # Back the open mortar joints beneath the coping. A wider low
   # tongue also closes the outer lip at the start of each section.
   B('oldstone',s*2.99,-.021,.122,.37,4.,.108)
   B('oldstone',s*2.99,-2.,-.078,.418,.062,.13)
   f.hit(s*2.99,0,.024,.39,4.,.378)
  # Rain escapes under the coping, between the returns of the fascia.
  # Leave the same open throat under the distant grating.
  for a,b in [(-2.,-1.023),(-.577,2.)]:
   B('oldstone',s*3.096,(a+b)/2,-.568,.43,b-a,1.11)
   B('basalt',s*2.677,(a+b)/2,-.115,.495,b-a,.158)
  B('oldstone',s*3.096,-.8,-.648,.43,.461,.95)
  B('basalt',s*3.055,-.8,-.185,.692,.495,.064,.008)
  for j in range(5):
   y=(j-2)*.8
   B('patina',s*2.99,y,.057 if j==1 else .024,.39,.796,.312 if j==1 else .378,.021,not laid)
   if j==1:
    # Continuous iron seat down both sides. Each bar bears on both.
    for x in (2.454,2.761):B('iron',s*x,y,-.045,.056,.802,.077,.006)
    for i in range(-4,5,2 if f.lod and not laid else 1):
     B('iron',s*2.607,y+i*.089,-.006,.35,.037,.045,.008)
   else:
    B('basalt',s*2.607,y,-.074+.004*abs(j-1),.336,.797,.086,.011)
 f.socket('path',0,-2,0);f.socket('path',0,2,0,pi)
def gauge(f):
 for i in range(8):
  f.box('ivory' if i%2 else 'madder',0,0,(i+.5)*16/70,.088,.088,16/70)
 for z in (.02,128/70-.022):f.box('madder',0,0,z,64/70,.104,.044)

def viaduct(f):
 # Every material is a draw, and sixteen of these stand on the roads: a lean one is cut from four stones. The coursed parapet stays.
 trim,course,deck=('patina','oldstone','basalt') if f.lean else ('freestone','oldstone','wet')
 # local traffic follows Y. Span between piers at ±3.2 m
 for side in [-1,1]:
  x=side*2.87
  with f.at(x,0,-2.85,pi/2):
   f.arch('patina',0,0,0,2.529,.389,.858,19,1.61)
  f.box(course,x,0,-.386,.484,6.4,.64,.018)
  # Let the crossfall discharge under the sill, away from the pier.
  # One continuous proxy carries the player over these small outlets.
  f.hit(x,0,.025,.486,6.4,.197)
  for a,b in ((-3.2,-1.736),(-1.464,1.464),(1.736,3.2)):
   f.box(trim,x,(a+b)/2,.025,.486,b-a,.197,.014)
  for y in (-1.6,1.6):
   f.box(trim,x,y,.087,.486,.269,.073,.008)
   f.box('patina',side*2.985,y,-.049,.673,.338,.043,.007)
  # Opposed half-posts close the shared parapet line at each joint.
  for s in (-1,0,1):
   f.box('patina',x,s*3.076,.387,.495,.246 if s else .49,.764,.012,True)
   f.box(trim,x,s*3.062,.811,.55,.274 if s else .551,.096,.01)
  f.box(course,x,0,.311,.349,6.4,.54,.013,True)
  f.box('patina',x,0,.622,.419,6.397,.159,.016)
 # Each span owns both half-piers. The last arch also needs bearing
 # under the entire width of the springers, outside the road abutment.
 for s in (-1,1):
  f.box('splash',0,s*2.864,-3.872,6.329,.672,6.88,.016,True)
  f.box('patina',0,s*2.82,-2.944,6.695,.756,.223,.016)
 # Bond the two facing arches with a continuous barrel under the deck.
 # A recessed course above the outer ring ties the spandrel to the fascia.
 with f.at(0,0,-2.85,pi/2):
  n=15 if f.lod else 19
  for i in range(n):
   p=i*pi/n;q=(i+1)*pi/n
   f.slab('splash',[(2.529*cos(p),1.61*sin(p)),(2.529*cos(p),2.29),
                    (2.529*cos(q),2.29),(2.529*cos(q),1.61*sin(q))],0,6.276)
 # Carry the buried road bed across both worn slab edges.
 f.box(course,0,0,-.396,5.795,6.408,.729,.012)
 # Overlay the deck hit with short tangent bands on the soffit. Keep
 # their upper corners below the footway at the steep returns.
 f.hit(0,0,-.381,5.795,6.4,.758)
 for s in (-1,1):
  for i in range(6):
   a=i*pi/12;b=a+pi/12
   y0,y1=2.529*sin(a),2.529*sin(b)
   z0,z1=1.61*cos(a)-2.85,1.61*cos(b)-2.85
   dy=y1-y0;dz=z1-z0;L=hypot(dy,dz)
   R=np.array([[s,0.,0.],[0.,s*dy/L,-s*dz/L],[0.,dz/L,dy/L]])
   with f.at(0,s*(y0+y1)*.5,(z0+z1)*.5,axes=R):
    f.hit(0,0,.327,6.275,L+.012,.648)
 for i in range(8):
  for j in range(11):
   f.box('basalt' if i%5 else deck,(j-5)*.486,(i-3.5)*.8,-.045-.007*abs(j-5),.478,.795,.123,.009)
