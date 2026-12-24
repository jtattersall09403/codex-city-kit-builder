"""What the wardens have built out of doors: the cook fire on its clay tray, the eel smoke rack, a cane over the rim, a net's stand, reed bundles to sit on,
the gutting stone and the shrine's post. Each round its own middle, z 0 where it stands. Pots, fish, nets and baskets are held (held.py, spaces.py)."""
import math

import numpy as np

import home
from stock import FIBRE, ROCK, ROPE, TIMBER, mat, mesh, pole, rand, spike
from lite import craft
from sheets import fibre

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


def hearth(M, r, z, R, stones=8, sticks=6):
    """What makes a tray a fireplace: a ring of blackened stones, ash heaped in the middle, sticks laid in with their burnt ends together."""
    for i in range(stones):
        a = math.tau*(i+R.uniform(-.2, .2))/stones
        d = R.uniform(.15, .21)
        cobble(M, (r*math.cos(a), r*math.sin(a), z-.02), (d, d*R.uniform(.8, 1.1), d*R.uniform(.62, .85)), R, R.uniform(.45, .8))
    n = 10
    A = np.linspace(0, math.tau, n+1)
    P = np.array([[(q*r*.80*math.cos(a)*(1+.10*math.sin(3*a)), q*r*.80*math.sin(a), z+h) for a in A] for q, h in ((1., .005), (.55, .035), (0., .055))])
    M.grid(ROCK, P, P[..., :2]*1.7, np.array([.55, .95, .35])[:, None, None]*np.array([1.15, 1.12, 1.1])*np.ones((3, n+1, 3)), True)
    for i in range(sticks):
        a = math.tau*(i+R.uniform(-.25, .25))/sticks+.3
        d = np.array([math.cos(a), math.sin(a), 0])
        q = R.uniform(.030, .042)
        b, m, e = d*r*.10+(0, 0, z+.10+.02*(i % 3)), d*r*.52+(0, 0, z+.085), d*r*R.uniform(1.12, 1.35)+(0, 0, z+.12)
        pole(M, e, m, q, R, 5, .62, 1.)
        pole(M, m, b, q, R, 5, .10, .55)


def cobble(M, at, size, R, col):
    """A small river stone, six sides."""
    n = 6
    A = np.linspace(0, math.tau, n+1)+R.uniform(0, 1)
    k = [R.uniform(.86, 1.1) for _ in range(n)]
    k.append(k[0])
    P = np.array([[(at[0]+size[0]*.5*q*w*math.cos(a), at[1]+size[1]*.5*q*w*math.sin(a), at[2]+size[2]*h) for a, w in zip(A, k)] for q, h in ((.85, 0), (1., .45), (.70, .92), (0, 1.))])
    o = R.random()
    M.grid(ROCK, P, np.stack([P[..., 0]/2+o, (P[..., 1]+P[..., 2])/2], -1), np.array([.6, .95, 1.1, 1.])[:, None, None]*col*np.ones((4, n+1, 3)), True)


def stone(M, at, size, R, col=.85, flat=False):
    """A water-worn stone, resting."""
    n, m = 10, 5
    A = np.linspace(0, math.tau, n+1)
    k = [R.uniform(.88, 1.1) for _ in range(n)]
    k.append(k[0])
    P = np.array([[(at[0]+size[0]*.5*q*w*math.cos(a), at[1]+size[1]*.5*q*w*math.sin(a), at[2]+size[2]*h) for a, w in zip(A, k)] for q, h in ((.80, 0), (1., .35), (.98, .75 if not flat else .82), (.80 if not flat else .90, .97 if not flat else 1.), (0, 1.))])
    UV = np.array([[((at[0]+p[0])/4, (at[1]+p[1]+p[2])/4) for p in row] for row in P])
    C = np.array([.6, .8, 1., 1., 1.])[:, None, None]*col*np.ones((m, n+1, 3))
    round_ = np.stack(np.broadcast_arrays(A[None]*(size[0]+size[1])/4, -np.array([0, .35, .8])[:, None]*size[2]), -1)/2+at[0]       # the sides unrolled, the top laid flat
    M.grid(ROCK, P[:3], round_, C[:3], True)
    M.grid(ROCK, P[2:], UV[2:]*2, C[2:], True)
    M.solid((at[0], at[1], at[2]+size[2]/2), (size[0]*.86, size[1]*.86, size[2]))


