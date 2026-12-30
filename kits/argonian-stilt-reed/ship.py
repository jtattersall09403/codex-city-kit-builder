"""What the Topal coast lives in: ships taken apart. An upturned hull on posts, a hull's side stood up for a wall, masts, a slip of logs and the wheel that hauled over it.
Whole ships are the wreck-timber kit's; this makes half of one into a house. The tar and the ribs are on the outside of nothing: a hull upside down shows its planks out and its ribs in."""
from stock import *  # noqa: F403
from stock import DARK, IRON, REED, SOUL, WOOD, Mesh, V, Z, chance, cover, craft, math, np, unit, works


def lines(l, b, d):
    """A hull's skin: at(s, t) with s from stern 0 to stem 1 and t from the keel 0 to the rail 1, as (x, half breadth, height over the keel)."""
    def at(s, t):
        full = np.interp(s, [0, .08, .30, .62, .85, 1.], [.62, .80, 1., .97, .58, .02])
        rise = np.interp(s, [0, .10, .30, .70, .92, 1.], [.22, .08, 0, 0, .10, .34])*d
        sheer = np.interp(s, [0, .5, 1.], [.16, 0, .26])*d
        y = b/2*full*math.sin(min(1., t*1.12)*math.pi/2)**.72
        z = rise+(d+sheer-rise)*t**1.35
        return V(l*(s-.5)+.10*l*t*max(0, s-.8), y, z)
    return at


