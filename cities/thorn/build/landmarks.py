"""The civic buildings that make Thorn's skyline. Each is a Mesh in city metres plus hung pieces."""
import math
import numpy as np
import shapely as sh
from shapely.geometry import shape, Polygon, Point
import skins
from skins import OPEN, TRIM, RELIEF, LEAF, cell
from lite.mesh import Mesh, Face, inset, TILE, planar
from lite.parts import outline, opening, band, panel, ringstrip, fin, roof, reach, planes
import plan, shell, walls
from walls import pylon, crest
from plan import tidy
from ground import district, G

CREAM = np.array([1, .96, .88])


def grand(m, poly, z0, z1, lean=.09, foot=None, bay=4.6, arch=(2.4, .72), door=None, skip=(), bands=('wine', 'blue'), parapet=1.0, back='win_amber', fins=True, tint=CREAM, deck='flags', hang=None):
    """A great terrace: leaning wall, rhythm of pointed recesses between fins, painted parapet, open deck."""
    P = np.asarray(poly, float); n = len(P); top = z1+parapet; foot = z0-.5 if foot is None else foot; H = top-foot; T = inset(P, lean*H)
    tc = lambda Q: np.interp(Q[:, 2], [foot, foot+.8, foot+3, top-1, top], [.55, .68, .95, 1, .9])[:, None]*tint
    for i in range(n):
        j = (i+1) % n; F = Face([*P[i], foot], [*P[j], foot], [*T[i], top], [*T[j], top]); holes = []; L = F.L; base = z0-foot
        if i not in skip and L > 3.4:
            c = max(1, int((L-1.6)/bay)); h = (z1-z0)*arch[1]; mids = [L/2+(k-(c-1)/2)*(L-1.2)/c for k in range(c)]
            for k, s in enumerate(mids):
                w = arch[0]; isdoor = door and door[0] == i and abs(door[1]*L-s) == min(abs(door[1]*L-x) for x in mids)
                if isdoor: s, w, hh = door[1]*L, 2.2*1.15, max(h, 3.3)
                else: hh = h
                o = outline('pointed', s, base+(0 if isdoor else .55), w, hh, 4); holes.append(o)
                opening(m, F, o, .55, 'plaster', rect=lambda uv, q=('dark' if isdoor else back): cell(OPEN[q], uv)); band(m, F, o, .24, .1, 'ashlar', (0, .08), skipbase=isdoor)
                if isdoor and hang is not None: hang.append(dict(piece='DoorGreat', at=F.at(s, base, -.45), yaw=F.yaw(), door=door[2], scale=[2.2, 1, 3.]))
            if fins:
                for s in [(a+b)/2 for a, b in zip(mids, mids[1:])]: fin(m, F, s, .95, .8, 0, H-1.6, .12, col=np.array([.62, .62, 1, 1]))
        panel(m, F, 'plaster', holes, tint=tc)
    ringstrip(m, T, top-.42, top-.02, .1, 'trim', TRIM[bands[0]][:2]); ringstrip(m, T, top-.92, top-.55, .05, 'trim', TRIM[bands[1]][:2])
    I = inset(T, .4)
    for i in range(n):
        j = (i+1) % n; m.quad('trim', [*T[i], top], [*T[j], top], [*I[j], top], [*I[i], top], shell.strip_uv(T, i, 'cope')); m.quad('plaster', [*I[j], z1], [*I[i], z1], [*I[i], top], [*I[j], top], None, .8)
        q = inset(T, .3)[i]; yaw = math.atan2(*(T[j]-T[i])[::-1]); m.box('plaster', [*q, top-.4], (.9, .9, 1.0), yaw, .97, .88, 'b'); m.box('trim', [*q, top+.6], (.92, .92, .2), yaw, 1., .9, 'b', [(0, .02), (.2, .02), (.2, .11), (0, .11)])
    m.poly(deck, np.column_stack((I, np.full(n, z1))), None, .95)
    return T, top


def palace(l):
    m = Mesh(); hang = []; tiers = district()['composition']['palace']['tiers']; P = [tidy(shape(t['footprint']), .6) for t in tiers]; ring = lambda p: np.array(sh.orient_polygons(p).exterior.coords)[:-1]
    d = l['doors'][0]; base = np.array(l['poly']); e = l['edges'][d['edge']]
    # The door sits under the south pylon, on the apron.
    P0 = ring(tidy(Polygon(base), .6)); k = max(range(len(P0)), key=lambda i: np.hypot(*(P0[(i+1) % len(P0)]-P0[i]))*(P0[i][1] < -51 and P0[(i+1) % len(P0)][1] < -51)); a, b = P0[k], P0[(k+1) % len(P0)]
    grand(m, P0, 19.2, 23.2, foot=l['base']-1., door=(k, (e_at(e, d['t'])[0]-a[0])/(b[0]-a[0]), d['id']), hang=hang, bay=4.4, arch=(2.2, .74))
    grand(m, ring(P[1]), 23.2, 27.4, bay=4.2, arch=(2.0, .72)); grand(m, ring(P[2]), 27.4, 31.0, bay=3.8, arch=(1.6, .7), bands=('wine', 'glyphs'))
    south = pylon(11.2, 7.0, 18.2, .60, .6, arch=(3.4, 7.0), wings=True, cap=1.2); up = pylon(9.6, 6.4, 15.6, .60, .6, arch=(3.4, 7.6), through=True, wings=True, cap=1.2)
    m.add(south, (-68.6, -47.4, 23.0)); m.add(up, (-61.0, -41.8, 30.8))
    # Garden pavilion with a swept wine roof on the second terrace, pots along the parapets.
    for x, y, z in ((-59.8, -50.0, 23.2), (-47.5, -32.0, 23.2), (-72.2, -43.6, 27.4)): hang.append(dict(piece='Pavilion', at=np.array([x, y, z]), yaw=0.))
    rng = plan.rnd('palace', 'green')
    for t, z in ((P[0], 23.2), (P[1], 27.4), (P[2], 31.0)):
        up_ = P[P.index(t)+1] if t is not P[2] else sh.box(-66.5, -45.5, -55.8, -38)
        walk = t.buffer(-1.3).difference(up_.buffer(.9)).difference(sh.box(-74.6, -51.3, -62.6, -43.5)).difference(sh.unary_union([Point(x, y).buffer(2.6) for x, y in ((-59.8, -50.), (-47.5, -32.), (-72.2, -43.6))]))
        x0, y0, x1, y1 = walk.bounds; got = []
        for _ in range(400):
            q = np.array([rng.uniform(x0, x1), rng.uniform(y0, y1)])
            if walk.contains(Point(q)) and all(np.hypot(*(q-g)) > 2.7 for g in got): got.append(q); hang.append(dict(piece=['TreeSmall', 'Cypress', 'Shrub', 'PotPalm', 'Cypress', 'BloomBush'][int(rng.integers(6))], at=np.array([*q, z]), yaw=float(rng.uniform(0, 6)), scale=float(rng.uniform(.8, 1.15))))
            if len(got) > 13: break
    return m, hang


