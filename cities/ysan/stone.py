"""How the giant's and the head's stones look: which came back from the sea, which are new cut, and where the hide is carved."""
import math

import numpy as np

import form
import giant
import head
from works import lamp
from bands import row
from stock import RUBBLE, BAND, SCALE, SEA, STONE, block, mesh, rand, tone as plain

LEVELS = [-1.4, .02, 1.3, 2.55, 3.8, 5.02, 6.3, 7.55, 8.8, 10.1, 11.4, 12.7, 13.95, 15.2, 16.4, 17.6, 18.8, 19.95, 21.1, 22.0, 23.2, 24.9]
HEADS = [-1.2, .12, 1.0, 2.0, 2.98, 3.95, 4.93, 5.9, 6.85, 7.8, 8.6, 10.]
OLD = np.array([.92, .90, .84])


def noise(P, k=1., s=0.):
    x, y, z = np.asarray(P, float).T*k
    return (np.sin(.71*x+1.13*z+s)+np.sin(.93*y-.57*z+1.7*s)+np.sin(.37*x-.61*y+.83*z+2.3+s))/3


# the hide's rows run along a limb and lap towards its end: zone -> (from, to, which way is up, reach round it)
ZONES = dict(back=((0, -3, 22), (0, -3, 0), (0, -1, 0)), thighL=((-5.3, -.6, 4.3), (-6.6, 9.8, 11.7), (0, 0, 1)), thighR=((5.3, -.6, 4.3), (6.6, 9.8, 11.7), (0, 0, 1)),
             shinL=((-6.6, 10.6, 13), (-6.5, 11.4, 0), (0, 1, 0)), shinR=((6.6, 10.6, 13), (6.5, 11.4, 0), (0, 1, 0)),
             upper=(giant.SHO*(-1, 1, 1), giant.ELBOW, (0, 0, 1)), fore=(giant.ELBOW, giant.WRIST, (0, 1, 0)), stump=(giant.SHO, giant.SHO+(1., 2.9, -4.6), (0, 1, 0)), rest=(*giant.REST, (0, 0, 1)))


SIZE = dict(back=1.2, thighL=1.1, thighR=1.1, shinL=1.1, shinR=1.1, upper=1.1, fore=1.0, stump=1.1, rest=1.0)       # one size of scale on every limb, so that they read as one body and the stair and its plinth as masonry


def hide(zone, R=2.55):
    """uv(points, normals) round an axis: across the rows, and along them."""
    a, b, up = (np.asarray(v, float) for v in ZONES[zone])
    f = form.unit(b-a)
    s = form.unit(np.cross(f, up))
    q = np.cross(s, f)

    def uv(P, N):
        d = P-a
        t = np.arctan2(d @ s, d @ q)
        return np.stack([t*R/4, -(d @ f)/4], 1)/SIZE.get(zone, 1.)
    return uv


def tail_line(n=6):
    """The tail's middle line, rounded, so that the hide runs on round a bend and is never drawn out into stripes."""
    Q = np.array(giant.TAIL)[:, :3]
    Q = np.vstack([2*Q[0]-Q[1], Q, 2*Q[-1]-Q[-2]])
    t = np.arange(n)[:, None]/n
    P = [.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t**2+(3*b-a-3*c+d)*t**3) for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:])]
    return np.vstack([*P, Q[-2]])


def tail_uv(P, N):
    pts = tail_line()
    f = form.unit(np.gradient(pts, axis=0))
    run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    d = np.linalg.norm(P[:, None]-pts[None], axis=2)
    w = 1/(d+.02)**6       # shared among the nearest points of the line
    w /= w.sum(1, keepdims=True)
    along = ((run+((P[:, None]-pts[None])*f).sum(2).clip(-1., 1.))*w).sum(1)
    c, g = w @ pts, form.unit(w @ f)
    s = form.unit(np.cross(g, [0, 0, 1.]))
    a = np.arctan2(((P-c)*s).sum(1), P[:, 2]-c[:, 2]*.6)
    a = a[0]+(a-a[0]+math.pi) % math.tau-math.pi       # one stone never straddles the seam
    return np.stack([a*1.4/4*1.6, -along/4], 1)


def part(c):
    c = c[None]
    d = dict(trunk=np.minimum(giant.trunk(c), giant.nape(c)), rest=giant.rest(c), legL=giant.leg(c, -1), legR=giant.leg(c, 1), arm=giant.arm(c), hand=giant.hand(c), stump=giant.stump(c), tail=giant.tail(c), spine=giant.spines(c), lap=np.minimum(giant.lap(c), giant.stairs(c)))
    if c[0, 2] > 17.6 and d["lap"][0] < .3:
        return "trunk"
    return min(d, key=lambda k: d[k][0])


def weed(z):
    """How the sea has left old stone: furred and dark to a height, then drying."""
    return np.interp(z, [-1, 1.2, 5.5, 12, 22], [.62, .72, .86, .97, 1.])


def tone(ch, new, z):
    g = ch.uniform(.80, 1.)
    if new:
        return np.array([1., ch.uniform(.965, 1.), ch.uniform(.90, .98)])*g*.98
    k = weed(z)
    return OLD*g*np.array([k, k**.72, k**1.05])


def rain(P, N):
    """Rain on old stone: dark runs down its walls, thinner pale ones of lime between them, straight down whatever way a stone lies; the tops greener."""
    x, y, z = np.asarray(P, float).T
    u = x*.8+y*.7
    w = np.sin(2.3*u)+np.sin(4.7*u+1.3)
    far = .5+.5*np.sin(.42*z+1.7*np.sin(.6*u))
    side = np.clip(1.2-1.6*np.abs(N[:, 2]), 0, 1)
    k = 1-.62*np.clip(w-.2, 0, 1)*(.35+.65*far)*side+.75*np.clip(-w-.6, 0, 1)*(1.1-far)*side
    top = np.clip(1.6*N[:, 2]-.7, 0, 1)*np.interp(z, [0, 12, 22], [1., .8, .3])
    return k[:, None]*(1-top[:, None]*np.array([.24, .06, .30]))


def new_giant(c, ch):
    """The mending: scattered low down, more of it high up and by the unfinished side, in drifts."""
    x, y, z = c
    p = np.interp(z, [0, 6, 13, 19, 22], [.05, .12, .24, .44, .62])+.30*max(0, noise(c[None], .55)[0])+(.22 if x > 5 and z > 10 else 0)
    return ch.random() < p*(.35+1.5*max(0, noise(c[None], .9, 2.)[0]+.35))


