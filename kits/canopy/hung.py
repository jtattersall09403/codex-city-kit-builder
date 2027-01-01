"""Rooms that hang: a ball or a long basket woven on bent ribs, patched with hide, and the nest of a great bird.

    b = Basket(r=2.3, h=3.9, long=0)     long: metres its middle is drawn out, for a basket with a row of beds
    b.outside(rope=6)                    as it is seen, with a round door at angle -pi/2 and the ropes it hangs by
    b.inside()                           the room in it: eight flat lengths of wall on the floor, the weave over them
    nest(r)                              a bowl of sticks a barn wide

The two share one profile, so the hides that glow outside are the ones that let light in.
"""
import math

import numpy as np

import rootkit as rk
from lite import cover, mesh, strand
from rootkit import FIBRE, HIDE, LIVE, STRAND, WICK, loft, sheet, spline, tube, unit
import decks
import hang

BAND = .43


class Basket:
    def __init__(s, r=2.75, h=4.75, long=0., seed=1, ribs=16, hides=(1, 3, 6, 9, 12, 14), floor=.95, tint=1., wick=(1., 1., 1.)):
        s.r, s.h, s.long, s.ribs, s.hides, s.fz, s.tint = r, h, long, ribs, hides, floor, tint
        s.g = rk.rng(seed)
        s.wick = np.asarray(wick, float)          # the colour of its withies: one family's brown, another's green
        s.off, s.sew = np.pi/ribs, 1.          # sew: how far apart its stitches are, over 1 for what hangs out of reach

    def prof(s, z):
        """Half its width at the height z over its lowest point."""
        t = np.clip(np.asarray(z, float)/s.h, 0, 1)
        return s.r*1.10*np.sin(np.clip(t, 0, 1)**.86*math.pi*.965+.05)**.60

    def at(s, a, z, out=0.):
        a, z = np.broadcast_arrays(np.asarray(a, float), np.asarray(z, float))
        R = s.prof(z)+out
        x = np.cos(a)*R
        k = s.long/2*np.tanh(np.cos(a)*4)*np.clip(s.prof(z)/s.r, 0, 1)
        return np.stack([x+k, np.sin(a)*R, z-s.fz], -1)

    def skin(s, M, inside=False, door=True, dw=1.15, dh=1.95):
        n = s.ribs*2
        A = s.off-math.pi/2-math.pi/s.ribs*0+np.linspace(0, 2*math.pi, n+1)
        Z = np.arange(0, s.h-.05, BAND)
        Z = np.append(Z, s.h*.985)
        da = dw/2/s.r
        for i, (z0, z1) in enumerate(zip(Z, Z[1:])):
            z = np.array([z0, (z0+z1)/2, z1])
            for j in range(0, n, 2):
                m = A[j+1]
                d = (m+math.pi/2+math.pi) % (2*math.pi)-math.pi
                if door and abs(d) < math.pi/s.ribs*1.1 and z0-s.fz > -.3 and z1-s.fz < dh+.35:
                    continue
                k = j//2
                a = A[j:j+3]
                P = s.at(a[None], z[:, None], -.03 if inside else 0)
                W = s.at(a[None], z[:, None], .012 if inside else -.034)          # the dark behind the weave stands clear of it: nearer, it cuts every withy off where it passes behind a stake, and what is left reads as blades
                c = np.cos(a)[None]
                N = unit(np.stack([np.broadcast_to(np.cos(a)[None], P.shape[:2]), np.broadcast_to(np.sin(a)[None], P.shape[:2]), np.broadcast_to(((z/s.h-.45)*1.3)[:, None], P.shape[:2])], -1))*(-1 if inside else 1)
                hide = k in s.hides and .24*s.h < (z0+z1)/2 < .80*s.h
                if hide:
                    U = np.stack([np.broadcast_to((a-a[0])[None]*s.r+k*.37, P.shape[:2]), np.broadcast_to(z[:, None]*.8+k*.21, P.shape[:2])], -1)
                    sheet(M, HIDE, P, U, N, 1.)
                else:
                    w = float(s.prof(z).mean())
                    t = s.g.uniform(.80, 1.05)*(.80 if inside else 1.)
                    t *= .42          # what is seen between the withies: the stakes and the dark
                    sheet(M, WICK, W, np.stack([np.broadcast_to((a-A[0])[None]*max(w, .4), P.shape[:2]), np.broadcast_to(z[:, None], P.shape[:2])], -1)/1.2, N, np.array([.62, 1., .74])[:, None, None]*np.ones((1, 3, 1))*t*s.wick)
                    if s.g.random() < (.55 if inside else .8):          # a withy's end left sticking out
                        q = s.at(s.g.uniform(a[0], a[-1]), s.g.uniform(z0, z1), 0)
                        d = np.array([-math.sin(m), math.cos(m), 0])*s.g.choice([-1, 1])
                        o = np.array([math.cos(m), math.sin(m), 0])*(-1 if inside else 1)
                        l = s.g.uniform(.12, .34)
                        rk.wand(M, [q-o*.03, q+d*l*.6+o*l*.18, q+d*l+o*l*.45+(0, 0, s.g.uniform(-.06, .06))], [.011, .009, .004], row="bark", sides=3, col=.75)
        s.weave = mesh.Mesh() if inside else M          # inside, the weave is a model of its own: the room can be taken with another people's wall
        s.withies(s.weave, A, inside, door, dh, getattr(s, 'step', .038) if inside else .124 if door else .19)
        s.seams = mesh.Mesh() if inside else M
        s.stitches(s.seams, A, Z, inside)
        for i, z in enumerate(Z[1:-1]):          # hoops over the joins
            q = np.linspace(0, 2*math.pi, 25)
            if door and -.25 < z-s.fz < dh+.1:
                q = np.linspace(-math.pi/2+da*1.02, 1.5*math.pi-da*1.02, 24)
            rk.wand(M, s.at(q, z, (-.05 if inside else .025)), .026, row="bark", sides=5, col=s.g.uniform(.6, .9))
        q = np.linspace(0, 2*math.pi, 17)          # shut at the top, round the knot
        T = np.stack([s.at(q, s.h*.985, .02), s.at(q, s.h*.985)*np.array([.4, .4, 1])+(0, 0, .16), s.at(q, s.h*.985)*np.array([.02, .02, 1])+(0, 0, .20)])
        strand.weave(M, T, np.broadcast_to((0, 0, -1. if inside else 1.), T.shape), FIBRE, q[None]*.6, .5 if inside else .8)
        zz = np.linspace(.02*s.h, s.h*.985, 11)
        for k in range(s.ribs):
            a = A[0]+k*2*math.pi/s.ribs
            z = zz
            tube(M, s.at(a, z, -.06 if inside else .03), [.030, .048, .045, .030], 5, STRAND, LIVE*s.g.uniform(.55, .80), tip=False)
            for z in Z[2:-2] if inside else Z[2:-2:2]:          # each rib is tied where a hoop crosses it
                if not (door and abs((a+math.pi/2+math.pi) % (2*math.pi)-math.pi) < da*1.3 and z-s.fz < dh+.3):
                    p = s.at(np.array([a, a, a]), np.array([z-.1, z, z+.1]), -.06 if inside else .03)
                    hang.bound(M, p[1], p[2]-p[0], .060, 5 if s.sew < 2 else 2, .0135, np.array([1.25, 1.02, .68]), 6)

    def stitches(s, M, A, Z, inside):
        """Cord that laces each hide to the ribs at its two sides."""
        lo, hi = [z for z in Z if z > .24*s.h-BAND*.5], [z for z in Z if z < .80*s.h+BAND*.5]
        n = 2*math.pi/s.ribs
        for k in s.hides:
            o = -1 if inside else 1
            z0, z1 = lo[0]+.03, hi[-1]-.03
            z = np.linspace(z0, z1, max(4, int((z1-z0)/(.085*s.sew))))          # the seam down its middle, where two skins lap: the lip of one, and a stitch every hand's breadth through both
            mid = A[0]+(k+.5)*n+.02*np.sin(z*3+k)
            rk.wand(M, s.at(mid, z, o*.012+0*z-(.03 if inside else 0)), .012, row="rope", sides=4, col=np.array([.56, .38, .22]))
            for i, v in enumerate(z[:-1]):          # crossed through both lips, a bead of bone at every other cross
                w = .034/s.r*(1+.12*math.sin(i*2.7+k))
                u_ = float(z[i+1]-v)
                for e_ in (-1, 1) if s.sew < 1.2 else (1 if i % 2 else -1,):
                    rk.wand(M, s.at(mid[i]+np.array([-w, 0, w])*e_, v+np.array([0, .5, 1.])*u_, np.array([.006, .024, .006])*o+(-.03 if inside else 0)), .0072, row="rope", sides=3, col=np.array([.86, .68, .42]))
                if i % 2 and s.sew < 1.2:
                    hang.bead(M, s.at(mid[i], v+.5*u_, .032*o-(.03 if inside else 0)), .014, (.95, .86, .66))
            for a, d in ((A[0]+k*n, 1), (A[0]+(k+1)*n, -1)):          # and laced round the rib at each side, hole by hole
                z = np.linspace(z0, z1, max(4, int((z1-z0)/(.105*s.sew))))
                rk.wand(M, s.at(a+d*.062/s.r, z, o*.010+(-.03 if inside else 0)+0*z), .0085, row="rope", sides=4, col=np.array([.60, .42, .25]))
                for i, v in enumerate(z):
                    rk.wand(M, s.at(a+d*np.array([.078, .040, -.030])/s.r, v+np.array([0, .014, .034]), np.array([.004, .060, .074])*o+(-.03 if inside else 0)), .0080, row="rope", sides=3, col=np.array([.80, .60, .38])*(.8+.2*math.sin(i*1.7)))

    def withies(s, M, A, inside, door, dh, step=.066):
        """The weave itself: every withy a bent rod that goes before one stake and behind the next, none quite level, of its own thickness and age."""
        if inside:          # the library's: loose bunches of thin withies with real gaps, a third lighter than a rod at a time
            m = s.ribs*6
            a = A[0]+np.arange(m+1)*2*math.pi/m

            def skip(x, z):
                d = (x+math.pi/2+math.pi) % (2*math.pi)-math.pi
                rib = np.floor((x-A[0])/(2*math.pi/s.ribs)).astype(int) % s.ribs
                band = np.floor(z/BAND)*BAND+BAND/2
                hide = np.isin(rib, s.hides) & (.24*s.h-.02 < z) & (z < .80*s.h+.2) & (band > .24*s.h) & (band < .80*s.h)
                way = (np.abs(d) < math.pi/s.ribs*1.35) & (z-s.fz > -.3) & (z-s.fz < dh+.3) if door else np.zeros(np.shape(x), bool)
                return hide | way
            cover.osiers(M, lambda x, z, o: s.at(x, z, -o-.03), a, .10*s.h, s.h*.97, rk.OSIER, lambda x: -np.stack([np.cos(x), np.sin(x), 0*x], -1), col=np.clip(s.wick*s.tint*np.array([1.5, 1.35, 1.15]), 0, 1.4), seed=s.ribs*31, skip=skip, stakes=(FIBRE, s.wick*s.tint*.9), closed=True)
            return
        g, m = rk.rng(s.ribs*31+int(inside)), s.ribs*6
        a = A[0]+np.arange(m+1)*2*math.pi/m
        mid = (a[:-1]+a[1:])/2
        rib = (np.arange(m)//6) % s.ribs
        d = (mid+math.pi/2+math.pi) % (2*math.pi)-math.pi
        o = -1 if inside else 1
        v0, v1 = strand.rise(FIBRE, "bark")
        z, j = .10*s.h, 0
        while z < s.h*.97:
            hide = np.isin(rib, s.hides) & (.24*s.h-.02 < z) & (z < .80*s.h+.2) & ((np.floor(z/BAND)*BAND+BAND/2 > .24*s.h) & (np.floor(z/BAND)*BAND+BAND/2 < .80*s.h))
            way = (np.abs(d) < math.pi/s.ribs*1.35) & (z-s.fz > -.3) & (z-s.fz < dh+.3) if door else np.zeros(m, bool)
            on = ~(hide | way)
            w = step*g.uniform(.24, .46)
            zz = z+.018*np.sin(a*3+j*1.7)+.010*np.sin(a*11+j)
            zz[-1] = zz[0]
            bow = .021*np.where((np.arange(m+1)+j) % 2, 1, -1)+.006
            e = np.stack([np.cos(a), np.sin(a), 0*a], 1)*o
            X = np.stack([s.at(a, zz+q*w, o*(b_+(bow if True else 0))-(.03 if inside else 0)*1) for q, b_ in ((-1, -.006), (0, w*.75), (1, -.006))])
            N = np.stack([unit(e+(0, 0, -.9)), e, unit(e+(0, 0, .9))])
            moss = np.clip(np.sin(a*2+z*1.3+1)*np.sin(a*5-z*2.9)*1.6-.30+.25*np.sin(a*19+z*23), 0, .9)          # a green damp that has crept into it from outside
            tone = s.wick*s.tint*g.uniform(.62, 1.18)*(.88 if inside else 1.)*np.array([1.18, 1.06, .92])
            U = np.stack([np.broadcast_to(a*max(float(s.prof(z)), .4)/FIBRE.metres+j*.37, (3, m+1)), np.broadcast_to(np.array([.06, .30, .54])[:, None]*(v1-v0)+v0+(j % 5)*.09*(v1-v0), (3, m+1))], -1)
            k = np.array([.20, 1.22, .50])[:, None, None]*(np.where((np.arange(m+1)+j) % 2, 1.02, .86)*(1+.13*np.sin(a*g.uniform(5, 13)+j*2.1)))[None, :, None]*np.ones((3, m+1, 1))*tone*(1-moss[None, :, None]*np.array([.45, .16, .55]))
            if g.random() < .6:          # a withy ends, and its cut end stands out of the wall
                on = on & (np.arange(m) != int(g.integers(m)))
            i = 0
            while i < m:
                if not on[i]:
                    i += 1
                    continue
                f = i
                while i < m and on[i]:
                    i += 1
                sheet(M, FIBRE.mat, X[:, f:i+1], U[:, f:i+1], N[:, f:i+1], np.clip(k[:, f:i+1], 0, 1))
            z += step*g.uniform(.84, 1.12)
            j += 1
        for i in range(m):          # the stakes, upright, that the withies pass before and behind; every sixth is a rib and has its own pole
            if i % 6 == 0:
                continue
            zs = np.linspace(.12*s.h, s.h*.95, 12)
            c_ = np.floor(zs/BAND)*BAND+BAND/2
            hide = (rib[i] in s.hides) & (c_ > .24*s.h) & (c_ < .80*s.h)
            di = (a[i]+math.pi/2+math.pi) % (2*math.pi)-math.pi
            way = (abs(di) < math.pi/s.ribs*1.35) & (zs-s.fz > -.3) & (zs-s.fz < dh+.3) if door else np.zeros(12, bool)
            ok, f = ~(hide | way), 0
            while f < 12:
                if not ok[f]:
                    f += 1
                    continue
                e_ = f
                while e_ < 12 and ok[e_]:
                    e_ += 1
                if e_-f > 1:
                    rk.wand(M, s.at(a[i]+0*zs[f:e_], zs[f:e_], o*.004-(.03 if inside else 0)), .012, row="bark", sides=3, col=np.clip(s.wick*s.tint*g.uniform(.55, .85), 0, 1))
                f = e_

    def frame(s, M, dw, dh, inside=False):
        """The round door's own hoop."""
        F = rk.arch(dw, dh, 17, .75)
        y = -(s.prof(s.fz+F[:, 1])+.04)
        P = np.column_stack([F[:, 0], y, F[:, 1]])
        for o, r in ((.05, .075), (-.04, .05)):
            tube(M, P*np.array([1+o, 1, 1+o*.4])+(0, -.03 if not inside else .05, 0), [r*1.1, r, r*1.1], 6, STRAND, LIVE*.85, tip=False)
        B = P.copy()
        B[:, 1] = P[:, 1].max()+.32 if not inside else P[:, 1].min()-.1
        if not inside:
            cen = (P.mean(0)+B.mean(0))/2
            loft(M, WICK, P, B, np.array([[.50]*3, [.16]*3]), n=25, look=("to", cen))
            M.poly(STRAND, B if np.cross(B[4]-B[0], B[-1]-B[0])[1] < 0 else B[::-1], None, .04)
        return P

    def outside(s, rope=6., to=None, dw=1.15, dh=1.95, sill=.95):
        """to: the point it hangs from; its floor is at z = 0 and its door looks to -y."""
        M = mesh.Mesh()
        s.sew = 1.5*s.sew
        s.skin(M, dw=dw, dh=dh)
        s.frame(M, dw, dh)
        top = np.array([0, 0, s.h-s.fz])
        to = np.asarray(to, float) if to is not None else top+(0, 0, rope or 0)
        knot = top+(0, 0, 1.05)
        for a in np.arange(8)*E8_+.2:
            p = s.at(a, s.h*.80)
            rk.wand(M, spline([p, (p+knot)/2+unit((p-knot)*(1, 1, 0))*.12, knot], 5), .022, row="rope", sides=4, col=.8)
        for q in range(3 if rope else 0):          # rope=None: it stands on the ground
            o = np.array([math.cos(q*2.1), math.sin(q*2.1), 0])*.035
            rk.wand(M, [knot+o, to+o], .034, row="rope", sides=5, col=.75)
        decks.lash(M, knot, (0, 0, 1.), .07, 5)
        for a in np.arange(5)*1.256:          # loose ends under it
            p = s.at(a, .10)
            rk.wand(M, [p, p-(0, 0, s.g.uniform(.3, .9))], [.02, .008], row="bark", sides=4, col=.7)
        x = np.linspace(-1, 1, 7)          # the door step: a lip of boards
        for i in range(7):          # a gangplank as long as the gap to a deck, on two withies slung from the hoop
            y = -s.prof(s.fz)-.02-.16*i
            from lite import craft
            craft.member(M, (-.62, y, -.03), (.62, y, -.03), .15, .05, rk.WOOD, f"board{i % 4}")
        for q in (-1, 1):
            decks.pole(M, (q*.52, -s.prof(s.fz)+.15, -.10), (q*.52, -s.prof(s.fz)-1.16, -.10), .035, .75, 5)
            rk.wand(M, [(q*.56, -s.prof(s.fz)-1.08, -.08), (q*.60, -s.prof(s.fz)-.45, .95), (q*.55, -s.prof(s.fz+1.7)-.02, 1.72)], .013, row="rope", sides=4, col=.8)
        for z0, z1, k in ((0, .5, .8), (.5, s.h-s.fz, 1.)):
            q = np.arange(8)*E8_
            k_ = min(z1, 2.2)
            lean = np.where(abs(q-6*E8_) < 1.1*E8_, np.minimum(0, float(s.prof(s.fz))-s.prof(s.fz+k_)), 0)          # over the door it stands no farther out than the sill: whoever comes out is not met by the belly of the room
            M.hull(np.concatenate([s.at(q, s.fz+z0, -.12), s.at(q, s.fz+k_, -.12+lean)]))
        M.hull(np.concatenate([s.at(np.arange(8)*E8_, .05, -.05), s.at(np.arange(8)*E8_, s.fz, -.12)]))
        M.hull(np.concatenate([s.at(np.arange(8)*E8_, s.fz+2.2), s.at(np.arange(8)*E8_, s.h*.97)]))
        return M

    def inside(s, dw=1.15, dh=1.95):
        M = mesh.Mesh()
        s.sol = []
        s.skin(M, True, dw=dw, dh=dh)
        P = s.frame(M, dw, dh, True)
        B = P-(0, .22, 0)
        M.poly(STRAND, B if np.cross(B[4]-B[0], B[-1]-B[0])[1] > 0 else B[::-1], None, .05)
        q = np.linspace(0, 2*math.pi, 49)[:-1]
        from shapely import Polygon
        E = s.at(q, s.fz, .0)
        decks.deckboards(M, Polygon(E[:, :2]), (0, 1), 0.)
        a = s.apothem = float(s.prof(s.fz))*math.cos(E8_/2)*.985
        L = 2*a*math.tan(E8_/2)

        def box(c, size, yaw):
            M.solid(c, size, yaw)
            u, w = math.cos(yaw), math.sin(yaw)
            s.sol.append((list(map(float, c)), list(map(float, size)), np.array([[u, -w, 0], [w, u, 0], [0, 0, 1.]])))
        for k in range(8):
            t = k*E8_
            d = np.array([math.cos(t), math.sin(t), 0])
            c = d*(a+.20)+(s.long/2*np.sign(round(d[0], 3)), 0, 0)
            w = L+(s.long if abs(d[1]) > .99 else 0)+.2
            if k == 6:
                w0 = (w-dw)/2
                for u in (-1, 1):
                    box(c+np.array([u*(dw+w0)/2, 0, 1.4]), (.40, w0, 2.8), t)
                box(c+np.array([0, -.35, 1.4]), (.2, dw+.3, 2.8), t)
            else:
                box(c+np.array([0, 0, 1.4]), (.40, w, 2.8), t)
        for k in range(4):
            box((0, 0, -.2), (2*a+.4+(s.long if k == 0 else 0), L+(s.long if k == 2 else 0), .4), k*E8_)
        box((0, 0, s.h-s.fz+.1), (2*a+s.long, 2*a, .3), 0)
        return M


E8_ = rk.EIGHTH


def nest(r=5.2, deep=1.6, n=230, seed=1, hole=True, fine=0):
    """Its rim at z = 0. Boughs laid round and through each other, a floor of finer ones."""
    M, g = mesh.Mesh(), rk.rng(seed)
    a = np.linspace(0, 2*math.pi, 29)
    q = np.array([.02, .35, .62, .80, .93, 1.0, .96, .70, .02])
    z = np.array([-deep*.62, -deep*.60, -deep*.42, -deep*.12, .05, -.15, -deep*.55, -deep*1.05, -deep*1.25])
    X = np.stack([np.stack([q_*r*(1+.05*np.sin(3*a+1)+.03*np.sin(7*a))*np.cos(a), q_*r*(1+.05*np.sin(3*a+1)+.03*np.sin(7*a))*np.sin(a), z_+.10*np.sin(5*a+q_*3)], -1) for q_, z_ in zip(q, z)])
    X[:, -1] = X[:, 0]
    N = unit(np.cross(np.gradient(X, axis=1), np.gradient(X, axis=0)))
    N = -N if N[1, 3, 2] < 0 else N
    sheet(M, STRAND, X, np.stack([np.broadcast_to(a[None]*r/2.4, X.shape[:2]), np.broadcast_to(np.arange(9)[:, None]*.31, X.shape[:2])], -1), N, np.array([.42, .45, .55, .62, .7, .7, .5, .36, .3])[:, None]*np.array([1, .95, .85]))
    for i in range(n):
        b, k = g.uniform(0, 6.28), g.random()
        q_ = .55+.50*k
        l = g.uniform(1.1, 3.4)
        d = np.array([-math.sin(b), math.cos(b), 0])*g.choice([-1, 1])
        o = np.array([math.cos(b), math.sin(b), 0])
        z_ = np.interp(q_, [.55, .8, 1., 1.05], [-deep*.5, -deep*.1, .02, -.35])+g.uniform(-.25, .20)
        if i % 3 == 0:
            z_, q_ = g.uniform(-deep*.95, -.1), .86+.12*g.random()
        p = o*r*q_+(0, 0, z_)
        e = unit(d+o*g.uniform(-.35, .5)+(0, 0, g.uniform(-.25, .35)))
        rr = g.uniform(.028, .085)
        tube(M, [p-e*l/2-o*l*l*.02, p+o*.06, p+e*l/2-o*l*l*.02+(0, 0, g.uniform(-.1, .2))], [rr, rr*.9, rr*.3], 4, STRAND, rk.DEAD*g.uniform(.55, 1.1))
    for i in range(fine):          # twigs pushed in between the boughs, ends out: what makes it a nest and not a ring of logs
        b, z_ = g.uniform(0, 6.28), g.uniform(-deep*1.0, .30)
        o, d = np.array([math.cos(b), math.sin(b), 0]), np.array([-math.sin(b), math.cos(b), 0])*g.choice([-1, 1])
        p = o*r*(np.interp(z_, [-deep, -deep*.4, 0, .3], [.80, 1.0, 1.0, .92])+g.uniform(-.04, .03))+(0, 0, z_)
        e = unit(d+o*g.uniform(-.1, .7)+(0, 0, g.uniform(-.35, .5)))*g.uniform(.5, 1.5)
        rr = g.uniform(.008, .020)
        tube(M, [p-e*.5-o*.06, p+g.normal(0, .03, 3), p+e*.5+g.normal(0, .06, 3)], [rr, rr, rr*.3], 3, STRAND, rk.DEAD*g.uniform(.5, 1.05))
    for i in range(7):          # the logs it was begun on, laid across what carries it
        q_ = (i-3)*r*.27
        h = math.sqrt(max(.1, (r*1.06)**2-q_**2))
        e, o = (np.array([.8, .6, 0]), np.array([-.6, .8, 0])) if i % 2 else (np.array([-.5, .87, 0]), np.array([.87, .5, 0]))
        tube(M, spline([o*q_-e*h+(0, 0, -deep*1.18), o*q_+(0, 0, -deep*1.34), o*q_+e*h+(0, 0, -deep*1.12)], 7), [.10, .15, .08], 7, STRAND, rk.DEAD*g.uniform(.6, .9))
    for i in range(90):          # and what hangs out of its under side
        b, q_ = g.uniform(0, 6.28), r*math.sqrt(g.random())*.98
        p, a_ = np.array([q_*math.cos(b), q_*math.sin(b), -deep*np.interp(q_/r, [0, .9, 1], [1.24, 1.1, .8])]), g.uniform(0, 6.28)
        e = unit(np.array([math.cos(a_), math.sin(a_), g.uniform(-.45, .1)]))*g.uniform(.5, 1.5)
        rr = g.uniform(.018, .05)
        tube(M, [p-e*.5, p+(0, 0, -.05), p+e*.5], [rr, rr, rr*.3], 4, STRAND, rk.DEAD*g.uniform(.45, .95))
    for i in range(16):
        b = np.array([i, i+1])*2*math.pi/16
        M.hull(np.array([(r*c*math.cos(t), r*c*math.sin(t), v) for t in b for c, v in ((.80, -deep*.3), (1.0, 0), (1.0, -deep*.7), (.6, -deep*1.1))]))
    M.hull(np.array([(r*.82*math.cos(t), r*.82*math.sin(t), v) for t in np.arange(8)*E8_ for v in (-deep*.60, -deep*1.2)]))
    return M
