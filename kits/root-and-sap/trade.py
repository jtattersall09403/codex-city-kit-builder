"""What stands and hangs where people of root and reed work, built with the room: benches, racks of tools, bow-staves on their frame, creels, floor mats.

    bench(M, i, c, n, w, deep, z)   a plank bench with a wooden vice and a shelf of blanks under it;  gives its reserve for `goods` rows
    tools(M, a, b, n)               a board along a wall with its tools on pegs: chisel, gouge, knife, drawknife, bow saw, mallet, adze
    staves(M, at, turn)             a frame of poles with bow-staves tied to it to season, each bent as it will be
    creel(M, at, r, h, fill)        a tall basket with staves, withies or rolled mats standing in it
    mat(M, at, yaw, w, l)           a floor mat of split reed with bound sides and loose ends
    blanks(M, at, along, n)         split billets squared for the knife
    cased(M, i, c, n, w, h, deep)   an open case of planks, its shelves pegged through its sides;  gives a reserve for each shelf

Tried first: the held `narrow workbench`, `work table`, `joiner's tool board`, `rush rug` and `weapon rack`. They are smooth sawn board, iron and
dyed cloth; what a carver of the marsh works at is split from the log he lives in, pegged and tied. The tools hang as tools do, and are not for the bag.
"""
import math

import numpy as np

import decks
import hang
import rootkit as rk
from lite import craft, drape, hearth, strand
from rootkit import FIBRE, HEART, IRON, STRAND, WICK, WOOD, sheet, spline, tube, unit

UP, STONE = np.array([0, 0, 1.]), "RooStone"
PALE, HAFT, DARK = np.array([1.75, 1.5, 1.12]), np.array([1.15, .84, .56]), np.array([.40, .36, .33])
STEEL = np.array([1., 1., 1.05])
DYE = dict(straw=(.88, .77, .57), brown=(.74, .58, .42), green=(.54, .62, .40), red=(1.0, .46, .28), dark=(.36, .31, .27))


def level(v):
    v = np.asarray(v, float)*(1, 1, 0)
    return unit(v)


def blade(M, a, b, w0, w1, flat, thick=.006, col=STEEL):
    """A flat blade from a to b, w0 wide at a and w1 at b, its broad side looking along `flat`, ground to an edge both ways."""
    a, b, o = np.asarray(a, float), np.asarray(b, float), unit(np.asarray(flat, float))
    s = unit(np.cross(b-a, o))
    v0, v1 = strand.rise(IRON, "plate")
    t = np.linspace(0, 1, 5)
    w = w0+(w1-w0)*t
    P = a+(b-a)*t[:, None]
    for k in (1, -1):
        X = np.stack([P-s*w[:, None]/2, P+o*k*thick, P+s*w[:, None]/2])
        N = np.stack([np.broadcast_to(unit(o*k-s*.5), P.shape), np.broadcast_to(o*k, P.shape), np.broadcast_to(unit(o*k+s*.5), P.shape)])
        L = np.linalg.norm(b-a)
        sheet(M, IRON.mat, X, np.stack([np.stack([t*L/IRON.metres]*3), np.stack([0*t+v0+.05, 0*t+v0+.05+w.max()/IRON.metres/2, 0*t+v0+.05+w.max()/IRON.metres])], -1), N, col*np.array([1.5, 1., 1.3])[:, None])


def haft(M, a, b, r=.014, col=HAFT, swell=1.25):
    a, b = np.asarray(a, float), np.asarray(b, float)
    tube(M, [a, a+(b-a)*.12, a+(b-a)*.55, b], [r*.8, r*swell, r*.95, r*.78], 6, HEART, col, tip=True)
    rk.wand(M, [b-(b-a)*.10, b+(b-a)*.02], r*1.02, row="rope", sides=6, col=.45)


def tool(M, p, f, o, kind, g):
    """One tool hung by its head or its handle from the peg at p. f: along the wall; o: out of it."""
    p, f, o = np.asarray(p, float), np.asarray(f, float), np.asarray(o, float)
    q = p+o*.030
    c = HAFT*g.uniform(.7, 1.15)
    if kind in ("chisel", "gouge", "knife", "awl"):
        l, h = g.uniform(.10, .13), g.uniform(.13, .22)
        haft(M, q+UP*.03, q-UP*l, .015, c)
        w = dict(chisel=(.014, .024), gouge=(.012, .034), knife=(.030, .006), awl=(.008, .002))[kind]
        blade(M, q-UP*l, q-UP*(l+h)+(f*.03 if kind == "knife" else 0), *w, o)
    elif kind == "drawknife":
        w = g.uniform(.12, .16)
        blade(M, q-f*w-UP*.02, q+f*w-UP*.02, .034, .034, o)
        for k in (-1, 1):
            haft(M, q+f*k*(w+.01)-UP*.16, q+f*k*w-UP*.01, .014, c)
    elif kind == "saw":
        w, h = .19, .30
        for k in (-1, 1):
            tube(M, [q+f*k*w+UP*.02, q+f*k*(w-.02)-UP*h*.5, q+f*k*w-UP*h], [.013, .016, .012], 5, HEART, c, tip=True)
        tube(M, [q-f*(w-.02)-UP*h*.48, q+f*(w-.02)-UP*h*.48], [.011, .011], 5, HEART, c*.9, tip=False)
        blade(M, q-f*w-UP*(h-.015), q+f*w-UP*(h-.015), .028, .028, o, .003)
        for k in (-.004, .004):
            rk.wand(M, [q-f*w+o*k, q+o*k-UP*.012, q+f*w+o*k], .004, row="rope", sides=3, col=.7)
    elif kind == "mallet":
        haft(M, q-UP*.30, q-UP*.03, .014, c)
        tube(M, [q-f*.075-UP*.02, q-f*.06-UP*.02, q+f*.06-UP*.02, q+f*.075-UP*.02], [.036, .045, .045, .036], 9, HEART, c*.8, tip=True, round_=.2)
    else:          # an adze
        haft(M, q-UP*.42+f*.03, q-UP*.02, .015, c)
        blade(M, q-f*.02+UP*.0, q+f*.15-UP*.07, .030, .060, unit(UP+f*.3), .008)
        rk.wand(M, [q-UP*.045-f*.012, q-UP*.005+f*.012], .022, row="rope", sides=6, col=.55)


