"""Plan-level reconciliation: anchor residuals, ridge bands, compass skylines, frontage beside a way
and the approaches to a remote site. Metres, X east, Y north, Z above water. Pure functions take plain
rows so an unseen arrangement can be measured without a survey. Run from a prepared site for the report."""
from math import atan2,cos,sin,hypot,pi
import json,sys
import numpy as np

def loc(plan,p):
 # north-up map, pixels grow south. Non-square pixels keep their own scale on each axis.
 (w,h),(mx,my),(ox,oy)=plan['pixels'],plan['metres'],plan['origin']
 return ((p[0]-ox)*mx/w,(oy-p[1])*my/h)

def solved(plan,built):
 """The curtain ring with each gate vertex at its built gate. The map vertex stays in the plan."""
 ring=[list(p) for p in plan['wall']]
 for i,name in plan['gates'].items():
  if name in built:ring[int(i)]=[float(v) for v in built[name][:2]]
 return ring

def residuals(expected,built):
 """[(name,(x,y) expected,(x,y) built)] -> rows with the planar miss in metres."""
 rows=[]
 for name,e in expected.items():
  if name not in built:rows.append(dict(name=name,expected=[round(v,2) for v in e],missing=True));continue
  b=built[name];rows.append(dict(name=name,expected=[round(v,2) for v in e],built=[round(v,2) for v in b[:2]],miss=round(hypot(b[0]-e[0],b[1]-e[1]),2)))
 return rows

def trace(line,points,step=1.):
 """Distance from samples along a polyline to the nearest built point. Reports mean, 95th and max."""
 line=np.asarray(line,float)[:,:2];points=np.asarray(points,float)[:,:2];out=[]
 for a,b in zip(line,line[1:]):
  n=max(2,int(np.ceil(np.hypot(*(b-a))/step))+1)
  for t in np.linspace(0,1,n):out.append(np.hypot(*(points-(a+(b-a)*t)).T).min())
 out=np.array(out);return dict(samples=len(out),mean=round(float(out.mean()),2),p95=round(float(np.percentile(out,95)),2),max=round(float(out.max()),2))

def bands(roofs,centre=(0.,0.),tolerance=.3):
 """roofs: [(name,x,y,base,ridge)]. A band is a set of ridges within the tolerance of each other.
 The run is the longest sequence of equal neighbours in bearing order about the centre."""
 if not roofs:raise ValueError('no roofs')
 rows=sorted(roofs,key=lambda r:atan2(r[2]-centre[1],r[1]-centre[0]))
 top=np.array([r[4] for r in rows],float);rise=top-np.array([r[3] for r in rows],float)
 groups=[]
 for v in sorted(top):
  if groups and v-groups[-1][0]<=tolerance:groups[-1].append(v)
  else:groups.append([v])
 big=max(groups,key=len)
 run=best=1;n=len(top)
 for i in range(1,2*n):
  run=run+1 if abs(top[i%n]-top[(i-1)%n])<=tolerance else 1
  best=max(best,min(run,n))
 xy=np.array([r[1:3] for r in rows],float);same=0
 for i in range(n):
  d=np.hypot(*(xy-xy[i]).T);d[i]=1e9
  same+=n>1 and abs(top[int(d.argmin())]-top[i])<=tolerance
 return dict(count=n,bands=len(groups),modal=round(float(np.mean(big)),2),modalShare=round(len(big)/n,3),
  low=round(float(top.min()),2),high=round(float(top.max()),2),deviation=round(float(top.std()),2),
  riseDeviation=round(float(rise.std()),2),longestRun=best,neighbourSame=round(float(same)/n,3),
  histogram={str(round(float(np.mean(g)),1)):len(g) for g in groups})

