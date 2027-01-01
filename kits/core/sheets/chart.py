"""A pilot's chart on old skin, a metre of it by seventy centimetres: coasts with their hachures, isles, shoals in dots, soundings, courses from two roses, a scale, and everything that has been spilt on it.

    colour, height, shine, metres, alpha = chart.chart(chart.Chart())        # LOOKS: cutout=True, two=True, gloss=18, spec=.12

The coast is where a noise goes through a level, so it has bays within bays at every size, as no line broken by hand has. The edge is torn by the same means, in the alpha.
Tried first: strips of ink as triangles on a hide, which from a pace away are a few drawn lines."""
import math
from dataclasses import dataclass

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from .field import blur, ease, mix, noise
from .masonry import lin


@dataclass(frozen=True)
class Chart:
    skin: tuple = (222, 202, 160)
    old: tuple = (140, 100, 58)
    ink: tuple = (52, 36, 26)
    red: tuple = (134, 48, 34)
    land: float = .40             # share of it that is land
    splint: tuple = (200, 160, 106)
    seed: int = 5


TALL = .70                        # the share of the sheet, from its top, that the chart takes
BAND, LOW = .276, .988            # under it: a band of broad wicker that runs round the sheet, its height and where its foot is, in metres from the top


def wicker(look, n, N):
    """Colour and height of splints over and under, .125 m long and .017 deep, each course half a splint on from the last, two thin withies standing where they go under. Repeats along x and up each BAND."""
    y, x = (np.mgrid[0:n, 0:n]+.5)/n
    long, deep = 1/8, BAND/16
    row = np.floor((LOW-y)/deep).astype(int)
    v = (LOW-y)/deep-row
    s = x/long+.5*(row % 2)
    k = np.floor(s).astype(int) % 8
    u = s-np.floor(s)
    g = np.random.default_rng(look.seed+40)
    T = g.normal(0, 1, (16, 8, 2))[row % 16, k]
    over = np.clip(np.minimum(u, 1-u)/.24, 0, 1)
    body = ease(np.minimum(v, 1-v), .02, .16)
    bow = np.sqrt(np.clip(1-(2*v-1)**2*.75, 0, 1))
    stake = np.maximum(np.exp(-((u-.045)/.022)**4), np.exp(-((u-.955)/.022)**4))
    grain = N(31, 90, 420, .5)*.5+.5*np.sin(((LOW-y)/deep*7+.5*N(32, 2, 30))*math.tau)*.35
    tone = 1+.15*T[..., 0]+.16*grain
    C = np.broadcast_to(lin(look.splint), (n, n, 3))*(tone*(.40+.60*over**.7)*(.16+.84*body)*(.55+.45*bow))[..., None]
    C = mix(C, lin((150, 112, 66)), .30*ease(T[..., 1]+.5*N(33, 2, 20), .6, 1.9))
    C = mix(C, lin((216, 180, 124))*(.30+.62*body+.08*grain)[..., None], .85*stake)
    C = C*(1+.06*N(34, 2, 9, 1.2)-.22*ease(N(35, 2, 30, 1.2), 1.1, 2.2))[..., None]
    return C, .0042*over*body*bow+.0036*stake+.0002*grain