def giant_paint(k, site, c, n, ch):
    q = part(c)
    new = new_giant(c, ch)
    col = tone(ch, new, c[2])
    look = dict(mat=STONE if new else SEA, col=col*(1. if new else 1.12), out=ch.uniform(.035, .10) if new and q not in ("lap", "hand") and n[2] < .5 else .01*new, part=q)       # a mended stone is left standing proud, to be dressed when all are in
    if q == "lap":       # the stair and its plinth: smooth squared stone, paler and warmer than the hide
        look["col"] = np.array([1., .93, .78])*ch.uniform(.78, .92)*(1. if new else 1.1)
    zone = None
    if q == "trunk" and not new and n[1] > .35 and 4.5 < c[2] < 19.5 and abs(c[0]) < 5.6:       # the belly's plates were always the pale stone: they part the body from the knees before it
        look.update(mat=STONE, col=np.array([.90, .83, .62])*ch.uniform(.70, .84))
    if q == "trunk" and n[1] < .15 and c[1] < -2.2 and c[2] < 18.4 and abs(n[2]) < .7:
        zone = "back"
    elif q in ("legL", "legR"):
        s = -1 if q == "legL" else 1
        if c[2] > 4.6 and c[1] < 8.6 and (n[0]*s > .35 or n[2] > .55) and abs(c[0]) > 4.6:
            zone = "thigh"+q[-1]
        elif c[1] >= 8.6 and c[2] > 3.2 and (n[1] > .3 or n[0]*s > .5):
            zone = "shin"+q[-1]
    elif q == "arm":
        if c[1] < 7.0 and c[2] > 13 and (n[2] > .2 or n[0] < -.4):
            zone = "upper"
        elif c[2] < 13.4:
            zone = "fore"
    elif q == "rest" and n[2] > -.6:
        zone = "rest"
    elif q == "stump" and (n[0] > .3 or n[2] > .5 or n[1] < -.4):
        zone = "stump"
    if q == "hand" and c[2] > 1.0 and (n[:2] @ (np.array(giant.PALM[:2])-c[:2]) < 0 or n[2] > .6):       # hide on the backs of the fingers, bare stone on the palm's side
        def uv(P, N):
            u = P[:, 1] if abs(n[0]) > abs(n[1]) else P[:, 0]
            return np.stack([u, P[:, 2]+(P[:, 1]*.6 if n[2] > .6 else 0)], 1)/2.1
        look.update(mat=SCALE, uv=uv)
    elif q == "tail" and (n[2] > -.1):
        look.update(mat=SCALE, uv=tail_uv)
    elif zone:
        look.update(mat=SCALE, uv=hide(zone))
    if look["mat"] == SCALE:
        look["col"] = col if new else col*np.array([.60, .61, .54])
        look["out"] = look["out"]*.6 if new else 0.
    return look


def new_head(c, ch):
    if .8 < c[1] < 7.6 and 2.2 < c[2] < 3.9 and abs(c[0]) < 2.2:       # the carved roof of the mouth is the old one
        return False
    return ch.random() < .10+.35*max(0, noise(c[None], .8, 4.)[0])


def hollow(P):
    """The empty eye's hole and the hollow round it: plain dressed stone, so that the hide outside ends whole at the kerb and is not sliced on the way in."""
    bed = head.ball(P*[-1, 1, 1], head.EYE+(.75, .1, 0), (2.7, 2.9, 2.7))
    return (P[:, 0] < -.4) & (np.minimum(head.socket(P), bed-.06) < .36)


def unstretched(m, most=2.2):
    """Every face whose picture is drawn out or squeezed to nothing is papered again square to itself, at the sheet's own size."""
    for mat, rows in m.parts.items():
        if mat not in (SEA, STONE, SCALE, RUBBLE):
            continue
        for i, (P, UV, *rest) in enumerate(rows):
            T, U = np.asarray(P, float).reshape(-1, 3, 3), np.array(UV, float).reshape(-1, 3, 2)
            a, b = T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]
            n = np.cross(a, b)
            big = np.linalg.norm(n, axis=1)
            x = a/np.maximum(np.linalg.norm(a, axis=1), 1e-9)[:, None]
            y = np.cross(n/np.maximum(big, 1e-12)[:, None], x)
            E = np.stack([np.stack([(a*x).sum(1), (a*y).sum(1)], 1), np.stack([(b*x).sum(1), (b*y).sum(1)], 1)], 1)
            J = np.linalg.pinv(E) @ np.stack([U[:, 1]-U[:, 0], U[:, 2]-U[:, 0]], 1)
            k = np.linalg.svd(J, compute_uv=False)
            for j in np.flatnonzero((k[:, 0] > most*np.maximum(k[:, 1], 1e-9)) & (big > 2e-4)):
                U[j] = mesh.planar(T[j], mat, n[j]/big[j])+(U[j].mean(0)-mesh.planar(T[j], mat, n[j]/big[j]).mean(0))
            C_, N = rest       # and a corner whose shading leans far off its own face is brought back, or the face lies black in full light
            N = np.array(N, float).reshape(-1, 3, 3)
            f = (n/np.maximum(big, 1e-12)[:, None])[:, None]
            N = np.where((N*f).sum(2, keepdims=True) < .7, form.unit(f+N*.5), N)
            rows[i] = (P, U.reshape(np.shape(UV)).astype(np.asarray(UV).dtype), C_, N.reshape(np.shape(rest[1])).astype(np.asarray(rest[1]).dtype))


def head_paint(k, site, c, n, ch):
    p = c[None]
    new = new_head(c, ch) and not (n[2] > .5 and c[2] < 1.4 and head.room(p)[0] < .3) and not hollow(p)[0]       # no fresh stone in the mouth's floor or in the empty eye: one pale slab among the dark ones looked dropped there
    col = tone(ch, new, c[2]*1.6)
    look = dict(mat=STONE if new else SEA, col=col*(1. if new else 1.12), out=.01 if new else 0.)
    side = 1 if c[0] >= 0 else -1
    if c[1] < -7.4 and head.bony(p)[0] > .15:       # the break: each stone stands out or back as it tore, pale where it is fresh
        look.update(out=ch.uniform(-.08, .22), col=col*ch.uniform(.85, 1.35))
    if (c[1] < .2 or (c[1] < 7.9 and c[2] > 4.25)) and c[1] > -7.9 and head.room(p)[0] > .4 and head.bony(p)[0] > .12 and not hollow(p)[0]:       # the hide of the skull and cheeks, lapping back and down
        def uv(P, N):
            u = P[:, 0] if abs(n[1]) > .6 else P[:, 1] if abs(n[2]) < .6 else P[:, 0]
            v = P[:, 1] if abs(n[2]) >= .6 else P[:, 2]+P[:, 1]*(.25 if abs(n[1]) <= .6 else 0)
            return np.stack([u, v], 1)/float(np.interp(c[1], [-4, 1, 7.5], [3.6, 2.8, 1.6]))       # great scales on the neck's side, small ones to the lips
        look.update(mat=SCALE, col=(col if new else col*np.array([.60, .61, .54])), out=0., uv=uv)
    return look


