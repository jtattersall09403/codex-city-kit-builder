"""How a grower builds a body out of roots: the bundles that lie where muscle lies, and the head that is pared.

A figure is a few thin masses first (people.Figure). `muscles` lays the bundles over them, each a root of true thickness, joined narrowly so
that a valley stays between one and the next. `head` is an Argonian head, long in the jaw. `kilt` is a wrap pared from the same wood.
Angles on a body: 0 is the front, 90 its own side, 180 the back.
"""
import math

import numpy as np

from stock import SKIN, STRAND, Body, V, mesh, tube, unit
from grown import sheet, spline  # noqa: E402

H = math.pi/2


def on(L, rows, q=1, out=0.):
    """Points on a mass: (share of its length, angle from the front, metres off the face)."""
    return [L.point(np.array(s*L.s[-1]), np.array(H-q*math.radians(a)), out+(r[0] if r else 0.)) for s, a, *r in rows]


# where each runs on the trunk, how thick at its start, middle and end; one side, mirrored for the other
CHEST = [([(.60, 5), (.60, 26, .012), (.70, 58, .014), (.84, 82)], (.018, .034, .032, .022)),
         ([(.69, 5), (.69, 28, .016), (.77, 58, .016), (.87, 78)], (.018, .034, .032, .022)),
         ([(.78, 6), (.79, 30, .012), (.85, 56, .012), (.91, 74)], (.018, .030, .028, .020)),
         ([(.90, 6), (.93, 40, .012), (.95, 80, .010)], (.014, .022, .018))]          # the last is the collar bone
BELLY = [([(.62, 9), (.46, 9, .004), (.28, 8, .006), (.10, 7), (-.02, 8)], (.018, .028, .026, .022, .012)),
         ([(.62, 26), (.46, 27, .003), (.28, 24, .005), (.12, 17), (.02, 10)], (.018, .027, .026, .020, .010)),
         ([(.70, 112), (.55, 84, .004), (.38, 56, .004), (.20, 38, .004), (.05, 22)], (.016, .026, .026, .022, .012)),
         ([(.60, 122), (.44, 98, .004), (.28, 72, .008), (.14, 52, .006), (.00, 34)], (.016, .026, .027, .024, .014)),
         ([(.76, 104), (.70, 74, .006), (.64, 46, .004), (.58, 30)], (.014, .020, .018, .010))]
BACK = [([(1.0, 164), (.75, 169, .004), (.45, 171, .004), (.10, 170, .006), (-.02, 172)], (.018, .026, .024, .026, .018)),
        ([(.88, 98), (.72, 118, .012), (.52, 140, .008), (.30, 156, .004), (.10, 164)], (.020, .036, .030, .024, .014)),
        ([(.80, 104), (.62, 124, .008), (.42, 138, .004), (.22, 144, .006), (.06, 140)], (.018, .030, .028, .026, .018)),
        ([(1.0, 140), (.93, 118, .010), (.88, 92, .010)], (.020, .032, .022)),
        ([(.90, 150), (.80, 142, .010), (.70, 132, .008)], (.014, .028, .018)),
        ([(.20, 118), (.08, 138, .020), (-.04, 150, .010)], (.026, .048, .030))]


def ease(g, a):
    return float(g.uniform(-a, a))


