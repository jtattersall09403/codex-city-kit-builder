"""Kothringi deep: round-vaulted galleries along any path, shafts, niches and graves, dry-stone domes, caverns, and the joint with an older people's wall.

A gallery is one `skin` over a path: s runs along it, v runs up the left wall, over the vault and down the right. Openings are cut on either side at
any place along it. The same call makes a run, a bend, a spiral and a ramp, whole or fallen. Ribs stand every `rib` metres, where two lengths meet.
"""
import math

import numpy as np
from shapely.geometry import Polygon, box

from ko_base import (BEAD, CLAY, COPPER, FIELD, IRON, MOON, PALE, PAVE, ROCK, STONE, TIMBER, Mesh, arch, craft, cuboid, heap, reveal, skin, stick, stones, surround, tone, wave)  # noqa: F401
import ko_stone as K

SECTION = dict(crawl=(1.3, 1.0), run=(2.4, 1.5), broad=(3.6, 1.8), hall=(5.4, 2.0))        # width, height of the straight wall: the vault above is half a circle


class Path:
    """A line in space with its length. arc(): round a centre, dropping as it goes."""
    def __init__(self, P):
        self.P = np.asarray(P, float)
        self.s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(self.P[:, :2], axis=0), axis=1))]
        self.L = float(self.s[-1])
        d = np.gradient(self.P[:, :2], axis=0)
        self.d = d/np.linalg.norm(d, axis=1)[:, None]

    def at(self, s):
        s = np.asarray(s, float)
        p = np.stack([np.interp(s, self.s, self.P[:, i]) for i in range(3)], -1)
        d = np.stack([np.interp(s, self.s, self.d[:, i]) for i in range(2)], -1)
        d /= np.linalg.norm(d, axis=-1, keepdims=True)
        out = np.where(s[..., None] < 0, s[..., None], np.where(s[..., None] > self.L, s[..., None]-self.L, 0.))
        p = p+np.concatenate([d*out, 0*out], -1)
        return p, d

    def frame(self, s):
        """(point, turn): the turn that faces along the path."""
        p, d = self.at(s)
        return p, math.atan2(d[1], d[0])


class Part(Path):
    """A length of a longer path, from s0 to s1: its ends lie and look exactly as the whole does there, so two lengths meet without a slit."""
    def __init__(self, whole, s0, s1):
        self.w, self.s0, self.L = whole, s0, s1-s0

    def at(self, s):
        return self.w.at(np.asarray(s, float)+self.s0)


def arc(r, a0, a1, z0=0., z1=0., c=(0., 0.)):
    n = max(3, round(abs(a1-a0)/6)+1)
    a = np.radians(np.linspace(a0, a1, n))
    return Path(np.stack([c[0]+r*np.cos(a), c[1]+r*np.sin(a), np.linspace(z0, z1, n)], 1))


def line(*P):
    """Straight between points, each corner rounded."""
    P = [np.asarray(p, float) for p in P]
    out = [P[0]]
    for a, b, c in zip(P, P[1:], P[2:]):
        k = min(1.6, .45*np.linalg.norm(b-a), .45*np.linalg.norm(c-b))
        p, q = b+(a-b)/np.linalg.norm(a-b)*k, b+(c-b)/np.linalg.norm(c-b)*k
        out += [(1-t)**2*p+2*t*(1-t)*b+t*t*q for t in np.linspace(0, 1, 5)]
    out.append(P[-1])
    Q = [out[0]]
    for a, b in zip(out, out[1:]):
        n = max(1, round(np.linalg.norm(b-a)/2.))
        Q += [a+(b-a)*i/n for i in range(1, n+1)]
    return Path(Q)


