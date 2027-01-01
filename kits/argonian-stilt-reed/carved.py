"""What was carved for the drowned town, cut as solids and brought to one sheet (lite/carving.py): a Roman's bust, a robed figure that has lost its head and arms, a stone front with a scallop in an arch.

    carved.bust(m, at, yaw); carved.figure(m, at, yaw, tall); carved.front(m, at, yaw, wide, high)

The sheet and its corners are made once, by `python kits/argonian-stilt-reed/carved.py` or by paint.py, into the city's draft/maps; CARVE=512 for a quick look."""
import math
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
if str(HERE.parents[1]/"kits/core") not in sys.path:
    sys.path[:0] = [str(HERE), str(HERE.parents[1]/"kits/core")]
from lite import carving as cv  # noqa: E402
from lite import sculpt as made  # noqa: E402
import stock  # noqa: E402

MAPS = Path(os.environ.get("SR_MAPS", HERE.parents[1]/"cities/show-stilt-reed/draft/maps"))
SHEET = "SrCarved"
stock.PAINT[SHEET], stock.SIZE[SHEET], stock.LOOKS[SHEET] = (None, None), 2048, dict(gloss=14, spec=.09, solid="stone")          # paint.py calls bake() for it
HEAD = "SrBust"          # the bust is looked at from two metres: a sheet of its own
stock.PAINT[HEAD], stock.SIZE[HEAD], stock.LOOKS[HEAD] = (None, None), 2048, dict(gloss=20, spec=.14, solid="stone")
N1, N2, N3 = cv.Noise(3, .05, 4, .55), cv.Noise(5, .30, 3), cv.Noise(7, .012, 2)
ease, mix = cv.ease, lambda a, b, t: np.asarray(a, "f4")+(np.asarray(b, "f4")-np.asarray(a, "f4"))*np.clip(t, 0, 1)[..., None]


def pleats(s, sharp=.55):
    """Cloth across its folds: round backs, narrow deep valleys between them. 0 in the valley, 1 on the back; s counts folds."""
    return np.abs(np.sin(math.pi*s))**sharp


def lapped(s, edge=.24, soft=.75):
    """Heavy cloth across its folds: each is a broad slope that ends in a sharp turned edge, and a deep cut under that edge. s counts folds, no two of one width; 0 in the cut, 1 on the edge."""
    s = s+.20*np.sin(s*2.3+.7)+.10*np.sin(s*5.1)
    f = s-np.floor(s)
    return np.where(f < edge, ease(f, 0, edge), np.clip(1-(f-edge)/(1-edge), 0, 1)**soft)


def worn(P, k):
    """Stone the water had: pits, a rough skin, a chip here and there."""
    a = N1(P)
    return -.0011*ease(a, .35, .9)-.0005*np.abs(N3(P))-.0022*ease(N1(P*.55+3.1), .78, 1.15)


def marble(base, green=.0, foot=0., deep=0.):
    """Old pale stone: grey in its hollows, rain's streaks down it, lichen on what looks up, weed from `foot` metres down."""
    def paint(P, k):
        sh, n = np.clip(k["shade"], 0, 1), k["n"]
        c = mix(np.array(base)*.60, np.array(base)*1.08, .5+.5*N2(P*2.))
        c = mix(c, (.30, .255, .17), .42*ease(N2(P*(3., 3., .6)+9.), .1, .9))
        c = mix(c, (.115, .098, .070), .88*(1-ease(sh, .28, .80)))
        c = mix(c, np.array(base)*1.28, .45*ease(k["edge"], .75, 1.25))
        c = mix(c, (.235, .215, .085), .42*ease(N1(P*.8+5)+.5*n[:, 2], .45, 1.5))
        c = c*(1-.35*ease(-k["fine"], .0010, .0032))[:, None]
        if deep:          # what is small in a room is read by its shadows: soot and damp lie in every cut
            c = c*(1-deep*.55*(1-ease(sh, .45, .92)))[:, None]
        if foot:
            c = mix(c, (.085, .100, .045), .72*ease(foot+.16*N2(P*3)-P[:, 2], -.05, .12)+green*ease(N2(P*2.3+2), .2, 1.))
        return c
    return paint


