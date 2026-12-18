"""Timber fabrication in metres. Joint faces and ring centres are datums.
Follow stock with V. Grain, pores and torn fibres come from native maps.
Profile and edge variation precedes the common welded relief pass.
"""
import math
from math import sin,cos,pi,tau,hypot,dist
import numpy as np

def _phase(f,x,y,z,shift):
 # Sample in assembly space, including the transformed ends of repeated beams.
 # Do not consume the builder's random stream for dressing.
 u,v,w=f.R@[x,y,z]+f.org
 return (u*31.213+v*43.741+w*27.017+shift[0]*9.42+shift[1]*5.18)%tau

def _dress(W,D,r,s,t,loss=0,metres=0.):
 # The broad face and edge get different plane cuts. The one worn corner runs
 # farther down the stock on one face. Values are bounded by the section.
 result=[]
 for j,(i,k) in enumerate(((-1,-1),(1,-1),(1,1),(-1,1))):
  a=s+j*1.83
  depth=r*(1+.216*cos(a+4.71*t)+.174*sin(2.91*a+10.39*t)+.097*cos(17.72*t-a))
  if j==int(s*2.18)%4:depth+=loss
  width=depth*(.94+.13*sin(2.31*a+t*7.85))
  u=i*(W*.5-r*(.056+.041*sin(a+t*7.59)))
  v=k*(D*.5-r*(.051+.047*cos(a*1.78+t*6.43)))
  # The edge wanders in metres independently from the whole-stock camber.
  # Vary both the position and the bevel width while protecting squared ends.
  l=metres
  weight=4*t*(1-t)
  bias=.59*sin(5.23*l+a)+.38*cos(9.6*l-1.5*a)+.26*sin(25.4*l+2.17*a)
  u+=i*weight*min(.00232,r*.312)*bias
  v+=k*weight*min(.00176,r*.293)*(.74*cos(6.7*l-a)+.35*sin(19.43*l+a))
  depth*=1+.247*weight*bias
  width*=1+.216*weight*sin(13.2*l+1.39*a)
  cut=[(u,v-k*min(depth,.31*D)),(u-i*min(width,.31*W),v)]
  result.extend(cut if i*k>0 else reversed(cut))
 return result

def _band(f,m,a,b,edge,lo,hi,shift):
 for i in range(len(a)):
  poly=(a[i-1],a[i],b[i],b[i-1]);u,v=edge[i:i+2]
  if min(v-u,hi-lo)<1e-7:f.face(m,poly,shift)
  else:f.face(m,poly,shift,((u,lo),(v,lo),(v,hi),(u,hi)))

def _perimeter(ring):
 edge=[0.]
 for j,p in enumerate(ring):edge.append(edge[-1]+dist(ring[j-1],p))
 return edge

def _cut_origin(w,d,s):
 # One centre for both ends and both detail levels. Keep broad cuts within
 # the single growth-ring tile even when sampling an off-centre log.
 return (.5+.089*sin(s)*min(1.,max(0.,(.366-w)/.083)),
         .5+.116*cos(2.1*s)*min(1.,max(0.,(.366-d)/.095)))

def _post_band(f,m,left,right,a,b,center,lo,hi,phase):
 # Orthogonal faces use the same on-axis origin as the distant rectangle.
 # Give each diagonal chamfer its own narrow longitudinal strip.
 for i in range(8):
  poly=[left[i-1],left[i],right[i],right[i-1]]
  if i%2:
   w=dist(poly[0],poly[1])
   # A long chamfer follows both shoulder widths. Matching the outgoing
   # and incoming U at each cut keeps the same fibres on the arris.
   v=dist(poly[3],poly[2])
   uv=[(0.,lo),(w,lo),(v,hi),(0.,hi)]
  else:
   col=a if i in (2,6) else b
   sign=1 if i in (2,4) else -1
   uv=[(sign*(p[col]-center[col]),z) for p,z in zip(poly,(lo,lo,hi,hi))]
  f.face(m,poly,phase,uv)

def _crosscut(f,points,uv,w,d,s):
 # Fit one growth centre to a structural baulk, in section coordinates.
 # Uniform scale only. Leave room for tool wear on the outermost mitre.
 tile=.368
 scale=min(1.,.349/max(w,d))
 margin=[.024+extent*scale/(2*tile) for extent in (w,d)]
 bias=tuple(min(1-e,max(e,u)) for u,e in zip(_cut_origin(w,d,s),margin))
 f.face('endgrain',points,bias,[(u*scale,v*scale) for u,v in uv])

def _flat_stock(f,m,xyz,w,d,L,s,shift,*,broad=False,crosscut=False):
 # One lateral polygon per face. Carry the seam layout, grain and centred
 # ends through the transition, without a second set of mouldings.
 cuts=_stock_cuts(w,d,s) if broad else [-w/2,w/2]
 end='endgrain' if broad or max(w,d)<.366 else m
 for j,(u,v) in enumerate(zip(cuts,cuts[1:])):
  e=d*.5;mid=(u+v)*.5
  phase=(shift[0]+.3865*j,shift[1]+.6273*j)
  cross=(.5+.071*sin(s+2.15*j),.5+.111*cos(1.718*s+2.133*j)) if broad else _cut_origin(w,d,s)
  corners=((u,-e),(v,-e),(v,e),(u,e))
  a,b=([xyz(i,k,l) for i,k in corners] for l in (0,L))
  for i,(p,q) in enumerate(((0,1),(1,2),(2,3),(3,0))):
   if i==1 and j+2<len(cuts) or i==3 and j:continue
   r,t=((u-mid,v-mid),(-e,e),(mid-v,mid-u),(-e,e))[i]
   f.face(m,[a[p],a[q],b[q],b[p]],phase,[(r,0),(t,0),(t,L),(r,L)])
  uv=[(i-mid,k) for i,k in corners]
  if crosscut:
   _crosscut(f,a[::-1],uv[::-1],w,d,s)
   _crosscut(f,b,uv,w,d,s)
  else:
   f.face(end,a[::-1],cross,uv[::-1]);f.face(end,b,cross,uv)