def e_at(e, t): return np.array(e['a'])+(np.array(e['b'])-np.array(e['a']))*t


def crown(R, H, cap='glaze', rise=.95, seg=16, tiers=3, spire=1.):
    """Velothi shrine tower: tapering drum in stages, niches, ribbed cap, gold spire. Base at z=0."""
    m = Mesh(); r1 = R*.64; prof = lambda t: R+(r1-R)*t**.8; zs = np.linspace(0, H, 5); shade_ = [.62, .92, 1, 1, .9]
    m.lathe('plaster', (0, 0, 0), [(prof(z/H), z) for z in zs], seg, np.array(shade_)*.98)
    for q, st in [(.30, 'wine'), (.62, 'blue'), (.97, 'wine')]:
        z = H*q; r = prof(q); a, b = TRIM[st][:2]; A = np.linspace(0, math.tau, seg+1); u = A*r/4; h = .42
        for r0, z0, r2, z2, v0, v1, c in ((r-.02, z, r+.16, z, a, a+.02, .5), (r+.16, z, r+.14, z+h, a, b, 1.), (r+.14, z+h, r-.04, z+h, b-.02, b, 1.)):
            X = lambda rr, zz: np.stack([rr*np.cos(A), rr*np.sin(A), np.full(seg+1, zz)], -1); m.grid('trim', np.stack([X(r0, z0), X(r2, z2)]), np.stack([np.stack([u, np.full(seg+1, v0)], -1), np.stack([u, np.full(seg+1, v1)], -1)]), c)
    # Niches on alternate faces, two storeys.
    for t, n, w, h in ((.40, 8, .62, 1.5), (.74, 8, .5, 1.1)):
        r = prof(t)+.03; r2 = prof(t+h/H)+.03
        for i in range(n):
            a = (i+.5)*math.tau/n; o = np.array([(-w/2, 0), (w/2, 0), (w/2, h*.5), (0, h), (-w/2, h*.5)]); Q = []
            for x, y in o: rr = r+(r2-r)*y/h; Q.append((rr*math.cos(a)-x*math.sin(a), rr*math.sin(a)+x*math.cos(a), H*t+y))
            m.poly('openings', Q, cell(OPEN['win_lattice'], (o-[-w/2, 0])/[w, h]))
    # Cap: bulbous, ribs in the sheet, gold collar and spire.
    c = [(r1*1.06, 0), (r1*1.12, r1*.30), (r1*1.0, r1*.72), (r1*.70, r1*1.10*rise), (r1*.30, r1*1.36*rise), (r1*.10, r1*1.5*rise)]
    m.lathe(cap, (0, 0, H+.38), c, seg, .98, vscale=c[-1][1]/1. if cap == 'gilt' else None); z = H+.38+c[-1][1]
    m.lathe('gilt', (0, 0, H+.18), [(r1*1.0, 0), (r1*1.16, .06), (r1*1.16, .24), (r1*1.02, .3)], seg)
    s = r1*spire; m.lathe('gilt', (0, 0, z-.05), [(s*.13, 0), (s*.2, s*.16), (s*.08, s*.34), (s*.13, s*.5), (s*.05, s*.66), (.02, s*1.75)], 6)
    m.solid((0, 0, H/2), (R*1.5, R*1.5, H)); return m


