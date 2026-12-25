"""The timber at the giant's unfinished arm: two lifts of poles and boards, two ramps, the next stones on their way. In the giant's own metres."""
import math

import numpy as np

import giant
from stock import FIBRE, ROPE, WOOD, beam, block, craft, mesh, rand, tone  # noqa: F401

X0, X1, X2, Y0, Y1 = 9.7, 11.15, 13.7, -6.6, 3.6
LIFT = (5.0, 10.2)


def pole(M, a, b, r=.10, row="b2", col=.8):
    a, b = np.asarray(a, float), np.asarray(b, float)
    craft.turned(M, a, b-a, [(0, r), (float(np.linalg.norm(b-a)), r*.82)], WOOD, row, sides=6, col=col, cap=np.linalg.norm(b-a) < 14)


def boards(M, R, x0, x1, a, b, thick=.06):
    """Boards from y,z = a to b, side by side from x0 to x1."""
    x = x0
    while x < x1-.05:
        w = min(R.uniform(.26, .38), x1-x)
        e = R.uniform(-.12, .12)
        f = craft.unit(np.array([0, b[0]-a[0], b[1]-a[1]]))
        beam(M, np.array([x+w/2, a[0], a[1]-thick/2])-f*(.1+e*.5), np.array([x+w/2, b[0], b[1]-thick/2])+f*(.1+e), w-.02, thick, R, arris=0)
        x += w


