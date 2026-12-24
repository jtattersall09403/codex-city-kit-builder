"""Water's edge: island quay, bridge, the hall's low quay, the stilt row, jetties; and Fort Thornmoth."""
import json, math
import numpy as np
import shapely as sh
from shapely.geometry import shape, Polygon, Point, LineString, box
from shapely.ops import unary_union
import skins
from skins import TRIM, OPEN, RELIEF, CLOTH, cell
from lite import collide
from lite.mesh import Mesh, Face, inset, TILE
from lite.parts import outline, opening, band, panel, ringstrip, roof
from lime import walled
from ground import district, QUAY, QUAY_Z, SITE
from plan import FORT_Z
import streets

DECK = 2.4


def ring(p): return np.array(sh.orient_polygons(p).exterior.coords)[:-1, :2]


def quaywall(m, P, z, foot=-3.2, gaps=(), mat='ashlar', strip='key', parapet=()):
    """Battered retaining wall with a carved course and a coping. gaps: edges left plain below ground."""
    n = len(P); O = inset(P, -.35); k = 4.
    for i in range(n):
        if i in gaps: continue
        j = (i+1) % n; L = np.hypot(*(P[j]-P[i])); u = L/k; c = max(1, int(L/8))
        for a in range(c):
            t0, t1 = a/c, (a+1)/c; q = lambda R, t: R[i]+(R[j]-R[i])*t
            m.quad(mat, [*q(O, t0), foot], [*q(O, t1), foot], [*q(P, t1), z-.7], [*q(P, t0), z-.7], None, [.38, .38, .9, .9])
        v0, v1 = TRIM[strip][:2]; m.quad('trim', [*P[i], z-.7], [*P[j], z-.7], [*P[j], z-.2], [*P[i], z-.2], [(0, v0), (u, v0), (u, v1), (0, v1)], .9)
        C, I = inset(P, -.12), inset(P, .5); m.quad('ashlar', [*C[i], z-.2], [*C[j], z-.2], [*C[j], z+.04], [*C[i], z+.04]); m.quad('ashlar', [*C[i], z+.04], [*C[j], z+.04], [*I[j], z+.04], [*I[i], z+.04]); m.quad('ashlar', [*P[i], z-.2], [*P[j], z-.2], [*C[j], z-.2], [*C[i], z-.2], None, .5)
        e_ = (P[j]-P[i])/L; b_ = np.array([-e_[1], e_[0]]); m.hull([[*(R+b_*d), h] for R in (P[i], P[j]) for d, h in ((-.33, foot), (0, z), (.5, z), (.5, foot))])
        if i in parapet: low(m, P[i], P[j], z)


def low(m, a, b, z, h=.85, t=.34, mat='ashlar'):
    """Low parapet wall between two points, coped, with end piers."""
    a, b = np.array(a), np.array(b); L = np.hypot(*(b-a)); u = (b-a)/L; n = np.array([u[1], -u[0]]); a = a-n*t; b = b-n*t; y = math.atan2(u[1], u[0]); c = (a+b)/2+n*t/2
    m.box(mat, [*c, z], (L, t, h-.14), y, .92, 1., 'b'); m.box('trim', [*c, z+h-.14], (L, t+.14, .14), y, 1., 1., '', [(0, .5625), (L/4, .5625), (L/4, .6), (0, .6)])
    for p in (a, b): m.box(mat, [*(p+n*t/2), z], (.6, .6, h+.2), y, .95, .94, 'b')
    m.solid([*c, z+h/2], (L, t, h+.6), y)


