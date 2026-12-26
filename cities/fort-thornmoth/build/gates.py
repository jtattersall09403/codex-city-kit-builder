"""The two gates. East, to the city: the toll, a roofed room where the captain sleeps over the road. West, to the jungle: older, patched, half drowned in creeper."""
import math
import numpy as np
import shapely as sh
import hill
from shapely.geometry import box
from kit import *
from masons import *
from fittings import *
from rampart import LOOK, P_
from lite import climber

WIDE, OUT, IN_ = 4.4, 1.5, -T-.5                                          # half a gatehouse; how far it stands out and in, from the wall's outer foot
SPRING, RAD, STOREY = 2.5, 1.7, Z+6.4


def ring(m, F, s, k, r, w, out, n, mats, rnd, sof=.5):
    """An arch of separate stones: each its own tone and length, the odd one replaced. mats(i) names the stone."""
    for i in range(n):
        a, b = math.pi*i/n+.006, math.pi*(i+1)/n-.006; W = w*(1.12 if i % 2 else .94)*(1.22 if i == n//2 else 1); d = out*(1.5 if i == n//2 else rnd.uniform(.85, 1.15)); g = lambda q, t, e: F.at(s+q*math.cos(t), k+q*math.sin(t), e); c = rnd.uniform(.78, 1.04); mat, tn = mats(i); c = np.array(tn)*c; u = rnd.random()*3
        L = r*(b-a)/3; m.quad(mat, g(r, a, d), g(r+W, a, d), g(r+W, b, d), g(r, b, d), [(u, 0), (u+W/3, 0), (u+W/3, L), (u, L)], c); m.quad(mat, g(r+W, a, d), g(r+W, a, 0), g(r+W, b, 0), g(r+W, b, d), None, c*.8); m.quad(mat, g(r, b, d), g(r, b, -sof), g(r, a, -sof), g(r, a, d), None, c*.62)
        for t, f in ((a, 1), (b, -1)): q = [g(r, t, d), g(r, t, 0), g(r+W, t, 0), g(r+W, t, d)]; m.quad(mat, *q[::f], None, c*.6)


def body(m, side, H, r, tint, older=False):
    """A deep passage between leaning piers. Returns its faces, outer and inner."""
    a, u, n, y = SIDES[side]; c = a+u*20; P = lambda x, d, z: np.array([*(c+u*x+n*d), z]); w = WIDE; h = H-FOOT; e = .05*h; f = Face(P(-w, OUT+e, FOOT), P(w, OUT+e, FOOT), P(-w, OUT, H), P(w, OUT, H)); g = Face(P(w, IN_, FOOT), P(-w, IN_, FOOT), P(w, IN_, H), P(-w, IN_, H)); o = outline('round', w, Z-FOOT, 2*RAD, SPRING+RAD, 6); A, B = f.at(o[:, 0], o[:, 1]), g.at(2*w-o[:, 0], o[:, 1])
    pt = [patch(f, 1.25, 8.1, 1.7, 1.7, r), patch(f, 7.2, 5.9, 1.3, 2.4, r)] if older else [patch(f, 7.5, 8.1, 1.4, .9, r)]; skin(m, f, [o]+pt, tint, step=3.); [fill(m, f, q, tint, 'rubble' if older else 'ashlar') for q in pt]; skin(m, g, [o], tint, step=3.)
    for q in range(1, len(o)):          # the passage: tile courses in its vault, worn by hubs at its foot
        k = (q+1) % len(o); up = q > 1 and q < len(o)-1; S = np.linspace(0, 1, 4)
        for s0, s1 in zip(S, S[1:]): m.quad('bond', A[q]+(B[q]-A[q])*s0, A[k]+(B[k]-A[k])*s0, A[k]+(B[k]-A[k])*s1, A[q]+(B[q]-A[q])*s1, None, (.66, .5, .66)[int(s0*3+.1)]*(1. if up else 1.15))
    for x, s in ((-RAD, 1), (RAD, -1)): m.box('ashlar', P(x+s*.10, .0, Z-.1), (.30, 1.1, .52), y+.03*s, .8, .8, 'b'); m.solid(P(x+s*.1, 0, Z+.2), (.3, 1.1, .5), y)          # hub stones
    m.poly('court', [P(-RAD, OUT+.5, Z+.03), P(RAD, OUT+.5, Z+.03), P(RAD, IN_, Z+.03), P(-RAD, IN_, Z+.03)], None, .72)
    for t in (-.72, .72): q = [P(t-.14, OUT+.3, Z+.036), P(t+.14, OUT+.3, Z+.036), P(t+.14, IN_, Z+.036), P(t-.14, IN_, Z+.036)]; m.quad('court', *q, None, .5)          # the ruts of two centuries of carts
    for F in (f, g):
        k = Z-FOOT+SPRING
        if older: mats = lambda i: ('rubble', (1.1, 1., .86)) if i in (3, 4, 9) else ('tile', (1.15, 1., .95)) if i == 5 else ('ashlar', (.95, 1., .86))
        else: mats = lambda i: ('ashlar', (1., .98, .92))
        ring(m, F, w, k, RAD, .56, .15, 13, mats, r); quoins(m, F, (0, 1), 3.2, F.H, r)
        for s in (-1, 1):          # jambs in long stones
            z = Z-FOOT
            while z < k-.1:
                t = min(r.uniform(.42, .62), k-z); a_, b_ = (w+s*RAD, w+s*(RAD+r.uniform(.42, .72))); a_, b_ = min(a_, b_), max(a_, b_); d = .10; q = F.at([a_, b_, b_, a_], [z+.01, z+.01, z+t-.01, z+t-.01], d); m.quad('ashlar', *q, None, np.array([.95, .97, .84])*r.uniform(.72, 1.)*(.7+.3*min(1, (z-Z+FOOT)/1.5))); x = b_ if s > 0 else a_; e_ = F.at([x]*4, [z+.01, z+.01, z+t-.01, z+t-.01], [d, 0, 0, d]); m.quad('ashlar', *(e_ if s > 0 else e_[::-1]), None, .5); z += t
        m.box('ashlar', [*F.at(w-RAD-.3, 0)[:2], Z+SPRING-.10], (.86, .34, .20), F.yaw(), .95, .9, ''); m.box('ashlar', [*F.at(w+RAD+.3, 0)[:2], Z+SPRING-.10], (.86, .34, .20), F.yaw(), .9, .9, '')
        v = Z-FOOT+5.35
        for a_, b_ in ((-.1, F.L+.1),): q = [F.at(x, v+j, d) for x, j, d in ((a_, 0, .16), (b_, 0, .16), (b_, .2, .16), (a_, .2, .16))]; m.quad('ashlar', *q, None, .95); m.quad('ashlar', q[3], q[2], F.at(b_, v+.2), F.at(a_, v+.2), None, .95); m.quad('ashlar', F.at(a_, v), F.at(b_, v), q[1], q[0], None, .45)
    for x in (-w, w): q = [P(x, OUT+e, FOOT), P(x, IN_, FOOT), P(x, IN_, H), P(x, OUT, H)]; q = q if x > 0 else q[::-1]; m.quad('bond', *q, None, tint(np.array(q))*.95)
    for x_ in (-w+1.15, w-1.15):          # leaning piers each side of the way
        q0, q1 = square(0, 0, .5)*[1.5, 1.3], square(0, 0, .5)*[1.2, .7]; F_ = [np.array([*(c+u*(x_+i)+n*(OUT+.55+j)), FOOT]) for i, j in q0], [np.array([*(c+u*(x_+i)+n*(OUT+.28+j)), Z+3.5]) for i, j in q1]
        for k in range(4): j = (k+1) % 4; q = np.array([F_[0][j], F_[0][k], F_[1][k], F_[1][j]]); nn = np.cross(q[1]-q[0], q[3]-q[0]); q = q if nn@(q.mean(0)-np.mean(F_[0]+F_[1], 0)) > 0 else q[::-1]; m.quad('bond', *q, None, tint(q))
        m.box('ashlar', [*(c+u*x_+n*(OUT+.28)), Z+3.5], (1.4, .95, .24), y, .95, .8, 'b'); m.solid([*(c+u*x_+n*(OUT+.5)), Z+1.], (1.45, 1.25, 5.), y)
    for i in np.linspace(-1.35, 1.35, 6): zt = Z+SPRING+math.sqrt(max(0, RAD**2-i*i)); m.beam('metal', P(i, .55, zt-.62), P(i, .55, zt+.05), .07, .07, .5, (.55, .60))          # the grille, drawn up into its slot
    for x in (-1, 1): m.solid(P(x*(w+RAD)/2, (OUT+IN_)/2, (FOOT+H)/2), (w-RAD, OUT-IN_, H-FOOT), y)
    m.solid(P(0, (OUT+IN_)/2, (Z+SPRING+RAD+H)/2), (2*RAD, OUT-IN_, H-Z-SPRING-RAD), y); yaw = math.atan2(-n[1], -n[0])
    LEAVES[side] = Mesh()
    for s in (-1, 1): leaf(LEAVES[side], P(s*(RAD-.06), -.55, Z+.04), yaw, 1.62, 4.02, 2.45, side=s if side in (1, 3) else -s, seed=side*3+s+1)          # both leaves stand open against the passage
    return f, g, P, o


def corbels(m, F, z0, skip=None):
    G = round(F.L/.85)
    for i in range(G):
        s = F.L*(i+.5)/G
        if skip and skip[0] < s < skip[1]: continue
        m.box('ashlar', [*(F.at(s, 0)[:2]), z0-.48], (.26, .40, .48), F.yaw(), .82, 1., 'tn')


def unlit(m):
    """The last window laid, with nobody behind it."""
    g = m.parts.get('openings')
    if g: g[-1] = (g[-1][0], g[-1][1], np.asarray(g[-1][2])*[.20, .30, .42], g[-1][3])


def east():
    m = Mesh(); r = np.random.default_rng(51); f, g, P, o = body(m, 1, STOREY, r, weather(Z, STOREY)); n = SIDES[1][2]; w = WIDE; q = np.array([P(-w, OUT, 0)[:2], P(w, OUT, 0)[:2], P(w, IN_, 0)[:2], P(-w, IN_, 0)[:2]]); s_ = inset(q, -.30); z0, z1 = STOREY, STOREY+2.75
    for k in range(4):          # the captain's room over the road: low, shuttered in reed, one window lit toward the city
        a_, b_ = s_[k], s_[(k+1) % 4]; F = Face([*a_, z0], [*b_, z0], [*a_, z1], [*b_, z1]); hs = []; tn = weather(z0-9, z1); at = {0: (.13, .33, .5, .67, .87), 1: (.5,), 2: (.2, .5, .8), 3: ()}[k]
        for i, x in enumerate(at):
            lit = k == 0 and i == 1; o_ = outline('round', F.L*x, .85, .9, 1.4, 2); hs.append(o_); opening(m, F, o_, .3, 'ashlar', rect=lambda uv, l=lit: cell(OPEN['win_grille'], uv), proud=.05); lit or unlit(m); band(m, F, o_, .17, .05, 'ashlar', (0, .08))
            if not lit and (k, i) in ((0, 0), (0, 3), (2, 1)): tilt(m, F, F.L*x, .85)
        if k == 3:          # the small door from the wall walk
            s = float((P(-w-.3, -1.24, 0)[:2]-a_)@((b_-a_)/F.L)); o_ = outline('round', s, 0., .98, 2.02, 4); hs.append(o_); opening(m, F, o_, .3, 'ashlar', back=False, proud=.06); band(m, F, o_, .2, .06, 'ashlar', (0, .1)); q_ = F.at([s-.5, s+.5, s+.5, s-.5], .012, [.05, .05, -.35, -.35]); m.quad('ashlar', *q_, None, .7); DOOR.append((F.at(s, 0, -.12), F.yaw())); o2 = outline('round', F.L-1.0, .95, .7, 1.2, 2); hs.append(o2); opening(m, F, o2, .3, 'ashlar', rect=lambda uv: cell(OPEN['dark'], uv), proud=.05); band(m, F, o2, .15, .05, 'ashlar', (0, .08))
        skin(m, F, hs, tn, step=5, rows=()); quoins(m, F, (0, 1), 0, F.H, r); corbels(m, F, z0, (s-.9, s+.9) if k == 3 else None)
        if k != 3: v = [F.at(x, .60+j, .08) for x, j in ((-.08, 0), (F.L+.08, 0), (F.L+.08, .16), (-.08, .16))]; m.quad('ashlar', *v, None, .95)
    m.poly('ashlar', np.column_stack((s_[::-1], np.full(4, z0))), None, .4); cap(m, s_, z1, .85, .56); m.solid(P(0, (OUT+IN_)/2+.0, z0+1.4), (2*w+.55, OUT-IN_+.55, 2.7), SIDES[1][3])
    for s in (-1, 1): pennant(m, P(s*3.3, OUT+.34, Z+5.15), .62, 1.55, SIDES[1][1], s+3)
    return m


DOOR = []; LEAVES = {}          # the captain's own door; each gate's two leaves, a piece of their own with the gate's slot


def tilt(m, F, s, y, w=.98, h=1.3, out=.55):
    """A reed shutter hung from its head and propped out."""
    from river import tilted
    tilted(m, [F.at(s-w/2, y+.35, out), F.at(s+w/2, y+.35, out), F.at(s+w/2, y+h, .07), F.at(s-w/2, y+h, .07)]); beam(m, F.at(s, y+.1, .05), F.at(s, y+.37, out-.02), .045, .045, .8)


def west():
    H = Z+7.4; m = Mesh(); r = np.random.default_rng(52); f, g, P, o = body(m, 3, H, r, weather(Z, H, .9), True); w = WIDE; a, u, n, y = SIDES[3]; q = np.array([P(-w, OUT, 0)[:2], P(w, OUT, 0)[:2], P(w, IN_, 0)[:2], P(-w, IN_, 0)[:2]]); w0 = H-.95; i = inset(q, .6); m.poly('ashlar', np.column_stack((i, np.full(4, w0))), None, .75)
    for k in range(4):
        j = (k+1) % 4; a_, b_ = q[k], q[j]; L = np.hypot(*(b_-a_)); v = (b_-a_)/L; m.quad('ashlar', [*a_, H], [*b_, H], [*i[j], H], [*i[k], H], None, .9); m.quad('bond', [*i[j], w0], [*i[k], w0], [*i[k], H], [*i[j], H], None, .7); merlons(m, a_, v, np.array([v[1], -v[0]]), 0 if k != 0 else L*.42, L, H, r, math.atan2(v[1], v[0]), 1.7, .5, .30, .12)
        if k == 0:          # the settlers' rubble and the keepers' mud where the head fell
            X = np.linspace(0, L*.42, 6); Y = [.95, .7, .82, .4, .52, .2]
            for x0, x1, h0, h1 in zip(X, X[1:], Y, Y[1:]):
                p0, p1, c0, c1 = a_+v*x0, a_+v*x1, a_+v*x0-n*.6, a_+v*x1-n*.6; m.quad('rubble', [*p0, H], [*p1, H], [*p1, H+h1], [*p0, H+h0], None, .95); m.quad('rubble', [*c1, H], [*c0, H], [*c0, H+h0], [*c1, H+h1], None, .75); m.quad('rubble', [*p0, H+h0], [*p1, H+h1], [*c1, H+h1], [*c0, H+h0], None, 1.02)
            m.quad('rubble', [*c0, H], [*a_, H], [*a_, H+.95], [*(a_-n*.6), H+.95], None, .7) if False else m.quad('rubble', [*(a_-n*.6), H], [*a_, H], [*a_, H+.95], [*(a_-n*.6), H+.95], None, .7)
    trunk(m, P(RAD-.13, OUT-.5, Z), P(RAD-.13, OUT-.5, Z+2.7), .12, .11, .8); trunk(m, P(RAD-.05, OUT-.5, Z+2.55), P(-.15, OUT-.5, Z+SPRING+RAD-.08), .10, .09, .8, cap=False); bind(m, P(RAD-.12, OUT-.5, Z+2.5), (0, 0, 1), .27, 5, .024)          # the keepers' prop under the haunch that slipped
    for s0, s1, d, sd in ((.05, 3.0, 5.6, 61), (2.6, 6.2, 2.3, 62), (6.3, 8.75, 6.2, 63)): climber.spill(m, Face(f.bl, f.br, f.tl, f.tr), s0, s1, climber.Look(cells=skins.LEAVES, leaf='leaf', stem='spar', flower=.06, size=1.5, full=.62, fine=False), drop=d, over=.05, seed=sd, holes=[(*o.min(0), *o.max(0))])
    pennant(m, P(3.4, OUT+.36, Z+5.1), .6, 2.3, u, 7); return m


def door():
    """The one door of the fort's houses and of its walk: split boards on ledges, two long straps, a bone pull."""
    m = Mesh(); leaf(m, (-.6, 0, 0), 0., 1.2, 2.2, 1.6, side=1, seed=2, thick=.07); trunk(m, (.40, -.10, .95), (.40, -.10, 1.22), .022, .02, 2.3, 5); return m


def toll():
    """What stands at the toll: the bar on its stones, the tally board that faces the guard, his reed shelter and the stone where a cart waits."""
    height = lambda x, y: float(hill.height(x, y)); m = Mesh(); c = np.array([-219., -36.]); d = np.array([1, 1])/math.sqrt(2); e = np.array([d[1], -d[0]]); y = math.pi/4; P = lambda s, t, z=0.: np.array([*(c+d*s+e*t), height(*(c+d*s+e*t))+z])
    for g in (-1, 1): m.box('rubble', P(g*2.6, 0, -.4), (.74, .7, 1.75), y+.04*g, .9, .9, 'b'); m.box('ashlar', P(g*2.6, 0, 1.35), (.86, .82, .17), y+.04*g, .85); m.solid(P(g*2.6, 0, .6), (.75, .7, 1.9), y)
    trunk(m, P(-3.1, -.46, .55), P(-1.45, -.46, 5.7), .10, .06, .95, 7, steps=2); m.box('ashlar', P(-3.2, -.46, .15), (.55, .42, .52), y+.1, .9, .85); bind(m, P(-3.12, -.46, .5), d_(d, .28), .62, 5, .024); trunk(m, P(-2.95, -.7, 1.15), P(-2.6, .5, 1.15), .05, .05, .7, 5); craft.rope(m, craft.sag(P(-1.5, -.46, 5.55), P(-2.95, -.75, .5), .25, 6), .018, ROPE, sides=3, tail=False)
    B = np.array([-218.1, -31.0]); z = height(*B); L = 2.0; v = np.array([math.cos(-.62), math.sin(-.62)]); q0, q1 = B-v*L/2, B+v*L/2; o = np.array([v[1], -v[0]])          # its face is turned to the wall, where the guard stands: a traveller sees its back
    for q in (q0, q1): trunk(m, [*q, z-.4], [*q, z+2.2], .075, .065, .85, bend=.02); m.solid([*q, z+1.], (.2, .2, 2.2))
    for i in range(5): h = z+.86+.235*i; k = .7+.08*(i % 3); beam(m, [*(q0-v*.08-o*.09), h], [*(q1+v*.08-o*.09), h], .035, .22, k, ends=False)
    for i, h in enumerate((1.84, 1.36)):          # knotted cords for every toll: no letter on it, a knot for each coin
        trunk(m, [*(q0-o*.15), z+h], [*(q1-o*.15), z+h], .022, .022, 1.1, 5)
        for j in range(5): s = .24+.34*j+.04*((i+j) % 2); l = .22+.05*((j*3+i) % 4); a_ = np.array([*(q0+v*s-o*.17), z+h]); craft.rope(m, [a_, a_-[0, 0, l*.5], a_-[0, 0, l]], .011, ROPE, sides=3, tail=False); trunk(m, a_-[0, 0, l-.02], a_-[0, 0, l+.07], .016, .009, 2.4, 4, cap=False)
    quad = np.array([q0-v*.3+o*.35, q1+v*.3+o*.35, q1+v*.3-o*.6, q0-v*.3-o*.6]); quad = quad if turn2(quad[1]-quad[0], quad[2]-quad[0]) > 0 else quad[::-1]; thatched(m, quad, z+2.12, lambda x: x*.7, .12, (), .5, .5, .10, seed=3, hips=False)
    A = np.array([-222.35, -30.3]); z = height(*A)+.0; X = [(-223.0, -31.5), (-223.0, -28.9), (-221.3, -28.9), (-221.3, -31.5)]          # the guard's shelter against the gate's pier
    for x, y_ in X: trunk(m, (x, y_, z-.4), (x, y_, z+2.35), .085, .075, .85, bend=.02); m.solid((x, y_, z+1.), (.2, .2, 2.4)); bind(m, (x, y_, z+2.12), (0, 0, 1), .2, 4, .018)
    canes(m, X[1], X[2], z-.1, 2.0, seed=5); matting(m, X[2], (-221.3, -30.0), z+.55, 1.3, seed=5); thatched(m, np.array([X[0], X[3], X[2], X[1]]), z+2.25, lambda x: 1.35*math.sin(min(x/1.3, 1)*1.4), .2, (), .5, .5, .13, seed=9); boards(m, (-222.95, -29.45), (1, 0), (0, 1), 1.55, .42, z+.5, .2, .06, .9, 4); [trunk(m, (x, -29.24, z-.2), (x, -29.24, z+.45), .06, .06, .8, 5) for x in (-222.6, -221.75)]; m.solid((-222.15, -29.24, z+.25), (1.5, .4, .55))
    return m


def d_(d, z): return (*d, z)


def apron(side, m, reach=5.5):
    """Worn setts that spill out of a gate and break up in the earth."""
    a, u, n, y = SIDES[side]; c = a+u*20; r = np.random.default_rng(side); S = np.linspace(0, reach, 5); t = np.linspace(-1, 1, 6); E = np.array([[c+u*(1.95+.32*s)*x*(1+(.0 if s < 1 else r.uniform(-.14, .12)))+n*(OUT+.35+s+(r.uniform(-.3, .5) if s > 1 else 0)) for x in t] for s in S]); H_ = hill.height(E[..., 0], E[..., 1])+.055; H_[0] = Z+.03; H_[-1] -= .14; H_[1:, [0, -1]] -= .12; k = np.ones((5, 6, 1))*np.linspace(1., .8, 5)[:, None, None]*np.array([1.05, .94, .72]); m.grid('court', np.dstack([E, H_]), E/4, k, True, True)


def setstone(m, c, l, b, yaw, r):
    """The head of one stone sunk in the ground: a six-cornered crown over a skirt that goes into the earth. c is the top's middle."""
    A = np.arange(6)*math.tau/6+r.uniform(-.28, .28, 6); k = r.uniform(.84, 1.12, 6); a, s = math.cos(yaw), math.sin(yaw); c = np.asarray(c, float); P = lambda q, d: np.array([[c[0]+(l*q*w*math.cos(t)*a-b*q*w*math.sin(t)*s)*.58, c[1]+(l*q*w*math.cos(t)*s+b*q*w*math.sin(t)*a)*.58, c[2]-d] for t, w in zip(A, k)]); T, S = P(.74, 0), P(1.18, .13); T[:, 2] += r.uniform(-.018, .012, 6); u = r.uniform(0, 1, 2); col = np.array([1.75, 1.6, 1.32])*r.uniform(.62, 1.05)
    m.poly('rock', T, (T[:, :2]-c[:2])*.7+u, col*1.05)
    for i in range(6): j = (i+1) % 6; m.quad('rock', S[i], S[j], T[j], T[i], [(S[i][:2]-c[:2])*.7+u, (S[j][:2]-c[:2])*.7+u, (T[j][:2]-c[:2])*.7+u, (T[i][:2]-c[:2])*.7+u], [col*.42, col*.42, col*.95, col*.95])


def road(line, seed, w=1.55):
    """The cart way as it lies in the earth: old setts sunk in mud, two ruts, broken edges. It never makes a step."""
    m = Mesh(); L = sh.LineString(line); r = np.random.default_rng(seed); N = max(3, round(L.length/.45)); D = np.linspace(0, L.length, N+1); C_ = np.array([L.interpolate(d).coords[0] for d in D]); C_[1:-1] = C_[1:-1]*.5+(C_[:-2]+C_[2:])*.25; t = np.gradient(C_, axis=0); t /= np.hypot(*t.T)[:, None]; v = np.column_stack((-t[:, 1], t[:, 0])); X = np.array([-1, -.70, -.30, .30, .70, 1]); W = 1+r.uniform(-.16, .16, (N+1, 2)); W[1:-1] = (W[:-2]+2*W[1:-1]+W[2:])/4; W[[0, -1]] = 1; W = w*W; E = np.array([[c+q*x*(W[i, 0] if x < 0 else W[i, 1]) for x in X] for i, (c, q) in enumerate(zip(C_, v))])
    sink = np.zeros((N+1, 6)); sink[:, [1, 2, 3, 4]] = [.03, .05, .05, .03]; sink[:, [0, 5]] = -r.uniform(.03, .13, (N+1, 2)); sink[:, [1, 4]] -= np.maximum(0, r.normal(-.03, .05, (N+1, 2))); H_ = hill.height(E[..., 0], E[..., 1])+sink          # mud comes over it unevenly
    k = np.ones((N+1, 6, 1))*np.array([.55, .74, 1.05, 1.05, .74, .55])[None, :, None]*np.array([1.1, .93, .68]); m.grid('court', np.dstack([E, H_]), E/4, k, True, True)
    for g in (0, 5):          # the stones that held its edge: river stone, no two of a size, trodden in, some gone
        s = .3
        while s < L.length-.3:
            l = r.uniform(.26, .62); s += l+r.uniform(.0, .05)
            if r.random() < .09: s += r.uniform(.1, .4); continue
            f = s/L.length*N; i = min(int(f), N-1); q = E[i, g]*(1-f+i)+E[i+1, g]*(f-i); c = C_[i]*(1-f+i)+C_[i+1]*(f-i); q = q+(c-q)/np.hypot(*(c-q))*r.uniform(-.02, .10); e = t[i]; setstone(m, (*q, float(hill.height(*q))+r.uniform(.015, .055)), l, r.uniform(.22, .36), math.atan2(e[1], e[0])+r.normal(0, .14), r)
    return m


def build():
    DOOR.clear(); e, w = east(), west(); a = toll(); apron(1, a, 4.); b = Mesh(); apron(3, b); import bluff
    b.add(road(bluff.ROAD[:-1]+[(-270.5, -35.2)], 5)); a.add(road(bluff.TOLL[1:], 6)); return dict(GateEast=e, GateWest=w, Toll=a, RoadWest=b)

