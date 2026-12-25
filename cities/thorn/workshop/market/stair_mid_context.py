"""Actual combined market approach; only civic stair stock is replaced for mid proof."""
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse,json
import roomkit
from stair_mid_review import digest, load, mid
import market_cistern as mc
import widen_build as w
import sheltered_review as s
import link_cap_review as cap
def capture(out,source,link):
    out.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory() as temp:
        root=Path(temp)
        factor=s.load(Path('kits/thornmarsh/dres_bay.py'))
        lib,rows,ends,recipe,_=cap.build(factor,cap.load_link(link),capped=True)
        lib['TsonacCistern']=mc.cistern_carved
        lib['Flight']=load(source).flight
        city,counts=roomkit.bake(root,lib,rows,roomkit.read(w.MATS/'index.json'),interior=False)
        atlas=root/'atlas'; result=dict(counts=counts,atlasHashes={k:digest(atlas/k) for k in ('city.json','city0.bin','city1.bin')},views={})
        view=w.VIEWS['corner']
        for level,grey in [(0,False),(0,True),(1,False),(1,True)]:
            file='street'+('-mid' if level else '')+('-grey' if grey else '')+'.jpg'
            pic,meta=w.thorn_lens.render(atlas,view,1120,level,grey,w.MATS,6,26.,soiled=True,sun_direction=(.39,-.74,.88))
            assert not meta['missing'];pic.save(out/file,quality=89,optimize=True)
            result['views'][file]=dict(meta,image=digest(out/file))
            print(file,meta['covered'],meta['reverse'],meta['missing'],flush=True)
        (out/'context.json').write_text(json.dumps(result,indent=1,allow_nan=False)+'\n')
        print(counts,result['atlasHashes'],flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--src',type=Path,required=True);p.add_argument('--link',type=Path,required=True)
    a=p.parse_args();capture(a.out,a.src,a.link)
