"""What Ysan is besides its stone: the straight dry-stone jetty, the white lime kiln, the loading shed, the shear legs, the
tents' platforms and the rail of knotted cords. Metres; the jetty runs east from its root, its deck DECK over the water.
"""
import math

import numpy as np

from stock import FIBRE, PAVE, ROPE, RUBBLE, SLAB, STONE, WET, WOOD, beam, block, craft, mesh, rand, spin, tone

DECK, HALF, BATTER, BED = 1.25, 2.5, .10, -5.4       # over the water; half its width; the sides' lean; the foot of the stone
HOLLOW = (6.6, 8.3, .12, 1.02, 1.25)                  # the hollow in the root's south side: x0, x1, floor, head, depth
FIRES = dict(Kiln=[dict(kind="coals", at=(0, -3.05, .62), width=.95, light=True, light_at=(0, -3.75, 1.15), fixture="kiln"),
                   dict(kind="smoke", at=(0, 0, 6.1), light=False, why="smoke from the kiln's head", fixture="built in")],
             JettyEnd=[dict(kind="lantern", at=(7.57, -2.05, 1.25+2.57-.59), light=True, fixture="lantern")],
             Hearth=[dict(kind="cook", at=(0, 0, .07), width=.95, light=True, light_at=(0, 0, .9), fixture="ARGYsaHearth")],
             Shed=[dict(kind="lantern", at=(-2.45, -1.86, 1.93), light=True, fixture="lantern"), dict(kind="lantern", at=(2.45, -1.86, 1.93), light=True, fixture="lantern")])


def wet(M):
    def f(P, N):
        t = np.clip((P[:, 2]-.15)/.7, 0, 1)[:, None]
        line = np.exp(-((P[:, 2]-.12)/.16)**2)[:, None]
        deep = np.interp(P[:, 2], [-5, -1, 0], [.45, .75, 1.])[:, None]
        return (WET*(1-t)+t)*(1-.35*line*np.array([1, .75, 1.]))*deep
    M.shade(f)


def side(M, R, x0, x1, s, holes=()):
    """One long face, s=-1 south, +1 north: coursed dry stone leaning in, its top course of long blocks."""
    top = DECK-.42
    y = lambda z: s*(HALF+BATTER*(top-z))
    cuts = sorted({x0, x1, *[h[0] for h in holes], *[h[1] for h in holes]})
    for a, b in zip(cuts, cuts[1:]):
        hole = next((h for h in holes if h[0] <= a+.01 and b <= h[1]+.01), None)
        for z0, z1 in ([(BED, hole[2]), (hole[3], top)] if hole else [(BED, top)]):
            if z1-z0 < .02:
                continue
            P = [(a, y(z0), z0), (b, y(z0), z0), (b, y(z1), z1), (a, y(z1), z1)]
            if s > 0:
                P = [P[i] for i in (1, 0, 3, 2)]
            M.quad(RUBBLE, *P, [(p[0]/4, p[2]/4) for p in P], .98)
    x = x0
    while x < x1-.05:       # through stones standing a hand proud, near the water where a boat can be fended off
        L = R.uniform(.5, .95)
        z = R.uniform(-.7, .45)
        clear = not any(h[0]-L-.1 < x < h[1]+.1 for h in holes)
        if clear and x+L < x1:
            yy = y(z)
            lo, hi = (x, min(yy-s*.2, yy+s*.09), z), (x+L, max(yy-s*.2, yy+s*.09), z+R.uniform(.26, .36))
            block(M, lo, hi, R, tone(R), show="ewt"+("n" if s > 0 else "s"))
        x += L+R.uniform(.4, 1.6)


def coping(M, R, x0, x1, s, gaps=()):
    x = x0
    while x < x1-.02:
        L = min(R.uniform(1.0, 1.8), x1-x)
        if x1-x-L < .5:
            L = x1-x
        if not any(g0-.02 < x+L/2 < g1+.02 for g0, g1 in gaps):
            lo, hi = sorted((s*(HALF-.62), s*(HALF+.07)))
            block(M, (x+.012, lo, DECK-.42), (x+L-.012, hi, DECK+R.uniform(0, .018)), R, tone(R, .80), show="nsewt")
        x += L


