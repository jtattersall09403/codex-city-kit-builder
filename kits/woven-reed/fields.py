"""What grows and stands round a woven house: walls of uncut sedge, turf over wattle, weirs of stake and withy, stooks of cut reed."""
import math

import numpy as np

from lite import cover, craft, works
from lite.mesh import Mesh

from things import WEED, lock  # noqa: E402

unit, TAU = craft.unit, math.tau
Z = np.array([0, 0, 1.])


def V(*q): return np.array(q, float)


def spin(a): return V(math.cos(a), math.sin(a), 0)


def turf(m, S, out, P, seed=0, metres=4.):
    """Living turf over a bent surface, its lower edge hanging ragged, roots in it. The sheet is sheets/cliff.py cover."""
    from sheets.cliff import ROWS
    st = craft.Stock(P.turf, {k: v for k, v in ROWS.items()}, 4., "fibre")
    way = out if callable(out) else (lambda u, t: V(*out))

    def lump(u, t):
        return np.asarray(S(u, t), float)+np.asarray(way(u, t))*(.10+.09*math.sin(u*31+seed)*math.sin(t*11+u*17)+.05*math.sin(u*67))
    cover.skin(m, lump, st, "turf", out, wide=.8, high=.5, col=lambda u, t: V(.86, .80, .62)*(.62+.30*t+.12*math.sin(u*23+seed)), seed=seed)
    U = np.linspace(0, 1, 60)
    g = np.random.default_rng(seed)
    va, vb = st.v("fringe", .02), st.v("fringe", .98)
    for t, k in ((.0, .85), (.30, .8), (.62, .85)):
        L = np.r_[0, np.cumsum([np.linalg.norm(lump(b, t)-lump(a, t)) for a, b in zip(U, U[1:])])]
        n = max(1, round(L[-1]/.8))
        for i in range(n):
            u0, u1 = np.interp([L[-1]*i/n, L[-1]*(i+1)/n], L, U)
            a, b = lump(u0, t+.02)+way(u0, t)*.03, lump(u1, t+.02)+way(u1, t)*.03
            d = unit(S((u0+u1)/2, t)-S((u0+u1)/2, min(1, t+.08)))+way((u0+u1)/2, t)*.28
            h, f = g.uniform(.30, .46), g.random()
            craft._quad(m, P.turf, [a, b, b+d*h, a+d*h], [(f, va), (f+.2, va), (f+.2, vb), (f, vb)], V(.80, .76, .58)*k*g.uniform(.8, 1.1), [way((u0+u1)/2, t)]*4)


def blades(m, P, a, b, up, length, face, col, g, count=5):
    """Splayed, tapered leaves, their roots buried in a bundle or the lake bed."""
    across = unit(b-a)
    for i in range(count):
        root = a+(b-a)*(i+g.random())/count
        height = length*g.uniform(.52,1.12)
        spread = face*g.uniform(.06,.32)+across*g.uniform(-.22,.22)
        width = across*g.uniform(.009,.026)
        knee = root+height*(up*g.uniform(.42,.72)+spread*.18)
        tip = root+height*(up+spread)
        colour = col*g.uniform(.62,1.24)
        t = g.uniform(.10,.85)
        v = P.fibre.v("reed",t)
        uv = [(0,v), (0,P.fibre.v("reed",t+.04)), (.26,v),
              (.26,P.fibre.v("reed",t+.04)), (.5,v)]
        verts = np.array([root-width, root+width, knee-width*.7, knee+width*.7,tip])
        ix = np.array([0,1,3,0,3,2,2,3,4])
        if np.dot(np.cross(across,up),face)<0:
            ix = ix[::-1]
        m.tris(P.fibre.mat,verts[ix],np.asarray(uv)[ix],colour,[face]*9)


