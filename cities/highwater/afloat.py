"""The house afloat under the hollow: one room of reed and round poles on a raft of logs, under one great dead leaf laid over its ridge.

Its own metres: x east, y north, 0 at the water. The porch looks west, to the beach. RAFT is its place in the cavern.
"""
import math

import numpy as np

from stock import FIBRE, HORN, HORNS, LEAF, LEAF2, ROPE, WOOD, beam, mat, mesh, pole, rand, unit
from lite import craft
from lite.mesh import TILE
from sheets import fibre

RAFT = (-1.0, 3.6, 0.)
TO = (1.86, 11.67)                       # the stalk that it is moored to
HX, HY, DECK = 4.05, 2.95, .44         # half the raft; the deck over the water
X0, X1, Y = -1.15, 3.35, 1.95          # the room, inside
EAVE, RIDGE = 2.34, 3.30               # over the deck
DOOR = (-.25, 1.05)                    # along the west wall: its two sides
WIN = (-1.45, -.70, 1.0, 1.75)         # the west wall's window: y0, y1, z0, z1
WIN2 = (.6, 1.5, 1.05, 1.7)            # the north wall's: x0, x1, z0, z1
T = .13                                # a wall: reed outside and in, with the poles between
LAMP = (-1.02, -1.075, DECK+1.12)      # hangs in the window


def skin(M, a, b, z0, z1, col, row="reed", flip=False, step=.46):
    """A wall face of upright reed between two points on the ground: strips, the reeds standing."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = np.linalg.norm(b-a)
    if L < .01 or z1-z0 < .01:
        return
    v0, v1 = fibre.rows()[row]
    n = max(1, round(L/step))
    for i in range(n):
        p, q = a+(b-a)*i/n, a+(b-a)*(i+1)/n
        w = v0+(v1-v0)*min(1, (L/n)/.36/1.0) if row == "reed" else v1
        P = np.array([[(*p, z0), (*q, z0)], [(*p, z1), (*q, z1)]])
        u = (i*.37) % 1
        UV = np.array([[(u+z0/2, 1-v0), (u+z0/2, 1-w)], [(u+z1/2, 1-v0), (u+z1/2, 1-w)]])
        M.grid(FIBRE, P, UV, col*(1-.05*(i % 2)), False, flip=flip)


def wall(M, a, b, holes, top, out):
    """A wall from a to b with holes (from, to, low, high); `top(t)` its height. Both faces."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = np.linalg.norm(b-a)
    d = (b-a)/L
    cuts = sorted({0., L, *[h[0] for h in holes], *[h[1] for h in holes]})
    for s, e in zip(cuts, cuts[1:]):
        m = (s+e)/2
        z = [0.]
        for h in holes:
            if h[0] <= m <= h[1]:
                z += [h[2], h[3]]
        z.append(top(m))
        for lo, hi in zip(z[::2], z[1::2]):
            for face, off in ((1, T/2), (-1, -T/2)):
                n = np.asarray(out)*off
                skin(M, a+d*s+n, a+d*e+n, DECK+lo, DECK+hi, .9 if face > 0 else .8, flip=(d[0]*out[1]-d[1]*out[0] > 0) == (face > 0))
            c = a+d*m
            M.solid((*c, DECK+(lo+hi)/2), (e-s, .16, hi-lo), math.atan2(d[1], d[0]))