def deck(M, x0, x1):
    w = HALF-.62
    M.quad(PAVE, (x0, -w, DECK-.02), (x1, -w, DECK-.02), (x1, w, DECK-.02), (x0, w, DECK-.02), None, .96)


def body(M, x0, x1, y0=-HALF, y1=HALF):
    M.solid(((x0+x1)/2, (y0+y1)/2, (DECK+BED)/2), (x1-x0, y1-y0, DECK-BED))


def bollard(M, R, x, y):
    craft.turned(M, (x, y, DECK-.05), (0, 0, 1), [(0, .16), (.62, .13), (.70, .17), (.82, .17), (.87, .12)], WOOD, "b1", sides=9, col=.85)
    craft.turns(M, (x, y, DECK+.42), (0, 0, 1), .27, .27, 4, .022, ROPE)
    M.solid((x, y, DECK+.4), (.3, .3, .85))


def close(M, x, way):
    """The end of the stone at x, looking along the jetty (way +1 east, -1 west)."""
    y = lambda z: HALF+BATTER*(DECK-.42-z)
    z0, z1 = BED, DECK-.42
    P = [(x, -y(z0), z0), (x, y(z0), z0), (x, y(z1), z1), (x, -y(z1), z1)]
    if way < 0:
        P = P[::-1]
    M.quad(RUBBLE, *P, [(p[1]/4, p[2]/4) for p in P], .95)


def root():
    """x 0 to 10. The shore end, with the hollow in its south side where the shingle meets the stone."""
    M, R = mesh.Mesh(), rand("ysan root")
    a, b, z0, z1, d = HOLLOW
    side(M, R, 0, 10, 1)
    side(M, R, 0, 10, -1, [HOLLOW[:4]])
    coping(M, R, 0, 10, 1)
    coping(M, R, 0, 10, -1)
    deck(M, 0, 10)
    close(M, 0, -1)
    y0, y1 = -HALF-BATTER*(DECK-.42-z0), -HALF+d
    dark = np.array([.42, .42, .38])
    M.quad(RUBBLE, (a, y1, z0), (b, y1, z0), (b, y1, z1), (a, y1, z1), None, .40)
    M.quad(RUBBLE, (a, y0, z0), (a, y1, z0), (a, y1, z1), (a, y0+.09, z1), None, dark)
    M.quad(RUBBLE, (b, y1, z0), (b, y0, z0), (b, y0+.09, z1), (b, y1, z1), None, dark)
    M.quad(PAVE, (a, y0, z0), (b, y0, z0), (b, y1, z0), (a, y1, z0), None, .6)
    M.quad(SLAB, (a, y1, z1), (b, y1, z1), (b, y0, z1), (a, y0, z1), None, .3)
    block(M, (a-.35, -HALF-.14, z1-.02), (b+.35, -HALF+.3, z1+.22), R, tone(R, .82), show="nsewtb")       # its lintel
    # a slab that stood over the mouth leans beside it
    t = math.radians(68)
    lean = np.array([[1, 0, 0], [0, math.cos(t), -math.sin(t)], [0, math.sin(t), math.cos(t)]])
    block(M, (-.6, -.42, -.06), (.6, .42, .06), R, tone(R, .80), turn=(lean, np.array([b+.95, -HALF-.42, .34])), show="nsewtb")
    M.hull([lean @ np.array([x, y, z])+(b+.95, -HALF-.42, .34) for x in (-.6, .6) for y in (-.42, .42) for z in (-.06, .06)])
    body(M, 0, 10, -HALF+d, HALF)
    body(M, 0, a, -HALF, -HALF+d)
    body(M, b, 10, -HALF, -HALF+d)
    M.solid(((a+b)/2, -HALF+d/2-.1, (z0+BED)/2), (b-a, d+.2, z0-BED))
    M.solid(((a+b)/2, -HALF+d/2, (z1+DECK)/2), (b-a, d, DECK-z1))
    wet(M)
    bollard(M, R, 8.6, 1.95)
    return M


