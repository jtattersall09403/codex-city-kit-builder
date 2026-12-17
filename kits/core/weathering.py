"""Sparse losses in metres. One stamp names an exposed surface, in piece space.
Run on finished near geometry. Keep foundations, seams and passage datums clear.
Never subtract using a second, coincident surface.
"""
from dataclasses import dataclass
import random
import numpy as np
from tooling import identify, displace, smooth

@dataclass(frozen=True)
class Loss:
 material:str
 centre:tuple
 inward:tuple
 radii:tuple
 depth:float
 pitch:float=.036
 seed:int=0

 def check(self):
  from relief import lookup
  if (lookup.get(self.material)!='stone' or any(np.shape(a)!=(3,) for a in (self.centre,self.inward,self.radii))
      or not np.isfinite([*self.centre,*self.inward,*self.radii,self.depth,self.pitch]).all()
      or not np.linalg.norm(self.inward)>0 or not .008<=self.pitch<=min(self.radii)
      or not 0<self.depth<.78*min(self.radii)):raise ValueError('invalid stone loss',self)

def variant(source,make,stamps,*,budget=1400):
 """Register as a separate static. The base seed governs shape, UVs, sockets and far geometry."""
 cuts=tuple(stamps)
 if not cuts or not isinstance(budget,int) or budget<1:raise ValueError('empty erosion recipe')
 for c in cuts:c.check()
 def create(f):
  if f.faces or f.raw or f.hulls or f.sockets:raise ValueError('variant must start on empty stock')
  f.key=source
  f.r=random.Random(source)
  make(f)
  if not f.lod:f.losses=(cuts,budget)
 return create

def refine(tri,c,limit):
 # Select whole triangles where a projected footprint intersects their box.
 # Share each marked edge by position, never across UV values. Red/green
 # splits bound the propagation to the first unmarked ring of neighbours.
 p=np.array(c.centre);r=np.array(c.radii)
 for _ in range(16):
  v=tri[:,:,:3].astype(float)
  nearest=np.maximum(0,np.maximum(v.min(1)-p,p-v.max(1)))
  active=np.sum((nearest/r)**2,axis=1)<=1
  if not active.any():raise ValueError('missed stamp',c)
  _,ix=identify(v.reshape(-1,3))
  ids=ix.reshape(-1,3).astype('i8');nxt=np.roll(ids,-1,axis=1)
  edge=np.minimum(ids,nxt)*(1+ix.max())+np.maximum(ids,nxt)
  a=v[active]
  e=np.roll(a,-1,axis=1)-a
  u=(a-p)/r;d=e/r
  t=np.clip(-np.sum(u*d,axis=2)/np.maximum(1e-14,np.sum(d*d,axis=2)),0,1)
  dist=np.linalg.norm(u+t[:,:,None]*d,axis=2)
  lengths=np.linalg.norm(e,axis=2)
  long=(dist<=1)&(lengths>c.pitch*(.85+.6*dist))
  # A triangle spanning the whole brush may have three remote edges.
  # Bisect its longest side until the edge test can resolve the interior.
  missing=np.flatnonzero((dist.min(1)>1)&(lengths.max(1)>2*min(r)))
  long[missing,lengths[missing].argmax(1)]=True
  if not long.any():return tri
  mark=np.isin(edge,edge[active][long],kind='sort')
  if len(tri)+mark.sum()>limit:raise ValueError('stone loss exceeds triangle budget',c)
  bits=mark@[1,2,4]
  parts=[tri[bits==0]]
  for flag in np.unique(bits[bits>0]):
   t=tri[bits==flag]
   # Rotate so the cut edges start at AB, then BC, then CA.
   shift={1:0,2:1,4:2,3:0,6:1,5:2,7:0}[flag]
   a,b,d=np.roll(t,-shift,axis=1).transpose(1,0,2)
   ab=(a+b)*.5;bd=(b+d)*.5;da=(d+a)*.5
   if flag==7:batch=((a,ab,da),(ab,b,bd),(da,bd,d),(ab,bd,da))
   elif flag in (3,6,5):
    short=np.sum((a[:,:3]-bd[:,:3])**2,axis=1)<np.sum((d[:,:3]-ab[:,:3])**2,axis=1)
    def pick(u,v):return np.where(short[:,None],u,v)
    batch=((ab,b,bd),(a,ab,pick(bd,d)),(pick(a,ab),bd,d))
   else:batch=((a,ab,d),(ab,b,d))
   parts.extend(np.stack(q,axis=1) for q in batch)
  tri=np.concatenate(parts)
 raise ValueError('unresolved stone refinement',c)