def scaffold():
    M, R = mesh.Mesh(), rand("ysan scaffold")
    ys = (Y0, (Y0+Y1)/2, Y1)
    top = {X0: 12.0, X2: 14.6}
    for x in (X0, X2):
        for y in ys:
            lean = R.uniform(-.10, .10)
            pole(M, (x, y, -.4), (x+lean, y+R.uniform(-.08, .08), top[x]+R.uniform(-.5, .7)), .13)
            M.solid((x, y, 6), (.26, .26, 13))
            block(M, (x-.3, y-.3, -.35), (x+.3, y+.3, .14), R, tone(R, .7, .85), show="nsewt")
    for z in (*LIFT, 1.9, 7.6, 12.0):
        for y in ys:
            if z in LIFT:
                pole(M, (X0-.35, y, z-.16), (X2+.4, y, z-.16), .085, "b1")
                for x in (X0, X2):
                    craft.turns(M, (x, y, z-.16), (0, 0, 1), .27, .27, 4, .024, ROPE)
        if z > 11.9:
            pole(M, (X2, Y0-.4, z), (X2, Y1+.5, z), .07, "b3")
    for z in LIFT:
        for x in (X1, X2-.02):
            pole(M, (x, Y0-.4, z-.30), (x, Y1+.4, z-.30), .08, "b3")
        M.solid(((X1+X2)/2, (Y0+Y1)/2, z-.06), (X2-X1+.1, Y1-Y0+.2, .12))
        boards(M, R, X1, X2, (Y0, z), ((Y0+Y1)/2, z))
        boards(M, R, X1, X2, ((Y0+Y1)/2, z), (Y1, z))
        for h in (.5, 1.0):
            pole(M, (X2, Y0-.3, z+h), (X2, Y1+.3, z+h), .055, "b4")
        for y in ys:       # every rail and bearer is tied where it crosses a pole
            craft.turns(M, (X2, y, z+1.0), (0, 0, 1), .30, .30, 3, .020, ROPE)
            for x in (X1, X2):
                craft.turns(M, (x, y, z-.24), (0, 1, 0), .19, .27, 3, .018, ROPE)
        beam(M, (X2+.02, Y0-.1, z+.06), (X2+.02, Y1+.1, z+.06), .05, .20, R)       # a kerb board, so that nothing is kicked off
    for a, b in (((X2+.1, Y0, .6), (X2+.1, Y1, 9.4)), ((X0-.1, Y1, .6), (X0-.1, Y0, 9.4))):
        pole(M, a, b, .075, "b0")
        pole(M, (a[0]+.12, b[1], a[2]), (a[0]+.12, a[1], b[2]), .07, "b3")
        craft.turns(M, (a[0]+.06, (a[1]+b[1])/2, (a[2]+b[2])/2), (1, 0, 0), .24, .24, 4, .020, ROPE)
    # the ramps: the first from the ground to the first lift, the second beside it, back up to the higher one
    foot = (X1+.05, X2-.05, (Y1+10.6, -.02), (Y1, LIFT[0]))
    up = (X0+.12, X1-.02, (Y0, LIFT[0]), (Y1, LIFT[1]))
    for x0, x1, a, b in (foot, up):
        n = math.hypot(b[0]-a[0], b[1]-a[1])
        for x in (x0+.12, x1-.12):
            pole(M, (x, a[0], a[1]-.17), (x, b[0], b[1]-.17), .10, "b5")
        mid = ((a[0]+b[0])/2, (a[1]+b[1])/2)
        boards(M, R, x0, x1, a, mid)
        boards(M, R, x0, x1, mid, b)
        f = np.array([0, b[0]-a[0], b[1]-a[1]])/n
        for i in range(1, int(n/.62)):       # cleats to stand against
            p = np.array([(x0+x1)/2, a[0], a[1]])+f*i*.62
            beam(M, p-(.5*(x1-x0)-.1, 0, -.02), p+(.5*(x1-x0)-.1, 0, .02), .07, .045, R, arris=0)
        M.hull([(x, y, z+dz) for x in (x0, x1) for y, z in (a, b) for dz in (.02, -.12)])
        e = x1 if x0 > X1-.1 else x0       # a hand rail on the open side
        q = [np.array([e, a[0], a[1]])+f*(n*t) for t in (.10, .37, .64, .93)]
        for v in q:
            pole(M, v-(0, 0, .25), v+(0, 0, 1.02), .05, "b4")
            craft.turns(M, v+(0, 0, .95), (0, 0, 1), .13, .13, 3, .015, ROPE)
        pole(M, q[0]+(0, 0, .95), q[-1]+(0, 0, .95), .045, "b1")
        for t in (.36, .7):
            if a[1] < 1:
                y, z = a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t
                for x in (x0, x1):
                    pole(M, (x, y, -.4), (x, y, z-.1), .09, "b2")
                    M.solid((x, y, z/2-.2), (.2, .2, z-.2))
    boards(M, R, X0+.1, X1, (Y0-1.4, LIFT[0]), (Y0+.02, LIFT[0]))       # the landing where one meets the other
    boards(M, R, X1, X2, (Y0-1.4, LIFT[0]), (Y0+.02, LIFT[0]))
    M.solid(((X0+X2)/2, Y0-.7, LIFT[0]-.06), (X2-X0, 1.5, .12))
    for x in (X0+.2, X2-.1):
        pole(M, (x, Y0-1.25, -.4), (x, Y0-1.25, LIFT[0]+1.1), .10, "b2")
        M.solid((x, Y0-1.25, 3.), (.2, .2, 6.2))
    pole(M, (X0+.1, Y0-1.25, LIFT[0]-.16), (X2, Y0-1.25, LIFT[0]-.16), .08, "b1")
    # the next stones: one on its sledge upon the ramp, two on the first lift, one slung at the stump
    t = .42
    y, z = foot[2][0]+(foot[3][0]-foot[2][0])*t, foot[2][1]+(foot[3][1]-foot[2][1])*t
    a = math.atan2(LIFT[0], foot[2][0]-foot[3][0])
    tilt = np.array([[1, 0, 0], [0, math.cos(a), math.sin(a)], [0, -math.sin(a), math.cos(a)]])
    o = np.array([X2-.75, y, z])
    for s in (-.38, .38):
        beam(M, o+tilt @ np.array([s, -1.0, .09]), o+tilt @ np.array([s, 1.0, .09]), .12, .13, R)
    block(M, (-.5, -.69, 0), (.5, .69, .9), R, tone(R, .85, 1.), turn=(tilt, o+tilt @ np.array([0, 0, .60])), show="nsewtb")
    M.hull([o+tilt @ np.array([i*.5, j*.8, k]) for i in (-1, 1) for j in (-1, 1) for k in (0, 1.06)])
    craft.rope(M, [o+tilt @ np.array([0, -.95, .12]), np.array([X2-.7, Y1+.5, LIFT[0]+.35]), np.array([X2-.7, Y1-.6, LIFT[0]+.10])], .025, ROPE, sides=5)
    for y, w in ((-1.0, 1.38), (-3.2, 1.14)):
        block(M, (X2-1.05, y-w/2, LIFT[0]+.02), (X2-.12, y+w/2, LIFT[0]+.94), R, tone(R, .85, 1.))
        M.solid((X2-.58, y, LIFT[0]+.48), (.93, w, .92))
    e = giant.SHO+np.array([1.0, 2.9, -4.6])
    top_ = np.array([9.2, 1.9, 14.9])
    pole(M, (X2+.5, 2.1, 13.9), (8.3, 1.75, 15.1), .13, "b1")
    for x in (X0, X2):
        craft.turns(M, (x+.02, 2.0, 14.0 if x > 12 else 14.75), (1, 0, 0), .30, .30, 4, .024, ROPE)
    pole(M, (X0, Y1, 11.5), (X0, 2.0, 14.8), .10, "b2")
    pole(M, (X0, (Y0+Y1)/2, 11.5), (X0, 2.0, 14.8), .10, "b2")
    s = np.array([9.3, 1.95, 11.6])
    block(M, s-(.55, .5, .45), s+(.55, .5, .45), R, tone(R, .9, 1.), show="nsewtb")
    M.solid(s, (1.1, 1., .9))
    for dx in (-.4, .4):
        craft.turns(M, s+(dx, 0, 0), (0, 0, 1) if False else (1, 0, 0), 1.04, .94, 2, .022, ROPE)
        craft.rope(M, [top_+(0, 0, -.05), s+(dx, 0, .47)], .022, ROPE, sides=5, tail=False)
    del e
    return M


