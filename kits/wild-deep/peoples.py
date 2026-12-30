"""What the three peoples of the wild country build. Metres; a piece stands at 0 with its front to -y unless it says otherwise.

Mine-Burners: burnt mine timber set up above the ground (frame_set, gallery, headframe, trunk, kiln, portal, rail, ore_cart).
Spray-Folk: what the sea threw up, stacked against a cliff (clam, hull, plankwalk, earshells, chartshell, capstan, anchor, prop).
Sarpa: nests on something tall, gone into from above (roost, wing, featherpole, perch, ropebridge, hangladder)."""
import math

import numpy as np

import growth as g
from growth import card, feather, plumes, smooth, tube
from stock import ASH, BLEACHED, BRONZE, BURN, CHAR, CHARRED, CHART, CRYSTAL, DRIFT, EAR, FEATHER, GLASS, HIDE, LEAF, NET, LIME, PAINTED, REED, RUST, SHELL, STRAW, VEIN, cells, ease, mesh, rand, shine, spin, unit
from lite import cover, craft, hoist, ironwork, works

Z = np.array([0., 0., 1.])


def bar(M, a, b, w, h, R, stock=CHARRED, col=1., up=(0, 0, 1), **k):
    craft.member(M, a, b, w, h, stock, R.choice(("beam0", "beam1")) if min(w, h) > .11 else f"board{R.randrange(4)}", seed=R.randrange(999), col=col*R.uniform(.82, 1.12), up=up, **k)


def solid_bar(M, a, b, w):
    a, b = np.asarray(a, float), np.asarray(b, float)
    f, x, y = craft.frame(a, b)
    M.hull([p+x*i*w/2+y*j*w/2 for p in (a, b) for i in (-1, 1) for j in (-1, 1)])


def deck(M, x0, y0, x1, y1, z, stock, R, along="x", wide=.24, thick=.06, col=.95, solid=True):
    if along == "x":
        cover.boards(M, (x0, y0), (1, 0), (0, 1), x1-x0, y1-y0, z, stock, wide=wide, thick=thick, col=col, seed=R.randrange(999))
    else:
        cover.boards(M, (x1, y0), (0, 1), (-1, 0), y1-y0, x1-x0, z, stock, wide=wide, thick=thick, col=col, seed=R.randrange(999))
    M.quad(stock.mat, (x0, y0, z-.045), (x1, y0, z-.045), (x1, y1, z-.045), (x0, y1, z-.045), [(0, .6)]*4, .12)          # no light comes up between boards
    if solid:
        M.solid(((x0+x1)/2, (y0+y1)/2, z-.08), (x1-x0, y1-y0, .16))


def rails(M, path, R, stock, fibre=REED, tall=1.0, every=1.6, side=0., foot=.2):
    """Posts and two slack ropes along a path."""
    P = np.asarray(path, float)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    n = max(1, round(d[-1]/every))
    Q = np.stack([np.interp(np.linspace(0, d[-1], n+1), d, P[:, i]) for i in range(3)], -1)
    top = []
    for q in Q:
        e = q+(R.uniform(-.04, .04), R.uniform(-.04, .04), tall*R.uniform(.96, 1.08))
        works.pole(M, q-(0, 0, foot), e, .045, stock, sides=6, seed=R.randrange(999))
        top.append(e-(0, 0, .08))
    for f in (0., .45):
        for a, b in zip(top[:-1], top[1:]):
            craft.rope(M, craft.sag(a-Z*f, b-Z*f, .07+.05*R.random(), 5), .016, fibre, sides=4)


def treads(M, a, b, wide, R, stock, step=.21, rope=True):
    """An open stair from a up to b: two strings and boards."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b-a
    n = max(2, round(abs(d[2])/step))
    s = unit(np.array([-d[1], d[0], 0]))*wide/2
    for k in (-1, 1):
        bar(M, a+s*k-(0, 0, .12), b+s*k-(0, 0, .12), .07, .24, R, stock)
        if rope:
            rails(M, [a+s*k, b+s*k], R, stock, every=1.9)
    f = unit(d*(1, 1, 0))
    for i in range(1, n):
        p = a+d*i/n
        craft.member(M, p-s*1.02, p+s*1.02, .27, .05, stock, f"board{R.randrange(4)}", seed=i, col=R.uniform(.8, 1.1))
    M.hull([p+s*k-Z*q for p in (a, b) for k in (-1, 1) for q in (0., .3)])


# ================================================================ Mine-Burners
def frame_set(M, x, w, h, R, y=0., splay=.10, brace=True):
    """One set of a gallery: two posts that lean in, a cap across them, wedges driven over it. x along, w clear between."""
    s = .27
    for k in (-1, 1):
        bar(M, (x, y+k*(w/2+s/2+splay), -.02), (x, y+k*(w/2+s/2), h), s, s, R, up=(1, 0, 0))
        if brace:
            bar(M, (x, y+k*(w/2+.02), h-.75), (x, y+k*(w/2-.55), h+.02), .13, .16, R, up=(1, 0, 0))
        craft.hoop(M, (x, y+k*(w/2+s/2+.03), h-.30), (0, 0, 1), s, s, .07, RUST, "strap", up=(1, 0, 0))
        solid_bar(M, (x, y+k*(w/2+s/2+splay), 0), (x, y+k*(w/2+s/2), h), s)
    bar(M, (x, y-w/2-.55, h+.15), (x, y+w/2+.55, h+.15), .28, .30, R, up=(0, 0, 1))
    for k in (-1, 1):
        craft.pin(M, (x-.17, y+k*(w/2+s/2), h+.12), (x+.17, y+k*(w/2+s/2), h+.12), .022, RUST, "worn")


def gallery(L=14., w=4.2, h=2.9, every=2.3, seed="gallery", ends=("door", "hide"), inside=False, holes=(), legs=0.):
    """A mine gallery set up as a house: burnt sets, reed sewn between them, boards and reed over them. Along x from 0. holes: bays (number, side) left open as windows.
    legs: how far down its posts go under the floor. inside: only what is seen from the room."""
    R, M = rand(seed), mesh.Mesh()
    n = round(L/every)
    X = [i*L/n for i in range(n+1)]
    for x in X:
        frame_set(M, x, w, h, R)
        if legs:
            for k in (-1, 1):
                bar(M, (x, k*(w/2+.20), -legs), (x, k*(w/2+.20), -.24), .30, .30, R, up=(1, 0, 0))
                solid_bar(M, (x, k*(w/2+.20), -legs), (x, k*(w/2+.20), -.2), .3)
            bar(M, (x, -w/2-.6, -.24), (x, w/2+.6, -.24), .26, .30, R)
    if legs:
        for i, (a, b) in enumerate(zip(X[:-1], X[1:])):
            for k in (-1, 1):
                if (i+(k > 0)) % 2:
                    bar(M, (a, k*(w/2+.36), -legs*.92), (b, k*(w/2+.36), -.5), .13, .18, R, up=(0, 1, 0))
    deck(M, -.2, -w/2-.34, L+.2, w/2+.34, 0., CHARRED, R, "y", .27, .07)
    for i, (a, b) in enumerate(zip(X[:-1], X[1:])):
        for k in (-1, 1):
            open_ = (i, k) in holes
            z1 = 1.0 if open_ else h+(.44 if inside else .1)
            y = k*(w/2+.26)
            p, q = ((a+.1, y), (b-.1, y)) if k < 0 else ((b-.1, y), (a+.1, y))
            cover.reed_wall(M, p, q, .02, z1, REED, col=.72, seed=R.randrange(999), ragged=.02 if not open_ else .08)
            if inside:                                                  # sticks and split props pushed in where the reed has gone thin
                for _ in range(9 if not open_ else 5):
                    u = R.uniform(a+.2, b-.2)
                    v = u+R.uniform(-.14, .14)
                    works.pole(M, (u, y-k*.045, .02), (v, y-k*.05, (z1 if open_ else h+.1)-R.uniform(.0, .5)), R.uniform(.012, .030), CHARRED, sides=5, seed=R.randrange(9))
                if not open_:
                    craft.rope(M, craft.sag(np.array((a+.1, y-k*.13, 2.36)), np.array((b-.1, y-k*.13, 2.40)), .10, 7), .012, REED, sides=3)
            for z in ((.55, 1.05) if open_ else (.7, 1.5, 2.3)):
                bar(M, (a-.1, y-k*.10, z), (b+.1, y-k*.10, z), .05, .15, R, up=(0, 0, 1))
            if open_:
                bar(M, (a-.1, y, 1.06), (b+.1, y, 1.06), .22, .08, R)
                bar(M, (a-.1, y, h-.42), (b+.1, y, h-.42), .10, .14, R)
                if not inside:
                    hidedrop(M, (a+.25, y+k*.12, h-.42), (b-.25, y+k*.12, h-.42), .55, k, R)
            if inside and open_:                                      # the evening outside, where a room looks at it
                day(M, (a-6., y+k*1.5, .35), (b+6., y+k*1.5, .35), h+.8, -k)
                cover.reed_wall(M, (p[0], y), (q[0], y), h-.38, .84, REED, col=.60, seed=R.randrange(999), ragged=.05)          # closed over the lintel
                tint = np.array([.62, .46, .34])
                u = a+.12
                while u < b-.3:                                         # old hides laced along the pole, torn to different lengths: the evening comes in between them
                    w_ = min(R.uniform(.42, .72), b-.1-u)
                    hidedrop(M, (u, y-k*(.05+R.uniform(0, .04)), h-.40), (u+w_, y-k*(.05+R.uniform(0, .04)), h-.40), R.choice((.55, .95, 1.25, .75, 1.4)), -k, R, tint*R.uniform(.75, 1.25), 2)
                    u += w_*R.uniform(.86, 1.05)
                for u in (a+.5, b-.6):                                  # and the pole they were propped out with
                    works.pole(M, (u, y-k*.02, 1.12), (u+R.uniform(-.15, .15), y+k*.7, h-.75), .035, CHARRED, sides=5, seed=i)
            M.solid(((a+b)/2, y, z1/2), (b-a, .16, z1))
    # over the caps: lagging poles along, then reed under a low ridge of earth-black boards
    for j in range(7):
        y = -w/2-.4+(w+.8)*j/6
        works.pole(M, (-.5, y, h+.36), (L+.5, y, h+.36), .075, CHARRED, sides=6, seed=j)
    if inside:
        cover.mat_over(M, [(-.4, -w/2-.4, h+.46), (L+.4, -w/2-.4, h+.46), (L+.4, w/2+.4, h+.46), (-.4, w/2+.4, h+.46)], REED, fringe=0, col=.34, out=(0, 0, -1))
    else:
        for k in (-1, 1):
            S = lambda u, t, k=k: (np.array([-.7+(L+1.4)*(u if k < 0 else 1-u), k*(1-t)*(w/2+1.0), h+.40+.85*t+.10*math.sin(u*9+k)]))
            cover.shingles(M, S, CHARRED, course=.46, wide=.40, col=.95, seed=R.randrange(99), out=(0, k*.4, 1), under=True)
        bar(M, (-.8, 0, h+1.32), (L+.8, 0, h+1.32), .34, .14, R)
        for x in X[1:-1]:                                             # old iron rails laid over to hold it down
            for k in (-1, 1):
                bar(M, (x, k*.1, h+1.38), (x, k*(w/2+.9), h+.60), .07, .09, R, RUST_WOOD, up=(1, 0, 0))
    for e, x in (("w", 0.), ("e", L)):
        what = ends[0] if e == "w" else ends[1]
        k = -1 if e == "w" else 1
        if what == "open":
            continue
        door = 1.25 if what in ("door", "hide") else 0.
        for a, b in (((-w/2-.1, -door/2), (door/2, w/2+.1)) if door else ((-w/2-.1, w/2+.1),)):
            y0 = a
            while y0 < b-.02:                                       # upright boards off the shaft, no two of one height
                t = min(R.uniform(.22, .34), b-y0)
                bar(M, (x, y0+t/2, -.02), (x, y0+t/2, h+.02), t-.015, .06, R, up=(1, 0, 0))
                y0 += t
            if inside:
                q = [(x+k*.05, a-.3, 0), (x+k*.05, b+.3, 0), (x+k*.05, b+.3, h+.5), (x+k*.05, a-.3, h+.5)]
                M.quad(CHAR, *(q if k < 0 else q[::-1]), [(0, .6)]*4, .25)
            M.solid((x, (a+b)/2, h/2), (.1, b-a, h))
        if door:
            bar(M, (x, -door/2-.14, 2.18), (x, door/2+.14, 2.18), .16, .20, R)
            for q in (-1, 1):
                bar(M, (x, q*(door/2+.07), 0), (x, q*(door/2+.07), 2.1), .14, .16, R, up=(1, 0, 0))
            for y0 in np.arange(-door/2, door/2, .3):
                bar(M, (x, y0+.15, 2.27), (x, y0+.15, h), .285, .05, R, up=(1, 0, 0))
    return M


RUST_WOOD = craft.Stock(RUST.mat, {**RUST.rows, **{k: RUST.rows["bar"] for k in ("board0", "board1", "board2", "board3", "beam0", "beam1", "end")}}, RUST.metres, "iron", whole=RUST.whole)


def hidedrop(M, a, b, drop, k, R, col=1., folds=4):
    """A hide laced along a pole from a to b, hanging `drop`, its foot uneven."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = np.linalg.norm(b-a)
    n, k_ = max(9, int(L/.13)+1), 8
    s = unit(np.cross(b-a, Z))
    t, Q = np.linspace(0, 1, n), np.linspace(0, 1, k_)
    f, g_, e_ = R.uniform(0, 6), R.uniform(0, 6), R.uniform(.05, .13)
    long = 1+.10*np.sin(t*7+f)+.07*np.sin(t*17+g_)+np.array([R.uniform(-.05, .05) for _ in t])-.16*np.exp(-((t-R.uniform(.3, .7))/.09)**2)          # a hide has legs and a neck, and no two edges alike
    fold = lambda u, q: math.sin(u*folds*math.tau+f+.9*q)+.45*math.sin(u*folds*2.3*math.tau+g_-1.4*q)
    G = np.array([[a+(b-a)*(.5+(u-.5)*(1-e_*2.2*math.sin(math.pi*min(1, q*1.05))+.10*q**4))-Z*(drop*q*long[i]+.05*(1-q)*(1-abs(math.sin(u*(n-1)/2*math.pi))))+s*(.02+.085*q**.7*min(1., drop))*fold(u, q) for i, u in enumerate(t)] for q in Q])
    u0, v0 = R.random(), R.random()
    UV = np.array([[(u0+u*L/2., v0-drop*q/2.) for u in t] for q in Q])
    shade_ = np.array([[(.80+.17*fold(u, q)*q**.4)*(1-.42*max(0, q-.86)/.14)*(1-.30*max(0, abs(u-.5)-.42)/.08) for u in t] for q in Q])
    c = np.asarray(col)*R.uniform(.78, 1.08)*np.clip(shade_, .3, 1.2)[..., None]*np.ones(3)
    for d in (.007, -.007):
        M.grid(HIDE, G+s*d, UV, c, True, flip=np.cross(G[0, 1]-G[0, 0], G[1, 0]-G[0, 0])@(s*d) < 0)
    for i in range(1, n-1, 2):
        q, w_ = a+(b-a)*t[i], (b-a)/L                                  # a lace over the pole or the line, down through the hide
        tube(M, REED.mat, [q+(s*math.cos(v)+Z*math.sin(v))*.05-Z*(.03 if math.sin(v) < -.5 else 0.)+w_*.02*v for v in np.linspace(-1.9, 4.6, 8)], .006, 4, tile=.5, col=.8)