def giant_pieces(faces=3500):
    out = {k: mesh.Mesh() for k in ("GiantTrunk", "GiantLegs", "GiantArm", "GiantTail")}
    where = dict(trunk="GiantTrunk", spine="GiantTrunk", stump="GiantTrunk", lap="GiantLegs", rest="GiantLegs", legL="GiantLegs", legR="GiantLegs", arm="GiantArm", hand="GiantArm", tail="GiantTail")
    note = {}

    class Split:
        def tris(self, mat, *a):
            out[self.to].tris(mat, *a)
    M = Split()

    def paint(k, site, c, n, ch):
        q = giant_paint(k, site, c, n, ch)
        M.to = where[q["part"]]
        return q
    hid = lambda k, c, n, ch: c[2] < -.5 or (c[2] < .1 and n[2] < -.6) or (n[2] > .45 and giant.NECK-.34 < c[2] < giant.NECK+.25 and abs(c[0]) < 4.2 and giant.nape(c[None])[0] > .06)       # the top of the neck is laid by itself: giant.rim
    form.built(M, giant.whole, (-15.6, -14, -1.4), (19.5, 19, 25.2), .27, LEVELS, faces=faces, length=2.0, seed=7, paint=paint, note=note, flat_within=.13, drop=hid)
    form.built(M, giant.fist, (-26, 1.5, -1.4), (-9.2, 17, 8), .17, LEVELS, faces=1900, length=1.75, seed=8, paint=paint, flat_within=.08, drop=lambda k, c, n, ch: hid(k, c, n, ch) or (n[2] > .8 and 3.7 < c[2] < 3.9 and c[0] > -14))
    # the dark skin behind the joints lies close under the stones, or the sky shows past their edges; the hand's own is finer, for the fingers
    B = np.concatenate([form.skin(lambda P: giant.mass(P)+.17, (-15.6, -14, -1.4), (19.5, 19, 25.2), .27, 2050),
                        form.skin(lambda P: giant.fist(P)+.11, (-26, 1.5, -1.4), (-9.2, 17, 8), .15, 850)])
    for name, on in (("GiantTrunk", lambda c: (c[:, 1] < 2.0) & (abs(c[:, 0]) < 10.5) & (c[:, 2] > 4)), ("GiantArm", lambda c: c[:, 0] < -9.2)):
        T = B[on(B.mean(1))]
        out[name].tris(SEA, T, mesh.planar(T.reshape(-1, 3), SEA, np.array([0, 1., 0])), .14)
    T = B[~((B.mean(1)[:, 1] < 2.0) & (abs(B.mean(1)[:, 0]) < 10.5) & (B.mean(1)[:, 2] > 4)) & (B.mean(1)[:, 0] >= -9.2)]
    out["GiantLegs"].tris(SEA, T, mesh.planar(T.reshape(-1, 3), SEA, np.array([0, 1., 0])), .14)
    for m in out.values():
        m.shade(rain)
    E, W = giant.ELBOW, giant.WRIST       # the carved rings: one on the finished arm, one under each knee, each with a stone or two gone
    ring(out["GiantArm"], giant.arm, E+(W-E)*.60, E+(W-E)*.53, 1, 0, (1., .97, .86), gone=(3,))
    for s in (-1, 1):
        at = lambda z, s=s: np.array([s*6.55, giant.KNEE[1]+.75, z])
        ring(out["GiantLegs"], lambda P, s=s: giant.leg(P, s), at(9.0), at(10.0), 1, 4, (1., .97, .86), gone=(2, 9) if s > 0 else (6,), wide=3.4)
    R = rand("ysan giant's steps")
    giant.steps(out["GiantLegs"], R, block, plain)
    giant.rim(out["GiantTrunk"], R, plain)
    giant.toothing(out["GiantTrunk"], R, block, plain)
    giant.solids(out)
    giant.palm_steps(out["GiantArm"], R, block, plain)
    giant.lid(out["GiantTrunk"], R, block, plain)
    for m in out.values():
        unstretched(m, 3.)
    print("giant", note, {k: m.count for k, m in out.items()})
    return out


def head_solids(M, I):
    """The jaw and the hall's floor, its walls, its roof, the upper jaw, the spines."""
    F = head.FLOOR
    I.solid((0, -2.6, F-.6), (6.4, 6.6, 1.2))
    M.hull([(x, y, z) for y, w in ((.6, 5.6), (7.9, 3.4)) for x in (-w/2, w/2) for z in (-.8, F+.11)])
    M.solid((0, -6.2, 4.), (6.8, 1.9, 8.))
    M.solid((3.05, -2.7, 2.2), (1.1, 5.2, 4.6))
    M.solid((-3.05, -2.9, 2.2), (1.1, 4.8, 4.6))
    M.solid((3.0, -2.7, 5.9), (1.4, 5.2, 3.6))
    M.solid((-3.0, -3.6, 5.9), (1.4, 3.4, 3.6))
    M.solid((0, -2.7, 6.2), (5.4, 5.4, 3.2))
    for s in (-1, 1):
        M.hull([(s*x, y, z) for x in (1.75, 3.0) for y in (-.4, .95) for z in (F-.1, 3.6)])
    M.hull([(x, y, z) for y, w, z0, z1 in ((.4, 5.6, 3.66, 7.5), (3.0, 4.6, 3.32, 6.5), (8.3, 3.3, 3.70, 5.9)) for x in (-w/2, w/2) for z in (z0, z1)])
    for x, y, z, h in head.SPINES:
        for s in (-1, 1):
            if x or s > 0:
                M.solid((s*x*1.05, y-h/2+.3, z), (1., h, 1.))


def teeth(M):
    """Carved teeth: each with a swollen root in the gum, a curve back towards the throat, and a length and lean of its own; five are broken, two of them to a stump."""
    R = np.random.default_rng(11)
    for k, (a, b, w) in enumerate(head.fangs()):
        a, b = np.array(a), np.array(b)
        L = np.linalg.norm(b-a)
        left = {4: .52, 9: .78, 12: .42, 17: .66, 21: .74}.get(k, 1.)
        L *= R.uniform(.90, 1.02) if left == 1. else 1.
        w *= R.uniform(.86, 1.12)
        f = form.unit(form.unit(b-a)+[R.uniform(-.07, .07), R.uniform(-.09, .09), 0])
        x = form.unit(np.cross(np.cross(f, [0, -1., 0]), f))
        y = np.cross(f, x)
        bow, spin = R.uniform(.13, .25)*L, R.uniform(0, 1)
        at = lambda t: a+f*L*t+x*(bow*(t*t-.25*t))
        T = [(0, 1.22), (.30, 1.0), (.62, .70), (.86, .36)]
        if left < 1:
            T = [(t, r) for t, r in T if t < left-.08]+[(left, float(np.interp(left, [t for t, _ in T], [r for _, r in T])))]
        n = 6
        i = np.arange(n+1)
        q = (i+spin)*math.tau/n
        G = np.array([at(t)+w*r*(x*np.cos(q)[:, None]*1.08+y*np.sin(q)[:, None]*.90) for t, r in T])
        if left < 1:       # snapped off: a slanting, uneven end
            G[-1] += f*(np.cos(q-1.)*w*.45+np.where(i % n % 2, .05, -.04))[:, None]
        new = k in (3, 14)       # two were cut again by the masons, pale and sharp
        col = np.array([1., .97, .90]) if new else np.array([.95, .88, .74])*R.uniform(.58, .95)
        if not new:       # the gum: a worn collar of old stone, thick and uneven, out of which the tooth grows
            g = np.arange(9)
            qg = g*math.tau/8
            lump = 1+.10*np.sin(3*qg+k)
            rows_ = [(-.12, 1.20), (.02, 1.62), (.12, 1.56), (.19, 1.12)]
            H = np.array([at(t)+w*r*(x*np.cos(qg)[:, None]+y*np.sin(qg)[:, None])*lump[:, None]+f*(.04*np.sin(2*qg+k))[:, None] for t, r in rows_])
            o = np.cross(H[1, 1]-H[1, 0], H[2, 0]-H[1, 0]) @ (H[1, 0]-a) > 0
            M.grid(SEA, H, np.stack(np.broadcast_arrays((qg*w*1.5/4)[None]+k*.2, np.array([0, .3, .45, .7])[:, None]/4), -1), np.array([.5, .95, 1., .5])[:, None, None]*np.ones(H.shape), flip=not o)
        dark = np.array([np.interp(t, [0, .22, .45, 1.], [.42, .74, .95, 1.06]) for t, _ in T])
        UV = np.stack(np.broadcast_arrays((q*w/4)[None]+k*.13, (np.array([t for t, _ in T])*L/4)[:, None]), -1)
        out = np.cross(G[0, 1]-G[0, 0], G[1, 0]-G[0, 0]) @ (G[0, 0]-a) > 0
        M.grid(STONE, G, UV, dark[:, None, None]*np.broadcast_to(col, G.shape), flip=not out)
        end = at(left)-(f*.05 if left < 1 else 0)
        P = np.stack([G[-1, :-1], G[-1, 1:], np.broadcast_to(end, (n, 3))], 1)
        P = P if out else P[:, ::-1]
        M.tris(STONE, P, mesh.planar(P.reshape(-1, 3), STONE, f), np.minimum(col*1.08, 1))


