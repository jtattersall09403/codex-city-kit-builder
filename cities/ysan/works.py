"""What Ysan is besides its stone: the straight dry-stone jetty, the white lime kiln, the loading shed, the shear legs, the
tents' platforms and the rail of knotted cords. Metres; the jetty runs east from its root, its deck DECK over the water.
"""
import math

import numpy as np

from stock import SEA, FIBRE, PAVE, ROPE, RUBBLE, SLAB, STONE, WET, WOOD, beam, block, craft, mesh, rand, spin, tone

DECK, HALF, BATTER, BED = 1.25, 2.5, .10, -5.4       # over the water; half its width; the sides' lean; the foot of the stone
HOLLOW = (6.6, 8.3, .12, 1.02, 1.25)                  # the hollow in the root's south side: x0, x1, floor, head, depth
FIRES = dict(HeadHall=[dict(kind="lantern", at=(0, -2.2, 1.0+3.47-.59), light=True, fixture="lantern")],
             Kiln=[dict(kind="coals", at=(0, -3.05, .62), width=.95, light=True, light_at=(0, -3.75, 1.15), fixture="kiln"),
                   dict(kind="smoke", at=(0, 0, 6.1), light=False, why="smoke from the kiln's head", fixture="built in")],
             JettyEnd=[dict(kind="lantern", at=(7.57, -2.05, 1.25+2.57-.59), light=True, fixture="lantern")],
             Hearth=[dict(kind="cook", at=(0, 0, .07), width=.95, light=True, light_at=(0, 0, .9), fixture="ARGYsaHearth")],
             Shed=[dict(kind="lantern", at=(-2.45, -1.86, 1.93), light=True, fixture="lantern"), dict(kind="lantern", at=(2.45, -1.86, 1.93), light=False, why="its glass glows; the lantern 4.9 m beside it lights them both", fixture="lantern")])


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
    ends = [x0, *(v for g in gaps for v in g), x1]
    lo, hi = sorted((s*(HALF-.62), s*(HALF+.07)))
    for x, xe in zip(ends[::2], ends[1::2]):
        while x < xe-.02:
            L = min(R.uniform(1.0, 1.8), xe-x)
            if xe-x-L < .5:
                L = xe-x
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
    bollard(M, R, 8.9, 1.95)       # and one on the north
    return M


def hoist():
    """x 0 to 10. The loading reach: two shear legs near its outer end, clear of the view of the giant and its head from the jetty's end, lean out over the north side with a block in the sling."""
    M, R = mesh.Mesh(), rand("ysan hoist")
    for s in (-1, 1):
        side(M, R, 0, 10, s)
        coping(M, R, 0, 10, s)
    deck(M, 0, 10)
    body(M, 0, 10)
    wet(M)
    c = 7.9
    head = np.array([c, 3.75, DECK+10.6])       # the tallest timber at Ysan
    for s in (-1, 1):
        foot = np.array([c+s*1.6, 1.35, DECK])
        block(M, (foot[0]-.36, .99, DECK-.04), (foot[0]+.36, 1.71, DECK+.16), R, tone(R, .74))
        end = head+(head-foot)*.055+np.array([-s*.12, 0, 0])
        craft.member(M, foot+(0, 0, .12), end, .36, .36, WOOD, "b1", col=.88, seed=s+3, taper=.72)
        M.hull([foot+(dx, dy, .1) for dx in (-.18, .18) for dy in (-.18, .18)]+[head+(dx, dy, 0) for dx in (-.12, .12) for dy in (-.12, .12)])
    craft.lashing(M, head-(0, .06, .1), head-(c, 1.35, DECK), .58, .34, 7, .030, ROPE)
    beam(M, (c-1.08, 2.10, DECK+2.55), (c+1.08, 2.10, DECK+2.55), .14, .16, R)
    anchor = np.array([c, -1.9, DECK+.18])       # the back stay, made fast to a ring stone on the far side
    block(M, (c-.55, -2.35, DECK-.02), (c+.55, -1.45, DECK+.42), R, tone(R, .74))
    M.solid((c, -1.9, DECK+.2), (1.1, .9, .44))
    craft.rope(M, craft.sag(head+(0, -.1, .1), anchor+(0, 0, .3), .12, 14), .028, ROPE, sides=5)
    craft.turns(M, anchor+(0, 0, .02), (1, 0, 0), .92, .46, 5, .026, ROPE)
    # block and fall, and the stone that is going aboard
    z = DECK+2.05
    beam(M, head+(0, .02, -.30), head+(0, .02, -.72), .20, .13, R)
    for dx in (-.05, .05):
        craft.rope(M, [head+(dx, .02, -.7), np.array([c+dx, 3.77, z+1.35])], .020, ROPE, sides=5, tail=False)
    beam(M, (c, 3.77, z+1.38), (c, 3.77, z+1.02), .18, .12, R)
    block(M, (c-.64, 3.34, z-.62), (c+.64, 4.20, z), R, tone(R, .82), show="nsewtb")
    for dx in (-.38, .38):
        for dy in (-.45, .45):
            craft.rope(M, [np.array([c, 3.77, z+1.05]), np.array([c+dx, 3.77+dy, z+.01])], .020, ROPE, sides=5, tail=False)
        craft.turns(M, (c+dx, 3.77, z-.31), (1, 0, 0), .90, .66, 2, .022, ROPE)
    M.solid((c, 3.77, z-.31), (1.28, .86, .62))
    craft.rope(M, [head+(-.12, -.1, -.5), np.array([c-1.65, 1.75, DECK+1.1]), np.array([c-1.8, 1.55, DECK+.95])], .022, ROPE, sides=5)
    for dz in (0, .045, .09):       # the fall's tail, coiled on the deck
        a = np.linspace(0, math.tau, 13)
        craft.rope(M, [np.array([c-2.4+(.34-dz)*math.cos(t), .9+(.34-dz)*math.sin(t), DECK+.03+dz]) for t in a], .024, ROPE, sides=4, tail=False)
    bollard(M, R, .8, -1.95)       # a berth on the south side
    bollard(M, R, 9.1, -1.95)
    return M


