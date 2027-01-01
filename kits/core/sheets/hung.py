"""What hangs from a beam to dry, painted and cut out: whole fish, split fish, a joint in its net, bunches of herbs, flowers and seed heads. One sheet of 2048 for a metre.

    colour, height, shine, metres, alpha = hung.hung(hung.Hung())        # LOOKS: cutout=True, two=True, gloss=30, spec=.25
    hung.fish(m, 'MyHung', at, .42, yaw, which=0)                          # hung by its tail; a body with its fins, 70 triangles
    hung.split(m, 'MyHung', at, .42, yaw)                                  # opened flat, 24 triangles
    hung.bunch(m, 'MyHung', at, .5, seed, which=0)                         # herbs head down: bent cards through one another, 48 triangles
    hung.sprig(m, 'MyHung', at, .5, seed, which=2)                         # the same leaves growing from the ground, for a garden
    hung.joint(m, 'MyHung', at, .5, seed)                                  # a smoked joint in its net, 112 triangles

Cells are .25 m by .5 m, head down, the cord at the top. Modelled leaf by leaf a bunch reads as strips, and a fish toned by the vertex as a lozenge: the scales, the fins and
the leaves' ribs have to be on the sheet. Make each into a small model of its own to be harvested (docs/kits.md, what a player can take).
"""
import math
from dataclasses import dataclass

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from .field import ease, mix, noise
from .masonry import lin

CELL = dict(fish0=0, fish1=1, split=2, joint=3, leaf=4, flower=5, broad=6, seed=7)
Z = np.array([0, 0, 1.])


@dataclass(frozen=True)
class Hung:
    silver: tuple = (146, 150, 146)
    back: tuple = (70, 78, 78)
    brown: tuple = (150, 112, 66)
    flesh: tuple = (150, 94, 64)
    meat: tuple = (118, 58, 40)
    leaf: tuple = (92, 104, 58)
    dry: tuple = (142, 124, 76)
    flower: tuple = (112, 78, 116)
    seed: int = 1
    fine: bool = False            # fish shaded by fields: slim, soft from back to belly, scales that are felt and not counted, a small eye. Drawn by polygons a fish is a toy from a pace away
    slim: float = .74             # and its girth then, of the other's


def box(name):
    k = CELL[name]
    return (k % 4)/4+.004, 1-k//4/2-.004, (k % 4+1)/4-.004, 1-(k//4+1)/2+.004          # v runs up, the picture down


class _Pen:
    """A cell in shares of its width, x -.5 to .5, y 0 at the top to 2: colour, height, cut."""
    def __init__(s, w, g, ground):
        s.w, s.g = w, g
        s.C, s.H, s.A = Image.new("RGB", (w, 2*w), ground), Image.new("L", (w, 2*w), 0), Image.new("L", (w, 2*w), 0)
        s.d = [ImageDraw.Draw(q) for q in (s.C, s.H, s.A)]

    def xy(s, P): return [((x+.5)*s.w, y*s.w) for x, y in P]

    def poly(s, P, c, h=120, cut=True):
        P = s.xy(P)
        s.d[0].polygon(P, fill=tuple(int(min(255, max(0, q))) for q in c)), s.d[1].polygon(P, fill=int(h))
        if cut:
            s.d[2].polygon(P, fill=255)

    def line(s, P, r, c, h=120, cut=True):
        P, w = s.xy(P), max(1, round(2*r*s.w))
        s.d[0].line(P, fill=tuple(int(min(255, max(0, q))) for q in c), width=w, joint="curve"), s.d[1].line(P, fill=int(h), width=w, joint="curve")
        if cut:
            s.d[2].line(P, fill=255, width=w, joint="curve")


A = lambda c, k=1.: np.asarray(c, float)*k


def _belly(t): return .30*np.sin(np.pi*np.clip(t, 0, 1)**.80)**.72*(1-.30*t)+.012


