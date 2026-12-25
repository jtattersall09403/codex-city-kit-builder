"""Highwater's own six sheets. Every painter gives colour (linear), height in metres, shine, metres a repeat, alpha or None, glow or None.

HigLeaf   the leaf from above: four panes across, a rib on each quarter, side veins that climb outward (v). 4 m up; tiles both ways.
HigLeafB  four panes more. HigRim: the edge turned up, three rows of 4 m; HigSkirt: its outer face, the same.
HigUnder  the leaf from below: dark red skin, raised veins; its glow is the sun through the skin. 4 m, tiles both ways.
HigHorn   rows 3 m long (stock.ROWS): the stalk's banded skin, a rib's side, the lip of a rim, a pale vein.
HigPetal  a petal from inside, whole. HigPetalB: from outside, and a green one (flower.CELL). The glow is the lamp through it.
HigMoss   eight hanging locks of grey moss, cut out.
HigRock   bedded stone that water has been at, the beds level (along u). 4 m, tiles both ways.
"""
import math
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"kits"/"core"))
from sheets.field import N, blur, cavity, develop, ease, grain, mix, noise  # noqa: E402

A = lambda *c: np.array(c, "f4")


def net(seed, n, warp=.0, long=1.):
    """A net of veins with about n meshes across, no seam: 0 on a vein, 1 in the middle of a mesh, and each mesh's number."""
    g = np.random.default_rng(seed)
    m = int(n*n*long)
    P = g.random((m, 2))
    y, x = np.mgrid[0:N, 0:N].astype("f4")/N
    if warp:
        x = x+warp*noise(seed+1, 3, 30)
        y = y+warp*noise(seed+2, 3, 30)
    Q = np.stack([x.ravel() % 1, y.ravel() % 1], -1)
    d, i = cKDTree(P % 1, boxsize=1).query(Q, k=2, workers=-1)
    return np.clip((d[:, 1]-d[:, 0])*n*1.25, 0, 1).reshape(N, N).astype("f4"), i[:, 0].reshape(N, N), m


def veins(seed):
    a, ia, na = net(seed, 9, .012)
    b, _, _ = net(seed+5, 28, .006)
    c, _, _ = net(seed+9, 80, .003)
    va, vb, vc = 1-ease(a, .0, .13), 1-ease(b, 0., .16), 1-ease(c, 0., .30)
    return a, b, c, va, vb, vc, np.random.default_rng(seed+3).uniform(-1, 1, na)[ia]


PANES, LONG = 4, 4.                # HigLeaf across: four panes of the leaf, each between two ribs; up: 4 m outward from the stalk


