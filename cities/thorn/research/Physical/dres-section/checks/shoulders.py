"""Probe revised rib ends and the interface to the sloping plaster field."""
import argparse
from pathlib import Path
import sys
import json
import numpy as np
sys.path.insert(0,str(Path.cwd()/'../../cities/thorn/workshop/export'))
import dres_section_check as check


def measure(tri, mode, city, edge_top):
    collision = mode.endswith("Collision")
    low,high = tri[:,:,2].min(1),tri[:,:,2].max(1)
    def horizontal(z):
        return tri[(low > z-.009) & (high < z+.009)]
    # Top plane of stone body vs underside of barrel or sloping proxies.
    # Reject the vertical faces closing the segments and horizontal trim.
    normal = np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
    if collision:
        slopes = tri[(high>2.93)&(low>2.91)&(abs(normal[:,2])>.8*np.linalg.norm(normal,axis=1))
                     &((high-low)>.009)]
    else:
        level = '1' if mode.endswith('Mid') else '0'
        start = 0
        for material,_,n in city['pieces'][city['layout'][0][0]][level]:
            if material == 'plaster':
                slopes = tri[start:start+n//3]
                break
            start += n//3
        else:
            raise ValueError('missing intrados material')
    rows = {}
    for x in [-4.584,-1.60,1.60,4.584]:
        near = np.array([[x+u,s*(2.96+v),2.70] for u in np.linspace(-.075,.075,9)
                         for v in np.linspace(-.09,.09,11) for s in (-1,1)])
        rib = check.ray_heights(horizontal(2.736 if collision else 2.76), near, 1)
        cap = check.ray_heights(horizontal(2.78), near, 1)
        span = np.array([[x+u,y,2.85] for u in np.linspace(-.09,.09,19)
                         for y in np.linspace(-2.4,2.4,17)])
        top = check.ray_heights(horizontal(edge_top if abs(x)>4 else 2.99),span,1)
        field = check.ray_heights(slopes,span,1)
        gap = (field-top)*1000
        rows[str(x)] = dict(endGapMm=check.span((rib-cap)*1000),
                            ribTopM=check.span(top), vaultM=check.span(field),
                            fieldGapMm=check.span(gap), positiveOver1mm=int((gap>1.).sum()))
    return rows


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('folder',type=Path)
    cli.add_argument('--writer',type=Path)
    cli.add_argument('--edge-top', type=float, default=3.076, choices=[2.99,3.076])
    args = cli.parse_args()
    room,city = check.read(args.folder)
    meshes = check.source_meshes(args.folder,city)
    if args.writer:
        with check.TemporaryDirectory() as temp:
            _,native = check.decode(args.folder,city,Path(temp),args.writer)
            meshes.update(native)
    results = {k:measure(t,k,city,args.edge_top) for k,t in meshes.items()}
    print(json.dumps(dict(checker=check.digest(Path(__file__)), revision=room['revision'],
                          scans=results),indent=1))
