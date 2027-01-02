"""Furniture that sets these peoples apart and that nobody holds. Each stands on z = 0, its back to +y and its user at -y, about its own middle.

What was tried first, by its word in kits/core/furnish/table.json: `bench`, `stool` and `work table` (King of the Murkmire's, turned and inlaid: right for a house, too fine for a
weir or a camp), `cot` (a Legion one), `weapon rack` (sawn, iron-shod), `counter` (panelled). A thing that already looks right is taken from the table.
"""
import weave
from stock import *  # noqa: F403
from lite import hearth as fire_  # noqa: E402
from stock import BEAST, CLAY, COAST, DYES, IRON, NAGA, REED, RIVER, SKIN, SOUL, SPIKE, WOOD, DARK, Mesh, V, Z, beasts, chance, cover, craft, math, np, unit, wares, works

LIE = dict(hammock=.52, slingbed=.50, bunk=.52)          # the height of the surface a sleeper lies on

FIELD = craft.Stock("SrWhite", dict(all=(.018, .108)), 4., "stone")


def hammock(l=2.7, w=.8, who=RIVER, posts=True, seed=0):
    """A net bed along x between two posts (or whatever is there), its middle at .52."""
    m = Mesh()
    H = lambda t: .52+.72*(2*t-1)**2
    if posts:
        for s in (-1, 1):
            works.pole(m, (s*l/2, 0, -.05), (s*l/2, 0, 1.75), .06, who.wood, seed=s, sides=7)
            craft.bind(m, (s*l/2, 0, 1.42), Z, .06, 5, REED, .018)
            works.pole(m, (s*l/2, -.45, .04), (s*l/2, .45, .04), .05, who.wood, sides=6)
            m.solid((s*l/2, 0, .85), (.14, .14, 1.7))
    T = np.linspace(.12, .88, 9)
    P = np.array([[V((t-.5)*(l-.1), y*w*(1-.55*(2*t-1)**4), H(t)+.16*(2*y)**2) for t in T] for y in np.linspace(-.5, .5, 7)])
    cover.mat_over(m, P, REED, fringe=0, col=np.asarray(who.tint)*.95, out=(0, 0, 1), seed=seed)
    for s, k in ((-1, 0), (1, -1)):
        for j in range(0, 7, 2):
            craft.rope(m, [P[j, k], V(s*(l/2-.05), 0, 1.40)], .010, REED, sides=3, tail=False)
    m.solid((0, 0, .45), (l*.62, w*.8, .14))
    return m