def hull(l=11., b=4.6, d=2.5, inside=False, door=None, wins=(), who=SOUL, seed=0, post=.55, cut=None, enddoor=None, skirt=True, end=True):
    """A hull upside down along x, its rail at z = post, its keel at post + d: strakes, a tarred keel, patches of plank and lead. inside: the same from within, with its ribs. door: (side, s0, s1) cut in its flank with a framed way out
    standing square to it; wins: [(side, s)] small ports. cut: only from this share of its length (a hull sawn in two). enddoor: a door's middle (y) in the boarded end. A low plank wall closes it from the floor (z = 0) to its rail; skirt=False leaves it open on its posts, end=False leaves the sawn end open."""
    m = Mesh()
    R = chance(("hull", seed))
    at = lines(l, b, d)
    flip = lambda p: V(p[0], p[1], post+d-p[2])
    ns, nt = 22, 9
    S = np.linspace(cut or 0, 1, ns+1)
    T = np.linspace(0, 1, nt+1)
    wood = who.wood if inside else WOOD          # outside she has bleached: her tar is gone but in the seams
    k_in = .93
    ds = None if door is None else (door[1], door[2])
    for side in (-1, 1):
        G = np.array([[flip(at(s, t))*(1, side, 1) for s in S] for t in T])
        for j in range(nt):          # a strake at a time, each its own plank row and tone, lapped a little
            tone = R.uniform(.62, 1.0)*np.array([1., .95, .88]) if not inside else R.uniform(.55, 1.2)*np.array([1., R.uniform(.92, 1.02), R.uniform(.84, 1.)])
            if j in (3, 7) and nt > 6:          # a strake with some of her old paint on it
                tone = tone*np.array([.55, .82, .80])*1.1
            row = works.BOARDS[j % 4]
            va, vb = float(wood.v(row, .03)), float(wood.v(row, .97))
            u0 = R.random()
            for i in range(ns):
                sm, tm = (S[i]+S[i+1])/2, (T[j]+T[j+1])/2
                if ds and side == door[0] and ds[0] < sm < ds[1] and tm > .24:
                    continue
                if any(w[0] == side and abs(sm-w[1]) < .55*(S[1]-S[0]) and j == nt-4 for w in wins):
                    continue
                for face in ((1,) if not inside else (-1,)):
                    q = [G[j, i], G[j, i+1], G[j+1, i+1], G[j+1, i]]
                    lap = .030
                    if face > 0:
                        q[2], q[3] = (p+V(0, side*lap, -.02) for p in (q[2], q[3]))
                    else:
                        q = [V(p[0]*.985, p[1]*k_in, post+(p[2]-post)*.965) for p in q]
                    n = np.cross(q[1]-q[0], q[3]-q[0])
                    out = V(0, side, .5)
                    uv = [(u0+S[i]*l/2, va), (u0+S[i+1]*l/2, va), (u0+S[i+1]*l/2, vb), (u0+S[i]*l/2, vb)]
                    if (n @ out)*face < 0:
                        q, uv = q[::-1], uv[::-1]
                    m.quad(wood.mat, *q, uv, tone*(1. if face > 0 else .80)*R.uniform(.95, 1.04))
        if inside:          # the caulking stands out of her seams
            for j in range(1, nt):
                craft.rope(m, [V(p[0]*.985, p[1]*k_in*.992, post+(p[2]-post)*.962) for p in G[j]], .013, wood, "beam1", sides=3, tail=False, col=.22)
        for i in range(0, ns, 3):
            for j in range(0, nt, 3):
                a = [G[min(j+dj, nt), min(i+di, ns)] for di in (0, 3) for dj in (0, 3)]
                sm, tm = (S[i]+S[min(i+3, ns)])/2, (T[j]+T[min(j+3, nt)])/2
                if ds and side == door[0] and S[i] < ds[1] and S[min(i+3, ns)] > ds[0] and tm > .24:
                    continue
                m.hull(a+[V(p[0], p[1]*.93, p[2]-.05) for p in a])
        rail = [flip(at(s, 1.))*(1, side, 1)-Z*.03 for s in S]
        gaps = [i for i, s in enumerate(S) if ds and side == door[0] and ds[0]-.01 < s < ds[1]+.01]
        for a, b_, i in zip(rail, rail[1:], range(ns)):
            if i in gaps and i+1 in gaps:
                continue
            craft.member(m, a, b_, .16, .14, wood, "beam0", arris=.01, col=.85, seed=i, ends=(False, False))
        if inside:          # her ribs, bent, a hand apart from the planks, and a clamp along them
            for s in np.linspace((cut or 0)+.05, .92, 10):
                if ds and side == door[0] and ds[0]-.02 < s < ds[1]+.02:
                    continue
                q = [flip(at(s, t))*(1, side*.90, 1) for t in np.linspace(.03, 1, 8)]
                q = [V(p[0], p[1], post+(p[2]-post)*.945) for p in q]
                craft.bent(m, q, .13, .12, wood, "beam1", up=(1, 0, 0), col=.9, seed=int(s*50))
    keel = [flip(at(s, 0))+Z*.08 for s in np.linspace(cut or 0, 1, 9)]
    if not inside:
        craft.bent(m, keel, .16, .30, wood, "beam0", up=(0, 0, 1), col=.75, seed=seed)
        for a, k in ((V(l/2-.02, 0, post+d-.34*d), 1),):          # the stem, upside down, and lead patches
            craft.bent(m, [flip(at(1., t))*(1, 0, 1)+V(.06, 0, 0) for t in np.linspace(0, 1, 6)], .14, .22, wood, "beam0", up=(1, 0, 0), col=.8)
        for _ in range(4):
            s, t, side = R.uniform(.2, .8), R.uniform(.25, .7), R.choice((-1, 1))
            if ds and side == door[0] and ds[0]-.08 < s < ds[1]+.08:
                continue
            p = [flip(at(s+a, t+b_))*(1, side, 1)+V(0, side*.05, .03) for a, b_ in ((0, 0), (.06, .0), (.06, .13), (0, .13))]
            n = np.cross(p[1]-p[0], p[3]-p[0])
            if n @ V(0, side, .5) < 0:
                p = p[::-1]
            m.quad(IRON.mat, *p, [(.1, .1), (.4, .1), (.4, .3), (.1, .3)], .9)
    else:
        craft.bent(m, [V(p[0], 0, post+(p[2]-post)*.93) for p in keel], .22, .20, wood, "beam0", col=.75, seed=seed)
    e0 = [flip(at(cut or 0, t)) for t in np.linspace(0, 1, 7)]          # her stern, or where she was sawn: boarded across
    ring = [p for p in e0[::-1]]+[p*(1, -1, 1) for p in e0[1:]]
    k = 1. if not inside else .95
    W = max(p[1] for p in e0)
    n = round(2*W/.27)
    n += (n % 2 == 0) and enddoor is not None
    for i in range(n if end else 0):
        y0, y1 = -W+2*W*i/n, -W+2*W*(i+1)/n
        ym = (y0+y1)/2
        z1 = np.interp(abs(ym), [p[1] for p in e0], [p[2] for p in e0])
        x = e0[0][0]+(.02 if inside else -.02)
        lo = 0. if enddoor is None or abs(ym-enddoor) > .62 else 2.09
        if z1-lo > .1:
            craft.member(m, V(x, ym, lo-.03*(lo == 0)), V(x, ym, z1+.02), (y1-y0)-.012, .05, wood, works.BOARDS[i % 4], arris=0, up=(1, 0, 0), col=R.uniform(.75, 1.05), seed=i)
    if not end:
        pass
    elif enddoor is None:
        m.solid((e0[0][0], 0, (post+d)*.42), (.14, 2*W, (post+d)*.84))
    else:
        x = e0[0][0]
        for a, b_ in ((-W, enddoor-.6), (enddoor+.6, W)):
            m.solid((x, (a+b_)/2, 1.1), (.14, b_-a, 2.2))
        m.solid((x, enddoor, 2.6), (.14, 1.3, .9))
        for s in (-1, 1):
            craft.member(m, V(x, enddoor+s*.60, -.02), V(x, enddoor+s*.60, 2.16), .10, .16, wood, "beam0", up=(1, 0, 0), col=1.05, seed=s)
        craft.member(m, V(x, enddoor-.78, 2.14), V(x, enddoor+.78, 2.14), .20, .13, wood, "beam1", col=1.05)
    import house
    for side in (-1, 1) if skirt else ():          # the low wall under her rail
        r_ = [flip(at(s, 1.))*(1, side, 1) for s in S]
        for a, b_, sm in zip(r_[::2], r_[2::2], S[1::2]):
            if ds and side == door[0] and ds[0]-.03 < sm < ds[1]+.03:
                continue
            p, q = (a, b_) if side < 0 else (b_, a)
            f = .985 if inside else 1.
            house.planks(m, p[:2]*(1, f), q[:2]*(1, f), -.02, max(p[2], q[2])+.03, wood, seed, col=.9)
            m.solid((*(p+q)[:2]/2, post/2), (np.linalg.norm((q-p)[:2])+.05, .12, post+.1), math.atan2(*(q-p)[1::-1]))
    t = flip(at(1., 1.))
    if skirt:
        craft.member(m, V(t[0]-.05, 0, -.05), V(t[0]-.02, 0, t[2]+.3), .20, .24, wood, "beam0", col=.8)
    if door:
        sd, a, b_ = door
        x0, x1 = l*(a-.5), l*(b_-.5)
        y = max(at(s, 1.)[1] for s in np.linspace(a, b_, 4))*sd
        top = 2.15
        for x in (x0, x1):
            craft.member(m, V(x, y, -.02), V(x, y, top+.05), .14, .14, wood, "beam0", col=1.05)
            yi = max(at((x/l)+.5, t)[1] for t in (.2,))*sd
            craft.member(m, V(x, y, top), V(x, yi, top+.12), .10, .12, wood, "beam1", col=.95)
            q = [V(x, y, 0), V(x, y, top), V(x, yi, top+.1), V(x, np.interp(.9, [0, 1], [yi, y]), post)]
            for f in (1, -1):
                uv = [(p[2]/2, .3+.1*p[1]) for p in q]
                m.poly(wood.mat, q if f > 0 else q[::-1], uv if f > 0 else uv[::-1], .8)
        craft.member(m, V(x0-.15, y+sd*.02, top+.10), V(x1+.15, y+sd*.02, top+.10), .20, .14, wood, "beam1", col=1.)
        yi = at((a+b_)/2, .22)[1]*sd
        cover.boards_over(m, __import__("shapely").box(x0-.2, min(y+sd*.35, yi), x1+.2, max(y+sd*.35, yi)), (0, 1), top+.24, wood, .22, .04, .95, (0, .06), seed=seed)
        dw = 1.1
        c = (x0+x1)/2
        for p, q in ((x0, c-dw/2), (c+dw/2, x1)):
            if q-p > .06:
                import house
                house.planks(m, (p, y) if sd < 0 else (q, y), (q, y) if sd < 0 else (p, y), 0, top, wood, seed)
                m.solid(((p+q)/2, y, top/2), (q-p, .14, top))
    return m


