"""The civic buildings that make Thorn's skyline. Each is a Mesh in city metres plus hung pieces."""
import math
import numpy as np
import shapely as sh
from shapely.geometry import shape, Polygon, Point
import skins
from skins import OPEN, TRIM, RELIEF, LEAF, cell
from lite import collide
from lite.mesh import Mesh, Face, inset, TILE, planar
from lite.parts import outline, opening, band, panel, ringstrip, fin, roof, reach, planes
from lime import walled
import plan, shell, walls
from walls import pylon, crest
from plan import tidy
from ground import district, G

CREAM = np.array([1, .96, .88])


def grand(m, poly, z0, z1, lean=.09, foot=None, bay=4.6, arch=(2.4, .72), door=None, skip=(), bands=('wine', 'blue'), parapet=1.0, back='win_amber', fins=True, tint=CREAM, deck='flags', hang=None, street=None):
    """A great terrace: leaning wall, rhythm of pointed recesses between fins, painted parapet, open deck."""
    P = np.asarray(poly, float); n = len(P); top = z1+parapet; body = Polygon(P); foot = z0-.5 if foot is None else foot; H = top-foot; T = inset(P, lean*H)
    tc = lambda Q: np.interp(Q[:, 2], [foot, foot+.8, foot+3, top-1, top], [.55, .68, .95, 1, .9])[:, None]*tint; W = []
    for i in range(n):
        j = (i+1) % n; F = Face([*P[i], foot], [*P[j], foot], [*T[i], top], [*T[j], top]); holes = []; L = F.L; base = z0-foot
        if i not in skip and L > 3.4:
            c = max(1, int((L-1.6)/bay)); h = (z1-z0)*arch[1]; mids = [L/2+(k-(c-1)/2)*(L-1.2)/c for k in range(c)]
            for k, s in enumerate(mids):
                w = arch[0]; isdoor = door and door[0] == i and abs(door[1]*L-s) == min(abs(door[1]*L-x) for x in mids)
                if door and door[0] == i and not isdoor and abs(door[1]*L-s) < (w+2.53)/2+.55: continue          # the door has this bay
                if isdoor: s, w, hh = door[1]*L, 2.2*1.15, max(h, 3.3)
                else: hh = h
                if not isdoor and not all(body.contains(Point(F.at(s+g*(w/2+.1), 1., -1.3)[:2])) for g in (-1, 1)): continue          # too thin here for a niche
                o = outline('pointed', s, base+(0 if isdoor else .55), w, hh, 4); holes.append(o)
                opening(m, F, o, .55, 'plaster', rect=lambda uv, q=('dark' if isdoor else back): cell(OPEN[q], uv)); band(m, F, o, .24, .1, 'ashlar', (0, .08), skipbase=isdoor)
                if isdoor and hang is not None: hang.append(dict(piece='DoorGreat', at=F.at(s, base, -.45), yaw=F.yaw(), door=door[2], scale=[2.2, 1, 3.]))
            if fins:
                for s in [(a+b)/2 for a, b in zip(mids, mids[1:])]: fin(m, F, s, .95, .8, 0, H-1.6, .12, col=np.array([.62, .62, 1, 1]))
        walled(m, F, 'plaster', holes, (.9, 1.6, 3., H-1.), foot=base-.1, tint=tc, sills=[(o[:, 0].min()-.2, o[:, 0].max()+.2, o[:, 1].min()-.24, 1.6) for o in holes if o[:, 1].min() > base+.4]); F.holes = holes; W.append(F)
    if street:          # its name, where it stands on a street
        old = Mesh()
        for i, F in enumerate(W): years(old, F, street, i, F.holes, tc, H-.95, W[(i+1) % n] if shell.turns(T, (i+1) % n) and min(F.L, W[(i+1) % n].L) > 1.4 else None)
        m.parts.setdefault('worn+', []).extend(old.parts['worn'])          # after the goods are down (scene.fitted): the marks move none
    dd = []
    if door: i = door[0]; a, b = P[i], P[(i+1) % n]; u = (b-a)/np.hypot(*(b-a)); dd = [(a+(b-a)*door[1], (u[1], -u[0]), 2.6, z0, 3.5, 1.2)]
    collide.prism(m, P, foot, z1, lean, dd)
    ringstrip(m, T, top-.42, top-.02, .1, 'trim', TRIM[bands[0]][:2]); shell.frieze(m, T, top, .92, .55, .05, TRIM[bands[1]][:2], None, lean, caps=True)
    I = inset(T, .4)
    for i in range(n):
        j = (i+1) % n; m.quad('trim', [*T[i], top], [*T[j], top], [*I[j], top], [*I[i], top], shell.strip_uv(T, i, 'blue')); m.quad('plaster', [*I[j], z1], [*I[i], z1], [*I[i], top], [*I[j], top], None, .8)
        q = inset(T, .3)[i]; yaw = math.atan2(*(T[j]-T[i])[::-1]); 
        if not shell.turns(T, i): continue
        m.box('plaster', [*q, top-.4], (.9, .9, 1.0), yaw, .97, .88, 'b'); m.box('ashlar', [*q, top-.68], (.5, .5, .29), yaw, .85, 1.8, 't'); m.box('trim', [*q, top+.6], (.92, .92, .2), yaw, 1., .9, 'b', [(0, .02), (.2, .02), (.2, .11), (0, .11)])
    m.poly(deck, np.column_stack((I, np.full(n, z1))), None, .95)
    return T, top