def loss_field(points,c):
 u=(points-c.centre)/c.radii
 # A broad hollow with a stepped lip and neighbouring flakes. The zero
 # rim is compact, so neighbouring bridge joints keep their positions.
 phase=c.seed*1.813
 x,y,z=u.T
 a=2.71*x+1.81*y-3.27*z+phase
 b=6.38*z-4.25*x+2.12*y-phase*.77
 w=np.linalg.norm(u,axis=1)
 # Broad eased flake. Zero slope at the original stone. Keep gradients
 # shallow on the bevel itself to avoid folding thin transition strips.
 chip=w*(1+.048*np.sin(a)+.028*np.cos(b))
 q=np.clip(1-chip**2,0,1)
 rough=.95+.034*np.sin(b)+.014*np.sin(1.88*a-.66*b)
 depth=c.depth*rough*q*q*np.clip((1-w)*10,0,1)
 return depth[:,None]*(np.asarray(c.inward)/np.linalg.norm(c.inward))

def apply(mesh,cuts,budget):
 out=mesh.copy()
 for m in dict.fromkeys(c.material for c in cuts):
  selected=[c for c in cuts if c.material==m]
  if m not in mesh:raise ValueError('loss on absent material',m)
  src=mesh[m].reshape(-1,3,8)
  tri=src.copy()
  for c in selected:tri=refine(tri,c,len(src)+budget)
  budget-=len(tri)-len(src)
  data=tri.reshape(-1,8)
  xyz,ids=identify(data)
  field=np.zeros_like(xyz,dtype=float)
  for c in selected:
   delta=loss_field(xyz,c)
   if np.linalg.norm(delta,axis=1).max()<c.depth*.21:raise ValueError('ineffective stamp',c)
   take=np.sum(delta**2,axis=1)>np.sum(field**2,axis=1)
   field[take]=delta[take]
  prior=data[:,3:6].copy()
  moved=(field[ids]!=0).any(axis=1).reshape(-1,3).any(axis=1)
  touching=np.isin(ids,ids.reshape(-1,3)[moved])
  displace(data,field[ids],ids,limit=.48)
  smooth(data,72,ids)
  data[~touching,3:6]=prior[~touching]/np.linalg.norm(prior[~touching],axis=1)[:,None]
  out[m]=data
 return out