ARCH = dict(x=3.6, w=1.9, floor=-1.05, spring=.05, crown=.78, deep=1.75, door=(1.2, 1.72))       # the last arch, in the north side of the outer end


def arch(M, R):
    """The old temple's arch, part of the causeway before anybody mended it: darker than all round it, water to the waist inside, a slab at its back."""
    x, w, f, sp, cr, deep = (ARCH[k] for k in ("x", "w", "floor", "spring", "crown", "deep"))
    y0, y1 = HALF+BATTER*(DECK-.42-f)+.10, HALF-deep
    old = lambda: np.array([.86, .84, .78])*R.uniform(.62, .82)
    n = 9
    P = lambda t, r: np.array([x-(w/2+r)*math.cos(t), 0, sp+(cr-sp+r)*math.sin(t)])
    yo = HALF+.16
    T = np.linspace(0, math.pi, n+1)
    for i in range(n):       # the ring, stone by stone
        a, b = T[i]+.012, T[i+1]-.012
        q = [P(a, 0), P(b, 0), P(b, .36), P(a, .36)]
        c = old()
        out = np.array([0, yo+R.uniform(-.02, .03), 0])
        F = [v+out for v in q]
        mid = sum(F)/4
        F2 = [mid+(v-mid)*.95 for v in F]
        M.quad(SEA, *F2[::-1], [((v[0]+i*.37)/4, v[2]/4) for v in F2[::-1]], c)
        for j in range(4):
            k = (j+1) % 4
            r = [F2[j], F2[k], F[k]-(0, .05, 0), F[j]-(0, .05, 0)]
            g = r if np.cross(r[1]-r[0], r[2]-r[0]) @ (sum(r)/4-mid+(0, .02, 0)) > 0 else r[::-1]
            M.quad(SEA, *g, None, c*.8)
        a, b = T[i], T[i+1]       # the top outside of the ring, back to the wall, and the vault behind it
        A, B = P(a, .36), P(b, .36)
        M.quad(SEA, B+(0, yo-.05, 0), A+(0, yo-.05, 0), A+(0, HALF-.3, 0), B+(0, HALF-.3, 0), None, c*.9)
        A, B = P(a, .03), P(b, .03)
        M.quad(SEA, A+(0, yo-.04, 0), B+(0, yo-.04, 0), B+(0, y1, 0), A+(0, y1, 0), None, [.5, .5, .24, .24])
    for s in (-1, 1):
        xx = x+s*w/2
        z = f
        while z < sp-.05:       # its jambs, under the water
            h = min(R.uniform(.34, .5), sp-z)
            lo, hi = sorted((xx, xx+s*.40))
            block(M, (lo, y0-.62, z), (hi, y0+R.uniform(-.03, .02), z+h), R, old(), show="new", mat=SEA)
            z += h
        q = [(xx, y0-.4, f), (xx, y1, f), (xx, y1, sp+.10), (xx, y0-.4, sp+.10)]
        M.quad(SEA, *(q[::-1] if s > 0 else q)[::-1], None, .42)
    # the wall round the ring, up to the deck, in the same old stone
    zt = DECK-.42
    for s in (-1, 1):
        e, yw = x+s*(w/2+.62), HALF+.05
        L = [(e, yw, sp-.6), (x+s*(w/2+.02), yw, sp-.6)]+[tuple(P(t, .05)+(0, yw, 0)) for t in (T[:6] if s < 0 else T[::-1][:6])]+[(x, yw, zt+.02), (e, yw, zt+.02)]
        L = [np.array(v) for v in L]
        n = sum(np.cross(p-L[0], q-L[0]) for p, q in zip(L[1:], L[2:]))
        M.poly(SEA, L if n[1] > 0 else L[::-1], None, .5)
    z = x-w/2-.36
    while z < x+w/2+.35:
        L = min(R.uniform(.8, 1.2), x+w/2+.36-z)
        L = L if x+w/2+.36-z-L > .4 else x+w/2+.36-z
        block(M, (z+.01, HALF-.62, zt), (z+L-.01, HALF+.10, DECK+R.uniform(-.02, .015)), R, old()*1.1, show="nsewt", mat=SEA)
        z += L
    M.quad(SEA, (x+w/2, y0, f), (x-w/2, y0, f), (x-w/2, y1, f), (x+w/2, y1, f), None, .5)       # its floor
    d, h = ARCH["door"]       # the frame at the back: two jambs, a lintel with a worn face, a sill
    M.quad(SEA, (x+w/2, y1, f), (x-w/2, y1, f), (x-w/2, y1, cr), (x+w/2, y1, cr), None, .28)
    for s in (-1, 1):
        lo, hi = sorted((x+s*d/2, x+s*w/2))
        block(M, (lo, y1-.05, f), (hi, y1+.20, f+h), R, old()*.72, show="new", mat=SEA)
    block(M, (x-w/2-.02, y1-.05, f+h-.012), (x+w/2+.02, y1+.24, cr+.05), R, old()*.72, show="nsewtb", mat=SEA, wear=.012)


