"""What is broken, and what stands alone: breaches and their stones, gateways, round walls, claws, and the green that has taken hold.

Laid by the rules of kits/xanmeer-stone/outside.py: a breach is a run of a tier of the same length and height. A place adds both folders to its path.
"""
import math
import random

import numpy as np

import xanlook as look
from lite import craft
from lite.mesh import Mesh
from outside import TRIM, WALL, batter, profile
from stones import SLAB, U, block, course, cuts, hull, noise, rot, weather


def rubble(m, F, nx, ny, mat='XanRock', tone=.8, k=4.):
    """A broken surface from F(s, t) with s and t from 0 to 1, faceted."""
    S, T = np.meshgrid(np.linspace(0, 1, nx+1), np.linspace(0, 1, ny+1)); P = np.array([[F(s, t) for s, t in zip(a, b)] for a, b in zip(S, T)]); UV = np.stack([P[..., 0]/k+P[..., 1]*.13, P[..., 2]/k+P[..., 1]/k*.8], -1); m.grid(mat, P, UV, tone*(1+.16*noise(P, 2.4).reshape(P.shape[:2]))[..., None]*np.ones(3), smooth=False)


def breach(L=4*U, h=2.44, who='old', bite=.72, deep=1.5, seed=1, spill=1.):
    """A run of the same length and height that has fallen in: its ends still stand in courses, its core shows, its stones lie before it."""
    m = Mesh(); R = random.Random(f'breach{L:.2f}{h}{seed}'); b = batter(h); rows, _ = profile(h, who); n = max(3, round(h/.44)); H = h/n; half = L*bite/2; mid = L/2+R.uniform(-.06, .06)*L
    edge = lambda s, z: half*(.42+.58*(z/h)**.8)+.18*math.sin(5*z+s*2+seed)
    face = lambda z: b+(.03-b)*min(z/(.52*h), 1)+(.10 if z > .55*h else 0)
    for i in range(n):
        z = i*H; e0, e1 = edge(-1, z+H/2), edge(1, z+H/2)
        for a, c, tip in ((0, mid-e0, 1), (mid+e1, L, 0)):
            if c-a < .12: continue
            q = cuts(R, c-a, .95, .22)
            for j, (s, e) in enumerate(zip(q, q[1:])):
                last = j == (len(q)-2 if tip else 0); D = .5+R.uniform(0, .5); block(m, (a+(s+e)/2, D/2-face(z+H/2)+R.uniform(-.02, .02), z), (e-s-.008, D, H-.006), rot(R.uniform(-.05, .05)*last), .032, 'd' if last else 'kd', SLAB if last or i == n-1 else WALL[who], R=R, rough=.30 if last else .08)
    lump = np.random.default_rng(seed+9).uniform(-1, 1, (9, 13))
    def core(s, t):
        x = -.04+s*(L+.08); w = np.clip(1-abs(x-mid)/(half*.95), 0, 1)
        if t > .999: return x, deep+.45, h-.03
        t = t/.875; back = .18+deep*w**.6*(.30+.70*t); j = lump[int(t*8), int(s*12)]; return x, back+.13*j, max(0, t*h*(1-.10*w)+.10*j*(0 < t < 1)) if t < 1 else h-.30*w
    rubble(m, core, 12, 8, tone=np.array([.52, .46, .38])*1.)
    def fill(p, w, d, h_, A, tone):                            # a stone of the fill: a box with its corners knocked, twelve triangles
        q = np.array([(i, j, k) for k in (-1, 1) for j in (-1, 1) for i in (-1, 1)], float)*(w/2, d/2, h_/2)*np.array([[R.uniform(.62, 1.05) for _ in range(3)] for _ in range(8)]) @ A.T+p
        for f_ in ((0, 1, 5, 4), (1, 3, 7, 5), (3, 2, 6, 7), (2, 0, 4, 6), (4, 5, 7, 6)): m.quad(SLAB if R.random() < .55 else 'XanRock', *q[list(f_)], None, tone*R.uniform(.85, 1.1))
    ny = max(5, round(h/.27)); nx = max(6, round(L/.40))
    for j in range(ny):
        for i in range(nx): s, t = (i+.5+.5*(j % 2)+R.uniform(-.3, .3))/nx, (j+.5+R.uniform(-.25, .25))/ny*.90; s = min(max(s, .0), 1.); x, y, z = core(s, t); w = L/nx*R.uniform(.85, 1.45); fill(np.array((x, y+.06+R.uniform(-.05, .09), z)), w, R.uniform(.34, .55), h/ny*R.uniform(.85, 1.35), rot(R.uniform(-.35, .35), R.uniform(-.16, .16), R.uniform(-.25, .25)), R.uniform(.55, .95))
    for i in range(int(13*spill*L/7)):                          # what came out of it
        far = R.random()**1.3; s = R.uniform(.35, 1.)*(1-.4*far); x = mid+R.uniform(-1, 1)*half*(.5+.8*far); y = .9-far*(3.0*spill+.4*h)-(b if far > .3 else 0); z = max(-.16*s, (.62-far*1.7)*h*.30) if y > -b else -.18*s
        A = rot(R.uniform(0, 6.3), R.uniform(-.5, .5), R.uniform(-.4, .4)); q = block(m, (x, y, z), (s*R.uniform(.7, 1.7), s*R.uniform(.5, 1.05), s*R.uniform(.42, .72)), A, .05, '', R=R, rough=.42); hull(m, q)
    for s, e in ((0, mid-edge(-1, h/2)), (mid+edge(1, h/2), L)):
        if e-s > .3: hull(m, [(x, y, z) for x in (s, e) for y, z in ((-b, 0), (.9, 0), (-.05, h), (.9, h))])
    hull(m, [(mid-half, .25, 0), (mid+half, .25, 0), (mid-half, deep*.9, h*.95), (mid+half, deep*.9, h*.95), (mid-half, deep+.6, 0), (mid+half, deep+.6, 0)]); return weather(m)


