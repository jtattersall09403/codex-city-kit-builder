"""Lay an outbound road, its spans and retained edges from one surveyed centreline.
Metres east, north and up. Stations carry the finished carriageway level.
Levels, spans, pier feet and walls come from the ground under the route.
Sample the receiving ground again whenever it changes and lay the route again.
"""
from fabric import *
import shapely as sh
import lanes
from hashlib import sha256
SHOULDER=1.38
# Stock facts. Local Y is traffic. Foot is the pier base below the deck datum.
# Post is the terminal post offset. Walk is the widest centre offset that clears the parapet caps.
STOCK={'arch':dict(piece='Viaduct',pitch=6.4,widest=5.3,clear=2.5,foot=7.312,pier=(6.33,1.344),post=3.1,walk=2.05),
       'deck':dict(piece='Causeway',pitch=4.,widest=5.8,clear=1.2,foot=.936,pier=(6.5,1.),post=3.256,walk=2.45)}
SEAT=.573
LANDING=2.8
variants={}
laid={}
def _fail(*a):raise ValueError(' '.join(map(str,a)))
def _line(line,dim=3):
 p=np.asarray(line,float)
 if p.ndim!=2 or p.shape[1]!=dim or len(p)<2 or not np.isfinite(p).all():_fail('route needs',dim,'finite coordinates per station')
 if np.linalg.norm(np.diff(p[:,:2],axis=0),axis=1).min()<.5:_fail('route stations closer than 0.5 m')
 return p
def chain(p):return np.r_[0,np.cumsum(np.linalg.norm(np.diff(p[:,:2],axis=0),axis=1))]
def along(p,s):
 """Points and left normals at chainages s on a polyline with any number of columns."""
 c=chain(p);s=np.clip(np.atleast_1d(np.asarray(s,float)),0,c[-1])
 i=np.clip(np.searchsorted(c,s,'right')-1,0,len(p)-2)
 t=((s-c[i])/(c[i+1]-c[i]))[:,None]
 u=(p[i+1,:2]-p[i,:2])/(c[i+1]-c[i])[:,None]
 return p[i]+t*(p[i+1]-p[i]),np.column_stack((-u[:,1],u[:,0]))
def ground_from(ground,line):
 """Accept a sampler, one level or [[chainage, level], ...] measured along the route."""
 if callable(ground):return ground
 p=_line(np.asarray(line,float)[:,:2],2)
 if isinstance(ground,(int,float)) and math.isfinite(ground):return lambda x,y:np.full(np.shape(x),float(ground))
 g=np.asarray(ground,float)
 if g.ndim!=2 or g.shape[1]!=2 or len(g)<2 or not np.isfinite(g).all() or (np.diff(g[:,0])<=0).any():_fail('ground is a level or rising [chainage, level] pairs')
 path=sh.LineString(p)
 return lambda x,y:np.interp(sh.line_locate_point(path,sh.points(x,y)),g[:,0],g[:,1])
def _span(length,kind):
 pitch=STOCK[kind]['pitch'];n=max(1,round(length/pitch))
 if length/(n*pitch)>1.1:n+=1
 return n,max(length,.9*n*pitch)