KINDS = ("chisel", "chisel", "gouge", "knife", "drawknife", "gouge", "chisel", "saw", "awl", "knife", "mallet", "gouge", "adze", "chisel")
WIDE = dict(chisel=.075, gouge=.08, knife=.085, awl=.06, drawknife=.40, saw=.46, mallet=.19, adze=.24)


def tools(M, a, b, seed=1, kinds=KINDS, board=.17):
    """a to b along the face of a wall, which lies on the right of that way. As many tools as the board has room for."""
    g = rk.rng(seed)
    a, b = np.asarray(a, float), np.asarray(b, float)
    f = level(b-a)
    o = np.array([-f[1], f[0], 0])
    craft.member(M, a-f*.06+o*.018, b+f*.06+o*.018, .034, board, WOOD, "board1", col=np.array([.72, .60, .46]), seed=seed)
    for q in (a+f*.05, b-f*.05):
        tube(M, [q-o*.01, q+o*.050], [.014, .012], 5, HEART, HAFT*.8, tip=True, round_=.4)
    L, x, i = np.linalg.norm(b-a), .10, int(g.integers(len(kinds)))
    while True:
        k = kinds[i % len(kinds)]
        i += 1
        if x+WIDE[k] > L-.06:
            k = "chisel"
            if x+WIDE[k] > L-.06:
                break
        p = a+f*(x+WIDE[k]/2)+o*.036
        rk.wand(M, [p-o*.01, p+o*.055+UP*.008], .006, row="bark", sides=4, col=.6)
        tool(M, p, f, o, k, g)
        x += WIDE[k]*g.uniform(1., 1.15)


def bow(M, P, out, col=PALE, r=.017, string=False):
    """A stave shaped along P, thick at its grip, flat towards its horns."""
    P = spline(P, 15)
    t = np.linspace(-1, 1, 15)
    R = r*(1-.62*abs(t)**1.6)
    tube(M, P, R, 6, HEART, col, tip=True, up=out, flat=.72)
    k = 7
    rk.wand(M, P[k-1:k+2], r*1.12, row="rope", sides=6, col=.5)
    if string:
        rk.wand(M, [P[0], P[-1]], .003, row="rope", sides=3, col=1.1)


def staves(M, at, turn, w=1.25, h=1.72, n=6, seed=1):
    """Two trestles of poles with rails between; the staves are tied to the rails over wedges, so that they dry bent."""
    g = rk.rng(seed)
    at, f = np.asarray(at, float), np.array([math.cos(turn), math.sin(turn), 0])
    o = np.array([-f[1], f[0], 0])
    for k in (-1, 1):
        e = at+f*k*w/2
        decks.pole(M, e+o*.32, e-o*.02+UP*(h+.06), .034, .8, 6)
        decks.pole(M, e-o*.34, e+o*.03+UP*(h+.02), .032, .74, 6)
        hang.bound(M, e+UP*(h-.09), f, .052, 4, .009)
        decks.pole(M, e+o*.22+UP*.40, e-o*.24+UP*.42, .022, .7, 5)
    for z, y in ((.34, .27), (.98, .15), (1.52, .055)):
        decks.pole(M, at-f*(w/2+.10)+o*y+UP*z, at+f*(w/2+.10)+o*y+UP*z, .024, .8, 6)
    for i in range(n):
        x = (i-(n-1)/2)*(w-.18)/(n-1)
        l, b = g.uniform(1.52, 1.72), g.uniform(.05, .10)
        z0 = g.uniform(.05, .14)
        c = PALE*g.uniform(.62, 1.05)*np.array([1, g.uniform(.92, 1.), g.uniform(.85, 1.)])
        y = lambda z: .335-.185*z
        Q = [at+f*(x+g.uniform(-.01, .01))+o*(y(z0+l*t)+.03+b*(1-(2*t-1)**2)+(.05 if t in (0, 1) else 0))+UP*(z0+l*t) for t in (0, .12, .5, .88, 1)]
        bow(M, Q, o, c)
        for z in (.98, 1.52):
            rk.wand(M, [at+f*(x-.03)+o*(y(z)+.02)+UP*(z-.02), at+f*x+o*(y(z)+b*.8+.055)+UP*z, at+f*(x+.03)+o*(y(z)+.02)+UP*(z+.02)], .007, row="rope", sides=4, col=.7)
    M.hull(np.array([at+f*x*(w/2+.06)+o*y*.36*(1-z/h*.8)+UP*z for x in (-1, 1) for y in (-1, 1) for z in (0, h)]))