def street(F, s):
    """How high the street stands against a leaning wall at s, above its foot: asked again where the wall itself is at that height, for a stair falls away from the wall's foot."""
    y = 0.
    for _ in range(4): y = float(np.clip(plan.street_level(*F.at(s, y, .12)[:2])-F.bl[2], 0, F.H))
    return y


def years(m, F, name, i, holes, tint, top, turn=None):
    """The years on a great wall, as on a house: the lime gone in patches, under the parapet, and at the foot down to its stone, which climbs with the stair beside it.
    turn: the next face, where the corner between them stands free."""
    r = plan.rnd(name, 'years', str(i)); H = F.H; up = lambda s: street(F, s); X = [q for o in holes for q in (o[:, 0].min()-.02, o[:, 0].max()+.02)]; t = r.uniform(1.1, 1.5); u0 = r.random()
    S = np.unique(np.clip(np.r_[np.linspace(0, F.L, max(2, int(F.L/.5)+1)), X], 0, F.L)); a, b, c, d = skins.WORN['foot']; n = 0; stair = np.ptp([up(q) for q in S]) > .3
    for s0, s1 in zip(S[:-1], S[1:]):
        y0, y1 = up(s0)-.04, up(s1)-.04; k = [o for o in holes if o[:, 0].min()-.03 < (s0+s1)/2 < o[:, 0].max()+.03]; h = min([t, H-1.1-max(y0, y1), *(o[:, 1].min()-.3-max(y0, y1) for o in k)])
        if s1-s0 < .02 or h < .15: continue
        if stair:          # beside a stair a mason's courses stay level: pieces side by side, each sunk behind the steps, and none slanted with them
            if k or s1-s0 < .2: continue
            n += 1; z = r.uniform(1.15, 1.45); q = min(max(s0, .88*z-.4), F.L-.88*z+.4)
            if h > .8: shell.flake(m, F, 'blob1', q, max(0., min(y0, y1)-.62*z+abs(y1-y0)), 1.76*z, 1.08*z, holes, tint, bool(n % 2), out=.011+.003*(n % 3))
            continue
        P = F.at(np.array([s0, s1, s1, s0]), np.array([y0, y1, y1+h, y0+h]), .011); m.quad('worn', *P, [(u0+s0/4, b), (u0+s1/4, b), (u0+s1/4, b+(d-b)*h/t), (u0+s0/4, b+(d-b)*h/t)], np.array(tint(P))**.6*[1.12, 1.10, 1.04])
    if F.L > 2.5: w = r.uniform(.32, .5); shell.flake(m, F, 'head', F.L/2, top-w, F.L, w, holes, tint, u0=r.random())
    taken = sh.union_all([Polygon(o).buffer(.3) for o in holes]) if holes else Polygon()
    for _ in range(int(F.L/3.2)):
        for _ in range(8):
            j = int(r.integers(1, 5)); w, h = ((1.76, 1.08), (.96, 1.4), (.76, .68), (.76, .68))[j-1]; z = r.uniform(.9, 1.5); w, h = w*z, h*z
            if F.L < w+.4: continue
            s = r.uniform(w/2+.15, F.L-w/2-.15); lo = max(up(s-w/2), up(s+w/2))+.5
            if top-.5-h < lo: continue
            y = r.uniform(lo, min(top-.5-h, lo+4.5)); g = sh.box(s-w/2, y, s+w/2, y+h)
            if g.intersection(taken).area > .05*g.area: continue
            taken = taken | g.buffer(.4); shell.flake(m, F, f'blob{j}', s, y, w, h, holes, tint, bool(r.random() < .5)); break
    if turn is None: return
    y = max(up(F.L), street(turn, 0.))+r.uniform(.2, .9); h = min(r.uniform(1.6, 2.6), top-.6-y)
    if h > .9:
        for f, s, q in ((F, 1, holes), (turn, 0, turn.holes)): w = min(r.uniform(.9, 1.3), f.L*.5); shell.flake(m, f, f'corner{int(r.integers(1, 3))}', f.L-w/2 if s else w/2, y, w, h, q, tint, bool(s), out=.021, end=.021)


