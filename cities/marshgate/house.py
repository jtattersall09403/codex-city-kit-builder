"""The gap in the hedge: its frame, the humped bridge, the wardens' house over it, the stair up, the bar, the fire basket, the knotted rope and the signpost.

One frame for all of it: x along the hedge from the gap's middle (+ to the inlet, the east), y across (+ to the mine), z over the water.
"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"coldbrine"))
import land  # noqa: E402
from stock import BARK, FE, FIBRE, IRON, O, OLD, ROPE, RUST, beam, board, craft, curve, mesh, rand, tube, unit  # noqa: E402
from lite import cover  # noqa: E402

G = land.GAP
FLOOR = 8.0
X0, X1, Y0, Y1 = -4.5, 4.5, 1.15, 6.15           # the house's floor
EAVE = 10.35


def ground(x, y):
    return land.ground(*land.hedge(G-x, y)[:2])


def deck(y):
    """The bridge's top along the road."""
    a = abs(y)
    return 2.27-.06*min(a, 1.7)**2-(.16*(a-1.7) if a > 1.7 else 0)


END = 6.4


def bridge():
    """Planks across two bowed logs. The wader's way under it stays two metres clear."""
    M = mesh.Mesh()
    R = rand("bridge")
    ys = np.arange(-END, END+.01, .8)
    for x in (-1.62, -.55, .55, 1.62):                       # the bearers follow the hump; over the water they are thin, on the bank thick
        P = [np.array([x+.03*math.sin(y*2+x), y, deck(y)-.05-.085]) for y in ys]
        craft.bent(M, P, .17, .17, O, "beam0", up=(1, 0, 0), col=R.uniform(.45, .6), seed=int(x*10)+30)
    y = -END
    while y < END-.05:
        w = R.uniform(.19, .29)
        z0, z1 = deck(y), deck(y+w)
        z = (z0+z1)/2+R.uniform(-.008, .008)
        up = unit((0, z0-z1, w))
        e0, e1 = R.uniform(-.06, .07), R.uniform(-.06, .07)
        if abs(y) > 5.8:                                     # the last ones have sunk in the road
            z -= .03
        board(M, (-1.96+e0*.4, y+w/2, z-.026), (1.96+e1*.4, y+w/2+R.uniform(-.01, .01), z-.026+R.uniform(-.006, .006)), w-.014, .052, R, up=up, col=R.uniform(.62, .98), arris=.006)
        for x in (-1.62, 1.62):
            if R.random() < .55:
                craft.pin(M, (x, y+w/2, z-.05), (x, y+w/2, z+.001), .011, RUST, "worn", sides=5, heads=(False, True))
        y += w
    for s in (-1, 1):                                       # a trestle on each bank, its feet in the ditch's side
        y = s*2.15
        for x in (-1.7, 0., 1.7):
            beam(M, (x, y+s*.12, -.9), (x+R.uniform(-.04, .04), y, deck(y)-.26), .20, .20, R, col=.42)
        beam(M, (-1.95, y, deck(y)-.30), (1.95, y, deck(y)-.30), .20, .18, R, col=.5)
        for x in (-1.95, 1.95):                             # kerbs, and the rail that a hand has polished
            sx = math.copysign(1, x)
            for q, yy in enumerate((s*.0, s*1.75, s*3.45)):
                if q == 0 and s < 0:
                    continue
                zb = deck(yy)
                beam(M, (x+sx*.02, yy, zb-.35), (x+sx*.06, yy+R.uniform(-.03, .03), zb+1.02+R.uniform(-.04, .04)), .11, .11, R)
    for x in (-1.98, 1.98):
        for a, b in ((-3.6, -1.7), (-1.8, .06), (-.06, 1.8), (1.7, 3.6)):
            q = lambda y, h: (x+math.copysign(.045, x), y, deck(y)+h)
            tube(M, OLD, [q(a, .98), q((a+b)/2, .96), q(b, .98)], .045, 6, .95, metres=2.)
            tube(M, OLD, [q(a, .52), q((a+b)/2, .50), q(b, .53)], .036, 5, .8, metres=2.)
        for y in (-3.45, -1.75, 0, 1.75, 3.45):
            craft.turns(M, (x+math.copysign(.045, x), y, deck(y)+.95), (0, 0, 1), .15, .17, 4, .014, ROPE)
    n = 8
    e = np.linspace(-END, END, n+1)
    for a, b in zip(e, e[1:]):                              # what a foot and a wheel meet
        M.hull([(x, y, deck(y)+d) for x in (-2, 2) for y in (a, b) for d in (-.02, -.20)])
    for s in (-1, 1):
        M.solid((s*2.03, 0, 2.45), (.12, 7.1, 1.4))
        M.solid((0, s*2.2, .4), (4., .3, 2.6))
    return M


