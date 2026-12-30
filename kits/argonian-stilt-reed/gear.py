"""Furniture that sets these peoples apart and that nobody holds. Each stands on z = 0, its back to +y and its user at -y, about its own middle.

What was tried first, by its word in kits/core/furnish/table.json: `bench`, `stool` and `work table` (King of the Murkmire's, turned and inlaid: right for a house, too fine for a
weir or a camp), `cot` (a Legion one), `weapon rack` (sawn, iron-shod), `counter` (panelled). A thing that already looks right is taken from the table.
"""
from stock import *  # noqa: F403
from stock import BEAST, CLAY, COAST, DYES, IRON, NAGA, REED, RIVER, SKIN, SOUL, SPIKE, WOOD, DARK, Mesh, V, Z, beasts, chance, cover, craft, math, np, unit, wares, works

LIE = dict(hammock=.52, slingbed=.50, bunk=.52)          # the height of the surface a sleeper lies on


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


def slingbed(l=2.05, w=.9, who=SPIKE, row=None, seed=0):
    """A hide laced over a low frame of bone: a bed for people who keep no metal. Head at +x."""
    m = Mesh()
    row = row or "scraped"
    bone_ = "black" if who.trim == "spike" else "bone"
    for s in (-1, 1):
        beasts.bone(m, [V(-l/2-.08, s*w/2, .46), V(0, s*(w/2+.02), .44), V(l/2+.08, s*w/2, .47)], [.05, .042, .05], BEAST, bone_, 6, knob=(1.5, 1.5), seed=s+1)
        beasts.bone(m, [V(s*l/2, -w/2-.05, .44), V(s*l/2, w/2+.05, .44)], [.042, .042], BEAST, bone_, 6, knob=(1.4, 1.4), seed=s+4)
        for q in (-1, 1):
            beasts.bone(m, [V(s*(l/2-.03), q*w/2, 0), V(s*l/2, q*w/2, .60)], [.055, .045], BEAST, bone_, 6, knob=(1.3, 1.4), seed=s+q+7)
            craft.bind(m, (s*l/2, q*w/2, .44), Z, .062, 3, REED, .014)
    S = lambda u, t: V(-l/2+.05+(l-.1)*u, -w/2+.04+(w-.08)*t, .47-.05*math.sin(math.pi*u)*math.sin(math.pi*t))
    beasts.hide(m, S, BEAST, row, out=(0, 0, 1), seed=seed, bands=2, wide=.35, back=.6, col=(.62, .50, .42))
    for s in (-1, 1):          # laced to its frame
        T = np.linspace(-l/2+.12, l/2-.12, 23)
        craft.rope(m, [V(x, s*(w/2+(.045 if k % 2 else -.055)), .485 if k % 2 else .478) for k, x in enumerate(T)], .010, REED, sides=4, tail=False, col=.8)
    beasts.bone(m, [V(l/2-.24, -w*.30, .53), V(l/2-.24, w*.30, .53)], [.09, .09], BEAST, "scraped", 8, flat=1.3, seed=3)
    m.solid((0, 0, .24), (l, w, .48))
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
                craft.bind(m, (x, y, z-.07), Z, .068, 3, REED, .013)
        m.solid((0, 0, z-.06), (l, w, .12))
    if tiers > 1:
        for z in (.62, 1.02):
            works.pole(m, (-l/2, -w/2, z), (-l/2+.55, -w/2, z), .026, who.wood, sides=5)
        works.pole(m, (-l/2+.55, -w/2, 0), (-l/2+.55, -w/2, top+.1), .035, who.wood, sides=6)
    return m