def palace(l):
    m = Mesh(); hang = []; tiers = district()['composition']['palace']['tiers']; P = [tidy(shape(t['footprint']), .6) for t in tiers]; ring = lambda p: np.array(sh.orient_polygons(p).exterior.coords)[:-1]
    # Broad garden terraces: each tier stands well back from the one below.
    P[1] = tidy(P[0].buffer(-1.8, join_style=2) & sh.box(-90, -46.2, -40, 0), .6); P[2] = tidy(P[1].buffer(-2.2, join_style=2) & sh.box(-72.4, -43.6, -53.5, 0), .6)
    d = l['doors'][0]; base = np.array(l['poly']); e = l['edges'][d['edge']]
    # The door sits under the south pylon, on the apron.
    P0 = ring(tidy(Polygon(base), .6)); k = max(range(len(P0)), key=lambda i: np.hypot(*(P0[(i+1) % len(P0)]-P0[i]))*(P0[i][1] < -51 and P0[(i+1) % len(P0)][1] < -51)); a, b = P0[k], P0[(k+1) % len(P0)]
    grand(m, P0, 19.2, 24.6, foot=l['base']-1., door=(k, (e_at(e, d['t'])[0]-a[0])/(b[0]-a[0]), d['id']), hang=hang, bay=4.4, arch=(2.2, .74), street='ThornPalace')
    grand(m, ring(P[1]), 24.6, 29.4, bay=4.2, arch=(2.0, .72)); grand(m, ring(P[2]), 29.4, 33.0, bay=3.8, arch=(1.6, .7), bands=('wine', 'glyphs'))
    south = pylon(11.8, 7.2, 19.0, .60, .6, arch=(3.4, 7.0), wings=True, cap=1.2, sole=False); up = pylon(10.8, 6.8, 17.0, .60, .6, arch=(3.4, 7.6), through=True, wings=True, cap=1.2, sole=False)
    m.add(south, (-68.6, -47.4, 24.4)); m.add(up, (-61.0, -41.8, 32.8))
    m.box('plaster', (-61.0, -41.8, 29.2), (10.8, 6.8, 3.62), 0., .92, 1., 'tb')          # the tower stands on a base of its own from the terrace below: its foot hung over the tier's edge
    # Garden pavilion with a swept wine roof on the second terrace, pots along the parapets.
    for x, y, z in ((-57.6, -49.2, 24.6), (-47.5, -31.0, 24.6), (-55.5, -44.2, 29.4)): hang.append(dict(piece='Pavilion', at=np.array([x, y, z]), yaw=0.))
    rng = plan.rnd('palace', 'green')
    for t, z in ((P[0], 24.6), (P[1], 29.4), (P[2], 33.0)):
        up_ = P[P.index(t)+1] if t is not P[2] else sh.box(-66.5, -45.5, -55.8, -38)
        walk = t.buffer(-1.3).difference(up_.buffer(.9)).difference(sh.box(-74.6, -51.3, -62.6, -43.5)).difference(sh.unary_union([Point(x, y).buffer(2.6) for x, y in ((-57.6, -49.2), (-47.5, -31.), (-55.5, -44.2))]))
        x0, y0, x1, y1 = walk.bounds; got = []
        for _ in range(400):
            q = np.array([rng.uniform(x0, x1), rng.uniform(y0, y1)])
            if walk.contains(Point(q)) and all(np.hypot(*(q-g)) > 2.7 for g in got): got.append(q); hang.append(dict(piece=['TreeSmall', 'Cypress', 'Shrub', 'PotPalm', 'Cypress', 'BloomBush'][int(rng.integers(6))], at=np.array([*q, z]), yaw=float(rng.uniform(0, 6)), scale=float(rng.uniform(.8, 1.15))))
            if len(got) > 20: break
    return m, hang


