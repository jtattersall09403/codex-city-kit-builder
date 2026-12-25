"""The three rooms of the yard, each in the metres of its own building: the pan-house, the overseer's hut, the bunk shed. Their outsides are in yard.py; the doors stand where those have them."""
import hashlib
import math
import pickle

import numpy as np

import salt
from spots import DOORS
from stock import CRUST, FE, FIBRE, FLOOR, HERE, O, OLD, PANE, ROPE, RUST, SALT, T as TARRED, TAR, WALL, beam, board, craft, curve, mesh, rand, tube, unit, wind
from yard import CHIMNEYS, DH, DW, HH, HT, HW, SH, SHH, SW, WINDOW, backing, boarded, door_frame, lump, stone
from lite import cover, hoist

EARTH, SOOT = np.array((.46, .37, .29)), np.array((.10, .09, .085))


def arch(y, Y, wall, high):
    return wall+high*max(0., 1-abs(y/Y)**1.9)**.72


def vault(M, R, X, Y, wall, high, mat, step=1.15, ribs=TARRED, col=.6):
    """The inside of a roof like a boat: reed or boards over bent ribs, with purlins; its ends closed."""
    n = 14
    ys = Y*np.sin(np.linspace(-math.pi/2, math.pi/2, n+1))
    P = np.array([[(x, y, arch(y, Y, wall, high)) for y in ys] for x in np.linspace(-X, X, max(2, round(2*X/1.2))+1)])
    if mat == "reed":                                      # thatch as it is seen from beneath
        for q in (-1, 1):
            cover.thatch(M, lambda u, t, q=q: (X*(2*u-1), q*Y*math.cos(t*math.pi/2), arch(Y*math.cos(t*math.pi/2), Y, wall, high)+.05), ROPE, out=(0, q*.6, .8), seed=int(X*10)+q, col=col*1.7)
    else:
        for i, (p, q) in enumerate(zip(P[0], P[0][1:])):    # boards laid along the ribs, each breaking joint with the next
            n_ = np.array([0, p[2]-q[2], q[1]-p[1]])
            m = (p+q)/2+unit(n_)*.02
            x1 = X*(.3 if i % 2 else -.25)
            for a, b in ((-X, x1), (x1+.01, X)):
                board(M, (a, m[1], m[2]), (b, m[1], m[2]), np.hypot(*(q-p)[1:])+.012, .035, R, S=TARRED, col=col*R.uniform(.8, 1.15)*(.75+.25*abs(m[1]/Y)), up=n_)
    xs = np.linspace(-X+.10, X-.10, max(3, round(2*X/step)))
    for x in xs:
        Q = [np.array([x, y, arch(y, Y, wall, high)-.07]) for y in ys[::2]]
        craft.bent(M, Q, .11, .13, ribs, "beam0", arris=.012, col=R.uniform(.6, .85), up=(1, 0, 0))
    for t in (.26, .5, .74):
        for q in ((-1, 1) if t < .74 else (-1, 1)):
            y = q*Y*(1-t)*1.2
            zs = [arch(v, Y, wall, high) for v in ys]         # under the boards as they really lie, clear of them all along
            e = (np.interp(y+.05, ys, zs)-np.interp(y-.05, ys, zs))/.10
            o = np.array([0, e, -1.])/math.hypot(e, 1)*.034
            tube(M, OLD, [np.array([x, y, np.interp(y, ys, zs)])+o for x in np.linspace(-X, X, 5)], .036, 7, .42 if mat == "reed" else .30)
    return xs


def ends(M, R, X, Y, wall, high, out=0, S=TARRED):
    for q in (-1, 1):
        a, b = ((q*X, -Y*q), (q*X, Y*q))
        y_at = lambda c, q=q: (-Y+c)*q
        backing(M, a, b, 0, wall, (-q, 0))
        ys = np.linspace(-Y, Y, 13)
        ring = [(q*(X+.02), y, arch(y, Y, wall, high)) for y in ys]+[(q*(X+.02), Y, wall-.1), (q*(X+.02), -Y, wall-.1)]
        _poly(M, TAR, ring, (-q, 0, 0), .16)
        boarded(M, R, a, b, .0, lambda c: arch((-Y+c), Y, wall, high)-.02, (-q, 0), S=S, col=(.5, .85))


def _poly(M, mat, ring, n, col, uv=None):
    ring = [np.asarray(p, float) for p in ring]
    c = sum((np.cross(ring[i]-ring[0], ring[i+1]-ring[0]) for i in range(1, len(ring)-1)), np.zeros(3))
    M.poly(mat, ring if c @ np.asarray(n, float) > 0 else ring[::-1], uv, col)


def long_walls(M, R, X, Y, wall, door, vents, S=TARRED, foot=None):
    """The two long walls inside. door: (side, x, w, h); vents: {side: [(x0, x1, z0, z1)]} with the day in them."""
    for side in (-1, 1):
        a, b = (-X, side*Y), (X, side*Y)
        gp = [(v[0]+X, v[1]+X, v[2], v[3]) for v in vents.get(side, ())]
        if door[0] == side:
            gp = [(door[1]-door[2]/2+X-.18, door[1]+door[2]/2+X+.18, 0., door[3]+.1), *gp]
        backing(M, a, b, 0, wall+.05, (0, -side), gp)
        boarded(M, R, a, b, .0, wall+.05, (0, -side), S=S, gaps=gp, col=(.5, .85))
        for v in vents.get(side, ()):
            y = side*(Y+.10)
            _poly(M, PANE, [(v[0]-.05, y, v[2]-.05), (v[1]+.05, y, v[2]-.05), (v[1]+.05, y, v[3]+.05), (v[0]-.05, y, v[3]+.05)], (0, -side, 0), (1., 1., 1.), [(.02, .02), (.03, .02), (.03, .03), (.02, .03)])
            for z in (v[2], v[3]):
                craft.member(M, (v[0]-.1, side*(Y-.04), z), (v[1]+.1, side*(Y-.04), z), .14, .08, O, "edge", col=.8)
            for i in range(4):
                z = v[2]+(i+.5)*(v[3]-v[2])/4
                craft.member(M, (v[0], side*(Y+.03), z), (v[1], side*(Y+.03), z), .12, .016, O, "board0", up=(0, side*.7, .7), col=.5, arris=0.)
        M.solid((0, side*(Y+.12), 1.3), (2*X, .24, 2.8)) if door[0] != side else [M.solid(((p+q)/2, side*(Y+.12), 1.3), (q-p, .24, 2.8)) for p, q in ((-X, door[1]-door[2]/2), (door[1]+door[2]/2, X))]
    for q in (-1, 1):
        M.solid((q*(X+.12), 0, 1.6), (.24, 2*Y, 3.6))


def doorway(M, R, door, Y, S=TARRED):
    side, x, w, h = door
    door_frame(M, R, x, side*(Y-.02), -side, w, h, S=S, deep=.26)
    e = [(x-w/2-.2, side*(Y+.20), 0), (x+w/2+.2, side*(Y+.20), 0), (x+w/2+.2, side*(Y+.20), h+.15), (x-w/2-.2, side*(Y+.20), h+.15)]
    _poly(M, TAR, e, (0, -side, 0), (.01, .01, .01), [(.05, .92), (.0505, .92), (.0505, .9205), (.05, .9205)])


