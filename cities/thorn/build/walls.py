"""The curtain: leaning lime runs between pylon towers, and the three great gates."""
import math
import numpy as np
import shapely as sh
from shapely.geometry import shape, Polygon, Point, LineString
import skins, plan
from skins import TRIM, OPEN, RELIEF, cell
from lite.mesh import Mesh, Face, inset, TILE
from lite.parts import outline, opening, band, panel, ringstrip, fin
from lime import walled
from ground import G, district, field, relief

GATES = dict(West=dict(at=(-162., -59.76), way=(-1., 0.)), Coldbrine=dict(at=(-74.4, -154.8), way=(0., -1.)), Quay=dict(at=(-13., -94.), way=(1., 0.)))
THICK = 2.15


def line():
    """Outer corners of the curtain, counter-clockwise."""
    main = field()[3]; p = sh.orient_polygons(Polygon(main.exterior).buffer(-.6, join_style=2).buffer(.6, join_style=2).simplify(.5)); return np.array(p.exterior.coords)[:-1]


def outside(p, n):
    import scene; q = np.array([p+n*o for o in (.5, 2.2)]); return float(max(scene.height(*q.T).min(), .4))


def banked(p, n, u):
    """The highest the ground stands against or just before a blind arch."""
    import scene; q = np.array([p+n*o+u*x for o in (.1, .8, 1.6) for x in (-1.9, 0, 1.9)]); return float(scene.height(*q.T).max())


def runs():
    """Stretches of wall between towers, with their crest and feet."""
    P = line(); out = []
    for i, a in enumerate(P):
        b = P[(i+1) % len(P)]; L = np.hypot(*(b-a))
        if L < 3: continue
        n = np.array([(b-a)[1], -(b-a)[0]])/L; t = np.linspace(.05, .95, 9)[:, None]; q = a+(b-a)*t
        zi = G(*(q-n*(THICK+.7)).T); zo = np.array([outside(v, n) for v in q]); out.append(dict(i=i, a=a, b=b, n=n, L=L, inner=float(zi.max()), low=float(zi.min()), foot=float(min(zo.min()-.8, zi.min()-1.)), crest=max(11.2, float(zi.max())+4.2)))
    return out


def fallen(m, F, holes, tint, key, y0, head=1.2, many=1., foot=True):
    """Where a great wall has lost its lime: along its foot, down its corners, under its painted band, and in broad falls that show the rubble core."""
    from shell import flake
    r = plan.rnd('lime', *key); taken = [sh.box(o[:, 0].min()-.5, o[:, 1].min(), o[:, 0].max()+.5, o[:, 1].max()+.5) for o in holes]; top = F.H-head
    if foot: t = r.uniform(1.1, 1.7); flake(m, F, 'foot', F.L/2, y0, F.L, t, holes, tint, u0=r.random())
    if F.L > 5 and r.random() < .6: t = r.uniform(.5, .9); w = F.L*r.uniform(.35, .7); flake(m, F, 'head', r.uniform(w/2, F.L-w/2), top-t, w, t, holes, tint, u0=r.random())
    for s in (0, 1):
        if r.random() < .75: t = min(r.uniform(3., 5.5), top-y0-1.5); w = t*.42; t > 1.5 and flake(m, F, ('corner1', 'corner2')[int(r.integers(2))], F.L-w/2 if s else w/2, y0+r.uniform(0, max(.1, (top-y0-t)*.6)), w, t, holes, tint, bool(s))
    high = top-y0 > 11          # a great height of lime falls in few and great sheets, not in many small spots of one size
    for i_ in range(max(1, round(F.L*(top-y0)/(74 if high else 38)*many))):
        for _ in range(12):
            j = int(r.integers(1, 5)); w, t = ((1.76, 1.08), (.96, 1.4), (.76, .68), (.76, .68))[j-1]; z = r.uniform(3., 4.6) if high and i_ % 3 == 0 else r.uniform(1.0, 2.6); w, t = w*z, t*z
            if F.L < w+.6 or top-y0 < t+1: continue
            s, y = r.uniform(w/2+.2, F.L-w/2-.2), y0+(top-y0-t)*r.uniform(.05, .95)**1.4; g = sh.box(s-w/2, y, s+w/2, y+t)
            if any(g.intersects(q) for q in taken): continue
            taken.append(g.buffer(.6)); flake(m, F, f'blob{j}', s, y, w, t, holes, tint, bool(r.random() < .5)); break