def fireside():
    M, R = mesh.Mesh(), rand("highwater fireside")
    tray(M, .62, .15, .50, R)
    stone(M, (0, 0, .05), (.86, .80, .10), R, .40, True)
    hearth(M, .37, .14, R)
    top = np.array([0, 0, 1.92])
    for i in range(3):
        a = math.radians(100+120*i)
        d = np.array([math.cos(a), math.sin(a), 0])
        pole(M, d*.92, top-d*.10+(0, 0, .12), .034, R, 6)
        M.solid(d*.80+(0, 0, .3), (.12, .12, .6))
    craft.lashing(M, top, (0, 0, 1.), .125, .125, 5, .017, ROPE, sides=8)
    craft.rope(M, [top+(0, 0, -.02), (0, 0, POT+.93)], .011, ROPE, sides=4)
    for s in (-1, 1):
        craft.rope(M, [(0, 0, POT+.94), (s*.223, 0, POT+.735)], .009, ROPE, sides=4)
    return M


def bind(M, at, w, R, r=.017):
    """Two poles and a bar tied where they cross: turns along the bar on both sides of the crossing, turns round the crossing itself, a loose end."""
    at = np.asarray(at, float)
    for s in (-1, 1):
        craft.lashing(M, at+(s*.060, 0, 0), (1., 0, 0), w*.62, w*.74, 2, r, ROPE)
    craft.lashing(M, at-(0, 0, .02), (0, .25, 1.), w*.66, w*.78, 3, r, ROPE)
    craft.rope(M, [at+(.03, w*.45, -.02), at+(.05, w*.62, -.10), at+(.045, w*.58, -.24)], r*.62, ROPE, sides=4)


def rack():
    """The eel smoke rack: four poles leaned in pairs, three bars, a mat over the top to hold the smoke."""
    M, R = mesh.Mesh(), rand("highwater smoke rack")
    tray(M, .48, .13, .38, R)
    hearth(M, .30, .07, R, 7, 5)
    for x in (-1.02, 1.02):
        for s in (-1, 1):
            pole(M, (x+R.uniform(-.04, .04), s*.62, 0), (x, -s*.13, 2.30), .036, R, 6)
            M.solid((x, s*.50, .5), (.12, .26, 1.))
        bind(M, (x, 0, 1.92), .14, R)
        for y, z in ((-.22, BAR), (.22, BAR)):
            craft.turns(M, (x*.985, y*.75, z), (1., 0, 0), .075, .085, 3, .014, ROPE)
    pole(M, (-1.24, 0, 1.94), (1.24, 0, 1.94), .034, R, 6)
    for y in (-.165, .165):
        pole(M, (-1.16, y, BAR), (1.16, y, BAR), .022, R, 5)
    for s in (-1, 1):                      # two old mats over it, blackened from below
        for i, (a, b) in enumerate(((-1.18, .10), (-.02, 1.20))):
            low, lean = R.uniform(.50, .62), R.uniform(-.04, .04)
            P = [[(a+(b-a)*x+lean*t, s*(.015+low*t), 2.03+.025*i-.44*t**1.3-.075*math.sin(math.pi*t)*math.sin(math.pi*x)-.05*t*math.sin(x*7+i*2+s)) for x in np.linspace(0, 1, 6)] for t in np.linspace(0, 1, 6)]
            mat(M, P, (0, s*.6, 1.), R, .032, R.uniform(.55, .70)*np.array([1., .93, .82]), .16)
    return M