def slingbed(l=2.05, w=.9, who=SPIKE, row=None, seed=0, head=True, col=None, frame=None):
    """A bed for people who keep no metal: a hide, or a cloth (row: a name of weave.DYE), laced turn by turn over a frame of bone, sagging where it is lain in. Head at +x, with a roll for it."""
    m = Mesh()
    row = row or "scraped"
    woven = row in weave.DYE
    import pelt
    bone_ = "black" if who.trim == "spike" and frame is None else "bone"          # frame: a colour for pale bone, whoever the people are
    fr = dict(col=np.asarray(frame, float)) if frame is not None else {}
    for s in (-1, 1):
        beasts.bone(m, **fr, path=[V(-l/2-.10, s*w/2, .46), V(0, s*(w/2+.02), .44), V(l/2+.10, s*w/2, .47)], radii=[.044, .038, .044], stock=BEAST, row=bone_, sides=10 if frame is not None else 8, knob=(1.35, 1.35), seed=s+1, step=max(.34, (l+.2)/(5 if weave.NEAR[0] else 3)))
        beasts.bone(m, **fr, path=[V(s*l/2, -w/2-.07, .44), V(s*l/2, w/2+.07, .44)], radii=[.038, .038], stock=BEAST, row=bone_, sides=10 if frame is not None else 8, knob=(1.3, 1.3), seed=s+4, step=.3)
        for q in (-1, 1):
            beasts.bone(m, **fr, path=[V(s*(l/2+.02), q*(w/2+.02), 0), V(s*l/2, q*w/2, .30), V(s*(l/2-.01), q*w/2, .60)], radii=[.052, .042, .046], stock=BEAST, row=bone_, sides=10 if frame is not None else 10 if weave.NEAR[0] else 7, knob=(1.25, 1.50 if frame is not None else 1.22), seed=s+q+7, step=.15 if weave.NEAR[0] else .3)
            weave.lash(m, (s*l/2, q*w/2, .455), Z, .066, 3, .0125, 2, turn=.6*s*q, per=6, sides=3)
            if frame is not None and weave.NEAR[0]:          # the joint's own head, round and rubbed
                weave.rock(m, V(s*(l/2-.01), q*w/2, .60), (.068, .066, .036), BEAST, "bone", np.asarray(frame, float), s+q*3, cut=0, n=4, rough=.05)
    n = 7 if frame is not None else 12 if weave.NEAR[0] else 5                                   # laces a side
    nx, ny = (2*n+1, 11) if frame is not None and weave.NEAR[0] else (2*n+1, 9 if weave.NEAR[0] else 6)
    pull = lambda t: math.sin(math.pi*t)**2                          # between two laces the edge draws in
    E = lambda u, s: V(-l/2+.085+(l-.17)*u, s*(w/2-.050-.016*pull(u*n)), .462)
    G = []
    for i in range(nx):
        u = i/(nx-1)
        a, b = E(u, -1), E(u, 1)
        G.append([a+(b-a)*t+V((.024*pull(t*4) if i == 0 else -.024*pull(t*4) if i == nx-1 else 0), 0,
                  -.075*(math.sin(math.pi*u)**.7)*math.sin(math.pi*t)**.8+.007*math.cos(2*math.pi*u*n)*math.exp(-min(t, 1-t)*w/.09)+.006*math.sin(9*u+5*t+seed)*math.sin(math.pi*t)) for t in np.linspace(0, 1, ny)])
    G = np.array(G)
    tone = {}
    if frame is not None:          # a hide lain on for years: creased across where the sleeper turns, dark with sweat down its middle
        from sheets import field
        f1, f2 = field.noise(311+seed, 2, 9, 1.1, stretch=.4, shape=(128, 128)), field.noise(312+seed, 4, 40, 1., shape=(128, 128))
        I, J = np.meshgrid(np.arange(nx)*127//(nx-1), np.arange(ny)*90//(ny-1), indexing="ij")
        crease = np.exp(-(f1[I, J]/.22)**2)
        G[1:-1, 1:-1, 2] -= (.013*crease-.008*f2[I, J])[1:-1, 1:-1]
        T_ = np.linspace(0, 1, ny)[None]
        tone = dict(tone=np.clip((1-.48*crease+.20*f2[I, J]-.30*np.exp(-((T_-.5)/.26)**2)), .2, 1.3)[..., None]*np.array([.80, .74, .66]))
    c = np.asarray(col if col is not None else (1., 1., 1.) if woven else (.62, .50, .42), float)
    weave.cloth(m, G, c*np.array(weave.PLAIN[row]) if woven else c, "cane" if woven else row, 3.2 if woven else 2.5 if row in ("croc", "scale") else 1.25, .012, None, hem="lrtb" if weave.NEAR[0] else "", stock=None if woven else BEAST, under=.5, **tone)

    def lace(e0, e1, out):          # from the hem up over the rail, under it and back
        mid = (e0+e1)/2
        o = np.asarray(out, float)
        craft.rope(m, [e0-o*.012-Z*.004, e0-o*.004+Z*.012, mid*.35+e0*.65+o*.052+Z*.040, mid+o*.105-Z*.012, mid*.35+e1*.65+o*.055-Z*.052, e1-o*.004-Z*.018], .0065, REED, sides=3, tail=False, col=.95)
    for s in (-1, 1):
        for k in range(n):
            lace(E(k/n, s), E((k+1)/n, s), (0, s, 0))
        for k in range(4):
            y0, y1 = (V(s*(l/2-.085), (w-.10)*(t-.5), .462) for t in (k/4, (k+1)/4))
            lace(y0, y1, (s, 0, 0))
    if head:
        weave.bolster(m, V(l/2-.25, 0, .462-.030+.095), w*.66, .112, seed=seed+3, col=(.215, .185, .155) if woven else (.24, .165, .11))
        if row == "sack":
            for sign in (-1,1):
                for j in (-1,0):
                    at = V(l/2-.25, sign*(w*.25+.011*j), .527)
                    seam = [at+V(.119*math.cos(a), .002*math.sin(4*a), .096*math.sin(a)) for a in np.linspace(0,math.tau,10)]
                    craft.rope(m, seam, .006, REED, sides=3, tail=False, col=.61)
    m.solid((0, 0, .24), (l, w, .48))
    return m


def sling_cover(length, seed, l=2.05, w=.85):
    """A quilt tucked inside a slingbed, its turned cuff toward the pillow."""
    if not 0 < length < l-.55:
        raise ValueError(length)
    m = Mesh()
    U,T = np.meshgrid(np.linspace(0,1,33),np.linspace(0,1,19),indexing="ij")
    x = -l/2+.15+length*U+.031*np.sin(8*T+seed)*U
    y = (w-.245)*(T-.5)+.019*np.sin(8*U+seed+T*4)
    u,t = (x+l/2-.085)/(l-.17), .5+y/(w-.12)
    bed = .462-.075*np.sin(math.pi*u)**.7*np.sin(math.pi*t)**.8
    wave = np.sin(15*U+4*T+seed)+.61*np.sin(25*T+6*U)
    folds = np.sin(math.pi*T)*np.sin(math.pi*U)*(.013+.046*np.exp(-6*wave**2))
    z = bed+.029+folds+.006*np.cos(U*18+T*20+seed)
    grid = np.stack((x,y,z),axis=-1)
    colour = np.array([.48,.31,.19] if seed%3 else [.37,.30,.21])
    weave.cloth(m,grid,colour,"cane",1.4,.032,hem="lrtb",under=.65)
    cuff = grid[-6:].copy()
    cuff[...,2] += .026+.014*np.sin(np.linspace(0,math.pi,6))[:,None]
    weave.cloth(m,cuff,colour*(1.25,1.32,1.38),"cane",1.5,.025,hem="lrtb")
    return m


def bunk(l=2.1, w=.95, tiers=1, who=COAST, seed=0, gap=1.25):
    """A ledge of split boards on posts for a held pallet: one, or two over each other with a rung to climb."""
    m = Mesh()
    top = .28+gap*(tiers-1)
    for x in (-l/2, l/2):
        for y in (-w/2, w/2):
            works.pole(m, (x, y, -.02), (x, y, top+(.35 if tiers == 1 else .5)), .05, who.wood, seed=int(x*3+y*5), sides=7)
    for t in range(tiers):
        z = .28+gap*t
        cover.boards(m, (-l/2, -w/2), (1, 0), (0, 1), l, w, z, who.wood, wide=.19, thick=.04, seed=seed+t)
        for y in (-w/2-.03, w/2+.03):
            craft.member(m, (-l/2-.10, y, z-.07), (l/2+.10, y, z-.07), .05, .12, who.wood, "beam1", col=.9, seed=t)
        for x in (-l/2, l/2):
            for y in (-w/2, w/2):
                weave.lash(m, (x, y, z-.07), Z, .062, 4, .012, 2, per=7, sides=3)
        m.solid((0, 0, z-.06), (l, w, .12))
    if tiers > 1:
        for z in (.62, 1.02):
            works.pole(m, (-l/2, -w/2, z), (-l/2+.55, -w/2, z), .026, who.wood, sides=5)
        works.pole(m, (-l/2+.55, -w/2, 0), (-l/2+.55, -w/2, top+.1), .035, who.wood, sides=6)
        for z in (top+.24, top+.42):          # nobody rolls out of the upper one
            for a, b in (((-l/2, w/2, z), (l/2, w/2, z)), ((-l/2, -w/2, z), (-l/2, w/2, z)), ((l/2, -w/2, z), (l/2, w/2, z))):
                works.pole(m, a, b, .024, who.wood, sides=6, seed=int(z*9))
        works.pole(m, (-l/2+.55, -w/2, top+.24), (l/2, -w/2, top+.24), .024, who.wood, sides=6, seed=3)
        for x in (-l/2, l/2):
            for y in (-w/2, w/2):
                weave.lash(m, (x, y, top+.24), Z, .058, 3, .010, 2, per=7, sides=3)
    return m


def hearth(w=1.3, d=1.0, who=RIVER, hood=None, seed=0, spit=True, kind="cook", stone=False):
    """A clay tray on a boarded floor with its fire, stones round the bed, a pot hook over it. hood: the height of a smoke hood of wattle and clay above it, up to the roof."""
    m = Mesh()
    R = chance(("hearth", seed))
    n = 56
    A = np.linspace(0, 2*math.pi, n+1)
    p_ = R.uniform(0, 6)
    sq = lambda a, k: V(math.copysign(abs(math.cos(a))**.52, math.cos(a))*w/2*k, math.copysign(abs(math.sin(a))**.52, math.sin(a))*d/2*k, 0)
    hand = lambda a, z: 1+(.014*math.sin(3*a+p_)+.011*math.sin(7*a+2*p_)+.009*math.sin(13*a+30*z)+.007*math.sin(19*a-41*z+p_))          # pressed up by hand
    prof = ((.97, 0), (1.01, .02), (1.03, .07), (1.03, .14), (1.015, .185), (.975, .212), (.92, .216), (.86, .198), (.81, .15), (.77, .115), (.0, .11))
    G = np.array([[sq(a, k*hand(a, z))+Z*(z+(.008*math.sin(4*a+p_)+.005*math.sin(9*a) if z > .18 else 0)) for a in A] for k, z in prof])
    soot = np.array([.26, .36, .46, .54, .60, .58, .44, .30, .18, .10, .05])[:, None]*(1-.45*np.clip(np.sin(3*A+p_)+.5*np.sin(7*A+2*p_), 0, 1)[None]*np.array([.3, .5, .6, .7, .9, 1, 1, 1, .5, 0, 0])[:, None])
    run_ = np.r_[0, np.cumsum([math.dist(p, q) for p, q in zip([(k*(w+d)/4, z) for k, z in prof], [(k*(w+d)/4, z) for k, z in prof][1:])])]
    if stone:          # one rough stone hollowed out: knocked about its rim, pitted, grey under the soot
        from sheets import field
        nz, fz = field.noise(91+seed, 2, 12, 1.1, shape=(128, 128)), field.noise(92+seed, 2, 34, 1., shape=(128, 128))
        pk = lambda f, a, i: float(f[int(a/(2*math.pi)*127.9) % 128, int(i*9) % 128])
        mid_ = V(0, 0, .10)
        knock = np.array([[(.0085*pk(nz, a, i*.5)+.0045*pk(fz, a, i)) for a in A[:-1]] for i in range(len(prof))])*np.array([.5, 1, 1, 1, 1, .8, .7, .7, .5, .2, 0])[:, None]
        knock = np.c_[knock, knock[:, :1]]
        G = G+knock[..., None]*np.array([[unit((g-mid_)*(1, 1, .6)+V(1e-9, 0, 0)) for g in row_] for row_ in G])
        t_ = np.clip((.50+14*knock)*np.array([.55, .8, .95, 1., 1.15, 1.3, 1.25, .95, .6, .35, .2])[:, None], .08, 1)
        v_ = 1-np.abs((run_/FIELD.metres/.11+.15) % 2-1)
        m.grid(FIELD.mat, G, np.stack(np.broadcast_arrays((.27+.94*A/(2*math.pi))[None], (.020+.086*v_)[:, None]), -1), np.clip(t_[..., None]*np.array([.60, .50, .41]), 0, 1), True)
    else:
        m.grid(CLAY, G, np.stack(np.broadcast_arrays((A*(w+d)/4/4)[None]+.02, run_[:, None]/4+.455), -1), np.clip((soot*(1+.16*np.sin(11*A+2*p_)*np.sin(5*A+p_))[None])[..., None]*np.array([.66, .66, .66]), 0, 1), True)
    k_ = max(9, round((w+d)*4.6))
    for i in range(k_):          # field stones set round the bed, black where the fire licks them
        a = i*2*math.pi/k_+R.uniform(-.12, .12)
        r = (w+d)*.041*R.uniform(.80, 1.25)
        if kind == "coals":          # river cobbles, round and brown
            weave.rock(m, sq(a, .655)+Z*(.13+r*.50), (r*1.20, r*R.uniform(.95, 1.1), r*.98), FIELD, "all", np.array([.27, .205, .155])*R.uniform(.70, 1.2), i+seed*20, cut=0, n=6 if weave.NEAR[0] else 4, rough=.045)
            continue
        weave.rock(m, sq(a, .655)+Z*(.13+r*.46), (r*1.16, r*R.uniform(.85, 1.1), r*.88), FIELD, "all", np.array([.30, .27, .245])*R.uniform(.55, 1.2) if R.random() < .6 else np.array([.34, .255, .19])*R.uniform(.7, 1.15), i+seed*20, cut=2, n=6 if k_ < 13 and weave.NEAR[0] else 4, rough=.07)
    weave.embers(m, w*.68, d*.68, .112, seed, 4 if kind == "cook" else 0, low=who in (SPIKE, NAGA))
    if kind == "coals":          # a few burnt lumps one can count on the live bed
        for i in range(13 if weave.NEAR[0] else 4):
            a, q = i*2.4+R.uniform(-.3, .3), math.sqrt((i+.4)/13)
            L = R.uniform(.022, .046)
            weave.rock(m, V(q*math.cos(a)*w*.21, q*math.sin(a)*d*.21, .135), (L*1.5, L*.85, L*.62), FIELD, "all", np.array([.040, .030, .026])*R.uniform(.7, 1.6), i+seed*50, cut=2, n=3, rough=.10)
    m.solid((0, 0, .10), (w, d, .20))
    m.fires = [dict(kind=kind, at=[0, 0, .15], width=.055 if kind == "coals" else min(w, d)*.55, light=True, fixture="the clay hearth", light_at=[0, 0, 1.15 if kind == "coals" else .95])]
    if spit:
        fire_.spit(m, (0, 0, .12), who.wood, IRON, wide=w*.94, high=1.03, seed=seed)
        craft.rope(m, [(0, 0, 1.15), (0, 0, .98)], .010, IRON, "bar", sides=4, tail=False)
    if hood:
        lo, hi, k = 1.75, hood, .26
        q = [(-w*.62, -d*.65), (w*.62, -d*.65), (w*.62, d*.65), (-w*.62, d*.65)]
        P = np.array([[V(x*f, y*f, z) for x, y in [*q, q[0]]] for f, z in ((1, lo), (1.0, lo+.12), (.55, lo+.75), (k, hi))])
        for side, c in ((1, .8), (-1, .35)):
            Q = P if side > 0 else P*(.97, .97, 1)
            for i in range(3):
                for j in range(4):
                    a, b, e, f = Q[i, j], Q[i, j+1], Q[i+1, j+1], Q[i+1, j]
                    r = [a, b, e, f] if side > 0 else [b, a, f, e]
                    m.quad(CLAY, *r, None, c*(1-.18*i))
        for j in range(4):
            works.pole(m, P[0, j]+Z*.03, P[0, j+1]+Z*.03, .04, who.wood, sides=6)
            craft.rope(m, [P[0, j], V(P[0, j][0], P[0, j][1], hi)], .014, REED, sides=4, tail=False)
    return m


def counter(l=2.4, d=.7, who=COAST, seed=0, front="reed", high=.95):
    """A trader's counter: a slab of split boards on reed, hide or hull-plank panels, a shelf inside for stock. The buyer stands at -y."""
    import house
    m = Mesh()
    cover.boards(m, (-l/2-.06, -d/2-.06), (1, 0), (0, 1), l+.12, d+.12, high, who.wood, wide=.26, thick=.06, seed=seed, col=1.02)
    cover.boards(m, (-l/2, -d/2+.05), (1, 0), (0, 1), l, d-.1, high-.48, who.wood, wide=.2, thick=.035, seed=seed+1, col=.75)
    for x in (-l/2+.04, *([0] if l > 2 else []), l/2-.04):
        for y in (-d/2+.05, d/2-.05):
            works.pole(m, (x, y, 0), (x, y, high-.05), .048, who.wood, seed=int(x*3), sides=7)
    house.facing(m, (-l/2, -d/2), (l/2, -d/2), .03, high-.10, front, who, seed=seed)
    for s in (-1, 1):
        a, b = ((l/2, -d/2), (l/2, d/2)) if s > 0 else ((-l/2, d/2), (-l/2, -d/2))
        house.facing(m, a, b, .03, high-.10, front, who, seed=seed+s)
    m.solid((0, 0, high/2), (l, d, high))
    return m


def table(l=1.6, d=.8, high=.76, who=SOUL, kind="hatch", seed=0):
    """A table: `hatch`, a ship's hatch cover on trestles; `bone`, a slab on crossed bones; `split`, half a log with its bark on."""
    import bone
    m = Mesh()
    if kind == "split":
        craft.turned(m, (-l/2, 0, high-.02), (1, 0, 0), [(0, d*.44), (l, d*.42)], who.wood, "beam0", sides=12, col=.8)
        lo = Mesh()
        cover.boards(lo, (-l/2, -d*.42), (1, 0), (0, 1), l, d*.84, high, who.wood, wide=d*.84, thick=.04, seed=seed, col=1.15)
        for k, v in m.parts.items():
            pass
        m = Mesh()
        A = np.linspace(math.pi, 2*math.pi, 9)
        G = np.array([[V(x, math.cos(a)*d*.44, high-.03+math.sin(a)*.20) for a in A] for x in (-l/2, l/2)])
        m.grid(who.wood.mat, G, np.stack(np.broadcast_arrays(np.array([0, l/2])[:, None], np.asarray(who.wood.v("beam0", np.linspace(.03, .97, 9)))[None]), -1), .72, True, flip=True)
        for s in (0, 1):
            ring = [G[s, i] for i in range(9)]
            uv = [(.25+.12*math.cos(a), float(who.wood.v("end", .5+.45*math.sin(a)))) for a in A]
            m.poly(who.wood.mat, ring[::-1] if s == 1 else ring, uv[::-1] if s == 1 else uv, .9)
        m.add(lo)
        for s in (-1, 1):
            for k in (-1, 1):
                works.pole(m, (s*l*.36, k*d*.40, 0), (s*l*.30, k*d*.18, high-.15), .045, who.wood, seed=s+k, sides=6)
    else:
        cover.boards(m, (-l/2, -d/2), (1, 0), (0, 1), l, d, high, who.wood, wide=.22, thick=.05, seed=seed, col=1.05)
        if kind == "hatch":
            for x in (-l*.38, l*.38):
                craft.member(m, (x, -d/2-.03, high+.012), (x, d/2+.03, high+.012), .06, .012, IRON, "strap", arris=0)
                craft.member(m, (x, -d*.46, high-.09), (x, d*.46, high-.09), .08, .09, who.wood, "beam1")
                craft.member(m, (x, -d*.33, .32), (x, d*.33, .32), .05, .07, who.wood, "beam1")          # what the long rail is let into
                for s in (-1, 1):
                    craft.member(m, (x, s*d*.52, 0), (x, s*d*.10, high-.12), .06, .07, who.wood, "beam0", seed=s)
                craft.member(m, (x, -d*.36, .32), (x, d*.36, .32), .05, .06, who.wood, "beam0", seed=3)          # what the long bar is let into
            craft.member(m, (-l*.38, 0, .32), (l*.38, 0, .32), .05, .09, who.wood, "beam1")
        else:
            b = "black" if who.trim == "spike" else "bone"
            for x in (-l*.36, l*.36):
                for s in (-1, 1):
                    beasts.bone(m, [V(x+s*.02, s*d*.46, 0), V(x+s*.03, 0, high*.52), V(x+s*.02, -s*d*.42, high-.05)], [.052, .040, .052], BEAST, b, 13, knob=(1.3, 1.3), seed=s+3, step=.09)
                bone.wound(m, (x, 0, high*.52), Z, .074, 6, .0105, .62, seed=round(x*10), sides=5, step=14, loose=.10)
    m.solid((0, 0, high-.10), (l, d, .20))
    for x in (-l*.36, l*.36):
        m.solid((x, 0, (high-.2)/2), (.14, d*.8, high-.2))
    return m


def seat(l=.55, d=.40, high=.44, who=NAGA, kind="vertebra", seed=0):
    """Something to sit on: `vertebra`, one great joint of backbone; `log`, a cut round; `plank`, a board on two posts let into the floor (l long)."""
    m = Mesh()
    if kind == "vertebra":
        nk = 28
        A = np.linspace(0, 2*math.pi, nk+1)
        S = np.array([0, .05, .16, .32, .48, .62, .76, .88, .955, 1.0, .985])
        rad = np.array([.60, .62, .50, .34, .29, .33, .46, .60, .66, .60, .46])*d*1.12
        wing = np.array([.55, .55, .50, .34, .12, .14, .22, .22, .20, .15, 0.])          # how far its processes stand out: four feet, five lobes over them
        t0 = seed*.7+.4
        lobe = lambda a, k: max(0., math.cos(k*a/2+t0))**2*2-.55
        at = lambda a, s, r, q: V(math.cos(a), math.sin(a)*.92, 0)*r*(1+q*lobe(a+.06*math.sin(9*s), 4 if s < .5 else 5)+.02*math.sin(7*a+9*s))+Z*(high*s-.012*math.sin(3*a+t0)*(s > .8))
        G = np.array([[at(a, *q) for a in A] for q in zip(S, rad, wing)])
        for j in range(nk+1):          # it stands on its feet
            G[0, j, 2] = max(0., .030*high/.44*(1-2.2*max(0., math.cos(2*A[j]+t0))**2))
        dark = np.array([.55, .80, .82, .66, .56, .60, .72, .92, 1., 1., .94])
        b_ = "black" if who.trim == "spike" and who.id != "naga" else "bone"
        tone = dark[:, None]*np.array([[.80+.20*min(1, max(0, lobe(a, 5 if s > .5 else 4)+.4)) for a in A] for s in S])
        hue = np.array([.94, .86, .72]) if b_ == "bone" else np.ones(3)
        weave.tube(m, G, BEAST, b_, lambda p: p-V(0, 0, high*.45), tone[..., None]*hue)
        rim, mid = lambda a: at(a, S[-1], rad[-1], wing[-1]), V(0, 0, high*.945)          # its worn face, dished by sitting, a ring round the marrow
        weave.disc(m, lambda a, q: mid+(rim(a)-mid)*q*1.06+Z*(-.002*q+(mid-rim(a))[2]*(q**4-q)*-1+.006*math.exp(-((q-.42)/.10)**2)), BEAST, b_, lambda a, q: hue*(.70+.24*q-.22*math.exp(-((q-.30)/.10)**2)), 9)
    elif kind == "log":
        from stock import BARK
        import handworn
        handworn.hewn(m, (0, 0, 0), (0, 0, high), d*.52, BARK,
                      rows=("bark",), sides=15, seed=seed, steps=4, rough=.065, taper=.86, endgrain=who.wood)
    else:
        craft.member(m, (-l/2, 0, high-.03), (l/2, 0, high-.03), d*.8, .06, who.wood, "board1", arris=.012, col=1.05)
        for s in (-1, 1):
            for k in (-1, 1):
                works.pole(m, (s*l*.40, k*d*.34, 0), (s*l*.38, k*d*.22, high-.05), .038, who.wood, seed=s+k, sides=6)
    m.solid((0, 0, high/2), (max(l, d) if kind == "plank" else d*1.2, d, high))
    return m


def spearrail(w=1.8, who=SPIKE, n=6, seed=0):
    """A rail of pegs on a wall and a notched sill under it, for spears and long tools to lean in; the spears are held things. Its back is at y = 0."""
    m = Mesh()
    b = "black" if who.trim == "spike" else "bone"
    craft.member(m, (-w/2, -.05, 1.45), (w/2, -.05, 1.45), .06, .11, who.wood, "beam0", up=(0, 0, 1))
    craft.member(m, (-w/2, -.14, .06), (w/2, -.14, .06), .20, .12, who.wood, "beam1")
    for i in range(n+1):
        x = -w/2+.08+(w-.16)*i/n
        beasts.bone(m, [V(x, -.05, 1.44), V(x, -.15, 1.46), V(x, -.23, 1.53)], [.022, .018, .008], BEAST, b, 5, step=.1, seed=i)
        craft.member(m, (x, -.24, .13), (x, -.05, .13), .035, .05, who.wood, "beam0", arris=0)
    for s in (-1, 1):
        craft.rope(m, [(s*w*.42, -.03, 1.49), (s*w*.42, -.03, 1.62)], .014, REED, sides=4, tail=False)
    m.solid((0, -.12, .06), (w, .2, .12))
    return m


def pegs(w=1.8, who=RIVER, n=7, seed=0, bridles=True):
    """A row of pegs with worn gar bridles on them, one for each fish that has hunted here: withy hoops, cord and a copper bit. Fixed: nobody takes a dead gar's bridle."""
    m = Mesh()
    R = chance(("pegs", seed))
    craft.member(m, (-w/2, -.04, 1.75), (w/2, -.04, 1.75), .05, .12, who.wood, "board2", up=(0, 0, 1))
    for i in range(n):
        x = -w/2+.12+(w-.24)*i/(n-1)
        works.pole(m, (x, -.04, 1.74), (x, -.17, 1.78), .016, who.wood, sides=5)
        if bridles and R.random() < .85:
            r = R.uniform(.10, .16)
            c = V(x, -.12, 1.74-r)
            craft.rope(m, [c+V(r*math.sin(a)*.8, .02*math.sin(3*a), r*math.cos(a)) for a in np.linspace(0, 2*math.pi, 11)], .013, REED, "bark", sides=5, tail=False, col=.8)
            craft.rope(m, [c+V(-r*.7, 0, -r*.5), c+V(-r*.4, -.02, -r-.15), c+V(.02, 0, -r-.32-R.uniform(0, .2))], .008, REED, sides=3)
            craft.turned(m, c+V(-r*.55, 0, -r*.75), (1, 0, 0), [(0, .018), (r*1.1, .018)], craft.Stock("SrMetal", COPPER_ROWS(), .5, "iron"), "bar", sides=5)
    return m


def COPPER_ROWS():
    from stock import metal
    return metal.rows(1)


def netwall(w=2.0, high=1.5, seed=0):
    """A net hung to dry on a wall from pegs, with its floats: its top at 1.95."""
    import water
    m = Mesh()
    top = 1.95
    m.add(water.net([(-w/2, -.06, top), (w/2, -.06, top), (w/2*.9, -.10, top-high), (-w/2*.9, -.10, top-high)], sag=.10, cell=.20, r=.006, seed=seed))
    for x in (-w/2, 0, w/2):
        works.pole(m, (x, 0, top), (x, -.13, top+.04), .018, WOOD, sides=5)
    return m


def bench_(l=1.9, d=.65, high=.86, who=RIVER, kind="fish", seed=0):
    """A work bench: `fish`, a sloping cutting board with a gutter and a slotted end; `shell`, with a stump to split shell on; `rubber`, with a stone slab to roll sap on."""
    m = Mesh()
    cover.boards(m, (-l/2, -d/2), (1, 0), (0, 1), l, d, high, who.wood, wide=.3, thick=.07, seed=seed, col=1.)
    for x in (-l/2+.12, l/2-.12):
        for y in (-d/2+.09, d/2-.09):
            works.pole(m, (x, y, 0), (x, y, high-.06), .055, who.wood, seed=int(x*5+y), sides=7)
        works.pole(m, (x, -d/2, .25), (x, d/2, .25), .032, who.wood, sides=5)
    if kind == "fish":
        craft.member(m, (-l*.46, 0, high+.05), (l*.05, 0, high+.05), d*.72, .06, who.wood, "board0", up=(0, .12, 1), arris=.012, col=1.2)
        craft.member(m, (l*.46, -d*.42, high+.05), (l*.46, d*.42, high+.05), .05, .10, who.wood, "beam1")
    elif kind == "shell":
        craft.turned(m, (l*.26, 0, high), Z, [(0, .15), (.18, .14), (.20, .12)], who.wood, "beam0", sides=10, col=1.05)
    else:
        m.box("SrWhite", (-l*.2, 0, high), (l*.46, d*.7, .06), col=.55)
    m.solid((0, 0, high-.1), (l, d, .2))
    m.solid((0, 0, high/2-.1), (l-.1, d-.1, high-.2))
    return m


def matfloor(w=2.0, l=1.4, seed=0, who=RIVER, row="mat", fine=1., col=None, fringe=.10):
    """A mat laid on a floor, its corners lifted a little, bound round its edge and knotted at both ends: row `mat` is plaited in two colours, `cane` a plain coarse weave. fine: how many times smaller the plait is laid."""
    m = Mesh()
    R = chance(("mat", seed))
    p = R.uniform(0, 6)
    nx, ny = max(7, round(w/.16)), max(7, round(l/.16))
    c = np.asarray(col if col is not None else np.asarray(who.tint)*.95, float)
    lift = lambda u, v: .013+.004*math.sin(7*u*w+p)*math.sin(6*v*l+2*p)+.016*max(0, abs(u)*2-.82)*max(0, abs(v)*2-.78)*25*(math.sin(3*u+5*v+p) > 0)
    G = np.array([[V(u*w+.006*math.sin(8*v*l+p), v*l+.006*math.sin(7*u*w+p), lift(u, v)) for v in np.linspace(-.5, .5, ny)] for u in np.linspace(-.5, .5, nx)])
    weave.cloth(m, G, c, row, fine, .012, None, hem=False, under=None, deep=.5)
    ring = [*G[:, 0], *G[-1, 1:], *G[-2::-1, -1], *G[0, -2::-1]]
    craft.rope(m, [q+Z*.002 for q in ring], .013, REED, "rope", sides=5, tail=False, col=c*.8)
    if fringe:
        for s, E in ((-1, G[0]), (1, G[-1])):          # its warp ends, knotted by the hand
            k = round(l/.042)
            for i in range(k):
                t = (i+.5)/k*(ny-1)
                j = min(ny-2, int(t))
                a = E[j]+(E[j+1]-E[j])*(t-j)
                L, b = fringe*R.uniform(.7, 1.1), R.uniform(-.35, .35)
                craft.rope(m, [a, V(a[0]+s*L*.45, a[1]+b*L*.3, .012), V(a[0]+s*L*math.cos(b), a[1]+L*math.sin(b), .006)], .0055, REED, sides=3, tail=False, col=c*R.uniform(.75, 1.))
    return m


def bowl(r=.24, h=.15, fill=(.60, .36, .17), seed=0, row="sack"):
    """A great bowl of turned wood or clay on the floor, thick in its wall, with sap or paste in it and the stick that stirs it. fill: its colour, None for an empty one."""
    from stock import GOODS
    m = Mesh()
    n = 36 if weave.NEAR[0] else 20
    wood_ = np.array([.60, .36, .22])
    wob = lambda a, z: 1+.014*math.sin(2*a+seed)+.008*math.sin(5*a+2*seed+z*30)
    A = np.linspace(0, 2*math.pi, n+1)
    prof = [(0, .50, .45), (.02, .56, .6), (.16, .70, .8), (.36, .84, .92), (.58, .945, 1.), (.80, 1.005, 1.), (.93, 1.02, 1.05), (1.0, 1.0, 1.15), (1.02, .965, 1.1), (1.0, .925, .9), (.92, .90, .62), (.72, .87, .42)]
    if fill is None:
        prof += [(.50, .78, .38), (.30, .62, .36), (.18, .40, .36), (.14, .01, .36)]
    G = np.array([[V(math.cos(a), math.sin(a), 0)*r*q*wob(a, z)+Z*h*z for a in A] for z, q, _ in prof])
    c = np.array([[t*(.90+.10*math.sin(9*a+z*50+seed))*(1-.25*max(0, math.sin(3*a+seed))**4) for a in A] for z, q, t in prof])
    run_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G[:, 0], axis=0), axis=1))]
    m.grid(GOODS.mat, G, np.stack(np.broadcast_arrays((A*r/GOODS.metres)[None], np.asarray(GOODS.v(row, .08+.84*np.clip(run_/run_[-1], 0, 1)))[:, None]), -1), np.clip(c[..., None]*wood_, 0, 1), True)
    if fill is None:          # empty: what lies in it is an item
        m.solid((0, 0, h*.3), (r*1.6, r*1.6, h*.6))
        return m
    f = np.asarray(fill, float)
    b0 = math.atan2(.1, .25)
    swirl = lambda a, q: math.sin(26*q-2*a+1.2*math.sin(3*a+4*q))*min(1., 4*q)          # stirred, and slow to settle: folds that turn about the stick
    skin_ = lambda a, q: math.exp(-((q-.93)/.06)**2)
    wake = lambda a, q: math.exp(-(((q-.34)/.10)**2+(math.atan2(math.sin(a-b0), math.cos(a-b0))*q/.20)**2))
    weave.disc(m, lambda a, q: V(r*.885*q*math.cos(a), r*.885*q*math.sin(a), h*.78+.0035*swirl(a, q)*(1-q)**.4+.010*q**8+.012*wake(a, q)-.004*math.exp(-(q/.2)**2)), GOODS, "sack",
               lambda a, q: np.clip(f*(.60+.07*swirl(a, q)-.24*skin_(a, q)+.12*math.sin(5*a+9*q)), 0, 1), 27 if weave.NEAR[0] else 11)
    works.pole(m, (r*.25, r*.1, h*.62), (r*1.35, r*.55, h*1.9), .012, WOOD, sides=8, col=np.array([.62, .48, .34]))
    m.solid((0, 0, h/2), (r*2, r*2, h))
    return m