def top(seed=11):
    """The leaf from above, laid along its own growth: u counts panes, a rib on every whole quarter, v runs outward. Every pane is a different one: veins leave
    each rib at their own distances, some strong and some faint, some fork, some give out before the middle; between them the skin is quilted.
    Its broad changes, dead ends and dry edge are in the model's own colour."""
    y, x = np.mgrid[0:N, 0:N].astype("f4")/N
    out = (1-y)*LONG
    g = np.random.default_rng(seed)
    wx, wy = noise(seed+1, 3, 24, 1.2), noise(seed+2, 3, 24, 1.2)
    X = (x+.004*wx)*PANES
    p = X % 1.                                                     # 0 and 1 on a rib, .5 mid pane
    pane = np.floor(X).astype(int) % PANES
    d = np.minimum(p, 1-p)                                          # 0 rib .. .5 middle
    rib = np.exp(-(d/.026)**2)
    dip, va = np.zeros((N, N), "f4"), np.zeros((N, N), "f4")
    for a in range(PANES):
        for b in (0, 1):
            on = (pane == a) & ((p > .5) == bool(b))
            m = int(g.integers(7, 11))
            at = np.sort((np.arange(m)+g.uniform(-.40, .40, m))*LONG/m)
            power, climb = g.uniform(.35, 1., m), g.uniform(.30, .72, m)
            bow, end = g.uniform(.6, 1.15, m), g.uniform(.78, 1.25, m)*.5
            dd, oo, ww = d[on], out[on], wy[on]
            S, V = np.zeros(dd.shape, "f4"), np.zeros(dd.shape, "f4")
            for k in range(m):
                line = at[k]+climb[k]*(dd*2)**bow[k]+.014*ww
                for off, w in ((0., 1.), (.22*g.uniform(.6, 1.4), .6)):            # the vein, and a branch that parts from it half way
                    q = np.abs((oo-line-(off*np.clip((dd-.17)/.33, 0, 1) if off else 0)+LONG/2) % LONG-LONG/2)
                    here = 1-ease(dd, end[k]-.22, end[k])
                    if off:
                        here = here*ease(dd, .16, .22)
                    S = np.maximum(S, np.exp(-(q/(.085*w))**2)*here*(.4+.6*power[k])*w)
                    V = np.maximum(V, np.exp(-(q/((.018*(1-1.2*dd)+.003)*w*(.6+.6*power[k])))**2)*here*power[k]*w)
            dip[on], va[on] = S, V
    fine, _, _ = net(seed+5, 22, .010)
    tiny, _, _ = net(seed+9, 74, .003)
    vb, vc = 1-ease(fine, 0., .15), 1-ease(tiny, 0., .3)
    big, mid = noise(seed+20, 2, 9, 1.4), noise(seed+21, 6, 60, 1.1)
    quilt = (1-dip)*ease(d, 0, .16)                  # each field swells between its veins
    h = .026*quilt+.0030*ease(fine, 0, .8)+.0003*ease(tiny, 0, .8)+.0045*va-.012*rib+.004*big
    C = mix(A(.074, .125, .034), A(.128, .182, .048), ease(big+.5*mid, -1.6, 1.6))
    C = mix(C, C*A(.70, .74, .66), .55*(1-quilt))
    C = mix(C, A(.235, .255, .110), .88*va)
    C = mix(C, A(.265, .262, .120), .78*rib)
    C = mix(C, C*1.18, .30*vb+.10*vc)
    dead = ease(noise(seed+30, 3, 50, 1.2)+.35*noise(seed+31, 40, 300, .6), 1.55, 2.0)*(1-.8*va)
    edge = ease(dead, .02, .5)*(1-ease(dead, .5, 1.))
    C = mix(C, A(.180, .120, .056), .85*dead)
    C = mix(C, A(.060, .038, .020), .7*edge)
    spot = ease(noise(seed+40, 60, 260, .5), 2.4, 2.9)
    C = mix(C, A(.075, .048, .022), .7*spot)
    s = np.clip(.40+.10*ease(mid, -1, 1.5)-.26*dead-.10*va, .02, 1)
    C, h, s = develop(C.clip(0, 1).astype("f4"), h.astype("f4"), s.astype("f4"), 4., "wood", .40)
    return C, h, s, 4., None, None


