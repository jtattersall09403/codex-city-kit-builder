"""The green that has the walls: creepers in depth, from the shared climber, with shoots that let go and hang."""
import math
import numpy as np
from looks import LEAF
from lite import climber
from lite.mesh import Mesh
from sheets import leaf
CELLS = leaf.cells(LEAF); LOOK = climber.Look(cells=CELLS, leaf='iwleaf', stem='iwwood', flower=0., shade=.62, full=1.25, deep=1.15)


def creeper(T, foot, out, wide=3., high=4., seed=0, loose=1.):
    """Green on a wall as it was built. T: the wall's triangles; foot: where it roots; out: the way the wall looks. Over the climber's own mats stand small sprays: shoots with their tips free, and leafy twigs, never the
    square head of a hanging curtain. loose: how many."""
    m = Mesh(); near = np.abs(T.mean(1)[:, :2]-np.asarray(foot)[:2]).max(1) < wide+3; face, holes, over = climber.wall(T[near], foot, out, wide, high); climber.climb(m, face, wide/2, LOOK, high=high, wide=wide*.9, holes=holes, seed=seed)
    rows = m.parts.get('iwleaf', [])
    if not rows: return m
    g = np.random.default_rng([abs(int(seed)), 607]); Q = np.concatenate([np.asarray(q[0]).reshape(-1, 3) for q in rows]); o = np.asarray(out, float); o = o/np.linalg.norm(o); t = np.array([-o[1], o[0], 0]); up = np.array([0, 0, 1.])
    def leafed(P, uv, c, n):                                                # a leaf's face looks the way its light comes from: wound the other way it is drawn black
        i = [0, 1, 2, 3] if np.cross(P[1]-P[0], P[2]-P[0]) @ n > 0 else [3, 2, 1, 0]; m.quad('iwleaf', *[P[j] for j in i], [uv[j] for j in i], c[i], [n]*4)
    def card(p, along, across, cell, v0, v1, k, n):
        a, b, c, d = CELLS[cell]; lo, hi = b+(d-b)*v0, b+(d-b)*v1; mid = p+along*.55+o*.02; q = [p-across, p+across, mid+across*1.05, mid-across*1.05]; e = p+along-up*abs(np.linalg.norm(along))*.16; r = [q[3], q[2], e+across*.9, e-across*.9]; vm = lo+(hi-lo)*.55
        for P, w0, w1, s in ((q, lo, vm, .86), (r, vm, hi, 1.06)): leafed(P, [(a, 1-w0), (c, 1-w0), (c, 1-w1), (a, 1-w1)], np.array([k*s*.92]*2+[k*s]*2), n)
    for i in range(int(min(len(Q)//3, loose*13*wide*high))):
        p = Q[int(g.integers(len(Q)))]; k = g.uniform(.50, .84)*np.array([.94, 1., .74]); n = (o*.6+up*.8)
        if g.random() < .55:                                                # a shoot that hangs free, tip down
            h = g.uniform(.28, .62); half = g.integers(2); a, b, c, d = CELLS['trails']; w = h*.13; x0, x1 = (a, (a+c)/2) if half else ((a+c)/2, c); q = p+o*g.uniform(.03, .10); e = q-up*h+o*g.uniform(.02, .10)+t*g.normal(0, .05); f = t*math.cos(g.uniform(-.7, .7))+o*g.uniform(-.5, .5)
            leafed([e-f*w, e+f*w, q+f*w, q-f*w], [(x0, 1-d), (x1, 1-d), (x1, 1-b), (x0, 1-b)], np.array([k, k, k*.75, k*.75]), n)
        else: h = g.uniform(.22, .44); a = g.uniform(-1.2, 1.2); d = t*math.sin(a)+up*math.cos(a)*.7+o*g.uniform(.45, .9); d /= np.linalg.norm(d); s = np.cross(d, o); s /= np.linalg.norm(s); card(p, d*h, s*h*.34, 'bush', 1., .0, k, n)
    m.parts['iwleaf'] = [(P, U, np.clip(C*np.array([.80, .86, .70]), 0, 1), N) for P, U, C, N in m.parts['iwleaf']]          # Skyrim's ivy is dark: a bright even green reads as plastic
    return m


def tide(path, z=0., seed=0, every=.24, out=.05, long=(.10, .34), wide=(.22, .42)):
    """Weed along a wall's foot where the water comes: short tufts hanging from the joints to the surface. path: points (x, y) along the wall's face, each with the way the wall looks (x, y, nx, ny)."""
    from lite.mesh import Mesh; from lite import cover; import numpy as np
    m = Mesh(); g = np.random.default_rng([seed, 88]); P = []
    for a, b in zip(path, path[1:]):
        a, b = np.array(a, float), np.array(b, float); L = float(np.hypot(*(b-a)[:2])); n = max(1, round(L/every))
        for i in range(n):
            if g.random() < .22: continue
            q = a+(b-a)*((i+g.uniform(0, 1))/n); P.append((q[0]+q[2]*out, q[1]+q[3]*out, z+g.uniform(.05, .30)))
    cover.moss(m, P, 'iwmoss', seed=seed, long=long, wide=wide, col=np.array([.50, .66, .34])); return m


def roots(wide=2.2, high=3.4, seed=0, r=.085, every=.55, round_=None, low=.05):
    """Living roots that have come through at the wall's head and grip it down to the floor: thick ones few, fine ones many, moss on their backs. On a wall at y = 0 that looks to -y; round_: the radius of a round room, whose wall bends toward the eye at both sides."""
    from lite import grown; from lite.mesh import Mesh; from looks import R; import math, numpy as np
    m = Mesh(); R_ = round_
    def F(s, h):
        if not R_: return np.array([s, -.01, h]), np.array([0., -1., 0.])
        a = s/R_; return np.array([R_*math.sin(a), -R_*(1-math.cos(a))-.01, h]), np.array([-math.sin(a), -math.cos(a), 0.])
    grown.overgrow(m, F, (-wide/2, wide/2), (low, high), R, seed=seed, r=r, every=every, moss=.45); return m
