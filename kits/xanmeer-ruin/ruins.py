"""What is broken, and what stands alone: breaches and their stones, gateways, round walls, claws, and the green that has taken hold.

Laid by the rules of kits/xanmeer-stone/outside.py: a breach is a run of a tier of the same length and height. A place adds both folders to its path.
"""
import math
import random

import numpy as np

import xanlook as look
from lite import grown
from lite import craft
from lite.mesh import Mesh
from outside import TRIM, WALL, batter, profile
from stones import broken, SLAB, U, block, course, cuts, hull, noise, rot, weather


def rubble(m, F, nx, ny, mat='XanRock', tone=.8, k=4.):
    """A broken surface from F(s, t) with s and t from 0 to 1, faceted."""
    S, T = np.meshgrid(np.linspace(0, 1, nx+1), np.linspace(0, 1, ny+1)); P = np.array([[F(s, t) for s, t in zip(a, b)] for a, b in zip(S, T)]); UV = np.stack([P[..., 0]/k+P[..., 1]*.13, P[..., 2]/k+P[..., 1]/k*.8], -1); m.grid(mat, P, UV, tone*(1+.16*noise(P, 2.4).reshape(P.shape[:2]))[..., None]*np.ones(3), smooth=False)


def breach(L=4*U, h=2.44, who='old', bite=.72, deep=1.5, seed=1, spill=1., ledge=1.5):
    """A run of the same length and height that has fallen in: its ends still stand in courses, its core shows, its stones lie before it, no further out than `ledge`."""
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
    import carved
    q = h/2.44; carved.laid(m, 'torn', q, (0, .02, 0), wide=L/7.3152/q, deep=1.)
    for i in range(int(11*spill*L/7)):                          # what came out of it
        far = R.random()**1.3; s = R.uniform(.45, 1.15)*(1-.35*far); x = mid+R.uniform(-1, 1)*half*(.5+.8*far); y = max(.9-far*(3.0*spill+.4*h)-(b if far > .3 else 0), -ledge+.5*s); z = -.17*s
        A = rot(R.uniform(0, 6.3), R.uniform(-.5, .5), R.uniform(-.4, .4)); hull(m, broken(m, (x, y, z), (s*R.uniform(.7, 1.7), s*R.uniform(.5, 1.05), s*R.uniform(.42, .72)), A, R, tone=R.uniform(.8, 1.04), snaps=R.randint(1, 3)))
    for s, e in ((0, mid-edge(-1, h)+.10), (mid+edge(1, h)-.10, L)):
        if e-s > .15: m.quad('XanFlag', (s, .25, h-.030), (e, .25, h-.030), (e, 2.05, h-.030), (s, 2.05, h-.030), None, .9)
    x = mid-half*1.02
    while x < mid+half:                                         # the bed that was under the next step, hanging where its stones have not gone yet
        w = R.uniform(.35, .85); D = R.uniform(.55, 1.05); block(m, (x+w/2, 2.05-D/2+.12, h-.46-.10*R.random()), (w*1.02, D, .50), rot(R.uniform(-.1, .1), R.uniform(-.10, .03), R.uniform(-.05, .05)), .05, 'k', SLAB if R.random() < .6 else 'XanRock', R.uniform(.55, .85), R, .34); x += w
    # The ragged opening widens upwards. Carry the end piers only
    # to the edge of the last surviving course at the top.
    for side, end in ((-1, 0.), (1, L)):
        foot = mid+side*edge(side, H/2)
        lip = mid+side*max(edge(side, h), edge(side, h-H/2))
        if (end-lip)*side > .12:
            hull(m, [(x, y, z) for z, tip, face_ in ((0, foot, -b), (h, lip, -.05))
                     for x in (end, tip) for y in (face_, .9)])
    m.quad('XanFlag', (0, -1.35, -.03), (L, -1.35, -.03), (L, .6, -.03), (0, .6, -.03), None, .8)      # the step below runs on under it
    hull(m, [(mid-half, .25, 0), (mid+half, .25, 0), (mid-half, deep*.9, h*.95), (mid+half, deep*.9, h*.95), (mid-half, deep+.6, 0), (mid+half, deep+.6, 0)]); return weather(m)


def wash(w=1.8, d=.82, seed=1):
    """Stone dust swept into a joint, centre on the floor. No solid."""
    m = Mesh()
    rng = np.random.default_rng(seed)
    x,y = np.meshgrid(np.linspace(-1,1,27),np.linspace(-1,1,15))
    z = .047*(.8-x*x-y*y)+rng.uniform(-.018,.014,x.shape)
    p = np.stack([x*w/2,y*d/2,z],-1)
    m.grid('XanRock',p,p[:,:,:2]/1.8,np.array((.69,.55,.41))*rng.uniform(.64,1.16,(*x.shape,1)))
    for i in range(164):
        u,v = rng.uniform(-.91,.91,2)
        size = rng.uniform(.008,.024)+.064*rng.random()**6
        centre = (u*w*.5,v*d*.5,max(0,.047*(.8-u*u-v*v))-.004)
        angles = np.linspace(0,math.tau,7)
        r = rng.uniform(.64,1.23,6)
        a = np.r_[r,r[0]]
        ring = np.column_stack([a*np.cos(angles),a*np.sin(angles)*.77,np.zeros(7)])
        rock = np.stack([ring-(0,0,.37),ring*.72+(0,0,.29),ring*.19+(.12,.04,.57)])
        q = centre+size*rock
        m.grid(SLAB,q,q[:,:,:2]/1.3,rng.uniform(.5,1.15),smooth=False)
    return m