def flight(m, c, yaw, w, z0, z1, run=.36, mat='ashlar', cheeks=True):
    """Straight steps down from z1 to z0; c is the head, travel along yaw."""
    n = max(1, round((z1-z0)/.17)); r = (z1-z0)/n; u = np.array([math.cos(yaw), math.sin(yaw)]); v = np.array([-u[1], u[0]]); c = np.array(c, float); P = lambda s, t, z: np.array([*(c+u*s+v*t), z])
    for i in range(n):
        z = z1-r*(i+1); m.quad(mat, P(i*run, -w/2, z), P(i*run, w/2, z), P(i*run, w/2, z+r), P(i*run, -w/2, z+r), None, .62); m.quad(mat, P(i*run, -w/2, z), P((i+1)*run, -w/2, z), P((i+1)*run, w/2, z), P(i*run, w/2, z), None, .98)
        m.solid(P((i+.5)*run, 0, z-.6), (run, w, 1.2), yaw)
    e = n*run
    for g in (-1, 1):
        a, b = P(0, g*w/2, 0), P(e, g*w/2, 0); q = [[*a[:2], z0-1.6], [*b[:2], z0-1.6], [*b[:2], z0+.35], [*a[:2], z1+.35]]; m.quad(mat, *(q if g < 0 else q[::-1]), None, .8)
        if cheeks:
            o = P(0, g*(w/2+.35), 0), P(e, g*(w/2+.35), 0); q = [[*o[0][:2], z0-1.6], [*o[1][:2], z0-1.6], [*o[1][:2], z0+.35], [*o[0][:2], z1+.35]]; m.quad(mat, *(q if g < 0 else q[::-1]), None, .8)
            t = [[*a[:2], z1+.35], [*o[0][:2], z1+.35], [*o[1][:2], z0+.35], [*b[:2], z0+.35]]; m.quad(mat, *(t[::-1] if g > 0 else t)); q = [[*b[:2], z0-1.6], [*o[1][:2], z0-1.6], [*o[1][:2], z0+.35], [*b[:2], z0+.35]]; m.quad(mat, *(q[::-1] if g < 0 else q)); q = [[*a[:2], z0], [*o[0][:2], z0], [*o[0][:2], z1+.35], [*a[:2], z1+.35]]; m.quad(mat, *(q if g < 0 else q[::-1]))
    return e


def pave(m, g, z, mat='flags'):
    collide.slab(m, g, lambda x, y: np.full(len(x), float(z)), .6, 12., .97); g = sh.segmentize(g, 6.)
    for p in streets.parts(g): streets.floor(m, p, mat, lambda x, y: np.full(len(np.atleast_1d(x)), z), 9.)


def island():
    """Outline, paving and the working edge. The plots stay open for their buildings."""
    d = district(); sp = [shape(s['footprint']) for k, s in d['spaces'].items() if shape(s['footprint']).centroid.x > 36]; pl = [shape(p['footprint']) for p in d['plots'].values() if shape(p['footprint']).centroid.x > 30]
    out = unary_union(sp+pl).buffer(1.2, join_style=2).buffer(-1.2, join_style=2).buffer(.02); out = max(sh.get_parts(out), key=lambda p: p.area); out = Polygon(out.exterior).simplify(.4); return out, unary_union(pl)