def settle(line,width,ground,*,start=None,end=None,water=0.,lift=.15,dry=1.2,limit=.08,step=8.,freeboard=.3,spans='auto',seat=1.2,bend=2.5,fill=(),pond=16.):
 """Give a plan trace its levels and crossings from the ground it meets.

 Returns the stations with levels and the crossings. Each crossing is a
 straight level chord between its two landings with a kind, a span count
 and a longitudinal stretch for the stock span. With spans='auto' every
 wet reach of the centreline is spanned except the chainage pairs in
 fill. A list of spans is the whole schedule and all other wet ground
 becomes fill at least dry metres above the water. No dip shorter than
 pond metres is left to hold water on the carriageway.
 """
 p=_line(np.asarray(line,float)[:,:2],2)
 if not 3<=width<=5.8 or not 0<limit<=.125 or step<2 or lift<0 or dry<.3:_fail('road width, gradient or sampling outside the stock range')
 c=chain(p);total=c[-1]
 fine=np.linspace(0,total,max(3,int(total/.5)+1))
 q,n=along(p,fine);half=width/2
 g=np.array([ground(*(q+n*o).T) for o in (0,-half,half)])
 if not np.isfinite(g).all():_fail('ground sample is not finite')
 found=[]
 if spans=='auto':
  wet=g[0]<water+freeboard
  # Declared made ground carries the road over shallows on retained fill.
  for a,b in fill:wet&=(fine<a)|(fine>b)
  edges=np.flatnonzero(np.diff(np.r_[0,wet.astype(int),0]))
  for i,j in zip(edges[::2],edges[1::2]):
   a,b=fine[i]-seat,fine[j-1]+seat
   if found and a-found[-1][1]<2*seat+3.3:found[-1][1]=b
   else:found.append([a,b,None])
 else:
  if not isinstance(spans,(list,tuple)):_fail('spans are auto or a list')
  for row in spans:
   if not isinstance(row,dict) or row.get('kind','arch') not in STOCK:_fail('span needs from, to and kind arch or deck')
   found.append([float(row['from']),float(row['to']),row.get('kind','arch')])
 crossings=[]
 for a,b,kind in sorted(found):
  if a<0 or b>total or b-a<1:_fail('a crossing needs a dry landing on the route at both ends, chainage',round(a,1),round(b,1))
  if kind is None:
   # A slab on short piers suits a shallow creek. Deeper or longer water takes arches.
   inside=(fine>=a)&(fine<=b);bank=(fine>=a-4)&(fine<=b+4)&~inside
   rise=g[0][bank].max()+lift-g[0][inside].min() if bank.any() else 9
   kind='deck' if b-a<=16 and rise<=4.6 else 'arch'
  count,length=_span(b-a,kind)
  grow=(length-(b-a))/2;a-=grow;b+=grow
  if a<0 or b>total:_fail('a crossing needs a dry landing on the route at both ends, chainage',round(a,1),round(b,1))
  if crossings and a<crossings[-1]['to']+3.3:_fail('crossings overlap at chainage',round(a,1))
  if width>STOCK[kind]['widest']:_fail(kind,'span carries at most',STOCK[kind]['widest'],'m')
  crossings.append({'from':a,'to':b,'kind':kind,'count':count,'stretch':float((b-a)/(count*STOCK[kind]['pitch']))})
 # Straighten each crossing on its chord. Reject a bend the stock cannot span.
 keep=[(s,xy,None) for s,xy in zip(c,p)]
 for j,k in enumerate(crossings):
  (a,b),_=along(p,[k['from'],k['to']])
  chord=sh.LineString([a,b])
  for s,xy,_ in keep:
   if k['from']<s<k['to'] and chord.distance(sh.Point(xy))>bend:_fail('crossing spans a bend at chainage',round(s,1))
  # Hold the deck level over both seats before any grade resumes.
  if k['from']<LANDING+.5 or k['to']>total-LANDING-.5:_fail('a crossing needs a dry landing on the route at both ends, chainage',round(k['from'],1),round(k['to'],1))
  (l,r),_=along(p,[k['from']-LANDING,k['to']+LANDING])
  keep=[r_ for r_ in keep if not k['from']-LANDING-.5<r_[0]<k['to']+LANDING+.5]+[(k['from']-LANDING,l,(j,'low')),(k['from'],a,(j,'from')),(k['to'],b,(j,'to')),(k['to']+LANDING,r,(j,'high'))]
 keep.sort(key=lambda r:r[0])
 firm=g.min(axis=0)>=water+freeboard
 for k in crossings:firm&=(fine<k['from'])|(fine>k['to'])
 level=g.mean(axis=0)
 def mean(si,reach=10.):
  m=firm&(np.abs(fine-si)<=reach)
  return level[m].mean() if m.any() else water+dry
 bank=[max(max(mean(k['from']-3,3.),mean(k['to']+3,3.))+lift,water+STOCK[k['kind']]['clear']) for k in crossings]
 old=np.array([mean(si) for si in fine])
 p=np.array([xy for _,xy,_ in keep]);c2=chain(p);total=c2[-1]
 for i,(_,_,mark) in enumerate(keep):
  if mark:crossings[mark[0]][mark[1]]=float(c2[i])
 # Even stations between the kept ones, then levels on the smoothed dry ground.
 s=[]
 for a,b in zip(c2,c2[1:]):s.extend(np.linspace(a,b,max(1,math.ceil((b-a)/step)),endpoint=False))
 s=np.array([*s,total])
 # A fixed end stays level over its landing, so the landing needs its own station.
 hold=[at for fixed,at in ((start,LANDING),(end,total-LANDING)) if fixed is not None and np.abs(s-at).min()>.5]
 s=np.sort(np.r_[s,hold])
 q,n=along(p,s)
 was=np.interp(s,c2,[r[0] for r in keep])
 target=np.maximum(np.interp(was,fine,old)+lift,water+dry)
 inside=[(s>=k['low']-1e-6)&(s<=k['high']+1e-6) for k in crossings]
 for m,h in zip(inside,bank):target[m]=h
 z=target.copy()
 for _ in range(4):
  z=np.max(z[None,:]-limit*np.abs(s[:,None]-s[None,:]),axis=1)
  # A short dip between higher stations would pond on the carriageway. Fill it to the lower rim.
  near=np.abs(s[:,None]-s[None,:])<=max(pond,step)
  for i in range(1,len(s)-1 if pond>0 else 1):z[i]=max(z[i],min(z[:i][near[i,:i]].max(),z[i+1:][near[i,i+1:]].max()))
  for fixed,at in ((start,0.),(end,total)):
   if fixed is not None:
    reach=np.maximum(0,np.abs(s-at)-LANDING)*limit
    z=np.clip(z,fixed-reach,fixed+reach)
  for m in inside:z[m]=z[m].max()
 c=c2
 for fixed,i in ((start,0),(end,-1)):
  if fixed is not None and abs(z[i]-fixed)>1e-6:_fail('fixed end level cannot be met')
 for k,m in zip(crossings,inside):
  if z[m].min()<water+STOCK[k['kind']]['clear']-1e-6:_fail('deck too low over water at chainage',round(k['from'],1))
 if (np.abs(np.diff(z))>limit*np.diff(s)+1e-6).any():_fail('gradient limit cannot be met')
 # Drop stations that carry neither a bend, a landing nor a change of grade.
 corner={round(float(v),4) for v in [*c,*hold]}
 while True:
  drop=[i for i in range(1,len(s)-1) if round(float(s[i]),4) not in corner
        and abs(z[i]-np.interp(s[i],[s[i-1],s[i+1]],[z[i-1],z[i+1]]))<.012]
  if not drop:break
  mask=np.ones(len(s),bool);mask[drop[::2]]=False
  s,z,q=s[mask],z[mask],q[mask]
 stations=np.column_stack((q,z)).round(4)
 for k in crossings:
  i,j=[int(np.argmin(abs(s-k[key]))) for key in ('from','to')]
  k.update(a=stations[i].tolist(),b=stations[j].tolist());del k['low'],k['high']
 return stations.tolist(),crossings