def cane(drop):
    """A cane lashed to a peg at the rim, its line down to the pool. It looks out along +y."""
    M, R = mesh.Mesh(), rand("highwater cane")
    pole(M, (.34, -.95, -.05), (.36, -.93, .55), .035, R, 6)
    a, b = np.array([.36, -1.55, .28]), np.array([.30, 1.95, 1.28])
    pole(M, a, (a+b)/2, .024, R, 5, .95, .8)
    pole(M, (a+b)/2, b, .019, R, 5, .95, .4)
    craft.lashing(M, (.36, -.93, .46), (0, 0, 1.), .075, .075, 4, .009, ROPE, sides=8)
    craft.rope(M, [b, b+(.03, .02, -.5*(1.28-drop)), (b[0]+.01, b[1]+.05, drop)], .0055, ROPE, sides=3)
    return M


def stand():
    """Two forked poles and a bar, for a net: the bar's under side at 1.98."""
    M, R = mesh.Mesh(), rand("highwater net stand")
    for x in (-1.92, 1.92):
        for s in (-1, 1):
            pole(M, (x, s*.55, 0), (x, -s*.10, 2.26), .040, R, 6)
            M.solid((x, s*.42, .5), (.13, .3, 1.))
        bind(M, (x, 0, 1.975), .16, R)
        pole(M, (x-.02, -.46, .62), (x+.02, .46, .66), .026, R, 5)       # a tie low down between the two legs
        for s in (-1, 1):
            craft.turns(M, (x, s*.375, .64), (0, 1., 0), .09, .10, 3, .014, ROPE)
    pole(M, (-2.2, 0, 2.02), (2.2, 0, 2.02), .038, R, 6)
    return M


def bundles():
    """Reed, cut and tied, put by for mending: three lie as they were thrown down, one on them and one shorter against the end. They are sat on."""
    M, R = mesh.Mesh(), rand("highwater bundles 2")
    for (x, y, z), a, l, r, t in (((.03, -.45, .165), .05, 1.72, .215, 3), ((-.06, .03, .185), -.07, 1.98, .235, 3), ((.08, .50, .150), .10, 1.55, .19, 2), ((-.02, -.19, .50), -.10, 1.62, .205, 3), ((.12, .28, .455), .16, 1.35, .145, 2)):
        e = np.array([math.cos(a), math.sin(a), 0])*l/2
        home.bundle(M, np.array([x, y, z])-e, np.array([x, y, z])+e, r, R, t, 12, 8)
    r0, r1 = fibre.rows()["thatch"]
    for _ in range(9):                       # what fell out of them
        x, y, a, l = R.uniform(-1.1, 1.1), R.choice((-1, 1))*R.uniform(.62, .95), R.uniform(-.9, .9), R.uniform(.25, .7)
        g, h = R.uniform(r0+.01, r1-.03), R.random()
        spike(M, (x, y, .004), (x+l*math.cos(a), y+l*math.sin(a), .003), .010, [(h, 1-g), (h, 1-g-.012), (h+l/2, 1-g)], R.uniform(.6, .95))
    M.solid((0, 0, .19), (1.7, 1.35, .38))
    M.solid((0, -.15, .55), (1.5, .5, .30))
    return M


def gutting():
    """The gutting stone: a flat slab on two others, dark where the work is done."""
    M, R = mesh.Mesh(), rand("highwater gutting stone")
    stone(M, (-.42, .02, -.22), (.46, .60, .60), R, .7)
    stone(M, (.44, -.03, -.22), (.42, .62, .60), R, .7)
    import sculpt
    sculpt.shards(M, [(-.72, .30, -.12, .44), (-.66, -.34, -.12, .36), (.76, -.26, -.12, .42), (.70, .34, -.12, .34), (.08, .36, -.12, .30)], R, .8)      # broken stone wedged against its two legs
    stone(M, (0, 0, .36), (1.42, .80, .16), R, .92, True)
    return M