def bridge():
    """Stone deck on timber bents over masonry piers; rises a little for boats."""
    out = {}; z = lambda x: DECK+1.15*(1-((x-12)/25.)**2); w = 3.0; ys = -94.; hang = []
    for s in range(5):
        m = Mesh(); x0 = -13+s*10; X = np.linspace(x0, x0+10, 5)
        for a, b in zip(X, X[1:]):
            A, B = z(a), z(b); m.quad('setts', (a, ys-w, A), (b, ys-w, B), (b, ys+w, B), (a, ys+w, A), None, .95); m.solid(((a+b)/2, ys, (A+B)/2-.3), (b-a+.05, 2*w, .6))
            m.quad('wood', (b, ys-w, B-.55), (a, ys-w, A-.55), (a, ys+w, A-.55), (b, ys+w, B-.55), None, .45)
            for g in (-1, 1):
                if g > 0 and abs(a+5.5) < .01: flight(m, (-4.55, ys+w-.05), math.pi/2, 1.7, DECK, round(z(-4.55), 2), .34, cheeks=False); continue      # the way down to the reed row
                y1, y0 = ys+g*(w+.28), ys+g*(w-.12); f = lambda q: q if g < 0 else q[::-1]
                m.quad('ashlar', *f([(a, y1, A-.6), (b, y1, B-.6), (b, y1, B+.8), (a, y1, A+.8)]), None, .92); m.quad('ashlar', *f([(b, y0, B), (a, y0, A), (a, y0, A+.8), (b, y0, B+.8)]), None, .85)
                m.quad('trim', *f([(a, y1+g*.05, A+.8), (b, y1+g*.05, B+.8), (b, y0-g*.05, B+.8), (a, y0-g*.05, A+.8)]), [(a/4, .57), (b/4, .57), (b/4, .68), (a/4, .68)]); m.quad('ashlar', *f([(a, y0, A-.6), (b, y0, B-.6), (b, y1, B-.6), (a, y1, A-.6)]), None, .5)
                m.quad('trim', *f([(a, y1+g*.03, A-.1), (b, y1+g*.03, B-.1), (b, y1+g*.03, B+.3), (a, y1+g*.03, A+.3)]), [(a/4, .25), (b/4, .25), (b/4, .375), (a/4, .375)]); m.solid(((a+b)/2, ys+g*(w+.08), (A+B)/2+.6), (b-a, .4, 1.4))
        for x in ((x0+5,) if s else (x0+5,))+((x0+10,) if s < 4 else ()):
            t = z(x)-.6; stone = abs((x+13) % 10-5) < .1
            for g in (-1, 1):
                y = ys+g*2.4; m.box('ashlar', (x, y, -3.), (1.9, 1.7, 3.9), 0, .7, .9, 'b'); m.box('trim', (x, y, .9), (1.85, 1.65, .28), 0, .9, 1., 'b', [(0, .25), (.4, .25), (.4, .375), (0, .375)]); m.solid((x, y, -1), (1.8, 1.6, 4))
                m.box('wood', (x, y, 1.18), (.42, .42, t-1.18), 0, .8, 1., 'bt')
                for h in (-1, 1): m.beam('wood', (x+h*.1, y, 1.5), (x+h*2.3, y, z(x+h*2.3)-.62), .24, .28, .75)
                m.box('ashlar', (x, ys+g*(w+.08), z(x)-.62), (.8, .72, 1.75), 0, .95, .95, 'b')
            m.beam('wood', (x, ys-3.1, t-.18), (x, ys+3.1, t-.18), .36, .38, .7, ends=True); m.beam('wood', (x, ys-2.3, 1.5), (x, ys+2.3, t-.5), .2, .24, .7)
            if stone: hang += [dict(piece='LampPost', at=np.array([x, ys+g*(w+.08), z(x)+1.1]), yaw=0., scale=.62) for g in (-1, 1)]
        out[f'Bridge_{s}'] = m
    return out, hang


def lowquay():
    """The carved hall's landing south of the bridge, with steps down from the water gate."""
    m = Mesh(); P = np.array(QUAY); P = ring(Polygon(P)); g = Polygon(P); hall = box(*[a+b for a, b in zip((-12.5, -117., .5, -107.4), (.1, .1, -.1, -.1))])
    quaywall(m, P, QUAY_Z, gaps=[i for i in range(len(P)) if (P[i][0] < -12 and P[(i+1) % len(P)][0] < -12)], strip='fretstone'); hang = []
    pave(m, g.difference(hall.buffer(-.9, join_style=2)), QUAY_Z, 'flags')
    flight(m, (-9.6, -97.1), -math.pi/2, 5.2, QUAY_Z+.015, DECK, .38)
    m.box('ashlar', (-9.6, -96.9, QUAY_Z-.5), (6., .5, DECK-QUAY_Z+.5), 0, .8, 1., 'b')
    flight(m, (9.3, -109.), 0., 4.4, -.6, QUAY_Z, .36); flight(m, (-3., -124.), -math.pi/2, 4., .9, QUAY_Z, .36)
    for a, b in (((9.4, -118.), (9.4, -111.8)), ((9.4, -106.2), (9.4, -101.)), ((9.4, -101.), (6.2, -97.2)), ((4., -124.), (9.4, -118.))): low(m, a, b, QUAY_Z, .6, .4)
    # Flower blocks at the corners and lamp plinths.
    for x, y in ((5.6, -120.6), (6.6, -102.6)): m.box('glyph', (x, y, QUAY_Z), (1.5, 1.5, .9), .4, .95, .92, 'b'); m.solid((x, y, QUAY_Z+.4), (1.4, 1.4, 1.), .4); hang.append(dict(piece='BloomBush', at=np.array([x, y, QUAY_Z+.85]), yaw=1., owner='square|bed'))
    for x, y in ((3.2, -104.6), (3.2, -119.6), (8.6, -112.2)): hang.append(dict(piece='LampPost', at=np.array([x, y, QUAY_Z]), yaw=0.))
    hang.append(dict(piece='Stele', at=np.array([-1.6, -103., QUAY_Z]), yaw=0., scale=.74)); 
    for k, (x, y) in enumerate([(6., -107.), (6., -115.5), (-8., -121.), (3., -122.)]): hang.append(dict(piece='Stall'+['Wine', 'Ochre', 'Rust', 'Indigo'][k], at=np.array([x, y, QUAY_Z]), yaw=[1.57, 1.57, 0, 0][k]))
    return m, hang