def muscles(F, k=.010, wild=0., n=1.):
    """The bundles of a whole figure. wild: how far the roots stray from where muscle lies, 0 in a good one and 1 in a crude one. n: fewer under 1."""
    B, g = F.B, F.g
    w = getattr(F, "size", 1.)
    put = lambda P, R, **q: B.sinew(P, np.array(R)*w*(1+ease(g, .10+.2*wild)), k, max(6, round(np.linalg.norm(np.diff(np.array(P), axis=0), axis=1).sum()/.07)), **q)
    T = getattr(F, "trunk", None)
    if T is not None:
        for rows, R in [*(CHEST if F.face_up else []), *BELLY, *([] if F.two else BACK), *([([(s, 180-a, *o) for s, a, *o in rows], R) for rows, R in CHEST+BELLY] if F.two else [])]:
            for q in (-1, 1):
                if g.random() > n:
                    continue
                put(on(T, [(s+ease(g, .012+.05*wild), a+ease(g, 3+14*wild), *o) for s, a, *o in rows], q), R)
        for throat, turn in F.throats:
            for a in (-150, -95, -40, 10, 60, 118, 165):          # the neck
                front = abs(a) < 45 and F.face_up
                put([*(on(T, [(.60 if abs(a) < 20 else .72, turn+a*(.35 if abs(a) < 20 else .8), .004)]) if front else []), *on(T, [(.93, turn+a*1.05, .010)]+([] if front else [(1.0, turn+a, .004)])), *throat(a)], (.018, .030, .025, .016))
        if not F.throats and F.face_up:
            for a in range(-160, 181, 40):          # no head: they run up and close over
                put([*on(T, [(.80, a, .004), (.95, a, .010)]), F.neck+V(math.sin(math.radians(a)), math.cos(math.radians(a)), .1)*.05, F.neck+(0, 0, .035)], (.018, .032, .032, .020))
    for A, side in F.arms:
        u = lambda s, t, o=0.: A.point(np.array(s*A.s[-1]), np.array(t), o)
        t0 = 0.
        if T is not None and F.shoulders:          # the cap of the shoulder comes over from the chest, the top and the back
            c = A.P[0]
            for a in (34, 88, 142):
                p = on(T, [(.93, a)], side)[0]
                t = math.atan2((p-c) @ A.B[0], (p-c) @ A.A[0])
                put([p, (p+u(.10, t))/2+(0, 0, .022), u(.17, t, .012), u(.36, t+.5)], (.020, .034, .034, .012))
        m = max(3, round(4*n))
        for i in range(m):          # upper arm
            t = t0+2*math.pi*(i+ease(g, .2))/m
            put([u(.04, t), u(.22, t+.35, .006), u(.40, t+.7, .002), u(.56, t+.9)], (.016, .027, .023, .012))
        m = max(3, round(5*n))
        for i in range(m):          # and the lower one winds as a wrung cloth does, and thins to the wrist
            t = t0+2*math.pi*(i+.4+ease(g, .2))/m
            put([u(.42, t), u(.58, t+.45, .005), u(.78, t+1.0), u(.96, t+1.4)], (.013, .023, .016, .011))
    for L, side, hipped in F.legs:
        u = lambda s, t, o=0.: L.point(np.array(s*L.s[-1]), np.array(t), o)
        m = max(4, round(6*n))
        for i in range(m):          # thigh, over the knee and into the calf
            t = 2*math.pi*(i+ease(g, .2))/m
            put([u(.02, t), u(.16, t+.22, .012), u(.32, t+.5, .004), u(.45, t+.75), u(.56, t+.9)], (.020, .038, .032, .020, .012))
        for i in range(m):
            t = 2*math.pi*(i+.5+ease(g, .2))/m
            back = .010*max(0, math.cos(t-F.heel(L)))
            put([u(.44, t), u(.56, t+.25, .003+back), u(.70, t+.5), u(.84, t+.65), u(.97, t+.7, .004)], (.014, .028, .020, .016, .020))
    for L in F.tails:
        u = lambda s, t, o=0.: L.point(np.array(s*L.s[-1]), np.array(t), o)
        for i in range(6):
            t = 2*math.pi*i/6
            put([u(.02, t), u(.25, t+.4, .002), u(.5, t+.9), u(.74, t+1.3)], (.026, .028, .018, .008))
        if F.learnt > .3:          # a ridge of plates along it
            F.ridge = L
    for L in F.posts:
        u = lambda s, t, o=0.: L.point(np.array(s*L.s[-1]), np.array(t), o)
        m = round(7*n)
        for i in range(m):
            t, tw = 2*math.pi*(i+ease(g, .3))/m, g.uniform(.6, 2.2)
            a, b = (0, 1) if i % 3 else (g.uniform(0, .3), g.uniform(.6, .95))
            put([u(a+(b-a)*q, t+tw*q+.2*math.sin(q*6+i), .004) for q in np.linspace(0, 1, 6)], np.array((.034, .036, .030, .028, .030, .020))*g.uniform(.8, 1.35))
    spread(F, k)


