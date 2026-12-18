"""Resolve local interfaces from built plots, never from manually duplicated world vertices."""
from fabric import *
import shapely as sh
import returns
specs=site_plan('returns.json')
def serial(slot):return slot if slot<42 else slot+1
def side(slot):
 return {1 for v in specs if v[1]==slot}|{3 for v in specs if v[2]==slot}
def face(h,sign):
 x,y,z=h['centre'];w,d=h['bays']
 return [np.array([x,y])+around(sign*w*1.6,s*d*1.6,h['yaw']) for s in [-1,1]]
def fill(lib,at,homes,reserve,roads,width):
 returns.register(lib)
 byid={serial(k):h for k,h in enumerate(homes)}
 wings=[];links=[];extensions=[];polys=[]
 for name,i,j,h,through,*bends in specs:
  parts=bends.pop()['segments'] if bends and isinstance(bends[-1],dict) else [{}]*(len(bends)+1)
  if len(parts)!=len(bends)+1:raise ValueError((name,'one schedule per segment'))
  u=byid[i];v=byid[j]
  if side_taken:=((u.get('party') or {}).get('right') or (v.get('party') or {}).get('left')):raise ValueError((name,'occupied end'))
  sections=[face(u,1),*map(np.array,bends),face(v,-1)]
  for part,(start,end) in enumerate(zip(sections,sections[1:])):
   p,q=start;a,b=end
   tag=name+(' '+str(part+1) if bends else '')
   pg=sh.Polygon([p,a,b,q])
   if not pg.is_valid or not pg.equals(pg.convex_hull):raise ValueError((tag,start,end))
   for t in homes:
    if 'bays' not in t:continue
    l,r=face(t,-1);x,y=face(t,1)
    if sh.Polygon([l,x,y,r]).intersection(pg).area>.001:raise ValueError((tag,'entered',t['name']))
   z=u['centre'][2]
   assert abs(z-v['centre'][2])<.01
   profile=parts[part]
   if not isinstance(profile,dict) or set(profile)-{'passage','face','shades','folds','ivy'}:raise ValueError((tag,'bad frontage'))
   opened=profile.get('passage',through)
   if type(opened) is not bool:raise ValueError((tag,'bad passage'))
   # A closed part is hollow. Wall it off wherever the next part of the same wing is an open passage.
   beside=[parts[k].get('passage',through) if 0<=k<len(parts) else False for k in (part-1,part+1)]
   seal=tuple(not opened and other for other in beside)
   A=at(*p,0,tag,z)
   returns.wing(A,np.array([p,q,a,b])-p,h,opened,'ochre' if i in (25,35) else 'plaster',
                registry=lib,face=profile.get('face'),shades=profile.get('shades'),folds=profile.get('folds',()),ivy=profile.get('ivy',()),seal=seal)
   reserve(pg,z-.359)
   if not opened:polys.append(pg)
   apron=sh.LineString([p,a]).buffer(-2.075,single_sided=True,cap_style='flat')
   extensions.append(apron)
   inc=sh.union_all([sh.LineString(np.array(line)[:,:2]).buffer(width(k)/2,cap_style='flat') for k,line in roads.items()])
   cut=pg.intersection(inc).area
   wings.append(dict(name=tag,hosts=[u['name'],v['name']],ends=[i,j],footprint=list(pg.exterior.coords)[:-1],metres=round(length(a-p),3),back=round(length(q-b),3),area=pg.area,passage=opened,levels=h,z=z,roadOverlap=cut))
   if cut>.1:print('Road intrusion',tag,cut,flush=True)
   links.append([i,j])
 # Measure building components separately from road access.
 for i,u in byid.items():
  for j,v in byid.items():
   if i>=j or not u.get('party') or not v.get('party'):continue
   l,r=u['party'],v['party']
   if l['run']==r['run'] and abs(l['slot']-r['slot'])==1:links.append([i,j])
 clusters=[{i} for i in byid if i>=8]
 for a,b in links:
  A=next(s for s in clusters if a in s);B=next(s for s in clusters if b in s)
  if A!=B:A.update(B);clusters.remove(B)
 info=dict(wings=wings,links=links,components=[sorted(t) for t in clusters],isolated=[byid[next(iter(t))]['name'] for t in clusters if len(t)==1])
 Path('survey/blocks.json').write_text(json.dumps(info,indent=1))
 print('Street components',info['components'],flush=True)
 return extensions,polys
def length(p):return np.linalg.norm(p)