def stilts():
    """Plank deck and piles of the reed row."""
    m = Mesh(); d = shape(district()['waterfront']['deck']); x0, y0, x1, y1 = d.bounds; x1 += .9; z = DECK-.012
    for y in np.arange(y0, y1-.1, 5): m.quad('wood', (x0, y, z), (x1, y, z), (x1, min(y+5, y1), z), (x0, min(y+5, y1), z), [(y/2, x0/2), (y/2, x1/2), ((y+5)/2, x1/2), ((y+5)/2, x0/2)], .85); m.solid(((x0+x1)/2, y+2.5, z-.15), (x1-x0, 5, .3))
    m.quad('wood', (x1, y0, z-.35), (x1, y1, z-.35), (x1, y1, z), (x1, y0, z), None, .8); m.quad('wood', (x1, y1, z-.35), (x0, y1, z-.35), (x0, y1, z), (x1, y1, z), None, .8); m.quad('wood', (x1, y0, z-.3), (x0, y0, z-.3), (x0, y1, z-.3), (x1, y1, z-.3), None, .4)
    for y in np.linspace(y0+.6, y1-.4, 14):
        for x in (x1-.15, -8.6): m.lathe('bark', (x, y, -2.8), [(.16, 0), (.13, 2.8+z-.05+(.95 if x > -6 else -.25))], 5, .8)
        m.beam('wood', (x0+.5, y, z-.45), (x1, y, z-.45), .16, .2, .6)
    for h in (.45, .85): m.beam('wood', (x1-.15, y0+.6, z+h), (x1-.15, y1-.4, z+h), .09, .1, .9)
    m.solid((x1-.12, (y0+y1)/2, z+.5), (.15, y1-y0, 1.)); hang = []
    for y in (y0+7, y0+20): jetty(m, (x1, y), 0., 5.5, 1.7); hang.append(dict(piece='Skiff', at=np.array([x1+3.6, y+2.1, -.02]), yaw=.1))
    return m, hang


def jetty(m, a, yaw, L, w, z=DECK, foot=-3.2):
    u = np.array([math.cos(yaw), math.sin(yaw)]); v = np.array([-u[1], u[0]]); a = np.array(a, float); P = lambda s, t, h: np.array([*(a+u*s+v*t), h])
    m.quad('wood', P(0, -w/2, z), P(L, -w/2, z), P(L, w/2, z), P(0, w/2, z), [(0, 0), (0, L/2), (w/2, L/2), (w/2, 0)], .85); m.quad('wood', P(0, w/2, z-.22), P(L, w/2, z-.22), P(L, -w/2, z-.22), P(0, -w/2, z-.22), None, .4)
    for g in (-1, 1): q = [P(0, g*w/2, z-.22), P(L, g*w/2, z-.22), P(L, g*w/2, z), P(0, g*w/2, z)]; m.quad('wood', *(q if g < 0 else q[::-1]), None, .8)
    m.quad('wood', P(L, -w/2, z-.22), P(L, w/2, z-.22), P(L, w/2, z), P(L, -w/2, z), None, .8)
    for s in np.arange(1.6, L+.1, max(2.4, L/max(1, round(L/3)))):
        for g in (-1, 1): m.lathe('bark', P(s-.2, g*w/2, foot), [(.17, 0), (.14, z-foot+.75)], 5, .8)
        m.beam('wood', P(s-.2, -w/2, z-.35), P(s-.2, w/2, z-.35), .18, .22, .6)
    m.solid(P(L/2, 0, z-.15), (L, w, .3), yaw)