def dome(R, H, seg=20):
    """The one gold dome on its arcaded drum."""
    m = Mesh(); A = np.linspace(0, math.tau, seg+1); m.lathe('plaster', (0, 0, 0), [(R*1.04, 0), (R*1.0, .8), (R*.97, H)], seg, np.array([.65, .9, 1.]))
    for z, st, o in ((.0, 'blue', .12), (H-.45, 'blue', .16)):
        a, b = TRIM[st][:2]; X = lambda rr, zz: np.stack([rr*np.cos(A), rr*np.sin(A), np.full(seg+1, zz)], -1); u = A*R/4; r = R*(1.04 if z == 0 else .97)
        m.grid('trim', np.stack([X(r+o, z), X(r+o, z+.45), X(r-.05, z+.45)]), np.stack([np.stack([u, np.full(seg+1, v)], -1) for v in (a, b, b-.02)]))
    n = 10; h = H*.62; w = R*.34
    for i in range(n):
        a = i*math.tau/n; o = np.array([(-w/2, 0), (w/2, 0), (w/2, h*.5), (w*.3, h*.8), (0, h), (-w*.3, h*.8), (-w/2, h*.5)]); r = R*1.01+.03
        m.poly('openings', [(r*math.cos(a)-x*math.sin(a), r*math.sin(a)+x*math.cos(a), H*.14+y) for x, y in o], cell(OPEN['win_amber'], (o-[-w/2, 0])/[w, h]))
    c = [(R*1.02*math.cos(t), R*.86*math.sin(t)) for t in np.linspace(0, math.pi/2-.06, 7)]; m.lathe('gilt', (0, 0, H), c, seg, np.array([.72, .9, 1, 1, 1, 1, 1]))
    for i in range(10):       # dark vents, as painted
        a = i*math.tau/10+.3; t = .62; r, z = R*1.03*math.cos(t), H+R*.875*math.sin(t); e = np.array([-math.sin(a), math.cos(a), 0]); f = np.array([math.cos(a)*-.55, math.sin(a)*-.55, .83]); c0 = np.array([r*math.cos(a), r*math.sin(a), z]); m.poly('trim', [c0+e*.22-f*.3, c0+e*.22+f*.1, c0+f*.45, c0-e*.22+f*.1, c0-e*.22-f*.3][::1], [(.0, .95), (.02, .95), (.03, .99), (.04, .95), (.05, .95)], .6)
    z = H+R*.86; m.lathe('gilt', (0, 0, z-.1), [(R*.12, 0), (R*.16, R*.1), (R*.05, R*.22), (R*.09, R*.32), (.02, R*.8)], 6); m.solid((0, 0, H/2), (R*1.5, R*1.5, H)); return m


def shrine(name, l):
    m = Mesh(); hang = []; P = np.array(sh.orient_polygons(tidy(Polygon(l['poly']), .5)).exterior.coords)[:-1]; z0 = l['floor']; d = l['doors'][0]; q, no = plan.world(l['edges'][d['edge']], d['t'])
    k = min(range(len(P)), key=lambda i: Polygon([P[i], P[(i+1) % len(P)], P[(i+1) % len(P)]+.001]).distance(Point(q))); a, b = P[k], P[(k+1) % len(P)]; t = float((q-a) @ (b-a)/((b-a) @ (b-a)))
    h = {'SaintRoris': 4.6, 'SaintRorisReturn1': 5.4, 'ConclaveOne': 4.8, 'Votives': 4.2}[name]; low = min(e['ground'][0] for e in l['edges'])
    top = max(z0+h, max(e['ground'][1] for e in l['edges'])+1.2) if name == 'ConclaveOne' else z0+h
    grand(m, P, z0, top, .07, foot=low-.8, bay=3.4, arch=(1.6, .62 if top-z0 < 6 else .35), door=(k, float(np.clip(t, .2, .8)), d['id']), bands=('blue', 'glyphs'), fins=False, hang=hang, back='win_lattice')
    if name == 'SaintRoris': m.add(dome(4.3, 3.6), (-21.0, -41.6, top)); m.add(crown(1.5, 5.2, seg=12), (-17.4, -53.6, top))
    if name == 'SaintRorisReturn1': m.add(crown(4.6, 14.5, tiers=4), (-24.2, -30.2, top)); m.add(crown(2.3, 7.5, seg=12), (-33.8, -31.5, top))
    if name == 'ConclaveOne': m.add(crown(2.7, 8.2, seg=14), (-43.6, -43.2, top))
    if name == 'Votives': m.add(crown(2.0, 6.0, seg=12), (-27.0, -45.0, top)); m.add(crown(1.6, 4.2, seg=12), (-26.4, -63.0, top))
    c = Polygon(inset(P, 1.3)).buffer(0)
    rng = plan.rnd(name, 'pots')
    for _ in range(60):
        x0, y0, x1, y1 = c.bounds; q = np.array([rng.uniform(x0, x1), rng.uniform(y0, y1)])
        if len([h for h in hang if h['piece'] != 'DoorGreat']) > 4: break
        if c.contains(Point(q)): hang.append(dict(piece=['Shrub', 'BloomBush', 'PotPalm'][int(rng.integers(3))], at=np.array([*q, top]), yaw=float(rng.uniform(0, 6)), scale=.9))
    return m, hang


def spiral(m, c, u, n, s, z, d):
    """Tsonac corner block: a square carved spiral on every face."""
    yaw = math.atan2(u[1], u[0]); m.box('relief', [*c, z], (s, d, s), yaw, 1., 1., '', cell(RELIEF['spiral'], [(0, 0), (1, 0), (1, 1), (0, 1)]))


