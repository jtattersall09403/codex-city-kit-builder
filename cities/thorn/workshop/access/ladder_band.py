"""Measure the apparent width of false blocks over the whole ladder from its arrival."""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy.ndimage import distance_transform_edt

from grille_trial import digest
from hold_trial import depth,errors
from mesh_audit import placed,packcheck


def widths(mask,reference,pitch):
    # Distance on the sampled plane, not along a projectile or camera ray.
    if not np.any(reference):
        raise ValueError('Reference has no occupied samples')
    values=distance_transform_edt(~reference)[mask & ~reference]*pitch
    return dict(count=int(values.size),over5mm=int((values>5).sum()),
                over10mm=int((values>10).sum()),
                maxMM=float(values.max(initial=0)))


def band(site):
    s=dict(site.sockets(0))
    x,y,h=s['exit'][:3]
    foot=s['ladder'][1]
    a=s['arrival'][1]
    sign=np.sign(foot-a)
    # Include both stiles, grab irons, all seven treads and collars. Keep the
    # hatch beam and floor shoe outside the sample. Aim away from the aisle.
    u,z=np.meshgrid(np.arange(-499,500,2)/1000+x,np.arange(.10,h-.13,.002))
    origins=np.stack((u,np.full_like(u,a),z),axis=2).astype('f')
    limit=sign*(foot+(y+sign*.791-foot)*z/h-a)+.12
    v=np.array([0,sign,0],'f')
    visual,solid=[depth(placed(site,k),origins,v) for k in ('render','collision')]
    hit=visual<limit
    block=solid<limit
    stats=errors(visual,solid)
    i=np.unravel_index(np.abs(visual-solid).argmax(),visual.shape)
    stats.update(solidOnly=widths(block,hit,2),visualOnly=widths(hit,block,2),
                 worstOrigin=origins[i].tolist(),worstVisualMetres=float(visual[i]),
                 worstSolidMetres=float(solid[i]),
                 meshes={r['mesh']:digest(site.root/(r['mesh']+'.nif')) for r in site.refs.values()})
    return stats


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out',type=Path)
    parser.add_argument('stocks',type=Path,nargs='+')
    args=parser.parse_args()
    result=dict(script=digest(Path(__file__)),pitchMM=2,rooms={})
    for name in ('QueenHold','PacketHold'):
        result['rooms'][name]=[band(packcheck.Site(root/name)) for root in args.stocks]
    args.out.write_text(json.dumps(result,indent=1,allow_nan=False)+'\n')