def quayside():
    """Island paving, walls, landings and its fixed gear."""
    out = {}; hang = []; g, plots = island(); P = ring(g); m = Mesh(); quaywall(m, P, DECK, strip='key'); out['IslandWall'] = m
    for (i, j), q in streets.split_cells(g.difference(plots.buffer(-1.3, join_style=2))): m = Mesh(); pave(m, q, DECK, 'flags'); out[f'IslandPave_{i+9}_{j+9}'] = m
    m = Mesh(); d = district(); hang_ = hang.append; x1 = g.bounds[2]
    for k, r in d['outer_reserves'].items():
        x0, y0, xb, y1 = shape(r['footprint'] if 'footprint' in r else r).bounds; jetty(m, (x0-.4, (y0+y1)/2), 0., xb-x0+.4, min(4., y1-y0))
    flight(m, (60., -75.), 0., 4.5, -.7, DECK, .36); flight(m, (37.1, -61.), math.pi, 3.6, -.7, DECK, .36); out['IslandLandings'] = m
    b = plots.buffer(.3)
    for x, y, yaw, p, s in [(57.6, -66, 0., 'Crane', 1.), (57.6, -86, .3, 'Crane', .9), (68.6, -83.4, 1.6, 'Ship', .92), (30.5, -76., 1.5, 'Ship', .7), (33.4, -58., 1.3, 'Skiff', 1.), (15., -112., .5, 'Skiff', 1.), (13., -121., 1.2, 'Skiff', 1.1)]: hang_(dict(piece=p, at=np.array([x, y, 0 if p in ('Ship', 'Skiff') else DECK]), yaw=yaw, scale=s))
    e = LineString(P[[i for i in range(len(P))]+[0]]); L = e.length
    for s in np.arange(2, L, 5.2):
        q = e.interpolate(s); n = np.array([q.x, q.y]); c = np.array(g.centroid.coords[0]); o = (n-c)/np.hypot(*(n-c)); hang_(dict(piece='MooringPost', at=np.array([*(n+o*.55), -3.2]), yaw=s))
    for x, y in ((56.5, -58), (56.5, -74), (42., -92), (56.5, -40)): hang_(dict(piece='LampPost', at=np.array([x, y, DECK]), yaw=0.))
    for x, y, c in ((57.6, -79., 'Wine'), (47., -94., 'Ochre'), (57.8, -54., 'Rust'), (57.6, -72.5, 'Indigo'), (57.4, -47., 'Ochre')): hang_(dict(piece='Stall'+c, at=np.array([x, y, DECK]), yaw=1.57))
    return out, hang


