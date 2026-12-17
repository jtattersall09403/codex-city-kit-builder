"""Arcaded retaining wall, grade-fitted ceremonial flights, vented two-pitch roofs."""
from fabric import *
import backing
def retain(f):
 B=f.box
 B('splash',0,0,-6.303,3.2,1.099,6.258,.021,True)
 B('oldstone',0,.167,-1.809,3.2,.871,3.56,.011,True)
 for s in [-1,1]:
  B('patina',1.411*s,-.344,-1.551,.386,.723,3.201,.018)
  B('oldstone',1.411*s,-.369,-4.524,.372,.781,3.017)
  for z in [-.304,-1.872,-2.027,-3.415,-5.442]:B('patina',1.393*s,-.428,z,.414,.766,.18,.014)
 B('basalt',0,-.354,-.274,3.2,.626,.397,.013)
 B('patina',0,-.119,-.063,3.2,1.344,.234,.013)
 f.arch('patina',0,-.438,-1.942,1.024,.247,.368,13,1.217)
 for s in [-1,1]:
  B('patina',1.125*s,-.433,-2.934,.197,.349,2.057,.011)
  if not f.lod:B('basalt',1.377*s,-.714,-.741,.191,.179,.221,.027)
 f.socket('left',-1.6,0,0);f.socket('right',1.6,0,0)
def guard(f):
 for z,w,h in [(.147,.807,.311),(.276,.711,.184),(.714,.573,.928),(1.205,.712,.208),(1.363,.803,.141)]:
  f.box('patina',0,0,z,w,w,h,.021)
 f.turn('freestone',0,0,[(1.413,.177),(1.611,.182),(1.723,.257),(1.914,.191),(2.049,.06)],9)
 f.hit(0,0,.755,.708,.708,1.69)
def parapet(A,points,gaps=(),ivy=True,trace=None):
 for j,(p,q) in enumerate(zip(points,points[1:])):
  if j in gaps:continue
  x,y,z=p;v=np.subtract(q,p);d=hypot(*v[:2]);a=atan2(v[1],v[0]);n=max(1,round(d/3.2))
  if abs(v[2])>.05:raise ValueError('step the retaining run before repeating')
  for i in range(n):
   u=(i+.5)/n
   if trace is not None:trace.append((x+u*v[0],y+u*v[1],z,a,d/n))
   for k in ('Terrace','Rail'):A(k,x+u*v[0],y+u*v[1],z,a,d/n/3.2)
   if ivy and (i+2*j)%4!=2 and not (trace is not None and backing.occupied(len(trace)-1)):
    t=x+(u-.061)*v[0];s=y+(u-.061)*v[1]
    A('Ivy',t+.85*sin(a),s-.85*cos(a),z+.294,a,.964,1,1.617+.574*cos(i*2.79+j))
   if i%3==0:A('UrnPier',x+i/n*v[0],y+i/n*v[1],z,a)
def tread(f):
 B=f.box
 B('oldstone',0,0,-.722,4.859,.555,1.218)
 f.hit(0,0,-.416,4.85,.56,.827)
 for i in range(6):
  x=(i-2.5)*.81
  B('patina',x,0,-.077,.806,.562,.154,.011)
  if not f.lod:B('freestone',x,-.267,-.042,.803,.086,.078,.009)
def flight(A,start,end,lo=2.5,hi=2.5):
 v=np.subtract(end,start);L=hypot(*v[:2]);a=atan2(v[1],v[0])-pi/2
 n=ceil((L-lo-hi)*v[2]/L/.181);d=(L-lo-hi)/n;h=d*v[2]/L
 if not 0<h<.183 or d<.303:raise ValueError('stair rise or run')
 # Keep the landing collision independent of the terrain sampling phase.
 for t,s in [(lo/L,-1),(1-hi/L,1)]:
  x,y,z=start+t*v;dx,dy=around(0,s*.563,a)
  A('StairSeat',x+dx,y+dy,z+.012,a)
 for i in range(n):
  t=(lo+(i+.5)*d)/L
  x,y,z=start+t*v;z+=h*.5+.032
  A('Tread',x,y,z,a,1,d/.56,1)
  for s in [-1,1]:
   dx,dy=around(2.244*s,0,a)
   A('Cheek',x+dx,y+dy,z,a,1,d/.56,1)
   if i in [0,n-1]:A('UrnPier',x+dx,y+dy,z,a)
