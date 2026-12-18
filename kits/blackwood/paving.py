import settled_flags
from fabric import *

def causeway(f):
 # 4 m run, tread width 5.6 m. Deck has slight camber and two dropped drainage gutters.
 B=f.box
 B('splash',0,0,-.517,6.37,4, .838,hit=True)
 B('basalt',0,0,-.079,5.66,4,.068)
 if f.lod:B('damp',0,0,-.045,5.58,4,.09)
 else:
  for j in range(10):
   y=-1.8+j*.4
   edges=[-2.43]+[i*.648+f.r.uniform(-.087,.087)+.24*(j%2) for i in range(-3,4)]+[2.43]
   for a,b in zip(edges,edges[1:]):
    x=(a+b)/2
    z=.019-.029*(abs(x)/2.45)**2-.019*math.exp(-((abs(x)-.943)/.314)**2)+f.r.uniform(-.008,.008)
    B(f.r.choice(['patina','basalt','basalt','basalt','basalt','basalt']),x,y,z-.079,b-a-.007,.394,.158,.012)
 for s in [-1,1]:
  for j in range(5):
   y=(j-2)*.8
   B('patina',s*2.99,y,.024,.39,.796,.378,.021,True)
   B('basalt',s*2.607,y,-.077,.336,.797,.076,.011)
   if not f.lod and j==1:
    for i in range(9):B('iron',s*2.607,y+(i-4)*.089,-.022,.372,.037,.05,.008)
  B('oldstone',s*3.096,0,-.568,.43,4,1.11)
 f.socket('path',0,-2,0);f.socket('path',0,2,0,pi)
def gauge(f):
 for i in range(8):
  f.box('ivory' if i%2 else 'madder',0,0,(i+.5)*16/70,.088,.088,16/70)
 for z in (.02,128/70-.022):f.box('madder',0,0,z,64/70,.104,.044)

def viaduct(f):
 # local traffic follows Y. Span between piers at ±3.2 m
 for side in [-1,1]:
  x=side*2.87
  with f.at(x,0,-2.85,pi/2):
   f.arch('patina',0,0,0,2.529,.389,.858,19,1.61)
   for i in range(16):
    p=i*pi/16;q=(i+1)*pi/16
    f.slab('splash',[(2.62*cos(p),1.61*sin(p)),(2.62*cos(p),2.28),(2.62*cos(q),2.28),(2.62*cos(q),1.61*sin(q))],0,.643)
  f.box('oldstone',x,0,-.386,.484,6.4,.64,.018)
  f.box('freestone',x,0,.025,.486,6.4,.197,.019,True)
  for y in (-2.94,0):
   f.box('patina',x,y,.387,.495,.49,.764,.012,True)
   f.box('freestone',x,y,.811,.55,.551,.096,.01)
  f.box('oldstone',x,0,.311,.349,6.4,.54,.013,True)
  f.box('patina',x,0,.622,.419,6.397,.159,.016)
 f.box('splash',0,-3.2,-3.872,6.329,1.344,6.88,.027,True)
 f.box('oldstone',0,0,-.42,5.795,6.4,.681,.012,True)
 for i in range(8):
  for j in range(11):
   f.box('basalt' if i%5 else ('damp' if f.lod else settled_flags.single('damp')),(j-5)*.486,(i-3.5)*.8,-.063,.478,.795,.123,.009)
