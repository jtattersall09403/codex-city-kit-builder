"""What the marsh put in and what the army left: roots, pipes and pumps, irons on a wall; the bunk, the racks and the boards of a guardroom. Each stands with its back at y = 0 and looks south, or
hangs from z = 0. The racks are cut to the held arms and tools: a sword is 1.0 m, a bow 1.4, a war hammer 1.5, a pickaxe 0.85, a shield 0.75 (kits/core/furnish/measures.jsonl)."""
import math
import numpy as np
from looks import BAY, B, DYES, F, I, LEAF, W                                                  # noqa: F401
from lite import climber, cover, craft, ironwork
from sheets import leaf
from lite.mesh import Mesh
from drift import pole, TONE
from vault import block, rnd


def eased(P, rounds=2):
    """A path with its kinks taken out, its two ends where they were: a root bends, it never snaps."""
    P = np.asarray(P, float).copy()
    for _ in range(rounds if len(P) > 4 else 0): P[1:-1] = P[1:-1]*.5+(P[:-2]+P[2:])*.25
    return P


def limb(m, path, radii, sides=6, col=1., flat=1., bark=False):
    """A root or a bough: a tube along a path that thins, its bark running with it, moss on what looks up. bark: lobed and knotted, for one seen from near by."""
    P = np.asarray(path, float); R = np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(radii)), radii)
    if bark and len(P) < 40:                                            # knots and lobes need rings to stand on
        from scipy.interpolate import PchipInterpolator
        L = float(np.linalg.norm(np.diff(P, axis=0), axis=1).sum()); k = int(np.clip(L/max(.15, float(np.median(R))*.6), len(P), 32)); t = np.linspace(0, 1, len(P)); P = PchipInterpolator(t, eased(P))(np.linspace(0, 1, k)); R = np.interp(np.linspace(0, 1, k), t, R)
    elif len(P) > 3 and R.max() > .012: from scipy.interpolate import PchipInterpolator; t = np.linspace(0, 1, len(P)); k = min(round(len(P)*1.25), 15); P = PchipInterpolator(t, eased(P))(np.linspace(0, 1, k)); R = np.interp(np.linspace(0, 1, k), t, R)
    d = np.gradient(P, axis=0); d /= np.maximum(np.linalg.norm(d, axis=1), 1e-9)[:, None]; x = np.cross(d[0], (.3, .9, .2)); x /= max(np.linalg.norm(x), 1e-6); A = np.linspace(0, math.tau, sides+1); G = []; run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; ph = 7.3*P[0][0]+3.1*P[0][1]; K = []
    for p, t, r, l in zip(P, d, R, run):
        x = x-t*(x @ t); x /= np.linalg.norm(x); y = np.cross(t, x); lob = lambda a: (.17*math.sin(2*a+1.1*l+ph)+.12*math.sin(3*a-2.3*l+ph)+.07*math.sin(5*a+4.*l)+.13*max(0, math.sin(5.1*l+2*a+ph))**4) if bark else .12*math.sin(3*a+7*p[2])
        G.append([p+(x*math.cos(a)+y*math.sin(a)*flat)*r*(1+lob(a)) for a in A]); K.append([(1+1.1*lob(a), max(0, (x*math.cos(a)+y*math.sin(a))[2])) for a in A])
    K = np.array(K); up = np.clip((K[..., 1]-.25)*1.5, 0, 1)*(.55+.45*np.sin(3.7*run+ph))[:, None]*(.8 if bark else .4); c = np.broadcast_to(np.asarray(col, float), 3)*np.clip(K[..., :1], .55, 1.25); c = c*(1-up[..., None])+np.array([.62, .86, .34])*np.clip(K[..., :1], .6, 1.2)*up[..., None]
    k = max(1, round(math.tau*float(np.median(R))/1.0)); U = np.stack(np.broadcast_arrays(run[:, None]/1.6+ph, np.linspace(0, k if bark or R.max() > .12 else max(.14, math.tau*float(R.max())/1.6), sides+1)[None]+ph*.37), -1); m.grid('iwbark', np.array(G), U, c, True)


def rootlets(m, P, n, g, long=(.2, .7), r=.006):
    """The fine hair of a root, hanging from the places P in threads and small wads."""
    for i in range(n):
        p = np.asarray(P[int(g.integers(len(P)))], float); L = g.uniform(*long); a, w = g.uniform(0, 6.3), g.uniform(.04, .13)*L; limb(m, [p+[w*math.sin(5*t+a)*t, w*math.cos(4*t+a)*t, -L*t+.12*L*t*t] for t in (0, .35, .7, 1.)], [r*1.6, r*1.1, r*.4], 3, g.uniform(.5, .8))


