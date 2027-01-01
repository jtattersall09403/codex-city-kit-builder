"""What two peoples make of dead beasts: the Hutan-Tzel's masts, posts, hedges and totems, and the Naga's ribs, hides, spears and trophies. z = 0 is the ground."""
import leviathan
import pelt as worked
import slough  # noqa: F401  (adds SrSlough)
from scipy.interpolate import CubicSpline, PchipInterpolator
from lite import grown  # noqa: E402
from stock import *  # noqa: F403
from stock import YARN, BEAST, COPPER, DARK, DYES, IRON, NAGA, REED, SPIKE, WOOD, Mesh, V, Z, beasts, chance, cover, craft, math, np, unit, works


# ------------------------------------------------------------------------------------------------ black bone: the storm mast set
import weave  # noqa: E402


def vertebra(m, a, b, r, seed=0, wings=True, col=1., row="black"):
    """One tail bone from a to b: a waisted body and four blunt wings where the muscle hung."""
    R = chance(("vert", seed))
    a, b = np.asarray(a, float), np.asarray(b, float)
    f = unit(b-a)
    L = np.linalg.norm(b-a)
    beasts.bone(m, [a, (a+b)/2, b], [r*1.12, r*.72, r*.98], BEAST, row, 7 if row == "black" else 12, knob=(1.12, 1.15), seed=seed, step=L/4, col=col)
    if not wings:
        return
    x = unit(np.cross(f, V(.3, .9, .1)))
    y = np.cross(f, x)
    t0 = R.uniform(-.3, .3)
    for k in range(4):
        t = t0+k*math.pi/2
        d = x*math.cos(t)+y*math.sin(t)
        s = 1.5 if k % 2 == 0 else 1.0
        p = a+f*L*.62
        beasts.bone(m, [p, p+d*r*1.1*s+f*L*.10, p+d*r*1.9*s+f*L*(.34 if k % 2 == 0 else .2)], [r*.42, r*.26, .012], BEAST, "black", 5, flat=.6, seed=seed+k, step=r*1.4, col=col)


def mast(high=14., r=.34, curl=1.6, joints=None, seed=0, driven=True, face=0.):
    """The lightning mast: tail bones pinned end to end, each joint smaller, the tip curled over. A pin of pale bone stands through every joint;
    driven=False leaves the last one half out."""
    m = Mesh()
    n = joints or max(5, round(high/1.05))
    s = np.linspace(0, 1, n+1)**.93
    bend = lambda t: curl*max(0, (t-.62)/.38)**2.2
    P = [V(math.cos(face)*bend(t), math.sin(face)*bend(t), high*t-.55*curl*max(0, (t-.80)/.2)**2) for t in s]
    P[0] = V(0, 0, -.6)
    for i in range(n):
        k = r*(1-.80*(i+.5)/n)
        vertebra(m, P[i], P[i+1], k, seed=seed*31+i, wings=i > 0)
        if i:
            d = V(math.cos(i*2.4), math.sin(i*2.4), .1)
            out = .55 if (i == n-1 and not driven) else .10
            beasts.bone(m, [P[i]-d*(k*1.15+.12), P[i]+d*(k*1.15+out)], [.030, .036], BEAST, "bone", 6, knob=(1.5, None), step=.3)
            if i % 2 == 0:
                craft.bind(m, P[i]-Z*.10, unit(P[i+1]-P[i]), k*1.05, 4, REED, .022, col=.7)
    spark = craft.Stock("SrGlass", dict(all=(.20, .235)), 1., "glass")          # what the bone still holds: thin blue fire that climbs it
    for i in range(2, n, 2):
        k = r*(1-.80*(i+.5)/n)*1.9+.05
        T2 = np.linspace(0, 1, 9)
        craft.rope(m, [P[i-1]+(P[i+1 if i+1 <= n else i]-P[i-1])*t+V(k*math.cos(5*t+i+(j % 2)*.5), k*math.sin(5*t+i+(j % 2)*.5), 0) for j, t in enumerate(T2)], .010, spark, "all", sides=3, tail=False, col=np.array([.42, .68, 1.]))
    t = P[-1]
    beasts.bone(m, [t, t+unit(t-P[-2])*.6+V(0, 0, -.1), t+unit(t-P[-2])*1.0-Z*.45], [r*.22, r*.13, .008], BEAST, "black", 6, step=.3)
    m.hull([V(x, y, z) for x in (-r, r) for y in (-r, r) for z in (-.5, high*.65)])
    return m


def bonepost(high=4.8, r=.30, seed=0, collar=True):
    """A post of a wamasu's leg bones bound together, to carry a hut or a deck at `high`. collar: the ring of sap rubber between it and what it carries."""
    m = Mesh()
    R = chance(("post", seed))
    n = 4
    for k in range(n):
        a = k*2*math.pi/n+R.uniform(-.2, .2)
        d = V(math.cos(a), math.sin(a), 0)*r*.52
        tw = V(math.cos(a+.9), math.sin(a+.9), 0)*r*.52
        cut = high*R.uniform(.42, .58)
        j = d*(1-cut/high)+tw*cut/high
        beasts.bone(m, [d*1.5-Z*.6, (d*1.2+j)/2+Z*cut*.5, j+Z*cut], [r*.42, r*.33, r*.42], BEAST, "black", 7, knob=(None, 1.25), seed=seed+k)
        beasts.bone(m, [j+Z*(cut-.05), (j+tw)/2+Z*(cut+high)/2, tw+Z*(high-.1)], [r*.42, r*.32, r*.44], BEAST, "black", 7, knob=(1.25, 1.2), seed=seed+k+9)
        if k % 2 == 0:
            beasts.bone(m, [d*1.6+Z*high*.18, d*3.4+Z*(high*.18+.5), d*4.6+Z*(high*.18+1.25)], [r*.22, r*.15, .008], BEAST, "black", 5, seed=k)
    for t in (.12, .34, .52, .74, .90):
        craft.bind(m, (0, 0, high*t), Z, r*1.12, 5, REED, .030, sides=9, col=.62)
    if collar:
        craft.turned(m, (0, 0, high-.34), Z, [(0, r*1.15), (.03, r*1.7), (.16, r*1.95), (.28, r*1.7), (.32, r*1.2)], BEAST, "eel", sides=14, col=.34)
    m.hull([V(x, y, z) for x in (-r*1.2, r*1.2) for y in (-r*1.2, r*1.2) for z in (-.5, high)])
    return m


def stakes(line, high=1.9, who=SPIKE, gap=(), lean=.18, seed=0, burnt=False, bones=.16, every=.30):
    """A hedge of sharpened stakes along points on the ground (x, y, z), its heads leaning out to the left of the line, a second row slanting through
    it at knee height. gap: (metres from, to) left open. bones: how many are black bone."""
    m = Mesh()
    P = [V(*p) if len(p) == 3 else V(*p, 0) for p in line]
    R = chance(("stakes", seed))
    d = np.r_[0, np.cumsum([np.linalg.norm(b-a) for a, b in zip(P, P[1:])])]
    at = lambda s: V(*[np.interp(s, d, [p[k] for p in P]) for k in range(3)])
    s, k = .1, 0
    while s < d[-1]:
        if any(a < s < b for a, b in gap):
            s += every
            continue
        p, u = at(s), unit(at(min(s+.2, d[-1]))-at(max(s-.2, 0)))
        o = V(-u[1], u[0], 0)
        h = high*R.uniform(.78, 1.18)
        tip = p+Z*h+o*h*lean*R.uniform(.5, 1.5)+u*R.uniform(-.08, .08)
        if R.random() < bones:
            beasts.bone(m, [p-Z*.4, (p+tip)/2-o*.10, tip+Z*.35], [.075, .065, .006], BEAST, "black", 6, seed=k)
        else:
            c = R.uniform(.75, 1.05)
            works.pole(m, p-Z*.4, p+(tip-p)*.86, R.uniform(.05, .075), who.wood, seed=k, sides=5, col=c, caps=(False, False), taper=.92)
            craft.turned(m, p+(tip-p)*.855, tip-p, [(0, .058), (.34, .004)], WOOD if burnt else who.wood, "beam1", sides=5, col=(.28 if burnt else 1.25), cap=False)
        if k % 4 == 1:
            q = p+o*.75+Z*.95+u*R.uniform(-.2, .2)
            works.pole(m, p-o*.35-Z*.25, q, .045, who.wood, seed=k+77, sides=5, col=.9, caps=(False, False))
            craft.turned(m, q-unit(q-p)*.02, q-(p-o*.35), [(0, .043), (.26, .004)], who.wood, "beam1", sides=5, col=1.2, cap=False)
        s += every*R.uniform(.8, 1.25)
        k += 1
    for z in (.45, 1.15):
        S = [t for t in np.arange(.05, d[-1], .8)]
        for a, b in zip(S, S[1:]):
            if not any(x < b and y > a for x, y in gap):
                u = unit(at(b)-at(a))
                o = V(-u[1], u[0], 0)
                off = o*(z*lean-.07)
                works.pole(m, at(a)+Z*z+off-u*.06, at(b)+Z*(z+R.uniform(-.05, .05))+off+u*.06, .032, who.wood, seed=int(a*7), sides=5, col=.8, taper=1.)
                craft.turns(m, at(a)+Z*z+off, V(0, 0, 1), .15, .17, 3, .013, REED, col=.7)
                m.solid((at(a)+at(b))/2+Z*high/2, (np.linalg.norm(b-a), .3, high), math.atan2(u[1], u[0]))
    return m


def totem(high=3.4, r=.24, who=SPIKE, kind="beast", seed=0, split=False, paint=True):
    """A carved post: bands of notches, scales and a face, white paint rubbed into the cuts. kind: beast (a jaw and a crest), stake (a grave's own:
    rings for years, a smooth head), oar (a blade at the head). split: cloven by lightning, its halves apart."""
    m = Mesh()
    R = chance(("totem", kind, seed))
    wood = who.wood
    white = np.array([2.6, 2.5, 2.3]) if wood is DARK else np.array([1.5, 1.45, 1.35])

    def shaft(o, tilt, half=None):
        q = lambda h: o+V(tilt*h, 0, h)
        z, k, prof = -.6, 0, []
        while z < high-.02:          # one trunk, waisted at every band, its grain running up it
            t = min(R.choice((.16, .22, .30)) if z > 0 else .6, high-z)
            w = r*(1-.22*max(z, 0)/high)*R.uniform(.97, 1.04)*(1. if k % 3 else .90)
            prof += [(z+.6+.01, w*.80), (z+.6+.035, w), (z+.6+t-.025, w), (z+.6+t-.002, w*.80)]
            if paint and k % 3 == 1 and z > 0:
                craft.turned(m, q(z+t*.30), V(tilt, 0, 1), [(0, w*.99), (.004, w*1.012), (t*.36, w*1.012), (t*.36+.004, w*.99)], BEAST, "bone", sides=9, col=.95, cap=False)
            if k % 3 == 2 and z > .1:          # a ring of teeth cut proud
                for j in range(7):
                    a = j*2*math.pi/7+k
                    d = V(math.cos(a), math.sin(a), 0)
                    craft.member(m, q(z+.03)+d*w*.90, q(z+t-.03)+d*w*1.12, w*.42, w*.2, wood, "beam0", arris=0, up=d, col=1.15)
            z += t
            k += 1
        craft.turned(m, q(-.6), V(tilt, 0, 1), prof, wood, "beam0", sides=9, col=.95, cap=True)
        return q(high)
    top = shaft(V(0, 0, 0), 0.) if not split else shaft(V(.16, 0, 0), .11)
    if split:
        high *= .82
        shaft(V(-.16, 0, 0), -.13)
        high /= .82
    if kind == "beast":
        for s in (-1, 1):          # an open jaw looking out, eyes of shell, a crest of spines
            beasts.bone(m, [top+V(0, s*r*.5, -.30), top+V(r*1.6, s*r*.42, -.22), top+V(r*3.0, s*r*.22, -.02)], [r*.34, r*.24, .02], BEAST, "black" if who.trim == "spike" else "bone", 6, seed=s+1)
            beasts.bone(m, [top+V(0, s*r*.5, .06), top+V(r*1.7, s*r*.42, .16), top+V(r*3.1, s*r*.14, .02)], [r*.42, r*.32, .03], BEAST, "black" if who.trim == "spike" else "bone", 6, seed=s+3)
            craft.turned(m, top+V(r*.75, s*r*.72, .20), V(.2, s, .15), [(0, r*.30), (.03, r*.26), (.05, .02)], BEAST, "shell", sides=8)
            for k in range(4):
                p = top+V(r*(1.2+k*.5), s*r*(.42-.06*k), .06)
                beasts.bone(m, [p, p+V(.01, 0, -.13+.015*k)], [.020, .003], BEAST, "bone", 4, step=.2)
        for k in range(4):
            p = top+V(-r*.2*k, 0, .16-.13*k)
            beasts.bone(m, [p, p+V(-.16-.05*k, 0, .30-.06*k), p+V(-.36-.06*k, 0, .44-.10*k)], [.05, .035, .004], BEAST, "black" if who.trim == "spike" else "horn", 5)
    elif kind == "stake":
        craft.turned(m, top-Z*.02, Z, [(0, r*.7), (.05, r*.95), (.20, r*.80), (.34, r*.30), (.38, .01)], wood, "beam0", sides=9, col=1.2)
    elif kind == "oar":
        craft.member(m, top-Z*.25, top+Z*1.25, .40, .07, wood, "beam0", up=(1, 0, 0), arris=.025, col=1.05, taper=.82, seed=seed)
        craft.bind(m, top-Z*.15, Z, r*.85, 5, REED, .018)
    m.hull([V(x, y, z) for x in (-r, r) for y in (-r, r) for z in (-.3, high)])
    return m


def bonegate(w=2.6, high=3.2, seed=0):
    """Two leg bones and a pelvis overhead, and a sill of slanting stakes that has to be stepped round: a way in that does not welcome."""
    m = Mesh()
    for s in (-1, 1):
        beasts.bone(m, [V(0, s*(w/2+.25), -.5), V(.05, s*(w/2+.12), high*.55), V(0, s*(w/2-.10), high)], [.20, .15, .19], BEAST, "black", 8, knob=(None, 1.35), seed=s+2)
        beasts.bone(m, [V(0, s*(w/2-.15), high-.05), V(.10, s*w*.28, high+.42), V(0, .06*s, high+.30)], [.17, .13, .20], BEAST, "bone", 8, knob=(1.2, 1.2), seed=s+5, col=np.array([.78, .70, .58]))
        craft.bind(m, (.06, s*w*.40, high+.20), (.1, -s, .9), .19, 6, REED, .024, sides=8, col=.6)
        beasts.bone(m, [V(0, s*(w/2-.05), high+.05), V(-.15, s*(w/2+.45), high+.75), V(-.05, s*(w/2+.40), high+1.7)], [.12, .09, .006], BEAST, "black", 6, seed=s+8)
        for z in (.5, high*.6, high-.12):
            craft.bind(m, (.02, s*(w/2+.20-.26*z/high), z), Z, .20, 5, REED, .026, sides=8, col=.65)
        m.hull([V(x, s*(w/2+y), z) for x in (-.2, .2) for y in (-.12, .38) for z in (-.3, high)])
    for i, y in enumerate(np.linspace(-w*.42, w*.42, 5)):
        beasts.bone(m, [V(.02, y, high+.22), V(.05, y+.02, high-.25-.12*(i % 2))], [.026, .018], BEAST, "bone", 5, knob=(1.5, 1.5), step=.3)
    return m


# ------------------------------------------------------------------------------------------------ pale bone: ribs, spine, skull
def rib(high=6., span=3.4, r=.26, seed=0, foot=.7, side=1):
    """One rib of a leviathan, its foot in the mud at (span, 0) and its head at (0, 0, high), bowed out on the way."""
    m = Mesh()
    s = side
    P = [V(s*span*1.0, 0, -foot), V(s*span*1.14, 0, high*.34), V(s*span*.92, 0, high*.72), V(s*span*.42, 0, high*.97), V(0, 0, high*.98)]
    C, q = beasts.bone(m, P, [r*.62, r*.95, r, r*.9, r*.8], leviathan.OLD, "smooth", 10, flat=.68, knob=(None, 1.3), seed=seed, up=(0, 1, 0), step=.72, col=np.array([.96, .90, .80]))
    for t, turns in ((.46, 3), (.70, 5)) if seed % 3 else ((.60, 5),):          # lashed where a beam or a skin was made fast, an end left hanging
        i = int(t*(len(C)-1))
        way = unit(C[i+1]-C[i-1])
        deep = np.cross((0, 1, 0), way)          # the rib is an oval: thin this way, broad along y
        craft.wrap(m, C[i], way, q[i]*1.44, q[i]*2.10, turns, REED, .026, up=(0, 1, 0), col=np.array([.80, .68, .54]), seed=seed)
        a = C[i]+V(0, -q[i]*1.06, 0)+way*.026*turns*.6          # its ends, tied off and left
        for k in (-1, 1):
            craft.rope(m, [a, a+V(0, -.05, .01)+deep*.05*k, a+V(0, -.06, -.22)+deep*.07*k, a+V(0, -.03, -.36-.1*(seed % 3)-.08*k)+deep*.05*k], .015, REED, sides=4, tail=False, col=.6)
    for a, b in zip(C[::2], C[2::2]):
        m.hull([p+V(x, y, 0) for p in (a, b) for x in (-r*.7, r*.7) for y in (-r*.6, r*.6)])
    return m