def roof(M, R):
    """One dead leaf, its red side in, laid over the ridge and tied down. Its ribs stand up as cords, the skin has sunk between them, its edge hangs, curled and torn; two
    smaller ones are laid over the worn places."""
    cx = (X0+X1)/2-.55
    rx, ry = 3.65, 2.92

    def top(x, y):
        s = abs(y)
        z = RIDGE+.10-(RIDGE-EAVE)*s/Y
        return DECK+z-.05*math.sin((x-X0)*math.pi/2.2)**2-max(0, s-Y-.12)*.35-max(0, abs(x-cx)-2.9)*.30
    many, ribs_ = 78, 13
    A = np.linspace(0, math.tau, many+1)
    F = np.array([0, .14, .30, .46, .62, .76, .87, .95, 1.])
    tear = np.array([1-.16*max(0, 1-abs(((j-c+many/2) % many)-many/2)/1.6) for j in range(many+1) for c in [min((9, 23, 40, 61, 71), key=lambda q: abs(((j-q+many/2) % many)-many/2))]])
    ragged = np.array([R.uniform(-.018, .018) for _ in range(many)])
    ragged = np.r_[ragged, ragged[0]]
    skins = []
    for up in (1, 0):
        P = np.zeros((len(F), many+1, 3))
        for i, f in enumerate(F):
            for j, a in enumerate(A):
                q = (1+.045*math.sin(5*a+1))*(1 if f < .9 else (1+(tear[j]-1+ragged[j])*(f-.87)/.13))
                k = (abs(math.cos(a))**3.2+abs(math.sin(a))**3.2)**(-1/3.2)          # squarer than round, so that it covers the corners
                x, y = cx+rx*f*q*k*math.cos(a), ry*f*q*k*math.sin(a)
                rib = abs(((a/math.tau*ribs_) % 1)*2-1)                                # 1 on a rib
                form = .030*rib**6-.030*(1-rib)*min(1, f*3)+.012*math.sin(f*22+3*a)*f
                hang = max(0, f-.80)/.20
                P[i, j] = x, y, top(x, y)+form-hang**2*(.11+.07*math.sin(4*a)+.05*math.sin(9*a+2))-(0 if up else .035)
        skins.append(P)
        share = np.linspace(0, 4., many+1)
        tint = np.array([1.10, .72, .44])*.74 if up else np.array([.85, .50, .36])*.62
        rib = np.array([abs(((a/math.tau*ribs_) % 1)*2-1) for a in A])
        C = tint*np.linspace(1.05, .80, len(F))[:, None, None]*(.78+.30*rib)[None, :, None]*np.array([1+.10*math.sin(j*.7+i) for i in range(len(F)) for j in range(many+1)]).reshape(len(F), many+1, 1)
        M.grid(LEAF, P, np.stack(np.broadcast_arrays(share[None], F[:, None]*3.4/TILE[LEAF]), -1), np.clip(C, 0, 1), True, flip=bool(up))
    e, u = skins[0][-1], skins[1][-1]
    hem = skins[0][-2]*.55+skins[0][-1]*.45+np.array([0, 0, .035])                    # a rope sewn round it a hand in from its edge, and its stitches over the edge
    craft.rope(M, hem[::2], .020, ROPE, sides=4)
    for j in range(1, many, 3):
        craft.rope(M, [hem[j]+(0, 0, .02), e[j]*.5+hem[j]*.5+(0, 0, .035), e[j]+(e[j]-hem[j])*.12, u[j]-(0, 0, .02)], .011, ROPE, sides=3)
    M.grid(HORN, np.array([e, u]), np.stack(np.broadcast_arrays(np.linspace(0, 6, many+1)[None], np.array([.21, .23])[:, None]), -1), .6, True, flip=True)
    for ox, oy, w, l, turn, k in ((-1.9, 1.25, .95, 1.15, .5, 0), (1.6, -1.35, 1.05, .9, 2.1, 1)):      # the two that patch it
        n = 26
        T_ = np.linspace(0, math.tau, n+1)
        G = np.array([0, .4, .75, 1.])
        wob = [1+.07*math.sin(3*t+turn)+.06*math.sin(7*t)-(.35 if j in (0, n) else 0) for j, t in enumerate(T_)]
        Q = np.array([[(ox+g*o*w*math.cos(t+turn), oy+g*o*l*math.sin(t+turn), 0) for t, o in zip(T_, wob)] for g in G])
        for a in range(len(G)):
            for b in range(n+1):
                r_ = math.atan2((Q[a, b, 1])/ry, (Q[a, b, 0]-cx)/rx)
                rib = abs(((r_/math.tau*ribs_) % 1)*2-1)
                Q[a, b, 2] = top(*Q[a, b, :2])+.045+.022*rib**4+.030*G[a]**6*(1+math.sin(b*1.9))
        uv = np.stack(np.broadcast_arrays(np.linspace(0, 3., n+1)[None], G[:, None]*1.1/4+.3), -1)
        c = np.array([1.0, .66, .36])*(.62+.08*k)
        M.grid(LEAF2, Q, uv, np.clip(c*np.linspace(1.1, .75, 4)[:, None, None]*np.ones((4, n+1, 3)), 0, 1), True, flip=True)
        M.grid(HORN, np.array([Q[-1], Q[-1]-(0, 0, .05)]), np.stack(np.broadcast_arrays(np.linspace(0, 2, n+1)[None], np.array([.21, .23])[:, None]), -1), .5, True, flip=True)
    # its ribs under it, over the rafters
    for s in (-1, 1):
        for x in np.linspace(X0+.15, X1-.15, 5):
            a, b = (x, 0, top(x, 0)-.10), (x+R.uniform(-.1, .1), s*(Y+.52), top(x, Y+.52)-.09)
            pole(M, a, b, .042, R, 6, .62)
        # a line over the leaf, and stones' weight is not needed: two ropes hold it
    for x in (X0+.75, X1-.6):
        P = [(x, y, top(x, y)+.052) for y in np.linspace(-Y-.75, Y+.75, 9)]
        craft.rope(M, P, .014, ROPE, sides=4)
        for s in (-1, 1):
            craft.rope(M, [P[0 if s < 0 else -1], (x, s*(HY-.12), DECK+.05)], .013, ROPE, sides=4)
    return top


