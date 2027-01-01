"""What is carved once and laid many times: the leviathan's skull, its jaw and a joint of its back, and the riders' six faces. Written as solids for lite/carving.py; made once into made/.

    python kits/woven-reed/carve.py beast          # or faces; CARVE=512 before it for a quick look. A minute each, with Blender's Python module (pip install bpy)

Laid by bones.py (skull, spine) and things.py (the faces), through lite/sculpt.place. Metres; +y is the way a beast looks, -y the way a face looks."""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1]/"kits"/"core")]
from lite import carving as cv  # noqa: E402

L = 2.6                                       # the skull as it is carved
lin = lambda *c: np.where(np.asarray(c)/255 <= .04045, np.asarray(c)/255/12.92, ((np.asarray(c)/255+.055)/1.055)**2.4).astype("f4")


def mix(a, b, t): return a*(1-t[..., None])+b*t[..., None]


def curve(X, Y):
    """A smooth line through points that never overshoots."""
    from scipy.interpolate import PchipInterpolator
    f = PchipInterpolator(X, Y, extrapolate=False)
    T = np.linspace(X[0], X[-1], 400)
    V = f(T)
    return lambda q: np.interp(q, T, V).astype("f4")


# ------------------------------------------------------------------------------------------------ the beast
WIDE = curve(np.array([0, .10, .20, .30, .38, .47, .58, .68, .76, .83, .90, .96, 1.])*L, np.array([.20, .285, .318, .305, .270, .215, .170, .150, .136, .112, .132, .112, .03])*L)
HIGH = curve(np.array([0, .10, .20, .30, .36, .44, .55, .68, .80, .90, .96, 1.])*L, np.array([.17, .205, .225, .232, .225, .175, .135, .112, .096, .108, .085, .02])*L)
EDGE = curve(np.array([0, .30, .42, .55, .66, .76, .83, .90, 1.])*L, np.array([.060, .030, -.008, -.022, -.004, .014, .022, -.006, .016])*L)          # the wave of its upper jaw


def _teeth(y0, y1, n, at, seed, long, down=True):
    """(root, tip, thickness) for one side; the biggest stand where the jaw swells."""
    g = np.random.default_rng(seed)
    out = []
    for i in range(n):
        y = y0+(y1-y0)*(i+g.uniform(-.16, .16))/(n-1)
        q = y/L
        k = long*(.55+.75*math.exp(-((q-.90)/.045)**2)+.60*math.exp(-((q-.56)/.07)**2)+.15*g.random())*(1. if g.random() > .10 else .62)
        r = np.array(at(y), float)
        o = np.array([.16, -.10+.25*(q > .93), -1. if down else 1.])*k
        out.append((r, r+o*.55+[.02*k, 0, 0], r+o, .0155*L*(.62+.48*k/long)))
    return out


UP = _teeth(.36*L, .972*L, 16, lambda y: (float(WIDE(y))*.91, y, float(EDGE(y))+.012*L), 3, .074*L)
LOW = _teeth(.38*L, .955*L, 14, lambda y: (float(WIDE(y))*.80, y, .075*L), 5, .072*L, False)


def _tooth(Q, lot):
    d = None
    for a, b, c, r in lot:
        near = np.abs(Q[..., 1]-a[1]) < .16
        e = np.full(Q.shape[:-1], .15, "f4")
        if near.any():
            q = Q[near]
            e[near] = np.minimum(cv.line(q, [a, b, c], [r, r*.72, r*.10]), cv.egg(q, a, (r*1.75, r*1.9, r*1.5)))
        d = e if d is None else np.minimum(d, e)
    return d


