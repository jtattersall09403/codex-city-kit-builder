"""The open spaces of Tsonac as docs/spaces-for-dressing.md asks for them, measured on the built collision.

`rows(city, world)` is called by the export. Ways are the widest walk between the ways in, and their width is what the
built city really leaves free; pitches are the stall frames that stand, then free ground found beside no way.
"""
import heapq
from math import pi, atan2, hypot
import numpy as np
from scipy.ndimage import distance_transform_edt
from shapely import Point, Polygon, LineString, box, unary_union
import ts_build as B
import ts_plan as T
import ts_points
from ts_plan import U
from ts_walk import walk, STEP

INFO = dict(
    HistSquare=('Hist Square', 'court', 'talk, ceremony and passing trade round the Hist', 'the tree-minders'), CouncilWalk=('Council Walk', 'street', 'petitioners going in to the Xanmeer', 'the council'),
    PetitionCourt=('Petition Court', 'court', 'waiting to be heard', 'the council'), TempleBack=('Behind the Xanmeer', 'street', 'the quiet way round the pyramid', 'the council'),
    DreamCourt=('Dream Court', 'court', 'those who have come to be listened to', 'the tree-minders'), WestWay=('Tselan West Way', 'street', 'the climb from Hist Square to the Tselan gate', 'the city'),
    Fountain=('Fountain Court', 'court', 'drawing water', 'the elders'), MasonsLane=("Masons' Lane", 'street', 'the way between workshops and square', 'the masons'),
    BreakersCourt=("Breakers' Court", 'yard', 'rough stone broken to size', 'the quarry crews'), HearthCourt=('Hearth Court', 'yard', 'forge work and mending', 'the smith'),
    RoofWalk=('Roof Walk', 'street', 'the upper street of homes', 'the masons'), CartPass=('Cart Pass', 'yard', 'carts, hides and wheels', 'the wheelwright'),
    QuayStairNorth=('North Quay Stair', 'street', 'the short way down to the crane', 'the masons'), WaterStair=('Water Stair', 'street', 'the covered way from square to quay', 'the city'),
    QuayTerrace=('Quay Terrace', 'street', 'a landing over the rootworm ring', 'the city'), MarketNorth=('Upper Market', 'market', 'fruit, sap and cloth', 'the stall keepers'),
    Market=('Tsonac Market', 'market', 'food and wares from the Thorn road', 'the stall keepers'), BankWalk=('Bank Walk', 'street', 'the way down the bank to the quay', 'the fishers'),
    ThornCauseway=('Thorn Gate', 'gate', 'arrivals from Thorn', 'the watch'), Quay=('Raft Quay', 'quay', 'rafts, stone and the rootworm', 'the raft crews'), Cargo=("Carvers' Landing", 'yard', 'stone landed, stacked and carved', 'the carvers'))
TRADE = dict(Quay='fish', Market='food', MarketNorth='fruit', HearthCourt='metalwork', CartPass='hides', Cargo='carved stone', HistSquare='charms')