def crossing(a,b,kind='arch',posts=(True,True)):
 """A declared span between two surveyed landings. Omit the terminal posts where another route turns across a seat."""
 a,b=np.asarray(a,float),np.asarray(b,float)
 if kind not in STOCK or a.shape!=(3,) or b.shape!=(3,) or not np.isfinite([*a,*b]).all():_fail('crossing needs two landings and kind arch or deck')
 length=math.dist(a[:2],b[:2])
 if abs(a[2]-b[2])>.001:_fail('span landings must be level')
 pitch=STOCK[kind]['pitch'];count=max(1,round(length/pitch));stretch=length/(count*pitch)
 if not .9-1e-9<=stretch<=1.1+1e-9:_fail('span length',round(length,2),'m does not divide into',kind,'stock')
 return dict(a=a.tolist(),b=b.tolist(),kind=kind,count=count,stretch=stretch,posts=[bool(posts[0]),bool(posts[1])])
def footprint(k,half):
 return sh.LineString([k['a'][:2],k['b'][:2]]).buffer(half,cap_style='flat')
def cut(crossings,width):
 """Remove carriageway and both shoulders over every span."""
 return sh.union_all([footprint(k,width/2+SHOULDER+.25) for k in crossings]) if crossings else sh.Polygon()
def channel(x,y,crossings,*,reach=8.,inset=1.4):
 """Grid cells that must stay open water or bed beneath the spans."""
 m=np.zeros(np.shape(x),bool)
 for k in crossings:
  a,b=np.array(k['a'][:2]),np.array(k['b'][:2]);L=math.dist(a,b);u=(b-a)/L
  t=(x-a[0])*u[0]+(y-a[1])*u[1];d=(x-a[0])*-u[1]+(y-a[1])*u[0]
  m|=(t>inset)&(t<L-inset)&(np.abs(d)<reach)
 return m