def hullside(l=4.8, high=3.0, who=SOUL, seed=0, ribs=True, holes=(), sag=.5):
    """A length of a ship's side stood up as a wall along x: strakes outside (-y), ribs inside standing over the top. holes: (x, z, r) old ports."""
    m = Mesh()
    R = chance(("side", seed))
    n = round(high/.26)
    prof = lambda z: -.32*math.sin(math.pi*min(1, z/high*.9))*sag
    for j in range(n):
        z0, z1 = high*j/n, high*(j+1)/n-.008
        cut = sorted([(x-r, x+r) for x, z, r in holes if z0 < z+r and z1 > z-r])
        at_ = 0.
        for a, b in [*cut, (l, l)]:
            if a-at_ > .1:
                brk = R.uniform(at_+.3, a-.3) if a-at_ > 2.4 else None
                for s, e in ([(at_, brk-.004), (brk+.004, a)] if brk else [(at_, a)]):
                    craft.member(m, V(s, prof((z0+z1)/2), (z0+z1)/2), V(e, prof((z0+z1)/2), (z0+z1)/2), .055, z1-z0, who.wood, works.BOARDS[j % 4], up=(0, 0, 1), arris=0 if j % 2 else .006, col=R.uniform(.70, 1.05), seed=j+int(s*5), ends=(s == 0, e == l))
            at_ = b
    if ribs:
        for x in np.arange(.4, l, 1.05):
            top = high+R.uniform(.2, .9)
            craft.bent(m, [V(x, prof(z)+.12, z) for z in np.linspace(0, top, 6)], .15, .16, who.wood, "beam0", up=(1, 0, 0), col=.9, seed=int(x*9), taper=.8)
    m.solid((l/2, -.05, high/2), (l, .3, high))
    return m


