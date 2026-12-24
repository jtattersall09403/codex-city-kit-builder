"""What the wardens have built out of doors: the cook fire on its clay tray, the eel smoke rack, a cane over the rim, a net's stand, reed bundles to sit on,
the gutting stone and the shrine's post. Each round its own middle, z 0 where it stands. Pots, fish, nets and baskets are held (held.py, spaces.py)."""
import math

import numpy as np

import home
from stock import FIBRE, ROCK, ROPE, mesh, pole, rand
from lite import craft

CLAY = np.array([1., .66, .46])
POT = .36                    # the pot's foot over the leaf; its ears are .74 higher
BAR = 1.74                   # the smoke rack's bars
FIRES = dict(Fireside=[dict(kind="cook", at=(0., 0., .17), width=.70, light=True, fixture="ARGHigFireside")],
             SmokeRack=[dict(kind="coals", at=(0., 0., .13), width=.55, light=False, why="a smoulder under wet leaves, and the cook fire is three metres away", fixture="ARGHigSmokeRack"),
                        dict(kind="smoke", at=(0., 0., .60), width=.4, light=False, why="smoke", fixture="ARGHigSmokeRack")])


def tray(M, r, h, bed, R):
    """A shallow clay tray that keeps a fire off the leaf, ash in it."""
    M.lathe(ROCK, (0, 0, 0), [(r*.80, 0), (r*.97, h*.55), (r, h), (r*.93, h*1.04), (r*.86, h*.55), (bed, h*.45)], 14, np.array([[.6]*3, [.85]*3, [1.]*3, [.95]*3, [.5]*3, [.30]*3])*CLAY)
    M.poly(ROCK, [(bed*math.cos(a), bed*math.sin(a), h*.45) for a in np.linspace(0, math.tau, 15)[:-1]], None, .22)
    M.solid((0, 0, h/2), (r*1.8, r*1.8, h))


def stone(M, at, size, R, col=.85, flat=False):
    """A water-worn stone, resting."""
    n, m = 10, 5
    A = np.linspace(0, math.tau, n+1)
    k = [R.uniform(.88, 1.1) for _ in range(n)]
    k.append(k[0])
    P = np.array([[(at[0]+size[0]*.5*q*w*math.cos(a), at[1]+size[1]*.5*q*w*math.sin(a), at[2]+size[2]*h) for a, w in zip(A, k)] for q, h in ((.80, 0), (1., .35), (.98, .75 if not flat else .82), (.80 if not flat else .90, .97 if not flat else 1.), (0, 1.))])
    UV = np.array([[((at[0]+p[0])/4, (at[1]+p[1]+p[2])/4) for p in row] for row in P])
    M.grid(ROCK, P, UV, np.array([.6, .8, 1., 1., 1.])[:, None, None]*col*np.ones((m, n+1, 3)), True)
    M.solid((at[0], at[1], at[2]+size[2]/2), (size[0]*.86, size[1]*.86, size[2]))


def fireside():
    M, R = mesh.Mesh(), rand("highwater fireside")
    tray(M, .62, .15, .50, R)
    stone(M, (0, 0, .05), (.72, .66, .10), R, .40, True)
    top = np.array([0, 0, 1.92])
    for i in range(3):
        a = math.radians(100+120*i)
        d = np.array([math.cos(a), math.sin(a), 0])
        pole(M, d*.92, top-d*.10+(0, 0, .12), .034, R, 6)
        M.solid(d*.80+(0, 0, .3), (.12, .12, .6))
    craft.lashing(M, top, (0, 0, 1.), .100, .100, 4, .012, ROPE)
    craft.rope(M, [top+(0, 0, -.02), (0, 0, POT+.93)], .011, ROPE, sides=4)
    for s in (-1, 1):
        craft.rope(M, [(0, 0, POT+.94), (s*.223, 0, POT+.735)], .009, ROPE, sides=4)
    return M


