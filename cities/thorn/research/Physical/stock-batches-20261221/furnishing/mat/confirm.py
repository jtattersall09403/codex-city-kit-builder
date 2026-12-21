"""Use the original camera and every original pixel on a replacement atlas."""
import argparse
import json
from pathlib import Path
from collections import Counter
import numpy as np
import thorn_lens as lens
from reverse import rear_seam


def confirm(root,prior):
    atlas=root/'stock/HomeThorn_Canal25/atlas'
    before=json.loads(prior.read_bytes())
    camera=before['camera']
    assert lens.digest(Path(lens.__file__))==camera['renderer']
    eye,aim,focal=camera['view']
    eye,aim=np.asarray(eye,'f'),np.asarray(aim,'f')
    width,height=camera['width'],camera['height']
    rays=lens.camera(eye,aim,focal,width,height)
    old=np.array([y*width+x for row in before['triangles'].values() for x,y in row['pixels']])
    assert len(np.unique(old))==len(old)==camera['reverse']
    result=dict(prior=lens.digest(prior),camera=camera['view'],width=width,height=height,
                renderer=camera['renderer'],frustumPaddingMetres=20,levels={})
    for level in (0,1):
        scene,objects,tags,info=lens.scene_at(atlas,level,eye,aim,focal,20.)
        h=scene.run(np.tile(eye,(len(rays),1)),rays,output=1)
        keep=h['geomID']>=0
        facing=np.sum(lens.unit(h['Ng'][keep])*rays[keep],axis=1)
        hits=np.flatnonzero(keep)[facing>0]
        assert len(hits)==lens.pixels(tags,h,keep,rays)[-1]
        edges=[rear_seam(tags,y) for y in (-2.05,-1.15)]
        aligned=all(e['knotsZY']['cord']==e['knotsZY']['lozenge'] for e in edges)
        info.update(covered=int(sum(keep)),reverse=len(hits),seams=edges,
                    matchingReturns=aligned,priorHitMaterials=Counter(tags[g][0] if g>=0 else 'sky' for g in h['geomID'][old]),
                    priorStillReverse=len(np.intersect1d(old,hits)),
                    reversedPixels=[[int(i%width),int(i//width)] for i in hits])
        print(level,root.name,len(hits),aligned,info['priorHitMaterials'],flush=True)
        result['levels'][str(level)]=info
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for name in ('root','prior','out'):
        p.add_argument(name,type=Path)
    a=p.parse_args()
    result=confirm(a.root,a.prior)
    a.out.write_text(json.dumps(result,indent=1)+'\n')
    for row in result['levels'].values():
        assert row['matchingReturns'] and row['reverse']==0 and row['covered']==result['width']*result['height']
