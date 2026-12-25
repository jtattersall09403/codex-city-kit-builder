"""Detached world LOD profile trial; build/measure all actual stock at local fort scale, not a placed city.
Current prepared materials and compiled nifly writer required.
"""
from pathlib import Path
import argparse, json,os,hashlib,struct
import numpy as np
import roomkit,watchfort,thorn_lens,objectlod,pack,consolidate,reservations,profilelod,finish
from tools.navmesh.nif import Nif
from packcheck import VERTEX
from embreex.mesh_construction import TriangleMesh
from embreex.rtcore_scene import EmbreeScene
from shapely.geometry import Polygon
from shapely.ops import unary_union
from types import SimpleNamespace
import importlib.util,sys
VIEWS={'primary':[[-110,-65,43],[0,0,3],58.], 'alternate':[[65,65,10.5],[0,0,3],33.], 'far':[[-244,-126,27],[0,0,3],20.]}

def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def stream(path):return np.memmap(path,'<f4','r').reshape(-1,8)
def projection(tri,axis):
 q=tri[:,:,[i for i in range(3) if i!=axis]]
 return unary_union([Polygon(v).buffer(0) for v in q if abs(np.linalg.det(np.stack([v[1]-v[0],v[2]-v[0]])))>1e-9])

def actual_nif(path):
 raw=path.read_bytes();n=Nif(raw);parts={}
 for i,t in enumerate(n.types):
  if t!='BSTriShape':continue
  o=n.offsets[i];name=n.strings[n.i32(o)];mat=name.rstrip('0123456789');nt,nv=struct.unpack_from('<HH',raw,o+108)
  v=np.frombuffer(raw,VERTEX,nv,o+116);t=np.frombuffer(raw,'<u2',nt*3,o+116+VERTEX.itemsize*nv)
  data=np.column_stack((v['xyz']/70.,v['normal']/127.5-1.,v['uv'].astype('f')))[t]
  # Output names normally have material suffix index. Verify extracted case.
  parts.setdefault(mat,[]).append(data)
 return {m:np.concatenate(v) for m,v in parts.items()}

def tris(parts):return np.concatenate([a[:,:3].reshape(-1,3,3) for a in parts.values()])

def aperture(k,tri):
 X,Z=np.meshgrid(np.linspace(-1.97 if k=='MothWater' else -3.28,1.97 if k=='MothWater' else 3.28,43),np.linspace(.12,2.42 if k=='MothWater' else 3.55,29))
 P=np.column_stack((X.ravel(),np.full(X.size,-7),Z.ravel())).astype('f');D=np.tile([0.,1.,0.],(len(P),1)).astype('f');s=EmbreeScene();h=TriangleMesh(s,np.ascontiguousarray(tri,'f'));hit=s.run(P,D,output=1)
 return {'rays':len(P),'filled':int(((hit['geomID']>=0)&(hit['tfar']<14)).sum())}

def masks(ref,mesh):
 rr={}
 for axis in (0,1,2):
  a=projection(ref,axis);b=projection(mesh,axis)
  rr[str(axis)]={'IoU':a.intersection(b).area/a.union(b).area,'missing':a.difference(b).area,'extra':b.difference(a).area,'area':a.area}
 return rr

def atlas(out,model,parts):
 p=out/'atlas';p.mkdir(parents=True)
 d={};layout=[]
 with (p/'city0.bin').open('wb') as f:
  for k,r in model['pieces'].items():
   if k not in parts:continue
   entries=[]
   for m,arr in parts[k].items():entries.append([m,f.tell(),len(arr)]);f.write(np.asarray(arr,'<f4').tobytes())
   d[k]={**r,'0':entries,'1':entries};d[k]['hulls']=[];d[k].pop('seams',None)
 layout=[r for r in model['layout'] if r[0] in d]
 (p/'city1.bin').symlink_to((p/'city0.bin').resolve());(p/'city.json').write_text(json.dumps({**model,'pieces':d,'layout':layout})+'\n');return p

def render(out,p,mats):
 records={}
 for k,v in VIEWS.items():
  for grey in (False,True) if k=='primary' else (False,):
   im,rec=thorn_lens.render(p,v,1600 if k=='primary' else 1300,0,grey,mats,3,20.,soiled=not grey,sun_direction=(.39,-.74,.88));name=k+('-grey.jpg' if grey else '-near.jpg');img=out/name;im.save(img,quality=94,subsampling=0);rec['imageSHA256']=digest(img);records[name]=rec
 return records

def actual_default_module(path):
 spec=importlib.util.spec_from_file_location('prior_objectlod',path);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);return mod