def antique(base, dark=None, lichen=.55):
    """Marble that lay in mud: warm grey, grey veins, brown stain in clouds, dirt black in each crease and pale on every ridge. lichen: how much of it in patches. dark(P): what else is in shadow, 0 to 1."""
    def paint(P, k):
        sh, b = np.clip(k["shade"], 0, 1), np.array(base)
        c = mix(b*.66, b*1.16, .5+.5*N2(P*1.7)+.22*N1(P*.8))
        c = mix(c, (.27, .20, .115), .62*ease(N2(P*(2.6, 2.6, 1.1)+9.)+.45*N1(P*1.4), .10, .95))
        for o, w in ((0., .030), (11., .018)):          # veins
            v = np.abs(N2(P*1.5+o+.30*N1(P*1.1)[:, None]))
            c = mix(c, (.17, .165, .155), .62*(1-ease(v, 0, w))*ease(N2(P*1.1+o+3), -.3, .4))
        q = 1-ease(sh, .46, .90)
        if dark:
            q = np.maximum(q, dark(P))
        c = mix(c, (.060, .046, .030), .86*q)
        c = mix(c, b*1.50, .50*ease(k["edge"], .80, 1.3)*(1-q))
        c = c*(1-.55*ease(-k["fine"], .0008, .0028))[:, None]
        c = mix(c, (.16, .135, .075), lichen*ease(N1(P*.62+5), .42, .95))          # lichen in patches
        return c*(.90+.16*N3(P))[:, None]
    return paint


def weedy(paint, foot=.20):
    """A paint with weed on it from `foot` metres down."""
    def f(P, k):
        return mix(paint(P, k), (.085, .100, .045), .72*ease(foot+.16*N2(P*3)-P[:, 2], -.05, .12)+.10*ease(N2(P*2.3+2), .2, 1.))
    return f


# ------------------------------------------------------------------ the bust
TURN = cv.turn(z=.30) @ cv.turn(x=-.04)
NECK = np.array([0, -.004, .405], "f4")          # the head's own zero


def _own(P):
    return (P-NECK) @ TURN.astype("f4")


def _skull(Q):
    s = Q.copy()
    s[:, 0] = np.abs(s[:, 0])
    B, R = cv.egg, cv.rod
    d = cv.join(B(Q, (0, .018, .172), (.076, .099, .083)), B(Q, (0, -.022, .122), (.0575, .067, .070)), k=.040)
    d = cv.join(d, B(Q, (0, -.0610, .074), (.037, .0335, .034)), k=.028)                                     # the mouth's own swell
    d = cv.join(d, B(Q, (0, -.0785, .0405), (.0200, .0150, .0135)), k=.018)                                # chin
    d = cv.join(d, cv.line(s, [(.0545, .010, .088), (.0490, -.012, .062), (.0180, -.066, .0390)], [.0120, .0115, .0120]), k=.022)          # jaw
    d = cv.join(d, B(s, (.0440, -.058, .1150), (.0165, .0170, .0120)), k=.030)                            # cheekbone
    d = cv.cut(d, B(s, (.0470, -.070, .0900), (.0035, .0090, .0150)), k=.030)                             # and the hollow under it
    d = cv.cut(d, B(s, (.0300, -.106, .1395), (.0210, .0275, .0135)), k=.019)                             # the eye's hollow
    d = cv.join(d, cv.line(s, [(.0050, -.0930, .1565), (.0270, -.0915, .1605), (.0520, -.0690, .1540)], [.0076, .0078, .0056]), k=.014)          # brow
    d = cv.join(d, B(s, (.0300, -.0745, .1380), (.0142, .0135, .0130)), k=.002)                            # eyeball
    d = cv.join(d, cv.line(s, [(.0145, -.0868, .1372), (.0225, -.0922, .1440), (.0340, -.0908, .1443), (.0475, -.0762, .1365)], [.0026, .0050, .0050, .0030]), k=.0008)
    d = cv.join(d, cv.line(s, [(.0155, -.0850, .1362), (.0250, -.0888, .1306), (.0355, -.0858, .1308), (.0455, -.0758, .1360)], [.0020, .0034, .0034, .0020]), k=.0012)
    d = cv.cut(d, cv.line(s, [(.0165, -.0880, .1480), (.0250, -.0925, .1512), (.0360, -.0895, .1510), (.0490, -.0750, .1430)], [.0012, .0020, .0020, .0014]), k=.002)          # the fold over the lid
    d = cv.cut(d, cv.line(s, [(.0190, -.0865, .1262), (.0290, -.0850, .1235), (.0400, -.0770, .1265)], [.0010, .0018, .0010]), k=.004)          # and the bag under it
    d = cv.cut(d, cv.line(s, [(.0052, -.1010, .1600), (.0068, -.1000, .1690)], [.0016, .0008]), k=.004)          # a frown
    d = cv.join(d, R(Q, (0, -.0830, .158), (0, -.0900, .106), .0090, .0145), k=.012)
    d = cv.join(d, cv.line(Q, [(0, -.0950, .157), (0, -.1070, .135), (0, -.1165, .1090)], [.0062, .0066, .0080]), k=.009)          # nose, a little hooked
    d = cv.join(d, B(s, (.0112, -.0985, .1035), (.0076, .0125, .0074)), k=.006)
    d = cv.cut(d, B(s, (.0058, -.1050, .0965), (.0042, .0066, .0040)), k=.002)                             # nostrils
    d = cv.cut(d, R(Q, (0, -.0985, .0940), (0, -.0970, .0865), .0024), k=.006)
    d = cv.join(d, cv.line(s, [(0, -.0965, .0812), (.0085, -.0960, .0828), (.0270, -.0780, .0765)], [.0070, .0080, .0028]), k=.004)          # lips
    d = cv.join(d, cv.line(s, [(0, -.0950, .0680), (.0110, -.0920, .0686), (.0255, -.0775, .0745)], [.0094, .0086, .0028]), k=.004)
    d = cv.cut(d, cv.line(s, [(0, -.1020, .0748), (.0120, -.0990, .0757), (.0265, -.0812, .0752)], [.0034, .0030, .0020]), k=.0014)
    d = cv.cut(d, R(Q, (-.012, -.0960, .0560), (.012, -.0960, .0560), .0070), k=.010)                       # under the lip
    d = cv.cut(d, cv.line(s, [(.0175, -.0985, .1020), (.0300, -.0890, .0860), (.0365, -.0770, .0690)], [.0034, .0040, .0024]), k=.006)          # from nose to mouth
    e = cv.cut(B(s, (.0785, .014, .128), (.0095, .0185, .0300)), B(s, (.0900, .009, .131), (.0085, .0115, .0200)), k=.006)          # ear
    e = cv.join(e, cv.line(s, [(.0800, .006, .140), (.0830, .016, .134), (.0810, .012, .118)], [.0028, .0030, .0036]), k=.004)
    return cv.join(d, e, k=.008)


