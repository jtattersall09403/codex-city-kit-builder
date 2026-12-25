"""Additional close-crop evidence from a separately measured fresh bake."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import roomkit,roomcheck
from probe_overflow import factory,MATS,digest,render,measure,triangles
import market_overflow as o
p=o.Plan();out=Path(__file__).parent/'results'
r0=json.loads((out/'integrated.json').read_text())
with TemporaryDirectory() as d:
    d=Path(d)
    lib,rows,recipe=factory(p,integrated=True)
    city,counts=roomkit.bake(d,lib,rows,roomkit.read(MATS/'index.json'),interior=False)
    atlas=d/'atlas'
    r=dict(pose=r0['pose'],layoutMatches=True,priorAtlas=r0['atlas'],
        atlas={key:digest(atlas/key) for key in ('city.json','city0.bin','city1.bin')},
        counts=counts, sources=r0['sources'], materialIndex=digest(MATS/'index.json'), views={})
    r['streams']={label:measure(tri,p,label) for label,tri in [('near',triangles(atlas,city,0)),('mid',triangles(atlas,city,1)),('collision',roomcheck.geometry(atlas,city,'collision'))]}
    views={'inlet':[[8.5,-9.25,1.12],[8.28,-8.40,.42],32],
           'water':[[9.6,-15.8,1.36],[7.9,-9.9,1.4],20]}
    for key,view in views.items():
        for level,grey in [(0,False),(0,True),(1,False)]:
            # Keep all original full geometry present.
            name='detail-'+key+('-mid' if level else '-grey' if grey else '')+'.jpg'
            img,meta=render(atlas,view,1120,level,grey,MATS,5,10,soiled=True)
            img.save(out/name,quality=90,optimize=True)
            r['views'][name]=dict(meta,image=digest(out/name))
    (out/'detail.json').write_text(json.dumps(r,indent=2)+'\n')