def grit(w=3., d=2., n=70, seed=1):
    """What the fall of great stones leaves on a floor: chips from a thumb's to a fist's size, thick near the middle, a few larger, their edges blunt with age. No solid: a foot does not feel it."""
    m = Mesh(); R = random.Random(f'grit{w}{d}{n}{seed}')
    for i in range(n):
        r = R.random()**.75; a = R.uniform(0, 6.283); s = .022+.12*R.random()**3.4; x, y = r*w/2*math.cos(a), r*d/2*math.sin(a); M_ = SLAB; t = R.uniform(.82, 1.08)
        broken(m, (x, y, -.10*s), (s*R.uniform(1., 1.9), s*R.uniform(.7, 1.1), s*R.uniform(.45, .85)), rot(R.uniform(0, 6.3), R.uniform(-.2, .2), R.uniform(-.2, .2)), R, M_, t, snaps=R.randint(1, 3))
    return m


def fallen(size=.9, seed=1):
    """One block that fell: laid by `Place.heap`, each on what lies under it."""
    m = Mesh(); R = random.Random(f'fallen{size}{seed}'); s = size*R.uniform(.75, 1.05); hull(m, broken(m, (0, 0, -.14*s), (s*R.uniform(.9, 1.7), s*R.uniform(.6, 1.), s*R.uniform(.42, .70)), rot(0, R.uniform(-.22, .22), R.uniform(-.2, .2)), R, tone=R.uniform(.78, 1.04), snaps=R.randint(1, 3))); return weather(m, green=.16)


def tumble(w=2.6, d=2., n=9, seed=1, big=.9):
    """A heap of fallen blocks to lie at the foot of anything broken."""
    m = Mesh(); R = random.Random(f'tumble{w}{d}{n}{seed}')
    for i in range(n):
        s = big*R.uniform(.45, 1.); r = R.random()**.7; a = R.uniform(0, 6.28); z = max(-.15*s, (.55-r)*big*1.0) if i > n//3 else -.12*s
        hull(m, block(m, (r*w/2*math.cos(a), r*d/2*math.sin(a), z), (s*R.uniform(.65, 1.7), s*R.uniform(.5, 1.05), s*R.uniform(.38, .75)), rot(R.uniform(0, 6.3), R.uniform(-.45, .45), R.uniform(-.35, .35)), .038*s, '', R=R, rough=.46, tone=R.uniform(.78, 1.05)))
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
        for f in (-1, 1):
            block(m, (x, f*deep/2, .49), (.85, .26, 1.56), None, .035, '', R=random.Random(seed))
            Q = [(x-f*a*.36, f*(deep/2+.134), b) for a, b in
                 ((-1, .55), (1, .55), (1, 1.99), (-1, 1.99))]
            m.quad('XanRelief', *Q, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 1.1)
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


