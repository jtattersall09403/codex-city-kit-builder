"""Beach sand: wind ripples that fork and die, broken shell, damp in the hollows. From the wreck-timber kit.

    colour, height, shine, metres = sand.sand(1024, colour=(.42, .36, .265))          # 3 m of beach, linear colour
"""
import math
import numpy as np
from . import field


def sand(n=1024, colour=(.42, .36, .265), shell_=(.70, .66, .58)):
    """Beach sand, 3 m: wind ripples that fork and die, broken shell, damp in the hollows. The library's painters give rock, mud plates or plaster, none of which lies loose."""
    f = lambda s, a, b, k=1., **q: field.noise(s, a, b, k, shape=(n, n), **q); y = (np.arange(n)/n)[:, None]; big, mid, fine = f(61, 2, 8, 1.4), f(62, 10, 60, 1.), f(63, 150, 500, .3); r = np.sin(math.tau*(y*22+.55*big+.12*mid)); fade = field.ease(f(64, 2, 9, 1.2), -.5, .9); shell = field.ease(f(65, 90, 320, .3), 2.5, 2.9)
    h = .006*r*fade+.007*big+.002*mid+.0006*fine+.003*shell; C = np.array(colour, 'f4')*(1+.10*r*fade+.08*big+.07*mid+.09*fine)[..., None]; C = field.mix(C, np.array(shell_, 'f4'), .8*shell); return (*field.develop(C.clip(0, 1).astype('f4'), h.astype('f4'), (.10+0*h).astype('f4'), 3., 'plaster', .8), 3.)