def blanks(M, at, along, n=(3, 2), long=.62, s=.085, seed=1, col=PALE):
    """Squared billets, stacked cross-wise or side by side."""
    g = rk.rng(seed)
    at, f = np.asarray(at, float), level(along)
    o = np.array([-f[1], f[0], 0])
    for j, m in enumerate(n):
        for i in range(m):
            c = at+o*((i-(m-1)/2)*s*1.12+g.uniform(-.008, .008))+UP*(s*(j+.5))
            d = unit(f+o*g.uniform(-.07, .07))*long*g.uniform(.82, 1.05)/2
            craft.member(M, c-d, c+d, s*g.uniform(.86, 1.), s*.98, WOOD, ("board0", "board2", "beam0")[int(g.integers(3))], col=np.clip(col*g.uniform(.72, 1.0), 0, 1.6), seed=int(g.integers(99)))


def bench(M, i, c, n, w=1.7, deep=.62, z=.80, seed=1, vice=1, under=True, solid=True):
    """Its back on the wall at c, looking along n. vice: -1 or 1, the end it is at; 0 for none."""
    g = rk.rng(seed)
    n3 = level([*np.asarray(n, float)[:2], 0])
    t = np.array([-n3[1], n3[0], 0])
    c = np.asarray(c, float)
    k, th = 2, .078
    for j in range(k):          # two slabs split from one log, their front edge as the axe left it
        y = deep*(j+.5)/k
        e = g.uniform(-.05, .05, 2)
        craft.member(M, c+n3*y-t*(w/2+e[0])+UP*(z-th/2), c+n3*y+t*(w/2+e[1])+UP*(z-th/2), deep/k-.008, th*(1-.05*j), WOOD, "board0" if j else "board2", up=UP, arris=.012, col=np.array([.92, .78, .60])*g.uniform(.88, 1.05), seed=seed+j)
    for a in (-1, 1):
        for b, y in ((0, .10), (1, deep-.09)):
            p = c+t*a*(w/2-.17)+n3*y
            tube(M, [p+t*a*.07+n3*(.04 if b else -.02), p+t*a*.03+UP*z*.5, p+UP*(z-th-.005)], [.050, .046, .052], 7, STRAND, rk.LIVE*g.uniform(.70, .85), tip=False)
            tube(M, [p+UP*(z-th), p+UP*(z+.004)], [.022, .022], 6, HEART, HAFT*.7, tip=True, round_=.1)          # the leg's own peg comes through the top
        decks.pole(M, c+t*a*(w/2-.14)+n3*.06+UP*.24, c+t*a*(w/2-.14)+n3*(deep-.03)+UP*.24, .026, .7, 5)
    if under:
        for j in range(3):
            y = .12+j*(deep-.22)/2
            craft.member(M, c-t*(w/2-.05)+n3*y+UP*.28, c+t*(w/2-.05)+n3*y+UP*.28, .15, .030, WOOD, "board1", col=np.array([.70, .60, .48])*g.uniform(.85, 1.1), seed=seed+7*j)
        blanks(M, c-t*w*.20+n3*deep*.5+UP*.30, t, (3, 2), .56, .078, seed+3)
        blanks(M, c+t*w*.24+n3*deep*.45+UP*.30, t+n3*.2, (2, 1), .46, .07, seed+4, PALE*.8)
    if vice:
        e = c+t*vice*(w/2-.20)+n3*deep
        craft.member(M, e-t*.12+n3*.065+UP*(z-.13), e+t*.12+n3*.065+UP*(z-.13), .060, .22, WOOD, "beam0", up=UP, arris=.012, col=np.array([.86, .70, .52]), seed=seed)
        s = e+UP*(z-.16)
        tube(M, [s-n3*.10, s+n3*.17], [.024, .024], 8, HEART, HAFT*.8, tip=True, round_=.4)
        tube(M, [s+n3*.145-t*.12+UP*.03, s+n3*.145+t*.12-UP*.03], [.012, .012], 5, HEART, HAFT, tip=True)
        bow(M, [e+n3*.012-t*vice*.75+UP*(z+.03), e+n3*.014-t*vice*.3+UP*(z-.01), e+n3*.015+UP*(z-.02), e+n3*.016+t*vice*.5+UP*(z+.0), e+n3*.02+t*vice*.62+UP*(z+.05)], n3, PALE*1.0, .021)
    if solid:
        M.solid((*(c+n3*deep/2)[:2], c[2]+z/2), (w, deep, z), math.atan2(n3[1], n3[0])+math.pi/2)
    p = c+n3*deep/2
    return dict(id=i, role="top", position=[round(float(p[0]), 3), round(float(p[1]), 3), round(float(c[2]), 3), round(math.atan2(n3[1], n3[0])-math.pi/2, 4)], extent=[round(w-.12, 3), round(deep-.10, 3), round(z, 3)], built=True)