def grit(w=3., d=2., n=70, seed=1):
    """What the fall of great stones leaves on a floor: chips from a thumb's to a fist's size, thick near the middle, a few larger. No solid: a foot does not feel it."""
    m = Mesh(); R = random.Random(f'grit{w}{d}{n}{seed}')
    for i in range(n):
        r = R.random()**.75; a = R.uniform(0, 6.283); s = .035+.13*R.random()**3; p = np.array((r*w/2*math.cos(a), r*d/2*math.sin(a), 0)); k = 5; T = [R.uniform(0, .5)+j*math.tau/k for j in range(k)]; Q = [p+(s*R.uniform(.7, 1.2)*math.cos(t), s*R.uniform(.7, 1.2)*math.sin(t), -.005) for t in T]; U_ = [p+(q-p)*R.uniform(.45, .8)+(0, 0, s*R.uniform(.45, .95)) for q in Q]; c = R.uniform(.55, 1.1); mat = SLAB if R.random() < .7 else 'XanRock'
        for j in range(k): m.quad(mat, Q[j], Q[(j+1) % k], U_[(j+1) % k], U_[j], None, c*.8)
        o = sum(U_)/k
        for j in range(k): m.tris(mat, [U_[j], U_[(j+1) % k], o], [(v[0]/4, v[1]/4) for v in (U_[j], U_[(j+1) % k], o)], c)
    return m


def tumble(w=2.6, d=2., n=9, seed=1, big=.9):
    """A heap of fallen blocks to lie at the foot of anything broken."""
    m = Mesh(); R = random.Random(f'tumble{w}{d}{n}{seed}')
    for i in range(n):
        s = big*R.uniform(.45, 1.); r = R.random()**.7; a = R.uniform(0, 6.28); z = max(-.15*s, (.55-r)*big*1.0) if i > n//3 else -.12*s
        hull(m, block(m, (r*w/2*math.cos(a), r*d/2*math.sin(a), z), (s*R.uniform(.65, 1.7), s*R.uniform(.5, 1.05), s*R.uniform(.38, .75)), rot(R.uniform(0, 6.3), R.uniform(-.45, .45), R.uniform(-.35, .35)), .05, '', R=R, rough=.42))
    return weather(m)