def skirt(m, F, s0, s1, top, e=.20, foot=0., ends=True):
    """The stone foot of a limed wall: dressed courses that lean out to the ground, and a sloped head that throws the rain off."""
    k = TILE['ashlar']; warm = np.array([1, .97, .9]); low = foot+.45*(top-foot)
    for y0, y1, a, b, c, d in ((foot, low, e+.16, e+.07, .46, .74), (low, top, e+.07, e, .74, .95)): m.quad('ashlar', F.at(s0-a, y0, a), F.at(s1+a, y0, a), F.at(s1+b, y1, b), F.at(s0-b, y1, b), [((s0-a)/k, y0/k), ((s1+a)/k, y0/k), ((s1+b)/k, y1/k), ((s0-b)/k, y1/k)], np.array([c, c, d, d])[:, None]*warm)
    m.quad('ashlar', F.at(s0-e, top, e), F.at(s1+e, top, e), F.at(s1, top+.17, -.01), F.at(s0, top+.17, -.01), [(s0/k, .02), (s1/k, .02), (s1/k, .13), (s0/k, .13)], 1.02)
    for s, g in ((s0, -1), (s1, 1)) if ends else (): q = [F.at(s+g*(e+.16), foot, 0), F.at(s+g*(e+.16), foot, e+.16), F.at(s+g*e, top, e), F.at(s+g*e, top, 0)]; m.quad('ashlar', *(q if g > 0 else q[::-1]), None, .7)


def course(m, F, y, e=.17, h=.26):
    """A stone ledge along a high wall: it breaks the height, throws a line of shadow and carries the masons' scaffold."""
    k = TILE['ashlar']; a, b = 0, F.L; U = lambda v0, v1: [(a/k, v0), (b/k, v0), (b/k, v1), (a/k, v1)]
    m.quad('ashlar', F.at(a, y-.10, 0), F.at(b, y-.10, 0), F.at(b, y, e), F.at(a, y, e), U(0, .07), [.40, .40, .62, .62]); m.quad('ashlar', F.at(a, y, e), F.at(b, y, e), F.at(b, y+h, e), F.at(a, y+h, e), U(.10, .10+h/k), 1.); m.quad('ashlar', F.at(a, y+h, e), F.at(b, y+h, e), F.at(b, y+h+.14, 0), F.at(a, y+h+.14, 0), U(.3, .37), 1.06)


def pier(m, F, s, w, base, h, y0):
    """A battered pier: a stone foot, limed above, and a stone cap that throws the rain off."""
    d = lambda y: base+(.18-base)*y/h; half = lambda y: w*(.5-.14*y/h); lap = y0+.75
    for a, b, k, e, c in ((0, lap, 'ashlar', .09, (.55, .92)), (lap, h, 'plaster', 0., (.74, .98))):
        A = [F.at(s+g*(half(y)+e), y, x) for y in (a, b) for g, x in ((-1, 0), (-1, d(y)+e), (1, d(y)+e), (1, 0))]
        for i in range(3): m.quad(k, A[i], A[i+1], A[i+5], A[i+4], [((0, d(a), d(a)+w, 2*d(a)+w)[j]/TILE[k], y/TILE[k]) for j, y in ((i, a), (i+1, a), (i+1, b), (i, b))], np.array([c[0], c[0], c[1], c[1]])*(1. if i == 1 else .86))
        if e: B = [F.at(s+g*(half(b)), b+.10, x) for g, x in ((-1, 0), (-1, d(b)), (1, d(b)), (1, 0))]; [m.quad(k, A[4+i], A[5+i], B[i+1], B[i], None, 1.) for i in range(3)]
    for y, e, t in ((h, .12, .24),):          # the cap: a slab, then a slope back to the wall
        x = d(y)+e; q = [F.at(s+g*(half(y)+e), y+v, u) for v in (0, t) for g, u in ((-1, 0), (-1, x), (1, x), (1, 0))]; [m.quad('ashlar', q[i], q[i+1], q[i+5], q[i+4], None, .9) for i in range(3)]; m.quad('ashlar', q[0], q[3], q[2], q[1], None, .45); r = [F.at(s+g*half(y), y+t+.42, 0) for g in (-1, 1)]; m.quad('ashlar', q[5], q[6], r[1], r[0], None, 1.); [m.tris('ashlar', np.array([v]), np.zeros((1, 3, 2))+[[0, 0], [.1, 0], [.05, .15]], .8) for v in ([q[4], q[5], r[0]], [q[6], q[7], r[1]])]


