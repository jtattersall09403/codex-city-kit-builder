"""Awnings, banners, hangings and hides for every city, cut out of one sheet.

    from sheets import cloth
    colour, height, shine, metres, alpha = cloth.cloth(cloth.Cloth(cells=dict(red=((150, 44, 40), (208, 160, 84), 'dagged'))))
    field.save(folder, 'cloth', colour, height, shine, metres, alpha=alpha)
    u0, v0, u1, v1 = cloth.cells(look)['red']       # v from the sheet's TOP; the free edge is at v1

Three things make a painted cloth look like cloth (from Thorn's awnings, and Gideon's selvages): the free edge is cut
to a shape and hemmed, the folds fall from the fixing and widen, and the sun has bleached the ridges but not the folds.
A hide is a different thing: it has the outline of a beast, a dark spine and pale flanks, and no stripes.
"""
from dataclasses import dataclass, field as made, replace
import numpy as np
from scipy import ndimage as ndi
from .field import ease, mix, noise
from .masonry import lin

METRES = 4.
# edge: dagged (points), scallop, straight, fringe, tongue (one long point), hide. pattern after a colon: stripe, band, step, plain, or
# rich: woven all over in bands of diamonds, teeth and lines, three tones, for a people who dye and trade.


@dataclass(frozen=True)
class Cloth:
    cells: dict = made(default_factory=lambda: dict(
        a=((142, 52, 44), (204, 176, 128), 'dagged:stripe'), b=((186, 146, 84), (110, 58, 44), 'scallop:band'),
        c=((72, 88, 104), (190, 170, 130), 'fringe:step'), d=((140, 104, 72), (84, 58, 40), 'hide')))
    fade: float = .35                   # bleached by the sun
    dirt: float = .3
    folds: float = .6
    weave: float = .5
    seed: int = 1


of = replace


def cells(look):
    """Four rows at most, each 4 m by 1 m, but a 'tongue' or a 'hide' is repeated four times along its row."""
    k = max(2, len(look.cells))
    if k > 4:
        raise ValueError('four cloths to a sheet')
    return {name: (0., i / k, 1., (i + 1) / k) for i, name in enumerate(look.cells)}


def _steps(x, y, n):
    """A stepped diamond band, -1 to 1."""
    a = np.abs((x * n) % 1 - .5) * 2
    return np.floor(a * 6) / 6 - np.abs(y)


