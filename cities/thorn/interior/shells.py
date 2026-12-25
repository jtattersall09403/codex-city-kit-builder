"""The fabric of a room in Thorn's ways of building: walls, floors, vaults, roofs, stairs. Room in, Mesh out."""
import math
import numpy as np
import shapely as sh
from shapely.geometry import Polygon, LineString, Point, box
import palette
from palette import TRIM, GLOW
import form
from form import bar, path
from lite import mesh as _mesh
_mesh.TILE.update({k: v[0] for k, v in palette.SKINS.items()}); _mesh.TILE.update(deck=2., ochre=4., clay=3., thatch=2., paving=4.)
from lite.mesh import Mesh, Face, TILE, inset
from lite.parts import outline, band, planes, reach
from lite.rooms import zone, flat, reveal, shadow, pieces_of, ring_of, biggest, shade3, convex, _q

T = lambda k: TRIM[k][:2]
def cell(r, uv): a, b, c, d = r; e = .004; uv = np.asarray(uv); return np.stack([a+e+uv[..., 0]*(c-a-2*e), b+e+uv[..., 1]*(d-b-2*e)], -1)

# One row a way of building. foot, dado and field are (sheet, tint). band is a trim strip between them.
STYLE = dict(
    dres=dict(foot=('dressed', (1, .97, .92)), knee=.46, out=.07, band=('fret', .30), field='lime', arch='pointed', frame=('voussoir', .24, .05), floor='flag', border='inlay', upper='deck', ceil='vault', rib='voussoir', glow='amber', reveal='lime', cornice='mould'),
    civic=dict(foot=('dressed', (1.05, 1., .93)), knee=.9, out=.08, band=('wine', .36), field='dressed', arch='pointed', frame=('voussoir', .28, .07), floor='flag', border='inlay', upper='redtile', ceil='painted', rib='wine', glow='amber', reveal='dressed', cornice='wine'),
    velothi=dict(foot=('block', (.92, .9, .86)), knee=.42, out=.06, band=('mould', .22), field='block', arch='pointed', frame=('voussoir', .2, .05), floor='paving', border=None, upper='deck', ceil='vault', rib='voussoir', glow='lattice', reveal='block', cornice='mould'),
    tile=dict(foot=('boards', (1, 1, 1)), knee=.86, out=.05, band=('carved', .16), field='lime', arch='rect', frame=('beam', .14, .06), floor='redtile', border='teal', upper='deck', ceil='beams', rib='beam', glow='grille', reveal='beam', cornice='carved'),
    timber=dict(tint=(1.45, 1.40, 1.32), foot=('boards', (.98, .84, .72)), knee=.95, out=.04, band=('carved', .14), field='boards', arch='rect', frame=('beam', .13, .05), floor='deck', border=None, upper='deck', ceil='beams', rib='beam', glow='grille', reveal='beam', cornice=None),
    reed=dict(foot=('reeds', (1, 1, 1)), knee=.5, out=.05, band=('lash', .1), field='weave', arch='rect', frame=('reeds', .1, .05), floor='deck', border=None, upper='deck', ceil='beams', rib='reeds', glow='louvre', reveal='beam', cornice=None),
    imperial=dict(foot=('dressed', (.66, .68, .72)), knee=.62, out=.07, band=('plain', .12), field='rubble', arch='round', frame=('voussoir', .26, .05), floor='redtile', border=None, upper='deck', ceil='beams', rib='beam', glow='grille', reveal='rubble', cornice=None),
    tsonac=dict(foot=('basalt', (1, 1, 1)), knee=.55, out=.12, band=('glyph', .5), field='basalt', arch='trapeze', frame=('basalt', .3, .08), floor='basalt', border='teal', upper='basalt', ceil='corbel', rib='teal', glow='louvre', reveal='basalt', cornice='glyph'))


def opening_line(st, h, grow=0.):
    kind = STYLE[st]['arch'] if st in STYLE else st; w, t = h.w+2*grow, h.t+grow
    if h.kind == 'link' and kind == 'round' and h.w > 1.3: pass
    if kind == 'trapeze': a, b = h.s-w/2, h.s+w/2; k = min(.18, w*.14); return np.array([(a, h.h0), (b, h.h0), (b-k, h.h0+t), (a+k, h.h0+t)])
    if kind == 'round' and h.kind == 'window': return outline('round', h.s, h.h0, w, t, 3)
    return outline(kind, h.s, h.h0, w, t, 4 if h.kind in ('door', 'link', 'shop') else 3)


def slow(f, s, y):
    """The slow, uneven change of a hand-washed wall over metres: no two bays match, and nothing repeats as a mark in a sheet would."""
    p = np.asarray(f.at(np.asarray(s, float), np.asarray(y, float), 0.)); a = np.sin(1.13*p[:, 0]+.71*p[:, 1]+.9*p[:, 2]); return 1+.075*a+.065*np.sin(2.3*p[:, 1]-1.9*p[:, 0]+1.7*p[:, 2]+1.6*a)


def crowned(room, i, z, arch):
    """The stretches of a wall, in metres, where an arch and its ring of stones rise past height z."""
    G = []
    for h in room.holes[i]:
        if h.h0+h.t < z+.02: continue          # an arch whose point only touches the cornice stands under it, uncut
        o = Polygon(opening_line(arch, h)); k = o & LineString([(h.s-9, max(h.h0+.1, z-.03)), (h.s+9, max(h.h0+.1, z-.03))]); w = (k.length/2 if h.h0+h.t > z else 0.)+.07; G.append((h.s-w, h.s+w))
    return G


def walls(room, top=None, look=None):
    """All walls of a room up to its springing or ceiling. look overrides the style row."""
    q = dict(STYLE[room.style]); q.update(look or {}); m = Mesh(); H = top or room.h; u0 = 0.; tint = np.array(q.get('tint', (1, 1, 1.))); wash = q.get('wash')
    for i in range(room.n):
        L = room.length(i); f = room.face(i, H); sh0 = shadow(room, i, H); f_ = lambda c, sh0=sh0, f=f: (lambda s, y: (sh0(s, y)*slow(f, s, y))[:, None]*np.asarray(c)); holes = [opening_line(q['arch'], h) for h in room.holes[i]]; b0 = room.z % 4
        k = q['knee']; mat, c = q['foot']; hb = q['band'][1] if q['band'] else 0.
        zone(m, f, 0., k, mat, holes, q['out'], col=f_(np.array(c)*(wash if wash is not None and q.get('washfoot') else 1.)), u0=u0, base=b0, turn=mat in ('boards',) and False)
        if hb: zone(m, f, k, k+hb, 'trim' if q['band'][0] in TRIM else q['band'][0], holes, q['out']+.025, T(q['band'][0]) if q['band'][0] in TRIM else None, f_((1, 1, 1)), u0=u0)
        ch = .2 if q['cornice'] and q['cornice'] in TRIM else 0.; ch = .34 if q['cornice'] == 'wine' else ch; field = q['field']; mid = k+hb; line = q.get('line')
        if line: zone(m, f, mid, line, field, holes, 0., col=f_(tint*np.asarray(wash)), u0=u0, base=b0); zone(m, f, line, line+.05, 'trim', holes, .018, T('gilt') if q.get('gilt') else T('strap'), f_((1, 1, 1)), u0=u0); mid = line+.05
        zone(m, f, mid, H-ch, field, holes, 0., col=f_(tint), u0=u0, base=b0)
        for h, o in zip(room.holes[i], holes): hole(m, room, i, f, h, o, q)
        u0 += L
        if q.get('posts'): posts(m, room, i, f, H, q)
    if ch:          # behind the stretches an arch takes out of the cornice the wall runs on up
        for i in range(room.n):
            f = room.face(i, H); sh0 = shadow(room, i, H); O = [opening_line(q['arch'], h) for h in room.holes[i]]
            for a, b in crowned(room, i, H-ch, q['arch']): zone(m, f, H-ch, H, q['field'], O, 0., col=lambda s, y, sh0=sh0, f=f: (sh0(s, y)*slow(f, s, y))[:, None]*tint, s0=max(0., a), s1=min(room.length(i), b), corner=0, u0=sum(room.length(k) for k in range(i)), base=room.z % 4)
    if ch: form.cornice(m, room, room.z+H-ch, room.z+H, q['cornice'], lambda i, s: float(np.interp(min(s, room.length(i)-s), [0, .4], [.80, .98])), 'mould' if q['cornice'] == 'mould' else 'flat', lambda i: [(room.length(i)-b, room.length(i)-a) for a, b in crowned(room, i, H-ch, q['arch'])])
    P = room.ring                                   # where a wall turns out into the room, close the corner of every strip that stands proud
    for i in range(room.n):
        a, b, d = P[i-1], P[i], P[(i+1) % room.n]; e, g = (b-a)/np.hypot(*(b-a)), (d-b)/np.hypot(*(d-b))
        if e[0]*g[1]-e[1]*g[0] > -.02: continue
        n1, n2 = np.array([-e[1], e[0]]), np.array([-g[1], g[0]]); k = q['knee']; hb = q['band'][1] if q['band'] else 0.; z = room.z; near = min(min([h.s-h.w/2 for h in room.holes[i-1]] or [9]), min([room.length(i)-h.s-h.w/2 for h in room.holes[i]] or [9]))
        if near < .02: continue
        ch = .34 if q['cornice'] == 'wine' else .2 if q['cornice'] in TRIM else 0.; c_ = (n1+n2)/np.hypot(*(n1+n2)); wood = q['rib'] in ('beam', 'reeds')          # a corner that turns out into the room wears a rounded bead of stone or a post, not a bare plaster edge
        if H-ch-k-hb > .6: path(m, 'beam' if wood else 'trim', [[*(b-c_*.004), z+k+hb-.01], [*(b-c_*.004), z+H-ch+.01]], .15, .040, None if wood else T('plain'), .92, normal=np.array([*c_, 0.])); path(m, 'beam' if wood else 'trim', [[*(b+c_*.026), z+k+hb-.01], [*(b+c_*.026), z+H-ch+.01]], .07, .030, None if wood else T('plain'), 1., normal=np.array([*c_, 0.]))
        if H-ch-k-hb > .6:          # the bead ends in a stop above the wall's foot and one under its cornice
            for y0, y1 in ((z+k+hb-.01, z+k+hb+.10), (z+H-ch-.09, z+H-ch+.01)): path(m, 'beam' if wood else 'trim', [[*(b+c_*.012), y0], [*(b+c_*.012), y1]], .20, .075, None if wood else T('plain'), 1., normal=np.array([*c_, 0.]))
        o_ = q['out']+(.025 if hb else 0); path(m, 'beam' if wood else 'trim', [[*(b+c_*(o_*.75-.01)), z], [*(b+c_*(o_*.75-.01)), z+k+hb+.06]], .22, .055, None if wood else T('plain'), .95, normal=np.array([*c_, 0.]))          # it stands on a foot of its own, down to the floor
        path(m, 'beam' if wood else 'trim', [[*(b+c_*(o_*.75-.01)), z], [*(b+c_*(o_*.75-.01)), z+.13]], .28, .085, None if wood else T('plain'), .9, normal=np.array([*c_, 0.]))          # and a plinth under it
        S = [(0., k, q['foot'][0], q['out'], None, np.asarray(q['foot'][1])*.9)]
        if hb: S.append((k, k+hb, 'trim', q['out']+.025, T(q['band'][0]), .95))
        for h0, h1, mat, o, st, c in S:
            A, B, w = b+n1*o, b+n2*o, math.dist(n1*o, n2*o)/TILE[mat]; v0, v1 = st or (h0/TILE[mat], h1/TILE[mat]); m.quad(mat, [*B, z+h0], [*A, z+h0], [*A, z+h1], [*B, z+h1], [(w, v0), (0, v0), (0, v1), (w, v1)], np.clip(np.asarray(c), 0, 1)); m.tris(mat, [[*b, z+h1], [*A, z+h1], [*B, z+h1]][::-1], [(0, v1)]*3, .95); m.tris(mat, [[*b, z+h0], [*A, z+h0], [*B, z+h0]], [(0, v0)]*3, .5)
    return m


