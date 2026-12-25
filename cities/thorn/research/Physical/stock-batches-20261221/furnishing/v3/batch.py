import json,sys,math
from pathlib import Path
import roomkit,dres_fittings,dres_ledger_shelf,dres_tally,wall_stock
root=Path(sys.argv[1])
meta=json.loads(Path('kits/materials/scales.json').read_bytes())
def bench(f):
    f.box('dreslime',0,.105,1.52,7.2,.21,3.04,0,True,as_course=False)
    f.box('patina',0,-1.3,-.08,7.2,3,.16,.004,True,as_course=False)
lib={'Stand':bench}
for mod in (wall_stock,dres_fittings,dres_ledger_shelf,dres_tally):
    lib.update(mod.makers())
layout=[]
def put(k,x,y,z,a=0):
    layout.append([k,x,y,z,a,str(len(layout)),1,1,1])
put('Stand',0,0,0)
for i,key in enumerate(wall_stock.WIDTH):
    put(key,(i%3-1)*2.21,0,[2.15,2.15,2.15,.81,.78,.286][i])
put('Stand',10,0,0)
for x,k in zip([7.7,10,12.3],dres_ledger_shelf.SIZES):put(k,x,-.27,0)
put('Stand',20,0,0)
for x,k in zip([18.6,21.4],dres_fittings.SIZES):put(k,x,-.85,0)
put(dres_tally.KEY,20,0,1.4,math.pi)
model,c=roomkit.bake(root,lib,layout,meta)
print(c,flush=True)
views={k:[[x+.58,-6.1,1.69],[x,-.23,1.39],28] for x,k in [(0,'Walls'),(10,'Shelves'),(20,'Counters')]}
views['Side']=[[3.9,-3.2,1.79],[.17,0,1.4],23]
(root/'views.json').write_text(json.dumps(views,indent=2)+'\n')
