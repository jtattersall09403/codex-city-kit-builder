"""The head, 9 m high, lying on its chin with its mouth open and a home inside. +y is the way it looks, z = 0 the ground."""
import numpy as np

from form import ball, both, box, less, limb, soft

FLOOR = 1.0
SPINES = ((0, -5.1, 8.2, 2.3), (1.7, -5.9, 7.7, 2.5), (3.0, -6.1, 6.2, 2.7), (3.4, -6.1, 4.3, 2.1))
EYE = np.array([3.05, .9, 5.9])


def solid(P):
    Q = np.abs(P*[1, 0, 0])+P*[0, 1, 1]       # both sides alike
    skull = limb(P, (0, -6.4, 4.4), (0, .8, 4.9), (7.3, 7.0), (7.0, 5.6), 1.5)
    snout = limb(P, (0, .2, 5.0), (0, 8.2, 4.55), (6.0, 3.6), (3.7, 2.0), .75)
    nose = limb(P, (0, 6.9, 5.35), (0, 8.4, 5.1), (3.7, 1.5), (3.2, 1.2), .45)
    jaw = limb(P, (0, -6.0, .75), (0, 7.7, .55), (6.6, 2.4), (3.5, 1.5), .5)
    cheek = limb(Q, (2.9, -4.6, 2.6), (3.0, -.6, 2.9), (2.6, 4.6), (1.6, 3.4), .7)       # the jaw's hinge
    hinge = box(Q, (2.35, .1, 1.9), (1.15, 1.75, 2.9), .2)       # the corner of the mouth is solid stone, or day shows behind the home's table
    d = soft(.5, soft(.8, skull, snout, cheek), nose, jaw, hinge)
    brow = limb(Q, (2.3, -2.6, 7.6), (2.7, 2.7, 6.75), (1.9, 1.35), (1.5, .95), .35)
    ridge = limb(P, (0, 1.6, 6.8), (0, 7.4, 5.7), (1.1, 1.2), (.8, .8), .25)
    d = soft(.25, d, brow, ridge)
    d = soft(.45, d, limb(P, (0, -5.6, 3.95), (0, -8.7, 3.35), (5.9, 6.3), (4.7, 4.9), 1.9))       # what is left of the neck, broken through
    d = less(d, ball(Q, EYE+(.75, .1, 0), (2.7, 2.9, 2.7)), .15)                          # the eye's bed
    d = less(d, ball(Q, (1.35, 8.3, 5.5), (.95, 1.3, .8)), .1)                           # nostrils
    for i, (x, y, z, h) in enumerate(SPINES):       # spines broken short
        d = np.minimum(d, limb(Q, (x, y+.9, z-.5), (x*1.12, y-h, z+.5), (1.35, 1.6), (.34, .42), .13))
    return d


def hall(P):
    return np.minimum(box(P, (0, -2.7, FLOOR+1.75), (5.2, 5.0, 3.5), .10), limb(P, (0, -.8, FLOOR+1.35), (0, .6, FLOOR+1.3), (3.4, 2.7), (3.5, 2.6), .3))


def room(P):
    """What is hollow: the mouth from the lips, then the hall behind it."""
    a = box(P, (0, -2.7, FLOOR+1.75), (5.2, 5.0, 3.5), .10)
    way = limb(P, (0, -.8, FLOOR+1.35), (0, 2.2, FLOOR+1.3), (3.4, 2.7), (3.6, 2.6), .3)
    # the open jaws: a wedge right through from side to side, wider to the front
    z = P[:, 2]
    y = P[:, 1]
    low = FLOOR+.12
    top = 2.3+np.clip((y-.2)/8., 0, 1)*1.35
    wedge = both(low-z, z-top, .9-y)
    return np.min([a, way, wedge, climb(P)], 0)


def climb(P):
    """Headroom over the steps that go up beside the left wall to the empty eye."""
    return limb(P, (-2.06, -2.9, 3.9), (-2.06, -.35, 5.15), (.92, 2.5), (1.05, 2.5), .2)


def bony(P):
    """How near the broken spines are."""
    Q = np.abs(P*[1, 0, 0])+P*[0, 1, 1]
    return np.min([limb(Q, (x, y+.9, z-.5), (x*1.12, y-h, z+.5), (1.35, 1.6), (.34, .42), .13) for x, y, z, h in SPINES], 0)


def fangs():
    """Every tooth: (root's middle, tip, breadth). Each is a five-sided peg of its own, set into the gum."""
    out = []

    def gum(y, z, x0):
        """How far out the jaw reaches at y, z."""
        X = np.arange(.6, 4.5, .02)
        In = solid(np.stack([X, X*0+y, X*0+z], -1)) < 0
        return min(x0+.12, X[In].max()-.32) if In.any() else x0-.5
    for i in range(6):
        y, k = 1.7+i*1.12, (1.5+i*1.12)/8.
        x, h, t = 2.72-1.22*k, (.75, 1.0, .7, 1.15, .8, .95)[i], 2.3+k*1.35
        u, v = gum(y, t+.75, x), gum(min(y+.55, 7.35), .80, x)
        Z = np.arange(t, t+2, .02)
        for q in np.arange(6)*np.pi/3:       # the roof of the mouth, all round the root: at the lip it curves up
            Q = np.stack([Z*0+u+.30*np.cos(q), Z*0+y+.30*np.sin(q), Z], -1)
            on = (solid(Q) < -.03) & (room(Q) > .03)
            t = max(t, min(Z[np.argmax(on)], t+.55)) if on.any() else t
        w = min(y+.55, 7.35)
        tip = 2.3+k*1.35-h
        for s in (-1, 1):
            if (i, s) != (2, -1):
                out.append(((s*u, y, t+.32), (s*(u-.05), y+.05, tip), .37))
            if i != 3 and (i, s) != (1, 1):
                out.append(((s*v, w, .70), (s*(v+.02), w+.05, 1.1+h*.75), .33))
    out += [((s*.8, 8.0, 3.75), (s*.78, 8.05, 3.05), .32) for s in (-1, 1)]
    return out


def socket(P):       # the one eye that is gone: a hole into the hall
    return limb(P, (-1.3, -.5, 4.55), (-4.6, 1.0, 6.0), (1.6, 2.05), (2.1, 2.25), .4)


def eye(P):
    """The eye that is left, a ball of new stone with its rings and its slit; made apart and set in its bed."""
    return ball(P, EYE+(-.15, .1, 0), (2.2, 2.4, 2.4))


def whole(P):
    d = less(solid(P), room(P), .1)
    d = less(d, socket(P), .1)
    return both(d, -P[:, 2]-1.)