def cloth(look=Cloth(), n=1024):
    s, S = look.seed * 1000 + 1300, (n, n)
    f = lambda k, lo, hi, beta=1.2, **q: noise(s + k, lo, min(hi, n // 2), beta, shape=S, **q)
    big, mid, fine = f(1, 2, 14, 1.5), f(2, 10, 90), f(3, 70, 500, .3)
    C, H, A = np.zeros((n, n, 3), 'f4'), np.zeros(S, 'f4'), np.zeros(S, 'f4')
    r = np.random.default_rng(s)
    k = max(2, len(look.cells))
    for name, box in cells(look).items():
        a, b = round(box[1] * n), round(box[3] * n)
        t = slice(a, b)
        ground, second, kind = look.cells[name]
        edge, _, pattern = kind.partition(':')
        y, x = np.mgrid[0:b - a, 0:n].astype('f4')
        y, x = (y + .5) / (b - a), (x + .5) / n             # y: 0 at the fixing, 1 at the free edge
        g, e = lin(ground), lin(second)
        if edge == 'hide':
            u = (x * 4) % 1 - .5
            wob = .022 * f(6, 3, 16)[t]
            w = np.interp(y, [.02, .06, .16, .24, .34, .52, .66, .76, .86, .92, .98], [.05, .10, .13, .40, .30, .27, .30, .42, .22, .05, .02])
            d = w + wob - np.abs(u)                         # neck, forelegs, belly, hindlegs, tail
            alpha = ease(d, .0, .012)
            spine = np.exp(-(u / .07) ** 2)
            flank = ease(.16 - d, 0, .16)
            c = mix(mix(np.broadcast_to(g, y.shape + (3,)), e, .8 * spine), g * 1.7, .5 * flank)
            hair = f(4, 3, 60, .5, stretch=.2)[t]
            c = c * (1 + .14 * hair + .10 * big[t])[..., None]
            h = .0016 * hair + .02 * np.cos(u * 5) * y + .004 * big[t]
            C[t], H[t], A[t] = c, h, alpha
            continue
        teeth = {'dagged': 16, 'scallop': 14}.get(edge, 1)
        q = np.abs((x * teeth) % 1 - .5) * 2
        low = {'dagged': .985 - .17 * q, 'scallop': .985 - .14 * (1 - np.sqrt(np.clip(1 - q ** 2, 0, 1))), 'straight': np.full_like(x, .985),
               'fringe': np.full_like(x, .87), 'tongue': .985 - .40 * np.abs((x * 4) % 1 - .5) * 2}[edge]
        inside = low - y
        alpha = ease(inside, 0, .006)
        c = np.broadcast_to(g, y.shape + (3,)).copy()
        if pattern == 'stripe':
            c = mix(c, e, ease(np.abs((x * 8) % 1 - .5), .24, .26))
        elif pattern == 'band':
            for lo, hi in ((.58, .62), (.65, .74), (.77, .79)):
                c = mix(c, e, ease(y, lo, lo + .006) * (1 - ease(y, hi - .006, hi)))
        elif pattern == 'step':
            band = _steps(x, (y - .58) / .20, 12)
            c = mix(c, e, ease(band, .02, .06) * (1 - ease(band, .42, .46)))
            c = mix(c, e, ease(np.abs(y - .58), .215, .22) * (1 - ease(np.abs(y - .58), .24, .245)))
        elif pattern == 'rich':
            third = (g + (e - g) * .42) * np.array((1.05, .9, .85), 'f4')
            for lo, hi, how, times in ((.05, .15, 'teeth', 32), (.20, .40, 'step', 16), (.45, .53, 'teeth', 40), (.57, .80, 'step', 12)):
                v = (y - lo) / (hi - lo)
                on = ease(v, 0, .03) * (1 - ease(v, .97, 1))
                c = mix(c, g * .55, .8 * on)
                if how == 'step':
                    d = _steps(x, (v - .5) * 2, times)
                    c = mix(c, third, on * ease(d, .10, .16)); c = mix(c, e, on * ease(d, .10, .16) * (1 - ease(d, .34, .40))); c = mix(c, e, on * ease(d, .72, .78))
                    d = _steps(x + .5 / times, (v - .5) * 2, times)
                    c = mix(c, e * .8, on * ease(d, .62, .68))
                else:
                    q_ = np.abs((x * times) % 1 - .5) * 2
                    c = mix(c, e, on * ease(q_ - v, .0, .08)); c = mix(c, third, on * (1 - ease(q_ - v + .45, .0, .08)))
                for edge_ in (lo - .012, hi + .012):
                    c = mix(c, e, 1 - ease(np.abs(y - edge_), .004, .008))
        hem = 1 - ease(np.abs(inside - .035), .010, .016)
        if edge != 'fringe':
            c = mix(c, e, .85 * hem)
        else:
            cords = np.abs((x * 150 + .3 * mid[t]) % 1 - .5) * 2
            tail = (y > .87) & (y < .985 - .03 * r.random(n)[None]) & (cords < .62)
            c = np.where((y > .87)[..., None], e * (1.1 - .7 * cords[..., None]), c)
            alpha = np.maximum(alpha, tail.astype('f4'))
        fold = f(5, 3, 26, 1.1, stretch=14.)[t]
        fold = fold * look.folds * (.35 + .65 * y)          # they fall from the fixing and widen
        warp = .5 * np.sin(2 * np.pi * x * n / 4) + .5 * np.sin(2 * np.pi * y * (b - a) / 4)
        c = c * (1 + .17 * fold + .05 * look.weave * warp + .05 * look.weave * fine[t])[..., None].clip(.3, 1.6)
        sun = look.fade * ease(.7 * fold + .6 * big[t], -.5, 1.4)
        c = mix(c, c.mean(-1, keepdims=True) * np.array((1.5, 1.42, 1.22), 'f4') + .02, .75 * sun)
        soil = look.dirt * ease(.25 * mid[t] + .8 * big[t] + 1.8 * (y - .6), -.2, 2.2)
        c = c * (1 - soil[..., None] * np.array((.42, .50, .60), 'f4'))
        C[t], H[t], A[t] = c, .012 * fold + .0002 * warp + .001 * hem, alpha
    # Colour runs on under the cut, so small copies do not grow a dark rim.
    near = ndi.distance_transform_edt(A < .5, return_distances=False, return_indices=True)
    return C[near[0], near[1]].clip(0, 1), H, np.full(S, .05, 'f4'), METRES, A
