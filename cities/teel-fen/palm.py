"""A hand of the room, grown in one piece: arm, palm, knuckles, webs and thumb are one mass, only its claws are laid on.

It takes the same words as hands.hand, which is the plain one that the room is packed with; both put wrist, palm and fingertips in the same places.
"""
import math

import numpy as np

from hands import LENGTH  # noqa: E402
from stock import SKIN, STRAND, Body, V, mesh, tube, unit
from grown import spline  # noqa: E402,I001


def palm(at, n, w, d, p, side, size, wrist, curl, fan=.3, thumbs=1, seed=0, fused=None, uneven=0., thick=.40, wide=1., fat=.054, lengths=None, faces=560, tone=1., shade=.6, count=4, scar=False):
    """at, n: where it leaves the wall and the way the wall looks. w: the wrist. The roots it stands on are the wall's own."""
    mat = SKIN if count == 4 and fused is None else STRAND          # scales are pared on the good ones alone
    g, M, B = np.random.default_rng(seed), mesh.Mesh(), Body(seed)
    B.fine = 4. if count >= 4 and fused is None else 2.6          # pared: the finer the hand, the closer the grain
    at, w, d, p, S = V(*at), V(*w), unit(V(*d)), V(*p), size
    p = unit(p-d*(p@d))
    o = side*np.cross(d, p)
    P, W = .50*S, .225*S*wide*(1+.10*max(0, count-4))
    r = min(fat*S*1.08, .92*W/max(count, 1)) if count else 0
    L = np.linalg.norm(w-at)
    arm = B.limb([at-n*.13, at+n*L*.05, at+n*L*.35+(w-at)*.18, w-d*.10*S, w+d*P*.25], [wrist*2.3, wrist*1.8, wrist*1.2, wrist*1.0, wrist*1.12], .03*S, n=9)
    B.limb([w+d*P*.10, w+d*P*.45, w+d*P*.92], [W*.62, W*.92, W*.96], .12*S, up=o, flat=thick, n=4)
    sleeve = []          # the wall's own roots go up the arm and give out one by one before the palm
    for i in range(6):
        a, e = 2*math.pi*(i+g.uniform(-.25, .25))/6, arm.s[-1]
        q = np.linspace(0, g.uniform(.50, .86), 8)
        sleeve.append(B.limb(arm.point(q*e, a+q*g.uniform(-1.2, 1.2), -.10*wrist), wrist*np.interp(q, [0, .3, .9], [.95, .62, .16])*g.uniform(.85, 1.2), .10*wrist))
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
    for q in B.limbs:          # one grain from the arm to the fingertips
        q.u0 = B.limbs[0].u0
    m_ = .09*S+(W if fused is not None else 0)
    lo, hi = np.min([q.P.min(0) for q in B.limbs], 0)-m_, np.max([q.P.max(0) for q in B.limbs], 0)+m_
    lo, hi = np.minimum(lo, at-wrist*3.2-.02), np.maximum(hi, at+wrist*3.2+.02)
    T, N = B.solid(max(.0052, min(.030*S, r*.50 if r else 1)), faces, lo=lo, hi=hi, agg=4, keep=lambda C: (C-at) @ n > -.11)
    out = np.clip(((T-at) @ n)/max(L*.8, .05), 0, 1)[..., None]
    o_ = B.hollow(T.reshape(-1, 3), N.reshape(-1, 3), reach=(.008, .02, .045), low=.3).reshape(-1, 3, 1)
    skin = [q for q in B.limbs if not any(q is x for x in sleeve)]
    m_ = T.mean(1)
    root = np.min([q.near(m_)[0] for q in sleeve], 0) < np.min([q.near(m_)[0] for q in skin], 0)+.10*wrist
    root |= out.mean((1, 2)) < .10
    C = tone*(shade*.75+(1-shade*.75)*out**.7)*o_*np.array([1.06, .96, .80])
    if (~root).any():
        M.tris(mat, T[~root], B.bark(T[~root], mat, skin), C[~root], N[~root])
    if root.any():          # dark and wet as the wall where they leave it, paler as they come out
        M.tris(STRAND, T[root], B.bark(T[root], STRAND, [arm, *sleeve]), shade*1.35*o_[root]*(np.array([.72, .56, .40])*(1-out[root])+np.array([1.0, .86, .66])*out[root]), N[root])
    for q, e, u in tips if fused is None else ():          # claws
        up = -p if abs(e @ p) < .8 else d
        tube(M, spline([q-e*u*.2+up*u*.25, q+e*u*.75+up*u*.22, q+e*u*1.5-up*u*.12], 3), [u*.62, u*.48, u*.10], 5, STRAND, .42*tone)
    if scar:
        u = unit(np.cross(d, p))
        c = B.seat(np.array([w+d*P*(.62-.55*q*2)+u*S*q*.95+p*W*thick for q in np.linspace(-.20, .20, 9)]))
        tube(M, c-p*.0012, [.0012, .0028, .0032, .0028, .0010], 5, SKIN, .55*tone)
    return M