def skyline(boxes,bearing,step=1.,flat=.5,prominence=2.):
 """Orthographic silhouette seen along a compass bearing (degrees the viewer looks toward, 0 north).
 boxes: [(lo_x,lo_y,hi_x,hi_y,top)]. Returns the profile and how level it is."""
 b=np.asarray(boxes,float);a=bearing*pi/180
 right=np.array([cos(a),-sin(a)])  # screen right for a viewer looking along the bearing
 corners=np.stack([b[:,[0,1]]@right,b[:,[0,3]]@right,b[:,[2,1]]@right,b[:,[2,3]]@right],1)
 corners=np.round(corners,6);lo,hi=corners.min(1),corners.max(1);u0=np.floor(lo.min());n=int(np.ceil((hi.max()-u0)/step))
 prof=np.full(n,np.nan)
 for l,h,t in zip(lo,hi,b[:,4]):
  i,j=int((l-u0)/step),max(int((l-u0)/step)+1,int(np.ceil((h-u0)/step)))
  prof[i:j]=np.fmax(prof[i:j],t)
 p=prof[~np.isnan(prof)]
 run=best=1
 for i in range(1,len(p)):
  run=run+1 if abs(p[i]-p[i-1])<=flat else 1;best=max(best,run)
 # a peak stands at least the prominence above the lower of its flanking minima
 peaks=0;i=0
 while i<len(p):
  j=i
  while j+1<len(p) and p[j+1]>=p[j]:j+=1
  k=j
  while k+1<len(p) and p[k+1]<=p[k]:k+=1
  if p[j]-max(p[i],p[k])>=prominence or (p[j]-min(p[i],p[k])>=prominence and (i==0 or k==len(p)-1)):peaks+=1
  i=max(k,i+1)
 return dict(width=round(len(p)*step,1),median=round(float(np.median(p)),2),p05=round(float(np.percentile(p,5)),2),
  p95=round(float(np.percentile(p,95)),2),top=round(float(p.max()),2),longestLevel=round(best*step,1),
  levelShare=round(best/len(p),3),nearMedian=round(float((np.abs(p-np.median(p))<=1).mean()),3),peaks=peaks,profile=[None if np.isnan(v) else round(float(v),2) for v in prof],start=float(u0))

def frontage(boxes,line,near=2.,far=10.,step=.5):
 """Share of the strip between two offsets on each side of a way that built boxes cover.
 Left and right follow the direction of travel. boxes: [(lo_x,lo_y,hi_x,hi_y,...)]."""
 b=np.asarray(boxes,float);line=np.asarray(line,float)[:,:2];hit={'left':[0,0],'right':[0,0]}
 for p,q in zip(line,line[1:]):
  d=q-p;L=np.hypot(*d)
  if L<1e-6:continue
  t=d/L;nrm=np.array([-t[1],t[0]])
  for s in np.arange(step/2,L,step):
   for side,sgn in (('left',1),('right',-1)):
    for o in np.arange(near+step/2,far,step):
     x,y=p+t*s+nrm*sgn*o
     hit[side][0]+=bool(((b[:,0]<=x)&(x<=b[:,2])&(b[:,1]<=y)&(y<=b[:,3])).any());hit[side][1]+=1
 return {k:round(a/max(n,1),3) for k,(a,n) in hit.items()}|dict(samples=sum(n for _,n in hit.values()))

def approaches(routes,centre,radius):
 """routes: {name:[(x,y,...)]}. Names of ways that cross the circle, joined where they share an end
 inside it, and the separate crossings on the rim. One approach means one group and one crossing."""
 c=np.asarray(centre,float);cross={};ends={}
 for name,line in routes.items():
  p=np.asarray(line,float)[:,:2];r=np.hypot(*(p-c).T)
  hits=[]
  for a,b in zip(p,p[1:]):
   # both roots: a chord with both ends outside still enters and leaves
   d=b-a;A=d@d;B=2*d@(a-c);C=(a-c)@(a-c)-radius**2;q=B*B-4*A*C
   if A>1e-12 and q>0:hits+=[a+d*t for t in ((-B-q**.5)/(2*A),(-B+q**.5)/(2*A)) if 0<=t<=1]
  if hits:cross[name]=hits
  ends[name]=[q for q,rr in zip(p[[0,-1]],r[[0,-1]]) if rr<=radius]
 inside=[n for n in routes if ends[n] or n in cross]
 groups=[]
 for n in inside:
  near=[g for g in groups if any(np.hypot(*(np.asarray(e)-f))<.5 for m in g for e in ends[n] for f in ends[m])]
  for g in near:groups.remove(g)
  groups.append(sum(near,[])+[n])
 rim=[[round(float(v),2) for v in h] for hs in cross.values() for h in hs]
 return dict(radius=radius,crossings=rim,entering=sorted(cross),groups=[sorted(g) for g in groups],single=len(rim)==1)

