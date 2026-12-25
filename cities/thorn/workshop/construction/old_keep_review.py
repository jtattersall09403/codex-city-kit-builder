from pathlib import Path
from tempfile import TemporaryDirectory
import argparse,json,sys,numpy as np,hashlib
from functools import partial
import roomkit,house,thorn_lens,roomcheck,headroom
from embreex.mesh_construction import TriangleMesh
from embreex.rtcore_scene import EmbreeScene
MATS=Path('work/Thorn/materials')
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def ground(f):
 f.box('setts',0,-.4,-.145,18,19,.29,.007,True)
def build(root,changed=False,alt=False):
 lib={'KeepReviewFloor':ground};rows=[['KeepReviewFloor',0,0,0,0,'review',1,1,1]]
 a=np.pi/2 if alt else 0
 def put(key,x,y,z,t):
  pos=np.array([x,y])@np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]])
  rows.append([key,*pos,z,t+a,'OldKeep',1,1,1])
 if changed:
  import old_keep_stock
  old_keep_stock.assemble(lib,put,5 if alt else 3,2,2)
 else:house.assemble(lib,put,'imperial',5 if alt else 3,2,2)
 return roomkit.bake(root,lib,rows,roomkit.read(MATS/'index.json'),interior=False)
VIEWS={'street':[[-7.1,-11.5,1.65],[0,-3.,4.9],26.], 'detail':[[0.9,-7.9,1.65],[0,-3.2,1.65],26.], 'reverse':[[6.2,7.1,1.65],[4.,2,4.4],23.], 'roof':[[-9,-10,11.5],[0,0,6.1],28.], 'distant':[[-14,-28,1.7],[0,-3.,5.1],45.]}
def capture(root,out,baseline=False,alt=False):
 d={}
 poses={'alternate':[[10.5,-6.7,1.65],[3.1,0,4.9],25.]} if alt else VIEWS
 for k,view in poses.items():
  if baseline and k not in ('street','detail'):continue
  for lod,grey in [(0,False)] if baseline else [(0,True),(0,False),(1,True),(1,False)] if k in ('street','alternate') else [(0,True),(0,False)] if k=='detail' else [(0,False),(1,False)]:
   n=('baseline-' if baseline else '')+k+('-mid' if lod else '')+('-grey' if grey else '')+'.jpg'
   im,meta=thorn_lens.render(root/'atlas',view,1120 if k in ('street','detail','alternate') else 960,lod,grey,MATS,4,20.,soiled=not grey,sun_direction=(.39,-.74,.88))
   im.save(out/n,quality=93,subsampling=0);meta['image']=digest(out/n);d[n]=meta
 return d
def source_hashes():
 import old_keep_stock,streets,courses,export,packcheck
 return {Path(m.__file__).name:digest(m.__file__) for m in [house,old_keep_stock,roomkit,thorn_lens,headroom,roomcheck,streets,courses,export,packcheck]}|{Path(__file__).name:digest(__file__)}

def stream(p,level):
 return np.memmap(p/'atlas'/f'city{level}.bin','<f4','r').reshape(-1,8)