def spine(l=4.8, r=.42, seed=0, spikes=True, walk=True, down=0.):
    """A length of backbone along x, centred on z = 0, its spines up, each 1.2 m. walk: a plank way pegged along its top. down: radians its far end sinks, for a tail."""
    m = Mesh()
    n = round(l/1.2)
    for i in range(n):
        x = (i+.5)*l/n
        beasts.vertebra(m, V(x, 0, 0), (1, .03*math.sin(i*2.3+seed), .04*math.sin(i*1.7+seed)), Z, r*.86, l/n*.86, 905, leviathan.OLD, "smooth", 1.75, .15, 0 if walk else 1.35, np.array([.94, .88, .78])*(1-.10*((i*7+seed) % 3)), seed*5+i, (i > 0, True))
        if spikes:
            s = (-1) ** i*.5 if walk else 0
            beasts.bone(m, [V(x, s, .05) if walk else V(x-.02, 0, r*.80), V(x-.07, s*1.2, r*1.35), V(x-.17, s*1.5, r+.68), V(x-.42, s*1.7, r+1.20)], [r*.46, r*.30, r*.21, .010], leviathan.OLD, "fifth", 8, flat=.60, seed=i, step=.16, col=np.array([.90, .82, .68]))
    if not walk:          # its last joint, where it broke from the next: rings of growth, a pit in the middle, splits that run out from it
        c, rr = V((n-.5)*l/n+l/n*.46, 0, 0), r*.86
        A, Q = np.linspace(0, 2*math.pi, 31), np.linspace(.03, .99, 13)
        g = chance(("end", seed))
        ph = [g.uniform(0, 6) for _ in range(4)]
        split = [(g.uniform(0, 6.3), g.uniform(.35, 1.)) for _ in range(9)]
        cut = lambda a, q: max(math.exp(-((math.atan2(math.sin(a-a0-.25*q), math.cos(a-a0-.25*q))*q)/.035)**2)*(q < far+.15)*(q > .12) for a0, far in split)
        ringed = lambda a, q: .5+.5*math.sin(34*q+1.1*math.sin(3*a+ph[0])+.6*math.sin(7*a+ph[1]))
        G = np.array([[c+V(-.10*rr*(1-q*q)+.030*rr*ringed(a, q)-.07*rr*cut(a, q)-.16*rr*math.exp(-(q/.16)**2), rr*q*math.cos(a)*(1+.03*math.sin(3*a+ph[2])), rr*q*math.sin(a)*(1+.03*math.sin(5*a+ph[3]))) for a in A] for q in Q])
        tone = np.array([[(.34+.58*ringed(a, q))*(1-.75*cut(a, q))*(1-.7*math.exp(-(q/.16)**2)) for a in A] for q in Q])
        beasts.skin(m, G, leviathan.OLD, "third", out=(1, 0, 0), tone=tone[..., None]*np.array([.92, .80, .64]))
    if walk:
        for i in range(round(l/.30)):
            x = (i+.5)*.30
            craft.member(m, (x, -.55, r+.06), (x+.02, .55, r+.06), .26, .045, WOOD, works.BOARDS[i % 4], arris=0, col=chance((seed, i)).uniform(.8, 1.1), seed=i)
        for y in (-.35, .35):
            works.pole(m, (0, y, r), (l, y, r), .05, WOOD, sides=5, taper=1.)
        m.solid((l/2, 0, r+.02), (l, 1.1, .14))
    if down:
        c_, s_ = math.cos(down), math.sin(down)
        lean_ = np.array([[c_, 0, s_], [0, 1, 0], [-s_, 0, c_]]).T
        for rows in m.parts.values():
            rows[:] = [(P @ lean_, uv, c, N if N is None else N @ lean_) for P, uv, c, N in rows]
    return m


def _skull(s, l, w, h):
    """The half width, the height of the crown and its foot along a long low skull, s from the neck (0) to the nose (1)."""
    W = np.interp(s, [0, .10, .30, .45, .62, .85, 1.], [.34, .46, .50, .44, .30, .22, .13])*w
    H = np.interp(s, [0, .10, .30, .45, .62, .85, 1.], [.62, .92, 1., .86, .60, .46, .30])*h
    return W, H


SINEW = np.array([.62, .50, .38])          # what they lace with
EMBER = craft.Stock("SrGlass", dict(all=(.20, .235)), 1., "glass")          # lamplight behind a skin


def girdle(m, z, c, deep=.07):
    """Where the edges of a mesh cross the heights about z: points (x, y) from c, for `wound(hull=)`."""
    out = []
    for rows in m.parts.values():
        for P, *_ in rows:
            P = np.asarray(P, float).reshape(-1, 3, 3)
            for h in (z-deep, z, z+deep):
                for i in range(3):
                    a, b = P[:, i], P[:, (i+1) % 3]
                    on = (a[:, 2]-h)*(b[:, 2]-h) < 0
                    if on.any():
                        a, b = a[on], b[on]
                        t = ((h-a[:, 2])/(b[:, 2]-a[:, 2]))[:, None]
                        out.append((a+(b-a)*t)[:, :2])
    return np.concatenate(out)-np.asarray(c, float)[:2]


def reach(points):
    """reach(points)(a): how far the outline drawn tight about the points lies from the origin, towards a; rounded a little, as a rope takes a corner."""
    import shapely
    q = shapely.MultiPoint(np.asarray(points)).convex_hull.buffer(.012).buffer(-.012)
    return lambda a: float(shapely.length(q.intersection(shapely.LineString([(0, 0), (3*math.cos(a), 3*math.sin(a))]))))


def wound(m, c, axis, r, turns=4, rope=.020, col=.7, seed=0, flat=1., side=(0, 1, 0), sides=5, step=20, loose=.35, hull=None):
    """One rope really wound round something: a helix whose turns lie on each other, its end tucked under and left hanging. flat: how thick the thing is square to `side`.
    hull: points of what it binds, from c, along x and y (`girdle`); the rope lies on their outline, whatever r is. Its axis is then straight up."""
    R = chance(("wound", seed))
    f = unit(axis)
    x = unit(np.asarray(side, float)-f*(np.asarray(side, float) @ f))
    y = np.cross(f, x)
    wob = [R.uniform(-.25, .25)*rope for _ in range(turns+2)]
    P = []
    far = reach(hull) if hull is not None else None
    for i in range(turns*step+1):
        a = i*2*math.pi/step
        k = i/step
        h = f*((k-turns/2)*rope*1.86+wob[int(k)]*(1-k % 1)+wob[int(k)+1]*(k % 1))
        if far:
            tuck = rope*(.86-1.5*max(0, 1-min(i, turns*step-i)/3))          # its two ends go in under the turns
            P.append(np.asarray(c, float)+h+V(math.cos(a), math.sin(a), 0)*(far(a)+tuck))
        else:
            P.append(np.asarray(c, float)+h+x*math.cos(a)*(r*flat+rope*.8)+y*math.sin(a)*(r+rope*.8))
    if loose:
        P += [P[-1]-Z*loose*.5+x*.02+y*.01, P[-1]-Z*loose+x*.01]
    craft.rope(m, P, rope, REED, sides=sides, tail=False, col=col)


def _shell(m, l, w, h, ns, nt, k=(1, 1, 1), inside=False, tone=1., full=True, cut=(0, 1, 2, 3, 4)):
    """The head's own skin over ns by nt points, its openings cut on a clean curve. Every point takes its place on the picture of `leviathan.paint`. cut: which openings."""
    F = leviathan
    HOLES = [F.HOLES[i] for i in cut]
    S = np.r_[np.linspace(0, .43, round(ns*.31), endpoint=False), np.linspace(.43, .93, round(ns*.58), endpoint=False), .93+.07*np.sin(np.linspace(0, 1, ns-round(ns*.31)-round(ns*.58))*math.pi/2)]
    U1 = np.r_[np.linspace(0, .84, round(nt*.74), endpoint=False), np.linspace(.84, F.WRAP, nt-round(nt*.74))]
    U = np.array([[(s, u) for u in U1] for s in S])
    for o in HOLES:          # wherever a line of the grid crosses an opening's edge, the nearer of its two points is moved onto it: every cell is then all in or all out
        for _ in range(4):
            r = F.ring(U[..., 0], U[..., 1], o)
            near = np.zeros(r.shape, bool)
            for ax in (0, 1):
                p, q = (r[:-1], r[1:]) if ax == 0 else (r[:, :-1], r[:, 1:])
                cross = (p-1)*(q-1) < -1e-9
                first = np.abs(p-1) < np.abs(q-1)
                A, B = (near[:-1], near[1:]) if ax == 0 else (near[:, :-1], near[:, 1:])
                A |= cross & first
                B |= cross & ~first
            near[0] = near[-1] = near[:, 0] = near[:, -1] = False
            for _ in range(8):
                r = F.ring(U[..., 0], U[..., 1], o)[near][:, None]
                U[near] = np.array(o[:2])+(U[near]-np.array(o[:2]))/r
    D = F.forms(U[..., 0], U[..., 1])*(1. if full else 0.)
    inn = np.zeros(U.shape[:2], bool)
    for o in HOLES:
        inn |= F.ring(U[..., 0], U[..., 1], o) < .985
    P2 = []
    for side in (-1, 1):
        P = np.array([[F.place(U[i, j, 0], side*max(U[i, j, 1], 1e-9), D[i, j], l, w, h) for j in range(len(U1))] for i in range(len(S))])*k
        P2.append(P)
        N = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1))
        N /= np.maximum(np.linalg.norm(N, axis=-1), 1e-9)[..., None]
        away = P-P[:, :1]*(1, 0, 0)-V(0, 0, .3*h)          # out of the head, or into it
        N *= np.sign((N*away).sum(-1).mean())*(-1 if inside else 1)
        N[:, 0, 1] = 0          # the two halves are lit as one at the crown
        N /= np.maximum(np.linalg.norm(N, axis=-1), 1e-9)[..., None]
        I, J = np.nonzero(~(inn[:-1, :-1] & inn[1:, 1:]) & ~(inn[1:, :-1] & inn[:-1, 1:]))          # with one corner in the opening its other three still make a triangle
        q = np.stack([np.stack([I, J], -1), np.stack([I+1, J], -1), np.stack([I+1, J+1], -1), np.stack([I, J+1], -1)], 1)
        c = P[q[:, :, 0], q[:, :, 1]]
        if (np.cross(c[:, 1]-c[:, 0], c[:, 2]-c[:, 0])*N[I, J]).sum() < 0:
            q = q[:, ::-1]
        low = inn[q[:, :, 0], q[:, :, 1]]
        odd = np.where(low.any(1), low[:, 0] | low[:, 2], (I+J) % 2 == 1)
        t = np.where(odd[:, None, None], q[:, [1, 2, 3, 1, 3, 0]], q[:, [0, 1, 2, 0, 2, 3]]).reshape(-1, 3, 2)
        t = t[~inn[t[:, :, 0], t[:, :, 1]].any(1)].reshape(-1, 2)
        a, b = t.T
        tri = np.arange(len(a)).reshape(-1, 3)
        front = U[a, b, 0].reshape(-1, 3).mean(1) > .5
        for f in (False, True):
            k_ = tri[front == f].ravel()
            if len(k_):
                mat, uv = F.sheet(U[a[k_], b[k_], 0], U[a[k_], b[k_], 1], f)
                m.tris(mat, P[a[k_], b[k_]], uv, tone, N[a[k_], b[k_]])
    return P2


def _rims(m, l, w, h, deep=(-.12, -.34, -.58), k=(1, 1, 1), n=30, tone=1.):
    """The thickness of the bone at each opening: a wall that goes in from the lip."""
    F = leviathan
    A = np.linspace(0, 2*math.pi, n+1)
    for side in (-1, 1):
        for o in F.HOLES:
            small = min(1., o[4]/.12)
            G, UV = [], []
            for r1, d in ((1.05, deep[0]*.55*small), (.985, deep[1]*.6*small), (.93, deep[1]*small), (.90, deep[2]*small)):
                g = []
                for a in A:
                    s, u = o[0]+(o[3] if math.cos(a) > 0 else o[2])*math.cos(a), o[1]+o[4]*math.sin(a)
                    for _ in range(5):
                        r = float(F.ring(s, u, o))/r1
                        s, u = o[0]+(s-o[0])/r, o[1]+(u-o[1])/r
                    g.append(F.place(s, side*u, d+float(F.forms(s, u))*max(0., 1-abs(d)/.3), l, w, h)*k)
                G.append(g)
                UV.append([(a*.06*(1+o[4]*4)+o[0], float(F.OLD.v("third", .1+.8*(1.05-r1)/.15))) for a in A])
            G = np.array(G)
            c = np.array([.78, .42, .17, .06])[:, None, None]*np.array([1., .88, .74])*np.ones((4, n+1, 3))*tone
            mid = G[0].mean(0)
            f = np.cross(G[0, 1]-G[0, 0], G[2, 0]-G[0, 0]) @ (mid-G[0, 0]) < 0
            m.grid(F.OLD.mat, G, np.array(UV), c, True, flip=bool(f))