def hearth(w=1.3, d=1.0, who=RIVER, hood=None, seed=0, spit=True, kind="cook"):
    """A clay tray on a boarded floor with its fire, stones round the bed, a pot hook over it. hood: the height of a smoke hood of wattle and clay above it, up to the roof."""
    m = Mesh()
    R = chance(("hearth", seed))
    n = 12
    A = np.linspace(0, 2*math.pi, n+1)
    sq = lambda a, k: V(math.copysign(abs(math.cos(a))**.6, math.cos(a))*w/2*k, math.copysign(abs(math.sin(a))**.6, math.sin(a))*d/2*k, 0)
    G = np.array([[sq(a, k)+Z*z for a in A] for k, z in ((1.0, 0), (1.03, .10), (.97, .20), (.80, .21), (.72, .12), (.0, .11))])
    c = np.array([.62, .74, .80, .36, .14, .05])[:, None, None]*np.ones((6, n+1, 3))
    m.grid(CLAY, G, np.stack([G[..., 0]/4+G[..., 2]/4+seed*.3, G[..., 1]/4+G[..., 2]/4], -1), c, True)
    for i in range(9):
        a = i*2*math.pi/9+R.uniform(-.1, .1)
        p = sq(a, .62)+Z*.15
        craft.turned(m, p-Z*.07, Z, [(0, .06), (.05, .095), (.12, .07), (.15, .02)], craft.Stock(CLAY, dict(all=(0, .06)), 4., "stone"), "all", sides=6, col=R.uniform(.14, .34))
    for i in range(16):          # what burns: black lumps with fire in their cracks
        a, q = R.uniform(0, 6.3), R.uniform(.05, .50)
        p = sq(a, q)+Z*.12
        r = R.uniform(.030, .055)
        craft.turned(m, p-Z*.02, Z, [(0, r), (r*.8, r*.95), (r*1.5, r*.25)], DARK, 'beam0', sides=5, col=.10)
        craft.turned(m, p-Z*.02, Z, [(0, r*1.25), (r*.35, r*1.1)], craft.Stock('SrGlass', dict(all=(.20, .235)), 1., 'glass'), 'all', sides=5, col=np.array([1., .34, .08]), cap=False)
    m.solid((0, 0, .10), (w, d, .20))
    m.fires = [dict(kind=kind, at=[0, 0, .15], width=min(w, d)*.55, light=True, fixture="the clay hearth", light_at=[0, 0, 1.15 if kind == "coals" else .95])]
    if spit:
        for s in (-1, 1):
            works.pole(m, (s*w*.44, 0, .1), (s*w*.44, 0, 1.15), .032, who.wood, sides=6, col=.7)
            for k in (-1, 1):
                works.pole(m, (s*w*.44, 0, 1.08), (s*w*.44, k*.07, 1.22), .018, who.wood, sides=5, col=.7)
        craft.member(m, (-w*.52, 0, 1.15), (w*.52, 0, 1.15), .024, .024, IRON, "bar", arris=.004)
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
                for s in (-1, 1):
                    craft.member(m, (x, s*d*.52, 0), (x, s*d*.10, high-.12), .06, .07, who.wood, "beam0", seed=s)
            craft.member(m, (-l*.38, 0, .32), (l*.38, 0, .32), .05, .09, who.wood, "beam1")
        else:
            b = "black" if who.trim == "spike" else "bone"
            for x in (-l*.36, l*.36):
                for s in (-1, 1):
                    beasts.bone(m, [V(x, s*d*.46, 0), V(x+.02, 0, high*.52), V(x, -s*d*.42, high-.05)], [.055, .042, .055], BEAST, b, 6, knob=(1.4, 1.4), seed=s+3)
                craft.bind(m, (x, 0, high*.52), Z, .085, 4, REED, .016)
    m.solid((0, 0, high-.10), (l, d, .20))
    for x in (-l*.36, l*.36):
        m.solid((x, 0, (high-.2)/2), (.14, d*.8, high-.2))
    return m


def seat(l=.55, d=.40, high=.44, who=NAGA, kind="vertebra", seed=0):
    """Something to sit on: `vertebra`, one great joint of backbone; `log`, a cut round; `plank`, a board on two posts let into the floor (l long)."""
    m = Mesh()
    if kind == "vertebra":
        beasts.bone(m, [V(0, 0, 0), V(0, 0, high*.5), V(0, 0, high-.03)], [d*.62, d*.40, d*.66], BEAST, "black" if who.trim == "spike" and who.id != "naga" else "bone", 16, knob=(1.08, 1.05), seed=seed, step=.1)
        for k in range(3):
            a = 1.2+k*1.3
            beasts.bone(m, [V(0, 0, high*.55), V(math.cos(a)*d*.8, math.sin(a)*d*.8, high*.62), V(math.cos(a)*d*1.15, math.sin(a)*d*1.15, high*.40)], [.08, .055, .03], BEAST, "bone" if who.id == "naga" else "black", 8, step=.05, seed=k)
    elif kind == "log":
        craft.turned(m, (0, 0, 0), Z, [(0, d*.52), (.05, d*.50), (high-.03, d*.47), (high, d*.44)], who.wood, "beam0", sides=11, col=.95)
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


def matfloor(w=2.0, l=1.4, seed=0, who=RIVER):
    """A reed mat laid on a floor."""
    m = Mesh()
    cover.mat_over(m, [(-w/2, -l/2, .02), (w/2, -l/2, .02), (w/2, l/2, .02), (-w/2, l/2, .02)], REED, fringe=.10, col=np.asarray(who.tint)*.9, seed=seed, out=(0, 0, 1))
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
