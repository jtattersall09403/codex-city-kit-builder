"""Front coverage of vent jambs and throat wall on actual packed NIFs."""
from read import packcheck, cast, digest
from pathlib import Path
import numpy as np,json,sys
for p in sorted(Path(sys.argv[1]).glob('*/*Blade*.nif')):
    a,b=(1.482,.066) if 'Narrow' in p.name else (1.79,.079)
    m,c,_=packcheck.decode(p)
    t=np.concatenate([v['xyz'].astype(float).reshape(-1,3,3)/70 for v in m.values()])[:,:,[0,2,1]]
    x=np.array([s*(k+i*.0005) for s in (-1,1) for k in (.844,a-b,a+b) for i in range(-16,17)])
    q=np.stack(np.meshgrid(x,np.linspace(.4,3.80,341)),-1).reshape(-1,2)
    # Group by seam to skip unconnected triangles.
    rows=[]
    for col in x.reshape(-1,33):
        points=q[(q[:,0]>=min(col))&(q[:,0]<=max(col))]
        _,front=cast(t,points,-1.)
        late=front>.13
        holes=~np.isfinite(front)
        def span(mask):
            v=points[mask]-[col[16],0]
            return [v.min(0).tolist(),v.max(0).tolist()] if len(v) else []
        rows.append(dict(x=col[16],samples=len(points),late=int(late.sum()),hole=int(holes.sum()),lateDXZ=span(late),holeDXZ=span(holes)))
    print(json.dumps(dict(file=p.name,sha=digest(p),samples=len(q),rows=rows),allow_nan=False),flush=True)