def gallery(path, w=2.4, wall=1.5, holes=(), rib=3., seed=0, mat=FIELD, wet=None, rough=.05, floor=PAVE, moss=.12, fallen=(), ends=(True, True), lime=0., cell=.9, ribs=True, grain=1., stout=.17, out=.15, sill=None):
    """holes: dicts of side 'l' or 'r', s along, w, h, z over the floor, depth (the wall's thickness there), kind: 'door' and 'window' go through; 'niche' has a back;
    'grave' is a niche with its slab, 'opened' one with the slab thrown down; square for a lintel. fallen: (s0, s1) stretches where the vault has come down.
    stout, out: half a rib's width and how far it stands into the way. sill: ('r', height): a course of dressed stone along that wall, under its graves.
    mat=ROCK and ribs=False with rough=.22 gives a mine. Gives (mesh, {hole index: (point on the floor, outward turn)})."""
    m, g, at = Mesh(), np.random.default_rng(seed+21), {}
    R, V = w/2, 2*wall+math.pi*w/2
    def f(s, v, d=0.):
        s, v = np.asarray(s, float), np.asarray(v, float)
        p, t = path.at(s)
        a = np.clip((v-wall)/R, 0, math.pi)
        x = np.where(v < wall, -R, np.where(v > V-wall, R, -R*np.cos(a)))
        z = np.where(v < wall, v, np.where(v > V-wall, V-v, wall+R*np.sin(a)))
        nx, nz = np.where(v < wall, -1., np.where(v > V-wall, 1., -np.cos(a))), np.where((v < wall) | (v > V-wall), 0., np.sin(a))
        e = d+rough*wave(np.stack([p[..., 0]+x*-t[..., 1], p[..., 1]+x*t[..., 0], p[..., 2]+z], -1), .9 if rough < .1 else 1.7, seed)
        x, z = x+nx*e, z+nz*e
        side = np.stack([t[..., 1], -t[..., 0]], -1)
        return np.concatenate([p[..., :2]+side*x[..., None], (p[..., 2]+z)[..., None]], -1)
    region = box(0, 0, path.L, V)
    H = []
    for i, q in enumerate(holes):
        side = q.get("side", "l")
        o = arch(q["s"], q.get("z", 0.), q["w"], q["h"], 8, q.get("square", False))
        if q.get("z", 0.) <= 0:
            o[:2, 1] = -.05
        o0 = o
        if side == "r":
            o = np.stack([o[:, 0], V-o[:, 1]], 1)[::-1]
            o = np.roll(o, 2, 0)
        region = region-Polygon(o)
        H.append((q, o0, o, side))
        p, yaw = path.frame(q["s"])
        n = np.array([-math.sin(yaw), math.cos(yaw)])*(1 if side == "l" else -1)
        at[i] = (np.array([*(p[:2]+n*R), p[2]]), math.atan2(n[1], n[0]))
    for s0, s1 in fallen:
        T = np.linspace(s0, s1, 9)
        up = [(s, wall*1.15+R*(.9-.75*math.sin((s-s0)/(s1-s0)*math.pi))+g.uniform(-.25, .25)) for s in T]
        dn = [(s, V-wall*1.15-R*(.9-.75*math.sin((s-s0)/(s1-s0)*math.pi))+g.uniform(-.25, .25)) for s in T]
        region = region-Polygon(up+dn[::-1]).buffer(0)
    def shade(P, s, v):
        z = np.minimum(v, V-v)
        c = (.72+.28*np.clip(z/.6, 0, 1))*(1+.09*wave(P, 2.1, seed+4))*(1-.18*np.clip((z-wall)/R, 0, 1))
        k = np.clip(wave(P, 1.8, seed+5)*.9+moss-.3, 0, 1)[:, None]
        c = np.stack([c]*3, 1)*(1-k*np.array([.36, .26, .46]))
        if lime:
            c = c*(1-lime)+lime*np.array([1., .97, .90])*(.86+.1*wave(P, 1.6, seed+8))[:, None]*np.clip(.6+z, 0, 1)[:, None]
        if wet is not None:
            c = c*(1-np.clip((wet+.12-P[:, 2])/.25, 0, 1)[:, None]*np.array([.5, .42, .45]))
        return c
    lo_, hi_ = box(-1, -1, path.L+1, wall+.45), box(-1, V-wall-.45, path.L+1, V+1)          # the two walls at arm's length, the vault over them coarser
    for part, near in ((region & (lo_ | hi_), "far" if grain > 1.2 else True), (region-(lo_ | hi_), "afar" if grain > 1.2 else "far")):
        skin(m, mat, part, f, tint=shade, xs=np.unique(np.r_[np.linspace(0, path.L, max(2, math.ceil(path.L/min(cell, .5))+1)), [v for q, *_ in H for v in (q["s"]-q["w"]/2, q["s"], q["s"]+q["w"]/2) if 0 < v < path.L]]), zs=np.r_[0, wall*.5, wall, wall+R*np.linspace(0, math.pi, 9)[1:-1], V-wall, V-wall*.5, V], seed=seed, grain=grain, near=near)
    if mat == ROCK:                                          # a few blocks that hang out of the broken face
        stick(m, region & box(0, .1, path.L, V-.1), f, .22, False, shade, seed+5, ROCK, (.30, .8), (.05, .16))
    # the floor
    fl = lambda s, x: (lambda p, t: np.concatenate([p[..., :2]+np.stack([-t[..., 1], t[..., 0]], -1)*np.asarray(x)[..., None], (p[..., 2]+.022*wave(np.concatenate([p[..., :2]+np.stack([-t[..., 1], t[..., 0]], -1)*np.asarray(x)[..., None], p[..., 2:]*0], -1), .9 if rough < .1 else 1.5, seed+9)*(1 if rough < .1 else 1.2))[..., None]], -1))(*path.at(s))
    skin(m, floor, box(0, -R-.12-rough, path.L, R+.12+rough), fl, 1.1, tint=lambda P, s, x: (.94-.22*np.clip((np.abs(x)-R*.45)/(R*.5), 0, 1))*(1+.07*wave(P, 1.6, seed+6)), near=False)
    n = max(1, math.ceil(path.L/1.5))
    E = np.linspace(0, path.L, n+1)
    for a, b in zip(E, E[1:]):
        m.hull([(*fl(np.array(s), np.array(x))[:2], fl(np.array(s), np.array(x))[2]*0+path.at(s)[0][2]+dz) for s in (a, b) for x in (-R-.4, R+.4) for dz in (-.4, 0.)])
    cut = lambda side: sorted({*E, *(v for q, o0, o, sd in H if sd == side and q.get("z", 0.) < 1.2 and q.get("kind", "niche") in ("door", "window") for v in (q["s"]-q["w"]/2, q["s"]+q["w"]/2))})
    for side in "lr":
        k = 1 if side == "l" else -1
        for a, b in zip(cut(side), cut(side)[1:]):
            if b-a < .05:
                continue
            z0 = 0.
            z1 = wall+R*.5
            for q, o0, o, sd in H:
                if sd == side and q.get("kind", "niche") in ("door", "window") and q["s"]-q["w"]/2 <= a+1e-6 and b <= q["s"]+q["w"]/2+1e-6:
                    z1 = q.get("z", 0.)
            if z1 > .05:
                m.hull([(*(path.at(s)[0][:2]+np.array([-path.at(s)[1][1], path.at(s)[1][0]])*k*x), path.at(s)[0][2]+z) for s in (a, b) for x in (R, R+.4) for z in (z0-.2, z1)])
    if mat == FIELD:                                         # grit and chips along the foot of both walls
        for k in range(round(path.L*7)):
            s, x = g.uniform(.1, path.L-.1), g.choice((-1, 1))*(R-abs(g.normal(.04, .16)))
            if any(q.get("kind") == "door" and abs(s-q["s"]) < q["w"]/2 for q, *_ in H):
                continue
            r_ = g.uniform(.015, .055)
            stones(m, [cuboid(tuple(np.asarray(fl(np.array(s), np.array(x))).reshape(3)-[0, 0, r_*.3]), (r_*2.2, r_*1.5, r_*1.2), g.uniform(0, 3))], STONE, g.uniform(.5, .9), .02, .008, g)
    if ribs:
        # a rib goes where nothing is cut in either wall: the free places are found first, then one is taken about every `rib` metres
        S = np.arange(.14, path.L-.13, .06)
        S = S[[not (any(a-.2 < s < b+.2 for a, b in fallen) or any(abs(s-q["s"]) < q["w"]/2+stout+.03 for q, *_ in H)) for s in S]]
        want = [v for v, on in zip(np.linspace(.14, path.L-.14, max(1, round(path.L/rib))+1), [ends[0], *[True]*(max(1, round(path.L/rib))-1), ends[1]]) if on]
        put = []
        for v in want:
            near = S[np.abs(S-v) < rib*.6]
            if len(near):
                v = float(near[np.argmin(np.abs(near-v))])
                if all(abs(v-o) > rib*.45 for o in put):
                    put.append(v)
        C = []
        for s in put:
            n = 2*max(1, round(wall/.42))+max(7, round(math.pi*R/.42)) | 1
            E2 = np.linspace(0, V, n+1)
            for a, b in zip(E2, E2[1:]):
                w2 = stout*g.uniform(.9, 1.12)
                lo = [f(s+u, v, .10) for u, v in ((-w2, a-.004), (w2, a-.004), (w2, b+.004), (-w2, b+.004))]
                hi = [f(s+u, v, -out*g.uniform(.85, 1.12)) for u, v in ((-w2, a-.004), (w2, a-.004), (w2, b+.004), (-w2, b+.004))]
                C.append(lo+hi)
        stones(m, C, STONE, tone(g, len(C), .74, .98), .025, .008, g, skip=(0,))
    if sill:
        k, z = max(1, round(path.L/.62)), sill[1]
        C = []
        for a, b in zip(np.linspace(0, path.L, k+1), np.linspace(0, path.L, k+1)[1:]):
            v0, v1 = (z-.15, z) if sill[0] == "l" else (V-z+.15, V-z)
            d = g.uniform(.15, .21)
            if any(q.get("kind") == "door" and abs((a+b)/2-q["s"]) < q["w"]/2+.3 for q, _, _, sd in H if sd == sill[0]):
                continue
            C.append([f(u, v, .06) for u, v in ((a+.005, v0), (b-.005, v0), (b-.005, v1), (a+.005, v1))]+[f(u, v, -d) for u, v in ((a+.005, v0), (b-.005, v0), (b-.005, v1), (a+.005, v1))])
        stones(m, C, STONE, tone(g, len(C), .76, .98), .022, .008, g, skip=(0,))
    for q, o0, o, side in H:
        kind = q.get("kind", "niche")
        dp = q.get("depth", .62)
        fb = lambda s, v, dp=dp: f(s, v, dp)
        reveal(m, STONE if kind == "window" else mat, o, f, fb, .92, foot=q.get("foot", q.get("z", 0.) > .05), inner=.68)
        if kind == "window":                                  # its sill: one worn slab through the wall's whole thickness, standing out into the way
            v = (lambda z: z) if side == "l" else (lambda z: V-z)
            zz, a0, a1 = q.get("z", 0.), q["s"]-q["w"]/2-.10, q["s"]+q["w"]/2+.10
            stones(m, [[f(a, v(z), d) for a, z in ((a0, zz-.14), (a1, zz-.14), (a1, zz+.02), (a0, zz+.02))]+[f(a, v(z), d) for d in (-.13,) for a, z in ((a0, zz-.14), (a1, zz-.14), (a1, zz+.02), (a0, zz+.02))] for d in (dp*.96,)], STONE, .92, .025, .006, g)
        if kind in ("niche", "grave", "opened"):               # a grave has its own frame: a sill and a lintel on two uprights, a hand proud of the rubble
            v = (lambda z: z) if side == "l" else (lambda z: V-z)
            z0, z1, s0, s1 = q.get("z", 0.), q.get("z", 0.)+q["h"], q["s"]-q["w"]/2, q["s"]+q["w"]/2
            bars = [(s0-.13, s1+.13, z0-.12, z0+.005, .13), (s0-.11, s0+.005, z0, z1, .08), (s1-.005, s1+.11, z0, z1, .08)]
            if q.get("square"):
                bars.append((s0-.13, s1+.13, z1-.005, z1+.12, .11))
            C = []
            for a0, a1, b0, b1, d in bars:                       # no bar is one stone: short blocks, each of its own length and its own stand
                long = a1-a0 > b1-b0
                n = max(1, round((a1-a0 if long else b1-b0)/.27))
                E_ = np.linspace(0, 1, n+1)
                E_[1:-1] += g.uniform(-.22, .22, n-1)/n
                for t0, t1 in zip(E_, E_[1:]):
                    c0, c1, e0, e1 = (a0+(a1-a0)*t0+.003, a0+(a1-a0)*t1-.003, b0, b1) if long else (a0-g.uniform(0, .03), a1+g.uniform(0, .03), b0+(b1-b0)*t0+.003, b0+(b1-b0)*t1-.003)
                    k_ = d*g.uniform(.72, 1.22)
                    C.append([f(a, v(z), .10) for a, z in ((c0, e0), (c1, e0), (c1, e1), (c0, e1))]+[f(a, v(z), -k_) for a, z in ((c0, e0), (c1, e0), (c1, e1), (c0, e1))])
            stones(m, C, STONE, tone(g, len(C), .70, .98), .026, .010, g)
        if q.get("frame", kind in ("door", "window")):
            surround(m, lambda s, v, d=0.: f(s, v, -d), o if side == "l" else o, *((.25, .030, .20, .17) if kind == "window" else (min(.34, .16+q["w"]*.14), .06, .12, .38)), g=g, jamb=.30, teeth=.03 if kind == "window" else .18)
        if q.get("day"):
            import ko_dress
            ko_dress.day(m, lambda s, v, side=side: fb(s, v if side == "l" else V-v), q["w"]*1.04, q["h"]*1.04, q["s"], q["z"])
            ko_dress.lattice(m, lambda s, v, side=side: f(s, v if side == "l" else V-v, dp*.5), q["w"], q["h"], q["s"], q["z"])
        if kind in ("niche", "grave", "opened"):
            skin(m, mat, Polygon(o), fb, 1., col=.72)
        p, yaw = path.frame(q["s"])
        nn = np.array([-math.sin(yaw), math.cos(yaw), 0])*(1 if side == "l" else -1)
        face = p+nn*(R-.02)
        if kind == "grave":
            d0, z0, z1 = q.get("sink", .10), q.get("z", 0.)-.015, q.get("z", 0.)+q["h"]+.015      # the slab lies in its opening as the opening lies: along the way's own slope
            v = (lambda z: z) if side == "l" else (lambda z: V-z)
            at4 = [(q["s"]+u*(q["w"]/2+.03), v(z)) for u, z in ((-1, z0), (1, z0), (1, z1), (-1, z1))]
            stones(m, [[f(a, b, d0+.10) for a, b in at4]+[f(a, b, d0) for a, b in at4]], STONE, .9*np.array([1, .99, .95]), .03, .008, g)
            mid = np.mean([np.asarray(f(a, b, d0)).reshape(3) for a, b in at4], 0)-nn*.022      # the middle of the flat slab, not of the curve behind it
            K.disc_cut(m, mid, -nn, min(q["h"]*.92, .72), q.get("cell", "hand"), col=1.05)
        if kind == "opened":
            t_ = np.array([math.cos(yaw), math.sin(yaw), 0])      # its slab lies along the wall's foot, broken in two, with what broke off it
            stones(m, [cuboid(face-nn*.33-t_*q["w"]*.21+[0, 0, -.02], (q["w"]*.52, .46, .10), yaw), cuboid(face-nn*.35+t_*q["w"]*.27+[0, 0, -.02], (q["w"]*.38, .44, .10), yaw+.05)], STONE, None, .025, .012, g)
            stones(m, [cuboid(face-nn*g.uniform(.2, .75)+t_*g.uniform(-.8, .8)*q["w"]*.6+[0, 0, -.03], tuple(g.uniform(.05, .13, 3)), g.uniform(0, 3)) for _ in range(9)], STONE, None, .02, .012, g)
    for s0, s1 in fallen:
        c, yaw = path.frame((s0+s1)/2)
        heap(m, c, R*1.05, .8, 34, g, (.2, .7))
        # the hollow the fall has left overhead, its rim tucked behind the vault that still stands
        P = np.array([[f(s, v, .03+(1.25+.3*wave(np.array([s, v, 0.]), .8, seed+3))*(math.sin(math.pi*i/6)*math.sin(math.pi*j/8))**.6) for j, v in enumerate(np.linspace(wall*.75, V-wall*.75, 9))] for i, s in enumerate(np.linspace(s0-.45, s1+.45, 7))])
        m.grid(ROCK, P, np.stack(np.broadcast_arrays(np.linspace(0, .5, 7)[:, None], np.linspace(0, .7, 9)[None]), -1), .55, flip=False)
        m.grid(ROCK, P, np.stack(np.broadcast_arrays(np.linspace(0, .5, 7)[:, None], np.linspace(0, .7, 9)[None]), -1), .55, back=True)
    return m, at


