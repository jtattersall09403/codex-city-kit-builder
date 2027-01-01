"""House shells of Thorn. One lot in, one Mesh out, plus the places where kit pieces hang.

Dres, civic and Velothi lots are leaning lime masses with pointed recesses, fins and a painted parapet.
Tile and timber lots carry swept roofs. Reed lots are woven walls under thatch. Imperial lots are grey
stone with hipped tile roofs.
"""
import math
import numpy as np
import shapely as sh
from shapely.geometry import Polygon, Point
import signs
import skins
from skins import OPEN, TRIM, RELIEF, WORN, cell
from lite.mesh import Mesh, Face, inset, TILE
from lite.parts import outline, opening, band, panel, ringstrip, fin, roof, reach, planes, ridges
from lime import walled
import plan
from plan import rnd, buildings

LEAN = .08
SHOPS = {'Market', 'GrainBend', 'GableRow', 'Cistern', 'SaltCourt', 'WeighYard', 'MillAlley', 'Coldbrine', 'ShipQuay', 'Arrival'}
WALL = dict(dres='plaster', civic='plaster', velothi='plaster', tile='plaster', timber='wood', reed='weave', imperial='rubble')
FOOT = dict(dres='ashlar', civic='ashlar', velothi='ashlar', tile='ashlar', timber='ashlar', reed='wood', imperial='rubble')
ROOFMAT = dict(gable='tile', hip='tile', thatch='thatch', barrel='glaze')
TINTS = dict(dres=[(1.08, 1.06, 1.04), (.98, .88, .72), (1.02, .84, .70), (.90, .90, .88), (1.05, .98, .84), (.94, .76, .62)], civic=[(1, .97, .93)], velothi=[(1, .96, .88)],
             tile=[(1, .97, .9), (.95, .85, .68), (.9, .84, .78)], timber=[(1.45, 1.36, 1.22), (1.12, 1.12, 1.1), (1.3, 1.12, .92)], reed=[(1, 1, 1)], imperial=[(1, 1, 1), (.9, .9, .92)])


DADO = [(.80, .52, .42), (.92, .72, .48), (.62, .68, .74), (.70, .62, .54)]
OUTER = {'WestRim', 'NorthTerraces', 'OldKeep', 'MarketQuarter'}


def door_kind(l):
    """Who lives here, told by the door: temple, merchant, workshop, old Barsaebic, poor; plank for timber, reed and stone houses."""
    st = l['style']; k = sum(map(ord, l['id'])) % 5
    if st in ('civic', 'velothi'): return 'temple'
    if st != 'dres': return 'plank'
    if any(l['edges'][d['edge']]['faces'] in SHOPS for d in l['doors']): return 'merchant' if k < 3 else 'work'
    if l['storeys'] == 1 and district_of(l['id']) in OUTER: return 'poor' if k < 4 else 'old'
    return ('old', 'work', 'merchant', 'old', 'work')[k]


def district_of(i):
    if not hasattr(district_of, 'rows'): district_of.rows = {l['id']: b['district'] for b in buildings().values() for l in b['lots']}
    return district_of.rows[i]


LEAF = dict(temple='DoorTemple', merchant='DoorDres', work='DoorWork', old='DoorOld', poor='DoorPlank', plank='DoorPlank')


def doorway(m, f, d, s, kind, st):
    """Opening outline and its surround. Every kind keeps the lot's own width and height."""
    w, t = d['width'], d['height']; a, b = s-w/2, s+w/2
    if kind == 'merchant': o = outline('pointed', s, 0., w, t, 6); band(m, f, o, .26, .10, 'ashlar', (0., .1))
    elif kind == 'temple':
        o = outline('pointed', s, 0., w, t, 6); band(m, f, o, .2, .15, 'ashlar', (0., .08)); band(m, f, outline('pointed', s, 0., w+.4, t+.3, 6), .24, .08, 'trim', TRIM['blue'][:2])
    elif kind == 'old':
        o = np.array([(a, 0), (b, 0), (b-.2, t), (a+.2, t)]); band(m, f, o, .30, .13, 'ashlar', (0., .12)); lintel(m, f, s, t+.02, w+.75, .46, .22, 'ashlar', 'trim', TRIM['glyphs'])
    elif kind == 'work': o = outline('rect', s, 0., w, t); band(m, f, o, .22, .07, 'ashlar', (0., .1)); lintel(m, f, s, t-.02, w+.95, .27, .17, 'wood')
    elif kind == 'poor': o = np.array([(a, 0), (b, 0), (b, t-.34), (b-.3, t), (a+.3, t), (a, t-.34)]); band(m, f, o, .13, .05, 'wood', (0., .065))
    elif st == 'imperial': o = outline('round', s, 0., w, t, 6); band(m, f, o, .3, .06, 'rubble', (0, .12))
    else: o = outline('rect', s, 0., w, t); band(m, f, o, .18, .07, 'wood', (0., .09))
    return o


def leaner(m, f, s, w, base, h0, h1, tip, ground, col=1.):
    """A lime pier against a wall, finished as a mason leaves one: a stone foot with a sloped top, and a stone head that throws the rain off. The stone is fitted after the goods are set down (`scene.fitted`)."""
    fin(m, f, s, w, base, h0, h1, tip, col=col); at = lambda y: (y-h0)/(h1-h0); half = lambda y: w/2+(w*.36-w/2)*at(y); out = lambda y: base+(tip-base)*at(y)
    def block(rings, tones):          # rings: (half width, how far out, height), from the foot up
        R = [[f.at(s-a, y, -.02), f.at(s-a, y, o), f.at(s+a, y, o), f.at(s+a, y, -.02)] for a, o, y in rings]
        for p, q, t in zip(R, R[1:], tones): [m.quad('ashlar+', p[i], p[i+1], q[i+1], q[i], None, t) for i in range(3)]
    y = min(max(ground+.42, h0+.5), h1-.9); block([(half(h0)+.07, out(h0)+.07, h0), (half(y)+.07, out(y)+.07, y), (half(y+.09)-.01, out(y+.09)-.01, y+.09)], (.8, 1.05))
    a, o = half(h1)+.055, tip+.075; block([(half(h1-.10)-.01, out(h1-.10)-.01, h1-.10), (a, o, h1-.03), (a, o, h1+.10), (a-.03, 0., h1+.34)], (.6, 1., 1.1))


def lintel(m, f, s, y, w, t, out, mat, face=None, strip=None):
    a, b = s-w/2, s+w/2; q = [f.at(x, h, out) for x, h in ((a, y), (b, y), (b, y+t), (a, y+t))]; k = [f.at(x, h) for x, h in ((a, y), (b, y), (b, y+t), (a, y+t))]
    m.quad(face or mat, *q, [(s % 1, strip[0]), (s % 1+w/4, strip[0]), (s % 1+w/4, strip[1]), (s % 1, strip[1])] if strip else [(0, 0), (w/2, 0), (w/2, .12), (0, .12)], 1.)
    m.quad(mat, q[3], q[2], k[2], k[3], None, 1.); m.quad(mat, k[0], k[1], q[1], q[0], None, .5); m.quad(mat, k[0], q[0], q[3], k[3], None, .8); m.quad(mat, q[1], k[1], k[2], q[2], None, .8)