def run(r, coarse=False):
    m = Mesh(); a, b, n, L = r['a'], r['b'], r['n'], r['L']; f0, top = r['foot'], r['crest']; H = top-f0; lean = .10*min(H, 14); k = TILE['trim']
    F = Face([*a, f0], [*b, f0], [*(a-n*lean*.8), top], [*(b-n*lean*.8), top]); tint = lambda P: np.interp(P[:, 2], [f0, f0+1.2, f0+3.5, top-1, top], [.5, .62, .93, 1, .9])[:, None]*np.array([1, .96, .88])
    # Blind arches: a recessed arcade every nine metres.
    bays = int((L-5)/6.2)
    ground = max(outside(a+(b-a)*t, n) for t in (.2, .5, .8)); y0 = max(1.0, ground-f0+.3)

    def front(m, dry):
        holes = []; piers = []
        for j in range(bays):
            s = L/2+(j-(bays-1)/2)*6.2
            if (r['i']+j) % 2 == 0 and H-y0 > 7 and not (dry and banked(a+(b-a)*(s/L), n, (b-a)/L) >= f0+y0+.05):          # a blocked arch with its foot under the bank reads as sunk
                o = outline('round', s, y0, 3.6, 4.4, 4); holes.append(o); opening(m, F, o, .8, 'ashlar', rect=lambda uv: uv*[3.6/TILE['ashlar'], 4.4/TILE['ashlar']], backmat='ashlar', inner=.6, col=.72); band(m, F, o, .35, .1, 'ashlar', (0, .12))
            else: pier(m, F, s+1.6, 1.3, 1.0, H-1.75, y0); piers.append(s+1.6)
        walled(m, F, 'plaster', holes, tint=tint, foot=y0-.35)
        base = y0+.95; cuts = sorted((float(o[:, 0].min())-.36, float(o[:, 0].max())+.36) for o in holes); at = 0.
        for a_, b_ in [*cuts, (L, L)]: a_-at > .5 and skirt(m, F, at, a_, base); at = b_
        high = H-y0 > 13; high and course(m, F, y0+.56*(H-y0))
        if not coarse: fallen(m, F, holes, tint, ('run', r['i'], f'{L:.0f}'), base+.10, 1.3)
        return holes, piers
    new, was = Mesh(), Mesh(); holes, piers = front(new, True); old, _ = front(was, False)          # the goods along the wall were set down with every arch open to the ground (scene.fitted)
    if len(old) == len(holes): m.add(new)
    else: [m.parts.setdefault(k_+e, []).extend(rows) for q, e in ((was, '-'), (new, '+')) for k_, rows in q.parts.items()]
    A, B = a-n*lean*.8, b-n*lean*.8; ia, ib = a-n*THICK, b-n*THICK; walk = top-1.15
    def bar(p, q, z0, z1, d, st):
        o = n*d; v0, v1 = TRIM[st][:2]; u = L/k; m.quad('trim', [*(p+o), z0], [*(q+o), z0], [*(q+o), z1], [*(p+o), z1], [(0, v0), (u, v0), (u, v1), (0, v1)]); m.quad('trim', [*(p+o), z1], [*(q+o), z1], [*q, z1], [*p, z1], [(0, v1-.02), (u, v1-.02), (u, v1), (0, v1)]); m.quad('trim', [*p, z0], [*q, z0], [*(q+o), z0], [*(p+o), z0], [(0, v0), (u, v0), (u, v0+.02), (0, v0+.02)], .5)
    bar(A, B, top-.45, top-.02, .12, 'wine'); bar(A, B, top-.95, top-.55, .06, 'blue')
    w = .55; m.quad('trim', [*A, top], [*B, top], [*(B-n*w), top], [*(A-n*w), top], [(0, .39), (L/k, .39), (L/k, .49), (0, .49)])
    m.quad('plaster', [*(B-n*w), walk], [*(A-n*w), walk], [*(A-n*w), top], [*(B-n*w), top], None, .75); m.quad('ashlar', [*(A-n*w), walk], [*(B-n*w), walk], [*ib, walk], [*ia, walk], None, .9)
    zi = r['low']-.6; inner(m, r, Face([*ib, zi], [*ia, zi], [*ib, walk], [*ia, walk]), r['inner']-zi)
    # A smooth banded parapet inside and out; the fort alone has battlements. Banners between the arches.
    m.quad('trim', [*(ib+n*.3), walk+.62], [*(ia+n*.3), walk+.62], [*ia, walk+.62], [*ib, walk+.62], [(0, .5625), (L/k, .5625), (L/k, .6875), (0, .6875)]); m.quad('plaster', [*(ia+n*.3), walk], [*(ib+n*.3), walk], [*(ib+n*.3), walk+.62], [*(ia+n*.3), walk+.62], None, .85); m.quad('plaster', [*ib, walk-.02], [*ia, walk-.02], [*ia, walk+.62], [*ib, walk+.62], None, .95)
    if L > 9 and r['i'] % 2 == 0:
        for q in (.5,) if L < 16 else (.3, .7):
            q = min(np.arange(1.2, L-1.2, .1), key=lambda s: abs(s-L*q)+99*(any(abs(s-c) < 1.5 for c in piers) or any(o[:, 0].min()-1. < s < o[:, 0].max()+1. for o in holes)))/L          # clear of the piers, which stand further out than a cloth hangs, and of the blocked arches
            m.quad('cloth', F.at(L*q-.55, H-5.2, .2), F.at(L*q+.55, H-5.2, .2), F.at(L*q+.55, H-1.2, .2), F.at(L*q-.55, H-1.2, .2), cell(skins.CLOTH['banner'], [(0, 0), (1, 0), (1, 1), (0, 1)]))
    d = (A+B)/2-n*(THICK-lean*.8)/2; m.solid((*((a+b)/2-n*THICK/2), (f0+walk)/2), (L, THICK, walk-f0), math.atan2(*(b-a)[::-1])); m.solid((*((A+B)/2-n*.28), top-.3), (L, .55, 2.2), math.atan2(*(b-a)[::-1]))
    return m


