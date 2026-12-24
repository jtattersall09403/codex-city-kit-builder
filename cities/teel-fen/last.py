"""The last figure: a woman of root who kneels by the pool. The heart of the place, twice: with a smooth oval for a face, and with hers.

She looks along +y, sits back on her heels, her hands open in her lap and before her. The body is one, so that only the head changes.
"""
import numpy as np

from hands import hand
from people import Figure, X
from stock import SKIN, STRAND, Body, V, mesh, tube, unit
from grown import spline  # noqa: E402,I001


def woman(face):
    F = Figure(400, 1.)
    F.mat = SKIN
    B, M = F.B, F.M
    B.fine = 1.7           # her bark is the closest of all
    # she sits on her heels: shins along the ground behind the knees
    hip = V(0, -.16, .36)
    F.torso(hip, V(.0, -.135, .535), V(.006, -.105, .735), V(.004, -.085, .905), .94, .74)
    for q in (-1, 1):
        B.ball((q*.075, -.075, .725), (.115, .10, .115), .05)          # breast, kept plain
        B.ball((q*.085, -.20, .33), (.20, .24, .22), .06)
        L = B.limb([(q*.085, -.13, .33), (q*.115, .06, .315), (q*.135, .26, .235), (q*.135, .345, .135)], [.105, .098, .076, .060], .05, n=8)
        S = B.limb([(q*.135, .335, .10), (q*.125, .16, .085), (q*.105, -.08, .075), (q*.085, -.29, .055)], [.062, .066, .052, .036], .035, n=8)
        B.limb([(q*.085, -.29, .055), (q*.075, -.42, .035), (q*.07, -.50, .005)], [.036, .034, .022], .03)
        F.runs += [[S], [L, F.trunk]]
    F.feet = [(V(-.13, .25, 0), X), (V(.13, .25, 0), X), (V(0, -.20, 0), X)]
    # one hand is held out, as if somebody were to put something in it; the other lies in her lap
    a = F.arm(-1, (-.235, -.02, .60), (-.155, .235, .575), (-.152, -.095, .845), .93, .05)
    b = F.arm(1, (.225, -.045, .575), (.085, .165, .415), (.152, -.095, .845), .93, .05)
    for q in (-1, 1):       # the slope from the neck to the shoulder, and the flesh before the arm
        B.limb([(q*.02, -.090, .950), (q*.085, -.097, .893), (q*.150, -.097, .846)], [.044, .050, .058], .06, n=6)
        B.limb([(q*.055, -.085, .770), (q*.148, -.092, .826)], [.085, .056], .05)
        del B.limbs[-2:]       # shape only: the bark there is the trunk's
    F.tail((.03, -.36, .22), (.18, -.62, .09), (.46, -.76, .055), (.74, -.62, .04), (.90, -.36, -.02), r=.080, root=(0, -.25, .30))
    neck, at, look = V(.004, -.085, .905), V(.010, -.020, 1.085), V(-.10, 1, -.30)
    P = F.head(at, look, .97, eyes=False, neck=neck, horns=0, jaw=.90) if not face else F.head(at, look, .97, neck=neck, horns=0, jaw=.90)
    if not face:
        # a smooth oval: the masses are there and nothing has been drawn on them yet
        f = unit(look)
        u = np.cross(unit(np.cross(f, V(0, 0, 1))), f)
        r = np.cross(f, u)
        B.ball(at+f*.060-u*.018, (.150, .235, .172), .075, np.stack([r, f, u], 1))
    f = unit(look)
    r = unit(np.cross(f, V(0, 0, 1)))
    u = np.cross(r, f)
    # two low horns that sweep back, and between them a mane of fine roots, as a woman's plumes
    for q in (-1, 1):
        c = P(q*.055, -.035, .052)
        tube(M, spline([c, c+(u*.34+r*q*.40-f*.6)*.050, c+(u*.26+r*q*.52-f*1.25)*.080, c+(u*.40+r*q*.42-f*1.70)*.105], 11), [.017, .014, .011, .008, .003], 8, STRAND, .95)
    g = np.random.default_rng(12)
    # three layers, the under one long and dark; every strand has its own bend, and a few have come loose
    for layer, (n, long, thick, tone) in enumerate(((17, .34, .0125, .62), (19, .29, .0105, .88), (13, .20, .0085, 1.08))):
        for i in range(n):
            q = 2*i/(n-1)-1+g.uniform(-.04, .04)
            c = P(q*.060, -.034-.028*abs(q)+.012*layer, .070+.003*layer-.052*q*q)
            L = long*(1-.20*abs(q))*g.uniform(.80, 1.12)
            o = .008*layer+g.uniform(-.002, .003)
            w, k = g.uniform(-.016, .016), g.uniform(-.010, .010)
            loose = .05*(g.random() < .14)
            Q = [c-u*.012, c-f*(.046+o)+u*(.010+.004*layer)+r*q*.012, c-f*(.090+o)-V(0, 0, L*.28)+r*(q*.024+w*.5), c-f*(.088+o+loose*.3)-V(0, 0, L*.62)+r*(q*.032+k), c-f*(.062+o+loose)-V(0, 0, L)+r*(q*.040+w)]
            tube(M, spline(Q, 10), [thick*.8, thick, thick*1.05, thick*.8, .002], 5, STRAND, g.uniform(.86, 1.12)*tone, turn=i*1.3)

    lo, hi = (-.42, -.95, -.12), (1.04, .62, 1.24)
    B.ball((.0, -.03, -.085), (.54, .74, .20), .07)          # hardly more than she covers, so no plate shows round her
    # the body and the head are meshed apart, the head finer
    cut = .955
    B.skin(M, .012, 3400, SKIN, 1., lo=lo, hi=hi, agg=5, keep=lambda c: (c[:, 2] > -.105) & (c[:, 2] <= cut))
    B.skin(M, .0055, 2900 if face else 1500, SKIN, 1., limbs=[Body(1).limb([P(0, -.02, .16), P(0, .06, -.22)], [.10, .10], n=2), F.trunk], lo=(-.14, -.17, cut-.02), hi=(.16, .25, 1.24), agg=4, keep=lambda c: c[:, 2] > cut-.012)
    hand(M, a.P[-1], V(.12, 1, .02), V(.15, -.05, 1), -1, size=.172, curl=.20, fan=.24, wrist=.024, sides=7, segs=4, seed=3)
    hand(M, b.P[-1], V(-.62, .72, -.12), V(.05, .12, 1), 1, size=.172, curl=.30, fan=.16, wrist=.024, sides=7, segs=4, seed=4)
    F.rootlets(7, .40, .62)          # thin, so that her legs are told from them
    B.weave(M, F.runs[:4]+[[F.trunk], [a], [b]], gap=.050, r=.0085, twist=1.5, col=.97, over=.30, seed=6, sides=5, step=.06)          # muscle, as roots would have it: fine and close
    if face:
        eyes(M, P, u, f, r)
    M.hull(np.array([(x, y, z) for x in (-.2, .2) for y in (-.36, .34) for z in (0, .42)]))
    M.hull(np.array([(x, y, z) for x in (-.15, .15) for y in (-.2, .0) for z in (.4, 1.18)]))
    return M


def eyes(M, P, u, f, r):
    """Lids half down, and the lines under them: tired, and kind."""
    for q in (-1, 1):
        c = P(q*.066, .070, .024)
        for h, k, s in ((.010, 1., .0052), (-.012, .92, .0040), (-.021, .75, .0032)):
            T = [c-f*.026*k+u*(h-.004)-r*q*.004, c-f*.008+u*(h+.0045)+r*q*.006, c+f*.012+u*(h+.002)+r*q*.003, c+f*.027*k+u*(h-.007)-r*q*.007]
            tube(M, T, [s*.6, s, s, s*.5], 3, SKIN, .92)


def pieces():
    return dict(Last=woman(False), LastFaced=woman(True))