def sedge(P, line, high=3.4, thick=1.1, age=.35, seed=0, green=.55, ends=(True, True)):
    """A wall of standing sedge, left uncut, along a line on the ground: stems by the armful, dark in the heart, feathered over. `ends`: cut square, so its straw shows."""
    m, g = Mesh(), np.random.default_rng(seed)
    L = np.array([[*q, 0.][:3] for q in line], float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]
    at = lambda t: V(*[np.interp(t, s, L[:, k]) for k in range(3)])
    way = lambda t: unit(at(min(s[-1], t+.3))-at(max(0, t-.3)))
    leaf = np.array(P.age(age))*(1-green)+V(.52, .74, .34)*green
    F = P.fibre
    va, vb = F.v("thatch", .03), F.v("thatch", .97)
    n = max(3, round(s[-1]/.34))
    top = lambda t, d: high*(1+.05*math.sin(t*1.7+seed)+.03*math.sin(t*4.1+d*3))
    for side in (-1, 1):
        cover.skin(m, lambda u, t: at(u*s[-1])+np.cross(way(u*s[-1]), Z)*side*thick*(.36-.05*t)+Z*high*(.73+.06*math.sin(u*41))*t, F, "thatch", lambda u, t: np.cross(way(u*s[-1]), Z)*side, wide=.6, high=1.2, along="t", col=lambda u, t: leaf*(.34+.34*t), seed=seed+side)          # its heart, whole from end to end
        for i in range(round(s[-1]/.52)):                   # then sheaves stood against it, each tied twice, none as high as the next
            t = float(np.clip((i+.5+g.uniform(-.25, .25))*s[-1]/round(s[-1]/.52), .05, s[-1]-.05))
            o, p = np.cross(way(t), Z)*side, at(t)
            H, w, q_ = top(t, side)*g.uniform(.77, 1.04), g.uniform(.25, .35), way(t)*g.uniform(-.16, .16)
            c = leaf*g.uniform(.62, 1.10)
            cover.bundle(m, [p+o*thick*.46-Z*.05, p+o*thick*.45+Z*H*.30+q_*.3, p+o*thick*.40+Z*H*.68+q_*.7, p+o*thick*.36+Z*H*.94+q_, p+o*thick*.33+Z*(H+.16)+q_*1.2, p+o*thick*.30+Z*(H+.52)+q_*1.5], [w*1.15, w*.82, w*.92, w*.98, w*.62, w*.10], F, tie=H*.42, sides=8, col=c, rope=0, pinch=.80, seed=seed*31+i)          # tied hard, by its own cord
            tip = p+o*thick*.36+Z*(H-.12)+q_
            for z_ in (.12, .52):
                root = p+o*(thick*.42+w*.45)+Z*H*z_+q_*z_
                blades(m,P,root-way(t)*w*.7,root+way(t)*w*.7,-Z,.74,o,c,g,4)
            for d_ in (.12,-.10):
                root = tip+o*d_-Z*.15
                blades(m,P,root-way(t)*w*.81,root+way(t)*w*.81,Z,1.06,o,c,g,8)
        # The retaining bars carry the bindings at each pole.
        for z in (.30, .66):                                # two rails a side hold it up, lashed to a post at every length
            Q = [at(t)+np.cross(way(t), Z)*side*(thick*.46+.24)+Z*high*z*(1+.03*math.sin(t*2+seed)) for t in np.linspace(.0, s[-1], max(3, round(s[-1]/1.6)+1))]
            for a, b in zip(Q, Q[1:]):
                works.pole(m, a-(b-a)*.05, b+(b-a)*.05, .040, P.wood, sides=5, seed=seed+int(z*9))
            for i, a in enumerate(Q):
                if z < .5: works.pole(m, a*[1, 1, 0]+Z*(L[0][2]-.3), a*[1, 1, 0]+Z*(a[2]+high*(.46+.05*math.sin(i*2+seed))), .052, P.wood, sides=6, seed=seed+i)
                craft.bind(m, a, Z, .075, 3, P.fibre, .017, sides=4)
    q = [at(t) for t in np.linspace(0, s[-1], n+1)]         # what is seen from over it: the feathered top, dark between
    G = np.array([[p+np.cross(way(t), Z)*thick*.40*j+Z*high*.86 for p, t in zip(q, np.linspace(0, s[-1], n+1))] for j in (-1, 1)])
    m.grid(F.mat, G, np.array([[(i*.31, v) for i in range(n+1)] for v in (va, vb)]), leaf*.42, True, flip=False)
    for e, on in enumerate(ends):
        if on:
            p, o = at(0 if e == 0 else s[-1]), np.cross(way(0 if e == 0 else s[-1]), Z)
            f = way(0 if e == 0 else s[-1])*(-1 if e == 0 else 1)
            for j in range(3):
                a, b = p+o*thick*.42*(-1+2*j/3), p+o*thick*.42*(-1+2*(j+1)/3)
                h = high*g.uniform(.84, .95)
                craft._quad(m, F.mat, [a+f*.03*j, b+f*.03*j, b+Z*h, a+Z*h], [(j*.3, va), (j*.3, vb), (j*.3+h/2, vb), (j*.3+h/2, va)], np.array(P.age(.1))*g.uniform(.5, .8), [f]*4)
                blades(m,P,a+Z*h,b+Z*h,Z,.7,f,leaf,g)
    for a, b in zip(q, q[1:]):
        d = b-a
        m.solid((a+b)/2+Z*high*.42, (np.linalg.norm(d)+.1, thick*.86, high*.84), math.atan2(d[1], d[0]))
    return m