def portal(w=2.1, h=3.1, who='old', lintel='eye', teeth=0, seed=1, deep=1.1):
    """A gateway that stands by itself or against a wall: two battered piers, a lintel of one stone, a carved band. teeth: fangs hanging from it."""
    m = Mesh(); R = random.Random(f'portal{w}{h}{who}{lintel}{teeth}{seed}')
    for s in (-1, 1):
        z = 0.; x = s*(w/2+.52)
        block(m, (x+s*.03, 0, 0), (1.24, deep+.24, .32), None, .045, 'd', R=R, rough=.1); z = .32
        while z < h-.05: q = min(R.uniform(.55, .85), h-z); q = h-z if h-z-q < .3 else q; block(m, (x+R.uniform(-.015, .015)+s*.05*(1-z/h), R.uniform(-.015, .015), z), (1.02+.12*(1-z/h), deep+.10*(1-z/h), q-.006), None, .04, 'd', R=R, rough=.12); z += q
        block(m, (x+s*.02, 0, .05), (.90, deep-.12, h-.06), None, .01, 'du', R=R, tone=.42)       # the heart of the pier, seen between its stones
        hull(m, [(x+i*.62, y*(deep/2+.1), k) for i in (-1, 1) for y in (-1, 1) for k in (0, h)])
        x0, y0, x1, y1 = look.PANEL[('keeper', 'tree', 'serpent', 'maze')[(seed+(s > 0)) % 4]]
        for f in (-1, 1): Q = [(x+f*a*-1*-.36, f*(deep/2+.075), b) for a, b in ((-1, .55), (1, .55), (1, .55+1.44), (-1, .55+1.44))]; Q = Q if f < 0 else [(2*x-q[0], q[1], q[2]) for q in Q]; Q = [(q[0], q[1], q[2]) for q in Q]; m.quad('XanRelief', *(Q if np.cross(np.subtract(Q[1], Q[0]), np.subtract(Q[2], Q[0]))[1]*f > 0 else Q[::-1]), [(x0, y0), (x1, y0), (x1, y1), (x0, y1)] if np.cross(np.subtract(Q[1], Q[0]), np.subtract(Q[2], Q[0]))[1]*f > 0 else [(x0, y1), (x1, y1), (x1, y0), (x0, y0)], 1.1)
    W = w+2.5; block(m, (0, 0, h), (W, deep+.16, .74), None, .05, '', R=R, rough=.06); v0, v1, z = look.BAND[lintel]; k = z/.56/4
    for f in (-1, 1): Q = [(-f*-1*a*(W/2-.12), f*(deep/2+.09), h+.09+b*.56) for a, b in ((-1, 0), (1, 0), (1, 1), (-1, 1))]; Q = Q if f < 0 else [(-q[0], q[1], q[2]) for q in Q]; g = np.cross(np.subtract(Q[1], Q[0]), np.subtract(Q[2], Q[0]))[1]*f > 0; uv = [(0, v0), (W*k, v0), (W*k, v1), (0, v1)]; m.quad(TRIM[who], *(Q if g else Q[::-1]), uv if g else uv[::-1], 1.05)
    block(m, (0, 0, h+.74), (W+.34, deep+.44, .26), None, .05, '', R=R, rough=.08); block(m, (0, 0, h+1.0), (W*.52, deep*.8, .34), None, .05, 'd', R=R, rough=.1); m.solid((0, 0, h+.5), (W, deep+.2, 1.))
    for i in range(teeth): x = (i-(teeth-1)/2)*w/teeth; long = .62-.16*abs(i-(teeth-1)/2)/max(1, teeth/2); block(m, (x, 0, h+.01), (.30, .34, long), rot(0, 0, math.pi), .03, 'd', R=R, taper=.82)
    return weather(m)


def drum(r=2.4, h=3.66, who='old', taper=.0, band=None, n=20, seed=1, cope=True):
    """A round wall of coursed stone, for a tower or a column: it stacks. band: a carved ring at its head."""
    m = Mesh(); R = random.Random(f'drum{r}{h}{seed}'); a = np.linspace(0, math.tau, n+1); k = round(math.tau*r/4)/n; r1 = r-taper; top = h-(.26 if cope else 0)
    m.lathe(WALL[who], (0, 0, 0), [(r, 0), (r+(r1-r)*.5, top*.5), (r1, top)], n, wraps=max(1, round(math.tau*r/4)), smooth=True)
    if band: v0, v1, z = look.BAND[band]; t = z*1.15; w = max(1, round(math.tau*r1*z/t/4)); [m.quad(TRIM[who], *[((r1+.05)*math.cos(q), (r1+.05)*math.sin(q), top-.16-t*(1-v)) for q, v in ((a[i], 0), (a[i+1], 0), (a[i+1], 1), (a[i], 1))], [(w*i/n, v0), (w*(i+1)/n, v0), (w*(i+1)/n, v1), (w*i/n, v1)]) for i in range(n)]
    if cope:
        c = max(8, round(math.tau*r1/1.25))
        for i in range(c): q = math.tau*(i+.5)/c; block(m, ((r1-.12)*math.cos(q), (r1-.12)*math.sin(q), top+R.uniform(-.01, .01)), (math.tau*(r1+.14)/c-.01, .62, .26), rot(q+math.pi/2), .04, '', R=R, rough=.08)
    for i in range(8): q = math.tau*(i+.5)/8; m.solid(((r-.5)*math.cos(q), (r-.5)*math.sin(q), h/2), (2*r*math.tan(math.pi/8), 1., h), q+math.pi/2)
    return weather(m)