def mast(high=11., r=.20, lean=0., yard=None, foot=-.6, who=SOUL, seed=0, name=True):
    """A ship's mast stood in the ground or the mud, tarred to a man's height, wooldings of rope up it, a name cut in it. yard: (height, length) of a spar across it along x."""
    m = Mesh()
    t = V(lean*high, 0, high)
    f = V(0, 0, foot)
    n = 6
    craft.turned(m, f, t-f, [(np.linalg.norm(t-f)*s, r*(1-.42*s)) for s in np.linspace(0, 1, n)], who.wood, "beam0", sides=10, col=.95)
    for s in np.arange(.16, .92, .13):
        craft.bind(m, f+(t-f)*s, t-f, r*(1-.42*s), 5, REED, .017, col=.75)
    if name:
        p = f+(t-f)*((1.7-foot)/(high-foot))
        craft.turned(m, p-(t-f)/np.linalg.norm(t-f)*.17, t-f, [(0, r*.99), (.01, r*1.03), (.33, r*1.02), (.34, r*.98)], WOOD, "board3", sides=10, col=.72, cap=False)
    if yard:
        h, L = yard
        c = f+(t-f)*((h-foot)/(high-foot))
        for s in (-1, 1):
            works.pole(m, c+V(0, -.2, 0), c+V(s*L/2, -.2, .05*s), .085, who.wood, seed=s, sides=8, taper=.6)
            craft.rope(m, [c+V(s*L*.45, -.2, .06), t-Z*.3], .014, REED, sides=4, tail=False)
        craft.bind(m, c, t-f, r*1.05, 6, REED, .022)
    m.hull([f+V(x, y, .5) for x in (-r, r) for y in (-r, r)]+[f+(t-f)*.6+V(x, y, 0) for x in (-r, r) for y in (-r, r)])
    return m


def slip(l=7.2, w=4.2, rise=1.2, seed=0, who=SOUL):
    """A slip of worn logs climbing along x: sleepers across, greased rails of split log on them, hollowed where the keels ran."""
    m = Mesh()
    R = chance(("slip", seed))
    H = lambda x: rise*x/l
    n = round(l/.62)
    for i in range(n):
        x = (i+.5)*l/n
        a, b = -w/2-R.uniform(-.1, .3), w/2+R.uniform(-.1, .3)
        craft.turned(m, V(x, a, H(x)-.02), V(0, 1, R.uniform(-.01, .01)), [(0, .15), (.1, .16), ((b-a)*.5, .13), (b-a-.1, .16), (b-a, .15)], WOOD, "beam0", sides=9, col=R.uniform(.70, 1.0))
    for y in (-w*.24, w*.24):
        craft.member(m, V(0, y, H(0)+.17), V(l, y, H(l)+.17), .24, .14, who.wood, "beam1", arris=.03, col=.55, seed=int(y))
    m.hull([V(x, y, H(x)+z) for x in (0, l) for y in (-w/2, w/2) for z in (-.3, .11)])
    return m