def aged(m, l, f, wall, holes, tint, sills, h0=0.):
    """A lime wall with its damp foot, rain runs and fallen lime and, on some houses, a painted foot."""
    if wall != 'plaster': return panel(m, f, wall, holes, h0=h0, tint=tint)
    r = rnd(l['id'], 'age', str(round(float(f.bl[0]), 2)), str(round(float(f.bl[1]), 2))); k = sum(map(ord, l['id'])); painted = k % 3 == 0 and not h0 and l['style'] in ('dres', 'tile')
    walled(m, f, wall, holes, (.6, 1.05, 1.7, 2.8, f.H-.8), tint, sills, (), 'ashlar', h0=h0, foot=.35, ground=not h0, dado=(1.22, np.array(DADO[k % 4])) if painted else None)
    if painted:          # the painted foot ends in a painted line, so it reads as brushwork
        for g in sh.get_parts(sh.box(.0, 1.20, f.L, 1.275).difference(sh.union_all([Polygon(o).buffer(.02) for o in holes]) if holes else Polygon())):
            if g.geom_type == 'Polygon' and g.area > .003: q = np.array(sh.orient_polygons(g).exterior.coords)[:-1]; P = f.at(q[:, 0], q[:, 1], .006); m.poly('plaster', P, f.uv(q[:, 0], q[:, 1], 'plaster'), np.array(tint(P))*DADO[k % 4]*[.42, .30, .32])
    if f.L > .9: fallen(m, l, f, holes, tint, r, h0)


def flake(m, f, k, s, y, w, t, holes, tint, flip=False, u0=0., out=.011, end=0.):
    """One piece of the `worn` sheet laid on a wall: its middle foot at (s, y), cut round every opening. end: how far past the wall's end it may go, to meet its like round a corner."""
    a, b, c, d = WORN[k]; run = k in ('foot', 'head'); room = sh.box(s-w/2-end, y, s+w/2+end, y+t).intersection(sh.box(-end, 0, f.L+end, f.H))
    for o in holes:
        q = Polygon(o)
        if q.intersects(room): x0, y0, x1, y1 = q.bounds; room = room.difference(sh.box(x0-.02, y0-.02, x1+.02, y1+.02))
    for g in sh.get_parts(room):
        if g.geom_type != 'Polygon' or g.area < .02: continue
        for x0, x1 in zip(*(lambda X: (X[:-1], X[1:]))(np.unique(np.r_[np.array(g.exterior.coords)[:, 0]]))):          # upright slices keep every piece four sided
            for q in sh.get_parts(g.intersection(sh.box(x0, -1, x1, f.H+1))):
                if q.geom_type != 'Polygon' or q.area < .004: continue
                _, y0, _, y1 = q.bounds; X = np.array([x0, x1, x1, x0]); Y = np.array([y0, y0, y1, y1]); p = np.clip((X-(s-w/2))/w, 0, 1); p = 1-p if flip else p; U = u0+X/4 if run else a+(c-a)*p; P = f.at(X, Y, out)
                m.quad('worn', *P, np.stack([U, b+(d-b)*(Y-y)/t], -1), np.array(tint(P))**.6*[1.12, 1.10, 1.04])


def fallen(m, l, f, holes, tint, r, h0):
    """The years on a lime wall. A house is kept, worn or ragged as a whole; the coat goes first at the foot, the corners and under the parapet."""
    way = rnd(l['id'], 'way').random(); n = 0 if way < .22 else 1 if way < .68 else 2; low = max(h0, .48); taken = sh.union_all([Polygon(o).buffer(.12) for o in holes]) if holes else Polygon()
    if n and not h0 and f.L > 1.4 and r.random() < (.45, .9)[n-1]: t = r.uniform(.75, 1.)*(1 if n > 1 else .8); flake(m, f, 'foot', f.L/2, low, f.L, t, holes, tint, u0=r.random())
    if n and f.L > 2 and r.random() < (.3, .7)[n-1]: t = r.uniform(.32, .5); flake(m, f, 'head', f.L/2, f.H-1.02-t if l['roof'] == 'flat' else f.H-.12-t, f.L, t, holes, tint, u0=r.random())
    for k in range(int(r.integers(0, 2) if not n else r.integers(1, 2+n+int(f.L > 7)))):
        for _ in range(8):
            j = int(r.integers(1, 5)); w, t = ((1.76, 1.08), (.96, 1.4), (.76, .68), (.76, .68))[j-1]; z = r.uniform(.8, 1.35)*(1.15 if n > 1 else .9); w, t = w*z, t*z
            if f.L < w+.3 or f.H-1.2-low < t: continue
            s, y = r.uniform(w/2+.1, f.L-w/2-.1), r.uniform(low+.1, f.H-1.1-t); g = sh.box(s-w/2, y, s+w/2, y+t)
            if g.intersection(taken).area > .12*g.area: continue
            taken = taken | g; flake(m, f, f'blob{j}', s, y, w, t, holes, tint, bool(r.random() < .5)); break


def scab(m, q, x0, x1, y0, y1, k, flip=False, tint=1., out=.012):
    """One piece of the `worn` sheet on a leaning face q (foot left, foot right, top right, top left), at shares of its width and height."""
    q = np.array(q, float); n = np.cross(q[1]-q[0], q[3]-q[0]); n = n/np.linalg.norm(n)*out; at = lambda x, y: (q[0]*(1-x)+q[1]*x)*(1-y)+(q[3]*(1-x)+q[2]*x)*y+n; a, b, c, d = WORN[k]; a, c = (c, a) if flip else (a, c)
    m.quad('worn', at(x0, y0), at(x1, y0), at(x1, y1), at(x0, y1), [(a, b), (c, b), (c, d), (a, d)], np.array([[.80, .77, .70], [.80, .77, .70], [1.05, 1.03, .98], [1.05, 1.03, .98]])*tint)


def corners(m, a, b, l, r, ha=(), hb=()):
    """The stone of a corner where its lime has gone, seen on both walls. a ends at the corner, b starts there."""
    if rnd(l['id'], 'way').random() < .12: return
    t = min(2.5*r.uniform(.8, 1.3), min(a.H, b.H)-1.5); y = .48 if r.random() < .7 else r.uniform(.5, max(.51, min(a.H, b.H)-1.1-t))
    if t < 1: return
    for f, s, k in ((a, 1, int(r.integers(1, 3))), (b, 0, int(r.integers(1, 3)))):
        w = {1: 1.2, 2: 1.}[k]*r.uniform(.8, 1.15); w = min(w, f.L*.6); u = f.L-w/2 if s else w/2; tint, _ = tinter(l, r); flake(m, f, f'corner{k}', u, y, w, t, a.holes if s else b.holes, tint, bool(s))


def neighbours():
    """Every lot's outline and roof level, for party walls and views over the roofs."""
    if not hasattr(neighbours, 'rows'):
        neighbours.rows = [(l['id'], Polygon(l['poly']), top_of(l)) for b in buildings().values() for l in b['lots']]
    return neighbours.rows


def top_of(l): return l['eave']+(.95 if l['roof'] in ('flat',) else 0.)


def beside(l, e):
    """Lowest roof standing against an edge, or None where some of it is open."""
    a, b = np.array(e['a']), np.array(e['b']); n = np.array([(b-a)[1], -(b-a)[0]])/np.hypot(*(b-a)); tops = []
    for t in (.12, .5, .88):
        q = Point(a+(b-a)*t+n*.45); hit = [z for i, g, z in neighbours() if i != l['id'] and g.contains(q)]
        if not hit: return None
        tops.append(max(hit))
    return min(tops)


