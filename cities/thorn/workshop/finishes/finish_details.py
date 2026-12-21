"""Supplement the city sweeps with the lightly sampled materials in local frames."""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np

import finish_views as view

DETAILS = {
    'Cabin': ([4.1,.3,1.7],[1.55,1.89,1.39],28),
    'WatchWherry': ([3.14,-1.46,1.35],[3.47,0,1.04],53),
    'MothPell': ([1.14,-1.34,1.8],[0,0,1.1],40),
    'Belvedere': ([5,-7,18.5],[1.5,-2,15.7],45),
    'ThornStook': ([1.2,-2.6,1.55],[0,0,1.03],41),
}


def run(scratch, out):
    out.mkdir(parents=True,exist_ok=False)
    atlas=Path('atlas')
    source=atlas/'city.json'
    original=json.loads(source.read_bytes())
    receipt={}
    with TemporaryDirectory() as tmp:
        folder=Path(tmp)
        for cut in (0,1):
            name=f'city{cut}.bin'
            (folder/name).symlink_to((atlas/name).resolve())
        for i,(key,pose) in enumerate(DETAILS.items()):
            data=dict(layout=[[key,0,0,0,0,key]],pieces={key:original['pieces'][key]})
            (folder/'city.json').write_text(json.dumps(data))
            for cut in (0,1):
                tag=f'details-{i}-{cut}'
                info,groups,attrs=view.shot(folder,pose,cut)
                info.update(host=key,source=view.lens.digest(source))
                receipt[tag]=info
                np.savez(out/(tag+'.npz'),**attrs,**{'mat_'+k:v for k,v in groups.items()})
                print(tag,key,info['materials'],flush=True)
    # Follow the actual named roof stocks. Older atlases used clay and umber
    # at distance. The paired tower now keeps its fired and smoked substrates.
    roof=receipt['details-3-1']['materials']
    tiles=('clay','umber') if 'clay' in roof else ('fired','smoked')
    if any(roof.get(k,0)<1000 for k in tiles):
        raise ValueError(('Belvedere coverage',roof))
    counts={k:sum(v['materials'].get(k,0) for v in receipt.values())
            for k in ('glaze','lozenge',*tiles,'straw')}
    if min(counts.values())<1000:
        raise ValueError(counts)
    (out/'views.json').write_text(json.dumps(receipt,sort_keys=True)+'\n')
    view.paint(out,scratch/'Data/textures/Argonia/Gideon',(0,1))
    with patch.dict(view.GROUPS,{'details':list(DETAILS)},clear=True):
        view.assemble(out,scratch)
    result=json.loads((out/'sweep.json').read_bytes())
    result.update(driver=view.lens.digest(Path(__file__)),counts=counts)
    (out/'details.json').write_text(json.dumps(result,sort_keys=True)+'\n')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('scratch',type=Path)
    cli.add_argument('out',type=Path)
    args=cli.parse_args()
    run(args.scratch,args.out)
