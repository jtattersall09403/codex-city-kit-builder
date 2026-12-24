"""Pictures of single pieces as this checkout makes them, before anything is exported. KEY is a piece's name, or module.function for a fitting a room makes.

    cd <a folder made by tools/change.sh> && python <repo>/tools/piece.py <built work/City> OUT KEY[:turn[:lens[:x,y,z[:close]]]] ...

turn is the side looked at in degrees (0 the front), close how near the eye comes (1 fits the piece), x,y,z the spot looked at."""
import importlib,json,math,os,subprocess,sys
from pathlib import Path
import numpy as np
built,out=Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve();asked=[a.split(':') for a in sys.argv[3:]];sys.argv=['build.py'];sys.path.insert(0,'src')
import build,finish,finish_choice,ground
ground.surface=lambda *a:None
from district import build as compose
from kit import Fabric
if not all('.' in a[0] for a in asked):compose(build.lib,build.put)
meta=json.loads(Path('materials/index.json').read_bytes());chosen=finish_choice.validate(json.loads(Path('plans/finishes.json').read_bytes()),build.lib,meta) if 'Terrace' in build.lib else None
stage=out/'.stage';(stage/'atlas').mkdir(parents=True,exist_ok=True);pieces={};layout=[];views={};used=set()
with open(stage/'atlas/city0.bin','wb') as f:
 for n,a in enumerate(asked):
  k=a[0];turn=math.radians(float(a[1])) if len(a)>1 and a[1] else 0;lens=float(a[2]) if len(a)>2 and a[2] else 45;m0=np.array([n*400.,0,0])
  if k not in pieces:
   q=Fabric(k,0);(getattr(importlib.import_module(k.split('.')[0]),k.split('.')[1]) if '.' in k else build.lib[k])(q);build.fit_defences(k,q);g=[];pts=[]
   for m,d in (finish_choice.apply(k,q.pack(meta),chosen) if chosen else q.pack(meta)).items():
    d=np.asarray(d,'<f4').reshape(-1,8);g.append([m,f.tell(),len(d)]);f.write(d.tobytes());used.add(m);pts.append(d[:,:3])
   P=np.concatenate(pts);pieces[k]={'0':g};size=k and (P.min(0),P.max(0));pieces[k]['box']=[v.tolist() for v in size];print(k,sum(x[2] for x in g)//3,'triangles',np.round(size[0],2),np.round(size[1],2),'boxes',len(q.hulls))
  lo,hi=map(np.array,pieces[k]['box']);aim=np.array(list(map(float,a[3].split(',')))) if len(a)>3 and a[3] else (lo+hi)/2;far=np.linalg.norm(hi-lo)*lens/36*(float(a[4]) if len(a)>4 else 1)
  layout.append([k,*m0,0,'',1,1,1]);views[f'{k}-{n}']=[(m0+aim+far*np.array([math.sin(turn),-math.cos(turn),.12])).tolist(),(m0+aim).tolist(),lens]
meta.update(finish.surfaces(meta,[m for m in finish.STAINS if finish.substrate(m) in meta]))
(stage/'atlas/city.json').write_text(json.dumps(dict(pieces=pieces,layout=layout,surfaces={m:meta[m] for m in used})));(stage/'views.json').write_text(json.dumps(views))
subprocess.run(['blender','-b','--factory-startup','--python',str(Path(__file__).with_name('look_scene.py')),'--',str(stage),str(built),str(out),os.environ.get('SPP','24'),os.environ.get('WIDTH','900'),'0'],check=True,stdout=open(out/'.log','w'),stderr=subprocess.STDOUT)
print(*[out/(n+'.jpg') for n in views],sep='\n')