def tinter(l, r):
    c = np.array(TINTS[l['style']][int(r.integers(len(TINTS[l['style']])))]); z0 = l['floor']; top = top_of(l)
    def f(P):
        h = P[:, 2]; k = np.interp(h, [l['base']-.5, z0+.2, z0+1.6, top-.8, top], [.48, .56, .93, 1.03, .80]); return k[:, None]*c*np.array([1., .93, .82])**np.interp(h, [z0, z0+1.3], [1., 0.])[:, None]
    return f, c


def leaning(l):
    """How far a lot's street walls stand back a metre up."""
    return LEAN if l['style'] in ('dres', 'civic', 'velothi') and l['roof'] != 'barrel' else .03 if l['style'] == 'imperial' else 0.


def frieze(m, T, top, z0, z1, out, strip, street, lean, new=False, caps=False):
    """A painted band under a leaning wall's top, which leans with it. The goods were set down against the band as it was, buried in the wall, so it takes its place after them (scene.fitted). new: a band that was not there."""
    for mark, how in (('+', (lean, top)), *(() if new else (('-', None),))): q = Mesh(); ringstrip(q, T, top-z0, top-z1, out, 'trim', strip, street, top=caps, under=caps, lean=how); m.parts.setdefault('trim'+mark, []).extend(q.parts.get('trim', []))


def footed(l, street=None):
    """The stone course round a house's foot: its outline, a hand before the wall on every open side, and its top. What is drawn and what is solid both ask here."""
    street = [beside(l, e) is None for e in l['edges']] if street is None else street; return inset(np.array(l['poly']), [-.14 if s else 0 for s in street]), l['floor']+(.55 if l['style'] != 'reed' else .12)


def shell(l, coarse=False):
    m = Mesh(); hang = []; r = rnd(l['id'], 'shell'); P = np.array(l['poly']); n = len(P); st = l['style']; flat = l['roof'] == 'flat'
    wall, foot = ('bond', 'bond') if l['id'].startswith('Moth') else (WALL[st], FOOT[st]); z0, base = l['floor'], l['base']-.6; eave = l['eave']; top = top_of(l); H = top-z0
    lean = leaning(l)
    side = [beside(l, e) for e in l['edges']]; street = [s is None for s in side]
    tint, colour = tinter(l, r)
    top_in = [lean*H if s else 0. for s in street]; T = tuck(P, top_in)
    if coarse:
        T = tuck(P, top_in)
        for i in range(n):
            j = (i+1) % n; m.quad(wall, [*P[i], base], [*P[j], base], [*T[j], top], [*T[i], top], None, colour)
        cover(m, l, T, top, r, colour, street, True); return m, hang
    faces = [Face([*P[i], z0], [*P[(i+1) % n], z0], [*T[i], top], [*T[(i+1) % n], top]) for i in range(n)]
    run = 0
    for f in faces: f.u0 = run; f.holes = []; run += f.L
    # Foot: a battered stone course from below grade to knee height, broken at doors.
    O, knee = footed(l, street); Q = inset(P, [lean*(knee-z0) if s else 0 for s in street])
    door = {d['edge']: d for d in l['doors']}
    for i, f in enumerate(faces):
        if not street[i]: continue
        j = (i+1) % n; a, b, L = O[i], O[j], f.L; cuts = [(0., 1.)]
        if i in door:
            d = door[i]; g = (d['width']/2+.26)/L; cuts = [(0., d['t']-g), (d['t']+g, 1.)]
            pa, pb = a+(b-a)*(d['t']-g), a+(b-a)*(d['t']+g)
            m.quad(foot, [*pa, base], [*pb, base], [*pb, z0], [*pa, z0], None, .7)
            m.quad(foot, [*pa, z0], [*pb, z0], [*(Q[i]+(Q[j]-Q[i])*(d['t']+g)), z0], [*(Q[i]+(Q[j]-Q[i])*(d['t']-g)), z0], None, .85)
        for u, v in cuts:
            if v-u < .005: continue
            pa, pb, qa, qb = a+(b-a)*u, a+(b-a)*v, Q[i]+(Q[j]-Q[i])*u, Q[i]+(Q[j]-Q[i])*v
            m.quad(foot, [*pa, base], [*pb, base], [*pb, knee-.1], [*pa, knee-.1], None, [.55, .55, .9, .9])
            m.quad(foot, [*pa, knee-.1], [*pb, knee-.1], [*qb, knee], [*qa, knee], None, 1.)
            for q, w, s in ((pa, qa, u > 0 or not street[i-1]), (pb, qb, v < 1 or not street[j])):          # the course returns to the wall beside a door and at a neighbour
                if s: ring = [[*q, base], [*w, base], [*w, knee], [*q, knee-.1]]; m.quad(foot, *(ring[::-1] if q is pa else ring), None, [.5, .5, .8, .8])
    for i, f in enumerate(faces):
        e = l['edges'][i]
        if side[i] is not None:
            for c, o in ((i, i-1), ((i+1) % n, (i+1) % n)):          # leaning fronts open a slot at a party wall: a pilaster closes it, drawn by the lower house
                if street[o] and lean and side[i] >= top-.05 and H > 2:
                    e_ = P[(o+1) % n]-P[o]; e_ = e_/np.hypot(*e_); q = P[c]+np.array([-e_[1], e_[0]])*(.18+lean*H/2); hh = H-.1; m.box(wall, [*q, l['base']-.6], (.46, .36+lean*H, z0-l['base']+.6+hh), math.atan2(e_[1], e_[0]), .8*colour, .92, 'b')
            lo = l['base']-.6-z0; h1 = side[i]-z0-.1 if side[i] < top-.05 else H if street[i-1] or street[(i+1) % n] else lo
            if h1-lo > .3: u, v = f.at(0, lo), f.at(f.L, lo); u[:2], v[:2] = P[i], P[(i+1) % n]; m.quad(wall, u, v, f.at(f.L, h1), f.at(0, h1), [(0, lo/4), (f.L/4, lo/4), (f.L/4, h1/4), (0, h1/4)], .7*colour)          # down to the footing: a lower street may see it
            if side[i] < top-.05:
                h0 = max(0, side[i]-z0-.3); hs = []
                if f.H-h0 > 2.7 and f.L > 2.4:       # a wall standing over its neighbour has its own lights
                    k = max(1, int((f.L-.8)/2.7)); y = max(h0+.9, f.H-(3.1 if flat else 2.0)); o_ = 'pointed' if st in ('dres', 'civic', 'velothi') else 'rect'
                    for q in range(k): o = outline(o_, f.L/2+(q-(k-1)/2)*2.7, y, .62, 1.35 if flat else 1., 2); hs.append(o); opening(m, f, o, .25, wall if wall != 'wood' else 'wood', rect=lambda uv, w_='win_lattice' if (q+i) % 2 else 'win_amber': cell(OPEN[w_], uv))
                aged(m, l, f, wall, hs, tint, [(o[:, 0].min(), o[:, 0].max(), o[:, 1].min(), 1.3) for o in hs], h0)
            continue
        front(m, l, f, e, door.get(i), wall, tint, colour, r, hang, i)
    if wall == 'plaster':
        for i in range(n):
            if st in ('dres', 'civic') and H > 3.6 and street[i] and street[i-1] and min(faces[i].L, faces[i-1].L) > 2.6 and not any(d['edge'] in (i, (i-1) % n) and min(d['t'], 1-d['t'])*faces[d['edge']].L < d['width']/2+1.7 for d in l['doors']): pier(m, P, i, z0, H*.6, lean, colour, z0-l['base']+.6)
            elif street[i] and street[i-1] and wall == 'plaster' and side[i] is None and side[i-1] is None and min(faces[i].L, faces[i-1].L) > 1.4 and not any(d['edge'] in (i, (i-1) % n) and min(d['t'], 1-d['t'])*faces[d['edge']].L < d['width']/2+1. for d in l['doors']): corners(m, faces[i-1], faces[i], l, rnd(l['id'], 'quoin', str(i)))
    cover(m, l, T, top, r, colour, street, False, hang, faces)
    return m, hang