def inner(m, r, F, y0):
    """The town side of the wall: shallow blind bays between buttresses, a painted frieze under the walk."""
    n = max(1, int(F.L/4.4)); holes = []; w = F.L/n
    for j in range(n):
        s = (j+.5)*w; t = min(3.6, F.H-y0-2.4)
        if w > 3.4 and t > 1.9 and (r['i']+j) % 3: o = outline('pointed', s, y0+.6, 1.9, t, 5); holes.append(o); opening(m, F, o, .16, 'plaster', backmat='plaster', rect=lambda uv: uv*[.5, .9], col=.85, inner=.75); band(m, F, o, .24, .07, 'ashlar', (0, .08), skipbase=False)
    warm = np.array([1, .96, .88]); walled(m, F, 'plaster', holes, (y0+.5, y0+1.4, y0+2.8, F.H-1.), foot=y0-.2, tint=lambda P: np.interp(P[:, 2]-F.bl[2], [0, y0, y0+1.4, y0+3, F.H-1, F.H], [.5, .56, .84, .98, 1., .8])[:, None]*warm)
    for j in range(1, n): fin(m, F, j*w, .8, .30, 0, F.H-1.1, .08, col=np.array([.58, .58, .98, .98])[:, None]*warm)
    a, b = TRIM['wine'][:2]; m.quad('trim', F.at(0, F.H-.62, .09), F.at(F.L, F.H-.62, .09), F.at(F.L, F.H-.16, .09), F.at(0, F.H-.16, .09), [(0, a), (F.L/4, a), (F.L/4, b), (0, b)]); m.quad('trim', F.at(0, F.H-.16, .09), F.at(F.L, F.H-.16, .09), F.at(F.L, F.H-.16), F.at(0, F.H-.16), [(0, b-.02), (F.L/4, b-.02), (F.L/4, b), (0, b)])