def steps():
    """x 0 to 10. A flight goes down into the water along its south side, for divers and for unloading a low boat."""
    M, R = mesh.Mesh(), rand("ysan steps")
    side(M, R, 0, 10, 1)
    side(M, R, 0, 10, -1)
    coping(M, R, 0, 10, 1)
    coping(M, R, 0, 10, -1)
    deck(M, 0, 10)
    body(M, 0, 10)
    wide, rise, run, n = 1.45, .20, .37, 16
    y0 = -HALF-wide
    for k in range(n):
        x = 1.4+k*run
        z = DECK-(k+1)*rise
        block(M, (x, y0, z-.55), (x+run+.05, -HALF+.35, z), R, tone(R, .74), show="set")
    xe = 1.4+n*run
    M.quad(RUBBLE, (.6, y0, BED), (xe, y0, BED), (xe, y0, DECK-n*rise-.2), (.6, y0, DECK-.45), [(p[0]/4, p[1]/4) for p in ((.6, BED), (xe, BED), (xe, DECK-n*rise-.2), (.6, DECK-.45))], .92)
    M.quad(RUBBLE, (xe, y0, BED), (xe, -HALF+.6, BED), (xe, -HALF+.6, DECK-n*rise-.2), (xe, y0, DECK-n*rise-.2), None, .9)
    M.quad(RUBBLE, (.6, -HALF+.6, BED), (.6, y0, BED), (.6, y0, DECK-.42), (.6, -HALF, DECK-.42), None, .9)
    block(M, (.58, y0, DECK-.42), (1.44, -HALF-.08, DECK), R, tone(R, .82), show="nsewt")
    M.solid((1., (y0-HALF)/2, (DECK+BED)/2), (.84, wide, DECK-BED))
    M.hull([(x, y, z) for x, z in ((1.42, DECK-.02), (xe, DECK-n*rise), (xe, BED), (1.42, BED)) for y in (y0, -HALF)])
    wet(M)
    bollard(M, R, .35, 1.95)
    bollard(M, R, 8.9, -1.95)
    return M


def hoist():
    """x 0 to 10. The loading reach: two shear legs lean out over the north side with a block in the sling."""
    M, R = mesh.Mesh(), rand("ysan hoist")
    for s in (-1, 1):
        side(M, R, 0, 10, s)
        coping(M, R, 0, 10, s)
    deck(M, 0, 10)
    body(M, 0, 10)
    wet(M)
    head = np.array([5., 3.75, DECK+7.6])
    for s in (-1, 1):
        foot = np.array([5.+s*1.9, 1.35, DECK])
        block(M, (foot[0]-.36, .99, DECK-.04), (foot[0]+.36, 1.71, DECK+.16), R, tone(R, .74))
        end = head+(head-foot)*.055+np.array([-s*.12, 0, 0])
        craft.member(M, foot+(0, 0, .12), end, .30, .30, WOOD, "b1", col=.88, seed=s+3, taper=.72)
        M.hull([foot+(dx, dy, .1) for dx in (-.15, .15) for dy in (-.15, .15)]+[head+(dx, dy, 0) for dx in (-.12, .12) for dy in (-.12, .12)])
    craft.lashing(M, head-(0, .06, .1), head-(5, 1.35, DECK), .58, .34, 7, .030, ROPE)
    beam(M, (5-1.28, 2.10, DECK+2.55), (5+1.28, 2.10, DECK+2.55), .14, .16, R)
    anchor = np.array([5., -1.9, DECK+.18])       # the back stay, made fast to a ring stone on the far side
    block(M, (4.45, -2.35, DECK-.02), (5.55, -1.45, DECK+.42), R, tone(R, .74))
    M.solid((5, -1.9, DECK+.2), (1.1, .9, .44))
    craft.rope(M, craft.sag(head+(0, -.1, .1), anchor+(0, 0, .3), .12, 14), .028, ROPE, sides=5)
    craft.turns(M, anchor+(0, 0, .02), (1, 0, 0), .92, .46, 5, .026, ROPE)
    # block and fall, and the stone that is going aboard
    z = DECK+2.05
    beam(M, head+(0, .02, -.30), head+(0, .02, -.72), .20, .13, R)
    for dx in (-.05, .05):
        craft.rope(M, [head+(dx, .02, -.7), np.array([5+dx, 3.77, z+1.35])], .020, ROPE, sides=5, tail=False)
    beam(M, (5, 3.77, z+1.38), (5, 3.77, z+1.02), .18, .12, R)
    block(M, (4.36, 3.34, z-.62), (5.64, 4.20, z), R, tone(R, .82), show="nsewtb")
    for dx in (-.38, .38):
        for dy in (-.45, .45):
            craft.rope(M, [np.array([5, 3.77, z+1.05]), np.array([5+dx, 3.77+dy, z+.01])], .020, ROPE, sides=5, tail=False)
        craft.turns(M, (5+dx, 3.77, z-.31), (1, 0, 0), .90, .66, 2, .022, ROPE)
    M.solid((5, 3.77, z-.31), (1.28, .86, .62))
    craft.rope(M, [head+(-.12, -.1, -.5), np.array([3.35, 1.75, DECK+1.1]), np.array([3.2, 1.55, DECK+.95])], .022, ROPE, sides=5)
    for dz in (0, .045, .09):       # the fall's tail, coiled on the deck
        a = np.linspace(0, math.tau, 13)
        craft.rope(M, [np.array([2.6+(.34-dz)*math.cos(t), .9+(.34-dz)*math.sin(t), DECK+.03+dz]) for t in a], .024, ROPE, sides=4, tail=False)
    bollard(M, R, .8, 1.95)
    bollard(M, R, 9.1, 1.95)
    return M