def distant(f,m,x,y,z,w,d,h,shift,*,crosscut=False):
 dim=(w,d,h)
 axis=dim.index(max(dim));a,bx=(axis+1)%3,(axis+2)%3
 W,D,L=dim[a],dim[bx],dim[axis]
 center=(x,y,z)
 def xyz(u,v,l):
  p=list(center);p[a]+=u;p[bx]+=v;p[axis]+=l-.5*L
  return p
 s=_phase(f,x,y,z,(0.,0.) if crosscut else shift)
 if tuple(shift)==(0,0):shift=(s/tau,(s*1.793)%1)
 broad=max(W,D);thin=min(W,D)
 axes=xyz if W>=D else lambda u,v,l:xyz(-v,u,l)
 if not crosscut and _is_board(broad,thin,L):_flat_stock(f,m,axes,broad,thin,L,s,shift,broad=True)
 else:_flat_stock(f,m,xyz,W,D,L,s,shift,crosscut=crosscut)

def _is_board(w,t,L):
 return .145<=w<=1.18 and .035<=t<=.176 and t<.43*w and L>max(.57,1.52*w)

def _stock_cuts(w,t,s):
 # Thick planks run through unjointed. Wide tables receive two independent
 # lippings and unequal fitted boards between them. Retain the supporting
 # web below each groove so the light cannot travel through a worktop.
 if w<=.35:return [-w/2,w/2]
 lip=min(.112*w,.077)
 left=-w/2+lip*(.95+.109*sin(s))
 right=w/2-lip*(.93+.112*cos(2.13*s))
 count=max(2,math.ceil((right-left)/.258))
 return [-w/2,left]+[left+(right-left)*(i+.117*cos(s+1.76*i))/count for i in range(1,count)]+[right,w/2]