def creel(M, at, r=.22, h=.62, fill="staves", seed=1, col=(1., .92, .75), solid=True):
    g = rk.rng(seed)
    at = np.asarray(at, float)
    t = np.linspace(0, 2*math.pi, 19)
    q, z = np.array([.74, .84, 1., 1.04, .96, 1.0]), np.array([0, .10, .40, .70, .92, 1.])*h
    X = np.stack([at[0]+q[:, None]*r*np.cos(t), at[1]+q[:, None]*r*np.sin(t), np.broadcast_to(at[2]+z[:, None], (6, 19))], -1)
    N = unit(np.stack([np.broadcast_to(np.cos(t), (6, 19)), np.broadcast_to(np.sin(t), (6, 19)), np.zeros((6, 19))], -1))
    U = np.stack([np.broadcast_to(np.round(2*math.pi*r/1.2, 1)*t[None]/6.2832, (6, 19)), np.broadcast_to(z[:, None]/1.2+seed*.13, (6, 19))], -1)
    for k in (1, -1):
        sheet(M, WICK, X+N*(.004*k), U, N*k, np.array(col)*(1. if k > 0 else .5))
    M.poly(rk.MUD, X[3, :-1]-(0, 0, .02), None, .15)
    for j, rr in ((5, .017), (0, .015)):
        ring = X[j]
        rk.wand(M, ring, rr, row="rope", sides=5, col=np.array(col)*.75)
    for k in (-1, 1):
        a = g.uniform(0, 3)+k*1.57
        e = np.array([math.cos(a), math.sin(a), 0])
        s = np.array([-e[1], e[0], 0])
        rk.wand(M, spline([at+e*r-s*.06+UP*h*.93, at+e*r*1.12+UP*(h+.07), at+e*r+s*.06+UP*h*.93], 7), .010, row="rope", sides=4, col=.6)
    if fill in ("moss", "fern"):          # heaped with what grows
        for i in range(9 if fill == "moss" else 11):
            a, u = i*2.4, math.sqrt((i+.5)/11)*r*.8
            d = np.array([math.cos(a), math.sin(a), 0])
            if fill == "moss":
                e = np.array([math.cos(a*3), math.sin(a*3), 0])
                rk.card(M, at+d*u+UP*(h*.93-u*.25)-e*r*.45, np.cross(UP, e)*r*.95, e*r*.9+UP*.02, "mat", (.60, .68, .36), bend=.2, out=UP)
            else:
                v = d*r*1.35+UP*g.uniform(.20, .38)
                rk.card(M, at+d*u*.3+UP*h*.85, np.cross(d, UP)*r*1.1, v, "fern", np.array((.72, .86, .52))*g.uniform(.75, 1.1), out=unit(UP+d*.4), both=True)
    n = dict(staves=9, withies=26, mats=3).get(fill, 0)
    for i in range(n):
        a, u = i*2.4, math.sqrt((i+.5)/max(n, 1))*r*.62
        d = np.array([math.cos(a), math.sin(a), 0])
        p, e = at+d*u*.7+UP*.03, at+d*(u*1.25+g.uniform(.02, .10))
        if fill == "staves":
            l = g.uniform(1.0, 1.55)
            tube(M, [p, p+(e-p)*.5+UP*l*.5, e*(1, 1, 0)+UP*(at[2]+l)], [.019, .021, .014], 6, HEART, PALE*g.uniform(.55, 1.05), tip=True, round_=.4)
        elif fill == "withies":
            l = g.uniform(.95, 1.4)
            rk.wand(M, [p, p+(e-p)*.5+UP*l*.55, e*(1, 1, 0)+d*.05+UP*(at[2]+l)], [.007, .006, .002], row="bark", sides=3, col=np.array(DYE["straw"])*g.uniform(.6, 1.1))
        else:
            hang.rolled(M, p+UP*.02, e*(1, 1, 0)*1.+UP*(at[2]+g.uniform(.95, 1.25)), .062, ("straw", "green", "brown")[i % 3])
    if solid:
        M.hull(np.array([at+(r*math.cos(b), r*math.sin(b), zz) for b in np.arange(8)*math.pi/4 for zz in (0, h)]))


def mat(M, at, yaw=0., w=1.1, l=1.8, dye="straw", seed=1, hem="brown", worn=.5, figure=None):
    """Woven in breadths across its length, its sides bound over cord, its ends left loose; it lies as a mat that is walked on lies. figure: a second dye, woven
    in as nested lozenges, strand by strand."""
    g = rk.rng(seed)
    at = np.asarray(at, float)
    f, o = np.array([math.cos(yaw), math.sin(yaw), 0]), np.array([-math.sin(yaw), math.cos(yaw), 0])
    n = max(1, round(w/.43))
    x = np.linspace(-l/2, l/2, 10)
    ph = g.uniform(0, 6, 4)
    lift = lambda a, b: .010+.006*np.clip(np.sin(a*3.1+ph[0])*np.sin(b*4+ph[1]), 0, 1)+.022*np.clip(abs(a)/(l/2)-.86, 0, 1)/.14*np.clip(np.sin(b*3+ph[2]), 0, 1)
    v = lambda a, b: .92+.12*np.sin(a*2.3+ph[3])*np.sin(b*3.7+ph[0])-.26*worn*np.exp(-(b/(w*.28))**2)*np.clip(np.sin(a*1.1+ph[1])*.5+.6, 0, 1)
    if figure:          # each step of the figure is a strand of its own, over or under
        c = .036
        nx, ny = round(l/c), round(w/c)
        ax, ay = np.arange(nx)-nx/2+.5, np.arange(ny)-ny/2+.5
        v0, v1 = strand.rise(FIBRE, "mat")
        for j, b in enumerate(ay):
            t = np.repeat(ax, 2)+np.tile([-.5, .5], nx)
            k = np.repeat((abs(((ax+9) % 18)-9)+abs(((b+9) % 18)-9)) % 6 < 3, 2)
            k = k if abs(b) < ny/2-2 else np.full(2*nx, abs(b) < ny/2-1)
            C = np.where(k[:, None], np.array(DYE[figure]), np.array(DYE[dye]))*v(t*c, b*c)[:, None]*g.uniform(.86, 1.08)
            X = np.stack([at+f*(t*c)[:, None]+o*((b+q)*c)+UP*(lift(t*c, (b+q)*c)+.003*(k-.5))[:, None] for q in (-.5, .5)])
            strand.sheet(M, FIBRE.mat, X, np.stack([np.stack([t*c/FIBRE.metres]*2), np.stack([0*t+v0+(v1-v0)*(j % 11)/12, 0*t+v0+(v1-v0)*(j % 11+1)/12])], -1), np.broadcast_to(UP, X.shape), np.stack([C, C]))
    for j in range(0 if figure else n):
        y = -w/2+np.linspace(j, j+1, 4)*w/n
        A, B = np.meshgrid(x, y)
        P = at+f*A[..., None]+o*B[..., None]+UP*lift(A, B)[..., None]
        strand.weave(M, P, np.broadcast_to(UP, P.shape), FIBRE, np.broadcast_to(x+j*.31, A.shape), v(A, B)[..., None]*np.array(DYE[dye]))
    for k in (-1, 1):
        rk.wand(M, at+f*x[:, None]+o*k*w/2+UP*(lift(x, 0*x+k*w/2)+.002)[:, None], .013, row="rope", sides=5, col=np.array(DYE[hem]))
        for q in (.0, .07):          # two bound courses, then the loose ends
            y = np.linspace(-w/2, w/2, 7)
            rk.wand(M, at+f*k*(l/2-.02-q)+o*y[:, None]+UP*(lift(0*y+k*l/2, y)+.004)[:, None], .009, row="rope", sides=4, col=np.array(DYE[hem]))
        for y in np.arange(-w/2+.01, w/2, .014):          # a fringe, every end its own way
            e = at+f*k*(l/2-.01)+o*y+UP*(float(lift(k*l/2, y))+.002)
            d = f*k*g.uniform(.045, .115)+o*g.uniform(-.045, .045)
            hang.straw(M, [e, e+d*.5+UP*.010, e+d-UP*(e[2]-at[2]-.006)], [.010, .008, .003], np.array(DYE[dye])*g.uniform(.7, 1.3))