def edge_up(seed=131, back=False):
    """The leaf's edge turned up, from inside: three rows, each 4 m of it from the floor to the lip, all alike in their first and last hand so that any may follow any.
    Veins come up out of the floor at uneven distances, lean, part and run together under a dried, brown, broken margin. back: its outer face, as red as the under side where it leaves it, and through ochre to green by the lip, with thorns on its veins."""
    n = N//3
    C, h, s = np.zeros((N, N, 3), "f4"), np.zeros((N, N), "f4"), np.zeros((N, N), "f4")
    x = np.broadcast_to((np.arange(N)/N)[None], (n, N)).astype("f4")
    t = np.broadcast_to(1-(np.arange(n)/n)[:, None], (n, N)).astype("f4")            # 0 at the floor, 1 at the lip
    same = 1-ease(np.minimum(x, 1-x), .010, .075)
    pic = lambda q, *k: noise(seed+q, *k)[:n]
    for r in range(3):
        g = np.random.default_rng(seed+r*17)
        z = lambda q, *k: pic(q+100*(r+1), *k)*(1-same)+pic(q, *k)*same
        wob, mid, big, tiny = z(1, 3, 20, 1.2), z(2, 8, 60, 1.), z(3, 2, 7, 1.3), z(4, 60, 400, .7)
        V, near = np.zeros((n, N), "f4"), np.full((n, N), 9., "f4")
        at = np.sort(np.r_[0., np.cumsum(g.uniform(.05, .13, 14))])
        at = at[at < .95]                                                   # metres/4 along; the first one stands on the seam and every row has it
        for k, a in enumerate(at):
            lean, w, end = (0., 1., 1.) if k == 0 else (g.uniform(-.045, .045), g.uniform(.45, 1.), g.uniform(.6, 1.1))
            line = a+lean*t**1.4+.0045*wob*t*(k > 0)
            branches = [(line, 0., w, end)]
            for _ in range(0 if k == 0 else g.integers(1, 4)):
                t0 = g.uniform(.08, .62)
                branches.append((line+g.choice((-1, 1))*g.uniform(.03, .10)*np.clip(t-t0, 0, 1)**g.uniform(.75, 1.2), t0, w*.62, g.uniform(.7, 1.)))
            for l, t0, p, e in branches:
                d = np.abs((x-l+.5) % 1-.5)*4
                here = ease(t, t0, t0+.04) if t0 else 1.
                here = here*(1-ease(t, e-.12, e))
                V = np.maximum(V, np.exp(-(d/(.026*p*(1.25-.75*t)))**2)*here*p)
                near = np.minimum(near, d+(1-here)*.3)
        F, _, _ = net(seed+40+r, 13, .012)
        fine = 1-ease(F[:n], 0, .14)
        fine = fine*(1-same)
        puff = ease(near/.13, 0, 1)
        c = mix(A(.085, .138, .038), A(.150, .190, .052), ease(big+.6*mid+1.2*(t-.5), -1.5, 1.8))
        c = mix(c, c*A(.66, .72, .62), .5*(1-puff))
        c = mix(c, A(.225, .222, .095), .82*V)
        c = mix(c, c*1.22, .35*fine)
        if back:
            hue = ease(t+.13*mid+.10*big, .22, .86)
            c = mix(mix(A(.150, .022, .016), A(.250, .058, .026), ease(big+.7*mid, -1.4, 1.6)), mix(A(.215, .120, .038), A(.165, .175, .052), ease(t+.12*wob, .55, .92)), hue)
            c = mix(c, c*A(.60, .62, .62), .55*(1-puff))
            c = mix(c, mix(A(.235, .105, .055), A(.290, .255, .115), hue), .85*V)
            c = mix(c, c*1.35, .45*fine)
            for _ in range(150):                                   # thorns, each with the shade it throws
                p, q = int(g.uniform(.09, .91)*N), int(g.uniform(.12, .86)*n)
                d, e = np.ogrid[-9:10, -9:10]
                b = np.exp(-(d*d+e*e)/14.)
                k = (slice(q-9, q+10), slice(p-9, p+10))
                c[k] = mix(c[k], A(.330, .270, .150), .9*b)
                w = (slice(q-3, q+16), slice(p-6, p+13))
                if c[w].shape[:2] == b.shape:
                    c[w] = c[w]*(1-.34*b*(b < .8))[..., None]
        red = ease(t+.10*mid+.07*big, .56, .95)*(0. if back else 1.)
        c = mix(c, A(.225, .125, .052), .72*red)                         # it reddens and dries towards the lip
        brown = ease(t+.055*mid+.05*wob+.02*tiny, .87, .97)
        c = mix(c, A(.110, .062, .032), .9*brown)
        rot = ease(z(6, 4, 40, 1.2)+.9*t, 2.0, 2.4)*(1-.6*V)
        c = mix(c, A(.090, .055, .030), .8*rot)
        c = mix(c, c*A(.72, .74, .70), 1-ease(t, 0, .13))                    # shade where it leaves the floor
        q = slice(r*n, r*n+n)
        C[q], h[q], s[q] = c*(1+.02*tiny)[..., None], .020*puff+.006*V+.003*ease(F[:n], 0, .8)*(1-same)+.003*mid-.004*brown-.003*rot+.0002*tiny, np.clip(.38-.2*brown-.2*rot, .02, 1)
    C[3*n:], h[3*n:], s[3*n:] = C[3*n-1], h[3*n-1], s[3*n-1]
    C, h, s = develop(C.clip(0, 1), h, s, 4., "wood", .40)
    return C, h, s, 4., None, None


