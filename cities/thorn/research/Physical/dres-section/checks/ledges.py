"""Cross-check culled sill tops. Run in work/Thorn with the room directory.

Each sampled column must see the corbel front at its lower end, the sill
front above it, and continuous support between. No claim about hidden depth.
"""
import argparse
from pathlib import Path
import sys
import json
import numpy as np
sys.path.insert(0,str(Path.cwd()/'../../cities/thorn/workshop/export'))
import dres_section_check as check


def measure(tri, city, key):
    nav = check.nav
    scene = nav.EmbreeScene()
    keep = nav.TriangleMesh(scene, np.ascontiguousarray(tri,'f'))
    rows, directions = [], []
    z = np.linspace(.895,.955,121)
    for role,x,y,_,yaw in city['pieces'][key]['sockets']:
        if role != 'daylight':
            continue
        frame = nav.frame(yaw)
        for centre in (-.457,.457):
            for offset in np.linspace(-.070,.070,11):
                start = np.array([x,y,0.]) + frame @ [centre+offset,.420-.254,0]
                rows.append(start + np.column_stack([z*0,z*0,z]))
                directions.append(np.tile(frame @ [0,-1,0], (len(z),1)))
    origins = np.concatenate(rows).astype('f')
    ray = np.concatenate(directions).astype('f')
    hit = scene.run(origins, ray, output=1)
    front = np.where(hit['geomID']<0, np.nan,.420-hit['tfar']).reshape(-1,len(z))
    # Sill front nominal projection .340, upper corbel face .288.
    # Include wear and chamfers, exclude the .177 dado and .199 trim.
    strut = (front[:,0]>.27)&(front[:,0]<.305)
    sill = (front[:,-1]>.320)&(front[:,-1]<.355)
    good = (front>.268)&(front<.355)
    fail = np.argwhere(~good)
    return dict(columns=len(rows), rays=len(origins), pitchMm=.5,
                struts=int(strut.sum()), sills=int(sill.sum()),
                unsupported=int(len(fail)), firstFailure=fail[:1].tolist(),
                frontProjectionM=check.span(front.ravel()))


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('folder',type=Path)
    cli.add_argument('--writer',type=Path)
    args = cli.parse_args()
    room,city = check.read(args.folder)
    meshes = check.source_meshes(args.folder,city)
    if args.writer:
        with check.TemporaryDirectory() as temp:
            _,native = check.decode(args.folder,city,Path(temp),args.writer)
            meshes.update(native)
    results = {k:measure(t,city,room['shell']) for k,t in meshes.items()}
    print(json.dumps(dict(checker=check.digest(Path(__file__)), revision=room['revision'],
                          burial=check.digest(args.folder/'burial.json'), scans=results),indent=1))
    if any(s['unsupported'] or s['struts']!=198 or s['sills']!=198 for s in results.values()):
        raise SystemExit(1)