def _line(a):
    """How low his hair comes at each way he could be looked at from: straight over the brow, before the ear, and down the nape."""
    a = np.abs(a)
    return .188+.006*np.cos(a*7)-ease(a, 1.02, 1.22)*.058+ease(a, 1.45, 1.60)*.028-ease(a, 1.75, 2.2)*.090


def _locks(Q):
    """His hair in overlapping locks, each a comma of strands combed from the crown: metres over his scalp, for points about his head."""
    C = np.array([0, .020, .150])
    v = Q-C
    c, s_ = math.cos(.42), math.sin(.42)          # the crown lies behind the top of his head
    v = np.stack([v[:, 0], v[:, 1]*c+v[:, 2]*s_, v[:, 2]*c-v[:, 1]*s_], 1)
    th, ph = np.arccos(np.clip(v[:, 2]/np.maximum(cv.length(v), 1e-6), -1, 1)), np.arctan2(v[:, 0], -v[:, 1])
    t, out = th*.095/.0255, np.full(len(Q), -.0060)
    for back in (2, 1, 0):          # a lock hangs over the two rows below its root
        row = np.floor(t)-back
        u = (t-row)/2.15          # 0 at its root to 1 at its tip
        n = np.maximum(5, np.rint(2*math.pi*np.sin(np.clip((row+1.)*.0255/.095, .1, 1.5))*.090/.0235))
        h = lambda k, i: np.abs(np.sin(row*12.9898+i*78.233+k*37.719)*43758.5453) % 1
        x = ph/(2*math.pi)*n+row*.5
        side = np.where(np.abs(ph) < .35, np.where(h(0, row) > .5, 1., -1.), -np.sign(ph))
        for o in (-1, 0, 1):
            i = np.floor(x)+o
            m = np.mod(i, n)
            bend = side*(.9+.8*h(1, m))
            w = x-i-.5-bend*(u*u-.3)-(h(2, m)-.5)*.35
            wide = .74*np.sqrt(np.clip(1-u, 0, 1))*(.55+.45*np.clip(u*5, 0, 1))+1e-3
            e = np.clip(1-(w/wide)**2, 0, 1)*(u > 0)*(u < 1)
            strand = np.abs(np.sin((w/wide*1.9+.3*u)*math.pi+h(3, m)*3))**.6
            z = np.where(e > 0, -.0045+.0016*(2-back)*.5+.0165*np.sqrt(e)*(.50+.50*np.sin(math.pi*np.clip(u*.9+.1, 0, 1)))+.0050*strand*np.sqrt(e)+.0022*h(4, m), -1)
            out = np.maximum(out, z)
    return out