def roots(h=2.44, wide=3.4, trunk=True, thick=1., foot=True, near=True, over=.10, seed=1, bole=1., mat=False):
    """trunk: the roots of a fig that has taken hold on a step: buttresses leave its bole, run to the step's edge, come over it and go down the face with all their forks, into the joints and into the ground at its foot. The step's edge is y 0, the tree stands at (0, .7, h): a game tree goes there.
    Without it: a great root that came through a roof and grips a wall `h` high at y 0 all the way down, its foot run out over the floor towards -y. thick: how stout it is; seed: another way it took. foot=False: it ends in the wall, where people need the floor. near=False: for what is only seen from across a pool, at half the cost. bole: how much stouter its one main trunk is than the rest. over: how far it comes across the wall's head first. mat: a second generation of feeding roots in the joints below a standing fig."""
    m = Mesh(); R = random.Random(f'roots{h}{wide}{trunk}{seed}'); S = look.BARK; F = grown.wall((0, -.05 if trunk else 0, 0), (1, 0, 0), (0, -1, 0)); col = (1., .97, .90)
    if trunk:
        grown.spread(m, (0, .7, h), S, r=.15*thick, n=10, long=.95, ground=lambda x, y: h, trunk=.03, seed=seed, col=col, moss=.2); n = max(4, round(wide/.85))
        Gr = np.random.default_rng(seed+50); e_ = .34*h; face = lambda z: .24 if z > h-.25 else .19 if z > h-.45 else .10 if z > e_+.17 else .19 if z > e_ else .33 if z > .36 else .36+.34*(.36-z); n += 4
        for i in range(16):                                     # the strands its bole is made of, grown together to above a man's head
            a = math.tau*i/16+Gr.uniform(-.1, .1); tw = Gr.uniform(-.5, .5); hh = Gr.uniform(1.3, 2.9); q = lambda r_, t_, z_: np.array((r_*math.cos(a+t_), .7+r_*math.sin(a+t_), h+z_)); grown.root(m, grown.smooth(np.array([q(.20, tw, hh), q(.25, tw*.7, hh*.72), q(.29, tw*.4, hh*.42), q(.36, tw*.1, .28), q(.56, 0, .06), q(.84, -tw*.2, -.04)]), 2), Gr.uniform(.045, .085)*thick, .05*thick, S, 'bark', None, np.array(col)*Gr.uniform(.8, 1.05), .25, seed*41+i, .0)
        made = []
        for i in range(n):                                      # each leaves the bole, swells over the edge, and lies in every hollow of the face down to the ground
            lead = i % 3 == 0; r0 = (Gr.uniform(.12, .17) if lead else Gr.uniform(.05, .085))*thick; x0 = wide*((i+.5)/n-.5)*.62; x = x0; drift = Gr.normal(0, .16)+.35*x0/wide; P_ = [(x0*.18, .62, h+.34*(1+lead)), (x0*.55, .36, h+.10), (x0*.86, .08, h+r0*.45)]; z = h; low_ = -.02 if lead or Gr.random() < .5 else h*Gr.uniform(.08, .45); walk = 0.
            while z > low_:
                P_.append((x, -(face(max(z, 0))+.42*r0), z)); dz = Gr.uniform(.13, .24); z -= dz; walk = .72*walk+Gr.normal(0, .55); x += dz*(drift+walk); x = float(np.clip(x, -wide*.62, wide*.62))
            f_ = face(0)+.42*r0; L_ = Gr.uniform(.5, 1.5) if lead else .25
            if low_ < 0: P_ += [(x+drift*.1, -f_-.10, .03), (x+drift*.4*L_, -f_-.5*L_, .035), (x+drift*.9*L_, -f_-L_, -.09)]
            X = grown.smooth(np.array(P_), 2); grown.root(m, X, r0, r0*(.38 if low_ < 0 else .16), S, 'bark', None, np.array(col)*Gr.uniform(.82, 1.06), .28, seed*19+i, .6); made.append(X)
            for k_ in range(3 if lead else 1):                  # forks that leave at a slant and lie on the stone as it does
                at_ = int(len(X)*Gr.uniform(.34, .72)); q0 = X[at_]; s_ = (-1)**(k_+i); z, x_ = q0[2], q0[0]; Q_ = [q0]; stop = max(-.02, z-h*Gr.uniform(.25, .7)); sl = s_*Gr.uniform(.6, 1.5); rr = r0*Gr.uniform(.35, .6)
                while z > stop: dz = Gr.uniform(.09, .16); z -= dz; x_ += dz*(sl+Gr.normal(0, .3)); sl *= .88; Q_.append((x_, -(face(max(z, 0))+.4*rr), z))
                len(Q_) > 2 and grown.root(m, grown.smooth(np.array(Q_), 2), rr, rr*.22, S, 'bark', None, np.array(col)*Gr.uniform(.78, 1.), .28, seed*23+i*5+k_, .5)
        if mat:
            # The big roots bridge hollows. The finer ones creep into them
            # and come out below, following the changing wall profile.
            def stone(x, z):
                return np.array((x, -face(z)+.04, z)), np.array((0., -1., 0.))
            for j, strand in enumerate(made[::2]):
                x, _, z = strand[np.argmin(abs(strand[:, 2]-.88*h))]
                grown.grip(m, stone, (x, z), S, r=.052, long=h*.98,
                           way=((-1)**j*.55, -1), seed=seed*37+j, forks=3,
                           wander=.48, grip=.35, col=col, moss=.36, head=.12,
                           bounds=(-.52*wide, .52*wide, 0., h))
        m.solid((0, .7, h+1.), (.7, .7, 2.1))
    else:
        for i, (x, r, q) in enumerate(((0., .15, 0), (.20, .09, 1), (-.26, .075, 2), (.52, .05, 3))): grown.grip(m, F, (x*(1 if seed % 2 else -1), h-.01), S, r=r*thick*(bole if q == 0 else 1.), long=h*1.12, way=(R.uniform(-.35, .35), -1), pull=(R.uniform(-.12, .12), -1), seed=seed*13+q, forks=4 if r > .08 else 2, wander=.30, grip=.12, col=col, moss=.15, bounds=(-wide/2, wide/2, .0, h+.05), head=over, near=near, hair=near)
        if foot: grown.spread(m, (R.uniform(-.1, .1), -.10, .02), S, r=.11*thick, n=4, long=min(1.3, wide*.45), ground=lambda x, y: 0., trunk=.08, seed=seed+3, col=col, facing=(-math.pi/2, 1.25))
        grown.hang(m, [(x, -.06, h-.05-R.uniform(0, .3)) for x in np.linspace(-wide*.32, wide*.32, 9)], S, long=.55, seed=seed, out=(0, -1, 0))
    return m


def beard(L=2.4, long=.55, n=34, seed=1):
    """Root hair that hangs from under a coping where the wall behind never dries: along x from the origin, from z 0 down, its wall towards +y."""
    m = Mesh(); R = random.Random(f'beard{L}{seed}'); grown.hang(m, [(L*(i+R.random())/n, -.02-R.uniform(0, .06), -.01) for i in range(n)], look.BARK, long=long, seed=seed, out=(0, -1, 0), each=3); return m


