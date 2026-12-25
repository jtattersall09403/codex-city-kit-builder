"""The curtain of grey moss that hangs from the low rim of the broken leaf: hanging cards laid as fur, three deep, over the lip and down."""
import math

import numpy as np

from stock import MOSS, mesh, rand, unit

U = np.array([0, 0, 1.])
DRY = (1.06, .90, .68)                # dead since this stalk broke: straw in it, nothing to pick. The living moss is below (cave.beard)


def card(M, path, across, wide, cell, out, tone, tint=(1., 1., 1.)):
    """One lock: path from where it lies on the leaf, over the lip, down."""
    P = np.asarray(path, float)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    u0, v0 = cell % 4/4+.004, 1-(cell//4)/2-.004
    for i in range(len(P)-1):
        w = across*wide/2
        k0 = .30 if i == 0 else 1.                # it is narrow where it is rooted: a row of square tops reads as boards
        q = [P[i]-w*k0, P[i]+w*k0, P[i+1]+w, P[i+1]-w]
        a, b = v0-.488*L[i]/L[-1], v0-.488*L[i+1]/L[-1]
        n = [unit(out+U*k) for k in ((1.2, .5) if i == 0 else (.5, .3))]
        c = [tone*(.72+.4*k) for k in (L[i]/L[-1], L[i]/L[-1], L[i+1]/L[-1], L[i+1]/L[-1])]
        c = [np.asarray(k)*np.asarray(tint) for k in c]
        M.quad(MOSS, *q, [(u0, a), (u0+.242, a), (u0+.242, b), (u0, b)], np.clip(c, 0, 1), [n[0], n[0], n[1], n[1]])


def curtain(L, on, turn, low, half=62., leave=(-9., 0.)):
    """L: the leaf; on: its own metres to the place's; low: which side is low. leave: degrees from there, half a width: a bare place, if there is one."""
    M, R = mesh.Mesh(), rand("highwater moss")
    # three falls of it, and over them, where it has rooted, short thick tufts: the mat it all grows from
    for ring, (inn, puff, n) in enumerate(((.10, .03, 46), (.26, .10, 40), (.42, .19, 34), (.30, .15, 58), (.52, .27, 50))):
        for i in range(n):
            t = (i+R.uniform(.2, .8))/n*2-1
            d = t*half
            if abs(d-leave[0]) < leave[1]:
                continue
            a = math.radians(low+d)
            r = float(L.radius(a))
            o = np.array([math.cos(a), math.sin(a)])
            h = float(L.height(np.array(a)))
            if h > .5:       # where the rim still stands it hangs from the lip outside
                p0 = on((*(o*(r+.02)), h*R.uniform(.55, .95)))
                over = on((*(o*(r+.14+puff*.6)), h*.5))
            else:
                p0 = on((*(o*(r-(inn+.15)*R.uniform(.5, 1.3))), .05+.02*min(ring, 2)+.05*(ring > 2)))
                over = on((*(o*(r+.07+puff)), .06+.02*ring))
            out = unit(np.array([*o, 0.]))
            long = R.uniform(1.0, 2.5)*(1-.45*abs(t)**2)*(1-.12*min(ring, 2))
            if ring > 2:
                long = R.uniform(.28, .62)
            long = min(long, over[2]+R.uniform(-.05, .25))       # the longest just touch the water
            side = unit(np.array([-o[1], o[0], 0.])+U*R.uniform(-.06, .06)+out*R.uniform(-.25, .25))
            sway = side*R.uniform(-.10, .10)
            path = [p0, over, over+out*R.uniform(.0, .06)+sway*.5-U*long*.5, over+out*R.uniform(-.10, .04)+sway-U*long]
            card(M, path, side, R.uniform(.50, .78), R.randrange(8), out, R.uniform(.78, 1.)*(1-.16*(2-ring) if ring < 3 else .74), DRY)
    return M
