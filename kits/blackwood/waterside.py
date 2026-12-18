"""Recipes at a local waterline. +Y faces the quay. Rotate the whole berth for the opposite bank."""
from fabric import *
from boats import breadth,rake
def line(A,p,q):
 if p[2]<q[2]:p,q=q,p
 if abs(q[2]-p[2])<.01:raise ValueError('Use tie points at distinct heights')
 L=math.dist(p[:2],q[:2])
 if L<=.01:raise ValueError('lines must lead out')
 A('Painter',*p,atan2(q[1]-p[1],q[0]-p[0]),L/4,1,(p[2]-q[2])/.713)
def reedberth(A,craft='Canoe'):
 if craft not in ['Canoe','TailRaft']:raise ValueError('unknown inshore hull')
 c=craft=='Canoe'
 A(craft)
 r=7.236 if c else 7.342
 A('Slip',0,r,2.622,pi);A('Turn',0,r,2.622)
 import boarding
 boarding.fit(A,craft,r-6.483,.462,pi)
 for s in [-1,1]:
  u=s*(3.129 if c else 1.41)
  v=1.154 if c else .919
  A('Stake',u,v)
  line(A,[u,0 if c else .77,.502 if c else .211],[u,v,.349])
def moor(A,craft,anchors=None,pier=True):
 from compose import trader,lighter,twin
 {'twin':twin,'coaster':trader,'lighter':lighter}[craft](A)
 dock,reach,offset={'coaster':(6.002,3,-.4),'lighter':(3.943,2,.33),'twin':(4.41,2,-1.18)}[craft]
 if pier:
  for i in range(-reach,reach):
   A('Walk',offset+(i+.5)*4,dock,1.02,pi/2)
 if craft=='twin':
  points=[(x,2.198,1.104) for x in [-3.68,3.68]]
 else:
  L,B,h,ts=(8.8,2.4,1.39,[-.766,.55]) if craft=='coaster' else (6.445,1.83,.917,[-.623,.757])
  points=[(L*t,B*breadth(t)-.199,h+rake(t)+.245) for t in ts]
 if anchors is None:
  if not pier:raise ValueError('provide two measured pile points')
  anchors=[(offset+s*(reach-.5)*4,dock-1.465,1.265) for s in [-1,1]]
 if len(anchors)!=2:raise ValueError('bow and stern required')
 for p,q in zip(points,anchors):
  if p[0]*q[0]<=0 or q[1]<=p[1]:raise ValueError('crossed mooring or anchor on wrong bank')
  line(A,p,q)
def gang(A,nodes,rails=True):
 if len(nodes)<2:raise ValueError('need two centres')
 if len(set(map(tuple,nodes)))!=len(nodes):raise ValueError('junction repeated')
 for x,y in nodes:A('Turn',x,y)
 for p,q in zip(nodes,nodes[1:]):
  a=atan2(q[1]-p[1],q[0]-p[0])-pi/2
  L=math.dist(p,q);n=max(1,round((L-3.32)/4))
  w=(L-3.32)/n
  if w<2.41 or w>5.6:raise ValueError('revise spans')
  for i in range(n):
   x,y=np.add(p,around(0,1.66+(i+.5)*w,a))
   A('Ropewalk' if rails else 'Walk',x,y,0,a,1,w/4,1)
  if rails:
   for t in [1.66,L-1.66]:A('EndTie',*np.add(p,around(0,t,a)),0,a)
   ends=[1.66]+[1.66+(i+.5)*w for i in range(n)]+[L-1.66]
   for l,r in zip(ends,ends[1:]):
    A('RailCord',*np.add(p,around(0,(r+l)/2,a)),0,a,1,(r-l)/4,1)