def pylon(w, d, H, taper=.68, foot=0., arch=None, through=False, wings=False, glyph=True, cap=1., sole=True):
    """The city's signature: a tapering lime pylon with painted crown. Local frame, front to -y, base at z=0."""
    m = Mesh(); P = np.array([(-w/2, -d/2), (w/2, -d/2), (w/2, d/2), (-w/2, d/2)]); body = H-1.5*cap; T = P*taper
    tint = lambda Q: np.interp(Q[:, 2], [-foot, .5, 3.5, body-1, body], [.5, .66, .95, 1, .9])[:, None]*np.array([1, .96, .88])
    for i in range(4):
        F = Face([*P[i], -foot], [*P[(i+1) % 4], -foot], [*T[i], body], [*T[(i+1) % 4], body]); holes = []
        if arch and i in (0, 2) and (through or i == 0):
            aw, ah = arch; prev = None
            # Three nested orders step the wall back to the passage.
            for q, dep in ((1.5, .55), (1.25, .55), (1., .5 if not through else None)):
                o = outline('pointed', F.L/2, foot, aw*q, ah*(1+(q-1)*.75), 6)
                if prev is None: holes.append(o)
                else:
                    base = prev[1]; G2 = Shift(F, -base); ring(m, G2, prev[0], o)
                if dep is not None:
                    G2 = Shift(F, -(prev[1] if prev else 0)); opening(m, G2, o, dep, 'plaster', back=False if (through or q > 1) else True, backmat='openings', rect=lambda uv: cell(OPEN['dark'], uv), col=.9, inner=.7)
                prev = (o, (prev[1] if prev else 0)+(dep or 0))
            band(m, F, holes[0], .32, .12, 'trim', TRIM['gold'][:2])
            if through and i == 0: thru = (F, prev)
            if through and i == 2:
                (A, pa), (B, pb) = thru, (F, prev); oa, ob = pa[0], pb[0]; n = len(oa); X, Y = A.at(oa[:, 0], oa[:, 1], -pa[1]), B.at(B.L-ob[:, 0], ob[:, 1], -pb[1])[:]
                X2 = B.at(2*(B.L/2)-oa[:, 0]+(A.L-B.L)/2, oa[:, 1], -pb[1]); k = TILE['plaster']; dist = np.linalg.norm(X-X2, axis=1).mean(); run_ = 0
                for u in range(1, n):
                    v = (u+1) % n; dd = math.dist(oa[u], oa[v]); m.quad('plaster', X[u], X[v], X2[v], X2[u], [(run_/k, 0), ((run_+dd)/k, 0), ((run_+dd)/k, dist/k), (run_/k, dist/k)], .62); run_ += dd
        elif H > 7:
            for y in (.45, .68):
                if body*y > 2.5: o = outline('pointed', F.L/2, foot+body*y, .5, 1.3, 2); holes.append(o); opening(m, F, o, .3, 'plaster', rect=lambda uv: cell(OPEN['win_amber'], uv))
        walled(m, F, 'plaster', holes, tint=tint, foot=foot+.2)
        if H > 7:
            low = foot+(1.25 if arch else 2.6); cut = [q for o in holes[:1] if arch and i in (0, 2) and (through or i == 0) for q in (float(o[:, 0].min())-.72, float(o[:, 0].max())+.72)]; e = [0., *cut, F.L]
            if sole: [skirt(m, F, a_, b_, low, ends=bool(cut)) for a_, b_ in zip(e[::2], e[1::2])]          # a dressed foot, but not where the tower stands on a terrace no wider than itself
            fallen(m, F, holes, tint, ('pylon', i, f'{w:.1f}', f'{H:.1f}'), low+.12, 1.1*cap, .9, foot=not cut)
        if glyph:
            y = foot+body*.86
            for dx in (-1, 0, 1):
                s = F.L/2+dx*w*.1; g = w*.034; up = dx == 0
                q = [(s-g, y), (s+g, y), (s, y+2*g)] if up else [(s-g, y+2*g), (s, y), (s+g, y+2*g)]
                m.poly('trim', F.at(*np.array(q).T, .015), [(0, .02), (.1, .02), (.05, .1)], .8)
    # Crown: wine frieze, glyph frieze, coping, corner horns.
    z = body; ringstrip(m, inset(T, .02), z-.95*cap, z-.5*cap, .06, 'trim', TRIM['blue'][:2]); ringstrip(m, T, z-.42*cap, z, .16, 'trim', TRIM['wine'][:2])
    Q = inset(T, .05); up = inset(T, .12)
    for i in range(4):
        j = (i+1) % 4; m.quad('plaster', [*Q[i], z], [*Q[j], z], [*up[j], z+.8*cap], [*up[i], z+.8*cap], None, .97)
    ringstrip(m, up, z+.8*cap, z+1.05*cap, .14, 'trim', TRIM['blue'][:2]); m.poly('ashlar', np.column_stack((up, np.full(4, z+1.05*cap))), None, .85)
    for q in inset(up, .12): m.box('trim', [*q, z+1.05*cap], (.62*cap, .62*cap, .45*cap), 0, 1., .8, 'b', [(0, .02), (.15, .02), (.15, .11), (0, .11)])
    if wings: m.add(crest(w*taper*1.35), (0, 0, z+1.05*cap))
    return m