def stretched(M, p, out, w=.72, h=1.0, seed=1, col=(.98, .74, .50), lean=.0, fur=0, pegs=0.):
    """A skin laced wet into a frame of withies: p the middle of its foot, out the way it looks. Too big and too wet for the bag. fur: its hair is still on. pegs: how far behind it the wall is that it is pegged to."""
    g = rk.rng(seed)
    p, o = np.asarray(p, float), level(out)
    f = np.array([-o[1], o[0], 0])
    up = unit(UP-o*lean)
    at = lambda x, z, y=0.: p+f*x*w/2+up*z*h+o*(y+.02)
    for a, b in (((-1.04, -.06), (-1., 1.07)), ((1.02, -.05), (1.05, 1.05)), ((-1.12, .03), (1.12, .0)), ((-1.12, .99), (1.12, 1.02))):
        decks.pole(M, at(*a), at(*b), .021, .72, 6)
    if pegs:
        for x in (-.98, .98):
            for z in (.03, .99):
                decks.pole(M, at(x, z)+o*.02, at(x, z)-o*pegs, .017, .6, 5)
    for x in (-1.02, 1.03):
        for z in (.02, 1.0):
            hang.bound(M, at(x, z), f*x+up*(1 if z > .5 else -1), .030, 3, .007)
    n = 44          # the outline of a flayed skin
    t = np.linspace(0, 2*math.pi, n+1)
    b_ = lambda c, w_, h_, p_=3: h_*np.exp(-np.abs(np.angle(np.exp(1j*(t-math.pi/2-c)))/w_)**p_)          # neck up, tail down, four legs to the corners
    R = 2*(.5+sum(b_(c+g.normal(0, .06), .20, .23*g.uniform(.85, 1.15)) for c in (.72, -.72, 2.42, -2.42))+b_(0, .26, .13, 4)+b_(math.pi, .10, .15, 2)-b_(1.57, .5, .05, 2)-b_(-1.57, .5, .05, 2))
    R[-1] = R[0]
    q = np.array([0, .3, .6, .85, 1.])
    X = np.stack([np.clip(q[:, None]*R*np.cos(t)*.72, -.93, .93), .5+np.clip(q[:, None]*R*np.sin(t)*.385, -.46, .46), .012*np.sin(q[:, None]*5+3*t)+.035*q[:, None]**3*np.abs(np.sin(t*4+1))], -1)
    P = p+f*(X[..., :1]*w/2)+up*(X[..., 1:2]*h)+o*(X[..., 2:]+.02)
    N = unit(np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0))+o*1e-3)
    N = np.where((N @ o)[..., None] < 0, -N, N)
    v0, v1 = strand.rise(rk.DYES, "hide")
    U = np.stack([.5*X[..., 0]*w/2+.31*seed, v0+(v1-v0)*np.clip(X[..., 1], .04, .96)], -1)
    shade = np.array([1.12, 1.05, .95, .80, .62])[:, None]*(1+.10*np.sin(3*t+q[:, None]*4+seed))
    for k in (1, -1):
        sheet(M, rk.CLOTH, P+o*.003*k, U, N*k, np.clip(shade[..., None]*np.array(col)*(1 if k > 0 else .5), 0, 1.4))
    if fur:          # its hair still on, lying down from the neck
        drape.fur(M, lambda x_, y_: p+f*y_+up*(h*.5+x_)+o*.030, rk.FUR, (h*.74, w*.66), np.array(col)*.5, np.array(col), seed, .07, .34, o)
    for i in range(0, n, 2):          # laced to the frame, every tongue of it
        e = X[-1, i]
        x, z = e[0], (e[1]-.5)*2
        k = max(abs(x), abs(z))
        b = at(*((1.02*np.sign(x), e[1]) if abs(x) > abs(z)*.9 else (x, 1.0 if z > 0 else .02)))
        a = P[-1, i]
        rk.wand(M, [a-(b-a)*.12+o*.008, a+(b-a)*.5, b+o*.022, b+(b-a)*.06-o*.012], .0042, row="rope", sides=3, col=.8)


