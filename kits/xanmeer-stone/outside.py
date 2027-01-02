"""What a xanmeer is built of, seen from outside. Every function gives one Mesh; the same arguments give the same piece.

Tiers are laid along the line of their top edge, which is on the module; the foot stands out from it by `batter(h)`. A run ends square on the
module, so any run, corner, breach and stair of one height meet. `who` is 'old' (before the Duskfall) or 'sleeper' (the Stone-Sleepers).
`state` is 'whole', 'worn' or, for a run, 'broken'.
"""
import math
import random

import numpy as np

import xanlook as look
from lite import climber, craft, parts
from lite.mesh import Face, Mesh
from stones import broken, SLAB, U, block, course, cuts, hull, noise, off, prism, rot, sweep, weather

WALL = dict(old='XanWall', sleeper='XanRed')
TRIM = dict(old='XanTrim', sleeper='XanPaint')
COPE, DEEP = .24, .62                       # the coping: how high, how deep
WORN = dict(whole=(.010, 0., .0), worn=(.030, .10, .16), broken=(.040, .30, .24))


def batter(h): return .13*h


def profile(h, who='old', band='fret'):
    """(rows for sweep, where the plinth ends): battered foot below, a framed band standing out above it, as on the pyramids of the Maya."""
    w, t, b = WALL[who], TRIM[who], batter(h)
    if h < 1.5:            # a low step: a plain foot under one framed line of carving
        k = h-COPE; e = k-.34 if h > .9 else k; return [(b, 0, .05, e, w, None)]+([(.05, e, .12, e, SLAB, .5), (.12, e, .12, e+.07, SLAB, None), (.12, e+.07, .03, e+.07, SLAB, .85), (.03, e+.07, .03, k, t, 'meander' if who == 'old' else 'fret')] if h > .9 else []), None
    e = max(.95, .52*h) if band != 'keys' else .33*h; r = .17; k = h-COPE; f0, f1 = e+r, k-r
    return [(b, 0, .03, e-.03, w, None), (.03, e-.03, .17, e, SLAB, .55), (.17, e, .17, e+r-.03, SLAB, None), (.17, e+r-.03, .14, e+r, SLAB, .95), (.14, e+r, .0, f0, SLAB, .8), (.0, f0, .0, f1, *((t, band) if band != 'keys' else (w, .70))), (.0, f1, .14, f1, SLAB, .42), (.14, f1, .17, f1+.03, SLAB, .8), (.17, f1+.03, .17, k, SLAB, None)], (f0, f1)


def keys(m, a, c, z, H, out=.115, seed=1):
    """A row of stepped keys cut deep between a and c, H high from z: the great fret of a pyramid's step. Each key is five squared bars that stand `out` from the ground of the panel."""
    a, c = np.asarray(a, float), np.asarray(c, float); L = float(np.hypot(*(c-a))); d = (c-a)/L; n = np.array([d[1], -d[0]]); k = max(1, round(L/(H*1.5))); w = L/k; t = H/4.7; R = random.Random(f'keys{L:.2f}{H:.2f}{seed}'); P = lambda u, o, v: (*(a+d*u+n*o), z+v)
    for i in range(k):
        u = i*w; q = w-1.1*t
        for x0, x1, y0, y1 in ((0, t, 0, H), (t, q, H-t, H), (q-t, q, 1.9*t, H-t), (2.*t, q-t, 1.9*t, 2.9*t), (t, w, 0, .8*t)):
            x0, x1 = u+x0+.012, u+x1-.004; c_ = R.uniform(.86, 1.06); o = out*R.uniform(.88, 1.05)
            m.quad(SLAB, P(x0, o, y0+.01), P(x1, o, y0+.01), P(x1, o, y1-.01), P(x0, o, y1-.01), None, c_); m.quad(SLAB, P(x0, o, y1-.01), P(x1, o, y1-.01), P(x1, 0, y1), P(x0, 0, y1), None, c_*1.02)
            m.quad(SLAB, P(x0, 0, y0), P(x1, 0, y0), P(x1, o, y0+.01), P(x0, o, y0+.01), None, .44); m.quad(SLAB, P(x0, 0, y0), P(x0, o, y0+.01), P(x0, o, y1-.01), P(x0, 0, y1), None, .64); m.quad(SLAB, P(x1, o, y0+.01), P(x1, 0, y0), P(x1, 0, y1), P(x1, o, y1-.01), None, .64)


def frieze(L=5*U, H=.62, seed=1):
    """A run of deep keys between two mouldings, to be set on the head of a wall: from the origin along x, its back at y 0."""
    m = Mesh(); R = random.Random(f'frieze{L}{seed}'); m.quad(SLAB, (0, -.02, 0), (L, -.02, 0), (L, -.02, H), (0, -.02, H), None, .62); keys(m, (.05, -.02), (L-.05, -.02), .10, H-.20, .075, seed); course(m, (0, 0), (L, 0), 0, .10, .15, .15, R, 1.3, .02, '', .004); course(m, (0, 0), (L, 0), H-.10, .10, .17, .17, R, 1.3, .02, '', .004); return weather(m, green=.4)


def tier(L=4*U, h=2.44, corner=None, who='old', state='whole', band='fret', seed=1):
    """A length of a step's face. corner: 'out' or 'in', then L is the length of each of its two arms and the corner stands at (L, 0)."""
    m = Mesh(); R = random.Random(f'tier{L:.2f}{h}{corner}{who}{state}{seed}'); path = [(0, 0), (L, 0)]+({'out': [(L, L)], 'in': [(L, -L)]}[corner] if corner else []); loose, gone, rough = WORN[state]; b = batter(h)
    band = 'eye' if who == 'sleeper' and band == 'fret' and h > 2 else band; rows, panel = profile(h, who, band); sweep(m, path, rows)
    line = off(path, 0.)
    for i in range(len(path)-1):
        a, c = np.array(path[i], float), np.array(path[i+1], float); d = (c-a)/np.hypot(*(c-a)); n = np.array([d[1], -d[0]]); at = i and corner; ends = lambda o: (o if corner == 'out' else -o)
        s, e = (0 if not i else (ends(.22)-DEEP if corner == 'out' else ends(.22))), (np.hypot(*(c-a))+(ends(.22) if corner and i == 0 else 0))
        course(m, a+d*s, a+d*e, h-COPE, COPE, .22, DEEP, R, 1.25, .035, 'd' if state != 'whole' else 'kd', loose, gone, rough=rough*(.5 if band == 'keys' else 1), signs='glyph' if band == 'keys' else None)
        if state != 'whole': m.quad('XanRock', *[(*(a+n*q+d*(np.hypot(*(c-a)) if t else 0)), h-COPE) for q, t in ((.17, 0), (.17, 1), (-.345, 1), (-.345, 0))], None, .62); state != 'whole' and m.quad('XanRock', *[(*(a+n*(-.345)+d*(np.hypot(*(c-a)) if t else 0)), z_) for t, z_ in ((0, h-COPE), (1, h-COPE), (1, h+.01), (0, h+.01))], None, .5)      # it looks up        # the bed the fallen stones have left
        s, e = (0 if not i else (ends(b+.14)-.3 if corner == 'out' else ends(b+.14))), np.hypot(*(c-a))+(ends(b+.14) if corner and i == 0 else 0)
        course(m, a+d*s, a+d*e, 0, .30, b+.14, .34, R, 1.5, .04, 'kd', loose, 0, rough=rough)
        if panel and band == 'keys': s2, e2 = (0 if not i else (ends(b*.6+.10)-.3 if corner == 'out' else ends(b*.6+.10))), np.hypot(*(c-a))+(ends(b*.6+.10) if corner and i == 0 else 0); course(m, a+d*s2, a+d*e2, .30, panel[0]-.17-.33, b*.6+.10, .30, R, 1.15, .04, 'kd', loose, 0, rough=rough, mat=WALL[who])
        if panel and band == 'keys': g = np.hypot(*(c-a)); s_, e_ = (.24 if not i else .24, g-(.24 if corner != 'in' else .5)); keys(m, a+d*s_, a+d*e_, panel[0]+.02, panel[1]-panel[0]-.05, seed=seed+i)
        if panel:           # uprights that part the band, one a two modules
            n_ = max(1, round(np.hypot(*(c-a))/(2*U)))
            for j in range(n_+1):
                x = np.hypot(*(c-a))*j/n_; x = min(max(x, .11), np.hypot(*(c-a))-.11)
                if corner == 'in' and x > np.hypot(*(c-a))-.4: continue
                q = a+d*x+n*.075; block(m, (*q, panel[0]-.01), (.22, .15, panel[1]-panel[0]+.02), rot(math.atan2(d[1], d[0])), .02, 'kdu', R=R)
    for i in range(len(path)-1):
        a, c = np.array(path[i], float), np.array(path[i+1], float); d = (c-a)/np.hypot(*(c-a)); n = np.array([d[1], -d[0]]); more = d*(b if corner == 'out' and i == 0 else 0); less = -d*(b if corner == 'out' and i == 1 else 0)
        hull(m, [(*(p+n*o), z) for p in (a, c) for o, z in ((-.9, h), (.2, h), (-.9, 0))]+[(*(a+n*(b+.1)+less), 0), (*(c+n*(b+.1)+more), 0)])
    return weather(m)