def key(w,d,h):return f'RoadPier_{w}_{d}_{h}'
POST='RoadPost_14';WING=2.5
def fitted(name):
 """A footed masonry pier in decimetres. The pivot is the centre of its bearing."""
 if name==POST:
  # A terminal post closes each parapet at the seat and marks the crossing from a distance.
  def post(f):
   f.box('patina',0,0,.5,.62,.62,1.8,.014,True)
   f.box('freestone',0,0,1.46,.74,.74,.12,.012)
   f.box('patina',0,0,1.59,.5,.5,.14,.03)
  return post
 if name.startswith('RoadWing_'):
  # A wing wall carries one shoulder from the seat down to the bank and returns the wall cope
  # along its outer edge on local +X. The pivot is the middle of the bearing under the shoulder.
  # A third field of 0 leaves the top flush where another route crosses the seat.
  try:w,h,*flush=map(int,name.split('_')[1:])
  except ValueError:_fail('road wing key')
  if name!='_'.join(map(str,('RoadWing',w,h,*flush))) or flush not in ([],[0]) or not (6<=w<=40 and 6<=h<=140):_fail('road wing key')
  def wing(f):
   # The shoulder is a floor to whoever steps off the road onto it.
   f.hit(0,0,-h*.05,w*.1,WING,h*.1)
   f.box('splash',0,0,-h*.05,w*.1,WING,h*.1,.02,True)
   f.box('patina',0,0,-.47,w*.1+.1,WING+.1,.16,.012)
   if flush:return
   f.box('splash',w*.05-.285,0,.072,.57,WING,.144,.01,True)
   f.box('patina',w*.05-.27,0,.219,.6,WING+.04,.15,.012)
   f.hit(w*.05-.27,0,.147,.6,WING+.04,.294)
  return wing
 try:w,d,h=map(int,name.split('_')[1:])
 except ValueError:_fail('road pier key')
 if key(w,d,h)!=name or not (30<=w<=80 and 8<=d<=30 and 3<=h<=140):_fail('road pier key')
 def build(f):
  f.box('splash',0,0,-h*.05,w*.1,d*.1,h*.1,.02,True)
  f.box('patina',0,0,-.09,w*.1+.16,d*.1+.16,.18,.012)
 return build
def spans(put,name,crossings,ground=None,*,embed=.6,lib=None,width=None):
 """Place stock spans, both seats and each pier on its sampled bed. Returns the pier survey.

 A road width adds a wing wall under each shoulder beside the seat, down to the sampled bank.
 """
 report=[]
 for j,k in enumerate(crossings):
  spec=STOCK[k['kind']];a,b=np.array(k['a']),np.array(k['b'])
  yaw=atan2(b[1]-a[1],b[0]-a[0])-pi/2;u=unit((b-a)*[1,1,0]);n=k['count']
  label=name if len(crossings)==1 else f'{name} {j+1}'
  # Lap each span 5 mm into its neighbours. Butted collision opens a hairline under a swept column.
  for i in range(n):
   x,y,z=a+(i+.5)/n*(b-a)
   put(spec['piece'],x,y,z+(.001 if k['kind']=='arch' else 0),yaw,label,1,k['stretch']+.01/spec['pitch'],1)
  left=np.array([-u[1],u[0],0])
  for p,s,posted in ((a,-1,k.get('posts',(1,1))[0]),(b,1,k.get('posts',(1,1))[1])):
   put('Abutment',*(p+s*SEAT*u),yaw,'Bridge seats',1,1,1)
   for o in (-1,1)[:2*posted]:put(POST,*(p+s*.34*u+o*spec['post']*left),yaw,'Bridge seats',1,1,1)
  if lib is not None:lib[POST]=fitted(POST)
  if ground is None:continue
  if width is not None:
   w=round((width/2+SHOULDER+.55-2.3)*10)
   for p,s,posted in ((a,-1,k.get('posts',(1,1))[0]),(b,1,k.get('posts',(1,1))[1])):
    for o in (-1,1):
     # A flush wing also reaches back beside the deck, under the corner of the route that turns across the seat.
     c=p+s*(1. if posted else .1)*u+o*(2.3+w*.05)*left
     pts=np.array([c+left*i*w*.05+u*e*s for i in (-1,0,1) for e in (-2.2,-1.25,0,1.25)])
     h=int(np.clip(math.ceil((p[2]-.05-(float(np.min(ground(pts[:,0],pts[:,1])))-embed))*10),6,140))
     wing=f'RoadWing_{w}_{h}'+('' if posted else '_0');put(wing,c[0],c[1],p[2]-.05,yaw+(pi if o>0 else 0),'Bridge seats',1,1,1)
     if lib is not None:lib[wing]=fitted(wing)
  w,d=spec['pier']
  for i in range(n+1):
   if k['kind']=='deck' and i in (0,n):continue
   p=a+i/n*(b-a);top=p[2]-spec['foot']
   pts=np.array([p+left*o*w/2+u*e*d/2 for o in (-1,-.5,0,.5,1) for e in (-1,0,1)])
   bed=float(np.min(ground(pts[:,0],pts[:,1])))
   row=dict(crossing=label,pier=i,bed=round(bed,3),foot=round(top,3))
   if k['kind']=='arch':
    # The stock shaft already reaches its foot. Add a footing only over a deeper bed.
    row['buried']=round(bed-top,3)
    if bed-embed<top:
     h=math.ceil((top+.3-(bed-embed))*10)
     row['footing']=h*.1;row['key']=key(70,19,h)
     put(row['key'],p[0],p[1],top+.3,yaw,'Bridge piers',1,1,1)
   else:
    h=math.ceil((top-(bed-embed))*10)
    row['height']=h*.1;row['key']=key(round(w*10),round(d*10),h)
    put(row['key'],p[0],p[1],top,yaw,'Bridge piers',1,1,1)
   if lib is not None and 'key' in row:lib[row['key']]=fitted(row['key'])
   report.append(row)
 return report