def shaft(r, h, holes=(), seed=0, ledge=0., mat=FIELD, wet=None, rings=4.5, moss=.4):
    """The wall of a round shaft looking in, its foot z = 0, with windows where a gallery passes behind it. A string of dressed stone every `rings` metres."""
    m, g = K.drum(r, h, .6, holes=holes, side="in", seed=seed, moss=moss, wet=wet, cap=False, foot=False, mat=mat), np.random.default_rng(seed)
    for z in np.arange(rings, h-.5, rings):
        k = round(math.tau*r/.6)
        C = [cuboid(((r-.03)*math.cos(a), (r-.03)*math.sin(a), z-.12), (.30, math.tau*r/k*.99, .22), a) for a in np.linspace(0, math.tau, k+1)[:-1] if not any(abs((math.degrees(a)-q["a"]+180) % 360-180) < math.degrees(q["w"]/2/r)+6 and q.get("z", 0)-.3 < z < q.get("z", 0)+q["h"]+.3 for q in holes)]
        stones(m, C, STONE, tone(g, len(C), .7, .95), .03, .012, g, skip=(4,))
    return m


def beds(m, path, w, wall, s0, s1, seed=0, dip=.30, keep=(), mat=ROCK, col=.66, tall=2.1, top=.30, rough=.24, wall_seed=0):
    """Broken beds of rock along both sides of a cut gallery: slabs that dip with the strata, each with its own face, edges sharp, steps and hollows between them. keep: (side, s0, s1) left bare for a niche or a mouth. 44 triangles a slab.
    rough, wall_seed: the gallery's own `rough` and `seed`, so that a slab stands out from the wall where the wall really is."""
    g, C, K_ = np.random.default_rng([abs(int(seed)), 5]), [], []
    R = w/2
    for side in (-1, 1):
        for k in range(-int((s1-s0)*dip/top)-2, int(tall/top)+int((s1-s0)*dip/top)+3):
            s, out = s0+g.uniform(-.4, 0), 0.
            while s < s1:
                L, h = g.uniform(.45, 1.25), top*g.uniform(.72, 1.02)
                z = k*top+(s+L/2-s0)*dip*side
                if g.random() < .80 and -.15 < z < tall and s+L < s1+.1 and not any(q == side and a-.1 < s+L and s < b+.1 for q, a, b in keep):
                    out = g.uniform(.07, .27)*(1. if z < wall else .7)
                    def at(q, v, d):
                        p, t = path.at(np.array(np.clip(q, 0, path.L))); x = R if v < wall else math.sqrt(max(R*R-(v-wall)**2, .05)); n = np.array([t[1], -t[0]])*side; x = x+rough*float(wave(np.array([[p[0]-n[0]*R, p[1]-n[1]*R, p[2]+v]], float), 1.7, wall_seed)[0])
                        return [*(np.asarray(p)[:2]+n*(x-d)), float(p[2])+v]
                    e, sl = L/2, dip*side
                    j = g.uniform(-.06, .06, 4)
                    f = lambda q, v, d: at(s+e+q, z+v+q*sl, d)
                    C.append([f(-e+j[0], -h/2, out+.02), f(e+j[1], -h/2, out-.01), f(e, -h/2, -.34), f(-e, -h/2, -.34), f(-e+j[2], h/2, out-.02-.05*g.random()), f(e+j[3], h/2, out-.03), f(e, h/2, -.34), f(-e, h/2, -.34)]); K_.append(g.uniform(.72, 1.15))
                s += L+g.uniform(.0, .10)
    stones(m, C, mat, np.array(K_)[:, None]*col*np.array([1., .95, .88]), .045, .030, g)
    return m


