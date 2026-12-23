"""Roof coverings for every city: fired tile, glazed tile, stone slate, shingle and beaten metal, from one recipe.

    from sheets import roof
    colour, height, shine, metres = roof.roof(roof.Roof(shape='barrel', base=(172, 92, 60)))

The sheet's top is up the slope. Each tile has its own tone, sits a little askew, and its lower lip throws a shadow on
the one below. Weather lies under the lip, not everywhere. Real tiles are modelled only along the eave, the ridge and
the verge, where the outline shows (Gideon's lesson, and Thorn's): the rest of the slope is this sheet on a flat face.
"""
from dataclasses import dataclass, replace
import numpy as np
from .field import develop, ease, mix, noise
from .masonry import lin

METRES = 4.


@dataclass(frozen=True)
class Roof:
    shape: str = 'barrel'               # barrel (round over hollow), scale (round ended), slate (square), pan (wavy)
    base: tuple = (168, 94, 62)
    others: tuple = (((140, 74, 52), .3), ((184, 122, 84), .2))
    across: int = 18                    # tiles in 4 m
    down: int = 12                      # rows in 4 m
    askew: float = .4                   # how badly they have slipped
    broken: float = .1                  # share with a chipped lip
    glaze: float = 0.                   # glassy, and crazed where it has worn
    vary: float = .5
    moss: float = .25
    mosscolour: tuple = (92, 98, 52)
    grime: float = .5                   # black weather under each lip
    shine: float = .14
    depth: float = 1.                   # contrast and relief beside Skyrim's own: see field.develop
    seed: int = 1


of = replace


def roof(look=Roof(), n=1024):
    s, S = look.seed * 1000 + 900, (n, n)
    f = lambda k, lo, hi, beta=1.4, **q: noise(s + k, lo, min(hi, n // 2), beta, shape=S, **q)
    r = np.random.default_rng(s)
    y, x = (np.mgrid[0:n, 0:n].astype('f4') + .5) / n
    big, mid, fine = f(1, 2, 12), f(2, 10, 90), f(3, 60, 480, .5)
    v = y * look.down + .02 * look.askew * mid
    row = np.floor(v).astype(int)
    count = look.down * look.across
    drop = r.normal(0, .06 * look.askew, count).clip(-.14, .14)
    lean = r.normal(0, .05 * look.askew, count).clip(-.12, .12)
    best = np.zeros(S, 'f4') - 1
    ident, U, V = np.zeros(S, int), np.zeros(S, 'f4'), np.zeros(S, 'f4')
    # A row overlaps the one below it: ask this row, then the one above whose lip may hang down over us.
    for up in (0, 1):
        j = row - up
        off = .5 * (j % 2) if look.shape in ('scale', 'slate') else 0.
        a = x * look.across + off
        i = np.floor(a).astype(int)
        k = (j % look.down) * look.across + i % look.across
        q = v - j + drop[k]                                 # 0 at this tile's visible top, 1 at its lip
        u = a - i - .5 + lean[k] * (q - .5)
        end = 1.12
        if look.shape == 'scale':
            end = .80 + .36 * np.sqrt(np.clip(1 - (2 * u) ** 2, 0, 1))
        end = end - (r.random(count) < look.broken)[k] * .16 * ease(np.sin(9 * u + 40 * r.random(count)[k]) + .4 * mid, -.2, .9)
        inside = (q < end) & (np.abs(u) < .5)
        h = np.where(inside, 1 + up, -1)
        take = h > best
        best = np.where(take, h, best)
        ident, U, V = np.where(take, k, ident), np.where(take, u, U), np.where(take, q / end, V)
    if look.shape == 'barrel':                              # alternate: a round cover over a hollow channel
        cover = np.sqrt(np.clip(1 - (U / .30) ** 2, 0, 1))
        bow = np.where(np.abs(U) < .30, .040 + .045 * cover, .035 * (2 * (np.abs(U) - .30) / .4) ** 2)
        shade = np.where(np.abs(U) < .30, .62 + .42 * cover, .42 + .20 * (np.abs(U) - .3) / .2)
    elif look.shape == 'pan':
        bow = .025 * np.cos(2 * np.pi * U)
        shade = .84 + .18 * np.cos(2 * np.pi * U)
    else:
        side = ease(.5 - np.abs(U), .0, .05)
        bow, shade = .004 * side, .48 + .52 * side
    lip = ease(V, .90, 1.0)
    h = bow + .022 * V * METRES / look.down * 3 - .010 * lip + .0010 * mid + .0005 * fine
    under = ease(.26 - V, 0, .26)                           # the top of each tile lies in the shadow of the one above
    kinds = np.array([look.base] + [c for c, _ in look.others], 'f4')
    share = np.array([1 - sum(q for _, q in look.others)] + [q for _, q in look.others])
    c = lin(kinds)[r.choice(len(kinds), count, p=share)][ident]
    tone = shade * (1 + (r.normal(0, .20, count).clip(-.4, .4) * look.vary)[ident] + .06 * big + .07 * mid + .05 * fine) * (1 - .50 * under)
    c = c * tone[..., None].clip(.08, 1.8)
    pale = np.array((1.18, 1.16, 1.12), 'f4')
    c = c * mix(np.ones(3, 'f4'), pale, .55 * ease(V, .82, .95) * ease(mid, -.6, 1.))
    grime = look.grime * ease(.9 * under + .35 * big + .3 * mid, .1, 1.1)
    c *= (1 - .55 * grime)[..., None]
    shine = look.shine * (1 - .6 * grime) * (.6 + .4 * shade)
    if look.glaze:
        lost = ease(.6 * mid + .4 * big + .8 * ease(V, .9, 1) - .3, .9, 1.7)
        c = mix(c * 1.05, lin((158, 116, 84)) * tone[..., None], .8 * lost * look.glaze)
        shine = np.maximum(shine, look.glaze * .85 * (1 - lost) * (1 - .5 * grime))
    if look.moss:
        m = ease(look.moss * 1.7 - .95 + .38 * big + .32 * mid + .45 * under, 0, .8) * (.65 + .35 * fine).clip(0, 1)
        c = mix(c, lin(look.mosscolour) * (1 + .3 * fine)[..., None].clip(.4, 1.8), .85 * m)
        h = h + .006 * m
        shine = shine * (1 - .7 * m)
    return *develop(c.clip(0, 1), h.astype('f4'), np.clip(shine, 0, 1).astype('f4'), METRES, 'roof', look.depth), METRES