def bed(x,y,z,line,width,*,clear=.1):
 """Hold ground at least clear below every segment of a route out to both shoulders.

 Near a bend the lower segment wins: the inside of a climbing turn otherwise rises through the carriageway.
 """
 p=_line(line);reach=width/2+SHOULDER;cap=np.full(np.shape(z),np.inf)
 for a,b in zip(p,p[1:]):
  d=b-a;t=np.clip(((x-a[0])*d[0]+(y-a[1])*d[1])/(d[:2]@d[:2]),0,1)
  near=np.hypot(x-a[0]-t*d[0],y-a[1]-t*d[1])<reach
  cap=np.where(near,np.minimum(cap,a[2]+t*d[2]-clear),cap)
 return np.minimum(z,cap)
def breaks(line,width):
 """Section lines where the grade changes, across both shoulders."""
 p=_line(line);out=[]
 slope=np.diff(p[:,2])/np.linalg.norm(np.diff(p[:,:2],axis=0),axis=1)
 for i in range(1,len(p)-1):
  if abs(slope[i]-slope[i-1])<.004:continue
  u=unit(p[i,:2]-p[i-1,:2]);v=unit(p[i+1,:2]-p[i,:2])
  if u@v<.94:continue
  n=unit(np.array([-(u+v)[1],(u+v)[0]]));r=width/2+SHOULDER+.4
  out.append([(p[i,:2]-n*r).tolist(),(p[i,:2]+n*r).tolist()])
 return out
def _coping(f,rows,long=1.35,joint=.007):
 """The coping laid as stones of a pace or so, each with its own piece of the sheet and a hair higher or lower than the next."""
 import random
 r=random.Random(repr(np.round(rows[0][0],2).tolist()))
 for a,b in zip(rows,rows[1:]):
  a,b=np.asarray(a,float),np.asarray(b,float);L=np.linalg.norm(b-a,axis=1).min();k=max(1,math.ceil(L/long)) if not f.lod else 1;t=np.linspace(0,1,k+1)
  if k>1:t[1:-1]+=[r.uniform(-.12,.12)/k for _ in range(k-1)]
  g=joint/max(L,.1) if not f.lod else 0.
  for u,v in zip(t,t[1:]):
   up=np.array([[0,0,0],[0,0,0],[0,0,1],[0,0,1]])*(r.uniform(-.004,.006) if not f.lod else 0.);u+=g/2;v-=g/2
   f.loft('patina',[a+(b-a)*u+up,a+(b-a)*v+up],(r.random(),r.random()))
