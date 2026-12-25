"""Witness the exposed rib edge where buried surfaces lose their top plane.

Focus on the visible long edges of each rib. Cast transverse rays under
the actual segmental ceiling. A side face, wall or vault must close the
section within 15 mm of the nominal rib edge. Compare the failed section.
"""
from pathlib import Path
import argparse
import json
import numpy as np
import shoulders


def test(tri, collision):
    check = shoulders.check
    scene = check.nav.EmbreeScene()
    keep = check.nav.TriangleMesh(scene,np.ascontiguousarray(tri,'f'))
    half = .137 if collision else .105
    profile = np.linspace(2.875,3.095,441)
    result = {}
    for axis, side in [(-4.584,1), (-1.6,-1),(-1.6,1),(1.6,-1),(1.6,1),(4.584,-1)]:
        rows = np.array([[axis+side*.205,y,z] for y in np.linspace(-2.4,2.4,17)
                         for z in profile],dtype='f')
        cast = lambda d: scene.run(rows, np.tile(d,(len(rows),1)).astype('f'),output=1)
        # Stop below the first overhead intersection measured on the approach side.
        ceiling = profile[0] + cast([0,0,1])['tfar'][::len(profile)]
        under = (profile[None,:] < ceiling[:,None]-.0005).ravel()
        hits = cast([-side,0,0])
        distance = hits['tfar']
        bad = under & ((hits['geomID']<0) | (distance > .205-half+.015))
        result[f'{axis}/{side}'] = dict(ceilingM=check.span(ceiling), probes=int(under.sum()),
            beyond15mm=int(bad.sum()), firstFailure=rows[bad][:1].tolist())
    return result


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('folder',type=Path)
    cli.add_argument('--writer',type=Path)
    args = cli.parse_args()
    check = shoulders.check
    room,city = check.read(args.folder)
    meshes = check.source_meshes(args.folder,city)
    if args.writer:
        with check.TemporaryDirectory() as temp:
            _,native = check.decode(args.folder,city,Path(temp),args.writer)
            meshes.update(native)
    scans = {k:test(t,k.endswith('Collision')) for k,t in meshes.items()}
    print(json.dumps(dict(checker=check.digest(Path(__file__)), revision=room['revision'],
                          scans=scans),indent=1))
