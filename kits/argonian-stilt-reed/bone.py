"""What two peoples make of dead beasts: the Hutan-Tzel's masts, posts, hedges and totems, and the Naga's ribs, hides, spears and trophies. z = 0 is the ground."""
from stock import *  # noqa: F403
from stock import BEAST, COPPER, DARK, DYES, IRON, NAGA, REED, SPIKE, WOOD, Mesh, V, Z, beasts, chance, cover, craft, math, np, unit, wares, works


# ------------------------------------------------------------------------------------------------ black bone: the storm mast set
def vertebra(m, a, b, r, seed=0, wings=True, col=1., row="black"):
    """One tail bone from a to b: a waisted body and four blunt wings where the muscle hung."""
    R = chance(("vert", seed))
    a, b = np.asarray(a, float), np.asarray(b, float)
    f = unit(b-a)
    L = np.linalg.norm(b-a)
    beasts.bone(m, [a, (a+b)/2, b], [r*1.12, r*.72, r*.98], BEAST, row, 8 if row == "black" else 12, knob=(1.12, 1.15), seed=seed, step=L/4, col=col)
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
            works.pole(m, p-Z*.4, p+(tip-p)*.86, R.uniform(.05, .075), who.wood, seed=k, sides=6, col=c, caps=(False, False), taper=.92)
            craft.turned(m, p+(tip-p)*.855, tip-p, [(0, .058), (.34, .004)], WOOD if burnt else who.wood, "beam1", sides=6, col=(.28 if burnt else 1.25), cap=False)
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
    C, q = beasts.bone(m, P, [r*.55, r*.95, r, r*.9, r*.8], BEAST, "bone", 9, flat=.62, knob=(None, 1.3), seed=seed, up=(0, 1, 0), step=.55)
    for a, b in zip(C[::2], C[2::2]):
        m.hull([p+V(x, y, 0) for p in (a, b) for x in (-r*.7, r*.7) for y in (-r*.6, r*.6)])
    return m


def spine(l=4.8, r=.42, seed=0, spikes=True, walk=True):
    """A length of backbone along x, centred on z = 0, its spines up, each 1.2 m. walk: a plank way pegged along its top."""
    m = Mesh()
    n = round(l/1.2)
    for i in range(n):
        x = (i+.5)*l/n
        beasts.bone(m, [V(x-.52*l/n, 0, 0), V(x, 0, 0), V(x+.52*l/n, 0, 0)], [r*1.05, r*.70, r*1.05], BEAST, "bone", 9, knob=(1.1, 1.1), seed=seed+i, step=.35)
        if spikes:
            s = (-1) ** i*.5 if walk else 0
            beasts.bone(m, [V(x, s, .05) if walk else V(x, 0, r*.4), V(x-.12, s*1.5, r+.65), V(x-.38, s*1.7, r+1.15)], [r*.40, r*.24, .02], BEAST, "bone", 7, flat=.5, seed=i, step=.4)
        for s in (-1, 1):
            beasts.bone(m, [V(x, 0, 0), V(x, s*r*1.5, .10), V(x-.08, s*r*2.1, -.12)], [r*.35, r*.24, r*.12], BEAST, "bone", 6, seed=i+s, step=.5)
    if walk:
        for i in range(round(l/.30)):
            x = (i+.5)*.30
            craft.member(m, (x, -.55, r+.06), (x+.02, .55, r+.06), .26, .045, WOOD, works.BOARDS[i % 4], arris=0, col=chance((seed, i)).uniform(.8, 1.1), seed=i)
        for y in (-.35, .35):
            works.pole(m, (0, y, r), (l, y, r), .05, WOOD, sides=5, taper=1.)
        m.solid((l/2, 0, r+.02), (l, 1.1, .14))
    return m


def _skull(s, l, w, h):
    """The half width, the height of the crown and its foot along a long low skull, s from the neck (0) to the nose (1)."""
    W = np.interp(s, [0, .10, .30, .45, .62, .85, 1.], [.34, .46, .50, .44, .30, .22, .13])*w
    H = np.interp(s, [0, .10, .30, .45, .62, .85, 1.], [.62, .92, 1., .86, .60, .46, .30])*h
    return W, H