def post():
    """The shrine's post, hewn from one trunk by the first warden: scales cut round its foot, a cord cut round and round it, a band of water, and for its head a lily that has
    not opened. The shoot is bound to its front (the game's own, never made)."""
    M, R = mesh.Mesh(), rand("highwater shrine")
    SC = .15                                    # a row of scales
    Zs = np.r_[-.4, 0., [k*SC+.02+q for k in range(4) for q in (0., .012, .045, .085, .120, .145)], .62, .645, .67, .70, np.linspace(.73, 1.05, 7), 1.075, 1.10, 1.13, 1.16, 1.19, np.linspace(1.22, 1.74, 8)]
    n = 34
    A = np.linspace(0, math.tau, n+1)

    def cut(a, z):
        """The carving: how far the wood stands out there."""
        r = .118-.012*np.clip(z, 0, 1.2)+.006*math.sin(2*a+1)
        if .02 <= z < .619:                         # scales, each row set between the last, their points up and standing off
            k = (z-.02)/SC
            row = math.floor(k+1e-6)
            u = ((a/math.tau*6+.5*(row % 2)) % 1)*2-1
            w = (k-row)/.967
            form = 1-abs(u)**2.6-w**2.4*.98
            return r-.030+.050*np.clip(form*2.2, 0, 1)*(.55+.45*w)+.010*math.exp(-(u/.16)**2)*(form > 0)
        if z < .71 or 1.06 < z < 1.20:
            return r+(.020 if abs(z-.645) < .01 or abs(z-1.10) < .01 or abs(z-1.16) < .01 else -.022)
        if z < 1.06:                                # the cord: three strands that wind up it
            return r-.026+.046*abs(math.sin((a+z*6.)*1.5))**.8
        if z > 1.2:                                 # the closed flower: six petals, their edges cut deep, turned a little
            t = (z-1.21)/.53
            q = a+.7*t
            body = np.interp(t, [0, .12, .42, .72, .92, 1.], [.088, .122, .148, .104, .050, .012])
            e = abs(((q/math.tau*6) % 1)*2-1)
            return body*(1-.30*e**4+.05*math.exp(-(e/.16)**2)*(t < .9))
        return r
    P = np.array([[(cut(a, z)*math.cos(a)+.012*math.sin(z*2.1), -.06+cut(a, z)*math.sin(a)+.010*math.sin(z*1.7), z+.008*math.sin(3*a)*(z > 1.25)) for a in A] for z in Zs])
    rel = np.array([[cut(a, z) for a in A] for z in Zs])
    low = np.array([np.convolve(np.r_[q[-4:-1], q, q[1:4]], np.ones(7)/7, "valid") for q in rel])
    worn = np.clip(.78+(rel-low)*24, .22, 1.25)*np.interp(Zs, [-.1, .25, .6, 1.8], [.55, .80, 1., 1.05])[:, None]
    UV = np.stack([np.broadcast_to((Zs/2)[:, None], rel.shape), np.array([[1-(.13+.11*abs((j/n*6) % 2-1)) for j in range(n+1)] for _ in Zs])], -1)
    bud = np.clip((Zs-1.19)/.06, 0, 1)[:, None, None]
    M.grid(TIMBER, P, UV, np.clip(worn[..., None]*(1-bud*np.array([0, .24, .26])), 0, 1.1), True, flip=np.cross(P[0, 1]-P[0, 0], P[1, 0]-P[0, 0]) @ (P[0, 0]*(1, 1, 0)+(0, .06, 0)) < 0)
    # bound with a flat band of plaited reed under the flower, and tied with cords that hold the shoot; from the band, small things on strings
    craft.rope(M, [(.02+.118*math.cos(t), -.052+.118*math.sin(t), 1.108+.027*t/math.tau) for t in np.linspace(0, math.tau*2.9, 40)], .015, ROPE, sides=5)
    def hug(z, r):          # a cord's way round the post and the shoot before it: the shoot is a hand thick
        T = np.linspace(0, math.tau, 40)[:-1]
        c = np.array([(q[0]+p*math.cos(t), q[1]+p*math.sin(t)) for q, p in (((.02, -.05), .128), ((.02, .105), .050)) for t in T])
        from scipy.spatial import ConvexHull
        V = c[ConvexHull(c).vertices]
        V = V[::max(1, len(V)//14)]
        return [np.array([*(p+unit2(p-(.02, .0))*r), z+.030*math.sin(4*math.atan2(p[1], p[0])+z*9)*.3]) for p in V]
    unit2 = lambda v: np.asarray(v)/np.linalg.norm(v)
    for z, k in ((.66, 3), (.98, 4)):
        path = []
        for i in range(k):
            ring = hug(z+i*.021, .009)
            path += [p+(0, 0, .021*j/len(ring)) for j, p in enumerate(ring)]
        craft.rope(M, path+[path[-1]+(.03, .02, -.05), path[-1]+(.035, .025, -.15)], .010, ROPE, sides=3)
    for i in range(5):
        a = -math.pi/2+(i-2)*.55+R.uniform(-.06, .06)
        o = np.array([.02+.140*math.cos(a), -.045+.140*math.sin(a), 1.13])
        l = R.uniform(.16, .36)
        craft.rope(M, [o, o+(.006, 0, -l*.5), o+(0, 0, -l)], .0045, ROPE, sides=3)
        cobble(M, o+(0, 0, -l-.045), (.032, .026, .055), R, .95)
        if i % 2:
            cobble(M, o+(0, 0, -l*.55-.02), (.026, .026, .030), R, 1.1)
    home.bundle(M, (.16, -.20, .02), (.10, -.115, .74), .040, R, 2, 6, 8)       # a sheaf of the year's reed, tied against its back
    shards_ = []
    for i, (x, y) in enumerate(((-.42, .06), (-.40, .36), (-.24, .60), (.20, .64), (.42, .40), (.43, .10), (.36, -.20), (-.33, -.22))):
        w = R.choice((.15, .19, .26, .33))*R.uniform(.9, 1.1)            # no two of a size: what each of them could carry up from the lake
        shards_ += [(x, y, -.03, w*1.7)] if i != 2 else []                  # broken rock from the hole's foot: worn drums in a ring read as one stone made eight times
        if i == 2:
            stone(M, (x, y, -.08), (w*R.uniform(.9, 1.3), w*R.uniform(.7, 1.), w*R.uniform(.5, .85)+.06), R, R.uniform(.62, .98), i == 2)
    import sculpt
    sculpt.shards(M, shards_, R, .85)
    # the stone that is knelt to: a flat one, hollowed by use, stubs of burnt rush stuck round the hollow in clay
    stone(M, (.03, .40, -.06), (.50, .34, .15), R, .82, True)
    M.lathe(ROCK, (.03, .40, .085), [(.115, 0), (.105, .022), (.085, .020), (.05, .006), (0., .004)], 10, np.array([.8, 1., .55, .32, .26]))
    for a in (.3, 1.2, 1.9, 3.0, 4.4, 5.2):
        o = np.array([.03+.165*math.cos(a), .40+.115*math.sin(a), .085])
        cobble(M, o-(0, 0, .012), (.045, .04, .03), R, .55)
        h = R.uniform(.05, .13)
        pole(M, o, o+(R.uniform(-.015, .015), R.uniform(-.015, .015), h), .008, R, 4, .9, .8)
        pole(M, o+(0, 0, h*.98), o+(.004, 0, h+.022), .0075, R, 4, .6, .08)
    M.solid((0, .0, .6), (.35, .45, 1.3))
    return M


def pieces():
    import plan
    import leaves
    p = leaves.rim(1, -78, 1.)
    low = max(plan.ground(p[0], p[1]-1.6), 0.)-plan.FLOWER[2]
    return dict(Fireside=fireside(), SmokeRack=rack(), Cane=cane(low-.06), NetStand=stand(), Bundles=bundles(), Gutting=gutting(), ShrinePost=post())