def cranium(P):
    Q = P.copy()
    Q[..., 0] = np.abs(Q[..., 0])
    x, y, z = Q[..., 0], Q[..., 1], Q[..., 2]
    W, H, E = WIDE(y), HIGH(y), EDGE(y)
    top = H*(1-.10*np.exp(-(x/(.10*L))**2)*(y < .45*L))
    a, b = x/W, np.maximum(z-E, 0)/np.maximum(top-E, .02)
    p = 2.5
    body = ((a**p+b**p)**(1/p)-1)*np.minimum(W, H)*.72
    body = np.maximum(body, E-z)
    body = np.maximum(body, np.maximum(-y+.01, y-L*.998))
    c = lambda *v: np.array(v, "f4")*L
    brow = cv.line(Q, [c(.165, .46, .165), c(.215, .385, .232), c(.235, .30, .252), c(.215, .22, .232)], [.016*L, .032*L, .036*L, .022*L])
    nose = cv.line(Q, [c(.055, .46, .165), c(.050, .62, .125), c(.046, .78, .098)], [.020*L, .018*L, .014*L])
    lip = cv.egg(Q, c(.050, .915, .092), c(.060, .050, .030))
    cheek = cv.line(Q, [c(.225, .46, .035), c(.300, .30, .050), c(.325, .12, .060), c(.300, .02, .035)], [.022*L, .030*L, .034*L, .036*L])
    back = cv.line(Q, [c(0, .045, .185), c(.12, .060, .200), c(.215, .060, .175), c(.285, .060, .085)], [.034*L, .030*L, .027*L, .030*L])
    horn = cv.line(Q, [c(.185, .215, .215), c(.245, .150, .262), c(.325, .070, .318), c(.385, .020, .408), c(.395, .045, .500), c(.365, .105, .565)], [.050*L, .046*L, .038*L, .028*L, .017*L, .004*L])
    f = cv.join(body, brow, nose, lip, cheek, back, k=.05)
    f = cv.join(f, horn, k=.045)
    inn = cv.egg(Q, c(0, .20, .085), c(.205, .33, .112))                       # hollow: a player sees in at the eye and out at the back
    throat = cv.egg(Q, c(0, .58, -.005), c(.105, .36, .062))
    eye = cv.egg(Q, c(.225, .375, .165), c(.100, .078, .074), cv.turn(0, .5, -.35))
    fore = cv.egg(Q, c(.175, .535, .085), c(.085, .080, .044), cv.turn(0, .35, -.25))
    side = cv.egg(Q, c(.300, .205, .125), c(.100, .076, .060), cv.turn(0, .2, 0))
    crown = cv.egg(Q, c(.120, .125, .240), c(.050, .052, .085))
    nostril = cv.egg(Q, c(.036, .905, .125), c(.019, .032, .050))
    f = cv.cut(f, inn, throat, k=.03)
    f = cv.cut(f, eye, fore, side, crown, nostril, k=.022)
    under = cv.line(Q, [c(.190, .455, .085), c(.262, .400, .108), c(.292, .325, .118), c(.300, .270, .150)], [.018*L, .020*L, .020*L, .016*L])          # the bar under the eye
    f = cv.join(f, under, k=.03)
    return np.minimum(f, _tooth(Q, UP)).astype("f4")


RAMUS = [(.300, .03, .075), (.322, .16, .035), (.285, .32, .030), (.205, .48, .035), (.150, .66, .035), (.118, .82, .035), (.100, .91, .030), (.045, .972, .026), (0, .985, .024)]


def mandible(P):
    Q = P.copy()
    Q[..., 0] = np.abs(Q[..., 0])
    S = Q*np.array([1.25, 1, .62], "f4")
    K = [np.array(q)*L*(1.25, 1, .62) for q in RAMUS]
    f = cv.line(S, K, [v*L for v in (.040, .062, .064, .056, .049, .046, .047, .044, .040)])
    c = lambda *v: np.array(v, "f4")*L
    peak = cv.line(Q, [c(.300, .26, .055), c(.292, .22, .135)], [.034*L, .012*L])
    f = cv.join(f, peak, k=.05)
    f = cv.cut(f, cv.egg(Q, c(.305, .285, .035), c(.090, .060, .020)), cv.egg(Q, c(.330, .085, .090), c(.050, .030, .030)), k=.02)
    return np.minimum(f, _tooth(Q, LOW)).astype("f4")


