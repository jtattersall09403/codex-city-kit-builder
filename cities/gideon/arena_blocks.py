"""Fit tiled wings to actual surveyed rear wall faces. Sector boundaries belong to the streets."""
from fabric import *
import rings,shapely as sh
from hashlib import sha256
from arena_parts import endwall, joint_spline, wedge, link, court, finish
@lru_cache(None)
def settlement_plan():return site_plan('arena.json')
def party(name,side,i,lvl):
 if side!=2 or lvl:return False
 for fit in settlement_plan()['abutments']:
  if name in fit['rear']:
   # Rear bays are generated from local right to left.
   return i==0 or fit['cut'][0]<0
 return False
def bearing(h,u):
 return np.array(h['centre'][:2])+around(u,h['bays'][1]*1.6,h['yaw'])
def fill(lib,at,homes,reserve,roads,width):
 x,y,z=settlement_plan()['centre']
 # Sector count, gates and drum radius come from the seating terms of arena.json.
 ring=rings.yard(settlement_plan());N=ring['n'];gates=ring['gates'];dr=ring['d']
 plots={h['name']:h for h in homes}
 origins=np.array([x,y])
 closed=[];joins=[];used=set();occupied=[]
 parcels=[]
 for h in homes:
  if 'bays' not in h:continue
  w,d=np.array(h['bays'])*1.6
  parcels.append(sh.Polygon([np.array(h['centre'][:2])+around(u,v,h['yaw']) for u,v in [(-w,-d),(w,-d),(w,d),(-w,d)]]))
 streets=sh.union_all([sh.LineString(np.array(line)[:,:2]).buffer(width(k)*.5) for k,line in roads.items()])
 def record(j,P):
  if j%N in used:raise ValueError(('occupied sector',j))
  used.add(j%N)
  if not P.is_valid or not P.equals(P.convex_hull) or P.intersection(streets).area>.001:raise ValueError(('bad sector',j))
  if any(P.intersection(Q).area>.0001 for Q in parcels+occupied):raise ValueError(('arena encroachment',j))
  occupied.append(P)
  reserve(P,z)
  if j not in gates:closed.append(P)
 for run in rings.scheduled(settlement_plan()['runs'],N):
  name=run['name'];S=run['start'];jobs=run['uses']
  A=at(x,y,0,name,z)
  rings.stalls(A,S,jobs,run.get('flues',()),run.get('ivy',()),run.get('shared',()),flanks=run.get('flanks',(None,None)),y=ring)
  for i,job in enumerate(jobs):
   j=S+i
   record(j,sh.Polygon([origins+around(s*r*ring['K'],-r,j*pi/(N/2)) for r,s in [(13.28+dr,-1),(16.4+dr,-1),(16.4+dr,1),(13.28+dr,1)]]))
 for fit in settlement_plan()['abutments']:
  hosts=[plots[n] for n in fit['rear']]
  left,right=fit['cut'];seq=fit['sectors'];n=len(seq)
  start=bearing(hosts[0],left);end=bearing(hosts[-1],right)
  line=sh.LineString([start,end])
  chain=[start]
  for h in hosts:
   w=h['bays'][0]*1.6
   lo=left if h is hosts[0] else -w
   hi=right if h is hosts[-1] else w
   if not -w<=lo<hi<=w or math.dist(chain[-1],bearing(h,lo))>.0001:raise ValueError(('disconnected rear bearing',h['name']))
   chain.append(bearing(h,hi))
  if abs(line.length-sh.LineString(chain).length)>.0001:raise ValueError(('bent house face',fit['name']))
  if not n or not set(seq).isdisjoint(gates) or any(b-a!=1 for a,b in zip(seq,seq[1:])):raise ValueError('fit consecutive sectors outside both gates')
  fitted=link(at(x,y,0,fit['name'],z),seq[0],n,np.array([start,end])-origins,lib,ring)
  for j,key,P in fitted:
   P=sh.transform(P,lambda xy:xy+origins);record(j,P)
   joins.append(dict(sector=j,key=key,hosts=fit['rear'],footprint=list(P.exterior.coords)[:-1],bearing=line.length/n,roadGap=P.distance(streets)))
 # The rear wall and coping continue across tight lanes where a full bay would block traffic.
 A=at(x,y,0,'Arena',z)
 finish(A,settlement_plan()['runs'],used,y=ring)
 rings.screens(A,lib,settlement_plan().get('screens',()),used,ring)
 Path('survey/arena.json').write_text(json.dumps(dict(walks=settlement_plan()["walks"],joins=joins,occupied=sorted(used)),indent=1))
 return closed

