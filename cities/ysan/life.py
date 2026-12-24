"""The marks of the people who live in the stone: the stone-seller's awning, floor and wares in the giant's open hand, and the divers' mat, cords and floats at the head's lip.

HandShop is in the giant's own metres, HeadLife in the head's. Everything is tied to something: a finger, the thumb, a tooth or a pole."""
import math

import numpy as np

import form
import giant
import head
from stock import CLOTH, FIBRE, ROPE, STONE, WOOD, beam, block, craft, mesh, rand, spin, tone

MAT = (ROPE.v("mat", .02), ROPE.v("mat", .98))


BAR = .70+2.45       # its underside


def on(f, o, d, far=3.):
    """Where a line from o towards d meets the form f, from outside."""
    d = form.unit(np.asarray(d, float))
    T = np.arange(0, far, .02)
    In = f(np.asarray(o, float)+T[:, None]*d) < 0
    if not In.any():
        raise ValueError(f"nothing to tie to at {o}")
    return np.asarray(o, float)+d*T[In.argmax()]


def cloth(M, R, A, B, C, D, drop, rows, nu=9, nv=7, torn=.10):
    """A cloth between four ties (A-B one edge, D-C the other), slack in the middle, sewn of strips that run from A to B, each out of another old cloth (rows of the sheet, 0 to 3).
    The last strip keeps its cut edge. One sheet of triangles, seen and lit from both sides."""
    A, B, C, D = (np.asarray(p, float) for p in (A, B, C, D))
    U, V = np.linspace(0, 1, nu), np.linspace(0, 1, nv)
    u, v = np.meshgrid(U, V)
    P = ((1-u)*(1-v))[..., None]*A+(u*(1-v))[..., None]*B+(u*v)[..., None]*C+((1-u)*v)[..., None]*D
    P[..., 2] -= drop*(4*u*(1-u)*.55+4*v*(1-v)*.45)+.05*np.sin(u*17+v*5)*np.sin(v*math.pi)
    mid = P.mean((0, 1))
    pull = (4*u*(1-u))**.8*((v == 0) | (v == 1))+(4*v*(1-v))**.8*((u == 0) | (u == 1))       # each edge is drawn in between its ties
    P += (mid-P)*(1, 1, 0)*(.10*pull)[..., None]
    for i in range(1, nu-1):
        P[-1, i, 2] -= R.uniform(0, torn)
    N = np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0))
    N *= np.sign(N[..., 2:].sum())/np.linalg.norm(N, axis=2, keepdims=True)
    W, n = np.linalg.norm(B-A), (nv-1)//len(rows)
    for k, c in enumerate(rows):       # each strip laps the next by a seam
        j = np.arange(k*n, k*n+n+1)
        last = k == len(rows)-1
        t = np.linspace(.03, .995 if last else .80, n+1)
        uv = np.stack(np.broadcast_arrays(U[None]*W/4+R.random(), 1-(c+t[:, None])/4), -1)
        shade_ = np.interp(np.arange(n+1), [0, .5, n], [.72, 1., 1. if last else .80])[:, None, None]*R.uniform(.88, 1.)*np.ones((n+1, nu, 3))
        flip = np.cross(P[j[0], 1]-P[j[0], 0], P[j[1], 0]-P[j[0], 0]) @ N[j[0], 0] < 0
        M.grid(CLOTH, P[j], uv, shade_, flip=bool(flip))
    return P


def tie(M, a, b, r=.022, slack=.06):
    craft.rope(M, craft.sag(np.asarray(a, float), np.asarray(b, float), slack, 3), r, ROPE, sides=4)


def boxed(T, metres, off=0.):
    """Each triangle papered from the side it faces."""
    n = np.abs(np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0])).argmax(1)[:, None, None]
    return np.where(n == 0, T[..., [1, 2]], np.where(n == 1, T[..., [0, 2]], T[..., [0, 1]]))/metres+off


