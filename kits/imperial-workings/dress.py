"""What the marsh put in and what the army left: roots, pipes and pumps, irons on a wall; the bunk, the racks and the boards of a guardroom. Each stands with its back at y = 0 and looks south, or
hangs from z = 0. The racks are cut to the held arms and tools: a sword is 1.0 m, a bow 1.4, a war hammer 1.5, a pickaxe 0.85, a shield 0.75 (kits/core/furnish/measures.jsonl)."""
import math
import numpy as np
from looks import BAY, B, F, I, LEAF, W                                                  # noqa: F401
from lite import climber, craft, ironwork
from sheets import leaf
from lite.mesh import Mesh
from drift import pole, TONE
from vault import block, rnd


def limb(m, path, radii, sides=6, col=1., flat=1.):
    """A root: a tube along a path that thins, its bark running with it."""
    P = np.asarray(path, float); R = np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(radii)), radii); d = np.gradient(P, axis=0); d /= np.maximum(np.linalg.norm(d, axis=1), 1e-9)[:, None]; x = np.cross(d[0], (.3, .9, .2)); x /= np.linalg.norm(x); A = np.linspace(0, math.tau, sides+1); G = []; run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    for p, t, r in zip(P, d, R): x = x-t*(x @ t); x /= np.linalg.norm(x); y = np.cross(t, x); G.append([p+(x*math.cos(a)+y*math.sin(a)*flat)*r*(1+.12*math.sin(3*a+7*p[2])) for a in A])
    U = np.stack(np.broadcast_arrays(run[:, None]/F.metres, F.v('bark', .06+.88*np.abs(np.linspace(-1, 1, sides+1))[None])), -1); m.grid('iwfibre', np.array(G)[:, ::-1], U[:, ::-1], np.broadcast_to(np.asarray(col, float), 3)*np.ones((len(P), sides+1, 3)), True)