def slab():
    """The door in the last arch: one dark slab with a lizard's face worn nearly away. Its hinge edge is at x = 0, its face towards +y, its foot at z = 0."""
    M, R = mesh.Mesh(), rand("ysan slab")
    d, h = ARCH["door"]
    c = np.array([.80, .78, .72])
    block(M, (0, -.14, 0), (d, 0, h), R, c, show="nsewtb", mat=SEA, wear=.03)
    face(M, (d/2, .004, h*.60), .46, c)
    for z in (.32, 1.44):       # stone knuckles on the hinge side
        M.lathe(SEA, (.035, .015, z-.11), [(.045, 0), (.055, .03), (.055, .19), (.045, .22)], n=7, col=.7, wraps=1, vscale=1.)
    M.solid((d/2, -.07, h/2), (d, .14, h))
    return M


def face(M, at, r, c):
    """A worn lizard's face in low relief on a wall that looks +y: brow, two ringed eyes, a long snout with its nostrils."""
    x, y, z = at
    def lump(cx, cz, w, h, out, col=1.):
        F = [(cx-w/2, cz-h/2), (cx+w/2, cz-h/2), (cx+w/2, cz+h/2), (cx-w/2, cz+h/2)]
        k = min(w, h)*.32
        I = [(a+(k if a < cx else -k), b+(k if b < cz else -k)) for a, b in F]
        q = lambda p, o: (x+p[0]*r, y+o, z+p[1]*r)
        M.quad(SEA, *[q(p, out) for p in I[::-1]], None, c*col)
        for i in range(4):
            j = (i+1) % 4
            M.quad(SEA, q(F[j], 0), q(F[i], 0), q(I[i], out), q(I[j], out), None, c*col*.8)
    lump(0, .52, 1.5, .34, .035)
    lump(0, -.12, .56, 1.15, .06)
    lump(0, -.66, .74, .34, .075)
    for s in (-1, 1):
        lump(s*.52, .16, .44, .44, .05)
        lump(s*.52, .16, .20, .20, .062, .45)
        lump(s*.16, -.66, .12, .12, .082, .4)
        lump(s*.66, -.36, .30, .5, .025, .9)