def joint(P):
    """One bone of its back, .62 along y: a waisted drum with cupped ends, a tall spur and two wings."""
    Q = P.copy()
    Q[..., 0] = np.abs(Q[..., 0])
    y = Q[..., 1]
    r = np.hypot(Q[..., 0], Q[..., 2]*1.08)
    f = np.maximum(r-(.205+.085*np.abs(y/.28)**2.4), np.abs(y)-.275)*.85
    f = cv.cut(f, cv.egg(Q, (0, .33, 0), (.19, .11, .18)), cv.egg(Q, (0, -.33, 0), (.19, .11, .18)), k=.02)
    flat = lambda A, K, R, w: cv.line((Q @ A)*np.array([1, w, 1], "f4"), [np.array(k) @ A*(1, w, 1) for k in K], R)
    I = np.eye(3, dtype="f4")
    spur = cv.line(Q*np.array([1.9, .8, 1], "f4"), [np.array(k)*(1.9, .8, 1) for k in ((0, .02, .18), (0, -.06, .45), (0, -.17, .78), (0, -.21, .90))], [.115, .085, .062, .030])
    wing = flat(I, ((.16, 0, .05), (.42, -.05, .10), (.68, -.14, .05)), (.105, .070, .032), .75)
    facet = cv.egg(Q, (.14, .24, .24), (.07, .12, .06))
    return cv.join(f, spur, wing, facet, k=.07).astype("f4")


N1, N2, N3, N4, N5 = (cv.Noise(s, z, o) for s, z, o in ((1, .55, 3), (2, .16, 3), (3, .045, 2), (4, .30, 4), (5, .012, 2)))


def _crack(P, size, seed, thin):
    """Lines that wander over a face: where a slow noise goes through nought, and only in some places."""
    a = cv.Noise(seed, size, 3, .55)(P*np.array([1.5, .55, 1.3], "f4"))
    return cv.ease(1-np.abs(a)/thin, 0, 1)*cv.ease(cv.Noise(seed+50, size*1.6)(P), -.05, .35)


SEAMS = (.255, .345, .455, .600, .775, .865)


def _seam(P):
    """Where the bones of a skull have grown together: a fine line that doubles back on itself."""
    x, y = np.abs(P[..., 0]), P[..., 1]
    w = .020*np.sin(x*95+3*np.sin(x*31))+.010*np.sin(x*210)
    d = np.min([np.abs(y-s*L+w+.25*(x-.2)*(1 if i % 2 else -1)) for i, s in enumerate(SEAMS)], 0)
    mid = np.abs(P[..., 0]+.010*np.sin(y*70+2*np.sin(y*23))+.006*np.sin(y*170))
    return np.maximum(cv.ease(1-d/.010, 0, 1), cv.ease(1-mid/.009, 0, 1)*(P[..., 2] > .06*L))


def _enamel(P, lot, z):
    Q = P.copy()
    Q[..., 0] = np.abs(Q[..., 0])
    return cv.ease(-_tooth(Q, lot), -.006, .004)*(cv.ease(z-P[..., 2], -.01, .02) if lot is UP else cv.ease(P[..., 2]-z, -.01, .02))


def _pitted(P, skull): return cv.ease(N1(P)+.5*N2(P), 0, .6)*(cv.ease(P[..., 1], .42*L, .60*L) if skull else .35)


def bone_fine(teeth=None, seam=True, size=.55):
    def fine(P, k):
        leaf = N4(P*np.array([1, .45, 1], "f4"))
        d = .0022*N2(P)+.0016*N3(P*np.array([1, .3, 1], "f4"))+.0006*N5(P*np.array([1, .2, 1], "f4"))
        d += .0022*(cv.ease(leaf, .10, .15)+cv.ease(leaf, .48, .53)+cv.ease(-leaf, .34, .40))                         # thin leaves that have flaked off
        d -= .007*_crack(P, size, 21, .035)+.004*_crack(P, size*.45, 22, .05)
        pit, _ = k["pits"]
        d -= .0042*cv.ease(pit, .35, .95)*_pitted(P, seam)                                                        # the pitted face every old crocodile has
        if seam: d -= .0085*_seam(P)
        if teeth is not None:
            q, z = teeth
            e = _enamel(P, q, z(P[..., 1]))
            d = d*(1-.85*e)
        return d.astype("f4")
    return fine


