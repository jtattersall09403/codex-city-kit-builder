"""The saltern's own working furniture, both rooms' and yard's: what the house that boils salt and the men who cut it stand their work on, and what no held piece is.

    python cities/coldbrine/joinery.py        measures each off its model into kits/core/furnish/made/coldbrine.json, where furnish/put.py finds it

Each stands at z 0 about its own middle, its front to -y, its back straight. MADE: word -> (maker, model, kind, the held piece nearest to it, what that lacks)."""
import json
import math

import numpy as np

import salt
from stock import CRUST, FE, FLOOR, HERE, O, ROPE, T, beam, board, craft, curve, mesh, rand, tube, wind

WHITE = np.array((1., .985, .955))


def mound(M, x, y, z, w, d, h, seed, lean=0., col=1.):
    """Loose salt that fills a box w by d from z up to h in the middle, cut by the shovel along its front: lean lowers the front edge."""
    g = np.random.default_rng(seed)
    nx, ny = max(5, round(w/.16)), max(5, round(d/.16))
    u, v = np.meshgrid(np.linspace(-1, 1, nx+1), np.linspace(-1, 1, ny+1), indexing="ij")
    a, b = g.uniform(0, 6, 2)
    H = h*(1-.45*np.abs(u)**2.2)*(1-.35*np.abs(v)**2.4)+.05*h*(np.sin(u*5+a)*np.sin(v*4+b)+.5*np.sin(u*11+b))-lean*np.clip(-v, 0, 1)**1.5
    G = np.stack([x+u*w/2, y+v*d/2, z+np.maximum(H, .01)], -1)
    M.grid(CRUST, G, G[..., :2]/3.+g.uniform(0, 1, 2), np.clip(.80+.24*(H/h), .6, 1.04)[..., None]*WHITE*col, True, flip=np.cross(G[1, 0]-G[0, 0], G[0, 1]-G[0, 0])[2] > 0)
    return lambda px, py: z+float(np.interp((py-y)/d*2, np.linspace(-1, 1, ny+1), [np.interp((px-x)/w*2, np.linspace(-1, 1, nx+1), H[:, j]) for j in range(ny+1)]))


def lumps(M, at, n, seed, r=(.03, .07)):
    """Broken lumps that lie on a mound. at: g -> (x, y, z)."""
    g = np.random.default_rng(seed)
    salt.cubes(M, [(*at(g), g.uniform(*r)) for _ in range(n)], g, mat=CRUST, tint=WHITE)


def spill(M, x, y, z, a, b, h, seed, n=11, col=1.):
    """A thin drift of loose salt, its edge run out unevenly: a by b half across, h at its thickest."""
    g = np.random.default_rng(seed)
    A = np.linspace(0, math.tau, n+1)
    k = 1+g.uniform(-.34, .30, n+1)
    k[-1] = k[0]
    o = g.uniform(-.25, .25, 2)
    G = np.array([[(x+a*(q*kk*math.cos(t)+o[0]*(1-q)), y+b*(q*kk*math.sin(t)+o[1]*(1-q)), z+w*h) for t, kk in zip(A, k)] for q, w in ((1., -.12), (.74, .42), (.42, .86), (.03, 1.))])
    G[1:3, :-1, 2] += g.uniform(-.16, .16, (2, n))*h
    G[:, -1] = G[:, 0]
    M.grid(CRUST, G, G[..., :2]/3.+g.uniform(0, 1, 2), np.array([.66, .84, .97, 1.])[:, None, None]*WHITE*col*np.ones((4, n+1, 1)), True)


def swept(M, x0, x1, y, z, n, seed, a=(.05, .17), b=(.022, .05), h=(.010, .030)):
    """What a broom leaves in a corner or a gutter: drifts of every length with bare wood between them, and crumbs."""
    g = np.random.default_rng(seed)
    X = np.linspace(x0, x1, n+1)
    for i in range(n):
        spill(M, g.uniform(X[i], X[i+1]), y+g.uniform(-.008, .008), z, g.uniform(*a), g.uniform(*b), g.uniform(*h), seed*31+i, n=8)
    lumps(M, lambda g: (g.uniform(x0, x1), y+g.uniform(-b[1], b[1])*.8, z+.008), n+2, seed+1, r=(.010, .024))