def moss_skin(way, L=2.4, much=.25, thick=.03, seed=1, fringe=0., tone=1.2, ragged=False):
    """Moss that has grown over an edge, a step or a wall as one thick skin: along x from the origin. way: the (y, z) line of the stone under it, from its top inwards out over the lip (-y) and down; the skin follows that, thick in the middle of each patch and running out to nothing, so that the stone shows between. much: -.5 a few cushions, 0 half, .6 nearly all. fringe: how long it hangs at its lower edge, 0 for a floor. No solid."""
    m = Mesh(); g = np.random.default_rng(seed); W = np.array(way, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(W, axis=0), axis=1))]; nt = max(4, round(s[-1]/.065)); nx = max(4, round(L/.085)); T, X = np.linspace(0, s[-1], nt+1), np.linspace(0, L, nx+1); Y, Z = (np.interp(T, s, W[:, i]) for i in (0, 1)); d = np.stack([np.gradient(Y), np.gradient(Z)], 1); d /= np.maximum(np.linalg.norm(d, axis=1), 1e-9)[:, None]
    A, B = np.meshgrid(X, T); q = np.stack([A+seed*7.3, B, 0*A+seed], -1).reshape(-1, 3); N_ = (1.1*noise(q, 2.1, seed)+.6*noise(q, 6.3, 3.)+.28*noise(q, 15., 5.)).reshape(A.shape); low = s[-1]*(.62+.34*noise(np.c_[X*2.6, 0*X+seed, 0*X], 1., 2.)); edge = np.minimum(np.minimum(A, L-A)/.25, np.minimum(B/.12+.2, (low[None]-B)/.16)); w_ = 1.3*np.clip(1-edge, 0, 2); v = np.clip(N_+much+max(0., .45-float((N_+much-w_).max())), -1, 1.1)-w_; H = .004+np.where(v > 0, thick*np.clip(v, 0, 1)**.7, 0)+.006*g.uniform(-1, 1, A.shape)*(v > .25)
    if ragged:
        # Vary the patch boundary along both axes. Bury the fine fringe in
        # the stone between tufts so a cutoff never shows as a square seam.
        field = noise(q, 4.4, seed+11).reshape(A.shape)
        v -= .40*field + .53*np.exp(-np.minimum(A, L-A)/.23)
        A += g.uniform(-.32, .32, A.shape)*(L/nx)
        H = thick*np.clip(v, 0, 1)**.67 + .011*field + .016*np.clip(v*3, -1, 0)
    P = np.stack([A, Y[:, None]+d[:, 1:]*H, Z[:, None]-d[:, :1]*H], -1); C = (np.clip(.62+.50*np.clip(v, 0, 1), .5, 1.1)*g.uniform(.86, 1.08, A.shape)*tone)[..., None]*np.ones(3); keep = np.maximum.reduce([v[:-1, :-1], v[1:, :-1], v[:-1, 1:], v[1:, 1:]]) > -.26
    dP = np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0)); dP /= np.maximum(np.linalg.norm(dP, axis=-1, keepdims=True), 1e-9); O = np.stack([0*A, np.broadcast_to(d[:, 1:], A.shape), np.broadcast_to(-d[:, :1], A.shape)], -1); dP *= np.sign((dP*O).sum(-1, keepdims=True)+1e-9); UV = np.stack([A, B], -1)/.7; gA, gB = np.abs(np.gradient(v, axis=1)), np.abs(np.gradient(v, axis=0)); V_ = np.clip((v+.30)/.45, .02, .98); J, JU = [], []; face = lambda a, b, c: np.dot(np.cross(P[b]-P[a], P[c]-P[a]), O[a]) > 0; I = []
    for i, j in zip(*np.nonzero(keep)):
        a, b, c, e = (i, j), (i, j+1), (i+1, j+1), (i+1, j); t_ = [t if face(*t) else t[::-1] for t in ((a, b, c), (a, c, e))]
        if min(v[a], v[b], v[c], v[e]) > .13: I += t_
        else: k_ = 1 if gA[a] > gB[a] else 0; J += t_; JU += [[(UV[q_][k_], V_[q_]) for q_ in t] for t in t_]      # the edge of a patch: its sheet thins to single shoots as the growth does
    if J: J = np.array(J); K = (J[..., 0], J[..., 1]); m.tris('XanFrond', P[K], np.array(JU), C[K], dP[K])
    if I: I = np.array(I); K = (I[..., 0], I[..., 1]); m.tris('XanTurf', P[K], UV[K], C[K], dP[K])
    if fringe:
        for j in range(nx):                                      # what hangs from its lower edge
            w_ = np.nonzero(v[:, j] > .05)[0]
            if len(w_) and abs(d[w_[-1], 1]) > .8 and g.random() < .62: p = P[w_[-1], j]; l = fringe*g.uniform(.5, 1.3); c = int(g.integers(4)); w = g.uniform(.10, .20); m.quad('XanMoss', (p[0]-w/2, p[1]-.012, p[2]-l), (p[0]+w/2, p[1]-.012, p[2]-l), (p[0]+w/2, p[1]-.004, p[2]+.03), (p[0]-w/2, p[1]-.004, p[2]+.03), [(c*.25+.02, .56), (c*.25+.23, .56), (c*.25+.23, .99), (c*.25+.02, .99)], np.array((.50, .56, .30))*g.uniform(.7, 1.))
    return m


def trail(path, r=.14, forks=5, seed=1):
    """A great root that left its wall and went to look for water: along `path` (x, y, z), thinning, with forks to both sides that dip into the ground."""
    m = Mesh(); g = np.random.default_rng(seed); X = grown.smooth(np.array(path, float), 3); col = np.array((1., .97, .90)); grown.root(m, X, r, r*.22, look.BARK, 'bark', None, col, .3, seed, .4)
    for i in range(forks):
        k = int(len(X)*(.25+.62*(i+g.random()*.6)/forks)); k = min(k, len(X)-2); t = X[k+1]-X[k]; t /= np.linalg.norm(t); o = np.array((-t[1], t[0], 0))*(-1)**i; l = g.uniform(.7, 1.6); q = X[k]; grown.root(m, grown.smooth(np.array([q, q+(t*.35+o*.18)*l+(0, 0, .05), q+(t*.70+o*.45)*l+(0, 0, -.05), q+(t*1.0+o*.62)*l+(0, 0, -.38)]), 2), r*(1-.6*k/len(X))*.55, .012, look.BARK, 'bark', None, col*g.uniform(.8, 1.), .3, seed*7+i, .4)
    return m