def _fish(p, L, kind):
    """Tail at the top, nose at the bottom; its back to the left."""
    g = p.g
    y0, y1 = .34, 1.88
    a, b, back = (A(L.silver), A(L.back), A(L.back, .7)) if kind == 0 else (A(L.brown), A(L.brown, .52), A(L.brown, .36))
    fin = back*1.1
    T = np.linspace(0, 1, 60)
    at = lambda x, t: (x*_belly(1-t)*1.0, y0+(y1-y0)*t)
    for s in (-1, 1):                                         # the tail's two blades, with rays
        P = [(0, y0+.10), (s*.05, y0+.02), (s*.26, y0-.24), (s*.20, y0-.26), (s*.07, y0-.13), (0, y0-.09)]
        p.poly(P, fin, 60)
        for k in np.linspace(.15, .95, 8):
            p.line([(s*.02, y0+.05), (s*(.05+.18*k), y0-.10-.14*k)], .004, fin*(1.5 if int(k*20) % 2 else .6), 90, cut=False)
    for side, t0, t1, out in ((-1, .30, .62, .15), (1, .22, .36, .11), (1, .60, .72, .13), (-1, .14, .22, .07)):          # fins on back and belly
        e = [at(side*.92, t) for t in np.linspace(t0, t1, 8)]
        o = [(x+side*out*(1-abs(2*k-1)**3)*(1-.55*k), y-.07) for k, (x, y) in zip(np.linspace(0, 1, 8), e)]
        p.poly([*e, *o[::-1]], fin, 50)
        for (x, y), (u, v) in zip(e, o):
            p.line([(x, y), (u, v)], .004, fin*1.6, 90, cut=False)
    p.poly([*[at(-1, t) for t in T], *[at(1, t) for t in T[::-1]]], a, 130)
    n = 46
    for i in range(n):                                        # scales in rows, each with a dark root and a light lip
        t = .05+.72*i/n
        w = _belly(1-t)
        for j in range(-9, 10):
            x = (j+.5*(i % 2))/9.5
            if abs(x) > .96:
                continue
            k = ease(np.array(x), -.95, .35)
            c = back*(1-k)+a*k if k < .55 else a*(.9+.35*k)
            c = c*g.uniform(.86, 1.12)
            q = [(x*w+w/9.5*.62*math.cos(r), y0+(y1-y0)*t+.022*math.sin(r)) for r in np.linspace(0, math.tau, 9)[:-1]]
            p.poly(q, c*.62, 110, cut=False), p.poly([(u, v-.006) for u, v in q], c, 160, cut=False)
    if kind:
        for t in np.linspace(.12, .72, 8):                    # bars on its side
            p.poly([at(-.95, t), at(-.95, t+.035), at(.15, t+.055), at(.35, t+.03), at(.1, t+.01)], b*.8, 150, cut=False)
    p.poly([at(-.98, .79), *[at(-1, t) for t in np.linspace(.80, 1, 12)], *[at(1, t) for t in np.linspace(1, .80, 12)], at(.98, .79), at(.5, .765), at(-.3, .775)], a*.86, 165, cut=False)          # the head
    p.line([at(-.98, .785), at(-.4, .765), at(.3, .762), at(.72, .80), at(.98, .83)], .010, back*.5, 40, cut=False)
    p.line([at(-.6, .80), at(0, .785), at(.55, .815)], .006, back*.7, 70, cut=False)
    x, y = at(-.30, .895)
    for r, c, h in ((.046, back*.5, 90), (.036, A((196, 180, 120)), 190), (.018, A((16, 14, 14)), 210)):
        p.poly([(x+r*math.cos(q), y+r*math.sin(q)) for q in np.linspace(0, math.tau, 15)[:-1]], c, h, cut=False)
    p.line([at(.2, .995), at(.45, .955), at(.62, .93)], .008, back*.35, 30, cut=False)
    x, y = at(.30, .70)                                       # the fin at its side
    p.poly([(x, y), (x+.05, y-.02), (x+.075, y-.19), (x+.02, y-.20), (x-.02, y-.10)], fin*1.2, 200, cut=False)
    p.line([at(-.05, t) for t in np.linspace(.04, .76, 14)], .004, back*.6, 80, cut=False)


