"""Independent radial wall enclosure check of mostly concealed basin stock."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import numpy as np
import roomkit,roomcheck
from probe_overflow import factory,MATS,digest,triangles,scene,hits
import market_overflow as o
p=o.Plan();out=Path(__file__).parent/'results'
C=np.array([p.x,p.y])
with TemporaryDirectory() as d:
    d=Path(d);lib,rows,_=factory(p,integrated=False)
    city,counts=roomkit.bake(d,lib,rows,roomkit.read(MATS/'index.json'),interior=False)
    atlas=d/'atlas';r=json.loads((out/'coupon.json').read_text())
    assert {k:digest(atlas/k) for k in r['atlas']}==r['atlas']
    # 1440 radial rays at each of 6 heights. Start just outside the central piers.
    a=np.linspace(0,2*np.pi,1440,endpoint=False);xy=np.column_stack((np.cos(a),np.sin(a)))
    start=C+xy*1.46;dirs=np.column_stack((xy,np.zeros(len(xy))))
    result=dict(atlas=r['atlas'],radialOrigin_m=1.46,raysPerLevel=1440,streams={})
    for label,tri in [('near',triangles(atlas,city,0)),('mid',triangles(atlas,city,1)),('collision',roomcheck.geometry(atlas,city,'collision'))]:
        sc,mesh=scene(tri);checks={}
        for z in (.20,.35,.39,.418,.431,.48):
            d=hits(sc,np.column_stack((start,np.full(len(a),z))),dirs);blocked=np.flatnonzero(d>1.04) # absolute outer radius 2.50m
            checks[str(z)]=dict(escapeBeyond2_5m=len(blocked),sampleDegrees=(a[blocked][:24]*180/np.pi).round(2).tolist(),max_m=float(np.minimum(d,10).max()))
        result['streams'][label]=checks
    (out/'seal.json').write_text(json.dumps(result,indent=1)+'\n')
    print(json.dumps(result,indent=1))