def capstan(r=.52, high=1.7, bars=6, reach=2.4, who=SOUL, seed=0):
    """The winding-wheel: a drum of staves on a post with bars at the breast, rope lying on it turn by turn, a trodden ring of planks round it."""
    m = Mesh()
    D = high*.52
    craft.turned(m, (0, 0, -.5), Z, [(0, .19), (high+.75, .16)], who.wood, "beam0", sides=10, col=.9)
    for k in range(12):
        a = k*2*math.pi/12
        d = V(math.cos(a), math.sin(a), 0)
        craft.bent(m, [d*r*1.12+Z*.16, d*r*.86+Z*(.16+D*.5), d*r*1.05+Z*(.16+D)], .22, .09, who.wood, "beam1", up=d, col=.8+.2*(k % 2), seed=k)
    for z in (.12, .16+D):
        craft.turned(m, (0, 0, z), Z, [(0, r*1.25), (.02, r*1.30), (.12, r*1.30), (.14, r*1.22)], who.wood, "board1", sides=16, col=.95)
    for i in range(7):
        z = .34+i*.062
        q = r*np.interp((z-.16)/D, [0, .5, 1], [1.17, .92, 1.1])+.045
        craft.rope(m, [V(q*math.cos(a), q*math.sin(a), z) for a in np.linspace(0, 2*math.pi, 15)], .030, REED, sides=5, tail=False, col=.85)
    for k in range(bars):
        a = k*2*math.pi/bars+.2
        d = V(math.cos(a), math.sin(a), 0)
        works.pole(m, d*.12+Z*(.32+D+.10), d*reach+Z*(.32+D+.14), .055, WOOD, seed=k, sides=7, col=1.05)
    craft.turned(m, (0, 0, .30+D), Z, [(0, .34), (.02, .38), (.24, .38), (.30, .22)], who.wood, "beam0", sides=12, col=.85)
    craft.hoop(m, (0, 0, .42+D), Z, .74, .74, .05, IRON, "strap")
    m.hull([V(r*1.3*math.cos(a), r*1.3*math.sin(a), z) for a in np.linspace(0, 6.28, 9) for z in (0, .2+D)])
    return m


def hullroof(l=10., b=4.6, d=2.2, high=2.35, cut=.30, who=SOUL, seed=5):
    """The other half of the ship, stood higher on posts with its sawn end open: a roof for a smith, a market or a boat. z = 0 is the ground."""
    m = Mesh()
    kw = dict(l=l, b=b, d=d, post=high, cut=cut, who=who, seed=seed, skirt=False, end=False)
    m.add(hull(**kw))
    q = hull(inside=True, **kw)
    m.add(q)
    m.hulls, m.boxes = hull(**kw).hulls, []
    at = lines(l, b, d)
    for s in np.linspace(cut+.03, .90, 4):
        for k in (-1, 1):
            p = at(s, 1.)
            x, y, z = p[0], k*(p[1]-.10), high+d-p[2]
            works.pole(m, V(x, y*1.03, -.5), V(x, y, z+.10), .12, WOOD, seed=int(s*30)+k, sides=8, col=.85)
            craft.bind(m, V(x, y, z-.12), Z, .12, 5, REED, .022)
            m.solid((x, y, high/2), (.26, .26, high))
            if s < .85:
                works.pole(m, V(x, y, high-.9), V(x+.8, y*.985, high-.02), .05, WOOD, sides=5, caps=(False, False))
        y = at(s, 1.)[1]
        craft.member(m, V(at(s, 1.)[0], -y, high+.02), V(at(s, 1.)[0], y, high+.02), .14, .16, who.wood, "beam0", col=.9)
    return m