_FACES = {}


def _square(g):                                           # it breaks along its beds and joints: blocks with worn corners, not pebbles
    D = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1), (.7, .7, 0), (-.7, .7, 0), (0, .7, .7), (0, .7, -.7)], float)+g.normal(0, .13, (10, 3))
    return D/np.linalg.norm(D, axis=1, keepdims=True), np.r_[g.uniform(.84, 1.04, 6), g.uniform(1.0, 1.22, 4)]
def _face(k, tris=1500):
    if k not in _FACES:
        g = np.random.default_rng(k+70); L = [((0, -.42, .95), (1.75, .44, 1.75))]
        for j in range(9): L.append(((-1.25+.5*(j % 6)+g.uniform(-.2, .2), -.20, .1+.62*(j*7 % 4)+g.uniform(-.1, .1)), (g.uniform(.34, .70), g.uniform(.22, .44), g.uniform(.20, .36))))
        from lite import rock
        q = rock.carve(k+310, L, tris, worn=.10, beds=(.34, .085, (.30, .04)), joints=[((1, .2, .25), g.uniform(-.9, .9), .03, .16), ((1, -.2, -.3), g.uniform(-.9, .9), .025, .12)], rough=.05, moss=0., depth=.30, grid=84, planes=_square)
        _FACES[k] = [np.concatenate([np.asarray(c[i]) for v in q.parts.values() for c in v]) for i in (0, 2, 3)]
    return _FACES[k]