PALE, WARM, BROWN, EARTH, GREEN, TOOTH = lin(208, 197, 168), lin(176, 155, 116), lin(112, 82, 50), lin(52, 38, 25), lin(84, 88, 48), lin(214, 190, 138)


def bone_colour(teeth=None, seam=True, size=.55):
    def colour(P, k):
        s = k["shade"]
        c = mix(np.broadcast_to(PALE, P.shape), WARM, cv.ease(N1(P)+.5*N2(P), -.5, .7))
        c = mix(c, BROWN, .85*cv.ease(.62-s, 0, .42))
        c = mix(c, EARTH, .96*cv.ease(.46-s, 0, .28))
        c = mix(c, BROWN, .55*cv.ease(N4(P*.8)-.15, 0, .6))
        c = mix(c, GREEN, .50*cv.ease(k["up"], .1, .9)*cv.ease(N1(P*1.3+4)+.6*N2(P), .15, .9))
        c = mix(c, EARTH, .55*np.maximum(_crack(P, size, 21, .035), .8*_crack(P, size*.45, 22, .05)))
        if seam: c = mix(c, EARTH, .78*_seam(P))
        pit, _ = k["pits"]
        c = mix(c, EARTH, .30*cv.ease(pit, .45, 1.)*_pitted(P, seam))
        c = c*(1+.30*np.clip(k["edge"]-.75, 0, .6))[..., None]*(1+.10*N5(P))[..., None]
        if teeth is not None:
            q, z = teeth
            e = _enamel(P, q, z(P[..., 1]))
            tip = np.clip(np.abs(P[..., 2]-z(P[..., 1]))/(.07*L), 0, 1)
            c = mix(c, mix(mix(np.broadcast_to(BROWN, P.shape)*.8, TOOTH, cv.ease(tip, .02, .5)), BROWN, .4*cv.ease(N3(P*np.array([1, 1, .15], "f4")), .2, .8)), e)
        return c*.92
    return colour


def little(P):
    """The whole skull with its jaw nearly shut, for a wall or a post."""
    c, k = math.cos(-.10), math.sin(-.10)
    q = P+np.array([0, 0, .085*L], "f4")
    J = np.stack([q[..., 0], q[..., 1]*c-q[..., 2]*k, q[..., 1]*k+q[..., 2]*c], -1).astype("f4")
    return np.minimum(cranium(P), mandible(J))


def beast():
    gum, low = lambda y: EDGE(y)+.006*L, lambda y: np.full(np.shape(y), .092*L, "f4")
    pits = dict(pits=(.034, (1, .6, 1)))
    cv.bake(HERE/"made"/"beast", [
        cv.Piece("skull", cranium, (-.44*L, -.03*L, -.10*L), (.44*L, 1.005*L, .60*L), 19000, bone_fine((UP, gum)), bone_colour((UP, gum)), pits, grid=.0125, cell=(0, 0, 1, .56)),
        cv.Piece("jaw", mandible, (-.42*L, -.06*L, -.10*L), (.40*L, 1.05*L, .24*L), 9000, bone_fine((LOW, low), False), bone_colour((LOW, low), False), pits, grid=.0115, cell=(0, .56, .55, .44)),
        cv.Piece("joint", joint, (-.78, -.36, -.34), (.78, .36, .98), 900, bone_fine(None, False, .35), bone_colour(None, False, .35), dict(pits=(.034,)), grid=.011, cell=(.55, .56, .45, .22)),
        cv.Piece("little", little, (-.44*L, -.04*L, -.20*L), (.44*L, 1.03*L, .60*L), 2400, bone_fine(), bone_colour(), pits, grid=.016, cell=(.55, .78, .45, .22))])