def awning(w=3.6, d=3., seed=1, high=2.35):
    """A roof of hides sewn into one sheet and laced over four poles: it sags between them, is patched, and its edge hangs in tongues. Returns the model; its foot is at z = 0."""
    from lite import mesh
    M, g = mesh.Mesh(), rk.rng(seed)
    H = np.array([high*.94, high*.90, high*1.06, high*1.10])+g.uniform(-.04, .04, 4)
    C = np.array([(-w/2, -d/2), (w/2, -d/2), (w/2, d/2), (-w/2, d/2)])
    top = [np.array([*c, h]) for c, h in zip(C, H)]
    for p in top:
        decks.pole(M, p*(1.03, 1.03, 0)-UP*.5, p+UP*.16, .050, g.uniform(.6, .8), 7)
        hang.bound(M, p-UP*.02, UP, .056, 4, .012, .7, 9)
    for a, b in ((0, 1), (3, 2), (0, 3), (1, 2)):
        f = unit(top[b]-top[a])
        decks.pole(M, top[a]-f*.22-UP*.035, top[b]+f*.22-UP*.035, .036, g.uniform(.6, .8), 7)
    nu, nv = 29, 23
    u, v = np.meshgrid(np.linspace(-.06, 1.06, nu), np.linspace(-.09, 1.06, nv))
    ph = g.uniform(0, 6, 6)
    rag = .035*np.sin(u*23+ph[0])+.022*np.sin(u*51+ph[1])
    vv = v+np.where(v < 0, rag-.03, 0)
    z = (H[0]*(1-u)+H[1]*u)*(1-v)+(H[3]*(1-u)+H[2]*u)*v
    sag = np.clip(np.sin(np.clip(u, 0, 1)*math.pi), 0, 1)*np.clip(np.sin(np.clip(v, 0, 1)*math.pi), 0, 1)
    z = z+.045-.30*sag-.05*np.clip(np.sin(np.clip(u, 0, 1)*math.pi), 0, 1)*(1+.0*v)+.022*np.sin(u*13+ph[2])*np.sin(v*9+ph[3])+.012*np.sin(u*29+v*17+ph[4])
    fold = np.clip(1-np.clip(v, 0, 1)*2.2, 0, 1)          # it is heavy: soft folds fall from where it is tied towards the middle
    z = z-.055*np.abs(np.sin(u*math.pi*5+1.2*np.sin(v*3)))**.8*np.clip(np.sin(np.clip(v, 0, 1)*math.pi), 0, 1)-.05*fold*np.abs(np.sin(u*math.pi*4))
    drop = np.clip(-vv, 0, None)+np.clip(vv-1, 0, None)*.6+np.clip(-u, 0, None)*.5+np.clip(u-1, 0, None)*.5
    z = z-drop*d*1.1
    X = np.stack([-w/2+w*u, -d/2+d*np.clip(vv, -.035, 1.03), z], -1)
    N = unit(np.cross(np.gradient(X, axis=1), np.gradient(X, axis=0)))
    N = np.where(N[..., 2:] < 0, -N, N)
    v0, v1 = strand.rise(rk.DYES, "hide")
    px, py = np.floor(np.clip(u, 0, .999)*4).astype(int), np.floor(np.clip(v, 0, .999)*3).astype(int)          # one skin beside another, each of its own beast
    own = np.random.default_rng(seed+5).uniform(.86, 1.04, (3, 4))[py, px]
    fu, fv = (np.clip(u, 0, .999)*4) % 1, (np.clip(v, 0, .999)*3) % 1
    lap = 1-.22*np.exp(-(np.minimum(fu, 1-fu)/.07)**2)-.30*np.exp(-(np.minimum(fv, 1-fv)/.08)**2)
    c = (own*lap*(.86+.16*np.sin(u*7+ph[5])*np.sin(v*6)))[..., None]*np.array([.98, .78, .56])
    UV = np.stack([.25*(np.clip(u, 0, 1)*4*.96+.02), v0+(v1-v0)*(.06+.88*np.abs(((np.clip(v, 0, 1)*3+1) % 2)-1))], -1)
    for k in (1, -1):
        sheet(M, rk.WEAVE.mat, X+N*.005*k, np.stack([u*w/rk.WEAVE.metres, rk.WEAVE.v("linen", np.abs(((v*d/1.1+4) % 2)-1)*.9+.05)], -1), N*k, np.clip(c*np.array([.86, .80, .74])*(1. if k > 0 else .58), 0, 1.2))
    at = lambda a, b: np.array([float(np.interp(a, u[0], X[int(np.argmin(abs(v[:, 0]-b))), :, i])) for i in range(3)])
    for j in range(1, 4):          # the seams, stitch by stitch
        for t in np.linspace(.03, .97, 26):
            p = at(j/4, t)
            rk.wand(M, [p-(.045, .012, -.008), p+UP*.016, p+(.045, .012, .008)], .006, row="rope", sides=3, col=np.array([.62, .44, .28]))
    for t in np.linspace(.04, .96, 13):          # laced to the poles in front and behind
        for b in (.0, 1.):
            p = at(t, b)
            rk.wand(M, [p+(0, -.03, .012), p+(.02, .02, .03), p+(.03, .05, -.05), p+(0, -.01, -.085), p+(-.01, -.05, -.03)], .007, row="rope", sides=3, col=.8)
    for i in range(22):          # tongues and tails at its front edge
        t = g.uniform(.0, 1.)
        p = at(t, -.09)
        l = g.uniform(.06, .24)
        hang.straw(M, [p+UP*.02, p-UP*l*.5+(g.normal(0, .02), -.01, 0), p-UP*l+(g.normal(0, .05), .01, 0)], [.05, .035, .006], np.array([.62, .46, .32])*g.uniform(.6, 1.1), row="bark", up=(0, -1., .1))
    for p in top:
        M.hull(np.array([(p[0]*1.02+x, p[1]*1.02+y, z_) for x in (-.06, .06) for y in (-.06, .06) for z_ in (-.3, p[2])]))
    return M