def _toga(P):
    """The cloth on him: (metres it stands out, 0 to 1 where there is cloth, its count of folds). Gathers of a tunic about his neck; over them the toga, a few broad folds that fan out from his left shoulder and hang
    across the breast; a bundle of straight ones down from that shoulder."""
    x, z = P[:, 0], P[:, 2]
    wob = N2(P*1.5+4)
    r = np.hypot((x-.004)*.95, z-.372)
    a = np.arctan2(x-.004, .372-z)
    on = ease(r, .074, .080)*(1-ease(z, .352, .376))
    tunic = .006+.0085*lapped(a*4.6+.8*wob+r*9, .40)
    dx, dz = .150-x, .372-z          # from the shoulder where it is thrown over
    far = np.hypot(dx, dz)
    t = np.arctan2(dz, dx)-1.5*np.maximum(0, far-.05)*np.clip(1-far*1.2, 0, 1)          # each fold sags as it goes
    s = t*4.15+.30*wob+.15
    lip = ease(t, .24, .40)          # its upper edge: over this the tunic shows
    toga = .018+(.010+.034*ease(far, .03, .16))*lapped(s, .20)+.004*lapped(s*2.3+1.2*wob, .5)*ease(far, .05, .15)
    roll = .014*np.exp(-((t-.46)/.14)**2)*ease(far, .02, .10)          # and that edge is rolled
    h = np.where(x > .158, .030+.022*lapped((x-.158)*36+(z-.30)*3+.5*wob, .3), tunic*(1-lip)+(toga+roll)*lip)
    return h*on, on, s


def _bust(P):
    Q = _own(P)
    d = _skull(Q)
    hair = ease(Q[:, 2]-_line(np.arctan2(Q[:, 0], -Q[:, 1])), -.008, .008)*ease(Q[:, 2], .050, .075)
    d = d-.0050*hair-hair*np.where(d < .03, _locks(Q), 0)          # his curls stand out of the skull itself
    B, R = cv.egg, cv.rod
    neck = cv.join(R(P, (0, .022, .46), (0, .020, .335), .047, .055), R(P*(1, 1, 1), (.040, .012, .500), (.010, -.040, .360), .013), R(P, (-.040, .012, .500), (-.008, -.042, .360), .012), k=.03)
    neck = cv.join(neck, B(P, (.004, -.040, .435), (.010, .012, .014)), k=.02)
    d = cv.join(d, neck, k=.03)
    c = cv.join(B(P, (0, .022, .288), (.192, .085, .066)), B(P, (0, .000, .212), (.142, .100, .140)), k=.10)
    c = cv.join(c, R(P, (0, .022, .36), (0, .020, .29), .060, .085), k=.06)
    h, on, _ = _toga(P)
    c = c-h*(ease(-P[:, 1], -.060, -.01)*.7+.3)
    c = np.maximum(c, .118+.42*np.maximum(0, np.abs(P[:, 0])-.02)**1.5*2.2-P[:, 2])          # cut round below
    d = cv.join(d, c, k=.010)
    f = np.hypot(P[:, 0], P[:, 1]-.012)          # the turned foot
    prof = np.interp(P[:, 2], [0, .030, .034, .046, .058, .085, .100, .112, .124, .140], [.096, .096, .090, .080, .062, .046, .050, .066, .066, .050])
    return cv.join(d, np.maximum((f-prof)*.75, np.maximum(-P[:, 2], P[:, 2]-.150)), k=.006)


def _bustdark(P):
    """Where dirt lies thick on him: between his locks, under each fold."""
    Q = _own(P)
    hair = ease(Q[:, 2]-_line(np.arctan2(Q[:, 0], -Q[:, 1])), -.004, .003)*ease(Q[:, 2], .050, .075)
    _, on, s = _toga(P)
    q = Q.copy()
    q[:, 0] = np.abs(q[:, 0])
    eye = np.hypot(q[:, 0]-.0295, Q[:, 2]-.1380)+(Q[:, 1] > -.06)
    near = lambda pts, r: 1-ease(cv.line(q, pts, [r*.2]*len(pts)), r*.3, r)
    face = np.maximum.reduce([.97*(1-ease(eye, .0026, .0036)), .55*np.exp(-((eye-.0064)/.0010)**2),
                              .95*near([(.0150, -.0880, .1372), (.0228, -.0925, .1402), (.0340, -.0912, .1402), (.0470, -.0768, .1360)], .0022),
                              .70*near([(.0165, -.0880, .1480), (.0250, -.0925, .1512), (.0360, -.0895, .1510), (.0490, -.0750, .1430)], .0026),
                              .97*near([(0, -.1000, .0748), (.0120, -.0975, .0757), (.0270, -.0800, .0750)], .0030), .97*near([(.0052, -.1040, .0960), (.0066, -.1020, .0965)], .0042),
                              .62*near([(.0175, -.0985, .1020), (.0300, -.0890, .0860), (.0365, -.0770, .0690)], .0042), .45*near([(-.001, -.0960, .0560), (.0120, -.0940, .0565)], .0050),
                              .50*near([(.0052, -.1010, .1600), (.0068, -.1000, .1690)], .0026)])
    return np.maximum.reduce([face*(1-hair), hair*(1-ease(_locks(Q), .0005, .0125))*.96, on*(1-hair)*(1-ease(lapped(s, .20), .0, .30))*.75])


