"""Turned hardware and open metal castings. Dimensions in metres."""
from math import acos, ceil, cos, hypot, pi, sin, tau
import numpy as np
from polish import circle, cut_profile

def section(profile):
 """Keep authored lands. Roll only the abrupt shoulders of a small casting."""
 points=[]
 for h,r in profile:
  if r<=0 or not np.isfinite([h,r]).all():raise ValueError('invalid casting')
  if not points or hypot(h-points[-1][0],r-points[-1][1])>1.e-6:points.append((h,r))
 if len(points)<2:raise ValueError('empty casting')
 if len(points)==2:return cut_profile(points,'iron')
 out=[points[0]]
 for left,p,right in zip(points,points[1:],points[2:]):
  h,r=p
  dx,dy=left[0]-h,left[1]-r
  u,v=right[0]-h,right[1]-r
  A,B=hypot(dx,dy),hypot(u,v)
  d=min(.0016,.23*A,.23*B,.12*r)
  if d<.00044 or -(dx*u+dy*v)>.645*A*B:
   out.append(p)
  else:
   out.extend([(h+d*dx/A,r+d*dy/A),(h+d*u/B,r+d*v/B)])
 return out+[points[-1]]

def count(radius):
 # Finer silhouette tolerance on pins. Give hand-size rolls a separate
 # budget from broad bells and fit both to actual circumferences.
 error=min(.00105,.018*radius+.00032)
 return max(11,ceil(pi/acos(1-min(.15,error/radius))))

def cast(f,m,x,y,profile,n=12,*,wall=None,lands=()):
 """Single closed skin. For a band, return its ends through the wall
 instead of capping the bore. Give it an increasing outer profile.
 For a long casting, indices in lands place chart cuts at the
 shoulders where changes of material direction hide the seam.
 """
 if m not in ('iron','bronze'):raise ValueError('expected forged metal')
 profile=list(profile)
 if (len(profile)<2 or not np.isfinite(profile).all() or min(r for _,r in profile)<=0
     or any(not 0<i<len(profile)-1 for i in lands)):
  raise ValueError('invalid casting profile')
 game=getattr(f,'profile','source')=='game';lean=getattr(f,'lean',False)
 if wall is not None:
  if not np.isfinite(wall) or wall<=0 or any(b[0]<=a[0] for a,b in zip(profile,profile[1:])) or min(r for _,r in profile)<=wall:
   raise ValueError('invalid hollow band')
 elif f.lod or (not game and not lands):
  return f.turn(m,x,y,profile,n)
 peak=max(r for _,r in profile)
 if lean:n=9
 elif f.lod:n=max(6,n//2)
 elif game:n=count(peak)
 else:n=circle(peak,n,m)
 shape=profile if f.lod or lean else section(profile) if game else cut_profile(profile,m)
 if wall is not None:
  shape=list(shape)+[(h,r-wall) for h,r in reversed(profile)]
 X,Y,Z=f.org+f.R@[x,y,profile[0][0]]
 phase=11*X+37*Y-6.7*Z
 shift=(.37+.32*sin(phase),.48+.34*cos(2.1*phase))
 rings=[]
 for h,r in shape:
  row=[]
  for i in range(n):
   a=pi*.5+i*tau/n
   amp=min(r*.007,.00045)
   R=r+amp*(.63*cos(3*a+phase+h*4)+.31*sin(5*a-phase+h*9))
   row.append((x+R*cos(a),y+R*sin(a),h))
  rings.append(row)
 if wall is not None:return f.loft(m,rings+rings[:1],shift,cap=False)
 for row,sign in [(rings[0],-1),(rings[-1],1)]:
  c=(x,y,row[0][2])
  for i in range(n):
   p=[c,row[i-1],row[i]][::sign]
   f.face(m,p,shift,[(u-x,(v-y)*sign) for u,v,h in p])
 start=0
 for i in sorted(lands):
  h,r=profile[i]
  end=min(range(len(shape)),key=lambda j:hypot(h-shape[j][0],r-shape[j][1]))
  if start<end<len(shape)-1:
   f.loft(m,rings[start:end+1],shift,cap=False)
   start=end
 f.loft(m,rings[start:],shift,cap=False)

def pin(f,m,a,b,w,rounds=8):
 """Two exposed ends. Use polish.stud where one end bears on a plate."""
 axis=np.subtract(b,a)
 length=np.linalg.norm(axis)
 if not np.isfinite([w,length]).all() or min(w,length)<=0:raise ValueError('invalid pin dimensions')
 if m not in ('bronze','iron'):raise ValueError('expected forged metal')
 if f.lod or getattr(f,'profile','source')!='game':return f.beam(m,a,b,w,rounds=rounds)
 z=axis/length
 x=np.cross([0,1,0] if abs(z[1])<.95 else [1,0,0],z)
 x/=np.linalg.norm(x)
 with f.at(*a,axes=np.stack([x,np.cross(z,x),z],1)):
  cast(f,m,0,0,[(0,w/2),(length,w/2)],rounds)

def square(f,m,p,q,width):
 """Unrolled square-section bar. Preserve the full end faces in the seat."""
 if f.lod or getattr(f,'profile','source')!='game':
  return f.beam(m,p,q,width)
 from game_light import bar
 bar(f,m,p,q,width)

def strap(f,m,x,y,z,w,d,h,bevel,*,face=-2,collar=False):
 """Rolled bar with flat punched ends. Face is the signed 1-based axis
 of the exposed side. Collars present chamfered corners around that axis.
 """
 if f.lod or getattr(f,'profile','source')!='game':
  return f.box(m,x,y,z,w,d,h,bevel)
 size=(w,d,h)
 a=abs(face)-1
 if m not in ('iron','bronze') or a not in (0,1,2) or min(size)<=0:raise ValueError('invalid strap')
 if collar:
  axis=a
  u,v=(axis+1)%3,(axis+2)%3
  U,V=size[u]/2,size[v]/2
  b=min(bevel,.62*min(U,V))
  cut=[(-U+b,-V),(U-b,-V),(U,-V+b),(U,V-b),(U-b,V),(-U+b,V),(-U,V-b),(-U,-V+b)]
 else:
  axis=max((i for i in range(3) if i!=a),key=size.__getitem__)
  u,v=3-axis-a,a
  U,V=size[u]/2,size[v]/2
  b=min(bevel,.62*min(U,V))
  sign=1 if face>0 else -1
  cut=[(-U,-V),(U,-V),(U,V-b),(U-b,V),(-U+b,V),(-U,V-b)]
  cut=[(k,sign*l)for k,l in cut]
  if (v-u)%3!=(1 if sign>0 else 2):cut.reverse()
 def coord(i,j,k):
  p=[x,y,z];p[u]+=i;p[v]+=j;p[axis]+=k
  return p
 f.loft(m,[[coord(i,j,k) for i,j in cut] for k in (-size[axis]/2,size[axis]/2)])