def bin_():
    """Two bays of tarred plank against a wall, their fronts of loose boards dropped between grooved posts: fine salt in one, grey in the other, shovelled down to the third board."""
    M, R = mesh.Mesh(), rand("salt bin")
    W, D, H = 2.0, .84, 1.12
    for x in (-W/2+.055, 0, W/2-.055):                     # posts before and behind, and the boards of three sides let in between them
        for y, h in ((-D/2+.055, .94), (D/2-.055, H+.10)):
            beam(M, (x, y, 0), (x, y, h), .11, .11, R, S=T, arris=.010)
        for k in range(5 if x else 4):
            z = .14+k*.205
            dy = D-.22
            board(M, (x, -dy/2-.03, z), (x, dy/2+.03, z), .195, .034, R, S=O, up=(1, 0, 0))
        for q in ((x, -D/2+.055, .30), (x, -D/2+.055, .66)):
            craft.pin(M, np.array(q)-(0, .07, 0), np.array(q)+(0, .02, 0), .014, FE, "worn", sides=5, heads=(True, False))
    for k in range(5):
        board(M, (-W/2+.10, D/2-.075, .14+k*.205), (W/2-.10, D/2-.075, .14+k*.205), .198, .034, R, S=O, up=(0, 1, 0))
    for s, n in ((-1, 3), (1, 4)):                          # the loose fronts, and one leans where it was lifted out
        for k in range(n):
            e = R.uniform(-.006, .006)
            board(M, (s*W/4-(W/4-.10), -D/2+.075+e, .13+k*.19), (s*W/4+(W/4-.10), -D/2+.075-e, .13+k*.19), .180, .030, R, S=O, up=(0, 1, 0), col=R.uniform(.8, 1.05))
    beam(M, (-W/2+.02, D/2-.055, H+.13), (W/2-.02, D/2-.055, H+.13), .12, .07, R, S=T, arris=.010)
    for s in (-1, 1):
        board(M, (s*W/4-(W/4-.10), 0, .035), (s*W/4+(W/4-.10), 0, .035), D-.16, .03, R, S=O, col=.5)
    for s, n, h, c, k in ((-1, .54, .34, 1., 1), (1, .66, .42, np.array((.80, .79, .76)), 2)):
        f = mound(M, s*W/4, 0, n-.06, W/2-.12, D-.20, h, 60+k, lean=(.15, .19)[k-1], col=c)
        g_ = lambda g, s=s, f=f: (lambda px, py: (px, py, f(px, py)))(s*W/4+g.uniform(-.32, .32), g.uniform(-.24, .24))
        lumps(M, g_, 9, 70+k)
    salt.crust(M, [(-W/2+.05, -D/2-.004, .01), (-W/2+.06, -D/2-.004, .13), (-W/2+.055, -D/2-.004, .27)], (0, -1, 0), [.05, .036, .010], .016, sink=.01, seed=21)
    salt.crust(M, [(.02, -D/2-.004, .01), (.01, -D/2-.004, .05), (0, -D/2-.004, .09)], (0, -1, 0), [.05, .03, .012], .014, sink=.01, seed=22)
    for x, a, b, h in ((-.62, .20, .05, .030), (.36, .30, .07, .045), (.74, .12, .04, .022)):       # what the shovel dropped before it
        spill(M, x, -D/2+.01, 0., a, b, h, int(x*50)+90)
    lumps(M, lambda g: (g.uniform(-.8, .85), -D/2+g.uniform(-.05, .02), .015), 7, 44, r=(.014, .034))
    M.solid((0, 0, .36), (W, D, .72))
    M.solid((0, .16, .84), (W, D-.32, .24))
    M.solid((0, D/2-.055, .60), (W, .11, 1.20))
    return M


def cone(M, x, y, z, seed, h=.46, r=.215, full=1.):
    """A long basket of split cane, narrow at the foot, heaped with wet salt that drains through its point."""
    g = np.random.default_rng(seed)
    craft.turned(M, (x, y, z), (0, 0, 1), [(0, r*.34), (.02, r*.42), (h*.5, r*.74), (h*.94, r), (h*.97, r*1.09), (h+.018, r*1.10), (h+.026, r*.98), (h*.93, r*.90)], ROPE, "cane", sides=11, col=g.uniform(.72, .95), cap=False)
    A = np.linspace(0, math.tau, 13)
    k = 1+.09*np.sin(A*2+seed)
    k[-1] = k[0]
    G = np.array([[(x+r*q*kk*math.cos(a), y+r*q*kk*math.sin(a), z+h*.93+t*full) for a, kk in zip(A, k)] for q, t in ((.93, 0.), (.72, .070), (.40, .135), (.02, .158))])
    G[0, :, :2] = np.stack([x+r*.93*np.cos(A), y+r*.93*np.sin(A)], -1)
    M.grid(CRUST, G, G[..., :2]/3.+seed*.31, np.array([.78, .93, 1.02, 1.03])[:, None, None]*WHITE*np.ones((4, 13, 1)), True)