def _board(f,m,xyz,w,d,L,r,s,shift,*,lean=False):
 # One watertight cut. Paired tracks across the thickness let the stock cup
 # without a polygon fan over the concave face. Each lip has its own wane,
 # strip of grain and corresponding cut at both ends. Metres throughout.
 cuts=_stock_cuts(w,d,s)
 top=.5*d
 pitch=.182 if len(cuts)>2 else .414
 count=max(3,math.ceil(L/pitch))
 ends=min(.53*r,.063*d)
 stations=[0.,ends]+[(i+.214*sin(s+i*2.156))*L/count for i in range(1,count)]+[L-ends,L]
 # A local tool stop broadens one arris for a short run. Do not consume
 # the builder's random stream, change the sill or alter the bearing face.
 stop=L*(.541+.221*cos(s*1.217))
 if L>.925:
  extra=(stop-.081,stop,stop+.108)
  stations=sorted([l for l in stations if l<stop-.123 or l>stop+.151]+list(extra))
 if lean:
  first,last=stations[2],stations[-3]
  # Leave the tiny slips, fibres and tool chatter on the existing maps.
  count=3 if L>1.56 and len(cuts)>2 else 2
  stations=[0.]+[L*(i+.163*sin(s+2.156*i))/count for i in range(1,count)]+[L]
  # A hand-dressed lip needs both end shoulders and the short mark
  # where the tool lifted. Keep the bearing between them straight.
  if len(cuts)>2 and d>=.078 and r>=.007:
   stations[1:1]=[ends]
   stations.insert(-1,L-ends)
   if L>1.56 and d>=.096:
    stations=[0.,ends,first,stop-.081,stop,stop+.108,last,L-ends,L]
  else:ends=0.
 # Only a single plank can carry a continuous highlight across all
 # these bands. A built-up board has deliberately separate grooves.
 single=lean and len(cuts)==2 and L>1.02
 if single:first_side=len(f.faces[m])
 middle=[.5*(i+j) for i,j in zip(cuts,cuts[1:])]
 phase=[(shift[0]+.3865*i,shift[1]+.6273*i) for i in range(len(middle))]
 cross=[(.5+.071*sin(s+2.15*i),.5+.111*cos(1.718*s+2.133*i)) for i in range(len(middle))]
 old=None
 for l in stations:
  t=l/L;weight=4*t*(1-t)
  short=math.exp(-((l-stop)/.076)**2)
  seat=ends if l in (0.,L) else 0.
  camber=weight*min(.0023,.037*d)
  y0=camber*(.64*sin(4.42*t+s)+.29*cos(11.71*l+2*s))
  z0=-camber*(.67+.415*cos(7.21*l-s))
  edges=[];owners=[]
  for j,x in enumerate(cuts):
   a=s+1.643*j
   outer=j==0 or j==len(cuts)-1
   u=x+y0+weight*min(.00176,.27*r)*(.774*cos(10.61*l+a)+.351*sin(25.64*l-a))
   if outer:
    u+=(seat if j==0 else -seat)
   k=(r if outer else min(.00442,.657*r))*(.971+.238*sin(a+7.6*l)+.145*cos(14.21*l-a))
   if outer:
    wear=.52+.38*cos(a+17.53*l)+.137*sin(a*2.1+11.51*l)
    u+=(1 if j==0 else -1)*weight*min(.0043,.47*r)*wear
    k+=short*r*(.82 if j==0 else .43)
   # Vary the depth of the bevel separately from its width. Otherwise
   # a wavy outline still catches the same continuous 45 degree highlight.
   if outer:k=min(k,.47*(cuts[1]-cuts[0] if j==0 else cuts[-1]-cuts[-2]))
   depth=min(.32*d,k*(.918+.316*cos(a+17.43*l)+.149*sin(21.38*l-a)+.24*short))
   edges.append((u,min(.24*d,k),a,depth))
  profile=[]
  for j,((a,left,q,lcut),(b,right,h,rcut)) in enumerate(zip(edges,edges[1:])):
   # Widths measured normal to each shoulder. Internal seams remain
   # closed. A radial crosscut spans each piece, continuing over both lips.
   c=a+left;v=b-right
   def point(u,hollow=0.):
    z=top-seat
    p=-z+z0*.39+hollow*.39
    return (u,p,z+z0-hollow)
   if not j:profile.append((a,-top+seat+left*.73,top-seat-lcut+z0))
   pts=[point(c)]
   if v-c>.093:
    cup=min(.0033,(v-c)*.018,.043*d)
    cup*=.76+.24*sin(q*2.416+4.03*l)
    pts.append(point(c+(v-c)*(.497+.106*sin(q+2.19*l)),cup))
   pts.append(point(v))
   if j==len(middle)-1:pts.append((b,-top+seat+right*.73,top-seat-rcut+z0))
   else:pts.append((b,-top+seat+right*.57+z0*.39,top-seat-right*(1.726+.123*sin(q+11.08*l))+z0))
   owners.extend([j]*len(pts));profile.extend(pts)
  pairs=[(xyz(u,p,l),xyz(u,q,l)) for u,p,q in profile]
  if old is not None:
   for i,j in enumerate(owners):
    a,b=old[i:i+2];c,d1=pairs[i:i+2]
    u,v=last[i][0]-middle[j],last[i+1][0]-middle[j]
    U,V=profile[i][0]-middle[j],profile[i+1][0]-middle[j]
    # On joined boards each new phase marks a distinct plank.
    # Its rising and falling slopes use their own longitudinal chart.
    leading=i==0 or owners[i-1]!=j
    trailing=i==len(owners)-1 or owners[i+1]!=j
    if (single or (lean and len(cuts)>2)) and (leading or trailing):
     # Keep the inner shoulder in register. Develop the upper and lower
     # arrises from that datum by their own slant lengths at each end.
     def lip(t,u,v,U,V):
      w=dist(a[t],b[t]);W=dist(c[t],d1[t])
      return (v-w,v,V-W,V) if leading else (u,u+w,U,U+W)
     p,q,P,Q=lip(0,u,v,U,V)
     u,v,U,V=lip(1,u,v,U,V)
    else:p,q,P,Q=u,v,U,V
    f.face(m,[a[0],b[0],d1[0],c[0]],phase[j],[(p,ll),(q,ll),(Q,l),(P,l)])
    f.face(m,[a[1],c[1],d1[1],b[1]],phase[j],[(-u,ll),(-U,l),(-V,l),(-v,ll)])
   for i,direction in ((0,1),(-1,-1)):
    a,b=old[i],pairs[i]
    uv=[(last[i][1],ll),(profile[i][1],l),(profile[i][2],l),(last[i][2],ll)]
    f.face(m,[a[0],b[0],b[1],a[1]][::direction],phase[i],uv[::direction])
  if l in (0.,L):
   sign=-1 if not l else 1
   for i,j in enumerate(owners):
    a,b=pairs[i:i+2];u,p,q=profile[i];v,P,Q=profile[i+1]
    u-=middle[j];v-=middle[j]
    f.face('endgrain',[a[0],b[0],b[1],a[1]][::sign],cross[j],[(u,p),(v,P),(v,Q),(u,q)][::sign])
  old=pairs;last=profile;ll=l
 if single:_plane_guide(f,m,first_side)