def day(M, a, b, h, way, kind="evening"):
    """The light outside, as a room sees it through an opening: a plane a little way out. way: +1 when it looks to +y, seen from a to b along x."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    q = [a, b, b+Z*h, a+Z*h]
    shine(M, q[::-1] if way > 0 else q, kind)


def headframe(H=13., foot=5.6, seed="headframe", wheel=1.7, rake=None):
    """The frame over a shaft, moved bodily: four burnt legs raking in, cross-braced, a crow's floor, the great wheel at its head and a rope that still runs over it."""
    R, M = rand(seed), mesh.Mesh()
    leg = lambda i, j, z: np.array([i*(foot/2*(1-.72*z/H)), j*(foot/2*(1-.62*z/H)), z])
    for i in (-1, 1):
        for j in (-1, 1):
            for z0, z1 in ((-.4, H*.36), (H*.355, H*.7), (H*.695, H)):
                bar(M, leg(i, j, z0), leg(i, j, z1), .38, .38, R, up=(1, 0, 0))
            for z in (H*.36, H*.7):
                craft.hoop(M, leg(i, j, z), leg(i, j, H)-leg(i, j, 0), .38, .38, .30, RUST, "strap", up=(1, 0, 0))
            solid_bar(M, leg(i, j, 0), leg(i, j, 4.5), .4)
    for q, (z0, z1) in enumerate(((.5, .33), (.37, .66), (.69, .95))):
        z0 = z0*H if q else .5
        z1 *= H
        for a in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            b = (-a[1], a[0])
            if q == 0 and a in ((-1, -1), (1, 1)):                    # where people walk through
                continue
            p, r = leg(*a, z0), leg(*b, z1)
            o, e = leg(*b, z0), leg(*a, z1)
            bar(M, p, r, .16, .24, R)
            bar(M, o, e, .16, .24, R)
        for z in (z1,):
            for a in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                b = (-a[1], a[0])
                d = unit(leg(*b, z)-leg(*a, z))
                bar(M, leg(*a, z)-d*.5, leg(*b, z)+d*.5, .24, .28, R)
    if rake:                                                          # the long legs that took the pull of the rope: (x, y) of their feet, one each side
        for j in (-1, 1):
            a, e = np.array([np.sign(rake[0])*.55, j*.75, H-.1]), np.array([rake[0], j*rake[1], -.5])
            for t0, t1 in ((0, .36), (.35, .7), (.69, 1.)):
                bar(M, a+(e-a)*t0, a+(e-a)*t1, .32, .40, R, up=(0, 1, 0))
            for q in (.355, .695):
                craft.hoop(M, a+(e-a)*q, e-a, .32, .40, .30, RUST, "strap", up=(0, 1, 0))
            solid_bar(M, a+(e-a)*.62, e, .4)
        for q in (.26, .44, .60):
            p, o = (np.array([np.sign(rake[0])*.55, j*.75, H-.1])*(1-q)+np.array([rake[0], j*rake[1], -.5])*q for j in (-1, 1))
            bar(M, p, o, .18, .22, R)
        p, o = (np.array([np.sign(rake[0])*.55, j*.75, H-.1])*(1-q)+np.array([rake[0], j*rake[1], -.5])*q for j, q in ((-1, .26), (1, .44)))
        bar(M, p, o, .13, .18, R)
        p, o = (np.array([np.sign(rake[0])*.55, j*.75, H-.1])*(1-q)+np.array([rake[0], j*rake[1], -.5])*q for j, q in ((1, .44), (-1, .60)))
        bar(M, p, o, .13, .18, R)
    z = H*.66+.16
    w = foot/2*(1-.72*.66)+.9
    deck(M, -w, -w, w, w, z+.06, CHARRED, R, "x", .3, .07)
    rails(M, [(-w, -w, z), (w, -w, z), (w, w, z), (-w, w, z)], R, CHARRED)
    for j in (-1, 1):
        bar(M, (-1.5, j*.42, H+.1), (1.5, j*.42, H+.1), .26, .36, R)
        bar(M, (0, j*.42, H+.2), (0, j*.42, H+1.75), .30, .30, R, up=(1, 0, 0))
        for i in (-1, 1):
            bar(M, (i*1.2, j*.42, H+.25), (i*.1, j*.42, H+1.35), .16, .20, R, up=(0, 1, 0))
    c = np.array([0, 0, H+1.75])
    hoist.wheel(M, c, (0, 1, 0), wheel, RUST_WOOD, "edge" if "edge" in RUST_WOOD.rows else "bar", deep=.16, wide=.16, spokes=8, spoke=.08, hub=(.17, .5), n=20)
    craft.pin(M, c-(0, .7, 0), c+(0, .7, 0), .07, RUST, "worn")
    rope = [c+(wheel*.98*math.cos(a), 0, wheel*.98*math.sin(a)) for a in np.linspace(math.pi, .35, 12)]
    craft.rope(M, [(-wheel*.98, 0, 1.6), *rope, (foot*.5+1.8, 0, 1.4)], .035, REED, sides=5)
    return M


def trunk(h=9., r=2.4, seed=1, door=0., windows=(), wall=.34, tris=5200, inside=False, room=None, thin=1., boughs=3):
    """A trunk of black glass, hollow, open at the top, bark printed on its inner face; its foot spreads into the roots it filled. door: the way its door looks (radians), or None.
    windows: (angle, height, size). inside: the hollow alone, its floors at 0 and at `room` metres. Returns (H, V)."""
    from lite.hollow import Hollow, Rock, noise
    H = Hollow((-r*2.2-.4, -r*2.2-.4, -1.0), (r*2.2+.4, r*2.2+.4, h+.7), Rock.soft(seed=seed, out=.05, join=0., rough=.04, sway=.1), h=.11 if r < 3 else .13)
    P = H.P
    x, y, z = P[..., 0], P[..., 1], P[..., 2]
    lean = .16*np.sin(z*.22+seed)
    x, y = x-lean, y-.12*np.cos(z*.19+seed)+.12
    a, d = np.arctan2(y, x), np.hypot(x, y)
    n = 9+seed % 4
    fl = np.exp(-np.clip(z+.2, 0, None)/(1.1 if inside else 1.5))
    ridge = np.abs(np.sin(a*n/2+.7*np.sin(z*.5+seed)+seed))**.7
    slim = 1-.018*z if inside else 1.10-.46*np.clip(z/h, 0, 1)**.8
    out = r*slim*(1+.05*np.sin(2*a+seed)+.03*np.sin(z*.7+3*a))+.20*ridge+fl*(.35+1.7*np.abs(np.sin(a*2.5+seed))**4)*r*.6
    top = h*(1-.22*np.abs(np.sin(a*1.5+seed))**.7-.10*np.abs(np.sin(a*5.3+seed)))+.16*noise(P, seed, .7, 2)
    inn = r*slim*(1+.05*np.sin(2*a+seed))-wall+.05*np.abs(np.sin(a*17+2*np.sin(z*1.1)))
    if inside:                                                        # the bark's print, as deep as a hand: ribs that part and meet
        inn = inn-.24*np.abs(np.sin(a*6.5+.8*np.sin(z*.55+1.)+seed))**.55-.09*np.abs(np.sin(a*15+1.6*np.sin(z*.9+2.)))**.8+.10
    shell = np.maximum.reduce([d-out, inn-d, z-top])
    for i in range(0 if inside else boughs):                          # what is left of its boughs, broken off short, filled with glass like the rest
        w, q = seed*1.3+i*2.3, h*(.52+.13*i)
        c, o = np.array([math.cos(w), math.sin(w), 0]), r*np.interp(q/h, [0, 1], [1.10, .64])
        A, B = c*(o-.25)+Z*q, c*(o+.9+.35*i)+Z*(q+.75+.3*(i % 2))
        t_ = np.clip(((np.stack([x, y, z], -1)-A)@(B-A))/((B-A)@(B-A)), 0, 1)
        shell = np.minimum(shell, np.linalg.norm(np.stack([x, y, z], -1)-A-t_[..., None]*(B-A), axis=-1)-(.34-.24*t_)*(r/2.2)-.04*np.sin(z*9))
    for w, q, k in ([(door, 1.08, (.62, 1.16))] if door is not None else [])+[(w, q, (k, k*1.3)) for w, q, k in windows]:
        u = (np.cos(a)*math.cos(w)+np.sin(a)*math.sin(w)) > 0
        s = d*np.sin(a-w)
        hole = 1-np.sqrt((s/k[0])**2+((z-q)/k[1])**2)
        shell = np.where(u, np.maximum(shell, hole*min(k)), shell)
    H.F = (-shell).astype("f4")
    H.up = np.abs(z).astype("f4")
    if not inside:
        H.F = np.where((z < -.75), np.maximum(H.F, .1), H.F).astype("f4")
    return H, H.cut(tris, thin=0, soften=.5)


