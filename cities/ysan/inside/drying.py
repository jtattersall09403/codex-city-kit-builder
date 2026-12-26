"""What the two divers have hung up in the giant's head: cloths against the cold stone by the beds, and what they dry in the draught of the mouth.

All of it is out of the way: against a wall, or along the jaws inside the teeth, clear of the way in. Written in the head's own frame, +y out of the mouth."""
import numpy as np

from stock import CLOTH, FIBRE, ROPE, WOOD, craft

UP = np.array([0, 0, 1.])


def line(M, a, b, r=.012, slack=.05, n=5):
    """A cord from a to b, a little slack; gives the points along it."""
    P = [np.asarray(q, float) for q in craft.sag(np.asarray(a, float), np.asarray(b, float), slack, n)]
    craft.rope(M, P, r, ROPE, sides=4, tail=False, col=.85)
    P = np.array(P)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]/np.linalg.norm(np.diff(P, axis=0), axis=1).sum()
    return lambda t: np.stack([np.interp(t, L, P[:, i]) for i in range(3)], -1)


def peg(M, at, out):
    """Driven into a joint, its head standing out of the wall."""
    at, out = np.asarray(at, float), np.asarray(out, float)
    craft.turned(M, at-out*.10, out, [(0, .017), (.20, .020), (.22, .026), (.245, .022)], WOOD, "b3", sides=6, col=.8)


def cloth(M, R, a, b, drop, out, rows, held=.0, deep=.05, span=(.02, .98), pegs=True):
    """A cloth hung from a cord between two pegs, gathered where it is tied, its foot loose and uneven. rows: the cloths it is sewn of, from the top; span: how much of the cord it takes."""
    a, b, out = (np.asarray(q, float) for q in (a, b, out))
    for p in (a, b) if pegs else ():
        peg(M, p-out*.02, out)
    at = line(M, a, b, slack=.05)
    W, nu, nv = np.linalg.norm(b-a)*(span[1]-span[0]), 25, 3
    T, U = np.linspace(*span, nu), np.linspace(0, 1, nu)
    ties = 6
    top = at(T)-UP*(.015+.05*np.abs(np.sin(U*np.pi*ties)))[:, None]
    for t in np.linspace(*span, ties+1):
        craft.turns(M, at(t), b-a, .035, .05, 2, .008, ROPE)
    phase, foot = R.random()*6, drop*(1-.05*np.sin(U*5+R.random()*6))-R.uniform(0, .06, nu)
    V = np.linspace(0, 1, nv*len(rows)+1)
    wave = np.sin(U*W*9+phase+.6*np.sin(U*7))*.7+.3*np.sin(U*W*17+phase)
    P = np.array([top-UP*(foot*v)[:, None]+out*(deep*(1.05+wave*(.35+.65*v))+held*v*v)[:, None] for v in V])
    P[..., :2] += ((b-a)/np.linalg.norm(b-a))[:2]*(.03*np.sin(V*4+phase)[:, None, None])
    for k, c in enumerate(rows):
        j = np.arange(k*nv, k*nv+nv+1)
        last = k == len(rows)-1
        t = np.linspace(.03, .995 if last else .80, nv+1)
        uv = np.stack(np.broadcast_arrays(U[None]*W/4+R.random(), 1-(c+t[:, None])/4), -1)
        col = np.interp(np.arange(nv+1), [0, .5, nv], [.70, 1., .9])[:, None, None]*(.80+.20*wave)[None, :, None]*np.array([.80, .79, .76])
        flip = np.cross(P[j[0], 1]-P[j[0], 0], P[j[1], 0]-P[j[0], 0]) @ out < 0
        M.grid(CLOTH, P[j], uv, np.clip(col, 0, 1), flip=bool(flip))
    return P