def _fine(w, L, kind):
    """A fish as light finds it: (colour 0..255, height 0..255, cut 0..1), w by 2w. Its back to the left, tail up, like _fish."""
    f = lambda k, lo, hi, b=1.1, **q: noise(L.seed*100+40+10*kind+k, lo, hi, b, shape=(2*w, 2*w), **q)[:, :w]
    Y, X = (np.mgrid[0:2*w, 0:w]+.5)/w
    X = X-.5-.018*np.sin(Y*2.1+kind)
    y0, y1 = .34, 1.88
    t = (Y-y0)/(y1-y0)
    b = np.maximum(_belly(1-np.clip(t, 0, 1))*L.slim, .004)
    s = X/b
    body = (np.abs(s) < 1) & (t > -.02) & (t < 1)
    side, back, pale = (A(L.silver), A(L.back, .72), A(L.silver, 1.22)) if kind == 0 else (A(L.brown, .92), A(L.brown, .34), A(L.brown, 1.25)*(1, .88, .70))
    k = ease(s+.10*f(1, 2, 20), -.95, .05)
    C = mix(np.broadcast_to(back, (2*w, w, 3)), side, k)
    C = mix(C, pale, .75*ease(s+.06*f(2, 4, 40), .25, .95))
    row, col = t*46, s*6.5*np.clip(b/.2, .5, 1.2)                     # scales: a lattice of arcs, lost toward the belly and the tail
    col = col+.5*(np.floor(row) % 2)
    u, v = row % 1, (col % 1)-.5
    arc = np.exp(-((u-.25-1.9*v*v)/.16)**2)
    on = ease(t, .04, .12)*(1-ease(t, .70, .76))*(1-.5*ease(s, .3, 1))
    C = C*(1+(.10*(u-.5)-.15*arc)*on)[..., None]*(1+.10*f(3, 20, 200, .8)+.10*f(4, 2, 12))[..., None]
    if kind:
        C = mix(C, A(L.brown, .30), .55*ease(f(5, 3, 26, 1.2), .3, 1.6)) # smoke settles in patches
    else:
        C = mix(C, A(L.back), .30*ease(f(5, 6, 40, 1.), .9, 2.)*(s < .2))
    C = C*(1-.20*np.exp(-((s+.12+.05*np.sin(t*7))/.025)**2)*on)[..., None] # the line along its side
    gill = np.exp(-((t-.775-.030*(1-np.clip(s, -1, 1)**2)*1.2)/.0065)**2)*(np.abs(s) < .92)
    lid = np.exp(-((t-.830-.016*(1-np.clip(s, -1, 1)**2))/.006)**2)*(np.abs(s) < .7)*.5
    head = ease(t, .775, .80)
    C = mix(C, C.mean(-1, keepdims=True)*.35+C*.55, .5*head)
    C = C*(1-.72*gill-.35*lid)[..., None]
    ex, ey = -.26*_belly(1-.905)*L.slim/.2*.5, y0+(y1-y0)*.905
    e = np.hypot(X-ex, Y-ey)
    C = mix(C, A(L.back, .5), .8*(1-ease(e, .024, .034)))
    C = mix(C, A((168, 158, 120)) if kind == 0 else A((120, 96, 60)), 1-ease(e, .016, .021))
    C = mix(C, A((14, 12, 12)), 1-ease(e, .009, .012))
    C = C*(1-.75*np.exp(-((X-.25*b-(t-.985)*.5)/.006)**2)*ease(t, .955, .965)*(s > -.2))[..., None]
    H = np.where(body, 90+120*np.sqrt(np.clip(1-s*s, 0, 1))-30*arc*on-60*gill, 0.)
    M = body.astype("f4")
    rays = lambda q: .72+.45*(np.sin(q) > .2)
    fin = A(L.back, .95) if kind == 0 else A(L.brown, .55)
    # the tail: two blades out of its wrist, frayed
    r, a = (y0+.06-Y)/.34, np.abs(X)/np.maximum((y0+.10-Y)*.72, .01)
    tail = (Y < y0+.06) & (a < 1+.06*f(6, 20, 90)) & (r < .30+.72*np.clip(a, 0, 1)**1.3+.05*f(7, 30, 160))
    for out, where, q in ((-1, (.34, .60, .085), 0), (1, (.24, .36, .060), 1), (1, (.66, .76, .07), 2)):          # fins on back and belly, leaning to the tail
        t0, t1, high = where
        z = np.clip((t-t0+.35*(np.abs(X)-b)/(y1-y0)*2)/(t1-t0), 0, 1)
        over = (np.abs(X)-b)/high
        edge = np.sin(np.pi*np.clip(z, .0, 1)**.7)**.6*(.9+.10*f(8+q, 30, 140))
        on_ = (np.sign(X) == out) & (z > 0) & (z < 1) & (over > -.1) & (over < edge) & ~body
        C = np.where(on_[..., None], fin*rays(z*60)[..., None]*(.7+.5*np.clip(over, 0, 1))[..., None], C)
        H, M = np.where(on_, 60+40*(rays(z*60) > 1), H), np.maximum(M, on_)
    C = np.where((tail & ~body)[..., None], fin*rays(np.arctan2(X, y0+.12-Y)*48)[..., None]*(.75+.4*np.clip(r, 0, 1))[..., None], C)
    H, M = np.where(tail & ~body, 70., H), np.maximum(M, tail)
    px, py = X-.10*b/.2, (Y-(y0+(y1-y0)*.735))                       # the fin at its side, laid back
    fan = (py < .01) & (py > -.17) & (np.abs(px+py*.25) < .006-py*.22)
    C = np.where(fan[..., None], C*.25+fin*.98*rays(px/np.minimum(py-.01, -.01)*40)[..., None], C)
    H = H+22*fan
    return C.clip(0, 255), H.clip(0, 255), M