def _plane_guide(f,m,first_side):
 # Save references to the assembled sides. Later height or width fitting
 # can move them before displacement. Leave caps and seat mitres hard.
 panels=vars(f).setdefault('_planed_sides',{})
 if not panels:
  def guide(material,before,rows):
   if material not in panels:return
   from tooling import smooth,identify
   def keys(points):
    return np.ascontiguousarray(points,dtype='<f4').reshape(-1,9).view('V36').ravel()
   sheets=np.asarray(panels[material])
   target=keys(sheets[:,[[0,1,2],[0,2,3]]])
   use=np.isin(keys(before),target)
   if not use.any():return
   mesh=rows.reshape(-1,3,8)
   planes=mesh[use]
   a,b,c=planes[:,:,:3].transpose(1,0,2)
   n=np.cross(b-a,c-a)
   raw=n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1.e-12)
   planes[:,:,3:6]=raw[:,None,:]
   # A steep bevel triangle may reject the angle-weighted average on
   # one side only. Try the bisector of the outermost directions at that
   # weld, keeping the same .67 agreement required by the smoothing kernel.
   packed=planes.reshape(-1,8)
   xyz,ids=identify(packed)
   ids=ids.ravel()
   smooth(packed,84.,ids)
   normals=packed[:,3:6]
   ref=np.empty_like(xyz)
   ref[ids]=normals
   split=np.any(ref[ids]!=normals,axis=1)
   if split.any():
    touched=np.zeros(len(xyz),bool)
    touched[ids[split]]=True
    order=np.flatnonzero(touched[ids])
    order=order[np.argsort(ids[order],kind='stable')]
    for corners in np.split(order,np.flatnonzero(np.diff(ids[order]))+1):
     # At most six triangles meet at a simple interior strip vertex.
     if len(corners)>6:continue
     directions=raw[corners//3]
     pair=directions@directions.T
     i,j=np.unravel_index(pair.argmin(),pair.shape)
     axis=directions[i]+directions[j]
     axis/=max(np.linalg.norm(axis),1.e-12)
     if (directions@axis).min()>.67:normals[corners]=axis
   mesh[use,:,3:6]=planes[:,:,3:6]
  vars(f).setdefault('normal_guides',[]).append(guide)
 panels.setdefault(m,[]).extend(p for p,q,shift in f.faces[m][first_side:])

def timber(f,m,x,y,z,w,d,h,b,shift,*,exposed=False):
 dim=(w,d,h);axis=dim.index(max(dim));a,bx=(axis+1)%3,(axis+2)%3
 W,D,L=dim[a],dim[bx],dim[axis]
 thin=min(W,D)
 s=_phase(f,x,y,z,shift)
 if tuple(shift)==(0,0):shift=(s/tau,(s*1.793)%1)
 # Honour a specified bevel, but cap it before the arris encroaches on a joint.
 radius=min(.16*thin,max(min(b,.012),min(.0053,thin*.043)+.00046))
 lip=min(.64*radius,L*.033)
 # Preserve the core of every bearing. A short trim has two dressed shoulders.
 # Long stock carries asymmetric planing, bow and a shallow local adze hollow.
 knots=[(lip,0.)]
 if L>.316:
  if L>.85 and thin>.054:
   at=L*(.47+.211*sin(s));pitch=min(.166,.087*L)
   knots.extend(((at-pitch,0.),(at,.463*radius),(at+pitch*.633,0.)))
  else:knots.append((L*(.525+.138*cos(s)),0.))
 knots.append((L-lip,0.))
 if L>1.13 and thin>.058:
  # Insert shoulders only in the long unworked intervals.
  for lo,hi in list(zip(knots,knots[1:])):
   run=hi[0]-lo[0]
   n=math.ceil(run/.49)
   for j in range(1,n):
    l=lo[0]+(j+.168*sin(s*2.74+lo[0]+j*2.2))*run/n
    knots.append((l,0.))
  knots.sort()
 bow=min(.005,L*.0037,thin*.043)
 centre=(x,y,z)
 def xyz(u,v,l):
  p=list(centre);p[a]+=u;p[bx]+=v;p[axis]+=l-.5*L
  return p
 # Stock axes form a right-handed basis independent of its installed yaw.
 broad=max(W,D)
 axes=xyz if W>=D else lambda u,v,l:xyz(-v,u,l)
 lean=getattr(f,'profile','source')=='game'
 if exposed!='crosscut' and _is_board(broad,thin,L):
  return _board(f,m,axes,broad,thin,L,radius,s,shift,lean=lean)
 # An exposed beam heel is one tree, unlike a wall or infill panel.
 crosscut=exposed=='crosscut'
 cut_phase=_phase(f,x,y,z,(0.,0.)) if crosscut else s
 long=exposed and lean and L>=max(3.2,16*broad)
 if lean:
  if not crosscut and (thin<.082 or L<.396 or broad>.353):
   return _flat_stock(f,m,xyz,W,D,L,s,shift)
  # Substantial posts keep the clipped arris and one bowed section.
  knots=[(lip,0.),(L-lip,0.)]
  if long:
   # Limit unsupported runs of a chamfer on heavy, extended stock.
   # Vary station spacing in metres and retain the worn shoulder.
   n=math.ceil((L-2*lip)/.91)
   wear=round(n*(.53+.117*cos(s)))
   for i in range(1,n):
    k=i+.14*sin(1.93*i+s*4.19)
    knots.insert(-1,(lip+(L-2*lip)*k/n,.57*radius if i==wear else 0.))
  elif L>1.02:knots.insert(1,(L*(.53+.117*cos(s)),.57*radius))
 rings=[]
 for l,loss in knots:
  t=l/L;camber=bow*4*t*(1-t)
  dx=camber*(.47*cos(s+1.47*t)+.239*sin(3*s+5.824*t))
  dy=camber*(.45*sin(s-.94*t)-.286+.171*cos(2*s+6.71*t))
  rings.append([xyz(u+dx,v+dy,l) for u,v in _dress(W,D,radius,s,t,loss,l)])
 # Align charts on every clipped post. Additional physical stations
 # are reserved for long exposed runs. L>1.02 is the first bowed cut.
 if lean and L>1.02:first_side=len(f.faces[m])
 edge=_perimeter(rings[0])
 for j,(left,right) in enumerate(zip(rings,rings[1:])):
  if lean:_post_band(f,m,left,right,a,bx,centre,knots[j][0],knots[j+1][0],shift)
  else:_band(f,m,left,right,edge,knots[j][0],knots[j+1][0],shift)
 if lean and L>1.02:_plane_guide(f,m,first_side)
 # An inset four-corner seat, joined by triangle mitres to the octagonal stock.
 # Use a centred endgrain tile on a real cross-cut. Broad panels keep face grain.
 end='endgrain' if max(D,W)<.366 else m
 for l,ring,order in ((0,rings[0],-1),(L,rings[-1],1)):
  seat=[]
  for j,(i,k) in enumerate(((-1,-1),(1,-1),(1,1),(-1,1))):
   setback=radius*(.964+.118*sin(s+1.61*j+3*l))
   seat.append(xyz(i*(.5*W-setback),k*(.5*D-setback),l))
  plane=[(p[a]-centre[a],p[bx]-centre[bx]) for p in seat]
  # Vary the position of the pith by cut, not by end.
  bias=_cut_origin(W,D,s)
  if crosscut:
   _crosscut(f,seat[::order],plane[::order],W,D,cut_phase)
  else:f.face(end,seat[::order],bias,plane[::order])
  for j in range(4):
   k=2*j;u,v=seat[j-1],seat[j]
   p,q,r=ring[k-1],ring[k],ring[k+1]
   # Fan round each clipped corner into the flat contact face.
   if crosscut:
    for poly in ((p,q,v,u),(q,r,v)):
     cut=poly[::order]
     _crosscut(f,cut,[(i[a]-centre[a],i[bx]-centre[bx]) for i in cut],W,D,cut_phase)
   else:
    f.face(m,(p,q,v,u)[::order],shift)
    f.face(m,(q,r,v)[::order],shift)

def finial(f,m,x,y,profile,n=12,a=0,*,mortise=None,crown=0.):
 # Rolled lips at the end cheeks. Turn a second pass at pronounced necks,
 # retaining straight landings for rings, foot blocks and hanging fittings.
 profile=list(profile)
 if len(profile)<2:return
 phase=_phase(f,x,y,profile[0][0],(0.,0.))
 shift=(phase/tau,(phase*1.793)%1)
 section=[]
 for j,p in enumerate(profile):
  z,r=p
  if not j or j==len(profile)-1:
   q=profile[1] if not j else profile[-2]
   span=dist(p,q)
   fillet=min(.0038,.096*r,.134*span)
   if fillet>1e-5 and abs(q[0]-z)>.18*span:
    land=(z,r-fillet)
    toe=(z+(q[0]-z)*fillet/span,r+(q[1]-r)*fillet/span)
    section.extend([land,toe] if not j else [toe,land])
   else:section.append(p)
  else:section.append(p)
 from polish import cut_profile
 if f.lod or getattr(f,'profile','source')=='game':
  # A small dowel needs its diameter and seating rings. Preserve the
  # authored stops of a turned shaft and drop submillimetre fillet runs.
  outer=max(r for z,r in profile)
  n=min(n,max(6,math.ceil(pi/math.acos(max(-1.,1-.0029/max(outer,.0001))))))
  section=profile
 else:section=cut_profile(section,m)
 # V is distance along the turning profile, including level ledges.
 edge=[tau*max(r for _,r in profile)*i/n for i in range(n+1)]
 strips=[]
 for j,(z,r) in enumerate(section):
  if j:
   Z,R=section[j-1]
   if abs(z-Z)>.73 and getattr(f,'profile','source')!='game':
    for q in (.326,.649):strips.append((Z+q*(z-Z),R+q*(r-R)))
  strips.append((z,r))
 previous=None;v=0.
 for j,(z,r) in enumerate(strips):
  side=[]
  for i in range(n):
   ang=a+tau*i/n
   # Tool runout, changing lobe and the finer chatter around each shoulder.
   wear=min(.00189,r*.043)*(.37*sin(3*ang+phase+z*2.15)+.251*cos(5*ang+3.19*phase-6.91*z)+.148*sin(7*ang+13.1*z))
   radius=r+wear
   side.append((x+radius*cos(ang),y+radius*sin(ang),z))
  if previous is not None:
   along=v+dist(strips[j-1],strips[j])
   if crown and j==len(strips)-1:
    for i,p in enumerate(side):
     rim=(previous[i-1],previous[i],p,side[i-1])
     f.face('endgrain',rim,(.5,.5),[(u-x,w-y) for u,w,_ in rim])
   else:_band(f,m,previous,side,edge,v,along,shift)
   v=along
  if j in (0,len(strips)-1) and r>0:
   if not j and mortise:
    # Bored from below. Leave an annular shoulder and close the blind end.
    bore,depth=mortise
    assert 0<bore<r and 0<depth<profile[-1][0]-z
    mouth=[(x+bore*cos(a+tau*i/n),y+bore*sin(a+tau*i/n),z) for i in range(n)]
    back=[(u,w,z+depth) for u,w,_ in mouth]
    for i,p in enumerate(side):
     rim=(side[i-1],mouth[i-1],mouth[i],p)
     f.face('endgrain',rim,(.5,.5),[(u-x,w-y) for u,w,_ in rim])
     roof=((x,y,z+depth),back[i],back[i-1])
     f.face('endgrain',roof,(.5,.5),[(u-x,w-y) for u,w,_ in roof])
    _band(f,m,back,mouth,_perimeter(back),0,depth,shift)
    previous=side
    continue
   cap=side if j else side[::-1]
   # A fan with the axis as centre avoids grazing slivers at the rim, even
   # when a turned end has a small eccentricity or a high station count.
   cap_z=z+crown if j else z
   for k,p in enumerate(cap):
    q=cap[k-1]
    f.face('endgrain' if r<.184 else m,((x,y,cap_z),q,p),(.5,.5),
           ((0.,0.),(q[0]-x,q[1]-y),(p[0]-x,p[1]-y)))
  previous=side

def mooring_post(f,m,x,y,z,shaft=.106,head=.134,height=.514,embed=.047):
 """Splayed stop above a clear neck. Weather the cut to drain to the rim.
 The supplied height is the crown, the deck stays at z."""
 from polish import circle
 from relief import WOOD
 if m not in WOOD or not (0<shaft<.955*head and head<.177 and height>head and embed>0):
  raise ValueError('invalid turned mooring post')
 h=z+height
 shape=[(z-embed,shaft),(h-.77*head,.935*shaft),(h-.588*head,.996*shaft),
        (h-.429*head,.955*head),(h-.249*head,head),(h-.143*head,.975*head),
        (h-.071*head,.868*head)]
 if f.lod:return finial(f,m,x,y,[shape[0],shape[1],shape[4],shape[6]],6,crown=.071*head)
 finial(f,m,x,y,shape,circle(head,8,m),crown=.071*head)


def ferrule(f,x,y,z,stock,height,metal='iron',*,game_error=None):
 # Forged over a square post. The hammer-rolled outer edges return around
 # the inside of a continuous hoop. One transverse pin holds both cheeks.
 if f.lod:return
 from polish import circle
 gauge=min(.058*stock,.158*height);outer=.5*stock+gauge
 corner=.118*stock;centre=outer-corner
 n=math.ceil(circle(corner,12,metal)/4)
 if game_error is not None and getattr(f,'profile','source')=='game':
  n=max(3,math.ceil(pi/4/math.acos(1-min(.5,game_error/corner))))
 rings=[]
 for h,t in ((-.5,.56),(-.469,.18),(-.414,0),(.414,0),(.469,.18),(.5,.56),(.5,1.36),(-.5,1.36)):
  row=[]
  for j,(u,v) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
   for k in range(n+1):
    theta=.5*pi*(j+k/n)
    r=corner-t*gauge
    row.append((x+centre*u+r*cos(theta),y+centre*v+r*sin(theta),z+h*height))
  rings.append(row)
 f.loft(metal,rings+[rings[0]],cap=False)
 R=.203*height
 with f.at(x,y,z,axes=np.array([[1,0,0],[0,0,-1],[0,1,0]])):
  f.turn(metal,0,0,[(-outer-.47*R,.61*R),(-outer-.25*R,R),(-outer+.31*R,R),
                    (outer-.31*R,R),(outer+.25*R,R),(outer+.47*R,.61*R)],8,game_error=game_error)

def newel(f,m,x,y,base,shoulder,stock,cap='cedar',bands=()):
 """Square stock, turned cap and blind tenon. Stock and band stations in metres."""
 from polish import circle
 # A pair of rails meeting on a landing must nominate one post owner.
 anchor=f.R@[x,y,shoulder]+f.org
 posts=vars(f).setdefault('_rail_posts',[])
 for other,w in posts:
  if abs(anchor[2]-other[2])<.20 and dist(anchor[:2],other[:2])<.45*(stock+w):
   raise ValueError((f.key,'overlapping rail posts, share the corner',anchor,other))
 posts.append((anchor,stock))
 f.box(m,x,y,(base+shoulder)/2,stock,stock,shoulder-base,.078*stock)
 for z in bands:ferrule(f,x,y,z,stock,.37*stock)
 # Scale the crown, socket and peg together; keep its seat on the datum.
 s=stock/.115
 shape=[(0,.076),(.009,.084),(.021,.084),(.03,.07),(.043,.069),(.052,.078),
        (.067,.081),(.084,.078),(.11,.06),(.134,.034),(.138,.025)]
 profile=[(shoulder+h*s,r*s) for h,r in shape]
 if f.lod:return f.turn(cap,x,y,[profile[i] for i in (0,6,8,-1)],8)
 n=circle(.084*s,12,cap)
 finial(f,cap,x,y,profile,n,pi/8,mortise=(.026*s,.053*s))
 # Cut the tenon with the same number of stations as the bore.
 finial(f,m,x,y,[(shoulder-.011*s,.0247*s),(shoulder+.051*s,.0247*s)],n,pi/8)
 # Cross-pin through the narrow waist and into both cheeks.
 f.beam('iron',(x,y-.073*s,shoulder+.036*s),(x,y+.073*s,shoulder+.036*s),.012*s,rounds=8)

def spindle(f,m,x,y,base,top,stock):
 # Both beads belong to the same billet. Use one developed grain strip over
 # each cove and neck. Keep the long land when stretching a taller baluster.
 if f.lod:return f.box(m,x,y,.5*(base+top),stock,stock,top-base)
 s=min(stock/.047,(top-base)/.455)
 bead=[(0,.5),(.054,.5),(.069,.595),(.098,.992),(.12,1.05),(.139,.989),(.168,.59),(.181,.489),(.199,.454)]
 if getattr(f,'profile','source')=='game':bead=bead[::2]
 profile=[(base+h*s,r*stock) for h,r in bead]+[(top-h*s,r*stock) for h,r in bead[::-1]]
 f.turn(m,x,y,profile,8)

def arc(f,m,x,y,z,r,t,d,n=13,rise=None,key=True):
 # A bent rail laid out over a form, not a series of short radial blocks.
 # End datums and the sequence of draws in Fabric.arch are preserved.
 rise=rise or r
 cuts=[f.r.uniform(-.022,.022) for _ in range(n)] if d>.1 else [0.]*n
 phase=_phase(f,x,y,z,(0.,0.))
 shift=(phase/tau,(phase*1.793)%1)
 width=min(.14*min(t,d),.0064)
 from polish import circle
 # Follow the longer axis and outer arris. Smooth the cut-depth samples so
 # chords stay continuous without extra draws from the builder's random stream.
 count=math.ceil(circle(max(r,rise)+t*(1.144 if key else 1),2*n,m)/2)
 lean=getattr(f,'profile','source')=='game'
 if lean:
  count=max(7,math.ceil(pi/(2*math.acos(max(-1.,1-.0038/(max(r,rise)+t))))))
 prev=None;v=0.
 for j in range(count+1):
  u=j/count;angle=pi*u
  # The crown is thickened on the outer side of the bend.
  extra=.144*t*max(0.,1-abs(2*u-1)*n)**2 if key else 0.
  sample=(n-1)*u;lo=int(sample);v1=sample-lo
  cut=cuts[lo]+(cuts[min(n-1,lo+1)]-cuts[lo])*v1*v1*(3-2*v1)
  if lean:
   section=[(i*(t+extra)*.5,j*(d+cut*.19)*.5) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
  else:section=_dress(t+extra,d+cut*.19,width,phase,u)
  ring=[(x+(r+.5*(t+extra)+h)*cos(angle),y+s,z+(rise+.5*(t+extra)+h)*sin(angle)) for h,s in section]
  centre=(x+(r+.5*t)*cos(angle),z+(rise+.5*t)*sin(angle))
  if not j:edge=_perimeter(ring)
  else:
   along=v+dist(origin,centre)
   _band(f,m,prev,ring,edge,v,along,shift);v=along
  if j==0 or j==count:
   inc=1 if j else -1
   f.face('endgrain' if max(d,t)<.366 else m,ring[::inc],(.5,.5),section[::inc])
  prev,origin=ring,centre

def curve_normals(v,angle=32):
 # Weld only normal directions across coincident edges of a continuous profile.
 # Use corner-angle weighting independent of triangle diagonals.
 ids=np.unique(v[:,:3],axis=0,return_inverse=True)[1].reshape(-1)
 pos=v[:,:3].reshape(-1,3,3).astype(float)
 u=np.roll(pos,1,axis=1)-pos;w=np.roll(pos,2,axis=1)-pos
 size=np.arctan2(np.linalg.norm(np.cross(u,w),axis=2),(u*w).sum(2)).reshape(-1)
 raw=v[:,3:6].astype(float)
 k=np.argsort(ids);out=raw.copy()
 for group in np.split(k,np.flatnonzero(np.diff(ids[k]))+1):
  if len(group)<2:continue
  n=raw[group]
  s=((n@n.T)>math.cos(math.radians(angle)))*size[group][None,:]
  avg=s@n
  out[group]=avg/np.maximum(1e-8,np.linalg.norm(avg,axis=1,keepdims=True))
 assert np.isfinite(out).all() and (np.sum(raw*out,axis=1)>.77).all()
 v[:,3:6]=out


def loft_grain(f,m,rings,shift,cap):
 # Unfold irregular sawn stock. The thickness direction of an extruded board
 # is frequently the shortest axis, so develop those boards across their caps.
 p=np.asarray(rings,dtype=float)
 if p.ndim!=3 or len(p)<2 or p.shape[1]<3:return False
 centres=p.mean(1)
 span=np.linalg.norm(np.diff(centres,axis=0),axis=1).sum()
 if span<1e-7:return False
 if cap and p.shape[1]==4 and len(p) in (2,3):
  run=np.linalg.norm(np.roll(p,-1,axis=1)-p,axis=2).mean(axis=0)
  j=int(run[1]+run[3]>run[0]+run[2])
  if (run[j]+run[j+2])*.5>span and (len(p)==2 or min(run[j],run[j+2])>4*span):
   q=np.roll(p,-j,axis=1)
   # The upper shoulder of a riven board belongs to the same face as
   # its planks. Reorient the entire cross-section, including the bevel.
   p=np.array([[q[0,i],*q[:,k],*q[:0:-1,i]] for i,k in [(0,3),(1,2)]])
   centres=p.mean(1)
 section=np.linalg.norm(np.ptp(p,axis=1),axis=1).mean()
 along=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(centres,axis=0),axis=1))]
 phase=_phase(f,*centres[0],shift)
 if tuple(shift)==(0,0):shift=(phase/tau,(phase*1.793)%1)
 # Leave an open mating perimeter exact. Clip convex square edges on the
 # longitudinal cut. Existing moulded sections retain their original stops.
 # Short tapered stops lie inside the housing. A separate thin cap
 # and an extra bevel there can collapse during common displacement.
 taper=p.shape[1]==4 and len(p)>3 and np.min(np.linalg.norm(np.roll(p,-1,axis=1)-p,axis=2))<.014
 plain=f.lod or getattr(f,'profile','source')=='game' or taper
 if cap and not plain and p.shape[1] in (4,5):
  inward=np.roll(p,1,axis=1)-p;forward=np.roll(p,-1,axis=1)-p
  back=np.linalg.norm(inward,axis=2);front=np.linalg.norm(forward,axis=2)
  stop=np.minimum(back,front)
  if stop.min()>.003:
   spread=np.minimum(.0043,.103*stop)
   u=along[:,None]*17.131+phase+np.arange(p.shape[1])[None,:]*2.019
   trim=spread*(1+.25*np.sin(u)+.177*np.cos(u*2.447+phase))
   # Restrict the new facets to corners with non-collinear tangents.
   cosines=(inward*forward).sum(2)/(back*front)
   if np.max(abs(cosines))<.994:
    p=np.stack((p+inward*(trim/back)[:,:,None],p+forward*(trim/front)[:,:,None]),axis=2).reshape(len(p),-1,3)
 elif cap and not plain and p.shape[1]==8:
  # Change the width of the existing small chamfers along a shaped strake.
  nxt=np.roll(p,-1,axis=1)-p;length=np.linalg.norm(nxt,axis=2)
  if length.min()>.00035:
   prev=-np.roll(nxt,1,axis=1)
   u=along[:,None]*11.81+phase+np.arange(8)[None,:]*1.726
   short=length<np.roll(length,1,axis=1)
   edge=np.where(short[:,:,None],prev,nxt)
   wear=np.minimum(.0008,np.minimum(length,np.roll(length,1,axis=1))*.101)
   p=p+edge*((.63+.355*np.sin(u))*wear/np.linalg.norm(edge,axis=2))[:,:,None]
 if cap:
  ends='endgrain' if not taper and section<.39 and along[-1]>.76*section else m
  f.face(ends,p[0,::-1],(.5,.5) if ends=='endgrain' else shift)
  f.face(ends,p[-1],(.5,.5) if ends=='endgrain' else shift)
 arc=np.mean(np.linalg.norm(np.roll(p,1,axis=1)-p,axis=2),axis=0)
 edges=np.r_[0.,np.cumsum(arc)]
 for j,(a,b) in enumerate(zip(p,p[1:])):_band(f,m,a,b,edges,along[j],along[j+1],shift)
 return True

