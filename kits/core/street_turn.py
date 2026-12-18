"""Close two street cuts using one habitable return in the first owner's frame.

A turn joins the right end of 'from' to the left end of 'to'. Both runs
must meet a common axis endpoint at the same storey count. Offsets are
measured along each street axis. A short overhang beyond the axis is allowed
only at the connected ends. Existing road clearance still applies.
"""
import math
import numpy as np
import shapely as sh
from roomkit import check,valid
from fabric import frame

def extension(spec,run,before,after):
 ends=[run['id']+'/'+p['name'] for p in run['plots']]
 for distance,index,key in ((-before,0,'to'),(after,-1,'from')):
  if distance<=1e-6:continue
  if run['side']==-1:index,key=-1-index,'from' if key=='to' else 'to'
  check(distance<=3.2 and any(t[key]==ends[index] for t in spec.get('turns',[])),
        'run overhang',run['id'])

def support(f,polygon,base,top):
 """Span narrow horizontal chords. The public pavement and room floor
 have different datums. Strip anchors follow each cut, even at right angles."""
 shape=sh.Polygon(polygon)
 x,y,X,Y=shape.bounds
 n=math.ceil((Y-y)/.128);step=(Y-y)/n
 for k in range(n):
  v=y+step*(k+.5)
  cuts=sh.intersection(shape,sh.LineString([(x-1,v),(X+1,v)]))
  for chord in sh.get_parts(cuts):
   if chord.length<.005:continue
   lo,_,hi,_=chord.bounds
   f.hit((lo+hi)/2,v,(base+top)/2,hi-lo+.008,step+.008,top-base)

def count(length,arch):
 # Keep both passage axes central. Odd groups share the same central arch.
 choices=[n for n in range(1,17) if (not arch or n%2) and 2.22<=length/n<=4.35]
 check(choices,'adjust the end setbacks to leave a full window or portal',length)
 return min(choices,key=lambda n:abs(length/n-3.2))