def _split(p, L):
    g, f = p.g, A(L.flesh)
    y0, y1 = .30, 1.90
    for s in (-1, 1):
        p.poly([(0, y0+.10), (s*.05, y0), (s*.24, y0-.22), (s*.17, y0-.24), (s*.05, y0-.10), (0, y0-.06)], A(L.brown, .55), 60)
    W = lambda t: .43*np.sin(np.pi*np.clip(t, 0, 1))**.62*(1-.12*t)+.03
    T = np.linspace(0, 1, 70)
    rag = [1+.03*math.sin(t*41)+.03*g.normal() for t in T]
    edge = [(-W(t)*r, y0+(y1-y0)*t) for t, r in zip(T, rag)], [(W(t)*r, y0+(y1-y0)*t) for t, r in zip(T, rag)]
    p.poly([*edge[0], *edge[1][::-1]], A(L.brown, .62), 90)
    p.poly([*[(x*.93, y) for x, y in edge[0]], *[(x*.93, y) for x, y in edge[1][::-1]]], f, 130, cut=False)
    for t in np.linspace(.03, .95, 44):                       # the flesh parts in curved flakes along every bone
        for s in (-1, 1):
            w = W(t)*.90
            c = f*g.uniform(.66, 1.22)
            q = [(s*w*k, y0+(y1-y0)*(t+.055*k-.02*k*k)) for k in np.linspace(.05, 1, 8)]
            p.line(q, .011, c, 170, cut=False), p.line([(x, y+.013) for x, y in q], .003, f*.62, 90, cut=False)
    for t in np.linspace(.10, .72, 17):                       # ribs
        for s in (-1, 1):
            p.line([(0, y0+(y1-y0)*t), (s*W(t)*.34, y0+(y1-y0)*(t+.035)), (s*W(t)*.52, y0+(y1-y0)*(t+.052))], .0045, (190, 150, 108), 200, cut=False)
    p.line([(0, y0+(y1-y0)*t) for t in np.linspace(.0, .96, 20)], .014, (206, 170, 126), 230, cut=False)
    p.line([(.012, y0+(y1-y0)*t) for t in np.linspace(.0, .96, 20)], .005, f*.35, 90, cut=False)
    for y in (.74, 1.34):                                     # held open by two sticks
        p.line([(-.46, y+.02), (.46, y-.02)], .012, (124, 96, 62), 250), p.line([(-.46, y+.030), (.46, y-.010)], .004, (60, 44, 28), 120, cut=False)


