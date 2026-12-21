"""Bind the 2046c03 export control to the reduced awning and recoloured towers."""
import argparse
import json
from pathlib import Path

import numpy as np
from finish_fit import pack,batch
from thorn_lens import digest


def check(old,atlas,baseline,receipt):
    before,x=pack(old)
    after,y=pack(atlas)
    if before['layout']!=after['layout'] or before['pieces'].keys()!=after['pieces'].keys():
        raise ValueError('Different instances')
    if digest(old/'city0.bin')!=digest(atlas/'city0.bin'):
        raise ValueError('Near changes')
    changed={}
    for k,p in before['pieces'].items():
        q=after['pieces'][k]
        if any(p[name]!=q[name] for name in ('hulls','sockets','0')):
            raise ValueError(('Registration',k))
        u,v=batch(p,1,x),batch(q,1,y)
        for m in sorted(u.keys()|v.keys()):
            a,b=u.get(m,[]),v.get(m,[])
            if np.array_equal(a,b):
                continue
            if k not in ('GrainSale','Belvedere'):
                raise ValueError(('Other batch',k,m))
            if k=='GrainSale' and m not in ('madder','wicker'):
                raise ValueError(('Stall frame',m))
            changed[k+'/'+m]=[len(a),len(b)]
    files={f.relative_to(baseline).as_posix():digest(f)
           for f in baseline.glob('*/Data/meshes/Argonia/Gideon/*.nif')}
    current=json.loads(receipt.read_bytes())
    final={k+'/Data/meshes/Argonia/Gideon/'+n:h for k,row in current['scopes'].items()
           for n,h in row['files'].items()}
    if files.keys()!=final.keys():
        raise ValueError('NIF inventory changed')
    delta={k:[h,final[k]] for k,h in sorted(files.items()) if h!=final[k]}
    if set(delta)!={'Exterior/Data/meshes/Argonia/Gideon/ARGGid'+k+'_lod_0.nif'
                    for k in ('Belvedere','GrainSale')}:
        raise ValueError('Unexpected NIF delta')
    return dict(script=digest(Path(__file__)),receipt=digest(receipt),near=digest(atlas/'city0.bin'),
                indices=[digest(d/'city.json') for d in (old,atlas)],batches=changed,
                keys=len(before['pieces']),instances=len(before['layout']),total=len(files),changes=delta)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    for arg in ('old','atlas','baseline','receipt'):
        cli.add_argument(arg,type=Path)
    args=cli.parse_args()
    print(json.dumps(check(**vars(args)),indent=1))