def rack():
    """Where wet salt drips: two rows of cane cones hung through a frame of poles, and under each row a gutter cut from a log that carries the bitter water to a pail's lip."""
    M, R = mesh.Mesh(), rand("draining rack")
    W, D = 1.90, .72
    for x in (-W/2+.05, 0, W/2-.05):
        beam(M, (x, D/2-.05, 0), (x, D/2-.05, 1.62), .10, .10, R, S=O, arris=.010)
        beam(M, (x, -D/2+.06, 0), (x, -D/2+.06, .92), .10, .10, R, S=O, arris=.010)
        beam(M, (x, D/2-.06, 1.13), (x, -.06, 1.13), .07, .08, R, S=O)
        beam(M, (x, D/2-.06, .62), (x, -D/2+.02, .62), .07, .08, R, S=O)
        beam(M, (x, D/2-.08, .16), (x, -D/2+.08, .16), .06, .07, R, S=O)
    rows = [(-.17, .62, (-.70, -.26, .26, .70)), (.155, 1.13, (-.68, -.24, .25, .68))]
    for j, (y, z, X) in enumerate(rows):                     # a row lies between two rails, each cone wedged where it is as thick as the gap
        for s in (-1, 1):
            tube(M, "CbOld", [np.array([-W/2-.03, y+s*.185, z+.075]), np.array([0, y+s*.187, z+.069]), np.array([W/2+.03, y+s*.185, z+.075])], .032, 7, R.uniform(.7, .95), cap=True)
        for i, x in enumerate(X):
            if (j, i) == (1, 3):
                continue                                    # one has been taken to the pans to be filled
            cone(M, x, y, z-.21, 11+j*7+i, full=R.uniform(.25, 1.25))
            lumps(M, lambda g, x=x: (x+g.uniform(-.13, .13), y+g.uniform(-.13, .13), z+.245), 2, 40+j*7+i, r=(.018, .042))
        for x in (-W/2+.05, W/2-.05):
            wind(M, (x, y-.185, z+.072), (0, 0, 1), .12, .10, 3, .009, ROPE)
        gz = .665 if j else .20      # each lies on its row of rails
        for s in (-1, 1):                                    # the gutter: two planks set as a V, white along the bottom
            board(M, (-W/2+.02, y+s*.060, gz+.055), (W/2-.02, y+s*.060, gz+.040), .15, .024, R, S=T, up=(0, -s*.75, .66), col=.9)
        swept(M, -W/2+.24, W/2-.24, y, gz+.004, 4-j, 50+j, b=(.018, .036), h=(.008, .020))
        g = np.random.default_rng(90+j)
        for x in X[:3]:                                      # what hangs under each point
            L = g.uniform(.03, .075)
            tube(M, CRUST, [np.array([x, y, z-.19]), np.array([x, y, z-.215]), np.array([x+.004, y, z-.215-L])], [.045, .030, .005], 6, 1., lumps=.14, u=x)
    beam(M, (-W/2+.0, D/2-.05, 1.58), (W/2-.0, D/2-.05, 1.58), .07, .09, R, S=O)
    g = np.random.default_rng(8)
    for x in (-.62, .1, .58):                                # and what has dripped on the floor
        G = np.array([[(x+q*.20*(1+.2*math.sin(2*a+x*9))*math.cos(a), -.12+q*.15*(1+.2*math.sin(3*a+x*5))*math.sin(a), t) for a in np.linspace(0, math.tau, 11)] for q, t in ((1., -.004), (.7, .022), (.3, .040), (.02, .042))])
        G[:, -1] = G[:, 0]
        M.grid(CRUST, G, G[..., :2]/3., np.array([.7, .85, .95, .95])[:, None, None]*WHITE*np.ones((4, 11, 1)), True)
    M.solid((0, -.17, .55), (W, .40, 1.02))
    M.solid((0, .17, .80), (W, .40, 1.58))
    return M