def chart(look=Chart(), n=1024):
    g = np.random.default_rng(look.seed)
    N = lambda j, lo, hi, b=1.2, **q: noise(look.seed*100+j, lo, hi, b, shape=(n, n), **q)
    y, x = (np.mgrid[0:n, 0:n]+.5)/n
    t = y/TALL
    d = N(1, 1, 5, 1.5)+.42*N(2, 5, 120, 1.5)+1.5*(.5-t)-.5*np.exp(-((x-.62)/.22)**2)          # land to the north, a gulf in it
    d = d-np.quantile(d[t < 1], 1-look.land)
    inner = ease(np.minimum(np.minimum(x, 1-x), np.minimum(t, 1-t)*TALL), .064, .066)
    px = np.hypot(*np.gradient(d))+1e-6
    off = d/px                                                                                 # pixels from the coast
    coast = np.exp(-(off/3.0)**2)
    sea = np.exp(-((off+6)/1.0)**2)*.55+np.exp(-((off+11)/1.0)**2)*.35+np.exp(-((off+17)/1.)**2)*.2
    hatch = ease(off, 0, 1)*(1-ease(off, 9, 13))*(np.sin((x*.8+y)*n*.9) > .1)*.72
    hill = ease(d, .55, .9)*(np.exp(-((N(3, 12, 50, .9))/.16)**2))*.5
    im = Image.new("L", (2*n, 2*n), 0)
    r = Image.new("L", (2*n, 2*n), 0)
    I, K = ImageDraw.Draw(im), ImageDraw.Draw(r)
    q = lambda u, v: (u*2*n, v*TALL*2*n)
    for cx, cy, R in ((.36, .74, .050), (.74, .58, .034)):                                      # roses, and the courses from them
        for k in range(32):
            a = k*math.tau/32
            I.line([q(cx, cy), (q(cx, cy)[0]+3*n*math.cos(a), q(cx, cy)[1]+3*n*math.sin(a))], fill=120 if k % 2 else 175, width=3)
        c = q(cx, cy)
        for w in (1., .86, .5):
            b = R*2*n*w
            I.ellipse([c[0]-b, c[1]-b, c[0]+b, c[1]+b], outline=210, width=3)
        for k in range(8):
            a, l = k*math.tau/8, R*2*n*(1.25 if k % 2 == 0 else .8)
            for s, D in ((1, I), (-1, K)):
                D.polygon([c, (c[0]+l*.22*math.cos(a+s*.75), c[1]+l*.22*math.sin(a+s*.75)), (c[0]+l*math.cos(a), c[1]+l*math.sin(a))], fill=235)
    D = d[::1, ::1]
    at = lambda u, v: D[min(n-1, int(v*TALL*n)), min(n-1, int(u*n))]
    for _ in range(520):                                                                       # soundings and the names of places: strokes of a pen
        u, v = g.uniform(.08, .92), g.uniform(.10, .90)
        e = at(u, v)
        if -1.6 < e < -.12:
            X, Y = q(u, v)
            for k in range(int(g.integers(1, 3))):
                P = [(X+k*13+g.uniform(0, 8), Y+g.uniform(-9, 9)) for _ in range(4)]
                I.line(P, fill=190, width=3, joint="curve")
        elif .08 < e < .6 and g.random() < .30:
            X, Y = q(u, v)
            a = g.normal(0, .25)
            P = [(X+k*7*math.cos(a), Y+k*7*math.sin(a)+g.normal(0, 7)) for k in range(int(g.integers(7, 18)))]
            (K if g.random() < .2 else I).line(P, fill=215, width=3, joint="curve")
    for _ in range(9):                                                                         # shoals
        u, v = g.uniform(.15, .85), g.uniform(.3, .85)
        if at(u, v) < -.1:
            for _ in range(46):
                X, Y = q(u+g.normal(0, .018), v+g.normal(0, .012))
                I.ellipse([X-2.5, Y-2.5, X+2.5, Y+2.5], fill=200)
    course = [(.10+.8*k, .86-.5*k+.05*math.sin(9*k)) for k in np.linspace(0, .74, 30)]
    for a, b in zip(course[::2], course[1::2]):
        K.line([q(*a), q(*b)], fill=230, width=5)
    for w, f in ((.062, 220), (.050, 200)):                                                    # a border, ruled in degrees
        I.rectangle([w*2*n, w*2*n, (1-w)*2*n, (TALL-w)*2*n], outline=f, width=4)
    for k in range(44):
        a = .062+.876*k/44
        if k % 2:
            I.rectangle([a*2*n, .050*2*n, (a+.876/44)*2*n, .062*2*n], fill=170), I.rectangle([a*2*n, (TALL-.062)*2*n, (a+.876/44)*2*n, (TALL-.050)*2*n], fill=170)
    down = lambda i: np.asarray(i.filter(ImageFilter.GaussianBlur(.8)).resize((n, n), Image.LANCZOS), "f4")/255
    worn = ease(N(4, 3, 90, 1.1), -1.6, .6)                                                     # the pen ran dry, and hands have been over it
    ink = np.clip(np.maximum(down(im), (coast+sea+hatch+hill)*inner), 0, 1)*(.45+.5*worn)
    red = down(r)*(.5+.5*worn)
    C = mix(np.broadcast_to(lin(look.skin), (n, n, 3)), lin(look.old), .42*ease(N(5, 1, 9, 1.4), -.6, 1.6))
    edge = np.minimum(np.minimum(x, 1-x), np.minimum(t, 1-t)*TALL)+.012*N(6, 4, 60, 1.3)
    C = mix(C, lin((86, 54, 30)), .92*(1-ease(edge, .014, .060)))
    for cx, cy, R in ((.20, .33, .034), (.83, .78, .038)):                      # a cup stood here
        b = np.hypot(x-cx, y-cy*TALL)+.004*N(7, 4, 20)
        C = mix(C, lin((104, 66, 36)), .5*np.exp(-((b-R)/.004)**2)+.16*(b < R))
    C = C*(1+.10*N(8, 20, 300, .8)+.05*N(9, 200, 500, .3))[..., None]
    C = mix(C, lin(look.red), .85*red)
    C = mix(C, lin(look.ink), np.clip(1.25*ink, 0, .95))
    fold = sum(np.exp(-((a-b+.002*N(10+i, 2, 20))/.0022)**2) for i, (a, b) in enumerate(((x, .335), (x, .668), (y, TALL*.5))))
    C = C*(1-.38*np.clip(fold, 0, 1))[..., None]
    h = .0016*N(13, 2, 24, 1.3)-.0022*np.clip(fold, 0, 1)+.0002*N(14, 60, 400, .6)
    a = ease(edge, .006, .009)*(t < 1)
    low = y > TALL+.004
    wc, wh = wicker(look, n, N)
    C, h, a = np.where(low[..., None], wc, C), np.where(low, wh, h), np.where(low, 1., a)
    return C.clip(0, 1).astype("f4"), h.astype("f4"), np.full((n, n), .14, "f4"), 1., a.astype("f4")