def horns(M):
    """Rows of short horns set along either brow, down the crown and behind the jaw: blunt pegs of old stone, no two alike, one here and there gone."""
    R = np.random.default_rng(29)
    T = np.arange(0, 5, .02)
    rows_ = [[(s*x, y, 0) for x, y in zip(np.linspace(2.35, 2.75, 7), np.linspace(-2.6, 2.3, 7))] for s in (-1, 1)]
    rows_ += [[(s*.95, y, 1) for y in np.linspace(-5.2, .2, 6)] for s in (-1, 1)]
    for r_ in rows_:
        for i, (x, y, k) in enumerate(r_):
            if R.random() < .12:
                continue
            o = np.array([x, y, 9.4])
            In = head.whole(o-T[:, None]*(0, 0, 1.)) < 0
            if not In.any() or T[In.argmax()] > 3.6:
                continue
            p = o-(0, 0, T[In.argmax()])
            s = np.sign(x)
            f = form.unit(np.array([s*(.35 if k == 0 else .12), -.75, 1.])+R.uniform(-.12, .12, 3))
            h, w = R.uniform(.42, .72)*(1. if k == 0 else 1.2), R.uniform(.20, .28)
            a = form.unit(np.cross(f, [1., 0, 0]))
            b = np.cross(f, a)
            q = np.linspace(0, math.tau, 7)+R.uniform(0, 1)
            snapped = R.random() < .25
            G = np.array([p+f*h*t+np.array([0, -.16*t*t, 0])+w*m*(a*np.cos(q)[:, None]+b*np.sin(q)[:, None]) for t, m in ((-.25, 1.35), (.12, 1.25), (.5, .85), (.72 if snapped else 1., .62 if snapped else .22))])
            c = np.array([1., .95, .82])*R.uniform(.7, 1.05)
            out = np.cross(G[1, 1]-G[1, 0], G[2, 0]-G[1, 0]) @ (G[1, 0]-p) > 0
            M.grid(SEA, G, np.stack(np.broadcast_arrays((q*w/4)[None]+i*.17, np.array([0, .3, .6, 1.])[:, None]*h/4), -1), np.array([.55, .9, 1., 1.1])[:, None, None]*np.broadcast_to(c, G.shape), flip=not out)
            e = G[-1, :-1]
            M.poly(SEA, e if np.cross(e[1]-e[0], e[2]-e[0]) @ f > 0 else e[::-1], None, np.minimum(c*1.15, 1))


LINE = .05                                    # how far behind the stones' faces the lining lies: just past the depth of a joint



def lining(M, B):
    """Stone behind the stones: each face papered square to itself, a shade darker than what stands before it."""
    for q in B:
        n = np.cross(q[1]-q[0], q[2]-q[0])
        M.tris(SEA, q[None], mesh.planar(q, SEA, n/(np.linalg.norm(n)+1e-12)), np.array([.62, .64, .55]))


def palate(M):
    """The roof of the mouth is carved: seven arched folds from side to side, bowed back towards the throat, each let into the stones above it."""
    def roof(x, y):
        Z = np.arange(2.2, 4.6, .02)
        on = head.whole(np.stack([Z*0+x, Z*0+y, Z], 1)) < 0
        return Z[on.argmax()] if on.any() else 3.6
    R = np.random.default_rng(5)
    for k, y in enumerate((1.75, 2.55, 3.35, 4.15, 4.95, 5.75, 6.5)):
        wide = 1.98-.20*k
        X = wide*np.array([-1, -.68, -.34, 0, .34, .68, 1.])
        Y = y-.42*(1-(X/wide)**2)+R.normal(0, .02, 7)
        deep = np.array([.02, .13, .17, .19, .17, .13, .02])*R.uniform(.9, 1.1)
        Z = np.array([roof(a, b) for a, b in zip(X, Y)])
        G = np.array([np.stack([X, Y+d, Z-deep*h+.05*(h == 0)], 1) for d, h in ((-.21, 0), (-.10, .85), (.06, 1.), (.20, 0))])
        UV = np.stack(np.broadcast_arrays(X[None]/3, np.array([0, .16, .32, .5])[:, None]/3+k*.21), -1)
        hue = np.array([.55, .95, 1., .55])[:, None, None]*np.array([.86, .80, .70])
        cuts = sorted(R.choice([1, 2, 3, 4, 5], 2 if k < 5 else 1, replace=False))       # each fold is of two or three stones, cut across at the joints
        for a, b in zip([0, *cuts], [*cuts, 6]):
            q = G[:, a:b+1].copy()
            q[1:3, :, 2] += R.uniform(-.02, .02)       # butted: the joint is a small step, with no gap to look into
            u = UV[:, a:b+1]+R.random(2)*.6
            tone_ = R.uniform(.70, .90)
            M.grid(SEA, q, u, np.broadcast_to(hue*tone_, q.shape), flip=True)
            for e, on in ((q[:, 0], a > 0), (q[:, -1], b < 6)):       # and the joint's two sides
                if on:
                    up = e+(0, 0, .06)
                    for w in (0, 1, 2):
                        f = [e[w], e[w+1], up[w+1], up[w]]
                        M.quad(SEA, *f, None, .55); M.quad(SEA, *f[::-1], None, .55)