def stonehall(l):
    """The carved market hall: dark barrel roof, sun mask over the portal, stepped blocks."""
    m = Mesh(); hang = []; P = np.array(l['poly']); z0 = l['floor']; ev = 9.4; u = P[2]-P[1]; Lh = np.hypot(*u); u = u/Lh; v = np.array([-u[1], u[0]]); c = P.mean(0); W = 9.; q = lambda s, t, z: np.array([*(c+u*s+v*t), z]); foot = l['base']-.8; tc = lambda Q: np.interp(Q[:, 2], [foot, 3.2, 6, ev], [.55, .72, 1, .92])
    # Long walls with buttress piers and a carved band.
    for g in (-1, 1):
        a, b = (q(-Lh/2, -W/2, 0), q(Lh/2, -W/2, 0)) if g < 0 else (q(Lh/2, W/2, 0), q(-Lh/2, W/2, 0)); F = Face([*a[:2], foot], [*b[:2], foot], [*a[:2], ev], [*b[:2], ev]); holes = []
        for s in np.linspace(2.4, Lh-2.4, 4):
            o = outline('round', s, 7.0-foot-.4, 1.3, 1.9, 3); holes.append(o); opening(m, F, o, .5, 'glyph', rect=lambda uv: cell(OPEN['win_amber'], uv))
        panel(m, F, 'glyph', holes, tint=tc)
        for s in np.linspace(.6, Lh-.6, 5): fin(m, F, s, 1.0, .75, 0, ev-foot-.6, .3, 'glyph')
        k = Lh/4; m.quad('trim', F.at(0, ev-foot-.75, .2), F.at(Lh, ev-foot-.75, .2), F.at(Lh, ev-foot, .2), F.at(0, ev-foot, .2), [(0, .6875), (k, .6875), (k, .875), (0, .875)]); m.quad('trim', F.at(0, ev-foot-.75), F.at(Lh, ev-foot-.75), F.at(Lh, ev-foot-.75, .2), F.at(0, ev-foot-.75, .2), [(0, .69), (k, .69), (k, .7), (0, .7)], .5)
    # Barrel vault, ribbed at five stations.
    n = 10; A = np.linspace(0, math.pi, n+1); R = W/2+.35; rise = 4.6; S = np.linspace(-Lh/2-.3, Lh/2+.3, 4)
    g = np.array([[q(s, R*math.cos(a), ev+rise*math.sin(a)) for a in A] for s in S]); arc = A*R; m.grid('glyph', g, np.array([[(a/3, s/3) for a in arc] for s in S]), np.array([[.8+.2*math.sin(a) for a in A] for s in S]), True, True)
    for s in np.linspace(-Lh/2-.3, Lh/2+.3, 6):
        o, i = [(R+.32)*np.cos(A), ev+(rise+.32)*np.sin(A)], [(R-.05)*np.cos(A), ev+(rise-.05)*np.sin(A)]; w = .38
        for k in range(n):
            a0, a1 = q(s-w, o[0][k], o[1][k]), q(s-w, o[0][k+1], o[1][k+1]); b0, b1 = q(s+w, o[0][k], o[1][k]), q(s+w, o[0][k+1], o[1][k+1]); t = [(arc[k]/4, .6875), (arc[k+1]/4, .6875), (arc[k+1]/4, .875), (arc[k]/4, .875)]
            m.quad('trim', b0, b1, a1, a0, t); m.quad('glyph', a0, a1, q(s-w, i[0][k+1], i[1][k+1]), q(s-w, i[0][k], i[1][k])); m.quad('glyph', b1, b0, q(s+w, i[0][k], i[1][k]), q(s+w, i[0][k+1], i[1][k+1]))
    # Gable ends; the portal looks south to the lane.
    for g in (-1, 1):
        s = g*Lh/2; lo = [q(s, W/2, foot), q(s, -W/2, foot)] if g < 0 else [q(s, -W/2, foot), q(s, W/2, foot)]; F = Face(lo[0], lo[1], [*lo[0][:2], ev], [*lo[1][:2], ev]); holes = []; base = z0-foot
        if g < 0:
            o = outline('rect', W/2, base, 3.6, 4.1); holes.append(o); opening(m, F, o, 1.1, 'glyph', rect=lambda uv: cell(OPEN['dark'], uv)); hang.append(dict(piece='DoorGreat', at=F.at(W/2, base, -1.0), yaw=F.yaw(), door=l['doors'][0]['id'], scale=[3.4, 1, 3.9]))
            for x in (W/2-2.4, W/2+2.4):
                c_ = F.at(x, 0, .35); m.box('glyph', [*c_[:2], foot], (1.15, 1.1, ev-foot-1.6), F.yaw(), .95, .9, 'b')
                spiral(m, F.at(x, 0, .45)[:2], np.array([math.cos(F.yaw()), math.sin(F.yaw())]), None, 1.7, ev-1.65, 1.5)
            a = F.at(W/2, 0, .3); m.box('trim', [*a[:2], z0+4.25], (6.6, .9, .95), F.yaw(), 1., 1., '', [(0, .69), (1.6, .69), (1.6, .87), (0, .87)])
        panel(m, F, 'glyph', holes, tint=tc)
        cap = [F.at(W/2+.0-R*math.cos(math.pi-a)*(1 if True else 1), 0, .1) for a in A]; T = [np.array([*F.at(W/2+(R-.1)*math.cos(a), 0, .05)[:2], ev-.02+(rise-.08)*math.sin(a)]) for a in A]; m.poly('glyph', T, None, .95)
        # Sun mask.
        w = 5.8; h = 2.9; o = [F.at(W/2-w/2, 0, .32), F.at(W/2+w/2, 0, .32)]; z = ev+.35
        m.quad('relief', [*o[0][:2], z], [*o[1][:2], z], [*o[1][:2], z+h], [*o[0][:2], z+h], cell(RELIEF['mask'], [(0, 0), (1, 0), (1, 1), (0, 1)])) if False else fan(m, F, W/2, z, 2.95)
        t = q(g*(Lh/2+.1), 0, ev+rise+.2); cr = crest(3.4); m.add(recolour(cr, 'trim', (.88, .93)), t, F.yaw())
    # Raised podium of the plot around it.
    m.solid((*c, (foot+ev)/2), (Lh, W, ev-foot), math.radians(75)); m.solid((*c, ev+2), (Lh, W*.7, 4), math.radians(75))
    return m, hang