def loom(M, i, at, turn, w=1.25, h=1.72, done=.62, dyes=("green", "straw", "black", "straw"), seed=1, solid=True):
    """An upright loom of poles with a mat half made on it, in the zigzag of the people who weave there. It is worked from the side `turn` looks to. Its reserve is a station's foot."""
    g = rk.rng(seed)
    at, o = np.asarray(at, float), np.array([math.cos(turn), math.sin(turn), 0])
    f = np.array([-o[1], o[0], 0])
    for k in (-1, 1):
        decks.pole(M, at+f*k*w/2, at+f*k*w/2+UP*(h+.10), .048, .8, 7)
        decks.pole(M, at+f*k*w/2-o*.34, at+f*k*(w/2)+UP*h*.62, .034, .72, 6)
        decks.pole(M, at+f*k*w/2-o*.38+UP*.03, at+f*k*w/2+o*.30+UP*.03, .040, .7, 6)
        for z in (.36, h-.02):
            hang.bound(M, at+f*k*w/2+UP*z, UP, .056, 4, .010)
    for z, r in ((.36, .038), (h-.02, .040), (h*.80, .017), (.10, .022)):
        decks.pole(M, at-f*(w/2+.13)+UP*z, at+f*(w/2+.13)+UP*z, r, .8, 7)
    z0, z1 = .40, .40+(h-.46)*done
    a, b = at-f*(w/2-.09)+o*.045, at+f*(w/2-.09)+o*.045
    q = a if np.cross(o, b-a)[2] < 0 else b
    hang.zigzag(M, (a if q is a else b)[:2], (b if q is a else a)[:2], at[2]+z0, at[2]+z1, dyes, .062, 5, seed, frame=False)
    n = 30          # the warp, tight to the beam over the made part, and its loose ends below
    for j in range(n):
        x = -w/2+.10+(w-.20)*j/(n-1)
        rk.wand(M, [at+f*x+o*.044+UP*(z1-.02), at+f*x+o*(.050 if j % 2 else .024)+UP*h*.80, at+f*x+o*.030+UP*(h+.01)], .0042, row="reed", sides=3, col=np.array((1.05, .95, .68))*g.uniform(.75, 1.05))
    decks.pole(M, a-f*.05+UP*(z1+.05)+o*.02, b+f*.05+UP*(z1+.05)+o*.02, .012, .9, 5)          # the sword that beats it down
    for j in range(6):          # weights of clay on the ends
        x = -w/2+.16+(w-.32)*j/5
        rk.wand(M, [at+f*x+UP*.36, at+f*x+UP*.21], .005, row="rope", sides=3, col=.8)
        hang.bead(M, at+f*x+UP*.17, .034, np.array([.72, .52, .40])*g.uniform(.8, 1.1), 1., 1.25, 7)
    c, s_ = math.atan2(f[1], f[0]), w+.2
    if solid:
        M.solid((*at[:2], at[2]+h/2), (s_, .62, h), c)
    p = at-o*.02
    return dict(id=i, role="station", position=[round(float(p[0]), 3), round(float(p[1]), 3), round(float(p[2]), 3), round(turn-math.pi/2, 4)], extent=[round(s_, 3), .62, round(h, 3)], built=True)


def firebowl(M, at, r=.34, seed=1, stones=9, pot=False):
    """A clay bowl of embers on a ring of river stones, wide enough that no spark reaches a wall. Gives the place of its fire. The pot is the game's own."""
    g = rk.rng(seed)
    at = np.asarray(at, float)
    t = np.linspace(0, 2*math.pi, 21)
    q, z = np.array([.0, .55, .86, 1.0, 1.05, .98, .84, .0]), np.array([.05, .05, .11, .20, .245, .25, .17, .15])
    X = np.stack([at[0]+q[:, None]*r*np.cos(t), at[1]+q[:, None]*r*np.sin(t), np.broadcast_to(at[2]+z[:, None], (8, 21))], -1)
    N = np.array([-1., -.8, -.4, .1, .4, 1., .8, 1.])
    S_ = np.array([.2, .6, .9, 1., .8, .0, -.6, .0])
    N = unit(np.stack([S_[:, None]*np.cos(t), S_[:, None]*np.sin(t), np.broadcast_to(N[:, None], (8, 21))], -1))
    clay = np.array([1.35, .78, .52])
    sheet(M, rk.MUD, X[:6], np.stack([np.broadcast_to(t[None]*r, (6, 21)), np.broadcast_to(z[:6, None], (6, 21))], -1)/2.4, N[:6], np.array([.4, .55, .8, 1., 1.05, .9])[:, None]*clay)
    sheet(M, rk.MUD, X[5:], X[5:, :, :2]/2.4, N[5:], np.array([.6, .22, .16])[:, None]*np.array([1, .9, .85]))
    for i in range(stones):
        a = i*2*math.pi/stones+g.uniform(-.12, .12)
        s, e = g.uniform(.075, .115), at+np.array([math.cos(a), math.sin(a), 0])*r*1.12
        stone(M, e+UP*s*.42, s, g)
    hearth.fire(M, at+UP*.155, r*.80, rk.EMBER, rk.WOOD, logs=5, seed=seed)          # live coals under ash, logs burnt through
    M.hull(np.array([at+(r*1.1*math.cos(b), r*1.1*math.sin(b), zz) for b in np.arange(8)*math.pi/4 for zz in (0, .25)]))
    return at+UP*.24


