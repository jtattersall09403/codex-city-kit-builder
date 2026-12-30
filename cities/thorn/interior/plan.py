"""Every enterable building of Thorn as rooms: rings, storeys, openings, links between lots and stairs.

Reads ../build (the exterior's own code), so an opening cut outside is the opening seen inside. No meshes.
Run: python plan.py    prints one line a cell and every fault.
"""
import math, sys
from functools import lru_cache
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/'build'), str(HERE.parents[2]/'kits/core')]
import numpy as np
import shapely as sh
from shapely.geometry import Polygon, LineString, Point, box
pass
_me = sys.modules.get('plan')
import importlib.util
def _load(name, path):
    s = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(s); sys.modules[name] = m; s.loader.exec_module(m); return m
sys.modules.pop('plan', None)
outside = _load('plan', HERE.parent/'build/plan.py')
import shell
if _me is not None: sys.modules['plan'] = _me
from lite.rooms import Room, Cell, Hole, fit, stairs, seat, ring_of, biggest
from lite.mesh import inset
import sites

SLAB = .3
WALL = dict(dres=.5, civic=.5, velothi=.5, tile=.4, timber=.32, reed=.3, imperial=.5)


@lru_cache(None)
def openings():
    """Doors and windows the exterior cuts, by lot: (kind, edge, centre xy, sill z, width, height, reference)."""
    out = {}; rows = []; keep = shell.opening
    def spy(m, f, o, depth, *a, **k):
        q = f.at((o[:, 0].min()+o[:, 0].max())/2, o[:, 1].min()); rows.append((f, q, float(np.ptp(o[:, 0])), float(np.ptp(o[:, 1])), depth)); return keep(m, f, o, depth, *a, **k)
    shell.opening = spy
    for b in outside.buildings().values():
        for l in b['lots']:
            rows.clear(); P = np.array(l['poly']); r = []
            if b['kind'] in ('house', 'stilt'):
                shell.shell(l)
                for f, q, w, t, d in rows:
                    e = int(np.argmin([np.hypot(*(f.bl[:2]-p)) for p in P])); r.append(dict(kind={.38: 'door', .45: 'shop'}.get(d, 'window'), edge=e, at=q[:2], z=q[2], w=w, t=t))
            else:
                for d in l['doors']: q, n = outside.world(l['edges'][d['edge']], d['t']); r.append(dict(kind='door', edge=d['edge'], at=q, z=d['sill'], w=d['width'], t=d['height']))
                for e in range(len(P)):
                    E = l['edges'][e]; n = int((E['length']-.8)//3.2)
                    if ':' in E['faces'] or E['faces'] in ('curtain', 'open'): continue
                    for s in range(n):
                        q, _ = outside.world(E, (s+.5)/n)
                        for k in range(l['storeys']):
                            if k == 0 and any(d['edge'] == e and abs(d['t']-(s+.5)/n)*E['length'] < 2.2 for d in l['doors']): continue
                            r.append(dict(kind='window', edge=e, at=q, z=l['floor']+k*l['storey_m']+(1.45 if k == 0 else .85), w=.8, t=1.15 if k == 0 else 1.5))
            for d in l['doors']:
                q, n = outside.world(l['edges'][d['edge']], d['t']); c = [x for x in r if x['kind'] == 'door' and np.hypot(*(x['at']-q)) < .1]; c[0]['ref'] = d['id']; c[0]['out'] = n
            out[l['id']] = r
    shell.opening = keep; return out


def lot_rooms(b, l):
    """The storeys of one lot, bottom to top."""
    st = b['style']; P = np.array(l['poly']); n = len(P); T = WALL[st]; T = min(T, .3) if Polygon(P).area < 27 or l['id'] in sites.SPLIT else T; rooms = []; own = l['id']; door = next((q['at'] for q in openings()[own] if q['kind'] == 'door'), None) if own in sites.SPLIT else None
    lean = shell.LEAN if st in ('dres', 'civic', 'velothi') and l['roof'] != 'barrel' else (.03 if st == 'imperial' else 0.)
    tilt = [lean if shell.beside(l, e) is None else 0. for e in l['edges']]; h = l['storey_m']
    kind = ['party' if e['faces'].startswith('party') else 'curtain' if e['faces'] == 'curtain' else 'open' if e['faces'] == 'open' else 'street' for e in l['edges']]
    base = [T if k in ('street', 'curtain') else .2 if k == 'open' else T*.7 for k in kind]
    form = sites.FORM.get(own); ns = 1 if form in ('tall', 'dome') else l['storeys']
    for k in range(ns):
        thick = [t+x*h*(k+.6) for t, x in zip(base, tilt)]; ring, src = fit(P, thick, .3 if door is not None else .42, near=door)
        r = Room(f'{own}.{k}', ring, src, l['floor']+k*h, (h if ns == l['storeys'] else h*l['storeys'])-SLAB, own, k); r.kind = [kind[s] if s >= 0 else 'solid' for s in src]; r.style = st; r.top = k == ns-1; r.roof = l['roof'] if r.top else None; r.wall = thick; r.lotdata = l; r.building = b['id']; rooms.append(r)
        for q in openings()[own]:
            if not (r.z-.3 <= q['z'] < r.z+r.h-.4): continue
            if q['kind'] == 'door' and k: continue
            if form == 'dome' and q['z'] > r.z+2.2: continue
            c = [i for i in range(r.n) if r.src[i] == q['edge']]
            if q['kind'] == 'door':          # the wall behind the door may have been drawn as part of its neighbour
                c += sorted([i for i in range(r.n) if i not in c and -r.inward(i) @ q['out'] > .8 and r.length(i) > q['w']+.3 and LineString(r.ends(i)).distance(Point(q['at'])) < 1.9], key=lambda i: LineString(r.ends(i)).distance(Point(q['at'])))
            for i in c:
                s = r.s_of(i, q['at']); L = r.length(i); w = q['w']; m = .12 if q['kind'] == 'door' else .2
                if q['kind'] == 'door' and not (w/2+m < s < L-w/2-m): s = float(np.clip(s, w/2+m, L-w/2-m)) if L > w+2*m else s
                if not (w/2+m-.01 <= s <= L-w/2-m+.01): continue
                t = min(q['t'], r.h-.12-(q['z']-r.z))
                if q['kind'] == 'window' and q['z']-r.z < .95: up = .95-(q['z']-r.z); q = dict(q, z=q['z']+up); t -= up      # inside, a sill high enough to stand a chest or bench under
                r.holes[i].append(Hole(q['kind'], s, w, max(0., q['z']-r.z), t, max(.2, LineString(r.ends(i)).distance(Point(q['at']))) if q['kind'] == 'door' else min(.42, thick[q['edge']]), q.get('ref', '')))
                r.claim(i, s-w/2-.16, s+w/2+.16, q['kind']); break
            else:
                if q['kind'] == 'door': r.info.setdefault('fault', []).append('door '+q['ref']+' does not land')
        if form == 'dome': sites.dome(r)
    return rooms


def link(cell, A, B):
    """Join two lots of a building where their walls meet and floors are within a few steps."""
    best = None
    for a in A:
        for b in B:
            dz = b.z-a.z
            if abs(dz) > 1.25 or (b if dz >= 0 else a).h < .35+1.95 or (a if dz >= 0 else b).h-.1-abs(dz) < 1.95: continue
            for i in range(a.n):
                for j in range(b.n):
                    p, q = a.ends(i); u = (q-p)/np.hypot(*(q-p)); c, d = b.ends(j); v = (d-c)/np.hypot(*(d-c))
                    if u @ v > -.985: continue
                    gap = (c-p) @ np.array([u[1], -u[0]])
                    if not -.05 < gap < 1.6: continue
                    x = sorted(((c-p) @ u, (d-p) @ u)); lo, hi = max(0, x[0]), min(a.length(i), x[1])
                    for w in (1.5, 1.25, 1.05):
                        if hi-lo < w+.3: continue
                        for m in np.linspace(lo+w/2+.15, hi-w/2-.15, 7):
                            at = p+u*m; s1, s2 = a.s_of(i, at), b.s_of(j, at)
                            if any(x0 < s1+w/2+.1 and x1 > s1-w/2-.1 for x0, x1, _ in a.claims[i]) or any(x0 < s2+w/2+.1 and x1 > s2-w/2-.1 for x0, x1, _ in b.claims[j]): continue
                            cost = abs(dz)*2+a.level*.4+b.level*.4+abs(m-(lo+hi)/2)*.3+(1.5-w)
                            if best is None or cost < best[0]: best = (cost, a, i, s1, b, j, s2, w, gap, dz)
                        break
    if not best: return False
    _, a, i, s1, b, j, s2, w, gap, dz = best; h0 = abs(dz); lowr, hir = (a, b) if dz >= 0 else (b, a); t = min(2.3, hir.h-.35, lowr.h-.1-h0 if h0 > .02 else lowr.h-.35)
    for r, k, s, o in ((a, i, s1, b), (b, j, s2, a)):
        up = o.z-r.z; r.holes[k].append(Hole('link', s, w, max(0., up), t if up <= 0 else t, max(.05, gap/2), o.id, dict(rise=up))); r.claim(k, s-w/2-.15, s+w/2+.15, 'link')
        if up > .02:
            n = math.ceil(up/.2-1e-6); g = .28; f = [r.spot(k, s-w/2-.02), r.spot(k, s+w/2+.02)]; m = r.inward(k); T = []
            for q in range(n if up > .21 else 0): T.append((ring_of(Polygon([f[0]+m*0, f[1]+m*0, f[1]+m*(g*(n-1-q)+.13), f[0]+m*(g*(n-1-q)+.13)])), r.z+(q+1)*up/n-(.004 if q == n-1 else 0)))          # the last is the sill itself, a stone before the wall
            r.info.setdefault('steps', []).append((T, k, s, w, up, n)); r.solid.append(Polygon([f[0], f[1], f[1]+m*(g*(n-1)+.7), f[0]+m*(g*(n-1)+.7)])); r.holes[k][-1].t = min(t, r.h-.1-up)
        else: r.solid.append(Polygon([r.spot(k, s-w/2), r.spot(k, s+w/2), r.spot(k, s+w/2, .7), r.spot(k, s-w/2, .7)]))
    cell.links.append((a.id, b.id, dz)); return True


def cells():
    """The plan, kept on disk until any file it reads changes."""
    import hashlib, pickle
    B = HERE.parent; root = HERE.parents[2]; files = [HERE/'plan.py', HERE/'sites.py', HERE/'ship.py', *sorted((B/'build').glob('*.py')), root/'kits/core/lite/rooms.py', root/'kits/core/lite/mesh.py', root/'kits/core/lite/parts.py', B/'blocks/district.json', B/'authority/assignments.json']
    key = hashlib.sha1(b''.join(f.read_bytes() for f in files if f.exists())).hexdigest()[:16]; p = root/'work/thorn-interior'/f'plan-{key}.pickle'
    if p.exists(): return pickle.loads(p.read_bytes())
    c = _cells(); p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(pickle.dumps(c)); return c


def _cells():
    """Lots of one building joined where they can be; what cannot be joined is a cell of its own."""
    out = {}
    for b in outside.buildings().values():
        if not b['enter']: continue
        lots = {l['id']: lot_rooms(b, l) for l in b['lots']}; ids = list(lots); group = {i: i for i in ids}; C = Cell(b['id'])
        for rs in lots.values():
            for r in rs:
                for i in range(r.n):
                    for h in r.holes[i]:
                        if h.kind == 'door': m = r.inward(i); r.solid.append(Polygon([r.spot(i, h.s-h.w/2), r.spot(i, h.s+h.w/2), r.spot(i, h.s+h.w/2, 1.), r.spot(i, h.s-h.w/2, 1.)]))
        pairs = [(x, y) for k, x in enumerate(ids) for y in ids[k+1:]]
        hasdoor = {l['id']: bool(l['doors']) for l in b['lots']}
        for x, y in sorted(pairs, key=lambda p: hasdoor[p[0]]+hasdoor[p[1]]):
            if group[x] != group[y] and link(C, lots[x], lots[y]): g, k = group[x], group[y]; group = {i: g if v == k else v for i, v in group.items()}
        seen = []
        for g in dict.fromkeys(group.values()):
            c = Cell(b['id'] if not seen else f"{b['id']}.{len(seen)}"); seen.append(g); c.building = b; c.lots = [i for i in ids if group[i] == g]; c.links = [q for q in C.links if q[0].rsplit('.', 1)[0] in c.lots]
            for i in c.lots:
                stair_up(c, lots[i])
                if sites.FORM.get(i) == 'gallery' and len(lots[i]) > 1: sites.gallery(*lots[i][:2])
                M = sites.ROOMS.get(b['id'], sites.ROOMS[None])
                for r in lots[i]: c.rooms += sites.divide(r, M[min(r.level, 1)])
            out[c.id] = c
    import ship
    out['SaltriceQueen'] = ship.cell(stair_up, sites.divide)
    return out


FOOT = {'ResinShop.0.0', 'Canal23.0.0', 'Canal23.1.0'}          # rooms whose stair would start in a corner nobody can walk into


def stair_up(c, rs):
    for lo, up in zip(list(rs), list(rs)[1:]):
        big = lo.poly.area; wide = [1.35] if big > 150 else []; wide += [1.2] if big > 26 else []; avoid = [i for i, k in enumerate(lo.kind) if k == 'street']
        avoid = {lo.src[i] for i in avoid}; st = None
        for w, ex, gs in () if up.id in sites.SHUT else (*((w, 1.1, (.27, .25)) for w in wide), (1.05, 1.05, (.27, .25)), (.95, 1.05, (.27, .25)), (.9, 1., (.27, .25, .235)), (.8, .9, (.25, .235, .22, .205)), (.72, .72, (.22, .205, .19))):
            for walk, slack in ((.6, .5), (.6, .9), (.46, .6), (.31, .36)):          # the widest way to every door first
                st = stairs(lo, up, w, gs, avoid, exit=ex, walk=walk, slack=slack, clear=.4 if lo.id in FOOT else 0.)
                if st: break
            if st: break
        if st: seat(lo, up, st); lo.info['well'] = st.well; up.info.setdefault('below', []).append(st)
        else:
            c.notes.append(f'no stair fits from {lo.id} to {up.id}: the storey above is shut off'); k = rs.index(up)
            for q in rs[k:]: q.shut = True
            lo.top = True; lo.sealed = True; del rs[k:]; return


if __name__ == '__main__':
    sys.modules['plan'] = sys.modules['__main__']
    import time; t = time.time(); cs = _cells(); faults = 0; doors = set()
    for c in cs.values():
        d = [h.ref for r in c.rooms for hs in r.holes for h in hs if h.kind == 'door']; doors |= set(d)
        print(f"{c.id:20s} rooms {len(c.rooms)} area {sum(r.floor.area for r in c.rooms):6.1f} doors {len(d)} links {[(a.split('.',1)[1], b.split('.',1)[1], round(z,2)) for a,b,z in c.links]} stairs {[(len(s.flights), round(s.width,2), s.flights[0][3]) for r in c.rooms for s in r.stairs]} win {sum(h.kind in ('window','shop') for r in c.rooms for hs in r.holes for h in hs)}")
        for q in c.notes+[f for r in c.rooms for f in r.info.get('fault', [])]+([] if d else ['NO DOOR']): print('    !', q); faults += 1
    want = {d['id'] for b in outside.buildings().values() if b['enter'] for l in b['lots'] for d in l['doors']}
    print(len(cs), 'cells', sum(len(c.rooms) for c in cs.values()), 'rooms', len(doors), 'of', len(want), 'doors', faults, 'faults', round(time.time()-t, 1), 's'); print('missing doors', sorted(want-doors))
