"""The outdoor spaces of Castle Giovesse and Gideon South Watch, furnished: what stands in each, whose it is and why.

    python cities/gideon/outdoors.py work/Gideon [SPACE ...] [--plan FOLDER]

The list is outdoors.json, written by hand in the city's metres for the ground and by relation for the things
(docs/furnish-while-building.md). This makes each space's record from the built city, lets kits/core/furnish work out every
place, and adds what a yard asks beyond a room: ways, stairs, hatches and doors stay clear. It writes draft/spaces.json and
draft/outdoors/<space>/room.json, furnish.json and solids.json.
"""
import json,sys,time
from math import atan2,cos,hypot,pi,sin
from pathlib import Path
import numpy as np
from shapely import LineString,Polygon,box,unary_union
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE.parents[1]/'kits/core'))
from furnish.check import check,plan,write_solids,Laid
from furnish.put import table,turned
DRAFT=HERE/'draft'
ANCHOR=np.array((-242503.7,-450.6,0.))
# The South Watch stands on its own pin in the world: every model of it there is this far from its place in the city's plan.
MOVED={'watch':np.array((20.232,-22.116,0.))}
MADE={}
SECTION=dict(giovesse='Giovesse',watch='Watch')
LOOK=dict(n=(0,1),e=(1,0),s=(0,-1),w=(-1,0))
INDOORS=('it is bare:','at eye height','it is dark at night')      # rules about a room's walls, lamps and fullness: a yard has the sky
TOUCH=.12
yaw=lambda q:round(atan2(-LOOK[q][0],LOOK[q][1]),4) if isinstance(q,str) else round(q*pi/180,4)
plain=lambda o:o.tolist() if hasattr(o,'tolist') else str(o)

def ours():
 """The pieces built for these yards (yardwares.py), measured in the form of kits/core/furnish/table.json."""
 sys.path[:0]=[str(HERE),str(HERE.parents[1]/'kits/blackwood')];from fabric import Fabric;import yardwares
 out={}
 for n,(key,make,kind) in yardwares.PIECES.items():
  f=Fabric(key,0);make(f);T=np.array([[p[0],p[i],p[i+1]] for m in f.faces.values() for p,*_ in m for i in range(1,len(p)-1)],float);v=T.reshape(-1,3);lo,hi=v.min(0),v.max(0);cuts=[0,.05,.3,.6,.9,1.3,1.8,2.3,9];layers=[]
  for a,b in zip(cuts,cuts[1:]):
   if a>=hi[2]-.02:break
   o=slice_(T,a,min(b,hi[2]))
   if o:layers.append(dict(z=[a,round(float(min(b,hi[2])),3)],outlines=o))
  mid=(lo+hi)[:2]/2
  out[n]=dict(form='ours:'+key,kind=kind,suits='these yards',size=np.round(hi-np.minimum(lo,0),3).tolist(),middle=np.round(mid,3).tolist(),front='-y',layers=layers,tops=[])
 return out
def slice_(T,a,b):
 from shapely import MultiPoint
 out=[]
 for t in T[(T[:,:,2].max(1)>=a)&(T[:,:,2].min(1)<=b)]:
  p=[q for q in t if a<=q[2]<=b]
  for q,r in zip(t,np.roll(t,-1,0)):
   for h in(a,b):
    if (q[2]-h)*(r[2]-h)<0:p.append(q+(r-q)*(h-q[2])/(r[2]-q[2]))
  if p:out.append(MultiPoint(np.array(p)[:,:2]).convex_hull.buffer(.012,quad_segs=1))
 u=unary_union(out);return [np.round(np.array(g.exterior.coords)[:-1],3).tolist() for g in (Polygon(g.exterior).simplify(.01) for g in getattr(u,'geoms',[u]) if not g.is_empty) if g.area>1e-4]