def hole(m, room, i, f, h, o, q):
    """What stands in an opening: its thickness, its surround, and light or a leaf behind it."""
    rv = q['reveal']; fm, fw, fo = q['frame']; strip = T(fm) if fm in TRIM else (0., fw/TILE[fm]); mat = 'trim' if fm in TRIM else fm; proud = (q['out'] if h.h0 < q['knee'] else 0)+.0
    if h.kind in ('window', 'shop'):
        reveal(m, f, o, min(h.depth, .26), rv, 0., .10 if q['arch'] != 'rect' else .04, 'fill', 'glass', lambda uv: cell(GLOW[q['glow'] if h.kind == 'window' else 'grille'], uv), .9, .55)
        form.stones(m, f, o, fw*.8, fo, True, seed=i*7+int(h.s*10)) if fm == 'voussoir' else band(m, f, o, fw*.8, fo, mat, strip, False)
        g_ = max(.12, fw*.8+.05) if fm == 'voussoir' else .12; a, b, y, d = h.s-h.w/2-g_, h.s+h.w/2+g_, h.h0, fo+.07; V = lambda s, y, d: f.at(s, y, d)          # a sill to put things on
        for A, B, C, D, c in ((V(a, y-.09, d), V(b, y-.09, d), V(b, y+.01, d), V(a, y+.01, d), .95), (V(a, y+.01, d), V(b, y+.01, d), V(b, y+.01, -.05), V(a, y+.01, -.05), 1.05), (V(a, y-.09, 0), V(b, y-.09, 0), V(b, y-.09, d), V(a, y-.09, d), .5), (V(a, y-.09, 0), V(a, y-.09, d), V(a, y+.01, d), V(a, y+.01, 0), .7), (V(b, y-.09, d), V(b, y-.09, 0), V(b, y+.01, 0), V(b, y+.01, d), .7)): m.quad('trim' if mat == 'trim' else mat, A, B, C, D, _uvq(A, B, C, 'plain') if mat == 'trim' else None, min(c, 1.))
    else:
        dep = .32 if h.kind == 'door' else h.depth+.02
        if h.kind == 'link':          # the two halves of an arch between rooms are drawn from two walls that lie a little askew and two floors a little apart: a lip behind each shuts the slit between them
            g = opening_line(q['arch'], h, .09); k = TILE.get(rv, 1.)
            if len(g) == len(o): [m.quad(rv, *(f.at(x, y, -dep+.004) for x, y in (o[a], g[a], g[b], o[b])), [(x/k, y/k) for x, y in (o[a], g[a], g[b], o[b])], .6) for a, b in zip(range(len(o)), [*range(1, len(o)), 0]) if abs(o[a, 1]-o[b, 1]) > 1e-6 or o[a, 1] > h.h0+.01]
            m.quad(rv, f.at(h.s-h.w/2-.09, h.h0-.10, -dep+.004), f.at(h.s+h.w/2+.09, h.h0-.10, -dep+.004), f.at(h.s+h.w/2+.09, h.h0, -dep+.004), f.at(h.s-h.w/2-.09, h.h0, -dep+.004), None, .6)
        reveal(m, f, o, dep, rv, -.001 if fm == 'voussoir' else proud, 0., None, floor=False, col=.9, inner=.7 if h.kind == 'door' else .8)
        n = f.out; L, R = h.s-h.w/2, h.s+h.w/2; ft = q['floor'] if room.level == 0 else q['upper']; ft = 'flag' if ft == 'paving' else ft
        P = [f.at(L, h.h0, -dep), f.at(R, h.h0, -dep), f.at(R, h.h0, proud if h.h0 else .0), f.at(L, h.h0, proud if h.h0 else 0.)]; m.quad(ft, P[3], P[2], P[1], P[0], np.array([p[:2] for p in (P[3], P[2], P[1], P[0])])/TILE[ft], .75)
        form.stones(m, f, o, fw, fo+proud, True, seed=i*7+int(h.s*10), size=.33) if fm == 'voussoir' else band(m, f, o, fw, fo+proud, mat, strip, True)


def _uvq(A, B, C, strip):
    v0, v1 = T(strip); w = math.dist(A, B)/4; h = min(math.dist(B, C)/4, (v1-v0)*.9); return [(0, v0+.003), (w, v0+.003), (w, v0+.003+h), (0, v0+.003+h)]


def posts(m, room, i, f, H, q):
    """Wall frame: a post at each end and between openings, a head rail and a mid rail."""
    L = room.length(i); w, d = q['posts']; mat = 'beam' if q['rib'] == 'beam' else 'beam'; cut = sorted((h.s-h.w/2-.18, h.s+h.w/2+.18) for h in room.holes[i]); xs = [w/2, L-w/2] if L > 1. else [L/2]; n = max(1, round(L/2.1))
    for x in np.linspace(w/2, L-w/2, n+1)[1:-1]:
        for a, b in cut:
            if a-w/2 < x < b+w/2: x = a-w/2 if x-a < b-x else b+w/2
        if all(not (a-w/2+.01 < x < b+w/2-.01) for a, b in cut) and all(abs(x-y) > .7 for y in xs) and w < x < L-w: xs.append(x)
    room.info.setdefault('posts', {})[i] = xs
    for x in xs:
        path(m, mat, [f.at(x, 0), f.at(x, H)], w, d, col=[.7, .95], normal=f.out)
        if q.get('cap'): v0, v1 = T(q['cap']); k = (v1-v0)*4*.8; _collar(m, f, x, H-.52, k, w+.05, d+.03, q['cap'])
        if q.get('lash'):
            for y in (.35, H-.4): _collar(m, f, x, y, .14, w+.03, d+.02, 'lash')
    path(m, mat, [f.at(0, H-.09, 0), f.at(L, H-.09, 0)], .18, d+.02, col=.8, normal=f.out)


def _collar(m, f, x, y, h, w, d, strip):
    v = T(strip); a, b = x-w/2, x+w/2; k = 4.
    for A, B, C, D, l, c in ((f.at(a, y, d), f.at(b, y, d), f.at(b, y+h, d), f.at(a, y+h, d), w, 1.), (f.at(a, y, 0), f.at(a, y, d), f.at(a, y+h, d), f.at(a, y+h, 0), d, .75), (f.at(b, y, d), f.at(b, y, 0), f.at(b, y+h, 0), f.at(b, y+h, d), d, .75)): m.quad('trim', A, B, C, D, [(x/k, v[0]), ((x+l)/k, v[0]), ((x+l)/k, v[1]), (x/k, v[1])], c)


# ---------------------------------------------------------------------------------------------- floors
def long_way(g): r = np.array(g.minimum_rotated_rectangle.exterior.coords); a, b = r[1]-r[0], r[2]-r[1]; v = a if np.hypot(*a) > np.hypot(*b) else b; return v/np.hypot(*v)


def radial(m, o, R, z, strip='bluetile'):
    """A round floor of cut wedges with real joints, a band of tile or paint through it."""
    o = np.asarray(o, float); P = lambda r, a, h: [o[0]+r*math.cos(a), o[1]+r*math.sin(a), h]; edge = [R*f for f in (.13, .27, .42, .57, .64, .80, 1.)]; a = np.linspace(0, math.tau, 33)
    m.poly('dressed', [P(R, x, z-.012) for x in a[:-1]], None, .34); m.poly('lime', [P(edge[0]-.006, x, z) for x in np.linspace(0, math.tau, 13)[:-1]], None, np.array((.80, .71, .57))); G = np.random.default_rng(3)
    for k, (r0, r1) in enumerate(zip(edge, edge[1:])):
        if k == 3: n = 64
        else: n = max(8, round(math.tau*r1/.52/4)*4)
        for i in range(n):
            b0, b1 = (i+(k % 2)*.5)*math.tau/n, (i+1+(k % 2)*.5)*math.tau/n; j = .006
            if k == 3: v0, v1 = T(strip); m.quad('trim', P(r0+j, b0, z), P(r1-j, b0, z), P(r1-j, b1, z), P(r0+j, b1, z), [(i*.05, v0), (i*.05, v1), (i*.05+.05, v1), (i*.05+.05, v0)], .9); continue
            mid = (b0+b1)/2; q = [(r0+j, b0+j/r0), (r1-j, b0+j/r1), *([(r1-j, mid)] if r1 > 1.2 else []), (r1-j, b1-j/r1), (r0+j, b1-j/r0)]; u, v = G.random(2); m.poly('lime', [P(r, x, z) for r, x in q], [((r*math.sin(x-mid)+.3)*.24+u, (r-r0)*.24+v) for r, x in q], np.array((.80, .71, .57))*G.uniform(.80, 1.08))