def fan(m, F, s, z, R):
    """Half-round sunburst: rays stepping out round a carved face, one atlas cell bent over relief."""
    n = 12; A = np.linspace(0, math.pi, n+1); rel = lambda x, y: cell(RELIEF['mask'], [(.5+x/(2*R), y/R)])[0]; at = lambda x, y, d: np.array([*F.at(s+x, 0, d)[:2], z+y])
    for k in range(n):
        a, b = A[k], A[k+1]; d = .34 if k % 2 == 0 else .22; r1 = R*(1. if k % 2 == 0 else .93); r0 = R*.42
        q = [(r0*math.cos(a), r0*math.sin(a)), (r1*math.cos(a), r1*math.sin(a)), (r1*math.cos(b), r1*math.sin(b)), (r0*math.cos(b), r0*math.sin(b))]
        m.quad('relief', *[at(x, y, d) for x, y in q], [rel(x, y) for x, y in q]); m.quad('relief', at(*q[1], 0), at(*q[2], 0), at(*q[2], d), at(*q[1], d), [rel(*q[1])]*4, .6)
        for i, j in ((0, 1), (3, 2)): m.quad('relief', *((at(*q[i], 0), at(*q[j], 0), at(*q[j], d), at(*q[i], d)) if i == 0 else (at(*q[j], 0), at(*q[i], 0), at(*q[i], d), at(*q[j], d))), [rel(*q[1])]*4, .6)
    # The face stands well forward: brow, muzzle, jaw.
    ring = [(R*.46*math.cos(a), R*.50*math.sin(a)) for a in np.linspace(0, math.pi, 9)]; mid = [(x*.55, y*.62+.12) for x, y in ring]
    for i in range(8):
        m.quad('relief', at(*ring[i], .3), at(*ring[i+1], .3), at(*mid[i+1], .75), at(*mid[i], .75), [rel(*ring[i]), rel(*ring[i+1]), rel(*mid[i+1]), rel(*mid[i])])
    m.poly('relief', [at(*p, .75) for p in mid], np.array([rel(*p) for p in mid])); m.quad('relief', at(*ring[-1], .3), at(*ring[0], .3), at(*mid[0], .75), at(*mid[-1], .75), [rel(*ring[-1]), rel(*ring[0]), rel(*mid[0]), rel(*mid[-1])], .6)


def recolour(m, mat, strip):
    o = Mesh()
    for k, rows in m.parts.items():
        for P, UV, C, N in rows: V = UV.copy(); V[..., 1] = strip[0]+(V[..., 1] % 1)*(strip[1]-strip[0]); o._put(mat, P, V, C, N)
    return o


