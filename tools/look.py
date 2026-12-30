"""The built city with a change laid over it: for looking at a place before and after, and for the two walked checks.

    python tools/look.py work/Gideon VIEWS.json OUT_FOLDER [--changed FOLDER] [--only a,b] [--near 45] [--spp 48] [--width 1600] [--grey]
        VIEWS.json: {name: [[eye x, y, z], [aim x, y, z], lens in mm]} in kit metres. One JPEG a view.
    python tools/look.py work/Gideon --check [--changed FOLDER]
        every walked surface solid, and no bank where people walk (kits/core/lite/walked.py). Exits 1 on a fault.

FOLDER is where tools/changed.py ran: its pieces and placements stand in for the built ones."""
import argparse,json,math,os,subprocess,sys
from collections import Counter
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
NO_WALK={'Land','Water'}
sys.path.insert(0,str(ROOT/'kits/core'))
from lite import walked
def row(r):return (r[0],*[round(float(v),3) for v in (*r[1:5],*r[6:9])],r[5])
class City:
 def __init__(self,built,changed=None):
  self.built=Path(built).resolve();old=json.loads((self.built/'atlas/city.json').read_bytes());self.surfaces=old['surfaces'];self.layout=old['layout'];self.pieces={};self.streams=[]
  self.add(self.built,old['pieces']);self.made=set()
  if changed:
   changed=Path(changed).resolve();new=json.loads((changed/'atlas/city.json').read_bytes());note=json.loads((changed/'changed.json').read_text())
   self.made=set(note['changed']);self.add(changed,{k:v for k,v in new['pieces'].items() if k in self.made});self.surfaces={**self.surfaces,**new['surfaces']}
   gone=Counter(tuple(r) for r in note["gone"]);was=Counter(row(r) for r in self.layout);keep=[]
   for r in self.layout:
    k=row(r)
    if gone[k]:gone[k]-=1
    else:keep.append(r)
   self.layout=keep+[r for r in new['layout'] if not was[row(r)]]
 def add(self,folder,pieces):
  s=[np.memmap(folder/f'atlas/city{l}.bin',mode='r',dtype='<f4').reshape(-1,8) for l in (0,1)]
  for k,v in pieces.items():self.pieces[k]=(v,s)
 def parts(self,key,level=0):
  v,s=self.pieces[key];return [(m,s[level][i//32:i//32+n]) for m,i,n in v[str(level)] if n]
 def soft(self,key):
  q=[a[:,:3].reshape(-1,3,3) for m,a in self.parts(key) if m=='moss'];return np.concatenate(q) if q else None
 def drawn(self,key,level=0,skip=()):
  q=[a[:,:3].reshape(-1,3,3) for m,a in self.parts(key,level) if m not in skip];return np.concatenate(q).astype(float) if q else np.zeros((0,3,3))
def check(a):
 """The two checks on the built city with the change laid over it."""
 city=City(a.built,a.changed);made={};rows=[]
 for r in city.layout:
  k=r[0]
  if k in NO_WALK or k not in city.pieces:continue
  if k not in made:
   v=city.pieces[k][0];t,roof=walked.parts([(m,p[:,:3].reshape(-1,3,3)) for m,p in city.parts(k,0)]);made[k]=t,walked.boxes(v.get('hulls') or []),roof,city.soft(k)
  t,s,roof,soft=made[k];rows.append(walked.stand(k,t,s,r,roof,soft))
 home=Path(a.changed or a.built)/'survey/district.json'
 faults=walked.check(rows,walked.doors(json.loads((home if home.is_file() else Path(a.built)/'survey/district.json').read_text())))
 print(*faults,sep='\n');print(len(rows),'things,',len(faults),'faults');return bool(faults)
def shoot(a):
 city=City(a.built,a.changed);views=json.loads(Path(a.views).read_text());names=a.only.split(',') if a.only else list(views);out=Path(a.out).resolve();out.mkdir(parents=True,exist_ok=True)
 stage=out/'.stage';(stage/'atlas').mkdir(parents=True,exist_ok=True);eyes=np.array([views[n][j][:2] for n in names for j in (0,1)],float);pieces={};layout=[]
 with open(stage/'atlas/city0.bin','wb') as f:
  size={}
  for r in city.layout:
   k=r[0]
   if k not in city.pieces:continue
   if k not in size:
    q=[p for _,p in city.parts(k,1)] or [p for _,p in city.parts(k,0)];size[k]=max(np.linalg.norm(p[:,:2],axis=1).max() for p in q) if q else 0
   d=np.linalg.norm(eyes-np.array(r[1:3]),axis=1).min()-size[k]*max(r[6:8]);near=d<a.near
   if d>a.far and k not in NO_WALK:continue
   name=k if near or k in NO_WALK else k+'~far';layout.append([name,*r[1:]])
   if name in pieces:continue
   g=[]
   for m,p in city.parts(k,0 if near else 1):g.append([m,f.tell(),len(p)]);f.write(p.tobytes())
   pieces[name]={'0':g}
 used={m for v in pieces.values() for m,_,_ in v['0']};(stage/'atlas/city.json').write_text(json.dumps(dict(pieces=pieces,layout=layout,surfaces={m:v for m,v in city.surfaces.items() if m in used})))
 (stage/'views.json').write_text(json.dumps({n:views[n] for n in names}))
 subprocess.run(['blender','-b','--factory-startup','--python-exit-code','1','--python',str(ROOT/'tools/look_scene.py'),'--',str(stage),str(city.built),str(out),str(a.spp),str(a.width),str(int(a.grey))],check=True,stdout=open(out/'.log','w'),stderr=subprocess.STDOUT)
 print(*[out/(n+'.jpg') for n in names],sep='\n')
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter);p.add_argument('built');p.add_argument('views',nargs='?');p.add_argument('out',nargs='?');p.add_argument('--changed');p.add_argument('--only');p.add_argument('--check',action='store_true');p.add_argument('--grey',action='store_true')
 p.add_argument('--near',type=float,default=30);p.add_argument('--far',type=float,default=160);p.add_argument('--spp',type=int,default=40);p.add_argument('--width',type=int,default=1400)
 a=p.parse_args();sys.exit(check(a)) if a.check else shoot(a)