def spread(F, k=.012):
    """What it stands on: roots as thick as a wrist that come down the leg and run out over the mud, fork and go under."""
    B, g = F.B, F.g
    w = getattr(F, "size", 1.)
    for j, (c, t) in enumerate(F.feet):
        m = F.roots
        out = c-F.middle
        out = math.atan2(out[1], out[0]) if np.linalg.norm(out[:2]) > .05 else None
        for i in range(m):
            a = 2*math.pi*(i+ease(g, .3))/m if out is None else out+math.radians(-150+300*(i+.5+ease(g, .3))/m)
            d, s = V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0)
            L, b = F.flare*g.uniform(.6, 1.25), ease(g, .45)
            r = g.uniform(.022, .036)*w
            h = g.uniform(*F.rise)*w
            p = lambda q: c+d*L*q+s*L*b*q*q+s*.05*L*math.sin(q*7+i)
            at = c
            if j < len(F.legs):          # it comes down the leg, wherever the leg is at that height
                q = F.legs[j][0].P[5:]
                at = np.array([np.interp(h, q[::-1, 2], q[::-1, 0]), np.interp(h, q[::-1, 2], q[::-1, 1]), 0])
            B.sinew(spline([at+d*.045*w+(0, 0, h), (at+c)/2+d*.085*w+(0, 0, h*.45), p(.32)+(0, 0, r*.9), p(.62)+(0, 0, r*.35), p(.9)-(0, 0, r*.2), p(1.15)-(0, 0, .12)], 9), [r*.7, r*1.25, r*1.15, r*.9, r*.7, r*.5], .03)
            if i % 2 == j % 2:
                e = d*math.cos(.75)+s*math.sin(.75)*(1 if b < 0 else -1)
                q = p(.42)+(0, 0, r*.5)
                l = L*g.uniform(.3, .55)
                B.sinew([q, q+e*l*.5-(0, 0, r*.2), q+e*l-(0, 0, .10)], [r*.8, r*.65, r*.4], .02)


