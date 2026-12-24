"""A hand of the room, grown in one piece: arm, palm, knuckles, webs and thumb are one mass, its claws and the roots it stands on are strands.

It takes the same words as hands.hand, which is the plain one that the room is packed with; both put wrist, palm and fingertips in the same places.
"""
import math

import numpy as np

from hands import LENGTH  # noqa: E402
from stock import SKIN, STRAND, Body, V, mesh, tube, unit
from grown import spline  # noqa: E402,I001


def palm(at, n, w, d, p, side, wall, size, wrist, curl, fan=.3, thumbs=1, seed=0, fused=None, uneven=0., thick=.40, wide=1., fat=.054, lengths=None, faces=560, tone=1., shade=.6, count=4, scar=False):
    """at, n: where it leaves the wall and the way the wall looks. w: the wrist. wall(D): the wall's own points D beside `at`."""
    g, M, B = np.random.default_rng(seed), mesh.Mesh(), Body(seed)
    B.fine = 2.3
    at, w, d, p, S = V(*at), V(*w), unit(V(*d)), V(*p), size
    p = unit(p-d*(p@d))
    o = side*np.cross(d, p)
    P, W = .50*S, .225*S*wide*(1+.10*max(0, count-4))
    r = min(fat*S*1.08, .92*W/max(count, 1)) if count else 0
    L = np.linalg.norm(w-at)
    arm = B.limb([at-n*.13, at+n*L*.05, at+n*L*.35+(w-at)*.18, w-d*.10*S, w+d*P*.25], [wrist*3.0, wrist*2.0, wrist*1.2, wrist*1.0, wrist*1.12], .03*S, n=9)
    B.limb([w+d*P*.10, w+d*P*.45, w+d*P*.92], [W*.62, W*.92, W*.96], .12*S, up=o, flat=thick, n=4)
    tips = []
    if fused is not None:          # the fingers have not parted, though they have begun to
        q, a = [w+d*P*.8], curl*1.9
        for j in range(5):
            t = a*(j+.6)/5
            q.append(q[-1]+(d*math.cos(t)+p*math.sin(t))*(fused*S+P*.2)/5)
        B.limb(q, [W*.95, W*1.02, W*1.05, W*.98, W*.82, W*.55], .05*S, up=o, flat=thick*.92, n=8)
        e = unit(q[-1]-q[-3])
        for x in ((-.5, 0, .5) if thumbs else (-.33, .33)):          # shallow furrows where they would part
            a_, b_ = q[2]+o*W*x, q[-1]+o*W*x*.9+e*W*.6
            for s_ in (1, -1):
                nn = p*s_*W*thick*1.12
                f = Body(1).limb([a_+nn, b_+nn], [S*.022, S*.034], 0, n=3)
                B.cut(lambda Q, f=f: f.near(Q)[0], .02*S)
    k = lengths or [LENGTH[min(3, round(i*3/max(count-1, 1)))] for i in range(count)]
    for i in range(count):
        x = 0 if count == 1 else 1-2*i/(count-1)
        f = unit(d*math.cos(x*fan)+o*math.sin(x*fan))
        b = w+d*P*(.93+.05*(1-x*x))+o*x*(W-r*.9)
        l, c = S*.50*k[i]*(1+uneven*g.normal()), curl*(1+.25*uneven*g.normal())
        q, h = [b], 0.
        for j in range(3):
            h += c*(1.75 if j else 1.15)*.82
            q.append(q[-1]+(f*math.cos(h)+p*math.sin(h))*l/3*(1.1, .98, .85)[j])
        back = -p*r*.25          # knuckles stand up on the back of it
        B.limb([b-f*P*.45, b+back, (q[0]+q[1])/2, q[1]+back*.7, (q[1]+q[2])/2, q[2]+back*.5, q[3]], np.array([.75, 1.22, .92, 1.10, .84, .96, .66])*r, .35*r, n=13)
        tips.append((q[3], unit(q[3]-q[2]), r))
    for i in range(thumbs):
        s_ = 1 if i % 2 == 0 else -1
        a = 1.0-.25*i
        f = unit(d*math.cos(a)+o*math.sin(a)*s_)
        u = r or W*.34
        q, h = [w+d*P*.22+o*W*.35*s_], .15+curl*.5
        for j in range(3):
            h += curl*.5
            q.append(q[-1]+unit(f*math.cos(h)+p*math.sin(h)+d*(.35*curl+.16*j))*S*.46/3)
        B.limb([q[0], (q[0]+q[1])/2, q[1]-p*u*.2, q[2]-p*u*.15, q[3]], np.array([1.7, 1.75, 1.2, 1.18, .72])*u, .7*u, n=9)
        tips.append((q[3], unit(q[3]-q[2]), u))
    c = w+d*P*.62+p*(W*thick+.13*S)          # the hollow of the palm
    B.cut(lambda Q: np.linalg.norm((Q-c), axis=1)-.155*S, .09*S)
    lo, hi = np.min([q.P.min(0) for q in B.limbs], 0)-.09*S, np.max([q.P.max(0) for q in B.limbs], 0)+.09*S
    lo, hi = np.minimum(lo, at-wrist*3.2-.02), np.maximum(hi, at+wrist*3.2+.02)
    T, N = B.solid(max(.0052, min(.030*S, r*.50 if r else 1)), faces, lo=lo, hi=hi, agg=4, keep=lambda C: (C-at) @ n > -.11)
    out = np.clip(((T-at) @ n)/max(L*.8, .05), 0, 1)[..., None]
    M.tris(SKIN, T, B.bark(T, SKIN), tone*(shade*.75+(1-shade*.75)*out**.7)*np.ones(3), N)
    for q, e, u in tips:          # claws
        up = -p if abs(e @ p) < .8 else d
        tube(M, spline([q-e*u*.2+up*u*.25, q+e*u*.9+up*u*.22, q+e*u*1.9-up*u*.25], 3), [u*.52, u*.44, u*.10], 4, STRAND, .42*tone)
    for i in range(4):          # roots that come together out of the wall into the wrist and go up it
        a = 2*math.pi*(i+g.uniform(-.25, .25))/4
        x = unit(np.cross(n, V(.31, .2, .93)))
        y = np.cross(n, x)
        D = x*math.cos(a)+y*math.sin(a)
        f = g.uniform(4., 8.5)*wrist
        a0, _ = wall((D*f)[None])
        a1, _ = wall((D*f*.55+np.cross(n, D)*f*.10)[None])
        on = lambda t: .13+(arm.s[-1]-.13)*t          # the arm begins inside the wall: 0 is where it comes out
        s1 = on(g.uniform(.55, .9))
        th = 2*math.pi*g.random()
        th = min(np.linspace(0, 2*math.pi, 13), key=lambda t: np.linalg.norm(arm.point(on(.12), t)-(at+D*wrist*2)))
        a2, _ = wall((D*f*.80+np.cross(n, D)*f*.08)[None])
        Q = [a0[0]-n*(.012+wrist*.3), a2[0]+n*wrist*.10, a1[0]+n*wrist*.30, arm.point(on(.12), th, wrist*.12), arm.point(on(.35), th+.25, wrist*.08), arm.point(s1, th+.6)-0]
        u = wrist*g.uniform(.34, .60)
        tube(M, spline(Q, 11), [u*.25, u*.85, u*1.05, u, u*.75, u*.2], 4, STRAND, np.interp(np.linspace(0, 1, 11), [0, .4, 1], [shade*.8, (shade+tone)/2, tone])[:, None]*np.ones(3))
    if scar:
        u = unit(np.cross(d, p))
        c = B.seat(np.array([w+d*P*(.62-.55*q*2)+u*S*q*.95+p*W*thick for q in np.linspace(-.20, .20, 9)]))
        tube(M, c-p*.0012, [.0012, .0028, .0032, .0028, .0010], 5, SKIN, .55*tone)
    return M