def rows(c, world, slots, walked=None):
    tri, L, seen = walked or walk(c)
    ox, oy = -56, -48
    nx, ny = L.shape[2], L.shape[1]
    X, Y = ox + np.arange(nx) * STEP, oy + np.arange(ny) * STEP
    # the reached surface nearest the street's own height
    base = np.full((ny, nx), np.nan); who = np.full((ny, nx), '', object)
    for j in range(ny):
        for i in range(nx):
            k, z, w = T.RASTER.at(X[i], Y[j])
            if k in (1, 2):
                base[j, i] = z; who[j, i] = w
    D = np.where(seen, np.abs(L - base), 9.)
    foot = np.nanmin(np.where(np.isnan(D), 9, D), 0) < .5
    clear = distance_transform_edt(foot) * STEP + STEP        # a body already keeps one cell off
    cell = lambda p: (int(round((p[1] - oy) / STEP)), int(round((p[0] - ox) / STEP)))
    spot = lambda j, i: (X[i], Y[j], float(base[j, i]))

    ends = {}                               # ways in: where a street meets another
    def join(a, b, p, label):
        if a in INFO:
            ends.setdefault(a, []).append((p, label, b))
    for j in range(0, ny - 1):
        for i in range(0, nx - 1):
            for dj, di in ((0, 1), (1, 0)):
                a, b = who[j, i], who[j + dj, i + di]
                if a and b and a != b and foot[j, i] and foot[j + dj, i + di] and abs(base[j, i] - base[j + dj, i + di]) < .46:
                    join(a, b, spot(j, i), b); join(b, a, spot(j + dj, i + di), a)
    title = lambda n: INFO[n][0] if n in INFO else {'MarketStair': 'the market stair', 'LandingStair': 'the landing stair', 'PupilPass': 'the pupils\' pass'}.get(n, n)

    def widest(a, b, inside):
        """The walk from a to b that keeps farthest from everything."""
        s, t = cell(a), cell(b)
        Q, best, prev = [(0., s)], {s: 0.}, {}
        while Q:
            d, p = heapq.heappop(Q)
            if p == t:
                break
            if d > best[p]:
                continue
            for dj in (-1, 0, 1):
                for di in (-1, 0, 1):
                    q = (p[0] + dj, p[1] + di)
                    if (dj or di) and 0 <= q[0] < ny and 0 <= q[1] < nx and foot[q] and inside[q]:
                        e = d + hypot(dj, di) * (1 + 3 / max(clear[q], .2) ** 2)
                        if e < best.get(q, 1e9):
                            best[q] = e; prev[q] = p; heapq.heappush(Q, (e, q))
        if t not in best:
            return None
        P = [t]
        while P[-1] != s:
            P.append(prev[P[-1]])
        P = P[::-1]
        core = P[2:-2] or P
        line = LineString([spot(*p) for p in P]) if len(P) > 1 else None
        return line and (line.simplify(.3), 2 * min(float(clear[p]) for p in core))

    stalls = [r for r in c.reserve if r['kind'] == 'stall keeper']
    out, report = [], []
    for name, (title_, use, what, holder) in INFO.items():
        poly = unary_union([box(*T.m2(q)) for q in T.FLATS[name]] + [box(*T.m2(s[1:5])) for s in T.STAIRS if s[0] == name])
        inside = who == name
        ground = float(np.nanmedian(base[inside]))
        ways_in = []
        E = ends.get(name, [])
        for other in sorted({e[2] for e in E}):
            pts = np.array([e[0] for e in E if e[2] == other])
            while len(pts):             # one way in a run of touching cells
                near = np.linalg.norm(pts[:, :2] - pts[0, :2], axis=1) < 9
                g = pts[near]; pts = pts[~near]
                best = max(g, key=lambda p: clear[cell(p)] - .05 * np.linalg.norm(p[:2] - g[:, :2].mean(0)))
                ways_in.append((best.tolist(), title(other)))
        for g, n in (('Tselan', 'WestWay'), ('Thorn', 'ThornCauseway')):
            if n == name:
                a = T.GATES[g]['at']; p = np.array((a[0] * U, a[1] * U)); q = cell(p)
                ways_in.insert(0, ([*p.tolist(), ground if g == 'Thorn' else T.C], f'the {g} road'))
        ways = []
        for w in ways_in[1:]:
            r = widest(ways_in[0][0], w[0], inside | (clear > 0) & (who == name))
            if r:
                ways.append(dict(line=np.round(r[0].coords, 2), wide=min(3., round(r[1], 2))))
        for d in c.doors:               # to each door off this space
            a = d['yaw']; leaf = d['size'][0] if d.get('double') else B.K.LEAF[0]
            p = np.array(d['pos'][:2]) + np.array((np.cos(a), np.sin(a))) * leaf / 2
            o = np.array((np.sin(a), -np.cos(a)))
            for s in np.arange(1., 4.5, .25):
                q = p + o * s
                if who[cell(q)] == name and foot[cell(q)]:
                    r = widest(ways_in[0][0], (*q, 0), inside)
                    if r and r[0].length > 1:
                        ways.append(dict(line=np.round(r[0].coords, 2), wide=min(3., max(.9, round(r[1], 2))), door=slots[d['name']]))
                    break
        lanes = unary_union([LineString(w['line'][:, :2]).buffer(max(.6, min(w['wide'], 3.) / 2)) for w in ways]) if ways else Polygon()
        pitches = [dict(role='stall, its frame is built', built=True, at=r['pos'], turn=r['yaw'], size=[2.6, 1.8], trade=TRADE.get(name, 'food')) for r in stalls if who[cell(r['pos'])] == name or poly.buffer(1).contains(Point(r['pos'][:2]))]
        want = dict(market=5, quay=5, yard=2, court=2).get(use, 0)
        taken = [box(p['at'][0] - 1.8, p['at'][1] - 1.8, p['at'][0] + 1.8, p['at'][1] + 1.8) for p in pitches]
        for j, i in sorted(zip(*np.where(inside & foot)), key=lambda q: clear[q]):
            if len(pitches) >= want:
                break
            if (j + i) % 2:
                continue
            for k in range(4):
                y = k * pi / 2
                A = B.axes(y)[:2, :2]
                q = lambda x0, y0, x1, y1: Polygon([(A @ np.array(v) + (X[i], Y[j])) for v in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))])
                body, whole = q(-1.3, -.9, 1.3, .9), q(-1.3, -2.1, 1.3, 1.5)
                if not poly.contains(whole) or body.intersects(lanes) or any(whole.intersects(t) for t in taken):
                    continue
                gx, gy = np.meshgrid(np.arange(-1.2, 1.21, .4), np.arange(-2., 1.41, .4))
                P = np.column_stack((gx.ravel(), gy.ravel())) @ A.T + (X[i], Y[j])
                cs = [cell(p) for p in P]
                if all(foot[c_] for c_ in cs) and np.ptp([base[c_] for c_ in cs]) < .03:
                    pitches.append(dict(role='free ground', at=[X[i], Y[j], float(base[j, i])], turn=y, size=[2.6, 1.8], trade=TRADE.get(name, 'mending')))
                    taken.append(whole.buffer(.3))
                    break
        walls, cover = [], []
        for d in c.doors:
            a = np.array(d['wall'][0], float)[:2]; b = np.array(d['wall'][1], float)[:2]
            w0 = np.array(d['pos'][:2]); u = (b - a) / np.linalg.norm(b - a); o = np.array((u[1], -u[0]))
            if who[cell(w0 + u * .6 + o * 1.6)] != name and who[cell(w0 + u * .6 + o * 3.4)] != name:
                continue
            s0 = (w0 - a) @ u; s1 = s0 + (d['size'][0] * (1 if d.get('double') else 1) if d.get('double') else B.K.LEAF[0]); full = np.linalg.norm(b - a)
            holes = [((np.array(w['pos'][:2]) - a) @ u, w['size'][0] / 2 + .2) for w in c.windows if w['building'] == d['name'] and abs((np.array(w['pos'][:2]) - a) @ o) < .8]
            for lo, hi in ((max([0] + [h + r for h, r in holes if h < s0]), s0 - .3), (s1 + .3, min([full] + [h - r for h, r in holes if h > s1]))):
                if hi - lo >= .8:
                    walls.append(dict(a=(a + u * lo), b=(a + u * hi), ground=d['sill'], door=slots[d['name']], belongs=T.BUILD[d['name']]['who'] if d['name'] in T.BUILD else 'the council'))
        for k, v in T.BUILD.items():
            r = T.m2(v['rect'])
            for s, e in v['sides'].items():
                if e['k'] in B.OPEN:
                    dd = e['d'] * U
                    q = dict(S=(r[0], r[1], r[2], r[1] + dd), N=(r[0], r[3] - dd, r[2], r[3]), W=(r[0], r[1], r[0] + dd, r[3]), E=(r[2] - dd, r[1], r[2], r[3]))[s]
                    if box(*q).buffer(1.).intersects(poly) and abs(v['floor'] - ground) < 1.2:
                        cover.append(dict(outline=np.array(box(*q).exterior.coords)[:-1], under=v['roof'] - B.under_()))
        edges = [dict(kind='water', line=np.array([(T.QUAY_EDGE, y, T.Q) for y in (poly.bounds[1], poly.bounds[3])]))] if poly.bounds[2] > T.QUAY_EDGE - .2 and name != 'BankWalk' else []
        soil = unary_union([box(*T.m2(q)) for q in T.BEDS]).buffer(.02)
        rim = poly.boundary.intersection(soil).union(poly.boundary.intersection(T.OUTLINE.boundary.buffer(.1)))
        seams = [dict(kind='paving on earth', line=np.array(g.coords)) for g in getattr(rim, 'geoms', [rim]) if g.geom_type == 'LineString' and g.length > 1.5]
        mid = poly.representative_point()
        look = np.array((*mid.coords[0], ground + 1.6))
        views = []
        for p, _ in ways_in:
            v = look[:2] - p[:2]; n = max(np.linalg.norm(v), .1)
            views.append(dict(eye=[p[0], p[1], p[2] + 1.65], target=look if n > 3 else [p[0] + v[0] / n * 6, p[1] + v[1] / n * 6, p[2] + 1.5]))
        views.append(dict(eye=[-30.2, T.PYR['y'], B.SUMMIT + 1.65] if name in ('HistSquare', 'Quay', 'WestWay', 'MarketNorth') else [T.QUAY_EDGE - 1, -2., T.Q + 1.65], target=look, note='far'))
        w3 = lambda p: world(p); w2 = lambda p: world((p[0], p[1], 0))[:2]
        shell = poly if poly.geom_type == 'Polygon' else poly.convex_hull
        out.append(dict(id=''.join('-' + q.lower() if q.isupper() else q for q in name).strip('-'), name=title_, serves=ts_points.SPACES.get(name, []), use=use, **{'for': what}, holder=holder, outline=[w2(p) for p in list(shell.exterior.coords)[:-1]], ground=world((0, 0, ground))[2],
                        ways_in=[dict(at=w3(p), **{'from': n}, main=i == 0) for i, (p, n) in enumerate(ways_in)],
                        ways=[dict(line=[w3(p) for p in w['line']], wide=w['wide'], **{'for': 'a door' if 'door' in w else 'people'}, **({'door': w['door']} if 'door' in w else {})) for w in ways],
                        pitches=[dict(p, at=w3(p['at']), turn=round(-p['turn'], 4)) for p in pitches], walls=[dict(w, a=w2(w['a']), b=w2(w['b']), ground=world((0, 0, w['ground']))[2]) for w in walls],
                        edges=[dict(e, line=[w3(p) for p in e['line']]) for e in edges], cover=[dict(outline=[w2(p) for p in q['outline']], under=world((0, 0, q['under']))[2]) for q in cover],
                        seams=[dict(s, line=[w3((*p[:2], ground)) for p in s['line']]) for s in seams], views=[dict(v, eye=w3(v['eye']), target=w3(v['target'])) for v in views]))
        report.append((name, len(ways_in), [w['wide'] for w in ways], len(pitches), len(walls)))
    return dict(spaces=out), report