def revet(line,width,ground,crossings=(),*,least=.4,embed=.5,top=.5,batter=.12,piece=2.4,skip=(),close=None):
 """Retaining walls where the shoulder stands above the sampled ground.

 Returns {key: builder} and placements [key, x, y, z]. A wall starts
 at the shoulder edge, steps its footing to the bed and returns one
 station into the bank at both ends. `close` carries each wall on past that
 for as long as the shoulder's lip stands higher than this over the ground.
 """
 p=_line(line);total=chain(p)[-1];walls={};rows=[];survey=[]
 offset=width/2+SHOULDER-.02
 blocked=sh.union_all([footprint(k,width/2+SHOULDER+1) for k in crossings]+list(skip)) if (crossings or len(skip)) else sh.Polygon()
 s_=np.linspace(0,total,max(2,math.ceil(total/piece)+1))
 q_,n_=along(p,s_);centre=sh.LineString(p[:,:2])
 for side in (-1,1):
  # Inside a bend the offsets of close stations run back past each other. A wall that starts low (`close`) shows it, so there those are left out and the wall turns once.
  edge=q_[:,:2]+side*offset*n_;keep=(sh.distance(centre,sh.points(edge))>offset-.03)|(close is None)
  s,q,n,edge=s_[keep],q_[keep],n_[keep],edge[keep]
  outer=np.min([ground(*(edge+side*o*n).T) for o in (top*.5,top+.35,top+1.1)],axis=0)
  crest=q[:,2]+.092+.016*SHOULDER
  open_=~sh.intersects_xy(blocked,*edge.T)
  need=(crest-outer>least)&open_
  grown=need.copy();grown[1:]|=need[:-1];grown[:-1]|=need[1:];grown&=open_
  if close is not None:
   lip=(crest-outer>close)&open_
   for _ in s:grown[1:]|=grown[:-1]&lip[1:];grown[:-1]|=grown[1:]&lip[:-1]
  ends=np.flatnonzero(np.diff(np.r_[0,grown.astype(int),0]))
  for i,j in zip(ends[::2],ends[1::2]):
   if j-i<2 or not need[i:j].any():continue
   for a in range(i,j-1,10):
    b=min(j-1,a+10);idx=np.arange(a,b+1)
    if len(idx)<2:continue
    origin=np.r_[edge[idx].mean(axis=0),0].round(3)
    # One level footing per piece keeps the bed joint horizontal.
    base=float(outer[idx].min()-embed)
    rings=[];cope=[]
    for m in idx:
     o=np.r_[edge[m],0]-origin;v=np.r_[side*n[m],0];up=np.array([0,0,1.])
     h=crest[m]-base
     ring=[o+up*crest[m],o+v*top+up*crest[m],o+v*(top+batter*h)+up*base,o+up*base]
     rings.append(ring[::-1] if side>0 else ring)
     c=[o-v*.03+up*(crest[m]-.02),o+v*(top+.07)+up*(crest[m]-.02),o+v*(top+.07)+up*(crest[m]+.13),o-v*.03+up*(crest[m]+.13)]
     cope.append(c[::-1] if side<0 else c)
    hulls=[]
    for m,l in zip(idx,idx[1:]):
     mid=(np.r_[edge[m],0]+np.r_[edge[l],0])/2-origin;run=edge[l]-edge[m];L=np.linalg.norm(run);a_=atan2(run[1],run[0])
     hi=(crest[m]+crest[l])/2+.13;h=hi-base;v=np.r_[side*(n[m]+n[l])/2,0];v/=np.linalg.norm(v)
     # The coping's box follows its fall and the wall's leans with the batter: a level box in a level
     # box stood half a metre over the low end and as far out from the face.
     u=unit(np.r_[run,crest[l]-crest[m]]);lean=unit(v*batter-[0,0,1.])
     for axis,down,c,size in ((u,np.cross(u,v),mid+v*(top+.04)/2+[0,0,hi-.075],(np.linalg.norm([L,crest[l]-crest[m]])+.03,top+.1,.15)),
                              (np.r_[run,0]/L,lean,mid+v*(top/2+batter*h/2)+[0,0,(base+hi)/2-.08],(L+.03,top,h-.16))):
      w_=np.cross(down,axis);R=np.stack([axis,w_,np.cross(axis,w_)],axis=1);hulls.append((c,R,size))
    # A run cut short by a seat, a meeting route or the end of the line still stands above its bank.
    # Return it under the shoulder so the end is closed.
    returns=[]
    for m,inward,cut in ((a,1,a==i),(b,-1,b==j-1)):
     if not cut or crest[m]-outer[m]<=least:continue
     h=crest[m]-.04-base;t=unit(edge[m+inward]-edge[m])
     c=np.r_[edge[m]-side*n[m]*.74+t*.25,0]-origin
     returns.append((*c[:2],base+h/2,atan2(n[m][1],n[m][0]),1.52,.5,h))
    name='RoadWall'+sha256(np.round(np.r_[np.ravel(rings),np.ravel(cope),np.ravel(returns),origin],4).astype('<f8').tobytes()).hexdigest()[:10]
    def build(f,rings=rings,cope=cope,hulls=hulls,returns=returns):
     f.loft('splash',rings);_coping(f,cope)
     for x,y,z,a_,L,t,h in returns:
      with f.at(x,y,z,a_):f.box('splash',0,0,0,L,t,h,.01,True)
     for c,R,size in hulls:
      with f.at(*c,axes=R):f.hit(0,0,0,*size)
    walls[name]=build;rows.append([name,*origin])
    survey.append(dict(side=side,start=round(float(s[a]),1),end=round(float(s[b]),1),height=round(float((crest[idx]-outer[idx]).max()),2),footing=round(base,2)))
 return walls,rows,survey
