"""Exterior parcel allocation. A pose is the centre of a building run and its frontage yaw."""
from fabric import *
def plots(runs):
 result={}
 for run in runs:
  x,y,degrees=run['pose'];a=math.radians(degrees)
  n=sum(t[1] for t in run['plots'])
  offset=-n*1.6
  for i,(k,w,h) in enumerate(run['plots']):
   if k in result:raise ValueError('duplicate plot')
   dx,dy=around(offset+w*1.6,0,a)
   result[k]=dict(x=x+dx,y=y+dy,a=a,w=w,h=h,d=run['depth'],run=run['name'],slot=i,left=run['plots'][i-1][2] if i else 0,right=run['plots'][i+1][2] if i+1<len(run['plots']) else 0)
   offset+=3.2*w
 return result
if __name__=='__main__':
 from district import *
 geometry()
 homes=json.load(open('survey/district.json'))['homes'][:42]
 sets=plots(json.load(open('plans/streets.json')))
 b=sh.Polygon(wall).buffer(-3.66)
 streets={k:sh.LineString(np.array(v)[:,:2]).buffer(width(k)/2) for k,v in roads.items()}
 shapes={-1:sh.Point(-43,-40).buffer(14.39)}
 for k in range(45):
  if k==42:continue
  if k in sets:
   v=sets[k];p=rect(v['x'],v['y'],v['w']*3.2,v['d']*3.2,v['a'])
   if not b.contains(p):print(k,'wall',round(p.difference(b).area,2))
   for name,q in streets.items():
    if p.distance(q)<.75:print(k,name,round(p.distance(q),2),round(p.intersection(q).area,2))
  else:
   v=homes[k];w,d=v['bays'];p=rect(*v['centre'][:2],w*3.2,d*3.2,v['yaw'])
  for j,q in shapes.items():
   if j not in sets and k not in sets:continue
   if j in sets and k in sets and sets[j]['run']==sets[k]['run']:continue
   if p.distance(q)<1.22:print(k,'vs',j,round(p.distance(q),2),round(p.intersection(q).area,2))
  shapes[k]=p
def pan(f,d):
 from joinery import eaves
 H=1.18*d+.68;W=1.6*d+.393
 for side in [0,pi]:
  with f.at(a=side):
   L=hypot(H,W)
   with f.at(0,-W,0,axes=np.array([[1,0,0],[0,W/L,-H/L],[0,H/L,W/L]])):
    f.box('clay',0,L*.5,-.052,3.202,L,.166)
    if not f.lod:eaves(f,3.2,L)
   f.beam('oak',(-1.6,-W+.037,-.103),(1.6,-W+.037,-.103),.218,.189,.007)
   if not f.lod:
    for j in range(6):
     x=3.2*((j+.5)/6-.5)
     f.beam('oak',(x,-W,-.239),(x,-W+.62,-.11),.151,.159,.009)
     f.beam('bronze',(x,-W+.045,-.252),(x,-W-.036,-.252),.037,rounds=6)
 f.beam('clay',(-1.608,0,H),(1.608,0,H),.239,rounds=9)
 for s in [-1,1]:f.socket('seam',s*1.6,0,H)
def fire(f,d):
 # The gable spans along Y. Party walls and verge parapets share their coping.
 W=d*1.6+.377;H=1.18*d+.68
 with f.at(a=pi/2):
  f.slab('brick',[(-W,-.061),(W,-.061),(W,.157),(0,H+.17),(-W,.157)],0,.26)
  for s in [-1,1]:
   n=math.ceil(hypot(H,W)/.65)
   for j in range(n):
    t=j/n;u=(j+.988)/n
    f.beam('patina',(s*t*W,0,H*(1-t)+.183),(s*u*W,0,H*(1-u)+.183),.151,.357,.011)
   f.beam('oldstone',(0,0,H+.019),(s*W,0,.019),.162,.343,.009)
   f.box('freestone',s*(W-.126),0,.082,.452,.41,.31,.016)
def register(lib):
 from paving import viaduct
 lib['Abutment']=lambda f:(f.box('splash',0,0,-1.462,4.93,3.262,2.883,hit=True),f.box('patina',0,0,-.071,4.915,3.26,.106,.009))
 lib['Viaduct']=viaduct
 lib['Apron']=lambda f:f.box('damp',0,0,-.086,3.2,3.2,.172,.016,True)
 def platform(f):
  f.box('oldstone',0,0,-1.83,3.2,3.2,3.619,hit=True)
  f.box('flags',0,0,-.048,3.198,3.198,.091,.007)
 lib['Plinth']=platform
 for d in range(1,4):
  lib['Pan'+str(d)]=lambda f,d=d:pan(f,d)
  lib['Firebreak'+str(d)]=lambda f,d=d:fire(f,d)
 lib['Party']=lambda f:f.box('oldstone',0,0,1.7,3.199,.309,3.398,hit=True)
def roof(A,n,d,h,left,right):
 if d not in range(1,4):raise ValueError('row depth must be 1, 2 or 3')
 for j in range(n):A('Pan'+str(d),(j-(n-1)/2)*3.2,0,h*3.4)
 for side,adj in [(-1,left),(1,right)]:
  x=side*n*1.6
  if not adj or h>adj or (h==adj and side==1):
   A('Firebreak'+str(d),x,0,h*3.4)
  if not adj:continue
  for i in range(d):
   v=(i-(d-1)/2)*3.2
   if side==1:
    for j in range(min(h,adj)):A('Party',x,v,3.4*j,pi/2)
   for j in range(adj,h):A('bricksolid',x,v,3.4*j,side*pi/2)
def row(A,plots,depth=2):
 from compose import house
 if len(plots)<2:raise ValueError('at least two plots')
 if depth not in (1,2,3) or type(depth)!=int:raise ValueError('row requires a common one to three bay depth')
 names=[p['name'] for p in plots]
 if len(set(names))!=len(names) or any(not isinstance(n,str) or not n or '/' in n for n in names):raise ValueError('unique plot names required')
 total=sum(p['width'] for p in plots)
 x=-total*1.6
 for i,p in enumerate(plots):
  w=p['width'];x+=w*1.6
  anchor=A.child([x,0,0,0],str(p['name']))
  left=plots[i-1]['levels'] if i else 0
  right=plots[i+1]['levels'] if i+1<len(plots) else 0
  house(anchor,bays=[w,depth],neighbours=(left,right),**{k:v for k,v in p.items() if k not in ('name','width')})
  x+=w*1.6