def kelp(M, R, a, b, out, long=(.5, .95), step=.085, pegs=True):
    """Kelp split and hung over a cord to dry: long limp blades, each one strip of the bast picture (nothing in the library is a leaf that hangs), brown where they are dry and green where they are not."""
    a, b, out = (np.asarray(q, float) for q in (a, b, out))
    if pegs:
        for p in (a, b):
            peg(M, p-out*.02, out)
    at, W = line(M, a, b, slack=.06), np.linalg.norm(b-a)
    way = (b-a)*(1, 1, 0)
    way /= np.linalg.norm(way)
    va, vb = ROPE.v("bark", 0), ROPE.v("bark", 1.)
    s = .06
    craft.rope(M, [at(t)-UP*.075+out*.048 for t in np.linspace(.01, .99, 8)], .011, ROPE, sides=4, tail=False, col=.95)       # and a second cord drawn over them, so that the draught takes none
    while s < W-.05:
        p, L, w = at(s/W), R.uniform(*long), R.uniform(.042, .066)
        hue = np.minimum(np.array([(.80, .90, .42), (.86, .70, .36), (.66, .80, .36), (1., .80, .44)][R.integers(4)])*R.uniform(.95, 1.25), 1.)
        lean, curl, turn = R.uniform(-.05, .05), R.uniform(.0, .05), R.uniform(-.4, .4)
        q = way*np.cos(turn)+out*np.sin(turn)
        S = [p+UP*.012+out*.012]
        for t, wide in ((.33, 1.), (.70, .9), (1., .25)):
            S.append(p-UP*L*t+way*lean*t+out*(.02+curl*np.sin(t*3)))
        for i, (u, v) in enumerate(zip((.75, 1., .9), (1., .9, .25))):
            Q = [S[i]-q*w*u, S[i]+q*w*u, S[i+1]+q*w*v, S[i+1]-q*w*v]
            g, k = [(L*i/6, va), (L*i/6, vb), (L*(i+1)/6, vb), (L*(i+1)/6, va)], hue*(1-.12*i)
            M.quad(FIBRE, *Q, g, k)
            M.quad(FIBRE, *Q[::-1], g[::-1], k*.8)
        s += R.uniform(.7, 1.3)*step


def floats(M, R, a, b, n=9):
    """A net's float line, coiled out to dry: turned corks on a cord."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    at = line(M, a, b, slack=.16, n=7)
    for t in np.linspace(.08, .92, n):
        d = at(min(t+.02, 1))-at(t-.02)
        craft.turned(M, at(t)-d/np.linalg.norm(d)*.05, d, [(0, .018), (.02, .048), (.08, .050), (.10, .018)], WOOD, f"b{R.integers(7)}", sides=7, col=np.array([(1.1, .82, .5), (.9, .4, .28), (1., .95, .8)][R.integers(3)]))


# The four teeth the cords are tied to, as they are cut at 2.95 m: the middle, and how far the stone reaches from it every 24 degrees.
TEETH = [((-1.864, 1.607), (.23, .25, .26, .26, .30, .25, .26, .24, .23, .27, .28, .30, .29, .27, .26)), ((1.908, 1.653), (.27, .25, .28, .31, .30, .31, .27, .28, .27, .27, .33, .30, .32, .27, .25)),
         ((-1.944, 5.072), (.24, .27, .28, .30, .32, .29, .29, .25, .26, .27, .27, .32, .27, .28, .26)), ((1.865, 5.097), (.25, .26, .26, .31, .27, .28, .24, .22, .25, .24, .26, .29, .28, .29, .25))]


def ring(M, at, reach, z=2.93, n=3):
    """Turns of cord drawn tight round a tooth."""
    q = np.array(reach)
    q = np.max([np.roll(q, 1), q, np.roll(q, -1)], 0)+.008              # taut from corner to corner
    A, r = np.radians(np.arange(16)*24), np.array([*q, q[0]])
    for k in range(n):
        craft.rope(M, np.stack([at[0]+r*np.cos(A), at[1]+r*np.sin(A), z+.028*k+.01*np.sin(A+k)], 1), .016, ROPE, sides=4, tail=False, col=.95)


def hang(M, R):
    cloth(M, R, (2.50, -4.45, 3.32), (2.50, -2.22, 3.34), 1.50, (-1, 0, 0), (0, 2, 0))             # behind the diver's bed
    cloth(M, R, (-2.42, -5.07, 3.30), (.02, -5.07, 3.34), 1.42, (0, 1, 0), (1, 3), deep=.04)       # behind the boatman's
    kelp(M, R, (.38, -5.08, 3.34), (2.36, -5.08, 3.30), (0, 1, 0), (.55, 1.0))
    kelp(M, R, (-2.52, -4.55, 3.34), (-2.52, -3.45, 3.38), (1, 0, 0), (.7, 1.15))
    kelp(M, R, (-2.50, -2.95, 3.95), (-2.50, -1.25, 5.05), (1, 0, 0), (.6, .95))                  # up the wall beside the steps
    for at, reach in TEETH:                                                                       # along the jaws, tooth to tooth, each cord made fast to both
        ring(M, at, reach)
    kelp(M, R, (-1.64, 1.74, 2.95), (-1.64, 5.06, 2.95), (1, 0, 0), (.55, 1.05), pegs=False)
    cloth(M, R, (1.64, 1.74, 2.93), (1.64, 5.06, 2.93), 1.15, (-1, 0, 0), (3, 0), deep=.03, span=(.12, .86), pegs=False)
    floats(M, R, (1.64, 1.74, 2.98), (1.64, 5.06, 2.98), 12)