# ------------------------------------------------------------------------------------------------ the riders' faces
RED, OCHRE, TEAL, INDIGO, WHITE, BLACK = lin(150, 42, 28), lin(206, 142, 48), lin(44, 112, 104), lin(38, 52, 84), lin(222, 208, 176), lin(24, 20, 18)
WOOD, DARK = lin(126, 92, 60), lin(58, 40, 26)


def _sym(P):
    Q = P.copy()
    Q[..., 0] = np.abs(Q[..., 0])
    return Q


def _shell(Q, w, h, d, front):
    """A face is a hollow board: what is carved on its front, cut off flat behind and scooped out."""
    f = np.maximum(front, Q[..., 1])
    return cv.cut(f, cv.egg(Q, (0, .01, 0), (w*.40, d*.62, h*.41)), k=.012)


def croc(P):
    Q = _sym(P)
    f = cv.join(cv.egg(Q, (0, 0, .03), (.185, .135, .30)), cv.line(Q*np.array([.72, 1, 1.15], "f4"), [(0, -.06, -.02), (0, -.20, -.055), (0, -.33, -.075)], [.085, .066, .060]), cv.egg(Q, (.035, -.355, -.035), (.030, .032, .024)), k=.05)
    f = cv.join(f, cv.egg(Q, (.088, -.105, .115), (.056, .052, .046)), cv.line(Q, [(.03, -.135, .175), (.09, -.135, .190), (.155, -.07, .150)], [.018, .024, .014]), k=.018)
    f = cv.join(f, cv.line(Q*np.array([.72, 1, 1.15], "f4"), [(0, -.03, -.215), (0, -.17, -.215), (0, -.28, -.190)], [.070, .052, .040]), k=.03)
    f = cv.cut(f, cv.egg(Q, (0, -.22, -.128), (.10, .19, .020), cv.turn(.10)), cv.egg(Q, (.088, -.150, .108), (.022, .06, .019)), k=.008)
    teeth = np.min([cv.rod(Q, (.070-.006*i, -.13-.042*i, -.098), (.072-.006*i, -.13-.042*i, -.138), .0095, .002) for i in range(5)], 0)
    return np.minimum(_shell(Q, .37, .6, .135, f), np.maximum(teeth, Q[..., 1]))


def heron(P):
    Q = _sym(P)
    f = cv.join(cv.egg(Q, (0, 0, -.02), (.165, .125, .265)), cv.line(Q*np.array([1, 1, .85], "f4"), [(0, -.07, .00), (0, -.22, -.04), (0, -.45, -.155)], [.056, .036, .006]), k=.05)
    ring = np.hypot(cv.length((Q-np.array([.080, -.105, .070], "f4"))*np.array([1, .6, 1], "f4"))-.046, 0)-.011
    f = cv.join(f, ring, cv.line(Q, [(.0, -.125, .10), (.03, -.13, .17), (.07, -.10, .235)], [.016, .020, .010]), k=.014)
    for i, (x, z, l) in enumerate(((0, .22, .25), (.055, .215, .22), (.108, .175, .17))):
        f = cv.join(f, cv.line(Q*np.array([1, 1.9, 1], "f4"), [(x, -.06*1.9, z), (x*1.35, -.055*1.9, z+l*.5), (x*1.7, -.02*1.9, z+l)], [.024, .028, .006]), k=.008)
    f = cv.cut(f, cv.egg(Q, (.080, -.14, .070), (.027, .08, .027)), np.maximum(np.abs(Q[..., 2]+.035+.245*np.maximum(-Q[..., 1]-.20, 0))-.0045, Q[..., 1]+.13), k=.006)
    return _shell(Q, .33, .53, .125, f)