def end():
    """x 0 to 8. The outer end: a bench stone, the rail of knotted cords for sailors lost at sea."""
    M, R = mesh.Mesh(), rand("ysan end")
    for s in (-1, 1):
        side(M, R, 0, 8, s)
        coping(M, R, 0, 8-.7, s)
    deck(M, 0, 7.4)
    for i in range(4):
        y0 = -HALF-.07+i*(2*HALF+.14)/4
        block(M, (7.3, y0+.012, DECK-.42), (8.07, y0+(2*HALF+.14)/4-.012, DECK+.01), R, tone(R, .80), show="nsewt")
    close(M, 8, 1)
    body(M, 0, 8)
    wet(M)
    # the rail stands along the south edge
    x0, x1, y = 2.6, 6.0, -2.12
    for x in (x0, (x0+x1)/2, x1):
        beam(M, (x, y, DECK-.05), (x, y, DECK+1.42), .13, .13, R)
        block(M, (x-.2, y-.2, DECK-.03), (x+.2, y+.2, DECK+.12), R, tone(R, .74))
        M.solid((x, y, DECK+.7), (.16, .16, 1.42))
    beam(M, (x0-.22, y, DECK+1.36), (x1+.22, y, DECK+1.36), .10, .09, R)
    M.solid(((x0+x1)/2, y, DECK+1.36), (x1-x0+.4, .1, .1))
    x = x0+.2
    while x < x1-.1:
        L = R.uniform(.45, 1.05)
        z = DECK+1.31
        dy = R.uniform(-.03, .03)
        craft.rope(M, [np.array([x, y+dy, z+.10]), np.array([x+.01, y+dy*.5, z-L*.5]), np.array([x+R.uniform(-.03, .03), y, z-L])], .013, ROPE, sides=4, col=R.uniform(.7, 1.))
        craft.turns(M, (x, y, z+.05), (1, 0, 0), .12, .11, 2, .013, ROPE, col=.9)
        for k in range(R.choice((2, 3, 3, 4))):       # one knot for each year since
            craft.turned(M, (x, y+dy*.5, z-.16-k*.13), (0, 0, 1), [(0, .014), (.02, .030), (.045, .030), (.065, .014)], ROPE, "rope", sides=5, cap=False)
        x += R.uniform(.17, .30)
        if any(abs(x-p) < .13 for p in (x0, (x0+x1)/2, x1)):
            x += .2
    block(M, (3.4, 1.55, DECK-.02), (5.2, 2.15, DECK+.44), R, tone(R, .82))       # the bench
    M.solid((4.3, 1.85, DECK+.21), (1.8, .6, .46))
    bollard(M, R, 1.0, 1.95)
    bollard(M, R, 6.3, 1.95)
    # the light at the end, for a boat coming in after dark
    x, y = 6.95, -2.05
    beam(M, (x, y, DECK-.05), (x, y, DECK+2.75), .16, .16, R)
    block(M, (x-.27, y-.27, DECK-.03), (x+.27, y+.27, DECK+.24), R, tone(R, .74))
    beam(M, (x-.02, y, DECK+2.62), (x+.72, y, DECK+2.62), .09, .11, R)
    beam(M, (x+.05, y, DECK+2.15), (x+.46, y, DECK+2.57), .06, .07, R)
    craft.turns(M, (x+.62, y, DECK+2.62), (1, 0, 0), .09, .11, 2, .012, ROPE)
    lamp(M, R, (x+.62, y, DECK+2.57))
    M.solid((x, y, DECK+1.4), (.2, .2, 2.8))
    return M


