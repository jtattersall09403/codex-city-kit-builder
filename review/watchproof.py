"""Sight, occupied route and landscape proof for each shell that records a quiet and a direct route, after roomset.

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


def barrier(atlas, room, lane):
    """One full-height stop across the nave or the side walk, midway along the covered run."""
    way = np.asarray(room['routes']['stealth'])
    x = (way[2][0]+way[3][0])/2
    y, z = way[2][1:]
    span = dict(nave=(0, 2*abs(y)-2.6), walk=(y, 3.4))[lane]
    refs = dict(layout=[['stop',0,0,0,0,'watch',1,1,1]],
                pieces={'stop':dict(hulls=[[x, span[0], z+1.2, .4, span[1], 2.6, *frame(0).flatten()]])})
    return geometry(atlas, refs, 'collision')


def reveal(model, room):
    """The reserved chest seen standing at the foot of the stair, before either lane is chosen."""
    chest = next(s for s in room['reserves'] if s['role']=='smugglers chest')
    x, y, z, _ = chest['position']
    eye = np.asarray(room['checks']['stairFoot']) + [0, 0, 1.62]
    marks = np.array([[x, y+v, z+w] for v in (-.4, 0, .4) for w in (.25, .6)])
    delta = marks-eye
    length = np.linalg.norm(delta, axis=1)
    hits = model[0].run(np.tile(eye,(len(marks),1)).astype('f'),
                        (delta/length[:,None]).astype('f'), output=1)
    return dict(marks=len(marks), seen=int((hits['tfar'] >= length-.025).sum()),
                distance=float(length.min()))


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


def proofs(root):
    """Shells whose own record gives a quiet and a direct route, one sentry and one chest."""
    found = []
    for file in sorted(root.glob('*/room.json')):
        room = read(file)
        roles = [s.get('role') for s in room.get('reserves',[])]
        if {'stealth','direct'} <= set(room.get('routes',{})) and 'sentry marker' in roles:
            found.append(file.parent.name)
    return found


def run(root, terrain, shells=None):
    """One report for a single proof room, as at Gideon. Several are keyed by shell. None is no failure."""
    shells = shells or proofs(root)
    rows = {shell:prove(root,terrain,shell) for shell in shells}
    if len(rows)==1:
        return next(iter(rows.values()))
    return dict(ok=all(r['ok'] for r in rows.values()), rooms=rows)


def prove(root, terrain, shell):
    folder = root / shell
    atlas = folder / 'atlas'
    room = read(folder/'room.json')
    city = read(atlas/'city.json')
    sha = digest([atlas/file for file in ('city.json','city0.bin','city1.bin')])
    if sha != room['revision']:
        raise ValueError(shell+' atlas or link is stale')
    result = dict(revision=sha, ok=True, slot=room['slot'])
    if terrain:
        outer = read(terrain/'city.json')
        doors = [row for row in outer['layout'] if row[0]==room['door'] and row[5]==room['exterior']]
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
            r['occupied'] = validate(full,driver,4,targets,room['routes'],shell)
            # Each lane must finish alone. Both stopped is the control and must fail.
            goal = {'arrival':targets['arrival'], 'lock access':targets['lock access']}
            stops = {k:barrier(atlas,room,k) for k in ('nave','walk')}
            r['alone'] = {}
            for name,parts in (('walk only',['nave']),('nave only',['walk']),('neither',['nave','walk'])):
                way = validate(np.concatenate([full,*[stops[k] for k in parts]]),driver,4,goal,{},shell)
                got = way.get('routes',{}).get('lock access',{})
                r['alone'][name] = dict(reached=bool(got.get('reached')),length=got.get('length'))
            r['reveal'] = reveal(model,room)
            result['ok'] &= bool(not r['stealth']['visible'] and r['direct']['visible']
                                 and r['occupied']['ok'] and r['reveal']['seen']
                                 and r['alone']['walk only']['reached'] and r['alone']['nave only']['reached']
                                 and not r['alone']['neither']['reached'])
            if terrain:
                r['cover'] = cover(atlas,city,mode,land,base)
                result['ok'] &= all(row['belowGround'] for row in r['cover'].values())
            print(mode,r['stealth'],r['direct'],r['occupied']['issues'],r['alone'],r['reveal'])
    return result


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('root',type=Path)
    p.add_argument('--terrain',type=Path)
    p.add_argument('--shell',nargs='+',help='proof rooms, by default every shell that records both routes')
    p.add_argument('--out',type=Path,required=True)
    args = p.parse_args()
    result = run(args.root,args.terrain,args.shell)
    save(args.out,result)
    raise SystemExit(0 if result['ok'] else 1)