def plane_strokes(rows, ids, repeat, material):
 """Longitudinal cuts per stock face. Return a single offset at each weld.
 U across springwood and V along grain, both in metres. Reduce the local
 high spot in overlapping passes. Drifting stroke widths keep their
 direction down the board, independent of the assembly's world axes.
 """
 u,v=rows[:,6:].T.astype('d')*repeat
 blade=u+.0025*np.sin(13.5*v+9.2*u)+.0014*np.sin(27.7*v-18.91*u)
 trough=np.sin(73.2*blade+.84*np.sin(19.6*blade)+.71*np.sin(4.71*v))
 jack=np.sin(132.3*blade+1.61*np.sin(37.7*u+4.21*v)-.53*np.sin(11.1*v))
 stop=np.clip(.572+.31*np.sin(7.94*v+15.8*blade)+.37*np.sin(14.79*v-22.6*blade),0,1)
 skew=np.sin(49.8*v+23.8*blade+1.4*np.sin(10.4*v-32.5*blade))
 cut=(.86*trough+.64*jack*stop+.24*skew-.64*stop*stop-.18)*.001
 if material=='drift':cut*=1.28
 elif material=='cedar':cut*=.91
 # A crease shares displacement across both sides. UV seam or duplicated
 # triangle corners must not open a split in a formerly solid member.
 count=np.bincount(ids)
 return np.column_stack([np.bincount(ids,weights=n*cut)/count for n in rows[:,3:6].T])