def front(m, l, f, e, d, wall, tint, colour, r, hang, i):
    """One street face: openings by bay and storey, then what stands proud of it."""
    st = l['style']; h = l['storey_m']; holes = []; lime = wall == 'plaster'; pointed = st in ('dres', 'civic', 'velothi'); L = f.L
    seen = e['faces'] not in ('open', 'curtain'); shop = seen and e['faces'] in SHOPS and st in ('dres', 'civic', 'tile', 'velothi')
    if d:
        s = d['t']*L; kind = door_kind(l); o = doorway(m, f, d, s, kind, st)
        opening(m, f, o, .38, 'ashlar' if lime else 'wood' if st != 'imperial' else 'rubble', rect=lambda uv: cell(OPEN['dark'], uv)); holes.append(o)
        hang.append(dict(piece=LEAF[kind], at=f.at(s, 0., -.30), yaw=f.yaw(), door=d['id'], scale=[d['width'], 1, d['height']]))
        if seen: hang.append(dict(piece=dict(temple='WallLampBowl', plank='WallLampBox', poor='WallLampReed', old='WallLampBowl').get(kind, 'WallLamp') if st != 'reed' else 'WallLampReed', at=f.at(s+d['width']/2+.62, min(2.35, l['storey_m']-.5), .02), yaw=f.yaw()))
    rain = []; bays = max(0, int((L-.9)/(2.9 if st != 'imperial' else 2.7))); mid = [L/2+(k-(bays-1)/2)*(L-.6)/max(bays, 1) for k in range(bays)]
    if bays == 0 and L > 1.9 and not d: mid = [L/2]
    if st == 'reed' and d and bays == 1 and L > 5: mid = [1.25]          # a hut a single bay wide has its window beside the door
    awn = []; box_ = []; fins = []
    for fl in range(l['storeys']):
        y = fl*h; edge = lambda s, w: w/2+.35+LEAN*y < s < L-w/2-.35-LEAN*y
        for k, s in enumerate(mid):
            if fl == 0:
                if d and abs(s-d['t']*L) < d['width']/2+(1.45 if st != 'reed' else 1.1): continue
                if shop and edge(s, 2.0) and h > 2.9 and e['ground'][1]-e['ground'][0] < .7 and l['floor']-e['ground'][0] < .9:
                    if d and abs(s-d['t']*L) < d['width']/2+1.7: continue
                    o = outline('pointed' if pointed else 'round', s, .45, 1.9, 2.25, 6); holes.append(o)
                    opening(m, f, o, .62, 'ashlar', rect=lambda uv: cell(OPEN['shop'], uv), inner=.55); sill(m, f, s, .47, 2.2, 'wood'); band(m, f, o, .2, .08, 'ashlar', (0, .08), skipbase=False); awn.append(s); continue
                if not seen:
                    if e['faces'] == 'open' and st in ('tile', 'timber') and edge(s, 1.) and reach_up(f, s) < .4 and h > 2.6: shut(m, f, s, 1.3)          # a store's back over the water: shuttered, never a blank side
                    continue
                w, t, y0 = (.62, 1.15, 1.45) if pointed else (.85, .95, 1.15)
                if reach_up(f, s) > y0-.45: continue
            else: w, t, y0 = (.8, 1.55, .85) if pointed else (.95, 1.15, .9)
            if not edge(s, w) or y+y0+t > f.H-.5: continue
            if fl and y+y0-reach_up(f, s) < 1.:          # an upper floor may stand at the level of a lane behind: a shuttered hatch above the lane, where the wall is high enough, so that no side is blank
                if st in ('tile', 'timber') and fl == l['storeys']-1 and f.H-reach_up(f, s) > 1.95: hatch = Mesh(); shut(hatch, f, s, reach_up(f, s)+.95, .9, .72); [m.parts.setdefault(k_+'+', []).extend(v_) for k_, v_ in hatch.parts.items()]
                continue
            if st == 'reed': o = outline('rect', s, y+y0, .9, .75)
            elif st == 'timber': o = outline('rect', s, y+y0, w, t)
            elif st in ('tile', 'imperial'): o = outline('round', s, y+y0, w*(.8 if st == 'imperial' else 1), t, 4)
            else: o = outline('pointed', s, y+y0, w, t, 3 if fl else 4)
            holes.append(o); name = dict(dres='win_amber', civic='win_amber', velothi='win_lattice', tile='win_grille', timber='win_grille', reed='louvre', imperial='win_grille')[st]
            if pointed and fl == 0: name = 'fret'
            opening(m, f, o, .26, wall if lime or st == 'imperial' else 'wood', rect=lambda uv, q=name: cell(OPEN[q], uv))
            # Surround: a stone mould on lime walls, a wooden frame on timbered ones.
            if lime and pointed: band(m, f, o, .11, .06, 'ashlar', (0, .05))
            elif st in ('tile', 'timber', 'reed'): band(m, f, o, .09, .05, 'wood', (.3, .35))
            elif st == 'imperial': band(m, f, o, .2, .05, 'ashlar', (0, .1))
            rain.append((s-w/2-.15, s+w/2+.15, y+y0-.12, min(1.7, y+y0-.2))); sill(m, f, s, y+y0, w+.3, 'ashlar' if lime or st == 'imperial' else 'wood')
            if st in ('tile', 'timber') and fl and w > .7:
                for g in (-1, 1): board(m, f, s+g*(w/2+.24), y+y0, .44, t*.86, g)
            balc = False
            if pointed and fl and k % 2 == (len(mid) > 1) and edge(s, 2.2) and l['storeys'] > 1 and r.random() < .85:
                balc = True; balcony(m, f, s, y+.05); hang += [dict(piece=q_, at=f.at(s+x_, y+.2, .5), yaw=f.yaw(), scale=k_) for q_, x_, k_ in (('Shrub', -.55, .62), ('BloomBush', .5, .55))]; hang.append(dict(piece='BloomHang' if k % 4 < 2 else 'IvyHang', at=f.at(s+.35, y+1.0, .86), yaw=f.yaw(), scale=.42))
            if pointed and fl and not balc and edge(s, 1.5) and (sum(map(ord, l['id']))+i+2*k+fl) % 2 == 0 and f.H-(y+y0+t) > 1.35: box_.append((s, y+y0, w, t))
    for s, y, w, t in box_: lattice(m, f, s, y-.12, w+.34, t+.22)
    f.holes = holes
    if L > .5: aged(m, l, f, wall, holes, tint, [q for q in rain if q[3] > .4])
    pent = seen and st in ('tile', 'timber') and l['storeys'] > 1 and L > 2.6 and h > 2.7 and np.ptp(e['ground']) < .7
    if pent: pentice(m, f, h-.02); awn = []
    if not awn and not pent and seen and st in ('dres', 'civic', 'tile') and L > 3.4 and f.H > 3.4 and r.random() < .5 and not (d and L < 7.5):          # a cloth over the way along the wall
        free = [q for q in mid if not d or abs(q-d['t']*L) > 1.7+d['width']/2+.95]; s = float(free[int(r.integers(len(free)))]) if free else None if d else L/2
        if s is not None: hang.append(dict(piece='Awning', at=f.at(min(max(s, 1.6), L-1.6), 2.95, .0), yaw=f.yaw(), span=min(3.4, L-.3), colour=['wine', 'ochre', 'wine', 'rust', 'indigo'][int(r.integers(5))]))
    if awn: hang.append(dict(piece='Awning', at=f.at((awn[0]+awn[-1])/2, 2.95, .0), yaw=f.yaw(), span=awn[-1]-awn[0]+2.5, colour=['wine', 'ochre', 'indigo', 'rust'][int(r.integers(4))]))
    if pointed and L > 3.4:
        gaps = [(a+b)/2 for a, b in zip(mid, mid[1:])] if len(mid) > 1 else []
        if l['storeys'] > 1 and sum(map(ord, l['id'])) % 2:          # a painted band at the upper floor
            a_, b_ = TRIM['key' if st == 'civic' else 'wine'][:2]; y = h-.42; q = [f.at(0, y, .012), f.at(L, y, .012), f.at(L, y+.34, .012), f.at(0, y+.34, .012)]
            if all(o[:, 1].max() < y-.05 or o[:, 1].min() > y+.4 for o in holes): m.quad('trim', *q, [(0, a_), (L/4, a_), (L/4, b_), (0, b_)], .92)
        for s in gaps:
            if (d and abs(s-d['t']*L) < d['width']/2+.75) or r.random() < .25: continue
            fins.append(s); leaner(m, f, s, .62, .42, l['base']-l['floor']-.5, f.H-1.35, .12, reach_up(f, s), col=np.array([.62, .62, 1, 1])[:, None]*colour); g = rnd(l['id'], 'fin', f'{s:.1f}'); h_ = [f.at(s-.31, l['base']-l['floor']-.5, .42), f.at(s+.31, l['base']-l['floor']-.5, .42), f.at(s+.22, f.H-1.35, .12), f.at(s-.22, f.H-1.35, .12)]; y = g.uniform(.22, .55)
            if g.random() < .6: scab(m, h_, 0, 1, y, min(.95, y+g.uniform(.9, 1.3)/(f.H-l['base']+l['floor'])), ('blob2', 'blob3')[int(g.integers(2))], bool(g.random() < .5))
    if pointed and L > 3 and sum(map(ord, l['id'])) % 3:          # floor beams come through the wall
        for y in [h*(q+1)-.05 for q in range(l['storeys']-1)]+[f.H-(1.25 if l['roof'] == 'flat' else .5)]:
            for s in np.arange(L/2 % .7+.12, L-.3, .7):
                if s > .4 and all(abs(s-q) > .42 for q in fins) and all(not (o[:, 0].min()-.2 < s < o[:, 0].max()+.2 and o[:, 1].min()-.1 < y < o[:, 1].max()+.25) for o in holes) and y-reach_up(f, s) > 2.5: stub(m, f, s, y)
    if pointed and l['storeys'] > 1 and L > 3:          # three cut marks, the city's own sign of a counted house
        s = L/2 if len(mid) % 2 == 0 else L/2+(L-.6)/max(bays, 1)/2; y = f.H-1.95
        for dx, dy in ((0, .3), (-.24, 0), (.24, 0)):
            if .6 < s < L-.6 and all(abs(s-q) > .8 for q in fins): m.poly('trim', f.at([s+dx-.15, s+dx+.15, s+dx], [y+dy, y+dy, y+dy+.27], .012), [(0, .945), (.05, .945), (.025, .99)], .8)
    if st in ('tile', 'timber'):                          # frame: posts, sill and head rails
        x = [0.09, L-.09]+[(a+b)/2 for a, b in zip(mid, mid[1:])]
        y0 = 0 if st == 'timber' else h
        if l['storeys'] == 1 and st == 'tile': y0 = 0
        for s in x:
            if d and y0 == 0 and abs(s-d['t']*L) < d['width']/2+.25: continue
            strip(m, f, s, y0, f.H, .2)
        for y in ([h] if l['storeys'] > 1 else [])+([2*h] if l['storeys'] > 2 else [])+[f.H-.12]: rail(m, f, 0, L, y, .2)
    if st == 'reed':
        for s in (.1, L-.1, *[(a+b)/2 for a, b in zip(mid, mid[1:])]): strip(m, f, s, d['height']+.15 if d and abs(s-d['t']*L) < d['width']/2+.25 else 0, f.H, .17)          # a post over a door stops at its head
        rail(m, f, 0, L, f.H-.1, .16)
        if not d: rail(m, f, 0, L, .52, .13)


