"""A hand, as the tree makes it: from a mitten to one that is right. Figures and the room of hands both use it.

side: 1 right, -1 left. d: the way the fingers point; p: the way the palm looks. curl: 0 open to 1 shut. fan: how far the fingers spread.
"""
import math

import numpy as np

from stock import SKIN, V, tube, unit

LENGTH = (.86, 1., .95, .78)          # of four fingers from the thumb's side


def finger(M, q, r, sides, mat, col, up, claw, point):
    """One finger along the points q. point: its last joint is a plain point, which costs a third less."""
    if point and len(q) > 2:
        tube(M, q[:-1], r[:-1], sides, mat, col, up=up, round_=1.05*float(np.linalg.norm(V(*q[-1])-q[-2]))/r[-2])
    else:
        tube(M, q, r, sides, mat, col, up=up, round_=claw)


def hand(M, w, d, p, side=1, n=4, thumbs=1, size=.19, curl=.25, fan=.30, wrist=.028, sides=4, segs=3, mat=SKIN, col=1., seed=0, claw=1.6, lengths=None, fused=None, uneven=0., thick=.36, wide=1., back=None, point=False):
    """Adds a hand whose wrist is at w. Returns the middle of the palm, or of the fist, and the way it opens."""
    g = np.random.default_rng(seed)
    w, d, p = V(*w), unit(V(*d)), V(*p)
    p = unit(p-d*(p@d))
    out = side*np.cross(d, p)           # to the thumb
    palm = .50*size
    W = .225*size*wide*(1+.10*max(0, n-4))
    around = 6 if sides > 3 else 5 if fused is None else 4
    if back:            # it comes out of a wall: the arm behind it is `back` metres long and part of the same tube
        P, R = [w-d*back, w+d*palm*.10, w+d*palm*.95], [wrist*2.1, W*.62, W]          # it swells where it leaves the wall, as a root does
    else:
        P, R = [w-d*.03, w+d*palm*.30-p*.004, w+d*palm*.98], [wrist, W*.86, W]
    dark = lambda n: np.interp(np.arange(n), [0, 1, 2], [.34, .92, 1.])[:, None]*np.ones((1, 3))*col if back else col          # and lies in shade there
    k = lengths or [LENGTH[min(3, round(i*3/max(n-1, 1)))] for i in range(n)]
    r = min(.054*size, .92*W/max(n, 1)) if n else 0
    pads = []
    if fused is not None:               # a mitten or a paddle: one mass for all the fingers, and one tube with the palm
        a = curl*1.9
        q = [w+d*palm*.94]
        for j in range(segs):
            t = a*(j+.6)/segs
            q.append(q[-1]+(d*math.cos(t)+p*math.sin(t))*fused*size/segs)
        k = segs+1
        tube(M, P[:-1]+q, np.r_[R[:-1], np.interp(np.arange(k), [0, max(1, k-2), k-1], [W, W*1.06, W*.66])], around, mat, dark(len(P)-1+len(q)), up=out, flat=max(thick, .46) if back else thick, round_=.35)
        n = 0
    else:
        tube(M, P, R, around, mat, dark(3), up=out, flat=max(thick, .46) if back else thick, tip=n > 0, round_=.25)
    for i in range(n):
        x = 0 if n == 1 else 1-2*i/(n-1)
        a = x*fan
        f = unit(d*math.cos(a)+out*math.sin(a))
        b = w+d*palm*(.93+.05*(1-x*x))+out*x*(W-r*.9)
        L = size*.50*k[i]*(1+uneven*g.normal())
        c = curl*(1+.25*uneven*g.normal())
        q, h = [b-f*.012], 0.
        for j in range(segs):
            h += c*(1.75 if j else 1.15)*3/segs*.82
            q.append(q[-1]+(f*math.cos(h)+p*math.sin(h))*L/segs*((1.1 if not j else .95) if not point else 1.25 if j < segs-1 else .72))
        finger(M, q, [r*1.08, r*.95, r*.72], sides, mat, col, out, claw, point)
        pads.append(q[-1])
    for i in range(thumbs):
        a = 1.0-.25*i
        f = unit(d*math.cos(a)+out*math.sin(a)*(1 if i % 2 == 0 else -1))
        b = w+d*palm*.30+out*W*.62*(1 if i % 2 == 0 else -1)
        q, h = [b], .15+curl*.5
        for j in range(max(2, segs-1)):
            h += curl*.7
            g2 = unit(f*math.cos(h)+p*math.sin(h)+d*.35*curl)
            q.append(q[-1]+g2*size*.40/max(2, segs-1))
        finger(M, q, [r*1.25 if r else W*.4, r*1.05 if r else W*.34, r*.75 if r else W*.22], sides, mat, col, p, claw, point)
    return w+d*palm*.75+p*size*(.10+.10*curl), p