def rim(M):
    """A worn kerb of stones round the empty eye, where it breaks through the wall of the room: the torn edges of the wall end behind it."""
    from skimage.measure import find_contours
    x, h = -2.63, .04
    Y, Z = np.arange(-2.2, 2.4, h), np.arange(3.2, 7., h)
    g = np.stack(np.meshgrid(Y, Z, indexing="ij"), -1)
    C = max(find_contours(head.socket(np.concatenate([np.full(g.shape[:2]+(1,), x), g], -1).reshape(-1, 3)).reshape(g.shape[:2]), 0.), key=len)*h+(Y[0], Z[0])
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    n = round(s[-1]/.11)
    C = np.stack([np.interp(np.linspace(0, s[-1], n+1), s, C[:, k]) for k in (0, 1)], 1)
    t = np.roll(C[:-1], -1, 0)-np.roll(C[:-1], 1, 0)
    o = np.stack([t[:, 1], -t[:, 0]], 1)/np.linalg.norm(t, axis=1)[:, None]
    o *= np.sign((o*(C[:-1]-C.mean(0))).sum(1))[:, None]       # away from the hole
    C, o, s = C, np.vstack([o, o[:1]]), np.linspace(0, s[-1], n+1)
    R, i = np.random.default_rng(8), 0
    while i < n:
        j = min(n, i+int(R.integers(3, 6)))
        j = n if n-j < 2 else j
        c, w = C[i:j+1], o[i:j+1]
        if (head.whole(np.column_stack([np.full(j-i+1, x), c+w*.12])) < -.02).all() and ((c[:, 0] < -.15) | (c[:, 1] < 4.12)).all() and c[:, 1].max() < 6.1:       # the room's side and the sill, where there is wall behind it
            a, b = 0, 0       # evenly dressed: an end that stood out would catch the light against the sky
            prof = [(-.02, .40), (.045+a, .33), (.075+a, .15), (.070+a, -.035+b), (.035+a, -.070+b), (-.26, -.060+b), (-.30, .02), (-.30, .20)]       # out from the wall and well over its torn edge; the stones butt
            G = np.array([np.column_stack([np.full(len(c), x+u), c+w*v]) for u, v in prof])
            D = np.array([np.column_stack([np.full(len(c), x+u), c+w*v]) for u, v in ((-.03, .42), (.03, .33), (.035, -.052), (-.27, -.052), (-.28, .24))])       # its bed of the same stone runs on behind the joints
            D[:, 0] += (D[:, 0]-D[:, 1])*.2
            D[:, -1] += (D[:, -1]-D[:, -2])*.2
            f = np.cross(D[2, 1]-D[2, 0], D[3, 0]-D[2, 0]) @ np.array([0, *-w[0]])
            M.grid(SEA, D, np.stack(np.broadcast_arrays(s[i:j+1][None]/4, np.array([0, .1, .5, .8, 1.1])[:, None]/4), -1), np.broadcast_to(np.array([.42, .41, .35]), D.shape), flip=bool(f < 0))
            run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.array([p.mean(0) for p in G]), axis=0), axis=1))]
            UV = np.stack(np.broadcast_arrays(s[i:j+1][None]/4+R.random(), run[:, None]/4+R.random()), -1)
            f = np.cross(G[2, 1]-G[2, 0], G[3, 0]-G[2, 0])
            tone_ = np.array([.86, .82, .70])*R.uniform(.72, .98)
            M.grid(SEA, G, UV, np.array([.5, .8, .97, 1., 1., .9, .7, .5])[:, None, None]*np.broadcast_to(tone_, G.shape), flip=f[0] < 0)
            for e, k in ((G[:, 0], 1), (G[:, -1], -1)):
                M.poly(SEA, e[::k], None, tone_*.6)
                M.poly(SEA, e[::-k], None, tone_*.6)
        i = j




def mouldings(M):
    """Where the eye's passage opens into the room on the side the rim does not reach: a rounded nosing of stones over the bare edge."""
    A, B = np.array([-1.3, -.5, 4.55]), np.array([-4.6, 1., 6.])
    u = form.unit(B-A)
    x = form.unit(np.cross([0, 0, 1.], u))
    y = np.cross(u, x)
    n = 72
    S, r_ = np.arange(-.9, 3., .02), np.arange(.2, 1.9, .01)
    C, O = [], []
    for q in np.arange(n)*math.tau/n:
        d = x*math.cos(q)+y*math.sin(q)
        P = A+u*S[:, None, None]+d*r_[None, :, None]
        k = head.socket(P.reshape(-1, 3)).reshape(P.shape[:2]) > 0
        e = k.argmax(1)
        P = P[np.arange(len(S)), e]
        wall = k.any(1) & (e > 5) & (head.room(P) > .02) & (head.solid(P) < -.1)
        i = wall.argmax() if wall.any() else 0
        if i and (P[i][0] > -2.56):
            C.append(P[i]); O.append(d)
        else:
            C.append(None); O.append(d)
    runs, at = [], [i for i in range(n) if C[i] is not None]
    start = next((i for i in range(n) if C[i] is None), 0)
    run = []
    for k in range(n+1):
        i = (start+k) % n
        if k < n and C[i] is not None and (not run or np.linalg.norm(C[i]-C[run[-1]]) < .45):
            run.append(i)
        else:
            if len(run) > 3: runs.append(run)
            run = [i] if k < n and C[i] is not None else []
    R = np.random.default_rng(12)
    for run in runs:
        c = np.array([C[i] for i in run])
        for _ in range(5):
            c[1:-1] = (c[:-2]+2*c[1:-1]+c[2:])/4
        a = np.array([form.grad(head.socket, p[None]-0*p)[0] for p in c])       # into the stone from the passage
        b = np.array([form.grad(head.room, p[None])[0] for p in c])             # into the stone from the room
        a, b = (v/np.linalg.norm(v, axis=1)[:, None] for v in (a, b))
        m = form.unit(-(a+b))
        # over the passage's wall, round the edge, over the room's wall
        along = lambda g, h: (h-(h*g).sum(1)[:, None]*g)/np.maximum(np.linalg.norm(h-(h*g).sum(1)[:, None]*g, axis=1), 1e-6)[:, None]
        p1, p2 = along(a, b), along(b, a)
        G = np.array([c+p1*.17+a*.10, c+p1*.14-a*.065, c+p1*.06-a*.078, c+m*.070, c+p2*.06-b*.065, c+p2*.13-b*.050, c+p2*.16+b*.10])       # narrow, so that it turns the corners without folding
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
        w = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G.mean(1), axis=0), axis=1))]
        i, last = 0, len(c)-1
        while i < last:
            j = i+1
            while j < last and s[j]-s[i] < R.uniform(.36, .6): j += 1
            j = last if last-j < 2 else j
            g = G[:, i:j+1]
            f = sum(np.cross(g[k, q+1]-g[k, q], g[k+1, q]-g[k, q]) @ m[i+q] for k in range(1, 5) for q in range(j-i))
            dark = np.array([.5, .85, .95, 1., .95, .85, .5])[:, None]*np.where(np.isin(np.arange(j-i+1), (0, j-i)), .66, 1.)
            UV = np.stack(np.broadcast_arrays(s[i:j+1][None]/4+R.random(), w[:, None]/4+R.random()), -1)
            stone = mesh.Mesh()
            stone.grid(SEA, g, UV, dark[..., None]*np.array([.88, .85, .74])*R.uniform(.74, .98), flip=bool(f < 0))
            for P, U, C_, N in stone.parts[SEA]:       # where the edge turns sharply a cell folds over: it is turned to face out, or it shows black
                P, U, C_, N = (np.array(v, float).reshape(-1, 3, np.shape(v)[-1]) for v in (P, U, C_, N))
                n_ = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0])
                near = np.linalg.norm(P.mean(1)[:, None]-c[None], axis=2).argmin(1)
                b_ = (n_*m[near]).sum(1) < 0
                for v in (P, U, C_, N): v[b_] = v[b_][:, ::-1]
                N[b_] *= -1
                M.tris(SEA, P, U, C_, N)
            i = j
        print("nosing", len(c), "points", c[0].round(2), c[-1].round(2))



BED = lambda P: head.ball(P*[-1, 1, 1], head.EYE+(.75, .1, 0), (2.7, 2.9, 2.7))


