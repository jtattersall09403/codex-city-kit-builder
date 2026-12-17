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
 # Enough stations for the outline at arm's length. A rivet and a
 # hand-sized boss do not occupy the same number of screen pixels.
 angular=32 if radius>=.037 else 24 if radius>=.016 else 16
 return max(minimum,angular,ceil(pi/acos(max(-1.,1-err/max(radius,.0001)))),ceil(radius*tau/.035))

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

def cut_profile(profile,m):
 """Tangent cuts inside the stock. End seats and axial planes stay fixed.
 Use the section itself for fillets, before the circumferential cut.
 """
 points=[]
 for z,r in profile:
  if r<0:raise ValueError('negative radius in lathe profile')
  if not points or hypot(points[-1][0]-z,points[-1][1]-r)>1.e-7:points.append((z,r))
 if len(points)==2 and lookup[m]=='forged':
  # A sawn pin has no internal profile for the usual tangent cut. Clip
  # both exposed corners inside the envelope. Keep the full axial length,
  # broad bearing flats and a straight shank. Avoid turning a thin washer
  # into a lens or beveling a radius already cut into a longer section.
  (a,r),(b,s)=points
  if r==s and r>=.004 and b-a>=.003:
   stock=min(.13*r,.14*(b-a),.0024)
   return [(a,r-stock),(a+stock,r),(b-stock,r),(b,r-stock)]
 if len(points)<3:return points
 result=[points[0]]
 for left,p,right in zip(points,points[1:],points[2:]):
  z,r=p
  l,u=left[0]-z,left[1]-r
  h,v=right[0]-z,right[1]-r
  A,B=hypot(l,u),hypot(h,v)
  turn=acos(max(-1,min(1,-(l*h+u*v)/(A*B))))
  # Lathe beads have broad blends. A rebate or a seating shoulder
  # retains its functional land with only a narrow eased arris.
  if turn<.182 or turn>2.48 or r<.001:
   result.append(p);continue
  d=min(.463*min(A,B),.39*r,.016) if turn<.97 and l*h<0 else min(.184*min(A,B),.48*edge(m,0,2*r))
  if d<.00034:
   result.append(p);continue
  count=max(2,ceil(sqrt(d*sin(turn/2)/.00042)))
  for i in range(count+1):
   t=i/count
   a,b=d*(1-t)**2/A,d*t*t/B
   result.append((z+a*l+b*h,r+a*u+b*v))
 result.append(points[-1])
 return result

def turned(f,m,x,y,profile,n,phase):
 # Shared continuous UV development for a lathe, stone shaft or iron pin.
 profile=cut_profile(profile,m)
 rings=[];seed=1.132*x-2.371*y+profile[0][0]
 for j,(z,r) in enumerate(profile):
  if j:
   dz=z-profile[j-1][0];dr=r-profile[j-1][1]
   length=hypot(dz,dr)
   if length<1e-8:continue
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
 f.loft(m,rings,cap=False)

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

def scroll(f,m,points,width,rounds=0):
 """Draw planar strip or round stock along a smoothed open path.
 Preserves end centres, has no internal caps and unwraps along actual length.
 """
 P=np.asarray(points,float)
 if P.ndim!=2 or P.shape[1]!=3 or len(P)<2 or not np.isfinite(P).all() or width<=0:
  raise ValueError('invalid bar dimensions')
 if len(P)==2:return f.beam(m,*P,width,rounds=rounds)
 _,s,V=np.linalg.svd(P-P.mean(axis=0),full_matrices=False)
 if s[2]>.0001 or s[1]<.00001:raise ValueError('supply a non-collinear planar bending pattern')
 N=V[2]
 # Clamp end knots. Extend the first and last tangents to their seats.
 path=[P[0]]
 for j,(a,b,c) in enumerate(zip(P,P[1:],P[2:])):
  lo=a if j==0 else (a+b)/2
  hi=c if j==len(P)-3 else (b+c)/2
  l,r=b-lo,hi-b
  if min(np.linalg.norm(l),np.linalg.norm(r))<1.e-6:raise ValueError('coincident control points')
  theta=acos(np.clip((l@r)/(np.linalg.norm(l)*np.linalg.norm(r)),-1,1))
  steps=max(2,ceil(theta/.185),ceil(sqrt(np.linalg.norm(l-r)/.002)))
  for i in range(1,steps+1):
   t=i/steps
   path.append((1-t)**2*lo+2*t*(1-t)*b+t*t*hi)
 R=width/2
 if rounds:
  n=circle(R,rounds,m)
  xy=[(R*cos(i*tau/n),R*sin(i*tau/n)) for i in range(n)]
 else:
  k=R-min(edge(m,0,width),.32*R)
  xy=[(-k,-R),(k,-R),(R,-k),(R,k),(k,R),(-k,R),(-R,k),(-R,-k)]
 u=[0.]
 for j,p in enumerate(xy):u.append(u[-1]+hypot(p[0]-xy[j-1][0],p[1]-xy[j-1][1]))
 v=0.
 for i,p in enumerate(path):
  t=path[min(i+1,len(path)-1)]-path[max(i-1,0)]
  t/=np.linalg.norm(t)
  across=np.cross(t,N)
  w=1+.026*sin(69*v)+.017*cos(118*v)+.008*sin(277*v)
  ring=[p+N*x*w+across*y*(2-w) for x,y in xy]
  if i==0:f.face(m,ring[::-1])
  else:
   h=v+np.linalg.norm(p-path[i-1])
   for j in range(len(ring)):
    f.face(m,[prev[j-1],prev[j],ring[j],ring[j-1]],uv=[(u[j],v),(u[j+1],v),(u[j+1],h),(u[j],h)])
   v=h
  prev=ring
 f.face(m,ring)


def diamond(f,m,x,y,z,profile):
 # Peen the four edges of a square shank without rounding the diamond.
 # Each struck face still runs parallel to the original cutting line.
 rings=[]
 for w,h in profile:
  d=0 if f.lod else min(.00112,.134*w)
  row=[]
  for i in range(4):
   a=i*pi/2
   for tip in ((-d,d) if d else (0,)):
    row.append((x+(w-d)*cos(a)-tip*sin(a),y+(w-d)*sin(a)+tip*cos(a),z+h))
  rings.append(row)
 f.loft(m,rings)


def die_outline(section,tolerance):
 # Reduce a densely sampled, closed die without losing tight corners.
 # The error is measured in metres along each trial chord against the
 # original outline. Retain the closing station only once for Fabric.loft.
 if tolerance<=0 or len(section)<3:raise ValueError('invalid die outline')
 n=len(section)
 points=np.asarray(section,dtype=float)
 points=np.vstack([points,points[0]])
 sweep=np.arange(1,max(3,n//10+1))
 fraction=sweep[None,:]/sweep[:,None]
 result=[]
 i=0
 while i<n:
  result.append(section[i])
  steps=sweep[:n-i]
  P=points[i+steps]-points[i]
  t=fraction[:len(steps),:len(steps)]
  # Row j tests all intermediate stations from i to i+steps[j].
  delta=P[None,:,:]-t[:,:,None]*P[:,None,:]
  error=np.where(t<=1.,(delta*delta).sum(axis=2),0.).max(axis=1)
  i+=steps[error<=tolerance*tolerance][-1]
 return result