def elder(P):
    Q = _sym(P)
    f = cv.egg(Q, (0, 0, 0), (.195, .120, .305))
    f = cv.join(f, cv.line(Q, [(0, -.12, .13), (0, -.165, .03), (0, -.175, -.035)], [.022, .034, .046]), cv.egg(Q, (.040, -.145, -.045), (.030, .032, .024)), k=.025)
    for i in range(3):
        f = cv.join(f, cv.line(Q, [(0, -.118+.012*i, .150+.045*i), (.075, -.122+.014*i, .175+.040*i), (.150, -.065+.016*i, .120+.040*i)], [.012, .017, .009]), k=.010)
    f = cv.join(f, cv.line(Q, [(.06, -.115, .095), (.115, -.105, .105), (.165, -.045, .060)], [.016, .021, .012]), cv.egg(Q, (.115, -.085, -.045), (.050, .040, .040)), k=.016)
    lips = cv.line(Q, [(0, -.135, -.115), (.07, -.125, -.110), (.120, -.085, -.140), (.075, -.110, -.185), (0, -.118, -.200)], [.017, .017, .014, .016, .017])
    f = cv.join(f, lips, k=.012)
    f = cv.cut(f, cv.egg(Q, (.088, -.125, .055), (.038, .06, .016), cv.turn(0, .18)), cv.egg(Q, (0, -.13, -.155), (.092, .055, .026)), cv.egg(Q, (.034, -.185, -.055), (.010, .03, .010)), k=.007)
    spine = np.min([cv.rod(Q, (.165-.016*i, -.03, -.06-.062*i), (.245-.030*i, -.045, -.085-.072*i), .017, .003) for i in range(4)], 0)
    teeth = np.min([cv.egg(Q, (.014+.027*i, -.108, -.137), (.010, .010, .014)) for i in range(3)], 0)
    return np.minimum(_shell(Q, .39, .61, .12, cv.join(f, spine, k=.01)), teeth)


def frog(P):
    Q = _sym(P)
    f = cv.join(cv.egg(Q, (0, 0, -.03), (.245, .135, .205)), cv.egg(Q, (.125, -.055, .135), (.078, .085, .080)), k=.035)
    f = cv.join(f, cv.line(Q, [(.03, -.14, .03), (.125, -.13, .065), (.205, -.07, .03)], [.012, .016, .010]), cv.line(Q, [(0, -.150, -.055), (.11, -.128, -.050), (.205, -.065, -.015)], [.014, .015, .011]), cv.line(Q, [(0, -.142, -.110), (.11, -.118, -.100), (.200, -.055, -.040)], [.015, .015, .010]), k=.012)
    lid = np.abs(cv.egg(Q, (.125, -.055, .135), (.078, .085, .080))+.002)
    f = cv.join(f, np.maximum(lid-.010, np.maximum(Q[..., 2]-.20, .150-Q[..., 2])), k=.008)
    f = cv.cut(f, cv.egg(Q, (.125, -.13, .130), (.040, .06, .020)), cv.line(Q*np.array([1, 1, 1.25], "f4"), [(0, -.155, -.102), (.11, -.135, -.094), (.195, -.075, -.034)], [.013, .013, .006]), cv.egg(Q, (.030, -.145, .010), (.010, .03, .008)), k=.006)
    warts = np.min([cv.egg(Q, v, (r, r, r)) for v, r in (((.06, -.105, .105), .016), ((.02, -.118, .085), .012), ((.175, -.088, -.085), .017), ((.13, -.105, -.14), .014), ((.06, -.118, -.155), .015), ((.205, -.055, .05), .013))], 0)
    return _shell(Q, .49, .41, .135, cv.join(f, warts, k=.010))


