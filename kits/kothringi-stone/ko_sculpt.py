"""python kits/kothringi-stone/ko_sculpt.py [OUT] [sheet ...]     What the Kothringi carved that an eye comes close to, each written as a solid and cut by lite/carving.py: the captain on his coffin and the
seated reader (KoCaptain), and the figures in the cairn hall (KoFigures). CARVE=512 is a quick look. About a minute a sheet. `put` lays one into a Mesh."""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ko_carve as V  # noqa: E402
from lite import carving as cv  # noqa: E402
from lite import sculpt  # noqa: E402

MADE = Path(__file__).resolve().parent/"made"
j = cv.join
N1, N2, N3 = cv.Noise(3, .30, 3), cv.Noise(5, .035, 2), cv.Noise(8, .008, 2)


def captain(P):
    """A knight on his back along x, his head at -x on a pillow, both hands on the hilt of the sword that lies down him. 1.95 long; his bed is z = 0."""
    Y = np.stack([P[..., 0], np.abs(P[..., 1]), P[..., 2]], -1)
    head = V._head(np.stack([P[..., 1],   .195-P[..., 2], -.795-P[..., 0]], -1), (0, 0, 0), 1.20, hair=None)
    coif = cv.cut(cv.egg(P, (-.80, 0, .165), (.165, .132, .135)), cv.egg(P, (-.790, 0, .345), (.118, .086, .160)), k=.016)
    coif = j(coif, cv.rod(P, (-.72, 0, .12), (-.52, 0, .12), .125, .20)*.9, k=.06)
    d = np.minimum(j(head, cv.egg(P, (-.80, 0, .13), (.11, .10, .08)), k=.02), coif)
    body = j(cv.egg(P, (-.36, 0, .135), (.30, .225, .125)), cv.box(P, (-.20, 0, .125), (.56, .36, .20), .085), cv.box(P, (.22, 0, .115), (.60, .43, .175), .08), k=.08)
    legs = j(cv.rod(Y, (.15, .105, .115), (.47, .108, .120), .082, .066), cv.egg(Y, (.50, .108, .155), (.055, .056, .050)), cv.rod(Y, (.53, .108, .110), (.86, .100, .085), .064, .044), k=.03)
    feet = j(cv.rod(Y, (.875, .100, .070), (.925, .118, .225), .046, .030), cv.egg(Y, (.885, .100, .075), (.055, .047, .055)), k=.03)
    arms = j(cv.egg(Y, (-.495, .225, .135), (.092, .080, .088)), cv.rod(Y, (-.47, .245, .125), (-.19, .278, .115), .066, .056), cv.egg(Y, (-.175, .280, .125), (.060, .052, .055)), cv.rod(Y, (-.175, .268, .130), (-.215, .085, .262), .056, .038), k=.03)
    d = j(d, j(body, arms, k=.02), j(legs, feet, k=.02), k=.018)
    hands = None
    for s, x in ((1, -.245), (-1, -.175)):                    # one hand over the other, four fingers of each laid across the grip
        c = np.array([x, s*.034, .285])
        h = cv.egg(P, c, (.042, .040, .026))
        for i in range(4): h = j(h, cv.line(P, [c+[-.027+.018*i, -s*.012, .008], c+[-.027+.018*i, -s*.048, .010], c+[-.027+.018*i, -s*.062, -.006]], (.0105, .0102, .0098)), k=.007)
        hands = h if hands is None else np.minimum(hands, h)
    d = np.minimum(d, hands)
    sword = np.minimum(cv.rod(P, (-.345, 0, .285), (-.075, 0, .285), .0165), cv.egg(P, (-.365, 0, .285), (.036, .036, .026)))
    sword = np.minimum(sword, j(cv.box(P, (-.065, 0, .272), (.040, .33, .038), .012), cv.egg(Y, (-.065, .165, .272), (.032, .026, .026)), k=.01))
    y, x = np.abs(P[..., 1]), P[..., 0]
    blade = np.maximum(np.maximum(-.05-x, x-.80), np.maximum(y+.8*np.maximum(x-.72, 0)-.036, np.abs(P[..., 2]-.222+.075*cv.ease(x, .15, .80))-.040+.55*y))*.85
    d = np.minimum(d, np.minimum(sword, blade))
    pillow = cv.box(P, (-.83, 0, .035), (.34, .50, .10), .045)
    for a in (-1, 1): pillow = j(pillow, cv.egg(P, (-.985, a*.235, .035), (.030, .030, .024)), cv.egg(P, (-.675, a*.235, .035), (.030, .030, .024)), k=.015)
    return j(d, pillow, k=.012)+.004*N1(P)


