"""Rooms of Thorn as real pieces: one cell in, its meshes, placements, lights and collision out.

python build.py Canal02 [--view] [--out folder] [--grey]    seconds a cell
"""
import argparse, json, math, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[2]/'kits/core')]
import numpy as np
import shapely as sh
from shapely.geometry import Polygon, Point, LineString, box
import plan as _plan_module
import sheets, shells, fittings
from lite.mesh import Mesh, TILE
from lite.rooms import ring_of, pieces_of, biggest, convex, flat
import programme
layout = _plan_module


def split(mesh, room, size=4600):
    return [mesh]


def fabric(c):
    """Every room's own meshes into c.pieces, placed at the cell's origin."""
    P = np.concatenate([r.ring for r in c.rooms]); o = np.array([*((P.min(0)+P.max(0))/2).round(1), min(r.z for r in c.rooms)]); c.origin = o; c.fault = []
    for r in c.rooms:
        look = programme.look(c, r); r.look = look; name = r.id.replace('.', '_'); q = dict(shells.STYLE[r.style], **look)
        ce, top = shells.ceiling(r, look); spring = top
        if r.info.get('round'): top = r.info['round']['spring']
        w = shells.walls(r, top, look)
        if top < r.h-.02 and not r.info.get('round') and not r.info.get('dome'):
            for i in range(r.n): shells.zone(w, r.face(i), top, r.h, q['field'], [shells.opening_line(q['arch'], h) for h in r.holes[i]], 0., col=lambda s, y: np.full((len(s), 3), .8)*np.array(q.get('tint', (1, 1, 1.))), base=r.z % 4, corner=0)
        fl = shells.floor(r, look)
        for st in r.stairs:
            m, sol = shells.stair(r, st, look); emit(c, f'{name}_Stair{r.stairs.index(st)}', m, o)
            for a, b, p, e, z0, z1 in sol: c.solids.append(np.array([[*a, z0], [*p, z0], [*b, z1], [*e, z1], [*a, z0-.3], [*p, z0-.3], [*b, z1-.35], [*e, z1-.35]])-o)
            for t, z, _ in st.treads:
                if len(st.flights) > 1 and abs(Polygon(t).area) > .8*st.width**2*.6: c.slab(sh.affinity.translate(Polygon(t), -o[0], -o[1]), z-.25-o[2], z-o[2])
        for T, k, s, wd, up, n in r.info.get('steps', []):
            for ring, z in T:
                m = w; g = Polygon(ring); rg = ring_of(g); m.poly('dressed' if q['rib'] not in ('beam', 'reeds') else 'deck', np.column_stack((rg, np.full(len(rg), z))), None, .95); z0 = z-up/n
                for a, b in zip(rg, np.roll(rg, -1, 0)):
                    if r.poly.exterior.distance(Point((a+b)/2)) > .03: L = math.dist(a, b); v0, v1 = shells.T('nosing'); m.quad('trim', [*a, z0], [*b, z0], [*b, z], [*a, z], [(0, v0), (L/4, v0), (L/4, v1), (0, v1)], .95)
                c.slab(sh.affinity.translate(g, -o[0], -o[1]), r.z-o[2], z-o[2])
        g = shells.guard(r, look)
        for x, y in r.info.get('guards', []): c.slab(LineString([x-o[:2], y-o[:2]]).buffer(.07, cap_style='flat'), r.z-o[2], r.z+.95-o[2])
        for n, m in (('Walls', w), ('Floor', fl), ('Over', ce), ('Guard', g)):
            if m.count: emit(c, f'{name}_{n}', m, o)
        solid_room(c, r, top, o)
    for r in c.rooms: doors(c, r, o)


def emit(c, name, m, o): c.pieces[name] = Mesh().add(m, -o); c.put(name, (0, 0, 0))


def solid_room(c, r, top, o):
    """Collision: floor plates, walls between openings, and the ceiling."""
    mv = lambda g: sh.affinity.translate(g, -o[0], -o[1]); z = r.z-o[2]; c.slab(mv(r.floor), z-.25, z)
    if r.top or r.info.get('well') is None: c.slab(mv(biggest(r.poly.convex_hull)), z+r.h+(0 if not r.roof or r.roof in ('flat',) else 2.2), z+r.h+.2+(0 if not r.roof or r.roof in ('flat',) else 2.2))
    for i in range(r.n):
        L = r.length(i); face = shells.box(0, 0, L, r.h)
        for h in r.holes[i]:
            if h.kind in ('link', 'door'): face = face.difference(box(h.s-h.w/2, h.h0, h.s+h.w/2, h.h0+h.t))
        xs = sorted({0., L, *[x for h in r.holes[i] if h.kind in ('link', 'door') for x in (h.s-h.w/2, h.s+h.w/2)]})
        for a, b in zip(xs, xs[1:]):
            for g in pieces_of(face & box(a, 0, b, r.h)):
                s0, h0, s1, h1 = g.bounds; p, q = r.spot(i, s0), r.spot(i, s1); w = -r.inward(i)*.25; k = Polygon([p, q, q+w, p+w]).buffer(0); c.slab(mv(k), z+h0, z+h1)


def doors(c, r, o):
    """The street door seen from inside: its leaf in the opening, and where a person arrives."""
    for i in range(r.n):
        for h in r.holes[i]:
            if h.kind != 'door': continue
            arch = shells.STYLE[r.style]['arch']; w, t = round(h.w, 2), round(h.t, 2); kind = 'Great' if w > 1.6 else dict(pointed='Dres', round='Keep').get(arch, 'Plank'); kind = 'Velothi' if r.style == 'velothi' else kind; name = f'Door{kind}_{round(w*100)}x{round(t*100)}'
            if name not in c.pieces: c.pieces[name] = fittings.door(kind, arch, w, t)
            at = np.append(r.spot(i, h.s, -.26), r.z+h.h0)-o; yaw = r.yaw(i); c.put(name, at, yaw, kind='DOOR', slot=h.ref); a = r.spot(i, h.s, 1.0)
            c.doors.append(dict(slot=h.ref, room=r.id, at=at.round(3).tolist(), yaw=yaw, arrival=[*(np.append(a, r.z)-o).round(3).tolist(), yaw], width=w, height=t))


