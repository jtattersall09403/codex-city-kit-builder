"""The Sedge-Wardens' woven house: a hump of sedge on bent poles, open-work at its sides so that light comes in as stripes, a bound sheaf bent up at each end.

    l = Lodge(w=5.4, l=7.4, h=3.6)          w across, l along x; the door is in the south side's middle or, end=True, in the west end
    l.outside()   l.inside()                one form, two faces;   l.sol are the inside's solids
    screen(a, b, h)                         a fence of the same cane, dyed at its head
    stake(h, seed)                          a carved grave-stake
"""
import math

import numpy as np

import hang
import rootkit as rk
from lite import cover, craft, mesh, strand, works
from rootkit import FIBRE, LIVE, STRAND, WOOD, loft, sheet, spline, tube, unit
import decks

SEDGE = np.array([.80, .72, .56])          # sedge greys and browns in its first wet season


class Lodge:
    def __init__(s, w=5.4, l=7.4, h=3.6, open=1.15, seed=1, door=(1.3, 2.15)):
        s.w, s.l, s.h, s.o, s.seed, s.door = w, l, h, open, seed, door
        s.g = rk.rng(seed)

    def roof(s, u, t, side, off=0.):
        """u along, 0 to 1; t from the eave to the ridge. The ridge rises to its ends, and the eaves lift over the door."""
        a = np.asarray(t, float)*math.pi/2
        x = (np.asarray(u, float)*2-1)
        lift = .42*x**4+.10
        y = np.cos(a)**.85*(s.w/2+.48+off)
        z = s.o-.22+(s.h-s.o+.22+lift+off)*np.sin(a)**.92
        if side < 0:
            z = z+.95*np.exp(-(x*s.l/2/1.05)**4)*np.clip(1-np.asarray(t, float)*1.7, 0, 1)
        return np.stack(np.broadcast_arrays(x*(s.l/2+.35+.25*np.asarray(t, float)), side*y, z), -1)

    def canes(s, M, a, b, z0, z1, gap=.075, col=1., near=None):
        """Upright canes between two rails, daylight between them."""
        a, b = np.asarray(a, float), np.asarray(b, float)
        L = np.linalg.norm(b-a)
        f = (b-a)/L
        n = max(2, round(L/gap))
        for i in range(n):
            p = a+f*(i+.5)/n*L
            t = np.append(p, z1(p) if callable(z1) else z1)
            if t[2]-z0 < .12:
                continue
            for z_ in np.arange(z0+s.g.uniform(.12, .5), t[2]-.05, .52) if near is not None else ():          # the joints of the cane, where it is seen from an arm's length
                rk.wand(near, [np.append(p, z_-.012), np.append(p, z_+.012)], .027, row="bark", sides=5, col=.62*col)
            rk.wand(M, [np.append(p, z0), (np.append(p, z0)+t)/2+(s.g.uniform(-.012, .012), s.g.uniform(-.012, .012), 0), t], .024, row="bark", sides=5 if near is not None else 3, col=SEDGE*col*s.g.uniform(.6, 1.05))
        for q in (.18, .55, .9):
            z = [z0+(min(z1(a+f*L*v), 9) if callable(z1) else z1)*q-z0*q for v in (0, .5, 1)]
            rk.wand(M, spline([np.append(a, z[0]), np.append((a+b)/2, z[1]), np.append(b, z[2])], 5), .028, row="bark", sides=4, col=.65*col)

    def gable(s, x):
        """How high the roof stands at a point across the end."""
        def f(p):
            c = min(1., abs(p[1])/(s.w/2+.02))
            return float(s.o-.22+(s.h-s.o+.22+.45)*math.sin(math.acos(c**(1/.85)))**.92)-.10
        return f

    def outside(s):
        M = mesh.Mesh()
        dw, dh = s.door
        for side in (-1, 1):
            way = lambda u, t, k=side: np.array([0., k*math.cos(t*1.4), .25+math.sin(t*1.5)])
            cover.thatch(M, lambda u, t, k=side: s.roof(u, t, k), FIBRE, course=.60, sheaf=.34, thick=.30, out=way, seed=s.seed*7+side, col=SEDGE)
            y = side*s.w/2
            for x0, x1 in ([(-s.l/2, -dw/2-.12), (dw/2+.12, s.l/2)] if side < 0 else [(-s.l/2, s.l/2)]):
                s.canes(M, (x0, y), (x1, y), .02, s.o+.25)
        for side in (-1, 1):          # the cut ends of the sedge, a hand and a half thick, over each gable
            for u in (0., 1.):
                cover.verge(M, lambda u_, t, k=side: s.roof(u_, t, k), u, FIBRE, .20, SEDGE*.8, 9)
        for side in (-1, 1):          # poles laid over the sedge and tied down through it, and the stems that wind and birds have pulled out
            for t_ in (.20, .44, .68, .90):
                pole = np.array([s.roof(u, t_, side, .37) for u in np.linspace(.01, .99, 9)])
                tube(M, pole+s.g.uniform(-.02, .02, pole.shape), [.036, .032, .026], 6, STRAND, LIVE*s.g.uniform(.62, .8), tip=True)
                for j in range(1, 8):
                    hang.bound(M, pole[j], pole[j]-pole[j-1], .040, 3, .012, .6, 7)
            for u in np.linspace(.05, .95, 8):
                q = np.array([s.roof(u+.012*math.sin(i*3+u*9), t_, side, .40) for i, t_ in enumerate(np.linspace(.04, .96, 9))])
                tube(M, q, [.034, .030, .024], 5, STRAND, LIVE*s.g.uniform(.6, .85), tip=True)
            for i in range(180):
                u, t_ = s.g.uniform(.01, .99), s.g.random()**1.3*.93
                p, d = s.roof(u, t_, side, .15), s.roof(u, max(t_-.05, 0), side, .15)
                e = unit(p-d)
                o = unit(np.cross(e, (1., 0, 0))*side*-1)
                o = o if o[2] > 0 else -o
                l = s.g.uniform(.20, .50)
                rk.wand(M, [p, p-e*l*.55+o*l*.14, p-e*l+o*l*s.g.uniform(.05, .45)+(s.g.uniform(-.10, .10), 0, 0)], [.011, .010, .003], row="reed", sides=3, col=SEDGE*s.g.uniform(.65, 1.15))
        cover.ridge(M, [s.roof(u, 1., 1, .16) for u in np.linspace(0, 1, 9)], FIBRE, r=.24)
        for u in np.linspace(.03, .97, 15):          # the roll along the ridge, bound every two feet
            hang.bound(M, s.roof(u, 1., 1, .16), (1., 0, 0), .255, 4, .014, .6, 12)
        for e in (-1, 1):
            x = e*s.l/2
            s.canes(M, (x, -s.w/2), (x, s.w/2), .02, s.gable(x))
            r = s.roof((e+1)/2, 1., 1)-(e*.35, 0, 0)          # a sheaf stood on the ridge's end: bound at its waist, loose at its head
            rk.wand(M, [r-(0, 0, .25), r+(0, 0, .25), r+(e*.03, 0, .55), r+(e*.05, 0, .85)], [.24, .19, .12, .15], row="thatch", sides=9, col=SEDGE)
            craft.lashing(M, r+(e*.03, 0, .55), (0, 0, 1.), .26, .26, 5, .022, FIBRE)
            for i in range(26):
                q, k = i*2.4, math.sqrt((i+.5)/26)
                o = np.array([math.cos(q), math.sin(q), 0])
                f = r+(e*.05, 0, .80)+o*.12*k
                l = s.g.uniform(.55, .95)
                rk.wand(M, [f, f+o*l*.30*k+(0, 0, l*.6), f+o*l*.85*k+(0, 0, l*(1-.35*k))], [.024, .020, .005], row="reed", sides=3, col=SEDGE*s.g.uniform(.7, 1.15))
        s.poles(M, out=.10)
        # the doorway: two bent poles and a lip of thatch
        F = np.column_stack([rk.arch(dw+.1, dh+.05, 13, .8), np.zeros(13)])[:, [0, 2, 1]]-(0, s.w/2+.04, 0)
        tube(M, np.vstack([F[0]-(0, 0, .3), F, F[-1]-(0, 0, .3)]), [.08, .065, .08], 6, STRAND, LIVE*.85, tip=False)
        B = F+(0, .55, 0)
        loft(M, FIBRE.mat, F, B, .4, uv=np.stack([np.column_stack([np.linspace(0, 2, 21), np.full(21, .32)]), np.column_stack([np.linspace(0, 2, 21), np.full(21, .49)])]), n=21, look=("to", np.array([0, -s.w/2+.3, 1.])))
        M.poly(STRAND, B if np.cross(B[4]-B[0], B[-1]-B[0])[1] < 0 else B[::-1], None, .04)
        M.poly("RooWood", np.array([(-dw/2, -s.w/2-.25, .04), (dw/2, -s.w/2-.25, .04), (dw/2, -s.w/2+.5, .04), (-dw/2, -s.w/2+.5, .04)]), np.array([(0, .64), (.6, .64), (.6, .98), (0, .98)]), .6)
        for side in (-1, 1):
            for x0, x1 in ([(-s.l/2, -dw/2), (dw/2, s.l/2)] if side < 0 else [(-s.l/2, s.l/2)]):
                M.solid(((x0+x1)/2, side*s.w/2, 1.), (x1-x0, .25, 2.))
        M.solid((0, -s.w/2+.5, 1.1), (dw, .1, 2.2))
        M.solid((0, .30, 1.1), (s.l-.3, s.w-.9, 2.2))          # no floor inside: the room is a space of its own
        for e in (-1, 1):
            M.solid((e*s.l/2, 0, 1.4), (.25, s.w, 2.8))
        M.hull(np.array([s.roof(u, t, k) for u in (0, 1) for t in (.45, 1.) for k in (-1, 1)]))
        return M

    def fringe(s, n=2300, course=.72*.60):
        """The loose ends of the sedge at the lip of every course, blade by blade: a model of its own over `outside`."""
        M, g = mesh.Mesh(), rk.rng(s.seed*17+3)
        for side in (-1, 1):
            T = np.linspace(0, 1, 41)
            arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(s.roof(.5, T, side), axis=0), axis=1))]
            k = max(2, round(arc[-1]/course))
            lips = np.interp(np.arange(k)/k*arc[-1], arc, T)
            for i in range(n//2):
                t = float(lips[int(g.integers(k))])
                u = g.uniform(.005, .995)
                p, q = s.roof(u, min(1., t+.05), side, .16), s.roof(u, t, side, .13)
                e = unit(q-p)
                o = unit(np.cross(e, (1., 0, 0))*-side)
                o = o if o[2] > 0 else -o
                l = g.uniform(.12, .30)
                x = np.array([g.uniform(-.07, .07), 0, 0])
                hang.straw(M, [q-e*.06, q+e*l*.5+o*.03+x*.4, q+e*l-(0, 0, .05*g.random())+o*g.uniform(-.02, .07)+x], [.024, .018, .005], np.minimum(SEDGE*g.uniform(.75, 1.25), 1), up=unit(o+(0, 0, .3)))
        return M

    def poles(s, M, out=0., inside=False):
        n = max(4, round(s.l/1.25)+1)
        for i in range(n):
            u = i/(n-1)
            x = (u*2-1)*(s.l/2-.05)
            if abs(x) < s.door[0]/2+.1:
                half = [1]
            else:
                half = [1, -1]
            for k in half:
                P = [np.array([x, k*(s.w/2+(.05 if not inside else -.06)), -.4 if not inside else 0]), np.array([x, k*(s.w/2+(.05 if not inside else -.06)), s.o])]
                P += [s.roof((x/(s.l/2+.35)+1)/2, t, k, -.24 if inside else -.13) for t in (.2, .4, .6, .8, 1.)]
                tube(M, spline(P, 11), [.085, .074, .060] if inside else [.07, .058, .045], 7 if inside else 6, STRAND, LIVE*s.g.uniform(.65, .9), tip=False)
                if inside:
                    decks.lash(M, P[1], (0, 0, 1.), .078, 4)
                    Y_ = spline(P, 11)
                    for j_ in (4, 6, 8):          # bound to the battens where they cross
                        hang.bound(s.weave, Y_[j_], Y_[j_+1]-Y_[j_-1], .078, 4, .013, .8, 8)

    def inside(s):
        """The room: canes with the light between them, sedge overhead, a floor of split boards under mats."""
        from shapely import box
        M = mesh.Mesh()
        s.sol, s.weave = [], mesh.Mesh()          # weave: the joints of the wall's canes, a model of its own
        dw, dh = s.door
        decks.deckboards(M, box(-s.l/2-.05, -s.w/2-.05, s.l/2+.05, s.w/2+.05), (0, 1), 0.)
        for k in (-1, 1):          # the underside of the thatch
            u, t = np.meshgrid(np.linspace(0, 1, 25), np.linspace(.03, 1, 13))
            P = s.roof(u, t, k, -.17)
            N = np.where(True, unit(np.array([0, 0, 1.])-P*(0, 1, 1)), 0)
            strand.overhead(M, P, N, FIBRE, np.interp(t, [0, 1], [.95, .50])[..., None]*np.array([.92, .74, .50])*(.80+.14*np.sin(t*23))[..., None])
            g_ = rk.rng(s.seed*13+k)
            for z in (.14, .28, .42, .56, .70, .84, .96):          # battens the sedge is tied to, and the stalk ends that came through
                rk.wand(s.weave, s.roof(np.linspace(0, 1, 13), z, k, -.20), .019, row="bark", sides=5, col=g_.uniform(.6, .85))
            for i in range(330):
                a_, z = g_.uniform(.03, .97), g_.uniform(.05, .97)
                q = s.roof(a_, z, k, -.17)
                rk.wand(s.weave, [q, q+(g_.uniform(-.09, .09), k*g_.uniform(-.04, .16), -g_.uniform(.05, .22))], [.008, .003], row="reed", sides=3, col=g_.uniform(.6, 1.1))
        day = np.array([.34, .33, .30])
        for a, b, zt in (((-s.l/2, s.w/2), (s.l/2, s.w/2), s.o+.35), ((s.l/2, s.w/2), (s.l/2, -s.w/2), s.gable(1)), ((-s.l/2, -s.w/2), (-s.l/2, s.w/2), s.gable(1)), ((s.l/2, -s.w/2), (dw/2+.1, -s.w/2), s.o+.35), ((-dw/2-.1, -s.w/2), (-s.l/2, -s.w/2), s.o+.35)):
            s.canes(M, a, b, .0, zt, gap=.074, near=s.weave)
            a_, b_ = np.array(a, float), np.array(b, float)          # the day behind them: a hide-pale skin that glows
            f = unit(b_-a_)
            o = np.array([f[1], -f[0]])*-1 if False else unit((a_+b_)/2)*.09
            m = 9
            q = a_+(b_-a_)*np.linspace(0, 1, m)[:, None]+o
            top = np.array([zt(v) if callable(zt) else zt for v in q-o])
            X = np.stack([np.column_stack([q, np.zeros(m)]), np.column_stack([q, top])])
            sheet(M, rk.HIDE, X, np.stack([np.broadcast_to(np.linspace(0, 1, m)[None]*np.linalg.norm(b_-a_)*.5, (2, m)), np.stack([0*top, top*.5])], -1), np.broadcast_to(np.append(-unit((a_+b_)/2), 0), X.shape), day)
        s.poles(M, inside=True)
        F = np.column_stack([rk.arch(dw, dh, 13, .8), np.zeros(13)])[:, [0, 2, 1]]-(0, s.w/2-.02, 0)
        tube(M, F, [.075, .06, .075], 6, STRAND, LIVE*.85, tip=False)
        B = F-(0, .30, 0)
        M.poly(STRAND, B if np.cross(B[4]-B[0], B[-1]-B[0])[1] > 0 else B[::-1], None, .05)
        loft(M, FIBRE.mat, F, B, .35, uv=np.stack([np.column_stack([np.linspace(0, 2, 21), np.full(21, .32)]), np.column_stack([np.linspace(0, 2, 21), np.full(21, .49)])]), n=21, look=("to", np.array([0, -s.w/2, 1.])))

        def bx(c, size):
            M.solid(c, size)
            s.sol.append((list(map(float, c)), list(map(float, size)), np.eye(3)))
        bx((0, 0, -.2), (s.l+1, s.w+1, .4))
        bx((0, s.w/2+.12, 1.4), (s.l+.4, .3, 2.8))
        for e in (-1, 1):
            bx((e*(s.l/2+.12), 0, 1.4), (.3, s.w+.4, 2.8))
            w0 = s.l/2-dw/2
            bx((e*(dw/2+w0/2), -s.w/2-.12, 1.4), (w0, .3, 2.8))
        bx((0, -s.w/2-.12, (dh+2.8)/2), (dw, .3, 2.8-dh))
        bx((0, -s.w/2-.45, 1.4), (dw+.4, .2, 2.8))
        bx((0, 0, s.h-.1), (s.l, s.w*.5, .2))
        return M


def screen(a, b, h=1.7, seed=1):
    """A woven fence between two points of the ground (x, y, z)."""
    M = mesh.Mesh()
    l = Lodge(seed=seed)
    a, b = np.asarray(a, float), np.asarray(b, float)
    n = max(1, round(np.hypot(*(b-a)[:2])/1.8))
    for i in range(n+1):
        p = a+(b-a)*i/n
        decks.pole(M, p-(0, 0, .5), p+(0, 0, h+.22), .055, .75, 6)
    for i in range(n):
        p, q = a+(b-a)*i/n, a+(b-a)*(i+1)/n
        cover.wattle(M, p[:2], q[:2], (p[2]+q[2])/2-.05, (p[2]+q[2])/2+h, FIBRE, WOOD, gap=.30, seed=seed*7+i)
        m = (p+q)/2
        M.solid((*m[:2], m[2]+h/2), (np.hypot(*(q-p)[:2]), .12, h), math.atan2(*(q-p)[[1, 0]]))
    return M


def stake(h=2.4, seed=1, old=.5):
    """A grave-stake: a post pared into beads, scales and a curled head, each a span of the dead one's life."""
    M, g = mesh.Mesh(), rk.rng(seed)
    r = .05+.032*h
    z, R = [-.6, 0], [r*.9, r*.95]
    while z[-1] < h-.4:
        k = int(g.integers(3))
        d = g.uniform(.10, .16)*min(h, 5)*.6+.05
        if k == 0:
            z += [z[-1]+.02, z[-1]+d*.5, z[-1]+d]
            R += [r*.70, r*1.22, r*.70]
        elif k == 1:
            for i in range(3):
                z += [z[-1]+.015, z[-1]+d*.34]
                R += [r*1.15, r*.78]
        else:
            z += [z[-1]+.02, z[-1]+d*1.4]
            R += [r*.80, r*.92]
        r *= .975
    n = 14
    th = np.linspace(0, 2*math.pi, n+1)
    z, R = np.array(z), np.array(R)
    lean = g.uniform(-.03, .03, 2)
    X = np.stack([lean[0]*z[:, None]+R[:, None]*np.cos(th), lean[1]*z[:, None]+R[:, None]*np.sin(th)*.92, np.broadcast_to(z[:, None], (len(z), n+1))], -1)
    N = unit(np.stack([np.broadcast_to(np.cos(th), X.shape[:2]), np.broadcast_to(np.sin(th), X.shape[:2]), np.broadcast_to(np.clip(-np.gradient(R, z+np.arange(len(z))*1e-6), -.8, .8)[:, None], X.shape[:2])], -1))
    v0, v1 = strand.rise(WOOD, "beam0")
    col = np.interp(R/R.max(), [.6, 1.], [.55, 1.05])[:, None, None]*(np.array([1, 1, 1.])*(1-old)+np.array([.75, .92, .62])*old)*np.ones((1, n+1, 1))
    sheet(M, "RooWood", X, np.stack([np.broadcast_to(z[:, None]/2.+seed*.3, X.shape[:2]), np.broadcast_to(np.linspace(v0+.01, v1-.01, n+1)[None], X.shape[:2])], -1), N, col)
    t = np.array([lean[0]*z[-1], lean[1]*z[-1], z[-1]])
    a = g.uniform(0, 6.28)
    d = np.array([math.cos(a), math.sin(a), 0])
    q = np.linspace(0, 4.6, 14)          # the head curls over like a young fern
    c = .26*(.4+.10*h)*np.exp(-q*.30)
    P = t+(0, 0, .02)+d*((c[0]-c*np.cos(q))[:, None])+np.array([0, 0, 1.])*((c*np.sin(q)*1.25)[:, None])
    tube(M, P, [R[-1]*1.1, R[-1]*.8, R[-1]*.35], 6, STRAND, LIVE*.95)
    for i in range(2):
        craft.lashing(M, t*(.55+.25*i), (0, 0, 1.), R.mean()*1.75, R.mean()*1.75, 4, .014, FIBRE)
    M.hull(np.array([[x, y, k] for x in (-r, r) for y in (-r, r) for k in (0, h)]))
    return M
