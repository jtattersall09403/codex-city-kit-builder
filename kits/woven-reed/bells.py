"""Rooms under the water: a clay bell full of air hung below a raft, the woven sleeve that goes down to it, the strakes and ropes that hold it.

    b = bell(P, r=2.1, h=2.7)             # outside; its crown at z = 0, its foot below. foot='open' for one that beasts can enter by
    r, spots = bell_inside(P, r=2.1, h=2.7)  # the room, its floor on z = 0
    s = sleeve(P, a, b)                   # outside, from a hatch down to a bell's shoulder; sleeve_inside for the way down
"""
import math

import numpy as np

from lite import cover, craft, works
from lite.mesh import Mesh

unit, TAU = craft.unit, math.tau
Z = np.array([0, 0, 1.])


def V(*q): return np.array(q, float)


def spin(a): return V(math.cos(a), math.sin(a), 0)


def _prof(t):
    """A bell's side, foot 0 to crown 1: flared at the lip, full in the body, round over."""
    a = min(1, t/.92)*math.pi/2
    return (math.cos(a)**.62)*(1+.10*max(0, 1-t/.16)**1.4), math.sin(a)**.95


def _clay(m, P, r, h, inside=False, off=0., n=24, k=13, foot=0.):
    """inside: coil laid on coil, the mark of the hand between them, smoke in clouds, damp at the foot."""
    if inside:
        n, k = 36, 2*round(h/.155)+1
    T = np.linspace(foot, .985, k)
    A = np.linspace(0, TAU, n+1)
    G = np.array([[spin(a)*(_prof(t)[0]*(r+off))*(1+.012*math.sin(4*a+9*t)+(.010*math.sin(math.pi*t*14) if not inside else -.0085*(i % 2)+.003*math.sin(11*a+i)))+Z*_prof(t)[1]*(h+off) for a in A] for i, t in enumerate(T)])
    run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G[:, 0], axis=0), axis=1))]
    w = max(2, round(TAU*r/3))
    tone = np.array([(V(.78, .74, .66) if not inside else V(1.25, 1.18, 1.06))*(.80+.20*math.sin(math.pi*t*7))*((.55+.6*t) if not inside else 1.-.25*t) for t in T])
    C = np.repeat(tone[:, None], n+1, 1)
    if inside:
        from skins import wet
        C = C*np.array([[(1. if i % 2 == 0 else .70)*(.86+.20*math.sin(3*a+4*t+1)*math.sin(5*a-7*t))*(1-.55*max(0., math.sin(2*a+1.3)*math.sin(6*t+a)-.45))*wet(t*h, 3*math.cos(a), 3*math.sin(a), .5, .5)*(1-.45*max(0, t-.62)/.38) for a in A] for i, t in enumerate(T)])[..., None]
    if not inside:                                          # green where the light still reaches it
        C = C*np.array([[V(1, 1, 1)*(1-.0)-V(.30, .08, .28)*max(0, math.sin(3*a+5*t))*t for a in A] for t in T])
    m.grid(P.earth, G, np.array([[(w*j/n, s/3) for j in range(n+1)] for s in run]), C, True, flip=inside)
    return G


