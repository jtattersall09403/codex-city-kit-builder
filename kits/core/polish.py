"""Stock-specific profiles sampled before triangulation. Dimensions in metres."""
from math import sin, cos, pi, ceil, acos, sqrt, hypot, tau
from relief import lookup
import numpy as np

# Nominal exposed arris in mm, capped against thickness. A requested broader
# shoulder belongs to the authored section and is retained.
radius_mm={'wood':3.1,'stone':6.1,'hearth':4.8,'forged':1.4,'glass':.78,'fibre':2.2}
def edge(m,b,thickness):
 r=radius_mm[lookup[m]]*.001
 return min(thickness*.22,max(r,b)) if b<=r else min(b,thickness*.42)

def circle(radius,minimum,material):
 # True circle stations. Splitting the straight chord afterwards cannot
 # recover curvature. Keep radial error and highlight steps bounded separately.
 err=.00029 if lookup[material] in ('forged','glass') else .00072
 return max(minimum,12,ceil(pi/acos(max(-1.,1-err/max(radius,.0001)))),ceil(radius*tau/.035))

def archline(x,z,r,rise,material,minimum=12):
 count=max(minimum,ceil(circle(max(r,rise),2*minimum,material)/2))
 return [(x+r*cos(pi*i/count),z+rise*sin(pi*i/count)) for i in range(count+1)]

def voussoir(f,m,x,y,z,r,t,depth,a,b,rise):
 # Follow the actual intrados, with shorter courses for flatter springers.
 # Use an independent bevel along each of the exposed shoulders.
 bev=min(edge(m,.009 if lookup[m]=='stone' else 0,t),.14*depth,.156*t)
 n=max(2,ceil((b-a)*circle(max(r,rise)+t,12,m)/tau))
 rows=[];travel=[0.]
 for i in range(n+1):
  u=a+(b-a)*i/n
  e=bev*(.942+.127*sin(u*21+z)+.094*sin(u*44+x)+.071*cos(94*u-y))
  def p(j,k):return (x+(r+j)*cos(u),y+k,z+(rise+j)*sin(u))
  h=depth/2
  rows.append([p(0,-h+e),p(e,-h),p(t-e,-h),p(t,-h+e),p(t,h-e),p(t-e,h),p(e,h),p(0,h-e)])
  if i:travel.append(travel[-1]+hypot(rows[i][0][0]-rows[i-1][0][0],rows[i][0][2]-rows[i-1][0][2]))
 # The front and rear of the same voussoir share the original cutting plane.
 # Unroll the soffit and back so the stone grain does not restart on each facet.
 shift=((.731*a+.331*y)%1,(.379*b+.519*z)%1)
 for end in (rows[0][::-1],rows[-1]):f.face(m,end,shift)
 for i,(left,right) in enumerate(zip(rows,rows[1:])):
  for j in range(8):
   poly=[left[j-1],left[j],right[j],right[j-1]]
   if j in (0,4):uv=[(p[1],travel[i+k//2]) for k,p in enumerate(poly)]
   elif j in (2,6):uv=[(p[0],p[2]) for p in poly]
   else:
    uv=[(w,travel[i+k//2]) for k,w in enumerate((0,bev*1.414,bev*1.414,0))]
   f.face(m,poly,shift,uv)

def turned(f,m,x,y,profile,n,phase):
 # Shared continuous UV development for a lathe, stone shaft or iron pin.
 rings=[];travel=[0.];seed=1.132*x-2.371*y+profile[0][0]
 for j,(z,r) in enumerate(profile):
  if j:
   dz=z-profile[j-1][0];dr=r-profile[j-1][1]
   length=hypot(dz,dr)
   if length<1e-8:continue
   travel.append(travel[-1]+length)
  amp=min(.004*r,edge(m,0,max(r,.001))*.39)
  points=[]
  for i in range(n):
   a=i*tau/n+phase
   R=r+amp*(.59*cos(3*a+seed+1.93*z)+.31*cos(7*a+2.17*seed-8*z)+.2*sin(13*a+seed+16*z))
   points.append((x+R*cos(a),y+R*sin(a),z))
  rings.append(points)
 if len(rings)<2:return
 for row,s in [(rings[0],-1),(rings[-1],1)]:
  if hypot(row[0][0]-x,row[0][1]-y)<1.e-6:continue
  centre=(x,y,row[0][2])
  for i in range(n):f.face(m,[centre,row[i-1],row[i]][::s])
 for k,(p,q) in enumerate(zip(rings,rings[1:])):
  # Ring circumference at the actual section. Anchor the seam at the back.
  R=hypot(p[0][0]-x,p[0][1]-y);S=hypot(q[0][0]-x,q[0][1]-y)
  for i in range(n):
   a=(i/n-.5)*tau;b=a+tau/n
   poly=[p[i-1],p[i],q[i],q[i-1]]
   lo,hi=travel[k:k+2]
   if min(R,S)<.00001:f.face(m,poly)
   elif abs(p[0][2]-q[0][2])<.001:f.face(m,poly,uv=[v[:2] for v in poly])
   else:
    mid=(R+S)*.5
    f.face(m,poly,uv=[(a*mid,lo),(b*mid,lo),(b*mid,hi),(a*mid,hi)])

def loop(f,m,x,y,z,r,wire,phase=0):
 # Forged drop ring. No coincident caps where the two ends of the bend meet.
 steps=circle(r+wire,32,m)
 section=circle(wire,9,m)
 rings=[]
 for i in range(steps):
  t=i*tau/steps;rho=r*(1+.013*sin(3*t+phase)+.008*cos(7*t+phase*1.73))
  offset=wire*.18*cos(t*2+phase)
  w=wire*(1+.052*cos(5*t+phase)-.09*max(0,sin(t))**8)
  rings.append([(x+(rho+w*cos(u))*cos(t),y+offset-w*sin(u),z+(rho+w*cos(u))*sin(t)) for u in (j*tau/section for j in range(section))])
 for i,p in enumerate(rings):
  q=rings[(i+1)%steps]
  for j in range(section):
   poly=[p[j-1],p[j],q[j],q[j-1]][::-1]
   f.face(m,poly,uv=[(a*tau*wire/section,b*tau*r/steps) for a,b in [(j-1,i+1),(j,i+1),(j,i),(j-1,i)]])