def earth(M, X, Y, tint, bumps=.02, worn=(), mat=FLOOR):
    """A trodden floor, dark along the walls and pale where feet go. worn: (x, y, r, how much lighter)."""
    nx, ny = max(4, round(2*X/.6)), max(4, round(2*Y/.6))
    P = np.array([[(x, y, bumps*math.sin(x*2.1)*math.sin(y*2.7)-bumps) for y in np.linspace(-Y, Y, ny+1)] for x in np.linspace(-X, X, nx+1)])
    k = np.minimum(X-np.abs(P[..., 0]), Y-np.abs(P[..., 1]))
    c = np.interp(k, [0, .5, 1.2], [.42, .78, 1.])
    for x, y, r, m in worn:
        c = c*(1+m*np.exp(-((P[..., 0]-x)**2+(P[..., 1]-y)**2)/(r*r)))
    M.grid(mat, P, P[..., :2]/4., np.clip(c[..., None]*np.asarray(tint), 0, 1), True, flip=True)
    if np.asarray(M.parts[mat][-1][3])[0, 0, 2] < 0:
        M.parts[mat].pop()
        M.grid(mat, P, P[..., :2]/4., np.clip(c[..., None]*np.asarray(tint), 0, 1), True)
    M.solid((0, 0, -.25), (2*X, 2*Y, .46))


# ---- the pan-house ----------------------------------------------------------------------------------------------------------------------------------------

P_X, P_Y, P_WALL, P_HIGH = 9., 3.5, 2.45, 2.95
PAN = dict(x=[-4.35+i*2.05 for i in range(6)], y=.45, w=1.80, d=2.40, top=.86)
LOFT = (-9., -5.75, 2.42)                                  # from, to, its floor
P_DOOR = (-1, DOORS["PanHouse"][0], DW, DH)
FIRES = {}


