"""Export only what a change to a city's own code changed, without a whole rebuild.

    cd <a copy of work/<City>'s src, survey and plans, its materials linked> && \\
    PYTHONPATH=<work>/project python <repo>/tools/changed.py <the built work/<City>> [PIECE,PIECE*...]

The street plan is composed again with the changed `src` (a few minutes), each ground, lane and new piece is made and
compared byte for byte with the built atlas, collision included, and only what differs is written: models in `Data`, and `changed.json` =
{whole: every piece was compared, made: [models], gone: [placements], new: [placements, `of` the joined model it stood in], loose: [...]}. Drains, covers and lamps bedded on the paving are
placed later in a whole build; `loose` lists every thing that stands where the ground moved, to be looked at.
KIT_LEAFCARDS=1 makes the leaves see-through cards on one sheet; paint it once first, in <the built city>: python src/leaf_transfer.py
Name the pieces whose own code you changed (Hip*,WindowA): the streets, the yards and whatever is new are always compared."""
import fnmatch,json,os,sys,time
from collections import Counter
from pathlib import Path
import numpy as np
built=Path(sys.argv[1]).resolve();here=Path.cwd();sys.path.insert(0,str(here/'src'));ASK=[p for a in sys.argv[2:] for p in a.split(',')];sys.argv=['build.py']
os.environ.setdefault('NIF_WRITER',str(built.parent/'scratch/nifwrite'))
LATER=('DrainShell','CoverRound','DrainSlot','CoverGrid','WallLamp','StoneSeat','RubPost','RubStone','RingBitt','QuayScupper')
def main():
 t=time.time()
 import build,finish,finish_choice
 from district import build as compose
 from kit import Fabric
 lib,scene=build.lib,build.scene;compose(lib,build.put)
 print('composed',round(time.time()-t),'s',flush=True)
 import leaf_transfer
 with leaf_transfer.construction(json.loads(Path('materials/index.json').read_bytes())) as meta:write(t,build,finish,finish_choice,Fabric,lib,scene,dict(meta))
def write(t,build,finish,finish_choice,Fabric,lib,scene,meta):
 old=json.loads((built/'atlas/city.json').read_bytes())
 finishes=finish_choice.validate(json.loads(Path('plans/finishes.json').read_bytes()),lib,meta)
 row=lambda r:(r[0],*[round(float(v),3) for v in (*r[1:5],*r[6:9])],r[5])
 index={};[index.setdefault(row(r),[]).append(i) for i,r in enumerate(old['layout'])]
 # A transfer joins near pieces into one model (pack.py, its groups in survey/groups.json). A joined model cannot take
 # one member's change, so it goes and its members stand as pieces of their own.
 f=built/'survey/groups.json';packs=[g for g in json.loads(f.read_bytes()) if len(g)>1] if f.exists() else []
 was,now=Counter(map(row,old['layout'])),Counter(map(row,scene))
 gone=[r for r in (was-now).elements() if r[0] not in LATER];new=set((now-was).elements())
 away={i for r in was-now if r[0] not in LATER for i in index[r]}
 keys={r[0] for r in new}|{k for k in lib if k.startswith(('Yard','Lane'))}|{'Land'}&set(lib)      # the soil is never a model, but pictures and checks need it
 keys|={k for k in lib if any(fnmatch.fnmatchcase(k,p) for p in ASK)}
 stream={l:np.memmap(built/f'atlas/city{l}.bin',mode='r',dtype='u1') for l in (0,1)}
 out={l:open(f'atlas/city{l}.bin','wb') for l in (0,1)};pieces={};made=[]
 def piece(k):
  info={};same=k in old['pieces']
  for l in (0,1):
   f=Fabric(k,l);lib[k](f);build.fit_defences(k,f);packed=finish_choice.apply(k,f.pack(meta),finishes);groups=[]
   for m,data in packed.items():
    groups.append([m,out[l].tell(),len(data)]);out[l].write(data.tobytes())
   if same:same=[(m,stream[l][i:i+n*32].tobytes()) for m,i,n in old['pieces'][k][str(l)]]==[(m,d.tobytes()) for m,d in packed.items()]
   info[str(l)]=groups
   if not l:f0=f
   if not l:info.update(hulls=f.hulls,sockets=f.sockets)
  if same:same=np.array_equal(np.round(np.reshape(old['pieces'][k].get('hulls') or [],(-1,15)),4),np.round(np.reshape(f0.hulls or [],(-1,15)).astype(float),4))
  if not same:made.append(k)
  pieces[k]=info
 for k in sorted(keys):piece(k)
 apart=[g for g in packs if any(i in away or old['layout'][i][0] in made for i in g)];members={}
 inside=Counter(row(old['layout'][i]) for g in apart for i in g if i in away);gone=list((Counter(gone)-inside).elements())
 for g in apart:
  R=[old['layout'][i] for i in g];x,y,z=np.mean([r[1:4] for r in R],axis=0)
  gone.append(('Fixed',float(x),float(y),float(z),R[0][4],1,1,1,R[0][5]))
  members.update({row(r):[float(x),float(y),float(z)] for i,r in zip(g,R) if i not in away})
 for k in sorted({r[0] for r in members}-pieces.keys()):piece(k)
 for f in out.values():f.close()
 meta.update(finish.surfaces(meta,[m for m in finish.STAINS if finish.substrate(m) in meta]))
 # what a whole build places later is not in the street plan composed here: its rows are the built city's own
 layout=[r for r in (*scene,*(r for r in old['layout'] if r[0] in LATER and row(r) not in now)) if r[0] in made or (row(r) in new or row(r) in members)]
 Path('atlas/city.json').write_text(json.dumps(dict(pieces=pieces,layout=layout,surfaces=meta),default=float))
 import export
 variants,refs=export.plan();wanted={r['mesh'] for r in refs};done=[];empty=set()
 for name,(k,s,preset) in variants.items():
  if name in wanted:
   for l in (0,1):
    if export.bake(k,s,l,preset):done.append(name+('_lod_0' if l else ''))
    elif not l:empty.add(name)               # a piece that came to no faces: no model, so no placement
 # The soil and the water are in the layout and never become a model, so a reference is matched to the rows that do.
 fresh=[{**r,'of':members.get(row(q))} for r,q in zip(refs,[q for q in layout if q[0] not in export.reservations.NO_MESH],strict=True) if (row(q) in new or row(q) in members) and r['mesh'] not in empty]
 a,b=np.load(built/'survey/height.npy'),np.load('survey/height.npy');moved=np.abs(b-a)>.05
 from land import x0,y1
 at=lambda r:(round((y1-r[2])*2),round((r[1]-x0)*2))
 loose=[r for r in old['layout'] if all(0<=i<n for i,n in zip(at(r),a.shape)) and moved[at(r)]]
 Path('changed.json').write_text(json.dumps(dict(whole='*' in ASK,made=done,changed=made,gone=gone,new=fresh,loose=loose),indent=1,default=float))
 print(len(keys),'pieces compared,',len(made),'differ:',' '.join(made))
 print(len(apart),'joined models taken apart into',len(members),'pieces')
 print(len(done),'models written,',len(gone),'placements gone,',len(fresh),'new,',len(loose),'things where the ground moved,',round(time.time()-t),'s')
main()