def head(at, look, size=1., up=(0, 0, 1), jaw=.60, gape=0., eyes=True, horns=2, sweep=1., horn_len=1., crest=4, spikes=3, seed=0, faces=800, blank=False, brow=1.):
    """An Argonian head as its own mass. Returns (body, what is added after it is meshed, P: where a point of the skull lies)."""
    g = np.random.default_rng(seed)
    B, s = Body(seed), size
    B.fine = 2.6/s
    at, f = V(*at), unit(V(*look))
    r = unit(np.cross(f, V(*up)))
    u = np.cross(r, f)
    P = lambda x, y, z: at+(r*x+f*y+u*z)*s
    j = lambda y: y if y < .05 else .05+(y-.05)*jaw
    turn = np.stack([r, f, u], 1)
    B.ball(P(0, -.030, .006), V(.128, .200, .130)*s, .03, turn)
    main = B.limb([P(0, -.095, 0), P(0, .03, .000), P(0, j(.12), -.014), P(0, j(.205), -.032), P(0, j(.268), -.046)], V(.045, .060, .052, .046, .038)*s, .03*s, up=r, flat=.86)
    late = []
    if blank:          # one straight grain, from the crown down over the face
        return B, late, P, Body(1).limb([P(0, .02, .30), P(0, .02, -.30)], [.085*s, .085*s], n=2)
    B.limb([P(0, .070, .046), P(0, j(.13), .030), P(0, j(.19), .012), P(0, j(.262), -.010)], V(.018, .015, .016, .021)*s, .012*s, up=r)          # the bridge of the nose, and the nose
    B.limb([P(0, -.03, -.045), P(0, j(.12), -.062-gape*.3), P(0, j(.245), -.072-gape*.4)], V(.055, .036, .016)*s, .006*s, up=r, flat=.7)          # what is seen between the jaws
    for q in (-1, 1):
        B.sinew([P(q*.064, .015, -.034), P(q*.055, j(.09), -.044), P(q*.046, j(.18), -.056), P(q*.022, j(.270), -.062)], V(.012, .016, .016, .017)*s, .008*s, 9)       # upper lip
        B.sinew([P(q*.066, -.075, -.036), P(q*.062, -.005, -.074-gape*.2), P(q*.047, j(.11), -.090-gape*.6), P(q*.020, j(.242), -.092-gape)], V(.022, .030, .023, .021)*s, .010*s, 10)       # the lower jaw
        B.cut(Body(1).limb([P(q*.086, -.030, -.044), P(q*.074, .04, -.057-gape*.3), P(q*.066, j(.12), -.068-gape*.4), P(q*.046, j(.235), -.076-gape*.5), P(0, j(.290), -.076-gape*.5)], V(.004, .007, .008, .008, .008)*s+gape*.3, n=10).near_only, .004*s)          # the mouth
        B.sinew([P(q*.020, j(.150), .014), P(q*.046, .105, .040*brow), P(q*.071, .040, .056*brow), P(q*.078, -.045, .052), P(q*.062, -.125, .034)], V(.007, .014, .018, .017, .009)*s, .006*s, 12)       # brow
        B.sinew([P(q*.038, j(.13), -.012), P(q*.062, .060, -.018), P(q*.078, -.01, -.014), P(q*.072, -.09, .004)], V(.009, .016, .024, .015)*s, .008*s, 9)       # cheek
        B.sinew([P(q*.026, .06, .068), P(q*.036, -.02, .084), P(q*.032, -.11, .062)], V(.007, .016, .009)*s, .006*s, 6)
        if eyes:
            c = P(q*.063, .084, .014)
            B.cut(lambda Q, c=c: np.linalg.norm(Q-c, axis=1)-.021*s, .004*s)
            late.append(lambda M, c=P(q*.050, .080, .014), o=unit(r*q*.75+f*.5): tube(M, [c-o*.012*s, c, c+o*.011*s], V(.015, .015, .010)*s, 7, SKIN, .30, round_=.5))
            B.sinew([P(q*.042, j(.122), .002), P(q*.066, .088, -.010), P(q*.076, .046, .000)], V(.005, .008, .006)*s, .004*s, 6)       # the lid below it
        B.cut(lambda Q, c=P(q*.022, j(.300), -.026): np.linalg.norm((Q-c), axis=1)-.0095*s, .004*s)
    add = lambda pts, R, sides, c: late.append(lambda M: tube(M, spline(pts, max(5, 2*len(pts)+1)), V(*R)*s, sides, STRAND, c))
    for i in range(horns):
        q, k = -1 if i % 2 else 1, i//2
        l = 1.35*horn_len*(1, .66, .45)[min(k, 2)]*g.uniform(.92, 1.08)
        a = P(q*(.052+.016*k), -.050-.012*k, .056-.034*k)
        w = lambda x, y, z: (r*q*x+f*y+u*z)*s
        rise = (.10, .165, .21)[seed % 3]
        add([a-w(.01, 0, .02), a+w(.022, -.035, .045)*l, a+w(.050*sweep, -.105, .080)*l, a+w(.064*sweep, -.200, .118)*l, a+w(.052*sweep, -.290, rise)*l], (.026, .026, .021, .014, .003), 6, .86+.1*k)
    for i in range(crest):          # spines down the middle of the skull
        t = i/max(crest-1, 1)
        a, l = P(0, .035-.135*t, .078-.022*t*t), (.030+.055*math.sin(math.pi*(.25+.6*t)))*g.uniform(.8, 1.2)
        add([a-u*.02*s, a+(u*.5-f*.35)*l*s, a+(u*.75-f*1.1)*l*s], (.012, .010, .002), 4, .95)
    for q in (-1, 1):
        for i in range(spikes):          # and small ones along the brow and the corner of the jaw
            t = i/max(spikes-1, 1)
            a, l = P(q*(.074+.004*t), .015-.095*t, .058-.012*t), g.uniform(.028, .046)
            add([a-u*.01*s, a+(u*.45+r*q*.6-f*.9)*l*s], (.011, .002), 4, .92)
            if i < 2:
                a = P(q*(.074-.004*i), -.055+.045*i, -.060-.006*i)
                add([a, a+(r*q*.7-f*.9-u*.25)*l*.9*s], (.012, .002), 4, .9)
    return B, late, P, main


