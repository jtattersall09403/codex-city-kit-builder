"""Small civic assemblies, all with the entrance at local south."""
from fabric import *
def forecourt(A,n=5,d=5,medallion=True,balustrade=True):
 if n%2!=1 or d%2!=1 or min(n,d)<3:raise ValueError('odd bay counts >=3')
 for i in range(n):
  x=(i-n//2)*3.2
  for j in range(d):
   y=(j-d//2)*3.2
   A('Border' if i in (0,n-1) or j==0 else 'Apron',x,y)
  if balustrade and i!=n//2:
   A('Frieze',x,-d*1.6)
   A('Rail',x,-d*1.6,.14)
 if medallion:A('Compass',0,0,.028)
def watercourt(A,benches=2,light=True):
 if benches not in (0,1,2):raise ValueError('bench count')
 for j in [-1,0,1]:
  A('ochresolid',3.2*j)
  A('Cornice',3.2*j,0,3.28)
 A('WallFont',0,-.125)
 A('Grate',0,-1.904,.032,pi/2)
 if light:A('WallLamp',-1.376,-.145,2.987)
 for j in range(benches):A('StoneSeat',(-1+2*j)*2.821,-.229)
 A('Repair',-4.23,-.032,.624)
def portico(A,count=7,roof=True):
 from watchwalk import canopy
 if type(count)!=int or count<1 or type(roof)!=bool:raise ValueError('positive bay count and boolean roof')
 if roof:key=canopy(count)
 for j in range(count):
  x=3.2*(j-count/2)
  A('ArcadeSeat',x+1.6)
  for side in [-1,1]:A('Loggia',x,side*1.212)
 for side in [-1,1]:A('Order',1.6*count,side*1.212,0,0,1,1,2.687/3.4)
 if roof:A(key,0,0,3.38)
def council(A,temple=False):
 for i in [-1,0,1]:
  for j in [-1,0,1]:A('Plinth',3.2*i,3.2*j,1.08)
 for side in range(4):
  a=side*pi/2
  for i in [-1,0,1]:
   u,v=around(3.2*i,-4.8,a)
   for j in range(2):
    key='ochreentry' if side==0 and not i and not j else 'Paired' if side in (0,2) else 'ashlarlight' if j else 'Grille'
    A(key,u,v,1.08+j*3.4,a)
    if key=='ochreentry':A('Leaf',u,v+.103,1.08)
   A('Cornice',u,v,7.692,a)
 if temple:
  A('Hip3x3',0,0,7.88)
  A('Pronaos',0,-7.48,-.316)
  for i in [-1,0,1]:A('Plinth',3.2*i,-6.4,1.08)
 else:
  A('Gable',0,0,7.88)
  A('Apron',0,-5.55,1.08,0,1,.5,1)
  A('Stair',0,-7.43)
  for x in [-1.22,1.22]:A('Knee',x,-4.819,.909)
def lookout(A,fallen=(1,2)):
 A('WatchDrum')
 for i in fallen:
  a=i*pi/4
  A('Rubble',5.967*sin(a),-5.967*cos(a),-.015,a)
def shelter(A):A('Trestle');A('Thatch')