def stone(M, c, r, g, col=(1.0, .98, .92)):
    """A river stone, no two alike: worn round, one or two flats broken on it, darker where it is bedded."""
    a, b = np.linspace(0, 2*math.pi, 11 if r > .09 else 8), np.linspace(-math.pi/2, math.pi/2, 8 if r > .09 else 5)
    ph, sq = g.uniform(0, 6, 5), g.uniform(.72, 1.2, 3)*np.array([1.12, 1., .70])
    A, B = np.meshgrid(a, b)
    d = np.stack([np.cos(B)*np.cos(A), np.cos(B)*np.sin(A), np.sin(B)], -1)
    R = 1+.09*np.sin(2*A+ph[0])*np.cos(B)+.07*np.sin(3*B+ph[1])*np.cos(B)+.05*np.sin(3*A+2*B+ph[2])*np.cos(B)
    for k in range(3):          # where it has split: a flat face
        q = unit(g.normal(0, 1, 3)*(1, 1, .6))
        h = g.uniform(.70, .90)
        R = np.minimum(R, h/np.maximum(d @ q, 1e-3))
    R = R*r
    X = np.asarray(c, float)+d*R[..., None]*sq
    N = np.cross(np.gradient(X, axis=1), np.gradient(X, axis=0))
    N = unit(unit(d/sq)*.35+unit(np.where((N*d).sum(-1, keepdims=True) < 0, -N, N)+1e-12))
    N[:, -1] = N[:, 0]
    sheet(M, STONE, X, np.stack([A*r*1.6, B*r*1.6], -1)/1.6+g.random(2), N, np.array(col)*g.uniform(.72, 1.18)*(1+g.normal(0, .035, 3))*(.55+.45*np.clip(d[..., 2:]+.75, 0, 1)))


def cased(M, i, c, n, w=1.6, h=1.30, deep=.40, shelves=(.10, .48, .86), seed=1, back=True, solid=True):
    """Its back on the wall at c, looking along n. A reserve for each shelf and one for its top: i-0, i-1 ... from the floor up."""
    g = rk.rng(seed)
    n3 = level([*np.asarray(n, float)[:2], 0])
    t = np.array([-n3[1], n3[0], 0])
    c = np.asarray(c, float)
    for k in (-1, 1):
        for j in range(2):
            y = deep*(j+.5)/2
            craft.member(M, c+t*k*(w/2-.022)+n3*y-UP*.02, c+t*k*(w/2-.022)+n3*y+UP*(h-.05+.02*g.random()), .044, deep/2-.006, WOOD, "beam0" if j else "beam1", up=n3, arris=.010, col=np.array([.80, .68, .52])*g.uniform(.85, 1.05), seed=seed+j+k)
    Z = [*shelves, h]
    for s, z in enumerate(Z):
        out = .05 if s == len(Z)-1 else -.012
        for j in range(2):
            y = deep*(j+.5)/2
            craft.member(M, c-t*(w/2+(out if out > 0 else -.02))+n3*y+UP*(z-.02), c+t*(w/2+(out if out > 0 else -.02))+n3*(y+.004*j)+UP*(z-.02), deep/2-.006+(.02 if j and out > 0 else 0), .040, WOOD, "board0" if (s+j) % 2 else "board2", up=UP, arris=.009, col=np.array([.92, .78, .60])*g.uniform(.80, 1.02), seed=seed+11*s+j)
        if out < 0:          # the shelf's tongues, wedged on the far side of the plank
            for k in (-1, 1):
                for y in (.28, .72):
                    tube(M, [c+t*k*(w/2-.03)+n3*deep*y+UP*(z-.02), c+t*k*(w/2+.028)+n3*deep*y+UP*(z-.02)], [.024, .020], 5, HEART, HAFT*.75, tip=True, round_=.2)
    if back:
        m = max(3, round(w/.24))
        for j in range(m):
            x = -w/2+.05+(j+.5)*(w-.1)/m
            craft.member(M, c+t*x+n3*.012+UP*.02, c+t*x+n3*.012+UP*(h-.05), (w-.1)/m-.008, .018, WOOD, ("board1", "board3")[j % 2], up=n3, col=np.array([.50, .42, .34])*g.uniform(.8, 1.1), seed=seed+31+j)
    if solid:
        a = math.atan2(n3[1], n3[0])+math.pi/2
        for z in Z:
            M.solid((*(c+n3*deep/2)[:2], c[2]+z-.02), (w, deep, .04), a)
        for k in (-1, 1):
            M.solid((*(c+t*k*(w/2-.022)+n3*deep/2)[:2], c[2]+h/2), (.044, deep, h), a)
    p, a = c+n3*(deep/2+.01), round(math.atan2(n3[1], n3[0])-math.pi/2, 4)
    return [dict(id=f"{i}-{s}", role="top", position=[round(float(p[0]), 3), round(float(p[1]), 3), round(float(c[2]), 3), a], extent=[round(w-.14, 3), round(deep-.07, 3), round(z, 3)], built=True, head=round((Z+[z+.8])[s+1]-z-.05, 3)) for s, z in enumerate(Z)]