def reach_up(f, s):
    """How high the street stands against this face at s, above its floor."""
    q = f.at(s, 0., .3); return float(plan.street_level(*q[:2]))-q[2]


def stub(m, f, s, y, w=.13, d=.27):
    """End of a floor beam: front, top, soffit and cheeks."""
    A = [f.at(s+i*w/2, y+j*w/2, d) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; B = [f.at(s+i*w/2, y+j*w/2, -.02) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; m.quad('wood', *A, [(0, .02), (.08, .02), (.08, .09), (0, .09)], .8)
    for i in range(4): j = (i+1) % 4; m.quad('wood', B[i], B[j], A[j], A[i], [(0, .02), (0, .09), (.2, .09), (.2, .02)], (.5, .85, 1., .85)[i])


def pentice(m, f, y, d=1.25, drop=.5):
    """A tiled lean-to over the ground floor: slope, eave board, rafter ends and brackets."""
    L = f.L; a, b, c, e = f.at(-.04, y-drop, d), f.at(L+.04, y-drop, d), f.at(L+.04, y+.12, .02), f.at(-.04, y+.12, .02); k = 2.4; m.quad('tile', a, b, c, e, [(0, 0), (L/k, 0), (L/k, d*1.1/k), (0, d*1.1/k)], [1, 1, .7, .7]); lo = np.array([0, 0, .13])
    m.quad('wood', a-lo, b-lo, b, a, [(0, .5), (L/2, .5), (L/2, .56), (0, .56)], .85); m.quad('wood', e-lo, c-lo, b-lo, a-lo, None, .8)
    for q, g in (((a, e), 1), ((b, c), -1)): r = [q[1]-lo*4, q[0]-lo, q[0], q[1]]; m.quad('wood', *(r if g > 0 else r[::-1]), None, .75)
    for s in np.arange(.3, L-.1, .62): m.beam('wood', f.at(s, y-.1, 0), f.at(s, y-drop-.17, d+.09), .1, .14, .8, (.02, .08), True)
    n = max(1, round(L/2.4))
    for s in np.linspace(.35, L-.35, n+1): m.beam('wood', f.at(s, y-1.25, .03), f.at(s, y-drop-.1, d*.82), .13, .15, .8, (.02, .08)); m.beam('wood', f.at(s, y-1.45, .05), f.at(s, y-.12, .05), .15, .12, .85, (.02, .08))


def pier(m, P, i, z0, H, lean, col, deep=.5):
    """A battered corner pier, wide at the foot, dying into the wall."""
    n = len(P); a, b = P[i]-P[i-1], P[(i+1) % n]-P[i]; a, b = a/np.hypot(*a), b/np.hypot(*b)
    if a[0]*b[1]-a[1]*b[0] < .5: return
    q = lambda h, k, out: [np.append(P[i]+(-a*x+b*y)+np.array([a[1], -a[0]])*u*0+(a*out if x == 0 else 0)*1.-(b*out if y == 0 else 0)+(b-a)*lean*h, z0+h) for x, y, u in ((k, 0, 0), (0, 0, 0), (0, k, 0))]
    L, T = q(-deep, 1.15, .34), q(H, .7, .05)
    for u, v in ((0, 1), (1, 2)): m.quad('plaster', L[u], L[v], T[v], T[u], None, np.array([.62, .62, 1, 1])[:, None]*col)
    g = rnd('pier', f'{P[i][0]:.1f}', f'{P[i][1]:.1f}'); y0 = (deep+g.uniform(.05, .7))/(H+deep); y1 = min(.96, y0+g.uniform(1.3, 2.4)/(H+deep))          # its lime goes first at the corner itself, on both faces
    if g.random() < .8:
        for u, v in ((0, 1), (1, 2)): scab(m, (L[u], L[v], T[v], T[u]), .22 if u == 0 else 0, 1 if u == 0 else .78, y0, y1, ('corner1', 'corner2')[int(g.integers(2))], u == 0)
    m.quad('plaster', np.append((P[i]-a*1.15), z0-deep), L[0], T[0], np.append(P[i]-a*.7+(b-a)*lean*H, z0+H), None, .8*col); m.quad('plaster', L[2], np.append(P[i]+b*1.15, z0-deep), np.append(P[i]+b*.7+(b-a)*lean*H, z0+H), T[2], None, .8*col); m.poly('plaster', [T[0], T[1], T[2], np.append(P[i]+(b-a)*(lean*H+.1), z0+H)], None, col)


def strip(m, f, s, y0, y1, w, out=.07):
    a, b = f.at([s-w/2, s+w/2], y0, out), f.at([s-w/2, s+w/2], y1, out); c, d = f.at([s-w/2, s+w/2], y0), f.at([s-w/2, s+w/2], y1); h = (y1-y0)/2.; u = s*.37 % 1
    m.quad('wood', a[0], a[1], b[1], b[0], [(0, u), (0, u+w/2), (h, u+w/2), (h, u)], .9)
    m.quad('wood', c[0], a[0], b[0], d[0], [(0, u), (0, u+.04), (h, u+.04), (h, u)], .7); m.quad('wood', a[1], c[1], d[1], b[1], [(0, u), (0, u+.04), (h, u+.04), (h, u)], .7)


def rail(m, f, s0, s1, y, w, out=.09):
    a, b, c, d = f.at(s0, y-w/2, out), f.at(s1, y-w/2, out), f.at(s1, y+w/2, out), f.at(s0, y+w/2, out); k = (s1-s0)/2; u = y*.29 % 1
    m.quad('wood', a, b, c, d, [(0, u), (k, u), (k, u+w/2), (0, u+w/2)], .9)
    m.quad('wood', d, c, f.at(s1, y+w/2), f.at(s0, y+w/2), [(0, u), (k, u), (k, u+.05), (0, u+.05)], 1.); m.quad('wood', f.at(s0, y-w/2), f.at(s1, y-w/2), b, a, [(0, u), (k, u), (k, u+.05), (0, u+.05)], .5)


def sill(m, f, s, y, w, mat):
    a, b = s-w/2, s+w/2; o = .12
    q = [f.at(a, y-.12, o), f.at(b, y-.12, o), f.at(b, y, o), f.at(a, y, o)]
    m.quad(mat, *q); m.quad(mat, q[3], q[2], f.at(b, y, -.02), f.at(a, y, -.02)); m.quad(mat, f.at(a, y-.12, 0), f.at(b, y-.12, 0), q[1], q[0], None, .5)
    m.quad(mat, f.at(a, y-.12), q[0], q[3], f.at(a, y)); m.quad(mat, q[1], f.at(b, y-.12), f.at(b, y), q[2])


def shut(m, f, s, y, w=1., t=1.05):
    """A light with both leaves closed: a frame, a sill and two shutters flat on the wall. No glass is lit behind it, so the room inside need not have it."""
    [board(m, f, s+g*w/4, y, w/2-.01, t, g, 0.) for g in (-1, 1)]; [strip(m, f, s+g*(w/2+.05), y-.02, y+t+.06, .11, .09) for g in (-1, 1)]; rail(m, f, s-w/2-.1, s+w/2+.1, y+t+.06, .13, .10); sill(m, f, s, y, w+.3, 'wood')


def board(m, f, s, y, w, t, swing=1, ajar=.34):
    a, b = s-w/2, s+w/2; oa, ob = (.03, .03+w*ajar) if swing > 0 else (.03+w*ajar, .03); e = .045          # hung on the window side, standing a little open
    p, q, u, v = f.at(a, y, oa+e), f.at(b, y, ob+e), f.at(b, y+t, ob+e), f.at(a, y+t, oa+e); c = OPEN['shutter']; m.quad('openings', p, q, u, v, cell(c, [(0, 0), (1, 0), (1, 1), (0, 1)]))
    P, Q, U, V = f.at(a, y, oa), f.at(b, y, ob), f.at(b, y+t, ob), f.at(a, y+t, oa); m.quad('openings', Q, P, V, U, cell(c, [(1, 0), (0, 0), (0, 1), (1, 1)]), .55); edge = cell(c, [(.03, .1), (.05, .1), (.05, .9), (.03, .9)])
    for k in ((P, p, v, V), (q, Q, U, u), (v, u, U, V), (P, Q, q, p)): m.quad('openings', *k, edge, .7)


def balcony(m, f, s, y, w=2.1, d=.85):
    """A stone balcony: a floor slab with a lip, carved panels set back between corner piers, a coping that overhangs both ways."""
    a, b = s-w/2, s+w/2; F = lambda x, h, o: f.at(x, h, o)
    def bar(x0, x1, y0, y1, o0, o1, mat='ashlar', col=.95, faces='flrtbk', uv=None):          # a block standing on the wall's own frame: front, left, right, top, under, back
        P = dict(f=[(x0, y0, o1), (x1, y0, o1), (x1, y1, o1), (x0, y1, o1)], l=[(x0, y0, o0), (x0, y0, o1), (x0, y1, o1), (x0, y1, o0)], r=[(x1, y0, o1), (x1, y0, o0), (x1, y1, o0), (x1, y1, o1)], t=[(x0, y1, o1), (x1, y1, o1), (x1, y1, o0), (x0, y1, o0)], b=[(x0, y0, o0), (x1, y0, o0), (x1, y0, o1), (x0, y0, o1)], k=[(x1, y0, o0), (x0, y0, o0), (x0, y1, o0), (x1, y1, o0)])
        for k in faces: m.quad(mat, *(F(*q) for q in P[k]), uv, col*dict(f=1., l=.9, r=.9, t=1.05, b=.5, k=.8)[k])
    uv = lambda k: cell(RELIEF['panel'], [(0, .1), (k, .1), (k, .95), (0, .95)]); bar(a-.07, b+.07, y, y+.18, 0, d+.07, faces='flrtb'); bar(a, b, y+.18, y+.82, d-.11, d-.03, 'relief', .95, 'fk', uv(1))
    for x0, x1 in ((a+.03, a+.11), (b-.11, b-.03)): bar(x0, x1, y+.18, y+.82, 0, d-.1, 'relief', .95, 'lr', uv(.4))
    for x0 in (a-.01, b-.21): bar(x0, x0+.22, y+.18, y+.84, d-.21, d+.01, faces='flrk')          # piers at the corners
    bar(a-.06, b+.06, y+.82, y+.95, d-.19, d+.06)
    for x0 in (a-.06, b-.19): bar(x0, x0+.25, y+.82, y+.95, 0, d-.19, faces='lrtb')
    for x in (s-w*.32, s+w*.32):       # stepped corbels
        fin_ = [F(x-.1, y-.55, 0), F(x+.1, y-.55, 0), F(x+.1, y, d*.8), F(x-.1, y, d*.8)]; m.quad('ashlar', *fin_, None, .6)
        for g in (-1, 1): q = [F(x+g*.1, y-.55, 0), F(x+g*.1, y, 0), F(x+g*.1, y, d*.8)]; m.poly('ashlar', q if g < 0 else q[::-1], None, .7)


def lattice(m, f, s, y, w, t, d=.46):
    """A closed box of turned lattice standing out over the street: sill on two brackets, three lit screens, a hood."""
    a, b = s-w/2, s+w/2; F = lambda x, h, o: f.at(x, h, o); uv = lambda k: cell(OPEN['win_lattice' if t < 1.7 else 'win_amber'], [(0, 0), (k, 0), (k, 1), (0, 1)])
    m.quad('openings', F(a, y, d), F(b, y, d), F(b, y+t, d), F(a, y+t, d), uv(1.)); m.quad('openings', F(a, y, 0), F(a, y, d), F(a, y+t, d), F(a, y+t, 0), uv(.45), .85); m.quad('openings', F(b, y, d), F(b, y, 0), F(b, y+t, 0), F(b, y+t, d), uv(.45), .85)
    for x in (a, b, (a+b)/2): m.beam('wood', F(x, y, d), F(x, y+t, d), .075, .075, .9)
    for h, k in ((y, .15), (y+t*.42, .06), (y+t, .10)):
        m.beam('wood', F(a-.05, h, d), F(b+.05, h, d), k, k, 1., ends=True); [m.beam('wood', F(x, h, 0), F(x, h, d), k, k, .8) for x in (a, b)]
    m.quad('wood', F(a, y-.06, 0), F(b, y-.06, 0), F(b, y-.06, d), F(a, y-.06, d), None, .45); e = .12          # floor, then a hipped hood
    p, q, u, v, g, h = F(a-e, y+t+.03, d+e), F(b+e, y+t+.03, d+e), F(b+e, y+t+.03, 0), F(a-e, y+t+.03, 0), F(a+.12, y+t+.42, .02), F(b-.12, y+t+.42, .02); K = [(0, 0), (.5, 0), (.4, .25), (.1, .25)]
    m.quad('tile', p, q, h, g, K); m.poly('tile', [q, u, h], K[:3], .85); m.poly('tile', [v, p, g], K[:3], .85); m.quad('wood', v, u, q, p, None, .4)
    for x in (a+.12, b-.12): m.beam('wood', F(x, y-.62, .03), F(x, y-.08, d-.06), .09, .11, .8, ends=True)


def hull(P):
    return np.array(sh.orient_polygons(Polygon(P).convex_hull).exterior.coords)[:-1]


def blunt(Q, least=50., cut=.6):
    """An outline with its sharp corners cut across: the eave of a corner of 30 degrees runs 2 m out past the wall, a spike. The cut stays inside the eave, so the wall below is still covered."""
    out = []
    for i, q in enumerate(Q):
        a, b = Q[i-1]-q, Q[(i+1) % len(Q)]-q; A, B = np.hypot(*a), np.hypot(*b)
        out += [q+a/A*cut, q+b/B*cut] if (a @ b)/(A*B) > math.cos(math.radians(least)) and min(A, B) > 3*cut else [q]
    return np.array(out)


def ends(Q):
    """The two walls of an outline a ridge runs between: the shortest, and the one that best faces away from it."""
    e = np.roll(Q, -1, 0)-Q; Ls = np.hypot(*e.T); i = min(range(len(Q)), key=lambda k: Ls[k]); return i, max((k for k in range(len(Q)) if k != i), key=lambda k: -(e[k] @ e[i])/(Ls[k]*Ls[i])-.02*Ls[k])


def cover(m, l, T, top, r, colour, street, coarse=False, hang=None, faces=None):
    """Roof of a lot."""
    kind = l['roof']; n = len(T); st = l['style']; lean = leaning(l)
    if kind == 'flat':
        deck = top-.95; I = tuck(T, .34); r2 = sum(map(ord, l['id'])) % 5 < 2
        for i in range(n):
            j = (i+1) % n; m.quad('plaster', [*I[j], deck], [*I[i], deck], [*I[i], top], [*I[j], top], None, colour*.8)
            m.quad('trim', [*T[i], top], [*T[j], top], [*I[j], top], [*I[i], top], strip_uv(T, i, 'blue' if r2 else 'wine'), 1.)
        m.poly('ashlar', np.column_stack((I, np.full(n, deck))), None, np.array([[1., .74, .60], [.98, .86, .72], [1., .66, .54]][sum(map(ord, l['id'])) % 3]))
        if not coarse:
            a, b = TRIM['wine'][:2]; ringstrip(m, T, top-.42, top-.04, .07, 'trim', (a, b), street)
            if st != 'dres' or r.random() < .5: frieze(m, T, top, .78, .50, .035, TRIM['glyphs'][:2] if r.random() < .5 else TRIM['blue'][:2], street, lean)
            elif signs.SIGNS.get(l['id'].split('.')[0]+'.0.door', ('',))[0] == 'banner': frieze(m, T, top, .78, .50, .035, TRIM['glyphs'][:2], street, lean, True)          # a house with a banner of its own always has its marks cut under the parapet
            for i in range(n):          # corner posts
                if (street[i] or street[i-1]) and turns(T, i):
                    q = inset(T, .22)[i]; yaw = math.atan2(*(T[(i+1) % n]-T[i])[::-1]); m.box('plaster', [*q, top-.5], (.72, .72, .95), yaw, colour, .9, 'b'); m.box('ashlar', [*q, top-.74], (.40, .40, .25), yaw, .85, 1.8, 't'); m.box('trim', [*q, top+.45], (.74, .74, .16), yaw, 1., .92, '', [(0, .02), (.18, .02), (.18, .11), (0, .11)])
            Pg = Polygon(I); c = Pg.representative_point(); hang.append(dict(piece='RoofTerrace', at=np.array([c.x, c.y, deck]), yaw=0, poly=I, area=Pg.area, seed=l['id']))
        return
    Q = hull(T); e = np.roll(Q, -1, 0)-Q; Ls = np.hypot(*e.T); gables = ()
    if kind in ('gable', 'barrel') and len(Q) >= 4:
        # Gable the two shortest opposed edges, so the ridge runs the long way.
        gables = ends(Q)
        if kind == 'gable' and (e[gables[0]] @ e[gables[1]])/(Ls[gables[0]]*Ls[gables[1]]) > -.7: gables = (); Q = blunt(Q)          # no two walls face away from each other: a roof forced on it ends in half a gable, so it slopes to every side
    over = dict(gable=.65, hip=.55, thatch=.7, barrel=.25)[kind]; R = reach(inset(Q, -over), gables)
    if kind == 'gable':
        rise = min(3.3, R*.78); sec = lambda d: rise*(.55*(d/R)+.45*(d/R)**2.1); top_, R = roof(m, Q, top, sec, 'tile', over, gables, (0., R*.4, R*.75, R+1), .35, wall='plaster' if st == 'tile' else 'wood', tails=0 if coarse else 1.05, verge=None if coarse else ('trim', *TRIM['blue' if sum(map(ord, l['id'])) % 2 else 'wine'][:2]))
    elif kind == 'hip': rise = min(3.0, R*.62); sec = lambda d: rise*d/R; roof(m, Q, top, sec, 'tile', over, gables, (0., R+1), 0., tails=0 if coarse else 1.05)
    elif kind == 'thatch': rise = min(3.1, R*.95); sec = lambda d: rise*math.sin(min(d/R, 1)*math.pi/2)**.85; roof(m, Q, top, sec, 'thatch', over, gables, (0., R*.3, R*.65, R+1), 0., .32, 'thatch')
    else: rise = min(2.6, R*.8); sec = lambda d: rise*math.sqrt(max(0, 1-(1-min(d/R, 1))**2)); roof(m, Q, top, sec, 'glaze', over, gables, (0., R*.08, R*.3, R*.6, R+1), 0., .2, 'trim', wall='plaster')
    if coarse: return
    for t in eaves(Q, T): m.tris('wood', np.column_stack((t[::-1], np.full(3, top-.02)))[None], (t[::-1]/2.)[None], np.full((1, 3, 3), .5))
    if kind in ('gable', 'hip'):
        for a, b in ridges(Q, gables, over, sec, top, (0., R*.4, R*.75, R+1) if kind == 'gable' else None):
            if math.dist(a, b) > .3: m.beam('tile', np.add(a, (0, 0, .05)), np.add(b, (0, 0, .05)), .3, .2, .9, ends=True)
        for i in gables:
            finial(m, Q, i, gables, over, sec, top, st)
            if kind == 'gable' and st in ('tile', 'timber'): framed(m, Q, i, gables, over, sec, top)
    if kind == 'barrel':          # a glazed ridge between two spires
        for a, b in ridges(Q, gables, over, sec, top):
            if math.dist(a, b) > .6: m.beam('trim', np.add(a, (0, 0, .05)), np.add(b, (0, 0, .05)), .26, .2, 1., TRIM['gold'][:2])
        for i in gables: finial(m, Q, i, gables, over, sec, top, st)


def tuck(P, d):
    """`inset`, but a side shorter than the inset takes up closes to a point: left to itself it comes out the other way round, and its parapet hangs outside the house."""
    P = np.asarray(P, float); I = inset(P, d); n = len(P)
    for i in range(n):
        j = (i+1) % n
        if (I[j]-I[i]) @ (P[j]-P[i]) < 0: u = (P[j]-P[i])/np.hypot(*(P[j]-P[i]))*.002; c = (I[i]+I[j])/2; I[i], I[j] = c-u, c+u          # never quite nothing: a moulding is run along each side
    return I


def turns(T, i, least=1.3):
    """Whether two walls of some length meet at corner i at an angle: a corner stands a post, a rounded front of short faces does not."""
    a, b = T[i]-T[i-1], T[(i+1) % len(T)]-T[i]; A, B = np.hypot(*a), np.hypot(*b); return min(A, B) > least and (a[0]*b[1]-a[1]*b[0])/(A*B) > .5


def eaves(Q, T):
    """The roof stands on the plain outline Q. Where the wall T steps in from it, the underside is boarded over: triangles, counter-clockwise from above."""
    out = []
    for p in sh.get_parts(Polygon(Q).difference(Polygon(T).buffer(-.03))):
        if p.geom_type != 'Polygon' or p.area < .06: continue
        p = p.buffer(-.02, join_style=2).buffer(.02, join_style=2)          # not the hair-thin strip where wall and outline are one
        for t in sh.get_parts(sh.constrained_delaunay_triangles(p)): q = np.array(sh.orient_polygons(t).exterior.coords)[:3, :2]; out.append(q)
    return out


def under(Q, i, gables, over, sec):
    """How high the roof stands over gable i at each distance along it, by the roof's own rule (`lite.parts.roof`)."""
    n = len(Q); o = inset(np.asarray(Q, float), [-over*(.6 if k in gables else 1) for k in range(n)]); E = [(o[k], o[(k+1) % n]-o[k]) for k in range(n) if k not in gables]; a = np.array(Q[i]); u = np.array(Q[(i+1) % n])-a; u = u/np.hypot(*u)
    return lambda s: float(sec(max(0., min((a+u*s-p) @ [-e[1], e[0]]/np.hypot(*e) for p, e in E))))


def framed(m, Q, i, gables, over, sec, top):
    """The timber frame goes on up into a gable: studs to the rafters, a collar across them, a brace each side of the king post. Bare, a wide gable is one blank sheet over the lane."""
    a, b = Q[i], Q[(i+1) % len(Q)]; L = float(np.hypot(*(b-a))); roof_ = under(Q, i, gables, over, sec); X = np.linspace(0, L, 121); H = np.array([roof_(x) for x in X])-.30; peak, c = H.max(), float(X[H > H.max()-.01].mean())
    if L < 3. or peak < 1.: return
    f = Face([*a, top], [*b, top], [*a, top+1], [*b, top+1]); y = peak*.52; low = lambda s: min(roof_(s-.12), roof_(s+.12))-.30; use = X[H > y-.14]; rail(m, f, use[0], use[-1], y, .18, .08)
    for g in (-1, 1):
        room = c if g < 0 else L-c; n = max(1, round(room/2.1)); w = room/n
        for k in range(0 if g > 0 else 1, n):
            s = c+g*k*w
            if low(s) > .5: strip(m, f, s, 0, low(s), .2)
        p, q = f.at(c+g*min(w, room-.4), .1, .045), f.at(c+g*.12, y-.1, .045)
        if np.linalg.norm(p-q) > .8 and roof_(c+g*min(w, room-.4)) > .4: m.beam('wood', p, q, .09, .17, .85, up=f.out)


def finial(m, Q, i, gables, over, sec, top, st):
    """A turned gilt spire on a gable's peak: the bud and needle of the domes, small. Never crossed boards."""
    seg = ridges(Q, gables, over, sec, top); a = np.array(Q[i]); b = np.array(Q[(i+1) % len(Q)]); mid = (a+b)/2; ends = [np.array(p) for s in seg for p in s]
    if not ends: return
    p = min(ends, key=lambda q: np.hypot(*(q[:2]-mid))); t = np.append((b-a)/np.hypot(*(b-a)), 0)
    spire(m, p)


def spire(m, p, k=1.):
    a, b = TRIM['gold'][:2]; q = Mesh(); q.lathe('trim', p-[0, 0, .15], [(r*k, z*k) for r, z in ((.12, 0), (.12, .3), (.05, .36), (.16, .5), (.17, .6), (.05, .84), (.025, 1.0), (.004, 1.55))], 8)
    for P, U, C, N in q.parts['trim']: m.tris('trim', P, np.stack([U[..., 0]*.2, a+(b-a)*(.1+.8*(U[..., 1]*2 % 1))], -1), C, N)


def strip_uv(T, i, name):
    a, b, _ = TRIM[name]; L = np.hypot(*(T[(i+1) % len(T)]-T[i]))/4; return [(0, a), (L, a), (L, b), (0, b)]