def linings(M, R):
    """What is seen of a wall's thickness: boards round the door and the two windows, let in between the reed of its two faces; a sill that stands out; and a mat on two
    poles over each window, propped open on a stick."""
    x, y = X0-.05, Y+.05
    deep = T+.07
    for q in DOOR:
        beam(M, (x, q, DECK-.01), (x, q, DECK+2.25), deep, .035, R, up=(0, 1., 0))
    beam(M, (x, DOOR[0]-.04, DECK+2.245), (x, DOOR[1]+.04, DECK+2.245), deep, .035, R)
    beam(M, (x, DOOR[0], DECK+.022), (x, DOOR[1], DECK+.022), deep+.06, .045, R, col=.95)
    for q in WIN[:2]:
        beam(M, (x, q, DECK+WIN[2]), (x, q, DECK+WIN[3]), deep, .03, R, up=(0, 1., 0))
    for q in WIN2[:2]:
        beam(M, (q, y, DECK+WIN2[2]), (q, y, DECK+WIN2[3]), deep, .03, R, up=(1., 0, 0))
    for z, k in ((0, .10), (1, .0)):
        beam(M, (x, WIN[0]-.06, DECK+WIN[2+z]), (x, WIN[1]+.06, DECK+WIN[2+z]), deep+k, .035, R)
        beam(M, (WIN2[0]-.06, y, DECK+WIN2[2+z]), (WIN2[1]+.06, y, DECK+WIN2[2+z]), deep+k, .035, R)
    for o, along, out, half, top_, long in ((np.array([x-.12, (WIN[0]+WIN[1])/2, 0]), np.array([0, 1., 0]), np.array([-1., 0, 0]), (WIN[1]-WIN[0])/2+.07, WIN[3]+.05, .80), (np.array([(WIN2[0]+WIN2[1])/2, y+.12, 0]), np.array([1., 0, 0]), np.array([0, 1., 0]), (WIN2[1]-WIN2[0])/2+.07, WIN2[3]+.05, .72)):
        a = math.radians(52)
        d = out*math.sin(a)-np.array([0, 0, math.cos(a)])
        h = o+(0, 0, DECK+top_)
        P = [[h+along*half*u+d*long*v+np.array([0, 0, -.035*math.sin(math.pi*v)*(1-u*u)]) for u in np.linspace(-1, 1, 5)] for v in np.linspace(0, 1, 5)]
        mat(M, P, out+(0, 0, 1.), R, .030, .78, .10)
        for v, r in ((.02, .024), (.97, .018)):
            pole(M, h+d*long*v-along*(half+.07)-(0, 0, .035), h+d*long*v+along*(half+.07)-(0, 0, .035), r, R, 5)
        for s in (-1, 1):
            craft.turns(M, h+along*s*(half-.06), along, .075, .085, 2, .010, ROPE)
        pole(M, o+along*half*.55+(0, 0, DECK+top_-(WIN[3]-WIN[2])+.0), h+d*long*.93+along*half*.40-(0, 0, .04), .016, R, 5)