def rocky(m, f, s0, s1, rows=(0.,), seed=0, holes=(), mat=ROCK, col=.74, long=2.3, flip=False, tint=None, inset=.03):
    """The same carved lengths laid on any face f(s, v, d), d metres out of the room: a cavern's wall, a cave behind a house. rows: the height each row of lengths stands at. holes: shapely outlines left open. inset: metres it is set back, where things stand against it. flip: f looks out of the room as s and v run."""
    from shapely import contains_xy
    g = np.random.default_rng([abs(int(seed)), 19])
    for r_, v0 in enumerate(rows):
        for n_, s in enumerate(np.arange(s0+long*(.45+.5*(r_ % 2)), s1+long*.2, long)):
            P, C, N = _face(int(g.integers(5))); turn_ = -1. if g.random() < .5 else 1.
            q, v, y = s+P[..., 0]*turn_, v0+P[..., 2], P[..., 1]
            ok = (N[..., 1].mean(1) > -.25) & (y.max(1) > -.34) & (q.min(1) > s0-.3) & (q.max(1) < s1+.3) & (v.max(1) > .0)
            for h in holes: ok &= ~contains_xy(h.buffer(.12), q, v).any(1)
            if not ok.any(): continue
            q, v, y, P0, c0, n0 = q[ok], np.maximum(v[ok], -.2), y[ok], P[ok], C[ok], N[ok]
            at = lambda a, b, d=0.: np.asarray(f(a.ravel(), b.ravel(), np.broadcast_to(d, a.shape).ravel())).reshape(*a.shape, 3)
            W = at(q, v, inset-.06-y); ts, tv = at(q+.04, v)-at(q-.04, v), at(q, v+.04)-at(q, v-.04); ts /= np.maximum(np.linalg.norm(ts, axis=-1, keepdims=True), 1e-9); tv /= np.maximum(np.linalg.norm(tv, axis=-1, keepdims=True), 1e-9); out = np.cross(ts, tv)*(-1. if flip else 1.)
            NW = ts*(n0[..., 0]*turn_)[..., None]+tv*n0[..., 2:]+out*n0[..., 1:2]; NW /= np.maximum(np.linalg.norm(NW, axis=-1, keepdims=True), 1e-9)
            k = np.abs(np.cross(P0[:, 1]-P0[:, 0], P0[:, 2]-P0[:, 0])).argmax(1)[:, None, None]
            uv = np.stack([np.take_along_axis(P0, np.array([1, 0, 0])[k].repeat(3, 1), 2)[..., 0], np.take_along_axis(P0, np.array([2, 2, 1])[k].repeat(3, 1), 2)[..., 0]], -1)/2.6+[.37*n_+.5*r_, .21*n_]
            lum = c0.mean(-1, keepdims=True); lum = np.clip(.30+.70*lum/max(float(np.percentile(lum, 85)), 1e-6), .22, 1.); c = lum*col*np.array([1., .97, .92])*(1+.12*wave(W, 1.3, 7))[..., None]
            if tint is not None: c = c*np.asarray(tint(W.reshape(-1, 3), q.ravel(), v.ravel())).reshape(*q.shape, -1)
            e = np.einsum("ij,ij->i", np.cross(W[:, 1]-W[:, 0], W[:, 2]-W[:, 0]), NW.mean(1))
            if np.median(e) < 0: W, uv, c, NW = W[:, ::-1], uv[:, ::-1], c[:, ::-1], NW[:, ::-1]
            m.tris(mat, W, uv, np.clip(c, 0, 1), NW)
    return m