def _bustfine(P, k):
    Q = _own(P)
    a = np.arctan2(Q[:, 0], -Q[:, 1])
    hair = ease(Q[:, 2]-_line(a), -.004, .003)*ease(Q[:, 2], .050, .075)
    f = hair*.45*_locks(Q)
    _, on, s = _toga(P)
    f = f+on*(1-hair)*(P[:, 2] > .125)*(.0010*np.sin(s*math.pi*5+2.6*N2(P*3))+.0006*N1(P*.7))
    s_ = Q.copy()
    s_[:, 0] = np.abs(s_[:, 0])
    eye = np.hypot(s_[:, 0]-.0300, Q[:, 2]-.1385)*(Q[:, 1] < -.06)+(Q[:, 1] >= -.06)
    f = f-.0018*np.exp(-((eye-.0064)/.0012)**2)-.0055*ease(-eye, -.0038, -.0020)          # the iris cut, and its light
    brow = np.exp(-((Q[:, 2]-.1605+np.maximum(0, s_[:, 0]-.026)*.25)/.0028)**2)*(Q[:, 1] < -.055)*ease(s_[:, 0], .007, .012)*(1-ease(s_[:, 0], .044, .052))
    f = f+brow*.0009
    f = f-.0013*(Q[:, 1] < -.05)*np.exp(-((((Q[:, 2]-.172-.003*np.cos(a*3)) % .0085)-.0042)/.0009)**2)*(Q[:, 2] > .168)*(Q[:, 2] < .186)*(1-hair)          # his forehead's lines
    return f+worn(P, k)*.9-.0014*ease(N3(P*2.6+7.), .55, .9)*ease(N2(P*2.+1.), -.5, .6)          # pits, small, close where the water stood


# ------------------------------------------------------------------ the figure, 1.52 m without its head
def _figbody(P):
    """A young man's body and his legs under the cloth, his weight on one of them."""
    B, R, L = cv.egg, cv.rod, cv.line
    hip = .030*np.sin(P[:, 2]*2.1+.4)
    Q = P-np.stack([hip, 0*hip, 0*hip], 1)
    s = Q.copy()
    s[:, 0] = np.abs(s[:, 0])
    d = cv.join(B(Q, (0, .010, 1.235), (.158, .100, .160)), B(Q, (0, .006, 1.04), (.122, .090, .170)), B(Q, (0, .012, .86), (.160, .118, .150)), k=.07)
    d = cv.join(d, B(s, (.105, .030, 1.215), (.064, .070, .125)), k=.05)                 # the back's wings
    d = cv.join(d, B(Q, (0, .016, 1.350), (.185, .070, .050)), k=.06)
    d = cv.join(d, B(s, (.196, .012, 1.318), (.060, .062, .076)), k=.030)                 # shoulders
    d = cv.join(d, B(s, (.073, -.066, 1.272), (.084, .046, .056)), k=.016)                 # breast, its lower edge plain
    d = cv.join(d, L(s, [(.012, -.068, 1.372), (.085, -.056, 1.378), (.165, -.010, 1.396)], [.010, .009, .010]), k=.018)
    d = cv.join(d, *[B(s, (.034, -.082, z), (.034, .016, .032)) for z in (1.170, 1.108, 1.046)], k=.024)          # the belly's three pairs
    d = cv.join(d, B(s, (.118, -.012, 1.005), (.040, .070, .055)), k=.022)
    d = cv.cut(d, R(Q, (0, -.112, 1.315), (0, -.112, .955), .0065), k=.020)
    d = cv.cut(d, L(s, [(.012, -.118, 1.205), (.055, -.110, 1.165), (.098, -.085, 1.090)], [.006, .007, .006]), k=.018)          # the arch of his ribs
    d = cv.cut(d, B(Q, (0, -.100, 1.018), (.007, .014, .009)), k=.006)
    d = cv.join(d, B(s, (.078, -.112, 1.258), (.0060, .0050, .0060)), k=.004)
    d = cv.cut(d, R(Q, (0, .118, 1.340), (0, .108, .960), .010), k=.040)                  # his spine
    d = cv.join(d, B(s, (.080, .088, 1.290), (.050, .022, .065)), k=.030)
    d = cv.join(d, R(Q, (0, .014, 1.34), (.004, .006, 1.500), .064, .050), k=.045)
    d = cv.join(d, R(Q, (-.075, .012, .86), (-.085, .012, .05), .108, .090), R(Q, (.070, -.012, .86), (.088, -.075, .50), .106, .082), R(Q, (.088, -.075, .50), (.095, .018, .05), .082, .078), k=.09)
    d = cv.join(d, R(Q, (.212, .012, 1.320), (.262, .004, 1.165), .050, .044), k=.03)          # an arm gone below the shoulder
    d = cv.join(d, R(Q, (-.212, .012, 1.320), (-.256, .010, 1.070), .050, .042), R(Q, (-.256, .010, 1.070), (-.208, -.150, 1.000), .043, .036), k=.03)
    return d, Q