def fish(P):
    Q = _sym(P)
    f = cv.egg(Q, (0, 0, 0), (.150, .150, .310))
    ring = np.hypot(cv.length((Q-np.array([0, -.150, -.130], "f4"))*np.array([1, 0, .9], "f4"))-.055, (Q[..., 1]+.155)*.8)-.021
    f = cv.join(f, ring, cv.egg(Q, (.088, -.095, .085), (.050, .045, .050)), k=.018)
    for i in range(4):
        f = cv.join(f, cv.line(Q*np.array([1, 1.5, 1], "f4"), [(.120, -.03*1.5, .05-.055*i), (.190, -.04*1.5, .10-.075*i), (.262-.012*i, -.01*1.5, .17-.105*i)], [.018, .016, .005]), k=.010)
    f = cv.join(f, cv.line(Q*np.array([2.4, 1, 1], "f4"), [(0, -.135, .06), (0, -.145, .22), (0, -.07, .365)], [.034, .050, .012]), k=.014)
    f = cv.cut(f, cv.egg(Q, (.092, -.125, .085), (.022, .05, .022)), cv.egg(Q, (0, -.17, -.130), (.036, .09, .040)), k=.007)
    return _shell(Q, .30, .62, .15, f)


def horned(P):
    Q = _sym(P)
    f = cv.join(cv.egg(Q, (0, 0, -.01), (.190, .130, .285)), cv.egg(Q, (0, -.10, -.12), (.105, .080, .085)), k=.05)
    f = cv.join(f, cv.line(Q, [(0, -.150, .060), (.060, -.150, .105), (.150, -.085, .190)], [.024, .029, .016]), cv.line(Q, [(0, -.13, .08), (0, -.185, -.02)], [.022, .034]), cv.line(Q, [(.125, -.08, .195), (.215, -.095, .275), (.255, -.060, .385), (.215, -.03, .470)], [.042, .036, .024, .004]), k=.022)
    f = cv.join(f, cv.line(Q, [(0, -.172, -.095), (.075, -.150, -.100), (.125, -.095, -.150), (.06, -.145, -.195), (0, -.155, -.200)], [.016, .018, .015, .016, .016]), k=.012)
    f = cv.cut(f, cv.egg(Q, (.086, -.135, .050), (.038, .06, .019), cv.turn(0, -.42)), cv.egg(Q, (0, -.17, -.148), (.096, .060, .030)), cv.egg(Q, (.020, -.205, -.035), (.011, .03, .012)), k=.007)
    tusk = cv.line(Q, [(.072, -.140, -.185), (.088, -.185, -.150), (.082, -.195, -.085)], [.017, .014, .002])
    teeth = np.min([cv.rod(Q, (.012+.024*i, -.140, -.112), (.012+.024*i, -.146, -.148), .0095, .003) for i in range(3)], 0)
    return np.minimum(_shell(Q, .38, .57, .13, f), np.minimum(tusk, teeth))


M1, M2, M3 = cv.Noise(31, .12, 3), cv.Noise(32, .028, 3), cv.Noise(33, .006, 1)


def _cuts(P, i):
    """The lines that a knife has cut for the painter: rays, chevrons and rows of dots, a face its own."""
    x, z = np.abs(P[..., 0]), P[..., 2]
    line = lambda q, every, w: cv.ease(1-np.abs((q/every) % 1-.5)*every/w, 0, 1)
    a = np.arctan2(z-.02, x-.05)
    if i % 3 == 0: c = line(z-.75*x, .026, .0042)*(z < .02)*(x > .07)+line(a*.12, .030, .0038)*(z > .12)
    elif i % 3 == 1: c = line(np.hypot(x-.085, z-.07), .030, .0040)*(np.hypot(x-.085, z-.07) > .05)
    else: c = line(z+.9*np.abs((x/.055) % 1-.5)*.055, .034, .0042)*(z > .10)+line(x, .024, .0038)*(z < -.02)*(x > .085)
    return np.clip(c, 0, 1)