def idol(M, at, A, s, T, N, mat, hue):
    """A small copy of the giant with its head on, cut out of one stone. A: its turn; s: its size against 1.6 m."""
    P = T.reshape(-1, 3)
    k = np.interp(P[:, 2:], [0, .5, 1.2], [.62, .85, 1.05])*np.interp((N[:, 2:]+N[:, 1:2]*.4), [-1, 0, .8], [.45, .85, 1.1])
    M.tris(mat, (P*s @ A.T+at).reshape(-1, 3, 3), boxed(T*s, 1.3, float(np.sum(at))), np.clip(hue*k, 0, 1), N @ A.T)


def small(faces=360):
    """The idols' form: a seated lizard, its hands on its knees, its jaws shut, cut plain and thick so that nothing breaks off."""
    from form import ball, box, less, limb, soft

    def f(P):
        Q = np.abs(P*(1, 0, 0))+P*(0, 1, 1)
        d = limb(P, (0, -.10, .0), (0, -.10, .98), (.66, .52), (.74, .40), .13, up=(0, 1, 0))
        d = soft(.04, d, limb(Q, (.20, -.05, .34), (.21, .42, .36), (.30, .34), (.28, .32), .08), limb(Q, (.21, .42, .40), (.21, .44, .0), (.26, .24), (.28, .34), .06, up=(0, 1, 0)))
        d = soft(.02, d, limb(Q, (.38, -.06, .92), (.27, .40, .58), (.20, .24), (.18, .15), .06))
        h = soft(.05, limb(P, (0, -.30, 1.30), (0, .12, 1.32), (.44, .44), (.44, .40), .12), limb(P, (0, .05, 1.28), (0, .56, 1.20), (.40, .32), (.28, .22), .07))
        h = less(h, limb(Q, (0, .30, 1.185), (.5, .30, 1.20), (.60, .035), (.60, .035), .01), .01)       # the mouth, one cut
        h = soft(.02, h, ball(Q, (.185, .06, 1.43), (.16, .20, .17)))
        h = soft(.02, h, *[limb(P, (0, y, z), (0, y-.17, z+.13), (.13, .16), (.08, .07), .02) for y, z in ((-.12, 1.50), (-.30, 1.40), (-.30, 1.12), (-.32, .80))])
        d = soft(.04, d, h, limb(P, (0, -.12, .85), (0, -.12, 1.25), (.38, .36), (.36, .36), .1, up=(0, 1, 0)))
        return np.minimum(d, box(P, (0, .06, .05), (.80, 1.0, .16), .02))
    T = form.skin(f, (-.6, -.75, -.05), (.6, .85, 1.85), .028, faces, agg=4)
    return T, form.grad(f, T.reshape(-1, 3), .015)


def beads(M, R, a, b, n, slack=.25):
    """Bored stones strung on a cord."""
    P = craft.sag(np.asarray(a, float), np.asarray(b, float), slack, 7)
    craft.rope(M, P, .008, ROPE, sides=3, tail=False)
    P = np.array(P)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    for t in np.linspace(.08, .92, n):
        p = np.array([np.interp(t*L[-1], L, P[:, k]) for k in range(3)])
        q = np.array([np.interp(t*L[-1]+.02, L, P[:, k]) for k in range(3)])-p
        r = R.uniform(.026, .046)
        craft.turned(M, p-form.unit(q)*r, q, [(0, r*.45), (r, r), (r*2, r*.45)], WOOD, "b5", sides=4, cap=False, col=np.array([(1.3, 1.25, 1.1), (.55, .85, .72), (1.1, .62, .4)][R.randrange(3)]))