def shore(land,height,x0,y1,level=0.,scale=2):
 """Agreement of the painted land polygons with the built height field at the water level."""
 from PIL import Image,ImageDraw
 from scipy.ndimage import distance_transform_edt
 n=height.shape[0];im=Image.new('L',(height.shape[1],n));d=ImageDraw.Draw(im)
 for poly in land:d.polygon([((x-x0)*scale,(y1-y)*scale) for x,y in poly],fill=1)
 m=np.asarray(im).astype(bool);dry=height>level
 edge=dry^np.roll(dry,1,0)|dry^np.roll(dry,1,1);edge[0]=edge[:,0]=False
 dist=np.abs(distance_transform_edt(m)-distance_transform_edt(~m))/scale
 e=dist[edge]
 return dict(agree=round(float((m==dry).mean()),4),paintedLand=round(float(m.mean()),4),builtLand=round(float(dry.mean()),4),
  dryOnPaintedWater=round(float((dry&~m).sum()/scale**2),1),wetOnPaintedLand=round(float((~dry&m).sum()/scale**2),1),
  shoreMean=round(float(e.mean()),2),shoreP95=round(float(np.percentile(e,95)),2),shoreMax=round(float(e.max()),2))

def strip(profiles,path,scale=3,high=42.):
 """Draw the four silhouettes on one sheet. One pixel column is 1/scale metres."""
 from PIL import Image,ImageDraw
 w=max(len(p['profile']) for p in profiles.values())*scale+90;rowh=int(high*scale)+26
 im=Image.new('RGB',(w,rowh*len(profiles)),(244,241,234));d=ImageDraw.Draw(im)
 for r,(name,p) in enumerate(profiles.items()):
  base=(r+1)*rowh-8
  for z in range(0,int(high),5):
   y=base-z*scale;d.line([(80,y),(w,y)],fill=(214,208,196));d.text((54,y-6),f'{z:>2} m',fill=(120,112,100))
  for i,v in enumerate(p['profile']):
   if v is not None:d.rectangle([80+i*scale,base-max(v,0)*scale,80+(i+1)*scale-1,base],fill=(92,78,66))
  d.line([(80,base-p['median']*scale),(w,base-p['median']*scale)],fill=(190,70,50))
  d.text((6,base-rowh+30),name,fill=(40,36,32));d.text((6,base-rowh+44),f"level {p['longestLevel']} m",fill=(40,36,32))
  d.text((6,base-rowh+58),f"peaks {p['peaks']}",fill=(40,36,32))
 im.save(path,quality=90)

def sheet(roofs,boxes,wall,path,scale=6,span=(-100,-80,95,75)):
 """Plan of ridge height above each building's own ground. Equal colours side by side are a band."""
 from PIL import Image,ImageDraw
 x0,y0,x1,y1=span;im=Image.new('RGB',(int((x1-x0)*scale),int((y1-y0)*scale)),(244,241,234));d=ImageDraw.Draw(im)
 P=lambda x,y:((x-x0)*scale,(y1-y)*scale)
 rise={r['name']:r['ridge']-r['base'] for r in roofs};lo,hi=6.,16.
 def tint(v):
  t=min(1,max(0,(v-lo)/(hi-lo)));return (int(250-200*t),int(225-150*t*t-40*t),int(140-90*t))
 for name,ax,ay,bx,by in boxes:
  if name in rise:d.rectangle([*P(ax,by),*P(bx,ay)],fill=tint(rise[name]))
 d.line([P(*p) for p in wall+wall[:1]],fill=(70,64,58),width=3)
 for r in roofs:
  if x0<r['at'][0]<x1 and y0<r['at'][1]<y1:d.text(P(r['at'][0]-2.5,r['at'][1]+1),f"{r['ridge']-r['base']:.1f}",fill=(20,18,16))
 for i,v in enumerate(np.linspace(lo,hi,6)):
  d.rectangle([12,12+i*20,40,30+i*20],fill=tint(v));d.text((46,15+i*20),f'{v:.0f} m ridge above own ground',fill=(40,36,32))
 im.save(path,quality=90)