def _paint(P, i):
    """Which paint a place on the face has."""
    x, z, y = np.abs(P[..., 0]), P[..., 2], P[..., 1]
    A, B, C, D = ((RED, WHITE, INDIGO, OCHRE), (INDIGO, WHITE, OCHRE, RED), (OCHRE, RED, WHITE, INDIGO), (TEAL, OCHRE, WHITE, RED), (TEAL, WHITE, RED, INDIGO), (RED, OCHRE, WHITE, BLACK))[i]
    e = np.hypot(x-(.088, .080, .088, .125, .092, .086)[i], z-(.108, .070, .055, .130, .085, .050)[i])
    c = np.broadcast_to(A, P.shape).copy()
    for on, q in (((z > .16+.5*x) if i != 3 else (z < -.06-.2*x), C), (((z+.55*x) % .11 < .036) & (z < .02) & (x > .06), B), (np.abs(x-.012) < .016, D), (e < .074, B), (e < .050, BLACK if i != 5 else C), (y < -.20, (B, D, B, B, D, D)[i]), ((z < -.095) & (z > -.215) & (x < .125) & (i in (2, 5)), D if i == 2 else B)):
        c[np.broadcast_to(on, c.shape[:-1])] = q
    return c


def _worn(P, k): return cv.ease(.55*M1(P)+.65*M2(P)+.95*np.clip(k["edge"]-.62, -.3, .8), .52, .72)


def face_fine(i):
    def fine(P, k):
        tool = np.abs(np.sin(P[..., 2]*95+6*M1(P)+P[..., 0]*35))
        d = .0016*tool+.0010*M2(P)+.0005*M3(P*np.array([1, 1, .12], "f4"))-.0055*_cuts(P, i)
        crack = cv.ease(1-np.abs(cv.Noise(60+i, .09, 2)(P*np.array([1.8, 1, .22], "f4")))/.035, 0, 1)*cv.ease(M1(P+3), .15, .5)
        e = k.get("edge")
        return (d-.0060*crack+(.0011*(1-_worn(P, dict(edge=np.full(len(P), .62)))) if e is None else 0)).astype("f4")
    return fine


def face_colour(i):
    def colour(P, k):
        grain = .5+.5*M3(P*np.array([1, 1, .08], "f4"))
        wood = mix(np.broadcast_to(WOOD, P.shape), DARK, .75*grain*cv.ease(M2(P*np.array([1, 1, .2], "f4")), -.4, .7))
        c = _paint(P, i)*(.84+.22*M2(P*np.array([1, 1, .35], "f4")))[..., None]
        c = mix(c, wood, _worn(P, k))
        c = mix(c, DARK*.5, .80*_cuts(P, i))
        c = mix(c, DARK*.35, .92*cv.ease(.66-k["shade"], 0, .46))
        bone = np.zeros(len(P), bool)
        Q = _sym(P)
        if i == 0: bone = (np.abs(Q[..., 2]+.118) < .022) & (Q[..., 1] < -.115) & (Q[..., 0] > .03) & (k["shade"] > .25)
        if i == 2: bone = (np.abs(Q[..., 2]+.137) < .015) & (Q[..., 0] < .08) & (Q[..., 1] > -.122) & (Q[..., 1] < -.095)
        if i == 5: bone = ((Q[..., 1] < -.155) & (Q[..., 0] > .066) & (Q[..., 2] < -.083) & (Q[..., 2] > -.17)) | ((Q[..., 2] > .30) & (Q[..., 0] > .15))
        c[bone] = (WARM if i == 5 else TOOTH)*(.75+.25*M2(P[bone]))[:, None]
        return c*(1+.16*np.clip(k["edge"]-.8, 0, .6))[..., None]
    return colour


def faces():
    S = ((croc, .22, .38, .33, -.28), (heron, .23, .47, .48, -.30), (elder, .27, .24, .34, -.40), (frog, .27, .19, .25, -.26), (fish, .29, .22, .40, -.33), (horned, .29, .24, .49, -.32))
    cv.bake(HERE/"made"/"faces", [cv.Piece(f"face{i}", f, (-w, -d, z0), (w, .004, z1), 1500, face_fine(i), face_colour(i), open_="back", grid=.0042, cell=(i % 3/3, i//3/2, 1/3, .5)) for i, (f, w, d, z1, z0) in enumerate(S)])


if __name__ == "__main__":
    (HERE/"made").mkdir(exist_ok=True)
    for k in sys.argv[1:]:
        globals()[k]()
