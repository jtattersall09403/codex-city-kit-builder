"""Assemble four freestanding game meshes as frontages, measuring shared x datums."""
import json
from itertools import product
from pathlib import Path
from test_dres_blade import Fabric,build,stations,WIDTHS
import numpy as np
import os
os.environ.update(KEEP_BURIED='1',MASTER='',SURFACE_DETAIL='assembly')
meta=json.loads(Path('kits/materials/scales.json').read_bytes())

def faces(w,canted,lod):
    f=Fabric(('BladeNarrow' if w==3.2 else 'BladeStandard')+('Cant' if canted else ''),lod,profile='game')
    build(f,w,canted=canted)
    mesh=f.pack(meta)
    report={}
    for name,mat,ys,zs in [('wall','dresochre',[.024,.15,.29],np.linspace(.09,3.78,24)),
                           ('plate','oak',[-.32,-.14,.087,.25],[3.844,3.915,3.973]),
                           ('base','basalt',[-.067,-.033],[.08,.19,.31])]:
        # x-intersections through each section, clear of the beveled corners.
        tri=mesh[mat][:,[1,2,0]].astype(float).reshape(-1,3,3)
        pairs=[]
        for y,z in product(ys,zs):
            hits=stations(tri,y,z)
            if not len(hits):raise ValueError((f.key,name,y,z))
            pairs.append([hits[0]+w/2,hits[-1]-w/2])
        report[name]=np.array(pairs)*1000
    return report,dict(key=f.key,width=w,rawTriangles=sum(len(v)//3 for v in mesh.values()),materials=sorted(mesh),boxes=len(f.hulls))

for cut in (0,1):
    stock=[faces(w,c,cut) for w,c in product(WIDTHS,[False,True])]
    errors={}
    for material in ['wall','plate','base']:
        gaps=np.array([b[material][:,0]-a[material][:,1] for (a,_),(b,_) in product(stock,stock)])
        errors[material]=dict(probes=gaps.size,minMM=float(gaps.min()),maxMM=float(gaps.max()))
        assert np.max(abs(gaps))<.01
    print(json.dumps(dict(level=cut,profiles=[d for _,d in stock],combinedLength=sum(d['width'] for _,d in stock),
                         combinedRawTriangles=sum(d['rawTriangles'] for _,d in stock),pairs=16,seams=errors)),flush=True)