def tube(m, path, r0, r1, col=(.62, .50, .36), sides=6, mat='XanRock', seed=0):
    """A root or a liana along a path, thinning from r0 to r1."""
    P = np.asarray(path, float); n = len(P); T = np.gradient(P, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1), 1e-9)[:, None]; g = np.random.default_rng(seed); a = np.linspace(0, math.tau, sides+1); ref = np.where(np.abs(T[:, 2:]) > .9, [[1., 0, 0]], [[0, 0, 1.]]); A = np.cross(T, ref); A /= np.maximum(np.linalg.norm(A, axis=1), 1e-9)[:, None]; B = np.cross(T, A)
    r = (r0+(r1-r0)*np.linspace(0, 1, n))*g.uniform(.88, 1.14, n); V = P[:, None]+r[:, None, None]*(np.cos(a)[None, :, None]*A[:, None]+np.sin(a)[None, :, None]*B[:, None]); run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; UV = np.stack([np.tile(np.linspace(0, .5, sides+1), (n, 1)), np.tile(run[:, None]/2, (1, sides+1))], -1); shade = g.uniform(.8, 1.05, n)[:, None, None]*np.asarray(col)
    q = V[1, 1]-V[0, 0]; flip = np.dot(np.cross(V[0, 1]-V[0, 0], V[1, 0]-V[0, 0]), V[0, 0]-P[0]) < 0; m.grid(mat, V, UV, np.broadcast_to(shade, V.shape), flip=flip)


def roots(h=2.44, wide=3.4, n=11, r=.17, out=1.5, trunk=True, seed=1):
    """The roots of a tree that has taken hold on a step: they grip its edge, wander down its face and go in at its foot. The step's edge is y 0, the tree stands at (0, .7, h): a game tree goes there."""
    m = Mesh(); R = random.Random(f'roots{h}{wide}{seed}'); b = batter(h); col = (.60, .50, .37); T = sorted((i+R.uniform(.2, .8))/n*2-1 for i in range(n))
    for i, t in enumerate(T):
        big = R.uniform(.45, 1.)*(1.15-.5*abs(t)); x1 = t*wide/2; x0 = t*.55; far = R.uniform(.35, 1.)*out; f0, f1, a0, a1 = R.uniform(0, 6.3), R.uniform(0, 6.3), R.uniform(.04, .16), R.uniform(.02, .08)
        S = np.linspace(0, 1, 10); face = [(x0+(x1-x0)*s**.75+a0*math.sin(3.2*s*math.pi+f0)*s+a1*math.sin(8*s+f1)*s, -.27-b*s-.05*math.sin(5*s+f1)*(s > .1), (h-.12)*(1-s)+.05) for s in S]; e = np.array(face[-1])
        path = [(x0*.7, .60, h+.50*big), (x0*.9, .28, h+.20), (x0, -.06, h+.12), (x0, -.27, h+.0), *face[1:], e+(R.uniform(-.12, .22)*np.sign(t+.01), -far*.4, -.01), e+(R.uniform(-.1, .5)*np.sign(t+.01), -far*.8, .0), e+(R.uniform(.0, .7)*np.sign(t+.01), -far, -.14)]
        tube(m, np.array(path, float), r*big, r*big*.30, col, 5, seed=i+seed*50)
        for q_ in range(2):                                     # threads that let go of it and find a joint
            k = R.randrange(4, len(path)-3); p = np.array(path[k], float); g = R.choice((-1, 1)); l_ = R.uniform(.25, .6); tube(m, craft.smooth_path([p, p+(g*l_*.35, -.02, -l_*.25), p+(g*l_*.55, .01, -l_*.7), p+(g*l_*.9, -.01, -l_*R.uniform(.8, 1.2))], .12), .026, .006, tuple(c_*.85 for c_ in col), 4, seed=i*7+q_)
        if i % 2: k = R.randrange(5, 9); p = np.array(path[k], float); g = R.choice((-1, 1)); tube(m, [p, p+(g*.12, -.03, -.16*h*.5), p+(g*.20, -.04-b*.1, -.16*h), (p[0]+g*.30, p[1]-.10-b*.2, max(-.05, p[2]-.42*h))], r*.34*big, r*.10, col, 4, seed=i*7)
    if trunk: a = np.linspace(0, math.tau, 13); m.lathe('XanRock', (0, .7, h-.05), [(.90, 0), (.58, .30), (.42, .80), (.33, 1.6), (.27, 2.4), (.24, 2.9)], 12, [.5, .55, .6, .6, .6, .6], wraps=2); P_, UV_, C_, N_ = m.parts['XanRock'][-1]; m.parts['XanRock'][-1] = (P_, UV_, C_*np.array([1., .80, .58]), N_); m.solid((0, .7, h+1.), (.9, .9, 2.1))
    return weather(m, damp=.6, green=.4)