def glass_colour(V, warm=0., low=.35):
    """Black glass: dull red where it is thin and where the ground is hot."""
    t = V.tone(low=low)
    c = t[:, None]*np.array([1., .96, .98])*1.15
    k = ease(1.6-V.V[:, 2], 0, 1.6)*warm
    return np.clip(c*1.25+k[:, None]*np.array([.16, .02, .0]), 0, 1.5)


def slab(M, at, yaw, L, deep, R, legs=.62):
    """A wreck's plank laid level on two short posts: what stands on it stands on wood. Its top is at `at`."""
    c, s_ = math.cos(yaw), math.sin(yaw)
    w = lambda x, y, z: (at[0]+x*c-y*s_, at[1]+x*s_+y*c, at[2]+z)
    for y in (-deep/4, deep/4):
        bar(M, w(-L/2, y, -.035), w(L/2+R.uniform(-.06, .06), y, -.035), deep/2-.015, .065, R, BLEACHED)
    for x in (-L*.36, L*.36):
        bar(M, w(x, -deep*.42, -.11), w(x, deep*.42, -.11), .09, .09, R, BLEACHED)
        for y in (-deep*.30, deep*.30):
            bar(M, w(x, y, -.08), w(x*1.06, y*1.1, -legs), .09, .10, R, BLEACHED, up=(c, s_, 0))
    M.solid((at[0], at[1], at[2]-.06), (L, deep, .12), yaw)


def wallshelf(M, at, yaw, L, R, deep=.26, stock=CHARRED, pegs=2):
    """A plank on pegs driven into a wall that no carpenter squared: glass, rock, clay. Its top is at `at`; it looks along +y before yaw."""
    c, s = math.cos(yaw), math.sin(yaw)
    w = lambda x, y, z: (at[0]+x*c-y*s, at[1]+x*s+y*c, at[2]+z)
    bar(M, w(-L/2, 0, -.022), w(L/2, 0, -.022+R.uniform(-.012, .012)), deep, .044, R, stock)
    for i in range(pegs):
        x = L*((i+.5)/pegs-.5)*1.25
        craft.turned(M, w(x, -deep*1.3, -.085), (-s, c, .06), [(0, .028), (deep*1.7, .024)], stock, "beam0", sides=6)
        craft.bind(M, w(x, deep*.18, -.05), (-s, c, 0), .034, 3, REED, rope=.010, sides=6)


def shards(M, spots, R, mat=GLASS, size=(.02, .09)):
    """Chips on a floor where stone or glass is worked: spots of (x, y, z)."""
    for x, y, z in spots:
        a, L = R.uniform(0, 6.28), R.uniform(*size)
        P = [np.array([x+L*q*math.cos(a+k), y+L*q*math.sin(a+k), z+.004+h]) for k, q, h in ((0, 1., 0), (2.3+R.uniform(-.4, .4), .7, 0), (4.1, .8, L*.3*R.random()))]
        M.tris(mat, [P if np.cross(P[1]-P[0], P[2]-P[0])[2] > 0 else P[::-1]], [[(R.random(), R.random()), (.1, .3), (.3, .2)]], R.uniform(.7, 1.2))


def stump(M, at, r, h, R):
    """A tree the fire left: a charred stump, split and hollow at its head."""
    x, y, z = at
    A = np.linspace(0, math.tau, 15)
    k = h/.26                                                          # the foot of a burnt trunk, broken off
    g.made(M, "bole", (x, y, z-.05), R.uniform(0, 6.28), k, r*.92/h, R.uniform(.55, .8), solid=False, below=.24)
    w = r*.8
    M.poly(CHAR, [(x+w*math.cos(a), y+w*math.sin(a), z+h*.62) for a in A[:-1]], None, .22)
    M.hull([(x+r*math.cos(a), y+r*math.sin(a), z+q) for a in A[:-1:2] for q in (0, h*.7)])


def kiln(r=1.5, h=2.4, seed="kiln", mouth=.46):
    """The fire that is never let go out: a beehive of baked clay and slag, belted with mine iron, its mouth to -y. Returns (mesh, where its bed is, how wide)."""
    R, M = rand(seed), mesh.Mesh()
    prof = [(1.12, -.2), (1.10, .25), (1.04, .7), (.93, 1.15), (.74, 1.6), (.52, 1.95), (.40, 2.15), (.42, 2.5), (.47, 2.75), (.40, 2.80), (.30, 2.6)]
    n = 22
    A = [(-math.pi/2+math.tau*i/n) for i in range(n+1)]
    m = mouth/r
    G = np.array([[(r*q*(1+.03*math.sin(a*3+z*2))*math.cos(a), r*q*(1+.03*math.sin(a*3+z*2))*math.sin(a), z*h/2.4) for a in A] for q, z in prof])
    gap = lambda i, j: abs(((j+.5)/n+.5) % 1-.5)*math.tau < m*1.25 and 1 <= i <= 2
    for i in range(len(prof)-1):
        for j in range(n):
            if gap(i, j):
                continue
            q = [G[i, j], G[i, j+1], G[i+1, j+1], G[i+1, j]]
            c = np.clip(1.25-.30*i/4, .55, 1.3)*(1+.12*math.sin(j*2.7+i))
            M.quad(ASH, *q, [((j+k)/n*3, z) for k, z in ((0, i*.18), (1, i*.18), (1, i*.18+.18), (0, i*.18+.18))], np.array([1.25, .92, .78])*c)
    y = -r*1.10
    for k in (-1, 1):                                                  # the mouth, lined with rail
        bar(M, (k*(mouth+.10), y-.06, 0), (k*(mouth+.10), y+.02, .98), .20, .30, R, CHARRED, up=(0, 1, 0))
        M.quad(BURN, *([(k*mouth, y, .02), (k*mouth, y+.8, .02), (k*mouth, y+.8, .95), (k*mouth, y, .95)][::k]), None, .8)
    bar(M, (-mouth-.34, y-.05, 1.08), (mouth+.34, y-.05, 1.08), .34, .22, R, RUST_WOOD)
    M.quad(VEIN, (-mouth, y-.1, .16), (mouth, y-.1, .16), (mouth, y+.85, .20), (-mouth, y+.85, .20), None, 1.2)
    M.quad(VEIN, (-mouth, y+.8, .1), (mouth, y+.8, .1), (mouth, y+.8, 1.), (-mouth, y+.8, 1.), None, 1.2)
    M.quad(BURN, (-mouth, y+.8, .97), (mouth, y+.8, .97), (mouth, y-.05, .97), (-mouth, y-.05, .97), None, .5)
    for q, z in ((1.07, .55), (.86, 1.32)):
        ring = [(r*q*1.02*math.cos(a), r*q*1.02*math.sin(a), z*h/2.4) for a in np.linspace(-math.pi/2+m*1.5, 1.5*math.pi-m*1.5, 25)]
        tube(M, RUST.mat, ring, .035, 5, tile=1.)
    M.lathe(ASH, (0, 0, 0), [(r*1.5, -.1), (r*1.46, .14), (r*1.08, .16)], n=18, col=.7)
    M.hull([(r*1.08*math.cos(a), r*1.08*math.sin(a), z) for a in np.linspace(0, math.tau, 9)[:-1] for z in (-.2, 1.2)])
    M.hull([(r*.6*math.cos(a), r*.6*math.sin(a), z) for a in np.linspace(0, math.tau, 9)[:-1] for z in (1., h*1.1)])
    return M, (0, y+.35, .2), mouth*1.7


def lamppost(M, at, R, h=2.7, stock=CHARRED, way=0.):
    """A post let into the ground with an arm for a lantern. Returns where the lantern hangs."""
    x, y, z = at
    c = np.array([math.cos(way), math.sin(way), 0.])
    bar(M, (x, y, z-.6), (x+.04, y, z+h), .15, .15, R, stock, up=(0, 1, 0))
    a = np.array([x+.03, y, z+h-.18])
    bar(M, a-c*.15, a+c*.75, .09, .10, R, stock)
    bar(M, a+c*.45-Z*.03, a+c*.04-Z*.45, .06, .07, R, stock)
    craft.bind(M, a-Z*.02, Z, .10, 4, REED, sides=7)
    M.solid((x, y, z+h/2), (.2, .2, h))
    return a+c*.62-Z*.30


def shade(M, k, only=None):
    """The same mesh with its colours multiplied: a room's old wood is darker and warmer than a cliff's. only: these sheets."""
    N = mesh.Mesh()
    for m, (P, UV, C, Nn) in M.merged().items():
        N.tris(m, P, UV, np.clip(C*(np.asarray(k, float) if only is None or m in only else 1.), 0, 1), Nn)
    N.boxes, N.hulls = list(M.boxes), list(M.hulls)
    for a in ("door", "top", "L"):
        if hasattr(M, a):
            setattr(N, a, getattr(M, a))
    return N


def portal(w=2.2, h=2.5, seed="portal", deep=1.6):
    """An old mine mouth kept as a shrine: two burnt sets, iron hung from the cap on chains, hand-prints of red clay on the posts, a rail for what is laid there. The way in lies along +y."""
    R, M = rand(seed), mesh.Mesh()
    N = mesh.Mesh()
    for x in (0., deep):
        frame_set(N, x, w, h, R, splay=.18)
    for j in range(8):
        y = -w/2-.3+(w+.6)*j/7
        works.pole(N, (-.45, y, h+.36), (deep+.3, y, h+.36), .08, CHARRED, sides=6, seed=j)
    M.add(N, yaw=math.pi/2)
    for i, x in enumerate(np.linspace(-w/2+.1, w/2-.1, 7)):
        L = R.uniform(.25, .75)
        craft.chain(M, [(x, -.12, h+.02), (x, -.12, h-L)], RUST, "bar", link=.075, bar=.009)
        a = np.array([x, -.12, h-L])
        if i % 3 == 0:
            hoist.ring(M, a-(0, 0, .12), (0, 1, 0), .13, .03, .03, RUST, "bar", n=10)
        elif i % 3 == 1:
            craft.member(M, a, a-(0, .02, .34), .05, .03, RUST, "bar", seed=i)
        else:
            M.lathe(BRONZE.mat, a-(0, 0, .16), [(.075, 0), (.07, .05), (.045, .12), (.015, .16)], n=9)
    for k in (-1, 1):
        for i in range(6):
            p = np.array([k*(w/2+.16)-k*.02, -.155, .5+i*.27+R.uniform(-.05, .05)])
            A = np.linspace(0, math.tau, 8)
            hand = [p+np.array([.055*math.cos(a), 0, .065*math.sin(a)]) for a in A[:-1]]
            M.poly(ASH, hand, None, np.array([1.5, .42, .26]))
    return M