def pan(M, R, g, i, x):
    """A wide iron pan over its trench: two banks of fieldstone, the fire between them, a rim white with what has boiled over. Each is at its own stage."""
    y, w, d, top = PAN["y"], PAN["w"], PAN["d"], PAN["top"]
    for s in (-1, 1):                                      # the banks
        c = x+s*(w/2-.13)
        Q = [(c-.20, y-d/2-.05), (c+.20, y-d/2-.02), (c+.19, y+d/2+.06), (c-.19, y+d/2+.02)]
        h = top-.30
        cap = []
        for k in range(4):
            a, b = Q[k], Q[(k+1) % 4]
            n = max(1, round(math.dist(a, b)/.6))
            G = np.array([[(a[0]+(b[0]-a[0])*t/n+.012*math.sin(t*3+z*9), a[1]+(b[1]-a[1])*t/n, z) for z in (-.05, h*.5, h)] for t in range(n+1)])
            cap += list(G[:-1, 2])
            nn = np.array([b[1]-a[1], a[0]-b[0], 0])
            f = np.cross(G[0, 1]-G[0, 0], G[1, 0]-G[0, 0]) @ nn < 0
            hot = SOOT*2.2 if (k == 1 and s < 0 or k == 3 and s > 0) else np.array((.62, .58, .54))
            M.grid(WALL, G, np.array([[(t*.15+i*.3+k*.2, z/4.) for z in (0, h*.5, h)] for t in range(n+1)]), np.array([.55, .8, 1.])[None, :, None]*hot*np.ones((n+1, 1, 1)), True, flip=bool(f))
        mid = np.array([c, y, h+.004])                     # its top: the tray lies on the inner half, the rest is seen from above
        for k, q in enumerate(cap):
            t = [q, cap[(k+1) % len(cap)], mid]
            if np.cross(t[1]-t[0], t[2]-t[0])[2] < 0:
                t = t[::-1]
            M.tris(WALL, t, [(v[0]/4.+i*.3, v[1]/4.) for v in t], [(.60, .56, .52)]*3)
        M.solid((c, y, h/2), (.40, d+.1, h))
        lump(M, R, (c+R.uniform(-.05, .05), y-d/2-.12, .0), R.uniform(.16, .3), .07)
    U, V = np.meshgrid(np.linspace(x-w/2+.3, x+w/2-.3, 7), np.linspace(y-d/2-.1, y+d/2+.1, 11), indexing="ij")      # the bed of the trench: fieldstone laid flat and burnt black, worn hollow under the fire
    B = np.stack([U, V, .014+.012*np.sin(U*11+i)*np.sin(V*9+i*2)], -1)
    M.grid(WALL, B, B[..., :2]/2.6+i*.3, (.17+.07*np.sin(U*7+V*5+i))[..., None]*np.array((1., .93, .87)), True, flip=np.cross(B[1, 0]-B[0, 0], B[0, 1]-B[0, 0])[2] > 0)
    gr = rand(f"hearth{i}")                                # what is new here draws its own numbers, so that the rest lies as it lay
    G = np.array([[(x+.52*q*(1+.12*math.sin(3*a+i))*math.cos(a), y-.30+.72*q*(1+.10*math.sin(2*a+i*2))*math.sin(a), .006+h+(.012*math.sin(a*5+q*9+i) if q > .1 else 0)) for a in np.linspace(0, math.tau, 13)] for q, h in ((.80, 0.), (.60, .026), (.34, .040), (.01, .044))])
    M.grid(FLOOR, G, G[..., :2]/4., np.array([.07, .13, .20, .17])[:, None, None]*np.array((1., .96, .92))*np.ones((4, 13, 1)), True)          # the ash of many nights
    ge, rk = np.random.default_rng(700+i), rand(f"coal{i}")                      # charcoal and half-burnt ends in it, and flat stones where the stoker kneels
    for k in range(26):
        a, q = ge.uniform(0, math.tau), ge.uniform(.15, 1.)**.6
        s_ = ge.uniform(.018, .048)
        stone(M, (x+.50*q*math.cos(a), y-.30+.70*q*math.sin(a), .03), (s_*1.5, s_, s_*.8), rk, ge.uniform(.16, .34))
    for k in range(5):
        stone(M, (x-.48+k*.24, y-d/2-.10+ge.uniform(-.03, .03), .008), (ge.uniform(.11, .135), ge.uniform(.09, .13), .035), rk, ge.uniform(.32, .5))
    for s in (-1, 1):                                      # each bank ends in stones that turn the corner, not in a cut face
        for r_, z in enumerate(np.arange(.02, top-.42, .17)):
            for e in (-1, 1):
                off = .10*e*(1 if r_ % 2 else .8)
                stone(M, (x+s*(w/2-.13)+off, y-d/2-.02-gr.uniform(0, .03), z+.05), (gr.uniform(.115, .14), gr.uniform(.09, .12), gr.uniform(.115, .14)), gr, .58*gr.uniform(.75, 1.15))
    for k in range(4):                                     # what is left of the fuel
        a = R.uniform(-.5, .5)
        yy = y-d/2+.15+k*.62
        tube(M, OLD, [np.array([x-.33, yy+a*.3, .08]), np.array([x+.30, yy-a*.3, .13])], [.055, .045], 8, .16, cap=True)
    # the tray
    z0, z1 = top-.30, top
    A = lambda k, z, o=0.: [np.array([x+sx*(w/2-k), y+sy*(d/2-k), z]) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    lo, up, inn, bed = A(.10, z0), A(-.02, z1), A(.035, z1), A(.13, z0+.05)
    lip = A(-.055, z1-.03)
    for a, b, col, o in ((lo, lip, .55, 1), (lip, up, .9, 1), (up, inn, 1., 0), (inn, bed, .5, -1)):
        for k in range(4):
            q = [a[k], a[(k+1) % 4], b[(k+1) % 4], b[k]]
            mid = sum(q)/4-np.array([x, y, 0])
            n = np.array([mid[0], mid[1], 0])*o if o else np.array([0, 0, 1.])
            L = np.linalg.norm(q[1]-q[0])
            r = RUST.rows["plate"] if "plate" in RUST.rows else (.5, .7)
            uv = [(0, 1-r[1]+.01), (L, 1-r[1]+.01), (L, 1-r[0]-.01), (0, 1-r[0]-.01)]
            if np.cross(q[1]-q[0], q[2]-q[0]) @ n < 0:
                q, uv = q[::-1], uv[::-1]
            M.quad(RUST.mat, *q, uv, col)
    _poly(M, RUST.mat, lo, (0, 0, -1), .3)
    full = (.20, .17, .10, .23, .14, .19)[i]
    col = [(.34, .52, .47), (.62, .66, .60), (.97, .95, .92), (.26, .42, .39), (.93, .90, .86), (.50, .58, .54)][i]
    rim_ = .035+.095*(z1-(z0+.05+full+.05))/(z1-z0-.05)-.004        # as far in as the iron slopes at that height: it meets the iron all round
    z_ = z0+.05+full
    dry = i in (2, 4)
    boil = lambda u, v: (.045*max(0, math.sin(u*5+i)*math.sin(v*6+i*2)) if dry else .010*math.sin(u*9+i)*math.sin(v*11+i*2)+.006*math.sin(u*17+v*13))
    nu, nv = (8, 9) if dry else (14, 18)
    us, vs = np.linspace(-1, 1, nu), np.linspace(-1, 1, nv)
    G = np.array([[(x+u*(w/2-rim_), y+v*(d/2-rim_), z_+boil(u, v)*(max(abs(u), abs(v)) < .97)+(.05 if dry and max(abs(u), abs(v)) > .98 else 0)) for v in vs] for u in us])
    if dry:
        c = np.array([[1. if max(abs(u), abs(v)) > .7 else 0. for v in vs] for u in us])
    else:                                                  # deep in the middle, and paler where it has dried up the iron
        c = np.array([[np.clip((max(abs(u), abs(v))-.72)/.28, 0, 1)**1.5 for v in vs] for u in us])
    c = np.asarray(col)*(1-c[..., None])*(1. if dry else np.array([[.80+.20*math.sin(u*3+v*4+i)**2 for v in vs] for u in us])[..., None])+c[..., None]*(1. if dry else .9)
    M.grid(CRUST if dry else FLOOR, G, G[..., :2]/(3. if dry else 14.), np.clip(c, 0, 1), True, flip=np.cross(G[0, 1]-G[0, 0], G[1, 0]-G[0, 0])[2] < 0)
    if not dry:                                            # salt that has begun to skin over: rafts of it, thick by the iron and small in the middle
        for k in range(15):
            a = math.tau*k/15+gr.uniform(-.15, .15)
            far = 1. if k % 3 else gr.uniform(.35, .65)
            u, v = (np.clip(1.35*f(a), -1, 1)*(.88 if far == 1 else far) for f in (math.cos, math.sin))
            size, p = (gr.uniform(.12, .24) if far == 1 else gr.uniform(.05, .11)), gr.uniform(0, 6)
            n = 13
            ring = [(np.clip(x+u*(w/2-rim_)+size*(1+.22*math.sin(2*t+p)+.16*math.sin(5*t+p*2)+gr.uniform(-.09, .09))*math.cos(t), x-w/2+rim_, x+w/2-rim_), np.clip(y+v*(d/2-rim_)+size*1.3*(1+.20*math.sin(3*t+p)+gr.uniform(-.09, .09))*math.sin(t), y-d/2+rim_, y+d/2-rim_)) for t in np.linspace(0, math.tau, n+1)[:-1]]
            mid = np.mean(ring, 0)
            Q = np.array([[(*(mid+(np.array(q)-mid)*r), z_+h) for q in (*ring, ring[0])] for r, h in ((1., .004), (.86, .024), (.45, .030), (.01, .027))])
            M.grid(CRUST, Q, Q[..., :2]/3.+k*.37, np.array([.80, .96, 1., .98])[:, None].repeat(n+1, 1), True)
    tongues = []
    for k in range(9):                                     # tongues down the outside
        s = R.choice((-1, 1))
        if R.random() < .5:
            p, o = np.array([x+R.uniform(-.8, .8), y+s*(d/2+.03), z1+.005]), np.array([0, s, 0.])
        else:
            p, o = np.array([x+s*(w/2+.03), y+R.uniform(-1.05, 1.05), z1+.005]), np.array([s, 0, 0.])
        L, ww = R.uniform(.12, .34), R.uniform(.05, .12)
        tongues.append((p, ww))
        run = [p-o*.10+[0, 0, .01], p-o*.01+[0, 0, .012], p+o*.012-[0, 0, .05], p-o*.004-[0, 0, L*.6], p-o*.012-[0, 0, L]]       # over the rim and down the iron
        salt.crust(M, run, [(0, 0, 1), o*.5+[0, 0, .8], o, o, o], ww*np.array([.9, 1.1, 1., .7, .38]), [.03, .045, .05, .045, .03], sink=.03, seed=k+i*11)
    for k in range(4):                                     # rivets along the seam; the salt has closed over those it ran across
        a, b = up[k], up[(k+1) % 4]
        for t in np.linspace(.08, .92, 7 if k % 2 == 0 else 9):
            p = a+(b-a)*t
            o = np.array([p[0]-x, p[1]-y, 0])
            o = np.array([np.sign(o[0]), 0, 0]) if k % 2 else np.array([0, np.sign(o[1]), 0])
            if any(np.hypot(*(p-q)[:2]) < ww+.09 for q, ww in tongues):
                continue
            craft.pin(M, p+[0, 0, -.12]-o*.03, p+[0, 0, -.12]+o*.022, .018, RUST, "worn", sides=5, heads=(False, True))
    for k in range(4):                                     # and all along the rim it has boiled over, thick here and thin there
        a, b = up[k], up[(k+1) % 4]
        T_ = np.linspace(R.uniform(.02, .10), R.uniform(.86, .98), 11)
        o = np.array([-(b-a)[1], (b-a)[0], 0])/np.linalg.norm(b-a)
        ww = np.array([R.uniform(.022, .060) for _ in T_])
        ww[[0, -1]] = .015
        salt.crust(M, [a+(b-a)*t+o*.028+[0, 0, .001] for t in T_], (0, 0, 1), ww, ww*.55, sink=.012, seed=k+i*17+400)
    M.solid((x, y, (z0+z1)/2), (w+.06, d+.06, .32))
    FIRES.setdefault("PanHouse", []).append(dict(id=f"trench-{i+1}", kind="cook" if i != 4 else "coals", at=[round(x, 3), round(y-.30, 3), .03], width=.62, over=.52, light=i in (0, 2, 3, 5), fixture="built in", **({} if i in (0, 2, 3, 5) else dict(why="the trench beside it lights the same boards"))))


def pan_house():
    M = mesh.Mesh()
    R, g = rand("pan-house inside"), np.random.default_rng(41)
    X, Y, W, H = P_X, P_Y, P_WALL, P_HIGH
    earth(M, X, Y, EARTH*(.92, .95, 1.), .015, [(0, -2.1, 2.6, .35), (4, -2.1, 2., .35), (0, 2.6, 3., .25)])
    vents = {-1: [(-3.9, -2.5, 1.45, 2.02), (-.6, .8, 1.45, 2.02), (2.4, 3.6, 1.45, 2.02)], 1: [(-.4, 1., 1.35, 1.95), (6.4, 7.6, 1.35, 1.95)]}
    long_walls(M, R, X, Y, W, P_DOOR, vents)
    ends(M, R, X, Y, W, H)
    doorway(M, R, P_DOOR, Y)
    vault(M, R, X, Y, W, H, "reed", 2.25, col=.62)
    # the frame of the house: posts at the walls, tie beams black with smoke, each white where the steam has dried on it
    for x in (-5.6, -3.3, -1.05, 1.2, 3.35, 7.2):
        for s in (-1, 1):
            if s < 0 and abs(x-P_DOOR[1]) < 1.:
                continue
            craft.member(M, (x, s*(Y-.13), -.05), (x, s*(Y-.13), W-.05), .20, .20, TARRED, "beam0", col=.8, arris=.018)
            M.solid((x, s*(Y-.13), W/2), (.2, .2, W))
            craft.member(M, (x, s*(Y-.15), W-.75), (x, s*(Y-.75), W+.05), .10, .13, TARRED, "beam1", up=(1, 0, 0), col=.7)
        craft.bent(M, curve([(x, -Y+.05, W+.05), (x, 0, W+.16), (x, Y-.05, W+.05)], 4), .20, .24, TARRED, "beam1", arris=.02, col=.75)
        under = lambda y: W+.05+.11*(1-(y/Y)**2)-.125
        y0 = R.uniform(-1.9, -1.2)
        for span in (R.uniform(1.3, 1.9), R.uniform(1.2, 1.7)):       # salt that has dried along the belly of the beam, and hangs from it in short thick teeth
            ys = np.linspace(y0, y0+span, 8)
            salt.crust(M, [np.array([x+.012*math.sin(q*7), q, under(q)]) for q in ys], (0, 0, -1), .085*np.array([.30, .75, 1.05, .9, 1.1, .95, .65, .25]), .045*np.array([.12, .7, 1.2, .8, 1.2, 1., .5, .08]), sink=.05, seed=int(100+x*10+y0*7))
            for q in ys[1:-1:2]:
                y, L, e = q+R.uniform(-.06, .06), R.uniform(.06, .22), R.uniform(.7, 1.2)
                b = under(y)
                tube(M, CRUST, [np.array([x, y, b+.03]), np.array([x, y, b-.03]), np.array([x, y+.01*e, b-.05-L*.35]), np.array([x, y, b-.05-L*.7]), np.array([x, y, b-.05-L])], [.080*e, .068*e, .040*e, .023*e, .004], 7, 1., lumps=.16, u=y)
            y0 += span+R.uniform(.12, .45)
    M.hull([(x, y, z) for x in (-X, X) for y, z in ((-Y, W), (Y, W), (0, W+H), (0, W+H+.2), (-Y, W+.2), (Y, W+.2))]) if False else None
    for i, x in enumerate(PAN["x"]):
        pan(M, R, g, i, x)
    for x, y, _ in CHIMNEYS:                               # the two stacks, standing on the stokers' side, a black mouth in each
        y = 2.72
        A = np.linspace(0, math.tau, 13)
        Z = [-.05, .7, 1.3, 2.0, 2.9, 4.4]
        rr = [.66, .62, .56, .46, .40, .38]
        G = np.array([[(x+r*1.05*(1+.05*math.sin(3*a+z))*math.cos(a), y+r*(1+.05*math.cos(2*a+z))*math.sin(a), z) for a in A] for z, r in zip(Z, rr)])
        G[:, -1] = G[:, 0]
        M.grid(WALL, G, np.array([[(a*.10+x, z/4.) for a in A] for z in Z]), np.array([.5, .72, .8, .7, .5, .3])[:, None].repeat(13, 1), True)
        M.solid((x, y, 2.2), (1.15, 1.1, 4.4))
        craft.member(M, (x-.36, y-.60, .92), (x+.36, y-.60, .92), .20, .16, WALL_STOCK, "all", col=.8)
        _poly(M, TAR, [(x-.26, y-.665, .05), (x+.26, y-.665, .05), (x+.26, y-.64, .84), (x-.26, y-.64, .84)], (0, -1, 0), (.012, .011, .010), [(.05, .92), (.0505, .92), (.0505, .9205), (.05, .9205)])
        lump(M, R, (x-.6, y-.5, 0), .3, .10)
    # the drying shelf along the back wall: slats that slope, white with what has drained
    for a, b in ((-3.5, -.6), (1.0, 3.3)):
        if any(a < c[0]+.7 and b > c[0]-.7 for c in CHIMNEYS):
            b = min(b, min(c[0] for c in CHIMNEYS if c[0] > a)-.75)
        for x in np.linspace(a+.1, b-.1, 3):
            craft.member(M, (x, Y-.12, 1.02), (x, Y-.74, .92), .07, .09, O, "edge", col=.7)
            craft.member(M, (x, Y-.12, .45), (x, Y-.66, .92), .06, .07, O, "edge", col=.65)
        for k in range(5):
            board(M, (a, Y-.18-k*.13, 1.075-k*.021), (b, Y-.18-k*.13, 1.075-k*.021), .095, .03, R, arris=.004)
        for k in range(4):
            lump(M, R, (R.uniform(a+.3, b-.3), Y-.42, 1.06), R.uniform(.12, .2), R.uniform(.08, .16))
        M.solid(((a+b)/2, Y-.42, 1.02), (b-a, .66, .12))
    # the loft end, where the two hands sleep over the warm: a stair up it, a rail, their floor
    x0, x1, z = LOFT
    for x in (x0+.2, (x0+x1)/2, x1-.1):
        craft.member(M, (x, -Y+.1, z-.20), (x, Y-.1, z-.20), .18, .20, TARRED, "beam0", col=.75)
    for y in (-.95, 1.35):
        craft.member(M, (x1-.1, y, -.05), (x1-.1, y, z-.3), .20, .20, TARRED, "beam1", col=.8, arris=.018)
        M.solid((x1-.1, y, z/2), (.2, .2, z))
    y = -Y
    while y < Y-.03:
        w = min(R.uniform(.2, .3), Y-y)
        board(M, (x0, y+w/2, z-.03), (x1+.05, y+w/2, z-.03+R.uniform(-.004, .004)), w-.010, .055, R)
        y += w
    M.solid(((x0+x1)/2, 0, z-.12), (x1-x0+.05, 2*Y, .24))
    sy0, sy1, n = -Y+.12, -Y+1.12, 11                      # the stair along the front wall
    sx = x1+.02
    run = .27
    for i in range(n):
        zt = z*(n-1-i+.0)/n+z/n*.0
        xx = sx+run*(i+.5)
        board(M, (xx, sy0, z-(i+1)*z/(n+1)-.02), (xx, sy1, z-(i+1)*z/(n+1)-.02), .29, .05, R)
    for y in (sy0+.05, sy1-.03):
        craft.member(M, (sx-.05, y, z-.16), (sx+run*n+.15, y, .02), .07, .24, TARRED, "board1", col=.75)
    M.hull([(sx, y, z-dz) for y in (sy0, sy1) for dz in (0., .25)]+[(sx+run*(n+1), y, .0-dz) for y in (sy0, sy1) for dz in (0., .1)])
    rail = [np.array([x1-.02, yy, z]) for yy in (sy1+.1, .1, 1.7, Y-.15)]
    for p in rail:
        beam(M, p-[0, 0, .2], p+[0, 0, 1.0], .09, .09, R, S=O)
    for h in (.52, .96):
        tube(M, OLD, [p+[0, 0, h] for p in rail], .042, 6, .85)
    M.solid((x1-.02, (sy1+.1+Y-.15)/2, z+.5), (.08, Y-.25-sy1, 1.0))
    hand = [np.array([sx+run*(n-1), sy1-.02, 0]), np.array([sx+run*(n-1), sy1-.02, 1.15]), np.array([sx-.0, sy1-.02, z+.95])]
    tube(M, OLD, hand[1:], .040, 6, .85)
    beam(M, hand[0], hand[1]+[0, 0, .05], .09, .09, R, S=O)
    import mine
    mine.lamp(M, g, (x0+.35, .3, z-.012))                   # down in the boards, which lie a few millimetres uneven
    FIRES["PanHouse"].append(dict(id="loft-lamp", kind="candle", at=[round(float(v), 3) for v in mine.LAMPS.pop()], light=True, fixture="built in"))
    # by the door: a trough hewn from one log, for the brine that is carried in
    x, y = 8.15, -1.2
    for s in (-1, 1):                                        # planks a hand thick, pegged
        board(M, (x+s*.27, y-1.2, .25), (x+s*.30, y+1.2, .25), .50, .08, R, up=(s, 0, 0), col=.85)
        craft.member(M, (x-.24, y+s*1.14, .25), (x+.24, y+s*1.14, .25), .48, .07, O, "board1", up=(0, 1, 0), col=.75)
        for q in (-.7, .7):
            craft.member(M, (x-.36, y+s*.02+q, .04), (x+.36, y+s*.02+q, .04), .10, .09, O, "beam1", col=.7) if s > 0 else None
    _poly(M, FLOOR, [(x+u, y+t, .37) for u, t in ((-.21, -1.08), (.21, -1.08), (.21, 1.08), (-.21, 1.08))], (0, 0, 1), (.42, .55, .52))
    M.solid((x, y, .25), (.68, 2.4, .5))
    lump(M, R, (x-.25, y+.9, .48), .14, .06)
    for x, y in ((-2.2, -1.1), (.2, 2.6), (6.9, 2.9), (3.0, -1.0), (8.2, 2.7)):
        lump(M, R, (x, y, -.01), R.uniform(.2, .45), R.uniform(.05, .13))
    return M


WALL_STOCK = craft.Stock(WALL, {"all": (.1, .5)}, 4., "stone")


# ---- the hut ----------------------------------------------------------------------------------------------------------------------------------------------

H_X, H_Y, H_WALL, H_HIGH = HT["x"]-.12, HT["y"]-.12, 2.55, 1.75
H_DOOR = (1, DOORS["Hut"][0], HW, HH)
STOVE = (1.72, .55)


def hut():
    """One dry room, lined like the inside of a wing: he can see the shed's door from his board, his bed and his stove."""
    M = mesh.Mesh()
    R, g = rand("hut inside"), np.random.default_rng(42)
    X, Y, W, H = H_X, H_Y, H_WALL, H_HIGH
    y = -Y
    while y < Y-.03:                                       # a boarded floor, the only one in the yard
        w = min(R.uniform(.2, .32), Y-y)
        board(M, (-X, y+w/2, -.027), (X, y+w/2, -.027+R.uniform(-.004, .004)), w-.010, .055, R, S=O, col=R.uniform(.55, .9))
        y += w
    M.solid((0, 0, -.25), (2*X, 2*Y, .46))
    long_walls(M, R, X, Y, W, H_DOOR, {})
    # the ends, the west one with the window that looks at the shed
    wy, z0, z1, hw = WINDOW[1], 1.02, 1.98, .45
    for q in (-1, 1):
        a, b = (q*X, -Y), (q*X, Y)
        gp = [(wy-hw+Y, wy+hw+Y, z0, z1)] if q < 0 else []
        ys = np.linspace(-Y, Y, 13)
        backing(M, a, b, 0, W, (-q, 0), gp)
        _poly(M, TAR, [(q*(X+.02), y, arch(y, Y, W, H)) for y in ys]+[(q*(X+.02), Y, W-.02), (q*(X+.02), -Y, W-.02)], (-q, 0, 0), .16)
        boarded(M, R, a, b, .0, lambda c: arch(-Y+c, Y, W, H)-.02, (-q, 0), S=TARRED, gaps=gp, col=(.55, .9))
    p = lambda y, z, o: np.array([-X+o, wy+y, z])
    _poly(M, PANE, [p(-.42, 1.06, -.10), p(.42, 1.06, -.10), p(.42, 1.94, -.10), p(-.42, 1.94, -.10)], (1, 0, 0), 1., [(0, 0), (1, 0), (1, 1), (0, 1)])
    for z in (1.0, 2.0):
        craft.member(M, p(-.62, z, .04), p(.62, z, .04), .26, .12, TARRED, "beam0", col=.95, arris=.012)
    for y in (-.48, .48):
        craft.member(M, p(y, 1.0, .04), p(y, 2.0, .04), .11, .22, TARRED, "beam1", up=(1, 0, 0), col=.95, arris=.012)
    doorway(M, R, H_DOOR, Y)
    xs = vault(M, R, X, Y, W, H, "board", 1.0, col=.7)
    # the spine under the roof, and posts in three swellings, as outside
    craft.member(M, (-X, 0, W+H-.16), (X, 0, W+H-.16), .20, .24, TARRED, "beam0", col=.95, arris=.03)
    for x in (-X+.12, X-.12):
        for y in (-Y+.12, Y-.12):
            craft.member(M, (x, y, 0), (x, y, W), .19, .19, TARRED, "beam0", col=.95, arris=.02)
            M.solid((x, y, W/2), (.2, .2, W))
            for z in (.45, 1.25, 2.1):
                craft.turned(M, (x, y, z-.07), (0, 0, 1), [(0, .12), (.04, .155), (.10, .155), (.14, .12)], TARRED, "beam1", 8)
    craft.bent(M, curve([(0, -Y+.05, W), (0, 0, W+.20), (0, Y-.05, W)], 4), .18, .22, TARRED, "beam1", arris=.02, col=.9)
    for s_ in (-1, 1):
        if s_ == H_DOOR[0] and abs(H_DOOR[1]) < H_DOOR[2]/2+.25:
            continue
        craft.member(M, (0, s_*(Y-.11), 0), (0, s_*(Y-.11), W-.07), .19, .19, TARRED, "beam0", col=.85, arris=.02)
        craft.member(M, (0, s_*(Y-.18), W-.62), (0, s_*(Y-.62), W-.02), .10, .13, TARRED, "beam1", up=(1, 0, 0), col=.8)
        M.solid((0, s_*(Y-.11), W/2), (.2, .2, W))
    # his stove: a belly of clay on a slab, its pipe up through the roof
    x, y = STOVE
    ring = [(x+.62*math.cos(t)*(1+.05*math.sin(3*t)), y+.60*math.sin(t)*(1+.05*math.cos(2*t)), .07) for t in np.linspace(0, math.tau, 12)[:-1]]
    _poly(M, WALL, ring, (0, 0, 1), .85)
    for a, b in zip(ring, ring[1:]+ring[:1]):
        a, b = np.array(a), np.array(b)
        q = [a-[0, 0, .08], b-[0, 0, .08], b, a]
        M.quad(WALL, *q, None, .55)
    prof = [(.30, .06), (.42, .22), (.46, .45), (.42, .70), (.28, .95), (.17, 1.10), (.14, 1.4), (.125, 2.6), (.12, 4.6)]
    A = np.linspace(0, math.tau, 17)
    G = np.array([[(x+r*(1+.03*math.sin(3*a+h*4))*math.cos(a), y+r*(1+.03*math.sin(2*a+h*3))*math.sin(a), h) for a in A] for r, h in prof])
    G[:, -1] = G[:, 0]
    clay = np.array((.36, .245, .18))
    M.grid(FLOOR, G, np.array([[(a*.12, h*.3) for a in A] for r, h in prof]), np.array([.5, .8, 1., 1., .9, .7, .8, .7, .4])[:, None, None]*clay*np.ones((1, 17, 1)), True)
    zr = arch(y, Y, W, H)                                   # where the pipe goes through the boards: a square of iron, and clay daubed round
    tilt = (arch(y+.2, Y, W, H)-arch(y-.2, Y, W, H))/.4
    sq = [(x+u*.27, y+v*.27, zr-.035+tilt*v*.27) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    r_ = RUST.rows["plate"]
    _poly(M, RUST.mat, sq, (0, 0, -1), .6, [(u*.5, 1-(r_[0]+.01+(r_[1]-r_[0]-.02)*v)) for u, v in ((0, 0), (0, 1), (1, 1), (1, 0))])
    hoist.ring(M, (x, y, zr-.06), (0, 0, 1), .155, .035, .05, FE, "bar", n=16)
    for z in (.70, 1.10):
        r = float(np.interp(z, [h for _, h in prof], [r for r, _ in prof]))
        hoist.ring(M, (x, y, z), (0, 0, 1), r+.012, .012, .035, RUST, "strap", n=16)
    d = np.array([-1., -.15, 0])/np.hypot(1, .15)          # its mouth, to the room
    s = np.array([-d[1], d[0], 0])
    c = np.array([x, y, .36])+d*.462
    e = [c+s*(.155*math.cos(t))+np.array([0, 0, .145*math.sin(t)]) for t in np.linspace(0, math.tau, 13)[:-1]]
    _poly(M, TAR, e, d, (.02, .012, .008), [(.05+.0004*math.cos(t), .92+.0004*math.sin(t)) for t in np.linspace(0, math.tau, 13)[:-1]])
    for t in range(22):                                    # a bank of coals behind the lip: black lumps, and the glow between them
        u = R.uniform(-1, 1)
        q = c+d*R.uniform(.006, .016)+s*u*.115+np.array([0, 0, -.10+R.uniform(0, .075)*(1-u*u*.7)])
        r = R.uniform(.013, .024)
        ring = [q+s*r*math.cos(a)*R.uniform(.8, 1.2)+np.array([0, 0, r*.75*math.sin(a)*R.uniform(.7, 1.2)]) for a in np.linspace(0, math.tau, 6)[:-1]]
        if t % 3:
            _poly(M, SALT, ring, d, np.array((.10, .085, .08))*R.uniform(.5, 1.6))
        else:
            _poly(M, PANE, [v-d*.004 for v in ring], d, (1., .30, .07), [(.02+.01*math.cos(a), .02+.01*math.sin(a)) for a in np.linspace(0, math.tau, 6)[:-1]])
    craft.rope(M, [q+d*.012 for q in (*e, e[0])], .030, craft.Stock(FLOOR, {"rope": (0, .2), "bar": (0, .2)}, 4., "stone"), "bar", sides=8, col=(.15, .10, .075), tail=False)
    M.solid((x, y, .5), (.86, .86, 1.0))
    M.solid((x, y, .035), (1.2, 1.16, .07))
    FIRES.setdefault("Hut", []).append(dict(id="stove", kind="shut", fixture="built in", at=[round(float(v), 3) for v in c], light=False, why="a slit of glow only"))
    # built along the south wall: his board under the window's light and a shelf over it, all of one plank
    board(M, (-X+.02, -Y+.30, .76), (-.55, -Y+.30, .76), .56, .06, R, S=TARRED, col=.95)
    for x in (-X+.35, -1.7, -.75):
        craft.member(M, (x, -Y+.04, .30), (x, -Y+.50, .72), .08, .10, TARRED, "beam1", up=(1, 0, 0), col=.8)
    M.solid((-X/2-.28, -Y+.30, .76), (X-.55, .56, .07))
    board(M, (-X+.10, -Y+.16, 1.62), (-.70, -Y+.16, 1.62), .26, .04, R, S=TARRED, col=.9)
    for x in (-X+.35, -.95):
        craft.member(M, (x, -Y+.03, 1.36), (x, -Y+.25, 1.59), .05, .06, TARRED, "edge", up=(1, 0, 0), col=.8)
    # a rail of pegs by the door, and the hook where the key hangs, by itself
    craft.member(M, (.20, Y-.055, 1.68), (2.2, Y-.055, 1.68), .10, .05, TARRED, "board1", up=(0, 1, 0), col=.95) if False else board(M, (.05, Y-.06, 1.68), (2.2, Y-.06, 1.68), .12, .04, R, S=TARRED, col=.95, up=(0, -1, 0))
    for x in np.arange(.25, 2.15, .30):
        craft.pin(M, (x, Y-.05, 1.67), (x, Y-.21, 1.72), .016, O, "end", sides=6, heads=(False, True))
    hoist.hook(M, (-2.15, Y-.10, 1.58), .035, .008, FE, "bar")
    # one crab's shell plate over the bed's head, salt on its edge
    q = np.array([X-.055, -1.05, 1.72])
    A = np.linspace(0, math.tau, 33)
    fan = lambda a: 1+.030*math.cos(16*a)+.05*math.cos(2*a)
    prof = [(.03, .175), (.25, .170), (.50, .148), (.74, .105), (.90, .058), (.985, .026), (1., .008), (.95, -.012)]
    G = np.array([[q+np.array([-h*(1+(.10*math.cos(16*a)+.05*math.sin(5*a))*min(1, k*1.6)), .50*k*fan(a)*math.cos(a), .35*k*fan(a)*math.sin(a)+(.03*k if math.sin(a) > 0 else 0)]) for a in A] for k, h in prof])
    G[:, -1] = G[:, 0]
    f = np.cross(G[1, 1]-G[1, 0], G[2, 0]-G[1, 0])[0] > 0
    red = np.array((.30, .125, .075))
    C = np.array([[red*k*(1+.22*math.cos(16*a))+np.array((.34, .32, .29))*w for a in A] for k, w in ((.75, 0), (.95, 0), (1.05, 0), (.85, .02), (1., .10), (1.1, .45), (1., .55), (.4, .1))])
    M.grid(FLOOR, G, np.array([[(.5+k*.16*math.cos(a), .5+k*.12*math.sin(a)) for a in A] for k, h in prof]), np.clip(C, 0, 1), True, flip=bool(f))
    for y in (-.22, .22):
        craft.pin(M, (X-.01, q[1]+y, q[2]+.27), (X-.17, q[1]+y, q[2]+.31), .016, O, "end", sides=6, heads=(False, True))
    return M


# ---- the shed ---------------------------------------------------------------------------------------------------------------------------------------------

S_X, S_Y, S_WALL, S_HIGH = SH["x"]-.10, SH["y"]-.10, 2.12, 1.35
S_DOOR = (-1, DOORS["Shed"][0], SW, SHH-.04)
MATS = [(-3.45, 1.35), (-2.05, 1.35), (-.65, 1.35), (.75, 1.35), (2.15, 1.35), (3.45, 1.35)]          # where the six lie, their heads to the back wall


def shed():
    """Reed and poles, a floor of earth, no window. Six hollows in old reed show where six lie, close, their heads to the back."""
    M = mesh.Mesh()
    R, g = rand("shed inside"), np.random.default_rng(43)
    X, Y, W, H = S_X, S_Y, S_WALL, S_HIGH
    earth(M, X, Y, EARTH*(.80, .80, .82), .02, [(1.2, -1.6, 1.4, .5), (0, -.7, 2.5, .25)])
    for p, q, o, gap in (((-X, -Y), (X, -Y), (0, 1), (S_DOOR[1]+X-SW/2-.14, S_DOOR[1]+X+SW/2+.14)), ((X, Y), (-X, Y), (0, -1), None), ((X, -Y), (X, Y), (-1, 0), None), ((-X, Y), (-X, -Y), (1, 0), None)):
        p, q, o = np.array(p), np.array(q), np.array(o)
        L = np.linalg.norm(q-p)
        d = (q-p)/L
        ends_ = abs(o[0]) > 0
        for s0, s1 in [(0, L)] if gap is None else [(0, gap[0]), (gap[1], L)]:
            top = (lambda s: arch((p+d*s)[1], Y, W, H)) if ends_ else (lambda s: W+.02)
            backing(M, p+d*s0, p+d*s1, 0, W+.12, o, S=TARRED)        # dark behind the reed: what shows between the stems is no sky
            cuts = np.linspace(s0, s1, max(2, round((s1-s0)/.8))+1) if ends_ else [s0, s1]
            for i, (e0, e1) in enumerate(zip(cuts, cuts[1:])):
                for z, u, hs in ((-.03, .05, lambda s: top(s)+.20),):       # up past the thatch: an uneven top shows no sky
                    v0, v1, h0, h1 = p+d*e0+o*u, p+d*e1+o*u, hs(e0), hs(e1)
                    if np.cross(v1-v0, o) > 0:
                        v0, v1, h0, h1 = v1, v0, h1, h0
                    cover.reed_wall(M, v0, v1, z, h0, ROPE, high1=h1, both=False, ragged=.03, seed=i+int(z*10), ties=(), col=.78)
            for z in (.45, 1.05, 1.68):
                tube(M, OLD, [np.array([*(p+d*s+o*.085), z+.015*math.sin(s*2.3+z)]) for s in np.linspace(s0+.02, s1-.02, 4)], .028, 5, .65)
                for s in np.linspace(s0+.3, s1-.3, max(2, round((s1-s0)/.95))):
                    wind(M, (*(p+d*s+o*.080), z+.015*math.sin(s*2.3+z)), (*d, 0), .068, .068, 3, .009, ROPE)
        if ends_:
            v = np.linspace(-Y, Y, 13)
            _poly(M, TAR, [(p[0]-o[0]*.02, y, arch(y, Y, W, H)+.05) for y in v]+[(p[0]-o[0]*.02, Y, W-.1), (p[0]-o[0]*.02, -Y, W-.1)], (*o, 0), .16)
        for s in np.linspace(0, L, round(L/2.1)+1)[:-1]:
            if gap and gap[0]-.1 < s < gap[1]+.1:
                continue
            f = p+d*s+o*.12+d*(.12 if s == 0 else 0)
            zt = arch(f[1], Y, W, H) if ends_ else W+.05
            tube(M, OLD, [np.array([*f, -.1]), np.array([*(f+d*R.uniform(-.04, .04)), zt/2]), np.array([*f, zt])], [.075, .068, .06], 7, R.uniform(.6, .8))
        if gap is None:
            m = (p+q)/2-o*.1
            M.solid((*m, 1.6), (abs(d[0])*L+.2, abs(d[1])*L+.2, 3.4))
        else:
            for s0, s1 in ((0, gap[0]), (gap[1], L)):
                M.solid((*(p+d*(s0+s1)/2-o*.1), 1.3), (s1-s0, .2, 2.8))
    doorway(M, R, S_DOOR, Y, S=O)
    vault(M, R, X, Y, W, H, "reed", 1.7, ribs=O, col=.55)
    ridge = arch(0, Y, W, H)-.13                            # the log that the two poles carry, under every rib
    tube(M, OLD, [np.array([-X+.05, .01, ridge]), np.array([0, -.02, ridge-.03]), np.array([X-.05, .01, ridge])], .065, 7, .7)
    for x in (-1.45, 1.45):                                # two poles in the middle, polished at the height of a hand
        P = [np.array([x, .05, -.1]), np.array([x+.03, .0, 1.2]), np.array([x, 0, ridge])]
        tube(M, OLD, P, [.085, .078, .07], 8, [.6, 1., .6])
        M.solid((x, 0, 1.6), (.17, .17, 3.2))
        for z in (1.72, 1.80):
            craft.pin(M, (x-.17, 0, z), (x+.17, 0, z+.02), .018, O, "end", sides=6)
        wind(M, (x, 0, ridge-.06), (0, 0, 1), .19, .19, 4, .012, ROPE)
    craft.rope(M, [np.array([-1.45, 0, 1.95]), np.array([-.7, 0, 1.86]), np.array([0, 0, 1.83]), np.array([.7, 0, 1.86]), np.array([1.45, 0, 1.95])], .012, ROPE)
    # old reed under each of the six, trodden to the shape of who lies there, and a sill of split logs at their feet
    for i, (x, y) in enumerate(MATS):
        hx, y0, y1 = R.uniform(.50, .58), y-1.0+R.uniform(0, .10), min(y+1.03, Y-.14)
        U_, V_ = np.linspace(-1, 1, 7), np.linspace(-1, 1, 9)
        skew, ph, th = R.uniform(-.07, .07), R.uniform(0, 6), R.uniform(.55, .95)
        lie = lambda u, v: .030*(1-abs(u)**7)*(1-abs(v)**11)*(1-.5*math.exp(-(u/.52)**2-((v+.05)/.62)**2))+.018*math.sin(v*5+ph)*math.sin(u*2+ph)
        for k, (w_, h_) in enumerate(((1.08, .0), (1., .036))):        # two old reed mats, one on the other, trodden hollow; the pallet lies on them
            tw = (R.uniform(-.06, .06), R.uniform(-.05, .05))
            G = np.array([[(x+u*hx*w_+skew*v+tw[0]*v+tw[1]*k, (y0+y1)/2+v*(y1-y0)/2*(1 if k else .97), .02+h_+(lie(u, v) if k else .008*math.sin(u*3+v*4+ph))) for u in U_] for v in V_])
            cover.mat_over(M, G, ROPE, fringe=.16, thick=.045, col=th*np.array((1., .94, .82))*(1. if k else .8), out=(0, 0, 1), seed=i*3+k)
    for x0, x1 in ((-4.0, -1.35), (-1.25, 1.35), (1.45, 4.0)):
        tube(M, OLD, [np.array([x0, .21, .055]), np.array([(x0+x1)/2, .20, .07]), np.array([x1, .21, .055])], .07, 7, .75, cap=True)
    # one lamp that is theirs: a lump of salt on the sill by the door, burning whatever drips from the pan-house lamps
    import mine
    n = len(mine.LAMPS)
    mine.lamp(M, g, (-.35, -Y+.42, .47))
    p = mine.LAMPS.pop()
    A = np.linspace(0, math.tau, 8)                         # it stands on a block of old salt with a flat foot and a flat top
    k_ = [R.uniform(.90, 1.10) for _ in A[1:]]
    k_.append(k_[0])
    G = np.array([[(-.35+r*k_[i]*math.cos(a), -Y+.42+r*k_[i]*math.sin(a), z) for i, a in enumerate(A)] for z, r in ((-.03, .275), (.10, .270), (.34, .245), (.44, .225), (.468, .19))])
    M.grid(SALT, G, np.array([[(i*.09, z*.4) for i in range(8)] for z in (0, .13, .37, .47, .52)]), np.array([.45, .75, .95, 1.1, 1.15])[:, None, None]*np.array((.46, .42, .39))*np.ones((1, 8, 1)), False)
    M.poly(SALT, G[-1, :-1], None, (.50, .46, .42))
    M.solid((-.35, -Y+.42, .23), (.42, .40, .47))
    FIRES.setdefault("Shed", []).append(dict(id="lamp", kind="candle", at=[round(float(v), 3) for v in p], light=True, shadow=True, fixture="built in"))
    return M


LEAF = dict(PanHouse=("PanHouseDoor", P_DOOR, P_Y), Hut=("HutDoor", H_DOOR, H_Y), Shed=("ShedDoor", S_DOOR, S_Y))
MAKE = dict(PanHouse=pan_house, Hut=hut, Shed=shed)
VIEWS = dict(
    PanHouse=dict(pans=((8.0, -2.9, 1.9), (-3.5, .6, 1.1), 17), pans2=((-3.2, 2.75, 1.75), (5., -.6, 1.2), 16), loft=((-6.05, -1.9, 4.15), (-8.7, 1.6, 2.9), 14), overpans=((-6.1, -.3, 4.0), (4., .4, .9), 17), door=((2.0, -2.6, 1.8), (8.4, -1.6, 1.1), 15),
                  rack=((-2.6, -2.2, 1.8), (1.9, -3.1, .9), 16), stores=((5.4, .9, 1.85), (8.9, 2.2, .7), 15), shelf=((-3.6, 1.9, 1.8), (1.5, 3.3, .8), 16)),
    Hut=dict(room=((2.45, -1.75, 1.85), (-2.0, .6, 1.1), 15), stove=((-2.45, -1.0, 1.8), (2.2, .4, 1.1), 15)),
    Shed=dict(shed_in=((3.7, -2.05, 1.75), (-2.4, 1.0, .7), 15), shed_door=((-3.6, .0, 1.7), (1.8, -1.9, 1.1), 15)))
DAY = (.86, .93, 1.)
LIGHTS = dict(
    PanHouse=[dict(id="vents", at=(-1.5, -3.0, 1.9), colour=DAY, watts=260., soft=.5, radius=7., shadow=False, fixture="the day through the front vents"), dict(id="vents-east", at=(6.6, 2.9, 1.8), colour=DAY, watts=220., soft=.5, radius=6., shadow=False, fixture="the day through the east vents")],
    Hut=[dict(id="window", at=(-2.3, -.35, 1.6), colour=(1., .93, .80), watts=260., soft=.4, radius=6., shadow=True, fixture="the day in the window")],
    Shed=[dict(id="chinks", at=(-2.6, -.6, 1.9), colour=DAY, watts=110., soft=.8, radius=7., shadow=False, fixture="what comes through the reed")])
AMBIENT = dict(PanHouse=((.27, .235, .20), (.20, .175, .15), (.24, .21, .18)), Hut=((.30, .265, .22), (.21, .19, .165), (.27, .235, .20)), Shed=((.20, .195, .175), (.14, .135, .12), (.18, .175, .155)))


def models(room):
    sig = hashlib.sha1(b"".join((HERE/f"{f}.py").read_bytes() for f in ("rooms", "mine", "salt", "stock", "yard", "land"))).hexdigest()
    f = HERE/"draft"/"maps"/f"room-{room}.pkl"
    if f.exists():
        s, q = pickle.loads(f.read_bytes())
        if s == sig:
            return q
    import yard
    k, door, _ = LEAF[room]
    FIRES.pop(room, None)
    P = {room+"Inside": MAKE[room](), k: yard.pieces_leaf(k)}
    q = dict(parts={n: (m.parts, m.boxes, m.hulls) for n, m in P.items()}, fires=FIRES[room])
    f.write_bytes(pickle.dumps((sig, q)))
    return q


def meshes(room):
    out = {}
    for k, (a, b, c) in models(room)["parts"].items():
        m = out[k] = mesh.Mesh()
        m.parts, m.boxes, m.hulls = a, b, c
    import cutup
    import mend
    E = EYES[room]+[v[0] for k, v in VIEWS[room].items() if k != "plan"]
    return cutup.room(mend.mend(out, [(*q, 1.) for q in placed(room, out)], E, "room-"+room), E, (LEAF[room][0],))


# where people stand in each, beside the views
EYES = dict(PanHouse=[(x, y, 1.65) for x in (-8., -5., -2., 1., 4., 7.) for y in (-2.6, -1.2, 2.6)]+[(-7.8, 0., 4.), (-7.8, 2.4, 4.)], Hut=[(x, y, 1.65) for x in (-2.2, 0., 2.2) for y in (-1.6, 0., 1.5)], Shed=[(x, y, 1.65) for x in (-3.4, 0., 3.4) for y in (-1.8, 0., 1.8)])


def placed(room, P):
    """P: the room's models, whole or cut: all but its door stand at its origin."""
    k, (side, x, w, h), Y = LEAF[room]
    return [*((n, 0., 0., 0., 0.) for n in P if n != k), (k, x+side*-w/2, side*(Y+.03), 0. if side > 0 else math.pi, 0.)]


def scene(room):
    from lite import fire
    q = models(room)
    lights = LIGHTS[room]+[dict(at=l["at"], colour=(1., .52, .22) if l["kind"] != "candle" else (1., .62, .30), watts=(200. if l["kind"] != "candle" else 95.), soft=.10, radius=l["radius"]) for l in fire.lights(q["fires"])]
    if room == "Hut":
        lights.append(dict(at=(.72, .40, .40), colour=(1., .42, .15), watts=42., soft=.12))
    P = {k: m.merged() for k, m in meshes(room).items()}
    return dict(pieces=P, placed=placed(room, P), fires=q["fires"], lights=lights, ambient=AMBIENT[room], views=VIEWS[room], haze=0., exposure=1.0)


if __name__ == "__main__":
    for r in MAKE:
        for k, m in meshes(r).items():
            print(r, k, m.count, m.bounds()[0].round(2), m.bounds()[1].round(2))