def cut_fall(w=1.9, d=1.0, h=.85, pitch=.3, roll=.2, n=2, seed=1):
    """Cut stone that came down in one lump: `n` blocks of a course still held by their bed, tipped over, their arrises knocked and one corner gone. Its foot is the lowest corner, at z 0."""
    m = Mesh(); R = random.Random(f'cutfall{w}{d}{h}{seed}'); A = rot(0, pitch, roll); x = -w/2; Q = []
    for i in range(n):
        l = w/n*R.uniform(.86, 1.14); c = A @ np.array((x+l/2, R.uniform(-.03, .03), R.uniform(-.02, .02))); Q.append(np.asarray(block(m, c, (l-.012, d*R.uniform(.96, 1.04), h), A, .055, '', R=R, rough=.22, tone=R.uniform(.86, 1.04)))); x += l
    low = min(float(P[..., 2].min()) for rows in m.parts.values() for P, *_ in rows)
    for rows in m.parts.values():
        for i, (P, UV, C, N) in enumerate(rows): rows[i] = (P-(0, 0, low), UV, C, N)
    [hull(m, q-(0, 0, low)) for q in Q]; return weather(m, damp=.9, green=.5)


def curtain(L=2.4, drop=1.0, y=-.30, seed=1, tone=1.):
    """Hanging moss along an edge: it starts at the origin and hangs from z 0. For lips, lintels, jaws and the slot of a roof."""
    m = Mesh(); R = random.Random(f'curtain{L}{drop}{seed}'); x = 0.
    while x < L-.2:
        w = R.uniform(.45, .9); d = drop*R.uniform(.55, 1.15); c = R.randrange(4); k = R.randrange(2); u0, u1 = c*.25+.012, c*.25+.238; v1, v0 = (.998, .56) if k == 0 else (.485, .06); yy = y+R.uniform(-.05, .05); o = R.uniform(-.06, .10)
        m.quad('XanMoss', (x, yy-o, -d), (x+w, yy+o, -d), (x+w, yy, .02), (x, yy, .02), [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], R.uniform(.7, .95)*tone); x += w*R.uniform(.6, 1.3)
    return m


def lianas(L=3.6, drop=2.6, n=9, seed=1, curling=False):
    """Roots that have come through a roof and hang: along x from the origin, from z 0 down, each with the hair it has put out to find water."""
    m = Mesh(); R = random.Random(f'lianas{L}{drop}{seed}'); S = look.BARK; tips = []
    if curling:
        for i in range(n):
            x, d = L*(i+.5)/n, drop*R.uniform(.3,.92)
            a = R.uniform(0,6.28)
            path = np.array([(x+.117*math.sin(7*t+a),.109*math.cos(6*t+a),.16-d*t)
                             for t in np.linspace(0,1,22)])
            grown.root(m,path,R.uniform(.014,.033),.0006,S,seed=41*seed+i,moss=.36)
            for j in (4,9,15):
                fork = np.array([path[j]+(.085*math.sin(4*t)*(-1)**j,.093*math.sin(t*5),-d*.42*t)
                                 for t in np.linspace(0,1,10)])
                grown.root(m,fork,.009,.0005,S,seed=i*17+j)
                tips.append(fork[5])
        grown.hang(m,tips,S,long=.42,r=.004,seed=seed,each=4)
        return m
    for i in range(n):
        x, y, d = L*(i+.5)/n+R.uniform(-.2, .2), R.uniform(-.25, .25), drop*R.uniform(.35, 1.); q = R.uniform(-.3, .3); w = lambda t: (x+q*.6*t+.10*math.sin(5*t+i*2.1), y+q*.4*t+.09*math.sin(4.3*t+i*1.3), -d*t); grown.root(m, [(x, y, .3), *[w(t) for t in np.linspace(.1, 1, 9)]], R.uniform(.030, .062), .005, S, seed=seed*31+i, col=np.array((1., .95, .88))*R.uniform(.8, 1.1), sides=7)
        for k in range(2): t = R.uniform(.25, .7); c = np.array(w(t)); a = R.uniform(0, 6.28); e = d*R.uniform(.15, .35); grown.root(m, [c, c+(.09*math.cos(a), .09*math.sin(a), -.30*e), c+(.14*math.cos(a+.5), .14*math.sin(a+.5), -.7*e), c+(.11*math.cos(a+.9), .11*math.sin(a+.9), -e)], .016, .003, S, seed=i*7+k, sides=5)
        tips += [w(t) for t in (.35, .6, .85, .99)]
    grown.hang(m, tips, S, long=.5, seed=seed, each=2); return m


def ragged(L=3.6, seed=1, mat='XanInner'):
    """The edge of a hole in a stone roof, where slabs broke off: stumps of every length, some hanging by a corner, with the dust and green of years on them. Along x from the origin, the hole towards -y, the roof's face at z 0."""
    m = Mesh(); R = random.Random(f'ragged{L}{seed}'); x = 0.
    while x < L:
        w = R.uniform(.22, .62); d = .12+.52*R.random()**1.7; t = R.uniform(.20, .38); block(m, (x+w/2, .20-d/2, -.06-.10*R.random()), (w*1.04, d+.5, t), rot(R.uniform(-.16, .16), R.uniform(-.13, .05), R.uniform(-.07, .07)), .05, '', SLAB, R.uniform(.55, .85), R, .46)
        if R.random() < .55: e = R.uniform(.12, .26); block(m, (x+w*R.uniform(.2, .8), -d*.55-.05, -.12-e*.4), (e*1.5, e, e*.8), rot(R.uniform(0, 6), R.uniform(-.5, .5)), e*.16, '', SLAB, .6, R, .5)
        x += w
    return weather(m, damp=.01, green=.5)