def kiln():
    """The lime kiln, a white bottle 6 m high. The draw mouth looks south (-y); the bed in it holds the coals."""
    M, R = mesh.Mesh(), rand("ysan kiln")
    prof = [(2.75, -.5), (2.72, .35), (2.62, 1.2), (2.42, 2.4), (2.08, 3.6), (1.66, 4.7), (1.42, 5.4), (1.46, 5.8), (1.30, 5.86), (1.12, 5.75), (1.0, 4.9)]
    M.lathe(STONE, (0, 0, 0), prof, n=20, col=[.62, .80, .98, 1, 1, .96, .86, .74, .50, .25, .08], vscale=4., wraps=4)
    M.solid((0, 0, 2.2), (3.9, 3.9, 5.4))
    M.solid((0, 0, 2.2), (3.9, 3.9, 5.4), math.pi/4)
    M.solid((0, 0, 5.1), (2.4, 2.4, 1.4))
    # hoops of withy round the shell, against the heat
    for r, z in ((2.56, 1.55), (2.31, 2.85), (1.89, 4.0)):
        a = np.linspace(0, math.tau, 25)
        craft.rope(M, [np.array([(r+.03)*math.cos(t), (r+.03)*math.sin(t), z]) for t in a], .05, ROPE, "bark", sides=5, col=.8, tail=False)
    # the draw mouth: two piers, a lintel and a hood of blocks standing out of the shell
    w, front, back = .62, -3.55, -2.3
    for s in (-1, 1):
        z = -.45
        for k in range(4):
            h = (.55, .50, .50, .48)[k]
            lo, hi = sorted((s*w, s*(w+.62-.03*(k % 2))))
            block(M, (lo, front-.03*(k % 2), z), (hi, back, z+h), R, tone(R, .74)*(.8 if k < 1 else 1.), show="nsewt")
            z += h
        lo, hi = sorted((s*w, s*(w+.62)))
        M.solid(((lo+hi)/2, (front+back)/2, z/2-.2), (.62, back-front, z+.45))
    block(M, (-w-.72, front-.08, 1.58), (w+.72, back+.2, 2.02), R, tone(R, .82), show="nsewtb")
    block(M, (-w-.35, front+.12, 2.02), (w+.35, back+.35, 2.36), R, tone(R, .82), show="nsewt")
    M.solid((0, (front+back)/2, 1.9), (2*w+1.4, back-front+.2, .9))
    M.quad(RUBBLE, (-w, back-.12, .5), (w, back-.12, .5), (w, back-.12, 1.6), (-w, back-.12, 1.6), None, .22)
    block(M, (-w+.01, front+.10, -.4), (w-.01, back, .60), R, np.array([.52, .47, .42]), show="st")       # the bed, scorched
    M.solid((0, (front+back)/2, .1), (2*w, back-front-.1, 1.0))

    def soot(P, N):
        d = np.hypot(P[:, 0]/.9, (P[:, 2]-1.9)/1.1)
        k = np.where((P[:, 1] < -2.0) & (P[:, 2] > .55), np.interp(d, [.2, 1.5], [.55, 1.]), 1.)
        run = np.clip((P[:, 2]-3.2)/2.6, 0, 1)*(.5+.5*np.sin(np.arctan2(P[:, 1], P[:, 0])*7+1.3))
        g = np.clip((.9-P[:, 2])/1.2, 0, 1)
        return (k*(1-.28*run))[:, None]*(1-g[:, None]*np.array([.30, .22, .38]))
    M.shade(soot)
    return M