def curtain(L=2.4, drop=1.0, y=-.30, seed=1, tone=1.):
    """Hanging moss along an edge: it starts at the origin and hangs from z 0. For lips, lintels, jaws and the slot of a roof."""
    m = Mesh(); R = random.Random(f'curtain{L}{drop}{seed}'); x = 0.
    while x < L-.2:
        w = R.uniform(.45, .9); d = drop*R.uniform(.55, 1.15); c = R.randrange(4); k = R.randrange(2); u0, u1 = c*.25+.012, c*.25+.238; v1, v0 = (.998, .56) if k == 0 else (.485, .06); yy = y+R.uniform(-.05, .05); o = R.uniform(-.06, .10)
        m.quad('XanMoss', (x, yy-o, -d), (x+w, yy+o, -d), (x+w, yy, .02), (x, yy, .02), [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], R.uniform(.7, .95)*tone); x += w*R.uniform(.6, 1.3)
    return m


def lianas(L=3.6, drop=2.6, n=9, seed=1):
    """Roots that have come through a roof and hang: along x from the origin, from z 0 down."""
    m = Mesh(); R = random.Random(f'lianas{L}{drop}{seed}')
    for i in range(n):
        x, y, d = L*(i+.5)/n+R.uniform(-.2, .2), R.uniform(-.25, .25), drop*R.uniform(.35, 1.); q = R.uniform(-.3, .3); p = [(x, y, .3)]+[(x+q*.6*t+.10*math.sin(5*t+i*2.1), y+q*.4*t+.09*math.sin(4.3*t+i*1.3), -d*t) for t in (.12, .28, .44, .60, .78, 1.)]; tone = np.array((.40, .33, .24))*R.uniform(.75, 1.15); tube(m, craft.smooth_path(p, .14), R.uniform(.022, .058), .004, tone, 7, seed=i)
        for k in range(2): c = p[2+(i+k) % 4]; e = d*R.uniform(.12, .30); a = R.uniform(0, 6.28); tube(m, craft.smooth_path([c, (c[0]+.10*math.cos(a), c[1]+.10*math.sin(a), c[2]-e*.4), (c[0]+.13*math.cos(a+.5), c[1]+.13*math.sin(a+.5), c[2]-e)], .10), .014, .003, tone*.95, 5, seed=i+k)
    return m


def claw(h=3.7, lean=1.35, r=.46, seed=1):
    """A curved claw of stone, as tall as two men, that leans over what it guards: its foot at the origin, its tip out over -y by `lean`."""
    m = Mesh(); t = np.linspace(0, 1, 9); P = np.stack([0*t, lean*(.35*np.sin(math.pi*t)-t**2.2), -.3+(h+.3)*np.sin(t*math.pi/2)**.9], -1); tube(m, P, r, .04, (.95, .93, .88), 9, 'XanCarve', seed); block(m, (0, 0, -.1), (r*2.9, r*2.9, .36), None, .05, 'd', R=random.Random(seed), rough=.08)
    for a, b in zip(P[::2], P[2::2]): hull(m, [p+np.array([x, y, 0])*r*k for p, k in ((a, 1.), (b, .7)) for x in (-1, 1) for y in (-1, 1)])
    return weather(m, damp=.8, green=.35)


PIECES = {f.__name__: f for f in (breach, tumble, portal, drum, roots, curtain, lianas, claw, grit)}