def roots(seed=0, n=7, drop=2.2, spread=1.1, thick=.10):
    """A knot of roots that has come through a vault: from a crown at z = 0 they hang, fork and feel for the floor."""
    m = Mesh(); g = rnd(seed, 41)
    def grow(p, v, r, L, depth):
        k = max(4, int(L/.16)); P = [np.array(p, float)]; v = np.array(v, float)
        for i in range(k): v = v+g.normal(0, .20, 3)+[0, 0, -.16]; v /= np.linalg.norm(v); P.append(P[-1]+v*L/k)
        limb(m, P, [r, r*.72, r*.40, r*.10], 6 if r > .035 else 4 if r > .014 else 3, g.uniform(.62, .95)*np.array([1., .96, .88]))
        if depth:
            for j in range(int(g.integers(1, 4))): i = int(g.integers(k//4, k)); a = g.uniform(0, 6.3); grow(P[i], v*.4+[.8*math.cos(a), .8*math.sin(a), -.2], r*.45*(1-.4*i/k), L*g.uniform(.35, .7), depth-1)
    for i in range(n): a = math.tau*i/n+g.uniform(-.3, .3); q = g.uniform(.2, 1.)*spread; grow((.22*math.cos(a), .22*math.sin(a), .25), (q*math.cos(a), q*math.sin(a), -.35), thick*g.uniform(.45, 1.1), drop*g.uniform(.45, 1.05), 2)
    return m


def wallroots(seed=0, wide=2.6, high=3.2, n=9, thick=.09):
    """Roots over a wall's face from its head down, flat to it at y = 0 and out into the room at the foot."""
    m = Mesh(); g = rnd(seed, 42)
    def run(x, z, r, L, side, depth):
        P = []; k = max(5, int(L/.2))
        for i in range(k+1): t = i/k; P.append((x, -r*.45-.02-.10*max(0, .25-z)*(z < .25), max(z, .03))); x += side*.10*g.uniform(.0, 1.1)+g.normal(0, .045); z -= L/k*g.uniform(.65, 1.05); side = side*.93+g.normal(0, .35)
        limb(m, P, [r, r*.8, r*.45, r*.12], 6 if r > .03 else 4, g.uniform(.6, .95)*np.array([1., .96, .88]), .7)
        if depth:
            for j in range(int(g.integers(1, 4))): q = P[int(g.integers(k//4, k))]; run(q[0], q[2], r*.5, L*.5, g.choice([-1.6, 1.6]), depth-1)
    for i in range(n): run((i+.5)/n*wide-wide/2+g.uniform(-.15, .15), high-g.uniform(0, .3), thick*g.uniform(.35, 1.1), high*g.uniform(.5, 1.12), g.uniform(-1, 1), 2)
    return m


def pipe(kind='outfall', seed=0, long=1.6, r=.13):
    """Cast pipe, green with age. outfall: from a wall down to a drain; run: along a wall at the height of a hand; riser: floor to vault."""
    m = Mesh(); g = rnd(seed, 43)
    def tube(P, r): A = np.linspace(0, math.tau, 11); P = np.asarray(P, float); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; x = np.array([1., 0, 0]) if abs(d[0][0]) < .9 else np.array([0, 0, 1.]); G = []; run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; [G.append([p+(np.cross(t, x)*math.cos(a)+x*math.sin(a))*r for a in A]) for p, t in zip(P, d)]; m.grid('iwmetal', np.array(G), np.stack(np.broadcast_arrays(run[:, None]/B.metres, B.v('plate', np.linspace(0, 1, 11))[None]), -1), (.62, .92, .78), True)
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
        block(m, (x, -.01, 1.52), (.20, .10, .20), 'iwstone', .02, 0, .9, ''); ironwork.ring(m, (x, -.07, 1.60), (0, -1, 0), .055, .014, I); craft.chain(m, craft.sag((x, -.09, 1.55), (x+g.uniform(-.10, .10), -.10, 1.55-L), .0, 4), I, 'bar', .065, .009)
        if L > .5: ironwork.ring(m, (x, -.10, 1.55-L-.06), (.3, -1, 0), .06, .016, I)
    return m


def bunk(seed=0, state='whole', levels=2):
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
    if levels == 2: [craft.member(m, (.62+q*.17, y-D/2-.02, .0), (.62+q*.17, y-D/2+.0, 1.42), .05, .05, W, 'beam1', col=c) for q in (-1, 1)]; [craft.member(m, (.45, y-D/2-.02, z), (.79, y-D/2-.02, z), .04, .05, W, 'beam1', col=c) for z in (.36, .70, 1.04)]
    [m.solid((x, y, hz/2), (.1, D, hz)) for x in (-L/2+.05, L/2-.05)]; return m


def armsrack(seed=0, wide=1.8, state='whole'):
    """A rack for long arms: a foot with a trough for the butts, two rails with a notch for each. The arms are held pieces and stand in it."""
    m = Mesh(); c = np.array((1.0, .92, .84)); h = 1.45
    for s in (-1, 1): craft.member(m, (s*wide/2, -.42, .05), (s*wide/2, -.02, .05), .10, .10, W, 'beam0', col=c); craft.member(m, (s*wide/2, -.10, .08), (s*wide/2, -.06, h), .09, .11, W, 'beam1', seed=s+2, col=c); craft.member(m, (s*wide/2, -.38, .10), (s*wide/2, -.12, .62), .06, .07, W, 'beam1', col=c)
    craft.member(m, (-wide/2-.04, -.32, .13), (wide/2+.04, -.32, .13), .20, .05, W, 'board0', col=c); craft.member(m, (-wide/2-.04, -.42, .18), (wide/2+.04, -.42, .18), .035, .14, W, 'board1', col=c); n = round(wide/.24)
    for z, y in ((.78, -.16), (1.28, -.12)):
        craft.member(m, (-wide/2-.05, y, z), (wide/2+.05, y, z), .07, .10, W, 'beam0', seed=int(z*9), col=c)
        for i in range(n): x = -wide/2+(i+.5)*wide/n; [craft.pin(m, (x+q*.055, y-.02, z), (x+q*.055, y-.16, z+.02), .013, W, 'edge', sides=5) for q in (-1, 1)]
    m.solid((0, -.24, .1), (wide, .42, .2)); m.solid((0, -.1, .75), (wide, .16, 1.4)); return m


def toolrack(seed=0, wide=1.7, state='whole'):
    """Pegs in a board for picks and spades, a shelf over it for lamps, and the shift's tally marks burnt in."""
    m = Mesh(); c = np.array(TONE[state])*.95; g = rnd(seed, 46)
    for z in (1.05, 1.52): craft.member(m, (-wide/2, -.03, z), (wide/2, -.03, z+g.uniform(-.015, .015)), .045, .17, W, 'board0', seed=int(z*7), col=c); [craft.pin(m, (x, -.02, z), (x, -.20, z+.045), .016, W, 'edge', sides=6) for x in np.linspace(-wide/2+.12, wide/2-.12, 7)]
    craft.member(m, (-wide/2-.05, -.16, 1.84), (wide/2+.05, -.16, 1.84), .30, .035, W, 'board1', seed=3, col=c)
    for x in (-wide/2+.1, wide/2-.1): craft.member(m, (x, -.02, .0), (x, -.02, 2.0), .09, .06, W, 'beam0', seed=4, col=c); craft.member(m, (x, -.28, 1.81), (x, -.03, 1.58), .05, .05, W, 'beam1', col=c)
    for i in range(9): x = -.35+i*.07; m.beam('iwwood', (x, -.056, 1.49), (x+.012*(i % 3), -.056, 1.56), .012, .004, .12)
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


def ledge(wide=1.6, deep=.46, high=.92, seed=0, mat='iwstone'):
    """A stone counter on two blocks, for a gaoler's desk, a pay table or an altar."""
    m = Mesh(); [block(m, (s*(wide/2-.22), -deep/2, 0), (.30, deep-.06, high-.12), mat, .03, seed=s+3, col=.9) for s in (-1, 1)]; block(m, (0, -deep/2, high-.12), (wide, deep, .12), mat, .03, seed=seed, skip=''); [m.solid((s*(wide/2-.22), -deep/2, high/2-.06), (.3, deep-.06, high-.12)) for s in (-1, 1)]; m.solid((0, -deep/2, high-.06), (wide, deep, .12)); return m


def powder(seed=0, wide=2.6):
    """A low stillage of oak for powder casks, chocked, with copper sheet under it so that no nail strikes a spark."""
    m = Mesh(); c = .85
    for y in (-.62, -.16): craft.member(m, (-wide/2, y, .16), (wide/2, y, .16), .14, .14, W, 'beam0', seed=int(y*9)+9, col=c)
    for i in range(5): x = -wide/2+.1+i*(wide-.2)/4; craft.member(m, (x, -.75, .05), (x, -.04, .05), .14, .10, W, 'beam1', seed=i, col=c*.9); craft.member(m, (x, -.70, .27), (x, -.52, .27), .10, .08, W, 'edge' if 0 else 'beam1', seed=i+3, col=c)
    m.solid((0, -.4, .12), (wide, .75, .24)); return m


CREEP = climber.Look(cells=leaf.cells(LEAF), leaf='iwleaf', stem='iwwood', flower=0.)


def creeper(T, foot, out, wide=3., high=4., seed=0):
    """Green on a wall as it was built. T: the wall's triangles where it stands; foot: where it roots, or the top it spills from where `high` is below 0; out: the way the wall looks. The mesh is in the wall's own place."""
    m = Mesh(); near = np.abs(T.mean(1)[:, :2]-np.asarray(foot)[:2]).max(1) < wide+3; face, holes, over = climber.wall(T[near], foot, out, wide, high)
    if high > 0: climber.climb(m, face, wide/2, CREEP, high=high, wide=wide*.9, holes=holes, seed=seed)
    else: climber.spill(m, face, .1, wide-.1, CREEP, drop=-high*.8, holes=holes, over=over, seed=seed)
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
    k = max(2, round(w/.27))
    for i in range(k): q = v*(-w/2+(i+.5)*w/k); craft.member(m, a+q-u*g.uniform(0, .15), b+q+u*g.uniform(0, .15), w/k-.012, .05, W, f'board{i % 4}', seed=i+seed, col=g.uniform(.75, 1.08), up=n)
    steep = abs(u[2]) > .12
    if steep: [craft.member(m, a+u*t-v*(w/2-.08)+n*.04, a+u*t+v*(w/2-.08)+n*.04, .07, .035, W, 'beam1', seed=int(t*9), col=.8, up=n) for t in np.arange(.3, L-.1, .42)]
    P = [a+u*t for t in np.linspace(.15, L-.15, max(2, round(L/2.6)+1))]
    for i, p in enumerate(P):
        for s in (-1, 1): top = p+v*s*(w/2+.05); pole(m, (top[0], top[1], foot), (top[0], top[1], top[2]+(.98 if rail and s > 0 else .02)), .075, W, col=.7, seed=i+s)
        craft.member(m, p-v*(w/2+.16)-n*.28, p+v*(w/2+.16)-n*.28, .12, .13, W, 'beam1', seed=i, col=.7)
    if rail: [craft.rope(m, craft.sag(p+v*(w/2+.05)+[0, 0, .88], q+v*(w/2+.05)+[0, 0, .88], .12, 5), .013, F) for p, q in zip(P, P[1:])]
    m.hull([p+v*s*w/2+n*h for p in (a, b) for s in (-1, 1) for h in (-.2, .03)]); return m