def packed(M, spots, seed, r=.22, n=6):
    """Stones rammed in round the foot of each post. spots: (x, y)."""
    import salt
    from stock import WALL
    g = np.random.default_rng(seed)
    out = []
    for x, y in spots:
        for a in np.arange(n)*math.tau/n+g.uniform(0, 1):
            q = r*g.uniform(.85, 1.35)
            p = x+q*math.cos(a), y+q*math.sin(a)
            out.append((*p, ground(*p)-.015, g.uniform(.13, .26)))
    salt.cubes(M, out, g, WALL, (.84, .82, .78))


def pole(M, a, b, r, R, col=None, sides=6, bow=.02, taper=.86, row=None):
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = np.linalg.norm(b-a)
    f, x, y = craft.frame(a, b)
    k = 2 if L < 1.2 else 3 if L < 3 else 5
    t = np.linspace(0, 1, k)
    w = x*R.uniform(-1, 1)+y*R.uniform(-1, 1)
    P = [a+(b-a)*s+w*bow*L*math.sin(math.pi*s) for s in t]
    tube(M, OLD, P, r*(1-(1-taper)*t), sides, R.uniform(.6, .9) if col is None else col, metres=2., u=R.random())
    R.randrange(2)                                          # keeps every later draw of R where it stood
    for p, n, q in ((P[-1], unit(P[-1]-P[-2]), r*taper), (P[0], unit(P[0]-P[1]), r)):
        A = np.linspace(0, math.tau, sides+1)[:-1]
        _, u, v = craft.frame(p, p+n)
        ring = [p+(u*math.cos(t)+v*math.sin(t))*q for t in A]
        if np.cross(ring[1]-ring[0], ring[2]-ring[1]) @ n < 0:
            ring = ring[::-1]
        e = R.randrange(8)/8
        M.poly(OLD, ring, [(e+.0625+.05*math.cos(t), .0625+.05*math.sin(t)) for t in A], .75)
    return np.array(P)


def frame():
    """The gap's own timbers: four great posts a side, a sill under the leaves and beams over the road. Square, and black with wet at the foot."""
    M = mesh.Mesh()
    R = rand("frame")
    top = 7.42
    for x in (-2.18, 2.18):
        for y in (-6.0, -3.0, 1.35, 5.95):
            zb = min(ground(x, y), ground(x, y+.2))-.5
            h = GAP = .30
            z1 = top if y < 1 else FLOOR-.40
            craft.member(M, (x+math.copysign(.10, x), y+R.uniform(-.05, .05), zb), (x, y, z1), h, h, O, f"beam{R.randrange(2)}", col=.55, seed=R.randrange(99), arris=.012)
            M.solid((x+math.copysign(.05, x), y, (zb+z1)/2), (h, h, z1-zb))
            craft.turns(M, (x+math.copysign(.02, x), y, 5.9), (0, 0, 1), .34, .34, 5, .022, ROPE, col=.7)
        craft.member(M, (x, -6.9, top+.14), (x, 6.9, top+.14), .28, .28, O, "beam0", col=.55, seed=5)
        for y in (-6., -3.):
            craft.member(M, (x, y, 5.6), (x*.45, y, top+.36), .15, .15, O, "beam1", col=.6)
    packed(M, [(x+math.copysign(.14, x), y) for x in (-2.18, 2.18) for y in (-6., 5.95)], 5, .27, 7)
    for y in (-6.0, -4.5, -3., -1.4, .1):
        pole(M, (-2.75, y, top+.38), (2.75, y+R.uniform(-.1, .1), top+.38), .10, R, col=.55)
    return M


def _mat(M, x0, x1, y, z1, z0, R, out, along=0):
    """A mat let down from the eaves, or, with z0 close to z1, rolled up under them. along: 0 on the long sides, 1 on the ends."""
    pt = (lambda s, o, z: np.array([s, y+o, z])) if along == 0 else (lambda s, o, z: np.array([y+o, s, z]))
    n = max(2, round(abs(x1-x0)/.8))
    X = np.linspace(x0, x1, n+1)
    way = pt(0, out, 0)-pt(0, 0, 0)
    c, seed = R.uniform(.8, 1.02), R.randrange(9999)
    if z1-z0 > .5:
        belly, k = R.uniform(.02, .06), max(2, round((z1-z0)/.7))
        G = [[pt(x, out*(belly*math.sin(math.pi*h)+.03*math.sin(x*3.1+h*3)), z1-h*(z1-z0)) for x in X] for h in np.linspace(0, 1, k+1)]
        cover.mat_over(M, G, ROPE, fringe=.10, hem=False, col=c, out=way, seed=seed)
        pole(M, pt(x0-.05, out*.03, z0), pt(x1+.05, out*.03, z0), .026, R, sides=5, bow=.0)
    else:                                                    # rolled: a turn and a bit, tied up at both ends
        z = z1-.13
        G = [[pt(x, out*(.02+(.12-.012*q/math.pi)*math.cos(q)), z+.012*math.sin(x*4)+(.12-.012*q/math.pi)*math.sin(q)) for x in np.linspace(x0-.04, x1+.04, n+1)] for q in np.linspace(.3, .3+2.6*math.pi, 10)]
        cover.mat_over(M, G, ROPE, fringe=0, hem=False, col=c, out=way, seed=seed)
        for x in (x0+.25, x1-.25):
            craft.turns(M, pt(x, out*.02, z), pt(1, 0, 0)-pt(0, 0, 0), .26, .26, 2, .010, ROPE)