def cheek(m, x, w, y0, z0, y1, z1, R, rise=.34, who='old', loose=.01, down=None, worn=False):
    """The sloped side of a stair at x: its coping of long stones over a wall. It falls from (y0, z0) at the head to (y1, z1) at the foot."""
    L = math.hypot(y1-y0, z1-z0); p = math.atan2(z1-z0, y0-y1); q = cuts(R, L, 1.5); f = lambda s: (x, y0+(y1-y0)*s/L, z0+(z1-z0)*s/L)
    A = np.stack([np.array([0, (y1-y0)/L, (z1-z0)/L]), np.array([1., 0, 0]), np.cross([0, (y1-y0)/L, (z1-z0)/L], [1., 0, 0])], 1)
    if A[2, 2] < 0: A[:, 1:] *= -1
    for s, e in zip(q, q[1:]): c = np.array(f((s+e)/2))+A[:, 2]*(rise-.26+R.uniform(-1, 1)*loose); block(m, c, (e-s-.008, w+.10+R.uniform(-1, 1)*loose, .26), A, R.uniform(.036,.072) if worn else .04, 'd', R=R, rough=.074 if worn else 0.)
    low = min(z0, z1) if down is None else down
    for s in (-1, 1):
        X = x+s*w/2; a, b = (X, y0, z0+rise-.2), (X, y1, z1+rise-.2); c, d = (X, y1, low), (X, y0, low); Q = [d, c, b, a] if s > 0 else [a, b, c, d]; Q = Q if s < 0 else [d, a, b, c]; P = np.array([d, c, b, a] if s < 0 else [c, d, a, b], float); n = np.cross(P[1]-P[0], P[2]-P[0]); P = P if n[0]*s > 0 else P[::-1]
        m.poly(WALL[who], P, np.stack([P[:, 1]/7, P[:, 2]/4], 1), .92)
    m.quad(WALL[who], (x-w/2, y1, low), (x+w/2, y1, low), (x+w/2, y1, z1+rise-.1), (x-w/2, y1, z1+rise-.1), None, .9)
    hull(m, [(x+i*w/2, y, z) for i in (-1, 1) for y, z in ((y0, z0+rise), (y1, z1+rise), (y1, low), (y0, low))])


def tread(m, R, q, w, y, z, r, going, dish):
    """One step of a stair that feet have hollowed: its stones sink to the middle, each in its own way, their noses rubbed round, a corner knocked off here and there."""
    sink = lambda x: -dish*math.exp(-((x/w)/.27)**2)
    for s, e in zip(q, q[1:]):
        n = max(2, round((e-s)/.24)); X = np.linspace(s-w/2+.004, e-w/2-.004, n+1); t = R.uniform(.84, 1.06); dz = R.uniform(-1, .2)*.022; o = R.random(); chip = R.choice((0, n)) if R.random() < .45 else -1; rows = []
        for i, x in enumerate(X): a = dz+sink(x)+R.uniform(-.006, .004); c = .034+.5*abs(sink(x))+R.uniform(0, .018)+(.016 if i == chip else 0); rows.append([(x, y+.03, z+a*.4), (x, y-going*.45, z+a*.9), (x, y-going+c, z+a), (x, y-going+c*.25, z+a-c*.38), (x, y-going+.004, z+a-c), (x, y-going, z-r-.05)])
        P = np.array(rows).transpose(1, 0, 2); v = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, 0], axis=0), axis=1))]; m.grid(SLAB, P, np.stack([np.broadcast_to(X/4+o, P.shape[:2]), np.broadcast_to(-v[:, None]/4+o*3, P.shape[:2])], -1), (t*np.array([.72, 1., 1.06, 1., .80, .40])[:, None]*np.array([(1, 1, 1), (1, 1, 1), (1, 1, 1), (1, 1, 1), (.62, .70, .50), (.50, .62, .40)]))[:, None, :]*np.ones((1, n+1, 3)), back=True)
        for g, i in ((0, 0), (1, n)): p = P[:, i]; m.poly(SLAB, [tuple(b) for b in (p if g else p[::-1])], None, .4)      # its two ends, where it meets its neighbour


def flight(w=2*U, h=2.44, rise=.203, going=.30, cheeks=.52, who='old', state='whole', down=0., seed=1, dish=0., cracked=False):
    """A stair that comes down from the line of a tier's edge towards you. cheeks: the width of its two sloped sides, 0 for none. down: how far below its foot it runs on, into water. dish: how deep the middle of each step is trodden out. cracked: jointed stone even on long stairs, battered edges on the cheeks."""
    m = Mesh(); R = random.Random(f'flight{w:.2f}{h}{state}{seed}'); n = max(1, round(h/rise)); r = h/n; k = n+round(down/r); loose = WORN[state][0]
    for i in range(k):
        z = h-i*r; y = -i*going; q = cuts(R, w, 1.03, .29) if cracked else cuts(R, w, 1.35, .2) if k <= 40 else [0, w]; tread(m, R, q, w, y, z, r, going, dish*R.uniform(.36,1.34) if cracked else dish) if dish else None
        for s, e in zip(q, q[1:]) if not dish else ():
            t = R.uniform(.88, 1.06); dz = R.uniform(-1, .2)*loose*.9; o = R.random(); a, b = s-w/2, e-w/2; c = .025+(.03*R.random()+(.13*R.random() if R.random() < .24 else 0) if state != 'whole' else 0); g = lambda x, v: (x/4+o, v/4+o*3)
            f = [(a, y+.03, z+dz), (a, y-going+c, z+dz), (a, y-going, z-c+dz), (a, y-going, z-r-.02)]; F = [(b, *v[1:]) for v in f]; run = [0, going-c, going-c+c*1.4, going+r]
            for j in range(3): m.quad(SLAB, f[j+1], F[j+1], F[j], f[j], [g(a, -run[j+1]), g(b, -run[j+1]), g(b, -run[j]), g(a, -run[j])], t*(1. if j < 2 else np.array([.42, .42, .86, .86])))
    m.steps = [(0, -(i+.5)*going, h-i*r-.3, w, going, .6, 0.) for i in range(k)]+[(g*(w/2+cheeks/2), -(i+1)*going, h-i*r+.0-.5, cheeks, 2*going, 1.5, 0.) for i in range(0, k, 2) for g in ((-1, 1) if cheeks else ())]       # for a check that reads boxes only
    run, H = k*going, k*r; hull(m, [(x, y, z) for x in (-w/2, w/2) for y, z in ((.3, h), (-going*.5, h), (-run-going*.5, h-H), (.3, h-H))])
    if not cheeks:              # its ends are walled down to the foot, a step at a time
        for i in range(k):
            y0, y1, z0 = -i*going, -(i+1)*going, h-i*r-.015
            for s in (-1, 1): q = [(s*w/2, y1, h-H), (s*w/2, y0, h-H), (s*w/2, y0, z0), (s*w/2, y1, z0)]; m.quad(WALL[who] if who == 'sleeper' else 'XanInner', *(q if s > 0 else q[::-1]), [(v[1]/4, v[2]/4) for v in (q if s > 0 else q[::-1])], .80)
        Q = [(w/2, .025, h-H), (-w/2, .025, h-H), (-w/2, .025, h-.02), (w/2, .025, h-.02)]; m.quad(WALL[who] if who == 'sleeper' else 'XanInner', *Q, [(v[0]/4, v[2]/4) for v in Q], .75)      # and its back is a wall: one may stand behind it
    if cheeks:
        for s in (-1, 1): cheek(m, s*(w/2+cheeks/2), cheeks, .1, h+.02, -run-.05, h-H+.10, R, who=who, loose=loose, down=h-H, worn=cracked)
    return weather(m, foot=min(0, h-H))


def newel(w=.72, h=.95, who='old', seed=1, panel=None):
    """The block that ends a stair's side, and carries a head or a bowl. panel: a figure cut on its four faces."""
    m = Mesh(); R = random.Random(f'newel{w}{h}{seed}'); block(m, (0, 0, 0), (w+.14, w+.14, .20), None, .035, 'd', R=R); block(m, (0, 0, .17), (w, w, h-.33), None, .03, 'd', R=R, taper=.04); block(m, (0, 0, h-.20), (w+.10, w+.10, .20), None, .035, 'd', R=R); m.solid((0, 0, h/2), (w+.08, w+.08, h))
    if panel:
        x0, y0, x1, y1 = look.PANEL[panel]; t0, t1 = .23, h-.22
        for i in range(4): A = rot(i*math.pi/2); m.quad('XanRelief', *[A @ np.array((g*w*.40, -w/2*(1-.04*q)-.004, t0+(t1-t0)*q)) for g, q in ((-1, 0), (1, 0), (1, 1), (-1, 1))], [(x0, y0), (x1, y0), (x1, y0+(y1-y0)*min(1, (t1-t0)/(w*.8)*.5)), (x0, y0+(y1-y0)*min(1, (t1-t0)/(w*.8)*.5))], .95)
    return weather(m)


def paving(w=2*U, d=2*U, seed=1, lie=.010, lay=None):
    """Flags, a corner at the origin. Laid as one skin that rises and dips a little, as old paving does. lay: where its corner stands on the sheet, in metres, so that the joints of two floors that meet run on."""
    m = Mesh(); nx, ny = max(1, round(w/U)), max(1, round(d/U)); X, Y = np.meshgrid(np.linspace(0, w, nx+1), np.linspace(0, d, ny+1)); r = np.random.default_rng(seed); Z = r.uniform(-1, .3, X.shape)*lie; Z[[0, -1]] = 0; Z[:, [0, -1]] = 0
    P = np.stack([X, Y, Z], -1); m.grid('XanFlag', P, np.stack([X/4, Y/4], -1)+(r.integers(0, 4, 2)*.25 if lay is None else np.asarray(lay)/4), np.clip(.94+.10*noise(P, .8, seed), 0, 1).reshape(X.shape)[..., None]*np.ones(3)); m.solid((w/2, d/2, -.2), (w, d, .4)); return m