def shed():
    """The loading shed, open on every side: six posts and a reed roof. x is its length; the lane side is south."""
    M, R = mesh.Mesh(), rand("ysan shed")
    L, W, eave, ridge = 2.9, 2.0, 2.35, 3.95
    for x in (-2.6, 0, 2.6):
        for y in (-1.75, 1.75):
            block(M, (x-.24, y-.24, -.4), (x+.24, y+.24, .12), R, tone(R, .74), show="nsewt")
            beam(M, (x, y, .10), (x, y, eave+.05), .20, .20, R)
            M.solid((x, y, 1.1), (.24, .24, 2.9))
        beam(M, (x, -2.0, eave+.10), (x, 2.0, eave+.10), .18, .20, R)
        beam(M, (x, 0, eave+.2), (x, 0, ridge-.10), .15, .15, R)
        for s in (-1, 1):
            craft.turns(M, (x, s*1.75, eave+.02), (0, 0, 1), .22, .22, 4, .022, ROPE)
    for y in (-1.75, 1.75):
        beam(M, (-3.0, y, eave+.28), (3.0, y, eave+.28), .16, .16, R)
    beam(M, (-3.05, 0, ridge-.12), (3.05, 0, ridge-.12), .16, .16, R)
    slope = (ridge-eave-.28)/1.75
    for i in range(9):
        x = -2.85+i*.7125
        for s in (-1, 1):
            craft.member(M, (x, 0, ridge-.02), (x, s*2.35, ridge-.02-2.35*slope), .08, .08, WOOD, "b3", arris=0, col=.8, seed=i)
    # the reed: two coats a side, each stepping down, thick at the eaves
    for s in (-1, 1):
        run = math.hypot(1, slope)
        n = np.array([0, s*slope, 1])/run
        at = lambda x, t, h: np.array([x, s*t, ridge+.02-t*slope])+n*h
        va, vb = ROPE.v("thatch", 0), ROPE.v("thatch", 1)
        lanes = 5
        for t0, t1, h0, h1 in ((-.05, 1.05, .22, .30), (.95, 1.85, .14, .27), (1.72, 2.62, .10, .24)):
            for i in range(lanes):
                x0, x1 = -3.3+i*6.6/lanes, -3.3+(i+1)*6.6/lanes
                u0 = R.random()
                u1 = u0+(t1-t0)*run/2
                j0, j1 = R.uniform(-.05, .05), R.uniform(-.05, .05)
                a, b, c, d = at(x0, t1+j0, h1), at(x1, t1+j1, h1), at(x1, t0, h0), at(x0, t0, h0)
                uv = [(u1, va), (u1, vb), (u0, vb), (u0, va)]
                a2, b2 = at(x0, t1+j0-.06, h1-.17), at(x1, t1+j1-.06, h1-.17)
                if s > 0:
                    a, b, c, d, uv = b, a, d, c, [uv[1], uv[0], uv[3], uv[2]]
                    a2, b2 = b2, a2
                M.quad(FIBRE, a, b, c, d, uv, [.80, .80, 1., 1.])
                e = .17/2
                M.quad(FIBRE, a2, b2, b, a, [(uv[0][0]+e, uv[0][1]), (uv[1][0]+e, uv[1][1]), uv[1], uv[0]], .55)
        u0 = .3       # its underside, and its two cut ends
        P = [at(-3.3, 2.5, .05), at(3.3, 2.5, .05), at(3.3, -.05, .05), at(-3.3, -.05, .05)]
        if s < 0:
            P = P[::-1]
        va, vb = ROPE.v("reed", 0), ROPE.v("reed", 1)
        for i in range(lanes):
            f, g = i/lanes, (i+1)/lanes
            q = [P[0]*(1-f)+P[1]*f, P[0]*(1-g)+P[1]*g, P[3]*(1-g)+P[2]*g, P[3]*(1-f)+P[2]*f]
            M.quad(FIBRE, *q, [(0, va), (0, vb), (1.45, vb), (1.45, va)], .50)
        for x, w in ((-3.3, -1), (3.3, 1)):
            q = [at(x, -.05, .05), at(x, 2.55, .05), at(x, 2.60, .24), at(x, -.05, .22)]
            if (w > 0) != (s > 0):
                q = q[::-1]
            M.quad(FIBRE, *q, [(0, va), (1.4, va), (1.4, va+.05), (0, va+.05)], .6)
    craft.rope(M, [np.array([x, 0, ridge+.33+.03*math.sin(x*3)]) for x in np.linspace(-3.35, 3.35, 9)], .15, ROPE, "thatch", sides=7, col=.85)
    M.hull([(x, y, z) for x in (-3.3, 3.3) for y, z in ((-2.6, eave-.15), (2.6, eave-.15), (0, ridge+.35), (0, ridge+.05), (-2.6, eave+.1), (2.6, eave+.1))])
    for x in (-2.45, 2.45):       # two lanterns of reed and horn, hung from the eave beam
        lamp(M, R, (x, -1.86, 2.52))
    return M