def floor(room, look=None):
    q = dict(STYLE[room.style]); q.update(look or {}); m = Mesh(); g = room.floor; mat = q['floor'] if room.level == 0 else q['upper']; P = room.ring; along = long_way(room.poly) if mat in ('deck', 'redtile', 'dressed') else (1, 0); z = room.z
    def dark(p):
        d = np.array([room.poly.exterior.distance(Point(x)) for x in p]); return np.interp(d, [0, .5, 1.6], [.66, .9, 1.])
    if room.info.get('dome'):          # rings of cut stone under the dome, plain paving round them
        o, R = room.info['dome']['at'], room.info['dome']['R']-.30; a = np.linspace(0, math.tau, 33)[:-1]; C = Polygon(o+R*np.column_stack((np.cos(a), np.sin(a)))); radial(m, o, R, z); g = g-C
    if q.get('court') and room.info.get('open') is not None:          # the floor under a gallery's opening: a painted border, red tile, round pavements
        V = room.info['open'].buffer(-.12, join_style='mitre'); I = V.buffer(-.42, join_style='mitre'); a, b = ring_of(V), ring_of(I); s = int(np.argmin(np.hypot(*(b-a[0]).T))); b = np.roll(b, -s, 0); v0, v1 = T(q['court']); g = g-V; ax = long_way(I); side = [abs(np.ptp(b@x)) for x in (ax, np.array([-ax[1], ax[0]]))]; R = min(side)/2-.22; n = max(1, int(side[0]/(2*R+.5))); mid = np.array(I.centroid.coords[0]); field = I
        for i in range(4): j = (i+1) % 4; L = math.dist(a[i], a[j]); u = (a[j]-a[i])/L; m.quad('trim', [*a[i], z], [*a[j], z], [*b[j], z], [*b[i], z], [(0, v0), (L/4, v0), ((b[j]-a[i])@u/4, v1), ((b[i]-a[i])@u/4, v1)], .9)
        for k in range(n):
            o = mid+ax*((k-(n-1)/2)*side[0]/n); t = np.linspace(0, math.tau, 33)[:-1]; field = field-Polygon(o+R*np.column_stack((np.cos(t), np.sin(t)))); radial(m, o, R, z, q['court'])
        flat(m, 'redtile', field, z, True, ax, None, b[0])
    if mat == 'deck' or not q['border'] or room.level:
        b = .5; I = room.poly.buffer(-b, join_style='mitre')
        flat(m, mat, (g-I), z, True, along, dark, P[0]); flat(m, mat, g & I, z, True, along, dark, P[0]) if not I.is_empty else None
        return m
    # A margin of the field stone, the inlaid border, then the field.
    k = TRIM[q['border']][2]; A, B = .30, .30+k*.8; R0, R1 = room.poly.buffer(-A, join_style='mitre'), room.poly.buffer(-B, join_style='mitre')
    if R1.is_empty or R1.geom_type != 'Polygon' or R1.area < 4: flat(m, mat, g, z, True, along, dark, P[0]); return m
    flat(m, mat, g-R0, z, True, along, dark, P[0]); flat(m, mat, g & R1, z, True, along, None, P[0])
    a, b = ring_of(R0), ring_of(R1); v0, v1 = T(q['border']); run = 0; keep = sh.union_all(room.solid) if room.solid else None
    if len(a) == len(b):
        s = int(np.argmin(np.hypot(*(b-a[0]).T))); b = np.roll(b, -s, 0); n = len(a)
        for i in range(n):
            j = (i+1) % n; L = math.dist(a[i], a[j]); p = Polygon([a[i], a[j], b[j], b[i]]); u = (a[j]-a[i])/L; w = np.array([-u[1], u[0]])
            for c in pieces_of(p & g):
                r = ring_of(c); uv = np.stack([(run+(r-a[i]) @ u)/4, v0+((r-a[i]) @ w)/(B-A)*(v1-v0)], -1); m.poly('trim', np.column_stack((r, np.full(len(r), z))), uv, .95)
            run += L
    else: flat(m, mat, g & (R0-R1), z, True, along, None, P[0])
    return m


# ---------------------------------------------------------------------------------------------- ceilings
def crests(poly, gables=()):
    """Lines where two slopes of a vault or roof meet: (p, d, q, e), each end with its distance from the eave."""
    out = []; F = [(Polygon(q), q, d) for _, q, d in planes(poly, gables, (0., 1e3)) if len(q) > 2]
    for x, (A, qa, da) in enumerate(F):          # two slopes meet along the whole length their edges share, however each of them is cut into corners
        for B, *_ in F[x+1:]:
            e = A.exterior & B.exterior.buffer(.012); P = [c for g in sh.get_parts(e) for c in getattr(g, 'coords', ())]
            if len(P) < 2: continue
            P = np.array(P); i, j = max(((i, j) for i in range(len(P)) for j in range(i)), key=lambda t: math.dist(P[t[0]], P[t[1]])); p, r = P[i], P[j]
            if math.dist(p, r) < .08: continue
            K = np.column_stack((qa, np.ones(len(qa)))); k = np.linalg.lstsq(K, np.asarray(da, float), rcond=None)[0]; dp, dr = (max(float(np.dot(k, [*v, 1])), 0.) for v in (p, r))
            if dp > .02 or dr > .02: out.append((p, dp, r, dr))
    return out


def shell_over(m, mat, poly, z, sec, gables=(), bands=5, col=(.72, 1.), under=True, uv='metres', drop=0.):
    """The underside of a vault, dome or roof whose height is sec(distance from the wall). Smooth along the curve."""
    R = reach(poly, gables); p = np.asarray(poly, float); n = len(p); k = TILE.get(mat, 1.); t = np.linspace(0, 1, bands+1); D = R*(1-np.cos(t*math.pi/2)) if bands > 1 else np.array([0., R]); D[-1] = R+1
    slope = lambda d: (sec(np.minimum(d+.02, R))-sec(np.maximum(d-.02, 0)))/np.maximum(np.minimum(d+.02, R)-np.maximum(d-.02, 0), 1e-6)
    for i, q, d in planes(p, gables, D):
        e = p[(i+1) % n]-p[i]; L = np.hypot(*e); e = e/L; w = np.array([-e[1], e[0]]); s = (q-p[i]) @ e; h = sec(d); run = np.array([_arc(sec, x) for x in d]); g = np.clip(slope(d), -6, 6); N = np.column_stack((w*g[:, None], -np.ones(len(d)))); N /= np.linalg.norm(N, axis=1)[:, None]
        P = np.column_stack((q, z+h)); c = np.interp(d/R, [0, .35, 1], [col[0], (col[0]+2*col[1])/3, col[1]])
        U = np.stack([s/k, run/k], 1) if uv == 'metres' else np.stack([(s-L*d/(2*R))/np.maximum(L*(1-d/R), 1e-3) if False else s/L, d/R], 1)
        for a in range(1, len(q)-1): x = [0, a+1, a]; m.tris(mat, P[x], U[x], np.repeat(c[x][:, None], 3, 1), N[x])
    return R


def _arc(sec, d, n=6): x = np.linspace(0, d, n+1); y = np.array([sec(np.array([v]))[0] for v in x]); return float(np.hypot(np.diff(x), np.diff(y)).sum())


def is_convex(g): return g.convex_hull.area-g.area < .012*g.area


def beams(m, room, g, z, q, step=.85, size=(.16, .18), along=None, soffit='boards', main=True):
    """Boards on joists, joists on a main beam. g is the ceiling without its stair wells."""
    a = long_way(room.poly) if along is None else np.asarray(along); w = np.array([-a[1], a[0]]); flat(m, soffit, g, z, False, w, lambda p: np.interp([room.poly.exterior.distance(Point(x)) for x in p], [0, 1.2], [.5, .8]), room.ring[0]); s = room.ring @ a; mat = 'beam'; t = room.ring @ w; wide = np.ptp(t)
    deep = .24 if wide > 4.6 and main else 0.; n = max(2, round(np.ptp(s)/step)); col = np.asarray(q.get('beamtint', (1, 1, 1)))
    for x in np.linspace(s.min(), s.max(), n+1)[1:-1]:
        c = LineString([a*x+w*(t.min()-1), a*x+w*(t.max()+1)]) & g
        for l in sh.get_parts(c):
            if l.length > .5: p, r = np.array(l.coords)[[0, -1]]; bar(m, mat, [*p, z], [*r, z], size[0], size[1], .85)
            if l.length > .5 and q.get('painted'): stripe(m, [*p, z-size[1]-.004], [*r, z-size[1]-.004], size[0]*.94, q['painted'])
    for p in pieces_of(room.info['well']) if room.info.get('well') is not None else []:          # round a stairwell the cut joists are framed into a trimmer
        r = ring_of(p.simplify(.02))
        for x, y in zip(r, np.roll(r, -1, 0)):
            L = math.dist(x, y)
            if L < .25 or room.poly.exterior.distance(Point((x+y)/2)) < .16: continue
            u = (y-x)/L; o = np.array([u[1], -u[0]])*size[0]/2; bar(m, mat, [*(x+o-u*.02), z], [*(y+o+u*.02), z], size[0], size[1]+.025, .95)
    if deep:
        for k in ([.5] if wide < 7.5 else [1/3, 2/3]):
            y = t.min()+wide*k; c = LineString([w*y+a*(s.min()-1), w*y+a*(s.max()+1)]) & g
            for l in sh.get_parts(c):
                if l.length > .8:
                    p, r = np.array(l.coords)[[0, -1]]; bar(m, mat, [*p, z-size[1]*.6], [*r, z-size[1]*.6], .26, deep, .95); room.info.setdefault('mains', []).append((p, r, z-size[1]*.6-deep)); [held(m, room, *e, z-size[1]*.6-deep, q) for e in ((p, r), (r, p))]
                    if q.get('painted'): stripe(m, [*p, z-size[1]*.6-deep-.004], [*r, z-size[1]*.6-deep-.004], .25, q['painted'])


def held(m, room, p, r, z, q):
    """What a main beam rests on where it meets the wall: a stone corbel of three steps, or in a timber house a bracket with a brace. Over an opening's point it is one low stone."""
    if room.poly.exterior.distance(Point(p)) > .12: return
    i = min(range(room.n), key=lambda k: LineString(room.ends(k)).distance(Point(p))); s = room.s_of(i, p); f = room.face(i, room.h); out = np.asarray(f.out, float); top = z-room.z; H_ = [Polygon(opening_line(q['arch'], h)).buffer(.17) for h in room.holes[i]]; d = next((x for x in (.56, .45, .30, .15) if not any(o.intersects(box(s-.21, top-x, s+.21, top)) for o in H_)), 0)
    if d < .06: return
    room.info.setdefault('corbels', []).append(np.asarray(p, float)); yaw = math.atan2(out[1], out[0])-math.pi/2; at = f.at(min(max(s, .20), max(room.length(i)-.20, .20)), top)
    if q['rib'] in ('beam', 'reeds') and d > .5: form.cbox(m, 'beam', -.12, .12, -.04, .42, -.17, 0, .9, '', at=at, yaw=yaw); form.cbox(m, 'beam', -.10, .10, -.02, .09, -.62, -.16, .82, 't', at=at, yaw=yaw); m.beam('beam', at+out*.05+[0, 0, -.52], at+out*.34+[0, 0, -.15], .10, .10, .86)
    else:
        n = 3 if d > .4 else 2 if d > .2 else 1; mat = q['foot'][0] if q['foot'][0] in ('dressed', 'block', 'rubble', 'basalt') else 'dressed'
        for k in range(n): h = min(.15, d/n); e = n-1-k; form.cbox(m, mat, -.21+.035*e, .21-.035*e, -.05, .30-.085*e, -h*(e+1), -h*e, .74+.09*k, '', at=at, yaw=yaw)