def walks(line,width,crossings=(),reach=None):
 """Both carriageway edges, the centre and a transverse pass at each landing. Reach narrows the edges for a gate throat."""
 p=_line(line);c=chain(p);out={}
 u=np.diff(p[:,:2],axis=0);u/=np.linalg.norm(u,axis=1)[:,None]
 n=np.column_stack((-u[:,1],u[:,0]))
 # Mitre each offset through the bends so a flank never strays onto the shoulder.
 m=np.vstack((n[:1],np.reshape([(a+b)/(1+a@b) for a,b in zip(n,n[1:])],(-1,2)),n[-1:]))
 reach=min([width/2-.45 if reach is None else reach]+[STOCK[k['kind']]['walk'] for k in crossings])
 for name,o in (('centre',0),('left',reach),('right',-reach)):
  q=p+np.c_[m*o,np.zeros(len(p))]
  # Stand just inside both ends. The last column belongs to the next surface.
  for i,j in ((0,1),(-1,-2)):q[i]+=(q[j]-q[i])*.06/np.linalg.norm((q[j]-q[i])[:2])
  out[name]=q.tolist()
 for j,k in enumerate(crossings):
  for end,sign in (('a',-1),('b',1)):
   a,b=np.array(k['a']),np.array(k['b']);u=unit((b-a)*[1,1,0]);v=np.array([-u[1],u[0],0])
   m=np.array(k[end])+sign*1.9*u;r=min(reach,1.9)
   out[f'landing{j+1}{end}']=[(m-v*r).tolist(),(m+v*r).tolist()]
 return out
def survey(routes,ground):
 """Terrain phase for a road network: step one for every route, in the given order.

 routes is {name: spec}. A spec with `span` [a, b, kind, posts] is one surveyed
 crossing between two fixed landings. Any other spec gives a `line` of [east, north, ...]
 stations, its `width` and any settle keyword (start, end, fill, spans, dry, ...).
 A spec may be a function of the routes already settled, for a branch that leaves
 a settled trunk. Returns {name: dict(stations, crossings)}; a declared span has no
 stations. Cut the roadbeds with channel and bed, then sample the finished ground for install.
 """
 done={}
 for name,spec in routes.items():
  spec=dict(spec(done) if callable(spec) else spec)
  if 'span' in spec:
   a,b,*rest=spec['span'];done[name]=dict(stations=None,crossings=[crossing(a,b,*rest)])
   continue
  line=spec.pop('line');width=spec.pop('width')
  stations,found=settle([p[:2] for p in line],width,spec.pop('ground',ground),**spec)
  done[name]=dict(stations=stations,crossings=found)
 return done
def on(line,crossings,tol=.05):
 """The crossings whose two landings lie on this route."""
 path=sh.LineString(np.asarray(line,float)[:,:2])
 return [k for k in crossings if all(path.distance(sh.Point(k[e][:2]))<tol for e in 'ab')]
def install(lib,put,crossings,ground,*,width,span_width=None,network=None,retain=(),group='Road walls',later=False):
 """Placement phase on the sampled finished ground, steps three to five plus the walks.

 crossings is {group name: [crossing, ...]}; span_width(name) gives the carriageway each
 group carries (default width). retain is {route: options} in placement order. Options
 give `stations` (default network[route]), `crossings` (default every span), `skip`
 footprints, `clear` and any revet keyword. Each wall keeps `clear` metres (.6) off the
 footway of every other carriageway in network, {name: stations} with width(name). Returns dict(piers, cut, walls, walks) where
 cut is the collision cut for lanes.install. With later=True no wall is placed until
 works['retain']() runs, so a site can place other work between spans and walls.
 """
 span_width=span_width or width;network=network if network is not None else {}
 piers={name:spans(put,name,group_,ground,lib=lib,width=span_width(name)) for name,group_ in crossings.items()}
 hole=sh.union_all([cut(group_,span_width(name)) for name,group_ in crossings.items()])
 found=[k for group_ in crossings.values() for k in group_]
 works=dict(piers=piers,cut=hole,walls={},walks={})
 def walls():
  for name,options in dict(retain).items():
   options=dict(options);line=options.pop('stations',None)
   line=network[name] if line is None else line;w=width(name)
   clear=options.pop('clear',.6)
   others=[sh.LineString(np.array(p)[:,:2]).buffer(width(j)/2+SHOULDER+clear,cap_style='flat') for j,p in network.items() if j!=name]
   reach=options.pop('reach',None)
   made,rows,works['walls'][name]=revet(line,w,ground,options.pop('crossings',found),skip=[*options.pop('skip',()),*others],**options)
   lib.update(made)
   for key_,x,y,z in rows:put(key_,x,y,z,0,group)
   works['walks'][name]=walks(line,w,on(line,found),reach)
  return works
 works['retain']=walls
 return works if later else walls()