def rail(L=8., seed="rail"):
    """Old rail on burnt sleepers, along x."""
    R, M = rand(seed), mesh.Mesh()
    for i in range(int(L/.75)+1):
        bar(M, (i*.75, -.62+R.uniform(-.06, .06), .03), (i*.75+R.uniform(-.06, .06), .62, .03), .19, .11, R)
    for k in (-.38, .38):
        craft.member(M, (-.1, k, .14), (L+.1, k, .14), .06, .10, RUST, "bar", seed=1)
    M.solid((L/2, 0, .04), (L+.2, 1.3, .1))
    return M


def ore_cart(seed="cart", full="slag"):
    """An iron-bound cart off the old rails, along x, with slag in it or people's things."""
    R, M = rand(seed), mesh.Mesh()
    for k in (-1, 1):
        for i, z in enumerate((.42, .66, .90)):
            bar(M, (-.72-.03*i, k*(.42+.05*i), z), (.72+.03*i, k*(.42+.05*i), z), .05, .235, R)
            bar(M, (k*(.70+.03*i), -.42-.05*i, z), (k*(.70+.03*i), .42+.05*i, z), .05, .235, R)
        for x in (-.45, .45):
            hoist.wheel(M, (x, k*.38, .18), (0, 1, 0), .18, RUST_WOOD, "bar", deep=.05, wide=.05, spokes=5, spoke=.035, hub=(.05, .08), n=10)
        for x in (-.74, .74):
            ironwork.strap(M, (x*.985, k*.49, .32), (x*1.03, k*.56, 1.02), (0, k, .0), .07, .07, RUST)
    for x in (-.45, .45):
        craft.pin(M, (x, -.5, .18), (x, .5, .18), .03, RUST, "worn")
    deck(M, -.72, -.44, .72, .44, .34, CHARRED, R, "x", .22, .04, solid=False)
    if full:
        g.stones(M, [(R.uniform(-.55, .55), R.uniform(-.34, .34), .74+.12*R.random(), R.uniform(.22, .42)) for _ in range(16)], R, BURN, 1.2)
        g.stones(M, [(R.uniform(-.5, .5), R.uniform(-.3, .3), .88, R.uniform(.12, .2)) for _ in range(6)], R, GLASS, 1.2)
    M.solid((0, 0, .55), (1.6, 1.15, 1.1))
    return M