def handshop():
    M, R = mesh.Mesh(), rand("ysan hand shop")
    x, y, _ = giant.PALM
    f, F = giant.fist, .70
    poles = [np.array([x+3.25, y+2.55, 0]), np.array([x+2.85, y-2.75, 0])]
    heads = (3.30, 2.85)
    for p, h, l in zip(poles, heads, ((-.10, .06), (.05, -.08))):
        craft.turned(M, p+(0, 0, F-.05), np.array([*l, h]), [(0, .065), (h+.25, .048)], WOOD, "b2", sides=6, col=.9)
        for i in range(3):       # wedged upright with broken stone
            a = R.uniform(0, 2)+i*2.1
            c = p+(.16*math.cos(a), .16*math.sin(a), F)
            block(M, c-(.10, .09, .05), c+(.10, .09, .15), R, tone(R, .7), wear=.03)
        M.solid((*p[:2], F+h/2), (.13, .13, h))
    tops = [p+(*np.array(l), F+h) for p, h, l in zip(poles, heads, ((-.10, .06), (.05, -.08)))]
    bar = [(1-t)*tops[0]+t*tops[1] for t in (-.05, 1.05)]       # a bar from pole to pole: her lantern and her herbs hang from it (held.py)
    bar = [p*(1, 1, 0)+(0, 0, BAR+.045) for p in bar]
    craft.turned(M, bar[0], bar[1]-bar[0], [(0, .045), (float(np.linalg.norm(bar[1]-bar[0])), .04)], WOOD, "b1", sides=6, col=.85)
    for p in tops:
        craft.turns(M, (*p[:2], BAR+.045), (0, 0, 1), .16, .16, 3, .015, ROPE)
    mid = lambda i, z: np.array([x-3.0, y-3.45+i*2.3, z])
    fing = [on(f, mid(i, z), (-1, 0, 0), 4.5) for i, z in ((0, 3.75), (2, 3.95), (3, 4.10))]
    thumb = on(f, (x-.9, y+3.2, 3.55), (0, 1, 0), 4.5)
    # over the bed and the wares; and a second one, of other cloth, over whoever stands at the counter
    big = [fing[0]+(.55, .1, -.10), fing[1]+(.60, .15, -.08), tops[0]+(-.18, .0, -.10), tops[1]+(-.18, .0, -.10)]
    cloth(M, R, *big, .42, (0, 1, 3))
    two = [fing[2]+(.60, -.15, -.05), thumb+(-.05, -.55, -.05), tops[0]+(-.1, .12, .0), fing[1]+(.9, .3, -.02)]
    cloth(M, R, *two, .30, (2, 0), nu=7, nv=5)
    for a, b in ((fing[0], big[0]), (fing[1], big[1]), (tops[0], big[2]), (tops[1], big[3]), (fing[2], two[0]), (thumb, two[1]), (tops[0], two[2]), (fing[1], two[3])):
        tie(M, a, b)
    for i, z in ((0, 3.75), (2, 3.95), (3, 4.10)):       # the ropes go right round each finger
        o = on(f, mid(i, z), (-1, 0, 0), 4.5)-(.85, 0, 0)
        for t in (0, .07):
            ring = []
            for a in np.linspace(0, math.tau, 11):
                d = np.array([math.cos(a), math.sin(a), 0])
                X = np.arange(0, 2.2, .02)
                In = f(o+X[:, None]*d+(0, 0, t)) < 0
                ring.append(o+d*(X[len(X)-1-In[::-1].argmax()] if In.any() else .5)+d*.02+(0, 0, t+.03*math.sin(3*a)))
            craft.rope(M, ring, .024, ROPE, sides=4, tail=False)
    for p, d, a in ((tops[0], (1.35, 1.0, 0), .0), (tops[1], (1.25, -.8, 0), .0)):       # and each pole is stayed to the rim of the palm
        q = p*(1, 1, 0)+np.array(d)
        q = on(f, q+(0, 0, 4.), (0, 0, -1), 5.)
        tie(M, p, q+(0, 0, .02), .018, .04)
        craft.turned(M, q+(0, 0, -.10), (.2, 0, 1.), [(0, .035), (.28, .028)], WOOD, "b6", sides=5)
    # her floor: reed mats, one lapped on the next, their edges bound
    for i, (cx, cy, w, l, a) in enumerate(((-1.7, .5, 1.7, 3.2, .03), (.05, .2, 1.8, 3.4, -.02), (1.75, .1, 1.6, 3.1, .02), (-.2, 2.45, 3.3, 1.25, -.03))):
        c, s = math.cos(a), math.sin(a)
        z = F+.050+.007*i
        put = lambda u, v, h=0.: np.array([x+cx+c*u-s*v, y+cy+s*u+c*v, z+h])
        hue = np.array([(1.15, 1.02, .72), (.95, .86, .62), (1.05, .90, .60), (1.2, 1.1, .85)][i])
        n = math.ceil(w/.43)
        for k in range(n):
            u0, u1 = -w/2+k*w/n, -w/2+(k+1)*w/n
            M.quad(FIBRE, put(u0, -l/2), put(u1, -l/2), put(u1, l/2), put(u0, l/2), [(0, MAT[0]), (0, MAT[1]), (l/2, MAT[1]), (l/2, MAT[0])], np.clip(hue*R.uniform(.85, 1.), 0, 1), np.repeat([[0, 0, 1.]], 4, 0))
        P = [put(-w/2, -l/2), put(w/2, -l/2), put(w/2, l/2), put(-w/2, l/2), put(-w/2, -l/2)]
        craft.rope(M, P, .016, ROPE, "braid", sides=4, tail=False, col=.8)
    # her wares: idols in a row on two planks along the fingers, the great one last, and strings of beads above them
    X = x-3.10
    for s in (-1, 1):
        block(M, (X-.20, y+.95+s*1.35-.16, F-.02), (X+.22, y+.95+s*1.35+.16, F+.26), R, tone(R, .72))
    for k in (-1, 1):
        beam(M, (X+k*.12, y-.75, F+.29), (X+k*.12+.02, y+2.62, F+.29), .22, .06, R, col=.95)
    M.solid((X, y+.95, F+.15), (.5, 3.3, .34))
    T, N = small(200)
    for i, (v, s) in enumerate(((-.55, .20), (-.22, .17), (.12, .24), (.52, .18), (.86, .20), (1.22, .27), (1.62, .18), (1.98, .23), (2.38, .30))):
        idol(M, np.array([X+R.uniform(-.06, .05), y+v, F+.32]), spin(-math.pi/2+R.uniform(-.25, .25)), s, T, N, STONE, tone(R, .8, 1.))
    for a, b, n in ((big[1]+(.05, 0, -.05), big[0]+(.05, 0, -.05), 20), (two[0], two[3], 12)):
        beads(M, R, a+(0, 0, -.05), b+(0, 0, -.05), n, .35)
    for i, t in enumerate(np.linspace(.14, .88, 7)):       # and single strings hung to be handled
        p = big[1]*(1-t)+big[0]*t-(0, 0, .30*4*t*(1-t)+.12)
        beads(M, R, p, p-(R.uniform(-.03, .03), .02, R.uniform(.35, .75)), 4+i % 2, .0)
    return M