def bell(P, r=2.1, h=2.7, seed=0, foot="shut", weed=True, z=0.):
    """Outside, its crown's top at z = 0. Painted bands under the green; a net of tarred rope that carries it; a bed of clay across its foot unless it is open."""
    m = Mesh()
    B = Mesh()
    G = _clay(B, P, r, h)
    F = P.fibre
    if foot == "shut":
        B.poly(P.earth, [q-Z*.02 for q in G[0][:-1]][::-1], None, V(.38, .36, .32))
    else:
        _clay(B, P, r, h, inside=True, off=-.12)
        A = np.linspace(0, TAU, 25)
        q0, q1 = G[0], np.array([spin(a)*_prof(0)[0]*(r-.12) for a in A])
        B.grid(P.earth, np.array([q0, q1]), np.array([[(j/4, k*.05) for j in range(25)] for k in (0, 1)]), .4, True, flip=True)
    n = 10
    for i in range(n):                                      # its net
        a = i*TAU/n
        for s in (-1, 1):
            craft.rope(B, [spin(a+s*.62*(1-t))*_prof(t)[0]*(r+.05)+Z*_prof(t)[1]*(h+.05) for t in np.linspace(.03, .96, 9)], .024, F, sides=4, col=.55, tail=False)
    for t in (.05, .42, .74):
        craft.rope(B, [spin(a)*_prof(t)[0]*(r+.05)+Z*_prof(t)[1]*(h+.05) for a in np.linspace(0, TAU, 25)], .034, F, sides=5, col=.6, tail=False)
    if P.painted:                                           # one painted band, flaking
        from sheets import painted
        painted.border(B, P.painted, lambda u, t: spin(u*TAU)*_prof(t)[0]*(r+.004)+Z*_prof(t)[1]*(h+.004), lambda u, t: spin(u*TAU)+Z*.3, .49, .66, (seed+1) % 2, col=.75, off=.016, step=.34, rows=4)
    if weed:
        g = np.random.default_rng(seed)
        cover.moss(B, [spin(a)*_prof(t)[0]*(r+.06)+Z*_prof(t)[1]*h for a, t in zip(g.uniform(0, TAU, 22), g.uniform(.02, .7, 22))], P.roots, seed=seed, long=(.4, 1.2), wide=(.3, .6), col=.55)
    m.add(B, (0, 0, -h+z))
    for i in range(12):
        a0, a1 = i*TAU/12, (i+1)*TAU/12
        for t0, t1 in ((0, .4), (.4, .98)):
            m.hull(np.array([spin(a)*_prof(t)[0]*(r-d)+Z*(_prof(t)[1]*(h-d)-h+z) for a in (a0, a1) for t in (t0, t1) for d in (0, .16)]))
    if foot == "shut":
        m.hull(np.array([spin(a)*r*1.08+Z*(-h+z-d) for a in np.linspace(0, TAU, 12, endpoint=False) for d in (0, .2)]))
    return m


def bell_inside(P, r=2.1, h=2.7, seed=0, door=0., foot="shut", hatch=None, second=None):
    """The room in a bell, its floor on z = 0: washed clay, painted bands, a floor of matting over clay. door: the angle of the sleeve's mouth. Returns mesh and the
    wall's radius at a height, for shelves."""
    from woven import _porch_inside
    m = Mesh()
    R, H = r-.14, h-.14
    _clay(m, P, R, H, inside=True)
    rad = lambda z: float(np.interp(z/H, [_prof(t)[1] for t in np.linspace(0, 1, 60)], [_prof(t)[0]*R for t in np.linspace(0, 1, 60)]))
    import skins as K
    from sheets import painted
    W = lambda u, t: spin(u*TAU)*_prof(t)[0]*(R-.03)+Z*_prof(t)[1]*(H-.03)
    if P.painted:
        painted.border(m, P.painted, W, lambda u, t: -spin(u*TAU)-Z*.4, .425, .535, seed % 2, col=.82, off=.012, step=.30, rows=3)
    else:
        K.band(m, W, lambda u, t: -spin(u*TAU)-Z*.4, P, .425, .535, seed, tones=[np.asarray(c)*.72 for c in P.paints[:-1]] if P.paints else None)
    for t, q in ((.408, .050), (.553, .040)):               # two ribs of clay, one either side of the paint
        cover.bundle(m, [W(u, t)-spin(u*TAU)*.01 for u in np.linspace(0, 1, 33)], q, craft.Stock(P.earth, dict(all=(.1, .3)), 3.), tie=.36, sides=7, row="all", col=(1.0, .82, .66), rope=0, pinch=.97)
    g = np.random.default_rng(seed+8)
    for i in range(4):                                      # where it cracked, and was run full of sap
        a, t = g.uniform(0, 1), g.uniform(.06, .22)
        q = [(a, t)]
        for _ in range(int(g.integers(4, 8))):
            a, t = a+g.normal(0, .004), t+g.uniform(.02, .055)
            q.append((a, t))
        for (a0, t0), (a1, t1) in zip(q, q[1:]):
            for d0, d1, c in ((-.0005, 0, (.24, .10, .03)), (0, .0005, (.40, .18, .06))):
                e = [W(a0+d0, t0), W(a0+d1, t0), W(a1+d1, t1), W(a1+d0, t1)]
                n_ = -spin(a0*TAU)
                e = [p+n_*(.013 if (k in (1, 2)) == (d1 == 0) else .004) for k, p in enumerate(e)]
                e = e if np.cross(e[1]-e[0], e[2]-e[0]) @ n_ > 0 else e[::-1]
                m.quad(P.skin.mat, *e, [(0, P.skin.v("horn", .3)), (.02, P.skin.v("horn", .3)), (.02, P.skin.v("horn", .6)), (0, P.skin.v("horn", .6))], np.asarray(c)*3.2)
    disc = [spin(a)*(R*1.13) for a in np.linspace(0, TAU, 24, endpoint=False)]
    if foot == "shut":
        m.poly(P.earth, disc, [(q[0]/3, q[1]/3) for q in disc], V(.55, .50, .44))
        from woven import round_mat
        round_mat(m, P, R*.80, .014, .15, seed)
        m.hull(np.array([*disc, *[q-Z*.4 for q in disc]]))
    ends = []
    for a in (door,)+((second,) if second is not None else ()):
        d = min(R-.12, rad(2.12+.16)-.02)
        _porch_inside(m, P, d, R, a, .3, seed)
        ends.append((spin(a)*d, a))
    for i in range(12):
        a0, a1 = i*TAU/12, (i+1)*TAU/12
        for z0, z1 in ((0, .9), (.9, 1.8), (1.8, H*.98)):
            m.hull(np.array([spin(a)*(rad(z)+d)+Z*z for a in (a0, a1) for z in (z0, z1) for d in (0, .3)]))
    return m, rad, ends