def e_at(e, t): return np.array(e['a'])+(np.array(e['b'])-np.array(e['a']))*t


def oct_(m, mat, r0, r1, z0, z1, n=8, col=(1., 1.), uvs=None):
    """Flat-sided drum between two radii."""
    A = math.pi/n+np.arange(n+1)*math.tau/n; w = 2*max(r0, r1)*math.sin(math.pi/n)
    for i in range(n):
        a, b = A[i], A[i+1]; q = [(r0*math.cos(a), r0*math.sin(a), z0), (r0*math.cos(b), r0*math.sin(b), z0), (r1*math.cos(b), r1*math.sin(b), z1), (r1*math.cos(a), r1*math.sin(a), z1)]; u = i*w/4; m.quad(mat, *q, None if uvs is None else [(u, uvs[0]), (u+w/4, uvs[0]), (u+w/4, uvs[1]), (u, uvs[1])], [col[0], col[0], col[1], col[1]])


def crown(R, H, cap='glaze', rise=.95, seg=16, tiers=3, spire=1.):
    """Velothi shrine tower: broad octagon stepping in at each stage, arched lights, a squat ribbed teal cap. Base at z=0."""
    m = Mesh(); st = [(1., .84, 0., .40), (.80, .69, .40, .72), (.655, .58, .72, .93)]; ap = math.cos(math.pi/8)
    for k, (a, b, q0, q1) in enumerate(st):
        r0, r1, z0, z1 = a*R, b*R, q0*H, q1*H; oct_(m, 'plaster', r0, r1, z0, z1, col=(.62 if k == 0 else .85, 1.)); t = TRIM['blue' if k != 1 else 'wine'][:2]; h = .34+.02*R
        oct_(m, 'trim', r1+.16, r1+.13, z1-h, z1, uvs=t); oct_(m, 'trim', r1-.02, r1+.16, z1-h-.12, z1-h, col=(.5, .7), uvs=(t[0], t[0]+.02)); nxt = st[k+1][0]*R if k < 2 else r1*.8; oct_(m, 'flags', r1+.13, nxt-.05, z1, z1+.02)
        w = min(1.25, r0*.36); hh = min((z1-z0)*.58, w*2.3); lit = 'win_lattice' if k % 2 == 0 else 'win_amber'
        for i in range(8):
            if k == 0 and i % 2 and R < 3: continue
            ang = i*math.pi/4; c, s = math.cos(ang), math.sin(ang); y0 = (z1-z0)*.22; rr = lambda y: (r0+(r1-r0)*y/(z1-z0))*ap+.05; o = [(-w/2, 0), (w/2, 0), (w/2, hh*.5), (w*.27, hh*.82), (0, hh), (-w*.27, hh*.82), (-w/2, hh*.5)]; P3 = lambda x, y, d=0.: (c*(rr(y0+y)+d)-s*x, s*(rr(y0+y)+d)+c*x, z0+y0+y)
            m.poly('openings', [P3(x, y) for x, y in o], cell(OPEN[lit], [(x/w+.5, y/hh) for x, y in o]))
            e = [(x*1.32, y*1.1+(.0 if y else 0)) for x, y in o]
            for j in range(1, 6): m.quad('ashlar', P3(*o[j], .1), P3(*e[j], .1), P3(*e[j+1], .1), P3(*o[j+1], .1), None, .95)
    # Drum of small lights under the cap, gold ring, cap with raised ribs.
    r = .56*R; z = .93*H; oct_(m, 'plaster', r*.92, r*.88, z, H, col=(.8, 1.)); A = np.arange(9)*math.tau/8
    m.lathe('plaster', (0, 0, H-.10-.10*R), [(r*.80, 0), (r*1.04, .08+.10*R)], seg, np.array([.7, .85])); m.lathe('gilt', (0, 0, H-.04), [(r*.9, 0), (r*1.1, .06), (r*1.1, .2+.02*R), (r*1.0, .28+.02*R)], seg, .95); z = H+.22+.02*R; prof = [(r*1.0, 0), (r*1.04, r*.28), (r*.92, r*.62), (r*.62, r*.92), (r*.22, r*1.08)]; m.lathe('glaze', (0, 0, z), prof, seg, np.array([[.7, .8, .55]]*5)[:, 1])
    for P, U, C, N in [m.parts['glaze'].pop()]: m.parts['glaze'].append((P, U, C*np.array([.62, 1.15, .72]), N))
    for i in range(8):
        a = (i+.5)*math.pi/4; e = np.array([-math.sin(a), math.cos(a), 0])*.055*R**.5; q = [np.array([(x+.05)*math.cos(a), (x+.05)*math.sin(a), z+y+.03]) for x, y in prof]
        for p0, p1 in zip(q, q[1:]): m.quad('gilt', p0-e, p0+e, p1+e*.7, p1-e*.7)
    z += r*1.05; s = r*spire*1.25; m.lathe('gilt', (0, 0, z-.05), [(s*.2, 0), (s*.24, s*.12), (s*.08, s*.26), (s*.15, s*.4), (s*.05, s*.54), (.03, s*2.2)], 6); m.solid((0, 0, H/2), (R*1.5, R*1.5, H)); return m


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
    lo, hi = np.array(c[2]), np.array(c[3])
    for i in range(10):       # dark vents, each flat on the middle of one face of the dome: set on the true curve they stood off its flat faces
        a = (2*i+.5)*math.tau/seg; e = np.array([-math.sin(a), math.cos(a), 0]); on = lambda q: np.array([q[0]*math.cos(math.pi/seg)*math.cos(a), q[0]*math.cos(math.pi/seg)*math.sin(a), H+q[1]]); f = on(hi)-on(lo); f /= np.linalg.norm(f); u = np.cross(e, f); c0 = on((lo+hi)/2)-f*.07
        out = [(-.30, -.38), (.30, -.38), (.30, .12), (0, .56), (-.30, .12)]; q = lambda k, d, s_=1.: c0+e*out[k][0]*s_+f*((out[k][1]-.02)*s_+.02)+u*d
        m.poly('trim-', [c0+e*x+f*y+u*.015 for x, y in ((.22, -.3), (.22, .1), (0, .45), (-.22, .1), (-.22, -.3))], [(.0, .95), (.02, .95), (.03, .99), (.04, .95), (.05, .95)], .6)
        m.poly('trim+', [q(k, .02, .72) for k in range(5)], [(.0, .95), (.02, .95), (.03, .97), (.04, .99), (.05, .97)], .42)          # the dark way in, sunk behind a gilt lip that throws a shadow over it
        for k in range(5):
            l = (k+1) % 5; w_ = math.dist(out[k], out[l])/2
            for A_, B_, C_, D_, c_ in ((q(k, -.04), q(l, -.04), q(l, .15), q(k, .15), .9), (q(k, .15), q(l, .15), q(l, .17, .74), q(k, .17, .74), 1.1), (q(k, .17, .74), q(l, .17, .74), q(l, .02, .72), q(k, .02, .72), .5)): m.quad('gilt+', A_, B_, C_, D_, [(0, .1), (w_, .1), (w_, .17), (0, .17)], c_)
    z = H+R*.86; m.lathe('gilt', (0, 0, z-.1), [(R*.12, 0), (R*.16, R*.1), (R*.05, R*.22), (R*.09, R*.32), (.02, R*.8)], 6); m.solid((0, 0, H/2), (R*1.5, R*1.5, H)); return m