def claw(h=3.7, lean=1.35, r=.46, seed=1):
    """A curved claw of stone, as tall as two men, that leans over what it guards: its foot at the origin, its tip out over -y by `lean`."""
    m = Mesh(); t = np.linspace(0, 1, 9); P = np.stack([0*t, lean*(.35*np.sin(math.pi*t)-t**2.2), -.3+(h+.3)*np.sin(t*math.pi/2)**.9], -1); tube(m, P, r, .04, (.95, .93, .88), 9, 'XanCarve', seed); block(m, (0, 0, -.1), (r*2.9, r*2.9, .36), None, .05, 'd', R=random.Random(seed), rough=.08)
    for a, b in zip(P[::2], P[2::2]): hull(m, [p+np.array([x, y, 0])*r*k for p, k in ((a, 1.), (b, .7)) for x in (-1, 1) for y in (-1, 1)])
    return weather(m, damp=.8, green=.35)


PIECES = {f.__name__: f for f in (breach, tumble, portal, drum, roots, curtain, lianas, claw, grit, wash, ragged, fallen)}


def _soft_bend(knots):
    """Round each turn twice. Unlike interpolation, stay inside the control polygon."""
    p = np.asarray(knots, float)
    for _ in range(2):
        d = np.diff(p, axis=0)*.25
        p = np.vstack([p[0], np.stack([p[:-1]+d, p[1:]-d], 1).reshape(-1, 3), p[-1]])
    return p


def coping_roots(width=.58, height=.46, drop=1.4, spread=1.6, seed=0, colour=(.89, .88, .73)):
    """Roots in the seam behind a coping. Local y=0 is its back, -width its front.
    Follow its nose and soffit back to the retaining wall. Positive x runs along it."""
    m = Mesh()
    rng = np.random.default_rng(seed)
    bark = look.BARK
    # A common crown splits before the lip. Keep the walk behind it clear.
    edge = -width-.06
    for i in range(3+seed % 4):
        r = (.083 if not i else rng.uniform(.026, .066))*min(1., spread/1.4)
        x = spread*rng.uniform(-.55, .55) if i else spread*rng.uniform(-.18, .18)
        end = rng.uniform(.56, 1.)*drop
        bend = rng.uniform(-.28, .28)
        nose = edge-rng.uniform(.012, .085)
        knots = [(0, .01, -.04), (x*.15, .05, .14), (x*.22, .032, height-.063),
                 (x*.32, -.075, height+.022), (x*.57, edge*.49, height+r*.39),
                 (x-.035, edge+.21, height+.028), (x, nose, height-.021),
                 (x+.045, nose-.022, height*.62), (x+bend*.37, nose+.02, .063),
                 (x+bend*.58, nose+.125, -.064), (x+bend*.91, edge*.44, -.055),
                 (x+bend, -.046, -.146), (x+bend*.86, -.026, -end*.45),
                 (x+bend+.09, -.02, -end*.72), (x+bend*1.7, .045, -end)]
        path = _soft_bend(knots)
        grown.root(m, path, r, .006, bark, col=colour, moss=.55, seed=seed*21+i, flare=.45)
        for j in range(3):
            start = path[(6+j)*4+1]
            side = (-1)**(i+j)
            reach = rng.uniform(.09, .29)*side
            length = rng.uniform(.26, .95)*drop
            tips = [start, start+(.05*side, -.02, -.09), start+(reach, .015, -.23),
                    start+(reach*1.23, -.04, -length*.75), start+(reach*1.2, .004, -length)]
            grown.root(m, _soft_bend(tips)[::2], r*.26, .001, bark,
                       col=np.array(colour)*.78, moss=.25, seed=seed+i*9+j)
    return m

def _lichen(m, seed):
    """Stain exposed stone in place. Preserve the exact faces and UVs,
    sampling at a finer spacing on the broad tops where moisture gathers."""
    rows = m.parts[SLAB]
    def quarter(v):
        a, b, c = v.transpose(1, 0, 2)
        d, e, f = (a+b)/2, (b+c)/2, (c+a)/2
        return np.concatenate([np.stack(tri, 1) for tri in
                               ((a, d, f), (b, e, d), (c, f, e), (d, e, f))])
    for i, row in enumerate(rows):
        p, uv, colour, n = row
        area = np.linalg.norm(np.cross(p[:, 1]-p[:, 0], p[:, 2]-p[:, 0]), axis=1)/2
        top = (n[:, :, 2].min(axis=1) > .67) & (area > .095)
        if top.any():
            fine = [v[top] for v in row]
            for _ in range(3):
                fine = [quarter(v) for v in fine]
            p, uv, colour, n = [np.concatenate([v[~top], f]) for v, f in zip(row, fine)]
        # Use the same field over joints, right down the bevel into the bed.
        wet = .39 + noise(p, 3., seed)*.91 + noise(p, 10., seed+4)*.54 + noise(p, 26., seed)*.42
        wet = np.clip(wet.reshape(p.shape[:2]), 0., 1.) * np.clip(n[..., 2]+.36, .22, 1.)
        rows[i] = p, uv, colour*(1-wet[..., None]*(.66, .37, .76)), n
    return m


