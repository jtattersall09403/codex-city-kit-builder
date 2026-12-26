"""Continuous clearance of exterior approaches and bends in both geometry streams."""
import argparse, json, math, csv
from collections import Counter
from pathlib import Path
from itertools import product
import numpy as np
import shapely as sh
from scipy.optimize import linprog,nnls

RADIUS,STEP,HEIGHT=32/70,32/70,128/70
SIDE=.52

def load(path):return json.loads(Path(path).read_text())
def optional(path,default):
 # A site without boardwalks, an arena or a fleet sweeps without them.
 return load(path) if Path(path).is_file() else default
def goals():
 # Site walking lines that the layout cannot supply. Every block is optional.
 from fabric import site_plan
 try:return site_plan('route-goals.json')
 except FileNotFoundError:return {}
def route_segments(site,city):
 def lines(kind,name,points,lanes=False):
  prev={}
  for j,(start,end) in enumerate(zip(points,points[1:]),1):
   p,q=np.array(start,float),np.array(end,float)
   dx,dy=(q-p)[:2]
   if dx==dy==0:continue
   side=np.array([-dy,dx,0])/math.hypot(dx,dy)
   for off in ([0,-SIDE,SIDE] if lanes else [0]):
    a,b=p+off*side,q+off*side
    if off and off in prev and np.linalg.norm(prev[off]-a)>1e-5:
     yield kind,name,'bend '+str(j-1),off,prev[off],a
    prev[off]=b
    yield kind,name,str(j),off,a,b
 def door(kind,name,x,y,z,a):
  yield from lines(kind,name,[[x+d*math.sin(a),y-d*math.cos(a),z] for d in (.62,2.25)])
 fixed=goals()
 court=fixed.get('court')
 if court and any(r[0]=='WritFrame' and r[5]==court['host'] for r in city['layout']):
  # Climb on the axis of each intercolumniation, 1.148 m between column
  # hulls, and turn to the wall station only behind the colonnade.
  for x,c,name in court['climbs']:
   yield from lines('court',name,[*[[c,*p] for p in court['steps']],[x,*court['station']]])
  yield from lines('court','Behind portico',court['behind'])
 for home in site['homes']:
  for j,d in enumerate(home['doors']):
   yield from door('entrance',home['name']+(f' {j+1}' if j else ''),*d)
  for j,(x,y,z,a) in enumerate(home.get('galleries',[])):
   points=[[x+t*math.cos(a)+.94*math.sin(a),y+t*math.sin(a)-.94*math.cos(a),z+.037] for t in [-.537,.537]]
   yield from lines('gallery',home['name']+' '+str(j+1),points)
 for kind,routes in [('road',site['roads']),('walk',optional('survey/walks.json',{})),('arena',optional('survey/arena.json',{}).get('walks',{}))]:
  for name,points in routes.items():yield from lines(kind,name,points,True)
 from southwatch import world_routes
 for name,points in world_routes(city['layout']):yield from lines('south watch',name,points)
 if any(k=='WatchFoot' for k,*_ in city['layout']):
  from watchwalk import routes as harbour_paths
  for name,points in harbour_paths().items():yield from lines('watchwalk',name,points)
 # Each bay of a covered arcade is walked through its arch until the body stands clear on both sides.
 spans=Counter()
 for k,x,y,z,a,g,*_ in city['layout']:
  if not k.startswith('PassageArch'):continue
  spans[g]+=1
  yield from lines('arch',f'{g} {spans[g]}',[[x+d*math.sin(a),y-d*math.cos(a),z-.36] for d in (-.82,.82)])
 if 'quay' in fixed:yield from lines('quay','Quay',fixed['quay'],True)
 piers=fixed.get('piers',{'rows':[]})
 for j,(y,L) in enumerate(piers['rows'],1):
  end=piers['walk'][-1][0];(tip,tz),(back,half,hz)=piers['tip'],piers['head']
  points=[[x,y,z] for x,z in piers['walk']]+[[end-L+tip,y,tz]]
  yield from lines('pier',str(j),points,True)
  if j not in piers['headless']:yield from lines('pier',str(j)+' head',[[end-L+back,y+t,hz] for t in [-half,half]],True)
 fleet=optional('survey/fleet.json',[])
 for b in fleet:
  if 'door' in b:yield from door('cabin',b['name'],*b['door'])
  if 'boarding' in b:
   x,y,z=b['boarding'];y1=fixed['boarding'][b['type']]
   yield from lines('boarding',b['name'],[[x,y1,1.02],[x,y,z]])
   if 'door' in b:
    X,Y,Z,A=b['door']
    yield from lines('deck',b['name'],[b['boarding'],[X+1.01*math.sin(A),Y-1.01*math.cos(A),Z]])
 for k,x,y,z,a,g,*_ in city['layout']:
  if k=='WatchDrum':yield from lines('gate',g,[[x+6*math.sin(a),y-6*math.cos(a),z],[x,y,z]],True)
  rules=[r for r in fixed.get('pieces',[]) if k in r['keys'] and g==r['group']]
  if k=='Hatch' and not rules:
   for b in fleet:
    if g==b['name'] and 'boarding' in b:
     # The hoop fastener in boats.hatch is 0.86 m toward the bow.
     yield from lines('deck hatch',g,[b['boarding'],[x-.86,y+1.28,z]])
  if k=='Slip':
   yield from lines('slip',g,[[x-u*math.sin(a),y+u*math.cos(a),z-h] for u,h in [(0,0),(1.41,0),(5.1,2.16),(6.13,2.16)]])
  if k=='Strongbox':yield from lines('deposit',g,[[x+d*math.sin(a),y-d*math.cos(a),z-.534] for d in [1.242,1.74]])
  for r in rules:
   if 'walk' in r:yield from lines(r['line'],g,[[x+u,y+v,z+w] for u,v,w in r['walk']])