def skull(l=8.4, w=5.2, h=3.5, inside=False, seed=0, teeth=True, door=True):
    """A leviathan's skull lying on its upper jaw's edge along x, nose at +x, big enough for a room: the brain-case behind, the snout before it. inside: the same bone
    from within. The way in is at the back (-x), where the spine was, hides hung round it; the eye sockets are its two windows."""
    m = Mesh()
    HOLES = ((.335, .60, .060, .150), (.515, .70, .082, .130), (.640, .69, .024, .060), (.205, .74, .042, .125), (.865, .30, .050, .085))          # the socket, the great opening before it, the small one, the one behind the eye, the nostril: s, |t|, and how wide
    ROOTS = np.linspace(.50, .98, 11)          # where the teeth stand
    R = np.random.default_rng(seed+5)
    PITS = [(R.uniform(.42, .97), R.uniform(.38, .93), R.uniform(.006, .013)) for _ in range(70)]+[(R.uniform(.02, .40), R.uniform(.1, .95), R.uniform(.006, .010)) for _ in range(25)]

    SEAMS = ((.02, .27, .50, .46, 1), (.43, .80, .36, .31, 2), (.60, .74, .55, .84, 3), (.70, .97, .60, .52, 5), (.22, .30, .10, .52, 4), (.55, .60, .05, .50, 6))          # where the plates of the head meet, and where it has split

    def seam(s, u):          # 1 in a seam or a crack, 0 away from it
        out = 0.
        for a, b, c, e, f in SEAMS:
            if a <= s <= b:
                k = (s-a)/(b-a)
                y = c+(e-c)*k+.012*math.sin(16*k*f**.5+f)+.007*math.sin(41*k+f)
                out = max(out, math.exp(-((u-y)/.016)**2))
        return out

    def ring(s, t, h):          # 1 on the edge of an opening, less within it
        return math.hypot((s-h[0])/h[2], (abs(t)-h[1])/h[3])

    def root(s):          # 1 at a tooth's root, 0 between two
        return max(math.exp(-((s-q)/.015)**2) for q in ROOTS)

    def at(s, t, d=0., full=True):          # t from -1 (right foot) over the crown to 1
        W, H = _skull(s, l, w, h)
        a, u = t*math.pi/2, abs(t)
        x = l*(s-.42)
        crest = .10*h*math.exp(-(t/.12)**2)*np.interp(s, [0, .35, .7], [1., .4, 0])
        brow = .16*h*math.exp(-((u-.50)/.13)**2-((s-.40)/.09)**2)
        k = np.sign(math.sin(a))*abs(math.sin(a))**.82
        d += .030*(math.sin(9*s+5*t+seed)*math.sin(7*t-4*s)+.6*math.sin(23*s+3*t)*math.sin(17*t+2*s))          # nothing that grew is smooth
        if full:
            d += .022*math.sin(61*s+9*t)*math.sin(37*t+13*s)+.012*math.sin(131*s-40*t)
            for o in HOLES:          # the bone turns in to each opening from a thick lip
                r = ring(s, t, o)
                d += min(1., o[3]/.12)*(.17*math.exp(-((r-1.35)/.24)**2)-.16*math.exp(-((r-1.)/.18)**2))
            line = np.interp(s, [.40, .55, .75, .97], [.57, .50, .40, .22])          # the ridge from the brow to the nose, a trough under it
            d += np.interp(s, [.38, .46, .8, 1.], [0, .24, .18, .07])*math.exp(-((u-line)/.045)**2)-np.interp(s, [.38, .5, 1.], [0, .17, .12])*math.exp(-((u-line-.10)/.05)**2)
            d += np.interp(u, [.72, .95, 1.], [0, 1, .8])*((.075*root(s)-.02)*np.interp(s, [.44, .50], [0, 1])+.05*np.interp(s, [.05, .2, .44, .5], [0, 1, 1, 0]))          # each root swells the jaw
            d -= .055*seam(s, u)
            for ps, pt, pr in PITS:
                g = ((s-ps)/pr)**2+((u-pt)/(pr*2.6))**2
                if g < 6: d -= .105*math.exp(-g)
        return V(x, W*k+(np.sign(t)*brow*.6+d*math.sin(a)), H*math.cos(a)**.80+crest+brow*.5+d*math.cos(a)+(.04*(1-root(s))*max(0., u-.88)/.12 if s > .48 and full else 0))

    def shell(ns, nt):          # the points, and what colour each is
        S, T = np.linspace(0, 1, ns), np.linspace(-1, 1, nt)
        U = np.array([[(s, t) for t in T] for s in S])
        for i in range(1, ns-1):          # a point near an opening's edge is moved onto it, so the edge is a curve and no stair
            for j in range(1, nt-1):
                s, t = U[i, j]
                for o in HOLES:
                    r = ring(s, t, o)
                    if abs(r-1) < .55*max(1/(ns-1)/o[2], 2/(nt-1)/o[3]):
                        U[i, j] = o[0]+(s-o[0])/r, np.sign(t)*(o[1]+(abs(t)-o[1])/r)
        P = np.array([[at(*q, 0., not inside) for q in row] for row in U])
        C = np.ones((ns, nt, 3))
        for i in range(ns):
            for j in range(nt):
                s, t = U[i, j]
                u = abs(t)
                dark = .55*math.exp(-min(ring(s, t, o)-1 for o in HOLES if ring(s, t, o) >= .99)/.22) if all(ring(s, t, o) >= .99 for o in HOLES) else .6
                dark += .50*np.interp(u, [.80, .97], [0, 1])*(1-.35*root(s))+.16*(math.sin(27*s+4*t)*math.sin(19*t-8*s)+math.sin(71*s)*math.sin(43*t+5))
                dark += sum(1.05*math.exp(-((s-a)/b)**2-((u-c)/(b*2.6))**2) for a, c, b in PITS if abs(s-a) < .04)
                dark += .75*seam(s, u)
                wet = np.interp(u, [.62, 1.], [0, .8])*(.7+.3*math.sin(23*s))
                moss = max(0., math.sin(13*s+2.1)*math.sin(9*t+1.3)-.15)*1.0*(1-.6*u)+.5*np.interp(u, [.85, 1.], [0, 1])*max(0., math.sin(31*s))
                C[i, j] = 1.02*np.clip(1-dark, .12, 1.15)*(1-np.array([.18, .30, .42])*wet)*(1-moss*np.array([.75, .45, .9]))
        return S, T, U, P, C
    S, T, U, P, C = shell(*((61, 57) if inside else (121, 107)))
    out = lambda i, j, c: c-V(c[0], 0, .2*h)
    gone = lambda U: (lambda i, j: any(np.mean([ring(*U[a, b], o) for a in (i, i+1) for b in (j, j+1)]) < 1 for o in HOLES))
    if inside:
        beasts.skin(m, P*(1, .94, .955), BEAST, "bone", skip=gone(U), out=lambda c: -out(0, 0, c), tone=C*np.array([.46, .41, .34]))
    else:
        beasts.skin(m, P, BEAST, "bone", skip=gone(U), out=lambda c: out(0, 0, c), tone=C)
        _, _, U2, P2, C2 = shell(41, 41)
        beasts.skin(m, P2*(1, .94, .955), BEAST, "bone", skip=gone(U2), out=lambda c: -out(0, 0, c), tone=C2*.5)
    for s in (-1, 1):          # the socket's ring, the bar behind the eye, the jaw's thick edge: set into the bone, not on it
        A = np.linspace(0, 2*math.pi, 17)
        beasts.bone(m, [at(HOLES[0][0]+.066*math.cos(a), s*(HOLES[0][1]+.165*math.sin(a)), -.03, not inside) for a in A], [.13+.03*math.sin(3*a) for a in A], BEAST, "bone", 8, step=.4, seed=s)
        for o in HOLES[1:3]:
            beasts.bone(m, [at(o[0]+(o[2]+.004)*math.cos(a), s*(o[1]+(o[3]+.008)*math.sin(a)), -.05 if not inside else -.01, not inside) for a in A], [.075+.02*math.sin(2*a+s) for a in A], BEAST, "bone", 6, step=.4, seed=s+int(o[0]*90), col=.82)
        beasts.bone(m, [at(q, s*.985, -.04, False) for q in np.linspace(.02, .99, 9)], [.16, .17, .18, .17, .16, .15, .14, .13, .10], BEAST, "bone", 7, step=.6, seed=s+3, col=np.array([.62, .52, .42]))
        beasts.bone(m, [at(.02, s*.72, .03), at(.13, s*.90, .20), at(.26, s*.90, .16), at(.305, s*.74, .02)], [.10, .16, .13, .10], BEAST, "bone", 8, seed=s+6)
        beasts.bone(m, [at(.10, s*.28, -.02), at(.24, s*.34, .05), at(.36, s*.36, .03)], [.10, .15, .12], BEAST, "bone", 8, seed=s+8)
        if not inside:          # horns over the brow and down the cheek, broken and whole, and a crest
            for q, t, L, w3 in ((.36, .33, 1.25, .17), (.27, .30, .95, .15), (.17, .26, .70, .13), (.09, .24, .5, .11), (.12, .92, .75, .13), (.20, .97, .55, .11)):
                p, n3 = at(q, s*t, -.05), at(q, s*t, 1.)-at(q, s*t, 0)
                cut = q == .17 and s > 0
                beasts.bone(m, [p, p+n3*L*.5+V(-.12*L, 0, 0), p+n3*L*(.62 if cut else .95)+V(-.55*L*(.6 if cut else 1), 0, 0)], [w3, w3*.72, w3*.5 if cut else .008], BEAST, "horn", 7, seed=int(q*50), step=.3)
        if teeth:
            for k, q in enumerate(ROOTS):
                p = at(q, s*.965, -.03)
                L, back_, r_ = (.70, .42, .60, .26, .66, .50, .34)[k % 7], (.16, .05, .10, .02, .20, .08, .12)[k % 7], (.13, .085, .115, .07, .12, .10, .08)[k % 7]          # each curved back, none like the next
                beasts.bone(m, [p+Z*.20, p+V(.03, s*.06, -L*.30), p+V(-back_*.4, s*.05, -L*.66), p+V(-back_, s*.0, -L)], [r_*1.05, r_, r_*.62, .006], BEAST, "bone", 10, seed=k, step=.12, col=np.array([1., .92, .76])*(.80+.03*(k % 7)))
                craft.turned(m, p+Z*.03, -Z, [(0, r_*1.5), (.05, r_*1.45), (.09, r_*1.05)], BEAST, "bone", sides=9, col=np.array([.62, .50, .40]), cap=False)
    for s in (-1, 1):          # thin skins laced over the openings: the light comes through them
        for n, o in enumerate(HOLES):
            a, b, c, e = *(o[0]+q*(1.15 if not inside else 1.05)*o[2] for q in (-1, 1)), *(o[1]+q*(1.15 if not inside else 1.05)*o[3] for q in (-1, 1))
            k = -.15 if not inside else .07
            S4 = lambda u, t, s=s, a=a, b=b, c=c, e=e, k=k: at(a+(b-a)*u, s*(c+(e-c)*t), k, False)*((1, 1, 1) if not inside else (1, .94, .955))
            lit = np.array([.80, .52, .38]) if not inside else np.array([.42, .27, .20])
            beasts.hide(m, S4, BEAST, "scraped", out=lambda u, t, s=s: V(0, s, .6), wide=.22, bands=(2, 3, 1, 2, 1)[n], vary=.30, seed=s+3+n*7, back=.85, tint=lambda P: np.clip(.62+.38*np.sin(P[:, 0]*5.1+s)*np.sin(P[:, 2]*4.3+P[:, 0]*2), .30, 1.)[:, None]*np.array([1., .92, .88]), col=lit if n in (0, 1, 3) else .25)
            if n in (0, 1, 3):          # its edge laced to the bone, a patch or two sewn over what tore
                A3 = np.linspace(0, 2*math.pi, 33)
                lift = .03 if not inside else -.05
                f3 = (lambda p: p) if not inside else (lambda p: p*(1, .94, .955))
                craft.rope(m, [f3(at(o[0]+(1.02 if q % 2 else .80)*o[2]*math.cos(t), s*(o[1]+(1.02 if q % 2 else .80)*o[3]*math.sin(t)), (lift if q % 2 else k+(.05 if not inside else -.05)), False)) for q, t in enumerate(A3)], .013, REED, sides=4, tail=False, col=.62)
                for q in range(1):          # one piece let in askew, its seam stitched round
                    c0, c1, w0, w1 = o[0]+o[2]*(-.25+.2*n), o[1]+o[3]*(.25-.3*n), o[2]*.42, o[3]*.36
                    S5 = lambda u, t, c0=c0, c1=c1, w0=w0, w1=w1: f3(at(c0+w0*(2*u-1)*(1-.35*t)+w0*.35*(t-.5), s*(c1+w1*(2*t-1)*(.8+.3*u)), k+(.035 if not inside else -.035), False))
                    beasts.hide(m, S5, BEAST, "scraped", out=lambda u, t, s=s: V(0, s*(1 if not inside else -1), .3), wide=.2, bands=1, seed=s+q+n*3, back=None, col=lit*(.60, .58, .60))
                    craft.rope(m, [S5(u, t)+V(0, s*(.012 if not inside else -.012), 0) for u, t in [(k2/5, 0) for k2 in range(5)]+[(1, k2/5) for k2 in range(5)]+[(1-k2/5, 1) for k2 in range(5)]+[(0, 1-k2/5) for k2 in range(6)]], .009, REED, sides=3, tail=False, col=.45)
    if inside:          # great stained skins laced over the holes from within, red where the light comes through
        f4 = lambda p: p*(1, .94, .955)
        for s in (-1, 1):
            for n, (a, b, c, e) in enumerate(((.075, .415, .40, .87), (.425, .592, .50, .87))):
                fr = lambda u, t: (a+(b-a)*(u+.035*math.sin(9*t+n)*math.sin(math.pi*u)), c+(e-c)*(t+.05*math.sin(7*u+s+n)*(1-abs(2*t-1))))
                def S6(u, t, s=s, a=a, b=b, c=c, e=e, n=n):
                    q, w4 = a+(b-a)*u, c+(e-c)*t
                    return f4(at(q, s*w4, -.05-.055*math.sin(math.pi*u)*math.sin(math.pi*t)-.018*math.sin(15*u+6*t+n)*math.sin(math.pi*u), False))
                def stain(P, s=s, n=n):
                    g = .60+.40*np.sin(P[:, 0]*4.1+s+n)*np.sin(P[:, 2]*3.7+P[:, 0]*1.6)
                    return np.clip(g, .25, 1.)[:, None]*np.array([1., .80, .74])
                beasts.hide(m, S6, BEAST, "scraped", out=lambda u, t, s=s: V(0, -s, .2), wide=.16, bands=2, seed=s+n*5+31, vary=.35, back=None, tint=stain, col=np.array([.86, .40, .27]))
                E4 = [(k4/9, 0.) for k4 in range(9)]+[(1., k4/6) for k4 in range(6)]+[(1-k4/9, 1.) for k4 in range(9)]+[(0., 1-k4/6) for k4 in range(7)]
                grow = lambda u, t, g: (.5+(u-.5)*g, .5+(t-.5)*g)
                craft.rope(m, [f4(at(a+(b-a)*grow(u, t, 1.07 if q4 % 2 else .95)[0], s*(c+(e-c)*grow(u, t, 1.07 if q4 % 2 else .95)[1]), -.075, False)) for q4, (u, t) in enumerate(E4)], .014, REED, sides=4, tail=False, col=.5)
                m4 = [S6(.30+.40*k4/12+.05*math.sin(k4*1.3), k4/12)+V(0, -s*.022, 0) for k4 in range(13)]          # a long tear sewn up
                craft.rope(m, m4, .010, REED, sides=3, tail=False, col=.35)
                for k4 in range(1, 12):
                    craft.rope(m, [m4[k4]+V(-.05, 0, .012), m4[k4]+V(.05, 0, -.012)], .006, REED, sides=3, tail=False, col=.4)
    if inside:          # a curtain of hide where the snout narrows
        w6, h6 = _skull(.60, l, w, h)
        beasts.hide(m, lambda u, t: V(l*(.60-.42), (2*u-1)*w6*.92*math.cos(max(0, t-.35)*1.9), h6*.93*t), BEAST, "croc", out=(-1, 0, 0), wide=.3, seed=6)
        m.solid((l*.18, 0, h6/2), (.12, 2*w6, h6))
    back = [p*(1, .97, .97) for p in P[0]]          # the back of the head, where the spine went in: hides across it, and a way in 1.1 wide
    x = back[0][0]+.04
    Yr, Zr = np.array([p[1] for p in back]), np.array([p[2] for p in back])
    o = np.argsort(Yr)
    top = lambda y: float(np.interp(y, Yr[o], Zr[o]))
    half = .56 if door else 0.
    W0 = Yr.max()
    for s in (-1, 1):
        S2 = lambda u, t, s=s: V(x, s*(half+(W0-half)*u), -.05+(top(s*(half+(W0-half)*u))+.05)*t)
        beasts.hide(m, S2, BEAST, "scraped", out=(-1, 0, 0), wide=.35, seed=s+2, back=.7)
        if door:
            beasts.bone(m, [V(x, s*half, -.1), V(x, s*(half+.02), 1.95)], [.09, .08], BEAST, "bone", 7, knob=(None, 1.3), seed=s+4)
        m.solid((x, s*(half+W0)/2, 1.), (.10, W0-half, 2.))
    if door:
        S3 = lambda u, t: V(x, -half+2*half*u, 1.93+(top(-half+2*half*u)-1.93)*t)
        beasts.hide(m, S3, BEAST, "scraped", out=(-1, 0, 0), wide=.35, seed=9, back=.7, bands=1)
        beasts.bone(m, [V(x-.02, -half-.2, 1.96), V(x-.02, half+.2, 1.98)], [.07, .07], BEAST, "bone", 7, knob=(1.4, 1.4), seed=8)
    a, b = len(S)//20, len(T)//14          # what stops a walker: broad plates
    for i in range(0, len(S)-1, a):
        for j in range(0, len(T)-1, b):
                q = P[np.ix_([i, min(i+a, len(S)-1)], [j, min(j+b, len(T)-1)])].reshape(-1, 3)
                m.hull(np.concatenate([q, q*(1, .93, .94)]))
    return m


