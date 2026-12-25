"""Run from the prepared legacy work/Thorn, with src on PYTHONPATH."""
from pathlib import Path
import json,sys,gc,time,functools
import numpy as np
import thorn_lens as t
from collections import defaultdict
out=Path(__file__).resolve().parent
views=json.loads(Path('survey/views.json').read_text())
views['Merchants']=[[-47.4,-81.4,1.66],[-50.2,-90.3,3.1],17]
views['SouthCloser']=[[-27,-230,84],[-59,-81,2],26]
views['Dock']=[[84,-96,20],[59,-57,2],30]
views['Keep']=[[-108,-100,23],[-48,-55,3],27]
views['BridgeView']=[[44,-103,22],[9,-67,3],23]
atlas=Path('atlas')
model=json.loads((atlas/'city.json').read_bytes())
maps=out/'maps'
packed=out/'grouped'
packed.mkdir(exist_ok=True)
meta={'sourceAtlas':t.digest(atlas/'city.json'),'sourceMesh':t.digest(atlas/'city1.bin'),
      'placements':len(model['layout']),'survey':t.digest(Path('survey/views.json')),
      'method':'World-space mid cut grouped by material. All placements included. No geometry reduction.',
      'groupingScript': t.digest(Path(__file__))}
# Group matching materials in world coordinates, applying inverse transpose
# to normals. Source UVs and triangle winding are unchanged.
src=np.memmap(atlas/'city1.bin',mode='r',dtype='<f4').reshape(-1,8)
groups=defaultdict(list)
for name,x,y,z,a,*rest in model['layout']:
    s=np.asarray(rest[1:4] or [1,1,1],dtype='f')
    R=t.frame(a).astype('f')
    p=np.asarray([x,y,z],dtype='f')
    assert min(s)>0
    for mat,i,n in model['pieces'][name]['1']:
        if n:
            q=src[i//32:i//32+n].copy()
            q[:,:3]=q[:,:3]@(R*s).T+p
            q[:,3:6]=q[:,3:6]@(R/s).T
            groups[mat].append(q)
parts=[]
with (packed/'city1.bin').open('wb') as stream:
    for mat in list(groups):
        v=np.concatenate(groups.pop(mat))
        parts.append([mat,stream.tell(),len(v)])
        v.tofile(stream)
assert sum(n for m,i,n in parts)==1207213*3
(packed/'city.json').write_text(json.dumps({'pieces':{'Legacy':{'1':parts}},'layout':[['Legacy',0,0,0,0,'legacy',1,1,1]]}))
print('built',flush=True)
scene=t.scene_at(packed,1,np.array([0,0,100.]),np.zeros(3),30,1000.)
def cached(*args,**opts):
    return *scene[:3],dict(scene[3])
t.scene_at=cached
for name in sys.argv[1:]:
    for grey in (False,True):
        started=time.monotonic()
        im=out/(name+('-grey' if grey else '')+'-full.jpg')
        frame,report=t.render(packed,views[name],800 if name!='South' else 960,1,grey,maps,2,1000.,-1.5)
        assert report['triangles']==1207213
        frame.save(im,quality=95,subsampling=0)
        report.update(meta,image=t.digest(im),surveyKey=name,subject='Compact legacy city and low-ground fort before the district redesign',cameraOrigin='survey/views.json' if name in json.loads(Path('survey/views.json').read_text()) else 'sweep.py custom survey in legacy metres',cut='forced mid',gameCapture=False)
        im.with_suffix('.json').write_text(json.dumps(report,indent=1)+'\n')
        print(im,report['covered'],report['missing'],round(time.monotonic()-started,2),flush=True)