def gablehall(l):
    """Merchant hall and counting-house: a swept range crossed by a tall amber gable and a porch."""
    m, hang = shell.shell(l); P = np.array(l['poly']); d = l['doors'][0]; i = d['edge']; a, b = P[i], P[(i+1) % len(P)]; L = np.hypot(*(b-a)); z0 = l['floor']; ev = l['eave']; F = Face([*a, z0], [*b, z0], [*a, ev], [*b, ev]); s0 = L/2; W = 6.4; H = ev-z0; rise = 5.4; out = 1.0
    dark = l['style'] == 'timber'; wall = 'wood' if dark else 'plaster'
    at = lambda s, h, o: F.at(s, 0, o)+[0, 0, h]
    prof = [(1.18, -.75), (.86, .42), (.55, 1.75), (.26, 3.5), (0., rise)]; pts = [(-x*W/2, H+y) for x, y in prof]+[(x*W/2, H+y) for x, y in prof[-2::-1]]; back = 6.0; k = TILE['tile']
    # Bay: jettied upper storey carrying the gable.
    h1 = l['storey_m']; sq = [at(s0-W/2, h1, out), at(s0+W/2, h1, out), at(s0+W/2, H, out), at(s0-W/2, H, out)]; B = Face(at(s0-W/2, h1, out), at(s0+W/2, h1, out), at(s0-W/2, H, out), at(s0+W/2, H, out)); holes = []
    for s in (1.35, W/2, W-1.35):
        o = outline('round', s, .8, 1.05, 1.5, 3); holes.append(o); opening(m, B, o, .25, 'wood', rect=lambda uv: cell(OPEN['win_grille'], uv)); shell.sill(m, B, s, .8, 1.3, 'wood')
    panel(m, B, wall, holes)
    for x in (.12, W-.12, 2.25, W-2.25): shell.strip(m, B, x, 0, B.H, .22)
    shell.rail(m, B, 0, W, .1, .24); shell.rail(m, B, 0, W, B.H-.05, .26)
    for g, s in ((1, s0-W/2), (-1, s0+W/2)): q = [at(s, h1, 0), at(s, h1, out), at(s, H, out), at(s, H, 0)]; m.quad(wall, *(q if g > 0 else q[::-1]), None, .8)
    m.quad('wood', at(s0-W/2, h1, 0), at(s0+W/2, h1, 0), at(s0+W/2, h1, out), at(s0-W/2, h1, out), None, .45)
    # Gable field: wall, then the amber triangle framed in timber.
    inner = [(x*.9, y-.25) for x, y in pts]; inner[0] = (-W/2, H); inner[-1] = (W/2, H); m.poly(wall, [at(s0+x, y, out) for x, y in inner[::-1]][::-1] if False else [at(s0+x, y, out) for x, y in ([(-W/2, H), (W/2, H)]+inner[-2:0:-1])])
    tri = [(-1.75, H+.35), (1.75, H+.35), (0, H+rise-1.15)]; m.poly('openings', [at(s0+x, y, out+.03) for x, y in tri], cell(OPEN['win_amber'], [(0, 0), (1, 0), (.5, 1)]))
    bar = lambda p, q, w=.2: m.beam('wood', at(s0+p[0], p[1], out+.1), at(s0+q[0], q[1], out+.1), .16, w, .95, up=F.out)
    bar(tri[0], tri[2]); bar(tri[1], tri[2]); bar((-W/2, H+.25), (W/2, H+.25), .26); bar((-W*.40, H+.3), (-.62, H+rise*.54), .22); bar((W*.40, H+.3), (.62, H+rise*.54), .22); bar((-.95, H+1.9), (.95, H+1.9), .12); bar((0, H+.35), (0, H+1.9), .12)
    # Swept cross roof, running back into the range.
    ov = .75; run = 0
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        dd = math.hypot(x1-x0, y1-y0); A_, B_, C_, D_ = at(s0+x0, y0, out+ov), at(s0+x1, y1, out+ov), at(s0+x1, y1, -back), at(s0+x0, y0, -back); m.quad('tile', B_, A_, D_, C_, [(0, (run+dd)/k), (0, run/k), ((back+out+ov)/k, run/k), ((back+out+ov)/k, (run+dd)/k)] if x0 < 0 else [(0, (run+dd)/k), (0, run/k), ((back+out+ov)/k, run/k), ((back+out+ov)/k, (run+dd)/k)][::1]); run += dd
        m.quad('wood', at(s0+x0, y0-.32, out+ov), at(s0+x1, y1-.32, out+ov), at(s0+x1, y1+.05, out+ov), at(s0+x0, y0+.05, out+ov), None, .95); m.quad('wood', at(s0+x0, y0-.05, -.5), at(s0+x1, y1-.05, -.5), at(s0+x1, y1-.05, out+ov), at(s0+x0, y0-.05, out+ov), None, .5)
    m.beam('tile', at(s0, H+rise+.06, out+ov), at(s0, H+rise+.06, -back+1.), .34, .24, .9)
    for g in (-1, 1): m.beam('wood', at(s0+g*.95, H+rise-.85, out+ov+.05), at(s0-g*.8, H+rise+1.45, out+ov+.05), .15, .28, .95, ends=True, up=F.out)
    # Porch: a tiled lean-to on posts with its own small gable over the door.
    pd = 2.5; ph = h1-.15; pe = 2.55; x0, x1 = .3, L-.3; ds = d['t']*L; gw = 2.1
    for u, v in ((x0, ds-gw), (ds+gw, x1)):
        if v-u < 1: continue
        m.quad('tile', at(u, pe, pd+.35), at(v, pe, pd+.35), at(v, ph, 0), at(u, ph, 0), [(u/k, 0), (v/k, 0), (v/k, 1.2), (u/k, 1.2)]); m.quad('wood', at(v, pe-.1, pd+.35), at(u, pe-.1, pd+.35), at(u, ph-.1, 0), at(v, ph-.1, 0), None, .45); m.quad('wood', at(u, pe-.14, pd+.35), at(v, pe-.14, pd+.35), at(v, pe, pd+.35), at(u, pe, pd+.35))
        c = max(1, round((v-u)/2.7))
        for j in range(c+1): post(m, at(u+(v-u)*j/c, 0, pd), pe-.05, F.yaw())
        m.beam('wood', at(u, pe-.12, pd), at(v, pe-.12, pd), .2, .24, .85)
    g0 = [(-gw-.25, 2.5), (-gw*.5, 3.35), (0, 4.75), (gw*.5, 3.35), (gw+.25, 2.5)]
    for (xa, ya), (xb, yb) in zip(g0, g0[1:]):
        m.quad('tile', at(ds+xb, yb, pd+.7), at(ds+xa, ya, pd+.7), at(ds+xa, ya, 0), at(ds+xb, yb, 0), [(0, .5), (0, 0), (1.3, 0), (1.3, .5)]); m.quad('wood', at(ds+xa, ya-.08, 0), at(ds+xb, yb-.08, 0), at(ds+xb, yb-.08, pd+.7), at(ds+xa, ya-.08, pd+.7), None, .45); m.quad('wood', at(ds+xa, ya-.26, pd+.7), at(ds+xb, yb-.26, pd+.7), at(ds+xb, yb+.04, pd+.7), at(ds+xa, ya+.04, pd+.7), None, 1.)
    m.poly('openings', [at(ds+x, y, pd+.45) for x, y in ((-gw*.62, 2.75), (gw*.62, 2.75), (0, 4.25))], cell(OPEN['win_amber'], [(0, 0), (1, 0), (.5, 1)])); m.beam('wood', at(ds-gw, 2.62, pd+.45), at(ds+gw, 2.62, pd+.45), .2, .26)
    for g in (-1, 1): post(m, at(ds+g*(gw-.1), 0, pd+.35), 2.6, F.yaw(), 1.35); m.beam('wood', at(ds+g*.42, 4.2, pd+.74), at(ds-g*.36, 5.25, pd+.74), .1, .18, .95, ends=True, up=F.out)
    # Porch floor and steps.
    g_ = l['base']-.5; m.quad('ashlar', at(.1, g_-z0, pd+.6), at(L-.1, g_-z0, pd+.6), at(L-.1, .0, pd+.6), at(.1, .0, pd+.6)); m.quad('flags', at(.1, 0, pd+.6), at(L-.1, 0, pd+.6), at(L-.1, 0, 0), at(.1, 0, 0)); 
    for s, g in ((.1, 1), (L-.1, -1)): q = [at(s, g_-z0, 0), at(s, g_-z0, pd+.6), at(s, 0, pd+.6), at(s, 0, 0)]; m.quad('ashlar', *(q if g > 0 else q[::-1]))
    c = at(L/2, -.4, pd/2+.3); m.solid(c, (L-.2, pd+.6, .8), F.yaw())
    hang = [h for h in hang if h['piece'] not in ('Awning', 'WallLamp')]; hang.append(dict(piece='HangLamp', at=at(ds, 3.6, pd*.6), yaw=F.yaw()))
    return m, hang