def seated(P, R, at, edge=.45, most=2.4):
    """Where a tower stands whole on its roof: the nearest spot whose edge is `edge` metres inside the walls, a little narrower where the house is. Its corners cut the painted bands of the front when it stood nearer."""
    g = Polygon(P); at = Point(at)
    for k in np.arange(1., .44, -.05):
        I = g.buffer(-(R*k+edge))
        if not I.is_empty:
            q = sh.get_coordinates(sh.shortest_line(at, I))[1]
            if np.hypot(q[0]-at.x, q[1]-at.y) <= most: return float(R*k), (float(q[0]), float(q[1]))
    return float(R*.45), (at.x, at.y)


TURRETS = {}
def turret(m, P, R, H, at, top, seg=12):
    r, q = seated(P, R, at); TURRETS[at] = q; m.add(crown(r, H, seg=seg), (*q, top))


def shrine(name, l):
    m = Mesh(); hang = []; P = np.array(sh.orient_polygons(tidy(Polygon(l['poly']), .5)).exterior.coords)[:-1]; z0 = l['floor']; d = l['doors'][0]; q, no = plan.world(l['edges'][d['edge']], d['t'])
    k = min(range(len(P)), key=lambda i: Polygon([P[i], P[(i+1) % len(P)], P[(i+1) % len(P)]+.001]).distance(Point(q))); a, b = P[k], P[(k+1) % len(P)]; t = float((q-a) @ (b-a)/((b-a) @ (b-a)))
    h = {'SaintRoris': 4.6, 'SaintRorisReturn1': 5.4, 'ConclaveOne': 4.8, 'Votives': 4.2}[name]; low = min(e['ground'][0] for e in l['edges'])
    top = max(z0+h, max(e['ground'][1] for e in l['edges'])+1.2) if name == 'ConclaveOne' else z0+h
    grand(m, P, z0, top, .02 if name == 'Votives' else .07, foot=low-.8, bay=3.4, arch=(1.6, .62 if top-z0 < 6 else .35), door=(k, float(np.clip(t, .2, .8)), d['id']), bands=('blue', 'glyphs'), fins=False, hang=hang, back='win_lattice', street=name)
    if name == 'SaintRoris': m.add(dome(4.9, 3.4), (-20.6, -42.4, top)); turret(m, P, 1.9, 5.6, (-17.6, -53.4), top)
    if name == 'SaintRorisReturn1': turret(m, P, 5.6, 14., (-24.6, -30.0), top, 16); turret(m, P, 2.9, 8.4, (-33.4, -30.6), top)
    if name == 'ConclaveOne': turret(m, P, 3.1, 9., (-43.4, -43.4), top, 14)
    if name == 'Votives': turret(m, P, 2.2, 6.4, (-27.0, -45.0), top); turret(m, P, 1.6, 4.2, (-26.4, -63.0), top)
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
            o = outline('round', s, 7.0-foot-.4, 1.3, 1.9, 3); holes.append(o); opening(m, F, o, .5, 'glyph', rect=lambda uv: cell(OPEN['win_amber'], uv)); band(m, F, o, .24, .14, 'trim', TRIM['key'][:2], skipbase=False)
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
    m.solid((*c, ev+2), (Lh, W*.7, 4), math.radians(75))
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
    walled(m, B, wall, holes)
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
        va, vb = TRIM['blue'][:2]; m.quad('trim', at(s0+x0, y0-.40, out+ov), at(s0+x1, y1-.40, out+ov), at(s0+x1, y1+.05, out+ov), at(s0+x0, y0+.05, out+ov), [((run-dd)/4, va), (run/4, va), (run/4, vb), ((run-dd)/4, vb)], .95); m.quad('wood', at(s0+x0, y0-.05, -.5), at(s0+x1, y1-.05, -.5), at(s0+x1, y1-.05, out+ov), at(s0+x0, y0-.05, out+ov), None, .5)
    m.poly(wall, [at(s0+x, y-.06, -back+.25) for x, y in pts]); m.poly(wall, [at(s0+x, y-.06, -back+.25) for x, y in pts[::-1]])          # the range is lower than the cross roof, so its far end is closed too
    m.beam('tile', at(s0, H+rise+.06, out+ov), at(s0, H+rise+.06, -back+1.), .34, .24, .9)
    shell.spire(m, at(s0, H+rise+.1, out+ov-.12), 1.5)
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
    for g in (-1, 1): post(m, at(ds+g*(gw-.1), 0, pd+.35), 2.6, F.yaw(), 1.35)
    shell.spire(m, at(ds, 4.78, pd+.6), .8)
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
    [m.hull([(r*math.cos(a), r*math.sin(a), z) for a in A[:-1] for r, z in q]) for q in (((3.52, -.2), (3.52, .8)), ((1.85, .3), (1.8, 2.4)), ((1.4, 2.4), (1.4, 3.72)))]; return m          # solid as it is drawn: eight sided