def passage(M):
    """The way through the empty eye, from the room to the hide: courses of squared stones that follow its hollow, as a mason would line it."""
    A, B = np.array([-1.3, -.5, 4.55]), np.array([-4.6, 1., 6.])
    u = form.unit(B-A)
    x = form.unit(np.cross([0, 0, 1.], u))
    y = np.cross(u, x)
    n = 84
    q = np.arange(n)*math.tau/n+.03
    D = x*np.cos(q)[:, None]+y*np.sin(q)[:, None]
    S, r_ = np.arange(-.6, 4.4, .04), np.arange(.3, 2.2, .01)
    away = np.zeros((n, len(S)))
    first, last = np.zeros(n), np.zeros(n)
    for i, d in enumerate(D):
        P = A+u*S[:, None, None]+d*r_[None, :, None]
        F = P.reshape(-1, 3)
        k = (np.minimum(head.socket(F), BED(F)) > 0).reshape(P.shape[:2])
        k[:, -1] = True
        e = k.argmax(1)
        away[i] = r_[e]
        W = P[np.arange(len(S)), e]
        inside = np.flatnonzero((head.room(W) < .03) & (S < 2.2))
        first[i] = S[inside[-1]]+.05 if len(inside) else S[np.flatnonzero(e > 0)[0]]+.10
        last[i] = S[np.flatnonzero(head.solid(W) < 0)[-1]]-.10
    ring_ = lambda v, w: np.convolve(np.r_[v[-len(w)//2:], v, v[:len(w)//2+1]], w/w.sum(), "same")[len(w)//2+len(w) % 2:][:n]
    w = np.array([1., 2, 1])
    first, last = ring_(first, w), ring_(last, w)
    away = np.stack([ring_(v, np.array([1., 2, 3, 2, 1])) for v in away.T], 1)
    at = lambda i, s, o: A+u*s+D[i % n]*(np.interp(s, S, away[i % n])-o)
    R = np.random.default_rng(31)
    step, rows, joint = 7, 0, .012
    deep = np.linspace(first.min(), last.max(), round((last.max()-first.min())/.52)+1)       # courses square to the way through
    for c, (s0, s1) in enumerate(zip(deep[:-1], deep[1:])):
        for j in range(0, n, step):
            ii = np.arange(j, j+step+1)+(c % 2)*(step//2)
            lo, hi = np.maximum(s0, first[ii % n]), np.minimum(s1, last[ii % n])
            on = np.flatnonzero(hi-lo > .02)       # what of the stone lies on the wall; its cut end goes under the moulding
            if len(on) < 2:
                continue
            on = np.arange(on[0], on[-1]+1)
            ii, lo, hi = ii[on], lo[on], np.maximum(hi[on], lo[on]+.02)
            o = R.uniform(.045, .062)
            top = np.array([[at(i, a+(b-a)*t, o) for i, a, b in zip(ii, lo, hi)] for t in (0, 1)])
            back = np.array([D[i % n] for i in ii])
            face = np.array(top)
            face[:, 0] += (top[:, 1]-top[:, 0])*min(joint/max(np.linalg.norm(top[:, 1]-top[:, 0], axis=1).mean(), .02), .4)
            face[:, -1] += (top[:, -2]-top[:, -1])*min(joint/max(np.linalg.norm(top[:, -1]-top[:, -2], axis=1).mean(), .02), .4)
            deepness = np.linalg.norm(top[1]-top[0], axis=1)[:, None]
            v = (top[1]-top[0])/np.maximum(deepness, 1e-6)
            e = np.minimum(joint, deepness*.3)
            face[0] += v*e
            face[1] -= v*e
            col = np.array([.90, .88, .77])*R.uniform(.74, 1.)
            run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(face.mean(0), axis=0), axis=1))]
            off = R.random(2)
            UV = np.stack([np.broadcast_to(run/4, (2, len(run))), np.stack([lo*0, deepness[:, 0]])/4], -1)+off
            f = np.cross(face[0, 1]-face[0, 0], face[1, 0]-face[0, 0]) @ -back[0] < 0
            M.grid(SEA, face, UV, np.broadcast_to(col, face.shape), flip=bool(f))
            loop = np.vstack([face[0], face[1][::-1]])       # its worn edge, down into the joint
            low = np.vstack([top[0]+back*.035, (top[1]+back*.035)[::-1]])
            loop, low = np.vstack([loop, loop[:1]]), np.vstack([low, low[:1]])
            t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(loop, axis=0), axis=1))]/4
            M.grid(SEA, np.array([loop, low]), np.stack(np.broadcast_arrays(t[None]+off[0], np.array([0, .01])[:, None]+off[1]), -1), np.array([.8, .35])[:, None, None]*np.broadcast_to(col, (2, len(loop), 3)), flip=not f)
            rows += 1
    print("passage", rows, "stones in", len(deep)-1, "courses")


def lined(c):
    """The stones of the head's own shell that passage() stands before: left out."""
    p = c[None]
    return p[0, 0] < -.4 and min(head.socket(p)[0], BED(p)[0]) < .10 and head.room(p)[0] > .45 and head.solid(p)[0] < -.45


def brow(M):
    """The same kerb round the empty eye from outside, where its hole comes out through the hide: the shell has the thickness of its stones there."""
    A, B = np.array([-1.3, -.5, 4.55]), np.array([-4.6, 1., 6.])
    u = form.unit(B-A)
    x = form.unit(np.cross([0, 0, 1.], u))
    y = np.cross(u, x)
    n = 56
    q = np.arange(n)*math.tau/n
    D = x*np.cos(q)[:, None]+y*np.sin(q)[:, None]
    S, r_ = np.arange(.6, 4.6, .03), np.arange(.3, 2., .01)
    edge = []
    for d in D:       # out along the hole's own side to where the head ends
        P = A+u*S[:, None, None]+d*r_[None, :, None]
        k = (head.socket(P.reshape(-1, 3)).reshape(P.shape[:2]) > 0).argmax(1)
        P = P[np.arange(len(S)), k]
        on = np.flatnonzero(head.solid(P) < 0)
        edge.append((S[on[-1]], r_[k[on[-1]]]) if len(on) else (np.nan, np.nan))
    edge = np.array(edge)
    assert np.isfinite(edge).all(), "the eye's hole does not come out of the head"
    w = np.array([1, 2, 3, 2, 1])/9
    edge = np.stack([np.convolve(np.r_[e[-2:], e, e[:2]], w, "valid") for e in edge.T], 1)
    at = lambda s, r: A+u*s[:, None]+D*r[:, None]
    s0, r0 = edge.T
    far = at(s0, r0+.34)       # the flange lies on the hide
    for _ in range(4):
        far = far-np.array([form.grad(head.solid, p[None])[0] for p in far])*np.clip(head.solid(far)+.03, -.3, .3)[:, None]
    mid = at(s0, r0+.17)
    for _ in range(4):
        mid = mid-np.array([form.grad(head.solid, p[None])[0] for p in mid])*np.clip(head.solid(mid)-.075, -.3, .3)[:, None]
    G = np.array([far, mid, at(s0+.07, r0+.03), at(s0+.02, r0-.06), at(s0-.34, r0-.05), at(s0-.40, r0+.04)])
    G = np.concatenate([G, G[:, :1]], 1)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G[2], axis=0), axis=1))]
    run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G.mean(1), axis=0), axis=1))]
    R, i = np.random.default_rng(9), 0
    while i < n:
        j = min(n, i+int(R.integers(3, 6)))
        j = n if n-j < 2 else j
        g = G[:, i:j+1]
        f = np.cross(g[2, 1]-g[2, 0], g[3, 0]-g[2, 0]) @ (u-D[i])
        UV = np.stack(np.broadcast_arrays(s[i:j+1][None]/4+R.random(), run[:, None]/4+R.random()), -1)
        dark = np.array([.5, .95, 1., 1., .9, .6])[:, None]*np.where((np.arange(j-i+1) % (j-i)) == 0, .62, 1.)       # dark in the joints
        M.grid(SEA, g, UV, dark[..., None]*np.array([.90, .88, .76])*R.uniform(.74, 1.), flip=bool(f < 0))
        i = j