def stopped(P, r=.60, seed=0):
    """The mouth of another sleeve, shut: a throat of weave gummed at its lip, a hatch of cane in it, ropes lashed across from peg to peg. It looks along -y, its middle
    on 0, the wall behind it at +y."""
    m, g = Mesh(), np.random.default_rng(seed)
    F = P.fibre
    gum = V(.30, .15, .07)
    for k, (q, y, w) in enumerate(((r+.10, .02, .11), (r+.02, -.09, .085), (r-.05, -.16, .06))):
        cover.bundle(m, [V(math.cos(a)*q, y, math.sin(a)*q) for a in np.linspace(0, TAU, 41)], w, F, tie=.30, sides=9, seed=seed+k, col=gum*(1.5-.2*k), rope=.013)
    for i in range(9):                                      # sap that ran down from its lip and set
        x = g.uniform(-r, r)*.9
        z = -math.sqrt(max(0, (r+.10)**2-x*x))
        cover.bundle(m, [V(x, -.05, z), V(x+.01, -.06, z-.07), V(x, -.05, z-g.uniform(.09, .15))], [.034, .026, .019], P.skin, tie=2, sides=7, row="horn", col=(1.1, .46, .14), rope=0, pinch=1.)
    q = [V(math.cos(a)*r*.98, -.06, math.sin(a)*r*.98) for a in np.linspace(0, TAU, 25)[:-1]]
    q = q if np.cross(q[1]-q[0], q[2]-q[1])[1] < 0 else q[::-1]
    m.poly(F.mat, q, [(p[0]/2, F.v("cane", .5+p[2]/(2*r)*.9)) for p in q], P.age(.35)*.45)
    for x in np.linspace(-r*.6, r*.6, 4):
        k = math.sqrt(r*r-x*x)*.96
        works.pole(m, V(x, -.085, -k), V(x+.02, -.085, k), .022, P.wood, seed=int(x*9)+2, sides=5, col=.8)
    ends = [spin2*1.02*(r+.17) for spin2 in (V(math.cos(a), 0, math.sin(a)) for a in (.5, 1.25, 2.0, 2.75, 3.6, 4.35, 5.1, 5.85))]
    for i, p in enumerate(ends):
        works.pole(m, p+V(0, .06, 0), p-V(0, .24, 0)+p*.05, .030, P.wood, seed=i, sides=6)
    for i, j in ((0, 4), (3, 7), (1, 5), (2, 6), (0, 3), (4, 7)):
        craft.rope(m, [ends[i]-V(0, .19, 0), (ends[i]+ends[j])/2-V(0, .17+.02*(i % 2), .03), ends[j]-V(0, .19, 0)], .017, F, sides=5, col=.8)
    for i in range(8):
        craft.bind(m, ends[i]-V(0, .19, 0), V(0, 1, 0), .034, 3, F, .012)
    m.solid((0, 0, 0), (2*r, .4, 2*r))
    return m