def jaw(l=6.4, w=3.4, seed=0):
    """The lower jaw, laid flat for a landing: two bones that meet at +x, their teeth standing along them, planks between."""
    m = Mesh()
    for s in (-1, 1):
        C, _ = beasts.bone(m, [V(-l/2, s*w/2, .10), V(-l*.1, s*w*.50, .12), V(l*.3, s*w*.27, .16), V(l/2, s*.12, .30)], [.30, .26, .22, .16], BEAST, "bone", 8, knob=(1.4, None), seed=s+1)
        for k in range(8):
            p = V(*[np.interp(-.15+k/8*.62, [-.5, -.1, .3, .5], [a[i] for a in (V(-l/2, s*w/2, .3), V(-l*.1, s*w*.5, .32), V(l*.3, s*w*.27, .34), V(l/2, s*.12, .4))]) for i in range(3)])
            beasts.bone(m, [p, p+V(.03, s*.05, .28), p+V(-.04, s*.02, .62-.18*(k % 2))], [.10, .075, .005], BEAST, "horn", 6, seed=k, step=.25)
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
    beasts.hide(m, S, BEAST, row, out=(0, 1, 0), seed=seed, col=col, wide=.4, back=.8)
    if lace:
        for s, x, h in ((0, 0, high), (1, w, top)):
            for z in np.arange(.2, h, .34):
                craft.rope(m, [S(s, z/h), (x, .05, z+.05)], .010, REED, sides=3, tail=False)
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
                    row = R.choice(("blood", "sail", "indigo"))
                    L, w = R.uniform(.5, .9), R.uniform(.16, .26)
                    m.add(wares.cloth([a+V(0, 0, 0), a+u*w, a+u*w*.9-Z*L+o*.10, a-Z*L*.9+o*.08], DYES, row, sag=.02, hem="raw", torn=.6, seed=k))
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


