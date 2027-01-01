"""What the Topal coast lives in: ships taken apart. An upturned hull on posts, a hull's side stood up for a wall, masts, a slip of logs and the wheel that hauled over it.
Whole ships are the wreck-timber kit's; this makes half of one into a house. The tar and the ribs are on the outside of nothing: a hull upside down shows its planks out and its ribs in."""
from stock import *  # noqa: F403
from stock import DARK, IRON, REED, SOUL, WOOD, Mesh, V, Z, chance, cover, craft, math, np, unit, works


def lines(l, b, d):
    """A hull's skin: at(s, t) with s from stern 0 to stem 1 and t from the keel 0 to the rail 1, as (x, half breadth, height over the keel)."""
    def at(s, t):
        full = np.interp(s, [0, .08, .30, .62, .85, 1.], [.62, .80, 1., .97, .58, .02])
        rise = np.interp(s, [0, .10, .30, .70, .92, 1.], [.22, .08, 0, 0, .10, .34])*d
        sheer = np.interp(s, [0, .5, 1.], [.16, 0, .26])*d
        y = b/2*full*math.sin(min(1., t*1.12)*math.pi/2)**.72
        z = rise+(d+sheer-rise)*t**1.35
        return V(l*(s-.5)+.10*l*t*max(0, s-.8), y, z)
    return at


def rib(m, path, w=.15, h=.16, wood=DARK, col=1., seed=0):
    """A grown frame along a curve over an arch, seen from inside it: its face hewn across with an adze, its edges worn round by hands and heads, the grain running unbroken round it. 24 triangles a hand's length."""
    g = np.random.default_rng([71, abs(int(seed))])
    P = np.asarray(path, float)
    s = np.r_[0, np.linalg.norm(np.diff(P, axis=0), axis=1).cumsum()]
    n = max(6, round(s[-1]/.105))
    S = np.linspace(0, s[-1], n+1)
    P = np.stack([np.interp(S, s, np.convolve(np.pad(P[:, k], 1, mode="edge"), (.18, .64, .18), "valid") if len(P) > 4 else P[:, k]) for k in range(3)], -1)
    for _ in range(2):
        P[1:-1] = .5*P[1:-1]+.25*(P[:-2]+P[2:])
    F = np.gradient(P, axis=0)
    F /= np.linalg.norm(F, axis=1)[:, None]
    X = np.array([1., 0, 0])
    mid = P.mean(0)
    O = np.array([np.cross(f, X) for f in F])
    O *= np.where(((mid-P)*O).sum(1) > 0, 1., -1.)[:, None]          # towards the room
    sec = [(-.5, -.50), (-.5, .24), (-.33, .47), (.30, .50), (.5, .28), (.5, -.50)]          # two flanks, two worn arrises, one broad face
    bow = np.interp(S, np.linspace(0, s[-1], 5), g.uniform(-.011, .011, 5))
    bite = g.uniform(-.0075, .0045, (n+1, 2))          # where the adze went in
    wide = 1+g.normal(0, .020, n+1)
    G = np.array([[P[i]+X*(a*w*wide[i]+bow[i])+O[i]*(b*h+(bite[i, int(a > 0)] if b > 0 else 0)) for a, b in sec] for i in range(n+1)])
    col = np.asarray(col)*np.ones(3)
    for k, (row, v0, v1, t) in enumerate((("beam1", .04, .60, .62), ("edge", .1, .6, 1.10), ("beam0", .06, .78, 1.), ("edge", .3, .8, 1.14), ("beam1", .4, .96, .62))):          # each flat by itself: the light breaks at every edge
        Q = G[:, k:k+2]
        v = np.asarray(wood.v(row, np.array([v0, v1])))
        c = np.clip(t*(1+g.normal(0, .06, (n+1, 1)))*np.array([[.72 if k == 0 else 1., .72 if k == 4 else 1.]]), 0, 1.3)[..., None]*col
        m_ = np.cross(Q[1, 0]-Q[0, 0], Q[0, 1]-Q[0, 0])
        out = Q[0].mean(0)-(P[0]-O[0]*h*.1)
        m.grid(wood.mat, Q, np.stack(np.broadcast_arrays((g.random()+S/wood.metres)[:, None], v[None]), -1), c, k not in (1, 2, 3), flip=bool(m_ @ out > 0))