def stripe(m, a, b, w, strip):
    a, b = np.asarray(a, float), np.asarray(b, float); u = (b-a)/np.linalg.norm(b-a); s = np.cross(u, (0, 0, 1.)); L = np.linalg.norm(b-a)/4*1.6; v0, v1 = T(strip); m.quad('trim', a+s*w/2, b+s*w/2, b-s*w/2, a-s*w/2, [(0, v0), (L, v0), (L, v1), (0, v1)], .9)


def rib(m, P, w, d, strip, col=1.):
    """A vault rib as a mason cuts it: a flat nose between two hollow-looking chamfers, lit differently on each face. path() gives a plain bar."""
    if len(P) > 2:          # smooth: a curve through the points, twice as many of them
        t = np.arange(len(P)); s = np.linspace(0, len(P)-1, 2*len(P)-1); from scipy.interpolate import CubicSpline
        P = CubicSpline(t, np.asarray(P, float))(s); col = np.interp(s, t, np.broadcast_to(col, len(t)))
    P = np.asarray(P, float); n = len(P); C = np.broadcast_to(np.asarray(col, float), n); T_ = np.gradient(P, axis=0); T_ /= np.linalg.norm(T_, axis=1)[:, None]; run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]/4
    S = np.cross(T_, (0, 0, -1.)); S /= np.maximum(np.linalg.norm(S, axis=1), 1e-9)[:, None]; F = np.cross(S, T_); v0, v1 = strip; g = (v1-v0)*.16; v0, v1 = v0+g, v1-g
    Q = [(-.5, -.03, 0.), (-.5, .22, .14), (-.21, 1., .34), (.21, 1., .66), (.5, .22, .86), (.5, -.03, 1.)]; shade = [.62, .78, 1., .78, .62]
    for i in range(n-1):
        for (a, b, u), (c, e, x), k in zip(Q, Q[1:], shade):
            q = [P[j]+S[j]*w*s_+F[j]*d*f_ for j, s_, f_ in ((i, a, b), (i, c, e), (i+1, c, e), (i+1, a, b))]; away = S[i]*(a+c)/2*w+F[i]*max((b+e)/2-.3, 0)*d; y = [v0+(v1-v0)*z for z in (u, x)]
            _q(m, 'trim', *q, [(run[i], y[0]), (run[i], y[1]), (run[i+1], y[1]), (run[i+1], y[0])], [C[i]*k, C[i]*k, C[i+1]*k, C[i+1]*k], away)


def boss(m, at, r, strip, n=12):
    """The keystone that locks the ribs of a vault: a round stone hung a little below them, chamfered, with a button in its middle."""
    a = np.linspace(0, math.tau, n, endpoint=False); v0, v1 = strip; c = np.asarray(at, float); g = (v1-v0)*.2; row = [(1., .03), (1., -.13), (.80, -.18), (.52, -.165), (.44, -.21), (.0, -.235)]; lit = [.62, .8, .95, .8, 1.]
    R = [np.column_stack((c[0]+r*k*np.cos(a), c[1]+r*k*np.sin(a), np.full(n, c[2]+h))) for k, h in row]
    for i, (A, B) in enumerate(zip(R, R[1:])):
        for j in range(n):
            k = (j+1) % n; away = np.array([math.cos(a[j]+math.pi/n)*(1. if i < 2 or i == 3 else .2), math.sin(a[j]+math.pi/n)*(1. if i < 2 or i == 3 else .2), -.6 if i else 0.]); u0, u1 = j/n*r*6.3/4, (j+1)/n*r*6.3/4; w0, w1 = v0+g+(v1-v0-2*g)*i/5, v0+g+(v1-v0-2*g)*(i+1)/5
            if i < 4: _q(m, 'trim', A[j], B[j], B[k], A[k], [(u0, w0), (u0, w1), (u1, w1), (u1, w0)], [lit[i]]*4, away)
            else: t = np.array([A[j], A[k], B[j]]); t = t if np.cross(t[1]-t[0], t[2]-t[0])[2] < 0 else t[[1, 0, 2]]; N = np.cross(t[1]-t[0], t[2]-t[0]); m.tris('trim', t, np.array([(u0, w0), (u1, w0), (u0, w1)]), np.ones((3, 3)), np.repeat([N/np.linalg.norm(N)], 3, 0))


def vault(m, room, q, mat=None, spring=None, ribs=True):
    """Shallow ribbed vault. A stair along one wall keeps a flat strip of its own, parted off by an arch."""
    g = room.poly; z = room.z; H = room.h; sp = spring or H-.62; need = max([h.h0+h.t for w_ in room.holes for h in w_ if h.kind != 'window'] or [0.])
    if need > sp-.02:          # a door or a way on raised ground: the vault springs from above its point, or the room is ceiled flat, and no arch is cut off by it
        if H-need < .40: return None
        sp = need+.06
    rise = H-sp-.03; mat = mat or q['field']; gab = (); hole = None; free = None
    up = room.info.get('well')          # the well of the flight that leaves this room
    if up is not None and not up.is_empty:
        st = room.stairs[-1]
        if len(st.flights) == 1:
            a, b, *_ , p, r, u = st.flights[0]; m2 = (a-p)/np.hypot(*(a-p)); W = np.hypot(*(a-p))+.04; far = 60.; strip = Polygon([p-u*far-m2*3, p+u*far-m2*3, p+u*far+m2*W, p-u*far+m2*W]); rest = biggest(g-strip)
            if rest.area < .45*g.area: return None
            hole = (g & strip); g = rest; free = (p+m2*W, u, m2)
        else: return None
    if not is_convex(g): return None
    R_ = ring_of(g.convex_hull.simplify(.03)); n = len(R_); gables = []
    if free is not None:
        for i in range(n):
            a, b = R_[i], R_[(i+1) % n]
            if abs((a-free[0]) @ free[2]) < .06 and abs((b-free[0]) @ free[2]) < .06: gables.append(i)
    R = reach(R_, gables); sec = lambda d: rise*np.sqrt(np.clip(1-(1-np.clip(np.asarray(d, float)/R, 0, 1))**2, 0, 1)); tint = np.array(q.get('tint', (1, 1, 1.)))
    shell_over(m, mat, R_, z+sp, sec, gables, 5, (.62, .97)); v = T(q['rib']); strip = lambda: v
    lines = []
    if ribs:
        for p, d, r, e in crests(R_, gables):
            t = np.linspace(0, 1, 7 if abs(d-e) > .3 else 2); P = np.column_stack((p+(r-p)*t[:, None], z+sp+sec(d+(e-d)*t))); lines.append(P)
        for i in range(n):
            a, b = R_[i], R_[(i+1) % n]; L = np.hypot(*(b-a)); u = (b-a)/L; w = np.array([-u[1], u[0]])
            if i in gables: continue
            mid = (R_.max(0)+R_.min(0))/2; at_ = (mid-a) @ u          # every rib keeps one spacing out from the room's middle, so two from facing walls meet at the crown
            for s in [at_+3.*k for k in range(-9, 10) if L > 4.2 and .7 < at_+3.*k < L-.7]:
                c = a+u*s; far = R; k_ = min(range(room.n), key=lambda k: LineString(room.ends(k)).distance(Point(c))); s_ = room.s_of(k_, c)
                if any(abs(h.s-s_) < h.w/2+.34 and h.h0+h.t+.2 > sp-.56 for h in room.holes[k_]): continue          # no rib comes down on the point of an arch
                for j in range(n):
                    if j == i or j in gables: continue
                    e = R_[(j+1) % n]-R_[j]; e /= np.hypot(*e); o = np.array([-e[1], e[0]]); den = 1-w @ o
                    if den > 1e-6: far = min(far, ((c-R_[j]) @ o)/den)
                if far > .5: t = far*(1-np.cos(np.linspace(0, 1, 6)*math.pi/2)); lines.append(np.column_stack((c+w*t[:, None], z+sp+sec(t)))); room.info.setdefault('springs', []).append((c, w))
        for P in lines: rib(m, P, .22, .12, v, np.linspace(.7, 1, len(P)))
        ends = [e for P in lines for e in (P[0], P[-1]) if e[2] > z+sp+.12]; done = []
        for e in ends:          # where ribs run together they are locked by a carved stone, and none of them is seen to end
            if all(math.dist(e[:2], x[:2]) > .30 for x in done): done.append(e); boss(m, e, .21, v)
        for i in range(n):
            if i in gables or (i-1) % n in gables: continue
            a, b, c = R_[i-1], R_[i], R_[(i+1) % n]; e, f = (a-b)/np.hypot(*(a-b)), (c-b)/np.hypot(*(c-b)); w = e+f; w = w/max(np.hypot(*w), 1e-6)
            if any(math.dist(e_[:2], b) < .5 for P in lines for e_ in (P[0], P[-1])): room.info.setdefault('springs', []).append((b, w))          # a stone only where a rib comes down
    room.info['spring'] = sp
    if hole is not None:
        flat(m, q['field'], hole-up.buffer(-.0), z+H, False, None, .75 if False else None, room.ring[0])
        for i in gables:            # the arch that parts stair from vault, both faces and its rib
            a, b = R_[i], R_[(i+1) % n]; L = np.hypot(*(b-a)); u = (b-a)/L; t = np.linspace(0, 1, 13); Q = a+(b-a)*t[:, None]; D = np.full(13, 1e3)
            for j in range(n):
                if j in gables: continue
                e = R_[(j+1) % n]-R_[j]; e /= np.hypot(*e); D = np.minimum(D, (Q-R_[j]) @ np.array([-e[1], e[0]]))
            zz = z+sp+sec(np.maximum(D, 0)); o = np.array([u[1], -u[0]])*.02; k = TILE[mat]
            for x in range(12):
                A, B, C, E = [*(Q[x]+o), zz[x]], [*(Q[x+1]+o), zz[x+1]], [*(Q[x+1]+o), z+H], [*(Q[x]+o), z+H]; m.quad(mat, A, B, C, E, [(t[x]*L/k, zz[x]/k), (t[x+1]*L/k, zz[x+1]/k), (t[x+1]*L/k, (z+H)/k), (t[x]*L/k, (z+H)/k)], .85)
            path(m, 'trim', np.column_stack((Q, zz)), .30, .14, v, .95); room.info.setdefault('springs', []).append((a, u)); room.info['springs'].append((b, -u))
    return sp