def under(seed=31):
    a, b, c, va, vb, vc, own = veins(seed)
    big, mid = noise(seed+20, 2, 10, 1.4), noise(seed+21, 8, 70, 1.)
    h = .020*va+.011*vb+.0036*vc+.003*big-.002*ease(c, 0, .8)
    C = mix(A(.150, .022, .026), A(.255, .046, .036), ease(big+.5*own, -1.4, 1.4))
    C = mix(C, A(.330, .120, .075), .60*va)
    C = mix(C, A(.290, .085, .058), .45*vb)
    C = mix(C, C*1.25, .5*vc)
    green = ease(noise(seed+22, 2, 14, 1.3), .7, 2.2)
    C = mix(C, A(.120, .110, .040), .5*green)
    rot = ease(noise(seed+30, 4, 90, 1.1), 1.7, 2.2)
    C = mix(C, A(.060, .030, .022), .75*rot)
    C = C*(1+.12*mid)[..., None]
    s = np.clip(.22+.10*va+.08*mid, .02, 1)
    C, h, s = develop(C.clip(0, 1).astype("f4"), h.astype("f4"), s.astype("f4"), 4., "wood", .45)
    # what comes through: bright in the panes, nothing where a vein lies
    light = (.30+.70*ease(big+.5*own+.8*noise(seed+40, 2, 7), -1.2, 1.5))*(1-.88*va)*(1-.72*vb)*(1-.50*vc)*(1-.8*rot)
    G = light[..., None]*mix(A(.62, .070, .045), A(.90, .255, .068), ease(light, .40, .95))
    return C, h, s, 4., None, G.astype("f4")


def horn(seed=51):
    C, h, s = np.zeros((N, N, 3), "f4"), np.zeros((N, N), "f4"), np.zeros((N, N), "f4")
    from stock import ROWS
    y, x = np.mgrid[0:N, 0:N].astype("f4")/N

    def row(k):
        a, b = ROWS[k]
        i, j = round(a*N), round(b*N)
        return slice(i, j), j-i
    # the stalk's skin: rings a hand apart, long pale fibres, green brown horn; its top and foot edges meet
    q, n = row("skin")
    H = N//2
    f1 = noise(seed, 3, 420, .75, stretch=.10, shape=(H, N))
    f2 = noise(seed+1, 2, 30, 1.2, shape=(H, N))
    f3 = noise(seed+2, 20, 300, .5, shape=(H, N))
    X = x[:H]+.010*f2
    ring = np.zeros((H, N), "f4")
    g = np.random.default_rng(seed)
    for k in range(11):
        at = (k+g.uniform(.2, .8))/11
        d = np.abs((X-at+.5) % 1-.5)
        ring += np.exp(-(d/.0065)**2)*g.uniform(.5, 1.)
    c = mix(A(.150, .118, .056), A(.255, .205, .105), ease(f2+.5*f1, -1.5, 1.5))
    c = mix(c, A(.105, .125, .045), .6*ease(noise(seed+5, 2, 12, 1.3, shape=(H, N)), .1, 1.8))
    c = mix(c, A(.200, .070, .050), .45*ease(noise(seed+6, 2, 14, 1.3, shape=(H, N)), .5, 2.))
    c = c*(1+.14*f1+.06*f3)[..., None]
    c = mix(c, A(.075, .052, .030), .62*np.clip(ring, 0, 1))
    hh = .0030*f1+.0012*f3+.004*f2+.010*np.clip(ring, 0, 1)
    C[q], h[q], s[q] = c[:n], hh[:n], np.clip(.40+.10*f1-.2*ring, .05, 1)[:n]
    # a rib's side: pale at the skin, red towards its sole, fibres along it
    for k, base, sole, dark in (("rib", A(.470, .310, .180), A(.390, .200, .120), .12), ("lip", A(.300, .235, .110), A(.200, .095, .055), .12), ("vein", A(.135, .215, .050), A(.205, .285, .085), .08)):
        q, n = row(k)
        f = noise(seed+len(k)+20, 3, 420, .8, stretch=.10, shape=(n, N))
        w = noise(seed+len(k)+30, 2, 24, 1.2, shape=(n, N))
        t = np.linspace(0, 1, n, dtype="f4")[:, None]
        m = np.clip(1-np.abs(t-.5)*2, 0, 1)
        c = mix(np.broadcast_to(base, (n, N, 3)), sole, ease(m+.25*w, .1, 1.))
        soft = k == "vein"                        # a rib on the leaf's top is flesh and skin: soft folds along it, pores, and hardly a fibre
        c = c*(1+dark*(0. if soft else 1.4)*f+.10*w)[..., None]
        blot = ease(noise(seed+len(k)+40, 3, 60, 1., shape=(n, N)), 1.2, 2.)
        if soft:
            e = noise(seed+61, 3, 22, 1.4, stretch=.45, shape=(n, N))
            pore = ease(noise(seed+62, 60, 300, .4, shape=(n, N)), 1.1, 2.1)
            c = mix(c, A(.215, .205, .085), .45*ease(noise(seed+63, 2, 16, 1.2, shape=(n, N)), .3, 1.6))
            c = c*(1+.09*e-.22*pore)[..., None]
            blot = .35*blot
        c = mix(c, A(.085, .050, .030), .6*blot)
        C[q], h[q], s[q] = c, (.0026*f+.003*w if not soft else .0022*w+.0020*e-.0006*pore)-.002*blot, np.clip(.38+.10*f-.2*blot, .05, 1)
    C, h, s = develop(C.clip(0, 1), h.astype("f4"), s.astype("f4"), 3., "wood", .55)
    return C, h, s, 3., None, None