def _figcloth(Q):
    """(metres the cloth stands out from him, where it is, its count of folds, its roll): a mantle round his hips in one heavy roll, broad folds swung across from the far hip to the knee, and straight ones to the ground."""
    x, y, z = Q.T
    a = np.arctan2(x, -y)
    wob = N2(Q*.9)
    u = z-.905+x*.30-.030*np.cos(a)          # the roll's middle
    roll = np.exp(-np.abs(u/.052)**3)
    s1 = u*19+a*1.1+.5*wob
    below = ease(-u, .015, .045)
    c, e = x+.19, 1.02-z          # from where the roll is held at his right hip
    far = np.hypot(c, e)
    s2 = (np.arctan2(e, c)+.55*np.clip(far, 0, .6))*4.3+.45*wob
    swing = ease(z+.40*x+.05*wob, .40, .43)*(1-ease(np.abs(a), 1.7, 2.2))
    s3 = a*2.35+.35*np.sin(z*2.6+a*2)+.35*wob
    knee = np.exp(-((x-.085)**2+(z-.54)**2)/.085**2)*(y < 0)
    low = (.022+.050*ease(1-z, .1, .8))*lapped(s3, .26)
    across = .030+(.012+.040*ease(far, .05, .30))*lapped(s2, .22)
    h = np.maximum(roll*(.040+.030*lapped(s1, .35)), below*((across*swing+low*(1-swing))*(1-.70*knee)+.010))
    return h, np.maximum(roll, below), np.where(roll > .5, s1, np.where(swing > .5, s2, s3)), roll


def _figure(P):
    d, Q = _figbody(P)
    d = d-_figcloth(Q)[0]*(1-ease(np.abs(Q[:, 0]), .215, .235)*ease(Q[:, 2], .98, 1.02))
    x, y, z = Q.T
    d = cv.join(d, cv.line(Q, [(-.190, -.145, 1.00), (-.198, -.150, .80), (-.190, -.140, .62), (-.205, -.120, .47)], [.036, .036, .044, .034])-.018*lapped(Q[:, 0]*26+Q[:, 1]*18, .3), k=.012)          # the mantle's end over his arm
    top = 1.470+.030*N2(P*2.6)+.16*x          # where the neck broke
    d = np.maximum(d, (z-top)*.85)
    d = np.maximum(d, -cv.egg(Q, (.285, -.02, 1.110), (.060, .080, .060))+.008*N1(P*.6))
    d = np.maximum(d, .062-z)
    base = cv.box(P, (.005, -.005, .035), (.52, .44, .085), .012)+.007*N1(P*.45)*ease(np.abs(P[:, 0])+np.abs(P[:, 1]), .30, .44)
    return cv.join(d, base, k=.012)


def _figfine(P, k):
    _, Q = _figbody(P)
    _, on, s, roll = _figcloth(Q)
    return on*(.0022*np.sin(s*math.pi*5+2.4*N2(Q*3))+.0010*N1(P*.8))+worn(P, k)*1.9


def _figdark(P):
    _, Q = _figbody(P)
    _, on, s, roll = _figcloth(Q)
    return on*(1-ease(lapped(s, .24), 0, .30))*.80