def flags(w=2*U, d=2*U, size=1.15, seed=1, mat='XanTread', worn=1., joint=.010, col=(1., .97, .90), earth=(.11, .11, .065)):
    """Flagstones laid one by one, a corner at the origin: great uneven stones of no two sizes with earth and moss in real joints, edges rubbed round, corners gone, one split here and there, each lying a little its own way. size: how long a side is; worn: how rough. For floors that are seen from close by, where `paving` is one painted skin; about 90 triangles a stone."""
    m = Mesh(); R = random.Random(f'flags{w}{d}{size}{seed}'); g = np.random.default_rng(seed); ny = max(1, round(d/size/.92)); ys = [0.]+[d*(i+R.uniform(-.16, .16))/ny for i in range(1, ny)]+[d]; bend = [[R.uniform(-.07, .07) if 0 < j < ny else 0. for _ in range(12)] for j in range(ny+1)]
    line = lambda j, x: ys[j]+float(np.interp(x, np.linspace(0, w, 12), bend[j])); U_ = lambda p, o: (p[0]/4+o[0], p[1]/4+o[1])
    nx_ = max(2, round(w/.8)); gx, gy = np.meshgrid(np.linspace(0, w, nx_+1), np.linspace(0, d, max(2, round(d/.8))+1)); m.grid(SLAB, np.stack([gx, gy, 0*gx-.020], -1), np.stack([gx/4, gy/4], -1), np.asarray(earth)*g.uniform(.6, 1.15, gx.shape)[..., None])
    for j in range(ny):
        q = cuts(R, w, size*R.uniform(.95, 1.35), .28); slant = [0., *[R.uniform(-.06, .06) for _ in q[1:-1]], 0.]
        for a, b, la, lb in zip(q, q[1:], slant, slant[1:]):
            quads = [[(a-la, line(j, a-la)), (b-lb, line(j, b-lb)), (b+lb, line(j+1, b+lb)), (a+la, line(j+1, a+la))]]
            if R.random() < .16*worn and b-a > .8: t, u = R.uniform(.35, .65), R.uniform(.35, .65); A_, B_, C_, D_ = quads[0]; p = (A_[0]+(B_[0]-A_[0])*t, A_[1]+(B_[1]-A_[1])*t); r = (D_[0]+(C_[0]-D_[0])*u, D_[1]+(C_[1]-D_[1])*u); quads = [[A_, p, r, D_], [p, B_, C_, r]]
            for Q in quads:
                Q = np.array(Q); c = Q.mean(0); o = g.random(2); tilt = g.normal(0, .0016*worn, 2); up = R.uniform(-.004, .001)*worn; tone = R.uniform(.72, 1.08); E = []
                for k in range(4):
                    p, r = Q[k], Q[(k+1) % 4]; e_ = r-p; L_ = np.hypot(*e_); n_ = np.array((-e_[1], e_[0]))/max(L_, 1e-6); s_ = max(2, round(L_/.245)); knock = R.random() < .22*worn; rim_ = all(abs(v) < 1e-6 for v in (p[0], r[0])) or all(abs(v-w) < 1e-6 for v in (p[0], r[0])) or all(abs(v) < 1e-6 for v in (p[1], r[1])) or all(abs(v-d) < 1e-6 for v in (p[1], r[1]))
                    for i in range(s_): t = i/s_; E.append(p+e_*t+n_*(-.03 if rim_ else joint*.5+abs(g.normal(0, .011*worn)))+((c-p)/np.linalg.norm(c-p)*(R.uniform(.02, .055) if knock else .004) if i == 0 else 0))
                E = np.array(E); N_ = len(E); z = lambda p: up+float(tilt @ (p-c)); din = np.linalg.norm(E-c, axis=1)[:, None]; I = E+(c-E)/din*np.clip(g.normal(.022, .010*worn, N_), .008, .05)[:, None]
                P = np.array([[(*p, -.045) for p in E], [(*p, z(p)-.014) for p in E], [(*p, z(p)) for p in I]]); P = np.concatenate([P, P[:, :1]], 1); col_ = np.asarray(col)*tone; sh = np.array((.34, .62, 1.))[:, None, None]; wear = np.ones((3, N_+1)); wear[2, :-1] = np.clip(.84+.5*np.array([float(noise(np.array([[*p, seed]]), 2.2)[0]) for p in I])*.5, .62, 1.04); wear[2, -1] = wear[2, 0]
                m.grid(mat, P, np.array([[U_(p, o) for p in r] for r in P]), np.clip(sh*col_, 0, 1.1)*np.ones((3, N_+1, 1))*wear[:, :, None]); T_ = [(P[2, i], P[2, i+1], np.array((*c, z(c)+.003))) for i in range(N_)]; m.tris(mat, np.array(T_), np.array([[U_(p, o) for p in t] for t in T_]), np.array([[col_*wear[2, i], col_*wear[2, i+1], col_*1.10] for i in range(N_)]), np.tile((0, 0, 1.), (N_, 3, 1)))
    m.solid((w/2, d/2, -.2), (w, d, .4)); return m


def parapet(L=2*U, h=.62, w=.34, who='sleeper', seed=1, gone=0.):
    """A low wall round a stair's well or a drop: the people's own masonry on both faces, a plinth, and a coping of long stones that fits. gone: how much of the coping has shifted, split or fallen, 0 to 1. It runs from the origin along x and is w deep."""
    m = Mesh(); R = random.Random(f'parapet{L}{h}{seed}'); z0, z1 = .10, h-.15; M = WALL[who]; o = R.random()
    for q, a in (([(0, .03, z0), (L, .03, z0), (L, .03, z1), (0, .03, z1)], L), ([(L, w-.03, z0), (0, w-.03, z0), (0, w-.03, z1), (L, w-.03, z1)], L), ([(0, w-.03, z0), (0, .03, z0), (0, .03, z1), (0, w-.03, z1)], w), ([(L, .03, z0), (L, w-.03, z0), (L, w-.03, z1), (L, .03, z1)], w)): m.quad(M, *q, [(o, z0/4), (o+a/4, z0/4), (o+a/4, z1/4), (o, z1/4)], .95)
    block(m, (L/2, w/2, 0), (L+.05, w+.06, z0+.03), None, .022, 'd', R=R)
    for x in (.13, L-.13): block(m, (x, w/2, z0), (.28, w-.01, z1-z0+.01), None, .025, 'du', R=R, rough=.05)      # a dressed stone closes each end
    q = cuts(R, L+.08, 1.25)
    G = random.Random(f'gone{L}{seed}')
    for s, e in zip(q, q[1:]):
        k = G.random()
        if k > gone: block(m, ((s+e)/2-.04, w/2, z1), (e-s-.005, w+.12+R.uniform(-.008, .008), h-z1+R.uniform(-.004, .004)), None, .035, 'd', R=R, rough=.07 if not gone else .22)
        elif k > gone*.55: c = s+(e-s)*G.uniform(.35, .65); [block(m, ((a+b)/2-.04, w/2+G.uniform(-.05, .05), z1-G.uniform(.0, .02)), (b-a-.02, w+.12, h-z1), rot(G.uniform(-.04, .04), G.uniform(-.02, .02), G.uniform(-.03, .03)), .05, 'd', R=G, rough=.5) for a, b in ((s, c), (c, e))]      # split across
        else:                                                    # fallen: the rough bed it lay on, and a piece that stayed
            n = max(2, round((e-s)/.34)); [block(m, (s+(e-s)*(i+.5)/n-.04, w/2+G.uniform(-.03, .03), z1-.06), ((e-s)/n, w*G.uniform(.84, .98), .06+G.uniform(.0, .05)), rot(G.uniform(-.02, .02)), .03, 'd', R=G, rough=.6, tone=.9) for i in range(n)]
    m.solid((L/2, w/2, h/2), (L, w, h)); return weather(m)


def sill(L=2*U, w=.46, h=.12, seed=1, signs=True, rough=.05):
    """The threshold of a great stair: long stones a foot steps over, with a run of signs cut in their tops and a worn front. signs=False, rough: an edge that lost both."""
    m = Mesh(); R = random.Random(f'sill{L}{seed}'); q = cuts(R, L, 1.3); v0, v1, tall = look.BAND['glyph']; b = w*.52; k = tall/b/4; o = R.random()
    for s, e in zip(q, q[1:]): block(m, ((s+e)/2, w/2, 0), (e-s-.006, w+R.uniform(-.02, .01)*(rough > .1), h*(1-.05*R.random()*(rough > .1))), rot(R.uniform(-.004, .004)*(rough > .1)), .028+.02*(rough > .1), 'd', R=R, rough=rough, tone=R.uniform(.85, 1.))
    for z, y0, y1 in ((h+.003, w*.24, w*.76),)*bool(signs): m.quad('XanTrim', (.05, y0, z), (L-.05, y0, z), (L-.05, y1, z), (.05, y1, z), [(o, v0), (o+(L-.1)*k, v0), (o+(L-.1)*k, v1), (o, v1)], .90)
    m.solid((L/2, w/2, h/2), (L, w, h)); return weather(m, damp=.2, green=.15)


def kerb(L=2*U, h=.24, seed=1, w=.5):
    """The edge of a court or a causeway. From .3 high it is a coping of thick worn stones that stands out over a row of corbels."""
    m = Mesh(); R = random.Random(f'kerb{L}{seed}')
    if h < .3: course(m, (0, 0), (L, 0), 0, h, 0, w, R, 1.1, .032, 'd', .004, rough=.06)
    else:
        course(m, (0, 0), (L, 0), 0, h, .14, w+.14, R, 1.15, .050, '', .014, rough=.15); course(m, (0, 0), (L, 0), -.26, .262, .06, .3, R, .8, .04, 'ku', .012, rough=.12, tone=.85); n = max(1, round(L/.62)); [block(m, (L*(i+.5)/n+R.uniform(-.05, .05), -.02, -.52), (.24, .22, .26), rot(R.uniform(-.05, .05)), .045, 'k', R=R, rough=.3, tone=.8) for i in range(n)]
    m.solid((L/2, w/2, h/2), (L, w, h)); return weather(m)