def run(root,out,policy,writer,prior,trial1=None):
 out.mkdir(parents=True,exist_ok=True);M=root/'work/Thorn/materials';os.environ['KIT_PROFILE']='game';os.environ['SOIL_PLAN']=str((root/'cities/thorn/soil.json').resolve())
 lib={};rows=[];watchfort.assemble(lib,lambda *r:rows.append([*r,1,1,1]));keys=set(r[0] for r in rows)
 base=out/'base';model,counts=roomkit.bake(base,lib,rows,roomkit.read(M/'index.json'),interior=False);a=base/'atlas';g=[stream(a/f'city{i}.bin') for i in (0,1)]
 pol=pack.policy(policy);prior=actual_default_module(prior);stock=objectlod.Stock(model,g);old=prior.Stock(model,g)
 # Verify every key's default massing is unchanged, each actual near/mid option and existing stock sizes.
 priorDefault=prior.DEFAULT;assert objectlod.DEFAULT==priorDefault
 for k in model['pieces']:
  for opts in [x for row in prior.DEFAULT['massing'] for x in row]:
   a0=old.mass(k,(1.,1.,1.),opts);b0=stock.mass(k,(1.,1.,1.),opts)
   assert a0.keys()==b0.keys() and all(np.array_equal(a0[m],b0[m]) for m in a0),(k,opts)
 # Need all actual structural stock and independently referenced raised arm.
 groups=consolidate.assemble(rows,model['pieces'],[0,0],pol['limit'],pol['span'],separate=pol['separate'],member=pol['member'],dense=pol['dense'],total=pol['total'])
 bar=[i for i,r in enumerate(rows) if r[0]=='MothBar'];assert len(bar)==1 and bar in groups
 # Actual modular rows budget: translate at half block-cell extent so all local pieces in same block.
 anchor=np.array([8192.,8192.]);chosen,use=objectlod.blocks(stock,rows,anchor,pol['lod']);packed,_=objectlod.blocks(stock,rows,anchor,pol['lod'],groups)
 assert all(x['fits'] for x in chosen+packed)
 assert bar[0] not in use
 default,defaultUse=prior.blocks(old,rows,anchor,priorDefault)
 report=dict(profilePolicy=pol['lod'].get('profiles'),sourceSHA=digest(Path(watchfort.__file__)),sourceMidTriangles=counts[1],sourceNearTriangles=counts[0],rows=len(rows),defaultAlgorithmCompared=True,defaultProfilePerKeyEqual=True,default=default,modular=chosen,packedPlan=packed,bar={'row':bar[0],'separateGroup':bar,'excludedFromLOD':True},meshes={},renders={})
 # Same fixed structural keys, render source and default control for matched study.
 meshkeys=sorted(pol['lod']['profiles']);source={k:stock.parts(k,(1.,1.,1.)) for k in meshkeys}
 # Record true baseline from actual shape per level; export candidate via same writer.
 for k in meshkeys:
  rr={};sourceTri=tris(source[k]);pts=sourceTri.reshape(-1,3)*70.;
  for j,lev in enumerate(pol['lod']['levels']):
   option=chosen[j]['choice'][k];geometry=stock.mass(k,(1.,1.,1.),option)
   path=out/'nifs'/f'{k}-lod{lev}.nif';objectlod.write(path,geometry,writer);back=objectlod.read(path);assert back['triangles']==objectlod.count(geometry)
   assert back['uv'][0]>=-.001 and back['uv'][1]<=1.001
   assert (np.array(back['lo'])>=pts.min(0)-.5).all() and (np.array(back['hi'])<=pts.max(0)+.5).all()
   dec=actual_nif(path);tt=tris(dec);rr[str(lev)]=dict(sha256=digest(path),bytes=path.stat().st_size,option=option,bounds=back,silhouettes=masks(sourceTri,tt),aperture=(aperture(k,tt) if k in ('MothWatch','MothEast','MothWater') else None))
   if rr[str(lev)]['aperture']:assert not rr[str(lev)]['aperture']['filled'],(k,rr[str(lev)]['aperture'])
  report['meshes'][k]=rr
 # Actual default massing (gate openings lost) and final decoded candidates rendered at identical actual lenses.
 for label,dictParts in [('default',{k:old.mass(k,(1.,1.,1.),default[0]['choice'][k]) for k in meshkeys}),('LOD4',{k:actual_nif(out/'nifs'/f'{k}-lod4.nif') for k in meshkeys}),('LOD8',{k:actual_nif(out/'nifs'/f'{k}-lod8.nif') for k in meshkeys}),('mid',source)]:
  target=out/label;at=atlas(target,model,dictParts);report['renders'][label]=render(target,at,M)
 if trial1:
  spec=importlib.util.spec_from_file_location('trial1',trial1);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
  dd={k:mod.profile_massing(source[k],.04) for k in meshkeys}
  target=out/'trial1';at=atlas(target,model,dd);report['renders']['trial1']=render(target,at,M)
  report['trial1']={k:dict(triangles=objectlod.count(v),silhouettes=masks(tris(source[k]),tris(v))) for k,v in dd.items()}
 # Cache contract: after configured use, reverting to defaults must still give byte-identical source arrays.
 stock.configure(priorDefault)
 for k in meshkeys:
  a0=old.mass(k,(1.,1.,1.),priorDefault['massing'][0][0]);b0=stock.mass(k,(1.,1.,1.),priorDefault['massing'][0][0]);assert a0.keys()==b0.keys() and all(np.array_equal(a0[m],b0[m]) for m in a0)
 (out/'receipt.json').write_text(json.dumps(report,indent=2)+'\n');print('rows',len(rows),'bar',bar,'modular',[(v['level'],v['worst'],v['budget']) for v in chosen],'packed',[(v['level'],v['worst'],v['budget']) for v in packed]);print('mesh',[(k,[(l,r['bounds']['triangles'],round(r['silhouettes']['1']['IoU'],3),r['aperture']) for l,r in d.items()]) for k,d in report['meshes'].items()])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--policy',type=Path,required=True);p.add_argument('--writer',type=Path,required=True);p.add_argument('--prior',type=Path,required=True);p.add_argument('--trial1',type=Path);args=p.parse_args();run(Path.cwd(),args.out.resolve(),args.policy.resolve(),args.writer.resolve(),args.prior.resolve(),args.trial1)