class City:
 def __init__(s,built):
  s.atlas=Path(built)/'atlas';s.c=json.loads((s.atlas/'city.json').read_text());s.raw=np.memmap(s.atlas/'city0.bin',mode='r',dtype='<f4').reshape(-1,8);s.kept={}
 def tri(s,k):
  if k not in s.kept:
   T=[s.raw[o//32:o//32+n,:3].reshape(-1,3,3) for m,o,n in s.c['pieces'][k]['0'] if m not in('leaf','leafcards','moss')];s.kept[k]=np.concatenate(T) if T else np.zeros((0,3,3))
  return s.kept[k]
 def near(s,lo,hi):
  """The boxes and the drawn faces that reach into a block of the city."""
  solid,drawn=[],[]
  for k,x,y,z,a,_,*size in s.c['layout']:
   if k=='Water' or k.startswith('Yard') and k in MADE or k!='Land' and hypot(x-(lo[0]+hi[0])/2,y-(lo[1]+hi[1])/2)>45:continue
   size=np.array(size or (1,1,1),float);R=np.array([[cos(a),-sin(a),0],[sin(a),cos(a),0],[0,0,1]]);T=(s.tri(k)*size)@R.T+(x,y,z);m=((T.max(1)>lo)&(T.min(1)<hi)).all(1)
   if m.any():drawn.append(T[m])
   for h in s.c['pieces'][k].get('hulls',()):
    h=np.array(h,float);A=h[6:].reshape(3,3);c=R@(h[:3]*size)+(x,y,z);e=h[3:6]*np.linalg.norm(A*size[:,None],axis=0);r=abs(R@A)@e/2
    if ((c+r>lo)&(c-r<hi)).all():solid.append((c,e,R@A))
  return solid,np.concatenate(drawn)

def record(C,q):
 """(room.json, solids, shell, ways) of one space, in metres about its own zero; +y is north."""
 Z=q['zones'];P=unary_union([box(*z[:4]) for z in Z.values()]);x0,y0,x1,y1=P.bounds;g=min(z[4] for z in Z.values())
 O=np.array((round((x0+x1)/2,2),round((y0+y1)/2,2),g));L=lambda p:np.round(np.asarray(p,float)-O[:len(p)],3).tolist()
 foot=lambda p:round(min(Z.values(),key=lambda z:box(*z[:4]).distance(box(p[0],p[1],p[0],p[1])))[4]-O[2],3)
 stand=lambda p,look:[*L(p[:2]),foot(p) if len(p)<3 else round(p[2]-O[2],3),yaw(look)]
 doors=[]
 for w in q['ways_in']:
  v=np.array(LOOK[w['in']]);p=np.array(w['at'][:2],float);doors.append(dict(id='from '+w['from'],position=stand(w['at'],w['in']),arrival=stand((*(p+v*.8),),w['in'])))
 walls=[dict(use=k,position=[*L([(a+b)/2 for a,b in zip(w[0],w[1])]),foot([(a+b)/2 for a,b in zip(w[0],w[1])]),yaw(w[2])],extent=[round(hypot(w[1][0]-w[0][0],w[1][1]-w[0][1]),2),.1,2.4],belongs=w[3]) for k,w in q.get('walls',{}).items()]
 reserves=[dict(id=k,role='spot',position=stand(r[0],r[1]),extent=[*r[2],2.]) for k,r in q.get('spots',{}).items()]
 reserves+=[dict(id=k,role='top',position=stand(r[0],r[1]),extent=r[2],built=True) for k,r in q.get('tops',{}).items()]
 uses=[dict(use=k,at=[*L(u[0]),foot(u[0])],size=u[1]) for k,u in q.get('uses',{}).items()]
 world=(ANCHOR+(O+MOVED.get(q['id'].split('-')[0],0))*70).round(2).tolist()
 rec=dict(shell='Gideon outdoors, '+q['id'],world=world,turn=0,arrival=doors[0]['arrival'],doors=doors,
  zones=[dict(zone=k,lo=L((z[0],z[1],z[4])),hi=L((z[2],z[3],z[4]+3))) for k,z in Z.items()],bounds=dict(lo=L((x0-3,y0-3,g-.5)),hi=L((x1+3,y1+3,max(z[4] for z in Z.values())+4))),
  uses=uses,reserves=reserves,walls=walls,checks={},lights=[],serves=q['serves'],views={str(i+1):[L(v[0]),L(v[1]),24] for i,v in enumerate(q['views'])},built={'for':q['for'],'by':q['by']},people=q.get('people',[]))
 lo,hi=np.array((x0-4,y0-4,g-1.2)),np.array((x1+4,y1+4,max(z[4] for z in Z.values())+6));solid,drawn=C.near(lo,hi)
 solid=[(c-O,e,R) for c,e,R in solid]
 for k in q.get('earth',()):                                       # beaten earth carries whoever stands on it; it is the game's own ground there, not a model
  a=Z[k];solid.append((np.array(((a[0]+a[2])/2,(a[1]+a[3])/2,a[4]-.2))-O,np.array((a[2]-a[0],a[3]-a[1],.4)),np.eye(3)))
 return rec,solid,drawn-O,[(w['for'],w['wide'],LineString([L(p[:2]) for p in w['line']])) for w in q['ways']],O

def yard(room,ways,keep):
 """What stands on a way or on ground that is kept open: [(id, words)]."""
 out=[];open_=[(n,l.buffer(w/2)) for n,w,l in ways]+keep
 for i,t in room.things.items():
  l=Laid(t)
  if l.flat or l.lo>1.95:continue
  low=unary_union([p for a,_,p in l.layers if a<1.95])
  for n,k in open_:
   if low.intersection(k).area>TOUCH:out.append((i,f'it stands on the way to {n} ({low.intersection(k).area:.2f} m2)'));break
 return out

def lay(C,q,T):
 rec,solid,shell,ways,O=record(C,q);f=dict(room=q['id'],kind='works',things=[dict(r) for r in q['things']],left_free=q.get('left_free',[]))
 met={n for r in f['left_free']+rec['people'] for n in r.get('serves',[])}
 faults,room=check(dict(rec,serves=[n for n in rec['serves'] if n not in met]),f,solid,T,shell)
 faults=[r for r in faults if not any(w in r[1] for w in INDOORS)]+yard(room,ways,[(n,Polygon(np.array(p,float)-O[:2])) for n,p in q.get('open',{}).items()])
 f['table']=T['digest'];return rec,f,solid,faults,room,ways,O

def draw(got,path,px=60):
 from PIL import Image,ImageDraw
 rec,f,solid,faults,room,ways,O=got;plan(room,rec,path,px);im=Image.open(path).convert('RGB');d=ImageDraw.Draw(im,'RGBA');x0,y1=rec['bounds']['lo'][0],rec['bounds']['hi'][1];at=lambda p:((p[0]-x0)*px,(y1-p[1])*px)
 for n,w,l in ways:d.polygon([at(p) for p in l.buffer(w/2).exterior.coords],fill=(70,130,220,45))
 for r in rec['reserves']:
  x,y,_,a=r['position'];w,e=np.array(r['extent'][:2])/2;d.polygon([at(p) for p in turned(np.array(((-w,-e),(w,-e),(w,e),(-w,e))),a)+(x,y)],outline=(140,0,160,255));d.text(at((x,y)),r['id'],fill=(120,0,140),anchor='mm')
 for z in rec['zones']:d.rectangle([*at((z['lo'][0],z['hi'][1])),*at((z['hi'][0],z['lo'][1]))],outline=(0,90,200,255))
 im.save(path)

def outside(q):
 """The space's row in draft/spaces.json, in world units (docs/spaces-for-dressing.md)."""
 W=lambda p:(ANCHOR[:len(p)]+(np.array(p,float)+(MOVED.get(q['id'].split('-')[0],np.zeros(3))[:len(p)]))*70).round(1).tolist();Z=list(q['zones'].values());g=min(z[4] for z in Z)
 hull=unary_union([box(*z[:4]) for z in Z]).convex_hull
 return {'id':q['id'],'name':q['name'],'use':q['use'],'for':q['for'],'serves':q['serves'],'holder':q['holder'],'outline':[W(p) for p in list(hull.exterior.coords)[:-1]],'ground':round(g*70,1),
  'ways_in':[{'at':W((*w['at'][:2],g)),'from':w['from'],'main':i==0} for i,w in enumerate(q['ways_in'])],'ways':[{'line':[W((*p[:2],g)) for p in w['line']],'wide':w['wide'],'for':w['for']} for w in q['ways']],
  'views':[{'eye':W(v[0]),'target':W(v[1])} for v in q['views']]}

def main(argv):
 out=Path(argv[argv.index('--plan')+1]) if '--plan' in argv else None;names=[a for a in argv[1:] if not a.startswith('--') and a!=str(out)];S=json.loads((HERE/'outdoors.json').read_text())['spaces'];C=City(argv[0]);T=table();mine=ours();fires=[];MADE.update({r['form'][5:]:n for n,r in mine.items()});T=dict(T,pieces={**T['pieces'],**mine});stand=[];bad=0;DRAFT.mkdir(exist_ok=True)
 for q in S:
  if names and q['id'] not in names:continue
  t=time.time();got=lay(C,q,T);rec,f,solid,faults,room,_,_=got;d=DRAFT/'outdoors'/q['id'];d.mkdir(parents=True,exist_ok=True)
  (d/'room.json').write_text(json.dumps(rec,indent=1,default=plain));(d/'furnish.json').write_text(json.dumps(dict(f,faults=len(faults),in_refs=[r['id'] for r in f['things'] if r.get('piece') in mine]),indent=1,default=plain));write_solids(d/'solids.json',solid)
  O=got[-1]
  # A fire bowl's bed is .36 up and .8 across inside its rim; a candle's wick is at its top. The game's flame goes there.
  for h in f['things']:
   if h.get('pose') and T['pieces'].get(h.get('piece'),{}).get('light'):
    kind='candle' if 'candle' in h['piece'] else 'brazier';up=T['pieces'][h['piece']]['size'][2] if kind=='candle' else .36
    fires.append(dict(id=q['id']+'-'+h['id'],kind=kind,at=np.round(np.array(rec['world'])+(np.array(h['pose'][:3])+[0,0,up])*70,1).tolist(),**({} if kind=='candle' else dict(width=.8)),light=True,fixture=T['pieces'][h['piece']]['form']))
  stand+=[[mine[r['piece']]['form'][5:],*np.round(O+r['pose'][:3],3).tolist(),round(r['pose'][3],4),SECTION[q['id'].split('-')[0]]] for r in f['things'] if r.get('piece') in mine and r.get('pose')]
  if out:out.mkdir(exist_ok=True);draw(got,out/f"{q['id']}.png")
  for i,w in faults:print(f"  {q['id']}/{i}: {w}")
  bad+=len(faults);print(f"{q['id']}: {len(room.things)} stand, {sum(r['role']=='goods' for r in f['things'])} lots of goods, {len(faults)} faults, {time.time()-t:.1f} s",flush=True)
 if not names:(DRAFT/'fires.json').write_text(json.dumps(fires,indent=1))
 if not names:(HERE/'outdoors-made.json').write_text(json.dumps(stand,indent=0))
 (DRAFT/'spaces.json').write_text(json.dumps({'spaces':[outside(q) for q in S]},indent=1));return bool(bad)
if __name__=='__main__':sys.exit(main(sys.argv[1:]))
