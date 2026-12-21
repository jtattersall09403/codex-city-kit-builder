"""Probe both cut orders at each seam in the twelve decoded exterior references."""
import argparse
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np

from deck_contact import cast,stats
from mesh_audit import placed,packcheck
from thorn_lens import digest


def measure(folder):
    site=packcheck.Site(folder)
    refs=sorted((r for r in site.refs.values() if r['mesh']=='ARGGidCauseway'),
                key=lambda r:r['position'][0])
    if [r['position'] for r in refs]!=[[70*x,-5320,0] for x in range(-6,40,4)]:
        raise ValueError('Changed deck')
    out=dict(script=digest(Path(__file__)),files={p.name:digest(p) for p in
        [folder/'survey/placements.json',*sorted(site.root.glob('ARGGidCauseway*.nif'))]},results={})
    # Stay within the shoulder. Exact end lines and adjoining land are in deck_edges.
    x=np.unique(np.r_[np.arange(-7995,40000,10),
                      (np.arange(-4000,40000,4000)[:,None]+np.arange(-10,11)).ravel()])/1000.
    y=np.arange(-3160,3161,5)/1000.
    def read(pattern):
        rows={i:dict(r,mesh=r['mesh']+('_lod_0' if pattern and pattern[i%2] else ''))
              for i,r in enumerate(refs)}
        triangles=placed(SimpleNamespace(root=site.root,refs=rows),'render' if pattern else 'collision')
        return cast(triangles,x,y)
    hit=read(None)
    for key,indices in [('near',(0,0)),('far',(1,1)),('nearFirst',(0,1)),('farFirst',(1,0))]:
        z=read(indices)
        row=out['results'][key]={}
        for name,mask in [('tread',abs(y)<=2.42),('coping',abs(y)>=2.82)]:
            view=z[:,mask]
            physics=hit[:,mask]
            low=~np.isfinite(view)|(view<-.25)
            row[name]=dict(surface=stats(view),hit=stats(physics),difference=stats(view-physics),
                           lowOrMissing=int(low.sum()))
    return out


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('exterior',type=Path)
    parser.add_argument('out',type=Path)
    args=parser.parse_args()
    args.out.write_text(json.dumps(measure(args.exterior),indent=1,allow_nan=False)+'\n')