def hiderug(l=1.5, w=1.05, row="fur", col=(1., 1., 1.), spots=None, seed=0):
    """A spotted fur for the floor in its beast's own outline, legs and neck and tail, dark along its back, its edge dried up off the boards and shaggy. row: of pelt.PELT."""
    import pelt
    m = Mesh()
    R = chance(("hiderug", seed))
    p = R.uniform(0, 6)
    n = 96 if weave.NEAR[0] else 56
    A = np.linspace(0, 2*math.pi, n+1)

    def rim(a):
        x, y = math.cos(a), math.sin(a)
        q = .62+.10*math.cos(2*a)+.38*sum(math.exp(-((math.atan2(math.sin(a-b), math.cos(a-b)))/.17)**2) for b in (.62, -.62, 2.50, -2.50))+.26*math.exp(-(math.atan2(math.sin(a), math.cos(a))/.20)**2)+.20*math.exp(-(math.atan2(math.sin(a-math.pi), math.cos(a-math.pi))/.10)**2)
        q *= 1+.035*math.sin(11*a+p)+.02*math.sin(23*a+2*p)
        return V(x*q*l*.56, y*q*w*.72, 0)
    E = [rim(a) for a in A]
    Q = (0., .2, .4, .58, .72, .83, .92, .97, 1.)
    at = lambda i, q: E[i]*q+Z*(.012+.009*math.sin(5*A[i]+6*q+p)*q+.006*math.sin(13*A[i]-9*q)*q+.034*max(0, q-.78)*4.5*(.5+.5*math.sin(4*A[i]+p))**2)
    G = np.array([[at(i, q) for i in range(n+1)] for q in Q])
    uv = np.stack([.3+G[..., 0]/pelt.METRES, np.asarray(pelt.PELT.v(row, np.clip(.98-.98*np.abs(G[..., 1])/(w*.70), .02, .98)))], -1)          # its back lies along x: the row's dark edge there, its pale one at the flanks
    T = np.array([[np.asarray(col, float)*(1-.28*(Q[j] > .97)) for i in range(n+1)] for j in range(len(Q))])
    m.grid(pelt.PELT.mat, G, uv, np.clip(T, 0, 1), True, flip=bool(np.cross(G[1, 1]-G[1, 0], G[2, 0]-G[1, 0])[2] < 0))
    for a, b, c0, c1 in ((0., -.011, .95, .40),):          # a winter coat is as thick as a finger: the cut edge of the skin under the hair
        E2 = np.array([G[-1]+Z*a, G[-1]*(1.012, 1.012, 1)+Z*(a+b)*.5, G[-1]*(.995, .995, 1)+Z*b])
        uv2 = np.stack([uv[-1], uv[-1]+(.004, 0), uv[-1]+(.008, 0)])
        c2 = np.array([c0, (c0+c1)/2, c1])[:, None, None]*np.asarray(col, float)*np.array([.95, .80, .62])*np.ones((3, n+1, 1))
        o = np.cross(E2[0, 1]-E2[0, 0], E2[1, 0]-E2[0, 0])
        m.grid(pelt.PELT.mat, E2, uv2, np.clip(c2, 0, 1), True, flip=bool(o @ (E2[0, 0]*(1, 1, 0)) < 0))
    m.grid(pelt.PELT.mat, G-Z*.011, uv, np.clip(T*.4, 0, 1), True, flip=bool(np.cross(G[1, 1]-G[1, 0], G[2, 0]-G[1, 0])[2] > 0))
    for k in range(1000 if weave.NEAR[0] else 0):          # hair that stands over its edge
        i = R.randrange(n)
        t = R.random()
        q = R.uniform(.84, 1.0)
        o = at(i, q)*(1-t)+at(i+1, q)*t
        out_ = unit(o*(1, 1, 0))
        e = unit(out_+V(R.uniform(-.7, .7), R.uniform(-.7, .7), R.uniform(.05, .5)))*R.uniform(.016, .046)
        s = unit(np.cross(Z, e))*R.uniform(.0022, .0045)
        v = float(pelt.PELT.v(row, .98-.98*min(1, abs(o[1])/(w*.70))))
        u = .3+o[0]/pelt.METRES
        m.tris(pelt.PELT.mat, [o-s, o+s, o+e], [(u, v), (u+.004, v), (u+.01, v)], np.clip(np.asarray(col, float)*R.uniform(.7, 1.1), 0, 1), np.array([Z, Z, Z]))
    return m


def lamp(who=RIVER, hang="post", seed=0, high=2.5, drop=.5):
    """A people's lamp on a post, a bracket or a rope, with its flame: (Mesh with `fires`)."""
    from stock import GLASS
    kw = dict(high=high) if hang == "post" else dict(drop=drop) if hang == "rope" else {}
    m, f = wares.lantern(who.lamp, hang, IRON, GLASS, REED, who.wood, **kw)
    if GLASS.mat in m.parts:          # oiled hide or paper with a flame behind it: amber, not white
        m.parts[GLASS.mat] = [(P, U, C*np.array([1., .62, .27]), N) for P, U, C, N in m.parts[GLASS.mat]]
    out = Mesh().add(m)
    out.boxes, out.hulls = m.boxes, m.hulls
    out.fires = [dict(kind=q.get("kind", "lantern"), at=list(map(float, q["at"])), light=True, fixture="built in") for q in f] if isinstance(f, list) else []
    return out