def petal(seed=71, cells=((0., 1., (.720, .625, .520), (.520, .330, .270), (.420, .290, .200), 5),), lamps=((.88, .50, .44),)):
    """Old paper: a strong middle vein, veins that fork from the foot and run together at the tip with cross threads between, long folds, bruises, a brown edge that has
    split. cells: from, to, its paper, its foot, its tip, how many veins to a side."""
    y, x = np.mgrid[0:N, 0:N].astype("f4")/N
    t = 1-y                          # 0 at a petal's foot
    C, h, G = np.zeros((N, N, 3), "f4"), np.zeros((N, N), "f4"), np.zeros((N, N, 3), "f4")
    fine = .5*noise(seed, 8, 300, .7)
    crease = noise(seed+1, 4, 60, 1.1)
    big = noise(seed+3, 2, 12, 1.4)
    long = noise(seed+4, 4, 90, .9, stretch=6.)                      # folds and fibres that run from foot to tip
    paper, _, _ = net(seed+11, 26, .004)
    thread = 1-ease(paper, 0, .14)
    for k, (x0, x1, base, foot, tip, n) in enumerate(cells):
        g = np.random.default_rng(seed+k)
        on = (x >= x0) & (x < x1)
        u = (x-x0)/(x1-x0)*2-1
        form = np.interp(t, (0, .15, .36, .55, .74, .90, 1.), (.62, .80, 1., 1., .95, .80, .55)).astype("f4")
        q = u/form+.010*big+.0015*crease                              # 0 the middle, 1 and -1 the edges: the veins bow out and close again
        a = np.abs(q)
        vein, dip = np.zeros((N, N), "f4"), np.full((N, N), 9., "f4")
        for s_ in (-1, 1):
            for i in range(1, n+1):
                at = (i+g.uniform(-.28, .28))/(n+.6)
                wide = g.uniform(.6, 1.15)*2.2/n
                w = at+.010*np.sin(t*g.uniform(5, 11)+g.uniform(0, 6))
                part = g.uniform(.12, .55)
                lines = [(w, 1.)]
                for _ in range(g.integers(3, 6)):                    # branches that leave it on its way up
                    lines.append((w+g.choice((-1, 1))*g.uniform(.45, 1.1)/(n+.6)*ease(t, part, part+g.uniform(.14, .34)), g.uniform(.35, .62)))
                    part = g.uniform(.08, .82)
                for l, p in lines:
                    d = np.abs(s_*q-l)
                    v = np.exp(-(d/(.038*wide*p*(1.15-.6*t)))**2)*p
                    vein = np.maximum(vein, v)
                    dip = np.minimum(dip, d*n)
        for i in range(9):                                           # side veins that leave the middle one and curve up to the lips
            t0, s_, p = .05+.085*i+g.uniform(-.03, .03), (-1, 1)[i % 2], g.uniform(.5, .8)
            at = t0+.30*a**1.5+.10*a+.008*np.sin(a*17+i)
            d = np.where(s_*q > 0, np.abs(t-at), 9.)
            v = np.exp(-(d/(.0050*(1.5-.8*np.minimum(a, 1))))**2)*p
            vein, dip = np.maximum(vein, v), np.minimum(dip, d*9)
        mid = np.exp(-(a/(.030*(1.1-.7*t)))**2)
        puff = ease(dip, 0, .45)
        c = mix(np.broadcast_to(A(*base), (N, N, 3)), A(*foot), ease(.34-t+.05*big, 0, .34))
        c = mix(c, A(*tip), .85*ease(t+.05*big+.04*crease, .74, 1.02))
        c = c*(1+.04*fine+.035*crease+.045*long)[..., None]
        c = mix(c, c*A(.84, .74, .68), .8*(1-puff))
        c = mix(c, c*A(.72, .58, .50), .40*thread)
        c = mix(c, c*A(.46, .30, .24), .62*vein)
        c = mix(c, c*A(.55, .38, .32), .80*mid)
        bruise = ease(noise(seed+7+k, 2, 60, 1.35, stretch=2.2), .9, 2.6)
        ring = ease(bruise, 0., .4)*(1-ease(bruise, .4, 1.))
        c = mix(c, A(.330, .200, .130), .60*bruise)
        c = mix(c, A(.200, .110, .070), .22*ring)
        edge = ease(np.abs(u)+.05*crease+.02*fine, .86, 1.)
        c = mix(c, A(.230, .130, .070), .85*edge)
        hh = .009*vein+.020*mid+.012*puff+.0040*thread+.0004*fine+.003*crease+.003*long
        light = (.55+.45*ease(t, 0, .5))*(1-.68*vein)*(1-.80*mid)*(1-.28*thread)*(1-.5*bruise)*(1-.35*edge)*(.86+.14*puff)*(1+.03*long)
        C[on], h[on], G[on] = c[on], hh[on], (light[..., None]*A(*lamps[k]))[on]
    s = np.full((N, N), .10, "f4")
    C, h, s = develop(C.clip(0, 1), h.astype("f4"), s, 4., "plaster", .55)
    return C, h, s, 4., None, G.clip(0, 1)