def slagheap(r=2.6, h=1.3, seed="slag", n=90):
    """Slag tipped in a heap: black lumps and broken glass, larger at its foot."""
    R, M = rand(seed), mesh.Mesh()
    Q = g.made(M, "rubble", (0, 0, -.1), 0., h, 1., (.46, .46, .52), solid=False)
    w = np.percentile(np.hypot(Q[..., 0], Q[..., 1]), 96)
    S = [(q*math.cos(a), q*math.sin(a)*.9, max(-.08, h*.5*(1-q/r)-.1), R.uniform(.16, .5)) for q, a in ((R.uniform(.45, 1.15)*max(w, r*.8), R.uniform(0, 6.28)) for _ in range(n//2))]
    g.stones(M, S[::2], R, GLASS, 1.15)
    g.stones(M, S[1::2], R, BURN, .7)
    shards(M, [(1.2*x, 1.2*y, 0.) for x, y, *_ in S], R)
    M.hull([(w*.5*math.cos(a), w*.5*math.sin(a), z) for a in np.linspace(0, math.tau, 13)[:-1] for z in (0, h*.5)])
    return M


# ================================================================ Spray-Folk
def _valve(w, long, deep, n=26, k=9):
    """One half of a clam as a surface: along its ribs from the hinge at (0, 0, 0) toward -y, bulging up. (points [k, n, 3], ridge 0..1)."""
    A = np.linspace(-1.28, 1.28, n)
    T = np.linspace(.02, 1, k)
    ribs = (.5+.5*np.cos(np.linspace(-1, 1, n)*math.pi*(n-1)/6))**.5
    P = np.zeros((k, n, 3))
    for i, t in enumerate(T):
        for j, a in enumerate(A):
            r = t*(1+.055*(ribs[j]-.5)*2*t)
            P[i, j] = (w/2*r*math.sin(a)/math.sin(1.28)*(1.0-.10*(1-t)), -long*r*math.cos(a*.93)**.62, deep*(math.sin(math.pi*min(1, t*.80+.02))**.8*math.cos(a*.78)*1.0+.06*ribs[j]*t))
    return P, ribs


def clam(w=6., gape=.13, seed="clam", door=0., head=1.75, inside=False, front=True):
    """A giant clam stood open on its hinge as a house: the lower valve a dish under a floor of boards, the upper a ribbed roof, a wall of wreck boards and woven reed set back under its lip.
    The hinge is at the back, against the cliff; it opens to -y. w: 4, 6 or 8 metres. gape: how steeply the roof rises to its lip. door: where its door is along the front. The floor's top is at 0."""
    from scipy.interpolate import LinearNDInterpolator
    R, M = rand(seed), mesh.Mesh()
    L = w*.90
    P, ribs = _valve(w, L, w*.30, 49, 9)
    k, n = P.shape[:2]
    lips = []
    def lay(Q, up, tilt, at, thick, faces):
        c, s_ = math.cos(tilt), math.sin(tilt)
        T = np.array([[1, 0, 0], [0, c, -s_], [0, s_, c]])
        nrm = unit(np.cross(np.gradient(Q, axis=1), np.gradient(Q, axis=0)))
        nrm = nrm*(1 if nrm[..., 2].mean() > 0 else -1)
        G2 = []
        for off, (v0, v1), sg in ((0., (.01, .49), up), (-thick, (.51, .99), -up)):
            G = (Q+nrm*off)*(1, 1, up)@T.T+np.asarray(at, float)
            G2.append(G)
            if (off == 0) and not faces[0] or (off != 0) and not faces[1]:
                continue
            o = np.cross(G[4, n//2+1]-G[4, n//2], G[5, n//2]-G[4, n//2])@(T@np.array([0, 0, sg]))
            t = np.linspace(0, 1, k)[:, None]
            col = (.66+.42*t)*(.74+.34*ribs[None]) if off == 0 else ((1.12-.10*t)*(.90+.12*ribs[None]) if not inside else (.42+.34*t)*(.50+.55*ribs[None]))
            UV = np.array([[(j/(n-1)*2.4*w/6, 1-(v0+(v1-v0)*i/(k-1))) for j in range(n)] for i in range(k)])
            M.grid(SHELL, G, UV, np.repeat(col[..., None], 3, 2), True, flip=o < 0)
        a, b = G2
        for j in range(n-1):                                          # the lip: its own thickness, scalloped
            q = [a[-1, j], a[-1, j+1], b[-1, j+1], b[-1, j]]
            f = np.cross(q[1]-q[0], q[3]-q[0])@(a[-1, j]-a[-3, j]) < 0
            M.quad(SHELL, *(q[::-1] if f else q), [(j*.1, .46), (j*.1+.1, .46), (j*.1+.1, .42), (j*.1, .42)], 1.1)
        return G2
    top = lay(P*(1.20, 1.16, 1.), 1, -gape, (0, .1, head), .09*w/6+.03, (not inside, True)) if not inside else None
    if inside:                                                         # what she sees over her head: the real thing, its flutes as deep as an arm
        A_, F_ = np.linspace(-1.75, 1.75, 12*7+1), np.array([.03, .12, .22, .33, .45, .57, .69, .80, .90, 1.])
        flute = np.abs(np.cos((A_+1.75)/3.5*12*math.pi))**.75                                       # 1 on a crest, 0 in the groove between two: crests hang down
        f_, w_ = F_[:, None], w/8
        lip = 1+.05*flute*(f_ > .85)
        G = np.stack([np.sin(A_)*f_**.92*5.5*w_*lip, 1.9*w_-f_*9.*w_*(.40+.60*np.cos(A_))*lip, head-.05+2.25*w_*np.sin(math.pi*(.13+.75*f_))*(.72+.28*np.cos(A_))-(.50*flute-.14)*f_**.8*w_], -1)
        band = .86+.14*np.sin(f_*23+.8*np.sin(A_*7))
        c_ = np.stack([.30+.70*flute**.7, .22+.76*flute**.7, .22+.76*flute**.7], -1)*band[..., None]*(1-.35*(1-f_))[..., None]
        UV = np.stack([np.broadcast_to(A_*1.3, G.shape[:2]), np.broadcast_to(1-(.52+.46*f_), G.shape[:2])], -1)
        M.grid(SHELL, G, UV, np.clip(c_, 0, 1), True, flip=np.cross(G[5, 43]-G[5, 42], G[6, 42]-G[5, 42])[2] > 0)
        down_ = G.reshape(-1, 3)
        top = (None, down_)
    if not inside:
        lay(P*(1.02, 1.02, .55), -1, .0, (0, 0, -.12), .10*w/6, (True, True))
    roof_ = LinearNDInterpolator(top[1].reshape(-1, 3)[:, :2]+np.random.default_rng(3).uniform(-1e-4, 1e-4, (top[1].size//3, 2)), top[1].reshape(-1, 3)[:, 2])
    under = lambda x, y: float(np.nan_to_num(roof_(x, y), nan=head))
    rim = lambda q: np.column_stack((P[-1, :, 0]*q, (P[-1, :, 1]+L*.42)*q-L*.42))
    y = -L*.95
    half = lambda y: float(np.interp(y, rim(.97)[:n//2+1][:, 1][::-1], np.abs(rim(.97)[:n//2+1][:, 0])[::-1])) if y < rim(.97)[0, 1] else abs(rim(.97)[0, 0])
    while y < -.05:
        h = half(y)
        if h > .3:
            bar(M, (-h+R.uniform(-.04, .04), y, -.03), (h, y, -.03), .235, .05, R, BLEACHED)
        y += .25
    M.hull([(x, y, z) for x, y in [*rim(.95)[::3], (rim(.95)[0, 0]*.92, -.05), (rim(.95)[-1, 0]*.92, -.05)] for z in (-.3, 0.)])
    q = rim(.80)
    W = smooth(np.column_stack((np.concatenate(([(q[0, 0]*.80, -.12), (q[0, 0]*.97, q[0, 1]*.5)], q[::4], [(q[-1, 0]*.97, q[-1, 1]*.5), (q[-1, 0]*.80, -.12)])), np.zeros(4+len(q[::4])))), 70)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(W, axis=0), axis=1))]
    at = lambda q: np.array([np.interp(q, d, W[:, 0]), np.interp(q, d, W[:, 1]), 0.])
    N = int(d[-1]/.62)
    st = d[-1]/N
    mid = d[np.argmin(np.where(W[:, 1] < -L*.4, np.abs(W[:, 0]-door), 9.))]
    for i in range(N) if front else ():
        a, b = at(i*st), at((i+1)*st)
        c = at((i+.5)*st)
        h = min(under(*a[:2]), under(*b[:2]))+.03
        o = unit(np.cross(b-a, Z))
        if abs(i*st-mid) > .74:
            bar(M, a-Z*.05, a+Z*(under(*a[:2])+.04), .10, .12, R, BLEACHED, up=tuple(o))
        if abs((i+.5)*st-mid) < .72:
            continue
        kind = ("board", "reed", "board", "light", "reed")[i % 5]
        if kind == "reed":
            cover.reed_wall(M, tuple(a[:2]), tuple(b[:2]), 0., h, REED, col=.95, seed=i, ragged=.0)
            bar(M, a+Z*1.1+o*.05, b+Z*1.1+o*.05, .05, .10, R, BLEACHED)
        else:
            z = 0.
            while z < h-.05:
                t = min(R.uniform(.19, .27), h-z)
                if not (kind == "light" and .95 < z+t/2 < 1.75):
                    bar(M, a+Z*(z+t/2)-(b-a)*R.uniform(0, .1), b+Z*(z+t/2)+(b-a)*R.uniform(0, .1), .045, t-.01, R, PAINTED if R.random() < .42 else BLEACHED)
                z += t
            if kind == "light":
                q = (a, b) if np.cross(b-a, Z)@(c+np.array([0, L*.42, 0])) > 0 else (b, a)
                pane(M, q[0]+Z*.93, q[1]+Z*.93, .84, R, 1 if not inside else -1, "lamp" if not inside else "sea")
        M.hull([p+o*e+Z*z for p in (a, b) for e in (-.1, .1) for z in (0, h)])
    if inside:                                                        # nothing shows between the boards but dark, and the gable over the rock is boarded up
        for i in range(N):
            if abs((i+.5)*st-mid) >= .72:
                a, b = at(i*st)*1.02, at((i+1)*st)*1.02
                q = [a, b, b+Z*(under(*at((i+1)*st)[:2])+.1), a+Z*(under(*at(i*st)[:2])+.1)]
                M.quad(DRIFT, *(q if np.cross(b-a, Z)@(a+np.array([0, L*.42, 0])) < 0 else q[::-1]), [(0, .6)]*4, .16)
        E, Y_ = top[1].reshape(-1, 3), np.arange(.45, -w*.62, -.35)    # boards over the two corners that the shell leaves open at its hinge
        for k_ in (-1, 1):
            S = []
            for y_ in Y_:
                near = E[(np.abs(E[:, 1]-y_) < .35) & (E[:, 0]*k_ > -.1)]
                j = np.abs(near[:, 0]).argmax() if len(near) else None
                x_, z_ = (abs(near[j, 0]), near[j, 2]) if j is not None else (0., head)
                S.append([(k_*min(max(0., x_-.3), w*.6), y_, z_+.10), (k_*w*.62, y_, max(z_+.02, head+.25))])
            G = np.array(S)
            r0_, r1_ = BLEACHED.rows["board1"]
            for i in range(len(G)-1):
                q = [G[i, 0], G[i, 1], G[i+1, 1], G[i+1, 0]]
                M.quad(DRIFT, *(q if np.cross(q[1]-q[0], q[3]-q[0])[2] < 0 else q[::-1]), [(i*.31, 1-r0_), (i*.31+.8, 1-r0_), (i*.31+.8, 1-r1_), (i*.31, 1-r1_)], .55)
    if front:
        f = at(mid)
        t = unit(at(mid+.3)-at(mid-.3))
        yaw = math.atan2(t[1], t[0])
        for q in (-1, 1):
            p = f+t*q*.70
            bar(M, p-Z*.05, p+Z*2.2, .13, .16, R, BLEACHED, up=tuple(np.cross(t, Z)))
        bar(M, f-t*.86+Z*2.2, f+t*.86+Z*2.2, .16, .17, R, BLEACHED)
        for q in np.arange(-.6, .61, .24):
            p = f+t*q
            bar(M, p+Z*2.25, p+Z*(under(*p[:2])+.03), .235, .045, R, BLEACHED, up=tuple(np.cross(t, Z)))
        M.door = (*f[:2], 0., yaw)
    for i in range(0, k-3, 3) if not inside else ():
        for j in range(0, n-6, 6):
            M.hull([p for a in (i, min(i+3, k-1)) for e in (j, j+6) for p in (top[0][a, e], top[1][a, e])])
    M.top, M.L, M.under = top, L, None
    return M


def hull(L=6.4, b=4.2, d=3.0, kind="stern", seed="hull", inside=False, windows=3):
    """The end of a wrecked ship as a house: ribs, planks a hand's breadth out from one another, a deck for a roof. Its cut end, at y = 0, is closed with boards and has the door;
    the stern's windows, or the bow's stem, look to -y. Its floor is at z = 0; its keel hangs under it."""
    R, M = rand(seed), mesh.Mesh()
    n, k = 9, 10                                                     # stations along, strakes up each side
    Y = np.linspace(0, -L, n)
    def rib(t):
        """Half outline at a station: from the keel up to the rail. t 0 the cut end, 1 the far one."""
        q = np.linspace(0, 1, k+1)
        if kind == "bow":
            f = (1-t**2.4)**.7
            wide = b/2*f*(.18+.82*np.sin(q*math.pi/2)**.62)
            z = -1.15+.45*t**3+(d+1.15+.9*t**2)*q
        else:
            f = 1-.24*t**1.6
            wide = b/2*f*(.10+.90*np.sin(q*math.pi/2)**(.36-.04*t))*(1-.13*np.clip(q-.72, 0, 1)/.28)
            z = -1.15+1.0*t**1.5+(d+1.15-1.0*t**1.5+.7*t**1.5)*q
        return np.column_stack((wide, z))
    S = [rib(-y/L) for y in Y]
    main, trim = R.sample(range(4), 2)                                # what colours she wore: her upper strakes and the one under her rail
    for s in (-1, 1):
        for j in range(k):
            own = f"board{trim}" if j == k-2 else f"board{main}" if k-6 <= j < k-2 else ""
            for i in range(0, n-1, 2):
                e = min(i+2, n-1)
                if not inside and R.random() < .04:                   # a plank the sea kept
                    continue
                off, c = R.uniform(-.012, .018), R.uniform(.72, 1.12)
                worn = own and R.random() < .78
                row, sheet = (own, PAINTED.mat) if worn else (f"board{R.randrange(4)}", DRIFT)
                v0, v1 = BLEACHED.rows[row]
                G = np.array([[(s*(S[q][r, 0]+off+(.02 if r == j else 0)), Y[q], S[q][r, 1]) for q in range(i, e+1)] for r in (j, j+1)])
                U = np.array([[(Y[q]/BLEACHED.metres+R.random()*0+j*.37+i*.21, 1-v) for q in range(i, e+1)] for v in (v1, v0)])
                M.grid(sheet, G, U, min(c, 1.), False, flip=np.cross(G[0, 1]-G[0, 0], G[1, 0]-G[0, 0])@np.array([s, 0, .1])*(-1 if inside else 1) < 0)
                if not inside:
                    Gi = G-np.array([s*.05, 0, 0])
                    M.grid(DRIFT, Gi, U, c*.6, False, flip=np.cross(G[0, 1]-G[0, 0], G[1, 0]-G[0, 0])@np.array([s, 0, .1]) > 0)
        for i in range(0, n, 1 if inside else 2):
            P = np.array([(s*(w-.10), Y[i]+.01, z) for w, z in S[i]])
            for a, e in zip(P[1:-1:3], P[4::3]) if not inside else zip(P[3:-1:3], P[6::3]):
                bar(M, a, e, .13, .16, R, BLEACHED, up=(0, 1, 0))
            if inside:
                bar(M, P[3], P[-1], .14, .17, R, BLEACHED, up=(0, 1, 0))
        for z_ in (.45, .97):                                        # wales and the rail
            r = int(z_*k)
            P = [(s*(S[i][r, 0]+.05), Y[i], S[i][r, 1]) for i in range(0, n, 2)]
            for a, e in zip(P[:-1], P[1:]):
                bar(M, a, e, .12, .17, R, BLEACHED)
        M.hull([(s*(S[i][r, 0]+o), Y[i], S[i][r, 1]) for i in (0, n//2) for r in (4, k) for o in (-.1, .15)])
        M.hull([(s*(S[i][r, 0]+o), Y[i], S[i][r, 1]) for i in (n//2, n-1) for r in (4, k) for o in (-.1, .15)])
    # floor and roof deck
    w0, w1 = np.interp(0, S[0][:, 1], S[0][:, 0]), np.interp(0, S[-1][:, 1], S[-1][:, 0])
    y = -.1
    while y > -L+.15:
        t = -y/L
        half = np.interp(0., rib(t)[:, 1], rib(t)[:, 0])-.06
        up = np.interp(d, rib(t)[:, 1], rib(t)[:, 0])
        if half > .25:
            bar(M, (-half, y, -.03), (half, y, -.03), .235, .05, R, BLEACHED)
        if up > .2:
            bar(M, (-up-.12, y, d+.06+.7*t**2*0), (up+.12, y, d+.06), .235, .06, R, BLEACHED)
        y -= .25
    for t in (.2, .5, .8):                                            # deck beams
        q = np.interp(d, rib(t)[:, 1], rib(t)[:, 0])
        bar(M, (-q, -L*t, d-.10), (q, -L*t, d-.10), .20, .22, R, BLEACHED)
    M.hull([(s*q, y, -z) for y, q in ((0, w0), (-L*.96, max(w1, .3))) for s in (-1, 1) for z in (0.02, .3)])
    q0, q1 = np.interp(d, S[0][:, 1], S[0][:, 0]), max(.3, np.interp(d, S[-1][:, 1], S[-1][:, 0]))
    M.hull([(s*q, y, d+z) for y, q in ((0, q0), (-L*.96, q1)) for s in (-1, 1) for z in (-.1, .1)])
    # the cut end: boards, a door
    e = S[0]
    x = -b/2
    while x < b/2-.02:
        t = R.uniform(.2, .3)
        c = x+t/2
        lo, hi = np.interp(abs(c), e[:, 0], e[:, 1]) if abs(c) > e[0, 0] else -1.0, d+.05
        lo = max(lo, -.02) if inside else max(lo, -.5)
        if abs(c) < .62:
            bar(M, (c, 0, 2.15), (c, 0, hi), t-.012, .05, R, BLEACHED, up=(0, 1, 0))
        elif abs(c) < b/2-.04 and hi > lo:
            bar(M, (c, 0, lo), (c, 0, hi), t-.012, .05, R, BLEACHED, up=(0, 1, 0))
        x += t
    for s in (-1, 1):
        bar(M, (s*.68, 0, -.05), (s*.68, 0, 2.2), .13, .15, R, BLEACHED, up=(0, 1, 0))
        M.solid((s*(b/4+.3), 0, d/2), (b/2-.7, .12, d))
    bar(M, (-.8, 0, 2.2), (.8, 0, 2.2), .16, .17, R, BLEACHED)
    if inside:
        for y_, k_ in ((.07, 1), (-L-.07, -1)):
            q = [(-b/2-.3, y_, -.4), (b/2+.3, y_, -.4), (b/2+.3, y_, d+.4), (-b/2-.3, y_, d+.4)]
            M.quad(DRIFT, *(q if k_ > 0 else q[::-1]), [(0, .6)]*4, .12)
    if kind == "stern":                                               # the transom with its windows, a carved rail, a rudder post
        f = S[-1]
        W = lambda z: np.interp(z, f[:, 1], f[:, 0])
        z = f[1, 1]
        while z < f[-1, 1]:
            t = R.uniform(.20, .27)
            q = W(z+t/2)
            gaps = [(-q, q)]
            if .95 < z+t/2 < 1.95 and windows:
                ww = 1.7*q/windows*.62
                C = [(i-(windows-1)/2)*1.7*q/windows for i in range(windows)]
                gaps, a = [], -q
                for c in C:
                    gaps.append((a, c-ww/2))
                    a = c+ww/2
                gaps.append((a, q))
            for a, e_ in gaps:
                if e_-a > .04:
                    bar(M, (a, -L, z+t/2), (e_, -L, z+t/2), .05, t-.012, R, BLEACHED)
            z += t
        if windows:
            ww = 1.7*W(1.4)/windows*.62
            for i in range(windows):
                c = (i-(windows-1)/2)*1.7*W(1.4)/windows
                for s in (-1, 1):
                    bar(M, (c+s*ww/2, -L-.05, .86), (c+s*ww/2, -L-.05, 2.02), .08, .10, R, BLEACHED, up=(0, 1, 0))
                bar(M, (c-ww/2-.1, -L-.08, .88), (c+ww/2+.1, -L-.08, .88), .16, .08, R, BLEACHED)
                bar(M, (c-ww/2-.1, -L-.07, 2.0), (c+ww/2+.1, -L-.07, 2.0), .13, .09, R, BLEACHED)
                bar(M, (c, -L-.03, .92), (c, -L-.03, 1.98), .035, .035, R, BLEACHED, up=(0, 1, 0))
                bar(M, (c-ww/2, -L-.03, 1.5), (c+ww/2, -L-.03, 1.5), .035, .035, R, BLEACHED)
                if inside:                                            # the sea at dusk, and lead across it in lozenges
                    shine(M, [(c+ww/2, -L-.02, .92), (c-ww/2, -L-.02, .92), (c-ww/2, -L-.02, 1.98), (c+ww/2, -L-.02, 1.98)], "sea")
                    for j in range(-3, 6):
                        for q in (-1, 1):
                            a, e_ = np.array([-ww/2, j*.24]), np.array([ww/2, j*.24+ww*q*1.2])
                            v = np.array([a+(e_-a)*u for u in np.linspace(0, 1, 13)])
                            v = v[(v[:, 1] > 0) & (v[:, 1] < 1.06)]
                            if len(v) > 1:
                                bar(M, (c+v[0, 0], -L+.012, .92+v[0, 1]), (c+v[-1, 0], -L+.012, .92+v[-1, 1]), .014, .012, R, RUST_WOOD)
                else:
                    pane(M, (c-ww/2, -L+.01, .92), (c+ww/2, -L+.01, .92), 1.06, R, out=1)
        for s in (-1, 1):
            bar(M, (s*W(2.8)*.98, -L-.10, d-.2), (s*W(.2)*.96, -L-.08, .1), .16, .20, R, BLEACHED, up=(0, 1, 0))
        bar(M, (-W(d)-.15, -L-.10, d+.12), (W(d)+.15, -L-.10, d+.12), .20, .24, R, BLEACHED)
        bar(M, (0, -L-.10, -.9), (0, -L-.12, .7), .16, .22, R, BLEACHED, up=(0, 1, 0))
        M.solid((0, -L, d/2), (W(1.5)*2, .14, d))
    else:
        P = [(0, -L-.02+.3*(1-q)**2, z) for q, z in zip(np.linspace(0, 1, 6), np.linspace(-1., d+1.1, 6))]
        for a, e_ in zip(P[:-1], P[1:]):
            bar(M, a, e_, .20, .30, R, BLEACHED, up=(0, 1, 0))
        bar(M, (0, -L+.6, d+.5), (0, -L-2.2, d+1.5), .20, .20, R, BLEACHED)
    return M


def pane(M, a, b, h, R, out=1, kind="lamp"):
    """A window's light: old ship's glass and shell, lit from within."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    q = [a, b, b+Z*h, a+Z*h]
    shine(M, q if out > 0 else q[::-1], kind)


def prop(M, foot, head, R, r=.13):
    """A mast's length wedged from the rock up under a house, with its lashing and a shoe."""
    works.pole(M, foot, head, r, BLEACHED, sides=8, seed=R.randrange(999))
    d = np.asarray(head, float)-np.asarray(foot, float)
    craft.bind(M, np.asarray(head, float)-d*.06, d, r*.96, 5, REED, sides=8)
    solid_bar(M, foot, head, r*1.6)


def plankwalk(path, wide=1.25, seed="walk", rail="r", props=(), wood=BLEACHED, drop=1.6):
    """Planks from the sea on brackets against a cliff: along points of its middle, level or sloping (over 25 degrees it becomes a stair). rail: "l", "r", "b" or "" for its open side.
    props: which way the cliff lies ("l" or "r"): struts run down to it from the open edge."""
    R, M = rand(seed), mesh.Mesh()
    P = np.asarray(path, float)
    for a, b in zip(P[:-1], P[1:]):
        d = b-a
        flat = np.linalg.norm(d[:2])
        f = d/np.linalg.norm(d)
        s = unit(np.array([-d[1], d[0], 0]))*wide/2
        if abs(d[2]) > .45*flat:
            treads(M, a, b, wide, R, wood, rope=False)
        else:
            for k in (-.62, .62):
                bar(M, a+s*k-Z*.16, b+s*k-Z*.16, .12, .18, R, wood)
            n = max(2, round(np.linalg.norm(d)/.27))
            for i in range(n):
                p = a+d*(i+.5)/n
                j = R.uniform(-.14, .14)
                if R.random() < .035:
                    continue
                q = s*(1+R.uniform(-.03, .16))
                bar(M, p-q+s*j*.4+Z*R.uniform(-.008, .012), p+q+s*j*.4, .245, .05, R, wood, up=np.cross(f, unit(s)) if d[2] == 0 else np.cross(f, unit(s)))
            M.hull([p+s*k-Z*q for p in (a, b) for k in (-1, 1) for q in (0., .2)])
        for k, on in ((1, "l"), (-1, "r")):
            if rail in (on, "b"):
                rails(M, [a+s*k*.95, b+s*k*.95], R, wood, every=1.7)
        if props:
            k = -1 if props == "l" else 1
            for t in np.linspace(.08, .92, max(2, round(flat/2.4))):
                p = a+d*t+s*k*.8-Z*.22
                works.pole(M, p-s*k*1.9*1.0-Z*drop, p, .075, wood, sides=6, seed=R.randrange(999))
                bar(M, p-s*k*2.0, p+s*k*.2, .12, .13, R, wood)
    return M


def earshell(M, at, r, R, face=None):
    """One ear-shell, as long as 2r: a shallow dish cut out in its own shape, rough outside, blue-green within, a row of holes."""
    at = np.asarray(at, float)
    b = R.uniform(0, 6.28) if face is None else face
    o = np.array([math.cos(b), math.sin(b), 0])
    s, u = np.array([-o[1], o[0], 0]), unit(np.array([0, 0, 1.])+o*R.uniform(-.25, .25))
    x, y = (-1., 0., 1.), (-1., -.35, .35, 1.)
    G = np.array([[at+s*r*.78*a+u*r*e+o*r*.34*((a*a+e*e)*.5-.6) for a in x] for e in y])
    c = R.uniform(.8, 1.)
    for sg, u0 in ((1, .5), (-1, 0.)):                                # it opens towards o
        M.grid(EAR, G+o*.003*sg, np.array([[(u0+.25+.25*a*sg, .5-.5*e) for a in x] for e in y]), c, True, flip=np.cross(G[1, 1]-G[1, 0], G[2, 0]-G[1, 0])@o*sg < 0)


def earshells(M, a, b, R, H=None, n=9, long=(1., 2.6), per=6):
    """Cords of ear-shells from a line under a roof, one shell for each of the dead."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    for i in range(n):
        p = a+(b-a)*(i+.5+R.uniform(-.25, .25))/n
        z = H.roof(p) if H is not None else p[2]
        if z is None:
            continue
        L = R.uniform(*long)+(z-p[2])
        tube(M, REED.mat, [(p[0], p[1], z+.05), (p[0], p[1], z-L)], .007, 3, tile=1.)
        for j in range(per):
            q, r = np.array([p[0]+R.uniform(-.03, .03), p[1]+R.uniform(-.03, .03), z-L+j*R.uniform(.24, .34)+.05]), R.uniform(.075, .12)
            if j % 3 == i % 3:                                         # one in three is whole, with its cup and its rolled rim
                g.made(M, "abalone", q-(0, 0, r), R.uniform(0, 6.28), r*2.1, R.uniform(.95, 1.25), R.uniform(.85, 1.), solid=False)
            else:
                earshell(M, q, r, R)


def chartshell(M, at, yaw, R, w=1.7, cradle=True):
    """Half a great clam stood up in a cradle of driftwood, a coast and its shoals inked on the pearl inside it. w: its height. It looks to -y before yaw, leaning back."""
    import types
    import growth as g
    from stock import INK
    Q = g.made(M, "clam", at, yaw, w, solid=False)
    V = types.SimpleNamespace(V=Q.reshape(-1, 3), T=np.arange(Q.shape[0]*3).reshape(-1, 3))
    n = 25
    X, Z_ = np.meshgrid(np.linspace(Q[..., 0].min(), Q[..., 0].max(), n), np.linspace(w*.20, w*.98, n))
    P = np.stack([X, np.full_like(X, 0.), Z_], -1).reshape(-1, 3)
    G = g.onto(V, P, (0, -1., 0), .006, w)
    hit = (np.abs(G[:, 1]+.006) > 1e-6).reshape(n, n)
    G = G.reshape(n, n, 3)
    a, b = math.cos(yaw), math.sin(yaw)
    T = np.array([[a, b, 0], [-b, a, 0], [0, 0, 1]])
    u, v = R.random(), R.random()
    for i in range(n-1):
        for j in range(n-1):
            q = G[i:i+2, j:j+2]
            if hit[i:i+2, j:j+2].all() and np.ptp(q[..., 1]) < w*.07:
                M.quad(INK, *(q[r]@T+np.asarray(at, float) for r in ((0, 0), (0, 1), (1, 1), (1, 0))), [(u+e/n*.9, v+f/n*.9) for e, f in ((j, i), (j+1, i), (j+1, i+1), (j, i+1))], 1.)
    M.solid((at[0], at[1], at[2]+w*.4), (w*.7, .6, w*.8), yaw)


def netswag(M, a, b, drop, R, sag=.35, floats=3, mat=NET, half=(.02, .48), out=(0, 0, 0)):
    """A net hung by its head rope from a to b, its foot gathered and slack; glass floats and corks in it. mat, half: the kelp half of the sheet hangs kelp instead."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = np.linalg.norm(b-a)
    n = max(5, int(L/.3)+1)
    s = unit(np.cross(b-a, Z))
    t = np.linspace(0, 1, n)
    top = a+(b-a)*t[:, None]-Z*(sag*4*t*(1-t))[:, None]
    k = (0., .3, .65, 1.)
    f = np.array([R.uniform(-1, 1) for _ in range(n)])
    G = np.array([[top[i]+(b-a)*(.5-t[i])*.22*q-Z*drop*q*(.75+.5*math.sin(math.pi*t[i]))*(1+.10*f[i]*q)+s*(.10*math.sin(i*1.9)*q+.05*f[i]*q)+np.asarray(out, float)*q for i in range(n)] for q in k])
    u = R.random()
    UV = np.array([[(u+t[i]*L/1.0, 1-(half[0]+(half[1]-half[0])*q*(min(1, drop/.6) if half[0] < .5 else 1))) for i in range(n)] for q in k])
    M.grid(mat, G, UV, R.uniform(.8, 1.), True)
    craft.rope(M, top, .014, REED, sides=4)
    for i in range(floats):
        p = G[2, R.randrange(1, n-1)]+s*.05
        r_ = R.uniform(.06, .11)
        g_ = (np.array([.16, .42, .34]), np.array([.34, .46, .26]), np.array([.55, .34, .16]))[R.randrange(3)]
        tube(M, CRYSTAL, [p+Z*r_*q for q in (-1., -.8, -.3, .3, .8, 1.)], r_*np.array([.05, .6, .95, .95, .6, .05]), 8, col=g_)


def shellstring(M, at, R, n=5, step=.16):
    """Small shells and a cork on a cord, for a door, a lamp or a beam."""
    x, y, z = at
    tube(M, REED.mat, [(x, y, z+.03), (x, y, z-n*step)], .006, 3, tile=1.)
    for i in range(n):
        earshell(M, (x, y, z-.10-i*step), R.uniform(.05, .085), R)


def bunk(L=2.1, w=.98, h=1.36, R=None, seed="bunk", head=2.05):
    """A bunk built against a ship's side over a bed that stands under it: two posts, a carved board, slats, a stuffed mattress and a blanket, a curtain half drawn. Along x, its open side to -y, its middle at 0."""
    R, M = R or rand(seed), mesh.Mesh()
    for q in (-1, 1):
        bar(M, (q*L/2, -w/2, 0), (q*L/2, -w/2, head+.25), .11, .12, R, BLEACHED, up=(0, 1, 0))
        bar(M, (q*L/2, w/2-.05, .3), (q*L/2, w/2-.05, h+.2), .10, .10, R, BLEACHED, up=(0, 1, 0))
        bar(M, (q*L/2, -w/2, h-.05), (q*L/2, w/2, h-.05), .08, .14, R, BLEACHED)
    bar(M, (-L/2-.05, -w/2-.02, h+.10), (L/2+.05, -w/2-.02, h+.10), .05, .34, R, PAINTED)
    for i in range(9):                                                 # a row of waves cut along the board
        x = -L/2+.18+i*(L-.36)/8
        tube(M, DRIFT, [(x+.09*math.cos(a), -w/2-.052, h+.10+.07*math.sin(a)) for a in np.linspace(.2, 3.6, 7)], .010, 3, col=1.)
    deck(M, -L/2+.04, -w/2+.03, L/2-.04, w/2, h, BLEACHED, R, "x", .2, .035)
    A = np.linspace(0, 1, 9)
    G = np.array([[(-L/2+.08+(L-.16)*u, -w/2+.06+(w-.10)*v, h+.02+.15*(min(1, 8*min(u, 1-u)+.05)*min(1, 7*min(v, 1-v)+.05))**.5+.012*math.sin(u*19+v*7)) for u in A] for v in np.linspace(0, 1, 7)])
    M.grid(HIDE, G, np.stack([G[..., 0]/2, G[..., 1]/2], -1), np.array([1., .95, .86]), True, flip=np.cross(G[1, 1]-G[1, 0], G[2, 0]-G[1, 0])[2] < 0)
    B = G[:, 3:]*(1, 1.03, 1)+(0, 0, .022)
    r0, r1 = REED.rows["cane"]
    M.grid(REED.mat, B, np.array([[(j*.25, 1-(r0+.01+(r1-r0-.02)*i/6)) for j in range(B.shape[1])] for i in range(7)]), np.array([.95, .55, .42]), True, flip=np.cross(B[1, 1]-B[1, 0], B[2, 0]-B[1, 0])[2] < 0)
    tube(M, DRIFT, [(-L/2, -w/2-.03, head+.10), (L/2, -w/2-.03, head+.10)], .022, 6)
    hidedrop(M, (-L/2+.05, -w/2-.05, head+.09), (-L/2+.55, -w/2-.05, head+.09), head-.35, 1, R, np.array([.92, .84, .70]), 5)
    for q in (-1, 1):
        M.hull([(q*L/2+dx, -w/2+dy, z) for dx in (-.06, .06) for dy in (-.06, .06) for z in (0, head)])
    M.solid((0, 0, h+.05), (L, w, .22))
    return M


def capstan(seed="capstan"):
    """A ship's capstan pinned to the ground, its bars in it and rope on it."""
    R, M = rand(seed), mesh.Mesh()
    bar(M, (-1., -.35, .1), (1., -.35, .1), .22, .22, R, BLEACHED)
    bar(M, (-1., .35, .1), (1., .35, .1), .22, .22, R, BLEACHED)
    M.lathe(DRIFT, (0, 0, .2), [(.40, 0), (.38, .12), (.24, .2), (.20, .55), (.27, .72), (.36, .78), (.36, 1.0), (.30, 1.05), (.0, 1.06)], n=14, wraps=2)
    for i in range(6):
        a = math.tau*i/6
        bar(M, (.22*math.cos(a), .22*math.sin(a), .45), (.33*math.cos(a), .33*math.sin(a), .92), .06, .09, R, BLEACHED, up=(math.cos(a), math.sin(a), 0))
    for i in range(4):
        a = math.tau*i/4+.3
        bar(M, (.25*math.cos(a), .25*math.sin(a), 1.1), (1.55*math.cos(a), 1.55*math.sin(a), 1.12), .07, .07, R, BLEACHED)
    craft.bind(M, (0, 0, .50), (0, 0, 1), .235, 7, REED, rope=.022, sides=10)
    M.solid((0, 0, .6), (.8, .8, 1.3))
    return M


def anchor(h=1.7):
    """An old ship's anchor, stood on its crown."""
    M = mesh.Mesh()
    craft.turned(M, (0, 0, .1), (0, 0, 1), [(0, .06), (h, .045)], RUST, "bar", sides=7)
    P = [(math.sin(a)*h*.42, 0, .42*h-math.cos(a)*h*.42) for a in np.linspace(-1.25, 1.25, 11)]
    tube(M, RUST.mat, P, [.02, .05, .055, .06, .065, .07, .065, .06, .055, .05, .02], 6, tile=1.)
    for k in (-1, 1):
        hoist.plate(M, np.array(P[0 if k < 0 else -1])+(0, 0, .02), (k*.8, 0, .6), [(-.12, -.12), (.12, -.12), (0, .17)], .03, RUST, "plate")
    craft.member(M, (0, -h*.42, h*.93), (0, h*.42, h*.93), .10, .10, BLEACHED, "beam0")
    hoist.ring(M, (0, 0, h+.20), (0, 1, 0), .13, .03, .03, RUST, "bar", n=12)
    M.solid((0, 0, h/2), (h*.8, .2, h))
    return M


# ================================================================ Sarpa
def roost(r=2.6, seed="roost", inside=False, h=2.5):
    """A Sarpa's house: a nest as big as a hut, woven of poles and sticks about a ring of leaning masts, hides laced round its upper half and drawn in to a hole at the top. The way in is that hole:
    a pole with pegs goes down through it. No door, no window at the ground."""
    R, M = rand(seed), mesh.Mesh()
    n = 11
    prof = lambda t: r*(.84+.42*math.sin(math.pi*(.16+.80*t))-.62*t**2.4)
    A = [math.tau*i/n+R.uniform(-.06, .06) for i in range(n)]
    Zs = np.linspace(-.5, h+1.0, 7)
    for i, a in enumerate(A):                                          # masts that bow out and lean in over the hole
        P = [(prof(max(0, z/(h+1.)))*(1.02 if not inside else .98)*math.cos(a+.10*z), prof(max(0, z/(h+1.)))*(1.02 if not inside else .98)*math.sin(a+.10*z), z) for z in Zs]
        P.append((P[-1][0]*.72+R.uniform(-.2, .2), P[-1][1]*.72+R.uniform(-.2, .2), h+1.0+R.uniform(.5, 1.2)))
        tube(M, DRIFT, smooth(P, 9), np.linspace(.085, .035, 9), 6, col=R.uniform(.75, 1.1))
        if R.random() < .5:
            plumes(M, [P[-1]], R, (.5, .9))
    for i in range(220 if not inside else 150):                        # the weave
        z = R.random()**1.3*h*.62-.25
        a, L = R.uniform(0, 6.28), R.uniform(.7, 1.7)
        q = prof(max(0, z/(h+1.)))*(1.+R.uniform(-.03, .06))
        t = a+math.pi/2+R.uniform(-.22, .22)
        c = np.array([q*math.cos(a), q*math.sin(a), z])
        e = np.array([math.cos(t), math.sin(t), R.uniform(-.25, .3)])*L/2
        o = np.array([math.cos(a), math.sin(a), 0])*L*L/8/q
        tube(M, DRIFT, np.array([c-e-o, c, c+e-o]), R.uniform(.018, .05)*np.array([.8, 1., .6]), 4, col=R.uniform(.5, 1.05))
    B = np.linspace(0, math.tau, 31)                                    # reed packed behind the sticks: no wind comes through
    r0, r1 = REED.rows["thatch"]
    W = np.array([[(prof(t)*(.955 if not inside else 1.05)*math.cos(b), prof(t)*(.955 if not inside else 1.05)*math.sin(b), t*(h+1.)-.06) for b in B] for t in (0., .2, .42)])
    M.grid(REED.mat, W, np.array([[(b*r/2., 1-(r0+(r1-r0)*q)) for b in B] for q in (.05, .5, .95)]), .42, True, flip=np.cross(W[1, 1]-W[1, 0], W[2, 0]-W[1, 0])@W[1, 0]*(-1 if inside else 1) < 0)
    k = 2*n+1
    T = np.array([.36, .52, .70, .86, 1.])                             # hides
    G = np.array([[(prof(t)*(.985+.02*(j % 2))*math.cos(math.tau*j/(k-1)+.10*t*h), prof(t)*(.985+.02*(j % 2))*math.sin(math.tau*j/(k-1)+.10*t*h), t*(h+1.)+(.10*math.sin(j*1.7) if t < .4 else 0)) for j in range(k)] for t in T])
    UV = np.array([[(j/(k-1)*math.tau*r/2., t*(h+1)/2.) for j in range(k)] for t in T])
    c = np.array([[np.array([1.0, .95, .86])*(.72+.30*math.sin(j*.9)**2) for j in range(k)] for t in T])
    for sg in (1, -1):
        Q = G*(1+.006*sg, 1+.006*sg, 1)
        M.grid(HIDE, Q, UV, c*(1. if sg > 0 else .85), True, flip=np.cross(Q[1, 1]-Q[1, 0], Q[2, 0]-Q[1, 0])@(Q[1, 0]*(1, 1, 0))*sg < 0)
    ring = [(prof(1.)*math.cos(a), prof(1.)*math.sin(a), h+1.) for a in np.linspace(0, math.tau, 15)]
    tube(M, DRIFT, ring, .055, 6)
    for i in range(30):                                                # a skirt of feathers under the hide's hem
        a = math.tau*i/30
        q = prof(.34)*1.03
        p = np.array([q*math.cos(a), q*math.sin(a), .37*(h+1.)])
        if not inside:
            feather(M, p, p+np.array([.12*math.cos(a), .12*math.sin(a), -R.uniform(.45, .75)]), .16, R.choice((0, 1, 3, 5, 6, 2)), R.uniform(.8, 1.1))
    pole = np.array([(r*.22, .0, -.05), (r*.10, .05, h*.6), (-.05, .0, h+2.3)])
    tube(M, DRIFT, smooth(pole, 7), np.linspace(.12, .08, 7), 7, col=.95)
    for i, z in enumerate(np.arange(.35, h+2., .36)):
        q = np.array([np.interp(z, pole[:, 2], pole[:, 0]), 0, z])
        a = (.7 if i % 2 else -.7)
        craft.turned(M, q-np.array([math.cos(a+1.57), math.sin(a+1.57), 0])*.30, (math.cos(a+1.57), math.sin(a+1.57), 0), [(0, .022), (.60, .022)], BLEACHED, "beam0", sides=5)
    M.hull([(p[0]*1.0+dx, p[1]+dy, p[2]) for p in pole[[0, 2]] for dx in (-.3, .3) for dy in (-.1, .1)])
    A2 = np.linspace(0, math.tau, 15)
    F = np.array([[(prof(.0)*f*1.04*math.cos(a), prof(.0)*f*1.04*math.sin(a), z) for a in A2] for f, z in ((.02, .0), (.5, .0), (.97, .0), (1.06, .34))])
    M.grid(REED.mat, F, np.array([[(a*prof(0)*f/2., 1-(REED.rows["mat"][0]+.02+(REED.rows["mat"][1]-REED.rows["mat"][0]-.04)*abs((f*r/2/.25) % 2-1))) for a in A2] for f in (.0, .5, .97, 1.06)]), .72, True)
    M.hull([(prof(0)*math.cos(a), prof(0)*math.sin(a), z) for a in A2[:-1] for z in (-.3, .0)])
    for a, b in zip(A2[:-1], A2[1:]):
        for u, v in ((0., .4), (.4, .75), (.75, .95)):
            M.hull([(prof(t)*q*math.cos(w), prof(t)*q*math.sin(w), t*(h+1.)) for w in (a, b) for q in (1., 1.12) for t in (u, v)])
    return M


def wing(L=11., seed="wing", side=1):
    """A wing as long as a barge, sewn from the wings of the dead on a frame of poles: it stands up from (0, 0, 0) and reaches to +x (side 1) or -x. Three rows of feathers, longest at its tip."""
    R, M = rand(seed), mesh.Mesh()
    arm = smooth([(0, 0, 0), (L*.16, .1, L*.36), (L*.45, .1, L*.52), (L*.80, .0, L*.48), (L, 0, L*.36)], 14)
    tube(M, DRIFT, arm, np.linspace(.17, .06, 14), 7)
    solid_bar(M, arm[0], arm[4], .3)
    down = lambda t: unit(np.array([.06+1.55*t**1.7, 0, -1.]))
    for row, (long, w, z, kinds, step) in enumerate(((.50, .60, .0, (0, 6, 3, 0, 6), 40), (.30, .50, -.10, (5, 3, 1, 5), 38), (.17, .40, -.18, (1, 2, 7, 1, 2), 36))):
        for i in range(step):                                         # whole feathers, each over the next like slates; the hand's spread out at the tip
            t = (i+.5)/step
            p = np.array([np.interp(t, np.linspace(0, 1, 14), arm[:, k]) for k in range(3)])
            f = L*long*(.50+.50*math.sin(math.pi*min(1, t*.82+.16))**.6)*(1.10 if t > .82 and not row else 1.)*R.uniform(.93, 1.05)
            d = down(t)
            e = p+d*f+np.array([0, z-.10*f, 0])
            s = unit(np.cross(d, (0, 1., 0)))*w*L/11*.92*(1.1-.35*t)
            q = _quill(kinds[(i*3+i//4) % len(kinds)])
            a = p+np.array([0, z-.012*(i % 2), .02])
            c, rib, m = R.uniform(.66, 1.05), np.array([0, -.10*np.linalg.norm(s)*2, 0]), (q[0]+q[2])/2
            card(M, FEATHER, a-s, a+rib, e-a, (q[0], q[1], m, q[3]), c, .07)                        # two vanes that slope from the quill
            card(M, FEATHER, a+rib, a+s, e-a, (m, q[1], q[2], q[3]), c*.92, .07)
    for t in (.22, .42, .62, .80, .93):
        p = np.array([np.interp(t, np.linspace(0, 1, 14), arm[:, k]) for k in range(3)])
        tube(M, DRIFT, np.array([p+(0, .10, .2), p+down(t)*L*.30+(0, .10, 0)]), [.05, .025], 5)
        craft.bind(M, p, arm[8]-arm[6], .12, 5, REED, sides=7)
    if side < 0:
        N = mesh.Mesh()
        for k, (P, UV, C, Nn) in M.merged().items():
            N.tris(k, (P*(-1, 1, 1))[:, ::-1], UV[:, ::-1], C[:, ::-1], (Nn*(-1, 1, 1))[:, ::-1])
        N.hulls = [np.asarray(h)*(-1, 1, 1) for h in M.hulls]
        return N
    return M


def _quill(k):
    return (k/8+.004, .01, (k+1)/8-.004, .70)


def featherpole(h=3.6, seed="pole", skull=True):
    """A standard: a bone-white pole, a crosspiece hung with feathers and small bones, red cord."""
    R, M = rand(seed), mesh.Mesh()
    works.pole(M, (0, 0, -.5), (.05, 0, h), .07, BLEACHED, sides=7, seed=3)
    for i in range(3):                                                 # three legs lashed to it, stones on their feet
        a = i*2.09+.5
        e = np.array([math.cos(a), math.sin(a), 0])
        works.pole(M, e*.78-Z*.15, -e*.13+Z*(h*.46), .05, BLEACHED, sides=6, seed=i+11)
        g.stones(M, [(*(e*.80+(R.uniform(-.12, .12), R.uniform(-.12, .12), 0))[:2], .06, R.uniform(.16, .3)) for _ in range(4)], R, LIME, 1., .1)
    craft.bind(M, (.02, 0, h*.40), (0, 0, 1), .13, 7, REED, sides=8)
    for i in range(5):                                                 # long bones and a jaw on cords
        x, L_ = (-.62, -.3, .28, .5, .7)[i], R.uniform(.35, .8)
        q = np.array([x, .05, h*.70-.02])
        tube(M, REED.mat, [q, q-Z*L_], .006, 3, tile=.5)
        tube(M, DRIFT, [q-Z*(L_-.02), q-Z*(L_+.05), q-Z*(L_+.26), q-Z*(L_+.32)], [.034, .018, .017, .036], 6, col=1.25)
    for z, w in ((h*.92, .85), (h*.70, .55)):
        works.pole(M, (-w, 0, z+.05), (w, 0, z-.04), .035, BLEACHED, sides=5, seed=int(z*9))
        craft.bind(M, (.03, 0, z), (0, 0, 1), .068, 4, REED, sides=7)
        for i in range(int(w*13)):
            x = -w+2*w*(i+.5)/int(w*13)
            p = np.array([x, R.uniform(-.03, .03), z-.03])
            feather(M, p, p+(R.uniform(-.06, .06), R.uniform(-.06, .06), -R.uniform(.35, .8)), .15, R.choice((0, 1, 2, 3, 6, 7)))
    for i in range(7):
        a = -.9+1.8*i/6
        p = np.array([.05, 0, h-.05])
        feather(M, p, p+np.array([math.sin(a)*.85, .04*i-.1, math.cos(a)*.85]), .20, (1, 0, 2, 6, 2, 0, 1)[i])
    M.solid((0, 0, h/2), (.2, .2, h))
    return M


def perch(L=3., h=1.5, seed="perch"):
    """A rail to perch on: two forked posts and a pole worn smooth, its ends bound in hide."""
    R, M = rand(seed), mesh.Mesh()
    for k in (-1, 1):
        works.pole(M, (k*L*.38, 0, -.4), (k*L*.40, 0, h), .075, BLEACHED, sides=7, seed=k+5)
        works.pole(M, (k*L*.385, 0, h*.72), (k*L*.40+.0, .28, h+.18), .045, BLEACHED, sides=5, seed=k+9)
        craft.bind(M, (k*L*.40, 0, h-.06), (0, 0, 1), .07, 5, REED, sides=7)
    works.pole(M, (-L/2, .06, h+.06), (L/2, .06, h+.02), .065, BLEACHED, sides=8, seed=2)
    M.solid((0, .06, h), (L, .16, .14))
    return M


def ropebridge(a, b, wide=1.1, sag=1.0, seed="bridge", wood=BLEACHED):
    """Slats on two ropes with two more to hold, from a to b (the middle of each end of the walk); posts at both."""
    R, M = rand(seed), mesh.Mesh()
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = (b-a)*(1, 1, 0)
    L = np.linalg.norm(d)
    f = d/L
    s = np.array([-f[1], f[0], 0])*wide/2
    n = max(6, int(L/.34))
    path = np.array(craft.sag(a, b, sag, n))
    for k in (-1, 1):
        craft.rope(M, (path+s*k)[::3] if (n % 3 == 0) else np.array(craft.sag(a+s*k, b+s*k, sag, max(6, n//3))), .032, REED, sides=5)
        hand = np.array(craft.sag(a+s*k*1.15+Z*1.1, b+s*k*1.15+Z*1.1, sag*.95, max(6, n//3)))
        craft.rope(M, hand, .026, REED, sides=5)
        for i in range(1, len(hand)-1):
            t = i/(len(hand)-1)
            q = np.array([np.interp(t, np.linspace(0, 1, len(path)), path[:, j]) for j in range(3)])+s*k
            craft.rope(M, [q, hand[i]], .012, REED, sides=3)
        for e, w in ((a, -1), (b, 1)):
            works.pole(M, e+s*k*1.2+f*w*.15-Z*.7, e+s*k*1.2+f*w*.1+Z*1.35, .10, wood, sides=7, seed=R.randrange(99))
            craft.bind(M, e+s*k*1.2+f*w*.1+Z*1.1, Z, .10, 4, REED, sides=7)
    for i in range(n):
        if R.random() < .05:
            continue
        p = path[i]+(path[min(i+1, len(path)-1)]-path[i])*.5
        bar(M, p-s*R.uniform(1.02, 1.12)+Z*.03, p+s*R.uniform(1.02, 1.12)+Z*(.03+R.uniform(-.015, .015)), .22, .04, R, wood)
    for i in range(0, len(path)-1, 4):
        e = min(i+4, len(path)-1)
        M.hull([p+s*k-Z*q for p in (path[i], path[e]) for k in (-1, 1) for q in (-.05, .12)])
    return M


def hangladder(top, foot, seed="ladder", wide=.5):
    """A rope ladder with rungs of bone and stick."""
    R, M = rand(seed), mesh.Mesh()
    a, b = np.asarray(top, float), np.asarray(foot, float)
    d = b-a
    s = unit(np.cross(d, (.0, 1., .0)) if abs(d[1]) < .9*np.linalg.norm(d) else (1., 0, 0))*wide/2
    for k in (-1, 1):
        craft.rope(M, [a+s*k, a+s*k+d*.33+(0, .03*k, 0), a+s*k+d*.66, b+s*k], .018, REED, sides=4)
    for i in range(1, int(np.linalg.norm(d)/.34)):
        p = a+d*i*.34/np.linalg.norm(d)
        craft.turned(M, p-s*1.12, s, [(0, .022), (np.linalg.norm(s)*2.24, .020)], BLEACHED, "beam0", sides=5)
    M.hull([a-s, a+s, b-s, b+s, a-s+(0, .12, 0), a+s+(0, .12, 0), b-s+(0, .12, 0), b+s+(0, .12, 0)])
    return M


def ladderpole(M, foot, head, R, r=.10):
    """A trunk with pegs through it."""
    foot, head = np.asarray(foot, float), np.asarray(head, float)
    tube(M, DRIFT, np.array([foot, (foot+head)/2+(.04, 0, 0), head]), [r*1.1, r, r*.8], 7)
    d = head-foot
    L = np.linalg.norm(d)
    s = unit(np.cross(d, (0, 1., 0)))
    for i in range(1, int(L/.34)):
        p = foot+d*i*.34/L
        craft.turned(M, p-s*.28, s, [(0, .024), (.56, .024)], BLEACHED, "beam0", sides=5)
    M.hull([p+s*k*.28+np.array([0, q, 0]) for p in (foot, head) for k in (-1, 1) for q in (-.05, .1)])
