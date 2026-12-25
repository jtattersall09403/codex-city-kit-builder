from pathlib import Path
from functools import partial
import json,sys
import roomkit,dres_blade,reed_eave,velothi_return
def deck(f):
    f.box('patina',0,0,-.08,16,6,.16,.008,True,as_course=False)
lib={'Platform':deck}
base=Path(sys.argv[1])
meta=json.loads(Path('kits/materials/scales.json').read_bytes())
for w,s in [(4.,'Standard'),(3.2,'Narrow')]:
    out=base/('Narrow34' if s=='Narrow' else s)
    layout=[['Platform',0,0,0,0,'floor',1,1,1]]
    for key,mod,x in [('Blade',dres_blade,-w-.9),('Reed',reed_eave,0),('Portal',velothi_return,w+.9)]:
        lib[key+s]=partial(mod.build,width=max(3.4,w) if key=='Portal' else w,**({'canted': True} if key=='Blade' and w==3.2 else {}))
        layout.append([key+s,x,0,0,0,key,1,1,1])
    model,counts=roomkit.bake(out,lib,layout,meta,interior=False)
    print(out,counts,flush=True)
    views={'Line':[[0,-13.8,3.4],[0,0,1.95],31],'Back':[[4.,11,4.6],[0,0,1.9],21]}
    for key,x,*_ in layout[1:]:
        views[key]=[[x+1.55,-6.4,1.59],[x,-.1,1.975],34]
    (out/'views.json').write_text(json.dumps(views,indent=2)+'\n')