def make(c):
    fabric(c); programme.finish(c); return c


def picture(c, out, grey=False, views=None, size=(1500, 844), spp=20, tag=''):
    from lite.inside import Inside
    s = Inside(sheets.SKINS, sheets.MAPS, sheets.CUTOUT, grey=grey); used = {q['piece'] for q in c.refs}
    for k in used: s.piece(k, c.pieces[k].merged())
    for q in c.refs: s.place(q['piece'], q['at'], q['yaw'], q['scale'])
    for l in c.lights: s.lamp(l['at'], l['colour'], l['watts']*2.2, l.get('radius', .12))
    for r in c.rooms:            # the even light a game cell has everywhere: shadowless, weak
        p = r.poly.representative_point() if not r.poly.contains(r.poly.centroid) else r.poly.centroid; k = max(1, round(r.poly.area/45)); ax = shells.long_way(r.poly)
        for t in (np.arange(k)-(k-1)/2)*5: s.lamp([p.x+ax[0]*t-c.origin[0], p.y+ax[1]*t-c.origin[1], r.z-c.origin[2]+r.h*.55], (1., .90, .78), r.poly.area*1.1/k, .6, False)
    made = []; Path(out).mkdir(parents=True, exist_ok=True)
    for name, (eye, aim, lens) in (views or eyes(c)).items(): p = Path(out)/f'{c.id}-{name}{tag}.jpg'; s.shoot(p, eye, aim, lens, size, spp, .55); made.append(p)
    return made


def eyes(c, n=2):
    """From inside each street door's corner and back from the far corner, on every room."""
    V = {}
    for r in c.rooms:
        g = r.floor.buffer(-.85); g = biggest(g) if not g.is_empty else r.floor
        for st in r.stairs: g = biggest(g-st.area.buffer(.3)) if not (g-st.area.buffer(.3)).is_empty else g
        q = ring_of(g); D = np.hypot(*(q[:, None]-q[None]).transpose(2, 0, 1)); a, b = np.unravel_index(D.argmax(), D.shape); z = r.z-c.origin[2]; e = [q[a], q[b]]
        d = [np.array(x['arrival'][:2])+c.origin[:2] for x in c.doors if x['room'] == r.id]
        if d and math.dist(e[1], d[0]) < math.dist(e[0], d[0]): e = e[::-1]
        mid = np.array(r.poly.centroid.coords[0])
        for k in range(n):
            eye = e[k]; aim = e[1-k]*.6+mid*.4; V[f"{r.id.split('.', 1)[1]}{'ab'[k]}"] = ([*(eye-c.origin[:2]), z+1.62], [*(aim-c.origin[:2]), z+1.35], 17)
    return V


def count(c):
    p = {k: (m.count, len(m.merged())) for k, m in c.pieces.items()}; R = [q['piece'] for q in c.refs]; return dict(triangles=sum(p[k][0] for k in R), draws=sum(p[k][1] for k in R), placed=len(R), models=len(set(R)), sheets=len({s for k in set(R) for s in c.pieces[k].parts}), lights=len(c.lights), heaviest=max(p.items(), key=lambda x: x[1][0]))


def _job(q):
    (k, view), a, loud = q; t = time.time()
    try:
        c = make(layout.cells()[k]); n = count(c); line = f"{k:18s} {n['triangles']:6d} tris {n['draws']:3d} draws {n['placed']:3d} placed {n['models']:3d} models {n['sheets']:2d} sheets {n['lights']:2d} lights; heaviest {n['heaviest'][0]} {n['heaviest'][1][0]}  {time.time()-t:.1f} s  "+' '.join(c.fault)
        if loud: print(line)
        if view:
            V = eyes(c); V = V if view == 'all' else {x: V[x] for x in view.split(',') if x in V}; picture(c, a.out, a.grey, V, tuple(map(int, a.size.split('x'))), a.spp)
        return k, line, None
    except Exception as e:
        if loud: raise
        import traceback; r = traceback.extract_tb(e.__traceback__)[-1]; return k, '', f'{e!r} {Path(r.filename).name}:{r.lineno}'


if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('cells', nargs='*'); a.add_argument('--view', nargs='?', const='all'); a.add_argument('--out', default='/tmp/rooms'); a.add_argument('--grey', action='store_true'); a.add_argument('--spp', type=int, default=8); a.add_argument('--size', default='1000x562'); a = a.parse_args(); t = time.time(); cs = layout.cells(); print('planned', round(time.time()-t, 1), 's')
    names = a.cells or list(cs)
    if a.view and len(names) == 1: jobs = [(names[0], x) for x in ([a.view] if a.view != 'all' else ['all'])]
    else: jobs = [(k, a.view) for k in names]
    if len(jobs) == 1: _job((jobs[0], a, True))
    else:
        from multiprocessing import Pool
        fails = {}
        with Pool(2 if a.view else 4) as p:
            for k, line, err in p.imap(_job, [(j, a, False) for j in jobs]):
                if err: fails.setdefault(err, []).append(k)
                elif len(names) < 90: print(line, flush=True)
        for e, k in fails.items(): print('FAILED', len(k), e, *k[:6])
        print(len(jobs)-sum(map(len, fails.values())), 'built', sum(map(len, fails.values())), 'failed')
    print(round(time.time()-t, 1), 's')