def tread(M, w, y, run, z, foot, R, col):
    """One step worn by feet: hollowed where they fall, its nose rounded, its ends out of line with the step above."""
    a, b = -w/2+R.uniform(-.10, .10), w/2+R.uniform(-.10, .10)
    X = np.linspace(a, b, 9)
    X[1], X[-2] = a+.07, b-.07
    dip = R.uniform(.06, .10)*np.exp(-((X-R.uniform(-.25, .25))/(w*.24))**2)+np.array([.07, 0, 0, 0, 0, 0, 0, 0, .07])       # its ends are rounded off
    nose = y+run-dip*.8
    G = np.array([np.stack([X, d, z-dip*k-g], 1) for d, k, g in ((np.full(9, y-.02), .75, 0), (nose-.17, 1., 0), (nose-.05, 1., .025), (nose, 1., .10), (nose-.01, 0., z-foot))])
    down = np.array([0, run-.17, run-.04, run+.06, run+.06+z-foot])/4+R.random()
    UV = np.stack(np.broadcast_arrays(X[None]/4+R.random(), down[:, None]), -1)
    pale = np.where(np.arange(5)[:, None] < 4, 1.+1.6*dip[None], .82)[..., None]       # paler where it is trodden
    M.grid("YsaSea", G, UV, np.minimum(pale*np.asarray(col), 1.))
    for i, s in ((0, -1), (8, 1)):
        P = [(X[i], y-.02, foot), (X[i], nose[i], foot), G[3, i], G[1, i], G[0, i]]
        M.poly("YsaSea", P if s > 0 else P[::-1], None, np.asarray(col)*.85)


def tongue():
    """The head's own metres. The way up from the beach: a broad tongue of old stone, stepped by feet, split at its tip."""
    M, R = mesh.Mesh(), rand("ysan tongue")
    old = lambda: np.array([.98, .82, .74])*R.uniform(.80, .95)
    top, run, rise = 1.12, .62, .33
    for i in range(5):
        z, y, w = top-rise*(i+1)+.02, 7.55+i*run, 2.5-.18*i
        tread(M, w, y, run+.12, z, min(z-.75, -1.45), R, old())
    y = 7.55+5*run
    for s in (-1, 1):
        for k in range(2):
            x0, x1 = s*(.12+.14*k), s*(.80+.10*k)
            block(M, (min(x0, x1), y+k*.62, -1.5), (max(x0, x1), y+(k+1)*.62-.02, top-rise*5-.12*(k+1)), R, old(), show="newst", mat="YsaSea", wear=.06)
    for stack in (2.6, 5.9):       # the chin is propped where the sand falls away: two square stacks of the masons' own blocks
        for k in range(4):
            for s in (-1, 1):
                a, b = ((1.36, .60) if k % 2 else (.60, 1.36))
                px, py = (0, s*.38) if k % 2 else (s*.38, 0)
                block(M, (px+.55-a/2+.01, stack+py-b/2, -.60-.5*k), (px+.55+a/2-.01, stack+py+b/2, -.11-.5*k), R, tone(R, .62, .8), show="nsew")
    M.hull([(x, a, z) for x in (-1.25, 1.25) for a, z in ((7.5, top-.02), (7.5, -.8))]+[(x, y+.2, z) for x in (-.9, .9) for z in (top-rise*5-.02, -.8)])
    return M


def pieces():
    return dict(Scaffold=scaffold(), Tongue=tongue())