def roof(M, R):
    """Reed in thick courses, steep, its ridge dipped like a hung rope and its two ends run up to horns that lean out."""
    hx, hy, yc = 5.35, 3.45, (Y0+Y1)/2
    ridge = lambda x: 14.05+1.35*(abs(x)/4.6)**2.2
    xr = lambda t: 4.35                                    # half the ridge

    def at(s, t, up, side):
        """s -1..1 along, t 0 ridge .. 1 eave, up: off the roof's own face."""
        x = s*(xr(t)+(hx-xr(t))*t**1.1+.35*abs(s)**3*(1-t))
        zt = ridge(s*4.6)
        ze = EAVE-.42+.16*math.cos(s*math.pi*1.5)*0+.45*abs(s)**3
        z = zt+(ze-zt)*(t**.86)
        y = yc+side*(hy+.25*abs(s)**2)*t
        return np.array([x, y+side*up*.75, z+up*.65])
    for side in (1, -1):
        face = lambda u, t, side=side: at(2*u-1, 1-t, 0, side)
        cover.thatch(M, face, ROPE, course=.9, sheaf=.66, thick=.17, out=(0, side, .7), seed=40+side)
        for u in (0., 1.):
            cover.verge(M, face, u, ROPE, .16)
        for s in np.linspace(-.9, .9, 7):                   # rafters
            pole(M, at(s, .03, -.13, side), at(s, 1.0, -.13, side), .045, R, col=.55, sides=5, bow=.0)
        for t in (.4, .72):
            pole(M, at(-.96, t, -.20, side), at(.96, t, -.20, side), .035, R, col=.5, sides=5, bow=.0)
    for s in (-1, 1):                                       # the gables lean out: a reed screen under each horn
        P = np.array([[np.array([s*(4.15+.75*(1-h)), yc+k*(hy-.10)*(1-h)**.84, EAVE-.30+(ridge(4.6)-EAVE-.1)*h]) for k in np.linspace(-1, 1, 11)] for h in np.linspace(0, .97, 5)])
        cover.mat_over(M, P, ROPE, fringe=0, hem=False, col=.75, out=(s, 0, 0), seed=int(5+s))
        for k in (-1, 1):                                   # the barge: a rope of reed as thick as an arm, up to the horn and past it
            P = [at(s*1.0, t, .10, k) for t in (1.04, .8, .55, .3, .1)]+[np.array([s*5.0, yc+k*.05, ridge(4.6)+.32]), np.array([s*5.45, yc+k*.02, ridge(4.6)+1.0])]
            craft.rope(M, craft.smooth_path(curve(P, 3), .5), .11, ROPE, sides=6, col=.75)
        craft.turns(M, (s*5.1, yc, ridge(4.6)+.50), (s*.5, 0, .75), .26, .26, 5, .022, ROPE)
    cover.ridge(M, [np.array([x, yc, ridge(x)+.16]) for x in np.linspace(-4.75, 4.75, 15)], ROPE, r=.25, tie=1.6, seed=6)


STAIR = dict(y=7.95, wide=1.25)
LAND_X = (2.40, 4.42)              # the landing beside the house's floor
RISE = .215


def stair_run():
    """Where the stair stands: x of its top and foot, how many steps."""
    x = LAND_X[1]
    n = 1
    while True:
        xf = x+n*.30
        z = ground(xf, STAIR["y"])
        if FLOOR-(n)*RISE <= z+.12:
            return x, n, z
        n += 1