def bench():
    """The packing bench: a plank top a hand thick, dished where the sacks are filled, a raised lip at its back and one end so that salt is swept and not lost, a shelf of moulds below."""
    M, R = mesh.Mesh(), rand("packing bench")
    W, D, H = 1.88, .70, .88
    y = -D/2
    for i, w in enumerate((.235, .24, .225)):
        board(M, (-W/2+R.uniform(0, .02), y+w/2, H-.0325), (W/2-R.uniform(0, .02), y+w/2, H-.0325+R.uniform(-.002, .002)), w-.006, .065, R, S=O, arris=.010, col=(1.08, .92, .84)[i])
        y += w
    for x in (-W/2+.18, W/2-.18):
        for s in (-1, 1):
            beam(M, (x, s*(D/2-.06), 0), (x, s*(D/2-.10), H-.06), .11, .11, R, S=T, arris=.012)
        beam(M, (x, -D/2+.03, H-.115), (x, D/2-.03, H-.115), .09, .10, R, S=T, arris=.010)
        beam(M, (x, -D/2+.10, .22), (x, D/2-.10, .22), .07, .08, R, S=T)
        for s in (-1, 1):
            craft.pin(M, (x, s*(D/2-.12), H-.01), (x, s*(D/2-.12), H+.006), .016, O, "end", sides=6, heads=(False, True))
    beam(M, (-W/2+.18, 0, .21), (W/2-.18, 0, .21), .08, .07, R, S=T)
    for i, w in enumerate((.17, .19)):
        board(M, (-W/2+.10, -.11+i*.20, .275), (W/2-.10, -.11+i*.20, .275), w, .028, R, S=O)
    board(M, (-W/2+.01, D/2-.018, H+.075), (W/2-.01, D/2-.018, H+.075), .15, .030, R, S=T, up=(0, 1, 0))
    board(M, (W/2-.02, -D/2+.05, H+.05), (W/2-.02, D/2-.04, H+.05), .10, .028, R, S=T, up=(1, 0, 0))
    for i, x in enumerate((-.60, -.22, .17)):              # moulds on the shelf below: frames of four boards, two with their block of salt still in them
        w, d, h = .32, .28, .20
        z = .292
        for s in (-1, 1):
            board(M, (x-w/2, -.01+s*(d/2-.012), z+h/2), (x+w/2, -.01+s*(d/2-.012), z+h/2), h, .022, R, S=O, up=(0, 1, 0))
            board(M, (x+s*(w/2-.030), -.01-d/2+.024, z+h/2), (x+s*(w/2-.030), -.01+d/2-.024, z+h/2), h-.02, .022, R, S=O, up=(1, 0, 0))
        if i == 1:
            M.poly(FLOOR, [(px, py, z+.012) for px, py in ((x-w/2+.04, -.01-d/2+.024), (x+w/2-.04, -.01-d/2+.024), (x+w/2-.04, -.01+d/2-.024), (x-w/2+.04, -.01+d/2-.024))], None, (.12, .11, .10))
            continue
        f = mound(M, x, -.01, z+h-.075, w-.076, d-.046, (.075, 0, .060)[i], 80+i)
        lumps(M, lambda g, x=x, f=f: (lambda px, py: (px, py, f(px, py)))(x+g.uniform(-.09, .09), -.01+g.uniform(-.08, .08)), 6, 84+i, r=(.018, .040))
    swept(M, -W/2+.12, W/2-.12, D/2-.075, H, 6, 5)
    spill(M, .42, -.02, H, .20, .13, .040, 6)               # and a heap left where the last sack was filled
    lumps(M, lambda g: (g.uniform(.15, .7), g.uniform(-.2, .14), H+.010), 8, 7, r=(.012, .030))
    for x in (-W/2+.18, W/2-.18):
        salt.crust(M, [(x-.05, -D/2+.055-.055, .005), (x-.02, -D/2+.055-.058, .05), (x+.02, -D/2+.055-.056, .10)], (0, -1, 0), [.05, .036, .012], .014, sink=.012, seed=int(x*7)+13)
    M.solid((0, 0, H-.05), (W, D, .10))
    M.solid((0, D/2-.018, H+.075), (W-.02, .034, .15))
    M.solid((W/2-.02, 0, H+.05), (.034, D-.08, .10))
    M.solid((0, 0, .24), (W-.18, .44, .10))
    for x in (-W/2+.18, W/2-.18):
        M.solid((x, 0, H/2-.05), (.11, D-.08, H-.10))
    return M