def rear(m, a, b, h, L, G):
    """The back of the arcade: blind pointed bays where the street lies low enough to see it, a painted frieze under the coping."""
    F = Face([*a, 2.], [*b, 2.], [*a, h+.9], [*b, h+.9]); F = F if F.out[:2] @ np.array([(b-a)[1], -(b-a)[0]]) > 0 else Face([*b, 2.], [*a, 2.], [*b, h+.9], [*a, h+.9]); holes = []; c = max(1, int(L/2.8))
    for k in range(c):
        s = L/2+(k-(c-1)/2)*2.8; z = float(G(*F.at(s, 0, .5)[:2]))-2.; t = min(2.7, F.H-z-1.7)
        if t < 1.4 or L < 2.4: continue
        o = outline('pointed', s, z+.45, 1.5, t, 5); holes.append(o); opening(m, F, o, .14, 'plaster', backmat='plaster', rect=lambda uv: uv*.5); band(m, F, o, .2, .07, 'ashlar', (0, .07), skipbase=False)
    walled(m, F, 'plaster', holes, (1., 1.8, 3.), foot=0., tint=lambda q: np.interp(q[:, 2], [2.2, 3.2, 4.4, h], [.56, .8, .97, 1.])[:, None]*np.array([1, .96, .88])); u, w = TRIM['wine'][:2]
    m.quad('trim', *[F.at(x, y, .03) for x, y in ((0, F.H-.5), (L, F.H-.5), (L, F.H-.05), (0, F.H-.05))], [(0, u), (L/4, u), (L/4, w), (0, w)])


def yard():
    """Grain yard inside the water gate: flat court with a curved arcaded retaining wall uphill."""
    from ground import G
    d = district(); g = shape(d['spaces']['GrainYard']['footprint']); m = Mesh(); P = ring(g); n = len(P)
    for i in range(n):
        a, b = P[i], P[(i+1) % n]; L = np.hypot(*(b-a))
        if L < 1.2: continue
        nn = np.array([(b-a)[1], -(b-a)[0]])/L; h = float(np.max(G(*(a+(b-a)*np.linspace(.05, .95, 7)[:, None]+nn*1.2).T)))
        if h < 3.3: continue
        F = Face([*b, 2.2], [*a, 2.2], [*b, h+.9], [*a, h+.9]); holes = []; c = int(L/3.1)
        for k in range(c):
            if h < 5: break
            s_ = L/2+(k-(c-1)/2)*3.0+np.array([-1., 0, 1.])
            if float(np.max(G(*(b+(a-b)*(s_/L)[:, None]-nn*.3).T))) > 2.9: continue          # the hill lies against the wall here: no store opens into earth
            o = outline('round', L/2+(k-(c-1)/2)*3.0, .2, 2.1, min(3.2, h-2.8), 3); holes.append(o); opening(m, F, o, .36, 'ashlar', rect=lambda uv: cell(OPEN['gate'], uv)); band(m, F, o, .25, .08, 'ashlar', (0, .08))
        walled(m, F, 'plaster', holes, tint=lambda q: np.interp(q[:, 2], [2.2, 3.4, h], [.6, .92, 1.])[:, None]*np.array([1, .96, .88])); a3, b3 = [*b, h+.9], [*a, h+.9]; m.quad('trim', a3, b3, [*(a+nn*.55), h+.9], [*(b+nn*.55), h+.9], [(0, .5625), (L/4, .5625), (L/4, .6875), (0, .6875)]); rear(m, a+nn*.55, b+nn*.55, h, L, G); u, w = TRIM['blue'][:2]; m.quad('trim', F.at(0, F.H-.5, .06), F.at(L, F.H-.5, .06), F.at(L, F.H-.02, .06), F.at(0, F.H-.02, .06), [(0, u), (L/4, u), (L/4, w), (0, w)])
        for e_, g_ in ((a, 1), (b, -1)): q = [[*e_, 2.], [*(e_+nn*.55), 2.], [*(e_+nn*.55), h+.9], [*e_, h+.9]]; m.quad('plaster', *(q if g_ < 0 else q[::-1]), None, [.8, .8, 1., 1.] if g_ < 0 else [1., 1., .8, .8])          # closed at both ends: it is seen from Temple Walk
        m.solid([*((a+b)/2+nn*.27), (h+3)/2], (L, .55, h-1.), math.atan2(*(b-a)[::-1]))
    c = np.array(g.centroid.coords[0]); hang = [dict(piece='Crane', at=np.array([*(c+[1.5, 2.5]), 2.4]), yaw=2.4, scale=.85)]
    return m, hang