def stair():
    M = mesh.Mesh()
    R = rand("stair")
    x0, n, zf = stair_run()
    rise = (FLOOR-zf)/n
    y, w = STAIR["y"], STAIR["wide"]
    A, B = np.array([x0-.05, 0, FLOOR-.10]), np.array([x0+n*.30, 0, zf-.05])
    d = (B-A)/np.linalg.norm(B-A)
    for s in (-1, 1):
        o = np.array([0, y+s*(w/2+.02), -.10])
        craft.member(M, A+o, B+o+d*.25, .07, .30, O, "beam0", col=.75, seed=3+s)
    for i in range(1, n):
        z = FLOOR-i*rise
        x = x0+(i-.5)*.30
        board(M, (x, y-w/2-.07, z-.024), (x+R.uniform(-.01, .01), y+w/2+.07, z-.024+R.uniform(-.006, .006)), .29, .048, R, col=R.uniform(.68, .98), arris=.008)
    # what carries it: two trestles, rooted in the bank
    for i in (round(n*.36), round(n*.70)):
        x, z = x0+i*.30, FLOOR-i*rise-.32
        for s in (-1, 1):
            g = ground(x, y+s*.75)
            pole(M, (x+.1*s, y+s*.80, g-.5), (x, y+s*.62, z+.95), .075, R)
        pole(M, (x, y-.85, z-.02), (x, y+.85, z-.02), .06, R)
        craft.turns(M, (x, y+.68, z-.02), (0, 0, 1), .19, .19, 4, .014, ROPE)
    top = np.array([0, 0, .98])
    posts = [0, round(n*.24), round(n*.48), round(n*.74), n-1]
    for s in (1, -1):
        L = []
        for i in posts:
            p = np.array([x0+max(i, .2)*.30, y+s*(w/2+.09), FLOOR-i*rise])
            if s < 0 and i < 2:
                continue
            pole(M, p-[0, 0, .30], p+top+[0, 0, .10], .045, R)
            L.append(p+top)
        craft.rope(M, craft.smooth_path([q-[0, 0, .05*(k % 2)] for k, q in enumerate(L)], .4), .026, ROPE, col=.95)
        M.solid(((L[0][0]+L[-1][0])/2, y+s*(w/2+.09), (L[0][2]+L[-1][2])/2), (.05, .05, .05))
        M.hull([q+[0, o, z] for q in (L[0], L[-1]) for o in (-.03, .03) for z in (-.9, .02)])
    M.hull([(x, y+s*w/2, z) for x, z in ((x0-.02, FLOOR), (x0-.02, FLOOR-.35), (x0+n*.30, zf-.05), (x0+n*.30, zf-.35)) for s in (-1, 1)])
    slab = ground(x0+n*.30+.4, y)
    craft.member(M, (x0+n*.30-.1, y, slab+.0), (x0+n*.30+.75, y, slab-.01), 1.5, .16, O, "board1", col=.5)
    return M