class Shift(Face):
    """The same face pushed out by a fixed distance."""
    def __init__(self, f, d): self.f, self.d = f, d; self.L, self.H, self.n, self.out, self.u0, self.bl = f.L, f.H, f.n, f.out, f.u0, f.bl
    def at(self, s, h, d=0.): return self.f.at(s, h, np.asarray(d)+self.d)


def ring(m, F, a, b):
    """Flat ring between two outlines with the same count, both standing on the base."""
    A, B = F.at(a[:, 0], a[:, 1]), F.at(b[:, 0], b[:, 1]); n = len(a); ua, ub = F.uv(*a.T, 'plaster'), F.uv(*b.T, 'plaster')
    for i in range(1, n): j = (i+1) % n; m.quad('plaster', B[i], A[i], A[j], B[j], [ub[i], ua[i], ua[j], ub[j]], .82)


def crest(span):
    """Gilded wings: the palace's and gates' finial. Four feathers each side of a turned head, each a blade with a ridge down it, thin at its edges, swept up to a rounded tip."""
    m = Mesh(); s = span/2; t = .16*max(1, span/5); m.lathe('gilt', (0, 0, -.04*s), [(.20*s, 0), (.21*s, .07*s), (.13*s, .13*s), (.17*s, .28*s), (.14*s, .42*s), (.05*s, .54*s), (.0, .74*s)], 8)
    T = np.array([0, .3, .6, .82, 1.]); wide = np.array([.62, 1., .92, .66, .10])
    for g in (-1, 1):
        for x1, z0, z1, b, y in ((1., .27, .74, .095, 0.), (.86, .19, .50, .085, .30), (.70, .11, .30, .075, -.30), (.52, .04, .14, .065, 0.)):
            C = np.stack([(.06+(x1-.06)*T), z0+(z1-z0)*T**1.9], 1)*s; d = np.gradient(C, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); n = np.stack([-d[:, 1], d[:, 0]], 1); h = (b*wide*s)[:, None]; th = t*.62*(1-.55*T)
            up, lo, mid = C+n*h, C-n*h, C+n*h*.15; P = np.array([[(g*up[i, 0], y*t, up[i, 1]), (g*mid[i, 0], y*t-th[i], mid[i, 1]), (g*lo[i, 0], y*t, lo[i, 1]), (g*mid[i, 0], y*t+th[i], mid[i, 1]), (g*up[i, 0], y*t, up[i, 1])] for i in range(5)])
            m.grid('gilt', P, np.stack(np.broadcast_arrays(np.linspace(0, .5, 5)[None], (C[:, 0]/2)[:, None]), -1), np.array([1.1, .92, .6, .8, 1.1])[None]*np.ones((5, 1)), False, g > 0)
    return m