def hull(l=11., b=4.6, d=2.5, inside=False, door=None, wins=(), who=SOUL, seed=0, post=.55, cut=None, enddoor=None, skirt=True, end=True, lights=(), strakes=14):
    """A hull upside down along x, its rail at z = post, its keel at post + d: strakes, a tarred keel, patches of plank and lead. inside: the same from within, with its ribs. door: (side, s0, s1) cut in its flank with a framed way out
    standing square to it; wins: [(side, s)] small ports. cut: only from this share of its length (a hull sawn in two). enddoor: a door's middle (y) in the boarded end. A low plank wall closes it from the floor (z = 0) to its rail; skirt=False leaves it open on its posts, end=False leaves the sawn end open.
    lights: [(side, s, t)] small framed windows let into her planks, seen from both sides. Each strake is planks of its own length, lapped or butted, with a step and a shadow under it."""
    m = Mesh()
    R = chance(("hull", seed))
    at = lines(l, b, d)
    flip = lambda p: V(p[0], p[1], post+d-p[2])
    ns, nt = 22, strakes
    S = np.linspace(cut or 0, 1, ns+1)
    T = np.linspace(0, 1, nt+1)
    wood = who.wood if inside else WOOD          # outside she has bleached: her tar is gone but in the seams
    k_in = .93
    ds = None if door is None else (door[1], door[2])
    paint = np.array([.40, .58, .60])

    def place(side):          # a point of her skin, and one `d` outside it (inside: `d` towards the room)
        def at0(s, t):
            p = flip(at(s, max(0., t)))*(1, side, 1)
            return V(p[0]*.985, p[1]*k_in, post+(p[2]-post)*.965) if inside else p

        def f(s, t, d=0.):
            p = at0(s, t)
            a, b_ = at0(min(1, s+.01), t)-at0(max(0, s-.01), t), at0(s, min(1, t+.02))-at0(s, max(0, t-.02))
            n = unit(np.cross(a, b_))
            if n[1]*side+n[2]*.7 < 0:
                n = -n
            return p+n*d*(-1 if inside else 1)
        return f
    for side in (-1, 1):
        G = np.array([[flip(at(s, t))*(1, side, 1) for s in S] for t in T])
        P = place(side)

        def lay(rows, ss, mat, uv, c, smooth=True):          # rows of (t, d) over stations ss
            Q = np.array([[P(s, t, d) for s in ss] for t, d in rows])
            n = np.cross(Q[0, 1]-Q[0, 0], Q[-1, 0]-Q[0, 0])
            o = Q[0, 0]-P(ss[0], rows[0][0], rows[0][1]-.1)
            m.grid(mat, Q, uv, c, smooth, flip=bool(n @ o < 0))
        gone = lambda sm, tm: (ds and side == door[0] and ds[0] < sm < ds[1] and tm > .24) or any(w[0] == side and abs(sm-w[1]) < .55*(S[1]-S[0]) and abs(tm-.60) < .06 for w in wins)
        dj, di, deep = (1, 2, -.030) if inside else (2, 1, -.012)          # the dark behind her seams: within she is hollow, so it takes each strake by itself or its flat would stand out before their curve
        for i in range(0, ns, di):
            for j in range(0, nt, dj):
                tm = (T[j]+T[min(nt, j+dj)])/2
                E = list(range(i, min(ns, i+di)))
                shut = [e for e in E if not gone((S[e]+S[e+1])/2, tm)]
                for ss in ([S[i:i+len(E)+1:len(E)]] if shut == E else [S[e:e+2] for e in shut]):
                    lay([(T[j], deep), (T[min(nt, j+dj)], deep)], ss, wood.mat, [[(0, .9), (.1, .9)], [(0, .92), (.1, .92)]], .22 if inside else .10)
        for j in range(nt):
            row, i0, k = works.BOARDS[j % 4], 0, 0
            old_paint = (j*5+(side > 0)*2) % 7 == 3
            while i0 < ns:
                i1 = min(ns, i0+(R.randint(2, 4) if k == 0 else R.randint(4, 7)))
                if ns-i1 < 2:
                    i1 = ns
                k += 1
                c = R.choice((R.uniform(.40, .62), R.uniform(.62, .84), R.uniform(.84, 1.02)))*np.array([1., R.uniform(.90, .98), R.uniform(.80, .92)]) if not inside else .84*R.uniform(.60, 1.2)*np.array([1., R.uniform(.92, 1.02), R.uniform(.84, 1.)])
                u0, w, sag_ = R.random(), T[1]-T[0], R.uniform(-.004, .004)
                run = []
                for i in range(i0, i1+1):          # broken where a door or a port goes through
                    dead = i < i1 and gone((S[i]+S[i+1])/2, (T[j]+T[j+1])/2)
                    if i < i1 and not dead:
                        run.append(i)
                    if run and (dead or i == i1):
                        ss = S[run[0]:run[-1]+2].copy()
                        ss[0] += .0007 if run[0] == i0 else 0
                        ss[-1] -= .0007 if run[-1] == i1-1 else 0
                        U = u0+(ss-S[0])*l/2
                        if inside:
                            rows, shade_ = [(T[j]+.022*w, -.022), (T[j]+.085*w, .005+sag_), (T[j+1]-.075*w, .004-sag_), (T[j+1]-.020*w, -.022)], (.22, 1., .94, .20)
                            vs = (.03, .10, .90, .97)
                        else:
                            rows, shade_ = [(T[j]-.01*w, .004), (T[j]+.30*w, .026+sag_), (T[j+1]-.10*w, .078+sag_), (T[j+1]+.02*w, .072+sag_)], (.22, .86, 1., 1.16)
                            vs = (.03, .33, .90, .97)
                        uv = np.stack(np.broadcast_arrays(U[None], np.array([float(wood.v(row, v)) for v in vs])[:, None]), -1)
                        C = np.array(shade_)[:, None, None]*c*np.ones((4, len(ss), 1))*np.array([R.uniform(.95, 1.04) for _ in ss])[None, :, None]
                        lay(rows, ss, wood.mat, uv, C)
                        if not inside:          # the under edge of the lap, in its own shadow
                            e = [(T[j+1]+.02*w, .072+sag_), (T[j+1]+.03*w, .002)]
                            lay(e, ss, wood.mat, uv[2:], np.array([.34, .12])[:, None, None]*c*np.ones((2, len(ss), 1)), False)
                        elif k:          # its nails, two at a rib
                            for s in ss[1:-1:2]:
                                for t in (.22, .78):
                                    q = P(s, T[j]+t*w, .0055)
                                    a, b_ = unit(P(s+.01, T[j]+t*w, .0055)-q)*.0125, unit(P(s, T[j]+(t+.1)*w, .0055)-q)*.0125
                                    q = [q-a-b_, q+a-b_, q+a+b_, q-a+b_]
                                    f_ = np.cross(q[1]-q[0], q[2]-q[0]) @ (P(s, T[j]+t*w, .1)-P(s, T[j]+t*w, 0)) < 0
                                    m.quad(IRON.mat, *(q[::-1] if f_ else q), [(.1, .93), (.12, .93), (.12, .95), (.1, .95)], .22)
                            for s in ss[1:-1]:          # a knot here and there, darker than its board and ringed
                                if R.random() > .16:
                                    continue
                                t, r_ = R.uniform(.28, .72), R.uniform(.018, .034)
                                s = s+R.uniform(-.4, .4)*(ss[1]-ss[0])
                                q = P(s, T[j]+t*w, .0064)
                                a, b_, o = unit(P(s+.01, T[j]+t*w, .0064)-q)*r_*1.5, unit(P(s, T[j]+(t+.1)*w, .0064)-q)*r_, unit(P(s, T[j]+t*w, .1)-P(s, T[j]+t*w, 0))
                                E_ = [(math.cos(x), math.sin(x)) for x in np.arange(10)*math.tau/10]
                                E_ = E_ if np.cross(a, b_) @ o > 0 else E_[::-1]
                                for e0_, e1_ in zip(E_, E_[1:]+E_[:1]):
                                    m.tris(wood.mat, [q, q+a*e0_[0]+b_*e0_[1], q+a*e1_[0]+b_*e1_[1]], [(.31+.03*e[0], float(wood.v("end", .5+.25*e[1]))) for e in ((0, 0), e0_, e1_)], np.array([.34, .62, .62])[:, None]*c*np.array([1., .86, .72]), [o]*3)
                        if inside and R.random() < (.45 if j in (5, 9) else .05 if j > 2 else 0):          # what is left of her paint, in rags along the grain
                            import handworn
                            span = (ss[-1]-ss[0])*l
                            X = np.linspace(ss[0]+.001, ss[-1]-.001, max(3, len(ss)))
                            Q = np.array([[P(x, T[j]+q*w, .0068+sag_*(1-2*q)) for x in X] for q in (.94, .06)])
                            o = P(X[0], T[j]+.5*w, .1)-P(X[0], T[j]+.5*w, 0)
                            if np.cross(Q[0, 1]-Q[0, 0], Q[1, 0]-Q[0, 0]) @ o < 0:
                                Q = Q[:, ::-1]
                            if span > .3:
                                handworn.flakes(m, Q, R.randrange(4), np.array([.56, .74, .74])*R.uniform(.50, .80), R.random(), True)
                        elif old_paint or R.random() < .06:          # what is left of her paint: long flakes that broke along the grain
                            for _ in range(max(2, round((ss[-1]-ss[0])*l*(2.6 if inside else 1.5)))):          # thin rags of it along the grain, many of them, none as wide as the plank
                                a = R.uniform(ss[0], ss[-1])
                                L_ = min(R.uniform(.20, 1.3)/l, ss[-1]-a-.002)
                                if L_*l < .10:
                                    continue
                                hh = R.uniform(.03, .13) if inside else R.uniform(.10, .30)
                                mid = R.uniform(.09+hh, .91-hh)
                                q_ = 6 if inside else 10
                                X = a+L_*np.sort(np.r_[0, [R.random() for _ in range(q_-2)], 1])
                                hi = np.array([mid-hh*R.uniform(.25, 1.)*(0 < n_ < q_-1) for n_ in range(q_)])
                                lo_ = np.array([mid+hh*R.uniform(.25, 1.)*(0 < n_ < q_-1)+.006 for n_ in range(q_)])
                                D = (lambda t: .0058+sag_*(1-2*t)) if inside else (lambda t: float(np.interp(t, [0, .3, .9], [.004, .026, .066]))+sag_+.004)
                                Q = np.array([[P(x, T[j]+q[n_]*w, D(q[n_])) for n_, x in enumerate(X)] for q in (hi, lo_)])
                                o = P(X[0], T[j]+mid*w, .1)-P(X[0], T[j]+mid*w, 0)
                                f_ = np.cross(Q[0, q_//2]-Q[0, q_//2-1], Q[1, q_//2-1]-Q[0, q_//2-1]) @ o < 0
                                uv2 = np.array([[(float(u0+(x-S[0])*l/2), float(wood.v(row, .10+.8*q[n_]))) if inside else (.2+(x-a)*l/4, .90+.05*q[n_]) for n_, x in enumerate(X)] for q in (hi, lo_)])          # inside she wears it in the plank's own grain
                                m.grid(WOOD.mat if inside else "SrWhite", Q, uv2, (np.array([.34, .62, .66]) if inside else paint)*R.uniform(.62, 1.0), False, flip=bool(f_))
                        run = []
                i0 = i1
        for ls in lights:          # a small window in her side: a frame of its own, two bars, oiled skin or glass
            if ls[0] != side:
                continue
            c = P(ls[1], ls[2], .05)
            a, n = unit(P(ls[1]+.02, ls[2], .05)-P(ls[1]-.02, ls[2], .05)), unit(P(ls[1], ls[2], .1)-P(ls[1], ls[2], 0))
            b_ = np.cross(n, a)
            W_, H_ = .24, .20
            q = [c-a*W_-b_*H_, c+a*W_-b_*H_, c+a*W_+b_*H_, c-a*W_+b_*H_]
            m.quad("SrGlass", *(q if np.cross(q[1]-q[0], q[2]-q[0]) @ n > 0 else q[::-1]), [(.1, .2), (.1+2*W_, .2), (.1+2*W_, .2+2*H_), (.1, .2+2*H_)], (.95, .66, .34) if not inside else (.70, .72, .74))
            for k in (-1, 1):
                craft.member(m, c+b_*k*(H_+.03)-a*(W_+.09)+n*.012, c+b_*k*(H_+.03)+a*(W_+.09)+n*.012, .09, .08, WOOD, "beam1", up=b_, arris=.008, col=.82, seed=k)
                craft.member(m, c+a*k*(W_+.03)-b_*H_+n*.01, c+a*k*(W_+.03)+b_*H_+n*.01, .08, .08, WOOD, "beam0", up=a, arris=.008, col=.80, seed=k+3)
            craft.member(m, c-b_*H_+n*.02, c+b_*H_+n*.02, .03, .03, WOOD, "beam1", up=a, arris=0, col=.7)
            craft.member(m, c-a*W_+n*.02, c+a*W_+n*.02, .03, .03, WOOD, "beam1", up=b_, arris=0, col=.7)
        for i in range(0, ns, 3):
            for j in range(0, nt, 3):
                a = [G[min(j+dj, nt), min(i+di, ns)] for di in (0, 3) for dj in (0, 3)]
                sm, tm = (S[i]+S[min(i+3, ns)])/2, (T[j]+T[min(j+3, nt)])/2
                if ds and side == door[0] and S[i] < ds[1] and S[min(i+3, ns)] > ds[0] and tm > .24:
                    continue
                m.hull(a+[V(p[0], p[1]*.93, p[2]-.05) for p in a])
        rail = [flip(at(s, 1.))*(1, side, 1)-Z*.03 for s in S]
        gaps = [i for i, s in enumerate(S) if ds and side == door[0] and ds[0]-.01 < s < ds[1]+.01]
        for a, b_, i in zip(rail, rail[1:], range(ns)):
            if i in gaps and i+1 in gaps:
                continue
            craft.member(m, a, b_, .16, .14, wood, "beam0", arris=.01, col=.85, seed=i, ends=(False, False))
        if inside:          # her ribs, bent, a hand apart from the planks, and a clamp along them
            for s in np.linspace((cut or 0)+.05, .92, 10):
                if ds and side == door[0] and ds[0]-.02 < s < ds[1]+.02:
                    continue
                q = [flip(at(s, t))*(1, side*.90, 1) for t in np.linspace(.03, 1, 10)]
                q = [V(p[0], p[1], post+(p[2]-post)*.945) for p in q]
                rib(m, q, .25, .23, wood, np.array([1.5, 1.22, .92])*R.uniform(.86, 1.02), int(s*50))
    keel = [flip(at(s, 0))+Z*.08 for s in np.linspace(cut or 0, 1, 9)]
    if not inside:
        craft.bent(m, keel, .16, .30, wood, "beam0", up=(0, 0, 1), col=.75, seed=seed)
        for a, k in ((V(l/2-.02, 0, post+d-.34*d), 1),):          # the stem, upside down, and lead patches
            craft.bent(m, [flip(at(1., t))*(1, 0, 1)+V(.06, 0, 0) for t in np.linspace(0, 1, 6)], .14, .22, wood, "beam0", up=(1, 0, 0), col=.8)
        for k in range(7):          # sheets of lead and copper nailed over what leaked
            s, t, side = (cut or 0)+(.92-(cut or 0))*(k+R.uniform(.2, .8))/7, R.uniform(.12, .6), R.choice((-1, 1))
            if ds and side == door[0] and ds[0]-.08 < s < ds[1]+.08 or any(q[0] == side and abs(q[1]-s) < .07 for q in lights):
                continue
            P, w = place(side), R.uniform(.022, .038)
            g_ = np.array([[P(s+w*(a-.5)+.002*(b_ % 2), t+.085*b_, .056+.004*((a*4+b_) % 2)) for a in np.linspace(0, 1, 5)] for b_ in np.linspace(0, 1, 4)])
            n = np.cross(g_[0, 1]-g_[0, 0], g_[1, 0]-g_[0, 0]) @ (P(s, t, .2)-P(s, t, 0.))
            m.grid(IRON.mat, g_, np.array([[(.1+.9*a, .99-.24*b_) for a in np.linspace(0, 1, 5)] for b_ in np.linspace(0, 1, 4)]), .85, False, flip=bool(n < 0))
    else:
        craft.bent(m, [V(p[0], 0, post+(p[2]-post)*.93) for p in keel], .22, .20, wood, "beam0", col=.75, seed=seed)
    e0 = [flip(at(cut or 0, t)) for t in np.linspace(0, 1, 7)]          # her stern, or where she was sawn: boarded across
    ring = [p for p in e0[::-1]]+[p*(1, -1, 1) for p in e0[1:]]
    k = 1. if not inside else .95
    W = max(p[1] for p in e0)
    n = round(2*W/.27)
    n += (n % 2 == 0) and enddoor is not None
    for i in range(n if end else 0):
        y0, y1 = -W+2*W*i/n, -W+2*W*(i+1)/n
        ym = (y0+y1)/2
        z1 = np.interp(abs(ym), [p[1] for p in e0], [p[2] for p in e0])
        x = e0[0][0]+(.02 if inside else -.02)
        lo = 0. if enddoor is None or abs(ym-enddoor) > .62 else 2.09
        if z1-lo > .1:
            craft.member(m, V(x, ym, lo-.03*(lo == 0)), V(x, ym, z1+.02), (y1-y0)-.012, .05, wood, works.BOARDS[i % 4], arris=0, up=(1, 0, 0), col=R.uniform(.75, 1.05), seed=i)
    if not end:
        pass
    elif enddoor is None:
        m.solid((e0[0][0], 0, (post+d)*.42), (.14, 2*W, (post+d)*.84))
    else:
        x = e0[0][0]
        for a, b_ in ((-W, enddoor-.6), (enddoor+.6, W)):
            m.solid((x, (a+b_)/2, 1.1), (.14, b_-a, 2.2))
        m.solid((x, enddoor, 2.6), (.14, 1.3, .9))
        for s in (-1, 1):
            craft.member(m, V(x, enddoor+s*.60, -.02), V(x, enddoor+s*.60, 2.16), .10, .16, wood, "beam0", up=(1, 0, 0), col=1.05, seed=s)
        craft.member(m, V(x, enddoor-.78, 2.14), V(x, enddoor+.78, 2.14), .20, .13, wood, "beam1", col=1.05)
    import house
    for side in (-1, 1) if skirt else ():          # the low wall under her rail
        r_ = [flip(at(s, 1.))*(1, side, 1) for s in S]
        for a, b_, sm in zip(r_[::2], r_[2::2], S[1::2]):
            if ds and side == door[0] and ds[0]-.03 < sm < ds[1]+.03:
                continue
            p, q = (a, b_) if side < 0 else (b_, a)
            f = .985 if inside else 1.
            house.planks(m, p[:2]*(1, f), q[:2]*(1, f), -.02, max(p[2], q[2])+.03, wood, seed, col=.9)
            m.solid((*(p+q)[:2]/2, post/2), (np.linalg.norm((q-p)[:2])+.05, .12, post+.1), math.atan2(*(q-p)[1::-1]))
    t = flip(at(1., 1.))
    if skirt:
        craft.member(m, V(t[0]-.05, 0, -.05), V(t[0]-.02, 0, t[2]+.3), .20, .24, wood, "beam0", col=.8)
    if door:
        sd, a, b_ = door
        x0, x1 = l*(a-.5), l*(b_-.5)
        y = max(at(s, 1.)[1] for s in np.linspace(a, b_, 4))*sd
        top = 2.15
        for x in (x0, x1):
            craft.member(m, V(x, y, -.02), V(x, y, top+.05), .14, .14, wood, "beam0", col=1.05)
            yi = max(at((x/l)+.5, t)[1] for t in (.2,))*sd
            craft.member(m, V(x, y, top), V(x, yi, top+.12), .10, .12, wood, "beam1", col=.95)
            q = [V(x, y, 0), V(x, y, top), V(x, yi, top+.1), V(x, np.interp(.9, [0, 1], [yi, y]), post)]
            for f in (1, -1):
                uv = [(p[2]/2, .3+.1*p[1]) for p in q]
                m.poly(wood.mat, q if f > 0 else q[::-1], uv if f > 0 else uv[::-1], .8)
        craft.member(m, V(x0-.15, y+sd*.02, top+.10), V(x1+.15, y+sd*.02, top+.10), .20, .14, wood, "beam1", col=1.)
        yi = at((a+b_)/2, .22)[1]*sd
        cover.boards_over(m, __import__("shapely").box(x0-.2, min(y+sd*.35, yi), x1+.2, max(y+sd*.35, yi)), (0, 1), top+.24, wood, .22, .04, .95, (0, .06), seed=seed)
        dw = 1.1
        c = (x0+x1)/2
        for p, q in ((x0, c-dw/2), (c+dw/2, x1)):
            if q-p > .06:
                import house
                house.planks(m, (p, y) if sd < 0 else (q, y), (q, y) if sd < 0 else (p, y), 0, top, wood, seed)
                m.solid(((p+q)/2, y, top/2), (q-p, .14, top))
    return m


def hullside(l=4.8, high=3.0, who=SOUL, seed=0, ribs=True, holes=(), sag=.5):
    """A length of a ship's side stood up as a wall along x: strakes outside (-y), ribs inside standing over the top. holes: (x, z, r) old ports."""
    m = Mesh()
    R = chance(("side", seed))
    n = round(high/.26)
    prof = lambda z: -.32*math.sin(math.pi*min(1, z/high*.9))*sag
    for j in range(n):
        z0, z1 = high*j/n, high*(j+1)/n-.008
        cut = sorted([(x-r, x+r) for x, z, r in holes if z0 < z+r and z1 > z-r])
        at_ = 0.
        for a, b in [*cut, (l, l)]:
            if a-at_ > .1:
                brk = R.uniform(at_+.3, a-.3) if a-at_ > 2.4 else None
                for s, e in ([(at_, brk-.004), (brk+.004, a)] if brk else [(at_, a)]):
                    craft.member(m, V(s, prof((z0+z1)/2), (z0+z1)/2), V(e, prof((z0+z1)/2), (z0+z1)/2), .055, z1-z0, who.wood, works.BOARDS[j % 4], up=(0, 0, 1), arris=0 if j % 2 else .006, col=R.uniform(.70, 1.05), seed=j+int(s*5), ends=(s == 0, e == l))
            at_ = b
    if ribs:
        for x in np.arange(.4, l, 1.05):
            top = high+R.uniform(.2, .9)
            craft.bent(m, [V(x, prof(z)+.12, z) for z in np.linspace(0, top, 6)], .15, .16, who.wood, "beam0", up=(1, 0, 0), col=.9, seed=int(x*9), taper=.8)
    m.solid((l/2, -.05, high/2), (l, .3, high))
    return m


def mast(high=11., r=.20, lean=0., yard=None, foot=-.6, who=SOUL, seed=0, name=True):
    """A ship's mast stood in the ground or the mud, tarred to a man's height, wooldings of rope up it, a name cut in it. yard: (height, length) of a spar across it along x."""
    m = Mesh()
    t = V(lean*high, 0, high)
    f = V(0, 0, foot)
    n = 6
    craft.turned(m, f, t-f, [(np.linalg.norm(t-f)*s, r*(1-.42*s)) for s in np.linspace(0, 1, n)], who.wood, "beam0", sides=10, col=.95)
    for s in np.arange(.16, .92, .13):
        craft.bind(m, f+(t-f)*s, t-f, r*(1-.42*s), 5, REED, .017, col=.75)
    if name:
        p = f+(t-f)*((1.7-foot)/(high-foot))
        craft.turned(m, p-(t-f)/np.linalg.norm(t-f)*.17, t-f, [(0, r*.99), (.01, r*1.03), (.33, r*1.02), (.34, r*.98)], WOOD, "board3", sides=10, col=.72, cap=False)
    if yard:
        h, L = yard
        c = f+(t-f)*((h-foot)/(high-foot))
        for s in (-1, 1):
            works.pole(m, c+V(0, -.2, 0), c+V(s*L/2, -.2, .05*s), .085, who.wood, seed=s, sides=8, taper=.6)
            craft.rope(m, [c+V(s*L*.45, -.2, .06), t-Z*.3], .014, REED, sides=4, tail=False)
        craft.bind(m, c, t-f, r*1.05, 6, REED, .022)
    m.hull([f+V(x, y, .5) for x in (-r, r) for y in (-r, r)]+[f+(t-f)*.6+V(x, y, 0) for x in (-r, r) for y in (-r, r)])
    return m


def patched(l=11., b=4.6, d=2.5, post=.55, spots=(), ports=(), seed=0):
    """What has been nailed over a hull since she was turned over, in her own measure, to lay on hull(): spots [(side, s, t, long, wide, kind)], kind `plank` (new boards across her own), `lead` (a beaten
    sheet), `hatch` (a shut hatch in a frame, strapped); ports [(side, s, t, r)] round windows with a light behind them, each under a little hood."""
    m = Mesh()
    R = chance(("patched", seed))
    at = lines(l, b, d)

    def frame_(side, s, t):          # the middle of a patch on her skin: along her, up her, out from her
        f = lambda s_, t_: (lambda p: V(p[0], p[1]*side, post+d-p[2]))(at(min(1, s_), min(1, max(0, t_))))
        p, u, v = f(s, t), unit(f(s+.02, t)-f(s-.02, t)), unit(f(s, t-.03)-f(s, t+.03))
        n = unit(np.cross(u, v))
        n = -n if n[1]*side+n[2]*.5 < 0 else n
        return p+n*.082, u, v, n, f
    for side, s, t, long, wide, kind in spots:
        p, u, v, n, f = frame_(side, s, t)
        if kind == "plank":
            k = max(2, round(wide/.19))
            for i in range(k):
                q = p+v*wide*((i+.5)/k-.5)+n*(.008*(i % 2)-.022*abs((i+.5)/k-.5)*wide*2)
                a, c = R.uniform(-.09, .09), np.array([1., .84, .64])*R.choice((.5, .72, 1.2, 1.4))*R.uniform(.9, 1.1)
                e = u+v*R.uniform(-.03, .03)
                craft.member(m, q-e*(long/2+a), q+e*(long/2-a+R.uniform(0, .1)), wide/k*.93, .034, WOOD, works.BOARDS[(i+seed) % 4], up=n, arris=.006, col=c, seed=i)
                for z in (-.44, .44):
                    craft.turned(m, q+u*long*z+n*.016, n, [(0, .014), (.006, .009)], IRON, "bar", sides=5, col=.55)
        elif kind == "lead":
            import handworn
            S, T = np.linspace(-.5, .5, 6), np.linspace(-.5, .5, 5)
            G = np.array([[p+u*long*x*(1+.03*math.sin(9*y))+v*wide*y*(1+.04*math.sin(7*x))+n*(.004+.006*math.sin(8*x+y*5+seed)-.05*(2*y)**2*wide) for x in S] for y in T])
            uv = np.stack([np.broadcast_to(S[None]*long/.5, (5, 6)), np.broadcast_to(np.asarray(handworn.RUSTY.v("plate", T+.5))[:, None], (5, 6))], -1)
            up = np.cross(G[0, 1]-G[0, 0], G[1, 0]-G[0, 0]) @ n > 0
            m.grid(handworn.RUSTY.mat, G if up else G[::-1], uv if up else uv[::-1], np.array([.80, .84, .86])*R.uniform(.7, 1.), True)
            for x in np.linspace(-.46, .46, 7):
                for y in (-.44, .44):
                    craft.turned(m, p+u*long*x+v*wide*y+n*(.008-.05*(2*y)**2*wide), n, [(0, .013), (.007, .008)], IRON, "bar", sides=5, col=.7)
        else:
            for i in range(4):
                q = p+u*long*((i+.5)/4-.5)+n*.01
                craft.member(m, q-v*wide/2, q+v*wide/2, long/4*.95, .04, WOOD, works.BOARDS[i % 4], up=n, arris=.006, col=np.array([.86, .78, .66])*R.uniform(.7, 1.05), seed=i)
            for e in (-1, 1):
                craft.member(m, p+u*e*(long/2+.05)-v*(wide/2+.10), p+u*e*(long/2+.05)+v*(wide/2+.10), .10, .09, DARK, "beam0", up=n, arris=.012, col=.95)
                craft.member(m, p+v*e*(wide/2+.05)-u*(long/2+.12), p+v*e*(wide/2+.05)+u*(long/2+.12), .10, .10, DARK, "beam1", up=n, arris=.012, col=.95)
                craft.member(m, p+v*e*wide*.28+n*.036-u*long*.46, p+v*e*wide*.28+n*.036+u*long*.40, .07, .012, IRON, "strap", up=n, arris=0, col=.8)
            craft.rope(m, [p+u*long*.36+n*.06+(u*math.cos(a)+v*math.sin(a))*.055 for a in np.linspace(0, math.tau, 10)], .009, IRON, "bar", sides=4, tail=False, col=.8)
    for side, s, t, r in ports:
        p, u, v, n, f = frame_(side, s, t)
        A = np.linspace(0, math.tau, 15)
        ring = [p+(u*math.cos(a)+v*math.sin(a))*r+n*.02 for a in A]
        poly = ring[:-1] if np.cross(ring[1]-ring[0], ring[2]-ring[1]) @ n > 0 else ring[:-1][::-1]
        m.poly("SrGlass", poly, [(.5+.3*math.cos(a), .3+.2*math.sin(a)) for a in A[:-1]], (1., .70, .40))
        craft.rope(m, [q+n*.014 for q in ring], .034, WOOD, "beam0", sides=6, tail=False, col=(.80, .68, .52))
        for e in (u, v):
            craft.member(m, p-e*r+n*.032, p+e*r+n*.032, .022, .022, DARK, "beam1", up=n, arris=0, col=.8)
        for e in (-1, 1):          # its hood
            craft.member(m, p+v*(r+.16)+n*.04, p+v*(r+.02)+u*e*(r+.13)+n*.09, .17, .024, WOOD, "board1", up=unit(v+u*e*.5), arris=.004, col=.8)
    return m


def slip(l=7.2, w=4.2, rise=1.2, seed=0, who=SOUL):
    """A slip climbing along x: two heavy beams bedded on logs, planks pegged across them with a hand's gap, one gone and one split here and there, greased runners in the middle, and stakes that keep it from walking."""
    m = Mesh()
    R = chance(("slip", seed))
    k_ = rise/l
    H = lambda x: k_*x
    way = unit(V(1, 0, k_))
    for i in range(max(3, round(l/1.5))):          # the logs it lies on
        x = .35+(l-.7)*i/(max(3, round(l/1.5))-1)
        craft.turned(m, V(x, -w/2-.30, H(x)-.30), V(0, 1, R.uniform(-.01, .01)), [(0, .13), (.05, .16), (w+.55, .15), (w+.60, .12)], WOOD, "beam0", sides=9, col=R.uniform(.62, .85))
    for s in (-1, 1):
        craft.member(m, V(-.25, s*(w/2-.16), H(-.25)-.06), V(l+.25, s*(w/2-.16), H(l+.25)-.06), .26, .26, WOOD, "beam0", arris=.025, col=.92, seed=s+3)
    n = round(l/.36)
    gone = {R.randrange(1, n-1) for _ in range(max(1, n//9))}
    for i in range(n):
        x = (i+.5)*l/n
        if i in gone:
            continue
        a, b = -w/2-R.uniform(-.04, .10), w/2+R.uniform(-.04, .10)
        if R.random() < .12:
            b = R.uniform(.1, .3)*w
        q = V(x+R.uniform(-.02, .02), 0, H(x)+.085)
        craft.member(m, q+V(0, a, 0), q+V(R.uniform(-.03, .03), b, 0), .24, .055, WOOD, works.BOARDS[i % 4], arris=.008, up=(-k_, 0, 1), col=np.array([1., .97, .90])*R.uniform(.66, 1.02), seed=i)
        for s in (-1, 1):
            if a < s*(w/2-.16) < b:
                craft.pin(m, q+V(0, s*(w/2-.16), .02), q+V(0, s*(w/2-.16), .040), .020, IRON, "bar", heads=(False, True))
    for y in (-w*.20, w*.20):
        craft.member(m, V(.1, y, H(.1)+.165), V(l-.1, y, H(l-.1)+.165), .15, .10, who.wood, "beam1", arris=.02, col=.62, seed=int(y*9))
    for x in np.linspace(.6, l-.5, max(2, round(l/2.4))):
        for s in (-1, 1):
            works.pole(m, V(x, s*(w/2+.12), H(x)-.9), V(x, s*(w/2+.10), H(x)+R.uniform(.18, .42)), .065, WOOD, seed=int(x*7)+s, sides=7, col=.8)
    m.hull([V(x, y, H(x)+z) for x in (0, l) for y in (-w/2, w/2) for z in (-.3, .11)])
    return m


def capstan(r=.52, high=1.7, bars=6, reach=2.4, who=SOUL, seed=0):
    """The winding-wheel: a drum of staves on a post with bars at the breast, rope lying on it turn by turn, a trodden ring of planks round it."""
    m = Mesh()
    D = high*.52
    craft.turned(m, (0, 0, -.5), Z, [(0, .19), (high+.75, .16)], who.wood, "beam0", sides=10, col=.9)
    for k in range(12):
        a = k*2*math.pi/12
        d = V(math.cos(a), math.sin(a), 0)
        craft.bent(m, [d*r*1.12+Z*.16, d*r*.86+Z*(.16+D*.5), d*r*1.05+Z*(.16+D)], .22, .09, who.wood, "beam1", up=d, col=.8+.2*(k % 2), seed=k)
    for z in (.12, .16+D):
        craft.turned(m, (0, 0, z), Z, [(0, r*1.25), (.02, r*1.30), (.12, r*1.30), (.14, r*1.22)], who.wood, "board1", sides=16, col=.95)
    for i in range(7):
        z = .34+i*.062
        q = r*np.interp((z-.16)/D, [0, .5, 1], [1.17, .92, 1.1])+.045
        craft.rope(m, [V(q*math.cos(a), q*math.sin(a), z) for a in np.linspace(0, 2*math.pi, 15)], .030, REED, sides=5, tail=False, col=.85)
    for k in range(bars):
        a = k*2*math.pi/bars+.2
        d = V(math.cos(a), math.sin(a), 0)
        works.pole(m, d*.12+Z*(.32+D+.10), d*reach+Z*(.32+D+.14), .055, WOOD, seed=k, sides=7, col=1.05)
    craft.turned(m, (0, 0, .30+D), Z, [(0, .34), (.02, .38), (.24, .38), (.30, .22)], who.wood, "beam0", sides=12, col=.85)
    craft.hoop(m, (0, 0, .42+D), Z, .74, .74, .05, IRON, "strap")
    m.hull([V(r*1.3*math.cos(a), r*1.3*math.sin(a), z) for a in np.linspace(0, 6.28, 9) for z in (0, .2+D)])
    return m


def hullroof(l=10., b=4.6, d=2.2, high=2.35, cut=.30, who=SOUL, seed=5):
    """The other half of the ship, stood higher on posts with its sawn end open: a roof for a smith, a market or a boat. z = 0 is the ground."""
    m = Mesh()
    kw = dict(l=l, b=b, d=d, post=high, cut=cut, who=who, seed=seed, skirt=False, end=False, strakes=10)
    m.add(hull(**kw))
    q = hull(inside=True, **kw)
    m.add(q)
    m.hulls, m.boxes = hull(**kw).hulls, []
    at = lines(l, b, d)
    for s in np.linspace(cut+.03, .90, 4):
        for k in (-1, 1):
            p = at(s, 1.)
            x, y, z = p[0], k*(p[1]-.10), high+d-p[2]
            works.pole(m, V(x, y*1.03, -.5), V(x, y, z+.10), .12, WOOD, seed=int(s*30)+k, sides=8, col=.85)
            craft.bind(m, V(x, y, z-.12), Z, .12, 5, REED, .022)
            m.solid((x, y, high/2), (.26, .26, high))
            if s < .85:
                works.pole(m, V(x, y, high-.9), V(x+.8, y*.985, high-.02), .05, WOOD, sides=5, caps=(False, False))
        y = at(s, 1.)[1]
        craft.member(m, V(at(s, 1.)[0], -y, high+.02), V(at(s, 1.)[0], y, high+.02), .14, .16, who.wood, "beam0", col=.9)
    return m