def tubs():
    """Three low half-tubs of staves in a row on two runners: grey salt, fine salt, and one with the wet still standing in it."""
    M, R = mesh.Mesh(), rand("tub row")
    r, h = .285, .37
    for y in (-.15, .15):
        beam(M, (-.96, y, .035), (.96, y, .035), .08, .07, R, S=T)
    for i, x in enumerate((-.635, 0., .635)):
        z, n = .07, 13
        for k in range(n):
            a, b = k*math.tau/n, (k+1)*math.tau/n
            e = h+R.uniform(-.008, .012)
            c = R.uniform(.72, 1.05)
            v = R.uniform(.04, .3)
            row = f"board{R.randrange(4)}"
            G = np.array([[(x+q*math.cos(t), q*math.sin(t), z+t_) for t in (a, b)] for t_, q in ((0, r*.90), (h*.5, r*.96), (e, r))])
            uv = np.array([[(t_/2.+k*.37, float(O.v(row, s))) for s in (v, v+.6)] for t_, _ in ((0, 0), (h*.5, 0), (e, 0))])
            M.grid(O.mat, G, uv, np.array([.55, .9, 1.])[:, None]*np.ones(2)*c, True)
            q = [(x+u*math.cos(t), u*math.sin(t), z+w) for u, w, t in ((r, e, a), (r, e, b), (r-.028, e, b), (r-.028, e, a))]
            s = [float(O.v("end", w)) for w in (.3, .42)]
            M.quad(O.mat, *q, [(k*.1, s[0]), (k*.1+.06, s[0]), (k*.1+.06, s[1]), (k*.1, s[1])], 1.05*c)
            q = [(x+u*math.cos(t), u*math.sin(t), z+w) for u, w, t in ((r-.028, e, a), (r-.028, e, b), (r-.040, h*.55, b), (r-.040, h*.55, a))]
            M.quad(O.mat, *q, [(k*.37, uv[0, 0, 1]), (k*.37, uv[0, 1, 1]), (k*.37+.1, uv[0, 1, 1]), (k*.37+.1, uv[0, 0, 1])], [.8*c, .8*c, .45, .45])
        for t_ in (.09, .27):
            q = r*(.90+.10*t_/h)
            craft.turned(M, (x, 0, z+t_), (0, 0, 1), [(-.018, q-.004), (-.014, q+.007), (.014, q+.009), (.018, q-.002)], ROPE, "bark", sides=n, col=.8, cap=False)
        A = np.linspace(0, math.tau, n+1)
        top = (.30, .33, .26)[i]
        if i < 2:
            tint = WHITE*(.80 if i == 0 else 1.)
            g = np.random.default_rng(17+i)
            Q = ((1., 0.), (.82, .035), (.58, .080), (.30, .118), (.03, .125))
            k = 1+np.array([np.zeros(n+1), *(g.uniform(-w, w, n+1) for w in (.30, .22, .16)), np.zeros(n+1)])
            k[:, -1] = k[:, 0]
            o = g.uniform(-.05, .05, 2)
            G = np.array([[(x+(r-.034)*q*math.cos(a)+o[0]*(1-q), (r-.034)*q*math.sin(a)+o[1]*(1-q), z+top+t_*kk) for a, kk in zip(A, row)] for (q, t_), row in zip(Q, k)])
            M.grid(CRUST, G, G[..., :2]/3.+i*.4, np.array([.70, .88, .96, 1.02, 1.02])[:, None, None]*tint*np.ones((5, n+1, 1)), True)
            lumps(M, lambda g, x=x, top=top: (lambda q, t: (x+q*math.cos(t), q*math.sin(t), z+top+.115*(1-q/.26)+.008))(g.uniform(.02, .20), g.uniform(0, 6.28)), 7, 33+i, r=(.018, .042))
        else:
            M.poly(FLOOR, [(x+(r-.034)*math.cos(a), (r-.034)*math.sin(a), z+top) for a in A[:-1]], None, (.36, .47, .43))
            for a in (.4, 2.2, 4.5):
                salt.crust(M, [(x+(r-.05)*math.cos(a+d), (r-.05)*math.sin(a+d), z+top+.004) for d in (-.35, 0, .4)], (0, 0, 1), [.02, .045, .02], .014, sink=.006, seed=int(a*10))
        M.solid((x, 0, (h+z)/2), (r*1.86, r*1.86, h+z))
    M.solid((0, 0, .035), (1.92, .38, .07))
    return M