def lid():
    """The lid of the shaft in the giant's seat: a square slab with four worn hand holds, middle at 0, its top at z = .16."""
    M, R = mesh.Mesh(), rand("ysan lid")
    c = np.array([.82, .80, .74])
    block(M, (-.63, -.63, -.02), (.63, .63, .16), R, c, show="nsewt", mat=SEA, wear=.03)
    for i in range(4):
        a = i*math.pi/2
        t, n = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
        p = lambda u, v, o: (*(n*v+t*u), .164+o)
        M.quad(SEA, p(-.2, .36, 0), p(.2, .36, 0), p(.16, .47, .035), p(-.16, .47, .035), None, c*.9)
        M.quad(SEA, p(.2, .36, -.0), p(-.2, .36, -.0), p(-.18, .30, 0), p(.18, .30, 0), None, c*.35)
    M.solid((0, 0, .07), (1.26, 1.26, .18))
    return M


def end():
    """x 0 to 8. The outer end: a bench stone, the rail of knotted cords for sailors lost at sea."""
    M, R = mesh.Mesh(), rand("ysan end")
    a, b = ARCH["x"]-ARCH["w"]/2-.36, ARCH["x"]+ARCH["w"]/2+.36
    side(M, R, 0, 8, -1)
    side(M, R, 0, 8, 1, [(a, b, ARCH["floor"], DECK-.42)])
    coping(M, R, 0, 8-.7, -1)
    coping(M, R, 0, 8-.7, 1, [(a, b)])
    deck(M, 0, 7.4)
    arch(M, R)
    for i in range(4):
        y0 = -HALF-.07+i*(2*HALF+.14)/4
        block(M, (7.3, y0+.012, DECK-.42), (8.07, y0+(2*HALF+.14)/4-.012, DECK+.01), R, tone(R, .80), show="nsewt")
    close(M, 8, 1)
    y1, y2 = HALF-ARCH["deep"], HALF
    body(M, 0, 8, -HALF, y1)
    body(M, 0, a+.36, y1, y2)
    body(M, b-.36, 8, y1, y2)
    M.solid(((a+b)/2, (y1+y2)/2+.1, (ARCH["floor"]+BED)/2), (b-a, y2-y1+.2, ARCH["floor"]-BED))
    M.solid(((a+b)/2, (y1+y2)/2, (DECK+ARCH["crown"])/2+.06), (b-a, y2-y1, DECK-ARCH["crown"]-.12))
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
    block(M, (.95, 1.55, DECK-.02), (2.75, 2.15, DECK+.44), R, tone(R, .82))       # the bench
    M.solid((1.85, 1.85, DECK+.21), (1.8, .6, .46))
    bollard(M, R, .35, 1.95)
    bollard(M, R, 5.2, 1.95)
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
    M.lathe(RUBBLE, (0, 0, 0), prof, n=20, col=[np.array(c)*(1., .98, .92) for c in (.66, .88, 1., 1., .98, .84, .55, .36, .28, .18, .08)], vscale=4., wraps=4)       # rough stones under a coat of lime, worn thin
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

    stage(M, R)
    for k in range(60):       # lime raked out of the draw mouth, and the burnt stone thrown to its side
        a, t = R.uniform(-.9, .9), R.random()**.7
        haulchip(M, R, (1.0+.9*t)*math.sin(a)+(1.55 if k > 42 else 0), front-.25-1.5*t*math.cos(a)*.8, R.uniform(.04, .10), np.array([1.1, 1.09, 1.06]) if k < 43 else np.array([.34, .31, .29]))
    n = 12
    A = np.linspace(-1.35, 1.35, n)
    G = np.array([[(r*(1+.12*math.sin(5*a+r))*math.sin(a)*1.1, front+.12-r*math.cos(a)*1.1-.02, z) for a in A] for r, z in ((.02, .66), (.55, .60), (1.05, .49), (1.55, .30))])       # the ground stands .4 over the kiln's foot here
    M.grid(STONE, G, G[..., :2]/4, np.array([1.05, 1.0, .92, .80])[:, None, None]*np.array([1., .99, .96])*np.ones(G.shape), flip=True)

    def soot(P, N):
        d = np.hypot(P[:, 0]/.9, (P[:, 2]-1.9)/1.1)
        k = np.where((P[:, 1] < -2.0) & (P[:, 2] > .55), np.interp(d, [.2, 1.5], [.55, 1.]), 1.)
        run = np.clip((P[:, 2]-3.2)/2.6, 0, 1)*(.5+.5*np.sin(np.arctan2(P[:, 1], P[:, 0])*7+1.3))
        g = np.clip((.9-P[:, 2])/1.2, 0, 1)
        return (k*(1-.28*run))[:, None]*(1-g[:, None]*np.array([.30, .22, .38]))
    M.shade(soot)
    return M