def rack():
    """The eel smoke rack: four poles leaned in pairs, three bars, a mat over the top to hold the smoke."""
    M, R = mesh.Mesh(), rand("highwater smoke rack")
    tray(M, .48, .13, .38, R)
    for x in (-1.02, 1.02):
        for s in (-1, 1):
            pole(M, (x+R.uniform(-.04, .04), s*.62, 0), (x, -s*.13, 2.30), .036, R, 6)
            M.solid((x, s*.50, .5), (.12, .26, 1.))
        craft.turns(M, (x, 0, 1.90), (1., 0, 0), .085, .10, 3, .011, ROPE)
        for y, z in ((-.22, BAR), (.22, BAR)):
            craft.turns(M, (x*.985, y*.75, z), (1., 0, 0), .055, .06, 2, .009, ROPE)
    pole(M, (-1.24, 0, 1.94), (1.24, 0, 1.94), .034, R, 6)
    for y in (-.165, .165):
        pole(M, (-1.16, y, BAR), (1.16, y, BAR), .022, R, 5)
    v0, v1 = home.fibre_rows()["mat"]
    X = np.linspace(-1.12, 1.12, 7)
    for s in (-1, 1):
        P = np.array([[(x+.02*math.sin(3*i), s*(.02+.50*k/3), 2.02-.40*(k/3)**1.25-.03*(i % 2)*(k == 3)) for i, x in enumerate(X)] for k in range(4)])
        UV = np.array([[(x/2, 1-(v0+(v1-v0)*(.02+.96*k/3))) for x in X] for k in range(4)])
        for under in (False, True):
            M.grid(FIBRE, P-(0, 0, .018*under), UV, .45 if under else .72, True, flip=(s > 0) == under)
    return M


def cane(drop):
    """A cane lashed to a peg at the rim, its line down to the pool. It looks out along +y."""
    M, R = mesh.Mesh(), rand("highwater cane")
    pole(M, (.34, -.95, -.05), (.36, -.93, .55), .035, R, 6)
    a, b = np.array([.36, -1.55, .28]), np.array([.30, 1.95, 1.28])
    pole(M, a, (a+b)/2, .024, R, 5, .95, .8)
    pole(M, (a+b)/2, b, .019, R, 5, .95, .4)
    craft.lashing(M, (.36, -.93, .46), (0, 0, 1.), .075, .075, 4, .009, ROPE)
    craft.rope(M, [b, b+(.03, .02, -.5*(1.28-drop)), (b[0]+.01, b[1]+.05, drop)], .0055, ROPE, sides=3)
    return M


def stand():
    """Two forked poles and a bar, for a net: the bar's under side at 1.98."""
    M, R = mesh.Mesh(), rand("highwater net stand")
    for x in (-1.92, 1.92):
        for s in (-1, 1):
            pole(M, (x, s*.55, 0), (x, -s*.10, 2.26), .040, R, 6)
            M.solid((x, s*.42, .5), (.13, .3, 1.))
        craft.turns(M, (x, 0, 1.93), (1., 0, 0), .10, .11, 3, .012, ROPE)
    pole(M, (-2.2, 0, 2.02), (2.2, 0, 2.02), .038, R, 6)
    return M


def bundles():
    """Reed, cut and tied, put by for mending: three lie, one on them. They are sat on."""
    M, R = mesh.Mesh(), rand("highwater bundles")
    for y, z, l in ((-.44, .19, 1.7), (.02, .20, 1.9), (.47, .19, 1.75), (-.20, .52, 1.6)):
        home.bundle(M, (-l/2, y, z), (l/2, y+R.uniform(-.05, .05), z), .225, R, 2)
    M.solid((0, 0, .19), (1.7, 1.35, .38))
    M.solid((0, -.20, .55), (1.5, .42, .34))
    return M


def gutting():
    """The gutting stone: a flat slab on two others, dark where the work is done."""
    M, R = mesh.Mesh(), rand("highwater gutting stone")
    stone(M, (-.42, .02, -.22), (.46, .60, .60), R, .7)
    stone(M, (.44, -.03, -.22), (.42, .62, .60), R, .7)
    stone(M, (0, 0, .36), (1.42, .80, .16), R, .92, True)
    return M


def post():
    """The shrine's post: the shoot is bound to it (the game's own, never made)."""
    M, R = mesh.Mesh(), rand("highwater shrine")
    pole(M, (0, 0, -.4), (.02, .01, 1.62), .065, R, 7, .8)
    for z, n in ((.42, 4), (.88, 5), (1.32, 4)):
        craft.lashing(M, (.01, .045, z), (0, 0, 1.), .19, .24, n, .013, ROPE)
    for i, (x, y) in enumerate(((-.42, .10), (-.33, .36), (.0, .48), (.34, .34), (.43, .06))):
        stone(M, (x, y, -.08), (.24, .20, .19), R, .85)
    M.solid((0, .05, .6), (.35, .4, 1.3))
    return M


def pieces():
    import plan
    import leaves
    p = leaves.rim(1, -78, 1.)
    low = max(plan.ground(p[0], p[1]-1.6), 0.)-plan.FLOWER[2]
    return dict(Fireside=fireside(), SmokeRack=rack(), Cane=cane(low-.06), NetStand=stand(), Bundles=bundles(), Gutting=gutting(), ShrinePost=post())