def rockface(m, path, w, wall, s0, s1, seed=0, keep=(), mat=ROCK, col=.74, rough=.24, wall_seed=0, long=2.3, tris=1500):
    """The sides of a cut gallery as the picks left them: lengths of bedded rock carved as solids (lite/rock.py), split along joints, and bent to the gallery. One of five carved lengths after another, turned about so that none is known again.
    keep: (side, s0, s1) left bare for a niche or a mouth. rough, wall_seed: the gallery's own. 650 triangles a metre of wall."""
    face = _face
    R, g = w/2, np.random.default_rng([abs(int(seed)), 15])
    for side in (-1, 1):
        for n_, s in enumerate(np.arange(s0+long*.45, s1, long)):
            P, C, N = face((n_*2+(side > 0)+seed) % 5); turn_ = -1. if g.random() < .5 else 1.
            x, y, z = P[..., 0]*turn_, P[..., 1], P[..., 2]; q = s+x
            t_ok = (N[..., 1].mean(1) > -.25) & (y.max(1) > -.34) & (z.max(1) > -.25) & (q.min(1) > s0-.2) & (q.max(1) < s1+.2)
            for d_, a, b in keep:
                if d_ == side: t_ok &= ~((q.max(1) > a-.05) & (q.min(1) < b+.05))
            if not t_ok.any(): continue
            x, y, z, q, c0, P0 = x[t_ok], y[t_ok], z[t_ok], q[t_ok], C[t_ok], P[t_ok]
            p, t = path.at(np.clip(q, 0, path.L)); p = np.asarray(p); t = np.asarray(t); nrm = np.stack([t[..., 1], -t[..., 0]], -1)*side
            X = np.where(z < wall, R, np.sqrt(np.maximum(R*R-np.maximum(z-wall, 0)**2, .05))); X = X+rough*wave(np.stack([p[..., 0]-nrm[..., 0]*R, p[..., 1]-nrm[..., 1]*R, p[..., 2]+z], -1), 1.7, wall_seed)
            W = np.concatenate([p[..., :2]+nrm*(X-y-.04)[..., None], (p[..., 2]+z)[..., None]], -1)
            e = np.cross(W[:, 1]-W[:, 0], W[:, 2]-W[:, 0]); mid = nrm.mean(1); inward = -(e[:, 0]*mid[:, 0]+e[:, 1]*mid[:, 1]); NP = np.einsum("ijk->ijk", N[t_ok]); flip = bool(np.median(inward) < 0)
            NW = np.concatenate([(t[..., :2]*(NP[..., 0]*turn_)[..., None]-nrm*NP[..., 1][..., None]), NP[..., 2:]], -1); NW = NW/np.maximum(np.linalg.norm(NW, axis=-1, keepdims=True), 1e-9)
            k = np.abs(np.cross(P0[:, 1]-P0[:, 0], P0[:, 2]-P0[:, 0])).argmax(1)[:, None, None]
            uv = np.stack([np.take_along_axis(P0, np.array([1, 0, 0])[k].repeat(3, 1), 2)[..., 0], np.take_along_axis(P0, np.array([2, 2, 1])[k].repeat(3, 1), 2)[..., 0]], -1)/2.6+[.37*n_+.5*(side > 0), .21*n_]
            lum = c0.mean(-1, keepdims=True); lum = np.clip(.30+.70*lum/max(float(np.percentile(lum, 85)), 1e-6), .22, 1.); C_ = np.clip(lum*col*np.array([1., .95, .88])*(1+.12*wave(W, 1.3, 7))[..., None], 0, 1)
            if flip: W, uv, C_, NW = W[:, ::-1], uv[:, ::-1], C_[:, ::-1], NW[:, ::-1]
            m.tris(mat, W, uv, C_, NW)
    return m