def post(m, p, h, yaw, k=1.):
    m.box('ashlar', p-[0, 0, .3], (.46*k, .46*k, .95), yaw, .85, .85, 'b'); m.box('wood', p+[0, 0, .65], (.24*k, .24*k, h-.65), yaw, .95, .92, 'b'); m.box('wood', p+[0, 0, h-.28], (.5*k, .3, .26), yaw, .85, 1.15, 'b'); m.solid(p+[0, 0, 1.2], (.4*k, .4*k, 2.6), yaw)


def keep(l):
    """The old square keep: four storeys of grey stone, corbelled gallery and a red cap."""
    m, hang = shell.shell(l); P = np.array(l['poly']); ev = l['eave']; T = inset(P, .03*(ev-l['floor'])); q = inset(T, -.35)
    for i in range(len(P)):
        a, b = T[i], T[(i+1) % len(P)]; L = np.hypot(*(b-a)); F = Face([*a, ev-1.3], [*b, ev-1.3], [*a, ev], [*b, ev])
        for s in np.arange(.5, L-.2, 1.1): m.quad('rubble', F.at(s-.16, 0, 0), F.at(s+.16, 0, 0), F.at(s+.16, .6, .36), F.at(s-.16, .6, .36), None, .7)
        G_ = Face([*q[i], ev-.7], [*q[(i+1) % len(P)], ev-.7], [*q[i], ev+.2], [*q[(i+1) % len(P)], ev+.2]); panel(m, G_, 'rubble'); m.quad('rubble', [*T[i], ev-.7], [*T[(i+1) % len(P)], ev-.7], [*q[(i+1) % len(P)], ev-.7], [*q[i], ev-.7], None, .5)
    return m, hang


def stele():
    """The flowering stele: battered glyph base, tapering shaft with serpents, mossed crown. Base at z=0."""
    m = Mesh(); uv = lambda r, k=1: cell(RELIEF[r], [(0, 0), (1, 0), (1, 1), (0, 1)])
    for w, z0, z1, t in ((5.0, -.4, .5, .96), (4.3, .5, 1.5, .93), (3.7, 1.5, 3.4, .86)): m.box('glyph', (0, 0, z0), (w, w, z1-z0), 0, .8 if z0 < 0 else .95, t, 'b')
    w0, w1, z0, z1 = 2.9, 2.05, 3.4, 9.2
    for i in range(4):
        a = i*math.pi/2; c, s = math.cos(a), math.sin(a); r = lambda x, y: (x*c-y*s, x*s+y*c); lo = [r(-w0/2, -w0/2), r(w0/2, -w0/2)]; hi = [r(-w1/2, -w1/2), r(w1/2, -w1/2)]; F = Face([*lo[0], z0], [*lo[1], z0], [*hi[0], z1], [*hi[1], z1]); panel(m, F, 'glyph')
        o = np.array([(.75, .5), (w0-.75, .5), (w0-.75, 5.2), (.75, 5.2)]); m.quad('relief', *F.at(o[:, 0], o[:, 1], .09), uv('serpent')); q = F.at(o[:, 0], o[:, 1], 0); f = F.at(o[:, 0], o[:, 1], .09)
        for j in range(4): m.quad('relief', q[j], q[(j+1) % 4], f[(j+1) % 4], f[j], [(.01, .01)]*4, .6)
    m.box('trim', (0, 0, z1), (2.7, 2.7, .7), 0, 1., 1., '', [(0, .69), (.7, .69), (.7, .87), (0, .87)]); m.box('glyph', (0, 0, z1+.7), (2.3, 2.3, .5), 0, .95, 1.12); rng = plan.rnd('stele')
    for a in np.arange(8)*math.tau/8: m.box('glyph', (.95*math.cos(a), .95*math.sin(a), z1+1.1), (.8, .7, .75), a+.3, .85+.15*rng.random(), .72, 'b')
    m.box('relief', (0, 0, z1+1.5), (1.7, 1.7, 1.2), .0, 1., .75, 'b', uv('square')); m.solid((0, 0, 1.4), (4.4, 4.4, 3.8)); m.solid((0, 0, 6.5), (2.8, 2.8, 7)); return m