def panels(M, R):
    """The room's walls as they are seen from inside: between the posts, under the rail, a panel of plaited reed is laced into the frame against the standing reed of the
    wall, no two of one weave's age; over the head of the bed one goes up to the plate."""
    lo, hi = DECK+.05, DECK+.92
    f = .012
    ye, xe = Y-.015-f, X1-.015-f
    runs = [(( .39-1.47, -ye), (.31, -ye), (0, 1.), lo, hi), ((.39, -ye), (1.81, -ye), (0, 1.), lo, hi), ((1.89, -ye), (X1-.07, -ye), (0, 1.), lo, DECK+1.62),
            ((X0+.07, ye), (.31, ye), (0, -1.), lo, hi), ((.39, ye), (1.81, ye), (0, -1.), lo, hi), ((1.89, ye), (X1-.07, ye), (0, -1.), lo, hi),
            ((xe, -Y+.07), (xe, -.69), (-1., 0), lo, DECK+1.62), ((xe, -.61), (xe, .61), (-1., 0), lo, hi), ((xe, .69), (xe, Y-.07), (-1., 0), lo, hi)]
    for a, b, out, z0, z1 in runs:
        a, b, o = np.array([*a, 0]), np.array([*b, 0]), np.array([*out, 0])
        k = R.uniform(.62, .92)
        P = [[a+(b-a)*u+o*(.006+.012*math.sin(u*9+v*4+k*30)**2)+(0, 0, z1+(z0-z1)*v+R.uniform(-.006, .006)) for u in np.linspace(0, 1, 5)] for v in np.linspace(0, 1, 4)]
        mat(M, P, o, R, .016, k*np.array([1., R.uniform(.90, 1.), R.uniform(.76, .96)]), .05, sides=3)
        for v in (.25, .75):                    # laced to the post at both ends
            for p, s in ((a, 1), (b, -1)):
                q = p+(b-a)/np.linalg.norm(b-a)*s*.05+o*.02+(0, 0, z0+(z1-z0)*v)
                g = (b-a)/np.linalg.norm(b-a)*-s*.075
                craft.rope(M, [q, q+g*.5+o*.055+(0, 0, .02), q+g+o*.03+(0, 0, -.01)], .007, ROPE, sides=3)