def carving(M):
    """What the carvers drew on the head: a rolled lip round either jaw, a ring round each nostril and each eye, laid stone by stone on the form itself."""
    R = np.random.default_rng(23)
    T = np.arange(0, 6, .02)

    def out(o, f, on=head.whole):
        """Where the form ends along a line from inside it, and its slope there."""
        f = form.unit(np.asarray(f, float))
        In = on(np.asarray(o)+T[:, None]*f) < 0
        k = len(T)-1-In[::-1].argmax()
        return np.asarray(o)+f*T[k] if In.any() else None

    def band(P, up, prof, every, col, k_=None):
        """prof: (up the band, out of the stone) points, laid along P; a joint after each `every` spans, now and then a stone gone."""
        ok = [i for i, p in enumerate(P) if p is not None]
        up = np.asarray(up, float)[ok] if np.ndim(up) > 1 else np.asarray(up, float)
        P = np.asarray([P[i] for i in ok])
        N = form.unit(np.array([form.grad(head.whole, p[None])[0] for p in P]))
        run0 = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        for a in range(0, len(P)-1, every):
            if R.random() < (.10 if k_ is None else .06):
                continue
            i = np.arange(a, min(a+every, len(P)-1)+1)
            g, sink = np.linspace(0, 1, len(i)), R.uniform(-.03, .025)
            along = form.unit(P[i[-1]]-P[i[0]])
            Q = P[i]+along*(.03*(1-2*g))[:, None]
            U = up[i] if np.ndim(up) > 1 else np.broadcast_to(up, Q.shape)
            G = np.array([Q+U*u+N[i]*(o+sink*(o > 0)) for u, o in prof])
            C = np.array([.62 if o <= 0 else .82+.2*min(o/.2, 1) for _, o in prof])[:, None, None]*np.asarray(col)*R.uniform(.80, 1.02)*np.ones(G.shape)
            run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]
            h = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.array(prof), axis=0), axis=1))]
            UV = np.stack(np.broadcast_arrays(run[None]/4+R.random(), h[:, None]/4), -1)
            if k_ is not None:       # one of the carved bands runs along it, from stone to stone
                far_ = run0[i[0]]+run
                w = np.array([u for u, _ in prof])
                UV = row(k_, far_[None], ((w-w.min())/(w.max()-w.min()))[:, None])
            right = np.cross(G[0, 1]-G[0, 0], G[1, 0]-G[0, 0]) @ (N[i[0]]+U[0]*np.sign(prof[1][0]-prof[0][0])*-.5) > 0
            M.grid(SEA if k_ is None else BAND, G, UV, np.minimum(C*(1. if k_ is None else 1.25), 1), flip=not right)
            for k, s in ((0, 1), (-1, -1)):
                E = G[:, k]
                M.poly(SEA, E if (np.cross(E[1]-E[0], E[2]-E[0]) @ along < 0) == (s > 0) else E[::-1], None, np.asarray(col)*.55)
    old = np.array([1., .95, .82])
    lip = lambda z: [out((0, y, z(y)), (1, 0, 0)) for y in np.linspace(1.5, 7.2, 10)]+[out((0, 7.0, z(8.)), (math.cos(a), math.sin(a), 0)) for a in np.linspace(.2, math.pi/2, 6)]
    roll = [(-.16, -.05), (-.13, .13), (-.02, .20), (.12, .15), (.17, .05), (.24, .10), (.32, .07), (.35, -.05)]
    for z, turn in ((lambda y: 3.58+.045*y, 1), (lambda y: .80, -1)):
        L = lip(z)
        L = [p for p in L if p is not None]
        L += [p*(-1, 1, 1) for p in L[-2::-1]]
        band(L, np.array([0, 0, 1.*turn]), roll, 3, old)
        if turn > 0:       # over the lip runs a carved band of stepped spirals, round the snout from cheek to cheek
            up = [None if p is None else out((0, p[1]*.96, p[2]+.72), (p[0], .3*max(p[1]-6.4, 0)+1e-3, 0)) for p in L]
            band(up, np.array([0, 0, 1.]), [(-.31, -.06), (-.29, .07), (.29, .07), (.31, -.06)], 3, old, 0)
    for s in (-1, 1):
        c = np.array([s*1.15, 7.0, 5.15])       # the nostrils
        f = form.unit(np.array([s*.35, 1., .30]))
        a = form.unit(np.cross([0, 0, 1.], f))
        b = np.cross(f, a)
        q = np.linspace(0, math.tau, 13)
        P = [out(c+(a*math.cos(t)*.56+b*math.sin(t)*.46), f) for t in q]
        band(P, a*np.cos(q)[:, None]+b*np.sin(q)[:, None], [(-.10, -.06), (-.05, .12), (.05, .13), (.14, -.05)], 4, old)
        q = np.linspace(-.9, math.pi+.9, 15)       # the eye's rim, open below
        P = [out((s*1.6, head.EYE[1]+.1+1.62*math.cos(t), head.EYE[2]+1.52*math.sin(t)), (s, 0, 0)) for t in q]
        band(P, np.stack([q*0, np.cos(q), np.sin(q)], 1), [(-.12, -.10), (-.08, .16), (.08, .20), (.12, .07), (.24, .11), (.30, -.08)] if s > 0 else [(-.12, -.38), (-.08, .16), (.08, .20), (.12, .07), (.24, .11), (.30, -.38), (-.12, -.38)], 2, old)       # round the empty eye it is seen from behind as well: whole stones, let into the head


def ring(M, form_, a, b, half, k, col, n=26, gone=(), proud=.07, wide=4.2):
    """A carved band laid round a limb, stone by stone, on the form itself. a, b: its foot and head on the limb's middle line."""
    R = np.random.default_rng(k+31)
    a, b = np.asarray(a, float), np.asarray(b, float)
    f = form.unit(b-a)
    s = form.unit(np.cross(f, [0, 1., .01]))
    q = np.cross(f, s)
    T = np.arange(.6, wide, .02)

    def edge(o, d):
        In = form_(o+T[:, None]*d) < 0
        return T[In.argmin()] if not In.all() else None
    A = np.linspace(0, math.tau, n+1)
    D = np.cos(A)[:, None]*s+np.sin(A)[:, None]*q
    H = np.linalg.norm(b-a)
    rows = [np.array([(edge(a+f*H*t, d) or 0) for d in D]) for t in (0, .5, 1.)]
    r = np.max(rows, 0)
    run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(D*r[:, None], axis=0), axis=1))]
    size = H/.5
    for i in range(0, n, 2):
        if i//2 in gone or min(row_[i:i+3].min() for row_ in rows) <= 0:
            continue
        j = np.arange(i, i+3)
        p = proud+R.uniform(-.025, .025)
        g = np.array([.02, 0, -.02])
        G = np.array([a+f*H*t+(D[j]+D[j[::-1]]*0)*(np.array([rows[0][j], rows[1][j], rows[2][j]])[m]+o)[:, None]+np.cross(f, D[j])*g[:, None] for t, o, m in ((0, -.10, 0), (.03, p, 0), (.5, p, 1), (.97, p, 2), (1., -.10, 2))])
        UV = row(k, run[j][None]/size, np.array([0, .03, .5, .97, 1.])[:, None])
        c = np.array([.5, 1., 1., 1., .6])[:, None, None]*np.asarray(col)*R.uniform(.85, 1.)
        out = np.cross(G[1, 1]-G[1, 0], G[2, 0]-G[1, 0]) @ D[i] > 0
        M.grid(BAND, G, UV, np.minimum(c*np.ones(G.shape), 1), flip=not out)