def cavern(r, h, holes=(), seed=0, wild=.9, beads=0, low=2.6, mat=ROCK, floor=ROCK, seg=30, eye=0.):
    """A round cavern: living rock from the floor over to the crown, `wild` metres in and out. holes as for a drum (a, w, h). beads: glass set in its lower wall.
    eye: a hole of that radius at the crown, where day comes in. low: how high its wall stands before it bends over."""
    m, g = Mesh(), np.random.default_rng(seed)
    q = np.linspace(0, math.pi/2, 40)
    prof = np.concatenate([[(r, 0.)], np.stack([r*np.cos(q)**.9, low+(h-low)*np.sin(q)], 1)])
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(prof, axis=0), axis=1))]
    V = L[-1]
    seam = (holes[0]["a"]+17)*math.pi/180 if holes else 0.
    def f(s, v, d=0.):
        s, v = np.asarray(s, float), np.asarray(v, float)
        a = s/r+seam
        x, z = np.interp(v, L, prof[:, 0]), np.interp(v, L, prof[:, 1])
        c = np.stack([np.cos(a)*r, np.sin(a)*r, z*1.6], -1)
        near = np.ones(s.shape)
        for q_ in holes:
            b = (math.radians(q_["a"])-seam) % math.tau
            near = np.minimum(near, np.clip((np.abs((s/r-b+math.pi) % math.tau-math.pi)*r-q_["w"]*.8)/2.2, 0, 1)+np.clip((v-q_["h"]*1.3)/2, 0, 1))
        w = wave(c, 1.5, seed+1)
        e = wild*(.62*wave(c, 3.8, seed)+.34*np.sign(w)*np.abs(w)**.5)*np.clip(near, 0, 1)*np.clip(1.15-v/V*.55, .4, 1)+d
        k = (x+e*np.clip(x/2.5, 0, 1))
        return np.stack([np.cos(a)*k, np.sin(a)*k, z+e*.5*np.clip((v-low)/3, 0, 1)], -1)
    top = V if not eye else float(np.interp(-eye, -prof[:, 0], L))
    region = box(0, -.15, math.tau*r, top)
    O = []
    for q_ in holes:
        o = arch(((math.radians(q_["a"])-seam) % math.tau)*r, q_.get("z", 0), q_["w"], q_["h"], 8, q_.get("square", False))
        if q_.get("z", 0) <= 0:
            o[:2, 1] = -.15
        region = region-Polygon(o)
        O.append((q_, o))
    def shade(P, s, v):
        c = .62+.30*np.clip(P[:, 2]/1.5, 0, 1)*np.clip(1.3-P[:, 2]/h, 0, 1)
        c = c*(1+.22*wave(P, 1.6, seed+2))
        return np.stack([c*.98, c, c*.97], 1)
    skin(m, mat, region, f, flip=True, tint=shade, xs=np.linspace(0, math.tau*r, max(seg, round(math.tau*r/1.5))+1), zs=np.r_[-.15, np.linspace(.6, top, max(6, round(top/1.5)))], level=.72, grain=.55, near="far", slabs=math.tau*r/max(1, round(math.tau*r/9.)))
    for q_, o in O:
        reveal(m, mat, o, f, lambda s, v: f(s, v, q_.get("depth", .7)), .8, inner=.5)
        surround(m, lambda s, v, d=0.: f(s, v, -d), o, .34, .10, .16, .42, g=g)
    if mat == ROCK:
        rocky(m, f, 0, math.tau*r, (0., 2.1, 4.3) if h > 6 else (0.,), seed+5, [Polygon(o).buffer(.30) for _, o in O], col=.84, flip=True, tint=lambda P, s, v: np.clip(shade(P, s, v)*1.25, 0, 1))
    if beads:
        K.bead_on(m, (mat,), beads, seed, (.026, .048), lambda P, N: (P[:, 2] > 1.) & (P[:, 2] < 3.7) & (wave(P, 1.5, seed+9) > .12), .2)      # in drifts, as stars lie
    for a in np.linspace(0, math.tau, 25)[:-1]:
        b = a+math.tau/24
        am = math.degrees((a+b)/2)
        if any(abs((am-q_["a"]+180) % 360-180) < math.degrees(q_["w"]/2/r)+5 for q_ in holes):
            continue
        p, s = f(((np.array([a, b])-seam) % math.tau)*r, np.array([1.2, 1.2])), .5
        m.hull([(*(v[:2]*k), z) for v in p for k in (1., 1.09) for z in (-.3, low+1.)])
    return m


def cavefloor(r, seed=0, pool=None, mat=ROCK, high=.0, rough=.015, slabs=0.):
    """A cave's floor: uneven, rising a little to the wall. pool: (x, y, r, depth), a hollow that holds water at z = -.12.
    slabs: the size of the beds the floor has split into, each with its own level and deep cracks between; they end in a broken edge at the pool."""
    m = Mesh()
    n = 16
    X, Y = np.meshgrid(np.linspace(-r*1.24, r*1.24, 2*n+1), np.linspace(-r*1.24, r*1.24, 2*n+1))
    Z = rough*wave(np.stack([X, Y, 0*X], -1), 1.7, seed)+high*np.clip((np.hypot(X, Y)-r*.6)/(r*.4), 0, 1)
    if pool:
        Z = Z-pool[3]*np.clip(1.25-(np.hypot(X-pool[0], Y-pool[1])/pool[2])**2, 0, 1)
    ok = np.hypot(X, Y) < r*1.25
    if slabs:
        g, k = np.random.default_rng([abs(int(seed)), 9]), int(r*1.06/slabs)+1
        q = np.stack(np.meshgrid(np.arange(-k, k+1)*slabs, np.arange(-k, k+1)*slabs*.74, indexing="ij"), -1); q = q+g.uniform(-.27, .27, q.shape)*[slabs, slabs*.74]; q[..., 0] += .5*q[..., 1]*.35
        lip = lambda v: v if not pool or np.hypot(*(v-pool[:2])) > pool[2]*1.03 else np.array(pool[:2])+(v-pool[:2])/max(np.hypot(*(v-pool[:2])), .01)*pool[2]*(1.03+.05*math.sin(7*math.atan2(v[1]-pool[1], v[0]-pool[0])))
        C = []
        for i in range(2*k):
            for j in range(2*k):
                c4 = np.array([q[i, j], q[i+1, j], q[i+1, j+1], q[i, j+1]]); c0 = c4.mean(0)
                if np.hypot(*c0) > r*1.05 or pool and np.hypot(*(c0-pool[:2])) < pool[2]*1.0: continue
                c4 = np.array([lip(v) for v in c4]); c0 = c4.mean(0); e = c4-c0; c4 = c0+e*(1-.030/np.maximum(np.hypot(*e.T), .1))[:, None]
                t, w = g.uniform(-.015, .035), g.uniform(-.014, .014, 2)
                C.append([[*v, -.36] for v in c4]+[[*v, t+float(w @ np.sign(v-c0))] for v in c4])
        stones(m, C, mat, .66*g.uniform(.80, 1.16, len(C))[:, None]*np.array([1., .97, .92]), .030, .010, g)
    P = np.stack([X, Y, Z-.085*bool(slabs)], -1)
    c = np.clip(.62+.12*wave(P, 2., seed+1)+.2*(Z > -.1), .2, .9)
    m.grid(mat, P, P[..., :2]/4., c)
    for i in range(0, 2*n, 4):
        for j in range(0, 2*n, 4):
            if ok[i+2, j+2]:
                m.hull([(X[a, b], Y[a, b], Z[a, b]+d) for a in (i, i+2, i+4) for b in (j, j+2, j+4) for d in (-.4, 0)])
    return m


