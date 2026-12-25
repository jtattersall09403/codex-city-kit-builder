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
import palette, shells, fittings
from lite import fire
from lite.mesh import Mesh, TILE
from lite.rooms import ring_of, pieces_of, biggest, convex, flat
import programme
layout = _plan_module


def split(m, most=4400):
    """A room's own mesh in pieces small enough for a kit, cut across its longest way."""
    n = sum(len(P) for v in m.parts.values() for P, *_ in v)
    if n <= most: return [m]
    k = -(-n//most); A = {a: [np.concatenate(x) for x in zip(*v)] for a, v in m.parts.items()}; mid = np.concatenate([A[a][0].mean(1) for a in A]); ax = int(np.argmax(np.ptp(mid[:, :2], 0))); cut = np.quantile(mid[:, ax], np.arange(1, k)/k); out = [Mesh() for _ in range(k)]
    for a, (P, UV, C, N) in A.items():
        w = np.searchsorted(cut, P.mean(1)[:, ax])
        for i in range(k):
            if (w == i).any(): out[i]._put(a, P[w == i], UV[w == i], C[w == i], N[w == i])
    return out


def fabric(c):
    """Every room's own meshes into c.pieces, placed at the cell's origin."""
    P = np.concatenate([r.ring for r in c.rooms]); o = np.array([*((P.min(0)+P.max(0))/2).round(1), min(r.z for r in c.rooms)]); c.origin = o; c.fault = []
    for r in c.rooms:
        over = [x.poly for x in c.rooms if .5 < x.z-r.z-r.h+.5 < 1.6 and x.poly.intersects(r.poly)]
        if over: r.info['above'] = sh.union_all(over)
    for h in {id(h): h for r in c.rooms for w_ in r.holes for h in w_ if h.kind == 'link' and h.h0+h.t*.85 < max(0., h.data.get('rise', 0))+1.87}.values(): h.w += .2          # a low arch closes at the height of a person's shoulders: it is wider, so that he still goes through
    for r in c.rooms:
        n0 = len(c.solids); look = programme.look(c, r); r.look = look; name = r.id.replace('.', '_'); q = dict(shells.STYLE[r.style], **look)
        ce, top = shells.ceiling(r, look); spring = top
        if r.info.get('round'): top = r.info['round']['spring']
        if top < r.h-.1:          # a window whose head would run into the vault stands lower inside, its sloping reveal taking up the difference
            for h in (h for w_ in r.holes for h in w_ if h.kind == 'window' and h.h0 < top < h.h0+h.t+.26 and h.h0+h.t < r.h+.3):
                d = h.h0+h.t+.26-top; down = min(d, max(0., h.h0-.95), .45); h.h0 -= down; h.t = max(.7, h.t-(d-down))
        w = shells.walls(r, top, look)
        if top < r.h-.02 and not r.info.get('round') and not r.info.get('dome'):
            for i in range(r.n): shells.zone(w, r.face(i), top, r.h, q['field'], [shells.opening_line(q['arch'], h) for h in r.holes[i]], 0., col=lambda s, y: np.full((len(s), 3), .8)*np.array(q.get('tint', (1, 1, 1.))), base=r.z % 4, corner=0)
        fl = shells.floor(r, look)
        for st in r.stairs:
            f0 = st.flights[0]
            if st.open < 3 and f0[4] > 5 and r.poly.exterior.distance(Point(np.asarray(f0[0])-np.asarray(f0[8])*.12)) < .82: st.open = 3; st.pinched = True          # the foot stands close to a wall: its first steps have no parapet and are entered from the side
            m, sol = shells.stair(r, st, look); emit(c, f'{name}_Stair{r.stairs.index(st)}', m, o)
            for a, b, p, e, z0, z1 in sol:          # its parapet, as a sloped wall
                if q['rib'] in ('beam', 'reeds') or math.dist(a, b) < .3: continue
                w_ = (np.asarray(a)-p)/math.dist(a, p); K = [[*(np.asarray(k_)+w_*y_), zz+h_] for h_ in (0., .86) for k_, zz in ((a, z0), (b, z1)) for y_ in (.05, -q.get('parapet', .12))]; c.solids.append(np.array(K)-o)
            for a, b, p, e, z0, z1 in sol: d0, d1 = (z0-.3, z1-.35) if not st.solid else (st.z0-.05,)*2; c.solids.append(np.array([[*a, z0], [*p, z0], [*b, z1], [*e, z1], [*a, d0], [*p, d0], [*b, d1], [*e, d1]])-o)          # a stair walled in below is solid to the floor
            for x, (t, z, _) in enumerate(st.treads):          # landings, and the open steps at the foot
                if x < st.open: c.slab(sh.affinity.translate(Polygon(t), -o[0], -o[1]), st.z0-o[2], z-o[2])
                elif len(st.flights) > 1 and x == st.flights[0][4]: c.slab(sh.affinity.translate(Polygon(t), -o[0], -o[1]), z-.25-o[2], z-o[2])
        for T, k, s, wd, up, n in r.info.get('steps', []):
            for ring, z in T:
                m = w; g = Polygon(ring); rg = ring_of(g); lip = ring_of(g.buffer(.024, join_style='mitre')); v0, v1 = shells.T('nosing')          # each step's tread stands out over its riser, with a shadow under its nose
                for a, b in zip(lip, np.roll(lip, -1, 0)): L = math.dist(a, b); m.quad('trim', [*a, z-.05], [*b, z-.05], [*b, z], [*a, z], [(0, v0), (L/4, v0), (L/4, v0+(v1-v0)*.35), (0, v0+(v1-v0)*.35)], 1.)
                m.poly('trim', np.column_stack((lip[::-1], np.full(len(lip), z-.05))), lip[::-1]/4*[1, .1]+[0, v0], .4)
                rg = lip; m.poly('dressed' if q['rib'] not in ('beam', 'reeds') else 'deck', np.column_stack((rg, np.full(len(rg), z))), None, .95); z0 = z-up/n; rg = ring_of(g)
                for a, b in zip(rg, np.roll(rg, -1, 0)):
                    if r.poly.exterior.distance(Point((a+b)/2)) > .03: L = math.dist(a, b); v0, v1 = shells.T('nosing'); m.quad('trim', [*a, z0], [*b, z0], [*b, z], [*a, z], [(0, v0), (L/4, v0), (L/4, v1), (0, v1)], .95)
                c.slab(sh.affinity.translate(g, -o[0], -o[1]), r.z-o[2], z-o[2])
        g = shells.guard(r, look)
        for x, y in r.info.get('guards', []): c.slab(LineString([x-o[:2], y-o[:2]]).buffer(.07, cap_style='flat'), r.z-o[2], r.z+.95-o[2])
        for x, y, z in r.info.get('newels', []): c.slab(Point(x-o[0], y-o[1]).buffer(.18, 1), z-o[2], z+.98-o[2])
        for n, m in (('Walls', w), ('Floor', fl), ('Over', ce), ('Guard', g)):
            if m.count: emit(c, f'{name}_{n}', m, o)
        solid_room(c, r, top, o); c.pieces[name+'_Floor'].hulls = c.solids[n0:]      # the room's collision rides on its floor
    for r in c.rooms: doors(c, r, o)


def emit(c, name, m, o):
    for i, q in enumerate(split(m)): k = name+(f'_{"ABCDEFGH"[i]}' if i else ''); c.pieces[k] = Mesh().add(q, -o); c.put(k, (0, 0, 0))


def solid_room(c, r, top, o):
    """Collision: floor plates, walls between openings, and the ceiling."""
    mv = lambda g: sh.affinity.translate(g, -o[0], -o[1]); z = r.z-o[2]; c.slab(mv(r.floor), z-.25, z)
    if r.top or r.info.get('well') is None: c.slab(mv(biggest(r.poly.convex_hull)), z+r.h+(0 if not r.roof or r.roof in ('flat',) else 2.2), z+r.h+.2+(0 if not r.roof or r.roof in ('flat',) else 2.2))
    for i in range(r.n):
        L = r.length(i); face = shells.box(0, 0, L, r.h)
        for h in r.holes[i]:
            if h.kind in ('link', 'door'): face = face.difference(box(h.s-h.w/2, h.h0, h.s+h.w/2, h.h0+h.t))
            if h.kind in ('link', 'door'):          # the threshold: the floor plates stop at the wall faces
                e = 2*h.depth+.05 if h.kind == 'link' else .45; k = Polygon([r.spot(i, h.s+x*h.w/2, y) for x, y in ((-1, .05), (1, .05), (1, -e), (-1, -e))]).buffer(0); c.slab(mv(k), z+h.h0-.25, z+h.h0)
        q = dict(shells.STYLE[r.style], **getattr(r, 'look', {})); hb = q['band'][1] if q['band'] else 0.; at = lambda a, b, d, h0, h1: c.slab(mv(Polygon([r.spot(i, a), r.spot(i, b), r.spot(i, b, d), r.spot(i, a, d)]).buffer(0)), z+h0, z+h1)
        S = [0., *[x for h in sorted((h for h in r.holes[i] if h.h0 < q['knee']+hb), key=lambda h: h.s) for x in (h.s-h.w/2, h.s+h.w/2)], L]          # the foot of the wall and the stones round a way through stand proud: nothing goes into them
        for a, b in zip(S[::2], S[1::2]):
            if b-a > .08 and not r.info.get('round'): at(a, b, q['out'], 0., q['knee']); at(a, b, q['out']+.025, q['knee'], q['knee']+hb) if hb else None
        for h in r.holes[i]:
            if h.kind in ('link', 'door'):
                fw = q['frame'][1]; d = q['frame'][2]+.01
                for a, b, h0, h1 in ((h.s-h.w/2-fw, h.s-h.w/2, 0., h.t*.62), (h.s+h.w/2, h.s+h.w/2+fw, 0., h.t*.62), (h.s-h.w/2-fw*.4, h.s-h.w*.38, h.t*.62, h.t*.8), (h.s+h.w*.38, h.s+h.w/2+fw*.4, h.t*.62, h.t*.8), (h.s-h.w*.38, h.s-h.w*.2, h.t*.85, h.t), (h.s+h.w*.2, h.s+h.w*.38, h.t*.85, h.t), (h.s-h.w*.3, h.s+h.w*.3, h.t, h.t+fw)):
                    if max(a, 0) < min(b, L)-.03: at(max(a, 0), min(b, L), d, h.h0+h0, h.h0+h1)
        xs = sorted({0., L, *[x for h in r.holes[i] if h.kind in ('link', 'door') for x in (h.s-h.w/2, h.s+h.w/2)]})
        for a, b in zip(xs, xs[1:]):
            for g in pieces_of(face & box(a, 0, b, r.h)):
                s0, h0, s1, h1 = g.bounds; p, q = r.spot(i, s0), r.spot(i, s1); w = -r.inward(i)*.25; k = Polygon([p, q, q+w, p+w]).buffer(0); c.slab(mv(k), z+h0, z+h1)


def landing(c, r, a, near, o, body=.32):
    """Where a person who comes in stands: a metre in, or the nearest place to it where nothing solid of the room is within a body's width."""
    z = r.z-o[2]; low = [np.asarray(P, float) for P in c.solids]; low = [sh.geometry.MultiPoint(P[:, :2]).convex_hull for P in low if P[:, 2].max() > z+.32 and P[:, 2].min() < z+1.8]
    free = r.floor.difference(sh.affinity.translate(sh.union_all([g.buffer(body, quad_segs=3) for g in low]), o[0], o[1])).buffer(0); p = Point(a)
    parts = [g for g in sh.get_parts(free) if g.area > .02 and g.distance(Point(near)) < .5]          # on the door's side of whatever stands there
    if not parts or any(g.contains(p) for g in parts): return a
    g = min(parts, key=p.distance); return np.array(sh.shortest_line(g, p).coords[0]) if g.distance(p) > .1 else a


def doors(c, r, o):
    """The street door seen from inside: its leaf in the opening, and where a person arrives."""
    for i in range(r.n):
        for h in r.holes[i]:
            if h.kind != 'door': continue
            arch = dict(shells.STYLE[r.style], **getattr(r, 'look', {}))['arch']; w, t = round(h.w, 2), round(h.t, 2); kind = 'Great' if w > 1.6 else dict(pointed='Dres', round='Keep').get(arch, 'Plank'); kind = 'Velothi' if r.style == 'velothi' else kind; name = f'Door{kind}{"" if kind != "Great" else arch.title()}_{round(w*100)}x{round(t*100)}'
            if name not in c.pieces: c.pieces[name] = fittings.door(kind, arch, w, t)
            at = np.append(r.spot(i, h.s, -.26), r.z+h.h0)-o; yaw = r.yaw(i); c.put(name, at, yaw, kind='DOOR', slot=h.ref); a = landing(c, r, r.spot(i, h.s, 1.0), r.spot(i, h.s, .4), o)
            c.doors.append(dict(slot=h.ref, room=r.id, at=at.round(3).tolist(), yaw=yaw, arrival=[*(np.append(a, r.z)-o).round(3).tolist(), yaw], width=w, height=t))


def merge_sheets(m, wood=0):
    """Uses that share a sheet: palette.ALIAS."""
    if getattr(m, 'merged_sheets', False): return m
    if 'beam' in m.parts: m.parts['beam'] = [(P, UV, np.clip(C, 0, 1)*np.array(palette.WOODS[wood][0]), Nn) for P, UV, C, Nn in m.parts['beam']]
    for k in [k for k in m.parts if k in palette.ALIAS or k == 'boards']:
        mat, tint, f = palette.ALIAS.get(k, ('boards', (palette.WALLWOOD,)*3, 1.)); tint = np.array(tint)*(palette.WOODS[wood][1] if k == 'boards' else palette.WOODS[wood][2] if k == 'deck' else 1.); L = [(P, UV*f, np.clip(C*np.array(tint), 0, 1), Nn) for P, UV, C, Nn in m.parts.pop(k)]
        m.parts.setdefault('\0'+mat, []).extend(L)
    for k in [k for k in m.parts if k[0] == '\0']: m.parts.setdefault(k[1:], []).extend(m.parts.pop(k))
    m.merged_sheets = True; return m


DAY, FEW, LEAST = 4., 4, 2.2          # metres a window's light carries; the lights left at one spot, so that furnishing can add two; and the shortest reach given a window


def spots(c):
    """A metre over every part of every floor, with its room."""
    P = []; R = []
    for r in c.rooms:
        x0, y0, x1, y1 = r.poly.bounds; g = np.array([(x, y) for x in np.arange(x0+.2, x1, .7) for y in np.arange(y0+.2, y1, .7)]); g = g[sh.contains_xy(r.poly, g[:, 0], g[:, 1])]; P.append(np.column_stack((g, np.full(len(g), r.z+1.)))-c.origin); R += [r.id]*len(g)
    return np.concatenate(P), np.array(R)


def reach(c):
    """Which lights are lit, and how far each window's carries. A fire's light is the game's own, of one reach (kits/core/lite/fire.py): it is on
    or off. The furnishing check counts a light through walls and floors, so where more than FEW meet, a window's light is drawn in first, then the
    fire least missed in its own room gives none, and its row says why."""
    P, R = spots(c); L = c.lights
    if not L: return
    D = np.linalg.norm(P[:, None]-np.array([l['at'] for l in L]), axis=2); day = np.array([l['kind'] == 'day' for l in L]); far = np.array([l.get('reach', DAY) for l in L]); own = R[:, None] == np.array([l['room'] for l in L])
    def alone(j):          # how much of its room this light is the only one to reach, a hearth's first; a room's last light always stays
        near = D < far; return (own[:, j] & near[:, j] & ((near & own).sum(1) < 2)).sum()+(1e6 if L[j]['kind'] == 'fire' or not any(far[i] > 0 for i in range(len(L)) if i != j and L[i]['room'] == L[j]['room']) else 0)
    let = np.zeros(len(P), bool)          # spots where only the last lights of their rooms meet: up to six may
    for _ in range(4000):
        n = np.where(let, 0, (D < far).sum(1)); i = int(np.argmax(n)); here = np.flatnonzero(D[i] < far)
        if n[i] <= FEW: break
        k = [j for j in here if day[j] and D[i, j]-.02 >= LEAST]
        if k: j = min(k, key=lambda j: (far[j]-D[i, j])*(3. if own[i, j] else 1.)); far[j] = D[i, j]-.02; continue
        k = [j for j in here if day[j]]; j = k[0] if k else min(here, key=alone)
        if not k and n[i] <= 6 and alone(j) >= 1e6: let[i] = True; continue
        far[j] = 0
    dark = {l['fire'] for l, f in zip(L, far) if not f and 'fire' in l}
    for f in c.fires:
        if f['id'] in dark: f.update(light=False, why=f'{FEW} other lights reach here already'); f.pop('light_at', None); f.pop('shadow', None)
    for l, f in zip(L, far): l['reach'] = round(float(f), 2)
    c.lights = [l for l in L if l['reach'] > 0]


def crowd(c):
    """The most lights that meet at any spot."""
    P, _ = spots(c); return max(((np.linalg.norm(P[:, None]-np.array([l['at'] for l in c.lights]), axis=2) < [l['reach'] for l in c.lights]).sum(1)), default=0)


def make(c):
    fabric(c); programme.finish(c); reach(c); w = programme.woods(c.rooms[0].building); new = {}
    for k, m in c.pieces.items(): new[k] = f'{k}_w{w}' if w and {'beam', 'boards', 'deck'} & set(m.parts) and not k.startswith('Door') else k          # a house's own woods; its door is the street door's pair and keeps its colour
    c.pieces = {new[k]: merge_sheets(m, w if new[k] != k else 0) for k, m in c.pieces.items()}
    for L, a in ((c.refs, 'piece'), (c.reserves, 'fitting'), (c.fires, 'fixture')):
        for q in L: q[a] = new.get(q.get(a), q.get(a)) if a in q else q.get(a)
    import backs; return backs.dress(c)


def picture(c, out, grey=False, views=None, size=(1500, 844), spp=20, tag='', furnished=False):
    from lite.inside import Inside
    s = Inside(palette.SKINS, palette.MAPS, palette.CUTOUT, grey=grey); used = {q['piece'] for q in c.refs}
    for k in used: s.piece(k, c.pieces[k].merged())
    for q in c.refs: s.place(q['piece'], q['at'], q['yaw'], q['scale'])
    if furnished: import dressed; s.piece('furniture', dressed.mesh(c.id).merged()); s.place('furniture', (0, 0, 0), 0., 1.)
    if furnished:
        TABLE = json.loads((Path(__file__).resolve().parents[3]/'kits/core/furnish/table.json').read_text())['pieces']          # a lamp that comes with the furniture burns too: the shell leaves two lights a spot for them
        import furniture
        for q in json.loads((Path(__file__).resolve().parents[1]/f'rooms/furnish/{c.id}.json').read_text())['things']:
            if q['role'] != 'light' or 'pose' not in q or 'piece' not in q: continue
            x, y, z, _ = q['pose']; lo, hi = furniture.build(q['piece']).bounds() if q['piece'] in furniture.PIECES else (np.zeros(3), np.array([0, 0, TABLE.get(q['piece'], {}).get('size', (0, 0, .3))[2]-.1])); hung = furniture.PIECES.get(q['piece'], {}).get('kind') == 'hung'
            s.lamp([x, y, z+(lo[2]-.08 if hung else hi[2]+.10)], (1., .813, .405), 24*3.6*(1.6 if hung else 1.), .07)
    for l in c.lights: s.lamp(l['at'], l['colour'], l['watts']*(3.6 if l['kind'] != 'day' else 3.2), l.get('radius', .12))
    for r in c.rooms:            # the even light a game cell has everywhere: shadowless, weak
        x0, y0, x1, y1 = r.poly.bounds; nx, ny = max(1, round((x1-x0)/4.5)), max(1, round((y1-y0)/4.5)); P = [(x0+(i+.5)*(x1-x0)/nx, y0+(j+.5)*(y1-y0)/ny) for i in range(nx) for j in range(ny)]; P = [p for p in P if r.poly.buffer(-.5).contains(Point(p))] or [r.poly.representative_point().coords[0]]
        if r.info.get('dome'): P.append(tuple(r.info['dome']['at']))
        for x, y in P: s.lamp([x-c.origin[0], y-c.origin[1], r.z-c.origin[2]+min(r.h, 5)*.55], (1., .93, .84), r.poly.area*.8/len(P)*max(1, r.h/3.2), .6, False)
    fire.draw(s.b, c.fires)
    made = []; Path(out).mkdir(parents=True, exist_ok=True)
    for name, (eye, aim, lens) in (views or eyes(c)).items(): p = Path(out)/f'{c.id}-{name}{tag}.jpg'; s.shoot(p, eye, aim, lens, size, spp, .6); made.append(p)
    return made


def eyes(c, n=2):
    """Two eyes a room, each where most of the room is in view: the first from the door's side."""
    V = {}; A = np.linspace(0, math.tau, 48, endpoint=False)
    for r in c.rooms:
        o = c.origin; z = r.z-o[2]; g = r.floor.buffer(-.55); B = [b for b in r.F.block] if hasattr(r, 'F') else [s.area for s in r.stairs]; hard = sh.union_all([b.buffer(.25) for b in B]) if B else Polygon(); g = g-hard
        if g.is_empty: g = r.floor.buffer(-.3)
        P = [p for q in sh.get_parts(g) if q.geom_type == 'Polygon' for p in ring_of(q.segmentize(1.2) if hasattr(q, 'segmentize') else q)]; wall = r.poly.exterior; tall = [Point(p).buffer(.3) for p in r.info.get('piers', [])]+[x.area.buffer(-.05) for x in r.stairs]+[sh.affinity.translate(sh.affinity.rotate(sh.box(-e[0]/2, -e[1]/2, e[0]/2, e[1]/2), at[3], (0, 0), True), at[0]+o[0], at[1]+o[1]) for x in c.reserves if x['room'] == r.id and x.get('fitting') and x['role'] != 'light' for e, at in [(x['extent'], x['position'])] if e[2] > 1.2 and at[2]+o[2]-r.z < 1.7]; tall = sh.union_all(tall) if tall else None; cand = []
        for p in P[::max(1, len(P)//40)]:
            D = np.empty(len(A))
            for k, a in enumerate(A):
                ray = LineString([p, p+30*np.array([math.cos(a), math.sin(a)])]); h = ray.intersection(wall); D[k] = Point(p).distance(h) if not h.is_empty else 0.
                if tall is not None and ray.intersects(tall): D[k] = min(D[k], Point(p).distance(ray.intersection(tall)))
            F2 = np.minimum(D, 11); s = np.array([sum(F2[(k+j) % 48]*(1 if abs(j) < 5 else .7) for j in range(-6, 7)) for k in range(48)]); k = int(s.argmax()); cand.append((s[k]*(.6 if tall is not None and tall.distance(Point(p)) < 1.5 else 1.), p, A[k], np.sort(F2[(k+np.arange(-6, 7)) % 48])[2]))
        d = [np.array(x['arrival'][:2])+o[:2] for x in c.doors if x['room'] == r.id]; size = math.sqrt(r.poly.area); first = max(cand, key=lambda x: x[0]*(1-.25*(min(np.hypot(*(x[1]-q)) for q in d)/size if d else 0))); second = max(cand, key=lambda x: x[0]*(.5+.5*min(1, np.hypot(*(x[1]-first[1]))/size)*(1-math.cos(x[2]-first[2]))/2))
        key = next((q for w in ('altar', 'counter', 'open hearth', 'hearth', 'forge', 'factor\'s bench', 'public balance', 'own wall') for q in c.reserves if q['room'] == r.id and q['role'] == w), None)
        if key is not None:          # a third eye on what the room is for
            at = np.array(key['position'][:2])+o[:2]; n = np.array([-math.sin(key['position'][3]), math.cos(key['position'][3])]); good = [(-abs(math.dist(p, at)-min(6.5, size*.9))-2.5*abs(float(np.linalg.det(np.array([n, (p-at)/max(math.dist(p, at), .1)]))))-(4 if (p-at) @ n < .5 and key['wall'] is not None else 0)-3*bool(tall is not None and LineString([p, at]).intersects(tall.buffer(-.12)))-3*bool(tall is not None and tall.distance(Point(p)) < 1.5), i) for i, (_, p, _, _) in enumerate(cand) if r.poly.buffer(-.05).contains(LineString([p, p+(at-p)*.85]))]
            if good: p = cand[max(good)[1]][1]; V[key_(r)+'c'] = ([*(p-o[:2]), z+1.62], [*(at-o[:2]), z+1.3], 18)
        for t, (_, p, a, _) in zip('ab', (first, second)): V[key_(r)+t] = ([*(p-o[:2]), z+1.62], [*(p-o[:2]+5*np.array([math.cos(a), math.sin(a)])), z+1.40], 16)
    return V


def key_(r): return r.id.split('.', 1)[1]


def count(c):
    p = {k: (m.count, len(m.merged())) for k, m in c.pieces.items()}; R = [q['piece'] for q in c.refs]; return dict(triangles=sum(p[k][0] for k in R), draws=sum(p[k][1] for k in R), placed=len(R), models=len(set(R)), sheets=len({s for k in set(R) for s in c.pieces[k].parts}), lights=len(c.lights), heaviest=max(p.items(), key=lambda x: x[1][0]))


def _job(q):
    (k, view), a, loud = q; t = time.time()
    try:
        c = make(layout.cells()[k]); n = count(c); line = f"{k:18s} {n['triangles']:6d} tris {n['draws']:3d} draws {n['placed']:3d} placed {n['models']:3d} models {n['sheets']:2d} sheets {n['lights']:2d} lights; heaviest {n['heaviest'][0]} {n['heaviest'][1][0]}  {time.time()-t:.1f} s  "+' '.join(c.fault)
        if loud: print(line)
        if view:
            V = eyes(c); V = V if view == 'all' else {x: V[x] for x in view.split(',') if x in V}; picture(c, a.out, a.grey, V, tuple(map(int, a.size.split('x'))), a.spp, furnished=a.furnished)
        return k, line, None
    except Exception as e:
        if loud: raise
        import traceback; r = traceback.extract_tb(e.__traceback__)[-1]; return k, '', f'{e!r} {Path(r.filename).name}:{r.lineno}'


if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('cells', nargs='*'); a.add_argument('--view', nargs='?', const='all'); a.add_argument('--out', default='/tmp/rooms'); a.add_argument('--grey', action='store_true'); a.add_argument('--furnished', action='store_true', help='with rooms/furnish/<cell>.json as plain shapes'); a.add_argument('--spp', type=int, default=8); a.add_argument('--size', default='1000x562'); a = a.parse_args(); t = time.time(); cs = layout.cells(); print('planned', round(time.time()-t, 1), 's')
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
