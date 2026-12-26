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

def archline(x,z,r,rise,material,minimum=12,lean=False):
 count=9 if lean else max(minimum,ceil(circle(max(r,rise),2*minimum,material)/2))
 return [(x+r*cos(pi*i/count),z+rise*sin(pi*i/count)) for i in range(count+1)]

def voussoir(f,m,x,y,z,r,t,depth,a,b,rise):
 # Follow the actual intrados, with shorter courses for flatter springers.
 # Use an independent bevel along each of the exposed shoulders.
 bev=min(edge(m,.009 if lookup[m]=='stone' else 0,t),.14*depth,.156*t)
 n=max(2,ceil((b-a)*circle(max(r,rise)+t,12,m)/tau))
 if getattr(f,'profile','source')=='game' and lookup[m]=='stone':
  # The bevel remains real. Cap the chord error at four millimetres.
  n=max(1,ceil(abs(b-a)*((max(r,rise)+t)/.032)**.5))
 lean=getattr(f,'lean',False)
 if lean:n=max(1,ceil(abs(b-a)/.42));bev=0.
 rows=[];travel=[0.]
 for i in range(n+1):
  u=a+(b-a)*i/n
  e=bev*(.942+.127*sin(u*21+z)+.094*sin(u*44+x)+.071*cos(94*u-y))
  def p(j,k):return (x+(r+j)*cos(u),y+k,z+(rise+j)*sin(u))
  h=depth/2
  rows.append([p(0,-h),p(t,-h),p(t,h),p(0,h)] if lean else [p(0,-h+e),p(e,-h),p(t-e,-h),p(t,-h+e),p(t,h-e),p(t-e,h),p(e,h),p(0,h-e)])
  if i:travel.append(travel[-1]+hypot(rows[i][0][0]-rows[i-1][0][0],rows[i][0][2]-rows[i-1][0][2]))
 # The front and rear of the same voussoir share the original cutting plane.
 # Unroll the soffit and back so the stone grain does not restart on each facet.
 shift=((.731*a+.331*y)%1,(.379*b+.519*z)%1)
 for end in (rows[0][::-1],rows[-1]):f.face(m,end,shift)
 for i,(left,right) in enumerate(zip(rows,rows[1:])):
  for j in range(len(left)):
   poly=[left[j-1],left[j],right[j],right[j-1]]
   if lean:f.face(m,poly,shift,[(p[0],p[2]) if j%2 else (p[1],travel[i+k//2]) for k,p in enumerate(poly)]);continue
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

def spike_profile(profile):
 """Short tapered iron fixings only. Keep both bearing planes and reject
 straight pins, deep tapers, stepped shoulders and re-entrant profiles.
 """
 if len(profile) not in (2,3):return None
 h=profile[-1][0]-profile[0][0]
 peak=max(r for _,r in profile)
 if (not .009<=h<=.035 or not .006<=peak<=.022 or min(r for _,r in profile)<.5*peak or
     any(z1-z<.002 for (z,_),(z1,_) in zip(profile,profile[1:]))):return None
 if len(profile)==2:
  return profile if profile[0][1]>profile[1][1] else None
 if not profile[0][1]<peak>profile[2][1]:return None
 cut=cut_profile(profile,'iron')
 if len(cut)!=5:return None
 # Approximate the three-point round by the two tangent lines and
 # their middle chord. Retain 55% of each tangent cut so the rolled
 # shoulder remains inside the original corner on both sides.
 def shoulder(p):
  return tuple(.55*u+.45*v for u,v in zip(p,profile[1]))
 return [cut[0],shoulder(cut[1]),shoulder(cut[3]),cut[-1]]

def peened_spike(f,x,y,profile,n,phase):
 """A broad rolled shoulder under a shallow hammer face. Use finer
 stations at the visible lip than at the seat and top of the die.
 """
 X,Y,Z=f.org+f.R@[x,y,profile[0][0]]
 seed=13.13*X-29.73*Y+17.68*Z
 top,r=profile[-1];height=top-profile[0][0]
 scale=min((.104 if len(profile)==2 else .145)*r,.131*height,.0026)
 if len(profile)==2:
  # Keep the taper straight up to the last hammer stroke.
  R=r+scale*(profile[0][1]-r)/height
  profile=[profile[0],(top-scale,R),(top,r-.68*scale)]
 N=max(16,n)
 skip=2 if n*2<=N and N%2==0 else 1
 rings=[]
 for j,(z,radius) in enumerate(profile):
  row=[]
  for i in range(N):
   a=i*tau/N+phase
   wave=.49*sin(3*a+seed)+.28*cos(5*a-2.31*seed)+.23*sin(7*a+.46*seed)
   slope=cos(a+.81*seed)
   dx=height*.009*wave
   if not j:h,R=z,radius
   elif j==len(profile)-1:
    h=top-scale*(.274+.12*wave+.076*slope)
    R=radius+scale*(.38*wave-.12*slope)
   else:
    h=z+scale*(.204*wave+.093*slope)
    R=radius+dx
   row.append((x+R*cos(a),y+R*sin(a),h))
  rings.append(row)
 tip=(x,y,top)
 # Keep the butt hard. Roll the struck face through the change of slope.
 rolled_normals(f,'iron',rings+[[tip]*N])
 # Develop one continuous chart from impact to seat. A seam around
 # the shoulder would cut straight through its broadest highlight.
 outer=np.array(rings)
 uv=outer[:,:,:2]-tip[:2]
 lengths=np.linalg.norm(np.diff(outer,axis=0),axis=2)
 reach=np.vstack([lengths,np.linalg.norm(outer[-1]-tip,axis=1)])[::-1].cumsum(0)[::-1]
 uv*=((reach/np.linalg.norm(uv,axis=2))[:,:,None])
 # Keep the die impression wholly inside one half-float repeat.
 # Otherwise per-triangle recentering splits a smooth tangent fan.
 def stripe(u):
  return .5+float(np.copysign(max(.078,abs(u)),u))
 shift=(stripe(.414*sin(seed*1.31)),stripe(.414*cos(seed*1.57)))
 def face(*keys):
  p=[rings[j][i%N] for j,i in keys]
  f.face('iron',p,shift,[uv[j,i%N] for j,i in keys])
 for i in range(0,N,skip):
  h=i+skip
  f.face('iron',[rings[0][h%N],rings[0][i],(x,y,profile[0][0])])
  if skip==2:
   face((0,i),(0,h),(1,i+1))
   face((0,i),(1,i+1),(1,i))
   face((0,h),(1,h),(1,i+1))
  else:face((0,i),(0,h),(1,h),(1,i))
  j=len(profile)-2
  if skip==2:
   face((j,i),(j,i+1),(j+1,i))
   face((j,i+1),(j+1,h),(j+1,i))
   face((j,i+1),(j,h),(j+1,h))
  else:face((j,i),(j,h),(j+1,h),(j+1,i))
  f.face('iron',[rings[-1][i],rings[-1][h%N],tip],shift,
         [uv[-1,i],uv[-1,h%N],(0,0)])
 for j in range(1,len(profile)-2):
  for i in range(N):face((j,i),(j,i+1),(j+1,i+1),(j+1,i))


def _binding_strips(f,profile,rings):
 """Keep the seats and crest of a convex cord wrap at their original cuts.

 Measure chord error in the axial section. Keep every other station at
 minimum, with additional cuts near abrupt changes in slope. Develop the
 unshortened surface first so the braid still meets the same points.
 """
 if len(profile)<7 or len(profile)!=len(rings):return False
 z,r=zip(*profile)
 if abs(r[-1]-r[0])>1.e-8 or min(r)<=0 or max(r)>1.25*r[0]:return False
 if any(a>=b for a,b in zip(z,z[1:])):return False
 slope=[(v-u)/(b-a) for a,b,u,v in zip(z,z[1:],r,r[1:])]
 if any(a<b-1.e-8 for a,b in zip(slope,slope[1:])):return False
 crest=max(r)
 if crest<=r[0]:return False
 error=min(.00055,.055*(crest-r[0]))
 keep=[0]
 for i in range(1,len(r)-1):
  t=(z[i]-z[i-1])/(z[i+1]-z[i-1])
  miss=r[i]-((1-t)*r[i-1]+t*r[i+1])
  if i in (1,len(r)-2) or keep[-1]!=i-1 or r[i]==crest or miss>error:
   keep.append(i)
 keep.append(len(r)-1)
 if len(keep)==len(r):return False
 from development import panels
 from itertools import repeat
 def join(rows):
  bands=rows.reshape(len(r)-1,-1,4,3)
  bottom=bands[keep[:-1],:,:2]
  top=bands[np.asarray(keep[1:])-1,:,2:]
  return np.concatenate((bottom,top),axis=2).reshape(-1,4,3)
 p,q=map(join,panels(rings))
 f.faces['cord'].extend(zip(p@f.R.T+f.org,q,repeat((0,0))))
 return True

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
 if m=='cord' and getattr(f,'profile','source')=='game' and _binding_strips(f,profile,rings):return
 f.loft(m,rings,cap=False)

def curl_stations(path):
 # Distribute stations continuously. Greedy reduction strands a short final
 # segment and can starve one side of the turn where the radius changes.
 p=np.asarray(path)
 d=np.diff(p,axis=0)
 length=np.linalg.norm(d,axis=1)
 d/=length[:,None]
 turn=np.arccos(np.clip((d[:-1]*d[1:]).sum(1),-1,1))
 angle=.5*(np.r_[0.,turn]+np.r_[turn,0.])
 # Approximate circular sagitta length * turn / 8. Also constrain the
 # tight toe by turning angle, and avoid coincident knots on straight spans.
 step=np.maximum(np.sqrt(length*angle/(8*.00082)),angle/.36)
 station=np.r_[0.,np.maximum(step,length/.082).cumsum()]
 cuts=np.linspace(0,station[-1],max(2,ceil(station[-1]))+1)
 return list(np.array([np.interp(cuts,station,axis) for axis in p.T]).T)

def rolled_normals(f,m,rings,*,square=False):
 """Roll the highlights across the wire. Leave each end land hard.
 Smooth before burial, after displacement. Preserve bar flats on square cuts.
 """
 guides=vars(f).setdefault('_rolled',{})
 if not guides:
  def apply(material,before,rows):
   if material not in guides:return
   from tooling import identify,smooth
   cuts=guides[material]
   tags=np.concatenate([p.reshape(-1,3) for p,s in cuts])
   pos=before.reshape(-1,3).astype('f')
   xyz,ids=identify(np.concatenate([tags,pos]))
   labels=np.zeros(len(xyz),dtype='i')
   marks=np.concatenate([np.repeat(np.arange(1,len(p)+1)*(-1 if s else 1),p.shape[1]) for p,s in cuts])
   labels[ids[:len(tags)]]=marks
   corners=labels[ids[len(tags):]].reshape(-1,3)
   use=np.all(corners!=0,axis=1)&(np.ptp(corners,axis=1)>0)
   if not use.any():return
   rolled=rows.reshape(-1,3,8)[use].reshape(-1,8).copy()
   p=rolled[:,:3].reshape(-1,3,3).astype(float)
   area=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
   area/=np.maximum(np.linalg.norm(area,axis=1,keepdims=True),1.e-12)
   original=rolled[:,3:6].copy()
   rolled[:,3:6]=np.repeat(area,3,axis=0)
   smooth(rolled,124.)
   # One steep triangle at a tight toe may hit the hard-normal guard
   # alone. Accept a shared compromise only when every face still clears it.
   idx=ids[len(tags):].reshape(-1,3)[use].ravel()
   n=rolled[:,3:6]
   ref=np.empty((len(xyz),3),dtype='f')
   ref[idx]=n
   split=np.any(ref[idx]!=n,axis=1)&(corners[use].ravel()>0)
   for k in np.unique(idx[split]):
    mask=idx==k
    mean=n[mask].mean(0)
    mean/=max(np.linalg.norm(mean),1.e-12)
    if np.min(area[np.flatnonzero(mask)//3]@mean)>.67:n[mask]=mean
   blend=np.where(corners[use].reshape(-1,1)<0,.46,1.)
   n=(1-blend)*original+blend*rolled[:,3:6]
   n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1.e-12)
   rows.reshape(-1,3,8)[use,:,3:6]=n.reshape(-1,3,3)
  vars(f).setdefault('normal_guides',[]).append(apply)
 points=np.asarray(rings)@f.R.T+f.org
 guides.setdefault(m,[]).append((points.astype('f'),square))

def loop(f,m,x,y,z,r,wire,phase=0,*,distant=False):
 # Forged drop ring. No coincident caps where the two ends of the bend meet.
 steps=circle(r+wire,32,m)
 section=circle(wire,9,m)
 roll=False
 if getattr(f,'profile','source')=='game' and lookup[m]=='forged':
  # Circumference error and wire error are independent. Leave enough
  # sides to share corner normals as the loop turns over both axes.
  steps=max(18,ceil(pi/acos(1-min(.0008/(r+wire),1.))))
  section=max(10,ceil(pi/acos(1-min(.00052/wire,1.))))
  if wire<=.0075 and r<=.10:
   steps=max(22,ceil(pi/acos(1-min(.00059/(r+wire),1.))))
   # Trade transverse sides for a smoother silhouette in the bend plane.
   section=6
   roll=True
 if getattr(f,'lean',False):steps,section,roll=(10 if r<.045 else 12 if r<.12 else 16),4 if wire<.02 else 6,True
 if distant and f.lod:
  # Preserve the full inside and outside diameters of small forged pulls.
  # Sixteen stations keep the 69 mm outer radius within 1.4 mm.
  steps=max(16,ceil(pi/acos(1-min(.0014/(r+wire),1.))))
  section=4
  roll=True
 rings=[]
 for i in range(steps):
  t=i*tau/steps;rho=r*(1+.013*sin(3*t+phase)+.008*cos(7*t+phase*1.73))
  offset=wire*.18*cos(t*2+phase)
  w=wire*(1+.052*cos(5*t+phase)-.09*max(0,sin(t))**8)
  rings.append([(x+(rho+w*cos(u))*cos(t),y+offset-w*sin(u),z+(rho+w*cos(u))*sin(t)) for u in (j*tau/section for j in range(section))])
 if roll:rolled_normals(f,m,rings)
 for i,p in enumerate(rings):
  q=rings[(i+1)%steps]
  for j in range(section):
   poly=[p[j-1],p[j],q[j],q[j-1]][::-1]
   f.face(m,poly,uv=[(a*tau*wire/section,b*tau*r/steps) for a,b in [(j-1,i+1),(j,i+1),(j,i),(j-1,i)]])

def scroll(f,m,points,width,rounds=0):
 """Draw planar strip or round stock along a smoothed open path.
 Preserves end centres, has no internal caps and unwraps along actual length.
 """
 P=np.asarray(points,float);lean=getattr(f,'lean',False)
 if P.ndim!=2 or P.shape[1]!=3 or len(P)<2 or not np.isfinite(P).all() or width<=0:
  raise ValueError('invalid bar dimensions')
 if len(P)==2:return f.beam(m,*P,width,rounds=rounds)
 _,s,V=np.linalg.svd(P-P.mean(axis=0),full_matrices=False)
 if s[2]>.0001 or s[1]<.00001:raise ValueError('supply a non-collinear planar bending pattern')
 N=V[2]
 # Clamp end knots. Extend the first and last tangents to their seats.
 forged=getattr(f,'profile','source')=='game' and lookup[m]=='forged'
 narrow=forged and not rounds and (width<=.017 or lean)
 curl=False
 if narrow and len(P)>7 and not lean:
  # Long, curled grille ends have a rolled edge on both faces. Keep the
  # hard square section of shallow bows and bent structural straps.
  dirs=np.diff(P,axis=0)
  dirs/=np.maximum(np.linalg.norm(dirs,axis=1,keepdims=True),1.e-12)
  curl=np.arccos(np.clip((dirs[1:]*dirs[:-1]).sum(1),-1,1)).sum()>1.5*pi
 path=[P[0]]
 for j,(a,b,c) in enumerate(zip(P,P[1:],P[2:])):
  lo=a if j==0 else (a+b)/2
  hi=c if j==len(P)-3 else (b+c)/2
  l,r=b-lo,hi-b
  if min(np.linalg.norm(l),np.linalg.norm(r))<1.e-6:raise ValueError('coincident control points')
  theta=acos(np.clip((l@r)/(np.linalg.norm(l)*np.linalg.norm(r)),-1,1))
  steps=max(2,ceil(theta/(.068 if curl else .185)),ceil(sqrt(np.linalg.norm(l-r)/.002)))
  for i in range(1,steps+1):
   t=i/steps
   path.append((1-t)**2*lo+2*t*(1-t)*b+t*t*hi)
 if lean:
  from fabric import lean_path
  path=list(lean_path(path,max(.003,.22*width)))
 elif curl:path=curl_stations(path)
 elif forged:path=bent_stations(path,.00148 if narrow else .00068)
 R=width/2
 if rounds:
  n=circle(R,rounds,m) if not lean else 5 if R<.02 else 6
  xy=[(R*cos(i*tau/n),R*sin(i*tau/n)) for i in range(n)]
 elif narrow:
  # A light grille is drawn from a solid square bar. Keep both opposing
  # bearing faces, the raised bent edges and one chart around the strip.
  xy=[(-R,-R),(R,-R),(R,R),(-R,R)]
  if curl:
   k=.67*R
   xy=[(-R,-k),(0.,-R),(R,-k),(R,k),(0.,R),(-R,k)]
   # Ease the exposed tip. Keep the end centre fixed.
   run=path[-1]-path[-2]
   path.insert(-1,path[-1]-run*min(.42,R*.45/np.linalg.norm(run)))
 else:
  k=R-min(edge(m,0,width),.32*R)
  xy=[(-k,-R),(k,-R),(R,-k),(R,k),(k,R),(-k,R),(-R,k),(-R,-k)]
 u=[0.]
 for j,p in enumerate(xy):u.append(u[-1]+hypot(p[0]-xy[j-1][0],p[1]-xy[j-1][1]))
 v=0.;skin=[]
 for i,p in enumerate(path):
  t=path[min(i+1,len(path)-1)]-path[max(i-1,0)]
  t/=np.linalg.norm(t)
  across=np.cross(t,N)
  w=1+.026*sin(69*v)+.017*cos(118*v)+.008*sin(277*v)
  ring=[p+N*x*w+across*y*(2-w) for x,y in xy]
  if lean and rounds:skin.append(ring)
  if curl:
   if i==len(path)-1:ring=[p+.746*(q-p) for q in ring]
   skin.append(ring)
  if i==0:f.face(m,ring[::-1])
  else:
   h=v+np.linalg.norm(p-path[i-1])
   for j in range(len(ring)):
    f.face(m,[prev[j-1],prev[j],ring[j],ring[j-1]],uv=[(u[j],v),(u[j+1],v),(u[j+1],h),(u[j],h)])
   v=h
  prev=ring
 f.face(m,ring)
 if skin:rolled_normals(f,m,skin)


def diamond(f,m,x,y,z,profile):
 # Peen the four edges of a square shank without rounding the diamond.
 # Each struck face still runs parallel to the original cutting line.
 if getattr(f,'lean',False):
  # A peened pin is a hand's width of light on a grate: four faces to a point.
  w=max(p[0] for p in profile);top=z+profile[-1][1]+.002;ring=[(x+w*cos(i*pi/2),y+w*sin(i*pi/2),z) for i in range(4)]
  for i in range(4):f.face(m,[ring[i-1],ring[i],(x,y,top)])
  return
 rings=[]
 for w,h in profile:
  d=0 if f.lod else min(.00112,.134*w)
  row=[]
  for i in range(4):
   a=i*pi/2
   for tip in ((-d,d) if d else (0,)):
    row.append((x+(w-d)*cos(a)-tip*sin(a),y+(w-d)*sin(a)+tip*cos(a),z+h))
  rings.append(row)
 if f.lod:f.loft(m,rings)
 else:die_face(f,m,rings)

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

def nail(f,m,x,y,z0,z1,r0,r1,a=0.):
 """A nail head at game cost: five sides and a flat top on one chart, closed below where it sits in the wood."""
 ring=lambda r,z:[(x+r*cos(i*tau/5+a),y+r*sin(i*tau/5+a),z) for i in range(5)]
 low,top=ring(r0,z0),ring(r1,z1);X,Y,Z=f.org+f.R@[x,y,z0];seed=13.13*X-29.73*Y+17.68*Z
 if getattr(f,'lean',False):
  # A few pixels of light on a board: four faces to a point.
  q=[(x+r0*cos(i*pi/2+a),y+r0*sin(i*pi/2+a),z0) for i in range(4)]
  for i in range(4):f.face(m,[q[i-1],q[i],(x,y,z1)])
  return
 shift=(.5+.414*sin(seed*1.31),.5+.414*cos(seed*1.57));reach=r1+np.hypot(r0-r1,z1-z0)
 flat=lambda r:[(r*cos(i*tau/5+a),r*sin(i*tau/5+a)) for i in range(5)]
 u,v=flat(reach),flat(r1)
 for i in range(5):
  f.face(m,[low[i],low[i-1],(x,y,z0)],shift,[u[i],u[i-1],(0,0)])
  f.face(m,[low[i-1],low[i],top[i],top[i-1]],shift,[u[i-1],u[i],v[i],v[i-1]])
  f.face(m,[top[i-1],top[i],(x,y,z1)],shift,[v[i-1],v[i],(0,0)])


def die_face(f,m,rings,tip=None):
 """Dress the head in one chart. The radial cut belongs on the shank,
 never across a struck face. Preserve a separate, flat bearing on the back.
 """
 x,y,z=np.mean(rings[0],axis=0)
 # A beam in its own frame always starts at X=Y=0. Sample the sheet in
 # piece coordinates to give every pin a stable, distinct patch of stock.
 X,Y,Z=f.org+f.R@[x,y,z]
 seed=13.13*X-29.73*Y+17.68*Z
 shift=(.5+.414*sin(seed*1.31),.5+.414*cos(seed*1.57))
 f.loft(m,rings[:2],shift,cap=False)
 if tip is None:f.face(m,rings[0][::-1],shift)
 else:
  for i,p in enumerate(rings[0]):f.face(m,[p,rings[0][i-1],(x,y,z)],shift)
 # Accumulate slant length towards the outer rim. Blend with projection
 # so the width across the rolled edge does not swallow the die corners.
 centre=np.array(tip if tip is not None else np.mean(rings[-1],axis=0))
 row=np.asarray(rings[1:])
 xy=row[:,:,:2]-centre[:2]
 radius=np.linalg.norm(xy,axis=2)
 travel=np.linalg.norm(np.diff(row,axis=0),axis=2)
 reach=np.vstack([travel,np.linalg.norm(row[-1]-centre,axis=1)])[::-1].cumsum(0)[::-1]
 uv=xy*(.30+.70*reach/radius)[:,:,None]
 for j,(a,b) in enumerate(zip(row,row[1:])):
  A,B=uv[j:j+2]
  for i in range(len(a)):
   f.face(m,[a[i-1],a[i],b[i],b[i-1]],shift,[A[i-1],A[i],B[i],B[i-1]])
 if tip is None:return f.face(m,row[-1],shift,uv[-1])
 for i,p in enumerate(row[-1]):
  f.face(m,[row[-1,i-1],p,centre],shift,[uv[-1,i-1],uv[-1,i],(0,0)])

def stud(f,m,a,b,w,rounds=8,*,compact=False):
 """Seated iron or bronze pin. Embed A in the plate, upset the head at B.
 Use a regular turned bar for a pin that needs both ends out of the seat.
 """
 axis=np.subtract(b,a)
 length=np.linalg.norm(axis)
 if m not in ('iron','bronze') or min(w,length)<=0 or not np.isfinite([w,length]).all():
  raise ValueError('invalid seated pin')
 if f.lod:return f.beam(m,a,b,w,rounds=rounds)
 if getattr(f,'lean',False):
  p,h,axes=f._beam_frame(a,b);n=5 if w<.045 else 7 if w<.09 else 9
  with f.at(*p,axes=axes):
   if w<.045:return nail(f,m,0,0,0,h,w/2,.4*w,pi/4)
   ring=lambda r,t:[(r*cos(i*tau/n),r*sin(i*tau/n),t) for i in range(n)];rows=[ring(w/2,0),ring(w/2,h*.6),ring(w*.36,h)][:3] if n>5 else [ring(w/2,0),ring(w*.4,h)]
   f.loft(m,rows,cap=False,wrap=False);f.face(m,rows[-1])
  return
 z=axis/length
 x=np.cross([0,1,0] if abs(z[1])<.95 else [1,0,0],z)
 x/=np.linalg.norm(x)
 r=w/2
 if compact and r<=.022 and getattr(f,'profile','source')=='game':
  # A nail among hundreds: five sides, a shoulder and a flat head.
  with f.at(*a,axes=np.stack([x,np.cross(z,x),z],1)):
   nail(f,m,0,0,0,length,r,.8*r)
  return
 game=getattr(f,'profile','source')=='game'
 n=max(rounds,9 if r<=.0105 else 10 if r<=.016 else 12 if r<=.024 else 14) if game else circle(r,rounds,m)
 if game and compact:n=max(rounds,8 if r<=.0105 else 10)
 depth=min(.30*r,.41*length,.008)
 with f.at(*a,axes=np.stack([x,np.cross(z,x),z],1)):
  X,Y,Z=f.org
  seed=13.13*X-29.73*Y+17.68*Z
  rings=[[] for _ in range(4)]
  for i in range(n):
   t=i*tau/n
   wave=.55*sin(3*t+seed)+.32*cos(5*t-2.31*seed)+.13*sin(7*t+.46*seed)
   tilt=cos(t+.81*seed)
   R=r*(.986+.013*wave)
   d=depth*(1+.125*wave+.084*tilt)
   crown=depth*(.17+.038*wave-.064*tilt)
   # Reallocate the buried bevel to the rolled lip without adding rings.
   for row,(radius,h) in zip(rings,((r,0),(R,length-d),(R-.23*d,length-.531*d),(R-.787*d,length-crown))):
    row.append((radius*cos(t),radius*sin(t),h))
  if game and compact:rings.pop(2)
  die_face(f,m,rings,(0,0,length))


def bent_stations(path,limit=.00068):
 # Keep the feet fixed. On an already smooth centreline take only the
 # chords within the gauge tolerance and the permitted total turn.
 points=np.asarray(path)
 seg=np.diff(points,axis=0)
 seg/=np.linalg.norm(seg,axis=1,keepdims=True)
 turn=np.r_[0.,np.arccos(np.clip((seg[:-1]*seg[1:]).sum(1),-1.,1.)).cumsum()]
 result=[points[0]]
 a=0
 while a+1<len(points):
  b=a+1
  while b+1<len(points) and turn[b]-turn[a]<(.46 if limit>.001 else .378):
   chord=points[b+1]-points[a]
   length=np.linalg.norm(chord)
   if length<1.e-7:break
   offsets=points[a+1:b+1]-points[a]
   along=np.clip(offsets@chord/length**2,0,1)
   if np.linalg.norm(offsets-along[:,None]*chord,axis=1).max()>limit:break
   b+=1
  result.append(points[b]);a=b
 return result


def iron_arch(f,m,x,y,z,r,t,d,rise):
 # A continuous rolled strip with bent arrises. Retain the outer gauge,
 # bearing feet and elliptical intrados. Do not divide an iron bow into
 # masonry voussoirs, with two new end plates at every subdivision.
 bev=min(.00162,.184*t,.17*d)
 radius=max(r,rise)+t
 thin=t<=.023 and d<=.038
 limit=.00065 if thin else .0008
 n=max(12,ceil(.5*pi/acos(1-min(limit/radius,1.))))
 rings=[]
 h=d/2
 for i in range(n+1):
  angle=i*pi/n
  e=bev*(1.+.13*sin(9*angle+x+z))
  row=[(0,-h+e),(e,-h),(t-e,-h),(t,-h+e),(t,h-e),(t-e,h),(e,h),(0,h-e)]
  if thin:row=[(0,-h),(t,-h),(t,h),(0,h)]
  rings.append([(x+(r+j)*cos(angle),y+k,z+(rise+j)*sin(angle)) for j,k in row])
 if thin:rolled_normals(f,m,rings,square=True)
 f.loft(m,rings,wrap=True)

def band(f,m,x,y,z,w,d,h,bevel):
 # A collar driven over a grille bar has a drawn octagonal body with
 # flat punched ends. Keep the chamfers on the four long arrises.
 if f.lod or getattr(f,'profile','source')!='game':
  return f.box(m,x,y,z,w,d,h,bevel)
 b=min(bevel,.32*min(w,d))
 u,v=w/2,d/2
 xy=[(u-b,v),(-u+b,v),(-u,v-b),(-u,-v+b),(-u+b,-v),(u-b,-v),(u,-v+b),(u,v-b)]
 f.loft(m,[[(x+i,y+j,z+k) for i,j in xy] for k in (-h/2,h/2)],((x+.71*y)%1,(z+.36*x)%1))