def _logs(M, x0, x1, y0, L, z0, z1, R, r=(.052, .094)):
    """Round wood laid in a crib from front to back, each lying in the hollow of two below it; its cut ends are seen."""
    lie, x = [], x0
    placed_ = []
    for _ in range(400):
        q = R.uniform(*r)
        best = None
        for t in np.linspace(x0+q, x1-q, 40):               # where would it come to rest
            z = max([z0+q]+[pz+math.sqrt(max((q+p)**2-(t-px)**2, 0)) for px, pz, p in placed_ if abs(t-px) < q+p])
            if best is None or z < best[1]-1e-6:
                best = (t, z, q)
        if best[1]+q > z1:
            lie.append(1)
            if len(lie) > 6:
                break
            continue
        placed_.append((best[0], best[1], q))
    for px, pz, q in placed_:
        e, f = R.uniform(-.04, .02), R.uniform(-.02, .03)
        c = R.uniform(.55, .95)
        b = R.uniform(-.006, .006)
        tube(M, "CbOld", [np.array([px, y0+e, pz]), np.array([px+b, y0+L*.5, pz-abs(b)]), np.array([px, y0+L+f, pz])], [q*.985, q*.955, q*.90], 7, c)
        ring = [(px+q*.985*math.cos(a), y0+e, pz+q*.985*math.sin(a)) for a in np.linspace(0, math.tau, 8)[:-1]]
        u0 = R.uniform(0, 1)
        s = [(u0+.5*q*math.cos(a), float(O.v("end", .5+.35*math.sin(a)))) for a in np.linspace(0, math.tau, 8)[:-1]]
        n = np.cross(np.subtract(ring[1], ring[0]), np.subtract(ring[2], ring[1]))
        M.poly("CbOld", ring if n[1] < 0 else ring[::-1], s if n[1] < 0 else s[::-1], 1.15*c)
        back = [(p_[0], y0+L+f, p_[2]) for p_ in ring]
        M.poly("CbOld", back[::-1] if n[1] < 0 else back, s[::-1] if n[1] < 0 else s, .9*c)
    return placed_


def crib():
    """The fuel crib: mangrove cut to the trench's length, stacked between stakes on two bearers to a tall man's chest, the near end already robbed for the night."""
    M, R = mesh.Mesh(), rand("fuel crib")
    W, D = 1.36, .56
    for y in (-.16, .16):
        beam(M, (-W/2+.02, y, .045), (W/2-.02, y, .045), .09, .09, R, S=T)
    for x in (-W/2+.045, W/2-.045):
        for y in (-.16, .16):
            tube(M, "CbOld", [np.array([x, y, 0]), np.array([x+.006, y, .6]), np.array([x-.004, y, 1.24])], [.045, .042, .036], 7, R.uniform(.7, .95), cap=True)
        beam(M, (x, -.24, 1.12), (x, .24, 1.12), .05, .06, R, S=O)
        for y in (-.16, .16):
            wind(M, (x, y, 1.12), (0, 0, 1), .10, .09, 3, .008, ROPE)
    _logs(M, -W/2+.09, W/2-.09, -D/2+.01, D-.03, .09, 1.02, R)
    M.solid((0, 0, .52), (W, D-.02, 1.04))
    return M