# ------------------------------------------------------------------ the stone front: .80 wide, .84 high, its back at y = .06
def _relief(x, z):
    """Height in metres of the carving over its slab, which is .80 wide about x = 0 and .84 high."""
    X = np.abs(x)
    h = np.zeros_like(x)
    edge = np.minimum(.40-X, np.minimum(z-.10, .745-z))
    h = h-.016*ease(edge, .060, .064)+.007*np.exp(-((edge-.050)/.008)**2)-.006*np.exp(-((edge-.036)/.004)**2)          # the sunk field and the bead round it
    step = np.maximum(ease(.098-z, 0, .006)*.016+ease(.055-z, 0, .004)*.010, ease(z-.748, 0, .006)*.010+ease(z-.790, 0, .006)*.014)          # foot and cap mouldings
    h = np.where((z < .098) | (z > .748), step, h)
    egg = (z > .752)*(z < .790)*(.006*np.abs(np.cos(x*math.pi/.050))**.5-.004)
    h = h+egg
    # an arch on two small columns
    r = np.hypot(x, np.maximum(0, z-.405))
    arch = np.where(z > .405, np.abs(r-.222), np.abs(X-.222))*(z > .165)+9*(z <= .165)
    h = h+np.where(arch < .030, .014*np.sqrt(np.clip(1-(arch/.030)**2, 0, 1))+.004, 0)*(X < .26)
    h = h-.004*np.exp(-((arch-.009)/.003)**2)
    cap = (np.abs(X-.222) < .042)*((np.abs(z-.405) < .020)+(np.abs(z-.180) < .018))
    h = np.where(cap > 0, .018-.006*(np.abs(np.abs(z-.293)-.1125) < .006), h)
    # the scallop in it, its hinge down
    dx, dz = x, z-.235
    b = np.arctan2(dx, dz)
    q = np.hypot(dx, dz)
    R = .245*(1-.16*(np.abs(b)/1.35)**2)*(1+.022*np.cos(b*18))
    on = (np.abs(b) < 1.32)*(q < R)
    t = np.clip(q/np.maximum(R, 1e-3), 0, 1)
    dome = .036*np.sin(math.pi*np.clip(t*.80+.10, 0, 1))**.8*(1-.25*b*b)
    rib = .0085*(np.abs(np.cos(b*9))**.7-.5)*ease(t, .08, .35)
    ring = -.0025*np.exp(-((t*7 % 1-.5)/.10)**2)*ease(t, .4, .6)
    h = np.where(on & (arch > .030), np.maximum(h, -.012+dome+rib+ring), h)
    ear = (np.abs(dz+.012) < .022)*(np.abs(dx) < .070-.5*np.abs(dz+.012))
    h = np.where(ear, .010+.003*np.cos(dx*220), h)
    # waves under it, rosettes in the corners
    w = (z > .172)*(z < .222)*(X < .190)
    h = np.where(w & ~ear, -.010+.010*np.abs(np.sin(x*38+np.sin(z*60)*.9)), h)
    for cx in (.262,):
        rx, rz = X-cx, z-.640
        q, b = np.hypot(rx, rz), np.arctan2(rz, rx)
        petal = .016*np.sqrt(np.clip(1-(q/(.047*(.74+.26*np.abs(np.cos(b*2.5)))))**2, 0, 1))*(.6+.4*np.abs(np.cos(b*2.5)))
        h = np.maximum(h, np.where(q < .047, -.016+.026*(petal > 0)*petal/.016, h))
        h = np.maximum(h, np.where(q < .012, .012, h))
    for k in range(3):          # leaves that climb in the corner beside it
        cx, cz, t_ = ((.125, .690, .25), (.318, .520, 1.45), (.318, .320, 1.70))[k]
        c, s = math.cos(t_), math.sin(t_)
        u, v = (X-cx)*c+(z-cz)*s, -(X-cx)*s+(z-cz)*c
        e = (u/.062)**2+(v/.020)**2
        h = np.maximum(h, np.where(e < 1, -.016+.020*np.sqrt(np.clip(1-e, 0, 1))-.005*np.exp(-(v/.0025)**2)+.002*np.sin(u*240-np.abs(v)*260), h))
    return h


def _front(P):
    h = np.clip(_relief(P[:, 0], P[:, 2]), -.02, .04)
    return np.maximum(cv.box(P, (0, .035, .42), (.80, .05, .84), .004), -1)*0+np.maximum(np.maximum(np.abs(P[:, 0])-.398, np.maximum(-P[:, 2], P[:, 2]-.84)), np.maximum(.010-h*.9-P[:, 1]-.0, P[:, 1]-.06)*.55)


BUST = [cv.Piece("bust", _bust, (-.24, -.16, 0), (.24, .17, .70), tris=5900, grid=.0019, calm=3, fine=_bustfine, colour=antique((.52, .48, .40), _bustdark, .12), cell=(0, 0, 1., 1.))]
PIECES = [cv.Piece("figure", _figure, (-.34, -.30, 0), (.34, .24, 1.56), tris=5600, grid=.0052, calm=3, fine=_figfine, colour=weedy(antique((.42, .39, .31), _figdark)), cell=(.5, 0, .5, 1.)),
          cv.Piece("front", _front, (-.41, -.05, -.005), (.41, .065, .845), tris=2200, fine=lambda P, k: worn(P, k)*1.3, colour=marble((.46, .42, .33), .0, .12), open_="back", grid=.0042, cell=(0, .56, .5, .44))]