def flight_damp(seed=1, **options):
    """An outside.flight stained with lichen. Same arguments and collision."""
    from outside import flight
    return _lichen(flight(seed=seed, **options), seed)


def parapet_damp(seed=1, **options):
    """An outside.parapet with lichen growing into the coping."""
    from outside import parapet
    return _lichen(parapet(seed=seed, **options), seed)


def strangler(height=4.6, reach=2.74, lip=.46, width=.64, drop=1.8, seed=1):
    """A root fan from wall to pool. Origin at the back of the coping,
    floor level. Wall at +reach on x, coping projects towards -x."""
    m = Mesh()
    rng = np.random.default_rng(seed)
    def strand(path, r, end, index, sides):
        path = _soft_bend(path)
        path = np.vstack([path[:-1:2], path[-1]])
        grown.root(m, path, r, end, look.BARK, col=(.94, .9, .81),
                   moss=.46, seed=seed*73+index, flare=.25, sides=sides)
    # The main bole comes through the wall head, arches above the path,
    # then stands on the parapet itself. Its fibres run right over the lip.
    for i in range(8):
        angle = i*math.tau/8
        knots = []
        for t in np.linspace(0, 1, 10):
            a = angle+t*3.3
            x = (reach+.48)*(1-t)**2.5-width*.22+.16*math.cos(a)
            y = .57*(1-t)+.16*math.sin(7*t)+.19*math.sin(a)
            z = (height+.06)*(1-t)+t*(lip+.43)
            knots.append((x, y, z))
        r = .19 if i%3 == 0 else rng.uniform(.063, .12)
        if i in (2, 5):
            knots = knots[:4]
            x, y, z = knots[-1]
            side = (-1)**i
            knots.extend([(x+.18, y+.31*side, z-.17), (reach-.15, y+.54*side, z-.35),
                          (reach+.22, y+.68*side, z-.51)])
            strand(knots, r, .023, i, 7)
            continue
        y = 1.05*math.sin(angle+.7)
        drift = rng.uniform(-.48, .54)
        nose = -width-r*.31
        fall = drop*rng.uniform(.52, 1.17)
        knots += [(-width*.56, y*.46, lip+.18), (-width*.85, y*.81, lip+r*.39),
                  (nose, y, lip+.047), (nose-.07, y+drift*.66, lip*.6),
                  (nose, y+drift, -.055), (-width*.51, y+drift*.66, -.13),
                  (-.021, y+drift*.45, -.27), (-.056, y+.12, -fall*.63),
                  (.095, y-.24, -fall)]
        strand(knots, r, .008, i, 8 if r > .15 else 6)
        for j in range(1+i%3):
            u = rng.uniform(.19,.59)*(-1)**j
            v = y+drift+u
            tips = knots[13:15]+[(-width*.76, v-u*.62, -.16), (-width*.31, v, -.27),
                                (-.092, v+u*.33, -.51), (-.055, v+u, -fall*.79),
                                (.044, v+u*.81, -fall*.97)]
            strand(tips, r*.31, .002, 40+i*3+j, 4)
        # Thin tips find separate seams rather than returning in a bundle.
        for j in (-1,1):
            v = y+j*rng.uniform(.25,.89)
            twig = np.asarray([knots[13], (nose-.07,y+drift*.25,.066),
                               (nose,y+drift*.6,-.09), (-width*.59,v,-.21),
                               (-.041,v,-.33), (-.035,v+j*.13,-fall*.68),
                               (.018,v+j*.36,-fall*.87)])
            grown.root(m, twig, .018, .001, look.BARK, seed=i*21+j, sides=3)
    # Fluted skirt of a strangler. Longitudinal ridges thicken into
    # buttresses above the parapet and fold down over its projecting face.
    t, a = np.meshgrid(np.linspace(0,1,15),np.linspace(0,math.tau,33),indexing='ij')
    flute = np.cos(7*a+1.6*t+.45*np.sin(3*a))
    foot = t**3*(.78+.22*flute)
    spread = .145+.09*t+.61*foot
    depth = .147+.06*t+.33*foot
    shape = 1+.086*flute+.08*np.cos(4*a-1.7*t)
    x = -width*(.21+.26*t*t)+depth*np.cos(a)*shape
    y = .034+.093*np.sin(4*t)+spread*np.sin(a)*shape
    z = lip+1.68*(1-t)**1.43-.12*t**6
    uv = np.stack([(1-t)*.77+.025*np.sin(5*a), look.BARK.v('bark', a/math.tau*.93+.036)],-1)
    shade = (.81+.12*flute-.19*foot)[...,None]*(.98,.96,.81)
    m.grid(look.BARK.mat,np.stack([x,y,z],-1),uv,shade,flip=True)
    return m