def kilt(F, long=.40, wide=1., slit=0.):
    """A wrap about the hips, pared out of the same wood in long folds, with a rope of root for its belt."""
    B, T, g = F.B, F.trunk, F.g
    w = getattr(F, "size", 1.)
    c = F.hip
    z1, z0 = c[2]+.05*w, c[2]-long*w
    ph = g.uniform(0, 6, 3)

    def f(Q):
        t = np.arctan2(Q[:, 1]-c[1], Q[:, 0]-c[0])
        h = np.clip((z1-Q[:, 2])/(z1-z0), 0, 1.1)
        fold = (.5+.5*np.sin(t*9+ph[0]+1.2*np.sin(t*2+ph[1])))**.6
        a = (.150+.10*h**.8*wide+.020*h*(fold-.4)*2)*w
        b = a*(.80+.12*h)
        d = (np.hypot((Q[:, 0]-c[0])/a, (Q[:, 1]-c[1])/b)-1)*np.minimum(a, b)*.85
        hem = z0+(.035*np.sin(t*3+ph[1])+.022*np.sin(t*11+ph[2]))*w
        return np.maximum(d, np.maximum(hem-Q[:, 2], Q[:, 2]-z1))
    B.add(f, .012)
    axis = Body(1).limb([(c[0], c[1], z1), (c[0], c[1], z0)], [.2, .2], n=2)
    B.limbs.append(axis)
    F.cloth = f, axis
    t = np.linspace(0, 2*math.pi, 17)
    for i in range(2):
        B.sinew(np.stack([c[0]+(.158*w)*np.cos(t), c[1]+(.130*w)*np.sin(t), z1-.012*w+.012*w*np.sin(t*4+math.pi*i)], -1), [.016*w]*3, .006, 0)
    q = V(c[0]+.05*w, c[1]+.135*w, z1)
    for i in range(2):
        B.sinew([q, q+V(.02-.05*i, .03, -.08)*w, q+V(.03-.07*i, .035, -.20-.04*i)*w], [.013*w, .012*w, .007*w], .006, 6)


def curls(M, g, n, at, spread=.35, size=1.):
    """What the knife took off: thin curls of pale wood that lie where they fell. Drawn from both sides."""
    for i in range(n):
        a, r, w = g.uniform(0, 2*math.pi), size*g.uniform(.016, .034), size*g.uniform(.014, .030)
        c = V(*at)+(*(g.normal(size=2)*spread*.5), r*.85)
        t = np.linspace(0, g.uniform(3.4, 7.5), 9)
        q = r*(1-.055*t)
        x, y = V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0)
        P = c+x*(q*np.cos(t))[:, None]+V(0, 0, 1)*(q*np.sin(t))[:, None]+y*(t*r*g.uniform(-.25, .25))[:, None]
        N = x*np.cos(t)[:, None]+V(0, 0, 1)*np.sin(t)[:, None]
        X = np.stack([P-y*w, P+y*w], 1)
        UV = np.stack([np.stack([t*r, t*0-w], -1), np.stack([t*r, t*0+w], -1)], 1)/mesh.TILE[STRAND]+g.uniform(0, 1, 2)
        for s in (1, -1):
            sheet(M, STRAND, X, UV, np.stack([N*s, N*s], 1), 1.45 if s > 0 else 1.15)