def lamp(M, R, at):
    x, y, z = at
    craft.rope(M, [np.array([x, y, z]), np.array([x, y, z-.38])], .010, ROPE, sides=4, tail=False)
    craft.turned(M, (x, y, z-.42), (0, 0, 1), [(0, .13), (.03, .10), (.07, .03)], WOOD, "b4", sides=8)
    craft.turned(M, (x, y, z-.76), (0, 0, 1), [(0, .09), (.03, .12), (.05, .12)], WOOD, "b4", sides=8)
    M.lathe("glow", (x, y, z-.71), [(.085, 0), (.105, .14), (.085, .29)], n=8, col=1., wraps=1, vscale=1.)
    for i in range(4):
        a = i*math.pi/2+.4
        beam(M, (x+.108*math.cos(a), y+.108*math.sin(a), z-.73), (x+.108*math.cos(a), y+.108*math.sin(a), z-.40), .018, .018, R, arris=0)


def platform():
    """The short platform a tent stands on: cypress boards on eight stub posts, one step at its south side."""
    M, R = mesh.Mesh(), rand("ysan platform")
    X, Y, T = 3.35, 3.4, .42
    for x in (-3.1, -1.05, 1.05, 3.1):
        for y in (-3.1, 0, 3.1):
            craft.turned(M, (x, y, -.75), (0, 0, 1), [(0, .13), (T+.62, .12)], WOOD, "b5", sides=7, col=.7, cap=False)
    for y in (-3.1, 0, 3.1):
        beam(M, (-X, y, T-.13), (X, y, T-.13), .14, .16, R)
    x = -X
    while x < X-.02:
        w = min(R.uniform(.22, .34), X-x)
        e = R.uniform(0, .10)
        beam(M, (x+w/2, -Y-e, T-.025), (x+w/2, Y+R.uniform(0, .1), T-.025), w-.014, .05, R, arris=.006)
        x += w
    block(M, (-.8, -Y-.62, -.3), (.8, -Y-.12, .20), R, tone(R, .80), show="nsewt")
    M.solid((0, 0, T-.2), (2*X, 2*Y, .4))
    M.solid((0, -Y-.37, -.05), (1.6, .5, .5))
    M.shade(lambda P, N: np.where(P[:, 2] < T-.06, np.interp(P[:, 2], [-.1, T-.06], [.45, .7]), 1.))
    return M


def sacks():
    """Quicklime in tied reed baskets, white at the rims."""
    M, R = mesh.Mesh(), rand("ysan lime")
    for x, y, s in ((0, 0, 1.), (.62, .1, .92), (.28, .56, .95), (-.55, .42, .88)):
        M.lathe(FIBRE, (x, y, 0), [(.20*s, 0), (.29*s, .18*s), (.30*s, .38*s), (.25*s, .50*s), (.27*s, .54*s)], n=10, col=[.6, .85, .95, 1., 1.], wraps=1, vscale=2.)
        M.lathe(STONE, (x, y, 0), [(.255*s, .485*s), (.13*s, .56*s), (.01, .60*s)], n=8, col=1.)
        M.solid((x, y, .27*s), (.46*s, .46*s, .55*s))
    return M