def props():
    """Pit timber waiting to be set: seven square props and a bundle of wedges on two sleepers, two of them bored through with old pins."""
    M, R = mesh.Mesh(), rand("prop stack")
    L = 1.9
    for x in (-.80, .77):
        beam(M, (x, -.36, .05), (x+.02, .36, .05), .12, .10, R, S=O)
    z = .10
    for j, Y in enumerate(((-.27, -.09, .10, .275), (-.19, .005, .20), (-.08, .12))):
        for y in Y:
            a, b = R.uniform(-.05, .05), R.uniform(-.012, .012)
            c, w = R.uniform(.45, 1.05), R.uniform(.128, .160)
            p, q = np.array((-L/2+a, y+b, z+.082)), np.array((L/2+a+R.uniform(-.06, .02), y-b, z+.082))
            beam(M, p, q, w, .160, R, S=T if (j, y) in ((0, .10), (1, -.19)) else O, col=c, arris=.014)
            for e, s in ((p, -1), (q, 1)):                   # sawn ends, paler than the weathered sides, each cut at its own place on the log
                u, v = R.uniform(0, 1), R.uniform(.36, .50)
                K = [(-1, -1), (1, -1), (1, 1), (-1, 1)][::s]
                M.quad(O.mat, *[e+(s*.003, m*(w/2-.016), k*.064) for m, k in K], [(u+m*w*.25, float(O.v('end', v+k*.28))) for m, k in K], R.uniform(1.0, 1.35))
        z += .164
    for y in (-.27, .10):
        for x in (-.7, .66):
            craft.pin(M, (x, y, .20), (x, y-.10, .20), .014, FE, "worn", sides=5, heads=(False, True)) if y < 0 else None
    for k in range(5):                                       # wedges, thrown on the top
        x, y, a = -.55+k*.09+R.uniform(-.02, .02), .02+R.uniform(-.05, .05), R.uniform(-.5, .5)
        e = np.array([math.sin(a), math.cos(a), 0])*.11
        craft.member(M, np.array([x, y, z+.026])-e, np.array([x, y, z+.026])+e, .062, .050, O, "edge", col=R.uniform(.9, 1.15), taper=.55, seed=k)
    salt.crust(M, [(.2, -.352, .13), (.34, -.354, .17), (.5, -.352, .14)], (0, -1, 0), [.02, .05, .02], .016, sink=.01, seed=9)
    M.solid((0, 0, .18), (L, .72, .36))
    M.solid((0, .01, .42), (L, .54, .20))
    return M


def vat():
    """The settling vat: brine stands in it a day and drops its mud before it goes to the first pan. Staves as tall as a table, three iron hoops, a plug low down over a short spout."""
    M, R = mesh.Mesh(), rand("settling vat")
    r, h, n = .55, .98, 22
    for x in (-.30, .30):
        beam(M, (x, -.40, .05), (x, .40, .05), .13, .10, R, S=T)
    z = .10
    for k in range(n):
        a, b = k*math.tau/n, (k+1)*math.tau/n
        e, c, v = h-z+R.uniform(-.006, .014), R.uniform(.66, .98), R.uniform(.04, .3)
        row = f"board{R.randrange(4)}"
        T_ = ((0, r), (.32, r*.985), (.64, r*.965), (e, r*.945))
        G = np.array([[(q*math.cos(t), q*math.sin(t), z+t_) for t in (a, b)] for t_, q in T_])
        uv = np.array([[(t_/2.+k*.37, float(T.v(row, s))) for s in (v, v+.6)] for t_, _ in T_])
        M.grid(T.mat, G, uv, np.array([.55, .85, .95, 1.05])[:, None]*np.ones(2)*c, True)
        o, i = r*.945, r*.945-.042
        q = [(u*math.cos(t), u*math.sin(t), z+w) for u, w, t in ((o, e, a), (o, e, b), (i, e, b), (i, e, a))]
        s = [float(O.v("end", w)) for w in (.3, .42)]
        M.quad(O.mat, *q, [(k*.1, s[0]), (k*.1+.08, s[0]), (k*.1+.08, s[1]), (k*.1, s[1])], .95*c)
        q = [(u*math.cos(t), u*math.sin(t), z+w) for u, w, t in ((i, e, a), (i, e, b), (i+.004, e-.22, b), (i+.004, e-.22, a))]
        M.quad(T.mat, *q, [(k*.37, uv[0, 0, 1]), (k*.37, uv[0, 1, 1]), (k*.37+.1, uv[0, 1, 1]), (k*.37+.1, uv[0, 0, 1])], [.8*c, .8*c, .4, .4])
    for t_ in (.10, .42, .74):
        q = float(np.interp(t_, [0, .32, .64, .88], [r, r*.985, r*.965, r*.945]))
        craft.turned(M, (0, 0, z+t_), (0, 0, 1), [(-.024, q-.004), (-.020, q+.007), (.020, q+.006), (.024, q-.005)], FE, "strap", sides=n, col=.9, cap=False)
    A = np.linspace(0, math.tau, n+1)
    i = r*.945-.040
    M.poly(FLOOR, [(i*math.cos(a), i*math.sin(a), h-.12) for a in A[:-1]], None, (.30, .42, .39))
    g = np.random.default_rng(3)
    for k in range(9):                                       # a white rim where it stood higher yesterday
        a = k*math.tau/9+g.uniform(-.1, .1)
        salt.crust(M, [((i-.004)*math.cos(a+d), (i-.004)*math.sin(a+d), h-.112+q) for d, q in ((-.3, 0), (-.1, .012), (.1, .006), (.32, 0))], (0, 0, 1), np.array([.016, .036, .040, .016])*g.uniform(.7, 1.2), .016, sink=.006, seed=k)
    for k in range(5):                                       # and where it ran over
        a = g.uniform(math.pi*1.05, math.pi*1.95)
        o = np.array([math.cos(a), math.sin(a), 0])
        L = g.uniform(.15, .42)
        q = lambda d: float(np.interp(h-z-d, [0, .32, .64, .88], [r, r*.985, r*.965, r*.945]))
        salt.crust(M, [o*(q(d)+.002)+(0, 0, h-d) for d in (.01, L*.35, L*.7, L)], o, np.array([.055, .045, .035, .010])*g.uniform(.8, 1.2), .020, sink=.012, seed=k+20)
    y = -r*.99
    craft.member(M, (0, y+.03, .24), (0, y-.13, .215), .09, .085, O, "beam1", col=.9, arris=.012)          # the spout and its peg
    craft.turned(M, (0, y-.03, .27), (0, -.12, 1), [(0, .022), (.09, .026), (.10, .034), (.135, .034), (.14, .028)], O, "end", sides=7, col=1.05)
    M.solid((0, 0, h/2), (r*1.74, r*1.74, h))
    return M