def haulchip(M, R, x, y, s, col):
    from haul import shard
    shard(M, R, x, y, s, .47, STONE, col)


def stage(M, R):
    """The charging stage behind the kiln: its burden goes in from the top, a basket at a time, up a cleated ramp and off a deck at the lip."""
    a = math.radians(128)
    out, side = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0])
    up = np.array([0, 0, 1.])
    top, r0, r1, w = 5.35, 1.62, 3.35, .95
    p = lambda r, s, z: out*r+side*s+up*z
    for r in (r0+.25, r1):
        for s in (-w, w):
            foot = p(r+(.75 if r < 2 else .25), s*1.12, -.5) if r > 2 else p(2.95, s*1.12, -.5)
            craft.turned(M, foot, p(r, s, top+1.0)-foot, [(0, .12), (float(np.linalg.norm(p(r, s, top+1.0)-foot)), .085)], WOOD, "b1", sides=7, col=.72)
            craft.turns(M, p(r, s, top-.16), (0, 0, 1), .25, .25, 4, .022, ROPE)
        beam(M, p(r, -w-.25, top-.16), p(r, w+.25, top-.16), .13, .14, R)
    for z0, z1 in ((.5, 2.7), (2.7, top-.3)):       # crossed braces on the outer pair
        for s in (-1, 1):
            craft.turned(M, p(3.62-.05*z0, s*w*1.12, z0), p(3.62-.05*z1, -s*w*1.12, z1)-p(3.62-.05*z0, s*w*1.12, z0), [(0, .055), (float(np.linalg.norm(p(3.62-.05*z1, -s*w*1.12, z1)-p(3.62-.05*z0, s*w*1.12, z0))), .05)], WOOD, "b3", sides=6, col=.75)
    s = -w-.12
    while s < w+.1:
        b = R.uniform(.20, .30)
        beam(M, p(r0-.02+R.uniform(-.05, .05), s+b/2, top-.06), p(r1+.25+R.uniform(-.1, .1), s+b/2, top-.06), b-.018, .055, R, arris=0)
        s += b
    M.solid(p((r0+r1)/2+.1, 0, top-.08), (r1-r0+.2, 2*w+.2, .16), a)
    for s in (-w, w):       # its rail
        beam(M, p(r0+.2, s, top+.92), p(r1+.1, s, top+.92), .07, .07, R)
    # the ladder, wide in the tread, leaning on the deck's outer edge
    f0, f1 = p(r1+2.05, 0, -.4), p(r1+.16, 0, top+.75)
    d = f1-f0
    for s in (-.34, .34):
        craft.turned(M, f0+side*s*1.15, d+side*(s-s*1.15), [(0, .06), (float(np.linalg.norm(d)), .045)], WOOD, "b4", sides=6, col=.85)
    n = 18
    for i in range(1, n):
        c = f0+d*i/n
        beam(M, c-side*.45, c+side*.45, .05, .06, R, arris=0)
        if i % 3 == 0:
            for s in (-.36, .36):
                craft.turns(M, c+side*s, (0, 0, 1), .13, .13, 2, .013, ROPE)
    M.hull([f0+side*s for s in (-.42, .42)]+[f1+side*s-up*.7 for s in (-.42, .42)]+[f0+side*s+out*.12 for s in (-.42, .42)]+[f1+side*s+out*.12-up*.7 for s in (-.42, .42)])
    # a beam over the lip with a basket on its rope
    e = p(r1+.95, .55, top+2.0)
    craft.turned(M, p(r0+.25, w, top+1.0), e-p(r0+.25, w, top+1.0), [(0, .07), (float(np.linalg.norm(e-p(r0+.25, w, top+1.0))), .05)], WOOD, "b2", sides=6, col=.8)
    b = e-up*2.9
    craft.rope(M, [e, b+up*.55], .018, ROPE, sides=5, tail=False)
    craft.turns(M, e, (0, 0, 1), .13, .13, 3, .018, ROPE)
    M.lathe(FIBRE, tuple(b-up*.25), [(.20, 0), (.30, .16), (.31, .36), (.27, .46)], n=10, col=[.6, .85, .95, 1.], wraps=1, vscale=2.)
    M.lathe(STONE, tuple(b-up*.25), [(.27, .42), (.14, .54), (.01, .58)], n=7, col=.9)
    for t in range(3):
        q = np.array([math.cos(t*2.1), math.sin(t*2.1), 0])*.27
        craft.rope(M, [b+up*.56, b+q+up*.20], .010, ROPE, sides=4, tail=False)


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
    va, vb = ROPE.v("thatch", 0), ROPE.v("thatch", 1)
    for s in (-1, 1):       # stalks hang ragged under each coat's edge
        for t, h, m in ((2.60, .10, 34), (1.84, .16, 24), (1.04, .20, 20)):
            for i in range(m):
                x, w, l = -3.28+6.5*(i+R.random())/m, R.uniform(.05, .12), R.uniform(.08, .24)
                q = lambda dx, dt, o: np.array([x+dx, s*(t+dt), ridge+.02-(t+dt)*slope+h+o])
                v = va+(vb-va)*R.uniform(0, .8)
                P = [q(-w, -.05, .02), q(w, -.05, .02), q(w*.3, l, -.03), q(-w*.3, l, -.03)]
                P = P if s < 0 else P[::-1]
                c = R.uniform(.55, .95)
                M.quad(FIBRE, *P[::-1], [(.1+l, v), (.1+l, v+.05), (0, v+.05), (0, v)], c)
                M.quad(FIBRE, *P, [(0, v), (0, v+.05), (.1+l, v+.05), (.1+l, v)], c*.5)
    for i in range(8):       # crossed rods pin the ridge down
        x = -3.0+i*.857+R.uniform(-.06, .06)
        for s in (-1, 1):
            b0, b1 = np.array([x+s*.05, -s*.22, ridge+.62]), np.array([x+s*.05, s*.98, ridge+.36-.98*slope+.08])
            craft.turned(M, b0, b1-b0, [(0, .028), (float(np.linalg.norm(b1-b0)), .034)], WOOD, "b2", sides=5, col=.8)
        craft.turns(M, (x, 0, ridge+.52), (1, 0, 0), .10, .10, 2, .014, ROPE)
    for x in (-2.6, 2.6):       # knees between post and plate
        for y in (-1.75, 1.75):
            beam(M, (x, y, 1.72), (x-math.copysign(.62, x), y, eave+.24), .11, .11, R)
    for s in (-1, 1):       # each side of the roof is solid by itself, as thick as its reed: one block over both hung to a walker's head
        n = np.array([0, s*slope, 1])/math.hypot(1, slope)
        M.hull([np.array([x, s*t, ridge+.02-t*slope])+n*h for x in (-3.3, 3.3) for t in (0, 2.5) for h in (.05, .27)])
    for x in (-2.45, 2.45):       # two lanterns of reed and horn, hung from the eave beam
        lamp(M, R, (x, -1.86, 2.52))
    return M