def house():
    """Reed and rope on a frame of poles: a deck, a rail, mats rolled or let down, and the roof."""
    M = mesh.Mesh()
    R = rand("house")
    # joists and floor
    for y in (Y0+.15, (Y0+Y1)/2, Y1-.15):
        craft.member(M, (X0-.35, y, FLOOR-.22), (X1+.35, y, FLOOR-.22), .22, .26, O, "beam0", col=.6, seed=int(y*7))
    x = X0
    while x < X1-.04:
        w = min(R.uniform(.20, .30), X1-x)
        if w < .08:
            break
        e = [R.uniform(-.05, .08) for _ in (0, 1)]
        board(M, (x+w/2, Y0-.05-e[0], FLOOR-.028+R.uniform(-.005, .005)), (x+w/2, Y1+.05+e[1], FLOOR-.028+R.uniform(-.005, .005)), w-.012, .056, R, col=R.uniform(.66, .96), arris=.006)
        x += w
    M.solid((0, (Y0+Y1)/2, FLOOR-.15), (X1-X0, Y1-Y0+.1, .30))
    # the landing, where the stair comes in
    lx0, lx1 = LAND_X
    y1 = STAIR["y"]+STAIR["wide"]/2+.10
    for xx in (lx0+.13, lx1-.12):
        craft.member(M, (xx, Y1-.4, FLOOR-.20), (xx, y1, FLOOR-.20), .16, .20, O, "beam1", col=.6)
        g = ground(xx, y1-.2)
        pole(M, (xx, y1+.10, g-.5), (xx, y1-.08, FLOOR+1.08), .085, R)
        M.solid((xx, y1, (g+FLOOR)/2), (.17, .17, FLOOR-g))
        craft.turns(M, (xx, y1-.02, FLOOR-.2), (0, 0, 1), .22, .30, 4, .016, ROPE)
    packed(M, [(xx, y1+.06) for xx in (lx0+.13, lx1-.12)], 6, .19)
    yy = Y1+.05
    while yy < y1-.03:
        w = min(R.uniform(.2, .28), y1-yy)
        board(M, (lx0-.06+R.uniform(-.03, .03), yy+w/2, FLOOR-.026), (lx1+R.uniform(-.0, .04), yy+w/2, FLOOR-.026), w-.012, .052, R, col=R.uniform(.66, .96), arris=.006)
        yy += w
    M.solid(((lx0+lx1)/2, (Y1+y1)/2, FLOOR-.15), (lx1-lx0, y1-Y1, .30))
    # posts and plates
    xs = (X0+.12, -1.55, LAND_X[0]-.06, X1-.12)
    for y, side in ((Y0+.10, -1), (Y1-.10, 1)):
        for x in xs:
            pole(M, (x, y, FLOOR-.30), (x+math.copysign(.10, x), y+side*.10, EAVE+.10), .085, R, sides=7)
            M.solid((x, y, FLOOR+1.2), (.16, .16, 2.4))
            craft.turns(M, (x+math.copysign(.09, x), y+side*.09, EAVE+.03), (0, 0, 1), .22, .22, 5, .016, ROPE)
        pole(M, (X0-.55, y+side*.10, EAVE+.12), (X1+.55, y+side*.10, EAVE+.12), .085, R, bow=0.)
    for x in xs:
        pole(M, (x+math.copysign(.1, x), Y0-.02, EAVE+.20), (x+math.copysign(.1, x), Y1+.02, EAVE+.20), .07, R, bow=0.)
    for x in (X0+.02, X1-.02):
        pole(M, (x, (Y0+Y1)/2, FLOOR-.3), (x+math.copysign(.12, x), (Y0+Y1)/2, EAVE+2.2), .08, R)
    # the rail: two poles and a net of rope between
    runs = [((X0+.12, Y0+.1), (-1.55, Y0+.1)), ((-1.55, Y0+.1), (xs[2], Y0+.1)), ((xs[2], Y0+.1), (3.18, Y0+.1)), ((X0+.12, Y1-.1), (-1.55, Y1-.1)), ((-1.55, Y1-.1), (xs[2], Y1-.1)), 
            ((X0+.05, Y0+.1), (X0+.05, (Y0+Y1)/2)), ((X0+.05, (Y0+Y1)/2), (X0+.05, Y1-.1)), ((X1-.05, Y0+.1), (X1-.05, (Y0+Y1)/2)), ((X1-.05, (Y0+Y1)/2), (X1-.05, Y1-.1)), ((lx0+.05, Y1+.1), (lx0+.15, y1-.05)), ((lx0+.15, y1-.02), (lx1-.1, y1-.02))]
    pole(M, (3.2, Y0+.1, FLOOR-.2), (3.2, Y0+.1, FLOOR+1.15), .055, R)
    for a, b in runs:
        a, b = np.array(a), np.array(b)
        L = np.linalg.norm(b-a)
        q = lambda t, z: np.array([*(a+(b-a)*t), FLOOR+z])
        pole(M, q(-.02, 1.0), q(1.02, 1.0), .046, R, bow=.004, col=.95)
        pole(M, q(-.02, .12), q(1.02, .12), .036, R, bow=.004)
        k = max(2, round(L/.42))
        for i in range(k):
            for z0, z1 in ((.12, 1.), (1., .12)):
                craft.rope(M, [q((i+.02)/k, z0), q((i+.5)/k, .56+R.uniform(-.03, .03)), q((i+.98)/k, z1)], .010, ROPE, sides=3, col=.8, tail=False)
        c = (a+b)/2
        M.solid((*c, FLOOR+.55), (abs(b[0]-a[0])+.06, abs(b[1]-a[1])+.06, 1.05))
    # walls of mat: some down, some rolled
    top = EAVE+.02
    _mat(M, X0+.25, -1.7, Y0+.02, top, FLOOR+.45, R, -1)
    _mat(M, -1.40, 2.2, Y0+.02, top, FLOOR+.10, R, -1)
    _mat(M, 2.5, X1-.25, Y0+.02, top, top, R, -1)
    _mat(M, X0+.25, -1.7, Y1-.02, top, top, R, 1)
    _mat(M, -1.40, .35, Y1-.02, top, FLOOR+1.25, R, 1)
    _mat(M, .5, 2.2, Y1-.02, top, top, R, 1)
    _mat(M, 2.5, X1-.25, Y1-.02, top, top, R, 1)
    yc = (Y0+Y1)/2
    _mat(M, Y0+.25, yc-.12, X0-.04, top, FLOOR+.15, R, -1, 1)
    _mat(M, yc+.12, Y1-.25, X0-.04, top, FLOOR+.90, R, -1, 1)
    _mat(M, Y0+.25, yc-.12, X1+.04, top, FLOOR+.12, R, 1, 1)
    _mat(M, yc+.12, Y1-.25, X1+.04, top, top, R, 1, 1)
    roof(M, R)
    for y, o in ((Y0+.10, -1), (Y1-.10, 1)):                 # reed stuffed between the plate and the thatch: no wind comes in there
        hi, xs2 = [], []
        for s in np.linspace(-1, 1, 17):                     # up to the reed's own underside, all the way to the gable
            t = 2.43/(3.45+.25*s*s)
            zt, ze = 14.05+1.35*abs(s)**2.2, EAVE-.42+.45*abs(s)**3
            xs2.append(s*(4.35+t**1.1+.35*abs(s)**3*(1-t))*.985)
            hi.append(zt+(ze-zt)*t**.86+.02)
        cover.mat_over(M, [[(x, y+o*.065, z) for x, z in zip(xs2, h)] for h in (hi, [min(EAVE-.34, v-.05) for v in hi])], ROPE, fringe=0, hem=False, col=.6, out=(0, o, 0), seed=int(9+o))
    Rb = rand("batten")
    for x in (X0+.0, X1-.0):                                 # a pole laced over the joint of the wall's mats and the gable's
        pole(M, (x, Y0+.12, EAVE-.02), (x, Y1-.12, EAVE-.02), .045, Rb, bow=0.)
        for y in np.linspace(Y0+.6, Y1-.6, 5):
            craft.turns(M, (x, y, EAVE-.02), (0, 1, 0), .12, .12, 2, .010, ROPE)
    # what the roof does over the sleepers: a solid so that nothing falls through
    for s in (-1, 1):
        M.hull([(x, yc+s*y, z) for x in (-5, 5) for y, z in ((.05, 14.), (3.4, EAVE-.35), (3.4, EAVE-.15), (.05, 14.3))])
    return M