def roofed(m, room, q, kind):
    """A top storey open to its roof, with the frame that carries it. Returns the ridge height, or None if the plan is too crooked."""
    g = room.poly
    if not is_convex(g): return None
    P = ring_of(g.convex_hull.simplify(.03)); n = len(P); e = np.roll(P, -1, 0)-P; Ls = np.hypot(*e.T); gab = (); z = room.z+room.h
    lw = long_way(g); ends = [k for k in range(n) if Ls[k] > .5*np.ptp(P @ np.array([-lw[1], lw[0]]))] or list(range(n)); short = min(ends, key=lambda k: abs(e[k] @ lw)/Ls[k]-.01*Ls[k])          # a gable stands across the long way, never on a cut-off corner
    if kind == 'gable' and n >= 4: i = short; j = max((k for k in range(n) if k != i), key=lambda k: -(e[k] @ e[i])/(Ls[k]*Ls[i])-(1. if k not in ends else 0.)); gab = (i, j)
    if kind == 'barrel' and n >= 4: i = short; j = max((k for k in range(n) if k != i), key=lambda k: -(e[k] @ e[i])/(Ls[k]*Ls[i])-(1. if k not in ends else 0.)); gab = (i, j)
    R = reach(P, gab); rise = dict(gable=min(3.1, R*.78), hip=min(2.8, R*.62), thatch=min(2.9, R*.95), barrel=min(2.2, R*.7))[kind]
    sec = {'gable': lambda d: rise*(.55*(np.asarray(d)/R)+.45*(np.asarray(d)/R)**2.1), 'hip': lambda d: rise*np.asarray(d)/R, 'thatch': lambda d: rise*np.sin(np.minimum(np.asarray(d)/R, 1)*math.pi/2)**.85,
           'barrel': lambda d: rise*np.sqrt(np.clip(1-(1-np.clip(np.asarray(d)/R, 0, 1))**2, 0, 1))}[kind]
    mat = {'thatch': 'thatch', 'barrel': q['field']}.get(kind, 'boards'); shell_over(m, mat, P, z, sec, gab, {'hip': 1, 'gable': 3}.get(kind, 4), (.45, .8)); wood = 'beam'
    D = lambda x: np.min([(x-P[k]) @ np.array([-e[k][1], e[k][0]])/Ls[k] for k in range(n) if k not in gab], 0)
    nb = {'hip': 1, 'gable': 3}.get(kind, 4); br = R*(1-np.cos(np.linspace(0, 1, nb+1)*math.pi/2)) if nb > 1 else np.array([0., R]); curve = sec; sec = lambda d: np.interp(d, br, curve(br))          # the roof as it is built: flat strips between these lines
    for i in gab:
        a, b = P[i], P[(i+1) % n]; t = np.unique(np.r_[np.linspace(0, 1, 9), br/Ls[i], 1-br/Ls[i]].clip(0, 1).round(4)); Q = a+(b-a)*t[:, None]; h = sec(np.maximum(D(Q), 0)); h = h+.06*(h > .02); up = np.column_stack((Q, z+h)); lo = np.column_stack((Q, np.full(len(t), z))); k = TILE[q['field']]; s = t*Ls[i]
        for x in range(len(t)-1):
            if max(h[x], h[x+1]) > .01: m.quad(q['field'], lo[x+1], lo[x], up[x], up[x+1], [(s[x+1]/k, z/k), (s[x]/k, z/k), (s[x]/k, up[x, 2]/k), (s[x+1]/k, up[x+1, 2]/k)], .82)
        rim = up+np.array([*(-np.array([e[i][1], -e[i][0]])/Ls[i]*.08), -.06]); path(m, 'trim', rim, .20, .10, T(q['rib']), .9) if kind == 'barrel' and q['rib'] in TRIM else path(m, wood, rim, .16, .14, col=.8); room.info.setdefault('gables', []).append((a, b, z, float(h.max())))
    rid = max(crests(P, gab), key=lambda c: min(c[1], c[3])*10+math.dist(c[0], c[2]), default=None)
    if rid is None: return rise
    ax = long_way(g) if math.dist(rid[0], rid[2]) < .4 else (rid[2]-rid[0])/math.dist(rid[0], rid[2]); w = np.array([-ax[1], ax[0]]); s = P @ ax; mid = (rid[0]+rid[2])/2; step = 1.35 if kind == 'thatch' else 2.3; N = max(1, round(np.ptp(s)/step))
    if kind == 'barrel':
        for x in np.linspace(s.min(), s.max(), N+1)[1:-1]:
            c = LineString([ax*x-w*900, ax*x+w*900]) & g
            if c.length > 1: p, r = np.array(c.coords)[[0, -1]]; y = (r-p)/math.dist(p, r); room.info.setdefault('springs', []).extend(((p, y), (r, -y))); room.info['spring'] = room.h; Q = p+(r-p)*np.linspace(0, 1, 13)[:, None]; path(m, 'trim', np.column_stack((Q, z+sec(np.maximum(D(Q), 0)))), .22, .12, T(q['rib']), .9)
        return rise
    for x in np.linspace(s.min(), s.max(), N+1)[1:-1]:
        c = LineString([ax*x-w*900, ax*x+w*900]) & g
        if c.length < 1.4: continue
        p, r = np.array(c.coords)[[0, -1]]; c_ = 15 if kind == 'thatch' else 11; Q = p+(r-p)*np.linspace(0, 1, c_)[:, None]; h = sec(np.maximum(D(Q), 0)); path(m, 'reeds' if kind == 'thatch' else wood, np.column_stack((Q, z+h)), .13 if kind == 'thatch' else .2, .10 if kind == 'thatch' else .2, col=.85)
        if kind != 'thatch' and h.max() > 1.0:
            y = h.max()*.52; k = np.where(h >= y)[0]
            if len(k) > 1: bar(m, wood, [*Q[k[0]-1], z+y], [*Q[min(k[-1]+1, c_-1)], z+y], .16, .2, .9)
            if not room.wells or not c.crosses(room.wells[0].boundary) or True:
                bar(m, wood, [*p, z+.06], [*r, z+.06], .2, .24, .9)
                for a, b in ((p, r), (r, p)):          # curved braces from tie to rafter
                    u = (b-a)/c.length; t = np.linspace(0, 1, 6); B = np.array([[*(a+u*(.15+.26*c.length*v)), z+.06+(h.max()*.62)*(1-(1-v)**2)*.0+0] for v in t]); hh = np.interp(np.linspace(0, .30, 6), np.linspace(0, 1, c_), h); B[:, 2] = z+.02+hh*np.linspace(0, .9, 6)**.6; path(m, wood, B, .12, .10, col=.8, normal=(0, 0, -1.))
        room.info.setdefault('trusses', []).append((p, r, z))
    if kind == 'thatch':
        for v in (.12, .32, .56):
            I = Polygon(P).buffer(-R*v, join_style='mitre')
            if I.is_empty: continue
            I = ring_of(biggest(I)); h = z+float(sec(R*v))-.06
            for a, b in zip(I, np.roll(I, -1, 0)):
                if math.dist(a, b) > .3: path(m, wood, [[*a, h], [*b, h]], .07, .06, col=.8)
    if kind in ('hip', 'gable'):          # a rafter up every hip
        for p, d, r, f in crests(P, gab):
            if abs(d-f) > .3 and math.dist(p, r) > .5: path(m, wood, [[*p, z+float(sec(d))+.01], [*((p+r)/2), z+float(sec((d+f)/2))+.01], [*r, z+float(sec(f))+.01]], .17, .16, col=.85)
    a, b = rid[0], rid[2]
    if math.dist(a, b) > .5: h = z+float(sec(min(rid[1], rid[3])))-.02; bar(m, wood, [*a, h], [*b, h], .18, .22, .85)
    return rise


def corbelled(m, room, q, mat='basalt', steps=4, spring=None):
    """Tsonac ceiling: courses stepping inwards to a flat of slabs."""
    g = room.poly.convex_hull; z = room.z; H = room.h; sp = spring or H*.62; h = (H-sp)/steps; R = min(1.5, reach(ring_of(g))*.55); P = g; v = T('teal')
    for k in range(steps):
        a = P if k == 0 else g.buffer(-R*k/steps, join_style='mitre'); b = g.buffer(-R*(k+1)/steps, join_style='mitre'); y = z+sp+h*k; flat(m, mat, a-b, y, False, None, None); r = ring_of(b); run = 0
        for i in range(len(r)):
            p, s = r[i], r[(i+1) % len(r)]; L = math.dist(p, s); m.quad(mat, [*s, y], [*p, y], [*p, y+h], [*s, y+h], [((run+L)/4, y/4), (run/4, y/4), (run/4, (y+h)/4), ((run+L)/4, (y+h)/4)], [.75, .75, .95, .95])
            if k == 1: o = np.array([-(s-p)[1], (s-p)[0]])/L*.02; m.quad('trim', [*(s+o), y+.03], [*(p+o), y+.03], [*(p+o), y+.23], [*(s+o), y+.23], [((run+L)/4, v[0]), (run/4, v[0]), (run/4, v[1]), ((run+L)/4, v[1])], .95)
            run += L
    flat(m, mat, b, z+H, False, None, None); room.info['low'] = sp; return sp


