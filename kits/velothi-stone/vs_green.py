"""Hanging growth rooted in the coping and ribs of the silk courts.

VsFibre has five combs of loose ends. Turn them down the wall for the
moss. The opaque fibres on the same sheet run out from the leaf midrib.
"""
import numpy as np

from vs_stock import Mesh, ROPE, unit


def _blade(m, p, uv, colour):
    # Fibre is single sided. Keep the same diagonal and shade the underside.
    m.grid(ROPE.mat, p, uv, colour, back=True)
    m.grid(ROPE.mat, p, uv, colour*.72)


def _leaf(m, root, turn, length, spread, rng):
    """Broad shoulders fall away from the ridge. A narrow drip tip turns down."""
    out = np.array([np.sin(turn), -np.cos(turn), 0.])
    side = np.array([np.cos(turn), np.sin(turn), 0.])
    up = np.array([0., 0., 1.])
    t = np.array([0., .32, .66, 1.])[:, None]
    rib = root+length*(out*(t-.37*t*t)+up*(rng.uniform(-.09,.42)*t-.83*t*t))
    normal = unit(up*(1-.74*t)+out*(1.66*t))
    width = length*spread*np.array([0., 1., .74, 0.])[:, None]
    edge = rib-width*.32*normal
    cross = width*(side+normal*rng.uniform(-.28,.28))
    p = np.stack([edge-cross, rib, edge+cross], axis=1)
    # Run the fibres diagonally down each half, meeting along the crease.
    u = rng.uniform(0., .75)+length*t*.5
    v = ROPE.v('thatch', rng.uniform(.45,.55))
    uv = np.stack([u+width*.62, u, u+width*.62], axis=1)
    uv = np.concatenate([uv, v+width[:,None]*np.array([[-.28],[0.],[.28]])], axis=2)
    tone = np.array([.37, .92, .77, .49])[:, None, None]*rng.uniform(.77,1.08)
    colour = tone*np.array([[.27,.71,.26], [.72,1.,.44], [.32,.85,.28]])
    _blade(m, p, uv, colour)


def fringe(w=2., drop=2., seed=0):
    """Seat at y=0, z=0, centred on x. Leaves spill towards -y, moss hangs to -drop."""
    if w <= 0 or drop <= 0:
        raise ValueError("A fringe needs a positive width and drop")
    m = Mesh()
    rng = np.random.default_rng(seed)
    scale = min(1., w/.78, drop/.68)
    # Clumps of unequal length with a few very long locks at one shoulder.
    n = min(20, max(6, round(w*10)))
    x = (np.arange(n)+rng.uniform(.18,.82,n))/n-.5
    focus = rng.uniform(-.27,.27)
    lengths = (.34+.66*np.exp(-((x-focus)/.23)**2))*rng.uniform(.48,1.,n)
    lengths /= max(lengths)
    for i, (a, length) in enumerate(zip(x, lengths)):
        reach = scale*rng.uniform(.08,.25)
        sway = rng.uniform(-.05,.05)*min(drop,3.)
        spine = np.array([[0., .065*scale, 0.], [.03*sway, -reach, -.09*drop*length],
                          [.4*sway, -reach*1.19, -.46*drop*length], [sway, -reach, -drop*length]])
        spine[:,0] += w*a
        twist = rng.uniform(-.96,.96)+np.linspace(0.,rng.uniform(-.8,.8),4)
        breadth = scale*rng.uniform(.08,.14)*np.array([.74,1.,.84,.39])
        side = breadth[:,None]*np.stack([np.cos(twist),np.sin(twist),np.zeros(4)],axis=1)
        p = np.stack([spine-side,spine+side],axis=1)
        u = (i%5)*.2+np.array([.004,.014,.061,.175])
        v = ROPE.v("fringe", [.065,.935])
        uv = np.stack(np.broadcast_arrays(u[:,None],v[None,:]),axis=2)
        shade = rng.uniform(.65,1.)*np.array([.37,.66,.96,.78])[:,None,None]
        colour = shade*np.array([[.55,1.,.23],[.79,.94,.25]])
        _blade(m, p, uv, colour)
    # Two staggered ranks, each rooted inside the wall. Fold the first rank
    # against the moss and carry the wider blades out past it.
    count = min(8, max(2, round(w*4)))
    for i in range(count):
        a = (i+rng.uniform(.28,.72))/count-.5
        for sign in (-1, 1):
            root = np.array([w*a,.045*scale,rng.uniform(-.064,.018)*scale])
            turn = sign*rng.uniform(.14,1.06)
            _leaf(m,root,turn,scale*rng.uniform(.42,.68),rng.uniform(.24,.37),rng)
    return m