HEARTH = (-2.9, 4.9)


def hearth():
    """A stone slab on the boards with a horseshoe of clay on it, open to the room, its rim worn by the pot."""
    from stock import WALL
    M = mesh.Mesh()
    x, y = HEARTH
    A = np.linspace(0, math.tau, 11)[:-1]
    ring = [(x+.64*math.cos(t)*(1+.05*math.sin(3*t)), y+.56*math.sin(t)*(1+.06*math.cos(2*t)), FLOOR+.10) for t in A]
    M.poly(WALL, ring, None, .8)
    for a, b in zip(ring, ring[1:]+ring[:1]):
        a, b = np.array(a), np.array(b)
        M.quad(WALL, a-[0, 0, .105], b-[0, 0, .105], b, a, None, .6)
    from stock import FLOOR as SILT
    T = np.linspace(.75, math.tau-.75, 17)                   # the clay: a lip that goes three quarters round
    prof = [(.40, .0), (.41, .16), (.36, .27), (.30, .28), (.25, .20), (.24, .0)]
    P = np.array([[(x+math.cos(t+math.pi*1.5)*r*(1+.03*math.sin(5*t)), y+math.sin(t+math.pi*1.5)*r, FLOOR+.10+h*(1+.10*math.sin(t*2.3))) for r, h in prof] for t in T])
    UV = np.array([[(t*.1, k*.03) for k in range(6)] for t in T])
    c = np.array([[(.42, .27, .18) if k < 3 else (.12, .09, .08) for k in range(6)] for _ in T])
    fl = np.cross(P[0, 1]-P[0, 0], P[1, 0]-P[0, 0]) @ (P[0, 0]-[x, y, P[0, 0, 2]]) < 0
    M.grid(SILT, P, UV, c, True, flip=fl)
    for i, s in ((0, 1), (-1, -1)):
        M.poly(SILT, P[i][::1 if fl == (s < 0) else -1], None, (.35, .23, .16))
    M.poly(SILT, [(x+.26*math.cos(t), y+.26*math.sin(t), FLOOR+.112) for t in A], None, (.16, .14, .13))
    M.solid((x, y, FLOOR+.05), (1.25, 1.1, .10))
    M.solid((x, y+.12, FLOOR+.22), (.8, .6, .28))
    return M


BAR = (3.75, 10.2)                 # the post the long bar turns on


def bar():
    """The long bar, standing open: it lies along the road's side on its post, its butt weighted with a stone in a sling, its tip on a forked rest."""
    M = mesh.Mesh()
    R = rand("bar")
    x, y = BAR
    g = ground(x, y)
    craft.member(M, (x, y, g-.8), (x, y, g+1.42), .24, .24, O, "beam0", col=.75, arris=.012)
    craft.hoop(M, (x, y, g+1.30), (0, 0, 1), .24, .24, .07, RUST, "strap")
    a, b = np.array([x+.23, y-1.5, g+1.14]), np.array([x+.20, y+4.5, ground(x, y+4.4)+1.05])
    pole(M, a, b, .095, R, sides=8, taper=.62, col=.85, bow=.004)
    craft.pin(M, (x-.14, y, g+1.12), (x+.36, y, g+1.12), .026, RUST, "worn")
    craft.turns(M, (x+.12, y, g+1.12), (1, 0, 0), .30, .22, 1, .02, ROPE)
    gb = ground(x, y+4.3)
    for s in (-1, 1):
        pole(M, (x+.2-s*.14, y+4.25, gb-.5), (x+.2+s*.16, y+4.25, gb+1.18), .04, R, sides=5)
    craft.turns(M, (x+.2, y+4.25, gb+.86), (0, 1, 0), .16, .16, 3, .014, ROPE)
    from stock import WALL
    c = a+[0, .18, -.42]
    A = np.linspace(0, math.tau, 9)
    H = [(-.24, .02), (-.20, .13), (-.05, .20), (.12, .17), (.21, .08), (.22, .01)]
    P = np.array([[c+[math.cos(t)*r*(1+.12*math.sin(2*t+h*9)), math.sin(t)*r*1.15, h] for t in A] for h, r in H])
    P[:, -1] = P[:, 0]
    M.grid(WALL, P, np.array([[(j/9*.3, h*.3+.4) for j in range(9)] for h, _ in H]), .8, True)
    for s in (0, 1):
        q = [c+[math.cos(s*1.57)*.21, math.sin(s*1.57)*.24, .0], c+[math.cos(s*1.57)*.13, math.sin(s*1.57)*.13, .24], a+[0, .18, .11], c-[math.cos(s*1.57)*.13, math.sin(s*1.57)*.13, -.24], c-[math.cos(s*1.57)*.21, math.sin(s*1.57)*.24, .0], c-[0, 0, .26], c+[math.cos(s*1.57)*.21, math.sin(s*1.57)*.24, .0]]
        craft.rope(M, q, .015, ROPE, sides=5)
    packed(M, [(x, y), (x+.2, y+4.25)], 7, .24)
    M.solid((x, y, g+.5), (.24, .24, 1.9))
    M.hull([p+[dx, 0, dz] for p in (a, b) for dx in (-.08, .08) for dz in (-.08, .08)])
    return M