def roots(seed=0, n=7, drop=2.2, spread=1.1, thick=.10):
    """A knot of roots that has come through a vault: from a crown at z = 0 they hang, fork and feel for the floor."""
    m = Mesh(); g = rnd(seed, 41)
    def grow(p, v, r, L, depth):
        k = max(4, int(L/.16)); P = [np.array(p, float)]; v = np.array(v, float)
        for i in range(k): v = v+g.normal(0, .20, 3)+[0, 0, -.16]; v /= np.linalg.norm(v); P.append(P[-1]+v*L/k)
        limb(m, P, [r, r*.72, r*.40, r*.10], 8 if r > .05 else 6 if r > .03 else 4 if r > .014 else 3, g.uniform(.46, .74)*np.array([1., .95, .86]), 1., r > .05); r > .02 and rootlets(m, P[k//3:], 3, g, (.15, .5), .005)
        if depth:
            for j in range(int(g.integers(1, 4))): i = int(g.integers(k//4, k)); a = g.uniform(0, 6.3); grow(P[i], v*.4+[.8*math.cos(a), .8*math.sin(a), -.2], r*.45*(1-.4*i/k), L*g.uniform(.35, .7), depth-1)
    for i in range(n): a = math.tau*i/n+g.uniform(-.3, .3); q = g.uniform(.2, 1.)*spread; grow((.22*math.cos(a), .22*math.sin(a), .25), (q*math.cos(a), q*math.sin(a), -.35), thick*g.uniform(.45, 1.1), drop*g.uniform(.45, 1.05), 2)
    from drift import revolve, stone                                     # the soil and the mat of root it broke the vault with
    revolve(m, [(0, 0, z) for z in (.55, .30, .08, -.10, -.24, -.33)], np.array([.62, .60, .50, .36, .20, .03])*(.7+.35*spread), 14, 'iwearth', (.80, .70, .56), seed, .20)
    for i in range(26): a = g.uniform(0, 6.3); q = g.uniform(.15, .62)*(.7+.35*spread); z = -.30+.75*(q/(.62*(.7+.35*spread)))**2; b = a+g.uniform(-1.2, 1.2); limb(m, [(q*math.cos(a), q*math.sin(a), z+.02), (q*.8*math.cos((a+b)/2), q*.8*math.sin((a+b)/2), z-.10), (q*.9*math.cos(b), q*.9*math.sin(b), z+.0)], [.022, .026, .014], 5, g.uniform(.45, .8))
    for i in range(16): a = g.uniform(0, 6.3); q = g.uniform(.45, .75)*(.7+.35*spread); stone(m, (q*math.cos(a), q*math.sin(a), g.uniform(.02, .16)), g.uniform(.06, .16, 3), seed*17+i, 'iwbrick' if i % 3 else 'iwdress', g.uniform(.5, .9), .2)
    rootlets(m, [(q*math.cos(a), q*math.sin(a), -.1) for a, q in zip(g.uniform(0, 6.3, 20), g.uniform(.1, .5, 20))], 22, g, (.2, .8), .005)
    return m


def wallroots(seed=0, wide=2.6, high=3.2, n=9, thick=.062):
    """Roots over a wall's face from its head down, flat to it at y = 0 and out into the room at the foot."""
    m = Mesh(); g = rnd(seed, 42)
    def run(x, z, r, L, side, depth):
        P = []; k = max(5, int(L/.2))
        for i in range(k+1): t = i/k; P.append((x, -r*.62-.02-.10*max(0, .25-z)*(z < .25)-.10*math.exp(-((z-2.06)/.16)**2)-.10*(z < .60), max(z, .03))); x += side*.10*g.uniform(.0, 1.1)+g.normal(0, .045); z -= L/k*g.uniform(.65, 1.05); side = side*.93+g.normal(0, .35)
        limb(m, P, [r, r*.8, r*.45, r*.12], 8 if r > .045 else 6 if r > .025 else 4, g.uniform(.6, .95)*np.array([1., .96, .88]), .92, r > .045)
        if depth:
            for j in range(int(g.integers(1, 4))): q = P[int(g.integers(k//4, k))]; run(q[0], q[2], r*.5, L*.5, g.choice([-1.6, 1.6]), depth-1)
    n = round(n*1.7)
    for i in range(n): run((i+.5)/n*wide-wide/2+g.uniform(-.15, .15), high-g.uniform(0, .3), thick*g.uniform(.35, 1.1), high*g.uniform(.5, 1.12), g.uniform(-1, 1), 2)
    return m


def boughroot(seed=0, high=5., out=2.2, n=5, thick=.26):
    """Roots as thick as a man that have come out of a split in a wall at z = high and gone down its face at y = 0 into the ground to the south."""
    from lite import cover
    m = Mesh(); g = rnd(seed, 49)
    for i in range(n):
        x = (i-(n-1)/2)*.42+g.uniform(-.15, .15); r = thick*g.uniform(.5, 1.05); s = np.sign(x) or 1; h = high*g.uniform(.72, 1.02); e = out*g.uniform(.6, 1.25); X = x*3.4+g.uniform(-.7, .7)
        P = [(x*.5, .7, h+.15), (x*.8, .0, h), (x*1.2, -r*.9-.05, h-.7), (x*1.7+g.normal(0, .15), -r-.05, h*.55), (x*2.3+g.normal(0, .2), -r-.16, h*.22), (x*2.9, -e*.5, .16), (X, -e, .02), (X*1.15, -e*1.4, -.45)]
        T = np.linspace(0, 1, 18); k = np.linspace(0, 1, len(P)); from scipy.interpolate import PchipInterpolator; C = PchipInterpolator(k, np.array(P))(T); C[1:-1] += g.normal(0, .035, (16, 3)); limb(m, C, [r*.9, r*1.05, r*.95, r*.8, r*.62, r*.25], 12, g.uniform(.66, .95)*np.array([1., .96, .88]), 1., True); m.hull([C[j]+[a, b, 0] for j in (12, 15) for a in (-r*.6, r*.6) for b in (-r*.6, r*.6)]+[C[12]+[0, 0, r], C[15]+[0, 0, r]])
        for j in range(6):                                              # lesser ones leave it, feel down the stone and end in it
            q = int(g.integers(3, 12)); s_ = g.choice([-1, 1]); L = g.uniform(.7, 1.5); W_ = [C[q]+[s_*L*.42*math.sin(t*1.5)+.05*math.sin(9*t+j), -.03-.05*math.sin(t*3.1), -L*t] for t in np.linspace(0, 1, 8)]; W_ = [w for w in W_ if w[2] > .02]
            if len(W_) > 3: limb(m, W_, [r*.36, r*.26, r*.16, .015], 7, g.uniform(.6, .9), 1., True)
        rootlets(m, C[2:12], 7, g, (.2, .7))
    return m


def greatroot(seed=0, drop=3.8, thick=.42, spread=2.1, n=9):
    """One root as thick as a man that has come down through a vault and spread its feet over the floor, with lesser ones wound about it. It hangs from z = drop and stands on z = 0."""
    m = Mesh(); g = rnd(seed, 50); b = g.uniform(-.25, .25, 2)
    from lite import cover
    limb(m, [(b[0], b[1], drop+.5), (b[0]*.9, b[1]*.9, drop-.4), (b[0]*.3, b[1]*.2, drop*.62), (-b[0]*.3, 0, drop*.36), (0, 0, .45), (0, 0, .05)], [thick*.72, thick*.80, thick*.88, thick, thick*1.25, thick*1.5], 20, (.86, .82, .72), 1., True)
    for i in range(n):
        a = math.tau*i/n+g.uniform(-.25, .25); d = np.array([math.cos(a), math.sin(a), 0]); t = np.array([-d[1], d[0], 0])*g.uniform(-.5, .5); L = spread*g.uniform(.65, 1.2); r = thick*g.uniform(.30, .52); limb(m, [d*thick*.45+[0, 0, 1.25], d*thick*.95+[0, 0, .62], d*L*.45+t*.3+[0, 0, .26], d*L*.72+t+[0, 0, .10], d*L+t*1.5+[0, 0, -.06]], [r*.8, r*1.1, r*.8, r*.5, r*.12], 10, g.uniform(.72, .95)*np.array([1., .96, .86]), 1., True)
        limb(m, [d*L*.5+t*.35+[0, 0, .2], d*L*.8-t*.6+[0, 0, .08], d*L*1.15-t*1.3+[0, 0, -.03]], [r*.4, r*.25, .012], 5, g.uniform(.7, .9))
    for i in range(6):
        a = i*1.1+g.uniform(0, .6); A = np.linspace(0, 1, 12); w = g.choice([-1, 1])*g.uniform(1.2, 3.4); limb(m, [np.array([math.cos(a+w*t), math.sin(a+w*t), 0])*(thick*(.92+.35*max(0, .3-t)))+[.03*math.sin(11*t+i), .03*math.cos(9*t+i), drop+.3-(drop+.2)*t] for t in np.linspace(0, 1, 22)], [.12, .10, .08, .05], 8, g.uniform(.6, .85), 1., True)
    for i in range(20): a, q = g.uniform(0, 6.3), g.uniform(.4, 1.3); p = np.array([q*math.cos(a), q*math.sin(a), drop+.2]); L = g.uniform(.4, 1.6); limb(m, [p, p+[g.normal(0, .1), g.normal(0, .1), -L*.5], p+[g.normal(0, .18), g.normal(0, .18), -L]], [.03, .018, .005], 4, g.uniform(.6, .9))
    m.solid((0, 0, drop/2), (thick*1.7, thick*1.7, drop)); m.solid((0, 0, .15), (thick*3.4, thick*3.4, .3)); return m


def pads(seed=0, r=2.4, n=74):
    """Lily leaves and floating weed on still water at z = 0."""
    m = Mesh(); g = rnd(seed, 51); C = leaf.cells(LEAF); u0, v0, u1, v1 = C['mat']
    for i in range(0): x, y = g.normal(0, r*.5, 2); a = g.uniform(0, 6.3); w, h = g.uniform(.7, 1.5, 2); d, e = np.array([math.cos(a), math.sin(a), 0])*w, np.array([-math.sin(a), math.cos(a), 0])*h; p = np.array([x, y, .012+.002*i]); m.quad('iwleaf', p-d-e, p+d-e, p+d+e, p-d+e, [(u0, 1-v1), (u1, 1-v1), (u1, 1-v0), (u0, 1-v0)], g.uniform(.7, 1.05)*np.array([.95, 1.1, .6]), [(0, 0, 1)]*4)
    for i in range(n): x, y = g.normal(0, r*.6, 2); q = g.uniform(.07, .23); t0 = g.uniform(0, 6.3); A = np.linspace(.25, math.tau-.25, 9)+t0; z = .024+.004*(i % 4); P = [(x, y, z-.004)]+[(x+q*math.cos(a), y+q*math.sin(a), z+.012*math.sin(3*a)) for a in A]; m.poly('iwchalk', np.array(P), None, g.uniform(.75, 1.1)*np.array([.30, .46, .16]))
    return m


def firebasket(high=1.15, seed=0):
    """An iron basket on three legs for a watch fire; the fire's bed is at z = high."""
    m = Mesh(); v = (I.v('bar', 0), I.v('bar', 1)); s = (I.v('strap', 0), I.v('strap', 1)); P = lambda a, r, z: (r*math.cos(a), r*math.sin(a), z)
    for i in range(3): a = math.tau*i/3+.4; m.beam('iwmetal', P(a, .42, 0), P(a, .14, high-.12), .035, .035, uvrow=v, ends=True)
    for r, z in ((.20, high-.14), (.30, high+.08), (.37, high+.34)):
        for i in range(12): a, b = math.tau*i/12, math.tau*(i+1)/12; m.beam('iwmetal', P(a, r, z), P(b, r, z), .012, .05, uvrow=s)
    for i in range(10): a = math.tau*i/10; m.beam('iwmetal', P(a, .20, high-.14), P(a, .39, high+.42), .022, .014, uvrow=v, ends=True)
    m.poly('iwearth', [P(math.tau*i/10, .23, high-.06) for i in range(10)], None, (.25, .22, .20)); g = rnd(seed, 52)
    for i in range(7): a = g.uniform(0, 6.3); craft.member(m, P(a, .25, high+.0), P(a+2.6, .22, high+.12+.02*i), .06, .06, W, 'beam1', seed=i, col=.16)
    m.solid((0, 0, high/2), (.6, .6, high+.5)); return m


def cloth(m, a, b, drop, row='linen', seed=0, col=1., ragged=.05):
    """A cloth that hangs from the line a to b, `drop` long, in soft folds, its foot uneven. Seen from both sides."""
    g = np.random.default_rng([abs(int(seed)), 53]); a, b = np.asarray(a, float), np.asarray(b, float); L = float(np.linalg.norm(b-a)); u = (b-a)/L; n = np.array([-u[1], u[0], 0]); k = max(5, round(L/.09)); q = max(4, round(drop/.20)); S, T = np.linspace(0, 1, k+1), np.linspace(0, 1, q+1); ph = g.uniform(0, 6.3, 3); w = g.uniform(2.2, 3.6)*max(1, L/.8); e = g.uniform(-ragged, ragged, k+1); u0 = g.random()
    f = (.060*np.sin(w*math.tau*S*.5+ph[0]+.5*np.sin(5*S+ph[2]))+.030*np.sin(w*5*S+ph[1]))[None]*(.30+.9*T[:, None])+.012*np.sin(13*S[None]+9*T[:, None]+ph[1])*np.sin(7*T[:, None]+ph[0])+(.05*T*np.sin(2*T+ph[2]))[:, None]; pull = .06*np.sin(math.pi*S)[None]*(1-T[:, None])**2; P = a+(b-a)*S[None, :, None]+n*f[..., None]-np.array([0, 0, 1.])*(T[:, None]*(drop+e[None])+pull)[..., None]
    UV = np.stack(np.broadcast_arrays(u0+S[None]*L/DYES.metres, DYES.v(row, .04+.88*T)[:, None]), -1); c = np.asarray(col, float)*np.ones(3); C = (1.02-3.2*np.abs(np.minimum(f, 0))-.10*T[:, None])[..., None]*c; m.grid('iwcloth', P, UV, np.clip(C, .3, 1.3), True); return m


def line(m, a, b, n=5, seed=0, sag=.22, long=(.5, .95), wide=(.45, .85)):
    """Washing on a rope from a to b."""
    g = np.random.default_rng([abs(int(seed)), 54]); a, b = np.asarray(a, float), np.asarray(b, float); craft.rope(m, craft.sag(a, b, sag, 9), .010, F); L = np.linalg.norm(b-a); u = (b-a)/L; at = lambda t: a+(b-a)*t-[0, 0, sag*4*t*(1-t)]; t = .08; i = 0
    while i < n and t < .9: w = g.uniform(*wide)/L; e = min(t+w, .96); cloth(m, at(t), at(e), g.uniform(*long), ('linen', 'linen', 'blue', 'rust', 'olive')[int(g.integers(5))], seed*31+i, g.uniform(.85, 1.1)); t = e+g.uniform(.05, .22)/L+max(0, (.86-e)/max(1, n-i)-w); i += 1
    return m


def hearthring(r=.62, seed=0):
    """Stones set round an open fire, black on the side to it, and ash within."""
    from drift import stone
    m = Mesh(); g = rnd(seed, 55); n = 13; m.poly('iwearth', [(r*.95*math.cos(a), r*.95*math.sin(a), .03) for a in np.linspace(0, math.tau, 12, endpoint=False)], None, (.42, .40, .38))
    for i in range(n): a = math.tau*i/n+g.uniform(-.08, .08); q = r*g.uniform(.95, 1.12); stone(m, (q*math.cos(a), q*math.sin(a), .07), g.uniform(.17, .29, 3)*[1.2, 1., .85], seed*40+i, 'iwdress', g.uniform(.45, .8), .14)
    return m


def log(long=2.1, r=.19, seed=0):
    """A trunk laid down for a seat, its bark on."""
    m = Mesh(); g = rnd(seed, 56); X = np.linspace(-long/2, long/2, 7); limb(m, [(x, .03*math.sin(3*x), r*.86) for x in X], [r*1.05, r, r*.98, r*.93], 11, (.72, .66, .56)); [craft.pin(m, (s*long/2-.01*s, .03*math.sin(3*s*long/2), r*.86), (s*long/2+.01*s, .03*math.sin(3*s*long/2), r*.86), r*(1.0 if s < 0 else .9), W, 'edge', sides=11) for s in (-1, 1)]
    for i in range(3): x = g.uniform(-long*.4, long*.4); limb(m, [(x, 0, r*1.5), (x+.05, g.uniform(-.1, .1), r*2+.12)], [.045, .03], 5, .6)
    m.solid((0, 0, r*.9), (long, r*1.7, r*1.8)); return m


def leanto(w=2.4, d=2.0, high=1.75, seed=0, row='linen'):
    """A sail over a ridge pole on two forked sticks, its back edge pegged to the ground to the north: an outlaw's roof."""
    from lite import wares
    m = Mesh(); g = rnd(seed, 57); [pole(m, (s*w/2, -d*.28, -.3), (s*w/2+g.uniform(-.05, .05), -d*.28, high+.12), .05, W, col=.8, seed=s+2) for s in (-1, 1)]; pole(m, (-w/2-.25, -d*.28, high), (w/2+.25, -d*.28, high+.05), .045, W, col=.8, seed=9)
    m.add(wares.cloth([(-w/2, -d*.28, high+.05), (w/2, -d*.28, high+.08), (w/2+.12, d/2, .10), (-w/2-.12, d/2, .10)], DYES, row, sag=.16, hem='raw', torn=.10, tie=F, col=.92, seed=seed)); m.add(wares.cloth([(-w/2, -d*.28, high+.04), (w/2, -d*.28, high+.07), (w/2+.05, -d*.55, high-.42), (-w/2-.05, -d*.55, high-.50)], DYES, row, sag=.05, hem='raw', torn=.16, col=.88, seed=seed+3))
    for s in (-1, 0, 1): works_peg = (s*w/2, d/2+.08, 0); pole(m, (works_peg[0], works_peg[1], -.2), (works_peg[0], works_peg[1]+.06, .22), .025, W, col=.7)
    return m


def seals(seed=0, at=((-.95, 2.32, .62), (-.30, 2.62, .30), (.92, 2.34, .44)), r=.095):
    """The Empire's lead seals on chains, hung over a way that was shut: (x, height of the hook, length)."""
    m = Mesh()
    for i, (x, z, L) in enumerate(at):
        ironwork.ring(m, (x, -.04, z), (0, -1, 0), .035, .010, I); craft.chain(m, craft.sag((x, -.06, z-.03), (x+.02, -.07, z-L), 0, max(3, int(L/.12))), I, 'bar', .055, .008); c = (x+.02, -.07, z-L-r)
        craft.turned(m, (c[0], -.052, c[2]), (0, -1, 0), [(0, .01), (0, r), (.022, r), (.030, r*.86), (.026, .01)], B, 'plate', 16, .9); ironwork.ring(m, (c[0], -.088, c[2]), (0, -1, 0), r*.72, .007, B); [m.beam('iwmetal', (c[0]-r*.4*q, -.09, c[2]-r*.35), (c[0], -.09, c[2]+r*.4), .010, .006, uvrow=(B.v('bar', 0), B.v('bar', 1))) for q in (-1, 1)]
    return m


def tied(p=.72, high=.95, to=(1.3, -1.6), seed=0):
    """A rope made fast round a square post of side p and paid out over the floor to `to`."""
    m = Mesh(); g = rnd(seed, 58); q = p/2+.03
    craft.lashing(m, (0, 0, high+.09), (0, 0, 1), p+.02, p+.02, 5, .021, F); [craft.rope(m, [(to[0]+(.34-.03*k)*math.cos(t)*1.1, to[1]+(.34-.03*k)*math.sin(t), .03+.034*k+.01*math.sin(3*t)) for t in np.linspace(k, k+math.tau, 15)], .02, F, tail=False) for k in range(4)]
    e = np.array([to[0], to[1], .03]); P = [(q*.4, -q-.02, high), (q*.5, -q-.12, high-.35), (q*.8, -q-.22, .10)]+[tuple(np.array([q, -q-.3, .025])*(1-t)+e*t+[.22*math.sin(7*t), .16*math.sin(5*t+1), 0]) for t in np.linspace(.1, 1, 9)]; craft.rope(m, P, .02, F); return m


def pipe(kind='outfall', seed=0, long=1.6, r=.13):
    """Cast pipe, green with age. outfall: from a wall down to a drain; run: along a wall at the height of a hand; riser: floor to vault."""
    m = Mesh(); g = rnd(seed, 43)
    def tube(P, r): A = np.linspace(0, math.tau, 11); P = np.asarray(P, float); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; x = np.array([1., 0, 0]) if abs(d[0][0]) < .9 else np.array([0, 0, 1.]); G = []; run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; [G.append([p+(np.cross(t, x)*math.sin(a)+x*math.cos(a))*r for a in A]) for p, t in zip(P, d)]; m.grid('iwmetal', np.array(G), np.stack(np.broadcast_arrays(run[:, None]/B.metres, B.v('plate', np.linspace(0, 1, 11))[None]), -1), (.62, .92, .78), True)
    def flange(p, d): p, d = np.asarray(p, float), np.asarray(d, float); craft.pin(m, p-d*.03, p+d*.03, r*1.45, B, 'plate', sides=12, heads=(True, True), head=1.)
    if kind == 'outfall': a = np.linspace(0, math.pi/2, 7); tube([(0, .1, .95), (0, -.28, .95), *[(0, -.28-.34*math.sin(t), .95-.34*(1-math.cos(t))) for t in a[1:]], (0, -.62, .16)], r); flange((0, -.04, .95), (0, 1, 0)); flange((0, -.62, .42), (0, 0, 1)); m.solid((0, -.35, .5), (.32, .8, 1.1))
    if kind == 'run': tube([(-long/2, -r-.06, 1.0), (0, -r-.07, .985), (long/2, -r-.06, 1.0)], r); [flange((x, -r-.06, 1.), (1, 0, 0)) for x in (-long/2+.05, long/2-.05)]; [m.box('iwmetal', (x, -r-.06, .82), (.05, .34, .36), 0, .7) for x in (-long*.25, long*.25)]; m.solid((0, -.2, 1.), (long, .35, .3))
    if kind == 'riser': tube([(0, -r-.07, .0), (.01, -r-.08, 1.4), (0, -r-.07, 2.9)], r); [flange((0, -r-.07, z), (0, 0, 1)) for z in (.10, 1.5)]; craft.pin(m, (0, -.36, 1.15), (0, -.10, 1.15), .03, I, 'bar'); [ironwork.ring(m, (0, -.38, 1.26), (0, -1, 0), .13, .022, I)]; m.solid((0, -.2, 1.45), (.34, .4, 2.9))
    return m


def pump(seed=0):
    """A hand pump on a stone, with its long bent handle and a spout over a trough."""
    m = Mesh(); block(m, (0, -.35, 0), (.62, .62, .20), arris=.05, seed=seed); c = (0, -.35, 0); craft.turned(m, (0, -.35, .20), (0, 0, 1), [(0, .17), (.05, .17), (.07, .11), (.62, .10), (.66, .15), (.74, .15), (.76, .10), (.98, .10), (1.0, .13), (1.06, .10), (1.12, .02)], I, 'plate', 12, .9)
    craft.bent(m, [(0, -.45, .78), (0, -.66, .82), (0, -.78, .74), (0, -.80, .62)], .09, .09, I, 'bar'); craft.bent(m, [(0, -.30, 1.30), (0, -.05, 1.42), (0, .02, 1.10), (.02, .04, .62)], .045, .06, I, 'bar'); craft.pin(m, (0, -.35, 1.2), (0, -.35, 1.36), .025, I, 'bar'); m.solid((0, -.35, .65), (.4, .5, 1.3)); return m


def shackles(seed=0):
    """Two irons on a wall, a ring between, one chain broken short."""
    m = Mesh(); g = rnd(seed, 44)
    for x, L in ((-.42, .75), (.42, .75 if seed % 2 else .32)):
        block(m, (x, -.01, 1.52), (.20, .10, .20), 'iwdress', .02, 0, .9, ''); ironwork.ring(m, (x, -.07, 1.60), (0, -1, 0), .055, .014, I); craft.chain(m, craft.sag((x, -.09, 1.55), (x+g.uniform(-.10, .10), -.10, 1.55-L), .0, 4), I, 'bar', .065, .009)
        if L > .5: ironwork.ring(m, (x, -.10, 1.55-L-.06), (.3, -1, 0), .06, .016, I)
    return m


def straws(m, at, n, g, long=(.12, .34), flat=.25, col=(1.05, .96, .70)):
    """Loose straw: n stalks about the places given by at() -> (point, way out), each its own blade."""
    for i in range(n):
        p, o = at(); p, o = np.asarray(p, float), np.asarray(o, float); a = g.normal(0, .7); c, s_ = math.cos(a), math.sin(a); d = np.array([o[0]*c-o[1]*s_, o[0]*s_+o[1]*c, g.uniform(-.5, .5)*flat]); L = g.uniform(*long); cover._spike(m, p, p+d*L, g.uniform(.0028, .0050), F, g, np.array(col)*g.uniform(.6, 1.15))


def litter(seed=0, r=1.1, n=170, oblong=1.):
    """Straw trodden over a floor, thick in the middle, thin at its edge. It lies on z = 0."""
    m = Mesh(); g = rnd(seed, 66)
    def at(): a, q = g.uniform(0, math.tau), r*g.uniform(0, 1)**.7; b = g.uniform(0, math.tau); return (q*math.cos(a)*oblong, q*math.sin(a), g.uniform(.006, .03)), (math.cos(b), math.sin(b), 0)
    straws(m, at, n, g, (.14, .42), .08); return m


def bedding(m, at, size=(1.92, .80), seed=0, row='linen', yaw=0.):
    """A straw mattress that has burst at its seams, a crushed pillow and a blanket thrown back over it, one edge hanging: laid on boards at `at`, its length along x."""
    g = np.random.default_rng([abs(int(seed)), 64]); L, D = size; c, s = math.cos(yaw), math.sin(yaw); T = lambda P: np.stack((P[..., 0]*c-P[..., 1]*s, P[..., 0]*s+P[..., 1]*c, P[..., 2]), -1)+np.asarray(at, float); ph = g.uniform(0, 6, 6)
    lump = lambda x, y: .022*np.sin(6*x+ph[0])*np.sin(9*y+ph[1])+.016*np.sin(13*x+ph[2]+3*y)+.030*np.exp(-((x+.1)/.5)**2)*-1
    top = lambda x, y: .185*np.sqrt(np.clip(1-np.maximum(np.abs(2*x/L)**8, np.abs(2*y/D)**6), 0, 1))+lump(x, y)*np.clip(1-np.abs(2*y/D)**4, 0, 1)
    X, Y = np.meshgrid(np.linspace(-1, 1, 19)*L/2, np.linspace(-1, 1, 11)*D/2); Z = np.maximum(top(X, Y), 0); shade = np.clip(1.02+6*lump(X, Y), .7, 1.2)*(1-.30*np.abs(2*Y/D)**8); m.grid('iwcloth', T(np.stack((X, Y, Z), -1)), np.stack((X/DYES.metres, DYES.v('linen', .5+.42*2*Y/D)), -1), shade[..., None]*np.array([1.08, .96, .72]), True)
    u, w = np.meshgrid(np.linspace(-1, 1, 11), np.linspace(-1, 1, 11)); e = np.sqrt(np.clip(1-np.maximum(np.abs(u)**4, np.abs(w)**4), 0, 1)); dent = .055*np.exp(-(u**2+(w-.1)**2)/.25); q = np.stack((u*.19-L/2+.23, w*D*.38+.02*np.sin(4*u), .15+.15*e-dent+.010*np.sin(8*u+ph[3])*np.sin(7*w)), -1); m.grid('iwcloth', T(q), np.stack((u*.05, DYES.v('linen', .5+.3*w)), -1), (np.clip(.75+.35*e-2*dent, .5, 1.1))[..., None]*np.array([1., .93, .80]), True)
    a = g.uniform(-.25, .15); U, V = np.meshgrid(np.linspace(0, 1, 23), np.linspace(0, 1, 17)); sk = g.uniform(-.28, .28); bx = -L/2+.55+a+sk*(V-.3)+U*(L-.60-a-sk*(V-.3))+.03*np.sin(5*V+ph[2]); ay = D/2-.03-V*(D+.36); over = np.clip(-(ay+D/2), 0, 1); by = np.maximum(ay, -D/2-.035-.035*np.sin(11*U+ph[4])*np.clip(over/.12, 0, 1))
    wr = .5+.5*np.sin(14*U+5*V*np.sin(ph[3])+2.2*np.sin(4*V+ph[0])+ph[5]); wr2 = np.sin(9*V+7*U+ph[1]); roll = .06*np.exp(-(U/.07)**2); hz = np.maximum(top(bx, np.clip(ay, -D/2*.93, D/2*.93)), .10)+.012+.034*wr**2*(.4+.6*np.sin(3*V+ph[2])**2)+.010*wr2+roll-over*(1.+.14*np.sin(5*U+ph[2]))
    m.grid('iwcloth', T(np.stack((bx, by, hz), -1))[:, ::-1], np.stack((U[:, ::-1]*L/DYES.metres, DYES.v(row, .06+.86*V[:, ::-1])), -1), np.clip(.62+.55*wr**2+.10*wr2+2*roll, .45, 1.2)[:, ::-1, None]*np.ones(3), True)
    def edge():
        q = g.uniform(-1, 1); side = g.random(); P = (q*L/2, D/2*.99*g.choice([-1, 1]), g.uniform(.03, .10)) if side < .6 else (-L/2*.99, q*D/2, g.uniform(.03, .12)); o = (0, np.sign(P[1]), 0) if side < .6 else (-1, 0, 0); return T(np.array(P)), (o[0]*c-o[1]*s, o[0]*s+o[1]*c, 0)
    straws(m, edge, 60, g, (.05, .17), .8); return m


def bunk(seed=0, state='whole', levels=2, made=True):
    """The army's bunk, one bed over another, 2.1 by 0.95: turned out by the hundred, pegged so that it comes apart for a cart. The held pallets lie on its boards."""
    m = Mesh(); g = rnd(seed, 45); L, D = 2.12, .98; c = np.array(TONE[state] if state != 'whole' else (1.05, .98, .9)); hz = 1.78 if levels == 2 else 1.0; y = -D/2
    for x in (-L/2+.05, L/2-.05):
        for s in (-1, 1): craft.member(m, (x, y+s*(D/2-.05), 0), (x, y+s*(D/2-.05), hz), .10, .10, W, 'beam0', seed=int(x*9+s*4), col=c); craft.pin(m, (x, y+s*(D/2-.05), hz-.01), (x, y+s*(D/2-.05), hz+.05), .035, W, 'edge', sides=7)
        for z in [q for q in (.40, .86, 1.36, 1.68) if q < hz]: craft.member(m, (x, y-D/2+.08, z), (x, y+D/2-.08, z), .035, .14, W, 'board1', seed=int(z*30), col=c*.95)
    for z in (.36, 1.32)[:levels]:
        for s in (-1, 1): craft.member(m, (-L/2+.08, y+s*(D/2-.05), z), (L/2-.08, y+s*(D/2-.05), z), .045, .17, W, 'board0', seed=int(z*20+s), col=c*g.uniform(.9, 1.05)); [craft.pin(m, (q*(L/2-.05), y+s*(D/2-.05)-.07, z), (q*(L/2-.05), y+s*(D/2-.05)+.07, z), .016, W, 'edge', sides=5) for q in (-1, 1)]
        for i in range(8):
            if state != 'whole' and g.random() < .3: continue
            x = -L/2+.16+i*(L-.32)/7; craft.member(m, (x, y-D/2+.07, z+.035), (x, y+D/2-.07, z+.035), .24, .028, W, f'board{i % 4}', seed=i, col=c*g.uniform(.78, .98), arris=.003)
        m.solid((0, y, z), (L, D, .16))
    if made and state == 'whole': [bedding(m, (0, y, z+.05), (1.90, .80), seed*7+k, ('blue', 'olive', 'rust')[(seed+k) % 3]) for k, z in enumerate((.36, 1.32)[:levels])]
    if levels == 2: [craft.member(m, (.62+q*.17, y-D/2-.02, .0), (.62+q*.17, y-D/2+.0, 1.42), .05, .05, W, 'beam1', col=c) for q in (-1, 1)]; [craft.member(m, (.45, y-D/2-.02, z), (.79, y-D/2-.02, z), .04, .05, W, 'beam1', col=c) for z in (.36, .70, 1.04)]
    [m.solid((x, y, hz/2), (.1, D, hz)) for x in (-L/2+.05, L/2-.05)]; return m


def shelf(wide=1.2, deep=.26, high=1.45, seed=0, boards=1):
    """A plank on two brackets pinned to a wall, its top `high` over the floor, for held things to stand on: reserve its top (role `top`) at the same height. boards: 2 hangs another .42 over it."""
    m = Mesh(); c = .95
    for b in range(boards):
        z = high+.42*b; craft.member(m, (-wide/2, -deep/2-.01, z-.018), (wide/2, -deep/2-.01, z-.018), deep, .036, W, f'board{(seed+b) % 4}', seed=seed+b, col=c); m.solid((0, -deep/2, z-.018), (wide, deep, .036))
        for s in (-1, 1): x = s*(wide/2-.14); craft.member(m, (x, -.03, z-.32), (x, -.03, z-.04), .05, .05, W, 'beam1', seed=seed, col=c*.8); craft.member(m, (x, -.03, z-.28), (x, -deep+.04, z-.05), .04, .045, W, 'beam1', seed=seed+1, col=c*.8)
    return m


def armsrack(seed=0, wide=1.8, state='whole'):
    """A rack for long arms: a foot with a trough for the butts, two rails with a notch for each. The arms are held pieces and stand in it."""
    m = Mesh(); c = np.array((1.0, .92, .84)); h = 1.45
    for s in (-1, 1): craft.member(m, (s*wide/2, -.42, .05), (s*wide/2, -.02, .05), .10, .10, W, 'beam0', col=c); craft.member(m, (s*wide/2, -.10, .08), (s*wide/2, -.06, h), .09, .11, W, 'beam1', seed=s+2, col=c); craft.member(m, (s*wide/2, -.38, .10), (s*wide/2, -.12, .62), .06, .07, W, 'beam1', col=c)
    craft.member(m, (-wide/2-.04, -.32, .13), (wide/2+.04, -.32, .13), .20, .05, W, 'board0', col=c); craft.member(m, (-wide/2-.04, -.42, .18), (wide/2+.04, -.42, .18), .035, .14, W, 'board1', col=c); n = round(wide/.24)
    for z, y in ((.78, -.16), (1.28, -.12)):
        craft.member(m, (-wide/2-.05, y, z), (wide/2+.05, y, z), .07, .10, W, 'beam0', seed=int(z*9), col=c)
        for i in range(n): x = -wide/2+(i+.5)*wide/n; [craft.pin(m, (x+q*.055, y-.02, z), (x+q*.055, y-.16, z+.02), .013, W, 'edge', sides=5) for q in (-1, 1)]
    m.solid((0, -.24, .1), (wide, .42, .2)); m.solid((0, -.1, .75), (wide, .16, 1.4)); return m


def toolrack(seed=0, wide=1.7, state='whole', gear=True):
    """Pegs in a board for picks and spades, a shelf over it for lamps, and the shift's tally marks burnt in."""
    m = Mesh(); c = np.array(TONE[state])*.95; g = rnd(seed, 46)
    for z in (1.05, 1.52): craft.member(m, (-wide/2, -.03, z), (wide/2, -.03, z+g.uniform(-.015, .015)), .045, .17, W, 'board0', seed=int(z*7), col=c); [craft.pin(m, (x, -.02, z), (x, -.20, z+.045), .016, W, 'edge', sides=6) for x in np.linspace(-wide/2+.12, wide/2-.12, 7)]
    craft.member(m, (-wide/2-.05, -.16, 1.84), (wide/2+.05, -.16, 1.84), .30, .035, W, 'board1', seed=3, col=c)
    for x in (-wide/2+.1, wide/2-.1): craft.member(m, (x, -.02, .0), (x, -.02, 2.0), .09, .06, W, 'beam0', seed=4, col=c); craft.member(m, (x, -.28, 1.81), (x, -.03, 1.58), .05, .05, W, 'beam1', col=c)
    for i in range(9): x = -.35+i*.07; m.beam('iwwood', (x, -.056, 1.49), (x+.012*(i % 3), -.056, 1.56), .012, .004, .12)
    if gear and state != 'charred': m.add(pegrail(seed+3, wide-.16, (8, 9, 10)[seed % 3], 1.52), (0, -.03, 0), 0.)
    m.solid((0, -.17, 1.84), (wide, .3, .05)); m.solid((0, -.04, 1.), (wide, .08, 2.)); return m


def keyboard(seed=0):
    """The warden's board: a numbered hook for every cell; most are empty."""
    m = Mesh(); w, h = .95, .62; z = 1.35; craft.member(m, (-w/2, -.02, z), (w/2, -.02, z), .03, h, W, 'board0', col=.8)
    for q in (-1, 1): craft.member(m, (-w/2-.04, -.03, z+q*h/2), (w/2+.04, -.03, z+q*h/2), .05, .06, W, 'beam0', col=.7); craft.member(m, (q*w/2, -.03, z-h/2), (q*w/2, -.03, z+h/2), .05, .06, W, 'beam0', col=.7)
    for j in range(3):
        for i in range(6):
            x, y = -w/2+.12+i*.142, z+.18-j*.19; craft.pin(m, (x, -.03, y), (x, -.085, y+.012), .006, I, 'bar', sides=5)
            if (i*5+j*3+seed) % 4 == 0: ironwork.ring(m, (x, -.07, y-.035), (0, -1, 0), .030, .006, I); [m.beam('iwmetal', (x+k*.012, -.07, y-.065), (x+k*.02, -.068, y-.15), .010, .006, uvrow=(I.v('bar', 0), I.v('bar', 1)), ends=True) for k in (-1, 1)]
    return m


def ledge(wide=1.6, deep=.46, high=.92, seed=0, mat='iwdress'):
    """A stone counter on two blocks, for a gaoler's desk, a pay table or an altar."""
    m = Mesh(); [block(m, (s*(wide/2-.22), -deep/2, 0), (.30, deep-.06, high-.12), mat, .03, seed=s+3, col=.9) for s in (-1, 1)]; block(m, (0, -deep/2, high-.12), (wide, deep, .12), mat, .03, seed=seed, skip=''); [m.solid((s*(wide/2-.22), -deep/2, high/2-.06), (.3, deep-.06, high-.12)) for s in (-1, 1)]; m.solid((0, -deep/2, high-.06), (wide, deep, .12)); return m


def powder(seed=0, wide=2.6):
    """A low stillage of oak for powder casks, chocked, with copper sheet under it so that no nail strikes a spark."""
    m = Mesh(); c = .85
    for y in (-.62, -.16): craft.member(m, (-wide/2, y, .16), (wide/2, y, .16), .14, .14, W, 'beam0', seed=int(y*9)+9, col=c)
    for i in range(5): x = -wide/2+.1+i*(wide-.2)/4; craft.member(m, (x, -.75, .05), (x, -.04, .05), .14, .10, W, 'beam1', seed=i, col=c*.9); craft.member(m, (x, -.70, .27), (x, -.52, .27), .10, .08, W, 'edge' if 0 else 'beam1', seed=i+3, col=c)
    m.solid((0, -.4, .12), (wide, .75, .24)); return m


def unit3(v): v = np.asarray(v, float); return v/np.linalg.norm(v)


CREEP = climber.Look(cells=leaf.cells(LEAF), leaf='iwleaf', stem='iwwood', flower=0.)


def creeper(T, foot, out, wide=3., high=4., seed=0):
    """Green on a wall as it was built. T: the wall's triangles where it stands; foot: where it roots, or the top it spills from where `high` is below 0; out: the way the wall looks. The mesh is in the wall's own place."""
    m = Mesh(); near = np.abs(T.mean(1)[:, :2]-np.asarray(foot)[:2]).max(1) < wide+3; face, holes, over = climber.wall(T[near], foot, out, wide, high)
    if high > 0: climber.climb(m, face, wide/2, CREEP, high=high, wide=wide*.9, holes=holes, seed=seed)
    else: climber.spill(m, face, .1, wide-.1, CREEP, drop=-high*.8, holes=holes, over=over, seed=seed)
    g = np.random.default_rng([abs(int(seed)), 67]); C = leaf.cells(LEAF); K = [k for k in ('ivy', 'bush') if k in C] or list(C)[:1]; o = np.asarray(out, float); o = o/np.linalg.norm(o); t = np.array([-o[1], o[0], 0]); rows = m.parts.get('iwleaf', []); Q = np.concatenate([np.asarray(q[0]).reshape(-1, 3) for q in rows]) if rows else np.zeros((0, 3))
    for i in range(int(min(len(Q)//2, 150*wide*abs(high)/8))):            # small sprays bent out from the wall, dark at the stalk, so the green has a depth of its own
        p = Q[int(g.integers(len(Q)))]+o*g.uniform(.0, .05); h = g.uniform(.16, .36); w = h*g.uniform(.35, .5); a = g.uniform(-.6, .6); d = t*math.cos(a)+o*math.sin(a)*.5; e1 = o*h*g.uniform(.25, .45)+[0, 0, h*g.uniform(-.1, .15)]+t*g.normal(0, .03); e2 = e1+o*h*g.uniform(-.05, .12)-np.array([0, 0, h*g.uniform(.45, .75)]); u0, v0, u1, v1 = C[K[int(g.integers(len(K)))]]; vm = (v0+v1)/2; k = g.uniform(.80, 1.12)*np.array([.95, 1., .8]); n_ = unit3(o*.5+[0, 0, .85])
        m.quad('iwleaf', p-d*w, p+d*w, p+d*w+e1, p-d*w+e1, [(u0, 1-v1), (u1, 1-v1), (u1, 1-vm), (u0, 1-vm)], np.array([k*.78, k*.78, k, k]), [n_]*4); m.quad('iwleaf', p-d*w+e1, p+d*w+e1, p+d*w*.8+e2, p-d*w*.8+e2, [(u0, 1-vm), (u1, 1-vm), (u1, 1-v0), (u0, 1-v0)], np.array([k*.9, k*.9, k*1.1, k*1.1]), [n_]*4)
    return m


def reeds(seed=0, wide=2.4, n=26, high=1.2):
    """A tuft of grass and fern that has rooted along a ledge or a wall's broken top; it stands on z = 0 along x."""
    m = Mesh(); g = rnd(seed, 47); C = leaf.cells(LEAF); K = [k for k in ('grass', 'fern', 'bush') if k in C] or list(C)[:2]
    for i in range(n):
        u0, v0, u1, v1 = C[K[int(g.integers(len(K)))]]; x, y = g.uniform(-wide/2, wide/2), g.uniform(-.3, .3); h = high*g.uniform(.45, 1.); w = h*g.uniform(.6, .9); a = g.uniform(0, math.pi); d = np.array([math.cos(a), math.sin(a), 0])*w/2; t = np.array([g.uniform(-.2, .2), g.uniform(-.35, .1), h])
        p = np.array([x, y, -.05]); m.quad('iwleaf', p-d, p+d, p+d+t, p-d+t, [(u0, 1-v1), (u1, 1-v1), (u1, 1-v0), (u0, 1-v0)], g.uniform(.55, 1.)*np.array([.9, 1., .8]))
    return m


def gangway(a, b, w=1.5, seed=0, rail=True, foot=-1.5):
    """A boarded way up or down from a to b on round posts, cleats across it for the feet, a rope on one side."""
    m = Mesh(); a, b = np.asarray(a, float), np.asarray(b, float); L = np.linalg.norm(b-a); u = (b-a)/L; v = np.array([-u[1], u[0], 0]); v /= np.linalg.norm(v); g = rnd(seed, 48); n = np.cross(u, v)
    for s in (-1, 0, 1): craft.member(m, a+v*s*(w/2-.12)-n*.14, b+v*s*(w/2-.12)-n*.14, .13, .17, W, 'beam0', seed=s+2, col=.75, up=n)
    steep = abs(u[2]) > .12; k = max(2, round(w/.27))
    if steep:
        for i in range(k): q = v*(-w/2+(i+.5)*w/k); craft.member(m, a+q-u*g.uniform(0, .15), b+q+u*g.uniform(0, .15), w/k-.012, .05, W, f'board{i % 4}', seed=i+seed, col=g.uniform(.75, 1.08), up=n)
    else:                                                               # a level way is boarded across, each plank of its own length, some warped, one gone here and there
        t = .02
        while t < L-.05:
            bw = g.uniform(.17, .29)
            if g.random() > .05 or not rail: x0, x1 = -w/2-g.uniform(-.03, .12), w/2+g.uniform(-.03, .12); tilt_ = g.uniform(-.018, .018); p_ = a+u*(t+bw/2); craft.member(m, p_+v*x0+n*(tilt_+g.uniform(0, .012)), p_+v*x1-n*(tilt_-g.uniform(0, .012)), bw, .052, W, f'board{int(g.integers(4))}', seed=int(g.integers(999)), col=g.uniform(.62, 1.08), up=n)
            t += bw+g.uniform(.008, .034)
    if steep: [craft.member(m, a+u*t-v*(w/2-.08)+n*.04, a+u*t+v*(w/2-.08)+n*.04, .07, .035, W, 'beam1', seed=int(t*9), col=.8, up=n) for t in np.arange(.3, L-.1, .42)]
    P = [a+u*t for t in np.linspace(.15, L-.15, max(2, round(L/2.6)+1))]
    for i, p in enumerate(P):
        for s in (-1, 1): top = p+v*s*(w/2+.05); pole(m, (top[0], top[1], foot), (top[0], top[1], top[2]+(.98 if rail and s > 0 else .02)), .075, W, col=.7, seed=i+s)
        craft.member(m, p-v*(w/2+.16)-n*.28, p+v*(w/2+.16)-n*.28, .12, .13, W, 'beam1', seed=i, col=.7)
    if rail: [craft.rope(m, craft.sag(p+v*(w/2+.05)+[0, 0, .88], q+v*(w/2+.05)+[0, 0, .88], .12, 5), .013, F) for p, q in zip(P, P[1:])]
    m.hull([p+v*s*w/2+n*h for p in (a, b) for s in (-1, 1) for h in (-.2, .03)]); return m


def coil(m, at, r=.17, seed=0, turns=6, rad=.011, col=1.):
    """A hank of rope over a peg on a wall at y = 0: at is the peg's end; its loops hang and one is wound about the rest."""
    g = np.random.default_rng([abs(int(seed)), 71]); at = np.asarray(at, float)
    for i in range(turns):
        w, h, y = r*g.uniform(.72, .95), r*g.uniform(1.55, 1.95), -.035-.02*(i % 3)-g.uniform(0, .012); A = np.linspace(0, math.tau, 15); craft.rope(m, [at+[w*math.sin(a)*(1-.25*math.cos(a)), y+.012*math.sin(2*a+i), -h/2+h/2*math.cos(a)] for a in A], rad, F, sides=5, col=col*g.uniform(.8, 1.05), tail=False)
    z = -r*.55; craft.rope(m, [at+[r*.95*math.cos(a), -.055-.055*math.sin(a), z+.012*a] for a in np.linspace(0, math.tau*2, 17)], rad, F, sides=5, col=col*.9)


GEAR = (('coil', 'pick', 'coil', 'bucket', 'saw', 'spade'),
        ('coil', 'hook', 'axe', 'coil', 'bucket'),
        ('coil', 'spade', 'coil', 'saw', 'hammer'),
        ('pick', 'coil', 'tongs', 'shovel', 'coil'),
        ('coil', 'hammer', 'saw', 'bucket', 'coil'),
        ('coil', 'coil', 'coil', 'coil'),
        ('coil', 'hammer', 'axe', 'coil'),
        ('coil', 'bucket', 'coil'),
        ('pick', 'coil', 'spade', 'hammer', 'saw', 'coil'),
        ('axe', 'spade', 'coil', 'hook', 'pick', 'bucket'),
        ('coil', 'hammer', 'tongs', 'pick', 'coil', 'shovel'))


def pegrail(seed=0, wide=1.6, hang=0, z=1.62):
    """A board of pegs with a working place's own gear on it: rope in hanks, picks, spades, a saw, a bucket, a hook, a hammer, a net. All of it belongs to the wall. hang: which of GEAR."""
    m = Mesh(); g = rnd(seed, 72); craft.member(m, (-wide/2, -.02, z), (wide/2, -.02, z+g.uniform(-.012, .012)), .035, .13, W, f'board{seed % 4}', seed=seed, col=.85); hang = GEAR[hang]; n = len(hang); iron = (I.v('bar', 0), I.v('bar', 1))
    for i, k in enumerate(hang):
        x = -wide/2+(i+.5)*wide/n+g.uniform(-.02, .02); craft.pin(m, (x, -.02, z), (x, -.13, z+.03), .013, W, 'edge', sides=6); a = g.uniform(-.10, .10); D = np.array([math.sin(a), 0, -math.cos(a)]); S_ = np.array([math.cos(a), 0, math.sin(a)]); p = np.array([x, -.075, z+.02]); c = g.uniform(.75, 1.05)
        if k == 'coil': coil(m, p+[0, 0, .01], g.uniform(.13, .18), seed*7+i, 6)
        elif k in ('pick', 'hammer', 'axe'):
            L = {'pick': .86, 'hammer': .62, 'axe': .74}[k]; craft.member(m, p+D*-.04, p+D*L, .032, .042, W, 'edge', seed=i, col=c)
            if k == 'pick': craft.bent(m, [p-S_*.30+D*.09-[0, .03, 0], p-S_*.14+D*.005-[0, .03, 0], p+S_*.14+D*.005-[0, .03, 0], p+S_*.30+D*.09-[0, .03, 0]], .036, .050, I, 'bar', taper=.5)
            elif k == 'hammer': craft.member(m, p-S_*.10-[0, .02, 0], p+S_*.10-[0, .02, 0], .065, .075, I, 'bar', seed=i)
            else: m.hull([p]) if False else None; Q = np.array([p-D*.045, p+D*.045, p+D*.11+S_*.15, p-D*.08+S_*.16]); [m.quad('iwmetal', *(Q+[0, y, 0])[::f], [(0, I.v('plate', 0)), (.1, I.v('plate', 0)), (.1, I.v('plate', .4)), (0, I.v('plate', .4))], .9) for y, f in ((-.016, 1), (.016, -1))]
        elif k in ('spade', 'shovel'):
            L = .92; craft.member(m, p+D*-.02, p+D*L*.68, .030, .034, W, 'edge', seed=i, col=c); craft.member(m, p-S_*.06-D*.02, p+S_*.06-D*.02, .028, .034, W, 'edge', seed=i+1, col=c); u = np.linspace(-1, 1, 5); V = np.linspace(0, 1, 6); G = np.array([[p+D*(L*.62+.30*v)+S_*(.105*q*(1-.75*max(0, v-.55)**1.3))+[0, -.022*(1-q*q)-.01, 0] for q in u] for v in V]); UV = np.stack(np.broadcast_arrays(V[:, None]*.3, I.v('plate', .1+.8*(u+1)/2)[None]), -1); m.grid('iwmetal', G[:, ::-1], UV[:, ::-1], .85, True); m.grid('iwmetal', G+[0, .006, 0], UV, .6, True)
        elif k == 'saw':
            L = .62; craft.member(m, p+[0, 0, -.02], p+[0, 0, -.16], .03, .06, W, 'edge', seed=i, col=c); Q = [p+[-.055, .005, -.13], p+[.055, .005, -.13], p+[.01, .005, -.14-L], p+[-.055, .005, -.14-L]]; uv = [(0, I.v('plate', .1)), (0, I.v('plate', .6)), (.4, I.v('plate', .6)), (.4, I.v('plate', .1))]; Q = np.array(Q); m.quad('iwmetal', *(Q-[0, .004, 0])[::-1], uv[::-1], .9); m.quad('iwmetal', *Q, uv, .6)
        elif k == 'bucket': craft.rope(m, [p+[-.12, -.06, -.28], p+[-.08, -.04, -.06], p+[0, 0, .01], p+[.08, -.04, -.06], p+[.12, -.06, -.28]], .008, F, tail=False); craft.turned(m, p+[0, -.07, -.52], (0, 0, 1), [(0, .02), (0, .10), (.03, .105), (.24, .135), (.25, .12), (.05, .09)], W, 'beam1', 12, .85); [craft.turned(m, p+[0, -.07, -.52+q], (0, 0, 1), [(0, r_), (.022, r_+.002)], I, 'strap', 12, .8, cap=False) for q, r_ in ((.05, .112), (.19, .131))]
        elif k == 'hook': craft.bent(m, [p, p+[0, -.01, -.18], p+[.05, -.02, -.27], p+[.10, -.02, -.20]], .014, .014, I, 'bar'); craft.chain(m, craft.sag(p+[.01, 0, 0], p+[.03, 0, -.5], 0, 6), I, 'bar', .05, .007)
        elif k == 'tongs': [craft.bent(m, [p+[q*.01, 0, 0], p+[q*.035, -.01, -.22], p+[-q*.02, -.01, -.42], p+[-q*.045, -.01, -.52], p+[-q*.006, -.01, -.60]], .014, .018, I, 'bar') for q in (-1, 1)]
    m.solid((0, -.05, z-.2), (wide, .10, .6)); return m


def net(seed=0, wide=1.8, drop=.75, z=1.9, mesh=.11):
    """A fishing net slung on a wall between pegs, in swags, its corks along the head: at y = 0, looking south."""
    m = Mesh(); g = rnd(seed, 73); n = round(wide/mesh); k = round(drop/mesh); S = np.linspace(-.5, .5, n+1)*wide; sw = lambda s: .20*np.abs(np.sin((s/wide+.5)*math.pi*2))**.9; P = np.array([[(s*(1-.10*v/k)+.02*math.sin(5*v+s*9), -.05-.05*math.sin(v*.9+s*7)**2, z-sw(s)-v*drop/k*(1-.35*abs(math.cos((s/wide+.5)*math.pi*2)))) for s in S] for v in range(k+1)])
    for q in range(-k+1, n):                                             # each cord runs aslant from edge to edge, and is one length
        for f in (1, -1):
            C = [P[v][i] for v in range(k+1) if 0 <= (i := (q+v if f > 0 else n-q-v)) <= n]
            if len(C) > 1: craft.rope(m, C, .0075, F, sides=3, col=g.uniform(1.0, 1.4), tail=False)
    craft.rope(m, list(P[0]), .009, F); craft.rope(m, list(P[-1]), .007, F); [craft.pin(m, P[0][i]-[.03, 0, 0], P[0][i]+[.03, 0, 0], .028, W, 'edge', sides=7) for i in range(1, n, 3)]; [craft.pin(m, (q*wide, -.0, z+.01), (q*wide, -.12, z+.03), .013, W, 'edge', sides=6) for q in (-.5, 0, .5)]
    return m


def muck(seed=0, half=(1.1, .8), straw=70, stones=44, mat='iwearth', col=(.58, .54, .47), chip='iwbrick'):
    """What is trodden into a floor and never swept: a low crust of dirt with a ragged edge, straw in it, crumbs of the wall. It lies on z = 0."""
    from drift import stone
    m = Mesh(); g = rnd(seed, 81); n = 22; ph = g.uniform(0, 6.3, 4); A = np.linspace(0, math.tau, n+1); e = lambda a: 1+.22*math.sin(3*a+ph[0])+.14*math.sin(5*a+ph[1])+.09*math.sin(9*a+ph[2]); R = (1.12, .80, .55, .30, 0.); Z = (-.010, .001, .006, .010, .012)
    G = np.array([[(half[0]*r*e(a), 0, 0) if False else (half[0]*r*e(a)*math.cos(a), half[1]*r*e(a)*math.sin(a), z+.005*math.sin(7*a+9*r+ph[3])*(0 < r < 1)) for a in A] for r, z in zip(R, Z)]); m.grid(mat, G, G[..., :2]/BAY*1.6, np.asarray(col, float), True)
    def at(): a, q = g.uniform(0, math.tau), g.uniform(0, 1)**.6*1.15; b = g.uniform(0, math.tau); return (half[0]*q*math.cos(a), half[1]*q*math.sin(a), g.uniform(.02, .045)), (math.cos(b), math.sin(b), 0)
    straws(m, at, straw, g, (.12, .36), .08)
    for i in range(stones): a, q = g.uniform(0, math.tau), g.uniform(.7, 1.35); s = g.uniform(.012, .05)*(1+(i % 7 == 0)); stone(m, (half[0]*q*math.cos(a), half[1]*q*math.sin(a), .02+s*.2), (s*1.4, s, s*.7), seed*71+i, chip, g.uniform(.6, 1.05), .22)
    return m


def cage(high=3.4, seed=0, shut=True):
    """An iron cage for one man, hung on a chain from a beam or a vault at z = high: hoops, bars bent outward at the shoulder, a plate floor. It hangs from the origin's height upward."""
    m = Mesh(); g = rnd(seed, 82); row = (I.v('bar', 0), I.v('bar', 1)); s = (I.v('strap', 0), I.v('strap', 1)); prof = ((0., .34), (.55, .40), (1.15, .42), (1.55, .30), (1.78, .10)); n = 12; P = lambda a, r, z: (r*math.cos(a), r*math.sin(a), z)
    for z, r in ((.02, .35), (.62, .41), (1.18, .43), (1.56, .31)): [m.beam('iwmetal', P(math.tau*i/16, r, z), P(math.tau*(i+1)/16, r, z), .016, .05, uvrow=s) for i in range(16)]
    for i in range(n):
        if i == 3 and not shut: continue
        a = math.tau*i/n+g.uniform(-.03, .03); [m.beam('iwmetal', P(a, r0, z0), P(a, r1, z1), .022, .022, uvrow=row) for (z0, r0), (z1, r1) in zip(prof, prof[1:])]
    craft.turned(m, (0, 0, -.02), (0, 0, 1), [(0, .02), (0, .36), (.03, .36), (.03, .02)], I, 'plate', 16, .8); ironwork.ring(m, (0, 0, 1.86), (0, 1, 0), .08, .016, I); craft.chain(m, craft.sag((0, 0, high), (.0, 0, 1.92), 0, max(3, round((high-1.9)/.3))), I, 'bar', .10, .014)
    straws(m, lambda: ((g.uniform(-.25, .25), g.uniform(-.25, .25), .03), (g.normal(), g.normal(), 0)), 24, g, (.1, .3), .1); m.solid((0, 0, .9), (.8, .8, 1.8)); return m


def bunkframe(wide=2.1, high=.86, foot=.42, levels=2, step=1.12, seed=0):
    """The timber a soldier gives a hole in a wall: posts, a sill board to each bed, a rail, a ladder, and the man's number burnt in. The wall's face is y = 0, looking south."""
    m = Mesh(); g = rnd(seed, 83); top = foot+(levels-1)*step+high+.06; w = wide/2+.05
    for s in (-1, 1): craft.member(m, (s*w, -.05, 0), (s*w+g.uniform(-.02, .02), -.05, top), .17, .18, W, 'beam0', seed=seed+s+2, col=.85)
    craft.member(m, (-w-.12, -.05, top+.05), (w+.12, -.05, top+.05), .14, .14, W, 'beam1', seed=seed+5, col=.8)
    for k in range(levels):
        z = foot+k*step; craft.member(m, (-w, -.06, z+.02), (w, -.06, z+.02), .05, .24, W, f'board{(seed+k) % 4}', seed=seed+k, col=g.uniform(.8, 1.)); [craft.pin(m, (s*(w-.02), -.14, z+.02), (s*(w-.02), -.05, z+.02), .016, I, 'bar', sides=6) for s in (-1, 1)]
        for q in range(seed % 3+k+1): m.beam('iwwood', (-.10+q*.06, -.089, z-.04), (-.10+q*.06, -.089, z+.07), .012, .005, .10)
        craft.member(m, (.10, -.14, z+.02), (.22, -.10, z+.02), .02, .02, W, 'edge') if False else None
    x = -w+.45; [craft.member(m, (x+q*.17, -.20, 0), (x+q*.17, -.13, foot+step+.10), .045, .05, W, 'beam1', col=.8) for q in (-1, 1)] if levels > 1 else None; levels > 1 and [craft.pin(m, (x-.19, -.20+.07*z/1.6, z), (x+.19, -.20+.07*z/1.6, z), .018, W, 'edge', sides=6) for z in (.30, .62, .94, 1.26)]
    coil(m, (w, -.13, top-.25), .13, seed, 5); return m


def casement(wide=.95, high=.85, foot=1.15, seed=0, lit=True):
    """A window let into a boarded or a cut wall: a frame of old timber, four small panes, a deep sill, a shutter folded back. The wall's face is y = 0, looking south; the day behind it is a light of the caller's. Not lit: nobody is at home."""
    m = Mesh(); w = wide/2; z0, z1 = foot, foot+high
    m.quad('iwglass' if lit else 'iwearth', (-w, -.02, z0), (w, -.02, z0), (w, -.02, z1), (-w, -.02, z1), [(.1, .1), (.9, .1), (.9, .9), (.1, .9)] if lit else None, 1. if lit else .10)
    if not lit: [craft.member(m, (-w, -.045, z0+high*q), (w, -.05, z0+high*(q+.08*(-1)**i)), .15, .025, W, f'board{i}', seed=seed+i, col=.7, up=(0, 1, 0)) for i, q in enumerate((.25, .62))]
    for a, b, s, r in (((-w-.05, -.04, z0-.06), (-w-.05, -.04, z1+.06), .11, 'beam0'), ((w+.05, -.04, z0-.06), (w+.05, -.04, z1+.06), .11, 'beam0'), ((-w-.14, -.05, z1+.06), (w+.14, -.05, z1+.06), .13, 'beam1'), ((0, -.03, z0), (0, -.03, z1), .045, 'beam1'), ((-w, -.03, (z0+z1)/2), (w, -.03, (z0+z1)/2), .045, 'beam1')): craft.member(m, a, b, s, s, W, r, seed=seed, col=.85)
    craft.member(m, (-w-.18, -.10, z0-.05), (w+.18, -.10, z0-.05), .24, .05, W, 'board1', seed=seed, col=.95)
    for i in range(3): x = w+.17+i*.155; craft.member(m, (x, -.05-.01*i, z0+.01), (x, -.05-.01*i, z1-.01), .15, .03, W, f'board{i}', seed=seed+i, col=.8, up=(0, 1, 0))
    [craft.member(m, (w+.10, -.085, z), (w+.56, -.105, z), .08, .025, W, 'board3', seed=3, col=.75, up=(0, 1, 0)) for z in (z0+.16, z1-.16)]; return m


def ledgegreen(points, outs, seed=0, long=(.25, .6)):
    """Fern and grass rooted along a ledge or a cornice, in clumps of unlike size that arch out and hang over it. points and outs: where, and which way the wall looks there."""
    m = Mesh(); g = rnd(seed, 84); C = leaf.cells(LEAF); K = [k for k in ('fern', 'grass', 'fern', 'bush') if k in C] or list(C)[:1]; gap = 0
    for p, o in zip(points, outs):
        gap = max(0, gap-1)
        if gap or g.random() < .16: gap = gap or int(g.integers(1, 4)); continue
        p, o = np.asarray(p, float), np.asarray(o, float); t = np.array([-o[1], o[0], 0]); big = g.uniform(.6, 1.35)
        for _ in range(int(g.integers(4, 9))):
            h = big*g.uniform(*long); w = h*g.uniform(.28, .42); u0, v0, u1, v1 = C[K[int(g.integers(len(K)))]]; vm = (v0+v1)/2; a = g.uniform(-1.1, 1.1); f = o*math.cos(a)+t*math.sin(a); d = np.array([-f[1], f[0], 0]); b = p-o*g.uniform(.02, .22)+t*g.uniform(-.35, .35)-[0, 0, .03]; e1 = f*h*g.uniform(.35, .6)+[0, 0, h*g.uniform(.15, .5)]; e2 = e1+f*h*g.uniform(.15, .4)-[0, 0, h*g.uniform(.15, .8)]; k = g.uniform(.55, 1.05)*np.array([.9, 1., .8]); n_ = unit3(f*.5+[0, 0, .85])
            m.quad('iwleaf', b-d*w, b+d*w, b+d*w+e1, b-d*w+e1, [(u0, 1-v1), (u1, 1-v1), (u1, 1-vm), (u0, 1-vm)], np.array([k*.72, k*.72, k, k]), [n_]*4); m.quad('iwleaf', b-d*w+e1, b+d*w+e1, b+d*w*.8+e2, b-d*w*.8+e2, [(u0, 1-vm), (u1, 1-vm), (u1, 1-v0), (u0, 1-v0)], np.array([k*.9, k*.9, k*1.1, k*1.1]), [n_]*4)
    return m


def messboard(long=3.6, wide=.80, high=.775, seed=0):
    """The one table a whole company eats at: thick boards on crossed trestles, a bench of split trunk down each side. Its middle is the origin; reserve its top at `high`."""
    m = Mesh(); g = rnd(seed, 85); n = 4
    for i in range(n): y = -wide/2+(i+.5)*wide/n; craft.member(m, (-long/2+g.uniform(-.03, .05), y, high-.03), (long/2+g.uniform(-.05, .03), y, high-.03+g.uniform(-.004, .004)), wide/n-.008, .055, W, f'board{i}', seed=seed+i, col=g.uniform(.74, .95))
    for x in np.linspace(-long/2+.45, long/2-.45, max(2, round(long/1.6))):
        for s in (-1, 1): craft.member(m, (x+s*.035, -s*wide*.46, 0), (x+s*.035, s*wide*.34, high-.06), .09, .07, W, 'beam1', seed=int(x*7)+s+30, col=.7)
        craft.member(m, (x, -wide*.42, high-.10), (x, wide*.42, high-.10), .10, .08, W, 'beam0', seed=int(x*5)+40, col=.7)
    craft.member(m, (-long/2+.35, 0, .34), (long/2-.35, 0, .34), .07, .10, W, 'beam1', seed=7, col=.7)
    for s in (-1, 1):
        y = s*(wide/2+.36); craft.member(m, (-long/2+.12, y, .43), (long/2-.12, y+.02*s, .43), .27, .07, W, f'board{1+(s > 0)}', seed=s+9, col=.82)
        for x in (-long/2+.5, 0, long/2-.5): [craft.member(m, (x+q*.05, y+q*.13, 0), (x, y+q*.05, .40), .06, .06, W, 'beam1', seed=int(x*3)+q+20, col=.7) for q in (-1, 1)]
        m.solid((0, y, .23), (long-.2, .28, .46))
    m.solid((0, 0, high/2), (long, wide, high)); return m