def _panes(m, l, w, h, k=(1, 1, 1), n=(0, 1, 3)):
    """The openings as the band closed them: skins of two or three beasts laced to the bone, daylight and lamplight between them where they do not meet."""
    from sheets import field
    F = leviathan
    stains = field.noise(91, 2, 60, 1.2, shape=(256, 256))
    for side in (-1, 1):
        for i in n:
            o = F.HOLES[i]
            f = lambda a, b, o=o, d=-.17: F.place(o[0]+(o[3] if a > 0 else o[2])*a, side*(o[1]+o[4]*b*(1-o[5]*max(a, 0))), d, l, w, h)*k
            out = f(0, 0, d=1.)-f(0, 0, d=0.)
            g = lambda a, b, f=f: f(a, b, d=-.30)
            U1, T1 = np.linspace(-1.04, 1.06, 9), np.linspace(-1.04, 1.04, 5)          # a hide behind them so thin that the lamp comes through it, sewn of many pieces
            q = np.array([[g(a, b)-(f(a, b, d=0.)-f(a, b, d=-1.))*.05*math.cos(a*1.5)*math.cos(b*1.5) for b in T1] for a in U1])
            c0 = i*2+(side > 0)
            uv = np.array([[((c0 % 3+.03+.94*(b+1.04)/2.08)/3, ((c0//3) % 2+.04+.92*(a+1.04)/2.10)/2) for b in T1] for a in U1])
            n0 = np.cross(q[4, 3]-q[4, 2], q[5, 2]-q[4, 2]) @ out < 0
            m.grid("SrLit", q, uv, np.array([1., .92, .84]), True, flip=bool(n0))
            sets = {0: (((-1.02, -.96), (.97, -.86), (1.0, .70), (-1.0, .96)),),
                    1: (((-1.03, -.74), (-.40, -.90), (-.50, .98), (-.94, .74)), ((-.385, -.90), (.21, -.90), (.10, .97), (-.44, .90)), ((.31, -.97), (1.0, -.92), (1.0, .96), (.22, 1.03))),
                    3: (((-1.0, -.92), (.97, -.94), (.99, .96), (-1.0, .74)),)}[i]
            made = []
            for j, K in enumerate(sets):
                c = (np.array([.50, .52, .52]), np.array([.42, .42, .42]), np.array([.54, .50, .46]))[(j+i) % 3]

                def tone(p, j=j):          # thin in places, dark where it was folded on the beast
                    q_ = lambda k, o: stains[(p[:, 0]*k+o+j*41+i*13).astype(int) % 256, (p[:, 2]*k+o*2+side*17+j*7).astype(int) % 256]
                    a, b2 = q_(34, 0), q_(95, 60)
                    dark = np.clip(.8*a+.5*b2-.35, 0, 1)
                    return np.clip(np.array([.95, .88, .80])*(1+.12*b2)[:, None]+np.clip(-a-.6, 0, 1)[:, None]*.25-dark[:, None]*np.array([.44, .56, .58]), .10, 1)
                made.append(beasts.pelt(m, f, K, out, F.OLD, "raw", (6, 6, 6, 6) if i != 1 else (5, 10, 5, 10), sag=.085, pull=.034, fold=.034, thick=.016, cell=.100 if i == 1 else .112, col=c, tone=tone, seed=i*7+j+side, eyes=False, fans=((0, 0, .8, .06), (1, 1, -2.3, .055)) if j != 1 else ((0, 1, -.8, .06), (1, 0, 2.3, .04))))
            if i != 0:          # a hole in the greatest of them, mended with a piece of another
                K = ((-.86, -.22), (-.46, -.40), (-.38, .24), (-.74, .34)) if i == 1 else ((-.52, -.66), (.06, -.80), (.22, -.30), (-.34, -.14))
                g2 = lambda a, b, f=f: f(a, b, d=-.140)
                H, W = beasts.pelt(m, g2, K, out, F.OLD, "raw", (3, 4, 3, 4), sag=.0, pull=.008, fold=.005, thick=.012, cell=.12, col=np.array([.40, .27, .20]), seed=i+side+50, eyes=False)
                mid = np.mean([h2.mean(0) for h2 in H], axis=0)
                for e in range(4):
                    beasts.lace(m, H[e], [p+unit(p-mid)*.055-unit(out)*.01 for p in H[e]], W[e], REED, .0065, zigzag=False, col=SINEW*.8, seed=e+i, high=.012, sides=3)
            for j, (H, W) in enumerate(made):          # each edge out to the bone
                K = np.array(sets[j])
                for e in range(4):
                    inner = (e == 1 and j < len(sets)-1) or (e == 3 and j > 0)
                    if len(H[e]) == 0:
                        continue
                    if inner:
                        if e == 1:
                            o2 = made[j+1][0][3][::-1]
                            c = min(len(o2), len(H[e]))
                            beasts.lace(m, H[e][:c], o2[:c], W[e][:c], REED, .0075, col=SINEW*.6, seed=j+i, high=.014, sides=3, slack=.7)
                        continue
                    n2 = len(H[e])
                    T = (np.arange(n2)+.5)/n2
                    edge = [K[e]*(1-t)+K[(e+1) % 4]*t for t in T]
                    lip = lambda q, o=o, f=f: f(*q, d=-.045+.6*float(F.forms(o[0]+(o[3] if q[0] > 0 else o[2])*q[0], o[1]+o[4]*q[1]*(1-o[5]*max(q[0], 0)))))
                    B = np.array([lip(q/max(np.hypot(*q), .8)*1.03) for q in edge])          # to holes in the lip's own edge, not out over the face
                    near = np.argmin(np.linalg.norm(H[e][:, None]-B[None], axis=-1), axis=1)
                    beasts.lace(m, H[e], B[near], W[e], REED, .0095, zigzag=False, col=SINEW*.8, seed=e+j*5, high=.014, sides=3)


def _nose(p, l):
    """The nose lies off the ground, so that the teeth hang free of the mud: every point of the head lifted towards it."""
    t = np.clip((p[..., 0]+1.5)/2.3, 0, 1)
    return p+np.stack([0*p[..., 0], 0*p[..., 0], .30*t**2*(3-2*t)+.10*np.clip(p[..., 0]/(.58*l), 0, 1.1)], -1)


def _teeth(l, w, h, side):
    """One side's teeth (side -1 or 1), each in a swollen socket with a dark ring round its neck, some snapped, and the new ones coming up behind them."""
    m, F, s = Mesh(), leviathan, side
    R = chance(("teeth", side))
    dirt = np.array([.80, .68, .52])
    for i, (q, L) in enumerate(F.TEETH):
        p = F.place(q, s*1.07, float(F.forms(q, 1.0))*.45, l, w, h)
        r = .046+.074*L
        way = unit(V(.16+.05*math.sin(i*2.1), s*(.10+.06*math.cos(i*1.7)), -1))
        snap = ({3: .34, 11: .45} if s > 0 else {5: .40, 9: .30}).get(i, 0.)
        beasts.fang(m, p+Z*.06, way, .12+L*.82, r, BEAST, "bone", bend=V(-.42*L*(1+.4*math.sin(i*1.3)), -s*.12*L, 0), blunt=snap, seed=i, sides=12, rings=9, flat=.72, foot=(.20, .11, .05), body=(.88, .76, .56), tip=(1., .95, .84))
        x = unit(np.cross(way, (0, 1., 0)))
        y = np.cross(way, x)
        A = np.linspace(0, 2*math.pi, 13)
        G = np.array([[p+Z*.06+way*d+(x*math.cos(a)+y*.92*math.sin(a))*r*k*(1+.07*math.sin(3*a+i)+.05*math.sin(5*a+2*i)) for a in A] for k, d in ((1.62, -.09), (1.52, .00), (1.30, .050), (1.08, .058), (.92, .030))])
        c = np.array([.30, .40, .36, .15, .05])[:, None, None]*dirt*np.ones((5, 13, 3))
        uv = np.array([[(q*3+a*r/4., float(F.OLD.v("tenth", .1+.18*k))) for a in A] for k in range(5)])
        f = np.cross(G[0, 1]-G[0, 0], G[1, 0]-G[0, 0]) @ (G[0, 0]-G[0, :-1].mean(0)) < 0
        m.grid(F.OLD.mat, G, uv, c, True, flip=bool(f))
        if i % 3 != 1:
            b = F.place(q+.014, s*1.07, 0, l, w, h)+V(0, -s*.17, .05)
            beasts.fang(m, b, unit(V(.1, s*.05, -1)), .10+L*.45*R.uniform(.7, 1.1), r*.72, BEAST, "bone", bend=V(-.14*L, 0, 0), seed=i+40, sides=8, rings=5, flat=.8, foot=(.16, .09, .04), body=(.66, .56, .40), tip=(.85, .78, .62))
    for rows in m.parts.values():
        rows[:] = [(_nose(p, l), a, c, n) for p, a, c, n in rows]
    return m


def skull(l=8.4, w=5.2, h=3.5, inside=False, seed=0, teeth=True, door=True, part="bone"):
    """A leviathan's skull lying on its upper jaw's edge along x, nose at +x, big enough for a room: the brain-case behind, the snout before it. inside: the same bone
    from within. `part` of it, `bone` or `skins` (the hides over its openings, their seams, the logs along its foot). The way in is at the back (-x), where the spine was, hides hung round it; the eye sockets are its two windows. Its form and its picture are leviathan.py's."""
    if part == "teeth":          # a model of their own, `seed` the side they are on
        return _teeth(l, w, h, seed)
    if inside:
        return _within(l, w, h, door)[part]
    m = Mesh()
    F = leviathan
    Pl, Pr = _shell(m, l, w, h, 92, 38)
    _rims(m, l, w, h, n=24)
    _panes(m, l, w, h)
    at = lambda s, t, d=0.: F.place(s, t, d+float(F.forms(s, abs(t))), l, w, h)
    old = F.OLD
    for s in (-1, 1):
        # the bar that runs from the eye down round the back of the head, grown into it at both ends; and the one over it
        beasts.bone(m, [at(.316, s*.84, -.24), at(.292, s*.885, .04), at(.235, s*.955, .13), at(.13, s*.93, .15), at(.055, s*.85, .11), at(.02, s*.72, .02)], [.13, .15, .165, .15, .17, .14], old, "third", 12, step=.22, seed=s+6, col=np.array([.92, .88, .80]))
        beasts.bone(m, [at(.035, s*.40, -.05), at(.12, s*.40, .06), at(.22, s*.385, .08), at(.30, s*.37, -.04)], [.11, .14, .13, .10], old, "fifth", 10, step=.25, seed=s+8)
        # the bone over the socket: a strut from the brow to the snout, as thick as an arm
        beasts.bone(m, [at(.405, s*.500, -.10), at(.45, s*.525, .02), at(.52, s*.565, .03), at(.585, s*.605, -.09), at(.625, s*.63, -.34)], [.13, .095, .085, .11, .07], old, "fifth", 9, step=.22, seed=s+12, col=np.array([.90, .85, .76]))
        # the upper socket has a ring of its own, standing clear of the head all round
        o = F.HOLES[0]
        loop = []
        for a in np.linspace(0, 2*math.pi, 17):
            q, t = o[0]+1.17*(o[3] if math.cos(a) > 0 else o[2])*math.cos(a), o[1]+1.17*o[4]*math.sin(a)
            loop.append(at(q, s*t, .035+.03*math.sin(2*a+1)))
        beasts.bone(m, loop, [.125+.018*math.sin(3*a+.5) for a in np.linspace(0, 2*math.pi, 17)], old, "third", 12, step=.24, seed=s+18, col=np.array([.93, .88, .78]))
        # the bridge that parts the nostril
        beasts.bone(m, [at(.800, s*.555, -.12), at(.826, s*.500, -.02), at(.866, s*.452, -.01), at(.925, s*.425, -.10)], [.070, .045, .042, .075], old, "fifth", 9, step=.16, seed=s+15, col=np.array([.88, .82, .72]))
        # horns over the brow and down the cheek, ringed as they grew, one snapped
        for q, t, L, w3 in ((.36, .33, 1.35, .17), (.27, .30, 1.05, .15), (.17, .26, .75, .13), (.09, .24, .55, .11), (.12, .925, .85, .13), (.20, 1.0, .6, .11)):
            p, n3 = at(q, s*t, -.08), F.place(q, s*t, 1., l, w, h)-F.place(q, s*t, 0., l, w, h)
            beasts.horn(m, p, n3*L*.95+V(-.55*L, 0, .10*L*(t < .5)), L, w3, BEAST, seed=int(q*50), snap=q == .17 and s > 0, rings=25, sides=9, ridge=.17, band=.34, col=(.66, .74, .80))
    def arch(p):          # the cheek bone springs clear of the ground from the first tooth back to the jaw's hinge
        b = np.interp(p[..., 0]/l+.42, [.07, .16, .33, .465], [0, 1, .92, 0])
        b = b*b*(3-2*b)
        z = p[..., 2]
        return np.concatenate([p[..., :2], np.where(z < 1.08, 1.08-(1.08-z)*(1-.50*b), z)[..., None]], -1)
    for rows in m.parts.values():
        rows[:] = [(arch(p), a, c, n) for p, a, c, n in rows]
    Pl, Pr = arch(Pl), arch(Pr)
    _shell(m, l, w, h, 18, 10, (1, .84, .92), False, .035, False, (0, 1, 3))          # the dark of the head behind it
    _shell(m, l, w, h, 18, 10, (1, .83, .91), True, .05, False, (0, 1, 3))
    for s in (-1, 1):
        # the lower jaw's end, still at its hinge: a knuckle under the cheek, a foot that has sunk, one bar that runs forward into the mud and a lipped plate over it
        q = at(.035, s*.96, 0)
        o = lambda x, y, z: (q[0]+x, q[1]+s*y, z)
        limb = [(o(-.10, -.10, .92), o(.12, .02, .62), .30, .36), (o(.12, .02, .62), o(.02, .0, -.20), .34, .46), (o(.02, 0, -.10), o(-.34, .10, -.42), .34, .24),
                (o(.10, .02, .42), o(1.00, .10, .24), .30, .23), (o(1.00, .10, .24), o(1.95, .06, -.06), .23, .15), (o(1.95, .06, -.06), o(2.75, -.06, -.50), .15, .08),
                (o(-.30, .08, .74), o(.50, .14, .80), .15, .17), (o(.50, .14, .80), o(1.35, .06, .66), .17, .09), (o(.10, .20, .05), o(.62, .36, -.34), .20, .12)]

        def hinge(P, limb=limb, s=s, o=o):
            d = beasts.capsules(P, limb, .13)
            for c, r2 in ((o(.10, .42, .50), .15), (o(.62, .36, .52), .13), (o(-.22, .34, .30), .14), (o(1.1, .34, .30), .09)):
                d = np.maximum(d, -(np.linalg.norm(P-np.array(c), axis=-1)-r2))
            return d+.022*np.sin(P[..., 0]*9+s)*np.sin(P[..., 1]*10+2)*np.sin(P[..., 2]*9)+.009*np.sin(P[..., 0]*27)*np.sin(P[..., 1]*25+s)*np.sin(P[..., 2]*23)
        foot = V(q[0], q[1], 0)
        beasts.carved(m, hinge, foot+V(-.85, -.75, -.60), foot+V(2.95, .75, 1.35), .050, 1700, old, "third", (1, 0, 0), np.array([.90, .82, .68]), lambda p, k: 1-np.clip((.30-p[:, 2])/.55, 0, 1)[:, None]*np.array([.50, .58, .68]), keep=lambda p: p[:, 2] > -.42, deep=.09, dark=.78, seed=s+20)
    up = lambda p: _nose(p, l)
    for rows in m.parts.values():
        rows[:] = [(up(p), a, c, n) for p, a, c, n in rows]
    Pl, Pr = up(Pl), up(Pr)
    _door(m, [p*(1, .97, .97) for p in np.concatenate([Pl[0][:-6][::-1], Pr[0][:-6]])], door)
    for P in (Pl, Pr):          # what stops a walker: broad plates
        a, b = max(1, len(P)//20), max(1, P.shape[1]//7)
        for i in range(0, len(P)-1, a):
            for j in range(0, P.shape[1]-1, b):
                q = P[np.ix_(sorted({i, min(i+a, len(P)-1)}), sorted({j, min(j+b, P.shape[1]-1)}))].reshape(-1, 3)
                m.hull(np.concatenate([q, q*(1, .93, .94)]))
    full = np.concatenate([Pl, Pr], 1)          # and the head is no hollow to stand in: a body a slice, down to the ground (its room is a cell of its own)
    for a, b in zip(np.linspace(0, len(full)-1, 9).astype(int), np.linspace(0, len(full)-1, 9).astype(int)[1:]):
        q = full[[a, (a+b)//2, b]].reshape(-1, 3)*(1, .95, .96)
        m.hull(np.concatenate([q[::3], q[::3]*(1, .90, 0)-Z*.5]))
    return m


def _within(l, w, h, door=True):
    """The brain-case as a room: bone that folds from every joint of the crown, great skins laced edge to edge over the openings, squared logs under them, a wall of bone where the snout begins."""
    m, far = Mesh(), Mesh()          # the bone, and what people brought into it
    F, old = leviathan, leviathan.OLD
    k = np.array([1, .94, .955])
    END = .60
    n, q = 124, 42
    from sheets import field
    lump = field.noise(77, 2, 30, 1.25, shape=(256, 256))          # it grew unevenly: knuckles and dimples a hand wide
    fold_ = field.noise(78, 2, 14, 1.0, stretch=.35, shape=(256, 256))
    pick = lambda f, s, u: float(f[int(s*400) % 256, int(u*190+70) % 256])
    beat = crownbeat(-.42*l+.25, l*(END-.42)-.05)[0]/l+.42          # each joint of the crown sends a rib of bone down into the wall

    def relief(s, u):          # inward, metres
        rib = max(math.exp(-((s-b+.018*u-.012*math.sin(9*u+b*40))*l/(.085+.05*u))**2) for b in beat)
        d = .15*(rib-.42)*np.interp(u, [.02, .10, .22, .40, .60], [.3, 1., .85, .40, 0.])+.045*math.sin(7*s*l/2+3*u)*math.sin(5*u*2.2+s*9)
        d += .10*sum(math.exp(-((s-c-.02*math.sin(5*u))/.016)**2) for c in (.045, .315, .468))*np.interp(u, [.1, .3, .9], [.2, 1., .6])
        d -= .02*sum(math.exp(-(((s-(b+c)/2)*l/.17)**2+((u-.15)/.075)**2)) for b, c in zip(beat, beat[1:]))          # and a socket opens between two
        c = pick(fold_, s, u)
        d += .028*pick(lump, s, u)-.055*math.exp(-(c/.16)**2)*np.interp(u, [.04, .12, .7, .95], [0, 1, 1, 0])          # and long creases between, as of a brain that lay against it
        return d+.06*math.exp(-((s-END)/.03)**2)
    at = lambda s, t, d=0.: F.place(s, t, -d-relief(s, abs(t)), l, w, h)*k
    S, T = np.linspace(0, END+.002, n+1), np.linspace(-1, 1, 2*q+1)
    P = np.array([[at(s, t if abs(t) > 1e-9 else 1e-9) for t in T] for s in S])
    R = np.array([[relief(s, abs(t)) for t in T] for s in S])
    low = field.blur(np.tile(R, (3, 1)).astype('f4'), 5)[len(R):2*len(R)]
    c = np.clip(.56+1.7*(R-R.mean())+4.2*(R-low), .07, .95)*np.interp(np.abs(T), [0, .5, .85, 1.], [.95, .9, .75, .45])[None]
    smoke = np.array([[pick(lump, a*1.7+.2, abs(b)*1.9+(.4 if b > 0 else 0)) for b in T] for a in S])+.5*np.array([[pick(lump, a*.6+.5, abs(b)*.7+(.7 if b > 0 else 0)) for b in T] for a in S])
    c = np.clip(c*(1+.24*smoke), .05, .95)          # mottled by smoke and by what seeped through it
    beasts.skin(m, P, old, "wide", even=True, out=lambda p: V(0, 0, 1.2)-p*(0, 1, 1), tone=c[..., None]*np.array([.58, .485, .375])*(1-np.clip(.5-c, 0, .4)[..., None]*np.array([0, .30, .55])))
    # the wall at the end: the bone that closed the brain off from the snout, with a hollow in it
    W6, H6 = _skull(END, l, w, h)
    edge = np.array([at(END, t) for t in np.linspace(1e-6, 1, 60)])
    G, C = [], []
    cave = lambda y, z: math.exp(-((math.hypot(y/1.22, (z-.80)/1.36)*(1+.05*math.sin(5*math.atan2(z-.9, y)+1)))/.80)**8)
    rock = lambda y, z: .060*math.sin(6.1*y+2.3*z+1.5*math.sin(3*z))*math.sin(4.7*z-2.9*y+1)+.040*math.sin(13*y+4*math.sin(5*z))*math.sin(11*z+3*y)+.018*math.sin(29*y+3)*math.sin(25*z)
    for u in np.linspace(-1, 1, 41):
        g, e = [], []
        y = math.copysign(abs(u)**.9, u)*edge[-1][1]*1.03
        high = float(np.interp(abs(y), edge[:, 1], edge[:, 2]))+.05
        for b in np.linspace(0, 1, 27):
            z = b*max(high, .05)
            c0, r0 = cave(y, z), rock(y, z)
            d = .46*c0+r0*(.45+1.1*c0)          # a hollow in it where the brain's stalk went forward, its bone gone rough
            ring_ = math.hypot(y/1.22, (z-.80)/1.36)
            d -= .13*math.exp(-((ring_-1.0)/.10)**2)
            g.append(V(l*(END-.42)+d-.04, y, z-.02))
            e.append(np.clip((.62-2.2*r0)*(1-.90*c0)+.2*math.exp(-((ring_-1.0)/.10)**2), .035, .85))
        G.append(g)
        C.append(e)
    beasts.skin(m, np.array(G), old, "wide", even=True, out=(-1, 0, 0), tone=.34*np.array(C)[..., None]*np.array([.92, .80, .66]))
    m.solid((l*(END-.42)+.06, 0, H6/2), (.12, 2*W6, H6))
    blotch = field.noise(79, 2, 60, 1.15, shape=(256, 256))
    from scipy.ndimage import gaussian_filter, maximum_filter
    grid_u = np.linspace(0, 1, 61)
    full = np.array([[relief(a, b) for b in grid_u] for a in S])
    tight = gaussian_filter(maximum_filter(full, (9, 9)), (4, 3))          # a skin hauled tight touches the bone only where it stands out most
    span_ = lambda a, b: float(tight[min(n, max(0, round(a/S[-1]*n))), min(60, max(0, round(b*60)))])
    foot = {}          # how far down the side each place on the log's top is

    def sill(a, want=.765):
        k_ = round(a*100)
        if k_ not in foot:
            lo_, hi_ = .70, 1.
            for _ in range(18):
                mid = (lo_+hi_)/2
                lo_, hi_ = (mid, hi_) if F.place(a, mid, -span_(a, mid)-.03, l, w, h)[2]*k[2] > want else (lo_, mid)
            foot[k_] = lo_
        return foot[k_]
    for s in (-1, 1):
        def g(a, b, s=s):
            low_ = np.clip((b-.70)/max(sill(a)-.70, .02), 0, 1)
            return F.place(a, s*b, -span_(a, b)-.044-.075*low_*low_*(3-2*low_), l, w, h)*k
        out = lambda p, s=s: V(0, -s, -.35)
        e0, e1, e2, e3, e4 = (sill(a) for a in (.055, .290, .300, .470, .575))
        skins = dict(A=((.055, e0), (.292, e1), (.284, .640), (.060, .640)), B=((.060, .640), (.284, .640), (.345, .385), (.085, .345)), C=((.284, .640), (.466, .733), (.462, .435), (.345, .385)),
                     E=((.292, e2), (.470, e3), (.466, .768), (.284, .640)))
        hue = dict(A=(.66, .50, .42), B=(.80, .66, .56), C=(.54, .44, .37), E=(.50, .40, .33), D=(.62, .50, .42))
        fan = dict(A=((0, 1, -.75, .125), (1, 1, -2.4, .055)), B=((0, 0, .70, .130), (1, 1, -2.5, .051), (.5, 1, -1.57, .031)), C=((1, 1, -2.4, .058), (0, 0, .7, .031)), E=((1, 1, -2.4, .051), (0, 0, .6, .027)), D=((0, .5, 0., .034), (1, 1, -2.3, .044)))          # where the skin was hauled tight and gathers
        made = {}
        for i, (name, K) in enumerate(skins.items()):
            def tone(p, i=i, s=s):
                at_ = lambda f, k, o: f[(np.asarray(p[:, 0]*k+o+i*37+s*11)).astype(int) % 256, (np.asarray(p[:, 2]*k+p[:, 1]*k*.6+o*3+i*19)).astype(int) % 256]
                a, c2, f2 = at_(blotch, 26, 0), at_(blotch, 70, 50), at_(blotch, 150, 90)
                blood = np.clip(.9*a+.5*c2+.25*f2-.95, 0, 1)          # old blood that soaked in and dried at its edge
                pale = np.clip(-.8*a-.5*c2-.7, 0, 1)          # and places scraped thin
                c0 = np.array([.345, .375, .46])*(1+.14*c2+.07*f2)[:, None]+pale[:, None]*np.array([.16, .17, .18])
                return np.clip(c0*(1-blood[:, None]*np.array([.36, .70, .72])), .05, 1)
            made[name] = beasts.pelt(far, g, K, out, old, "raw", (7, 7, 7, 7), sag=.034, pull=0., fold=.019, thick=.012, cell=.052, eyes=False, hem=False, fans=fan[name], col=np.array(hue[name]), tone=tone, seed=i*3+s+20, down=(0, -s*.9, -.2), calm=.05)

        def along(a0, a1, n_=40):          # a seam's own line, a finger over the skins
            Q = [np.array(a0)*(1-t)+np.array(a1)*t for t in np.linspace(.012, .988, n_)]
            P_ = np.array([g(*q_) for q_ in Q])
            N_ = np.array([-(F.place(q_[0], s*q_[1], .1, l, w, h)-F.place(q_[0], s*q_[1], 0., l, w, h)) for q_ in Q])*k
            N_ /= np.linalg.norm(N_, axis=1)[:, None]
            return P_+N_*.012, N_
        sk = skins
        for j, (a0, a1, every, across, r_) in enumerate(((sk["A"][3], sk["A"][2], .052, .034, .0082), (sk["B"][1], sk["B"][2], .050, .036, .0082), (sk["A"][1], sk["A"][2], .056, .034, .0080), (sk["C"][1], sk["C"][2], .054, .034, .0080), (sk["E"][1], sk["E"][2], .055, .030, .0076),
                                                         (sk["A"][0], sk["A"][1], .060, .036, .0086), (sk["E"][0], sk["E"][1], .060, .036, .0086),
                                                         (sk["B"][3], sk["B"][2], .062, .044, .0086), (sk["C"][3], sk["C"][2], .062, .044, .0086), (sk["A"][0], sk["A"][3], .070, .044, .0086), (sk["B"][0], sk["B"][3], .070, .044, .0086))):
            L_, N_ = along(a0, a1)
            from lite import drape          # a lip where two skins meet, drawn in at each stitch, and thongs over it
            drape.seam(far, L_, N_, REED, every*1.15, across*2.3, r_*1.15, .014, np.array([.66, .46, .30])*(1. if j < 5 else .85), .30, seed=j+s*7+20)
        T_ = np.linspace(-.06, 1.06, 13)          # where a seam gave, a thin pale skin behind it
        back_ = np.array([[F.place(a*(1-t)+b_*t, s*(lo_*(1-t)+hi_*t), -span_(a*(1-t)+b_*t, lo_*(1-t)+hi_*t)+.004, l, w, h)*k for t in T_] for (a, b_, lo_, hi_) in ((.284, .470, .625, .715), (.284, .470, .642, .752), (.284, .470, .659, .790))])
        g_ = np.cross(back_[0, 1]-back_[0, 0], back_[1, 0]-back_[0, 0]) @ np.array([0, -s, 0]) < 0
        far.grid(old.mat, back_, np.array([[(.05+.4*t, float(old.v("raw", .2+.25*v_))) for t in T_] for v_ in (0, .5, 1)]), np.array([.74, .60, .60]), True, flip=bool(g_))
        g3 = lambda a, b, s=s: F.place(a, s*b, -span_(a, b)-.100, l, w, h)*k          # a tear in another, mended with a piece of a paler beast
        K3 = ((.372, .520), (.436, .500), (.430, .618), (.380, .640))
        H3, W3 = beasts.pelt(far, g3, K3, out, old, "raw", (4, 5, 4, 5), sag=.0, pull=.012, fold=.008, thick=.010, cell=.07, col=np.array([.50, .36, .27]), seed=s+61, eyes=False)
        mid3 = np.mean([h3.mean(0) for h3 in H3], axis=0)
        for e_ in range(4):
            beasts.lace(far, H3[e_], [p+unit(p-mid3)*.045 for p in H3[e_]], W3[e_], REED, .0062, zigzag=False, col=SINEW*.7, seed=e_+s, high=.014, sides=3)
        L0, N0 = along(sk["E"][3], sk["E"][2])          # one seam gave: what is left of it is webbed over the hole
        L1, _ = along(sk["C"][0], sk["C"][1])
        pick_ = np.linspace(7, 38, 9).round().astype(int)
        beasts.lace(far, L0[pick_]-Z*.012, L1[pick_]+Z*.012, N0[pick_], REED, .0062, zigzag=True, col=SINEW, seed=s+5, high=.016, slack=.3, sides=3)
        for z, r, e, c3 in ((.20, .21, 0, .62), (.58, .19, .03, .72)):          # squared logs laid along the foot of the wall
            line = [(x, float(np.interp(x, S*l-.42*l, [p[-1][1] for p in P]))-.03-e) for x in np.linspace(-.42*l+.10, l*(END-.42), 7)]
            log(far, [V(x, s*y, z) for x, y in line], r, WOOD, c3, seed=int(z*50)+s)
        for q3, z in ((.515, .02),):          # a stub of bone where a bar was broken off, a cord's end round it
            b = at(q3, s*.665, -.05)
            d = V(-.16, -s*.46, -.08)
            beasts.fang(m, b, d, .66, .130, BEAST, "bone", bend=(.07, 0, .04), blunt=.16, seed=int(q3*90), foot=(.20, .15, .10), body=(.44, .40, .33), tip=(.36, .32, .26), rings=12, sides=14)
    _crown(m, at, -.42*l+.25, l*(END-.42)-.05, l)
    back = [p*(1, .985, .985) for p in P[1]]
    _door(m, back, door, .9, True)
    for i in range(0, n, 4):          # what stops a walker
        for j in range(0, 2*q, 6):
            c = P[np.ix_([i, min(i+4, n)], [j, min(j+6, 2*q)])].reshape(-1, 3)
            m.hull(np.concatenate([c, c*(1, 1.07, 1.06)]))
    return dict(bone=m, skins=far)


def log(m, line, r, stock=WOOD, col=.8, seed=0, sides=16):
    """A log along points, adzed to flats that wander along it, its grain along it, knots and hollows in it, its two ends cut."""
    R = chance(("log", seed))
    P = np.array(craft.smooth_path(line, .11))
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    x = np.cross(Z, T)
    x /= np.linalg.norm(x, axis=1)[:, None]
    y = np.cross(T, x)
    A = np.linspace(0, 2*math.pi, sides+1)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    p = [R.uniform(0, 6.3) for _ in range(6)]
    k = 1+.045*np.sin(3*A[None]+s[:, None]*1.1+p[0])+.030*np.sin(5*A[None]-s[:, None]*1.9+p[1])+.030*np.sin(s*2.3+p[2])[:, None]+.018*np.sin(s*7.1+p[3])[:, None]*np.sin(2*A[None]+p[4])
    for _ in range(max(1, round(s[-1]/.9))):          # where a branch was taken off
        a, c, w = R.uniform(0, 6.3), R.uniform(0, s[-1]), R.uniform(.05, .09)
        da = (A-a+math.pi) % (2*math.pi)-math.pi
        q = np.hypot(da[None]*r, s[:, None]-c)/w
        k += .16*np.exp(-q**2)-.13*np.exp(-(q/.5)**2)
    k[:, -1] = k[:, 0]
    G = P[:, None]+(r*k)[..., None]*(np.cos(A)[None, :, None]*x[:, None]+np.sin(A)[None, :, None]*y[:, None])
    u = s/stock.metres+R.random()
    v = stock.v("board%d" % (seed % 2), .08+.84*np.abs((np.arange(sides+1)/sides*2) % 2-1))          # not a beam row: its drawn adze cuts meet in a V round a log and read as joints
    c = np.clip(np.asarray(col, float)*(.72+.26*np.sin(A)[None]+1.9*(k-1)), .08, 1)
    f = np.cross(G[0, 1]-G[0, 0], G[1, 0]-G[0, 0]) @ (G[0, 0]-P[0]) < 0
    m.grid(stock.mat, G, np.stack(np.broadcast_arrays(u[:, None], np.asarray(v)[None]), -1), c, True, flip=bool(f))
    for e, way in ((0, -T[0]), (-1, T[-1])):
        q = [g for g in G[e, :-1]]
        q = q if np.cross(q[1]-q[0], q[2]-q[1]) @ way > 0 else q[::-1]
        m.poly(stock.mat, q, [(.03*math.cos(a), float(stock.v("end" if "end" in stock.rows else "beam0", .5+.45*math.sin(a)))) for a in A[:-1]], .55)
    return m


def joint(m, c, axis, r, L, up=(0, 0, 1), lobes=((90, 1.1, 20, 0, .5), (200, .8, 24, .1, .5), (340, .8, 24, .1, .5)), sides=20, rings=8, col=1., seed=0, dish=.14, row_=None, waist=.26):
    """One joint of a great backbone, grown in one piece: a waisted drum with thick rims and dished ends, and wings that swell out of it. c: its middle; axis: along the spine; r, L: its rim's
    radius and its length. lobes: (degrees round from the side towards `up`, how far out in r, how wide in degrees, where along -1 to 1, how long). 2 x sides x (rings+5) triangles."""
    g = np.random.default_rng(abs(int(seed)))
    f = unit(axis)
    x = unit(np.cross(np.asarray(up, float), f))
    y = np.cross(f, x)
    A = np.linspace(0, 2*math.pi, sides+1)
    X = np.r_[-1., -1., np.linspace(-1, 1, rings), 1., 1.]
    IN = np.r_[0., .55, np.ones(rings), .55, 0.]
    DEEP = np.r_[1., .75, np.zeros(rings), .75, 1.]*dish
    ph = g.uniform(0, 6, 4)
    body = (1-waist)+waist*np.abs(X)**2.2+.05*np.exp(-((np.abs(X)-.9)/.12)**2)
    B, D = np.meshgrid(A, X)
    q = body[:, None]*(1+.045*np.sin(2*B+ph[0])+.035*np.sin(5*B+ph[1]+2*D))
    hollow = np.zeros_like(q)
    for a, far, wide, w0, long in lobes:
        da = (B-math.radians(a)+math.pi) % (2*math.pi)-math.pi
        bump = np.exp(-(da/math.radians(wide))**2)*np.exp(-((D-w0)/long)**4)
        q += far*bump
        hollow += np.exp(-((np.abs(da)-math.radians(wide)*2.0)/math.radians(wide*.8))**2)*np.exp(-((D-w0)/.55)**2)
    q -= .13*np.clip(hollow, 0, 1.3)
    q[-1], q[0] = 0, 0
    q[1], q[-2] = q[2]*.62, q[-3]*.62
    off = X*L/2+np.r_[DEEP[:2]*L, np.zeros(rings), -DEEP[-2:]*L]
    G = np.asarray(c, float)+off[:, None, None]*f+(r*q)[..., None]*(np.cos(A)[None, :, None]*x+np.sin(A)[None, :, None]*y)
    G[:, -1] = G[:, 0]
    tone = np.clip(.95-.40*np.clip(hollow, 0, 1.2)+.10*(q/body[:, None]-1)-np.r_[.42, .28, np.zeros(rings), .28, .42][:, None], .2, 1)
    tone = tone[..., None]*(1-np.array([.04, .14, .26])*np.clip(1.1-tone, 0, 1)[..., None]*1.6)*np.asarray(col, float)
    old = leviathan.OLD
    v = old.v(row_ or leviathan.row(r), .03+.94*np.abs((np.arange(sides+1)/sides*2) % 2-1))
    run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G, axis=0), axis=-1).mean(1))]/old.metres+g.random()
    n0 = np.cross(G[4, 1]-G[4, 0], G[5, 0]-G[4, 0]) @ (G[4, 0]-(np.asarray(c)+off[4]*f)) < 0
    m.grid(old.mat, G, np.stack(np.broadcast_arrays(run[:, None], np.asarray(v)[None]), -1), np.clip(tone, 0, 1), True, flip=bool(n0))
    return m


def crownbeat(x0, x1):
    """Where the joints of a crown stand between x0 and x1: their middles, and how long each is."""
    n = max(2, round((x1-x0)/.56))
    return x0+(np.arange(n)+.5)*(x1-x0)/n, (x1-x0)/n


def _crown(m, at, x0, x1, l, r=.27, seed=3):
    """The backbone as it shows in the roof: whole joints half sunk in the bone, their arms running out into its ribs, corded together, the cords hanging slack under them."""
    import weave
    X, L = crownbeat(x0, x1)
    roof = lambda x: at(x/l+.42, 1e-6)[2]
    A = np.linspace(-1.75, 1.75, 33)
    Q = np.array([-.06, 0., .03, .12, .28, .46, .64, .80, .92, 1.])          # along one joint: a thick lip, a waist, and a collar that goes up under the next one's lip
    fat = np.array([.60, .97, 1.07, 1.10, 1.0, .90, .85, .84, .86, .80])
    dark = np.array([.10, .55, .95, 1., .92, .80, .66, .46, .24, .10])
    for i, x in enumerate(X):
        e = chance((seed, i))
        k = r*1.22*e.uniform(.95, 1.06)
        p = [e.uniform(0, 6) for _ in range(4)]
        P, C = [], []
        for q, f, c in zip(Q, fat, dark):
            g, t = [], []
            for a in A:
                x_ = x+L*(q-.5)+.07*math.cos(a*1.1)*(1-q)*-1+.012*math.sin(5*a+p[0])          # its lip hangs forward in the middle
                keel = 1+.10*math.exp(-(a/.30)**2)*(1-q)-.05*math.exp(-((abs(a)-.62)/.25)**2)+.018*math.sin(7*a+p[1]+4*q)+.10*max(0, abs(a)-1.1)
                g.append(V(x_, k*f*keel*math.sin(a)*1.12, roof(x_)+.02-k*f*keel*(math.cos(a)*.95+.05)))
                t.append(c*(1-.30*max(0, abs(a)-.7))*(.86+.12*math.sin(9*a+p[2]+6*q)*math.sin(4*a+p[3])))
            P.append(g)
            C.append(t)
        C = np.clip(np.array(C), .05, 1)[..., None]
        beasts.skin(m, np.array(P), leviathan.OLD, "wide", even=True, up=.5, out=lambda p_: V(0, p_[1], p_[2]-roof(p_[0])-.05), tone=C*np.array([.66, .56, .43])*(1-(1-C)*np.array([0, .12, .25])))
        for s in (-1, 1):          # a knob on either side, where its arm goes into the wall
            b = V(x-L*.20, s*k*1.10, roof(x-L*.2)-.10)
            weave.rock(m, b+V(0, s*.05, .0), (.085, .12, .075), leviathan.OLD, "third", np.array([.50, .42, .32])*e.uniform(.8, 1.1), i*2+s+40, cut=0, n=5, rough=.10)
        for j in range((4, 2, 3, 3)[i % 4]):          # cords wound under it, none like the next
            sag = e.uniform(.02, .09)
            lean_ = e.uniform(-.06, .06)
            T = np.linspace(-1, 1, 15)
            craft.rope(m, [V(x-L*(.52-.10*j)+lean_*t, k*1.26*math.sin(t*1.5), roof(x-L*.5)+.0-k*1.17*math.cos(t*1.5)-sag*(1-t*t)) for t in T], .0205, REED, sides=5, tail=False, col=e.uniform(.38, .52)*np.array([1., .86, .72]))


def _door(m, back, door=True, k=1., inside=False):
    """The back of the head, where the spine went in: hides across it, and a way in 1.1 wide."""
    x = back[len(back)//2][0]+.04
    Yr, Zr = np.array([p[1] for p in back]), np.array([p[2] for p in back])
    o = np.argsort(Yr)
    top = lambda y: float(np.interp(y, Yr[o], Zr[o]))
    half = .56 if door else 0.
    W0 = Yr.max()
    raw = leviathan.OLD
    for s in (-1, 1):
        S2 = lambda u, t, s=s: V(x, s*(half+(W0-half)*u), -.05+(top(s*(half+(W0-half)*u))+.05)*t)
        for f in ((1,) if inside else (-1,)):
            H, W = beasts.pelt(m, lambda a, b, S2=S2, f=f: S2(a, b)+V(f*.02, 0, 0), ((0, 0), (1, 0), (1, 1), (0, 1)), (f, 0, 0), raw, "raw", (2, 3, 4, 5), sag=.05, pull=.03, fold=.018, cell=.11, col=np.array([.70, .54, .44])*k, seed=s+f+4)
        if door:
            beasts.bone(m, [V(x, s*half, -.1), V(x, s*(half+.02), 1.95)], [.09, .08], raw, "fifth", 10, knob=(None, 1.3), seed=s+4)
        m.solid((x, s*(half+W0)/2, 1.), (.10, W0-half, 2.))
    if door:
        S3 = lambda u, t: V(x, -half+2*half*u, 1.93+(top(-half+2*half*u)-1.93)*t)
        beasts.hide(m, S3, raw, "raw", out=(-1, 0, 0), wide=.2, seed=9, back=.7, bands=1, col=np.array([.70, .54, .44])*k)
        beasts.bone(m, [V(x-.02, -half-.2, 1.96), V(x-.02, half+.2, 1.98)], [.07, .07], raw, "fifth", 10, knob=(1.4, 1.4), seed=8)


def jaw(l=6.4, w=3.4, seed=0):
    """The lower jaw, laid flat for a landing: two bones that meet at +x, their teeth standing along them, planks between."""
    m = Mesh()
    for s in (-1, 1):
        C, _ = beasts.bone(m, [V(-l/2, s*w/2, .10), V(-l*.1, s*w*.50, .12), V(l*.3, s*w*.27, .16), V(l/2, s*.12, .30)], [.30, .26, .22, .16], leviathan.OLD, "smooth", 14, knob=(1.4, None), seed=s+1, step=.22, col=np.array([.62, .55, .44]))
        ph = s*1.3+seed          # the knuckle it turned on: two worn heads side by side on one neck, a hook of bone behind, hollows where the cords pulled
        limb = [((-l/2+.55, s*w/2, .10), (-l/2+.05, s*(w/2-.05), .16), .27, .22), ((-l/2-.02, s*(w/2-.36), .13), (-l/2-.10, s*(w/2-.10), .20), .19, .27), ((-l/2-.10, s*(w/2-.10), .20), (-l/2-.05, s*(w/2+.24), .17), .25, .24),
                ((-l/2-.05, s*(w/2+.24), .17), (-l/2+.10, s*(w/2+.44), .06), .22, .12), ((-l/2+.05, s*w/2, .16), (-l/2+.42, s*(w/2+.12), .52), .22, .10), ((-l/2+.30, s*(w/2-.18), .10), (-l/2+.75, s*(w/2-.24), .30), .16, .07)]

        def knuckle(P, limb=limb, ph=ph, s=s):
            d = beasts.capsules(P, limb, .16)
            for c, r2 in (((-l/2-.06, s*(w/2+.075), .44), .12), ((-l/2+.24, s*(w/2-.02), .46), .13), ((-l/2-.30, s*(w/2+.02), .10), .11), ((-l/2+.22, s*(w/2+.32), .16), .13)):
                d = np.maximum(d, -(np.linalg.norm(P-np.array(c), axis=-1)-r2))
            return d+.016*np.sin(P[..., 0]*13+ph)*np.sin(P[..., 1]*15+2)*np.sin(P[..., 2]*14)+.007*np.sin(P[..., 0]*31)*np.sin(P[..., 1]*29+ph)*np.sin(P[..., 2]*27)

        def moss(p, k, ph=ph):          # green where the wet lies on it, black where it stands in the mud
            g2 = np.clip(1.6*k[:, 2]-.5+.8*np.sin(p[:, 0]*7+ph)*np.sin(p[:, 1]*8+p[:, 0]*3), 0, 1)[:, None]
            low = np.clip((.26-p[:, 2])/.30, 0, 1)[:, None]
            return (1-g2*np.array([.64, .58, .66]))*(1-low*np.array([.50, .56, .64]))
        beasts.carved(m, knuckle, V(-l/2-.5, s*w/2-.75, -.25), V(-l/2+.95, s*w/2+.75, .75), .034, 1300, leviathan.OLD, "smooth", (1, .3, 0), np.array([.58, .51, .40]), moss, keep=lambda p: p[:, 2] > -.22, deep=.07, dark=.75, seed=s+7)
        for k in range(8):
            p = V(*[np.interp(-.15+k/8*.62, [-.5, -.1, .3, .5], [a[i] for a in (V(-l/2, s*w/2, .3), V(-l*.1, s*w*.5, .32), V(l*.3, s*w*.27, .34), V(l/2, s*.12, .4))]) for i in range(3)])
            beasts.fang(m, p-Z*.12, V(.03, s*.06, 1), (.74, .52, .62, .40)[k % 4], (.10, .075, .09, .065)[k % 4], leviathan.OLD, "fifth", bend=V(-.16, -s*.03, 0), seed=k, blunt=.4 if k == 5 else 0, sides=8, rings=6)
        m.hull([V(x, s*w*y, z) for x, y in ((-l/2, .42), (-l/2, .58), (l*.3, .2), (l*.3, .34)) for z in (-.1, .34)])
    return m


# ------------------------------------------------------------------------------------------------ hides and spears: the camp
def lean(w=3.6, d=2.6, high=2.2, who=NAGA, row=None, seed=0, sides=True):
    """A hide shelter: a slope of skins from a pole across the front to pegs at the back, a skin hung at each side. Open to -y."""
    m = Mesh()
    R = chance(("lean", seed))
    row = row or who.wall
    fy, by = -d/2, d/2
    for s in (-1, 1):
        works.pole(m, (s*w/2, fy, -.4), (s*(w/2-.04), fy, high+.35), .055, who.wood, seed=s+seed, sides=7)
        craft.bind(m, (s*(w/2-.03), fy, high), Z, .055, 4, REED, .018)
    works.pole(m, (-w/2-.35, fy, high), (w/2+.35, fy, high), .05, who.wood, seed=seed, sides=7)
    n = max(2, round(w/1.2))
    for x in np.linspace(-w/2+.05, w/2-.05, n+1):
        works.pole(m, (x, by+.12, .02), (x*.98, fy-.30, high+.14+.06), .036, who.wood, seed=int(x*9), sides=5)
    S = lambda u, t: V(-w/2-.12+(w+.24)*u, by+.10+(fy-.22-by-.10)*t, .10+(high+.12)*t-.13*math.sin(math.pi*u*n % math.pi if False else math.pi*abs((u*n) % 1))*math.sin(math.pi*min(max(t, 0), 1))**.5+.055)
    beasts.hide(m, S, BEAST, row, out=(0, .6, 1), seed=seed, col=who.wash, wide=.4)
    if sides:
        for s in (-1, 1):
            T = lambda u, t, s=s: V(s*(w/2+.02), by-.05+(fy+.30-by)*u, .06+(high*.96*(.10+.86*u))*t)
            beasts.hide(m, T, BEAST, "croc" if s > 0 else row, out=(s, 0, 0), seed=seed+s, wide=.5, bands=2)
    for x in np.linspace(-w/2, w/2, n+2):
        craft.rope(m, [(x, by+.10, .16), (x+R.uniform(-.1, .1), by+.55, .0)], .012, REED, sides=3, tail=False)
    m.hull([V(x, y, z) for x in (-w/2, w/2) for y, z in ((by+.1, 0), (by+.1, .2), (fy, high-.02), (fy, high+.14))])
    return m


def hidewall(w=2.4, high=2.4, bow=.35, row="scraped", seed=0, col=1., lace=True, top=None):
    """Skins stretched between two uprights at x = 0 and x = w, laced to them with cord; for between ribs, posts or masts. top: the second side's height."""
    m = Mesh()
    top = high if top is None else top
    S = lambda u, t: V(.10+(w-.20)*u+.05*math.sin(6*t+seed)*(u-.5), bow*math.sin(math.pi*u)*math.sin(math.pi*(.15+.75*t)), (.05+.16*abs(math.sin(5.3*u+seed)))*(1-t)+(high*(1-u)+top*u-.34*math.sin(math.pi*u)**.8-.10*abs(math.sin(7*u+seed)))*t)
    raw = row == "scraped"          # a scraped skin is the great pelt of the leviathan's sheet; the scaled ones keep their own row
    c = np.asarray(col, float)*(np.array([.62, .50, .40]) if raw else np.ones(3))
    H, W = beasts.pelt(m, S, ((0, .02), (1, .02), (1, 1), (0, 1)), (0, 1, 0), leviathan.OLD if raw else BEAST, "raw" if raw else row, (2, 6, 4, 6) if lace else (0, 0, 4, 0), sag=.10, pull=.07, fold=.035, thick=.016, cell=.24, col=c, seed=seed, back=.8, eyes=False, down=(0, .5, -.6))
    if lace:
        for e, x, h in ((3, 0, high), (1, w, top)):
            if len(H[e]):
                beasts.lace(m, H[e], [(x, .03, min(p[2]+.05, h)) for p in H[e]], W[e], REED, .011, zigzag=False, col=SINEW, seed=seed+e, high=.03, sides=3)
    for u0, u1 in ((0, .5), (.5, 1)):
        m.hull([S(u, t)+V(0, d, 0) for u in (u0, u1) for t in (0, 1) for d in (-.04, .04)])
    return m


def spears(line, high=2.5, seed=0, every=.42, gap=(), dressed=.35, who=NAGA):
    """A fence of planted spears, each a loser's: they lean out, cloth and feather cords tied to some, the oldest snapped. The heads are ours to look at, not to take."""
    m = Mesh()
    P = [V(*p) if len(p) == 3 else V(*p, 0) for p in line]
    R = chance(("spears", seed))
    d = np.r_[0, np.cumsum([np.linalg.norm(b-a) for a, b in zip(P, P[1:])])]
    at = lambda s: V(*[np.interp(s, d, [p[k] for p in P]) for k in range(3)])
    s, k = .1, 0
    while s < d[-1]:
        if not any(a < s < b for a, b in gap):
            p, u = at(s), unit(at(min(s+.3, d[-1]))-at(max(s-.3, 0)))
            o = V(-u[1], u[0], 0)
            h = high*R.uniform(.80, 1.22)
            way = unit(Z+o*R.uniform(.10, .30)+u*R.uniform(-.12, .12))
            snap = R.random() < .12
            q = p+way*h*(.55 if snap else 1)
            works.pole(m, p-way*.4, q, .020, who.wood, seed=k, sides=5, col=R.uniform(.9, 1.5), taper=.9, caps=(False, snap))
            if not snap:
                kind = R.choice(("bone", "black", "iron"))
                if kind == "iron":
                    craft.member(m, q-way*.03, q+way*.30, .062, .016, IRON, "strap", up=o, arris=0, taper=.12)
                else:
                    beasts.bone(m, [q-way*.05, q+way*.12, q+way*.34], [.026, .034, .003], BEAST, kind, 5, flat=.5, step=.2, seed=k)
                craft.turns(m, q-way*.05, way, .062, .062, 4, .008, REED, col=.7)
                if R.random() < dressed:
                    a = q-way*.16
                    row = R.choice(("blood", "sail", "indigo")) if dressed < .5 else R.choice(("blood", "blood", "blood", "sail"))
                    L, w = R.uniform(.5, .9), R.uniform(.16, .26)
                    ph, G = R.uniform(0, 6), []
                    for j in range(5):          # a rag tied by one edge: gathered at the cord, folded all the way down, its fringe the picture's own
                        f = j/4
                        wide = w*(.35+.65*min(1, f*2.5))
                        G.append([a+u*wide*(b-.3)-Z*L*f*(1+.12*b)+o*(.02+.10*f+.035*math.sin(b*7+ph+2*f)*min(1, 3*f)) for b in (0, .3, .65, 1.)])
                    for f2 in (True, False):          # it blows about: both its faces are seen
                        m.grid(DYES.mat, G, [[(ph+wide_/DYES.metres, float(DYES.v(row, .30+.69*j/4))) for wide_ in (0, w*.3, w*.65, w)] for j in range(5)], np.array([.62, .95, .70, 1.])[None, :, None]*R.uniform(.7, 1.)*np.ones((5, 4, 3)), True, flip=f2)
            m.hull([p+V(x, y, 0) for x in (-.05, .05) for y in (-.05, .05)]+[q+V(x, y, 0) for x in (-.05, .05) for y in (-.05, .05)])
        s += every*R.uniform(.7, 1.3)
        k += 1
    for z in (.55,):
        S = np.arange(.05, d[-1], 1.0)
        for a, b in zip(S, S[1:]):
            if not any(x < b and y > a for x, y in gap):
                u = unit(at(b)-at(a))
                o = V(-u[1], u[0], 0)*z*.2
                craft.rope(m, craft.sag(at(a)+Z*z+o, at(b)+Z*z+o, .08, 4), .014, REED, sides=4, tail=False)
                m.solid((at(a)+at(b))/2+Z*.7, (1., .2, 1.4), math.atan2(u[1], u[0]))
    return m


def cloak(l=1.25, w=.86, over=.30, row="blood", seed=0, col=(1., .80, .74), z=.0, dye=(.37, .085, .085), fringe=0., sag=0.):
    """A torn cloth thrown over a low bed: it lies in folds on the hide, slides over the front rail (-y) and hangs there, its hem in rags. Its middle at 0, the bed's top at z."""
    m = Mesh()
    full = w+over
    R = chance(("cloak", seed))
    ph = [R.uniform(0, 6) for _ in range(6)]

    def S(a, b):
        x = (a-.5)*l*(1+.10*math.sin(3*b+ph[0]))+.10*(b-.4)+.05*math.sin(7*b+ph[4])*(abs(a-.5) > .3)
        d = b*full          # from the wall side over to the front
        flat = w-.03
        lump = .026+.030*max(0., math.sin(7*a+9*b+ph[4]))**3+.022*max(0., math.sin(13*a+5*b+ph[5]))**3+.020*math.sin(9*a+5*b+ph[1])*math.sin(6*b-4*a+ph[2])+.012*math.sin(19*a-7*b+ph[3])
        if d < flat:
            return V(x, w/2-d, z-sag*math.sin(math.pi*min(1, d/flat))+lump+.028*math.exp(-((d-flat)/.06)**2))
        q = d-flat
        t = min(q/.06, 1)*math.pi/2
        y = -w/2-.045*math.sin(t)
        zz = z+.03-.045*(1-math.cos(t))-max(0, q-.06)*(1+.30*math.sin(8*a+ph[5])+.22*math.sin(21*a+ph[1]))
        return V(x, y-.035*math.sin(15*a+ph[2])*min(1, q/.12), zz)
    beasts.pelt(m, S, ((0, 0), (1, 0), (1, 1), (0, 1)), lambda p: V(0, -.3, 1), YARN, "wool", pins=(0, 4, 7, 3), sag=.0, pull=(.0, .09, .10, .08) if not fringe else (.0, .012, .006, .012), fold=.026, thick=.010, cell=.038, col=np.array(col)*np.array(dye), tone=lambda p: np.clip(.78+.22*np.sin(p[:, 0]*9+2*np.sin(p[:, 1]*7))*np.sin(p[:, 1]*11+p[:, 0]*4)-.35*np.clip(np.sin(p[:, 0]*5.1+1)*np.sin(p[:, 1]*6.3+p[:, 2]*5), 0, 1)**2, .2, 1)[:, None]*np.ones(3), seed=seed, back=.5, eyes=False, span=(.06, .94))
    if fringe:          # its warp ends, two or three twisted together
        for a in np.arange(.02, .985, .0125):
            p, L = S(a, .985), fringe*R.uniform(.55, 1.15)
            craft.rope(m, [p, p+V(R.uniform(-.006, .006), -.004, -L*.5), p+V(R.uniform(-.014, .014), R.uniform(-.008, .004), -L)], .0032, REED, sides=3, tail=False, col=np.array(col)*np.array(dye)*R.uniform(1.0, 1.7))
    return m


def stool(r=.235, high=.44, seed=2, sides=32):
    """One joint of backbone stood on end to sit on: its dished end up, four stout wings, a hole right through it where the cord ran. sides: how finely it is made, 70 triangles each."""
    m = Mesh()
    g = np.random.default_rng(seed+5)
    H = high/r
    ph = g.uniform(0, 6, 5)
    legs, ribs = [], []
    for a in np.radians(np.array((38, 142, 222, 318))+g.uniform(-8, 8, 4)):
        c, s, far = math.cos(a), math.sin(a), g.uniform(1.0, 1.14)
        legs += [((c*.42, s*.42, H*.60), (c*far*.86, s*far*.86, H*.20), .40, .30), ((c*far*.86, s*far*.86, H*.20), (c*far*1.08, s*far*1.08, .10), .29, .25)]
        ribs += [((c*.60, s*.60, H*.90), (c*.74, s*.74, H*.42), .11, .09)]
    wing = np.radians(np.array((12, 72, 128, 188, 250, 306))+g.uniform(-9, 9, 6))
    long = g.uniform(.10, .24, 6)
    pits = [(1.00*math.cos(a), 1.00*math.sin(a), H*g.uniform(.36, .50), g.uniform(.34, .44)) for a in np.radians((88, 268, 180, 2))]+[(g.uniform(-.7, .7), g.uniform(-.7, .7), H*1.02, g.uniform(.05, .10)) for _ in range(4)]

    def space(P):
        from lite.hollow import any_of
        q = P/r
        z, a, e = q[..., 2], np.arctan2(q[..., 1], q[..., 0]), np.hypot(q[..., 0], q[..., 1])
        rim = .90+sum(w*np.exp(-((a-b+np.pi) % (2*np.pi)-np.pi)**2/.10) for b, w in zip(wing, long))+.025*np.sin(9*a+ph[0])
        under = H*(.80-.05*np.sin(3*a+ph[1]))+.20*np.clip(1-e, 0, 1)*-1.1
        plate = np.maximum(np.maximum(e-rim+.5*np.clip(H*.90-z, 0, 1), z-H*.985-.05*np.sin(2*a+ph[2])*e), under-z)
        plate = np.maximum(plate, -(np.sqrt((q[..., 0]/1.02)**2+q[..., 1]**2+((z-H-1.72)/1.)**2)-1.86))          # dished, its lip left sharp
        stem = np.maximum(e-.66-.20*np.clip(z/H-.55, 0, 1), np.abs(z-H*.55)-H*.36)
        d = any_of(any_of(stem, beasts.capsules(q, legs, .10), soft=.16), plate, soft=.09)
        d = np.minimum(d, beasts.capsules(q, ribs, .06))
        for x, y, h2, k2 in pits:          # hollows one can put a fist in, their edges crisp
            d = np.maximum(d, -(np.linalg.norm((q-np.array([x, y, h2]))*[1., 1., .85], axis=-1)-k2))
        d = np.maximum(d, -(np.hypot(q[..., 0]*1.05, z-H*.50)-.20))          # where the cord of the back ran through it
        d = np.maximum(d, .01-z)
        return (d+.014*np.sin(q[..., 0]*11+ph[3])*np.sin(q[..., 1]*12+ph[4])*np.sin(z*13)+.007*np.sin(q[..., 0]*27)*np.sin(q[..., 1]*25+1)*np.sin(z*26+2))*r
    beasts.carved(m, space, np.array([-1.5, -1.5, -.1])*r, np.array([1.5, 1.5, H+.2])*r, r*(.060 if sides > 24 else .085), sides*150 if sides > 24 else sides*80, leviathan.OLD, "third", (0, 0, 1), np.array([.66, .61, .54]), keep=lambda p: p[:, 2] > .02*r, deep=r*.20, dark=.80, sharp=.45, seed=seed)
    m.solid((0, 0, high/2), (r*2, r*2, high))
    return m


def beastskull(m, p, fwd, up=(0, 0, 1), L=.24, kind="lizard", seed=0, col=1., teeth=True, fine=1.):
    """A small beast's skull with its sockets sunk in it, its cheek bones standing out and its teeth. p: the back of its head; fwd: where its nose points."""
    old = leviathan.OLD
    f = unit(fwd)
    y = unit(np.cross(np.asarray(up, float), f))
    z = np.cross(f, y)
    W, Hh = dict(lizard=(.46, .36), cat=(.66, .60), bird=(.44, .44))[kind]
    long = dict(lizard=(1., .88, .92, .74, .50, .44, .40, .30, 0), cat=(.80, 1., 1.02, .96, .66, .52, .50, .36, 0), bird=(.80, 1., 1., .80, .42, .26, .16, .08, 0))[kind]
    n, k = round(15*fine), 2*round(9*fine)
    S = np.linspace(0, 1, n+1)
    A = np.linspace(0, 2*math.pi, k+1)
    B, D = np.meshgrid(A, S)
    q = np.interp(D, [0, .12, .30, .48, .62, .76, .88, .97, 1.], long)
    side = np.abs(np.cos(B))
    top = np.sin(B)
    eye = np.exp(-((D-.43)/.10)**4-((np.abs(np.cos(B))-.74)/.24)**4)*(top > 0)
    ch = np.exp(-((D-.40)/.17)**2-((top+.12)/.22)**2)
    nose = np.exp(-((D-.92)/.05)**2-((side-.42)/.24)**2)*(top > 0)
    back = np.exp(-((D-.16)/.08)**2-((side-.80)/.25)**2)*(top > 0)
    ridge = np.exp(-((side)/.18)**2)*(top > 0)*np.interp(D, [0, .3, .6], [1, .5, 0])
    k1 = 1-.34*eye+.24*ch-.30*nose-.20*back+.12*ridge
    k1 = np.where(top < 0, k1*(1-.35*np.abs(top)), k1)
    G = np.asarray(p, float)+f*(D*L)[..., None]+y*(np.cos(B)*q*k1*W*L/2)[..., None]+z*((np.sin(B)*q*k1*Hh*L/2)-.10*L*D**2*(kind != "bird"))[..., None]
    tone = np.clip(.95-.88*eye-.80*nose-.45*back+.05*ch-.30*(top < -.5), .04, 1)[..., None]*np.array([1., .92, .78])*np.asarray(col, float)
    v = np.asarray(old.v("fifth", .04+.92*np.abs((np.arange(k+1)/k*2) % 2-1)))
    G[:, -1] = G[:, 0]
    c0 = G[n//2].mean(0)
    fl = np.cross(G[n//2, 1]-G[n//2, 0], G[n//2+1, 0]-G[n//2, 0]) @ (G[n//2, 0]-c0) < 0
    m.grid(old.mat, G, np.stack(np.broadcast_arrays((S*L/4+.17*seed)[:, None], v[None]), -1), tone, True, flip=bool(fl))
    m.poly(old.mat, G[0, :-1] if fl else G[0, :-1][::-1], [(.5+.01*math.cos(a), float(old.v("tenth", .5+.4*math.sin(a)))) for a in A[:-1]], .22)
    if kind == "cat" or kind == "lizard":
        if teeth:
            for i in range(round(6*fine)):
                for s in (-1, 1):
                    t = .56+.42*i/6
                    w = np.interp(t, S, q[:, 0])*W*L*.42
                    big = 1.9 if (i == 4 and kind == "cat") else 1. if i % 2 else .7
                    a = np.asarray(p, float)+f*t*L+y*s*w-z*(.13*L*Hh/.4+.08*L*t*t)
                    beasts.fang(m, a, -z+f*.1, .085*L*big, .020*L*big**.5, old, "tenth", sides=4, rings=3, seed=i)
    if kind == "bird":
        beasts.fang(m, np.asarray(p, float)+f*L*.80-z*.02*L, f, L*.55, L*.07, BEAST, "horn", bend=-z*L*.22, sides=7, rings=5, foot=(.5, .4, .3), body=(.8, .66, .48), tip=(.4, .3, .22))


def toothcord(m, a, b, drop, n=9, L=.06, r=.006, seed=0):
    """A cord with teeth hung on it between two points."""
    P = craft.sag(a, b, drop, 10)
    craft.rope(m, P, r, REED, sides=4, tail=False, col=.7)
    R = chance(("teeth", seed))
    for i in range(n):
        t = (i+.5)/n*10
        q = np.asarray(P[int(t)])*(1-t % 1)+np.asarray(P[min(int(t)+1, 10)])*(t % 1)
        k = R.uniform(.7, 1.25)
        beasts.fang(m, q+Z*.004, V(R.uniform(-.2, .2), R.uniform(-.2, .2), -1), L*k, L*k*.19, leviathan.OLD, "tenth", bend=V(R.uniform(-.3, .3)*L, 0, 0), sides=4, rings=4, seed=i)


def shellhung(m, p, r, seed=0):
    """A swamp turtle's shell hung up by a cord through its rim, its back to be seen: domed plates with a ridge on each, a scalloped edge."""
    A, Q = np.linspace(0, 2*math.pi, 27), np.array([0, .25, .37, .42, .47, .7, .9, 1.])
    G = np.zeros((8, 27, 3))
    C = np.zeros((8, 27, 3))
    for i, q in enumerate(Q):
        for j, a in enumerate(A):
            rim = 1+.035*math.cos(13*a)*(q > .85)
            x, z = r*.86*q*rim*math.cos(a), r*q*rim*math.sin(a)
            g = abs(math.sin(3*a+.3))**6*(q > .3)+math.exp(-((q-.42)/.05)**2)
            G[i, j] = V(p[0]+x, p[1]-r*.42*(1-q**2.4)+.012*min(1, g)-.02*(q > .95), p[2]-r+z)
            C[i, j] = np.array([.80, .70, .52])*(1-.55*min(1, g))*(1.-.2*(q > .95))
    beasts.skin(m, G, BEAST, "horn", out=(0, -1, 0), tone=C)
    craft.rope(m, [V(p[0]-.02, p[1]-.02, p[2]-.02), V(p[0], p[1], p[2]+.05), V(p[0]+.02, p[1]-.02, p[2]-.02)], .006, REED, sides=4, tail=False)


def jawhung(m, p, L=.30, seed=0):
    """Something's lower jaw hung up by its joint, its teeth still in it."""
    old = leviathan.OLD
    for s in (-1, 1):
        P = [V(s*L*.36, .02, .02), V(s*L*.34, -.01, -L*.35), V(s*L*.22, -.05, -L*.75), V(s*.004, -.07, -L)]
        beasts.bone(m, [p+q for q in P], [.024, .021, .018, .017], old, "tenth", 7, step=L*.2, knob=(1.5, None), seed=s+2, col=np.array([.66, .56, .42]))
        for i in range(6):
            t = .25+i*.13
            q = np.array([np.interp(t, [0, .35, .75, 1.], [e[k] for e in P]) for k in range(3)])
            beasts.fang(m, p+q+V(-s*.006, -.014, 0), V(-s*.35, -1, .15), .07*(1.4 if i == 4 else 1), .011, old, "tenth", sides=5, rings=4, seed=i)


def trophies(w=2.4, high=2.5, seed=0, who=NAGA, skulls=2, rich=None):
    """A bar on two forked posts with what has been beaten hung from it by cords: skulls, jaws, a shell, long bones and strings of teeth. rich: how close it is looked at, 1 or 0;
    None: by its height, since the low one stands in a room. Captured arms are held things: they hang from its free cords."""
    m = Mesh()
    R = chance(("trophy", seed))
    rich = high < 2.2 if rich is None else rich
    fine = .58 if rich else .40
    for s in (-1, 1):
        works.pole(m, (s*w/2, 0, -.4), (s*w/2, 0, high), .055, who.wood, seed=s, sides=9)
        for k in (-1, 1):
            works.pole(m, (s*w/2, 0, high-.12), (s*w/2, k*.16, high+.18), .034, who.wood, seed=k, sides=7)
        for z in (high-.10, high-.32) if rich else (high-.10,):
            craft.bind(m, (s*w/2, 0, z), Z, .055, 4, REED, .016, sides=7, col=.75)
    works.pole(m, (-w/2-.25, 0, high+.05), (w/2+.25, 0, high+.05), .045, who.wood, seed=seed, sides=9)
    n = round(w/(.180 if rich else .25))
    low = (.10, .46, .16, .62, .06, .38, .24)          # looked at close, they hang at every height
    kinds = ("jaw", "bones", "lizard", "teeth", "shell", "bones", "cat", "teeth", "long", "lizard", "jaw", "bird")
    old = leviathan.OLD
    for i in range(n):
        x = -w/2+.17+(w-.34)*i/(n-1)
        kind = kinds[(i+seed) % len(kinds)]
        L = {"shell": .16, "lizard": .10, "cat": .22, "bird": .34, "long": .10}.get(kind, R.uniform(.08, .30))+(low[i % 7]*.9 if rich else 0)
        a = V(x, 0, high)
        q = a-Z*L
        craft.bind(m, a+Z*.05, V(1, 0, 0), .047, 2, REED, .008, sides=6, col=.7)
        craft.rope(m, [a, (a+q)/2+V(.006, .004, 0), q], .006, REED, sides=4, tail=False, col=.8)
        if kind in ("lizard", "cat", "bird"):
            s2 = dict(lizard=.27, cat=.20, bird=.16)[kind]
            beastskull(m, q+V(0, .02, -.0), V(.12*math.sin(i*2.), -.42, -1), V(0, -1, .3), s2*R.uniform(.9, 1.15), kind, i, R.uniform(.84, 1.), teeth=bool(rich), fine=fine)
        elif kind == "jaw":
            jawhung(m, q, R.uniform(.24, .32), i)
        elif kind == "shell":
            shellhung(m, q, .15, i)
        elif kind == "teeth":
            toothcord(m, q+V(-.055, 0, 0), q+V(.055, 0, 0), .24, 7 if rich else 6, .055, seed=i)
            craft.rope(m, [q+V(-.055, 0, 0), q, q+V(.055, 0, 0)], .006, REED, sides=4, tail=False)
        else:
            for j in range(3 if kind == "bones" else 1):
                b = R.uniform(.24, .36) if kind == "bones" else R.uniform(.45, .60)
                e = V((j-1)*.022 if kind == "bones" else 0, .012*(j % 2), 0)
                beasts.bone(m, [q+e, q+e*1.6-Z*b*.5+V(.01, 0, 0), q+e*1.9-Z*b+V(R.uniform(-.05, .05), 0, 0)], [.018, .013, .019] if kind == "bones" else [.027, .018, .029], old, "tenth", 7 if rich else 5, knob=(1.55, 1.7), step=.12 if rich else .3, seed=i+j, col=R.uniform(.80, 1.)*np.array([1., .92, .78]))
            craft.bind(m, q-Z*.05, Z, .036 if kind == "bones" else .02, 2, REED, .008, sides=7, col=.7)
    for k in range(skulls):          # greater ones on the posts' heads
        s = -1 if k == 0 else 1
        beastskull(m, V(s*w/2, .15, high+.27), V(0, -1, -.12), Z, .36, ("cat", "lizard")[k % 2], k+seed, .95, teeth=True, fine=fine)
    m.solid((0, 0, high/2), (w, .14, high))
    return m


def hideframe(w=1.7, high=2.0, seed=0, who=NAGA, col=(.70, .56, .44)):
    """A skin laced into a frame of poles to be scraped, leaned on two props: its own legs still on it, cord from every hole to the frame. Its back at y > 0."""
    m = Mesh()
    lean_ = .16
    F = lambda x, z, y=0.: V(x, y+z*lean_, z)
    for s in (-1, 1):
        works.pole(m, F(s*w/2, -.25), F(s*w/2, high+.25), .042, who.wood, seed=seed+s, sides=7)
        works.pole(m, F(s*w/2, high*.78), V(s*(w/2-.1), high*.55, -.2), .034, who.wood, seed=seed+s+5, sides=6)
    for z in (.22, high):
        works.pole(m, F(-w/2-.18, z, -.05), F(w/2+.18, z, -.05), .038, who.wood, seed=seed+int(z*9), sides=7)
        for s in (-1, 1):
            craft.bind(m, F(s*w/2, z, -.02), (0, lean_, 1), .055, 4, REED, .014, sides=9, col=.7)
    a, b = w/2-.17, (high-.22)/2-.17
    mid = (high+.22)/2

    def S(u, t):          # four legs drawn out to the corners, the flanks drawn in
        x, z = 2*u-1, 2*t-1
        return F(a*x*(1-.26*(1-z*z)*abs(x)), mid+b*z*(1-.20*(1-x*x)*abs(z)), -.02)
    H, W = beasts.pelt(m, S, ((0, 0), (1, 0), (1, 1), (0, 1)), (0, -1, 0), leviathan.OLD, "raw", (4, 5, 4, 5), sag=.03, pull=.05, fold=.022, thick=.012, cell=.13, col=np.asarray(col), seed=seed, back=.7)
    for e, way in enumerate(((0, .24), (w/2, None), (0, high-.02), (-w/2, None))):
        if len(H[e]):
            beasts.lace(m, H[e], [F(p[0]*1.05, way[1], -.05) if way[1] else F(way[0], p[2]*1.02, -.03) for p in H[e]], W[e], REED, .008, zigzag=False, col=SINEW, seed=e, high=.012, sides=3)
    m.solid(F(0, high/2), (w, .2, high))
    return m


def rushmat(w=1.5, l=.8, seed=0, col=(.285, .265, .235), size=1.7, pitch=None):
    """A floor mat woven of split rush, each strand over one and under the next, its four sides left ragged. w along x, l along y; pitch: how far apart the strands lie, else what
    keeps it under 6,000 triangles."""
    m = Mesh()
    g = np.random.default_rng(seed+11)
    col = np.asarray(col, float)
    near = weave.NEAR[0]
    d = pitch or max(.0235, math.sqrt(4*w*l/(4700 if near else 1500)))
    nx, ny = round(w/d), round(l/d)          # the strands that run along y, and along x
    ph = g.uniform(0, 6, 6)
    lift = lambda x, y: .019+.004*np.sin(x*5+ph[2])*np.sin(y*6+ph[3])+.016*np.clip((np.abs(x)-w/2+.12)/.12, 0, 1)*np.clip(np.sin(y*8+ph[4]), 0, 1)
    worn = lambda x, y: .88+.26*np.sin(x*4.1+ph[3]+np.sin(y*5))*np.sin(y*5+ph[1])
    v = np.asarray(REED.v("bark", np.array([.06, .94])), float)
    wander = lambda q, k: .0035*np.sin(q*9+k*2.4)+.005*np.sin(q*3.1+ph[0])

    def strand(k, along):
        n, long, across, other = (nx, w, l, ny) if along else (ny, l, w, nx)
        side = -across/2+(k+.5)*across/other
        q = -long/2+(np.arange(n)+.5)*long/n
        over = np.where((np.arange(n)+k+along) % 2 == 0, 1., -1.)
        if g.random() < .10:          # one that broke and was lost halfway
            cut = g.integers(3, n-3)
            q, over = (q[:cut], over[:cut]) if g.random() < .5 else (q[cut:], over[cut:])
        a, b = .012+g.gamma(1.6, .018), .012+g.gamma(1.6, .018)          # its ends, each of its own length, lying on the boards
        q = np.r_[q[0]-d*.5-a, q-0., q[-1]+d*.5+b]
        off = side+wander(q, k)+g.normal(0, .0016)
        off[0] += g.normal(0, .30)*a
        off[-1] += g.normal(0, .30)*b
        half = d*g.uniform(.33, .43)*np.r_[.45, np.ones(len(q)-2), .45]
        x, y = (q, off) if along else (off, q)
        z = lift(x, y)+np.r_[-.010, over*.0042, -.010]
        z[[0, -1]] = np.maximum(z[[0, -1]], .006)
        P = np.stack([np.stack([x, y+s_*half, z], -1) if along else np.stack([x+s_*half, y, z], -1) for s_ in (-1, 1)])
        c = np.r_[.95, np.where(over > 0, 1.22, .40), .95]*worn(x, y)*g.uniform(.66, 1.25)
        tint = col*np.array([1, g.uniform(.94, 1.04), g.uniform(.80, 1.08)])
        u0 = g.random()
        f = np.cross(P[0, 1]-P[0, 0], P[1, 0]-P[0, 0])[2] < 0
        m.grid(REED.mat, P, np.stack(np.broadcast_arrays((u0+q/REED.metres)[None], v[:, None]), -1), np.broadcast_to(np.clip(c[:, None]*tint, 0, 1)[None], P.shape).copy(), True, flip=bool(f))
    for k in range(ny):
        strand(k, 1)
    for k in range(nx):
        strand(k, 0)
    return m


def bonepile(r=.75, n=9, seed=0):
    """What is thrown out after a meal: long bones, bent ribs, a joint or two and a skull, half trodden in, none like the next."""
    m = Mesh()
    R = chance(("bonepile", seed))
    old = leviathan.OLD
    for k in range(n):
        a, q, t = R.uniform(0, 6.3), r*R.random()**.7, R.uniform(0, 6.3)
        p, d = V(q*math.cos(a), q*math.sin(a), .03+.16*(1-q/r)*R.random()), V(math.cos(t), math.sin(t), R.uniform(-.12, .10))
        c = R.uniform(.62, 1.)*np.array([1., .90, .74])
        if k % 3 == 1:          # a rib
            L, e = R.uniform(.45, .85), V(-d[1], d[0], .25)*R.uniform(.12, .24)
            beasts.bone(m, [p-d*L/2, p+e-d*L*.1, p+e*.8+d*L*.3, p+d*L/2-Z*.02], [.026, .024, .019, .008], old, "tenth", 5, flat=.55, step=.22, seed=k, col=c)
        elif k % 5 == 3:
            joint(m, p+Z*.05, d+Z*.4, R.uniform(.07, .11), .12, lobes=((90, .9, 24, 0, .6), (200, .8, 24, .1, .5), (340, .8, 24, .1, .5)), sides=10, rings=4, seed=k, col=c)
        else:
            L = R.uniform(.28, .62)
            beasts.bone(m, [p-d*L/2, p+V(0, 0, .015), p+d*L/2], [.034, .021, .030], old, "tenth", 6, knob=(1.5, None if k % 4 == 2 else 1.7), step=.22, seed=k, col=c)
    beastskull(m, V(r*.35, -r*.25, .10), V(.6, -.8, -.12), Z, .34, "cat", seed, .92, teeth=True, fine=.5)
    return m


def clayroof(q, r=2.7):
    """How high the clay cellar's roof is at q from its middle."""
    return float(PchipInterpolator(np.array([0, .3, .66, .88, .97, 1.03])*r, [2.34, 2.30, 2.08, 1.75, 1.4, 1.05])(q))


DOME_Q, DOME_N = np.array([.88, .82, .76, .70, .64, .57, .50, .42, .34, .26, .18, .11, .05, .0]), 60          # where its rings and its spokes run
_DOME = {}


def claydome(x, y, r=2.7):
    """The same roof with the hand marks in it, as its mesh has it, ring by ring: what grows through it holds to this."""
    if r not in _DOME:
        def h(a, q):
            if q >= r*.87:
                return clayroof(q, r)
            return clayroof(q, r)-(.012*math.sin(17*a+2*math.sin(5*a))+.007*math.sin(29*a+q))*min(1, q/.9)-.030*math.sin(3*a+q*2.2)*math.sin(q*3+a)*min(1, q/.8)
        _DOME[r] = np.array([[h(a, q*r) for a in np.linspace(0, 2*math.pi, DOME_N+1)] for q in DOME_Q[::-1]])
    G, R = _DOME[r], DOME_Q[::-1]
    a, q = (math.atan2(y, x) % (2*math.pi))/(2*math.pi)*DOME_N, math.hypot(x, y)/r
    if q >= R[-1]:
        return clayroof(q*r, r)
    i, j = min(int(np.searchsorted(R, q, side="right"))-1, len(R)-2), min(int(a), DOME_N-1)
    f, e = (q-R[i])/(R[i+1]-R[i]), a-j
    return float((G[i, j]*(1-e)+G[i, j+1]*e)*(1-f)+(G[i+1, j]*(1-e)+G[i+1, j+1]*e)*f)


def rootmat(m, c, roof, r=.24, n=26, seed=0, hole=.05, col=(.50, .38, .28)):
    """Where something comes through a baked roof: a burnt ring, and rootlets that run out from it over the clay, holding to it. roof(x, y): its height, the room's axes. About 14 triangles a rootlet."""
    R = chance(("rootmat", seed))
    down = lambda x, y, k: V(x, y, roof(x, y)-k)
    for i in range(n):
        a, L = i*2.399+R.uniform(-.3, .3), r*R.uniform(.35, 1.)*(1.35 if i % 7 == 0 else 1)
        turn, w = R.uniform(-1.3, 1.3), R.uniform(.0014, .0040)
        p, P = np.array([c[0]+hole*.6*math.cos(a), c[1]+hole*.6*math.sin(a)]), []
        for k in range(5):
            P.append(down(*p, w*.35))
            b = a+turn*k/4+R.uniform(-.45, .45)
            p = p+np.array([math.cos(b), math.sin(b)])*L/4
        beasts.bone(m, P, [w, w*.9, w*.7, w*.45, .0008], WOOD, "beam0", 4, step=L, seed=i, col=np.array(col)*R.uniform(.6, 1.5))


def domestroke(a, q):
    """How far the hand has dragged the clay in or out at angle a, q from the middle."""
    return (.012*math.sin(17*a+2*math.sin(5*a))+.007*math.sin(29*a+q))*min(1, q/.9)+.030*math.sin(3*a+q*2.2)*math.sin(q*3+a)*min(1, q/.8)


def dometone(x, y):
    """The clay roof's colour: dark in the strokes, damp in long streaks that start and end where they like, smoked over the bench."""
    a, q = math.atan2(y, x) % math.tau, math.hypot(x, y)
    w = sum(max(0, math.sin(n2*a+p2+.7*math.sin(3*a+k)))**3*max(0, math.sin(q*(2.1+k*.6)+4*math.sin(2*a+k)+k)) for k, (n2, p2) in enumerate(((7, .4), (11, 2.1), (19, 4.4), (30, 1.))))
    return np.clip((.52+5.*domestroke(a, q))*(1-.45*math.exp(-(math.hypot(x+1.5, y-.6)/.65)**2)), .10, .8)*(1-.62*min(1, w)*min(1, q/.35+.25))*np.array([1., .88, .79])


DOME_UV = lambda x, y: (x/4+.31, y/4+.17)          # the clay laid flat over the dome: drawn round it, its grain would run to a point


def collar(m, c, r, roof, seed=0, tone=dometone):
    """Baked clay drawn down about what comes through a roof at c (x, y): a soft swelling with crumbled lips at the hole, its grain and colour the roof's own. r: the hole. roof(x, y): its height."""
    R = chance(("collar", seed))
    n = 32
    A = np.linspace(0, math.tau, n+1)
    w = [1+.13*math.sin(2*a+seed)+.07*math.sin(5*a+2*seed)+.035*math.sin(9*a+3*seed) for a in A[:-1]]
    b = [R.uniform(-1, 1) for _ in A[:-1]]
    w, b = np.array([*w, w[0]]), np.array([*b, b[0]])
    k = min(1.4, (r/.12)**.5)
    G, C = [], []
    for q, d, rough, dark in ((3.0, -.008, 0, 1.), (2.55, .001, 0, 1.), (2.15, .007, .1, 1.), (1.8, .015, .2, .97), (1.5, .023, .4, .90), (1.26, .030, .8, .80), (1.08, .032, 1.2, .66), (.94, .022, .8, .46), (.80, -.03, 0, .22)):
        row, tint = [], []
        for a, e, h in zip(A, w, b):
            x, y = c[0]+r*q*e*(1+.05*rough*h)*math.cos(a), c[1]+r*q*e*(1+.05*rough*h)*math.sin(a)
            row.append(V(x, y, roof(x, y)-d*k-.005*rough*h*k))
            tint.append(np.asarray(tone(x, y))*dark)
        G.append(row)
        C.append(tint)
    G = np.array(G)
    m.grid(CLAY, G, np.stack(DOME_UV(G[..., 0], G[..., 1]), -1), np.array(C), True, flip=bool(np.cross(G[0, 1]-G[0, 0], G[1, 0]-G[0, 0])[2] > 0))


def strayroot(m, P, r0, tone, seed=0, sides=5, flare=0., steps=14):
    """A thin root through a few points: no kink in it, and it ends in a hair."""
    P = np.asarray(P, float)
    k = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    X = CubicSpline(k/k[-1], P)(np.linspace(0, 1, steps))
    grown.root(m, X, r0, .0005, WOOD, "beam0", None, tone, seed=seed, flare=flare, sides=sides)


def footing(r=.40, n=7, seed=0, mud="SrMud", tile=3.1):
    """Earth heaped and trodden about a post's foot, with roots that come out of it, run half sunk over the floor, fork and go down. Its floor at z = 0."""
    m = Mesh()
    R = chance(("footing", seed))
    A = np.linspace(0, math.tau, 33)
    w = lambda a: 1+.13*math.sin(2*a+seed)+.08*math.sin(3*a+2*seed)+.05*math.sin(7*a+seed)
    G = np.array([[V(r*q*w(a)*math.cos(a), r*q*w(a)*math.sin(a), h*(1+.35*math.sin(5*a+9*q+seed)*math.sin(3*a+seed))) for a in A] for q, h in ((1.12, -.012), (.98, .006), (.84, .022), (.68, .042), (.54, .066), (.42, .088), (.30, .10))])
    C = np.array([[np.array([.92, .70, .50])*k*(1+.18*math.sin(6*a+seed+k*9)) for a in A] for k in (.86, .84, .78, .70, .58, .44, .30)])
    m.grid(mud, G, G[..., :2]/tile+V(.5+.13*seed, .5, 0)[:2], C, True, flip=bool(np.cross(G[0, 1]-G[0, 0], G[1, 0]-G[0, 0])[2] < 0))
    for i in range(n):
        a, L, r0 = math.tau*i/n+R.uniform(-.3, .3), R.uniform(.45, .95), R.uniform(.010, .019)
        turn = [R.uniform(-.4, .4) for _ in range(5)]
        P, q, b = [], V(r*.45*math.cos(a), r*.45*math.sin(a), .075), a
        for k in range(6):
            P.append(q.copy())
            b += turn[min(k, 4)]
            q = q+V(math.cos(b), math.sin(b), 0)*L/5
            q[2] = (.034, .012, .008, .004, -.012)[min(k, 4)]
        tone = np.array([1., .78, .58])*R.uniform(.62, .95)
        strayroot(m, P, r0, tone, seed*31+i, 6, .5, 15)
        o, f = P[2]*.5+P[3]*.5, b+R.choice((-1, 1))*R.uniform(.5, .9)
        strayroot(m, [o, o+V(math.cos(f), math.sin(f), 0)*.10+Z*.002, o+V(math.cos(f+.25), math.sin(f+.25), 0)*.20-Z*.002, o+V(math.cos(f+.1), math.sin(f+.1), 0)*.31-Z*.014], r0*.55, tone*.9, seed*31+i+9, 4, 0., 9)
    return m


def rootfall(at, n=9, w=.5, long=.75, seed=0, roof=None):
    """Roots that have broken through a baked roof: at each breach the clay is pushed down in a ring, and out of it hang a few living roots that swell, fork and thin to hair (lite/grown.py). roof: its height
    by distance from the middle, else claydome. at: where in the room (x, y); the mesh hangs from that point of the roof, its axes the room's."""
    m = Mesh()
    R = chance(("rootfall", seed))
    top = (lambda x, y: float(roof(math.hypot(x, y)))) if roof else claydome
    k, spot = 0, 0
    while k < n:
        a, q = R.uniform(0, 6.3), w*R.random()**.6
        c = V(at[0]+q*math.cos(a), at[1]+q*math.sin(a), 0)
        big = R.uniform(.05, .085)
        collar(m, c, big, top, seed*17+spot)
        rootmat(m, c, top, big*3.4, 9, seed*17+spot, big)
        spot += 1
        for h in range(min(n-k, R.choice((2, 3, 3)))):
            b0, L, r0 = R.uniform(0, 6.3), long*R.uniform(.55, 1.15), R.uniform(.015, .026) if not h else R.uniform(.008, .014)
            p = V(c[0]+big*.45*math.cos(b0), c[1]+big*.45*math.sin(b0), 0)
            p[2] = top(p[0], p[1])+.05
            g = np.random.default_rng([seed, k])
            d = np.cumsum(g.normal(0, .060, (6, 2)), 0)*np.array([.3, .6, .85, 1.05, 1.2, 1.3])[:, None]
            K = [p+V(*(d[j]-d[0]), 0)-Z*(L*j/5) for j in range(6)]
            tone = np.array([1., .80, .60])*R.uniform(.72, 1.08)
            strayroot(m, K, r0, tone, seed*40+k, 6 if r0 > .014 else 4, .6, 15)
            on = CubicSpline(np.linspace(0, 1, 6), np.array(K))
            for j in range(3+(h == 0)):          # its forks leave along it and turn down
                q, f, e = .22+.17*j+R.uniform(-.04, .04), R.uniform(0, 6.3), L*R.uniform(.20, .42)
                o, along = on(q), unit(on(q+.02)-on(q))
                out = V(math.cos(f), math.sin(f), 0)
                strayroot(m, [o, o+(along*.24+out*.10)*e, o+(along*.30+out*.24-Z*.20)*e, o+(out*.34-Z*.72)*e, o+(out*R.uniform(.28, .46)-Z*1.05)*e], r0*(1-q)*.66, tone*.92, seed*40+k+j*7, 4 if r0 > .014 else 3, 0., 9)
            k += 1
        for h in range(7):          # the hair about them
            b, L = R.uniform(0, 6.3), long*R.uniform(.12, .46)
            x, y = c[0]+big*.7*math.cos(b), c[1]+big*.7*math.sin(b)
            f, u = R.uniform(0, 6.3), R.uniform(.05, .28)
            strayroot(m, [V(x, y, top(x, y)+.02), V(x+.10*L*math.cos(b), y+.10*L*math.sin(b), top(x, y)-.3*L), V(x+u*L*math.cos(f), y+u*L*math.sin(f), top(x, y)-.68*L), V(x+u*1.3*L*math.cos(f+.6), y+u*1.3*L*math.sin(f+.6), top(x, y)-L)], .0028, np.array([1., .82, .62])*R.uniform(.7, 1.), seed*11+spot*9+h, 3, 0., 7)
    o = V(at[0], at[1], top(*at))
    for rows in m.parts.values():
        rows[:] = [(p-o, a, c, n) for p, a, c, n in rows]
    return m


def dipped(w=1.3, n=3, high=1.55, rows=2, seed=0, who=SPIKE):
    """A leaning rack of boards, each with a carved hand or foot on it that has been dipped in sap: the skin of rubber runs down over the wood and ends in drops. Its back at y = 0, seen from -y."""
    m = Mesh()
    R = chance(("dipped", seed))
    tilt = .16
    F = lambda x, z, y=0.: V(x, -.05-(high-z)*tilt+y, z)
    for s in (-1, 1):
        works.pole(m, F(s*w/2, -.02), F(s*w/2, high+.12), .040, who.wood, seed=seed+s, sides=8)
    for j in range(rows):
        z = high-.05-.50*j
        craft.member(m, F(-w/2-.06, z, -.055), F(w/2+.06, z, -.055), .075, .04, who.wood, "beam0", up=(0, tilt, 1), arris=.006, seed=seed+j)
        for s in (-1, 1):
            craft.bind(m, F(s*w/2, z, -.02), (0, tilt, 1), .062, 4, REED, .010, sides=10, col=.7)
        for i in range(n):
            x = ((i+.5)/n-.5)*w*.86+R.uniform(-.02, .02)
            tip = R.uniform(-.07, .07)
            U, V_ = V(math.cos(tip), 0, math.sin(tip)), unit(V(-math.sin(tip), tilt, math.cos(tip)))
            N = unit(np.cross(U, V_))*1.
            if N[1] > 0:
                N = -N
            c = F(x, z-.02, -.085)
            b, h2 = .118, .185
            craft.member(m, c-V_*h2+N*.0, c+V_*h2, 2*b, .022, WOOD, works.BOARDS[(i+j) % 4], up=N, arris=.004, seed=seed+i+7*j, col=R.uniform(.36, .55)*np.array([1., .86, .72]))
            beasts.dipped(m, c+N*.012, U*(1 if (i+j) % 2 else -1), V_, N, .345, BEAST, "foot" if (i+2*j+seed) % 5 == 4 else "hand", seed*7+i+j*n, "bone", (.88, .43, .16))
            craft.rope(m, [c+V_*h2*.86+N*.012-U*.02, c+V_*(h2+.03)+N*.02, c+V_*h2*.86+N*.012+U*.02], .005, REED, sides=4, tail=False)
    m.solid((0, -.14, high/2), (w, .22, high))
    return m


def willow(line, high=3.2, seed=0, who=SPIKE):
    """A hedge of living willow withies trained slantwise both ways between stakes and tied where they cross; its leaf is the game's own, planted along it."""
    m = Mesh()
    P = [V(*p) if len(p) == 3 else V(*p, 0) for p in line]
    R = chance(("willow", seed))
    for a, b in zip(P, P[1:]):
        L = np.linalg.norm(b-a)
        u = unit(b-a)
        o = V(-u[1], u[0], 0)
        n = max(2, round(L/.55))
        for i in range(n+1):
            p = a+(b-a)*i/n
            for s in (-1, 1):
                r = R.uniform(.030, .050)
                Q = [p+o*s*.04-Z*.3, p+o*s*.05+u*s*.35+Z*high*.36, p+o*s*.05+u*s*.75+Z*high*.72, p+u*s*(1.0+R.uniform(-.2, .2))+Z*high*R.uniform(.95, 1.25)+o*R.uniform(-.2, .2)]
                if 0 <= (Q[2]-a) @ u <= L+.4:
                    beasts.bone(m, Q, [r*1.3, r, r*.8, .008], who.wood, "beam0", 5, seed=i, step=.8, col=np.array([.95, 1.05, .8]))
        m.solid((a+b)/2+Z*high/2, (L, .25, high), math.atan2(u[1], u[0]))
    return m


def block(r=.21, high=.42, seed=0):
    """A round of an old log to sit on or cut on: its top grey and split from the heart, its rings standing out, the bark gone in strips, the stub of a branch left for a handle."""
    m = Mesh()
    R = chance(("block", seed))
    ph = [R.uniform(0, 6) for _ in range(6)]
    n = 72
    A = np.linspace(0, 2*math.pi, n+1)
    wide = 1+.10*np.sin(2*A+ph[0])+.055*np.sin(3*A+ph[1])+.03*np.sin(7*A+ph[2])+.018*np.sin(17*A+ph[3])
    splits = [(R.uniform(0, 6.3), R.uniform(.45, 1.1), R.uniform(.007, .016)) for _ in range(5)]
    gap = np.array([[max(math.exp(-((math.atan2(math.sin(a-b-.10*math.sin(7*q+b)), math.cos(a-b-.10*math.sin(7*q+b)))*q)/w)**2)*min(1, max(0, (far-q)*6))*min(1, q*6) for b, far, w in splits) for a in A] for q in np.linspace(.02, 1, 17)])
    Q = np.linspace(.02, 1, 17)
    lip = lambda q: -.012*max(0, q-.90)/.10
    tilt = lambda x, y: .05*x+.03*y
    G = np.array([[V(r*q*wide[j]*math.cos(a), r*q*wide[j]*math.sin(a), high+tilt(r*q*math.cos(a), r*q*math.sin(a))+lip(q)-.016*gap[i, j]+.0035*math.sin(3*a+5*q+ph[4])*q) for j, a in enumerate(A)] for i, q in enumerate(Q)])
    ring_ = .5+.5*np.sin(70*Q[:, None]+1.5*np.sin(3*A+ph[4])[None])
    tone = (.70+.05*ring_+.12*np.sin(2*A+ph[5])[None])*(1-.80*gap)*np.interp(Q, [0, .1, .85, 1], [.7, 1., .95, .62])[:, None]
    top = WOOD
    up_ = bool(np.cross(G[8, 1]-G[8, 0], G[9, 0]-G[8, 0])[2] < 0)
    v = top.v("board0", .5+.44*np.sin(A)[None]*Q[:, None])
    m.grid(top.mat, G, np.stack([(.4+r*Q[:, None]*np.cos(A)[None])/top.metres, np.asarray(v)], -1), np.clip(tone[..., None]*np.array([.46, .39, .32]), 0, 1), True, flip=up_)
    z = np.r_[high, high*.97, high*.85, high*.62, high*.38, high*.16, 0]
    flare = np.array([1., 1.015, .99, .96, .97, 1.04, 1.12])
    furrow = np.abs(np.sin(9*A+ph[0]+.6*np.sin(4*A)))**.5
    S = np.array([[V(r*wide[j]*f*(1+.035*(furrow[j]-.6)*(i > 0)+.02*math.sin(5*a+4*h_+ph[1]))*math.cos(a), r*wide[j]*f*(1+.035*(furrow[j]-.6)*(i > 0)+.02*math.sin(5*a+4*h_+ph[1]))*math.sin(a), h_+(tilt(r*math.cos(a), r*math.sin(a))+lip(1) if i < 2 else 0)) for j, a in enumerate(A)] for i, (h_, f) in enumerate(zip(z, flare))])
    out_ = bool(np.cross(S[3, 1]-S[3, 0], S[4, 0]-S[3, 0]) @ (S[3, 0]*(1, 1, 0)) < 0)
    vv = top.v("board1", .04+.92*np.abs((np.arange(n+1)/n*4) % 2-1))
    c = (.30+.55*furrow)[None]*np.array([.9, 1., 1., .95, .85, .7, .45])[:, None]
    m.grid(top.mat, S, np.stack(np.broadcast_arrays((z/top.metres)[:, None], np.asarray(vv)[None]), -1), np.clip(c[..., None]*np.array([.66, .52, .40]), 0, 1), True, flip=out_)
    a = ph[2]
    o = V(math.cos(a), math.sin(a), 0)
    works.pole(m, o*r*.75+Z*high*.80, o*r*1.85+Z*high*.96, .026, WOOD, sides=9, seed=seed, col=.62, taper=.7)
    m.solid((0, 0, high/2), (r*2, r*2, high))
    return m


def spoils(w=1.7, high=2.0, seed=0, who=NAGA):
    """A bar on two posts with what was taken from the beaten let down on cords of every length: two skulls with horns on, double strings of claws, a split shield, a long charm of knuckles and hair, a bone club. Seen from -y."""
    import hang
    m = Mesh()
    R = chance(("spoils", seed))
    old = leviathan.OLD
    for s in (-1, 1):
        works.pole(m, (s*w/2, 0, -.05), (s*w/2, 0, high+.02), .046, who.wood, seed=s, sides=11, col=.80)
        beasts.bone(m, [V(s*w/2, 0, high+.01), V(s*w/2, 0, high+.13)], [.040, .038], old, "tenth", 9, knob=(None, 1.5), step=.03, seed=s+3, col=np.array([.60, .50, .38]))
        craft.bind(m, (s*w/2, 0, high-.16), Z, .047, 5, REED, .012, sides=7, col=.62)
    works.pole(m, (-w/2-.20, -.06, high-.03), (w/2+.20, -.06, high-.02), .034, who.wood, seed=seed, sides=10, col=.85)
    bar = high-.03
    drop = lambda x, z, y=-.085: (craft.bind(m, V(x, -.06, bar), V(1, 0, 0), .036, 2, REED, .006, sides=6, col=.6), craft.rope(m, [V(x, -.095, bar), V(x+.004, y, (bar+z)/2), V(x, y, z)], .0052, REED, sides=4, tail=False, col=.70))
    for x, z, kind, s2 in ((-.61, bar-.34, "helm", .098), (.30, bar-.26, "lizard", .22), (.70, bar-.30, "helm", .094)):
        drop(x, z)
        if kind == "helm":
            continue          # it is a model of its own: hang.helmet at the cord's end
        beastskull(m, V(x, -.07, z), V(.10*math.sin(x*9), -.40, -1), V(0, -1, .3), s2, kind, int(x*10)+20, .56, teeth=True, fine=.40)
    for x0 in (-.675, -.545):          # claws on a cord, in a ladder
        P = [V(x0+.012*math.sin(q*7+x0*9), -.085, bar-.56-.46*q) for q in np.linspace(0, 1, 9)]
        craft.rope(m, [V(-.61, -.085, bar-.50), *P], .0046, REED, sides=3, tail=False, col=.62)
        for i, p in enumerate(P):
            sd = -1 if i % 2 else 1
            beasts.fang(m, p, V(sd, -.25, -.28), R.uniform(.058, .080), .0092, old, "tenth", bend=V(0, 0, .018), sides=4, rings=3, seed=i, body=(.74, .62, .44), foot=(.48, .36, .25), tip=(.80, .70, .54))
    x = -.34          # a great straight bone, its foot ground to a point, a grip wound on it
    drop(x, bar-.16)
    beasts.bone(m, [V(x, -.085, bar-.15), V(x+.005, -.085, bar-.52), V(x, -.085, bar-.96)], [.020, .018, .006], old, "tenth", 8, knob=(1.9, None), step=.09, seed=4, col=np.array([.60, .52, .40]))
    craft.bind(m, V(x, -.085, bar-.30), Z, .020, 9, REED, .007, sides=7, col=.5)
    hang.broken(m, V(0., -.10, bar-.66), .245, seed)
    for s in (-1, 1):
        drop(s*.10, bar-.44, -.10)
    for x, top_, L in ((-.07, bar-.90, .20), (.17, bar-.88, .46)):          # what hangs under it: knuckles, hair and claws on one cord
        craft.rope(m, [V(x, -.085, top_+.06), V(x+.006, -.088, top_-L/2), V(x, -.085, top_-L)], .005, REED, sides=3, tail=False, col=.6)
        for i in range(round(L/.06)):
            z = top_-.02-i*.06
            a = i*2.1+x*9
            beasts.bone(m, [V(x-.022*math.cos(a), -.085-.016*math.sin(a), z+.008), V(x+.022*math.cos(a), -.085+.016*math.sin(a), z-.008)], [.009, .009], old, "tenth", 4, knob=(1.5, 1.5), step=.05, seed=i, col=np.array([.56, .44, .31])*R.uniform(.7, 1.15))
        for k in range(4):
            beasts.fang(m, V(x, -.085, top_-L), V((k-1.5)*.35, -.1*(k % 2), -1), R.uniform(.07, .10), .010, old, "tenth", bend=V(.015*(k-1.5), 0, 0), sides=5, rings=4, seed=k, body=(.60, .46, .32), foot=(.38, .27, .18), tip=(.70, .58, .42))
    x = .70          # a club of bone under the last skull
    beasts.bone(m, [V(x, -.05, bar-.60), V(x-.006, -.055, bar-1.0)], [.016, .020], old, "tenth", 8, knob=(1.4, 1.9), step=.06, seed=9, col=np.array([.56, .48, .37]))
    drop(.46, bar-.62, -.09)
    drop(.54, bar-.62, -.09)
    m.solid((0, 0, high/2), (w, .14, high))
    return m


def drumseat(r=.222, high=.41, seed=2):
    """A joint of a great backbone stood on its end to sit on: dished by use, a waist, four stout arms for feet, the hole the cord ran through low down."""
    m = Mesh()
    beasts.stool(m, r, high, 4600, leviathan.OLD, "smooth", seed, np.array([.56, .51, .43]))
    m.solid((0, 0, high/2), (r*2.2, r*2.2, high))
    return m
