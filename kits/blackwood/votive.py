"""Low stone relief. Draw in millimetres on the face, x to the viewer's right.
The curved strokes produce heights on ONE continuous surface with a sunk rim.
"""
import numpy as np
from math import pi
from scipy.ndimage import gaussian_filter
from scipy.interpolate import CubicSpline
from scipy.spatial import Delaunay, cKDTree

class Tablet:
 def __init__(self):
  self.axis=np.arange(-560,561,4,dtype=float)
  self.y,self.x=np.meshgrid(self.axis,self.axis,indexing='ij')
  self.h=np.zeros_like(self.x)
  self.r=np.hypot(self.x,self.y)
 def flute(self,points,height,*,cut=False):
  # Vary the width continuously along an actual curve, including the tip.
  v=np.array(points,float);t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(v[:,:2],axis=0),axis=1))]
  curve=CubicSpline(t,v,bc_type='natural')(np.linspace(0,t[-1],int(t[-1]/2)+2))
  rad=curve[:,2].clip(1,None)
  xmin,ymin=np.min(curve[:,:2]-rad[:,None],axis=0)
  xmax,ymax=np.max(curve[:,:2]+rad[:,None],axis=0)
  sec=tuple(slice(np.searchsorted(self.axis,a),np.searchsorted(self.axis,b)+1) for a,b in [(ymin,ymax),(xmin,xmax)])
  pts=np.column_stack((self.x[sec].ravel(),self.y[sec].ravel()))
  d,idx=cKDTree(curve[:,:2]).query(pts)
  q=np.clip(1-(d/rad[idx])**2,0,1).reshape(self.h[sec].shape)
  if cut:self.h[sec]-=height*q**1.36
  else:self.h[sec]=np.maximum(self.h[sec],height*q**.57)
 def line(self,points,height):
  self.flute(points,height,cut=True)
 def ellipse(self,at,radii,height):
  u=(self.x-at[0])/radii[0];v=(self.y-at[1])/radii[1]
  q=np.maximum(0,1-u*u-v*v)
  self.h=np.maximum(self.h,height*q**.49)
 def mould(self,radius,width,depth):
  self.h+=depth*np.maximum(0,1-((self.r-radius)/width)**2)**.62

def watch():
 # The garrison's Akatosh. A coiled time-dragon guards the empty light.
 d=Tablet();f=d.flute;g=d.line
 # Dished border. A piece of the lower torus has scaled away.
 d.mould(515,18,25);d.mould(480,8,11)
 d.h*=1-.71*np.exp(-((d.x-248)/52)**2-((d.y+455)/57)**2)
 # Membrane between the fingers of the folded wing.
 for j in range(13):
  t=j/12
  f([(29,-52,42),(125+112*t,40-91*t,24),(184+214*t,240-330*t,18),(159+260*t,385-501*t,1)],24)
 f([(50,-98,33),(176,45,33),(225,210,21),(169,369,12),(149,401,1)],49)
 for j,(x,y) in enumerate([(286,288),(373,168),(425,32),(409,-113)]):
  f([(34,-71,18),(154,12,20),(x*.85,y*.4+53,14),(x,y,2)],43-j)
  g([(105,-37,3),(186,8-j*17,7),(x-20,y-22,2)],8)
 # Long taper from the skull to the coiled tip below the throat.
 f([(-146,158,64),(-47,177,76),(45,93,76),(69,-61,95),(9,-181,87),(-124,-258,64),
    (-245,-230,38),(-266,-122,18),(-217,-79,4)],62)
 f([(64,-52,84),(99,-180,82),(201,-269,49),(292,-208,16),(282,-155,2)],50)
 f([(45,-118,36),(130,-279,35),(80,-365,27),(-60,-392,19),(-113,-339,9),(-97,-314,2)],42)
 # Horned brow, throat and projecting split jaw.
 d.ellipse((-153,196),(104,77),73)
 f([(-241,206,33),(-170,241,27),(-71,262,25),(17,324,15),(50,390,1)],70)
 f([(-167,236,24),(-158,300,23),(-113,334,13),(-89,401,1)],62)
 f([(-154,182,62),(-224,143,40),(-295,132,28),(-340,97,18),(-352,59,3)],78)
 f([(-113,161,24),(-177,90,28),(-247,75,17),(-312,85,3)],58)
 for j in range(3):
  x=-280+32*j
  f([(x,123,10),(x-3,102,7),(x+1,87,1)],45)
 f([(-261,170,4),(-210,218,21),(-137,213,19),(-78,237,3)],84)
 g([(-241,175,3),(-200,187,15),(-175,197,9),(-142,197,2)],34)
 d.ellipse((-194,186),(9,8),76)
 g([(-322,127,3),(-303,131,9),(-286,130,3)],26)
 g([(-180,153,3),(-218,122,8),(-304,108,3)],18)
 # Stepped cheek scales, backward-pointing spines and the belly plates.
 for j in range(6):
  t=j/5
  X=-88+157*t;Y=186-222*t*t
  f([(X,Y,24),(X+48,Y+51,15),(X+68+31*t,Y+102-54*t,1)],53)
 for j in range(8):
  t=j/7;X=-16+23*np.sin(t*3);Y=121-253*t
  g([(X-30,Y,2),(X+1,Y-14,7),(X+54,Y-17,8),(X+87,Y+4,1)],15)
 for j in range(3):
  f([(-161,147-j*14,4),(-105,166-j*22,10),(-62,213-j*34,2)],73-j*5)
 # Small time glass in the claw. The specific carving is an inference.
 for sign in [-1,1]:
  f([(-203,-36+sign*63,5),(-146,-36+sign*62,12),(-86,-36+sign*63,6)],39)
  f([(-184,-36+sign*52,11),(-169,-36+sign*29,12),(-145,-36,9),(-120,-36+sign*28,11),(-107,-36+sign*52,9)],37)
 f([(7,-123,34),(-32,-160,23),(-78,-144,18),(-108,-86,11),(-99,-64,1)],57)
 f([(74,-108,30),(189,-135,23),(264,-89,14),(278,-49,2)],55)
 for j in range(3):
  f([(245,-91,16),(277+j*22,-72-15*j,11),(274+j*23,-42-15*j,2)],50)
 # A drilled pupil and long almond cut under the brow. Cut after
 # raising the cheek, otherwise the neighbouring ridges fill the eye.
 ex=d.x+194;ey=d.y-185-.26*ex
 eye=np.clip(1-(ex/39)**2-(ey/16)**2,0,1)
 d.h*=1-.69*eye**.58
 d.h*=1-.60*np.maximum(0,1-((ex+7)/11)**2-(ey/12)**2)**.5
 return d

