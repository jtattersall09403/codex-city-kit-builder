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
    F.size, F.rise, F.reach = .86, (.02, .10), .90
    B, M = F.B, F.M
    B.fine = 2.3           # her bark is the closest of all
    # she sits on her heels: shins along the ground behind the knees
    hip = V(0, -.16, .36)
    F.torso(hip, V(.0, -.135, .535), V(.006, -.105, .735), V(.004, -.085, .905), .94, .74)
    for q in (-1, 1):
        B.ball((q*.075, -.075, .725), (.115, .10, .115), .05)          # breast, kept plain
        B.ball((q*.085, -.20, .33), (.20, .24, .22), .06)
        L = B.limb([(q*.085, -.13, .33), (q*.115, .06, .315), (q*.135, .26, .235), (q*.135, .345, .135)], [.092, .084, .064, .050], .05, n=8)
        S = B.limb([(q*.135, .335, .10), (q*.125, .16, .085), (q*.105, -.08, .075), (q*.085, -.29, .055)], [.052, .056, .044, .030], .035, n=8)
        B.limb([(q*.085, -.29, .055), (q*.075, -.42, .035), (q*.07, -.50, .005)], [.036, .034, .022], .03)
        for limb, m, r, tw in ((L, 9, .024, .9), (S, 6, .017, .7)):          # the roots of thigh and shin, side by side as muscle lies
            for i in range(m):
                t, e = 2*np.pi*(i+F.g.uniform(-.2, .2))/m, limb.s[-1]
                B.sinew([limb.point(np.array(a*e), np.array(t+tw*a*q), .004*np.sin(a*3.1)) for a in (.0, .2, .45, .7, .96)], np.array((.6, 1.05, 1., .8, .5))*r*F.g.uniform(.85, 1.15), .006, 8)
    F.feet = [(V(-.13, .25, 0), X), (V(.13, .25, 0), X), (V(0, -.20, 0), X)]
    # one hand is held out, as if somebody were to put something in it; the other lies in her lap
    a = F.arm(-1, (-.235, -.02, .60), (-.155, .235, .575), (-.152, -.095, .845), .93, .05)
    b = F.arm(1, (.225, -.045, .575), (.085, .165, .415), (.152, -.095, .845), .93, .05)
    for q in (-1, 1):       # the slope from the neck to the shoulder, and the flesh before the arm
        B.limb([(q*.02, -.090, .950), (q*.085, -.097, .893), (q*.150, -.097, .846)], [.044, .050, .058], .06, n=6)
        B.limb([(q*.055, -.085, .770), (q*.148, -.092, .826)], [.085, .056], .05)
        del B.limbs[-2:]       # shape only: the bark there is the trunk's
    F.tail((.03, -.36, .22), (.18, -.62, .09), (.46, -.76, .055), (.74, -.62, .04), (.90, -.36, -.02), r=.068, root=(0, -.17, .30))
    neck, at, look = V(.004, -.085, .905), V(.010, -.020, 1.085), V(-.10, 1, -.30)
    P = F.head(at, look, .92, neck=neck, blank=not face, jaw=.56, brow=.72, horns=0, crest=0, spikes=0, seed=5, faces=1900 if face else 2200)
    if not face:
        # a smooth oval: her grower had not begun on it
        f = unit(look)
        u = np.cross(unit(np.cross(f, V(0, 0, 1))), f)
        r = r_ = np.cross(f, u)
        F.heads[-1][0].ball(at+f*.055-u*.016, (.145, .225, .168), .075, np.stack([r, f, u], 1))
        o, H = at+f*.055-u*.016, F.heads[-1][0]
        for i, (x, q, k) in enumerate(((-.030, .013, 0.), (-.050, .016, 2.), (-.012, .008, 4.))):          # the roots of the neck close round the back of it, as round a stone that they have grown about
            t = np.linspace(0, 2*np.pi, 25)
            y = x+.010*np.sin(t*2+k)+.006*np.sin(t*5+k)
            w = np.sqrt(1-(y/.1125)**2)[:, None]
            H.sinew(o+f*y[:, None]+(r*np.cos(t)[:, None]*.0725-u*np.sin(t)[:, None]*.084)*w, q*(1+.25*np.sin(t*3+k)), .006)
        H.fine, F.head_mat = 4.5, STRAND          # rubbed smooth: one straight grain from the crown to the chin, and one line drawn round it where a face would go
        t = np.linspace(-2.5, 2.5, 34)-np.pi/2
        y = .052+.004*np.sin(t*3)
        w = np.sqrt(1-(y/.1125)**2)[:, None]
        F.late.append(lambda M: H.lay(M, o+f*y[:, None]+(r_*np.cos(t)[:, None]*.0725+u*np.sin(t)[:, None]*.084)*w, .0042, .3, STRAND, .55, 5, .30, .3))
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
            Q = [c-u*.012, c-f*(.066+o)+u*(.018+.004*layer)+r*q*.012, c-f*(.118+o)-V(0, 0, L*.26)+r*(q*.024+w*.5), c-f*(.114+o+loose*.3)-V(0, 0, L*.62)+r*(q*.032+k), c-f*(.084+o+loose)-V(0, 0, L)+r*(q*.040+w)]
            tube(M, spline(Q, 10), [thick*.8, thick, thick*1.05, thick*.8, .002], 5, STRAND, g.uniform(.86, 1.12)*tone, turn=i*1.3)

    F.make(10500, .0072, roots=9, flare=.42, k=.006, wild=0.)
    hand(M, a.P[-1], V(.12, 1, .02), V(.15, -.05, 1), -1, size=.172, curl=.20, fan=.24, wrist=.024, sides=6, segs=4, seed=3, mat=STRAND)
    hand(M, b.P[-1], V(-.62, .72, -.12), V(.05, .12, 1), 1, size=.172, curl=.30, fan=.16, wrist=.024, sides=6, segs=4, seed=4, mat=STRAND)
    if face:
        eyes(M, P, u, f, r)
    M.hull(np.array([(x, y, z) for x in (-.2, .2) for y in (-.36, .34) for z in (0, .42)]))
    M.hull(np.array([(x, y, z) for x in (-.15, .15) for y in (-.2, .0) for z in (.4, 1.18)]))
    return M


def eyes(M, P, u, f, r):
    """Lids half down, and the lines under them: tired, and kind."""
    for q in (-1, 1):
        c = P(q*.056, .082, .016)
        for h, k, s in ((.010, 1., .0052), (-.012, .92, .0040), (-.021, .75, .0032)):
            T = [c-f*.026*k+u*(h-.004)-r*q*.004, c-f*.008+u*(h+.0045)+r*q*.006, c+f*.012+u*(h+.002)+r*q*.003, c+f*.027*k+u*(h-.007)-r*q*.007]
            tube(M, T, [s*.6, s, s, s*.5], 3, SKIN, .92)


def pieces():
    return dict(Last=woman(False), LastFaced=woman(True))