def block(f,m,x,y,z,width,depth,height,bevel,front,*,pitch=.046,batter=(0.,0.)):
 """Coursed solid with two exposed vertical faces and a buried rear.
 front gives the signs of the exposed x and y faces. Preserve the load bed.
 batter gives the extra radial width of the bottom and top beds in metres.
 The outer corners and the lip are quarried into the mesh before normal relief.
 """
 from math import ceil,sin,cos
 from relief import lookup
 if lookup.get(m)!='stone' or tuple(front) not in ((-1,-1),(1,-1),(-1,1),(1,1)):
  raise ValueError('expected stone and one exposed corner')
 if not .018<=pitch<=.096 or not .002<=bevel<=.17*min(width,depth,height):
  raise ValueError('invalid course dimensions')
 toe,head=batter
 if not 0<=head<=toe<=min(width,depth)*.18 or toe-head>height*.27:
  raise ValueError('unsupported course batter')
 if f.lod:
  if toe==0:return f.box(m,x,y,z,width,depth,height,bevel)
  return f.loft(m,[[(x+a*(width/2+e),y+b*(depth/2+e),z+t*height/2)
                    for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
                   for t,e in ((-1,toe),(1,head))])
 if not hasattr(f,'dressed'):f.dressed={}
 f.dressed.setdefault(m,[]).append((f.org+f.R@[x,y,z],f.R.copy(),np.array([width+2*toe,depth+2*toe,height])*.5+.006))
 sx,sy=front
 W,D,H=width/2,depth/2,height/2
 seed=float((f.org+f.R@[x,y,z])@[13.4,7.77,23.9])
 # Preserve one quarry sample for the entire block, including its lip.
 shift=((seed*.3437)%1,(seed*.7431)%1)
 # Circumferential stations. Every side starts beyond its chipped corner.
 # Follow the bedding out towards both sight faces, then return inside.
 stations=[]
 for i,(a,b) in enumerate([(-1,-1),(1,-1),(1,1),(-1,1)]):
  side=D if i%2 else W
  near=(a==sx if i%2 else b==sy)
  n=ceil((2*side-2*bevel)/pitch) if near else 1
  for j in range(n+1):
   t=j/n
   stations.append((i,a,b,t,side,near))
 N=len(stations)
 count=max(3,ceil((height-2*bevel)/pitch))
 rings=[]
 for k in range(-1,count+2):
  h=max(0,min(1,k/count))
  cap=k==-1 or k==count+1
  row=[]
  for i,a,b,t,side,near in stations:
   s=2*side*t+i*1.839
   v=h*height
   q=seed+2.47*i
   # An uneven chisel run shortens both ends independently.
   def cheek(c):
    return bevel*(1.24+.246*sin(25*v+q+c)+.196*cos(52*v+c*1.37)+.101*sin(89*v+seed+c))
   travel=cheek(1)*(1-t)+(2*side-cheek(7))*t
   edge=bevel*(1.11+.31*sin(s*22+q+6*h)+.21*cos(51*s-q)+.12*sin(82*s+q))
   # Taper the battered upper and lower lips into the central face.
   gouge=max(0.,.43*sin(s*21+v*24+seed)+.39*cos(s*38-v*16)+.29*sin(s*61+v*53+q)-.24)
   retreat=(.009*gouge if near else 0)
   if cap:
    # Keep corner cuts convex on the bed. A small chamfer remains
    # between the two inset returns even on the shortest bevel.
    retreat=bevel*.68
    travel=1.24*bevel+t*(2*side-2.48*bevel)
   w=a*(W-retreat) if i%2 else a*(W-travel)
   d=b*(D-travel) if i%2 else b*(D-retreat)
   Z=(2*h-1)*(H-(.0027*gouge if cap else edge))
   # Develop texture coordinates on the flared stone. A course keeps
   # horizontal beds and the same axis as the column and load above.
   spread=head+(toe-head)*(.5-Z/height)
   row.append((x+w*(1+spread/W),y+d*(1+spread/D),z+Z))
  rings.append(row)
 # Stitch sparser middle rows to the two detailed bevels. Every sampled
 # corner remains on both neighbouring panels, even across a UV seam.
 masks=[]
 for k in range(len(rings)):
  keep=[]
  for j,(i,a,b,t,side,near) in enumerate(stations):
   if k<=1 or k>=len(rings)-2 or t in (0,1) or j%2==0:keep.append(j)
  masks.append(keep)
 for k,(last,row) in enumerate(zip(rings,rings[1:])):
  l,h=masks[k],masks[k+1]
  left=right=0
  while left<len(l) or right<len(h):
   j,r=l[left%len(l)],h[right%len(h)]
   a=l[left+1] if left+1<len(l) else N if left<len(l) else N+1
   b=h[right+1] if right+1<len(h) else N if right<len(h) else N+1
   p=[last[j]]
   if a<=b:p.append(last[a%N]);left+=1
   if b<=a:p.append(row[b%N]);right+=1
   p.append(row[r])
   if stations[j][0]==stations[min(a,b)%N][0]:
    axis=stations[j][0]%2
    uv=[(v[axis],v[2]) for v in p]
   else:
    sa,sb=stations[min(a,b)%N][1:3]
    uv=[((v[0]*sb-v[1]*sa)*.70710678,v[2]) for v in p]
   f.face(m,p,shift,uv=uv)
 for row,sign in ((rings[0],-1),(rings[-1],1)):
  for j in range(N):
   tri=[(x,y,z+sign*H),row[j-1],row[j]][::sign]
   f.face(m,tri,shift,uv=[p[:2] for p in tri])

def soften(mesh,dressed):
 # Round over the tool marks on the dressed stones. Leave neighbouring
 # masonry in the same material with its original normal treatment.
 for m,slabs in dressed.items():
  if m not in mesh:continue
  v=mesh[m]
  xyz=v[:,:3].reshape(-1,3,3).mean(axis=1)
  selected=np.zeros(len(xyz),bool)
  for centre,rotation,half in slabs:
   selected|=(np.abs((xyz-centre)@rotation)<=half).all(axis=1)
  selected=selected.repeat(3)
  if np.any(selected):
   stock=v[selected]
   # The ordinary hard-edge cutoff can keep a single corner normal
   # isolated on a flake. Fit one common normal if every incident face
   # still faces it. A cusp with no safe common direction stays split.
   pts,ids=identify(stock)
   p=stock[:,:3].astype(float).reshape(-1,3,3)
   a=np.roll(p,-1,axis=1)-p;b=np.roll(p,1,axis=1)-p
   n=np.cross(a,b);length=np.linalg.norm(n,axis=2)
   weight=np.arctan2(length,np.sum(a*b,axis=2))
   n=(n/np.maximum(1e-16,length[:,:,None])).reshape(-1,3)
   avg=np.zeros_like(pts,dtype=float)
   np.add.at(avg,ids,n*weight.reshape(-1,1))
   avg/=np.maximum(1e-16,np.linalg.norm(avg,axis=1)[:,None])
   # Pull shallow outliers towards the least represented face at
   # the weld, without changing positions or introducing any UV weld.
   for _ in range(4):
    dot=np.sum(n*avg[ids],axis=1)
    if dot.min()>.48:break
    np.add.at(avg,ids,n*np.maximum(.49-dot,0)[:,None])
    avg/=np.maximum(1e-16,np.linalg.norm(avg,axis=1)[:,None])
   ok=np.ones(len(pts),bool)
   ok[ids[np.sum(n*avg[ids],axis=1)<.33]]=False
   stock[ok[ids],3:6]=avg[ids[ok[ids]]]
   v[selected,3:6]=stock[:,3:6]


def silt_line(f,half_width,face,seed):
 # Local +Y is out. Settle sediment against the exposed toe, with a
 # feathered floor contact and a rolled lip keyed into the stone.
 if f.lod:return
 from math import cos,sin,ceil,pi
 n=ceil(2*half_width/.029)
 for i in range(n+1):
  t=i/n;x=(2*t-1)*half_width
  a=x*23+seed
  wet=.44+.26*sin(a)+.19*sin(x*37+seed*3)+.08*cos(93*x+seed)
  band=sin(pi*t)**.61*max(0,wet)
  z=.007+.071*band+.009*sin(137*x+seed)
  reach=.004+.057*band
  row=[(x,face-.015,z+.006),(x,face+reach*.19,z*.81),(x,face+reach*.72,z*.32),(x,face+reach,-.012)]
  if i:
   for j in range(3):
    v=[prev[j],row[j],row[j+1],prev[j+1]]
    f.face('earth',v,uv=[(u,v-w) for u,v,w in v])
  prev=row