def weir(P, line, z0=-1.4, z1=.8, seed=0, walk=False, broken=.0, gap=.5):
    """Stakes and withies in the water along a curve: a fence, one arm of a trap. walk: a plank along its top."""
    m = Mesh()
    L = np.array(line, float)
    for i, (a, b) in enumerate(zip(L, L[1:])):
        t0, t1 = np.interp([i, i+1], [0, len(L)-1], np.broadcast_to(np.asarray(z1, float), 2) if np.ndim(z1) else [z1, z1])
        _woven(m, P, a, b, max(z0, -1.1), t0, t1, gap, seed+i, broken)
        works.pole(m, V(*a, z0), V(*a, t0+.34), .06, P.wood, seed=seed+i, sides=6, tide=.12)
        d = b-a
        m.solid(V(*(a+b)/2, (z0+(t0+t1)/2)/2), (np.hypot(*d), .16, (t0+t1)/2-z0), math.atan2(d[1], d[0]))
        if walk:
            craft.member(m, V(*a, t0+.10), V(*b, t1+.10), .34, .05, P.wood, f"board{i % 4}", seed=seed+i, col=.86)
    works.pole(m, V(*L[-1], z0), V(*L[-1], (z1 if np.ndim(z1) == 0 else z1[-1])+.34), .06, P.wood, seed=seed, sides=6, tide=.12)
    return m