def _hole(m, f, s, h0, w, high, lean, deep, R, who, back=None, door=True, lintel='glyph'):
    """An opening that narrows upwards, its jambs and lintel single stones, its reveal drawn. Gives its outline for the wall."""
    t = w/2-lean*high; o = [(s-w/2, h0), (s+w/2, h0), (s+t, h0+high), (s-t, h0+high)]; O = [f.at(*q, .0) for q in o]; I = [f.at(*q, -deep) for q in o]; run = 0.
    for i in ((1, 2, 3) if door else range(4)):
        j = (i+1) % 4; d = np.linalg.norm(O[j]-O[i]); m.quad(SLAB, O[i], O[j], I[j], I[i], [(run/4, 0), ((run+d)/4, 0), ((run+d)/4, deep/4), (run/4, deep/4)], np.array([.8, .8, .5, .5])); run += d
    if back: m.quad(back, *I, [(0, 0), (w, 0), (w, high), (0, high)] if back == 'XanGlow' else None, 1. if back == 'XanGlow' else .12)
    y = f.yaw(); grand = not door and deep > .48; J = .34 if door or grand else .22; A = rot(y)      # grand: a niche a man could stand in, framed twice
    for g in (-1, 1):
        n = 2 if door else 1
        for i in range(n):
            z0, z1 = high*i/n, high*(i+1)/n; zz = (z0+z1)/2; x = s+g*(w/2-lean*zz+J/2-.01); B = A @ rot(0, 0, 0); q = f.at(x, h0+z0, .06-.13); L = A @ np.array([[1, 0, -g*lean], [0, 1, 0], [0, 0, 1.]]); block(m, q, (J+(.08 if i == 0 and door else 0), .26, z1-z0), L, .03, 'k', R=R, rough=.04)
    W = 2*(w/2-lean*high)+2*J+.42; tall = .46 if door else .26; block(m, f.at(s, h0+high, .09-.16), (W, .32, tall), A, .035, 'k', R=R, rough=.04)
    if door and lintel:
        v0, v1, z = look.BAND[lintel]; b = tall-.12; k = z/b/4; u = R.random(); m.quad(TRIM[who], *[f.at(s+x*(W/2-.10), h0+high+.06+q*b, .10) for x, q in ((-1, 0), (1, 0), (1, 1), (-1, 1))], [(u, v0), (u+(W-.2)*k, v0), (u+(W-.2)*k, v1), (u, v1)], 1.05)
    if grand:
        for g in (-1, 1): x = s+g*(w/2-lean*high/2+J+.09); block(m, f.at(x, h0-.02, .03-.13), (.22, .24, high+.30), A @ np.array([[1, 0, -g*lean], [0, 1, 0], [0, 0, 1.]]), .035, 'k', R=R, rough=.08, tone=.9); block(m, f.at(s+g*(w*.42), h0-.44, .14-.15), (.24, .30, .30), A, .05, 'k', R=R, rough=.12)
        v0, v1, z = look.BAND['glyph']; u = R.random(); k = z/.18/4; m.quad(TRIM[who], *[f.at(s+x*(W/2-.14), h0+high+.04+q*.18, .105) for x, q in ((-1, 0), (1, 0), (1, 1), (-1, 1))], [(u, v0), (u+(W-.28)*k, v0), (u+(W-.28)*k, v1), (u, v1)], 1.05)
        block(m, f.at(s, h0+high+.26, .16-.19), (W+.22, .38, .16), A, .045, 'k', R=R, rough=.16); block(m, f.at(s, h0-.16, .22-.21), (W+.16, .42, .16), A, .045, 'k', R=R, rough=.18); block(m, f.at(s, h0-.33, .09-.21), (W-.02, .42, .19), A, .04, 'k', R=R, rough=.10, tone=.88)
    elif not door: block(m, f.at(s, h0-.14, .10-.15), (w+.5, .30, .14), A, .03, 'k', R=R); block(m, f.at(s, h0-.27, .055-.15), (w+.34, .30, .14), A, .03, 'k', R=R, tone=.9)
    return [(s-w/2, h0), (s+w/2, h0), (s+t, h0+high), (s-t, h0+high)]


DOOR = 1.24, 2.36                      # the clear opening at the foot, as at Tsonac: its leaf fits
LEAF = 1.20, 2.32, .09


def house(w=4*U, d=3*U, h=3.05, doors=((0, .5),), windows=(), who='sleeper', state='whole', crown='wave', parapet=.55, walls=(0, 1, 2, 3), blind=(), seed=1, open_doors=False, roof=True):
    """A house of one mass: battered walls, a painted crown, a flat roof with a parapet. Its middle is the origin. Sides 0 front (-y), 1 right, 2 back, 3 left.

    doors, windows, blind (a niche cut in the wall): (side, share along it[, sill, wide, high]). walls: the sides that are built, for a house let into a step. roof=False: a ruin open to the sky, with its inner faces and its floor.
    """
    m = Mesh(); R = random.Random(f'house{w:.2f}{d:.2f}{h}{doors}{windows}{who}{seed}'); loose, gone, rough = WORN[state]; b = .05*h
    c = [(-w/2, -d/2), (w/2, -d/2), (w/2, d/2), (-w/2, d/2)]; low = off(c, b, True); top = h
    for i in walls:
        j = (i+1) % 4; f = Face((*low[i], 0), (*low[j], 0), (*c[i], h), (*c[j], h)); f.u0 = R.uniform(0, 4); H = []
        for q in doors:
            if q[0] == i: H.append(_hole(m, f, f.L*q[1], 0, *DOOR, .035, .46, R, who, back=None if open_doors else SLAB))
        for q in windows:
            if q[0] == i: z, ww, hh = (*q[2:], 1.15, .62, .82)[:3] if len(q) > 2 else (1.15, .62, .82); H.append(_hole(m, f, f.L*q[1], z, ww, hh, .012, .30, R, who, 'XanGlow', False))
        for q in blind:
            if q[0] == i: H.append(_hole(m, f, f.L*q[1], 1.05, .60, .70, .05, .34, R, who, SLAB, False))
        parts.panel(m, f, WALL[who], H, tint=lambda P: np.ones((len(P), 3)))
    if h <= 1: m.poly(SLAB, [(*q, 0) for q in low][::-1], None, .5)         # a roof on posts: its underside
    for i in walls:
        j = (i+1) % 4; a, e = np.array(low[i]), np.array(low[j]); u = (e-a)/np.hypot(*(e-a)); gaps = sorted((np.hypot(*(e-a))*q[1]-DOOR[0]/2-.40, np.hypot(*(e-a))*q[1]+DOOR[0]/2+.40) for q in doors if q[0] == i); s = -.12
        for g0, g1 in [*gaps, (np.hypot(*(e-a))+.12, 0)]:
            if g0-s > .2 and h > 1: course(m, a+u*s, a+u*g0, 0, .36, .12, .30, R, 1.2, .04, 'kd', loose, rough=rough)
            s = g1
    ring = [c[i] for i in range(4)]
    v = look.BAND[crown][2]*.92; z = h-.10; t = TRIM[who]
    order = next(([(i+q) % 4 for q in range(len(walls))] for i in range(4) if all((i+q) % 4 in walls for q in range(len(walls)))), walls); path = ring if len(walls) == 4 else [c[i] for i in order]+[c[(order[-1]+1) % 4]]; shut = len(walls) == 4      # the built sides in the order one walks them, from the one after the gap
    sweep(m, path, [(.0, z-.12, .10, z-.12, SLAB, .85), (.10, z-.12, .10, z, SLAB, None), (.10, z, .06, z, SLAB, .9), (.06, z, .06, z+v, t, crown), (.06, z+v, .26, z+v, SLAB, .5), (.17, z+v, .17, z+v+.20, SLAB, .45), *([] if state == 'broken' else [(-.10, z+v+.18, -.10, z+v+.18+parapet*.86, SLAB, .45), (-.26, z+v+.18+parapet*.86, -.26, z+v+.18, SLAB, .45)])], shut)
    z += v; k = len(path) if shut else len(path)-1
    for i in range(k):
        a, e = np.array(path[i], float), np.array(path[(i+1) % len(path)], float); u = (e-a)/np.hypot(*(e-a)); L = np.hypot(*(e-a)); course(m, a-u*.26*(shut or i > 0), a+u*(L-(.40 if shut or i < k-1 else 0)), z, .26, .26, .66, R, 1.5, .045, 'd', loose, 0, rough=rough)
        if state == 'broken':                                   # what weather and hands left of it: torn stones of every size, no two level
            t_ = .34
            while t_ < L-.75:
                w_ = R.uniform(.35, .95); hh_ = parapet*R.choice((.35, .6, .85, 1.1)); nn_ = np.array([u[1], -u[0]]); c_ = a+u*(t_+w_/2)-nn_*.18
                if R.random() > .18: broken(m, (*c_, z+.20), (w_, R.uniform(.34, .48), hh_), rot(math.atan2(u[1], u[0])+R.uniform(-.06, .06)), R, tone=R.uniform(.66, .88), snaps=R.randint(1, 3))
                t_ += w_*R.uniform(.96, 1.12)
        else: course(m, a-u*.02*(shut or i > 0), a+u*(L-(.44 if shut or i < k-1 else 0)), z+.215, parapet+.005, .02, .42, R, 1.25, .030, 'd', loose*.3, 0., rough=rough*.5, gap=.002)
        n = max(1, round(L/(2.4*U)))
        for j in range(n+(0 if shut else 1)):
            q = a+u*(.20+(L-.4)*j/n)+np.array([-u[1], u[0]])*.20
            A = rot(math.atan2(u[1],u[0]))
            # Dress the bearing surface even on an otherwise broken post.
            is_broken = state == 'broken'
            block(m, (*q, z+.24), (.52,.52,parapet+.12), A, .04, 'd', R=R,
                  rough=.046 if is_broken else rough)
            block(m, (*q,z+.24+parapet+(.06 if is_broken else .12)), (.34,.34,.16),
                  A,.04,'d',R=R,rough=rough)
    for i in range(k if roof else 0): a, e = np.array(path[i], float), np.array(path[(i+1) % len(path)], float); u = (e-a)/np.hypot(*(e-a)); nn = np.array([u[1], -u[0]]); q = [(*(a-nn*.09), z-.12), (*(e-nn*.09), z-.12), (*(e-nn*.09), z+.34), (*(a-nn*.09), z+.34)]; m.quad('XanRock', *q, None, .34); m.quad('XanRock', (*(a-nn*.30), z+.235), (*(e-nn*.30), z+.235), (*(e+nn*.20), z+.235), (*(a+nn*.20), z+.235), None, .30); m.quad('XanRock', (*(a+nn*.20), z+.012), (*(e+nn*.20), z+.012), (*(e-nn*.30), z+.012), (*(a-nn*.30), z+.012), None, .30)
    flat, roof = roof, z+.22
    if flat: m.poly('XanFlag', [(x*(1-.3/w), y*(1-.3/d), roof) for x, y in c], None, .95)
    else:
        n = [(-w/2+.56, -d/2+.56), (w/2-.56, -d/2+.56), (w/2-.56, d/2-.56), (-w/2+.56, d/2-.56)]; m.poly('XanFlag', [(*q, .03) for q in n], None, .85); m.solid((0, 0, -.17), (w, d, .4))
        for i in walls:
            j = (i+1) % 4; f = Face((*n[j], 0), (*n[i], 0), (*n[j], roof+.05), (*n[i], roof+.05)); H = []
            for q in doors:
                if q[0] == i: x = f.L-(np.hypot(*(np.array(low[j])-low[i]))*q[1]-(.56+b)); t = DOOR[0]/2-.035*DOOR[1]; H.append([(x-DOOR[0]/2, 0), (x+DOOR[0]/2, 0), (x+t, DOOR[1]), (x-t, DOOR[1])]); o = [f.at(*v) for v in H[-1]]; I = [f.at(*v, -.16) for v in H[-1]]; [m.quad(SLAB, o[a], o[(a+1) % 4], I[(a+1) % 4], I[a], None, .7) for a in (1, 2, 3)]
            parts.panel(m, f, 'XanInner', H, tint=lambda P: np.full((len(P), 3), .92))
    m.roof = roof; deep = .55
    for i in walls:                                 # the walls are solid, and a doorway that is open is open
        j = (i+1) % 4; a, e = np.array(c[i]), np.array(c[j]); L = np.hypot(*(e-a)); u = (e-a)/L; n = np.array([u[1], -u[0]]); y = math.atan2(u[1], u[0]); s = 0.
        for q in sorted((q[1]*L for q in doors if q[0] == i)) if open_doors else []: m.solid((*(a+u*(s+q-.62)/2-n*(deep/2-b*.5)), h/2), (q-.62-s, deep+b, h), y); m.solid((*(a+u*q-n*(deep/2-b*.5)), (h+DOOR[1])/2), (1.24, deep+b, h-DOOR[1]), y); s = q+.62
        m.solid((*(a+u*(s+L)/2-n*(deep/2-b*.5)), h/2), (L-s, deep+b, h), y); inset = flat and len(walls) == 3
        # On terrace houses the parapet sits behind the cornice, not
        # over the whole projection of the roof below it.
        m.solid((*(a+u*L/2-n*(.20 if inset else .1)), roof+(parapet+.1)/2),
                (L if inset else L+.3, .42 if inset else .5, parapet+.1), y)
    if flat: m.solid((0, 0, roof-.3), (w, d, .6))
    return weather(m, green=.42 if who == 'old' else .28)