# ------------------------------------------------------------------ the fort
def banners():
    """Where the garrison's own banner hangs, two at each gate of the fort: the top of the cloth, its turn and its size. The game's piece, never a mark of ours."""
    C = np.array([(-265., -55.), (-225., -55.), (-225., -15.), (-265., -15.)]); out = []
    for i in (1, 3): u = (C[(i+1) % 4]-C[i])/40.; n = np.array([u[1], -u[0]]); out += [dict(at=(*(C[i]+u*(20+g*3.7)+n*1.17), FORT_Z+5.9), yaw=math.atan2(u[1], u[0]), size=[1., 3.]) for g in (-1, 1)]
    return out


def fort():
    """Four square towers, battlemented rubble wall, east and west gates and the jetty postern."""
    m = Mesh(); z = FORT_Z; hang = []; X0, Y0, X1, Y1 = -265., -55., -225., -15.; H = 6.2; T = 1.8; R = Mesh()
    foot = z-3.5; tint = lambda P: np.interp(P[:, 2], [foot, z, z+2, z+H], [.5, .66, .95, 1.])
    gate = {1: ('E', .5, 3.4, 4.2), 3: ('W', .5, 3.4, 4.2)}; C = np.array([(X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1)])
    for i in range(4):
        a, b = C[i], C[(i+1) % 4]; L = 40.; u = (b-a)/L; n = np.array([u[1], -u[0]]); y = math.atan2(u[1], u[0]); outs = [(20., 3.4, 4.3)] if i in gate else []
        if i == 1: outs.append((33., 1.7, 2.7))
        F = Face([*a, foot], [*b, foot], [*(a-n*.35), z+H], [*(b-n*.35), z+H]); I = Face([*(b-n*T), z-.4], [*(a-n*T), z-.4], [*(b-n*T), z+H-1.1], [*(a-n*T), z+H-1.1]); ho, hi = [], []
        for s, w, h in outs:
            o = outline('round', s, z-foot, w, h, 5); ho.append(o); p = outline('round', L-s, .4, w, h, 5); hi.append(p); A, B = F.at(o[:, 0], o[:, 1]), I.at(2*(L-s)-p[:, 0], p[:, 1])
            for q in range(1, len(o)): r = (q+1) % len(o); m.quad('rubble', A[r], A[q], B[q], B[r], None, .6)
            m.quad('setts', [*(a+u*(s-w/2)), z+.03], [*(a+u*(s+w/2)), z+.03], [*(a+u*(s+w/2)-n*T), z+.03], [*(a+u*(s-w/2)-n*T), z+.03]); band(m, F, o, .45, .12, 'rubble', (0, .15))
        panel(m, F, 'rubble', ho, tint=tint); panel(m, I, 'rubble', hi, tint=lambda P: np.full(len(P), .9)); w = z+H-1.1
        m.quad('flags', [*(a-n*.9), w], [*(b-n*.9), w], [*(b-n*T), w], [*(a-n*T), w], None, .9); m.quad('rubble', [*(b-n*.9), w], [*(a-n*.9), w], [*(a-n*.9), z+H], [*(b-n*.9), z+H], None, .8); m.quad('rubble', [*(a-n*.35), z+H], [*(b-n*.35), z+H], [*(b-n*.9), z+H], [*(a-n*.9), z+H])
        for s in np.arange(4.5, 36.5, 1.9): m.box('rubble', [*(a+u*s-n*.62), z+H], (1.05, .56, .85), y, 1., .98, 'b')
        cuts = [0]+[v for s, wd, h in sorted(outs) for v in (s-wd/2, s+wd/2)]+[L]
        for p, q in zip(cuts[::2], cuts[1::2]): m.solid([*(a+u*(p+q)/2-n*T/2), z+H/2-1], (q-p, T, H+1), y)
        for s, wd, h in outs: m.solid([*(a+u*s-n*T/2), z+(h+H)/2], (wd, T, H-h), y)
        if i in gate:
            for g in (-1, 1):
                q = a+u*(20+g*3.7)+n*.3; m.box('rubble', [*q, foot], (1.7, 1.6, H+3.5+.9), y, .9, .9, 'b'); m.solid([*q, z+2], (1.6, 1.5, 9), y); hang.append(dict(piece='FireBowl', at=np.array([*(a+u*(20+g*3.0)+n*2.2), z]), yaw=0.))
            hang.append(dict(piece='GateLeaves', at=np.array([*(a+u*20-n*1.2), z+.02]), yaw=y, door=f'Fort{gate[i][0]}'))
    m2 = Mesh()
    for i, (x, y) in enumerate(C+np.array([(1.6, 1.6), (-1.6, 1.6), (-1.6, -1.6), (1.6, -1.6)])):
        q = np.array([(x-3.3, y-3.3), (x+3.3, y-3.3), (x+3.3, y+3.3), (x-3.3, y+3.3)]); t = inset(q, .45); top = z+10.6
        for k in range(4):
            F = Face([*q[k], foot], [*q[(k+1) % 4], foot], [*t[k], top], [*t[(k+1) % 4], top]); hs = []
            for hgt in (z-foot+4.2, z-foot+7.9): o = outline('round', 3.3, hgt, .75, 1.35, 2); hs.append(o); opening(m2, F, o, .3, 'rubble', rect=lambda uv: cell(OPEN['win_grille'], uv))
            panel(m2, F, 'rubble', hs, tint=tint); m2.quad('ashlar', F.at(0, F.H-2.9, .08), F.at(F.L, F.H-2.9, .08), F.at(F.L, F.H-2.6, .08), F.at(0, F.H-2.6, .08))
        roof(m2, t, top, lambda d: d*.62, 'tile', .75, (), (0., 9.), 0.); m2.solid((x, y, z+3.5), (6.3, 6.3, 14))
    yardm = Mesh(); pave(yardm, box(X0+T, Y0+T, X1-T, Y1-T), z+.02, 'setts')
    return dict(FortWall=m, FortTowers=m2, FortYard=yardm), hang