def cheek(f):
 f.box('oldstone',0,0,-1.909,.477,.562,5.096,.014,True)
 f.box('patina',0,0,.644,.534,.583,.164,.012)
def pitched(f,n=2,d=2):
 B=f.box
 L=n*3.2+.988;W=d*1.6+.574;H=1.23*d+.62
 for side in [-1,1]:
  with f.at(a=0 if side==1 else pi):
   slope=hypot(H,W)
   with f.at(0,-W,0,axes=np.array([[1,0,0],[0,W/slope,-H/slope],[0,H/slope,W/slope]])):
    B('umber',0,slope*.5,-.047,L,slope,.157,.017)
    if not f.lod:
     from joinery import eaves
     eaves(f,L,slope)
   f.beam('oak',(-L*.5,-W+.063,-.146),(L*.5,-W+.063,-.146),.222,.268,.015)
   for x in np.arange(-L*.5+.321,L*.5,.614):f.beam('drift',(x,-W,-.211),(x,-W+.794,-.064),.151,.121,.008)
   with f.at(L*.5-.559,0,0,pi/2):
    f.slab('plaster',[(-W+.39,-.064),(W-.39,-.064),(0,H-.189)],0,.221)
    B('oak',0,-.155,.018,2*W-.361,.233,.19,.016)
    B('oak',0,-.149,H*.46,.173,.191,H*.95,.018)
    for s in (-1,1):
     f.beam('oak',(0,-.37,H-.046),(s*W,-.37,-.112),.196,.223,.015)
     f.beam('cedar',(s*1.739,-.144,.048),(0,-.144,H*.614),.164,.141,.011)
     for j in [1,2,3]:
      h=H*(1-j*.748/(W-.347))
      if h>.24:B('oak',s*j*.748,-.166,h/2,.113,.161,h,.009)
 f.beam('clay',(-L/2-.16,0,H),(L/2+.16,0,H),.246,rounds=10)
def register(lib):
 lib['StairSeat']=lambda f:f.box('wash',0,0,-.317,4.947,1.182,.634,.009,True)
 lib.update(Terrace=retain,UrnPier=guard,Tread=tread,Cheek=cheek)
 for n,d in [(2,2),(3,2),(4,2),(3,1),(2,1),(4,3)]:
  lib[f'Pitch{n}x{d}']=lambda f,n=n,d=d:pitched(f,n,d)
def place(lib,put,at,roads):
 trace=[]
 register(lib)
 A=at(0,0,0,'Upper terraces',0)
 parapet(A,[(-32.82,24,11.3),(-33.63,14,11.3),(-32.96,-6.5,11.3),(-31.77,-13.81,11.3),(-26,-18.332,11.3),(-14.3,-18.331,11.3),(-2.181,-18.476,11.3)],(),trace=trace)
 parapet(A,[(5.228,-18.45,11.3),(19.327,-18.101,11.3),(25.54,-17.764,11.3),(30.71,-15.73,11.3),(34.642,-9.531,11.3),(35.56,6.785,11.3)],(),trace=trace)
 parapet(A,[(12,34.97,11.3),(-2,33.82,11.3),(-17.91,32.93,11.3),(-25.493,31.14,11.3),(-31.726,27.988,11.3)],(),trace=trace)
 points=list(map(np.asarray,roads['Triumph']))
 for i in (1,4):flight(A,points[i],points[i+1],0,0)
 parapet(A,[(28.5,32.04,11.3),(23,34.97,11.3),(12,34.97,11.3)],(),trace=trace)
 return trace