def pool():
    """Ritual pool of the shrine court with its gold-lipped rim and arched bridge."""
    m = Mesh(); n = 24; A = np.linspace(0, math.tau, n+1); R = 5.6; X = lambda r, z: np.stack([r*np.cos(A), r*np.sin(A), np.full(n+1, z)], -1); k = 4
    U = lambda v: np.stack([A*R/k, np.full(n+1, v)], -1); m.grid('trim', np.stack([X(R+.45, -.2), X(R+.45, .42)]), np.stack([U(.375), U(.5)])); m.grid('ashlar', np.stack([X(R+.45, .42), X(R-.15, .42), X(R-.15, -.6)]), np.stack([U(0), U(.2), U(.5)]), .95); m.grid('water', np.stack([X(R-.15, .12), X(.01, .12)]), np.stack([U(0), U(.3)]))
    S = np.linspace(-1, 1, 9); z = lambda s: .42+1.25*(1-s*s); w = 1.1
    for a, b in zip(S, S[1:]):
        p, q = a*(R+1.2), b*(R+1.2); za, zb = z(a)-.4*(abs(a) > .99), z(b)-.4*(abs(b) > .99); m.quad('flags', (p, -w, za), (q, -w, zb), (q, w, zb), (p, w, za)); m.quad('plaster', (q, -w, zb-.4), (p, -w, za-.4), (p, w, za-.4), (q, w, zb-.4), None, .6)
        for g in (-1, 1): r = [(p, g*w, za-.4), (q, g*w, zb-.4), (q, g*w, zb+.65), (p, g*w, za+.65)]; m.quad('plaster', *(r if g < 0 else r[::-1]), None, .95); r = [(p, g*(w-.2), za), (q, g*(w-.2), zb), (q, g*(w-.2), zb+.65), (p, g*(w-.2), za+.65)]; m.quad('plaster', *(r[::-1] if g < 0 else r), None, .85); m.quad('trim', (p, g*w-(.2 if g > 0 else 0), za+.65), (q, g*w-(.2 if g > 0 else 0), zb+.65), (q, g*w+(.2 if g < 0 else 0), zb+.65), (p, g*w+(.2 if g < 0 else 0), za+.65), [(p/4, .39), (q/4, .39), (q/4, .48), (p/4, .48)])
        m.solid(((p+q)/2, 0, (za+zb)/2-.2), (q-p+.05, 2*w, .4))
        for g in (-1, 1):          # a ring of cut stones under the arch, a stone coping standing proud, a painted course between
            y, o = g*w, g*(w+.07); f = lambda r, g=g: r if g < 0 else r[::-1]; u = lambda v0, v1: f([(p/2, v0), (q/2, v0), (q/2, v1), (p/2, v1)])
            m.quad('ashlar', *f([(p, o, za-.46), (q, o, zb-.46), (q, o, zb-.10), (p, o, za-.10)]), u(0, .18), .95); m.quad('ashlar', *f([(p, o, za-.10), (q, o, zb-.10), (q, y, zb-.08), (p, y, za-.08)]), u(.18, .21), 1.1); m.quad('ashlar', *f([(p, y-g*.2, za-.46), (q, y-g*.2, zb-.46), (q, o, zb-.46), (p, o, za-.46)]), u(.5, .6), .5)
            m.quad('trim', *f([(p, y+g*.012, za+.10), (q, y+g*.012, zb+.10), (q, y+g*.012, zb+.36), (p, y+g*.012, za+.36)]), f([(p/4, .378), (q/4, .378), (q/4, .497), (p/4, .497)]), .95)
            i = g*(w-.27); m.quad('ashlar', *f([(p, o, za+.60), (q, o, zb+.60), (q, o, zb+.74), (p, o, za+.74)]), u(.25, .32), 1.); m.quad('ashlar', *f([(p, o, za+.74), (q, o, zb+.74), (q, i, zb+.74), (p, i, za+.74)]), u(.5, .67), 1.1); m.quad('ashlar', *f([(q, i, zb+.60), (p, i, za+.60), (p, i, za+.74), (q, i, zb+.74)]), u(.25, .32), .9); m.quad('ashlar', *f([(p, i, za+.60), (q, i, zb+.60), (q, o, zb+.60), (p, o, za+.60)]), u(.5, .6), .5)
    for x in (-1, 1):
        for g in (-1, 1): e = (x*(R+1.2), g*w, -.1); m.box('ashlar', e, (.46, .46, 1.38), 0, .95, .94, 'b'); m.box('trim', (e[0], e[1], 1.28), (.54, .54, .16), 0, 1., .9, '', [(0, .57), (.14, .57), (.14, .61), (0, .61)]); m.solid((e[0], e[1], .55), (.46, .46, 1.5))
    m.box('ashlar', (-6.86, -2.5, -.1), (.94, 2.5, .48), 0, .95, .9, 'b'); m.box('ashlar', (-6.83, -2.5, .38), (1.06, 2.6, .12), 0, 1.05, 1.); m.solid((-6.83, -2.5, .2), (1.06, 2.6, .6))          # a stone seat at the wall's foot, where the hill stands higher than the flags
    m.hull([(R*math.cos(a), R*math.sin(a), z) for a in A[:-1:2] for z in (-.3, -.02)])          # a floor a hand under the water, and the rim: nobody steps through either
    for a, b in zip(A[:-1:2], A[2::2]): m.hull([(r*math.cos(q), r*math.sin(q), z) for q in (a, b) for r in (R-.15, R+.45) for z in (-.2, .42)])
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