def maps(p,model,key,level):
 data=stream(p,level)
 return {m:np.concatenate([data[i//32:i//32+n] for mat,i,n in model['pieces'][key][str(level)] if mat==m]) for m in set(x[0] for x in model['pieces'][key][str(level)])}
def cast(t,p,d):
 scene=EmbreeScene();keep=TriangleMesh(scene,np.ascontiguousarray(t,'f'))
 res=scene.run(np.ascontiguousarray(p,'f'),np.ascontiguousarray(d,'f'),output=1)
 return np.where(res['geomID']<0,np.inf,res['tfar'])
def localtri(p,model,key,level):
 return np.concatenate([v[:,:3].reshape(-1,3,3) for v in maps(p,model,key,level).values()])
def worldtri(p,model,level,includeLeaf=True):
 from fabric import frame
 data=stream(p,level);groups=[]
 for k,x,y,z,a,g,*scale in model['layout']:
  if not includeLeaf and k=='Leaf':continue
  groups.extend((data[i//32:i//32+n,:3]@(np.diag(scale)@frame(a).T)+[x,y,z]).reshape(-1,3,3) for _,i,n in model['pieces'][k][str(level)])
 return np.concatenate(groups)
def measure(root,model,alt):
 from fabric import frame
 def route(v):
  return np.asarray(v)@frame(np.pi/2 if alt else 0).T
 open_model={**model,'layout':[r for r in model['layout'] if r[0]!='Leaf']}
 c=roomcheck.geometry(root/'atlas',model,'collision')
 oc=roomcheck.geometry(root/'atlas',open_model,'collision')
 def check(t,closed):
  a,b=route([0,-5.1,.06]),route([0,-2.0,.06])
  x,z=np.meshgrid(np.linspace(-.57,.57,21),np.linspace(.15,1.98,23));po=route(np.column_stack((x.ravel(),np.full(x.size,-4.8),z.ravel())))
  dirs=route(np.repeat([[0,1,0]],len(po),axis=0));hits=cast(t,po,dirs)<2.8
  blocked=bool(headroom.test(t,a,b,bottom=.07))
  if closed:assert blocked and hits.all(),('closed',blocked,int(hits.sum()))
  else:assert not blocked and not hits.any(),('open',blocked,int(hits.sum()))
  return {'rays':len(hits),'blockedRays':int(hits.sum()),'sweptBodyBlocked':blocked,'triangles':len(t)}
 proof={'collision':{'open':check(oc,False),'closed':check(c,True)}}
 for lod in (0,1):
  proof['near' if not lod else 'mid']={'open':check(worldtri(root,model,lod,False),False),'closed':check(worldtri(root,model,lod),True)}
 # Both cuts have measured opaque ashlar under all quoin shoulder centres.
 # Ray through the near skin locates the added face; collision and ashlar
 # intersections verify a solid wall core behind the face samples.
 proof['bayBearing']={}
 for key in ('OldKeepEntry','OldKeepLight'):
  for lod in (0,1):
   pieces=maps(root,model,key,lod)
   points=np.array([[s*x,-1,z] for s in (-1,1) for z in (.61,.98,1.35,1.72,2.09,2.46,2.83,3.115) for x in (1.415,1.46,1.52,1.565)])
   D=np.repeat([[0,1,0]],len(points),axis=0)
   face=cast(pieces['freestone'][:,:3].reshape(-1,3,3),points,D)-1
   host=cast(pieces['ashlar'][:,:3].reshape(-1,3,3),points,D)-1
   # Interior surface of the assigned shoulders is hidden in the opaque
   # wall, which stays within the unchanged collision boxes. Rays from
   # a position between front and back independently detect a back face.
   backpoints=points.copy();backpoints[:,1]=.08
   backs=cast(pieces['freestone'][:,:3].reshape(-1,3,3),backpoints,D)+.08
   assert np.all(np.isfinite(face)) and np.all(np.isfinite(host)) and np.all(np.isfinite(backs))
   localmodel={**model,'layout':[[key,0,0,0,0,'probe',1,1,1]]}
   localcollision=roomcheck.geometry(root/'atlas',localmodel,'collision')
   core=cast(localcollision,points,D)-1
   minrelief=float(np.min(core-face)); minback=float(np.min(backs-core))
   assert minrelief>.025 and minback>.02,(key,lod,minrelief,minback)
   # Clear distance from the outer shutter edges to the nearest new stone
   # by measured bounds in their overlapping elevations (no geometric
   # intersection possible where both X ranges are strictly disjoint).
   wood=np.concatenate([v[:,:3] for m,v in pieces.items() if m in ('oak','iron','bronze')])
   relevant=wood[(wood[:,2]>.98)&(wood[:,2]<2.46)&(wood[:,1]<-.075)]
   # Ignore leaf/casing in entry; for light this finds folded shutters.
   xedge=float(np.abs(relevant[:,0]).max()) if len(relevant) else 0.
   proof['bayBearing'][f'{key}/{lod}']={'samples':len(points),'minimumProject_m':minrelief,'minimumBackBeyondHost_m':minback,'visualAshlarRayRange_m':[float(host.min()),float(host.max())],'collisionCoreFrontRange_m':[float(core.min()),float(core.max())],'shutterOuterEdgeX_m':xedge,'quoinInnerX_nominal_m':1.304,'nominalGap_m':1.304-xedge}
   if key.endswith('Light'):assert xedge<1.304
 return proof

def compare(base,bmodel,root,model):
 remap={'OldKeepLight':'TmImperialLight','OldKeepEntry':'TmImperialEntry'}
 assert [remap.get(r[0],r[0]) for r in model['layout']]==[r[0] for r in bmodel['layout']]
 assert [r[1:] for r in model['layout']]==[r[1:] for r in bmodel['layout']]
 counts={}
 for key,info in model['pieces'].items():
  old=bmodel['pieces'][remap.get(key,key)]
  assert old['hulls']==info['hulls'] and old['sockets']==info['sockets'],key
  counts[key]={}
  for lod in (0,1):
   a,b=maps(base,bmodel,remap.get(key,key),lod),maps(root,model,key,lod)
   same=a.keys()==b.keys() and all(np.array_equal(a[m],b[m]) for m in a)
   if key not in remap:assert same,key
   counts[key][str(lod)]={'before':sum(len(v)//3 for v in a.values()),'after':sum(len(v)//3 for v in b.values()),'same':same}
 return counts

def native(root,model):
 from corner_cost import modular
 data=[stream(root,i) for i in (0,1)]
 (root/'meshes').mkdir()
 counts,pieces=modular(root,model,data)
 return {'totals':dict(counts),'keys':pieces,'scope':'Actual modular NIF readback; both cuts, UV orientation, material groups and collision exact within existing tolerances; clean export, no runtime placement.'}

def hashes(root):return {p.name:digest(p) for p in (root/'atlas').glob('*')}

def run(out,baseline=False):
 out.mkdir(exist_ok=True);sources=source_hashes()
 if baseline:
  with TemporaryDirectory() as td:
   r=Path(td);model,counts=build(r);record=capture(r,out,True)
   (out/'baseline.json').write_text(json.dumps(dict(counts=counts,views=record,hashes=hashes(r)),indent=2))
  return
 report={'scope':'Local Imperial physical coupon only; no site layout or runtime approval','sources':sources}
 for alt in (False,True):
  with TemporaryDirectory() as t1, TemporaryDirectory() as t2:
   b,r=Path(t1),Path(t2)
   bm,bc=build(b,False,alt);m,c=build(r,True,alt)
   name='alternate' if alt else 'main';rr={'before':bc,'after':c,'atlasHashes':hashes(r),'controlHashes':hashes(b),'compare':compare(b,bm,r,m)}
   rr['physical']=measure(r,m,alt);print(name,rr['before'],rr['after'],rr['physical']['bayBearing'],flush=True)
   rr['native']=native(r,m)
   rr['views']=capture(r,out,False,alt)
   report[name]=rr
   (out/'report.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
 assert sources==source_hashes()
 report['sourceStable']=True
 (out/'report.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--baseline',action='store_true');args=p.parse_args()
 run(args.out,args.baseline)