def _joint(p, L):
    """A flat strip that is wound round a joint: dark meat, a rim of fat, and the net it hangs in."""
    g = p.g
    p.poly([(-.5, 0), (.5, 0), (.5, 2), (-.5, 2)], A(L.meat), 110)
    for _ in range(900):
        x, y, l = g.uniform(-.5, .5), g.uniform(0, 2), g.uniform(.05, .22)
        p.line([(x, y), (x+g.normal(0, .012), y+l)], g.uniform(.002, .007), A(L.meat)*g.uniform(.45, 1.5), int(g.uniform(80, 150)), cut=False)
    for _ in range(16):
        x, y = g.uniform(-.5, .5), g.uniform(.2, 1.7)
        p.poly([(x+.09*math.cos(q)*g.uniform(.4, 1), y+.16*math.sin(q)*g.uniform(.4, 1)) for q in np.linspace(0, math.tau, 13)[:-1]], A((168, 126, 84))*g.uniform(.6, 1.), 140, cut=False)
    for s in (-1, 1):
        for k in range(-9, 12):
            q = [((x-.0), k*.222+s*(x+.5)*.888) for x in np.linspace(-.5, .5, 9)]
            p.line([(x+.006, y+.008) for x, y in q], .009, A(L.meat, .3), 60, cut=False), p.line(q, .008, A((150, 126, 84)), 230, cut=False)


def _herbs(p, L, kind):
    g = p.g
    stem = A(L.dry, .75) if kind != "leaf" else A(L.leaf, .8)
    n = dict(leaf=26, flower=34, broad=11, seed=40)[kind]
    S = []
    for i in range(n):
        a = (i+.5)/n*2-1+g.normal(0, .06)
        l = g.uniform(1.05, 1.92)
        x = a*(.30 if kind != "seed" else .36)
        t = np.linspace(0, 1, 12)
        S.append((g.random(), [(a*.035+(x-a*.035)*k**1.5+.02*math.sin(k*5+i), .05+(l-.05)*k) for k in t]))
    for r, P in sorted(S, key=lambda q: q[0]):
        shade = .45+.65*r
        p.line(P, .006, stem*shade, 100+60*r)
        Q = np.array(P)
        if kind == "leaf":                                    # small leaves in pairs, denser towards the tip
            for k in np.linspace(.36, 1, 15):
                c = V2(Q, k)
                for s in (-1, 1):
                    _leaf(p, c, math.pi/2+s*g.uniform(.45, 1.05), g.uniform(.09, .16), .30, A(L.leaf)*shade*g.uniform(.75, 1.25)*(1, 1, .9), r)
        elif kind == "flower":
            for k in np.linspace(.30, .60, 5):
                _leaf(p, V2(Q, k), math.pi/2+g.choice((-1, 1))*g.uniform(.3, .8), g.uniform(.10, .18), .13, A(L.dry)*shade*(.9, 1, .8), r)
            for k in np.linspace(.62, 1, 22):
                c = V2(Q, k)
                for _ in range(2):
                    x, y, q = c[0]+g.normal(0, .020), c[1]+g.normal(0, .010), g.uniform(.009, .019)
                    p.poly([(x+q*math.cos(e), y+q*math.sin(e)) for e in np.linspace(0, math.tau, 7)[:-1]], A(L.flower)*shade*g.uniform(.7, 1.5), 130+80*r)
        elif kind == "broad":
            _leaf(p, V2(Q, .34), math.atan2(*(np.subtract(P[-1], P[4])[::-1]))+g.normal(0, .1), g.uniform(.72, 1.05), .24, A(L.dry if i % 3 else L.leaf)*shade*g.uniform(.8, 1.15), r, ribs=11)
        else:                                                 # rice and sedge gone to seed
            for k in np.linspace(.66, 1, 20):
                c = V2(Q, k)
                for s in (-1, 1):
                    _leaf(p, c, math.pi/2+s*g.uniform(.15, .5), g.uniform(.035, .055), .36, A((186, 156, 92))*shade*g.uniform(.75, 1.2), r)
    for y in np.linspace(.10, .22, 5):                       # the cord round it
        p.line([(-.055, y+.008), (.055, y-.008)], .013, A((138, 112, 74))*(.75+.5*((y*100) % 2)/2), 240), p.line([(-.055, y+.022), (.055, y+.006)], .004, A((40, 30, 20)), 60, cut=False)