def frame(a):
 c,s=math.cos(a),math.sin(a)
 return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def geometry(city):
 stream=np.memmap('atlas/city0.bin',mode='r',dtype='<f4').reshape(-1,8)
 lib=city['pieces']
 assert sum(n for info in lib.values() for _,i,n in info['0'])==len(stream)
 cube=np.array(list(product([-.5,.5],repeat=3)))
 faces=np.array([[a,b,c] for a,b,c,d in [(0,2,6,4),(1,5,7,3),(2,3,7,6),(0,4,5,1),(0,1,3,2),(4,6,7,5)] for a,b,c in [(a,b,c),(c,d,a)]])
 for i,(k,x,y,z,a,g,u,v,w) in enumerate(city['layout']):
  if k=='Water':continue
  info=lib[k];rs=np.diag([u,v,w])@frame(a).T
  def world(t):return t@rs+[x,y,z]
  if info['hulls']:
   boxes=[(cube*h[3:6]@np.reshape(h[6:],(3,3)).T+h[:3])[faces] for h in info['hulls']]
   yield 'collision',i,world(np.concatenate(boxes))
  for mat,p,n in info['0']:
   for l in range(0,n,60000):
    yield 'visual',i,world(stream[p//32+l:p//32+min(n,l+60000),:3].reshape(-1,3,3))

# Subtract every foot position on the segment from every triangle point.
# The resulting relative coordinates fill a triangular prism, including the
# degenerate coplanar case. Intersect its edges with the climb and head planes.
# Project the clipped vertices to XY. A disk hits iff their convex hull is
# within the actor radius of the origin. This includes both endpoint caps.
EDGES=np.array([(0,1),(1,2),(2,0),(3,4),(4,5),(5,3),(0,3),(1,4),(2,5)])
ZERO=sh.Point(0,0)
def test(tris,p,q,bottom=STEP,top=HEIGHT):
 delta=q-p;L=np.linalg.norm(delta[:2])
 axis=delta[:2]/L
 x=(tris[:,:,:2]-p[:2])@axis;y=(tris[:,:,:2]-p[:2])@np.array([-axis[1],axis[0]])
 slope=delta[2]/L
 z=tris[:,:,2]-p[2]-x*slope
 r=RADIUS
 keep=((tris[:,:,2].max(1)>min(p[2],q[2])+bottom)&(tris[:,:,2].min(1)<max(p[2],q[2])+top)&
       (x.min(1)<L+r)&(x.max(1)>-r)&(y.min(1)<r)&(y.max(1)>-r)&
       (z.max(1)>bottom-abs(slope)*r)&(z.min(1)<top+abs(slope)*r))
 if not keep.any():return
 tris=tris[keep]
 prism=np.concatenate([tris-p,tris-q],axis=1)
 a,b=prism[:,EDGES[:,0]],prism[:,EDGES[:,1]]
 pts=[prism[:,:,:2]];masks=[(prism[:,:,2]>=bottom)&(prism[:,:,2]<=top)]
 for clip in [bottom,top]:
  denom=b[:,:,2]-a[:,:,2]
  f=(clip-a[:,:,2])/np.where(denom!=0,denom,1)
  masks.append((denom!=0)&(f>=0)&(f<=1))
  pts.append(a[:,:,:2]+(b[:,:,:2]-a[:,:,:2])*f[:,:,None])
 pts=np.concatenate(pts,axis=1);mask=np.concatenate(masks,axis=1)
 assert mask.any(1).all()
 # Reuse one valid corner for unused slots in the fixed-size vertex buffer.
 pts[~mask]=np.broadcast_to(pts[np.arange(len(pts)),mask.argmax(1),None],pts.shape)[~mask]
 # A hull is of its vertices alone. A line through them holds them in one array, where a multipoint makes an object of each.
 polys=sh.convex_hull(sh.linestrings(pts))
 distances=sh.distance(polys,ZERO)
 i=int(distances.argmin());distance=float(distances[i])
 if distance>=r-1e-7:return
 witness=sh.shortest_line(ZERO,polys[i])
 x,y=witness.coords[-1]
 # Find an actual point of contact on this triangle at an admissible height.
 A=np.vstack([np.column_stack([tris[i].T,-delta]),[1,1,1,0]])
 result=linprog(A[2],A_ub=[-A[2],A[2]],b_ub=[-p[2]-bottom,p[2]+top],
                A_eq=A[[0,1,3]],b_eq=[p[0]+x,p[1]+y,1],bounds=(0,1),method='highs')
 # The hit is settled above. A touch at the very edge of the heights may have no exact answer: the nearest is told.
 if result.success:x=result.x
 else:
  x=nnls(A[[0,1,3]],[p[0]+x,p[1]+y,1])[0]
  x[:3]/=max(x[:3].sum(),1e-9);x[3]=min(x[3],1)
 point=x[:3]@tris[i]
 t=x[3];feet=p+t*delta
 return dict(distance=round(distance,5),intrusion=round(r-distance,5),height=round(float(point[2]-feet[2]),4),
             station=round(float(t*L),4),contact=point.round(4).tolist(),feet=feet.round(4).tolist())

def run(margin=.2):
 city=load('atlas/city.json');site=load('survey/district.json')
 routes=list(route_segments(site,city))
 p=np.array([v[-2] for v in routes]);q=np.array([v[-1] for v in routes])
 low=np.minimum(p,q)+[-RADIUS,-RADIUS,STEP];high=np.maximum(p,q)+[RADIUS,RADIUS,HEIGHT+margin]
 hits={}
 for mode,i,tri in geometry(city):
  lower=tri.min(1);upper=tri.max(1)
  ids=np.flatnonzero(((low<=upper.max(0))&(high>=lower.min(0))).all(1))
  for j in ids:
   use=((lower<=high[j])&(upper>=low[j])).all(1)
   if not use.any():continue
   selected=tri[use]
   floor=min(p[j,2],q[j,2])
   result=test(selected,p[j],q[j])
   overhead=False
   if not result and margin and upper[use,2].max()>floor+HEIGHT:
    result=test(selected,p[j],q[j],HEIGHT,HEIGHT+margin)
    overhead=True
   if not result:continue
   key=(j,i,mode)
   score=(overhead,result['distance'])
   if key not in hits or score<(hits[key]['overhead'],hits[key]['distance']):
    kind,name,section,lane,*_=routes[j]
    k,_,_,_,_,g,*_=city['layout'][i]
    priority=5 if overhead else 1+2*bool(lane)+int(mode=='visual')
    hits[key]=dict(priority=priority,overhead=overhead,kind=kind,name=name,segment=section,lane=lane,piece=k,group=g,mode=mode,index=i,**result)
 out=sorted(hits.values(),key=lambda h:(h['priority'],h['distance'],h['name']))
 rows=[]
 for j,(kind,name,section,lane,a,b) in enumerate(routes):
  found=[h for (idx,_,_),h in hits.items() if idx==j]
  best=min(found,key=lambda h:(h['priority'],h['distance']),default={})
  rows.append(dict(kind=kind,name=name,segment=section,lane=lane,start=a.round(4).tolist(),end=b.round(4).tolist(),
                   priority=best.get('priority',0),worst=best.get('piece'),contacts=len(found)))
 rows.sort(key=lambda h:(h['priority'] or 6,h['name']))
 report=dict(radius=RADIUS,step=STEP,height=HEIGHT,overheadMargin=margin,units='metres',
             scope='Upright cylinder above climb height on nominal graded segments, including endpoint caps and straight connectors at offset turns. Entrance centre runs from 0.62 to 2.25 metres from the door at sill height. Independent of ground support, door animation and network connectivity.',
             priority=['clear','centre collision','centre visual','side collision','side visual','overhead margin only'],
             coverage=Counter(r['kind'] for r in rows),segments=len(rows),
             buildings=len(site['homes']),withoutDoors=[h['name'] for h in site['homes'] if not h['doors']],
             bodyHits=sum(not v['overhead'] for v in out),affected=sum(0<r['priority']<5 for r in rows),
             overheadOnly=sum(r['priority']==5 for r in rows),contacts=out,routes=rows)
 Path('Review/headroom.json').write_text(json.dumps(report,indent=1))
 with open('Review/headroom.csv','w') as f:
  w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
 print(len(routes),'sweeps,',report['affected'],'body contacts by segment,',report['overheadOnly'],'overhead advisories')
 for h in out[:8]:
  print(h['priority'],h['name'],h['segment'],h['lane'],h['piece'],h['mode'],h['contact'])
 return report

def selftest():
 p,q=np.array([0.,0.,0.]),np.array([2.,0.,0.])
 def bar(x,y,z):
  return np.array([[[x,-y,z],[x,y,z],[x,y,z+.05]]])
 # A thin beam and a cap contact. Both endpoints lie outside the second beam.
 assert test(bar(.617,.1,1.7),p,q)['distance']==0
 assert test(bar(2.37,.1,1.7),p,q)['distance']==.37
 assert not test(bar(2.46,.1,1.7),p,q)
 assert not test(bar(.617,.1,1.9),p,q)
 assert test(bar(.617,.1,1.9),p,q,HEIGHT,HEIGHT+.2)
 assert not test(bar(.617,.1,.2),p,q)
 # A 1 in 2 rise reaches the underside. A high triangle at the low end clears.
 assert test(bar(1.9,.01,2.5),p,q+[0,0,1])
 assert not test(bar(.1,.01,2.5),p,q+[0,0,1])
 # Long projected face crosses path in plan. It clears after height clipping.
 assert not test(np.array([[[1.,0.,2.8],[1.,1.,1.5],[1.,1.,2.]]]),p,q)
 print('Headroom tests passed')

if __name__=='__main__':
 cli=argparse.ArgumentParser(description=__doc__)
 cli.add_argument('--strict',action='store_true',help='return nonzero for any body contact, including offset lanes')
 cli.add_argument('--margin',type=float,default=.2,help='additional overhead advisory band in metres')
 cli.add_argument('--test',action='store_true',help='run synthetic checks only')
 args=cli.parse_args()
 if not math.isfinite(args.margin) or args.margin<0:cli.error('invalid margin')
 if args.test:selftest()
 elif run(args.margin)['affected'] and args.strict:raise SystemExit(1)
