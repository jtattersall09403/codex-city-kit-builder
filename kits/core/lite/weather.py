"""Weather that belongs to a place on a building, in vertex colour: no sheet, no draw, seconds for a city.

    from lite import weather
    CLIMATE = weather.Climate(damp=1.6, moss=.5, runs=.6)
    weather.apply(piece, CLIMATE, foot=lambda x, y: 0., sills=[(x0, x1, y, z, 1.2)], fires=[(x, y, z, 1.5)])

A tiling sheet can hold only what is true of every metre: grain, pores, small chips. Damp climbs from the ground, rain
draws a stain below a sill, soot gathers over a fire, salt leaves a line where the tide stops. Those have a PLACE.
From Gideon's soiling (kits/materials/soiling.py: how thirsty each material is, and which way dirt turns its colour) and
Tsonac's rooms and streets (the damp foot, the smoked ceiling).

It can only be seen where there are corners to colour. Cut a wall at 0.7 m and 1.7 m above its foot, and below each sill:
4 triangles for each cut on a plain wall. `cuts` gives the heights. A room's wall and floor want a row of corners every
half metre, or they stay as new as the sheet, and readers call the room bare however much stands in it.
"""
from dataclasses import dataclass
import numpy as np

# How much dirt a material takes, and how warm it turns (-1 cool and grey, 1 brown). Measured by eye on Gideon.
TAKES = dict(stone=(1., .05), rough=(1.13, -.3), brick=(1.08, .8), plaster=(1.15, .46), timber=(.75, .55), old=(.86, -.28), end=(.98, .23),
             metal=(.55, -.5), tile=(.88, .8), reed=(.88, .52), cloth=(.62, .04), leaf=(.40, -.6), glass=(.45, -.28))


@dataclass(frozen=True)
class Climate:
    """One city's weather. Heights in metres, shares from 0 to 1."""
    damp: float = 1.2                   # how high the damp climbs
    foot: float = .5                    # how dark it is at the ground
    green: float = .25                  # how green the damp is
    runs: float = .4                    # stains drawn down by rain
    dust: float = .1                    # lying on what faces up
    moss: float = .1                    # green on what faces up and stays wet
    bleach: float = .15                 # faded where the sun falls
    sun: tuple = (.5, -.6, .6)          # towards the sun
    tide: tuple = ()                    # (height, width) of a salt line on what stands in water
    soot: float = .7
    depth: float = 1.7                  # the whole pass, lighter or heavier: 1 is hardly seen, 2 is a neglected town
    patch: float = .12                  # slow, uneven change over metres, so two bays never match
    salt: float = 0.                    # indoors above all: the damp ends in an uneven line, and leaves a pale one there (.8 for clay by water)
    stains: float = 0.                  # floors dark in patches where things stood and feet went (.5)


def cuts(climate, foot, top):
    """Where to cut a wall so its damp can be seen."""
    return [z for z in (foot + .45 * climate.damp, foot + 1.15 * climate.damp) if z < top - .3]


def ease(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def factor(P, N, climate, kind='stone', foot=0., sills=(), fires=(), indoors=False):
    """The colour to multiply by, for points and normals in the place's own metres."""
    P, N = np.asarray(P, float), np.asarray(N, float)
    gain, warm = TAKES[kind]
    x, y, z = P.T
    nz = N[:, 2]
    a = np.sin(2.13 * x + 1.11 * y + 1.64 * z)
    b = np.sin(6.72 * y - 4.59 * x + 2.06 * z + 1.6 * a)
    c = np.sin(18.7 * x + 23.8 * y + 1.37 * z + 2.4 * b)
    patch = .55 + .22 * a + .15 * b + .08 * c
    high = z - (foot(x, y) if callable(foot) else foot)
    side = 1 - np.abs(nz)
    K = np.ones((len(P), 3))

    def lay(amount, colour):
        nonlocal K
        t = np.clip(gain * amount, 0, .92)[:, None]
        K = K * (1 - t * (1 - np.asarray(colour, float)))

    brown = np.array((.50, .44, .36)) + warm * np.array((.06, 0, -.05))
    lay(climate.patch * patch * 1.6, brown)
    d = np.exp(-np.maximum(high, 0) / max(climate.damp * .45, .05)) * (.65 + .35 * patch / .55)
    lay(climate.foot * d * (.35 + .65 * side), brown * (1 - climate.green) + np.array((.36, .46, .26)) * climate.green)
    if not indoors:
        if climate.runs:
            lay(climate.runs * .55 * (.5 + .5 * np.sin(13.7 * x - 11.5 * y + .86 * a)) ** 2 * side, (.52, .50, .44))
        if climate.moss:
            lay(climate.moss * ease(nz, .35, .85) * (.4 + .9 * patch) * (.5 + .5 * d + .3), (.48, .58, .28))
        if climate.bleach:
            s = np.asarray(climate.sun, float) / np.linalg.norm(climate.sun)
            K = K * (1 + climate.bleach * .35 * np.clip(N @ s, 0, 1))[:, None]
        if climate.tide:
            t = np.exp(-((z - climate.tide[0]) / climate.tide[1]) ** 2)
            lay(1 - ease(z, climate.tide[0] - climate.tide[1], climate.tide[0]), (.42, .44, .36))
            K = K * (1 + .30 * t)[:, None]
    if climate.salt:
        q = climate.salt * np.exp(-((high - climate.damp * (.45 + .10 * a + .07 * b)) / .045) ** 2) * side * (high > .05)
        lay(q * .3, brown * (.4, .4, .4)); K = K * (1 + .45 * q)[:, None]
    if climate.stains:
        lay(climate.stains * ease(np.sin(1.7 * x + 2.3 * np.sin(.9 * y)) * np.sin(1.4 * y - 1.9 * np.sin(1.1 * x)) + .2 * b, .15, .6) * ease(nz, .6, .9), (.58, .52, .46))
    lay(climate.dust * ease(nz, .5, .95) * patch, (.72, .66, .54))
    for x0, x1, sy, sz, fall in sills:                      # rain off the two ends of a sill, less in the middle
        near = np.exp(-(np.minimum(np.abs(x - x0), np.abs(x - x1)) / .22) ** 2) + .35 * ((x > x0) & (x < x1))
        lay(.75 * np.maximum(climate.runs, .2) * near * ease(sz - z, -.02, .02) * np.exp(-np.maximum(sz - z, 0) / fall) * (np.abs(y - sy) < .5) * side, (.42, .40, .34))
    for fx, fy, fz, reach in fires:                         # soot climbs and spreads: a cone above the fire
        up = np.maximum(z - fz, 0)
        w = .25 * reach + .45 * up
        lay(climate.soot * np.exp(-((x - fx) ** 2 + (y - fy) ** 2) / w ** 2) * np.exp(-up / (1.6 * reach)) * ease(z - fz, -.1, .15), (.20, .18, .17))
    return np.clip(np.where(K < 1, np.maximum(K, .05) ** climate.depth, K), .06, 1.15)


def apply(mesh, climate, kinds=None, **where):
    """Multiply a Mesh's vertex colour. kinds: {material: a key of TAKES}. A material not named is taken for stone."""
    kinds = kinds or {}
    for mat, lot in mesh.parts.items():
        for i, (P, UV, C, N) in enumerate(lot):
            k = factor(P.reshape(-1, 3), N.reshape(-1, 3), climate, kinds.get(mat, 'stone'), **where)
            lot[i] = (P, UV, np.clip(C * k.reshape(P.shape), 0, 1), N)
    return mesh