def petal_back():
    return petal(171, ((0., .74, (.610, .490, .390), (.300, .235, .125), (.330, .215, .135), 5), (.74, 1., (.235, .205, .095), (.170, .150, .060), (.210, .120, .070), 5)), ((.80, .38, .37), (.08, .05, .02)))


def moss(seed=9):
    """Fine curled threads, thousands to a lock: thick at its root, a few long tails. Tried first: the leaf painter's beard; its blades read as grass."""
    from PIL import Image, ImageDraw
    from scipy import ndimage as ndi
    g = np.random.default_rng(seed)
    col, cut, deep = Image.new("RGB", (N, N), (70, 74, 58)), Image.new("L", (N, N), 0), Image.new("L", (N, N), 0)
    D = [ImageDraw.Draw(i) for i in (col, cut, deep)]
    W, T = N//4, N//2
    low, high, dry = np.array([66, 70, 54.]), np.array([178, 180, 146.]), np.array([140, 118, 84.])
    for cell in range(8):
        x0, y0 = cell % 4*W, cell//4*T
        tails = [(g.uniform(.16, .84), g.uniform(.62, .97), g.uniform(.05, .13)) for _ in range(5)]
        full = g.uniform(.42, .60)
        for z in np.sort(g.random(620)):
            if g.random() < .55:
                m, L, w = tails[g.integers(5)]
                x, L = m+g.normal(0, w), L*g.uniform(.45, 1.)
            else:
                x, L = g.uniform(.05, .95), full*g.uniform(.25, 1.15)
            L *= 1-.6*abs(x-.5)**1.5
            q = np.linspace(0, 1, 34)
            a, b, p1, p2 = g.uniform(.004, .020), g.uniform(.004, .012), g.uniform(0, 6.3), g.uniform(0, 6.3)
            px = x+a*np.sin(q*L*g.uniform(18, 40)+p1)+b*np.sin(q*L*g.uniform(60, 110)+p2)+(np.interp(x, [0, 1], [.05, -.05]))*q
            py = q*L
            py = py+max(0., g.normal(.035, .035))
            on = (px > .02) & (px < .98) & (py < .985)
            pts = [(x0+W*u, y0+T*v) for u, v in zip(px[on], py[on])]
            if len(pts) < 3:
                continue
            c = low+(high-low)*z**1.3
            c = c*.55+dry*.45*(.6+.5*z) if g.random() < .16 else c
            c = tuple(int(v) for v in np.clip(c*g.uniform(.88, 1.12), 0, 255))
            w = int(g.integers(2, 5))
            D[0].line(pts, fill=c, width=w, joint="curve")
            D[1].line(pts, fill=255, width=w, joint="curve")
            D[2].line(pts, fill=int(30+220*z), width=w, joint="curve")
            for k in range(3, len(pts)-1, 4):       # short curls off the thread
                x1, y1 = pts[k]
                s_ = g.choice((-1, 1))
                r = g.uniform(5, 15)
                arc = [(x1+s_*r*np.sin(t), y1+r*.9*(1-np.cos(t))) for t in np.linspace(0, g.uniform(1.2, 2.8), 6)]
                if min(v[0] for v in arc) > x0+4 and max(v[0] for v in arc) < x0+W-4 and max(v[1] for v in arc) < y0+T-4:
                    for d, f in zip(D, (c, 255, int(30+200*z))):
                        d.line(arc, fill=f, width=2)
    al = np.asarray(cut, "f4")/255
    near = ndi.distance_transform_edt(al < .5, return_distances=False, return_indices=True)
    c = np.asarray(col, "f4")[tuple(near)]/255
    c = np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4)
    h = blur(np.asarray(deep, "f4")[tuple(near)]/255, .8)*.006
    return c.astype("f4"), h.astype("f4"), np.full((N, N), .06, "f4"), 2., ndi.gaussian_filter(al, .5), None