def _rings(u, v, s=.0135):
    """Mail: rows of rings, each row half a ring on."""
    r = np.floor(v/(s*.72)); a = (u/s+.5*(r % 2)) % 1-.5; b = (v/(s*.72)) % 1-.5; q = np.hypot(a, b*.95); return np.exp(-((q-.33)/.13)**2)


def knight(P, k):
    x, y, z = P.T; n = k['n']; side = np.where(np.abs(n[:, 2]) > .6, y, z); a = np.abs(y); f = np.zeros(len(P), 'f4')
    sword = (a < .045) & (z > .225-.075*cv.ease(x, .15, .80)) & (x > -.06) & (x < .82) | (z > .262) & (a < .2) & (x > -.42) & (x < -.03)
    face = (x < -.66) & (z > .215) & (np.hypot((x+.785)/.108, a/.085) < 1.02)
    pillow = (x < -.64) & (z < .09) & ((a > .125) | (x < -.96))
    arm = (a > .185) & (x < -.10) & (x > -.60) | (z > .16) & (x > -.28) & (x < -.12) & (a > .05)
    mail = (arm & ~((z > .262) & (a < .11)) | (x < -.50+.06*np.sin(a*9)) & ~face & ~pillow | (x > .50) & (x < .80) & (z > .02)) & ~sword
    f += np.where(mail, .0030*_rings(x, side), 0)
    coat = ~mail & ~sword & ~face & ~pillow & (x > -.56) & (x < .50) & ~((z > .25) & (a < .1))
    fold = np.sin(y*58*(1-.45*np.clip(x, 0, .5))+2.2*np.sin(x*7)+3*N1(P)); deep = cv.ease(x, -.02, .30)
    f += np.where(coat, .0075*fold*deep*(1+.5*N1(P*1.7))+.0022*np.sin(y*90+6*x)*(1-deep)+.0016*N2(P), 0)
    f += np.where(coat, .0060*np.exp(-((x-.488)/.012)**2)+.0035*(np.abs(((x-.455)**2+((y*1. % .05)-.025)**2)**.5-.014) < .0032), 0)
    belt = np.exp(-((x+.045)/.020)**4)*coat; f = f*(1-belt)+belt*(.0075+.003*((y*1 % .034) < .012))
    greave = (x > .80) & (x < .90); f += np.where(greave, .004*(((x*1) % .034) < .006), 0)
    f += np.where(face, .0004*N3(P), 0); f += np.where(pillow, .0024*np.sin((x+y)*150)*np.sin((x-y)*150), 0)
    f += np.where(sword & (a < .006) & (x > -.05), -.0026, 0)+np.where((a < .03) & (z > .262) & (x > -.34) & (x < -.08), .0016*np.sin(x*420), 0)
    return f+.0011*N2(P)+.0006*N3(P)-.0035*np.clip(N2(P*.55)-.75, 0, 1)


def granite(base, moss=.35, lichen=.3, dark=.62):
    base = np.array(base, 'f4')
    def paint(P, k):
        t = 1+.10*N1(P)+.09*N2(P)+.10*N3(P); c = base*t[:, None]*(1-dark*(1-np.clip(k['shade'], 0, 1)**1.15))[:, None]; c = c*(1+.28*np.clip(k['edge']-.9, 0, .5)*1.)[:, None]
        g = np.clip((1-k['shade'])*1.5+.5*N1(P*1.3)-.55, 0, 1)*moss; c = c*(1-g[:, None])+np.array([.055, .068, .026], 'f4')*g[:, None]
        l = cv.ease(N2(P*.6)+.5*N1(P*2), .62, .95)*lichen*np.clip(k['up']+.4, 0, 1); return c*(1-l[:, None])+np.array([.44, .44, .34], 'f4')*l[:, None]
    return paint