SPEC=dict(anchors=[],town=dict(centre=[0.,0.],radius=90.,exclude=[]),hill=8.,ground=2.6,curtain='Curtain',
 silhouette=dict(bounds=[-95,90,-75,70],maxWidth=60.,exclude=['Landscape','Street surfaces','District pavement']),
 approaches=[],sheet=dict(span=[-100,-80,95,75]))
def spec(path='plans/macro.json'):
 """The site's report settings over the defaults. Every block is optional; a missing file uses the defaults."""
 from pathlib import Path
 out=json.loads(json.dumps(SPEC))
 if Path(path).is_file():out.update(json.loads(Path(path).read_text()))
 return out

def where(db,ref,host):
 """A built position from the site file: [x,y], {"host": label} or {"placements": label} (the mean placement centre)."""
 if isinstance(ref,list):return tuple(ref)
 if 'host' in ref:return host[ref['host']][:2]
 return [r for r in db.execute("select avg((lo_x+hi_x)/2),avg((lo_y+hi_y)/2) from placement p join host h on h.id=p.host where h.label=?",(ref['placements'],))][0]

def main(out='Review/macro.json',settings='plans/macro.json'):
 import gzip,sqlite3
 plan=json.load(open('survey/plan.json'));db=sqlite3.connect(':memory:');s=spec(settings)
 db.deserialize(gzip.decompress(open('survey/index/city.sqlite.gz','rb').read()))
 host={l:(x,y,z,k) for l,x,y,z,k in db.execute('select label,x,y,z,kind from host')}
 # 1. pins, gates, roads and shore against the map
 pins={k:loc(plan,v) for k,v in plan['pins'].items()}
 expected={};built={}
 for a in s['anchors']:
  # A shifted pin is the design pin moved by the agreed offset, as Giovesse's (+21, +45.38).
  p=pins[a['pin']];d=a.get('shift')
  expected[a['name']]=(p[0]+d[0],p[1]+d[1]) if d else p
  built[a['name']]=where(db,a['built'],host)
 for i,name in plan['gates'].items():
  expected[name+' gate']=plan['wall'][int(i)];built[name+' gate']=host[name][:2]
 report=dict(build=db.execute("select v from meta where k='build'").fetchone()[0],anchors=residuals(expected,built))
 routes={}
 for r,ax,ay,bx,by in db.execute('select route,ax,ay,bx,by from segment order by route,step'):
  routes.setdefault(r,[]).append((ax,ay));routes[r].append((bx,by))
 pts=np.array([p for l in routes.values() for a,b in zip(l[::2],l[1::2]) for p in np.linspace(a,b,max(2,int(hypot(b[0]-a[0],b[1]-a[1])*2)))])
 report['traces']={k:trace([loc(plan,p) for p in v],pts) for k,v in plan.get('external',{}).items()}
 report['traces'].update({k:trace(v,pts) for k,v in plan.get('roads',{}).items()})
 height=np.load('survey/height.npy');x0,y1=loc(plan,[0,0])
 report['shore']=shore([[loc(plan,p) for p in poly] for poly in plan['land']],height,x0,y1) if plan.get('land') else {}
 # 2. ridges
 skip="p.piece not like 'Chimney%' and p.piece not like 'Creeper%' and p.piece not like '%Banner%' and p.piece not like '%Flag%'"
 roofs=[r for r in db.execute(f"select h.label,h.x,h.y,h.z,max(p.hi_z),h.kind,h.levels from placement p join host h on h.id=p.host where h.kind in('building','wing') and {skip} group by h.id")]
 town=s['town'];(tx,ty),reach,away=town['centre'],town['radius'],tuple(town['exclude'])
 inside=lambda r:hypot(r[1]-tx,r[2]-ty)<reach and not (away and r[0].startswith(away))
 hill=lambda r:r[3]>s['hill']
 report['ridges']=dict(lowerTown=bands([r[:5] for r in roofs if inside(r) and not hill(r)]),hill=bands([r[:5] for r in roofs if inside(r) and hill(r)]),
  all=[dict(name=r[0],kind=r[5],levels=r[6],at=[round(r[1],1),round(r[2],1)],base=round(r[3],2),ridge=round(r[4],2)) for r in sorted(roofs)])
 # the curtain against the roofs behind it: a ridge below the parapet never reaches a ground-level skyline
 gates=tuple(plan['gates'].values())+(s['curtain'],)
 rim=[r for r in db.execute(f"select p.piece,count(*),max(hi_z) from placement p join host h on h.id=p.host where h.label in({','.join('?'*len(gates))}) and {skip} and p.piece not like 'Ivy%' and p.piece not like 'Standard%' group by p.piece",gates)]
 wall=lambda k:k==s['curtain'] or k.startswith(s['curtain']+'Trim') # a trimmed panel is the same wall
 parapet=max(z for k,n,z in rim if wall(k));low=[r[4] for r in roofs if inside(r) and not hill(r)]
 report['curtain']=dict(parapet=round(parapet,2),ground=s['ground'],above={k:dict(count=n,top=round(z,2)) for k,n,z in rim if z>parapet and not wall(k)},
  ridgesBelowParapet=sum(z<=parapet for z in low),lowerTownRidges=len(low))
 # 3. silhouettes of the walled town from the four compass sides
 sil=s['silhouette'];(bx0,bx1,by0,by1),wide,bare=sil['bounds'],sil['maxWidth'],tuple(sil['exclude'])
 within="hi_x>? and lo_x<? and hi_y>? and lo_y<?";window=(bx0,bx1,by0,by1)
 boxes=[r for r in db.execute(f"select lo_x,lo_y,hi_x,hi_y,hi_z from placement p join host h on h.id=p.host where h.kind in('building','wing','assembly') and h.label not in({','.join('?'*len(bare))}) and {skip} and {within} and hi_x-lo_x<?",(*bare,*window,wide))]
 homes=[r for r in db.execute(f"select lo_x,lo_y,hi_x,hi_y,hi_z from placement p join host h on h.id=p.host where h.kind in('building','wing') and {skip} and {within}",window)]
 # an orthographic silhouette is the same from opposite sides, so two axes cover the four compass views
 views={'North and south views (west to east)':0,'East and west views (north to south)':270}
 report['skyline']={k:skyline(boxes,a) for k,a in views.items()}
 report['roofline']={k:skyline(homes,a) for k,a in views.items()}
 strip(report['skyline'],'Review/macro-skyline.jpg');strip(report['roofline'],'Review/macro-roofline.jpg')
 for k in ('skyline','roofline'):
  for v in report[k].values():del v['profile']
 # 4. buildings beside each way, 2 to 10 m from the centre line
 foot=[r for r in db.execute(f"select lo_x,lo_y,hi_x,hi_y from placement p join host h on h.id=p.host where h.kind in('building','wing') and {skip}")]
 report['frontage']={k:frontage(foot,v) for k,v in routes.items() if k.startswith('road/')}
 # the ring runs counter-clockwise, so the town is on the left of each curtain length
 wall=solved(plan,host);ring=wall+wall[:1]
 report['wallEdge']=[dict(index=i,start=a,end=b,length=round(hypot(b[0]-a[0],b[1]-a[1]),1),built=frontage(foot,[a,b],1.5,9.5)['left']) for i,(a,b) in enumerate(zip(ring,ring[1:]))]
 # 5. the ways into each remote site
 roads={k:v for k,v in routes.items() if k.startswith('road/')}
 for a in s['approaches']:report[a['key']]=approaches(roads,where(db,a['site'],host),a['radius'])
 sheet(report['ridges']['all'],[r for r in db.execute(f"select h.label,lo_x,lo_y,hi_x,hi_y from placement p join host h on h.id=p.host where h.kind in('building','wing') and {skip}")],wall,'Review/macro-ridges.jpg',span=tuple(s['sheet']['span']))
 open(out,'w').write(json.dumps(report,indent=1))
 return report

if __name__=='__main__':
 r=main(*sys.argv[1:2])
 for row in r['anchors']:print(row)
 for k in ('traces','shore','curtain','skyline','roofline','frontage','wallEdge',*(a['key'] for a in spec()['approaches'])):print(k,json.dumps(r[k]))
 print({k:v for k,v in r['ridges'].items() if k!='all'})
