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
    T = np.linspace(foot, .985, k)
    A = np.linspace(0, TAU, n+1)
    G = np.array([[spin(a)*(_prof(t)[0]*(r+off))*(1+.012*math.sin(4*a+9*t)+.010*math.sin(math.pi*t*14))+Z*_prof(t)[1]*(h+off) for a in A] for t in T])
    run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G[:, 0], axis=0), axis=1))]
    w = max(2, round(TAU*r/3))
    tone = np.array([(V(.78, .74, .66) if not inside else V(1.25, 1.18, 1.06))*(.80+.20*math.sin(math.pi*t*7))*((.55+.6*t) if not inside else 1.-.25*t) for t in T])
    C = np.repeat(tone[:, None], n+1, 1)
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
    if P.paints:                                            # one painted band, flaking
        cover.skin(B, lambda u, t: spin(u*TAU)*_prof(.50+.16*t)[0]*(r+.015)*(1+.012*math.sin(4*u*TAU+4.5))+Z*_prof(.50+.16*t)[1]*(h+.015), P.skin, "hide", lambda u, t: spin(u*TAU)+Z*.3, wide=.9, high=.5, col=lambda u, t: np.asarray(P.paints[int(u*10+seed) % 5])*(.8 if int(u*10) % 2 else .55), seed=seed)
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
    for t0, t1, k in ((.60, .70, 0), (.74, .78, 3)):        # two painted bands, block by block
        for j in range(24):
            cover.skin(m, lambda u, t: spin((j+.04+.92*u)*TAU/24)*_prof(t0+(t1-t0)*t)[0]*(R-.02)+Z*_prof(t0+(t1-t0)*t)[1]*(H-.02), P.skin, "hide", lambda u, t: -spin((j+u)*TAU/24)-Z*.4, wide=.4, high=.4,
                       col=np.asarray(P.paints[(j+k+seed) % (len(P.paints)-1)] if P.paints else (.8, .7, .5))*(1. if j % 2 else .7), seed=seed+j)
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