def house():
    M, R = mesh.Mesh(), rand("highwater floating house")
    # the raft: whole logs, three beams across, the deck on them
    n = 12
    for i in range(n):
        y = -HY+.25+(2*HY-.5)*i/(n-1)
        r = R.uniform(.20, .25)
        pole(M, (-HX-R.uniform(-.1, .22), y, .06), (HX+R.uniform(-.1, .22), y+R.uniform(-.03, .03), .06), r, R, 8, R.uniform(.42, .6), .92)
    for x in (-HX+.45, -1.2, 1.2, HX-.45):
        pole(M, (x, -HY-.12, .335), (x, HY+.12, .335), .085, R, 6, .6)
    k = 0
    x = -HX+.06
    while x < HX-.1:
        w = R.uniform(.27, .38)
        w = min(w, HX-.02-x)
        inside = X0-.1 < x < X1+.05
        c = R.uniform(.66, .92)
        craft.member(M, (x+w/2, -HY+(0 if inside else R.uniform(0, .08)), DECK-.022), (x+w/2, HY-(0 if inside else R.uniform(0, .08)), DECK-.022), w-.018, .044, WOOD, f"b{R.randrange(7)}", col=c, seed=k, ends=(True, True))
        x += w
        k += 1
    M.solid((0, 0, DECK/2-.25), (2*HX, 2*HY, DECK+.5))
    for x_ in (-HX+.45, HX-.45):                     # every other log is tied to the beam that crosses it
        for i in range(0, n, 2):
            y = -HY+.25+(2*HY-.5)*i/(n-1)
            craft.turns(M, (x_, y, .20), (0, 1., 0), .24, .46, 2, .016, ROPE)
    # the frame
    corners = [(X0-.05, -Y-.05), (X0-.05, Y+.05), (X1+.05, -Y-.05), (X1+.05, Y+.05)]
    for p in corners:
        pole(M, (*p, DECK-.02), (*p, DECK+EAVE+.10), .062, R, 7)
    for s in (-1, 1):
        pole(M, (X0-1.35, s*(Y+.05), DECK+EAVE+.02), (X1+.35, s*(Y+.05), DECK+EAVE+.02), .055, R, 7)
        pole(M, (X0-1.30, s*(Y+.05), DECK-.02), (X0-1.30, s*(Y+.05), DECK+EAVE+.05), .055, R, 7)
        M.solid((X0-1.30, s*(Y+.05), DECK+1.2), (.12, .12, 2.4))
    for x in (X0-.05, X1+.05):
        pole(M, (x, -Y-.05, DECK+EAVE), (x, Y+.05, DECK+EAVE), .052, R, 7)
        pole(M, (x, 0, DECK+EAVE), (x, 0, DECK+RIDGE), .045, R, 6)
    pole(M, (X0-1.6, 0, DECK+RIDGE-.02), (X1+.55, 0, DECK+RIDGE-.02), .062, R, 7)
    for p in corners:
        craft.lashing(M, (*p, DECK+EAVE+.01), (0, 0, 1.), .15, .15, 3, .011, ROPE, sides=8)
    roof(M, R)
    gable = lambda half: (lambda m: EAVE+(RIDGE-EAVE)*(1-abs(m-half)/half)-.04)
    wall(M, (X0-.05, -Y-.05), (X0-.05, Y+.05), [(DOOR[0]+Y+.05, DOOR[1]+Y+.05, 0., 2.24), (WIN[0]+Y+.05, WIN[1]+Y+.05, WIN[2], WIN[3])], lambda m: EAVE, (-1., 0))
    wall(M, (X1+.05, -Y-.05), (X1+.05, Y+.05), [], lambda m: EAVE, (1., 0))
    wall(M, (X0-.05, -Y-.05), (X1+.05, -Y-.05), [], lambda m: EAVE, (0, -1.))
    wall(M, (X0-.05, Y+.05), (X1+.05, Y+.05), [(WIN2[0]-X0+.05, WIN2[1]-X0+.05, WIN2[2], WIN2[3])], lambda m: EAVE, (0, 1.))
    v0, v1 = fibre.rows()["mat"]
    for x, s in ((X0-.05, -1), (X1+.05, 1)):         # the gables: a mat, laced
        for f in (1, -1):
            p = [(x+s*f*T/2, -Y-.05, DECK+EAVE), (x+s*f*T/2, Y+.05, DECK+EAVE), (x+s*f*T/2, 0, DECK+RIDGE)]
            uv = [(0, 1-v0-.004), (2., 1-v0-.004), (1., 1-v1+.004)]
            if (np.cross(np.subtract(p[1], p[0]), np.subtract(p[2], p[0]))[0] > 0) != (s*f > 0):
                p, uv = p[::-1], uv[::-1]
            M.tris(FIBRE, p, uv, .8 if f > 0 else .7)
    # the door's and the windows' poles
    x = X0-.05
    for y in DOOR:
        pole(M, (x, y+(.03 if y > 0 else -.03), DECK-.02), (x, y+(.03 if y > 0 else -.03), DECK+EAVE), .050, R, 6)
    pole(M, (x-.01, DOOR[0]-.12, DECK+2.27), (x-.01, DOOR[1]+.12, DECK+2.27), .042, R, 6)
    for z in WIN[2:]:
        pole(M, (x, WIN[0]-.12, DECK+z), (x, WIN[1]+.12, DECK+z), .036, R, 6)
        pole(M, (WIN2[0]-.12, Y+.05, DECK+z), (WIN2[1]+.12, Y+.05, DECK+z), .036, R, 6)
    for q in WIN[:2]:
        pole(M, (x, q, DECK+WIN[2]-.08), (x, q, DECK+WIN[3]+.08), .032, R, 6)
    for q in WIN2[:2]:
        pole(M, (q, Y+.05, DECK+WIN2[2]-.08), (q, Y+.05, DECK+WIN2[3]+.08), .032, R, 6)
    # lacing on the walls: three thin poles along, tied
    for z in (.32, 2.02):
        for s in (-1, 1):
            pole(M, (X0-.1, s*(Y+.137), DECK+z), (X1+.1, s*(Y+.137), DECK+z), .022, R, 5)
        pole(M, (X1+.137, -Y-.05, DECK+z), (X1+.137, Y+.05, DECK+z), .022, R, 5)
    # the frame as it is seen from inside: posts between the corners, a rail at the height of a hip, braces to the plate, two ties under the roof
    xs, xe, ys = X0+.03, X1-.03, Y-.03
    bar = lambda a, b, r, col=None: pole(M, a, b, r, R, 6, col, .92, False)
    for x_ in (.35, 1.85):
        for s in (-1, 1):
            if s > 0 and WIN2[0]-.1 < x_ < WIN2[1]+.1:
                continue
            bar((x_, s*ys, DECK-.02), (x_, s*ys, DECK+EAVE), .048)
    for y_ in (-.65, .65):
        bar((xe, y_, DECK-.02), (xe, y_, DECK+EAVE), .048)
    bar((xs, -ys, DECK+.94), (xe, -ys, DECK+.94), .034)
    bar((xs, ys, DECK+.94), (xe, ys, DECK+.94), .034)
    bar((xe, -ys, DECK+.94), (xe, ys, DECK+.94), .034)
    xi, yi = X0+.02, Y-.02                     # and on the inner side of the wall: jambs, head and sills
    for y_ in (DOOR[0]-.03, DOOR[1]+.03):
        bar((xi, y_, DECK-.02), (xi, y_, DECK+2.30), .044)
    bar((xi, DOOR[0]-.10, DECK+2.27), (xi, DOOR[1]+.10, DECK+2.27), .040)
    for z in WIN[2:]:
        bar((xi, WIN[0]-.10, DECK+z), (xi, WIN[1]+.10, DECK+z), .036)
        bar((WIN2[0]-.10, yi, DECK+z), (WIN2[1]+.10, yi, DECK+z), .036)
    for a_, b_ in zip(WIN[:2], WIN2[:2]):
        bar((xi, a_, DECK+WIN[2]), (xi, a_, DECK+WIN[3]), .032)
        bar((b_, yi, DECK+WIN2[2]), (b_, yi, DECK+WIN2[3]), .032)
    for s in (-1, 1):
        bar((xe, s*(ys-.02), DECK+1.66), (xe, s*(ys-.62), DECK+EAVE-.02), .036)
        bar((xe-.02, s*ys, DECK+1.66), (xe-.62, s*ys, DECK+EAVE-.02), .036)
        bar((xs, s*ys, DECK+EAVE-.01), (xe, s*ys, DECK+EAVE-.01), .050)
    for x_ in (.35, 1.85):
        bar((x_, -Y-.02, DECK+EAVE+.05), (x_, Y+.02, DECK+EAVE+.05), .052)
        for s in (-1, 1):
            craft.turns(M, (x_, s*(ys-.02), DECK+EAVE+.03), (0, 1., 0), .125, .16, 3, .013, ROPE)
    linings(M, R)
    panels(M, R)
    # the shelf on the north wall, two boards on pegs: built in, its goods held
    for z in (1.86,):
        beam(M, (X0+.1, Y-.13, DECK+z), (.45, Y-.13, DECK+z), .24, .03, R)
        for x_ in (X0+.25, .30):
            pole(M, (x_, Y+.02, DECK+z-.03), (x_, Y-.27, DECK+z-.035), .018, R, 5)
        M.solid(((X0+.55)/2, Y-.13, DECK+z), (.45-X0-.1, .24, .03))
    # the porch: its rail for fishing on the south and the south half of the west, a bench-high bar; the way in is the north-west corner
    xw = -HX+.14
    posts = [(X0-1.30, -HY+.14), (xw, -HY+.14), (xw, -.55)]
    for p in posts:
        pole(M, (*p, DECK-.02), (*p, DECK+1.02), .05, R, 6)
    for a, b in ((posts[0], posts[1]), (posts[1], posts[2])):
        for z, r in ((.94, .042), (.48, .028)):
            pole(M, (*a, DECK+z), (*b, DECK+z), r, R, 6)
        c = (np.array(a)+b)/2
        d = np.subtract(b, a)
        M.solid((*c, DECK+.5), (np.linalg.norm(d)+.1, .1, 1.), math.atan2(d[1], d[0]))
    # two fishing canes laid over the rail, their lines down into the water
    for y, q in ((-1.55, .10), (-2.25, -.16)):
        a, b = np.array([xw+1.15, y, DECK+.62]), np.array([xw-1.45, y+q, DECK+1.36])
        m = a+(b-a)*((xw-a[0])/(b[0]-a[0]))
        for k in (-1, 1):                         # each in a fork cut from a branch and tied to the rail, its butt under a loop on the lower one
            pole(M, m+(0, 0, -.30), m+(0, k*.075, .10), .017, R, 5, .8, .8)
        craft.lashing(M, m-(0, 0, .20), (0, 0, 1.), .075, .075, 3, .010, ROPE, sides=8)
        craft.lashing(M, a+(b-a)*.06, unit(b-a), .055, .055, 3, .009, ROPE, sides=8)
        pole(M, (a[0]+.05, y, DECK), a+(.05, 0, -.01), .022, R, 5, .8)
        pole(M, a, b, .020, R, 5, .95, .4)
        craft.rope(M, [b, b+(-.03, .02, -.9), b+(-.02, .0, -1.86)], .005, ROPE, sides=3)
    # the mooring: a bollard at the corner, the rope to the stalk
    p = np.array([1.9, HY-.16, DECK])
    pole(M, p-(0, 0, .05), p+(0, 0, .52), .085, R, 7)
    craft.lashing(M, p+(0, 0, .30), (0, 0, 1.), .165, .165, 4, .018, ROPE, sides=8)
    s = np.array([TO[0]-RAFT[0], TO[1]-RAFT[1], .75])
    e = s-unit((s-p)*(1, 1, 0))*.46
    craft.rope(M, craft.sag(p+(0, .09, .30), e, .42, 10), .018, ROPE, sides=5)
    craft.lashing(M, s, (0, 0, 1.), 1.03, 1.03, 3, .022, ROPE, sides=16)
    o = unit((np.array([8.2, 15.4])-TO).tolist()+[0.])               # tied where he can stand to do it, on the old leaf
    t = np.cross((0, 0, 1.), o)              # two half hitches over the turns, and the spare end hanging
    k = s+o*.54
    for d in (-.035, .035):
        craft.rope(M, [k+t*d+(0, 0, .085)-o*.05, k+t*d*1.6+(0, 0, .05)+o*.03, k+t*d*1.6-(0, 0, .05)-o*-.03, k+t*d-(0, 0, .085)-o*.05], .021, ROPE, sides=5)
    craft.rope(M, [k-t*.08+(0, 0, .02), k+o*.055, k+t*.09-(0, 0, .02)], .024, ROPE, sides=5)
    craft.rope(M, [k+t*.09-(0, 0, .02), k+t*.12-(0, 0, .16), k+t*.10-(0, 0, .34)+o*.02, k+t*.115-(0, 0, .46)], .019, ROPE, sides=5)
    # two thin logs tied along the way in: the step up from the last leaf
    for q, r in ((.10, .10), (.29, .095)):
        pole(M, (-HX-q, .35, .15), (-HX-q-.02, 2.35, .15), r, R, 7, .62, .95)
    for y in (.6, 2.1):
        craft.turns(M, (-HX-.19, y, .15), (0, 1., 0), .235, .125, 3, .013, ROPE)
    M.solid((-HX-.18, 1.35, .12), (.46, 2.05, .25))
    return M


def pieces():
    return dict(FloatHouse=house())