def head_piece(faces=1900):
    M, I, F = mesh.Mesh(), mesh.Mesh(), head.FLOOR
    note = {}

    class Split:       # the hall inside is a model of its own
        def tris(self, mat, *a):
            self.to.tris(mat, *a)
    S = Split()
    S.to = M

    def paint(k, site, c, n, ch):
        S.to = I if min(head.hall(c[None])[0], head.climb(c[None])[0]) < .25 else M
        q = head_paint(k, site, c, n, ch)
        if S.to is I:       # dry, handled stone, a shade paler; the new blocks as browned by lamp smoke as the old
            q["mat"], q["col"], q["uv"], q["out"] = SEA, np.minimum(q["col"]*(1.7 if q["mat"] == SCALE else 1.15 if q["mat"] == STONE else 1.25)*(1. if c[2] < 4.3 else 1.3), 1), None, ch.uniform(-.03, .04)
        return q
    form.built(S, head.whole, (-6, -9.9, -1), (6, 10.2, 9.6), .14, HEADS, faces=faces, length=1.42, seed=5, paint=paint, note=note, edge=.045, sink=.045, flat_within=.06,
               drop=lambda k, c, n, ch: lined(c) or c[2] < -.25 or (c[2] < .2 and n[2] < -.6) or (c[1] < -7.4 and head.bony(c[None])[0] > .15 and ch.random() < (.62 if n[1] < -.6 else .34)))
    B = form.skin(lambda P: head.whole(P)+.17, (-6, -9.9, -1), (6, 10.2, 9.6), .2, 900)
    torn = (B[:, :, 1].mean(1) < -6.6)       # the packing of rubble and lime behind the stones, open to the day at the break
    M.tris(SEA, B[~torn], mesh.planar(B[~torn].reshape(-1, 3), SEA, np.array([0, 1., 0])), .14)
    M.tris(RUBBLE, B[torn], mesh.planar(B[torn].reshape(-1, 3), RUBBLE, np.array([0, 1., 0])), .62)
    thin = lambda P: np.maximum(head.whole(P)+.085, form.box(np.abs(P*[1, 0, 0])+P*[0, 1, 1], (2.75, .1, 2.6), (2.3, 3.6, 3.5), .05))       # the jaw's pillars and the walls beside them are too thin for that skin
    lining(M, form.skin(thin, (-4.2, -2., .6), (4.2, 2.2, 4.6), .11, 420))
    lip = lambda P: np.maximum(head.whole(P)+LINE, form.box(P, (0, 5.1, 3.1), (8.4, 7.2, 1.9), .05))       # and the lip, where the roof of the mouth meets the snout
    lining(M, form.skin(lip, (-4.2, 1.2, 2.), (4.2, 9., 4.3), .11, 700))
    # close behind every stone that faces a hollow, its own stone again: where two do not meet there is a shallow joint, never a black slit or the sky
    inner = lambda P: np.min([head.room(P), head.socket(P), head.ball(P*[-1, 1, 1], head.EYE+(.75, .1, 0), (2.9, 3.1, 2.9))], 0)
    B = form.skin(lambda P: np.maximum(head.whole(P)+LINE, inner(P)-.32), (-5.4, -5.6, .5), (3.6, 9., 8.2), .11, 3600)
    c = B.mean(1)
    B = B[(np.abs(head.whole(c)+LINE) < .06) & (inner(c) < .25)]
    lining(M, B)
    # and under the crown: seen level, from the scaffold or the giant's knee, the sky stood in the joints along the back
    B = form.skin(lambda P: np.maximum(head.whole(P)+LINE, 5.3-P[:, 2]), (-3.2, -6.7, 5.), (3.2, 9.2, 9.4), .13, 1100)
    c, n = B.mean(1), np.cross(B[:, 1]-B[:, 0], B[:, 2]-B[:, 0])
    B = B[(np.abs(head.whole(c)+LINE) < .06) & (n[:, 2] > .15*np.linalg.norm(n, axis=1))]
    lining(M, B)
    teeth(M)
    palate(M)
    rim(M)
    mouldings(M)
    passage(M)
    brow(M)
    carving(M)
    horns(M)
    for s, y1 in ((1, -.5), (-1, -1.8)):       # inside the long walls, so that no crossing of joints lets the day in
        q = [(s*2.82, y, z) for y, z in ((-5.2, F-.2), (y1, F-.2), (y1, 3.5), (-5.2, 3.5))]
        I.quad(SEA, *(q if s < 0 else q[::-1]), None, .10)
    lamp(I, rand("ysan hall lamp"), (0, -2.2, head.FLOOR+3.47), up=.10)       # the ceiling is 6 cm above: the cord goes into it
    head_solids(M, I)
    # the eye: rings round a slit
    c, r = head.EYE+(-.15, .1, 0), 1.17
    look_ = form.unit(np.array([1., .32, .02]))
    a = form.unit(np.cross([0, 0, 1.], look_))
    b = np.cross(look_, a)
    prof = [(1.62, 1.), (1.05, 1.), (.80, 1.), (.77, .955), (.70, .955), (.67, 1.), (.40, 1.005)]
    n = 16
    G = np.array([[c+r*k*(look_*math.cos(t)+(a*math.cos(q)+b*math.sin(q))*math.sin(t)) for q in np.linspace(0, math.tau, n+1)] for t, k in prof])
    UV = np.stack(np.broadcast_arrays(np.linspace(0, 2, n+1)[None], np.array([t for t, _ in prof])[:, None]*.3), -1)
    C = np.array([.55, .92, .98, .60, .60, .98, 1.])[:, None]*np.ones(n+1)
    M.grid(STONE, G, UV, C*.98, flip=False)
    t0, m0 = prof[-1][0], c+look_*r*1.0
    ring = G[-1][:-1]
    slit = [c+look_*r*.93+b*math.sin(t)*r*.34+a*math.cos(t)*r*.09 for t in np.linspace(0, math.tau, n+1)[:-1]]
    lip = [v+look_*r*.075 for v in slit]
    for i in range(n):
        j = (i+1) % n
        for q, k in (([ring[i], ring[j], lip[j], lip[i]], 1.), ([lip[i], lip[j], slit[j], slit[i]], .45)):
            if np.cross(q[1]-q[0], q[2]-q[0]) @ look_ < 0 and k == 1.:
                q = q[::-1]
            M.quad(STONE, *q, None, k)
    M.poly(STONE, slit, None, .16)
    unstretched(M, 1.9)
    unstretched(I, 1.9)
    print("head", note, M.count, I.count)
    return dict(Head=M, HeadHall=I)