BASKET = (4.2, 16.2)
BASKET_BED = 2.29                  # the coals' top over the ground: they lie bar to bar, .66 across, so that the flame stands on them all round


def _coals(M, R, c, z):
    """The bed: burnt lumps packed to the bars, over ash that fills the bowl below them. Its top is where the flame of fires.json stands."""
    from stock import WALL
    top = z+BASKET_BED-2.05
    A = np.linspace(0, math.tau, 17)
    at = lambda r, t, h: (c[0]+r*math.cos(t), c[1]+r*math.sin(t), h)
    P = np.array([[at(r*(1+.02*math.sin(5*t)), t, h) for t in A] for r, h in ((.19, z+.03), (.215, z+.06), (.318, z+.19), (.30, top-.025), (.15, top-.02), (.004, top-.02))])
    M.grid(WALL, P, np.stack([P[..., 0]+P[..., 2], P[..., 1]], -1), np.array([(.10, .09, .085)]*3+[(.17, .15, .14)]*3)[:, None].repeat(17, 1), True)
    M.poly(WALL, [at(.19, t, z+.03) for t in A[:0:-1]], None, .08)
    spots = [(.285, t+R.uniform(-.05, .05)) for t in np.linspace(0, math.tau, 17)[:-1]]+[(.19, t+R.uniform(-.1, .1)) for t in np.linspace(.2, math.tau+.2, 11)[:-1]]+[(.085, t) for t in np.linspace(.5, math.tau+.5, 6)[:-1]]+[(0., 0.)]
    for q, t in spots:                                       # each a broken lump of its own turn and height
        r, p = R.uniform(.042, .056), R.uniform(0, 6)
        m = np.array(at(q, t, top-.03))
        n = 6
        B = [p+math.tau*i/n for i in range(n)]
        low = [m+[r*1.1*math.cos(b), r*math.sin(b), -.012] for b in B]
        tip = R.uniform(.022, .034)
        up = [m+[r*.62*math.cos(b+.2)*R.uniform(.8, 1.2), r*.62*math.sin(b+.2)*R.uniform(.8, 1.2), tip] for b in B]
        k = np.array((.13, .115, .11))*R.uniform(.6, 1.7)
        for i in range(n):
            M.quad(WALL, low[i], low[(i+1) % n], up[(i+1) % n], up[i], None, k*R.uniform(.8, 1.2))
        M.poly(WALL, up, None, k*1.25)


def basket():
    """An iron basket on a post, clear of the leaves. The fire in it is a row of fires.json."""
    M = mesh.Mesh()
    R = rand("basket")
    x, y = BASKET
    g = ground(x, y)
    craft.member(M, (x, y, g-.8), (x+.02, y, g+2.05), .19, .19, O, "beam1", col=.6, arris=.01)
    packed(M, [(x, y)], 8, .22, 7)
    z = g+2.05
    craft.hoop(M, (x+.02, y, z-.10), (0, 0, 1), .19, .19, .06, RUST, "strap")
    rings = [(.22, z+.05), (.335, z+.22), (.355, z+.40), (.37, z+.56)]
    for r, h in rings:
        pts = [(x+.02+r*math.cos(t), y+r*math.sin(t), h) for t in np.linspace(0, math.tau, 13)]
        for a, b in zip(pts, pts[1:]):
            craft.member(M, a, b, .012, .034, RUST, "strap", arris=0., ends=(False, False), col=.8)
    for t in np.linspace(0, math.tau, 9)[:-1]:
        c, s = math.cos(t), math.sin(t)
        P = [np.array([x+.02+c*r, y+s*r, h]) for r, h in ((.03, z+.0), (.14, z+.01), (.225, z+.05), (.34, z+.22), (.36, z+.40), (.375, z+.56), (.42, z+.64))]
        craft.rope(M, P, .011, RUST, "bar", sides=4)
    _coals(M, R, (x+.02, y), z)
    M.solid((x, y, g+.9), (.2, .2, 2.4))
    M.solid((x, y, z+.3), (.7, .7, .6))
    return M


ROPE_AT = (3.75, .15)              # out of the back rail's opening and down through the leaves