def split_flags(w=4*U, d=3*U, seed=1, size=1.15, chipped=False):
    """Landing flags with moss in the bed and fissures from the arrises.
    Each radial triangle fan in outside.flags is the top of one stone."""
    from outside import flags
    m = flags(w=w, d=d, size=size, seed=seed, worn=1.18, joint=.009,
              earth=(.21,.24,.103))
    if chipped:
        _quarry_wear(m,w,d)
    rng = np.random.default_rng(seed)
    for p, uv, colour, n in m.parts['XanTread']:
        if not np.allclose(n[...,2], 1.):
            continue
        # Stain the perimeter. Carry a narrow jogged line from one edge
        # towards the centre entirely on its own stone's plane.
        edge = p[:,0]
        centre = p[0,2]
        growth = np.clip(.39+noise(p,6,seed)+noise(p,16,seed+2)*.46,0,1)
        colour[:,:2] *= 1-growth.reshape(p.shape[:2])[:,:2,None]*(.56,.23,.69)
        if rng.random() < .13:
            continue
        j = rng.integers(len(edge))
        a,b = edge[j], edge[(j+1)%len(edge)]
        q = np.linspace(0,1,10)
        across = np.clip(.5+rng.normal(0,.16,len(q)),.07,.93)
        base = a+(b-a)*across[:,None]
        line = base+(centre-base)*q[:,None]
        line[:,2] += .002
        delta = np.gradient(line, axis=0)
        normal = np.stack([-delta[:,1],delta[:,0],0*q],1)
        normal /= np.maximum(np.linalg.norm(normal,axis=1,keepdims=True),1e-7)
        rim = normal*(.0015+.012*(1-q)**1.2)[:,None]
        face = np.stack([line-rim,line+rim],1)
        m.grid(SLAB,face,face[...,:2]/4, (.12,.12,.075),flip=True)
        # A finer split turns back from the main one towards the corner.
        u = np.linspace(0,1,6)[:,None]
        branch = (1-u)*line[6]+u*(a+[0,0,.002])
        branch += u*(1-u)*(b-a)*rng.uniform(-.32,.32,(len(u),1))
        w_ = np.cross(branch[-1]-branch[0],[0,0,1])
        offset = (.005-.004*u)*w_/max(1e-6,np.linalg.norm(w_))
        face = np.stack([branch-offset,branch+offset],1)
        m.grid(SLAB,face,face[...,:2]/4,(.16,.15,.096))
    return m


def _quarry_wear(m,w,d):
    """Split flags at the working edge of a quarry. Both faces of a
    joint wander together. Lose larger flakes where the corners meet."""
    for rows in m.parts.values():
        for p, uv, colour, n in rows:
            q = p.reshape(-1,3)
            x,y,z = q.T.copy()
            edge = np.minimum.reduce([x,w-x,y,d-y])
            mask = np.clip((edge-.03)/.18,0,1)
            q[:,0] += mask*(.052*np.sin(y*5.4+x*3.6)+.021*np.sin(y*17-x*4))
            q[:,1] += mask*(.061*np.sin(x*4.2-y*1.8)+.023*np.sin(x*19+y*9))
            chips = np.clip(np.cos(x*13+y*5)+np.sin(y*21-x*5)-.65,0,1)
            q[:,2] -= .013*chips*mask*np.clip((z+.02)/.02,0,1)
            colour *= (1-.29*chips.reshape(p.shape[:2]+(1,)))


def niche_arch(w=1., high=.8, seed=1):
    """Dressed voussoirs around a picked niche, looking down -y.
    Origin at the middle of the sill. Match the width and height of the cut."""
    m = Mesh()
    R = random.Random(seed)
    r = min(w/2, high*.62)
    spring = high-r
    width = min(.14, w*.166)
    n = 9 if w>.75 else 7
    for i in range(n):
        a,b = i*math.pi/n+.009,(i+1)*math.pi/n-.009
        out = width*(1.3 if i==n//2 else R.uniform(.94,1.06))
        nose = R.uniform(.068,.094)
        path = [(.006,.04), (.005,-nose+.024),(.029,-nose),
                (out-.018,-nose),(out,-nose+.022),(out,.04)]
        def point(angle, offset, y):
            return np.array([-(w/2+offset)*math.cos(angle),y,
                             spring+(r+offset)*math.sin(angle)])
        A = np.linspace(a,b,5)
        p = np.array([[point(t,d,y) for d,y in path] for t in A])
        p[1:-1,:,1] += np.array([R.uniform(-.007,.007) for _ in range(3)])[:,None]
        uv = np.stack(np.broadcast_arrays(A[:,None]*r/4+R.random(),
                       np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]/4),-1)
        m.grid('XanDry',p,uv,R.uniform(.73,1.02),flip=True)
        for edge in (p[0],p[-1]):
            if np.cross(edge[1]-edge[0],edge[2]-edge[0]) @ (edge.mean(0)-p.mean((0,1)))<0:
                edge = edge[::-1]
            m.poly('XanDry',edge,col=.59)
    for g in (-1,1):
        for i in range(2):
            block(m,(g*(w+width)/2,-.02,i*spring/2),(width,.13,spring/2-.003),
                  None,.018,'k','XanDry',.9,R,.11)
    # Continue a single carved roll around the intrados. The radial joints
    # stop against this continuous inner lip, clear of the lamp recess.
    angles = np.linspace(0.,math.pi,49)
    path = [(.029,.065),(-.012,.038),(-.021,-.036),(-.020,-.082),
            (-.012,-.096),(.005,-.104),(.019,-.097),(.029,-.071),(.032,.04)]
    arc = np.array([[point(a,x,y) for x,y in path] for a in angles])
    lower = arc[[0,-1]].copy()
    lower[...,2] = -.009
    grid = np.concatenate([lower[:1],arc,lower[1:]])
    u = np.r_[0,np.cumsum(np.linalg.norm(np.diff(grid[:,0],axis=0),axis=1))]
    v = np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
    uv = np.stack(np.broadcast_arrays(u[:,None],v[None,:]),-1)/4
    m.grid('XanDry',grid,uv,.82,flip=True)
    return m