def sleeve(P, a, b, r=.92, seed=0, torn=0., rings=None):
    """A woven sleeve sealed with sap, from a to b, outside: ribbed like a throat, tarred, weeded. torn: where along it it gapes (0 for whole)."""
    m = Mesh()
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = np.linalg.norm(b-a)
    f, x, y = craft.frame(a, b)
    n = rings or max(4, round(L/.62))
    sag = lambda t: a+(b-a)*t-Z*.25*math.sin(math.pi*t)
    S = lambda u, t: sag(t)+(x*math.cos(u*TAU)+y*math.sin(u*TAU))*r*(1+.045*math.cos(t*n*TAU))
    out = lambda u, t: x*math.cos(u*TAU)+y*math.sin(u*TAU)
    spans = [(0., 1.)] if not torn else [(0., torn-.06), (torn+.06, 1.)]
    for t0, t1 in spans:
        for s, c in ((1, .50), (-1, .22)) if torn else ((1, .50),):
            cover.skin(m, lambda u, t: S(u, t0+(t1-t0)*t)*1.-out(u, t)*(0 if s > 0 else .05), P.fibre, "mat", lambda u, t: out(u, t)*s, wide=.72, high=.31, col=V(.62, .54, .42)*c*1.5, seed=seed)
    for i in range(n+1):
        t = i/n
        if torn and abs(t-torn) < .09:
            continue
        cover.bundle(m, [S(u, t)+out(u, t)*.03 for u in np.linspace(0, 1, 15)], .055, P.fibre, tie=.9, sides=5, seed=seed+i, col=P.age(.6)*.8, rope=0)
    for k in range(4):
        craft.rope(m, [S(k/4+.1, t)+out(k/4+.1, t)*.09 for t in np.linspace(0, 1, n+1)], .022, P.fibre, sides=4, col=.6)
    if torn:
        g = np.random.default_rng(seed)
        for e, d in ((torn-.06, 1), (torn+.06, -1)):
            for u in np.linspace(0, 1, 12, endpoint=False):
                p = S(u, e)
                cover.fringe(m, p, S(u+1/12, e), unit(f*d+out(u, e)*g.uniform(-.3, .9)), g.uniform(.4, .8), out(u, e), P.fibre, .35, g)
    g = np.random.default_rng(seed+4)
    cover.moss(m, [S(u, t) for u, t in zip(g.uniform(.4, 1.1, 16), g.uniform(.05, .95, 16))], P.roots, seed=seed, long=(.3, .9), wide=(.25, .5), col=.5)
    m.hull(np.array([p+(x*math.cos(q)+y*math.sin(q))*r for p in (a, b) for q in np.linspace(0, TAU, 8, endpoint=False)]))
    return m


def shaft(P, r=.95, h=2.9, seed=0, z=0.):
    """The way down inside, straight from a hatch in a tower's floor to a bell: a woven sleeve ribbed with withies and gummed with sap, a pole ladder in it. Its foot at z,
    its head at z + h. A piece of the lower room: it comes down through the crown."""
    m = Mesh()
    S = lambda u, t: spin(u*TAU)*r*(1+.03*math.cos(t*5*TAU))+Z*(z+h*t)
    for s, c in ((-1, .62), (1, .30)):
        cover.skin(m, lambda u, t: S(u, t)+spin(u*TAU)*.02*s, P.fibre, "mat", lambda u, t: spin(u*TAU)*s, wide=.6, high=.4, col=V(.70, .56, .38)*c*1.4, seed=seed)
    for t in np.linspace(0, 1, 6):
        cover.bundle(m, [S(u, t)-spin(u*TAU)*.03 for u in np.linspace(0, 1, 15)], .05, P.fibre, tie=.9, sides=5, seed=seed, col=P.age(.3), rope=0)
    return m


def tether(P, top, foot, seed=0, n=3):
    """The ropes a bell hangs by from its raft: from points of the raft's rim to the bell's crown."""
    m = Mesh()
    for i in range(n):
        a = i*TAU/n+seed
        craft.rope(m, craft.sag(np.asarray(top, float)+spin(a)*1.7, np.asarray(foot, float)+spin(a)*.55, .06, 5), .045, P.fibre, sides=5, col=.6)
        craft.bind(m, np.asarray(foot, float)+spin(a)*.60+Z*.05, Z, .07, 4, P.fibre, .02)
    return m