def bake(size=None, only=None, sheet=SHEET, *, reuse=False):
    """Room checks and the painter can request the same carving on a cold checkout."""
    import fcntl
    MAPS.mkdir(parents=True, exist_ok=True)
    with (MAPS/f".{sheet}.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if reuse and all((MAPS/f"{sheet}{ext}").is_file() for ext in (".npz", "_d.png", "_n.png", ".png")):
            return
        _bake(size, only, sheet)


def _bake(size, only, sheet):
    """One sheet into MAPS: its .npz and the pictures as field.save names them. SrCarved holds the figure and the front, SrBust the bust alone."""
    from PIL import Image
    cv.bake(MAPS/sheet, [p for p in (BUST if sheet == HEAD else PIECES) if not only or p.name in only], size)
    for k, o in (("d", "_d.png"), ("n", "_n.png"), ("d", ".png")):
        im = Image.open(MAPS/f"{sheet}_{k}.jpg")
        im.convert("RGBA").save(MAPS/f"{sheet}{o}")
    for k in "dn":
        (MAPS/f"{sheet}_{k}.jpg").unlink()


def _lay(m, name, at, yaw, tall, col, solid=None, sheet=SHEET, **k):
    bake(sheet=sheet, reuse=True)
    made.place(m, str(MAPS), sheet, name, sheet, at, yaw, tall, col=col, solid=False, **k)
    if solid:
        m.solid((at[0], at[1], at[2]+solid[2]/2), solid, yaw)
    return m


def bust(m, at=(0, 0, 0), yaw=0., tall=.67, col=1.):
    return _lay(m, "bust", at, yaw, tall, col, sheet=HEAD)


def figure(m, at=(0, 0, 0), yaw=0., tall=1.50, col=1.):
    return _lay(m, "figure", at, yaw, tall, col, (.34*tall, .28*tall, tall))


def front(m, at=(0, 0, 0), yaw=0., wide=.80, high=.84, col=1.):
    return _lay(m, "front", at, yaw, high, col, wide=wide/.80*(.84/high))


def roped(tall=1.50, col=1., turns=2):
    """The robed figure as a hall keeps it, a mooring rope thrown over its shoulder and round its waist. z = 0 its foot."""
    from scipy.spatial import ConvexHull
    from stock import REED, Mesh, craft
    m = figure(Mesh(), tall=tall, col=col)
    P = np.concatenate([np.asarray(t[0]).reshape(-1, 3) for L in m.parts.values() for t in L])

    def out(a, w, off):                       # the stone's hull at height w, where a ray that way leaves it: a tight rope spans the hollows
        b = P[np.abs(P[:, 2]-w) < .045*tall][:, :2]
        d = np.array([math.cos(a), math.sin(a)])
        h = b[ConvexHull(b).vertices]
        c = P[:, :2].mean(0)
        e = np.roll(h, -1, 0)-h
        n = np.stack([e[:, 1], -e[:, 0]], 1)
        k = n @ d
        return c, d, (((h-c)*n).sum(1)[k > 1e-9]/k[k > 1e-9]).min()+off

    def round_(z0, z1, n, off=.011, tip=.05, drop=0.):     # drawn tight about the stone, its end let hang down it
        A = np.linspace(-2.2, -2.2+math.tau*n, 12*n+1)
        Z = np.linspace(z0, z1, len(A))+tip*tall*np.cos(A-.6)
        R = [out(a, w, off) for a, w in zip(A, Z)]
        r = np.array([k[2] for k in R])
        r = np.maximum(r, np.convolve(np.pad(r, 1, mode="edge"), (.25, .5, .25), "valid"))
        q = [np.array([*(k[0]+k[1]*v), w]) for k, v, w in zip(R, r, Z)]
        for i in range(1, 5 if drop else 0):
            w = Z[-1]-drop*i/4
            c, d, v = out(A[-1]+.05*i, w, off+.012*(i == 1))
            q.append(np.array([*(c+d*v), w]))
        return q
    craft.rope(m, round_(.575*tall, .625*tall, turns, drop=.26*tall), .012, REED, sides=5, tail=False, col=(.86, .74, .54))
    craft.rope(m, round_(.84*tall, .85*tall, 1), .012, REED, sides=5, tail=False, col=(.80, .68, .50))
    return m


if __name__ == "__main__":
    for k in (SHEET, HEAD):
        if k in sys.argv or len(sys.argv) < 2:
            bake(sheet=k)