def cistern():
    """Merchants' water: octagonal basin, two-stage carved drum, four spouts, seats. Base at z=0."""
    m = Mesh(); n = 8; ph = math.pi/8; A = ph+np.arange(n+1)*math.tau/n
    def drum(r0, r1, z0, z1, mat, col=1., uvs=None):
        for i in range(n):
            a, b = A[i], A[i+1]; q = [(r0*math.cos(a), r0*math.sin(a), z0), (r0*math.cos(b), r0*math.sin(b), z0), (r1*math.cos(b), r1*math.sin(b), z1), (r1*math.cos(a), r1*math.sin(a), z1)]; m.quad(mat, *q, uvs, col)
    def disc(r0, r1, z, mat, col=1.):
        for i in range(n): a, b = A[i], A[i+1]; m.quad(mat, (r0*math.cos(a), r0*math.sin(a), z), (r1*math.cos(a), r1*math.sin(a), z), (r1*math.cos(b), r1*math.sin(b), z), (r0*math.cos(b), r0*math.sin(b), z), None, col)
    drum(3.5, 3.4, -.3, .62, 'glyph', .85); drum(3.52, 3.52, .62, .8, 'trim', 1., [(0, .57), (.7, .57), (.7, .68), (0, .68)]); disc(3.0, 3.52, .8, 'ashlar'); drum(3.0, 3.0, .8, .2, 'glyph', .5); disc(0, 3.0, .55, 'water', 1.)
    pan = lambda r: cell(RELIEF[r], [(0, 0), (1, 0), (1, 1), (0, 1)])
    drum(1.75, 1.6, .3, 2.1, 'relief', .95, pan('square')); drum(1.85, 1.85, 2.1, 2.4, 'trim', 1., [(0, .69), (.36, .69), (.36, .87), (0, .87)]); disc(1.2, 1.85, 2.4, 'glyph'); drum(1.3, 1.1, 2.4, 3.5, 'relief', 1., pan('panel')); drum(1.4, 1.4, 3.5, 3.72, 'trim', 1., [(0, .57), (.27, .57), (.27, .68), (0, .68)]); disc(0, 1.4, 3.72, 'glyph'); drum(.5, .85, 3.72, 4.2, 'glyph'); disc(0, .85, 4.2, 'glyph')
    for i in range(4):
        a = i*math.pi/2; u = np.array([math.cos(a), math.sin(a), 0]); m.box('trim', u*1.85+[0, 0, 1.3], (.5, .42, .42), a, 1., .8, '', [(0, .88), (.12, .88), (.12, .93), (0, .93)]); p = [u*2.05+[0, 0, 1.45], u*2.3+[0, 0, 1.3], u*2.45+[0, 0, .95], u*2.5+[0, 0, .55]]; w = np.array([-u[1], u[0], 0])*.1
        for q, r in zip(p, p[1:]): m.quad('water', q-w, q+w, r+w, r-w, None, 1.); m.quad('water', q+w, q-w, r-w, r+w, None, 1.)
    for a in (math.pi*.5, math.pi*1.05, math.pi*1.95):
        c = np.array([5.1*math.cos(a), 5.1*math.sin(a), -.2]); m.box('glyph', c, (2.3, .75, .52), a+math.pi/2, .9, 1., 'b'); m.box('ashlar', c+[0, 0, .52], (2.5, .9, .16), a+math.pi/2); m.solid(c+[0, 0, .3], (2.4, .85, .7), a+math.pi/2)
    m.solid((0, 0, .3), (6.6, 6.6, 1.0)); m.solid((0, 0, 2.), (3.2, 3.2, 3.6)); return m


def pool():
    """Ritual pool of the shrine court with its gold-lipped rim and arched bridge."""
    m = Mesh(); n = 24; A = np.linspace(0, math.tau, n+1); R = 5.6; X = lambda r, z: np.stack([r*np.cos(A), r*np.sin(A), np.full(n+1, z)], -1); k = 4
    U = lambda v: np.stack([A*R/k, np.full(n+1, v)], -1); m.grid('trim', np.stack([X(R+.45, -.2), X(R+.45, .42)]), np.stack([U(.375), U(.5)])); m.grid('ashlar', np.stack([X(R+.45, .42), X(R-.15, .42), X(R-.15, -.6)]), np.stack([U(0), U(.2), U(.5)]), .95); m.grid('water', np.stack([X(R-.15, .12), X(.01, .12)]), np.stack([U(0), U(.3)]))
    S = np.linspace(-1, 1, 9); z = lambda s: .42+1.25*(1-s*s); w = 1.1
    for a, b in zip(S, S[1:]):
        p, q = a*(R+1.2), b*(R+1.2); za, zb = z(a)-.4*(abs(a) > .99), z(b)-.4*(abs(b) > .99); m.quad('flags', (p, -w, za), (q, -w, zb), (q, w, zb), (p, w, za)); m.quad('plaster', (q, -w, zb-.4), (p, -w, za-.4), (p, w, za-.4), (q, w, zb-.4), None, .6)
        for g in (-1, 1): r = [(p, g*w, za-.4), (q, g*w, zb-.4), (q, g*w, zb+.65), (p, g*w, za+.65)]; m.quad('plaster', *(r if g < 0 else r[::-1]), None, .95); r = [(p, g*(w-.2), za), (q, g*(w-.2), zb), (q, g*(w-.2), zb+.65), (p, g*(w-.2), za+.65)]; m.quad('plaster', *(r[::-1] if g < 0 else r), None, .85); m.quad('trim', (p, g*w-(.2 if g > 0 else 0), za+.65), (q, g*w-(.2 if g > 0 else 0), zb+.65), (q, g*w+(.2 if g < 0 else 0), zb+.65), (p, g*w+(.2 if g < 0 else 0), za+.65), [(p/4, .39), (q/4, .39), (q/4, .48), (p/4, .48)])
        m.solid(((p+q)/2, 0, (za+zb)/2-.2), (q-p+.05, 2*w, .4))
    return m


def build():
    """{lot id: (Mesh, hang)} in city metres, and free-standing monuments."""
    B = plan.buildings(); out = {}
    for b in B.values():
        if b['kind'] in ('house', 'stilt'): continue
        for i, l in enumerate(b['lots']):
            k = b['kind']
            if k == 'palace': r = palace(l)
            elif k == 'shrine': r = shrine(b['id'], l)
            elif k == 'stonehall': r = stonehall(l)
            elif k == 'gablehall' and i == 0: r = gablehall(l)
            elif k == 'keep' and i == 0: r = keep(l)
            else: r = shell.shell(l)
            out[l['id']] = r
    c = np.array(shape(district()['spaces']['Cistern']['footprint']).centroid.coords[0])
    mon = dict(Stele=(stele(), (-57.5, -117.5, 2.4)), Cistern=(cistern(), (*c, 2.4)), RitualPool=(pool(), (-35.1, -54.4, 9.0)))
    return out, mon


if __name__ == '__main__':
    o, mon = build(); print({k: (v[0].count, len(v[0].merged())) for k, v in o.items()}, {k: v[0].count for k, v in mon.items()})