def joint(w, h, seed=0, wall_r=None):
    """Where Kothringi fieldstone was built round an older white wall and has split: a ragged gap framed by broken stones, .55 thick, with nothing behind it.
    The older people's own piece is set 0.6 behind. Straight, along x, its face toward -y. Gives (mesh, the gap's outline)."""
    g = np.random.default_rng(seed)
    A = np.linspace(0, math.tau, 13)[:-1]
    o = np.stack([w*.30*np.cos(A)*g.uniform(.7, 1.2, 12), h*.44+h*.36*np.sin(A)*g.uniform(.75, 1.15, 12)], 1)
    m = Mesh()
    f = lambda x, z, d=0.: np.stack(np.broadcast_arrays(np.asarray(x, float), -np.asarray(d, float)+.045*wave(np.stack(np.broadcast_arrays(np.asarray(x, float), 0., np.asarray(z, float)), -1), 1., seed), np.asarray(z, float)), -1)
    skin(m, FIELD, box(-w/2, 0, w/2, h)-Polygon(o), f, .8, tint=lambda P, s, z: .74+.24*np.clip(z/.7, 0, 1)+.08*wave(P, 1.8, seed), proud=.9, seed=seed)
    reveal(m, FIELD, o, f, lambda x, z: f(x, z, -.55), .8, foot=True, inner=.55)
    C = []
    for i in range(12):
        a, b = o[i], o[(i+1) % 12]
        c = (a+b)/2
        C.append(cuboid((c[0]*1.05, .04, c[1]*1.0-.12), (np.linalg.norm(b-a)*.8, .5, g.uniform(.2, .34)), g.uniform(-.15, .15)))
    stones(m, C, STONE, tone(g, 12, .7, .98), .05, .03, g)
    heap(m, (0, -.7, 0), w*.4, .25, 14, g, (.16, .42))
    m.solid((0, .3, h/2), (w, .55, h))
    return m, o


def claywall(w, h, seed=0, broken=True):
    """A wall of clay smoothed by hand with the palms of those who built it, along x, its face toward -y; broken: a hole a person can climb through."""
    m, g = Mesh(), np.random.default_rng(seed)
    f = lambda x, z, d=0.: np.stack(np.broadcast_arrays(np.asarray(x, float), -np.asarray(d, float)+.05*wave(np.stack(np.broadcast_arrays(np.asarray(x, float), 0., np.asarray(z, float)), -1), .8, seed), np.asarray(z, float)), -1)
    A = np.linspace(0, math.tau, 12)[:-1]
    region = Polygon(arch(0, 0, w, h, 10))
    o = np.stack([w*.12+w*.24*np.cos(A)*g.uniform(.8, 1.2, 11), h*.36+h*.32*np.sin(A)*g.uniform(.8, 1.2, 11)], 1)
    fb = lambda x, z: f(x, z, -.34)
    for q, fl in ((f, False), (fb, True)):
        skin(m, CLAY, region-Polygon(o) if broken else region, q, .5, flip=fl, tint=lambda P, s, z: np.outer(.70+.10*wave(P, .7, seed+1), (.92, .74, .56)))
    if broken:
        reveal(m, CLAY, o, f, fb, np.array(.55), foot=True, inner=.4)
        heap(m, (w*.12, -.5, 0), .8, .22, 12, g, (.12, .36), mat=CLAY, col=(.6, .47, .35))
    n = round(w*h*2.2)
    for i in range(n):
        x, z = g.uniform(-w*.42, w*.42), g.uniform(.7, h*.72)
        if Polygon(o).buffer(.14).contains(__import__("shapely").Point(x, z)) and broken:
            continue
        p = f(np.array(x), np.array(z), .040)
        c, up = g.uniform(.17, .22), g.uniform(-.5, .5)
        palm(m, p, c, up, g)
    m.solid((-w*.36, .17, h/2), (w*.28, .34, h)) if broken else m.solid((0, .17, h/2), (w, .34, h))
    if broken:
        m.solid((w*.44, .17, h/2), (w*.12, .34, h))
        m.solid((w*.12, .17, .2), (w*.5, .34, .24))
    return m


def palm(m, p, size, lean, g):
    """One hand's print, pressed dark into clay: a palm and five fingers of thin pads."""
    c, s = math.cos(lean), math.sin(lean)
    def pad(cx, cz, rx, rz, a=0.):
        q = [(cx+rx*math.cos(t)*math.cos(a)-rz*math.sin(t)*math.sin(a), cz+rx*math.cos(t)*math.sin(a)+rz*math.sin(t)*math.cos(a)) for t in np.linspace(0, math.tau, 8)[:-1]]
        P = [p+np.array([(x*c-z*s)*size, 0, (x*s+z*c)*size]) for x, z in q]
        m.poly(CLAY, P, None, np.array([.34, .24, .17])*g.uniform(.8, 1.2))
    k = 1 if g.random() < .5 else -1
    pad(0, 0, .26, .27)
    for x, z, a, L in ((-.20, .40, .22, .17), (-.07, .47, .07, .20), (.07, .46, -.07, .19), (.20, .38, -.22, .15), (.34, .05, -.95, .16)):
        pad(k*x, z, .055, L, k*a)