def lamp(M, R, at, up=0.):
    """up: how far its cord goes on above the point, into the ceiling it hangs from."""
    x, y, z = at
    craft.rope(M, [np.array([x, y, z+up]), np.array([x, y, z-.38])], .010, ROPE, sides=4, tail=False)
    craft.turned(M, (x, y, z-.42), (0, 0, 1), [(0, .13), (.03, .10), (.07, .03)], WOOD, "b4", sides=8)
    craft.turned(M, (x, y, z-.76), (0, 0, 1), [(0, .09), (.03, .12), (.05, .12)], WOOD, "b4", sides=8)
    M.lathe("glow", (x, y, z-.71), [(.085, 0), (.105, .14), (.085, .29)], n=8, col=1., wraps=1, vscale=1.)
    for i in range(4):
        a = i*math.pi/2+.4
        beam(M, (x+.108*math.cos(a), y+.108*math.sin(a), z-.73), (x+.108*math.cos(a), y+.108*math.sin(a), z-.40), .018, .018, R, arris=0)


def platform():
    """The short platform a tent stands on: cypress boards on eight stub posts, one step at its south side."""
    M, R = mesh.Mesh(), rand("ysan platform")
    X, Y, T, FOOT = 3.35, 3.4, .42, 3.4       # driven deep: at the shore the bank falls 2.5 m under its outer corner
    for x in (-3.1, -1.05, 1.05, 3.1):
        for y in (-3.1, 0, 3.1):
            craft.turned(M, (x, y, -FOOT), (0, 0, 1), [(0, .14), (T+FOOT-.13, .12)], WOOD, "b5", sides=7, col=.7, cap=False)
    for y in (-3.1, 0, 3.1):
        beam(M, (-X, y, T-.13), (X, y, T-.13), .14, .16, R)
    x = -X
    while x < X-.02:
        w = min(R.uniform(.22, .34), X-x)
        e = R.uniform(0, .10)
        beam(M, (x+w/2, -Y-e, T-.025), (x+w/2, Y+R.uniform(0, .1), T-.025), w-.016, .05, R, col=R.uniform(.78, 1.12), arris=.008)
        x += w
    q = [(-X, -Y, T-.047), (X, -Y, T-.047), (X, Y, T-.047), (-X, Y, T-.047)]       # the sand and dirt that has packed the joints from below: they show, and nothing is seen through them
    M.quad(STONE, *q, None, .12)
    M.quad(STONE, *q[::-1], None, .25)
    block(M, (-.8, -Y-.62, -.3), (.8, -Y-.12, .20), R, tone(R, .80), show="nsewt")
    M.solid((0, 0, T-.03), (2*X, 2*Y, .06))       # the boards, and under them each beam by itself: the sand falls away there and a walker goes in between
    for y in (-3.1, 0, 3.1):
        M.solid((0, y, T-.13), (2*X, .14, .16))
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
        block(M, (-w/2, -d/2, 0), (w/2, d/2, h), R, tone(R, .72), turn=(spin(a), np.array([x, y, z+h/2])), show="nsewt", chip=1., wear=.035)
        from stacks import knobs, lewis
        knobs(M, R, np.array((-w/2, -d/2, 0)), np.array((w/2, d/2, h)), spin(a), np.array([x, y, z+h/2]), R.choice(("ns", "ew", "n")), tone(R, .72))
        lewis(M, R, np.array((-w/2, -d/2, 0)), np.array((w/2, d/2, h)), spin(a), np.array([x, y, z+h/2]), tone(R))
        M.solid((x, y, z+h/2), (w, d, h), a)
    M.shade(lambda P, N: np.interp(P[:, 2], [0, .4, 1.2], [.66, .88, 1.]))
    return M


def pieces():
    return dict(Hearth=hearth(), Banker=banker(), OddA=odd("odd a", [(0, 0, -.12, 1.36, .96, .96, .1), (1.42, .25, -.2, 1.36, .96, .96, -.35), (.55, .1, .84, 1.12, .72, .72, .3)]),
                OddB=odd("odd b", [(0, 0, -.1, 1.12, .72, .72, 0), (.2, 1.05, -.22, 1.12, .74, .72, .5)]),
                JettyRoot=root(), JettySteps=steps(), JettyHoist=hoist(), JettyEnd=end(), Kiln=kiln(), Shed=shed(), Platform=platform(), Lime=sacks(), ArchDoor=slab(), SeatLid=lid())