def connect(turns,houses,roads,site,polys,views,stations,routes):
 result={};used=set()
 runs={node['id']:node['parameters']['plots'] for node in site if node.get('recipe')=='row'}
 lanes={k:sh.LineString(np.array(axis['axis'])[:,:2]) for k,axis in roads.items()}
 for t in turns:
  name=valid(t['id']);left=t['from'];right=t['to'];through=t.get('passage',False)
  check(not set(t)-{'id','from','to','owner','face','passage','shades','folds','ivy'},'unknown turn field',name)
  check(left!=right and left in houses and right in houses and name not in result and name not in views and name not in stations,'bad turn address',name)
  A=houses[left];B=houses[right];levels=A['levels']
  check(type(through)==bool and type(levels)==int and levels==B['levels'] and int(through)<levels<=3,'match occupied storeys',name)
  owner=t.get('owner',left)
  check(owner in (left,right) and 'wing' not in houses[owner],'one wing per dwelling',name)
  for key,i,side in [(left,-1,1),(right,0,3)]:
   run,plot=key.split('/');row=runs[run][i]
   check(row['name']==plot and (key,side) not in used,'occupied party end',key)
   if owner==right==key:check(not row.get('chimney',True),'clear the left hearth before placing the passage',key)
   used.add((key,side));row['party']=[*row.get('party',[]),side]
   if through:row['underpass']=[*row.get('underpass',[]),side]
  p,q=np.asarray(A['bounds'])[1:3];a,b=np.asarray(B['bounds'])[[0,3]]
  polygon=np.array([p,a,b,q])
  area=sh.Polygon(polygon)
  edges=np.roll(polygon,-1,axis=0)-polygon
  lengths=np.linalg.norm(edges,axis=1)
  dirs=edges/np.maximum(lengths[:,None],1.e-8)
  check(min(lengths)>=2.22 and area.is_valid and all(np.linalg.det([d,e])>.51 for d,e in zip(dirs,np.roll(dirs,-1,axis=0))),
        'adjust street cut to remove slivers',name)
  counts=[count(l,through) for l in lengths[::2]]
  for k,poly in polys.items():check(area.intersection(poly).area<1e-6,'overlapping return',name,k)
  for k,line in lanes.items():check(line.distance(area)>=roads[k]['width']/2+1.38-1e-6,'turn impinges on walk',name,k)
  polys[name]=area
  U,V=lanes[A['street']],lanes[B['street']]
  joint=[u for u in U.coords if min(math.dist(u,v) for v in V.coords)<1e-6]
  check(len(joint)==1,'turn requires shared road endpoint',name)
  origin=np.array(joint[0])
  def foot(pt,line):
   s,e=np.array(line.coords);d=e-s
   proj=s+d*((pt-s)@d)/(d@d)
   return origin+(pt-proj) if line.distance(sh.Point(proj))>1e-6 else proj
  apron=sh.Polygon([p,a,foot(a,V),origin,foot(p,U)])
  check(apron.is_valid and apron.intersection(area).area<1e-6,'reversed street corner',name)
  base=A['centre'][2]
  middle=(p+a)/2
  normal=np.array([dirs[0,1],-dirs[0,0]])
  views[name]=[[*(middle+normal*3.64),base+1.332],[*middle,base+2.51],21]
  stations[name]=[*(middle+normal*.81),base-.242]
  if through:
   tail=(b+q)/2;rear=np.array([dirs[2,1],-dirs[2,0]])
   apron=sh.union_all([apron,area,sh.Polygon([q,b,b+rear*1.35,q+rear*1.35])])
   for k,poly in polys.items():
    if k!=name:check(apron.intersection(poly).area<1e-6,'passage exit conflicts',name,k)
   stations[name]=[*middle,base-.242]
   routes[name]=[[*pt,base-.242] for pt in [middle+normal*.82,middle,tail,tail+rear*.82]]
  rotation=frame(math.radians(A['yawDegrees']))[:2,:2]
  def here(seq):return np.round((np.asarray(seq)-p)@rotation,8)
  # Perform the circular cuts in the host's own frame. Otherwise GEOS
  # can split coincident arc chords differently after rotating the street.
  apron=sh.Polygon(here(apron.exterior.coords))
  for k,line in sorted(lanes.items()):
   cut=sh.LineString(here(line.coords)).buffer(roads[k]['width']/2+.165)
   apron=apron.difference(cut)
  check(apron.geom_type=='Polygon' and not apron.interiors and apron.area>.1,'apron disconnected',name)
  coords=np.asarray(sh.normalize(sh.set_precision(apron,1e-7)).exterior.coords)[:-1]@rotation.T+p
  ends=(np.asarray([p,q,a,b])-p)@rotation
  # Use local cuts as the key so rotation and translation retain the saddle.
  def local(v):
   r=np.round(v,8);r[np.abs(r)<1e-8]=0.
   return r.tolist()
  opt={k:t[k] for k in ('face','folds','shades','ivy') if k in t}
  if 'shades' not in opt:
   opt['shades']=[] if through else [j for j in range(1,counts[0]) if j%4 in (1,2)]
  if 'folds' not in opt and levels>1 and opt.get('face')=='ochre':
   opt['folds']=[j for j in range(counts[0]) if j%3==0]
  profile=dict(counts=counts,apron=local((coords-p)@rotation))
  site.append(dict(id=name,recipe='return',pose=[*p,base,A['yawDegrees']],
                   parameters=dict(ends=local(ends),levels=levels,passage=through,turn=profile,**opt)))
  home=houses[owner]
  localpoly=local((polygon-home['centre'][:2])@frame(math.radians(home['yawDegrees']))[:2,:2])
  home['wing']=dict(name=name,turn=True,first=int(through),levels=levels,polygon=localpoly,counts=counts)
  result[name]=dict(hosts=[left,right],owner=owner,bounds=polygon.tolist(),apron=coords.tolist(),
                    levels=levels,counts=counts,passage=through,area=area.area,
                    usable=area.buffer(-.39,join_style='mitre').area,**opt)
 return result

def deck(f,polygon,z0,z1):
 """Cut the jointed board stock on two inclined gables, retaining metric UVs.

 Bearing stations follow the same joist fractions as the return. Horizontal
 fibres run along each plank. The upper deck exposes the eased face upwards,
 with the unwalked ceiling inverted to show the same face from below.
 """
 import boardfield
 p,a,b,q=polygon
 front=a-p;back=b-q
 length=max(np.linalg.norm(front),np.linalg.norm(back))
 axis=front+back;axis=axis/np.linalg.norm(axis)
 cross=np.array([-axis[1],axis[0]])
 width=((q-p)+(b-a))@cross*.5
 n=math.ceil(length/.629)
 seats=[length*((j+.5)/n-.5) for j in range(1,n,3)]
 # One guide holds references to the emitted quads. Adjust them in place
 # before packing so the normal pass follows the new shoulders exactly.
 start=len(f.faces['oak'])
 direction=-1 if z1==0 else 1
 boardfield.panel(f,'oak',0,0,0,length,width,z1-z0,(.151,.429),seats)
 for xyz,uv,_ in f.faces['oak'][start:]:
  local=(xyz-f.org)@f.R
  t=local[:,0:1]/length+.5
  u=direction*local[:,1:2]/width+.5
  xy=(p+front*t)*(1-u)+(q+back*t)*u
  v=np.column_stack([xy,(z1+z0)*.5+direction*local[:,2]])
  xyz[:]=v@f.R.T+f.org
  # Retain the stock end-cut charts on vertical closures.
  if np.ptp(local[:,0])>.01 and np.ptp(local[:,1])>.001:
   uv[:,0]=direction*((xy-p)@cross)
   uv[:,1]=(xy-p)@axis
