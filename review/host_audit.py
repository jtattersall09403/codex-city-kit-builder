"""Measure house-section opportunities from a built exterior site. Read-only inputs.
All lengths in metres. Headers in degrees. Candidate geometry is a research screen.
"""
from pathlib import Path
from math import pi,atan2,sin,cos,degrees,tan
from collections import defaultdict
from itertools import product
import json,argparse,os,csv,numpy as np,shapely as sh
from shapely.ops import nearest_points
from curtain_panel import is_panel
def read(p):return json.loads(Path(p).read_bytes())
def save(p,r):Path(p).write_text(json.dumps(r,indent=1,allow_nan=False)+'\n')
def rnd(x):return round(float(x),3)
def unit(a):return np.array([cos(a),sin(a)])
def heading(a):return degrees(a)%360
def normal(a):return (180-degrees(a))%360
def delta(a):return round((degrees(a)+90)%180-90,2)
def box(center,a,w,d):
 x=unit(a)*w*.5;y=unit(a+pi/2)*d*.5
 return sh.Polygon([center-x-y,center+x-y,center+x+y,center-x+y])
def shell(h):return box(np.array(h['centre'][:2]),h['yaw'],*[3.2*v for v in h['bays']])
def coords(shape):return np.array(shape.exterior.coords)[:-1].round(5).tolist()
def nameorder(n):return (0,int(n.split()[-1])) if n.startswith('Tenement ') else (1,n)
def near(q,d):return min((v.distance(q),k)for k,v in d.items())
def h2(p,q):return atan2(*(q-p)[::-1])
class Site:
 def __init__(self,root,wallhomes=None):
  self.root=Path(root);s=self.root/'survey'
  district=read(s/'district.json')
  self.width={'Blackwood Way':5.7,'North Rise':4.9,'Triumph':5.1,'east':5.2,'south':4.7,'Common entry':2.455,'Giovesse':3.7,'Bath approach':2.73,'Forge approach':3.05,'West walk':2.8,'East walk':2.8}
  self.homes={h['name']:h for h in district['homes'] if h.get('bays')}
  self.plots={k:shell(v) for k,v in self.homes.items()}
  self.plots.update({w['name']:sh.Polygon(w['footprint']) for w in read(s/'blocks.json')['wings']})
  if wallhomes:
   self.plots.update({r['host']:sh.Polygon(r['footprint']) for r in read(wallhomes)['fits']})
  self.subjects=sorted([k for k in self.homes if k.startswith('Tenement ') or k in ('Company','Jail','Herbalist','Bathhouse','General store','Smithy','Weaver','Dyer')],key=nameorder)
  arena=read(s/'arena.json')
  self.arena=arena
  self.trade={r['house']:r for r in read(s/'backing.json')}
  self.uses=read(s/'interiors.json')['briefs']
  self.roads={}
  for k,line in {**district['roads'],**arena['walks']}.items():
   seg=[sh.LineString([p[:2],q[:2]]).buffer(self.width.get(k,3.8)/2) for p,q in zip(line,line[1:]) if min(p[2],q[2])<8.5]
   if seg:self.roads[k]=sh.union_all(seg)
  self.zones={z['name']:sh.from_geojson(json.dumps(z['geometry'])) for z in read(s/'spaces.json')['zones']}
  self.nav={};self.goals={}
  for name in ('render','collision'):
   path=self.root/'Review'/('nav-'+name+'.json')
   if not path.exists():continue
   lines={}
   for key,v in read(path).items():
    if v['aim'][2]<6:self.goals[key]=sh.Point(v['aim'][:2])
    p=np.asarray(v['path'])
    if len(p)>1:
     chunks=np.split(p,np.nonzero((np.abs(p[:-1,2]-p[1:,2])>1)|(np.linalg.norm(p[:-1,:2]-p[1:,:2],axis=1)>3))[0]+1)
     valid=[k[:,:2] for k in chunks if len(k)>1 and k[:,2].min()<5.5]
     if valid:lines[key]=sh.MultiLineString(valid)
   self.nav[name]=(list(lines),sh.STRtree(list(lines.values())))
  city=read(self.root/'atlas/city.json');self.city=city;L=city['layout']
  self.defences={};self.walls={};self.segments=[];self.fittings={};self.special={};self.ports={};self.glass=defaultdict(list)
  glass=read(s/'daylight.json')['pieces']
  curtain=0;hill=0;prev=None
  for j,(k,x,y,z,a,n,sx,sy,sz) in enumerate(L):
   p=np.array([x,y]);X=unit(a);Y=unit(a+pi/2)
   if is_panel(k):k='Curtain'
   if k in ('Terrace','Curtain'):
    half=(1.6 if k=='Terrace' else 3.2)*sx
    l=p-half*X;r=p+half*X
    if k=='Curtain':
     if prev is None or np.linalg.norm(l-prev)>.003:curtain+=1
     prev=r
     name=f'C{curtain:02}';offset=1.05*sy
    else:
     name=f'H{hill:02}';hill+=1;offset=-.2685*sy
    self.segments.append((name,l+Y*offset,r+Y*offset,a,j))
   if k=='Arena':
    self.centre=p
    for u in range(36):
     angle=a+u*pi/18
     v=unit(angle);q=p-13.526*unit(angle+pi/2)
     self.segments.append((f'A{u:02}',q-v*13.526*tan(pi/36),q+v*13.526*tan(pi/36),angle,j))
   if k in ('Throat','Bastion','Belvedere'):
    self.defences[f'{n} {k} {j}']=box(p,a,9.6 if k=='Throat' else 6.14,6.14)
   if k in ('Leaf','Casement','Hatch','ArenaDoor'):
    self.ports[f'{n}/{k} {j}']=box(p-1.15*Y,a,2.05,2.95)
   if k in ('Stele','Twyllbek','Shard','SteleFoot','Cheek','StairSeat','Tread'):
    self.special[f'{n}/{k} {j}']=box(p,a,1.34 if k.startswith('Stele') else 5.32 if k in ('Shard','Twyllbek') else 4.95*sx if k!='Cheek' else .54,1.34 if k.startswith('St') and k!='StairSeat' or k in ('Shard','Twyllbek') else .59*sy)
   if n.startswith('Ground ') or k in ('SpoutRun','Scupper','WallLamp','GuildBoard','CatchLong','CatchShort','CatchFine','StoneSeat','RimStall','RimCellar'):
    self.fittings[f'{n}/{k} {j}']=sh.Point(x,y)
   for pane in glass.get(k,[]):
    u,v,w=pane['center'];span=pane['extent'][0]*sx
    centre=p+X*sx*u+Y*sy*v
    self.glass[n].append((k,j,centre,z+w*sz,a,box(centre-Y*.4,a,span+.11,1.1)))
  self.walls={j:sh.LineString([l,r]) for j,(k,l,r,a,idx) in enumerate(self.segments)}
  self.family={f:sh.MultiLineString([[l,r] for k,l,r,_,_ in self.segments if k.startswith(f)]) for f in 'CHA'}
  self.stalls={}
  for j in set(arena['occupied'])-{v['sector'] for v in arena['joins']}:
   X=unit(j*pi/18);Y=unit(j*pi/18+pi/2)
   self.stalls[f'A{j:02}']=sh.Polygon([self.centre+X*r*t*tan(pi/36)-Y*r for r,t in [(13.28,-1),(16.4,-1),(16.4,1),(13.28,1)]])
  self.links={f'A{v["sector"]:02}':(sh.Polygon(v['footprint']),v['hosts']) for v in arena['joins']}
  self.obstacles={**self.plots,**self.defences,**self.special}
  self.barriers={**self.obstacles,**self.ports,**self.roads}
  self.spatial=(list(self.barriers),sh.STRtree(list(self.barriers.values())))
  self.low=np.stack([l for k,l,*_ in self.segments]);self.vec=np.stack([r-l for k,l,r,*_ in self.segments]);self.kind=np.array([k[0] for k,*_ in self.segments])
 def face(self,name,side):
  h=self.homes[name];w,d=h['bays'];a=h['yaw'];p=np.array(h['centre'][:2]);X=unit(a);Y=unit(a+pi/2)
  if side=='rear':return p+d*1.6*Y,X,Y,w
  if side=='right':return p+w*1.6*X,-Y,X,d
  if side=='left':return p-w*1.6*X,Y,-X,d
 def cast(self,name,side,upto=28):
  p,x,y,w=self.face(name,side);rows=[]
  for t in np.arange(w+1)*3.2-w*1.6:
   u=p+x*t;v=(self.low-u)@x;a=self.vec@x
   s=-v/np.where(abs(a)<1e-5,1,a);dist=(self.low-u)@y+s*(self.vec@y)
   valid=(np.abs(a)>1e-5)&(dist>.001)&(dist<upto)&(s>=-1e-6)&(s<1.000001)
   out={}
   for family in 'CHA':
    pick=np.where(valid&(self.kind==family))[0]
    if not len(pick):continue
    j=pick[np.argmin(dist[pick])];k,l,r,b,_=self.segments[j]
    hit=u+y*dist[j];line=sh.LineString([u,hit])
    crosses=sorted(self.spatial[0][obj] for obj in self.spatial[1].query(line,predicate="intersects") if self.spatial[0][obj]!=name and self.barriers[self.spatial[0][obj]].intersection(line).length>.04)
    out[family]=dict(id=k,angle=delta(b-h2(np.zeros(2),x)),run=rnd(dist[j]),point=hit.round(5).tolist(),crosses=crosses)
   rows.append((u,out))
  return rows
 def report(self,name,poly,side,bays,family):
  h=self.homes[name];o,x,y,w=self.face(name,side)
  touched=[self.spatial[0][i] for i in self.spatial[1].query(poly,predicate='intersects') if self.spatial[0][i]!=name and self.barriers[self.spatial[0][i]].intersection(poly).area>.0005]
  obstacles=[k for k in touched if k in self.obstacles];roads=[k for k in touched if k in self.roads]
  reach={};through={}
  for k,(keys,tree) in self.nav.items():
   pressed=[keys[i] for i in tree.query(poly,predicate='dwithin',distance=32/70+.03)]
   reach[k]=len(pressed)
   through[k]=[n for n in pressed if n.startswith('Ground ') or n.startswith('Tenement ') or n in self.homes]
  mask=lambda q:poly.distance(q)<.03
  own=[]
  for k,j,c,z,a,q in self.glass[name]:
   if abs(delta(h2(np.zeros(2),x)-a))<.1 and mask(q):
    own.append([k,j,int(z>h['centre'][2]+3.4),rnd((c-o)@x+1.6*w)])
  windows=[f'{n}/{k}/{j}' for n,parts in self.glass.items() if n!=name for k,j,c,z,a,q in parts if poly.intersection(q).area>.02]
  targets=[n for n,q in self.goals.items() if poly.distance(q)<.52]
  cab=[k for k,(q,g) in self.links.items() if poly.intersection(q).area>.001 and name not in g]
  stalls=[k for k,q in self.stalls.items() if poly.intersection(q).area>.001]
  return dict(obstacles=sorted(obstacles),roads=sorted(roads),doors=sorted(k for k in touched if k in self.ports),otherWindows=windows,reworkPanes=own,targets=targets,paths=reach,via=through,stall=stalls,otherLinks=cab,ground=[n for n,t in self.zones.items() if t.intersection(poly).area>.2],fixtures=[n for n,t in self.fittings.items() if poly.distance(t)<.47])
 def seat(self,p,q,a,b):
  # Recover all intervening changes of direction on the real bearing.
  f=a['id'][0];r,t=np.array(a['point']),np.array(b['point'])
  if f=='C' or a['id']==b['id']:return [r,t]
  seq=[];delta=q-p
  for k,l,m,heading,j in self.segments:
   if k[0]!=f:continue
   for pt in (l,m):
    along=(pt-p)@delta/(delta@delta)
    if not .00001<along<.99999:continue
    if np.linalg.norm(pt-(r+along*(t-r)))>2:continue
    seq.append((along,pt))
  result=[r]
  for _,pt in sorted(seq,key=lambda s:s[0]):
   if np.linalg.norm(result[-1]-pt)>.00001:result.append(pt)
  return [*result,t]
 def sections(self,n):
  h=self.homes[n];parts=[]
  for side in ('rear','left','right'):
   origin,x,y,w=self.face(n,side)
   u=self.cast(n,side)
   for i,((p,v),(q,z)) in enumerate(zip(u,u[1:])):
    for family in set(v)&set(z):
     a=v[family];b=z[family];d=max(a['run'],b['run'])
     if d>14:continue
     if family=='C' and a['id']!=b['id']:continue
     hostSeat=self.seat(p,q,a,b)
     poly=sh.Polygon([p,q,*hostSeat[::-1]])
     if not poly.is_valid:continue
     extras=self.report(n,poly,side,[i,i+1],family)
     info=dict(name=n,face=side,bay=i,host=family,corner=[a['id'],b['id']],run=[a['run'],b['run']],diff=[a['angle'],b['angle']],splay=delta(h2(np.array(a['point']),np.array(b['point']))-atan2(x[1],x[0])),seatXY=np.array(hostSeat).round(5).tolist(),footprint=coords(poly))
     parts.append({**info,**extras})
  return parts
 def closest(self,n,fam):
  pg=self.plots[n];p,x,y,w=self.face(n,'rear')
  d,k,l,r,a=min([(sh.LineString([l,r]).distance(pg),k,l,r,a) for k,l,r,a,j in self.segments if k.startswith(fam)],key=lambda q:q[0])
  P,Q=nearest_points(pg,sh.LineString([l,r]));u,v=np.array(P.coords[0]),np.array(Q.coords[0])
  path=sh.LineString([u,v]);cross=path.buffer(.46,cap_style='flat')
  block=[self.spatial[0][i] for i in self.spatial[1].query(cross,predicate='intersects') if self.spatial[0][i]!=n and self.barriers[self.spatial[0][i]].intersection(path).length>.035]
  return dict(id=k,distance=rnd(d),delta=delta(a-self.homes[n]['yaw']),trace=[u.round(4).tolist(),v.round(4).tolist()],crosses=sorted(block))
 def radial(self,n):
  records=[];h=self.homes[n];org=np.array(h['centre'][:2]);y=unit(h['yaw']+pi/2)
  for k,(pg,names) in self.links.items():
   if n not in names:continue
   p,a,b,q=np.array(pg.exterior.coords)[:4]
   if self.plots[n].intersection(pg.buffer(.012)).area<.0008:continue
   sector=int(k[1:]);ang=sector*pi/18
   def length(s):return rnd(np.linalg.norm(s))
   # Replace the back interface at radius 13.31 with a seat on the continuous outer arena wall.
   p=self.centre+(p-self.centre)*(13.55/13.31);q=self.centre+(q-self.centre)*(13.55/13.31)
   fresh=sh.Polygon([p,a,b,q])
   overlap=sh.LineString([a,b]).intersection(self.plots[n].buffer(.0001)).length
   if overlap<.05:continue
   extras=self.report(n,fresh,'rear',[],k[0])
   info=dict(name=n,face='radial',bay=sector,host='A',corner=[k,k],run=[length(p-a),length(q-b)],diff=[delta(ang-h['yaw'])]*2,splay=delta(ang-h['yaw']),width=rnd(overlap),seatXY=[p.round(5).tolist(),q.round(5).tolist()],footprint=coords(fresh))
   records.append({**info,**extras})
  return records
 def summary(self,name,assign=None):
  home=self.homes[name];a=home['yaw'];w,d=home['bays']
  faces={side:[dict(xy=v.round(4).tolist(),hits=z) for v,z in self.cast(name,side)] for side in ('rear','left','right')}
  sections=self.sections(name);radial=self.radial(name)
  options={q['face']+str(q['bay'])+(q['host'] if q['face']!='radial' else ''):q for q in sections+radial}
  nearest={f:self.closest(name,f) for f in 'CHA'}
  closest=min(nearest.values(),key=lambda row:row['distance'])
  mode,seq,note=(assign or {}).get(name,('unscreened',None,''))
  picks=[v.replace('radial0','radial') for v in seq.split(',')] if seq else []
  selected=[]
  for key in picks:
   if key not in options:raise ValueError(f'{name} no longer has {key}. Refit instead of reusing old decisions.')
   selected.append(options[key])
  if mode in ('hill','curtain','arena') and any(v['roads']+v['obstacles']+v['doors']+v['otherWindows']+v['stall']+v['otherLinks'] for v in selected):raise ValueError(f'{name} newly obstructed')
  base=self.trade.get(name)
  return dict(name=name,use=self.uses.get(name,{}).get('use',''),frontBearingCW=rnd(normal(a)),frontTangentCCW=rnd(heading(a)),frontWidth=rnd(3.2*w),depth=rnd(3.2*d),storeys=home['levels'],frontDoor=home['doors'],rearCorners=[faces['rear'][0],faces['rear'][-1]],nearest=nearest,closest=closest,faces=faces,options=options,roofOnly=base and base['key'],radial=[v['bay'] for v in radial],mode=mode,selected=picks,note=note)