def headlife():
    """At the head's lip and throat. The mat is drawn aside as they leave it by day."""
    M, R = mesh.Mesh(), rand("ysan head life")
    F = head.FLOOR
    y0, z0 = 1.25, F+2.42
    # a pole across the throat, wedged from wall to wall, and the mat on its rings
    ends = [on(lambda P: -head.room(P), (0, y0, z0), (s, 0, 0), 4.) for s in (-1, 1)]
    a, b = (e+(s*.12, 0, 0) for e, s in zip(ends, (-1, 1)))
    craft.turned(M, a, b-a, [(0, .045), (float(np.linalg.norm(b-a)), .040)], WOOD, "b3", sides=6, col=.8)
    n, x0 = 11, ends[0][0]+.06
    U = np.linspace(0, 1, n)
    X = x0+1.15*U
    Y = y0+.10*np.sin(U*n*1.9)
    for lo, hi, j in ((0., 1., 0),):
        H = np.linspace(z0-.06, F+.34, 6)
        G = np.array([[np.array([x*(1-.0)+(.10*(1-(h-F)/2.4))*math.sin(i*1.3), y+.04*math.sin(h*3+i), h+.05*math.sin(i*2.1)*(k == 5)]) for i, (x, y) in enumerate(zip(X, Y))] for k, h in enumerate(H)])
        uv = np.stack(np.broadcast_arrays(np.linspace(0, 1.05, 6)[:, None], (MAT[0]+(MAT[1]-MAT[0])*(np.arange(n) % 3/2.))[None]), -1)
        off = np.cross(np.gradient(G, axis=1), np.gradient(G, axis=0))
        off *= .022/np.linalg.norm(off, axis=2, keepdims=True)       # the back lies behind the face along the cloth's own slope, or the two would cross at the folds
        for i in range(n-1):       # the weave starts again at every fold
            v0, v1 = MAT[0]+(MAT[1]-MAT[0])*(i % 2)*.5, MAT[0]+(MAT[1]-MAT[0])*((i % 2)*.5+.5)
            t = np.stack([np.repeat(uv[:, :1, 0], 2, 1), np.broadcast_to([v0, v1], (6, 2))], -1)
            c = np.array([1.2, 1.02, .70])*(.80+.25*(i % 2))*np.linspace(1., .72, 6)[:, None, None]*np.ones((6, 2, 3))
            g = G[:, i:i+2]
            q = off[:, i:i+2]
            q = q*np.sign((np.cross(g[0, 1]-g[0, 0], g[1, 0]-g[0, 0])*q[0, 0]).sum())
            M.grid(FIBRE, g+q, t, np.minimum(c, 1))
            M.grid(FIBRE, g-q, t, np.minimum(c*.75, 1), flip=True)
    for x in X[::2]:
        craft.turns(M, (x, y0, z0), (1, 0, 0), .10, .12, 1, .012, ROPE)
    q = G[3].mean(0)
    craft.turns(M, q, (0, 0, 1), 1.0, .30, 2, .014, ROPE)       # tied back with a cord
    # diving cords and floats, hung to dry on the teeth
    up = sorted([(r, t, w) for r, t, w in head.fangs() if r[0] > 0 and r[2] > 2. and r[1] < 7.6], key=lambda q: q[0][1])
    A = [np.array(r)*.62+np.array(t)*.38 for r, t, _ in up]
    for i in range(1, len(A)-1):
        s = R.uniform(.25, .5)
        p, q = A[i]+(.0, 0, 0), A[i+1]+(.0, 0, 0)
        w = up[i][2]*1.95
        craft.turns(M, A[i], np.array(up[i][1])-np.array(up[i][0]), w, w, 3, .016, ROPE)
        L = craft.sag(p+(.24, 0, 0), q+(.24, 0, 0), s, 8)
        craft.rope(M, L, .015, ROPE, sides=4, tail=False)
        for k in (3, 5) if i % 2 else (4,):       # floats: gourds, tarred at the neck
            c = np.array(L[k])
            craft.turned(M, c+(0, 0, .02), (R.uniform(-.2, .2), .1, -1.), [(0, .02), (.05, .035), (.10, .09), (.20, .115), (.29, .08), (.32, .02)], WOOD, "b5", sides=7, col=np.array([1.25, .85, .5])*R.uniform(.8, 1.1))
    c = A[2]+(.26, .02, 0)
    for k in range(3):       # a coil of the long line
        w, l = .10+.03*k, .75+.12*k
        craft.rope(M, [c+(.02*math.sin(5*a+k), w*math.sin(a)*(.35+.65*math.sin(a/2)), -l*(1-math.cos(a))/2) for a in np.linspace(.0, math.tau, 13)], .014, ROPE, sides=4, tail=False)
    return M


def pieces():
    return dict(HandShop=handshop(), HeadLife=headlife())


if __name__ == "__main__":
    print({k: m.count for k, m in pieces().items()})