def _woven(m, P, a, b, z0, z1, z2, gap, seed, broken, size=1.35):
    """One length of a fence of withies: the weave from the sheet on both its sides, its top let go in single withies, a stake at every gap, weed where the water stands."""
    g = np.random.default_rng(seed+77)
    L = float(np.hypot(*(b-a)))
    u, o = V(*(b-a)/L, 0), V((b-a)[1]/L, -(b-a)[0]/L, 0)
    n = max(2, round(L/gap))
    S = np.linspace(0, L, 2*n+1)
    dip = [.10*broken/.15*max(0, math.sin(s*2.3+seed*1.7))**2 if broken else 0 for s in S]
    top = [z1+(z2-z1)*s/L-.10-d+.02*math.sin(s*7+seed) for s, d in zip(S, dip)]
    bow = [.028*(-1)**(i//2)*(i % 2) for i in range(len(S))]
    T = np.linspace(0, 1, 5)
    col = lambda z: V(1.25, 1.18, 1.08)*.42*(.42 if z < .0 else .55+.45*min(1, z/.35))*(V(.62, .84, .52) if z < .16 else V(1, 1, 1))
    for sd in (1, -1):
        G = np.array([[V(*a, 0)+u*s+o*(e+sd*.006)+Z*(z0+(h-z0)*t) for s, h, e in zip(S, top, bow)] for t in T])
        m.grid(P.wicker, G, np.array([[(s/size, -q[2]/size) for s, q in zip(S, r)] for r in G]), np.array([[col(q[2])*g.uniform(.86, 1.08) for q in r] for r in G]), True, flip=bool(np.cross(G[0, 1]-G[0, 0], G[1, 0]-G[0, 0]) @ o*sd < 0))
    X_ = np.linspace(0, L, n+1)                               # withy over withy, each passed before one stake and behind the next: rods as thick as a finger, no two alike
    z = .01
    while z < min(top)+.06:
        r_ = g.uniform(.013, .020)
        odd, t_ = int(g.integers(2)) if g.random() < .15 else int(z*997) % 2, P.age(g.uniform(.1, .8))*g.uniform(.5, 1.05)*(V(.62, .78, .50) if z < .16 else 1.)
        i0, i1 = (0, n) if g.random() < .72 else sorted(g.choice(n+1, 2, replace=False))
        q = [V(*a, 0)+u*s+o*(.036*(-1)**(i+odd))+Z*(z+g.normal(0, .006)+(np.interp(s, S, top)-min(top))*max(0, z/max(min(top), .2))) for i, s in enumerate(X_) if i0 <= i <= i1]
        q = [q[0]-u*g.uniform(.02, .10), *q, q[-1]+u*g.uniform(.02, .10)]
        fine = q
        A_ = np.linspace(0, TAU, 5)+TAU/8
        G = np.array([[p_+(o*math.cos(t)+Z*math.sin(t))*r_*(1-.35*k_/max(1, len(fine)-1)) for t in A_] for k_, p_ in enumerate(fine)])
        s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.array(fine), axis=0), axis=1))]
        v_ = float(P.fibre.v("bark", g.uniform(.2, .7)))
        m.grid(P.fibre.mat, G, np.array([[(e/2, v_+.004*j_) for j_ in range(5)] for e in s_]), np.array([[t_*(.62 if math.sin(t) < 0 else 1.) for t in A_] for _ in fine]), True, flip=bool(np.cross(G[0, 1]-G[0, 0], G[1, 0]-G[0, 0]) @ (G[0, 0]-fine[0]) < 0))
        z += r_*1.9
    for i in range(3):                                        # the last withies, each on its own
        for sd in (-1, 1):
            j0, j1 = (0, len(S)-1) if g.random() < .6 else sorted(g.choice(len(S), 2, replace=False))
            if j1-j0 < 2:
                continue
            q = [V(*a, 0)+u*S[j]+o*(.034*(-1)**(j//2+i+(sd > 0))*(1 if j % 2 == 0 else .2))+Z*(top[j]+.030+.036*i+.012*sd) for j in range(j0, j1+1)]
            q = [q[0]-u*g.uniform(.05, .22)+Z*g.uniform(-.03, .06), *q, q[-1]+u*g.uniform(.05, .25)+Z*g.uniform(-.03, .08)]
            cover.bundle(m, q, .017, P.fibre, tie=9 if len(q) < 4 else .5, sides=4, row="bark", col=P.age(.45)*g.uniform(.7, 1.1), rope=0, pinch=1., seed=seed+i)
    for i in range(1, n):
        s = L*i/n
        p = V(*a, 0)+u*s
        works.pole(m, p+Z*z0, p+u*g.uniform(-.04, .04)+Z*(z1+(z2-z1)*s/L+g.uniform(.06, .24)), g.uniform(.028, .036), P.wood, seed=seed+i, sides=6, tide=.12)
    for _ in range(round(L*11)):                               # weed left on it by high water: a few wet strands in a lock
        s, sd = g.uniform(0, L), g.choice((-1, 1))
        p, w = V(*a, 0)+u*s+o*sd*.048+Z*g.uniform(.06, .42), g.uniform(.05, .11)
        lock(m, P, p, u, o*sd, w*2.6, min(g.uniform(.16, .55), p[2]+.12), WEED*g.uniform(.5, 1.25), g)


def stook(P, h=1.9, seed=0, age=.1):
    """Cut reed stood up to dry: five sheaves that lean together, bound once."""
    m, g = Mesh(), np.random.default_rng(seed)
    for i in range(5):
        a = i*TAU/5+g.uniform(-.2, .2)
        f, k = spin(a)*.42, spin(a)*.05
        cover.bundle(m, [f, (f+k)/2*1.15+Z*h*.5, k+Z*h*.80], [.17, .15, .11], P.fibre, tie=h*.5, sides=6, seed=seed+i, col=P.age(age+.1*(i % 2)), rope=0, brush=(True, True), pinch=.9)
    craft.bind(m, Z*h*.72, Z, .20, 3, P.fibre, .018)
    m.solid((0, 0, h*.4), (.8, .8, h*.8))
    return m


def sheaves(P, n=6, l=2.2, seed=0, age=.1):
    """Bundles of cut reed stacked on the ground, along x: three, two, one."""
    m, rows, r, i = Mesh(), [], .19, 0
    k = 3
    while n > 0 and k > 0:
        rows.append(min(k, n))
        n -= k
        k -= 1
    g = np.random.default_rng(seed)
    for j, c in enumerate(rows):
        for q in range(c):
            y, z, d = (q-(c-1)/2)*r*2.05, r*.92+j*r*1.72, g.uniform(-.14, .14)
            cover.bundle(m, [V(-l/2+d, y, z), V(l/2+d, y+g.uniform(-.03, .03), z)], r, P.fibre, tie=.7, sides=7, seed=seed+i, col=P.age(age+g.uniform(0, .3)), rope=.013, brush=(True, True))
            i += 1
    m.solid((0, 0, r*len(rows)), (l, r*2*rows[0], r*2*len(rows)))
    return m