def V2(Q, k):
    t = np.linspace(0, 1, len(Q))
    return np.interp(k, t, Q[:, 0]), np.interp(k, t, Q[:, 1])


def _leaf(p, at, a, l, wide, c, r, ribs=0):
    d, s = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
    t = np.linspace(0, 1, 9)
    w = l*wide*np.sin(np.pi*t**.8)**.8/2
    e = [np.asarray(at)+d*l*k+s*q for k, q in zip(t, w)], [np.asarray(at)+d*l*k-s*q for k, q in zip(t, w)]
    c = np.asarray(c, float)
    p.poly([*e[0], *e[1][::-1]], c, 120+90*r)
    p.poly([*[np.asarray(at)+d*l*k for k in t], *e[1][::-1]], c*.74, 105+90*r, cut=False)
    p.line([np.asarray(at)+d*l*k for k in (0, .5, .94)], max(.0022, l*wide*.022), c*1.35, 150+90*r, cut=False)
    for k in np.linspace(.12, .85, ribs) if ribs else ():
        for q in (-1, 1):
            b = np.asarray(at)+d*l*k
            p.line([b, b+d*l*.07+s*q*l*wide*.40*math.sin(math.pi*k**.8)], .0028, c*1.22, 150+90*r, cut=False)


def hung(look=Hung(), n=2048):
    g, L, w = np.random.default_rng(look.seed+3), look, n//4
    C, H, M = np.zeros((n, n, 3), "f4"), np.zeros((n, n), "f4"), np.zeros((n, n), "f4")
    for name, k in CELL.items():
        p = _Pen(w*2, g, tuple(int(q) for q in dict(fish0=A(L.back), fish1=A(L.brown, .5), split=A(L.brown, .6), joint=A(L.meat), leaf=A(L.leaf, .55), flower=A(L.dry, .5), broad=A(L.dry, .5), seed=A(L.dry, .6))[name]))
        (_fish(p, L, k) if k < 2 else _split(p, L) if name == "split" else _joint(p, L) if name == "joint" else _herbs(p, L, name))
        if L.fine and k < 2:
            c_, h_, a_ = _fine(2*w, L, k)
            p.C, p.H, p.A = Image.fromarray(np.where((a_ > .5)[..., None], c_, np.array(p.C.getpixel((0, 0)), "f4")).astype("u1")), Image.fromarray(h_.astype("u1")), Image.fromarray((a_*255).astype("u1"))
        near = p.C.filter(ImageFilter.GaussianBlur(5))
        c, a = np.asarray(p.C, "f4"), np.asarray(p.A, "f4")/255
        c = np.where((a > .5)[..., None], c, np.asarray(near, "f4"))
        t = slice(k//4*2*w, (k//4+1)*2*w), slice(k % 4*w, (k % 4+1)*w)
        down = lambda q: q.reshape(2*w, 2, w, 2, -1).mean((1, 3))
        C[t], H[t], M[t] = down(c), down(np.asarray(p.H.filter(ImageFilter.GaussianBlur(1.5)), "f4"))[..., 0]/255*.006, down(a)[..., 0]
    N = lambda j, lo, hi, b=1.2, **q: noise(look.seed*100+j, lo, hi, b, shape=(n, n), **q)
    slope = np.clip((H-np.roll(H, (3, 2), (0, 1)))*170, -.40, .40)
    c = lin(C.clip(0, 255))*(1+slope+.12*N(1, 3, 40)+.07*N(2, 80, 700, .4))[..., None]
    c = mix(c, lin((52, 36, 24)), .42*ease(N(3, 3, 60, 1.3), .4, 2.))
    return c.clip(0, 1).astype("f4"), (H+.0003*N(4, 60, 600, .5)).astype("f4"), np.full((n, n), .2, "f4"), 1., (M*1.15).clip(0, 1).astype("f4")


# ---------------------------------------------------------------- laying them
def _spin(a): return np.array([math.cos(a), math.sin(a), 0])


def _card(m, mat, G, uv, col):
    """One face, seen from both its sides by the material. A second face in the same plane fights it for the same depth, and holes in a grid show through."""
    m.grid(mat, G, uv, col, True)


def fish(m, mat, at, l=.42, yaw=0., which=0, col=1., slim=1., across=5, full=.52, lit=0., fins=1., thin=1.):
    """slim: Hung.slim, where the sheet is fine. across: points over a side. Hung by its tail: a body with its own thickness, both sides painted, and its fins as a card through the middle.
    full: half how thick it is, to how deep. lit: over 0, its back darkens and its belly pales by as much, its gill cover stands out, and the two fins behind it stand off its sides.
    thin: its whole width, fins and all, against what is painted.
    fins: how far its tail and the fins along its back and belly are drawn out past it; over 1 they are paler too, as they are seen with the light through them."""
    at, x, y = np.asarray(at, float), _spin(yaw)*thin, _spin(yaw+math.pi/2)
    u0, v0, u1, v1 = box(f"fish{which % 2}")
    k = l/1.56                                                # the cell's width in metres, its height twice that
    T = np.linspace(0, 1, 9)
    P = np.array([[at+x*(e*.5*k*fins)-Z*(q*2*k-.02*k)+y*.0 for e in (-1, 1)] for q in (0, .5, 1)])
    _card(m, mat, P, np.array([[(u, v) for u in (u0, u1)] for v in (v0, (v0+v1)/2, v1)]), np.full((3, 2, 3), .8 if fins <= 1 else 1.35)*col)
    for s in (1, -1):
        G, UV, C = [], [], []
        for t in T:
            w, z = float(_belly(1-t))*.99*slim, .34+1.54*t
            row = np.linspace(-1, 1, across)
            G.append([at+x*((e*w+(.018*math.sin(z*2.1+which % 2) if slim < 1 else 0))*k)-Z*((z-.02)*k)+y*s*k*(full*w*math.sqrt(max(0, 1-e*e))*(1+(.10 if lit and t in (T[6], T[7]) else 0))+.006) for e in row])
            UV.append([(u0+(u1-u0)*(.5+e*w+(.018*math.sin(z*2.1+which % 2) if slim < 1 else 0)), v0+(v1-v0)*z/2) for e in row])
            C.append([np.ones(3)*(.72+.30*math.sqrt(max(0, 1-e*e)))*((1+lit*min(1, max(-1, e*1.5)))*(.70 if t == T[5] else 1.) if lit else 1.) for e in row])
        G = np.array(G)
        if lit:                                               # the fin behind the gill
            p = G[5, across//2+1]; a, b = p-Z*.02*k, p-Z*.15*k; o = y*s*k
            F = np.array([[b, b+x*.03*k], [a+Z*.10*k+o*.07+x*.03*k, a+Z*.04*k+o*.09+x*.13*k]]); q = [(u0+(u1-u0)*z, v0+(v1-v0)*h) for z, h in ((.72, .70), (.78, .70), (.72, .67), (.78, .67))]
            for back in (0, 1): m.grid(mat, F, np.array([[q[0], q[1]], [q[2], q[3]]]), np.array([[.5, .5], [.8, .8]])[..., None]*np.ones(3)*col, True, flip=bool(back))
        m.grid(mat, G, np.array(UV), np.array(C)*col, True, flip=bool(np.cross(G[4, 2]-G[4, 1], G[5, 1]-G[4, 1]) @ y*s < 0))
    return m


def split(m, mat, at, l=.42, yaw=0., bend=.18, col=1.):
    at, x, y = np.asarray(at, float), _spin(yaw), _spin(yaw+math.pi/2)
    u0, v0, u1, v1 = box("split")
    k = l/1.6
    E, T = np.linspace(-1, 1, 5), np.linspace(0, 1, 4)
    G = np.array([[at+x*(e*.5*k)-Z*(t*2*k)+y*k*(bend*abs(e)**1.4+.05*math.sin(t*4)) for e in E] for t in T])
    _card(m, mat, G, np.array([[(u0+(u1-u0)*(e+1)/2, v0+(v1-v0)*t) for e in E] for t in T]), np.array([[np.ones(3)*(.78+.22*abs(e)) for e in E] for _ in T])*col)
    return m


def bunch(m, mat, at, l=.5, seed=0, which=0, col=1., cards=3):
    """which: 0 leaf, 1 flower, 2 broad, 3 seed heads."""
    g, at = np.random.default_rng(abs(int(seed))+7), np.asarray(at, float)
    u0, v0, u1, v1 = box(("leaf", "flower", "broad", "seed")[which % 4])
    k = l/1.9
    for i in range(cards):
        a = i*math.pi/cards+g.uniform(-.2, .2)
        x, y, b, s = _spin(a), _spin(a+math.pi/2), g.uniform(-.10, .10), g.uniform(.88, 1.1)
        E, T = np.linspace(-1, 1, 3), np.linspace(0, 1, 4)
        G = np.array([[at+x*(e*.5*k*s*(1.15 if t > .3 else 1.))-Z*(t*2*k*s)+y*k*(b*t*t*2+.10*t*(1-e*e)) for e in E] for t in T])
        _card(m, mat, G, np.array([[(u0+(u1-u0)*((e if i % 2 else -e)+1)/2, v0+(v1-v0)*t) for e in E] for t in T]), np.array([[np.ones(3)*(.70+.34*t) for _ in E] for t in T])*g.uniform(.85, 1.1)*col)
    return m


def sprig(m, mat, at, l=.5, seed=0, which=2, col=1., cards=4):
    """The same leaves growing: rooted at `at`, spread up and out, for a garden bed or a pot. 16 triangles a card."""
    g, at = np.random.default_rng(abs(int(seed))+21), np.asarray(at, float)
    u0, v0, u1, v1 = box(("leaf", "flower", "broad", "seed")[which % 4])
    v0 = v0-(v0-v1)*.16                                       # without the cord it hangs by
    for i in range(cards):
        a = i*math.tau/cards+g.uniform(-.4, .4)
        x, o, s = _spin(a+math.pi/2), _spin(a), l*g.uniform(.8, 1.15)
        T = np.linspace(0, 1, 5)
        G = np.array([[at+x*(e*s*.30*(.45+.75*t))+o*s*(.42*t+.30*t*t)+Z*s*(1.02*t-.42*t*t) for e in (-1, 1)] for t in T])
        _card(m, mat, G, np.array([[(u, v0-(v0-v1)*t) for u in (u0, u1)] for t in T]), np.array([[np.ones(3)*(.45+.60*t)]*2 for t in T])*g.uniform(.8, 1.1)*col)
    return m


def joint(m, mat, at, l=.5, seed=0, col=1.):
    g, at = np.random.default_rng(abs(int(seed))+9), np.asarray(at, float)
    u0, v0, u1, v1 = box("joint")
    prof = [(0, .07), (.10, .12), (.26, .30), (.45, .44), (.64, .46), (.82, .34), (.95, .16), (1., .02)]
    A_ = np.linspace(0, math.tau, 13)
    ph = g.uniform(0, 6)
    G = np.array([[at-Z*(t*l)+_spin(a)*w*l*.5*(1+.10*math.sin(2*a+ph)+.05*math.sin(3*a+t*5)) for a in A_] for t, w in prof])
    UV = np.array([[(u0+(u1-u0)*abs((j/6) % 2-1), v0+(v1-v0)*t) for j in range(13)] for t, _ in prof])
    C = np.array([[np.ones(3)*(.80+.25*math.cos(a-1))*(1-.25*(t > .9)) for a in A_] for t, _ in prof])
    m.grid(mat, G, UV, C*g.uniform(.8, 1.1)*col, True, flip=bool(np.cross(G[3, 1]-G[3, 0], G[4, 0]-G[3, 0]) @ (G[3, 0]-(at-Z*.45*l)) < 0))
    return m
