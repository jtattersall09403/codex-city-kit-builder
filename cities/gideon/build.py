from kit import *
import csv,sys
lib={'Curtain':curtain,'Throat':lambda f:curtain(f,True),'Belvedere':lambda f:tower(f,design='delta'),'Bastion':lambda f:tower(f,False,design='delta'),'Standard':flag,'Creeper':garland}
import paving
lib.update(Causeway=paving.causeway)
import streets
streets.library(lib)
scene=[]
def put(k,x,y,z=0,a=0,section='North',sx=1,sy=1,sz=1):
 if k in ['Creeper','Ivy']:
  # Uniform game scale plus four reusable silhouettes. No per-instance re-export.
  aspect=min([.61,1.,1.56,2.35],key=lambda b:abs(b-sz/sx))
  sz=round(sx*aspect,5);sy=sx
 scene.append([k,x,y,z,a,section,sx,sy,sz])
def test():
 put('Throat',0,0)
 lib['Datum']=paving.gauge
 put('Datum',1.375,-1.72)
 for j in range(8):put('Causeway',0,-3-j*4)
 for x in [-2.6,2.6,-8.7,8.31,-5.72]:
  put('Creeper',x,-1.91 if abs(x)<3 else -2.994,12.37 if abs(x)<3 else 11.94,0,'North',.71,1,1.35 if x<0 else .87)
 for s in [-1,1]:
  put('Belvedere',7.27*s,0);put('Standard',7.27*s,-2.882,10.91)
  for i in range(4):
   put('Curtain',(12.71+i*6.4)*s,0)
   put('Creeper',(10.86+i*6.4)*s,-1.415,9.052,0,'North',1,1,1+.5*i)
 lib['Approach']=lambda f:f.box('glaze',0,-.3,-.975,100,100,.03)
 put('Approach',0,0)
def fit_defences(k,f):
 if k in ('Belvedere','Throat','Bastion','Curtain'):
  # Add courses through the shaft, leaving door, bases, arch and roof detail undistorted
  stretch={'Throat':3.11,'Curtain':2.18}.get(k,2.25)
  def raiseZ(z):return z+stretch*np.clip((z-2.46)/(4.94 if k in ("Bastion","Belvedere") else .77),0,1)
  for faces in f.faces.values():
   for xyz,q,shift in faces:
    xyz[:,2]=raiseZ(xyz[:,2])
    if k=='Throat':xyz[:,0]*=1.228
    if np.ptp(xyz[:,2])>1.3 and np.ptp(q[:,2])>.1:q[:,2]*=np.ptp(xyz[:,2])/np.ptp(q[:,2])
  for hull in f.hulls:
   lo,hi=raiseZ(hull[2]-hull[5]/2),raiseZ(hull[2]+hull[5]/2)
   if k=="Throat":hull[0]*=1.228;hull[3]*=1.228
   hull[2],hull[5]=(lo+hi)/2,hi-lo
def bake():
 import leaf_transfer
 with leaf_transfer.construction(json.loads(Path('materials/index.json').read_bytes())) as meta:
  return _bake(meta)
def _bake(meta):
 missing={r[0] for r in scene}-set(lib)
 if missing:raise ValueError('undefined parts '+str(missing))
 if 'Land' not in lib:meta.pop('silt',None)
 options=Path('plans/finishes.json')
 finishes=json.loads(options.read_bytes()) if options.exists() and 'Land' in lib else {}
 if finishes:
  import finish_choice
  finishes=finish_choice.validate(finishes,lib,meta)
 index={};rows=[];root=Path('atlas');reduction={}
 for level in [0,1]:
  with open(root/f'city{level}.bin','wb') as stream:
   for k,fn in lib.items():
    f=Fabric(k,level);fn(f)
    fit_defences(k,f)
    out=f.pack(meta)
    if finishes:
     import finish_choice
     out=finish_choice.apply(k,out,finishes)
    if f.reduction:reduction[k]=f.reduction
    groups=[]
    for m,data in out.items():
     assert np.isfinite(data).all(), (k,m)
     groups.append([m,stream.tell(),len(data)])
     stream.write(data.tobytes())
    index.setdefault(k,{})[str(level)]=groups
    n=sum(g[-1] for g in groups)//3
    if not level:
     index[k].update(hulls=f.hulls,sockets=f.sockets)
     rows.append([k,n,len(groups),len(f.hulls),sum(1 for p in scene if p[0]==k)])
    else:rows[list(lib).index(k)].append(n)
 if 'Land' in lib and 'DrainSlot' in lib:
  import ground_dress
  from collections import Counter
  ground_dress.place(scene,index,root/'city0.bin')
  counts=Counter(r[0] for r in scene)
  for row in rows:row[4]=counts[row[0]]
 Path("survey/burial.json").write_text(json.dumps(reduction,indent=1))
 with open('inventory.csv','w') as w:
  t=csv.writer(w);t.writerow(['key','near','materials','proxies','count','far']);t.writerows(rows)
 import finish
 # Include logical carrier finishes for the district and linked rooms.
 meta.update(finish.surfaces(meta,[m for m in finish.STAINS if finish.substrate(m) in meta]))
 (root/'city.json').write_text(json.dumps(dict(pieces=index,layout=scene,surfaces=meta),separators=(',',':')))
 print(len(scene),'instances',sum(r[1]*r[4] for r in rows),'near tris')
if __name__=='__main__':
 import os,leaf_transfer
 if leaf_transfer.requested() and os.getenv('PROJECT_SITE')!='1':leaf_transfer.prepare()
 if 'row' in sys.argv:
  test()
  for x in [-3.2,0,3.2]:
   put('brickentry' if x==0 else 'bricklight',x,-7,0)
   put('plasterlight',x,-7,3.4)
  put('Leaf',0,-6.897);put('Hip3x2',0,-3.8,6.8);put('Chimney',2.76,-4,7)
 elif 'test' in sys.argv:test()
 else:
  from district import build
  build(lib,put)
 # Back up the old placement table for any fitted rooms. Door numbers
 # can drift on an unrelated insertion even if the opening never moved.
 from pathlib import Path
 linked='row' not in sys.argv and 'test' not in sys.argv and Path('atlas/rooms/index.json').is_file()
 if linked:
  import relink
  import os
  game=os.environ.get('ROOM_EXPORT')
  current=Path('atlas/city.json')
  former=Path('Review/before-rebuild.json')
  former.parent.mkdir(exist_ok=True)
  relink.relink(current,current,game=game)
  former.write_bytes(current.read_bytes())
 bake()
 if linked:
  print(relink.relink(former,current,game=game,apply=True))
  # Reissue the door schedule with the updated layout before validating.
  import subprocess
  subprocess.run([sys.executable,'src/interiors.py'],check=True)
  relink.relink(current,current,game=game)