def mount(f,design,material='patina',*,z=1.51,base=.27,depth=.001,ground=None,metric=False):
 # The distant mesh retains the authored relief, with a coarser field
 # and wider smoothing in world space. Controls and footprint stay fixed.
 d=design()
 guides=hasattr(f,'faces')
 if guides:starts={m:len(f.faces.get(m,())) for m in (material,ground) if m}
 sigma=2.4 if f.lod else 1.53
 h=gaussian_filter(d.h,sigma)
 # Resolve the relief where a coarser interpolation has visible error.
 # The undetailed field and rear rim do not pay full chisel density.
 ids=np.flatnonzero(d.r<=520)
 x=d.x.ravel()[ids];y=d.y.ravel()[ids];height=h.ravel()[ids]
 sides=36 if f.lod else 144
 a=np.arange(sides)*2*pi/sides
 xy=np.vstack((np.stack((x,y),1),np.stack((542*np.cos(a),542*np.sin(a)),1)))
 values=np.r_[height,np.zeros(len(a))]
 pitch,limit=(196,720) if f.lod else (68,6100)
 selected=np.r_[np.arange(len(ids),len(xy)),np.flatnonzero((x%pitch==0)&(y%pitch==0))]
 if f.lod:
  # Sample the raised border and its shadow evenly all the way round.
  ring=np.vstack([np.column_stack((r*np.cos(a),r*np.sin(a))) for r in (514,494)])
  _,edge=cKDTree(xy[:len(ids)]).query(ring)
  selected=np.unique(np.r_[selected,edge])
  if ground:
   # Follow the tone break to spend triangles on the readable outline.
   contour=np.flatnonzero((np.abs(height-11.4)<1.7)&(d.r.ravel()[ids]<454))
   order=contour[np.argsort(np.abs(height[contour]-11.4),kind='stable')]
   keep=np.unique(np.floor(xy[order]/24),axis=0,return_index=True)[1]
   if len(keep)>limit//2:
    keep=keep[np.linspace(0,len(keep)-1,limit//2,dtype=int)]
   selected=np.unique(np.r_[selected,order[keep]])
 for level in range(10):
  tri=Delaunay(xy[selected])
  ix=tri.find_simplex(xy[:len(ids)])
  weights=tri.transform[ix]
  b=(weights[:,:2]@(xy[:len(ids)]-weights[:,2])[:,:,None]).squeeze(-1)
  z0=values[selected][tri.simplices[ix]]
  error=np.abs(z0[:,2]+((z0[:,:2]-z0[:,2:])*b).sum(1)-height)
  if f.lod:error[d.r.ravel()[ids]>461]=0
  order=np.flatnonzero(error>2.1)
  if not len(order) or len(selected)>=limit:break
  order=order[np.argsort(-error[order],kind='stable')]
  step=max(8,54-6*level) if not f.lod else max(30,59-5*level)
  tiles=np.floor(xy[order]/step).astype(int)
  _,keep=np.unique(tiles,axis=0,return_index=True)
  selected=np.r_[selected,order[np.sort(keep)[:limit-len(selected)]]]
 tri=Delaunay(xy[selected])
 points=np.column_stack((-xy[:,0]*.001,base+depth*values,z+xy[:,1]*.001))
 faces=selected[tri.simplices]
 if metric:
  from relief_chart import relief_chart
  uv=relief_chart(points,faces)
 else:uv=points[:,[0,2]]
 for ids in faces:
  p=points[ids]
  # Dark residue remains in the sunken field. Clip at a common
  # depth so the polished arris follows the cut across triangle edges.
  if not ground:
   f.face(material,p,uv=uv[ids])
   continue
  field=base+depth*11.4
  if f.lod:
   # Coarse faces use a single stone finish across the whole triangle.
   centre=xy[ids].mean(0)
   r=np.linalg.norm(centre)
   # Read the surviving bead at its crest including damaged portions.
   if r>=492:centre*=514/r
   at=np.rint((centre-d.axis[0])/(d.axis[1]-d.axis[0])).astype(int)
   f.face(material if h[at[1],at[0]]>11.4 else ground,p,uv=uv[ids])
   continue
  for side,mat in [(1,material),(-1,ground)]:
   q=[];chart=[]
   for i,j in zip(ids,ids[[1,2,0]]):
    a0,a1=points[i],points[j]
    if side*(a0[1]-field)>=0:
     q.append(a0);chart.append(uv[i])
    if (a0[1]-field)*(a1[1]-field)<0:
     l,r=(i,j) if a0[1]<a1[1] else (j,i)
     lo,hi=points[l],points[r]
     # Keep at least 1 mm on each side after half-float UV packing.
     margin=min(.25,.001/np.linalg.norm((hi-lo)[[0,2]]))
     t=np.clip((field-lo[1])/(hi[1]-lo[1]),margin,1-margin)
     q.append(lo+(hi-lo)*t)
     chart.append(uv[l]+(uv[r]-uv[l])*t)
   if len(q)>=3:f.face(mat,q,uv=chart)
 if guides:gradient_guide(f,starts,d,z,depth,sigma)
 for i in range(len(a)):
  l,r=points[-len(a)+i],points[-len(a)+(i+1)%len(a)]
  p=[l,l-[0,.031,0],r-[0,.031,0],r]
  f.face(ground or material,p)

def gradient_guide(f,starts,d,z,depth,sigma):
 # Normals of a continuously carved field extend across its material cuts.
 # Restrict the override to the actual original relief corners. The rear,
 # the circumference and neighbouring wall stone keep their sharp breaks.
 from scipy.ndimage import map_coordinates
 gradient=[gaussian_filter(d.h,sigma,order=o)/4 for o in ((0,1),(1,0))]
 inverse=np.linalg.inv(f.R)
 fields={}
 def key(points):
  xyz=np.ascontiguousarray(points,dtype='f')
  return xyz.reshape(-1,3).view('V12').ravel()
 for mat,start in starts.items():
  parts=[r[0] for r in f.faces[mat][start:]]
  if not parts:continue
  world=np.concatenate(parts)
  local=(world-f.org)@inverse.T
  x,y=-local[:,0]*1000,(local[:,2]-z)*1000
  used=x*x+y*y<=520**2
  tags,idx=np.unique(key(world[used]),return_index=True)
  if not len(tags):continue
  coords=(np.stack([y[used][idx],x[used][idx]])-d.axis[0])/(d.axis[1]-d.axis[0])
  a,b=[map_coordinates(h,coords,order=1)*depth*1000 for h in gradient]
  normals=np.column_stack((a,np.ones(len(a)),-b))@inverse
  normals/=np.linalg.norm(normals,axis=1,keepdims=True)
  fields[mat]=tags,normals
 def apply(mat,before,v):
  if mat not in fields:return
  tags,normals=fields[mat]
  ids=key(before)
  index=np.searchsorted(tags,ids).clip(max=len(tags)-1)
  hit=tags[index]==ids
  # The analytic normal can leave the outward hemisphere on a very
  # tight cut. Project offending normals toward the corresponding face
  # and propagate the correction across identical edge stations.
  chart=normals.copy()
  p=v[:,:3].reshape(-1,3,3).astype(float)
  face=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
  face/=np.maximum(1.e-20,np.linalg.norm(face,axis=1,keepdims=True))
  basis=np.repeat(face,3,axis=0)[hit]
  stations=index[hit]
  for _ in range(8):
   signed=np.einsum('ij,ij->i',basis,chart[stations])
   bad=signed<.05
   if not np.any(bad):break
   # A small positive margin survives the signed normal byte round trip.
   for i in np.flatnonzero(bad):
    a=chart[stations[i]]
    a+=basis[i]*max(0.,.075-np.dot(a,basis[i]))
    a/=np.linalg.norm(a)
  v[hit,3:6]=chart[stations]
 if not hasattr(f,'normal_guides'):f.normal_guides=[]
 f.normal_guides.append(apply)
