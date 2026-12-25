"""Actual room atlas diagnostic ray stills. No simulated engine lighting claim."""
from pathlib import Path
import json,hashlib,argparse
import thorn_lens
def run(root,mats,out,context,select):
    out.mkdir(parents=True,exist_ok=True)
    show=json.loads((out/'views.json').read_text()) if (out/'views.json').exists() else {}
    jobs=[('HomeThorn_Ulvarys','LedgerShelf',0),('HomeThorn_Ulvarys','ShelfCrown',0),('HomeThorn_Ulvarys','ShelfJoints',0),('HomeThorn_Ulvarys','ShelfBase',0),('HomeThorn_Ulvarys','LedgerShelf',1),('HomeThorn_Riana','LedgerShelf',0)]
    for host,view,level in jobs:
        if select and (host,view,level)!=select:continue
        r=root/host
        room=json.loads((r/'room.json').read_text())
        for grey in (False,True):
            f=out/(host.split('_')[1]+'-'+view+('-mid' if level else '')+('-grey' if grey else '')+'.jpg')
            im,meta=thorn_lens.render(r/'atlas',room['views'][view],1120,level,grey,mats,6,20.,soiled=False,sun_direction=(.39,-.74,.88))
            im.save(f,quality=93,subsampling=0)
            meta.update(image=hashlib.sha256(f.read_bytes()).hexdigest(),kind='daylight material diagnostic, actual complete room atlas; not installed room light',context=context)
            show[f.name]=meta;(out/'views.json').write_text(json.dumps(show,indent=2)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('mats',type=Path);p.add_argument('out',type=Path);p.add_argument('--select',nargs=3);a=p.parse_args()
    run(a.root.resolve(),a.mats.resolve(),a.out.resolve(),'current source room with fixed shelf',(a.select[0],a.select[1],int(a.select[2])) if a.select else None)