def rock(seed=5):
    """Bedded limestone that a lake has stood against: a scanned cliff by the shared painter, its own cracks kept; over it the pale rings where the water stood, exactly
    level, so that they run on from face to face, and damp in the hollows."""
    from sheets.cliff import Face, face
    C, h, s, m = face(Face(fine=0., ramp=((.068, .066, .056), (.172, .165, .140), (.275, .264, .225)), contrast=.46, beds=5, bed=.40, runs=.40, run=(.060, .064, .050), lichen=(((.085, .098, .050), .20, 5),), metres=4., seed=seed, shine=.40, deep=.045), finish=False)
    y = np.mgrid[0:N, 0:N][0].astype("f4")/N
    yy = (y+.0016*noise(seed+90, 2, 12, 1.4)) % 1
    # each old level is a crust: sharp along its top, eaten away downward, broken wherever the stone flakes, and a dark stain hangs under it
    crumb = noise(seed+94, 30, 260, .5)
    gap = ease(noise(seed+91, 3, 26, 1.0)+.35*crumb, -.35, .35)
    ring, stain = np.zeros((N, N), "f4"), np.zeros((N, N), "f4")
    for a, w, k in ((.312, .012, .85), (.350, .020, 1.), (.655, .014, .8), (.905, .010, .6)):
        d = (yy-a+.0012*crumb) % 1
        ring = np.maximum(ring, k*(d < .5)*np.exp(-d/w)*ease(d, 0, .0008))
        stain = np.maximum(stain, k*(d < .5)*ease(d, .004, .02)*np.exp(-d/(w*3.2)))
    ring = ring*gap*ease(crumb+1.6*ring, -.1, .8)
    C = C*(1-.34*stain*(1-ring))[..., None]
    C = mix(C, C*1.5+A(.035, .033, .026), np.clip(.85*ring, 0, 1))
    h = h+.005*ring
    C = mix(C, A(.150, .098, .058), .30*ease(noise(seed+92, 3, 24, 1.2), 1.0, 2.2))
    s = np.clip(s+.14*ease(noise(seed+93, 2, 8, 1.5), -.5, 1.4), .04, 1)
    C, h, s = develop(C.clip(0, 1).astype("f4"), h.astype("f4"), s.astype("f4"), m, "stone", .8)
    return C, h, s, m, None, None