def rope():
    """The knotted rope: tied to a bough over the hole in the leaves, down to the water at the tunnel's side."""
    M = mesh.Mesh()
    x, y = ROPE_AT
    top = FLOOR+1.75
    R = rand("rope")
    pole(M, (x-1.1, Y0+.10, top), (x+.75, Y0+.05, top-.02), .065, R)
    P = craft.smooth_path([(x, Y0+.0, top+.07), (x, Y0-.10, top+.02), (x, Y0-.16, top-.25), (x, y+.35, FLOOR-.3), (x, y+.04, 6.5), (x+.03, y, 3.), (x+.06, y+.02, -.95)], .45)
    craft.rope(M, P, .021, ROPE, sides=6)
    P = np.array(P)
    zs = np.arange(-.3, 9., .52)
    for z in zs:
        i = int(np.argmin(np.abs(P[:, 2]-z)))
        c = P[i]
        for a, r in ((0., .030), (1.3, .028)):               # an overhand knot: two turns that cross
            t = np.linspace(0, math.tau, 8)
            craft.rope(M, [c+[.026*math.cos(q), .026*math.sin(q), .022*math.sin(q+a*2)+(a-.6)*.02] for q in t], .019, ROPE, sides=5, tail=False)
    craft.turns(M, (x, Y0+.08, top), (1, 0, 0), .15, .15, 5, .021, ROPE)
    return M


SIGN = (-4.6, -22.)


def sign():
    """A leaning post with two arms, their boards plain: one for the south, one for the road back north."""
    M = mesh.Mesh()
    R = rand("sign")
    x, y = SIGN
    g = ground(x, y)
    pole(M, (x, y, g-.7), (x+.10, y+.05, g+2.75), .085, R, sides=8)
    packed(M, [(x, y)], 9, .20, 7)
    M.solid((x+.05, y, g+1.2), (.2, .2, 3.2))
    for z, dx, dy, L in ((2.30, .25, -1., 1.25), (1.92, -.15, 1., 1.15)):
        d = unit((dx, dy, 0))
        a = np.array([x+.09, y+.03, g+z])
        n = np.array([-d[1], d[0], 0])
        off = n*.10
        for k, (h0, h1) in enumerate(((-.115, -.002), (.002, .115))):      # two split boards side by side, the ends cut to no one length
            craft.member(M, a-d*(.22+.03*k)+off+[0, 0, (h0+h1)/2], a+d*(L-.05*k)+off+[0, 0, (h0+h1)/2+.012], h1-h0, .036, O, f"board{2-k}", up=n, col=.95-.1*k, arris=.006, seed=k+int(z*10))
        for s in (.0, L-.3):                                  # and the batten that holds them
            craft.member(M, a+d*s+off*1.22+[0, 0, -.10], a+d*s+off*1.22+[0, 0, .10], .05, .022, O, "edge", up=n, col=.8, arris=0.)
        craft.turns(M, a+[.0, .0, .0], (0, 0, 1), .20, .24, 4, .013, ROPE)
    return M


def pieces():
    return dict(Bridge=bridge(), Frame=frame(), House=house(), Stair=stair(), Hearth=hearth(), Bar=bar(), Basket=basket(), Rope=rope(), Sign=sign())


def site():
    x, y, _ = land.hedge(G, 0)
    return [(k, x, y, land.HTURN+math.pi, 0., 1.) for k in ("Bridge", "Frame", "House", "Stair", "Hearth", "Bar", "Basket", "Rope", "Sign")]


def at(x, y, z=None):
    """A point of this frame on the shared ground."""
    return land.hedge(G-x, y, ground(x, y) if z is None else z)


# where each lies, in this frame: the middle of the mat and the way it faces; the head is on its right hand
BEDS = dict([("bed.1", (-3.32, 1.80, 0.)), ("bed.2", (-1.14, 1.80, 0.)), ("bed.3", (1.04, 1.80, 0.)), ("bed.4", (.10, 5.50, math.pi)), ("bed.free", (3.86, 3.60, math.pi/2))])
CHEST = (2.68, 1.62, 0.)
SUNK = (3.3, -.62)                 # the small box, among the roots at the rope's foot


def spots():
    q = lambda x, y, z: at(x, y, z)
    out = [(k, "bed", q(x, y, FLOOR), q(x-math.sin(a), y+math.cos(a), FLOOR), "a mat for a traveller" if k == "bed.free" else "a warden's mat") for k, (x, y, a) in BEDS.items()]
    out += [("report.chest", "container", q(*CHEST[:2], FLOOR), q(CHEST[0], 4., FLOOR), "against the back wall: a chest that a player opens or picks"),
            ("cook.pot", "thing", q(*HEARTH, FLOOR+.12), q(HEARTH[0], 1., FLOOR), "the stew pot on the clay hearth, away from the mats"),
            ("bribe.box", "container", q(*SUNK, -1.02), q(SUNK[0], 3., -1.), "a small box sunk among the roots at the rope's foot, under water")]
    return out


if __name__ == "__main__":
    for k, m in pieces().items():
        print(k, m.count, {q: sum(len(r[0]) for r in v) for q, v in m.parts.items()}, m.bounds())
