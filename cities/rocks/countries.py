"""The seven countries: how each one's ground breaks, what colours it, what lives on it, and its one great piece."""
from dataclasses import replace
from math import cos, pi, sin
import numpy as np
import scene                                        # noqa: F401
from lite import cliff
from lite.cliff import Country, ease
from lite.rock import _noise
from sheets.cliff import Face
from parts import Kind, pillar


def lit(info, base=.88, curve=.18, crack=.34, tone=.08): return base + curve * info['curve'] - crack * info['open'] + tone * info['tone']


def rgb(c, *k):
    c = c[..., None] * np.ones(3)
    for col, share in k: c = c * (1 + (np.array(col) - 1) * np.clip(share, 0, 1)[..., None])
    return c


# --- Chixathe Mesa: chalk under a hard cap ---------------------------------------------------------------------------------------
def mesa_tint(P, N, i):
    q = i['own']; streak = ease(.9 * _noise(P * (1, 1, .12), 31, 1.3, 3) + .2) * ease((P[..., 2] - i['edge'] + 4.5) / 4.) * (N[..., 2] < .5) * q
    warm = ease(.5 + .9 * _noise(P * (.4, .4, 1), 32, 3.5, 2)) * q; dust = ease((N[..., 2] - .45) / .3); foot = ease((1.1 - P[..., 2]) / 1.4); shelter = np.clip(i['over'] / .5, 0, 1)
    c = lit(i, .92) + .10 * dust + .05 * foot; return rgb(c, ((.60, .56, .50), .75 * streak), ((1., .90, .72), .55 * warm + .5 * shelter), ((1., .97, .90), foot))


MESA = Kind('rocks-mesa', 'Mesa', stack=True, grit=(1., .95, .84), tint=mesa_tint,
            cliff=Country('mesa', seed=3, beds=(.45, 3.), proud=.2, joints=(1., 3.8), setback=.45, block=.13, stagger=.2, crack=(.07, .3), seam=(.06, .1), wear=.05, lean=.045, foot=(.45, .9), turf=(1.15, 1.02, .72)),
            bank=Country('mesa', seed=4, beds=(.25, .8), proud=.10, joints=(.7, 2.2), setback=.18, block=.08, stagger=.7, crack=(.05, .12), seam=(.05, .08), wear=.09, rough=(.06, .8), chip=.16, sway=.2, lean=.28, foot=(.5, .5), turf=(1.15, 1.02, .72)),
            cap=Country('mesa', seed=5, beds=(.35, .8), proud=.10, joints=(1.2, 3.), setback=.22, block=.08, stagger=.3, crack=(.07, .3), seam=(.05, .08), wear=.05, lean=.0, foot=(0, 1), chip=.16, sway=.25, slant=.2, top=.08, turf=(1.15, 1.02, .72)),
            talus=dict(worn=.06, sides=6))
MESA_FACE = Face(scans=(('marble_cliff_03', 1.), ('marble_cliff_01', .45)), ramp=((.30, .24, .17), (.66, .60, .48), (.82, .78, .67)), beds=6, bed=.5, metres=5., runs=.25, run=(.24, .19, .13), dust=.35, contrast=.52, hide=((.85, .32, .13), (.172, .90, .075)), seed=4, depth=.35)


def mesa_landmark():
    """The leaning pillar: a column the cliff left behind, 19 m tall, with a piece of the hard cap still on it and a way worn round it."""
    C = replace(MESA.cliff, setback=.22, chip=.2, foot=(.9, 1.6), wear=.13, crack=(.10, .22), rough=(.05, 1.4)); return pillar(C, 377, (5.3, 4.6), 18.6, mesa_tint, sides=7, taper=.12, out=.5, lean=(2.2, -.6), seat=1.6, crown=.03, square=.9, h=.13)


KINDS = {k.id: k for k in (MESA,)}
SHEETS = {'mesa': MESA_FACE}
LANDMARK = {'rocks-mesa': mesa_landmark}
GROWS = {'rocks-mesa': ('dry grass', 'thornbush', 'low shrub')}
SHINE = {}
UNDERFOOT = {}