def handrail(f,x0,z0,x1,z1,y,m='oak'):
 """One continuous ploughed moulding, centred over the stair spindles.
 Set out the vertical section at the post faces so both plumb end cuts
 remain seated even on steep flights. Measurements in metres.
 """
 if x1<x0:x0,x1,z0,z1=x1,x0,z1,z0
 span=math.hypot(x1-x0,z1-z0)
 if x1-x0<.04:raise ValueError('no horizontal handrail bearing')
 if f.lod:return f.beam(m,(x0,y,z0+.915),(x1,y,z1+.915),.11,.094)
 # Bottom seat, eased heel, thumb cove and crowned grip. A triangular
 # fan on an inset point avoids folding a concave section across its cove.
 profile=[(.033,.854),(.038,.858),(.039,.868),(.037,.881),(.034,.889),
          (.034,.894),(.037,.902),(.046,.909),(.050,.915),(.051,.923),
          (.05,.94),(.046,.955),(.038,.964),(.028,.97),(.015,.973)]
 lean=getattr(f,'profile','source')=='game'
 if lean:profile=[profile[i] for i in (0,4,8,11,13)]
 profile=[(-.033,.854),*profile,(0.,.975),*[(-w,h) for w,h in reversed(profile[1:])]]
 phase=_phase(f,x0,y,z0,(0,0))
 shift=(phase/tau,(phase*1.793)%1)
 n=max(2,math.ceil(span/(1.28 if lean else .252)))
 rings=[]
 for j in range(n+1):
  t=(j+(.142*sin(phase+1.881*j) if j and j<n else 0))/n
  x=x0+(x1-x0)*t;z=z0+(z1-z0)*t
  swell=.00136*sin(phase+span*t*8.7)+.00077*cos(23.8*t*span-phase)
  rings.append([(x,y+w*(1+.017*sin(1.293*phase+span*t*9.1))+swell,
                 z+h+.0012*cos(14.3*t*span+phase+w*28.)) for w,h in profile])
 f.loft(m,rings,shift,cap=False)
 for ring in (rings[0][::-1],rings[-1]):
  x=ring[0][0];zc=(z0 if x==x0 else z1)+.905
  for a,b in zip(ring[-1:]+ring[:-1],ring):
   f.face('endgrain',[(x,y,zc),a,b],(.5,.5),[(0,0),(a[1]-y,a[2]-zc),(b[1]-y,b[2]-zc)])