def leaf():
    """The door's own leaf: a slab of planks bound with bronze. Its hinge is the origin, it runs along +x."""
    m = Mesh(); w, h, t = LEAF; R = random.Random('leaf'); q = cuts(R, w, .24, .12)
    for i, (a, b) in enumerate(zip(q, q[1:])): craft.member(m, ((a+b)/2, 0, 0), ((a+b)/2, 0, h), b-a-.006, t-.02, look.WOOD, f'board{i % 4}', col=.78, seed=i, up=(0, 1, 0))
    for z in (.42, 1.2, 1.95):
        for s in (-1, 1): block(m, (w/2, s*(t/2-.004), z), (w-.03, .022, .13), None, .006, '', 'XanMetal', .9, R)
    m.solid((w/2, 0, h/2), (w, t, h)); return m


def pier(h=3.66, w=.92, who='old', panel='serpent', state='whole', seed=1, core=False):
    """A square pier of single stones, wider at the foot, with a carved face and a stepped head."""
    m = Mesh(); R = random.Random(f'pier{h}{w}{who}{panel}{seed}'); loose, _, rough = WORN[state]; block(m, (0, 0, 0), (w+.30, w+.30, .30), None, .045, 'd', R=R, rough=rough); block(m, (0, 0, .30), (w+.14, w+.14, .22), None, .04, 'd', R=R, rough=rough); z = .52; top = h-.60; n = max(2, round((top-z)/.72))
    if core: block(m, (0, 0, .20), (.76*w, .76*w, h-.35), None, .012, "", "XanRock", .42, R)
    for i in range(n): t = 1-.10*i/n; block(m, (R.uniform(-1, 1)*loose, R.uniform(-1, 1)*loose, z+(top-z)*i/n), (w*t, w*t, (top-z)/n-.005), None, .035, 'd', R=R, rough=rough)
    if panel:
        x0, y0, x1, y1 = look.PANEL[panel]; a, b = w*.33, min(top-z-.2, w*1.32)
        for i in range(4):
            A = rot(i*math.pi/2)
            if core:
                block(m, A @ np.array((0, -w/2, z+.055)), (2*a+.10,.21,b+.09),
                      A, .028, '', R=random.Random(seed+i))
            m.quad('XanRelief', *[A @ np.array((s*a, -w/2-.108 if core else -w/2-.012+.05*w*q*b/(top-z), z+.10+q*b))
                                  for s, q in ((-1, 0), (1, 0), (1, 1), (-1, 1))],
                   [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 1.1)
    if w < .35: block(m, (0, 0, top-.01), (w*.9, w*.9, h-top+.01), None, .03, 'd', R=R, rough=rough); m.solid((0, 0, h/2), (w+.05, w+.05, h)); return weather(m)      # a mere post has no head
    for k, (o, q) in enumerate(((.06, .16), (.24, .18), (.44, .26))): block(m, (0, 0, top+sum((.16, .18, .26)[:k])), (w+o, w+o, q+.012), None, .022, '', R=R, rough=rough*.6)
    v0, v1, tall = look.BAND['glyph']; wc, zc = (w+.44)/2+.004, h-.26; k_ = tall/.20/4; u = R.random()      # signs round the cap, as every cap of this people has
    for i in range(4): A = rot(i*math.pi/2); m.quad('XanTrim', *[A @ np.array((s*(wc-.03), -wc, zc+q)) for s, q in ((-1, .03), (1, .03), (1, .23), (-1, .23))], [(u, v0), (u+(2*wc-.06)*k_, v0), (u+(2*wc-.06)*k_, v1), (u, v1)], .95)
    m.solid((0, 0, h/2), (w+.05, w+.05, h)); return weather(m)


def channel(L=2*U, w=.55, seed=1, spout=False, mouth=None):
    """A dry stone water channel; the water in it, and its fall from the spout, are the game's own. mouth: the clear width between the spout's cheeks, the `notch` that lite.water gives for the fall that stands there (docs/water.md). The lip lies .92 past the end, .14 over the foot."""
    m = Mesh(); R = random.Random(f'channel{L}{seed}{spout}')
    for s in (-1, 1): course(m, (0, s*(w/2+.17)-.17), (L, s*(w/2+.17)-.17), 0, .40, 0, .34, R, 1.1, .035, 'd', .010, rough=.1, gap=.002); m.solid((L/2, s*(w/2+.17), .2), (L, .34, .4))
    m.quad(SLAB, (0, -w/2-.05, .12), (L, -w/2-.05, .12), (L, w/2+.05, .12), (0, w/2+.05, .12), None, np.array([.24, .30, .27])); m.solid((L/2, 0, 0), (L, w, .24)); g_ = np.random.default_rng(seed+5)
    for s in (-1, 1): y_ = s*w/2; q_ = [(0, y_, .10), (L, y_, .10), (L, y_, .385), (0, y_, .385)]; m.quad(SLAB, *(q_ if s > 0 else q_[::-1]), None, .62)      # its lining, behind the joints of its stones
    from lite.hearth import lump
    for i in range(int(L*1.2)): r_ = g_.uniform(.02, .045); lump(m, np.array((g_.uniform(.05, L-.05), g_.uniform(-w/2+.06, w/2-.06), .12+r_*.2)), (r_*1.3, r_, r_*.7), SLAB, None, g_, g_.uniform(.45, .9), 6)      # what the spring has carried down
    if spout: block(m, (L+.42, 0, -.06), (1.0, w+.30, .20), None, .04, '', R=R); [block(m, (L+.42, s*((mouth or w-.04)/2+w/2+.14)/2, .14), (1.0, w/2+.14-(mouth or w-.04)/2, .31), None, .035, 'd', R=R) for s in (-1, 1)]; m.solid((L+.42, 0, .04), (1., w+.3, .2)); [block(m, (L+a, 0, z), (b, w+.28-.02*i, .275), None, .03, 'd', R=R, rough=.05) for i, (a, b, z) in enumerate(((.02, 1.56, -.335), (-.13, 1.26, -.61), (-.28, .96, -.885)))]; [block(m, (L+a-.04, 0, z), (b-.10, w+.17, .36), None, .01, 'ud', R=R, rough=0, tone=.6) for a, b, z in ((.02, 1.56, -.37), (-.13, 1.26, -.64), (-.28, .96, -.87))]      # three courses that step out of the wall and carry the spout
    return weather(m)


def quay(L=4*U, h=2.2, who='sleeper', steps=0, seed=1):
    """The river's edge: a wall of great blocks with a lip, ground behind it. steps: how many modules of it are a stair down to the water."""
    m = Mesh(); R = random.Random(f'quay{L}{h}{steps}{seed}'); sweep(m, [(0, 0), (L, 0)], [(.16, -h, .02, -.30, WALL[who], None)]); course(m, (0, 0), (L, 0), -.30, .32, .16, .8, R, 1.4, .05, 'd', .02, rough=.12); hull(m, [(x, y, z) for x in (0, L) for y, z in ((-.16, -h), (.8, -h), (-.1, .02), (.8, .02))]); return weather(m, foot=-h)


def mooring(seed=1):
    """A mooring stone with a rope's groove."""
    m = Mesh(); R = random.Random(f'mooring{seed}'); block(m, (0, 0, -.3), (.42, .42, .78), None, .06, 'd', R=R); block(m, (0, 0, .48), (.32, .32, .10), None, .02, 'du', R=R); block(m, (0, 0, .58), (.46, .46, .22), None, .07, '', R=R); m.solid((0, 0, .25), (.44, .44, 1.1)); craft.turns(m, (0, 0, .53), (0, 0, 1), .33, .33, 3, .022, look.REED, 'rope', up=(1, 0, 0)); return weather(m)


def wall_creeper(L=3., h=2.4, seed=1, full=.8, long=False, stems=False, face=.24):
    """Green that hangs over a step's edge, on a run that starts at the origin and looks towards -y. A model of its own, laid on any tier. face: how far the wall stands out of the line at its head: .24 for a battered step, .10 for a quarry's."""
    m = Mesh(); f = Face((0, -face, 0), (L, -face, 0), (0, -face, h), (L, -face, h)); from sheets import leaf as lf; c = climber.Look(cells=lf.cells(look.LEAF), leaf='XanLeaf', stem='XanWood', flower=.0, full=full, size=1.1, deep=.5); climber.spill(m, f, .1, L-.1, c, drop=min(h*.92, 3.2) if long else min(h*.8, 1.9), back=.35 if face > .2 else .10, seed=seed, cushion=face > .2)
    if stems:                                                   # and the old wood it hangs from, down the face
        from lite import grown
        G = grown.wall((0, -.10, 0), (1, 0, 0), (0, -1, 0)); g = np.random.default_rng(seed+3)
        for i in range(max(2, round(L/1.1))): grown.grip(m, G, (L*(i+g.uniform(.25, .75))/max(2, round(L/1.1)), h-.02), look.BARK, r=float(g.uniform(.018, .034)), long=h*float(g.uniform(.45, .8)), way=(float(g.uniform(-.3, .3)), -1), pull=(0, -1), seed=seed*7+i, forks=2, wander=.3, grip=.15, moss=.3, near=False, hair=False, bounds=(0, L, .1, h+.1), head=.1)
    return m


def storey(crown='wave'):
    """The height to give `house` so that its flat roof lies one storey, 3.66 m, over its foot: the next street."""
    return round(2*U-.12-look.BAND[crown][2]*.92, 4)


def loggia(L=4*U, d=3*U, crown='eye', who='sleeper', bays=3, parapet=.55, sides=(1, 1), free=False, seed=1):
    """An open-fronted room under a street: piers before, a back and side walls of the same stone, a flat roof one storey up. Its front line is y 0, it runs from x 0. free: it stands by itself, so its back and its ends are finished as its front is."""
    from inside import wall as inner, ceiling
    m = Mesh(); R = random.Random(f'loggia{L}{d}{crown}{bays}{seed}'); h = storey(crown); low = 2.70; w = .62
    def add(p, at, yaw=0.): m.add(p, at, yaw)
    add(inner(L=round(L-.9, 4), h=low+.5, kind=who, band=None, seed=seed, niches=((round((L-.9)*.5, 3), 1.05, 1.1, .8, .36),)), (.45, d-.5, 0)); add(inner(L=round(d-.7, 4), h=low+.5, kind=who, band=None, seed=seed+1), (.45, .2, 0), math.pi/2); add(inner(L=round(d-.7, 4), h=low+.5, kind=who, band=None, seed=seed+2), (L-.45, d-.5, 0), -math.pi/2)
    add(ceiling(round(L-.9, 4), round(d-.95, 4), who, 0, seed), (.45, .52, low+.36)); m.quad('XanFlag', (.4, -.06, .02), (L-.4, -.06, .02), (L-.4, d-.45, .02), (.4, d-.45, .02), None, .85); m.solid((L/2, d/2, -.18), (L, d, .4))
    n = bays; xs = [w/2+.10+(L-w-.2)*i/n for i in range(n+1)]
    for i, x in enumerate(xs):
        v0_, v1_, tall_ = look.BAND['glyph']; b_ = .22; k_ = tall_/b_/4; o_ = R.random()
        for A_ in (rot(0), rot(math.pi/2), rot(-math.pi/2)): hw = w*(1-.08*.55)/2-.004; m.quad('XanTrim', *[A_ @ np.array((sx_*hw, -hw, z_))+(x, .28, 0) for sx_, z_ in ((-1, 1.36), (1, 1.36), (1, 1.36+b_), (-1, 1.36+b_))], [(o_, v0_), (o_+2*hw*k_, v0_), (o_+2*hw*k_, v1_), (o_, v1_)], 1.)      # a belt of signs round it
        for A_, n_ in ((rot(0), ('serpent', 'tree', 'keeper')[i % 3]), (rot(math.pi/2), 'tree'), (rot(-math.pi/2), 'keeper')): x0, y0, x1, y1 = look.PANEL[n_]; hp = w*.40; zp = 1.36+b_+.05; hh_ = min(low-.42-zp, hp*2*(y1-y0)/(x1-x0)*.5*(1 if n_ != 'serpent' else 1)); hw_ = min(hp, hh_/((y1-y0)/(x1-x0))*1.); yy = w*(1-.08*.70)/2+.002; m.quad('XanRelief', *[A_ @ np.array((s_*hp, -yy, z_))+(x, .28, 0) for s_, z_ in ((-1, zp), (1, zp), (1, zp+hh_), (-1, zp+hh_))], [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 1.)      # and a figure over it
        block(m, (x, .28, 0), (w+.22, w+.22, .26), None, .04, 'd', R=R); block(m, (x, .28, .26), (w, w, low-.62), None, .035, 'du', R=R, taper=.08); block(m, (x, .28, low-.36), (w+.06, w+.06, .14), None, .03, '', R=R); block(m, (x, .28, low-.22), (w+.34, w+.12, .24), None, .04, '', R=R); m.solid((x, .28, low/2), (w+.05, w+.05, low))
    course(m, (0, 0), (L, 0), low, h-.22-low+.02, .02, .62, R, 1.9, .04, '', .006); v = look.BAND[crown][2]*.92; z = h-.10
    sweep(m, [(0, 0), (L, 0), (L, d), (0, d)] if free else [(0, 0), (L, 0)], [(.0, z-.12, .10, z-.12, SLAB, .85), (.10, z-.12, .10, z, SLAB, None), (.10, z, .06, z, SLAB, .9), (.06, z, .06, z+v, TRIM[who], crown), (.06, z+v, .26, z+v, SLAB, .5), (.17, z+v, .17, z+v+.20, SLAB, .45), (-.26, z+v+.18+parapet*.86, -.26, z+v+.18, SLAB, .45)], free); z += v
    course(m, (0, 0), (L, 0), z, .26, .26, .66, R, 1.5, .045, 'd', .010); course(m, (.02, 0), (L-.02, 0), z+.24, parapet-.02, .02, .42, R, 1.4, .045, 'd', .015)
    m.quad('XanFlag', (0, .1, z+.22), (L, .1, z+.22), (L, d, z+.22), (0, d, z+.22), None, .95); m.solid((L/2, .3, (low+z+.22)/2), (L, .6, z+.22-low)); m.solid((L/2, d/2, z), (L, d, .44)); m.solid((L/2, .2, z+.22+(parapet+.1)/2), (L, .45, parapet+.1))
    for s, k in ((0, sides[0]), (1, sides[1])):
        if k: X = L if s else 0; q = [(X, 0, 0), (X, d, 0), (X, d, z+.2), (X, 0, z+.2)]; m.quad(WALL[who], *(q if s else q[::-1]), None, .92)
    if free:
        add(inner(L=round(L, 4), h=round(z-.08, 4), kind=who, band=None, plinth=False, seed=seed+5, thick=.3, niches=tuple((round(L*t, 3), .95, .95, 1.0, .26) for t in (.18, .5, .82))), (L, d-.0, 0), math.pi)
        for p, q in (((L, 0), (L, d)), ((L, d), (0, d)), ((0, d), (0, 0))):
            p, q = np.array(p, float), np.array(q, float); u = (q-p)/np.hypot(*(q-p)); e = np.hypot(*(q-p)); n = np.array([u[1], -u[0]]); y = math.atan2(u[1], u[0]); course(m, p-u*.12, q+u*.12, 0, .36, .12, .3, R, 1.3, .04, 'kd', .010); course(m, p-u*.26, q-u*.40, z, .26, .26, .66, R, 1.5, .045, 'd', .010); course(m, p-u*.02, q-u*.44, z+.24, parapet-.02, .02, .42, R, 1.4, .045, 'd', .015); m.solid((*((p+q)/2-n*.2), z+.22+(parapet+.1)/2), (e, .45, parapet+.1), y)
    for x in (.22, L-.22): m.solid((x, d/2, low/2), (.44, d, low))
    m.solid((L/2, d-.25, low/2), (L, .5, low)); return weather(m, green=.2)


def crane(seed=1):
    """The masons' tread-wheel crane of Tsonac, from the shared proof of it, in this kit's timber and stone. It lifts over the water to +x."""
    import sys
    sys.path.append(str(look.ROOT/'tools'))
    import cranes_proof as cp
    pins = craft.Stock('XanMetal', {**look.BRONZE.rows, 'a': look.BRONZE.rows['bar']}, 1., 'bronze'); cp.stocks = lambda: (look.WOOD, pins, look.REED); m = Mesh(); cp.tsonac(m); rows = m.parts.pop('block'); m.parts[SLAB] = [(P, UV, C*.95, N) for P, UV, C, N in rows]; m.solid((-.3, 0, 1.6), (3.6, 2.4, 3.2)); return m


EARTH = np.array([.40, .31, .22])


def bed(L=2*U, w=.95, h=.44, seed=1):
    """A stone-edged bed of earth for a roof or a court. What grows in it are rows of `plants`."""
    m = Mesh(); R = random.Random(f'bed{L}{w}{seed}'); t = .20
    for i in range(4):
        A = rot(i*math.pi/2); a, y = ((L, w) if i % 2 == 0 else (w-2*t, L)); q = cuts(R, a, .95)
        for s, e in zip(q, q[1:]): block(m, A @ np.array(((s+e)/2-a/2, -y/2+t/2, 0)), (e-s-.004, t, h-.085+R.uniform(-.01, .01)), A, .025, 'd', R=R, rough=.06); block(m, A @ np.array(((s+e)/2-a/2, -y/2+t/2-.02, h-.12)), (e-s-.006, t+.08, .125+R.uniform(-.004, .006)), A, .034, '', R=R, rough=.10)
        m.solid(A @ np.array((0, -y/2+t/2, h/2)), (a, t, h), i*math.pi/2)
    [block(m, (i*(L/2-t/2), j*(w/2-t/2), 0), (t+.12, t+.12, h+.10+.05*R.random()), None, .055, 'd', R=R, rough=.22) for i in (-1, 1) for j in (-1, 1)]; [block(m, (i*(L/2-t/2), j*(w/2-t/2), h+.10), (t*.80, t*.80, .13), None, .05, 'd', R=R, rough=.3) for i in (-1, 1) for j in (-1, 1)]      # its corners step up
    n = max(4, round(L/.15)); X = np.linspace(-L/2+t-.02, L/2-t+.02, n+1); g = np.random.default_rng(seed); P = np.array([[(x, y, h-.10+g.uniform(-.040, .050)) for x in X] for y in np.linspace(-w/2+t-.02, w/2-t+.02, 7)]); m.grid('XanRock', P, P[..., :2]/2, (EARTH*.40)[None, None]*g.uniform(.55, 1.35, P.shape[:2])[..., None], smooth=False)
    for i in range(int(L*15)):                              # clods and old leaves
        s = g.uniform(.03, .085); block(m, (g.uniform(-L/2+t, L/2-t), g.uniform(-w/2+t, w/2-t), h-.115), (s*1.8, s*1.2, s), rot(g.uniform(0, 6), g.uniform(-.4, .4)), s*.25, 'd', 'XanRock', EARTH*g.uniform(.45, 1.1), R, .5)
    m.solid((0, 0, h/2-.06), (L-.1, w-.1, h-.12)); return weather(m, damp=.3, green=.35)


def crossing(w=1.0, wide=1.5, h=.40, seed=1):
    """Two slabs over a channel, with a step up on each side: a way across for feet."""
    m = Mesh(); R = random.Random(f'cross{w}{wide}{seed}'); k = w+.9
    for i in (-1, 1): block(m, (0, i*wide/4, h+.005), (k, wide/2-.01, .13), None, .03, '', R=R, rough=.05); block(m, (i*(k/2+.17), 0, 0), (.42, wide, .27), None, .04, 'd', R=R, rough=.08); m.solid((i*(k/2+.17), 0, .135), (.42, wide, .27))
    m.solid((0, 0, h+.07), (k, wide, .13)); return weather(m, damp=.3, green=.2)


def flue(h=.85, seed=1):
    """The head of a smoke-hole in a roof that people walk on: a square stone collar with a slab on four stubs."""
    m = Mesh(); R = random.Random(f'flue{h}{seed}')
    for i in range(4): A = rot(i*math.pi/2); block(m, A @ np.array((.11, -.36, 0)), (.72, .22, h-.30), A, .03, 'd', R=R, rough=.06); block(m, A @ np.array((.36, -.36, h-.30)), (.18, .18, .20), A, .02, 'd', R=R)
    m.quad(SLAB, (-.26, -.26, h-.45), (.26, -.26, h-.45), (.26, .26, h-.45), (-.26, .26, h-.45), None, .10); block(m, (0, 0, h-.10), (1.12, 1.12, .12), None, .035, '', R=R, rough=.06); m.solid((0, 0, h/2), (.96, .96, h)); return weather(m, damp=.2, green=.15)


def ramp(L=4*U, w=2*U, h=2.44, seed=1):
    """A way for sledges, from its head at y 0 down towards you: packed rubble between kerbs, with the ruts of the runners."""
    m = Mesh(); R = random.Random(f'ramp{L}{w}{h}{seed}'); n = max(3, round(L/.9)); g = np.random.default_rng(seed); X = np.array([-w/2, -w*.31, -w*.24, -w*.12, 0, w*.12, w*.24, w*.31, w/2]); D = np.array([0, .02, -.07, .01, .03, .01, -.07, .02, 0]); P = np.array([[(x, -L*i/n, h*(1-i/n)+d+(g.uniform(-.03, .03) if 0 < i < n else 0)) for x, d in zip(X, D)] for i in range(n+1)]); m.grid('XanRock', P[:, ::-1], P[:, ::-1, :2]/4, .85*(1+.12*noise(P, 1.6).reshape(P.shape[:2]))[..., None]*np.ones(3), smooth=False)
    for s in (-1, 1): cheek(m, s*(w/2+.2), .40, .05, h, -L, 0, R, rise=.26, loose=.03, down=-.3)
    hull(m, [(x, y, z) for x in (-w/2, w/2) for y, z in ((0, h), (0, h-1.), (-L, 0), (-L, -.6))]); m.steps = [(0, -L*(i+.5)/12, h*(1-(i+.5)/12)-.3, w, L/12, .6, 0.) for i in range(12)]; return weather(m, green=.25)


def blocks(nx=3, ny=2, nz=2, size=(1.3, .85, .62), seed=1, chipped=False):
    """Cut stone stacked for the sledge, on two baulks of timber."""
    m = Mesh(); R = random.Random(f'blocks{nx}{ny}{nz}{seed}'); a, b, c = size
    for x in (-nx*a*.3, nx*a*.3): craft.member(m, (x, -ny*b/2-.12, .07), (x, ny*b/2+.12, .07), .16, .14, look.WOOD, 'beam0', seed=1)
    for k in range(nz):
        for i in range(nx-(k > 0)*(nx > 2)):
            for j in range(ny):
                if k == nz-1 and R.random() < .25: continue
                hull(m, block(m, ((i-(nx-(k > 0)*(nx > 2)-1)/2)*(a+.03)+R.uniform(-.03, .03), (j-(ny-1)/2)*(b+.03)+R.uniform(-.02, .02), .14+k*(c+.005)), size, rot(R.uniform(-.05, .05)), .048 if chipped else .018, '', R=R, rough=.19 if chipped else .13, tone=R.uniform(.67 if chipped else .82, 1.06)))
    return weather(m, damp=.2, green=.1)


def _sawn(m, P, x0, x1, z0, z1, o, t, R, i):
    """A bed that was sawn free: smooth stone in one or two courses, each proud of the kerf between them."""
    n = 2 if z1-z0 > .7 else 1; h = (z1-z0)/n
    for c in range(n):
        a, b = z0+c*h, z0+(c+1)*h; e = .013; q = o+R.uniform(-.006, .010); u, v = R.random(), R.random(); m.quad(SLAB, P(x0+e, a+e, q), P(x1-e, a+e, q), P(x1-e, b-e, q), P(x0+e, b-e, q), [(x/4+u, y/4+v) for x, y in ((x0, a), (x1, a), (x1, b), (x0, b))], t*.92)
        for A, B in (((x0+e, a+e), (x0, a)), ((x1-e, a+e), (x1, a)), ((x1-e, b-e), (x1, b)), ((x0+e, b-e), (x0, b))): pass
        r = [(x0+e, a+e), (x1-e, a+e), (x1-e, b-e), (x0+e, b-e)]; f = [(x0, a), (x1, a), (x1, b), (x0, b)]
        for k in range(4): l = (k+1) % 4; m.quad(SLAB, P(*f[k], o-.014), P(*f[l], o-.014), P(*r[l], q), P(*r[k], q), None, t*(.92 if k == 2 else .62))


def _hewn(m, P, x0, x1, z0, z1, o, t, g, run, u):
    """A slab of the living rock as the wedge left it: it swells and breaks in facets, true only at its rim."""
    nx, nz = max(3, round((x1-x0)/.22)), max(3, round((z1-z0)/.22)); X, Z = np.meshgrid(np.linspace(x0, x1, nx+1), np.linspace(z0, z1, nz+1)); D = .62*g.uniform(-.09, .13, X.shape); D[1:-1, 1:-1] = .5*D[1:-1, 1:-1]+.125*(D[:-2, 1:-1]+D[2:, 1:-1]+D[1:-1, :-2]+D[1:-1, 2:]); D *= 1.5; D[[0, -1]] = 0; D[:, [0, -1]] = 0; X[1:-1, 1:-1] += g.uniform(-.05, .05, X[1:-1, 1:-1].shape); Z[1:-1, 1:-1] += g.uniform(-.05, .05, Z[1:-1, 1:-1].shape)
    # The wedge splits the bed down a crooked line. Keep both lips sharp.
    j = nx//2
    C = t*(1+.7*D+g.uniform(-.025, .025, D.shape))
    X,Z,D,C = [np.insert(a,[j,j],a[:,[j,j]],axis=1) for a in (X,Z,D,C)]
    X[:,j] -= .038
    X[:,j+2] += .029
    D[1:-1,j+1] = np.maximum(D[1:-1,j+1]-.091,-.096)
    C[:,j+1] *= .21
    C[:,j] *= 1.14
    C[0] *= .57
    C[:,-1] *= .71
    Q = np.array([[P(x,z,o+b) for x,z,b in zip(*row)] for row in zip(X,Z,D)])
    m.grid('XanRock', Q, np.stack([(run+X)/1.9+u, Z/1.9+u], -1),
           C[..., None]*np.ones(3), smooth=False)


def quarry(L=4*U, h=3.05, corner=None, wedges=True, seed=1):
    """A bench of a quarry: the living rock cut back in slabs, with the grooves of the picks, ledges where a block came away, and a row of the holes its wedges stood in. Runs and corners as `tier`."""
    m = Mesh(); R = random.Random(f'quarry{L}{h}{corner}{seed}'); g = np.random.default_rng(seed*7+int(L*10)); path = [(0, 0), (L, 0)]+({'out': [(L, L)], 'in': [(L, -L)]}[corner] if corner else []); n = 4; Z = [0, h*.30, h*.62, h*.86, h]; run = 0.
    for i in range(len(path)-1):
        a, c = np.array(path[i], float), np.array(path[i+1], float); Q = np.hypot(*(c-a)); d = (c-a)/Q; nn = np.array([d[1], -d[0]]); k = max(2, round(Q/1.25)); xs = np.r_[0, np.sort((np.arange(1, k)+g.uniform(-.25, .25, k-1))*Q/k), Q]; O = np.zeros((k, n)); O = .06+g.uniform(0, .034, (k, n)); O[0] = O[-1] = .06
        for j in range(k):
            for z in range(n):
                o = O[j, z]; P = lambda x, zz, q: (*(a+d*x+nn*q), zz); t = R.uniform(.84, 1.04); u = R.random(); x0, x1, z0, z1 = xs[j], xs[j+1], Z[z], Z[z+1]; _hewn(m, P, x0, x1, z0, z1, o, t, g, run, .37*seed) if (j*3+z*2+seed) % 5 not in (0, 3) else _sawn(m, P, x0, x1, z0, z1, o, t, R, i)
                up = O[j, z+1] if z < n-1 else .0
                if abs(o-up) > .005: q = [P(x0, z1, o), P(x1, z1, o), P(x1, z1, up), P(x0, z1, up)]; m.quad('XanRock', *q, None, 1.02 if o > up else .86)
                if j < k-1 and abs(o-O[j+1, z]) > .005: v = O[j+1, z]; q = [P(x1, z0, o), P(x1, z0, v), P(x1, z1, v), P(x1, z1, o)]; m.quad('XanRock', *q, None, .92)
        m.quad('XanRock', *[(*(a+d*x-nn*.05), zz) for x, zz in ((-.2, -.05), (Q+.2, -.05), (Q+.2, h), (-.2, h))], None, .78)      # what is behind the joints
        if wedges:
            x0 = R.uniform(.3, .5)*Q
            for w in range(6):
                X = x0+w*.24
                q = O[min(np.searchsorted(xs, X)-1, k-1), 1]+.004; zz = Z[1]+.42; X < Q-.3 and m.quad(SLAB, *[(*(a+d*(X+s*.045)+nn*q), zz+t*.10) for s, t in ((-1, 0), (1, 0), (1, 1), (-1, 1))], None, .16)
        hull(m, [(*(p+nn*o), z) for p in (a, c) for o in (-.8, .12) for z in (0, h)]); run += Q
    return weather(m, green=.3)


def lamp(h=1.1, w=.46, seed=1):
    """A street lamp of this people: a post of one stone, a box with four panes of horn, a stepped lid. The light is a row at h+.32."""
    m = Mesh(); R = random.Random(f'lamp{h}{seed}'); block(m, (0, 0, 0), (w+.22, w+.22, .16), None, .035, 'd', R=R, rough=.05); block(m, (0, 0, .16), (w, w, h-.30), None, .035, 'd', R=R, taper=.16); block(m, (0, 0, h-.14), (w+.14, w+.14, .14), None, .03, '', R=R, rough=.05); s = w/2
    for i in range(4):
        A = rot(i*math.pi/2); block(m, A @ np.array((s-.05, -s+.05, h)), (.12, .12, .50), A, .02, 'du', R=R); m.quad('XanGlow', *[A @ np.array(p) for p in ((-s+.10, -s+.075, h), (s-.10, -s+.075, h), (s-.10, -s+.075, h+.50), (-s+.10, -s+.075, h+.50))], [(.1, .1), (.6, .1), (.6, .85), (.1, .85)], 1.)
    for z, k, t in ((h+.50, w+.20, .12), (h+.62, w-.04, .11), (h+.73, w*.45, .12)): block(m, (0, 0, z), (k, k, t), None, .03, 'd', R=R, rough=.05)
    m.solid((0, 0, (h+.7)/2), (w+.12, w+.12, h+.7)); m.fire = ('lantern', (0, 0, h+.26), .3); return weather(m, damp=.4, green=.3)


def drape(w=1.2, front=.62, back=.4, dye='red', over=(.42, .55, .24), seed=1):
    """A cloth hung over the parapet of a roof to air: its foot line is the front of the wall, z 0 is the under edge of the coping, as `storey` puts it (.22 under the roof). over: the parapet's thickness, its height and how far the coping stands out."""
    import paint
    from lite import wares
    from lite import hollow
    st = wares.dyes(paint.CLOTHS, 'XanCloth'); m = Mesh(); g = np.random.default_rng(seed); t, h, o = over; top = .26+h
    line = hollow.curve([(0, t+.06, top-back), (0, t+.05, top-.08), (0, t-.02, top+.022), (0, .04, top+.026), (0, -.045, top-.05), (0, -.06, .38), (0, -o-.01, .290), (0, -o-.075, .20), (0, -o-.085, .22-front*.55), (0, -o-.07, .22-front)], .075)[0]
    run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]; run = np.interp(run[-1]-run, [0, .15, run[-1]], [1., .86, 0.]); n = max(14, round(w/.055)); X = np.linspace(-w/2, w/2, n); hang = np.clip((.2-line[:, 2])/front, 0, 1); inner = np.clip((line[:, 1]-t*.6)/t, 0, 1)*.5; f = np.maximum(hang, inner); ph = g.uniform(0, 6, 3)
    fold = lambda x, k: (.026*math.sin(17*x+ph[0]+1.1*math.sin(4*x+ph[1]))+.010*math.sin(41*x+ph[2]))*f[k]*(.6+.4*math.sin(5*x+ph[1]))
    P = np.array([[(x*(1-.07*hang[k]), y-.02*hang[k]-abs(fold(x, k))*(1 if y < .1 else -1)-.010, z+(.035*math.sin(4*x+ph[1])+.012*math.sin(11*x))*hang[k]) for x in X] for k, (_, y, z) in enumerate(line)]); UV = np.array([[((x+w/2)/2+.13*seed, float(st.v(dye, r))) for x in X] for r in run]); C = .92*np.ones((len(line), n, 3))*np.array([[1+6*fold(x, k) for x in X] for k in range(len(line))])[..., None]; m.grid('XanCloth', P, UV, C); return m


def weeds(w=3., d=1.6, n=16, seed=1, broad=False):
    """What comes up between flags that are walked on: low tufts of grass and rosettes, a hand high at most, in lines as the joints run. The origin is the middle. No solid."""
    m = Mesh(); g = np.random.default_rng(seed); F = look.REED
    for i in range(n):
        if i % 5 == 0: cx, cy = g.uniform(-w/2, w/2), g.uniform(-d/2, d/2)
        x, y = cx+g.normal(0, .10), cy+g.normal(0, .035); flat = g.random() < .35; k = int(g.integers(5, 7)); tone = np.array((.34, .46, .18))*g.uniform(.65, 1.15)*(1, 1, g.uniform(.7, 1.4))
        for j in range(k):
            t = math.tau*j/k+g.normal(0, .3); l = g.uniform(.05, .10) if flat else g.uniform(.06, .17); o = np.array((math.cos(t), math.sin(t), 0)); c = np.array((x, y, 0))+o*.008
            if broad:
                t_ = np.linspace(0.,1.,4)
                l *= g.uniform(.48,1.16)
                side = np.array((-o[1],o[0],0.))
                mid = c+o*l*t_[:,None]+side*g.uniform(-.026,.026)*t_[:,None]**2
                mid[:,2] += l*(np.sin(t_*2.55)*(.36 if flat else .78)+.18*t_)-.009
                r = (.001+g.uniform(.06,.21)*l*np.sin(math.pi*t_)**g.uniform(.5,1.6))[:,None]*side
                face = np.stack((mid-r,mid+(0,0,.006),mid+r),axis=1)
                uv = np.stack(np.meshgrid(g.uniform(.07,.92)+np.array([-.004,0,.004]),
                                F.v('thatch',g.uniform(.1,.76)+l*.48*t_)),axis=-1)
                m.grid(F.mat,face,uv,tone*(g.uniform(.78,1.8),1.5,1.38),back=True)
                continue
            pts = [c, c+o*l*.55+(0, 0, l*.35), c+o*l+(0, 0, l*.12)] if flat else [c, c+o*l*.22+(0, 0, l*.62), c+o*l*(.45+.3*g.random())+(0, 0, l*g.uniform(.75, 1.))]
            # At most 16 mm wide. A two-sided blade shares the original
            # centreline without the eight bevels of a timber section.
            half = np.array((-o[1],o[0],0.))*(.008 if flat else .004)
            offset = np.array([.65,1.,.14])[:,None]*half
            blade = np.stack((pts-offset,pts+offset),axis=1)
            uv = np.stack(np.meshgrid([.30,.305],F.v('thatch',np.array([.4,.44,.48]))),axis=-1)
            m.grid(F.mat,blade,uv,tone*g.uniform(.8,1.2),back=True)
    return m


def washing(L=3.2, high=1.85, dyes=('red', 'straw', 'dun'), seed=1):
    """A rope between two poles with cloths hung to dry: along x, its middle at the origin."""
    import paint
    from lite import wares, works
    m = Mesh(); g = np.random.default_rng(seed); st = wares.dyes(paint.CLOTHS, 'XanCloth')
    for i, s in enumerate((-1, 1)): works.pole(m, (s*(L/2+.04), 0, -.12), (s*L/2, 0, high+.12), .042, look.WOOD, seed=seed+i); m.solid((s*L/2, 0, high/2), (.12, .12, high))
    sag = lambda x: high-.10*(1-(2*x/L)**2); craft.rope(m, [(x, 0, sag(x)) for x in np.linspace(-L/2, L/2, 9)], .012, look.REED, tail=False); x = -L/2+.18
    from lite import drape as drape_
    T = dict(red=(.92, .26, .15), jade=(.24, .68, .54), straw=(1.15, 1.0, .66), dun=(.80, .70, .52))
    for i, d in enumerate(dyes):
        w = (L-.5)/len(dyes)*g.uniform(.72, .90); drape_.over(m, (x, 0, sag(x)+.006), (x+w, 0, sag(x+w)+.006), g.uniform(.62, .95), look.WEAVE, col=T[d], seed=seed*7+i, uneven=.35, r=.034, stripes=[(.08, .13, T['straw']), (.17, .19, T['straw'])] if i % 2 == 0 else None, fringe=0); x += w+(L-.5)/len(dyes)*.12
    return m


def rack(L=1.7, h=1.75, seed=1):
    """A drying frame against a face of rock: two leaning poles and rails with reed bundles over them. Its foot is at y -.45, its head at y 0."""
    from lite import works
    m = Mesh(); at = lambda s, t: np.array((s*L/2, -.45*(1-t), h*t))
    for i, s in enumerate((-1, 1)): works.pole(m, at(s, -.03), at(s, 1.06), .040, look.WOOD, seed=seed+i)
    for i, t in enumerate((.30, .56, .82)):
        works.pole(m, at(-1.08, t)+(0, -.05, 0), at(1.08, t)+(0, -.05, 0), .028, look.WOOD, seed=seed+5+i); [craft.turns(m, at(s, t)+(0, -.02, 0), (0, .25, 1), .10, .10, 3, .009, look.REED, 'rope') for s in (-1, 1)]
        for k in range(5): x = -.80+.40*k; q = at(x, t)+(0, -.085, .03); craft.bent(m, [q+(0, .10, -.30), q+(0, .05, -.05), q+(.01, 0, .035), q+(.015, -.05, -.06), q+(.02, -.07, -.34+.05*(k % 2))], .15, .035, look.REED, 'thatch')
    m.solid((0, -.24, h/2), (L, .50, h)); return m


PIECES = {f.__name__: f for f in (sill, parapet, tier, frieze, flight, newel, paving, kerb, house, leaf, pier, channel, quay, mooring, wall_creeper, loggia, crane, bed, crossing, flue, ramp, blocks, quarry, lamp, drape, washing, rack)}