def dome(m, room, q, spring, rise, eye=.0, mat='dome'):
    """Ribbed night vault on a round room: one painted panel between each pair of ribs."""
    P = room.ring; n = len(P); c = P.mean(0); z = room.z+spring; k = 8; B = 8
    for i in range(n):
        a, b = P[i], P[(i+1) % n]; t = np.linspace(0, 1, B+1); r = np.cos(t*math.pi/2*(1-eye)); y = np.sin(t*math.pi/2*(1-eye))*rise; pr = (i//(n//k), n//k); u0, u1 = (i % pr[1])/pr[1], (i % pr[1]+1)/pr[1]
        A = np.column_stack((c+(a-c)*r[:, None], z+y)); C = np.column_stack((c+(b-c)*r[:, None], z+y))
        for x in range(B):
            nv = [np.array([*(c-p[:2])*(1/ (rise)), 0])*1. for p in (A[x], C[x], C[x+1], A[x+1])]; N = [np.array([v[0], v[1], -np.sin(tt*math.pi/2)*.9-.05]) for v, tt in zip(nv, (t[x], t[x], t[x+1], t[x+1]))]; N = [v/np.linalg.norm(v) for v in N]; w0, w1 = r[x], r[x+1]
            U = lambda u, w: .5+(u-.5)*1.0
            m.quad(mat, C[x], A[x], A[x+1], C[x+1], [(U(u1, w0), t[x]), (U(u0, w0), t[x]), (U(u0, w1), t[x+1]), (U(u1, w1), t[x+1])], [.75, .75, .95, .95], [N[1], N[0], N[3], N[2]])
        if i % (n//k) == 0: path(m, 'trim', A, .22, .12, T('voussoir'), np.linspace(.75, 1, B+1), normal=np.column_stack(((c-A[:, :2])/np.maximum(np.hypot(*(c-A[:, :2]).T), 1e-6)[:, None], np.full(B+1, -.6)))); room.info.setdefault('springs', []).append((a, (c-a)/np.hypot(*(c-a))))
    return z+rise


def voussoirs(m, f, L, s0, wd=.17, out=.035):
    """A raised ring of cut stones round the head of an arch, mitred, from its springing up."""
    Q = L[L[:, 1] > s0-.01]; Q = Q[np.argsort(Q[:, 0])]; T_ = np.gradient(Q, axis=0); N = np.column_stack((-T_[:, 1], T_[:, 0])); N /= np.hypot(*N.T)[:, None]; j = int(Q[:, 1].argmax()); d = np.diff(Q, axis=0); d /= np.hypot(*d.T)[:, None]
    if 0 < j < len(Q)-1: a, b = np.array([-d[j-1][1], d[j-1][0]]), np.array([-d[j][1], d[j][0]]); mid = a+b; N[j] = mid/max(mid @ a, .5)       # the point's mitre
    N[0] = [-1, 0]; N[-1] = [1, 0]; O = Q+N*wd; run = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]/4; v0, v1 = T('voussoir'); g = lambda P, k, o: f.at(P[k, 0], P[k, 1], o)
    for k in range(len(Q)-1):
        m.quad('trim', g(Q, k, out), g(O, k, out), g(O, k+1, out), g(Q, k+1, out), [(run[k], v0), (run[k], v1), (run[k+1], v1), (run[k+1], v0)][::1], .97); m.quad('trim', g(O, k, out), g(O, k, 0), g(O, k+1, 0), g(O, k+1, out), [(run[k], v1-.004), (run[k], v1), (run[k+1], v1), (run[k+1], v1-.004)], .8); m.quad('trim', g(Q, k+1, out), g(Q, k+1, 0), g(Q, k, 0), g(Q, k, out), [(run[k+1], v0), (run[k+1], v0+.004), (run[k], v0+.004), (run[k], v0)], .6)


def rib_arch(style, w, h, rise=.85, t=.34):
    """A stone arch across a low hall between two pilasters: origin at the floor, middle of its span along x."""
    m = Mesh(); s0 = h-rise; L = form.arch(w/2, 0., w-.30, h-.12, h-.12-s0); mat = 'block' if style == 'velothi' else 'dressed'; col = lambda s, y: np.full((len(s), 3), .92)
    for sg in (1, -1): f = Face([-sg*w/2, -sg*t/2, 0], [sg*w/2, -sg*t/2, 0], [-sg*w/2, -sg*t/2, h], [sg*w/2, -sg*t/2, h]); zone(m, f, s0, h, mat, [L], 0., None, col, corner=0); voussoirs(m, f, L, s0)
    Q = L[L[:, 1] > s0-.01]; Q = Q[np.argsort(Q[:, 0])]
    for a, b in zip(Q, Q[1:]): m.quad(mat, [a[0]-w/2, -t/2, a[1]], [b[0]-w/2, -t/2, b[1]], [b[0]-w/2, t/2, b[1]], [a[0]-w/2, t/2, a[1]], None, .6)
    return m


def domed(m, room, q):
    """A dome on eight piers joined by arches, over the widest part of a room whose corners stay low."""
    d = room.info['dome']; o, R, h, top = d['at'], d['R'], d['spring'], d['top']; z = room.z; mat = q['field']; ang = d['turn']+np.arange(8)*math.pi/4; V = o+R*np.column_stack((np.cos(ang), np.sin(ang))); eye = Polygon(V); blue = np.array(q.get('domewash', (.62, .74, .92)))
    low = z+h+.0; ce = room.poly-eye
    for c in pieces_of(ce): flat(m, 'lime', c, low, False, long_way(room.poly), lambda p: np.full((len(p), 3), .92), V[0])
    w = math.dist(V[0], V[1]); pier = .17; ow = w-2*pier; s0 = d['cap']; rise = h-.26-s0
    for k in range(8):
        a, b = V[k], V[(k+1) % 8]; u = (b-a)/w
        for sg, (p, r) in ((1, (a, b)), (-1, (b, a))):          # inner face, outer face
            n = np.array([-(r-p)[1], (r-p)[0]])/w; off = n*.17; g_ = (r-p)/w*(.0705 if sg < 0 else -.0705); P_, R_ = p-g_+off, r+g_+off; f = Face([*R_, z], [*P_, z], [*R_, z+h], [*P_, z+h]); L = form.arch(f.L/2, .0, ow, s0+rise, rise, 6); zone(m, f, s0, h, mat, [L], 0., None, lambda s, y: np.full((len(s), 3), .92), corner=0); voussoirs(m, f, L, s0)
        t = np.linspace(0, 1, 9); arc = form.arch(w/2, 0., ow, s0+rise, rise, 6); arc = arc[arc[:, 1] > s0-.01]; arc = arc[np.argsort(arc[:, 0])]
        for x, y in zip(arc, arc[1:]):                          # the arch's underside
            p, r = a+u*x[0], a+u*y[0]; n = np.array([-u[1], u[0]])*.17; m.quad(mat, [*(p-n), z+x[1]], [*(r-n), z+y[1]], [*(r+n), z+y[1]], [*(p+n), z+x[1]], None, .55)
        n = np.array([-u[1], u[0]]); drum = low+.75; A, B = a, b; v = T('bluetile'); g = T('gilt')
        for y0, y1, st_ in ((low-.02, low+.12, 'mould'), (low+.12, low+.55, 'bluetile'), (low+.55, low+.75, 'gilt')):
            v = T(st_); L0 = k*w/4; m.quad('trim', [*B, y0], [*A, y0], [*A, y1], [*B, y1], [(L0+w/4, v[0]), (L0, v[0]), (L0, v[1]), (L0+w/4, v[1])], .92)
    B = 8; H = z+top-drum; c = o                                # the vault: a painted night sky between eight ribs, two panels each
    ring = []
    for k in range(8): ring += [V[k], (V[k]+V[(k+1) % 8])/2+((V[k]+V[(k+1) % 8])/2-c)*.055]
    t = np.linspace(0, 1, B+1); r = np.cos(t*math.pi/2)**.92; y = np.sin(t*math.pi/2)*H; r[-1] = 0.
    for i in range(16):
        a, b = ring[i], ring[(i+1) % 16]; e = np.interp(t, [0, .2], [0, 1]) if True else 1
        pa = np.array([V[i//2] if i % 2 == 0 else (V[i//2]+V[(i//2+1) % 8])/2]); pb = np.array([V[(i//2+1) % 8] if i % 2 else (V[i//2]+V[(i//2+1) % 8])/2]); aa = pa+(a-pa)*e[:, None]; bb = pb+(b-pb)*e[:, None]
        A = np.column_stack((c+(aa-c)*r[:, None], drum+y)); C = np.column_stack((c+(bb-c)*r[:, None], drum+y)); u0, u1 = (i % 2)/2, (i % 2+1)/2
        N = lambda p, tt: (lambda v: v/np.linalg.norm(v))(np.array([*(c-p[:2])/max(np.hypot(*(c-p[:2])), 1e-6)*math.cos(tt*math.pi/2), -math.sin(tt*math.pi/2)-.05]))
        for x in range(B):
            P4 = [C[x], A[x], A[x+1], C[x+1]]; m.quad('dome', *P4, [(u1, t[x]), (u0, t[x]), (u0, t[x+1]), (u1, t[x+1])], [.8, .8, 1., 1.], [N(p, tt) for p, tt in zip(P4, (t[x], t[x], t[x+1], t[x+1]))])
        if i % 2 == 0: path(m, 'trim', A[:-1], .16, .09, T('gilt'), .95, normal=np.column_stack(((c-A[:-1, :2])/np.hypot(*(c-A[:-1, :2]).T)[:, None], np.full(B, -.7))))
    m.lathe('bronze', [*c, z+top], [(.0, -.30), (.10, -.26), (.22, -.10), (.30, .0)], 10)
    return h


def ceiling(room, look=None):
    """Chooses what this storey can carry: vault, open roof, corbels or beams."""
    q = dict(STYLE[room.style]); q.update(look or {}); m = Mesh(); g = room.poly; well = room.info.get('well'); g2 = g-well if well is not None else g; z = room.z+room.h; top = None; kind = q['ceil']
    if room.roof in ('gable', 'hip', 'thatch', 'barrel') and not getattr(room, 'sealed', False):
        if roofed(m, room, q, room.roof): return m, room.h
    if room.info.get('dome'): return m, domed(m, room, q)
    if kind == 'vault': top = vault(m, room, q)
    if kind == 'corbel' and well is None: top = corbelled(m, room, q, spring=q.get('spring'))
    if top is None:
        if kind == 'painted': beams(m, room, g2, z, dict(q, painted='wine'), 1.1, (.24, .22), None, 'boards')
        else: beams(m, room, g2, z, q, .85 if room.style != 'reed' else .6, (.16, .18) if room.style != 'reed' else (.10, .10), None, 'boards' if room.style != 'reed' else 'reeds')
        top = room.h
    if well is not None:          # the cut edge of the floor above
        for p in pieces_of(well):
            r = ring_of(p)
            for a, b in zip(r, np.roll(r, -1, 0)):
                if q.get('lip'):          # seen from the room below, the edge is lined as its walls are and has a moulding at head and foot
                    L = math.dist(a, b); k = TILE.get(q['field'], 1.); m.quad(q['field'], [*b, z], [*a, z], [*a, z+.3], [*b, z+.3], [(0, 0), (L/k, 0), (L/k, .3/k), (0, .3/k)], .8*np.array(q.get('tint', (1., 1., 1.))))
                    if L > .2: n_ = np.array([-(b-a)[1], (b-a)[0]])/L; [path(m, 'trim', [[*(b+n_*.02), z+h_], [*(a+n_*.02), z+h_]], w_, .05, T('mould'), .95, normal=np.array([*n_, 0.])) for h_, w_ in ((.04, .11), (.27, .07))]
                    continue
                L = math.dist(a, b); v = T('plain'); m.quad('trim' if q['rib'] != 'beam' else 'beam', [*b, z], [*a, z], [*a, z+.3], [*b, z+.3], [(0, v[0]), (L/4, v[0]), (L/4, v[1]), (0, v[1])] if q['rib'] != 'beam' else [(0, 0), (L/2, 0), (L/2, .15), (0, .15)], .8)
                if L > .05 and room.poly.exterior.distance(Point((a+b)/2)) < .12: n_ = np.array([-(b-a)[1], (b-a)[0]])/L*.13; m.quad('trim' if q['rib'] != 'beam' else 'beam', [*b, z+.299], [*a, z+.299], [*(a+n_), z+.299], [*(b+n_), z+.299], [(0, v[0]), (L/4, v[0]), (L/4, v[1]), (0, v[1])] if q['rib'] != 'beam' else [(0, 0), (L/2, 0), (L/2, .065), (0, .065)], .6)      # under the foot of the wall above
        up = room.info.get('above')          # where the wall above stands in from this one, its foot and the plinth's are closed from below
        if up is not None:
            for p in pieces_of(well.difference(up.buffer(-.10, join_style='mitre')).buffer(-.004).buffer(.004, join_style='mitre')):
                if p.area > .003:
                    rr = [ring_of(Polygon(x))[::-1] for x in (p.exterior, *p.interiors)]; m.poly('trim' if q['rib'] != 'beam' else 'beam', np.column_stack((rr[0], np.full(len(rr[0]), z+.299))), None, .6, [np.column_stack((x, np.full(len(x), z+.299))) for x in rr[1:]])
    return m, top


# ---------------------------------------------------------------------------------------------- stairs
BLIND = ((.17, .34, .32), (.46, .15, .10))
def press(m, f, o, col):
    """A cupboard door in a stair's side: five painted boards with open joints, two iron straps on their nails, a ring to pull it by."""
    from shapely.geometry import box; g = Polygon(o); x0, y0, x1, y1 = g.bounds; n = max(3, round((x1-x0)/.13)); w = (x1-x0)/n; col = np.array(col)
    m.poly('beam', f.at(o[:, 0], o[:, 1], .004), o/2, .16)
    for i in range(n):
        b = g & box(x0+i*w+.005, y0+.008, x0+(i+1)*w-.005, y1)
        if b.is_empty or b.geom_type != 'Polygon': continue
        p = np.array(b.exterior.coords)[:-1]; p = p if b.exterior.is_ccw else p[::-1]; k = (.86, 1.06, .94, 1.12, .9)[i % 5]; d = .022+.004*(i*2 % 3); m.poly('deck', f.at(p[:, 0], p[:, 1], d), p/2+[.23*i, .37*i], np.interp(p[:, 1], [y0, y0+.35], [.72, 1.])[:, None]*(col*3.2+.16)*k)
        for q, r in zip(p, np.roll(p, -1, 0)): m.quad('deck', f.at(*q, d), f.at(*r, d), f.at(*r, 0), f.at(*q, 0), None, col*k)
    for y in (y0+.17*(y1-y0), y0+.62*(y1-y0)):
        c = g & box(x0-1, y, x1+1, y+.05); a, _, b, _ = c.bounds; b = a+(b-a)*.84; Q = [f.at(a+.006, y, .034), f.at(b, y+.012, .034), f.at(b, y+.038, .034), f.at(a+.006, y+.05, .034)]; m.quad('bronze', *Q, None, .55)
        for q, r in zip(Q, Q[1:]+Q[:1]): out = f.at(0, 0, 0)-f.at(0, 0, .014); m.quad('bronze', r, q, q+out, r+out, None, .4)
    c = [x1-.10, y0+.44*(y1-y0)]; A = np.linspace(0, 2*np.pi, 9)
    for p, q in zip(A, A[1:]): m.quad('bronze', *[f.at(c[0]+r*math.cos(t), c[1]+r*math.sin(t), h) for r, t, h in ((.024, p, .034), (.036, p, .034), (.036, q, .034), (.024, q, .034))], None, .7)


def flank(m, P, u, w, ln, z, zs, slope, q, side):
    """The closed side of a stair, else one blank wall: a row of blind arches that climb with the steps, set back in shade, over a plain foot."""
    h = lambda s: zs-z+s*slope; s0 = max(.25, (1.2-(zs-z))/slope); n = int((ln-.12-s0)/.86)
    if n < 1: return
    flip = np.dot((u[1], -u[0]), w) < 0; A, B = (P, P+u*ln) if not flip else (P+u*ln, P); H = h(ln); f = Face([*A, z], [*B, z], [*A, z+H], [*B, z+H]); at = lambda s: s if not flip else ln-s; wood = q['rib'] in ('beam', 'reeds'); k = TILE[side]
    for i in range(n):
        c = ln-.12-.86*(i+.5); t = h(c-.31)-.16-.30; t = min(t, 1.9)
        if t < .80: continue
        o = outline('rect' if wood else q['arch'] if q['arch'] in ('round', 'pointed') else 'rect', at(c), .30, .62, t, 4); press(m, f, o, BLIND[i % 2])          # the cupboard under the stair
        band(m, f, o, .085, .035, 'beam' if wood else 'trim', (0., .05) if wood else T('voussoir'), False)
    L = [f.at(x, y, d) for x, y, d in ((0, .0, .03), (ln, .0, .03), (ln, .2, .03), (0, .2, .03))]; mat = 'beam' if wood else 'trim'; v = (0., .1) if wood else T('mould'); m.quad(mat, *L, [(0, v[0]), (ln/4, v[0]), (ln/4, v[1]), (0, v[1])], .85); m.quad(mat, L[3], L[2], f.at(ln, .2, 0), f.at(0, .2, 0), [(0, v[1]-.01), (ln/4, v[1]-.01), (ln/4, v[1]), (0, v[1])], .95)


def stair(room, st, look=None):
    """Treads, risers, the closed side, and a parapet or rail."""
    q = dict(STYLE[room.style]); q.update(look or {}); m = Mesh(); stone = q['rib'] not in ('beam', 'reeds'); top = dict(velothi='block', tsonac='basalt').get(room.style, 'dressed') if stone else 'deck'; tone = np.array(q['foot'][1]) if stone and room.style == 'imperial' else np.ones(3); solids = []; v0, v1 = T('nosing'); z0 = st.z0
    for ring, z, (p, r) in st.treads:
        rise = st.flights[0][5]; L = math.dist(p, r); c = (np.mean(ring, 0)-(np.asarray(p)+r)/2)
        a, b = np.asarray(p), np.asarray(r)
        if (b-a)[0]*c[1]-(b-a)[1]*c[0] < 0: a, b = b, a
        wide = [x for x in ring if min(np.hypot(*(x-a)), np.hypot(*(x-b))) > .02]
        if len(ring) == 4 and len(wide) == 2 and abs(np.hypot(*(wide[0]-wide[1]))-L) < .03: form.tread(m, top, a, b, np.mean(wide, 0)-(a+b)/2, z, .95*tone, .012 if stone else .006)
        else: m.poly(top, np.column_stack((ring, np.full(len(ring), z))), None if top != 'deck' else ring/2, .95*tone)
        if stone: m.quad('trim', [*a, z-rise], [*b, z-rise], [*b, z], [*a, z], [(z % 1, v0), (z % 1+L/4, v0), (z % 1+L/4, v1), (z % 1, v1)], tone)
        else: m.quad('beam', [*a, z-rise], [*b, z-rise], [*b, z], [*a, z], [(z % 1, 0), (z % 1+L/2, 0), (z % 1+L/2, .1), (z % 1, .1)], .7)
    side = 'lime' if room.style == 'dres' else q['foot'][0]; stilt = not st.solid; posts_ = []; head = max(f[2]+f[4]*f[5] for f in st.flights)
    if stilt and not stone: side = 'boards'          # a timber flight that stands clear of the floor carries no masonry on its string
    if stilt:          # the steps a turn is made of have an underside and an edge of their own
        run_ = [Polygon([a, b, r, p]).buffer(.02) for a, b, _, _, _, _, p, r, _ in st.flights]
        for ring, z, _ in st.treads:
            g = Polygon(ring)
            if g.area < .02 or any(x.contains(g) for x in run_) or z-.34 < z0: continue
            R_ = ring_of(g); lo = max([f[2] for f in st.flights if f[2] <= z+.01] or [z])-.34; m.poly(side if stone else 'boards', np.column_stack((R_[::-1], np.full(len(R_), lo))), None, .6)
            for a, b in zip(R_, np.roll(R_, -1, 0)): m.quad(side if stone else 'boards', [*a, lo], [*b, lo], [*b, z-.02], [*a, z-.02], None, .74)
    for x, (a, b, zs, g, n, rise, p, r, u) in enumerate(st.flights):
        w = (a-p)/np.hypot(*(a-p)); o = np.append(w*.004, 0); prof = []
        for k in range(n): prof += [(k*g, zs+(k+1)*rise), ((k+1)*g, zs+(k+1)*rise)]
        base = z0; ln = n*g; low = [(ln, base), (0, base)]
        if stilt: low = [(ln, max(base, zs+n*rise-.34)), (min(ln, max(0, (base-zs+.34)/rise*g)), base), (0, base)] if zs-.34 < base else [(ln, zs+n*rise-.34), (0, zs-.34)]
        pts = np.array([(0, zs)]+prof+low if zs > base+.01 else prof[:0]+[(0, zs)]+prof+low[:-1]); P = np.column_stack((a+u*pts[:, :1], pts[:, 1])); Q = P+o; U = np.stack([pts[:, 0], pts[:, 1]], 1)/TILE[side]; cw = u[0]*w[1]-u[1]*w[0]
        m.poly(side, Q if cw < 0 else Q[::-1], U if cw < 0 else U[::-1], np.array([.8]*len(Q)))
        if not stilt and zs-base < .02: flank(m, a+w*.004, u, w, ln, base, zs, rise/g, q, side)
        if not stilt:          # the tall back end, seen where the stair does not end at a wall
            b_ = b+w*.006; q4 = [[*b_, base], [*r, base], [*r, zs+n*rise], [*b_, zs+n*rise]]; m.quad(side, *(q4 if cw < 0 else q4[::-1]), None, .7); c_ = (u+w)*.7071; path(m, 'trim' if stone else 'beam', [[*(b+c_*.004), base], [*(b+c_*.004), zs+n*rise]], .11, .035, T('plain') if stone else None, .95, normal=np.array([*c_, 0.]))          # its bare corner is trimmed
            e_ = np.append(u*.004, 0)
            for y_, h_, d_, s_ in ((base+.17, .34, .045, 'plain'), (base+.40, .12, .060, 'mould'), (zs+n*rise-.10, .14, .060, 'mould')):          # and it stands on a plinth, under a cap
                if zs+n*rise-base > 1.0: path(m, 'trim' if stone else 'beam', [np.array([*b, y_])+e_, np.array([*r, y_])+e_], h_, d_, T(s_) if stone else None, .95, normal=np.array([*u, 0.]))
        if stilt:
            A, B = (a, zs-.34), (b, zs+n*rise-.34); s0 = 0 if zs-.34 >= base else (base-zs+.34)/rise*g
            if s0 < ln: c, d = p+u*s0, a+u*s0; zz = zs-.34+s0/g*rise; k = TILE['boards']; q4 = [[*c, zz], [*d, zz], [*b, B[1]], [*r, B[1]]]; m.quad(side if stone else 'boards', *(q4 if cw > 0 else q4[::-1]), None, .6)
            if s0 < ln-.3: path(m, 'trim' if stone else 'beam', [[*(d+w*.004), zz+.07], [*(b+w*.004), B[1]+.07]], .16, .035, T('mould') if stone else None, .92, normal=np.array([*w, 0.]))          # the string that carries the flight
            if q.get('under') and s0 < ln-.3:          # seen from the floor beneath, the flight's underside is framed: a moulding along each edge and a rib every step or three
                N_ = np.array([*(u*rise), -g])/math.hypot(rise, g); K = lambda q_, s_: np.array([*(q_+u*s_), zs-.34+s_/g*rise])+N_*.004; mt = 'trim' if stone else 'beam'
                for o_ in (p+w*.07, a-w*.05): path(m, mt, [K(o_, s0), K(o_, ln)], .13, .05, T('mould') if stone else None, .80, normal=N_)
                k_ = max(1, round((ln-s0)/.78))
                for i in range(k_+1): s_ = s0+.07+(ln-s0-.14)*i/k_; path(m, mt, [K(p, s_), K(a, s_)], .13, .07, T('plain') if stone else None, .86, normal=N_)
        # parapet or rail on the open side
        t = q.get('parapet', .12)
        if x == 0 and st.open: a, p, zs, ln, n = a+u*g*st.open, p+u*g*st.open, zs+rise*st.open, ln-g*st.open, n-st.open
        if stone:
            H = .82; lo = np.array([[*(a+w*-t), zs], [*a, zs]]); k0, k1 = (0., ln)
            for s, (off, sg) in enumerate(((0., 1), (-t, -1))):
                A, B = a+w*off, b+w*off; q4 = [[*A, zs-.0], [*B, zs+n*rise], [*B, zs+n*rise+H], [*A, zs+H]]; L = math.hypot(ln, n*rise); v = T('fret'); f4 = [[*A, zs+H-.42], [*B, zs+n*rise+H-.42], [*B, zs+n*rise+H-.12], [*A, zs+H-.12]]; oo = np.append(w*sg*.012, 0)
                m.quad(side, *(q4 if (cw < 0) == (sg > 0) else q4[::-1]), None, .92); f4 = [np.array(y)+oo for y in f4]; uv = [(0, v[0]), (L/4, v[0]), (L/4, v[1]), (0, v[1])]; m.quad('trim', *(f4 if (cw < 0) == (sg > 0) else f4[::-1]), uv if (cw < 0) == (sg > 0) else uv[::-1], .95)
            path(m, 'trim', [[*(a-w*t/2), zs+H-.02], [*(b-w*t/2), zs+n*rise+H-.02]], t+.08, .10, T('plain'), 1., normal=(0, 0, 1.))
            for y, zz in ((a, zs), (b, zs+n*rise))[:1 if x == len(st.flights)-1 else 2]:          # end posts; the one at the head belongs to the guard round the well
                if any(math.dist(y, k_[0]) < .35 and abs(zz-k_[1]) < .5 for k_ in posts_) or ((x or y is b) and zz+H+.165 > head-.05): continue          # one post to a turn, and none that would come up through the floor above beside its guard
                posts_.append((y, zz)); room.info.setdefault('newels', []).append((*(y-w*t/2), zz)); newel(m, room.style, [*(y-w*t/2), zz-.02], H+.165, math.atan2(u[1], u[0]))
        else: rail(m, [*(a-w*.05), zs], [*(b-w*.05), zs+n*rise], q)
        solids.append((a, b, p, r, zs, zs+n*rise))
    return m, solids


def newel(m, style, at, h, yaw):
    """A stone post at the end of a parapet: foot, shaft with a sunk panel, collar and a wider cap with a low point. Smooth stone: a coursed sheet would lay its joints across so small a post."""
    mat = 'basalt' if style == 'tsonac' else 'lime'; at = np.asarray(at, float); q = dict(at=at, yaw=yaw); form.cbox(m, 'trim', -.15, .15, -.15, .15, 0, .12, .88, 'b', **q); form.cbox(m, mat, -.125, .125, -.125, .125, .12, h-.20, .92, 'bt', **q)
    form.cbox(m, 'trim', -.145, .145, -.145, .145, h-.23, h-.18, .85, '', **q); form.cbox(m, mat, -.115, .115, -.115, .115, h-.18, h-.10, .80, 'bt', **q); form.cbox(m, 'trim', -.165, .165, -.165, .165, h-.10, h-.02, 1., '', **q)
    c, s = math.cos(yaw), math.sin(yaw); P = [at+[x*c-y*s, x*s+y*c, h-.021] for x, y in ((-.14, -.14), (.14, -.14), (.14, .14), (-.14, .14))]; v = T('plain'); top = at+[0, 0, h+.035]
    for a, b in zip(P, P[1:]+P[:1]): m.poly('trim', [a, b, top], [(0, v[0]), (.07, v[0]), (.035, v[1])])


def rail(m, a, b, q, h=.9, step=.9):
    """Timber rail between two points: posts, top rail, thin balusters."""
    a, b = np.asarray(a, float), np.asarray(b, float); L = np.hypot(*(b-a)[:2]); n = max(1, round(L/1.6)); u = np.append((b-a)[:2]/L, 0); yaw = math.atan2(u[1], u[0]); H = np.array([0, 0, h])
    for t in np.linspace(0, 1, n+1): m.box('beam', a+(b-a)*t, (.11, .11, h+.12), yaw, .9, skip='b', uv=[(0, 0), (.55, 0), (.55, .06), (0, .06)])
    for y, w, d in ((h, .10, .07), (.14, .06, .05)): m.beam('beam', a+[0, 0, y], b+[0, 0, y], w, d, .95)
    k = max(2, round(L/.17))
    for t in np.linspace(0, 1, k+1)[1:-1]: p = a+(b-a)*t; m.beam('beam', p+[0, 0, .14], p+[0, 0, h-.03], .035, .035, .85, up=(1, 0, 0))


def guard(room, q):
    """Parapet round the wells in this floor, open where the flight arrives."""
    m = Mesh(); q = dict(STYLE[room.style], **(q or {})); stone = q['rib'] not in ('beam', 'reeds'); mat = 'lime' if room.style == 'dres' else q['foot'][0]; runs = []
    for st in room.info.get('below', []):
        for p in pieces_of(st.well):
            r = ring_of(p.simplify(.02)); a, b, zs, g, n, rise, pp, rr, u = st.flights[-1]
            for x, y in zip(r, np.roll(r, -1, 0)):
                mid = (x+y)/2; L = math.dist(x, y)
                if L < .25 or room.poly.exterior.distance(Point(mid)) < .2: continue
                if abs((mid-(b+rr)/2) @ u) < .1 and abs((y-x) @ u)/L < .3: continue       # where the last step meets the floor
                runs.append((x, y))
    for v in room.info.get('void', []): r = ring_of(v); runs += [(x, y) for x, y in zip(r, np.roll(r, -1, 0))]
    under = [Polygon(t[0]).buffer(.03) for st in room.stairs for t in st.treads if t[1]-.35 < room.z+1.1]          # a flight over the well: no parapet up through its steps
    full_ = runs
    if under: under = sh.union_all(under); runs = [(np.array(g.coords[0]), np.array(g.coords[-1])) for x, y in runs for g in sh.get_parts(LineString([x, y]).difference(under)) if g.length > .3]
    for x, y in full_:          # beside the lowest steps of the flight above, where no parapet can stand, the wall is carried up to the flight: no hole is left at the floor's edge
        for st in room.stairs:
            for a, b, zs, g, n, rise, p, r, u in st.flights[:1]:
                w = (a-p)/np.hypot(*(a-p)); d0, d1 = sorted(((x-a) @ u, (y-a) @ u)); d0, d1 = max(d0, 0.), min(d1, (1.2/rise)*g, n*g)
                if st.solid or d1-d0 < .15 or max(abs((x-a) @ w), abs((y-a) @ w)) > .12: continue
                hh = lambda s: max(room.z+.02, zs-.34+s/g*rise); k = TILE[mat]
                for off, sg in ((.002, 1), (-.10, -1)):
                    A, B = a+u*d0+w*off, a+u*d1+w*off; Q = [[*A, room.z], [*B, room.z], [*B, hh(d1)+.03], [*A, hh(d0)+.03]]; flip = ((u[0]*w[1]-u[1]*w[0]) < 0) == (sg > 0); m.quad(mat, *(Q if flip else Q[::-1]), None, .86)
                B = a+u*d1; m.quad(mat, [*(B+w*.002), room.z], [*(B-w*.1), room.z], [*(B-w*.1), hh(d1)+.03], [*(B+w*.002), hh(d1)+.03], None, .8)
    ends = []
    for x, y in runs:
        L = math.dist(x, y); u = (y-x)/L; o = np.array([u[1], -u[0]]); z = room.z
        if stone:
            t = .13; H = .86; A, B = x+o*t, y+o*t; k = TILE[mat]
            for p, s, sg in ((x, y, 1), (B, A, 1)): m.quad(mat, [*p, z-.0], [*s, z], [*s, z+H], [*p, z+H], None, [.75, .75, .95, .95])
            for p, s in ((x-o*.012, y-o*.012), (B+o*.012, A+o*.012)): v = T('fret'); m.quad('trim', [*p, z+.40], [*s, z+.40], [*s, z+.70], [*p, z+.70], [(0, v[0]), (L/4, v[0]), (L/4, v[1]), (0, v[1])], .95)
            path(m, 'trim', [[*(x+o*t/2), z+H-.02], [*(y+o*t/2), z+H-.02]], t+.08, .10, T('plain'), 1., normal=(0, 0, 1.))
            for p in (x, y):
                if any(math.dist(p, k_) < .3 for k_ in ends): continue
                ends.append(p)
                O = []          # where two parapets meet, the post stands where their middles cross
                for x_, y_ in runs:
                    if min(math.dist(p, x_), math.dist(p, y_)) < .06: u_ = (y_-x_)/math.dist(x_, y_); O += [k_ for k_ in [np.array([u_[1], -u_[0]])] if all(k_ @ e_ < .5 for e_ in O)]
                w_ = sum(O)*t/2
                if any(math.dist(p+w_, k_[:2]) < .38 and abs(k_[2]-z) < .5 for k_ in room.info.get('newels', [])): continue          # the stair's own post stands there
                newel(m, room.style, [*(p+w_), z], H+.16, math.atan2(u[1], u[0]))
        else: rail(m, [*(x+o*.07), z], [*(y+o*.07), z], q)
    room.info['guards'] = runs; return m