def flow(seed=131):
    """Stone that water has laid down drop by drop: smooth round folds that hang side by side and run into one another, wet, with a grain of fine crystal. Its folds go down the sheet."""
    det, hd = grain("rock_06")
    n1, n2, n3 = noise(seed, 3, 9, .8, stretch=9.), noise(seed+1, 8, 22, .9, stretch=8.), noise(seed+3, 24, 90, 1.0, stretch=6.)
    part = ease(noise(seed+2, 2, 9, 1.4, stretch=2.6), -.7, .9)
    fold = np.clip(.5+.20*n1+.13*n2*(.35+.65*part)+.05*n3, 0, 1)
    tier = noise(seed+4, 3, 16, 1.5, stretch=.45)
    big = noise(seed+6, 2, 8, 1.4)
    h = .075*fold+.003*tier+.0040*hd
    C = mix(A(.200, .182, .140), A(.325, .300, .238), ease(fold+.14*big, .10, .90))
    C = C*np.clip(1+.42*(det-1), .6, 1.4)[..., None]*(1+.07*tier)[..., None]
    C = mix(C, A(.250, .158, .082), .40*ease(noise(seed+7, 2, 22, 1.3, stretch=3.), .3, 2.)*ease(fold, .1, .6))
    C = mix(C, A(.072, .068, .052), .50*ease(-fold, -.24, -.02))
    C = mix(C, A(.080, .096, .050), .42*ease(noise(seed+8, 3, 26, 1.2, stretch=2.), .7, 2.1))
    s = np.clip(.60+.10*big-.25*(1-fold), .1, 1)
    C, h, s = develop(C.clip(0, 1).astype("f4"), h.astype("f4"), s.astype("f4"), 2.5, "stone", .55)
    return C, h, s, 2.5, None, None


def shingle(seed=151):
    """What a lake leaves on its floor: small round stones, silt in drifts over them."""
    from sheets.cliff import Face, face
    C, h, s, m = face(Face(fine=0., scans=(("river_small_rocks", 1.), ("ganges_river_pebbles", .45)), ramp=((.034, .033, .027), (.135, .128, .104), (.250, .238, .198)), contrast=.7, beds=0, bed=0., runs=0., metres=3., seed=seed, shine=.42, deep=.05), finish=False)
    silt = ease(noise(seed+3, 2, 14, 1.5)-.35*h/max(float(h.std()), 1e-4), .1, 1.1)
    C = mix(C, A(.092, .084, .062)*(1+.10*noise(seed+4, 10, 200, .9))[..., None], .82*silt)
    h = h*(1-.75*silt)+.012*silt
    C, h, s = develop(C.clip(0, 1).astype("f4"), h.astype("f4"), np.clip(s-.1*silt, .05, 1).astype("f4"), m, "stone", .75)
    return C, h, s, m, None, None


OWN = dict(HigLeaf=top, HigLeafB=lambda: top(211), HigRim=edge_up, HigSkirt=lambda: edge_up(577, True), HigUnder=under, HigHorn=horn, HigPetal=petal, HigPetalB=petal_back, HigMoss=moss, HigRock=rock, HigFlow=flow, HigShingle=shingle)