def roads(height):
    """The toll road from fort to west gate and the jetty walk, draped on the ground."""
    out = {}; d = district()['composition']['fort']['tollRoad']; hang = []
    for name, xy, w in (('TollRoad', d[1:], 4.6), ('SouthRoad', [(-74.4, -156.5), (-75, -160), *json.loads((SITE/'fields/network.json').read_text())['paths'][0]['xy'][2:]], 3.6)):
        l = LineString(xy); 
        for _ in range(2): p = np.array(l.coords); q = np.vstack([p[:1], *[np.array([p[i]*.75+p[i+1]*.25, p[i]*.25+p[i+1]*.75]) for i in range(len(p)-1)], p[-1:]]); l = LineString(q)
        n = int(l.length/2.); S = np.linspace(0, l.length, n+1); P = np.array([l.interpolate(s).coords[0] for s in S]); t = np.gradient(P, axis=0); t /= np.hypot(*t.T)[:, None]; v = np.stack([-t[:, 1], t[:, 0]], 1); r = np.random.default_rng(4); off = np.array([-.5, -.32, 0, .32, .5]); m = Mesh()
        E = P[:, None]+v[:, None]*(off[None, :, None]*w+0*P[:, None]); E[:, [0, -1]] += v[:, None]*r.uniform(-.25, .25, (n+1, 2, 1)); Z = height(E[..., 0], E[..., 1])+.07; Z[:, [0, -1]] -= .16
        for i in range(0, n, 14): k = slice(i, min(i+15, n+1)); m.grid('setts', np.dstack([E[k], Z[k]]), np.stack(np.broadcast_arrays((off*w/3)[None], S[k][:, None]/3), -1), np.broadcast_to([.55, .85, 1., .85, .55], Z[k].shape), True, True)
        out[name] = m
        for s in np.arange(6, l.length-4, 13): q = np.array(l.interpolate(s).coords[0]); i = min(int(s/2), n); q = q+v[i]*(w/2+.7)*(1 if int(s/13) % 2 else -1); hang.append(dict(piece='RoadPost', at=np.array([*q, float(height(q[0], q[1]))]), yaw=s))
    return out, hang
