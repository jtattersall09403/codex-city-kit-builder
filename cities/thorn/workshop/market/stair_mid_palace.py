"""Reuse the palace stock as a held-back stair-bearing context; no edit."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json,sys,argparse
import thorn_lens
from stair_mid_review import digest,MATS,load
import palace_review
def capture(src,out):
    out.mkdir(parents=True,exist_ok=True)
    palace_review.flight=load(src).flight
    with TemporaryDirectory() as temp:
        root=Path(temp);city,counts=palace_review.build(root)
        atlas=root/'atlas'; result=dict(counts=counts,mesh={k:digest(atlas/k) for k in ('city.json','city0.bin','city1.bin')},views={})
        # Same near/grey and forced mid view as original palace stair study.
        view=[[-1.8,-18.4,-1.325],[-.9,-11.6,1.1],19.]
        for lev,grey in [(0,False),(0,True),(1,False),(1,True)]:
            file='palace'+('-mid' if lev else '')+('-grey' if grey else '')+'.jpg'
            pic,meta=thorn_lens.render(atlas,view,1120,lev,grey,MATS,6,26.,soiled=True,sun_direction=(.39,-.74,.88))
            assert not meta['missing'];pic.save(out/file,quality=89,optimize=True)
            result['views'][file]=dict(meta,image=digest(out/file)); print(file,meta['covered'],meta['reverse'],meta['missing'],flush=True)
        (out/'palace-context.json').write_text(json.dumps(result,indent=1,allow_nan=False)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--src',type=Path,required=True)
    a=p.parse_args();capture(a.src,a.out)
