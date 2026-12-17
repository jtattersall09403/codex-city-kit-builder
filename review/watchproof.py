"""South Watch sight, occupied route and landscape evidence, after roomset.

python src/watchproof.py atlas/rooms --terrain atlas --out Review/WatchProof.json

Recovery tests use the same local upright actor as roomcheck. The hostile
and closed chest occupy the full reserved volumes during traversal. Sight
tests use the hostile's eye and crouching player's eyes in the empty shell.
A stationary sentry is a geometric probe, independent of detection scripts.
"""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from roomcheck import (EmbreeScene, TriangleMesh, digest, frame, geometry,
                       read, recast, samples, save, validate)


def scene(tri):
    s = EmbreeScene()
    mesh = TriangleMesh(s, np.ascontiguousarray(tri, dtype='f'))
    return s, mesh


def sight(model, room, name):
    p = samples(room['routes'][name])
    eye = np.asarray(room['checks']['sentry marker']) + [0, 0, 1.62]
    delta = p + [0, 0, 1.27] - eye
    length = np.linalg.norm(delta, axis=1)
    hits = model[0].run(np.tile(eye,(len(p),1)).astype('f'),
                        (delta / length[:,None]).astype('f'), output=1)
    clear = p[hits['tfar'] >= length - .025]
    return dict(samples=len(p), visible=len(clear),
                first=clear[0].tolist() if len(clear) else None,
                last=clear[-1].tolist() if len(clear) else None)


def blockers(atlas, room):
    hulls = []
    for s in room['reserves']:
        if s['role'] in ('smugglers chest', 'sentry marker'):
            x, y, z, yaw = s['position']
            w, d, h = s['extent']
            hulls.append([x, y, z+h/2, w, d, h, *frame(yaw).flatten()])
    if len(hulls) != 2:
        raise ValueError('expected one chest and one sentry')
    refs = dict(layout=[['occupied',0,0,0,0,'watch',1,1,1]],
                pieces={'occupied':dict(hulls=hulls)})
    return geometry(atlas, refs, 'collision')


def heights(model, points):
    eye = np.ones((len(points),3), dtype='f')
    eye[:,:2] = points[:,:2]
    eye[:,2] = 22
    rays = np.zeros_like(eye)
    rays[:,2] = -1
    hits = model[0].run(eye, rays, output=1)
    return 22-hits['tfar']


def shell_points(points):
    # The coaming intentionally enters the soil and abuts the exterior hatch
    # bearing. Mask the coaming envelope against the ceiling survey.
    shaft = (abs(points[:,0]) <= 1.30) & (abs(points[:,1]) <= 1.10)
    return points[(points[:,2] > 1) & ~shaft]


def cover(atlas, city, mode, land, base):
    records = {}
    for row in city['layout']:
        if row[0] == 'Hatch':
            continue
        tri = geometry(atlas, dict(city,layout=[row]), mode)
        vertices = shell_points(tri.reshape(-1,3))
        x,y = np.floor(vertices[:,:2].min(0)*50-.5).astype(int)
        u,v = np.ceil(vertices[:,:2].max(0)*50+.5).astype(int)
        grid = (np.mgrid[x:u,y:v].reshape(2,-1).T+.5)*.02
        roof = shell_points(np.column_stack((grid, heights(scene(tri),grid))))
        points = np.concatenate([vertices,roof])
        h = heights(land,points)-points[:,2]
        j = h.argmin()
        records[row[0]] = dict(minimumCover=float(h[j]),vertices=len(vertices),
                               gridSamples=len(roof), belowGround=bool(h[j]>.0),
                               localXYZ=points[j].tolist(), worldXYZ=(points[j]+base).tolist())
    return records


def run(root, terrain):
    folder = root / 'WatchCellar'
    atlas = folder / 'atlas'
    room = read(folder/'room.json')
    city = read(atlas/'city.json')
    sha = digest([atlas/file for file in ('city.json','city0.bin','city1.bin')])
    if sha != room['revision'] or room['slot'] != 'Watch/trap.1':
        raise ValueError('WatchCellar atlas or link is stale')
    result = dict(revision=sha, ok=True, slot=room['slot'])
    if terrain:
        outer = read(terrain/'city.json')
        doors = [row for row in outer['layout'] if row[0]=='Hatch' and row[5]=='Watch']
        if len(doors)!=1 or doors[0][4] != room['transform'][3]:
            raise ValueError('unexpected hatch layout or rotation')
        base = np.subtract(doors[0][1:4],room['transform'][:3])
        landscape = dict(outer,layout=[r for r in outer['layout'] if r[0]=='Land'])
        land = scene(geometry(terrain,landscape,'render') - base)
        result.update(terrain=str(terrain),base=base.tolist(),gridMetres=.02,
                      excluded='Hatch and its 2.60 x 2.20 metre coaming envelope')
    with TemporaryDirectory() as td:
        _,driver = recast(Path(td))
        for mode in ('collision','render'):
            tri = geometry(atlas,city,mode)
            model = scene(tri)
            r = result[mode] = {k:sight(model,room,k) for k in ('stealth','direct')}
            # Omit only the marker inside the sentry and the initial empty
            # plinth inspection. Lock access remains a mandatory destination.
            targets = {'arrival':room['arrival'][:3], **{k:v for k,v in room['checks'].items()
                       if k not in ('sentry marker','cache')}}
            full = np.concatenate([tri,blockers(atlas,room)])
            r['occupied'] = validate(full,driver,4,targets,room['routes'],'WatchCellar')
            result['ok'] &= bool(not r['stealth']['visible'] and r['direct']['visible']
                                 and r['occupied']['ok'])
            if terrain:
                r['cover'] = cover(atlas,city,mode,land,base)
                result['ok'] &= all(row['belowGround'] for row in r['cover'].values())
            print(mode,r['stealth'],r['direct'],r['occupied']['issues'])
    return result


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('root',type=Path)
    p.add_argument('--terrain',type=Path)
    p.add_argument('--out',type=Path,required=True)
    args = p.parse_args()
    result = run(args.root,args.terrain)
    save(args.out,result)
    raise SystemExit(0 if result['ok'] else 1)