def lay(lib,put,name,line,width,*,crossings=(),ground=None,crown=0.,walls=True,open_ends=(True,True),cut_extra=None,tag=None):
 """One complete route. Road sections, spans, seats, piers and walls share the same stations."""
 p=_line(line)
 if not 3<=width<=5.8 or not 0<=crown<=.05:_fail('road width or crown outside the stock range')
 for k in crossings:
  if width>STOCK[k['kind']]['widest']:_fail(k['kind'],'span carries at most',STOCK[k['kind']]['widest'],'m')
 path=sh.LineString(p[:,:2])
 if not path.is_simple:_fail('route crosses itself')
 half=width/2
 def grade(x,y):
  t=sh.line_locate_point(path,sh.points(x,y));d=sh.distance(sh.points(x,y),path)
  h=np.interp(t,chain(p),p[:,2])
  return d-half,h-crown*np.clip(d/half,0,1)**2
 hole=cut(crossings,width)
 # An open end meets a gate apron, a street or the next route without a kerb across it.
 for (o,e),free in zip(((p[1],p[0]),(p[-2],p[-1])),open_ends):
  if not free:continue
  u=unit((e-o)[:2]);v=np.array([-u[1],u[0]]);r=half+SHOULDER+.3
  hole=sh.union_all([hole,sh.Polygon([e[:2]+v*r,e[:2]+v*r+u*r,e[:2]-v*r+u*r,e[:2]-v*r])])
 if cut_extra is not None:hole=sh.union_all([hole,cut_extra])
 tag=tag or sha256(np.round(np.r_[p.ravel(),width,crown],4).astype('<f8').tobytes()+repr(sorted((k['kind'],*k['a'],*k['b']) for k in crossings)).encode()).hexdigest()[:8]
 private={};placed=[]
 lanes.install(private,lambda *a:placed.append(a),{name:p.tolist()},lambda k:width,grade,hole,flat=(),
               breaks=breaks(p,width),detailed=lambda x,y:True,bends=(name,))
 for k_,x,y,z,a,_ in placed:
  new='Lane'+tag+k_[4:];lib[new]=private[k_];put(new,x,y,z,a,name+' road',1,1,1)
 report=dict(length=round(float(chain(p)[-1]),2),piers=spans(put,name,crossings,ground,width=width),walls=[])
 if walls and ground is not None:
  made,rows,report['walls']=revet(p,width,ground,crossings)
  lib.update(made)
  for k_,x,y,z in rows:put(k_,x,y,z,0,name+' walls',1,1,1)
 return report
def article(A,line,width=3.8,ground=None,spans='auto',water=0.,crown=0.,limit=.08,walls=True,start=None,end=None):
 """Compose recipe. The line is the trace in the node frame.

 Stations [east, north] take their finished levels from the ground
 profile, with optional fixed start and end levels for a gate apron
 or an existing street. Stations [east, north, level] are used as
 surveyed and need declared spans {"from": chainage, "to": chainage,
 "kind": "arch" or "deck"}.
 """
 if ground is None:_fail('a route needs its ground as a level or a profile')
 try:raw=np.asarray(line,float)
 except ValueError:_fail('route stations are [east, north] or [east, north, level]')
 if raw.ndim!=2 or raw.shape[1] not in (2,3):_fail('route stations are [east, north] or [east, north, level]')
 sampler=ground_from(ground,raw)
 if raw.shape[1]==2:
  stations,found=settle(raw,width,sampler,water=water,limit=limit,spans=spans,start=start,end=end)
 else:
  stations=_line(raw).tolist()
  if spans=='auto' or start is not None or end is not None:_fail('surveyed levels need declared spans and no fixed ends')
  found=[]
  for row in spans:
   (a,b),_=along(np.asarray(stations),[row['from'],row['to']])
   found.append(crossing(a,b,row.get('kind','arch')))
 # Carry the local route into the composed frame before any fitted cut.
 world=np.array([A.pos(*p) for p in stations])
 turn=frame(A.angle)
 for k in found:
  for e in ('a','b'):k[e]=A.pos(*k[e]).tolist()
 def here(x,y):
  q=(np.column_stack((np.ravel(x),np.ravel(y),np.zeros(np.size(x))))-A.origin)@turn
  return np.reshape(sampler(q[:,0],q[:,1])+A.origin[2],np.shape(x))
 def put(k,x,y,z,a,g,sx,sy,sz):
  part=g.split(' ')[-1] if g.endswith((' road',' walls',' seats',' piers')) else 'spans'
  # Keep each bearing one turn from the node, whatever its pose.
  a=A.angle+(a-A.angle+pi)%(2*pi)-pi
  A.rows.append([k,x,y,z,a,(A.name+'/'+part).strip('/'),sx,sy,sz])
 report=lay(variants,put,A.name.replace('/','-') or 'Road',world,width,crossings=found,ground=here,crown=crown,walls=walls)
 report.update(stations=world.round(4).tolist(),crossings=found,width=width)
 laid[A.name]=report