def trophies(w=2.4, high=2.5, seed=0, who=NAGA, skulls=2):
    """A bar on two forked posts with what has been beaten hung from it by cords: long bones, jaws and teeth. Captured arms are held things: they hang from its free cords."""
    m = Mesh()
    R = chance(("trophy", seed))
    for s in (-1, 1):
        works.pole(m, (s*w/2, 0, -.4), (s*w/2, 0, high), .055, who.wood, seed=s, sides=7)
        for k in (-1, 1):
            works.pole(m, (s*w/2, 0, high-.12), (s*w/2, k*.16, high+.18), .034, who.wood, seed=k, sides=5)
        craft.bind(m, (s*w/2, 0, high-.10), Z, .055, 4, REED, .016)
    works.pole(m, (-w/2-.25, 0, high+.05), (w/2+.25, 0, high+.05), .045, who.wood, seed=seed, sides=7)
    n = round(w/.26)
    for i in range(n):
        x = -w/2+.2+(w-.4)*i/(n-1)
        a, L = V(x, 0, high), R.uniform(.12, .5)
        craft.rope(m, [a, a-Z*L], .007, REED, sides=3, tail=False)
        q = a-Z*L
        kind = i % 4
        if kind == 3:
            continue
        b = R.uniform(.28, .62)
        beasts.bone(m, [q, q-Z*b+V(R.uniform(-.05, .05), 0, 0)], [.028, .024], BEAST, R.choice(("bone", "bone", "black", "horn")), 5, knob=(1.6, 1.7), step=.3, seed=i)
    for k in range(skulls):          # small beasts' skulls on the posts' heads
        s = -1 if k == 0 else 1
        p = V(s*w/2, -.05, high+.26)
        beasts.bone(m, [p+V(0, .16, .02), p+V(0, 0, .03), p+V(0, -.24, -.06)], [.10, .12, .05], BEAST, "bone", 7, step=.1, seed=k)
    m.solid((0, 0, high/2), (w, .14, high))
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