def render_digest(S,R,out):
 def corners(r):
  values=[]
  for c in r['rearCorners']:
   d=c['hits']
   item=min(d.values(),key=lambda q:q['run']) if d else None
   values.extend([item['id'],item['run'],item['angle']] if item else ['miss','',''])
  return values
 with (out/'households.csv').open('w') as f:
  csvout=csv.writer(f);csvout.writerow(['host','use','mode','selected','frontCWfromNorth','frontAxisCCWfromEast','frontWidth','bodyDepth','rearLeft','runL','skewL','rearRight','runR','skewR','closest','nearDistance','nearSkew','intercepts','largeRoads','rearLeftCrossings','rearRightCrossings','existing','reason'])
  for name,r in R.items():
   q=r['closest'];csvout.writerow([name,r['use'],r['mode'],' '.join(r['selected']),r['frontBearingCW'],r['frontTangentCCW'],r['frontWidth'],r['depth'],*corners(r),q['id'],q['distance'],q['delta'],' | '.join(q['crosses']),' | '.join(k for k in q['crosses'] if k in S.roads),*[' | '.join(min(z['hits'].values(),key=lambda hit:hit['run'])['crosses']) if z['hits'] else '' for z in r['rearCorners']],r['roofOnly'] or ' '.join('A'+str(i) for i in r['radial']),r['note']])
 actions={}
 with (out/'sections.csv').open('w') as f:
  v=csv.writer(f);v.writerow(('host','option','mode','start','end','runL','runR','skewL','skewR','bearing','blockers','roads','reservedDoors','otherGlass','lowerGlazing','upperGlazing','fittings','targets','zone','renderPaths','collisionPaths'))
  for n,r in R.items():
   a=r['frontBearingCW']
   for k,c in r['options'].items():
    chosen=k in r['selected'];m=r['mode'] if chosen else ''
    panes=lambda i:' '.join(str(q[1])for q in c['reworkPanes'] if q[2]==i)
    v.writerow([n,k,m,*c['corner'],*c['run'],*c['diff'],a,*[' | '.join(row) for row in [c['obstacles']+c['otherLinks']+c['stall'],c['roads'],c['doors'],c['otherWindows']]],panes(0),panes(1),' | '.join(c['fixtures']),' | '.join(c['targets']),' | '.join(c['ground']),c['paths'].get('render'),c['paths'].get('collision')])
   if r['mode'] not in ('curtain','hill','arena'):continue
   h=S.homes[n];a=h['yaw'];x,y,z=h['centre'];w,d=h['bays']
   aim=np.array([x,y])-unit(a+pi/2)*1.6*d
   cuts=[]
   for k in r['selected']:
    c=r['options'][k];a0,b0=c['diff']
    # Ground section may need a deeper inset in the terrace plinth, or arena base.
    def route(info,kind):
     adj={'H':-.281,'A':-.024,'C':0}[kind]
     return [rnd(v+adj/cos(t*pi/180)) for v,t in zip(info['run'],info['diff'])]
    cuts.append(dict(bay=c['bay'],seat=c['corner'],skew=c['diff'],upperRun=c['run'],groundRun=route(c,c['host']),frontToUpper=[rnd(3.2*d+t) for t in c['run']],xy=c['footprint'],seatXY=c['seatXY'],panes=c['reworkPanes'],routes=c['via'],targets=c['targets'],fixtures=c['fixtures']))
   actions[n]=dict(use=r['use'],type=r['mode'],frame=[*aim.round(6).tolist(),z,round(a,8)],frontBearing=r['frontBearingCW'],bays=[w,d],levels=r['storeys'],replacesRoof=r['roofOnly'],radialPieces=r['radial'],cuts=cuts,direction=r['note'])
 save(out/'assignments.json',actions)
 return actions
def main():
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument('site',type=Path)
 ap.add_argument('--decisions',type=Path);ap.add_argument('--wallhomes',type=Path)
 ap.add_argument('--out',type=Path,default=Path('audit'));args=ap.parse_args()
 out=args.out
 if out.resolve().is_relative_to(args.site.resolve()):raise ValueError('Use an output directory outside the input site')
 out.mkdir(exist_ok=True,parents=True)
 s=Site(args.site,args.wallhomes)
 assignments=read(args.decisions) if args.decisions else None
 R={n:s.summary(n,assignments) for n in s.subjects}
 save(out/'opportunities.json',R)
 A=render_digest(s,R,out)
 from host_plan import draw
 draw(s,R,out)
 print(len(R),'household and trade plots,',sum(len(v['options'])for v in R.values()),'sections,',len(A),'preferred, no acceptance')
if __name__=='__main__':main()