def standing(pose, rock, seed):
    """A figure of V.POSES with its own head, half freed from the rock it is cut in. Scale 1: 1.75 high."""
    q = V.POSES[pose]
    def f(P):
        d = V._body(P, q, pose == "reader", pose == "drummer", pose == "reader", True)
        if rock: r = np.minimum(V._hewn(P, (0, .50, .80), (.84, .36, 1.22), seed), V._hewn(P, (0, .16, rock*.2), (.66, .56, rock*.95), seed+1))+.012*N1(P); d = V._join(d, np.maximum(r, np.maximum(np.abs(P[..., 0])-.80, P[..., 1]-.5)), .018)
        return d
    def fine(P, k):
        x, y, z = P.T; n = k['n']; robe = (z < 1.28) & (V._body(P, q, pose == "reader", pose == "drummer", pose == "reader", False) < .012); a = np.arctan2(x, -y)
        f = np.where(robe, .0080*np.sin(a*23+2.5*np.sin(z*5)+2.5*N1(P))*np.clip((1.3-z)/.4, .25, 1)*np.clip(1-np.abs(n[:, 2])*1.3, 0, 1)+.0014*N2(P), 0)
        f += np.where((pose != "reader") & robe & (np.abs(z-.11) < .035), .004*(np.abs(np.hypot((a*.24) % .07-.035, z-.11)-.019) < .005), 0)+np.where(robe, .005*(np.abs(z-.86) < .018)*(pose != "reader"), 0)          # a hem of rings, a girdle
        hair = (z > 1.60) & (y > -.075); f += np.where(hair, .0026*np.sin(np.arctan2(x, z-1.55)*46+5*np.sin(y*14)), 0)
        pick = ~robe & (z < 1.45); f += np.where(pick, .0045*np.sin((x*.7+z)*95+4*N1(P))*(N1(P*1.9) > -.1)+.003*N2(P), 0)
        return f+.0007*N2(P)+.0005*N3(P)
    return f, fine


def sheets(out=MADE, want=()):
    MOONY, STONY = (.50, .52, .51), (.40, .385, .335)
    if not want or "KoCaptain" in want:
        s, t = standing("reader", 0, 3)
        cv.bake(out/"KoCaptain", [cv.Piece("captain", captain, (-1.04, -.36, 0.), (1.0, .36, .40), tris=7000, fine=knight, colour=granite(STONY, .30, .25), open_="foot", grid=.0075, most=.012, cell=(0, 0, 1, .52)),
                                  cv.Piece("reader", s, (-.46, -.78, 0.), (.46, .50, 1.95), tris=5200, fine=t, colour=granite(MOONY, .16, .12, .58), open_="foot", grid=.0095, most=.012, cell=(0, .54, 1, .46))])
    if not want or "KoFigures" in want:
        P = []
        for i, (pose, r) in enumerate((("reaching", .55), ("singer", .47), ("drummer", .44), ("listening", .58))):
            s, t = standing(pose, r, i); P.append(cv.Piece(pose, s, (-.84, -.80, 0.), (.84, .52, 2.0), tris=5600, fine=t, colour=granite(MOONY, .22, .15, .58), open_="foot", grid=.0105, most=.012))
        cv.bake(out/"KoFigures", P)


def put(m, name, at=(0, 0, 0), yaw=0., tall=None, col=1.):
    """One of them in a Mesh, its foot (the captain's bed) at `at`."""
    sheet = "KoCaptain" if name in ("captain", "reader") else "KoFigures"
    return sculpt.place(m, MADE, sheet, name, sheet, at, yaw, tall, col=col, solid=False)


if __name__ == "__main__":
    a = sys.argv[1:]; sheets(Path(a[0]) if a else MADE, a[1:])
