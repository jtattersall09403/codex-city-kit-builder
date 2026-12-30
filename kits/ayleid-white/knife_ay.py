"""Aransel's Sculptor's Knife. Sections in millimetres about the grip axis."""
import numpy as np

from stock import QUARTZ, WELK
from lite.mesh import Mesh


def _silver(m, p, tone, smooth=False, flip=False):
    # Same patch of polished silver as the court's statue fittings.
    uv = np.stack((.728 + .00011*p[..., 0] + .00013*p[..., 2],
                   .000082*p[..., 1] + .014 + .00017*p[..., 2]), -1)
    m.grid(QUARTZ, p, uv, np.broadcast_to(tone, p.shape[:2])[..., None]*[1., .64, .53],
           smooth=smooth, flip=flip)


def _blade(m):
    # Twin ground hollows run out into the point. Both edges swell just
    # past the waist before the long taper of the cutting end.
    y, w, h = np.array([(79, 21, 7), (113, 26, 6), (127, 27, 6),
                        (139, 23, 5.6), (172, 20, 5), (210, 19, 4.8),
                        (257, 22, 4.6), (309, 23, 4.3), (355, 21, 3.9),
                        (406, 15, 3.2), (447, 7, 2), (473, 0, 0)]).T
    for side in (-1, 1):
        x = w[:, None]*np.array([-1, -.62, -.25, -.13, 0, .13, .25, .62, 1])
        z = side*h[:, None]*np.array([0, .66, .82, .53, 1, .53, .82, .66, 0])
        p = np.stack((x, np.broadcast_to(y[:, None], x.shape), z), -1)
        _silver(m, p, [1, .9, .75, .29, .98, .29, .75, .9, 1], flip=side < 0)


def _guard(m):
    # A pair of folded leaves. A deep valley runs down either side of
    # the raised central vein. Smaller leaves spring back from the stem.
    for profile in (
        [(0, 75, 15, 16), (19, 77, 13, 14), (36, 83, 14, 11),
         (48, 92, 16, 9), (55, 105, 14, 7), (58, 119, 9, 5),
         (62, 129, 5, 3), (69, 138, 0, 0)],
        [(0, 72, 10, 13), (20, 69, 6, 10), (35, 68, 8, 8),
         (48, 71, 7, 6), (57, 77, 4, 3), (63, 88, 0, 0)],
    ):
        x, y, w, h = np.array(profile).T
        for arm in (-1, 1):
            for face in (-1, 1):
                Y = y[:, None] + w[:, None]*[-1, -.71, -.25, 0, .25, .71, 1]
                Z = face*h[:, None]*[0, .65, .42, 1, .42, .65, 0]
                p = np.stack((np.broadcast_to(arm*x[:, None], Y.shape), Y, Z), -1)
                _silver(m, p, [1, .8, .29, 1, .27, .84, 1], flip=arm == face)


def _grip(m):
    # A blackened, spiral-fluted grip between bright rolled ferrules.
    y, r, flute, tone = np.array([
        (-96, 13, 0, .4), (-68, 19, 0, .62), (-66, 21, 0, 1),
        (-62, 21, 0, .84), (-61, 17, 0, .3), (-58, 18, 0, .96),
        (-56, 16, 0, .38), (-52, 16, 2, .35), (-28, 17, 2, .58),
        (0, 18, 2, .54), (28, 17, 2, .52), (52, 16, 2, .34),
        (56, 16, 0, .39), (58, 18, 0, .96), (61, 17, 0, .31),
        (62, 21, 0, .84), (66, 21, 0, 1), (68, 19, 0, .68),
        (78, 15, 0, .43)]).T
    a = np.linspace(0, 2*np.pi, 17) + .007*np.clip(y[:, None], -52, 52)
    cuts = flute[:, None]*(np.arange(17) % 2)
    R = r[:, None] - cuts
    p = np.stack((R*np.cos(a), np.broadcast_to(y[:, None], a.shape),
                  -R*np.sin(a)*.84), -1)
    _silver(m, p, tone[:, None]*(1 - .33*cuts), smooth=True)


def _setting(m, y, rx, ry):
    # Matching flat tables on both sides let the knife lie level either way up.
    a = np.pi/2 + np.linspace(0, 2*np.pi, 11)
    for side in (-1, 1):
        def rings(profile):
            r, h = np.array(profile).T
            return np.stack((rx*r[:, None]*np.cos(a), y + ry*r[:, None]*np.sin(a),
                             np.broadcast_to(side*h[:, None], (len(h), len(a)))), -1)

        rim = rings([(1, 0), (.97, 11), (.88, 15), (.76, 16),
                     (.74, 18), (.66, 20), (.60, 17), (.53, 14)])
        _silver(m, rim, np.array([.6, .78, 1, .31, .82, 1, .38, .17])[:, None],
                flip=side < 0)
        jewel = rings([(.59, 14), (.59, 18), (.31, 23), (0, 23)])
        m.grid(WELK, jewel, jewel[..., :2]*.004 + [.34, .32],
               np.array([.37, .72, .98, 1])[:, None]*np.ones((1, len(a))),
               smooth=False, flip=side < 0)


def knife():
    """Blade points along +Y. The grip sits above (0, 0) on the bench."""
    detail = Mesh()
    _blade(detail)
    _guard(detail)
    _grip(detail)
    _setting(detail, -94, 22, 23)
    _setting(detail, 83, 25, 38)
    m = Mesh().add(detail, at=(0, 0, .023), scale=.001)
    m.hull([(s*x, y, .023 + t*z)
            for y, x, z in [(-.117, .015, .020), (-.094, .022, .023),
                            (.083, .025, .023), (.118, .061, .006),
                            (.072, .050, .008), (.355, .021, .004),
                            (.473, .001, .001)]
            for s in (-1, 1) for t in (-1, 1)])
    return m