MADE = {
    "coldbrine salt bin": (bin_, "SaltBin", "store", "wide barrel stand", "nothing held keeps salt loose: the stands hold casks and the chests have lids"),
    "coldbrine draining rack": (rack, "DrainRack", "store", "narrow herb drying frame", "the held frames dry herbs and cloth; wet salt hangs in cones over a gutter"),
    "coldbrine packing bench": (bench, "PackBench", "table", "narrow table", "the narrow table is a dining board; this has a lip so that salt is not lost, and moulds under it"),
    "coldbrine tub row": (tubs, "TubRow", "store", "stack of small casks", "held casks are shut; these stand open under the drying shelf"),
    "coldbrine fuel crib": (crib, "FuelCrib", "store", "firewood", "the held stack is a hearth's armful; six fires burn a crib in a night"),
    "coldbrine settling vat": (vat, "SettleVat", "store", "store barrel", "no open vat is held"),
    "coldbrine prop stack": (props, "PropStack", "store", "firewood", "no squared timber is held"),
}
TOP = {"coldbrine packing bench": dict(z=.88, outline=[[-.90, -.33], [.87, -.33], [.87, .27], [-.90, .27]], room=1.0)}
_made = {}


def model(word):
    if word not in _made:
        _made[word] = MADE[word][0]()
    return _made[word]


def pieces():
    return {k: model(w) for w, (_, k, *_) in MADE.items()}


def table():
    """Every piece as a row of the furnishing table, measured off its model."""
    from furnish import own
    P = {w: own.row(model(w), form="coldbrine:"+k, kind=kind, suits="Dunmer", like=like, made=why, tops=[TOP[w]] if w in TOP else ()) for w, (_, k, kind, like, why) in MADE.items()}
    own.write("coldbrine", P, "Coldbrine's own working furniture, measured off its models by cities/coldbrine/joinery.py. `like`: the held piece nearest to it; `made`: what that lacks.")
    return P


# out of doors these stand among the place's own pieces: (piece, the building whose metres these are or None for the plan's, x, y, turn, how far let in)
OUT = dict(PanYard=("FuelCrib", "PanHouse", 7.75, -4.10, 0., .01), ShaftHead=("PropStack", "Headframe", -4.3, 8.65, 0., .02), WhitePan=("TubRow", None, -20.2, 10.75, .12, .01))


def site():
    import land
    import pans
    import yard
    out = []
    for k, n, x, y, a, deep in OUT.values():
        if n:
            x, y, a = *yard.on(n, x, y)[:2], a+land.YARD[n][2]
        lo, hi = model(next(w for w, r in MADE.items() if r[1] == k)).bounds()
        c, s = math.cos(a), math.sin(a)
        z = pans.LEVEL[6]+.05 if n is None else min(float(land.ground(x+u*c-v*s, y+u*s+v*c)) for u in (lo[0], 0, hi[0]) for v in (lo[1], hi[1]))
        out.append((k, x, y, a, z-deep, 1.))
    return out


if __name__ == "__main__":
    P = table()
    for w, (_, k, *_) in MADE.items():
        print(f"{w:26}{model(w).count:6} triangles, {len(model(w).merged())} draws, {len(model(w).boxes)+len(model(w).hulls)} solids, {P[w]['size']}")