def build():
    out = {}; refs = []; P = line(); R = runs(); by = {r['i']: r for r in R}; n = len(P); gates = {k: np.array(v['at']) for k, v in GATES.items()}
    for r in R:
        # Leave the gate's own width open.
        cut = [(k, float(np.clip((g-r['a']) @ (r['b']-r['a'])/r['L']**2, 0, 1))) for k, g in gates.items()]; cut = [t for k, t in cut if np.hypot(*(r['a']+(r['b']-r['a'])*t-gates[k])) < 3.4]
        spans = [(0., 1.)]
        for t in cut:
            g = 5.4/r['L']; spans = [q for a, b in spans for q in ((a, min(b, t-g)), (max(a, t+g), b)) if q[1]-q[0] > 1.2/r['L']]
        for j, (a, b) in enumerate(spans): s = dict(r, a=r['a']+(r['b']-r['a'])*a, b=r['a']+(r['b']-r['a'])*b, L=r['L']*(b-a)); out[f"Curtain{r['i']:02d}{'ab'[j]}"] = run(s)
    kinds = {}
    for i, p in enumerate(P):
        if min(np.hypot(*(p-g)) for g in gates.values()) < 7.5: continue
        a, b = by.get(i-1 if i else n-1), by.get(i); c = [x for x in (a, b) if x]
        if not c: continue
        crest_ = max(x['crest'] for x in c); foot = min(x['foot'] for x in c)-.4; H = float(math.ceil(crest_+3.4-foot)); no = sum(x['n'] for x in c); no = no/np.hypot(*no); name = f'WallPylon{int(H*10)}'
        if name not in out: out[name] = pylon(6.4, 6.0, H, .70); out[name].solid((0, 0, H/2), (5.6, 5.2, H))
        q = p-no*1.6; refs.append((name, (*q, foot), math.atan2(no[1], no[0])+math.pi/2, 1.))
    for k, g in GATES.items():
        z = float(G(*(gates[k]-np.array(g['way'])*2))); w = np.array(g['way'])
        if 'GreatGate' not in out:
            m = pylon(13.2, 7.4, 17.5, .62, 1.6, arch=(4.6, 7.4), through=True, wings=False, cap=1.25)
            for s in (-1, 1): m.solid((s*4.3, 0, 3), (3.9, 7.0, 9)); 
            m.solid((0, 0, 11.5), (8.5, 5, 6)); out['GreatGate'] = m
        refs.append(('GreatGate', (*(gates[k]-w*1.2), z), math.atan2(w[1], w[0])+math.pi/2, 1.))
        side = np.array([-w[1], w[0]])
        for s in (-1, 1): refs.append(('FireBowl', (*(gates[k]+w*3.2+side*s*4.3), z), 0., 1.2))
    return out, refs


if __name__ == '__main__':
    o, r = build(); print({k: v.count for k, v in o.items()}, len(r))