def hearth():
    """The landing's cook fire: a ring of offcuts and a bar on two stones, the pot hung from the bar over its own fire (the held cooking spit is Nordic)."""
    M, R = mesh.Mesh(), rand("ysan hearth")
    for i in range(9):
        a = i*math.tau/9+R.uniform(-.06, .06)
        block(M, (-.21, -.13, -.16), (.21, .13, R.uniform(.13, .20)), R, tone(R, .62)*np.array([.86, .82, .78]), turn=(spin(a+math.pi/2), np.array([.66*math.cos(a), .66*math.sin(a), 0])))
    M.poly(RUBBLE, [(.56*math.cos(i*math.tau/10), .56*math.sin(i*math.tau/10), .06) for i in range(10)], None, .22)
    for s in (-1, 1):
        block(M, (s*1.02-.17, -.17, -.25), (s*1.02+.17, .17, 1.10), R, tone(R, .72))
        M.solid((s*1.02, 0, .45), (.34, .34, 1.35))
        craft.turns(M, (s*1.02, 0, 1.14), (1, 0, 0), .09, .09, 3, .016, ROPE)
    craft.turned(M, (-1.25, 0, 1.155), (1, 0, 0), [(0, .035), (2.5, .035)], WOOD, "b6", sides=7, col=.55)
    for s in (-1, 1):       # two hooks of withy down to the pot's ears
        craft.rope(M, [np.array([s*.223, 0, 1.19]), np.array([s*.223, .01, 1.10])], .012, ROPE, sides=4, col=.5)
    M.solid((0, 0, .06), (1.5, 1.5, .24))
    return M


def banker():
    """The mason's bench: a block half dressed on two stones, its waste round its foot."""
    M, R = mesh.Mesh(), rand("ysan banker")
    for x in (-.42, .42):
        block(M, (x-.17, -.36, -.2), (x+.17, .36, .30), R, tone(R, .72))
    block(M, (-.72, -.40, .30), (.24, .40, .88), R, tone(R, .9), wear=.008)
    block(M, (.24, -.44, .28), (.76, .43, .93), R, tone(R, .72), wear=.07)       # the end still rough from the quarry
    for i in range(16):
        a, d, h = R.uniform(0, math.tau), R.uniform(.55, 1.25), R.uniform(.02, .06)
        block(M, (-h*1.5, -h, -.02), (h*1.5, h, h), R, tone(R, .85), wear=.012, turn=(spin(R.uniform(0, 3)), np.array([d*math.cos(a)*1.1, d*math.sin(a)*.8, 0.])))
    M.solid((0, 0, .45), (1.5, .86, .92))
    M.shade(lambda P, N: np.interp(P[:, 2], [0, .3, .9], [.7, .85, 1.]))
    return M


def odd(name, rows):
    """Loose blocks set down on the way to a pile: (middle x, y, base, size x, y, z, turn)."""
    M, R = mesh.Mesh(), rand("ysan "+name)
    for x, y, z, w, d, h, a in rows:
        block(M, (-w/2, -d/2, 0), (w/2, d/2, h), R, tone(R, .72), turn=(spin(a), np.array([x, y, z+h/2])), show="nsewt")
        M.solid((x, y, z+h/2), (w, d, h), a)
    M.shade(lambda P, N: np.interp(P[:, 2], [0, .4, 1.2], [.66, .88, 1.]))
    return M


def pieces():
    return dict(Hearth=hearth(), Banker=banker(), OddA=odd("odd a", [(0, 0, -.12, 1.36, .96, .96, .1), (1.42, .25, -.2, 1.36, .96, .96, -.35), (.55, .1, .84, 1.12, .72, .72, .3)]),
                OddB=odd("odd b", [(0, 0, -.1, 1.12, .72, .72, 0), (.2, 1.05, -.22, 1.12, .74, .72, .5)]),
                JettyRoot=root(), JettySteps=steps(), JettyHoist=hoist(), JettyEnd=end(), Kiln=kiln(), Shed=shed(), Platform=platform(), Lime=sacks())
