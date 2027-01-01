"""Tsonac's masonry and its other tiling surfaces. Each function returns (colour, height in metres, shine, metres across)."""
import numpy as np
from .field import N, blur, cavity, courses, ease, grain, mix, noise, scatter

# Linear albedo. The concept's stone is a grey tan with a warm bloom and near black pits.
TAN = np.array([.178, .143, .102], 'f4')
PALE = np.array([.300, .255, .192], 'f4')
UMBER = np.array([.088, .068, .048], 'f4')
MOSS = np.array([.050, .056, .024], 'f4')


def _stone(seed, detail, tone, dark=.5):
    """Colour of dressed stone from its grain. tone is a per pixel shift, about -1..1."""
    c = mix(TAN, PALE, ease(tone + .45 * noise(seed, 3, 40), -1.3, 1.6))
    warm = noise(seed + 5, 2, 18)
    c = c * (1 + .07 * warm[..., None] * np.array([1.0, .35, -.35], 'f4'))
    return c * np.clip(detail, .35, 1.7)[..., None] ** (1 + dark)


def _masonry(seed, heights, widths, source, *, joint=7, lift=.010, proud=.006, tilt=.004, rough=.0028, warp=3.2, corner=16):
    g = np.random.default_rng(seed + 90)
    ident, d, local, count = courses(seed, heights, widths, warp=warp, round_=corner)
    det, hd = scatter(ident, count, seed + 3, *grain(source))
    chips = noise(seed + 7, 8, 90, 1.5)
    edge = d + 2.6 * chips
    bed = ease(edge, 1, joint + 9)
    h = lift * bed + rough * hd
    h += (g.uniform(-1, 1, count) * proud)[ident] * bed
    h += ((g.uniform(-1, 1, count))[ident] * local[..., 0] + (g.uniform(-1, 1, count))[ident] * local[..., 1]) * tilt * bed
    h += .0016 * noise(seed + 8, 8, 50) * bed
    tone = g.normal(0, .75, count)[ident]
    return ident, count, edge, bed, det, h.astype('f4'), tone.astype('f4'), g


def ashlar(seed=11):
    """Large dressed blocks in uneven courses: the wall of every stone room."""
    m = 4.0
    ident, count, edge, bed, det, h, tone, g = _masonry(seed, (150, 262), (240, 560), 'rock_08')
    c = _stone(seed + 20, det, tone, .35)
    rub = ease(cavity(h, 5), .25, 1) * ease(edge, 4, 14)
    c = mix(c, PALE * 1.12, .34 * rub)
    pits = ease(-noise(seed + 30, 60, 420, .7), 1.35, 2.3) * bed
    h -= .0022 * pits
    c *= (1 - .5 * pits)[..., None]
    c = mix(c, UMBER, .86 * (1 - ease(edge, 1, 9)))
    c *= (1 - .16 * ease(noise(seed + 31, 2, 9), .3, 1.8))[..., None]
    return c, h, .13 + .10 * rub, m


def rubble(seed=211):
    """Small split blocks with packed joints: stores, watch rooms and the backs of working rooms."""
    m = 4.0
    ident, count, edge, bed, det, h, tone, g = _masonry(seed, (92, 168), (120, 330), 'quarry_wall', joint=10, lift=.016,
                                                       proud=.012, tilt=.008, rough=.0045, warp=6, corner=24)
    c = _stone(seed + 20, det, tone - .35, .25) * .92
    c = mix(c, np.array([.20, .165, .12], 'f4') * (.8 + .25 * noise(seed + 40, 40, 400, .8)[..., None].clip(-1, 1)), .8 * (1 - ease(edge, 0, 12)))
    c = mix(c, PALE, .25 * ease(cavity(h, 6), .3, 1))
    return c, h, .08, m


def flags(seed=31):
    """Rubbed paving. Traffic has polished the crowns and left dirt in the joints."""
    m = 4.0
    ident, count, edge, bed, det, h, tone, g = _masonry(seed, (290, 470), (330, 720), 'rock_05', joint=5, lift=.007, proud=.0025,
                                                       tilt=.0022, rough=.0011, warp=4.2, corner=22)
    c = _stone(seed + 20, det, .8 * tone - .25, .1)
    worn = ease(noise(seed + 33, 2, 12), -.6, 1.1) * ease(edge, 6, 60)
    c = mix(c, PALE * .98, .26 * worn)
    c = c * np.array([1.0, .965, .90], 'f4')
    c = mix(c, UMBER * .8, .9 * (1 - ease(edge, 0, 8)))
    crack = 1 - ease(np.abs(noise(seed + 36, 3, 14, 1.4)), .004, .02)
    crack *= (g.random(count) < .3)[ident]
    h -= .003 * crack
    c *= (1 - .55 * crack)[..., None]
    return c, h, np.clip(.24 + .42 * worn - .2 * ease(cavity(h, 8), -1, -.2)[..., None][..., 0] * 0, 0, 1) * bed, m


def slab(seed=51):
    """Dressed stone with no joints: benches, piers, lintels, treads. Kept pale so vertex colour can tint it."""
    det, hd = grain('rock_08')
    d2, h2 = grain('rock_05')
    k = ease(noise(seed, 2, 10), -.5, .5)
    det = det * (1 - k) + d2 * k
    hd = hd * (1 - k) + h2 * k
    c = _stone(seed + 20, det, .3 * noise(seed + 1, 2, 12) + .2, .3)
    # Fine diagonal dressing left by a toothed chisel.
    y, x = np.mgrid[0:N, 0:N].astype('f4')
    comb = np.sin(2 * np.pi * (x * 84 + y * 60) / N + 1.6 * noise(seed + 4, 3, 22))
    comb *= ease(noise(seed + 6, 2, 14), -.3, 1.2)
    h = .0024 * hd + .00055 * comb
    pits = ease(-noise(seed + 30, 60, 420, .7), 1.4, 2.3)
    h -= .0022 * pits
    c *= (1 - .42 * pits + .05 * comb)[..., None]
    return c, h.astype('f4'), .16, 4.0


def hide(seed=61, scale=(.25, .17), block=(4/3, .8), worn=.8):
    """Stone carved as a reptile's hide: rows of rounded scales, each lying over the next, worn away in patches, over the joints of the great
    blocks a figure is built of. For colossal heads and gods. scale, block: metres across and high, whole numbers of them in 4 m, rows an
    even number; worn: 0 none, 1.5 half gone."""
    c, h, s, m = slab(); y, x = np.mgrid[0:N, 0:N].astype('f4')*4/N; x = x+.010*noise(seed, 2, 30, 1.2); y = y+.010*noise(seed+1, 2, 30, 1.2); w, t = scale; t = 4/(2*round(2/t)); w = 4/round(4/w)
    edge = np.zeros((N, N), 'f4'); done = np.zeros((N, N), bool); slope = np.zeros((N, N), 'f4')
    for k in (1, 0):
        r = np.floor(y/t)-k; dx = ((x/w+.5*(r % 2)) % 1-.5)*w; dy = y-r*t; d = 1-np.hypot(dx/(w*.53), dy/(t*1.45)); on = (d > 0) & ~done; edge[on] = d[on]; slope[on] = (dy/(t*1.45))[on]; done |= on
    dome = np.clip(edge/.16, 0, 1)**.7*(.62+.38*slope); keep = ease(noise(seed+2, 1, 9, 1.4), -1.7+worn, -.4+worn)
    a, b = block; r = np.floor(y/b); u = (x/a+.5*(r % 2)) % 1; v = (y/b) % 1; joint = np.exp(-(np.minimum(np.minimum(u, 1-u)*a, np.minimum(v, 1-v)*b)/.008)**2)
    dark = np.clip(1-.78*keep*(1-dome)-.80*joint, .08, None)[..., None]; g = (np.clip(noise(seed+3, 2, 20, 1.3), 0, 1.4)*.35*(1-.6*dome*keep))[..., None]
    return (c*dark*(1-g+g*np.array([.72, .86, .50], 'f4'))).astype('f4'), (h+.016*dome*keep-.030*joint).astype('f4'), s, m


def basalt(seed=71):
    """The dark foundation courses under the hill, damp and mossed."""
    m = 4.0
    ident, count, edge, bed, det, h, tone, g = _masonry(seed, (200, 330), (260, 640), 'dark_rock', joint=9, lift=.014, proud=.010,
                                                       tilt=.006, rough=.0050, warp=5, corner=22)
    base = np.array([.105, .099, .089], 'f4') * (1 + .28 * tone[..., None])
    c = base * np.clip(det, .4, 2.2)[..., None]
    c = mix(c, np.array([.12, .112, .098], 'f4'), .5 * ease(cavity(h, 5), .3, 1))
    fine = noise(seed + 42, 90, 700, .5)                 # it creeps out of the joints and thins to a stain, never a blot
    moss = ease(.55 * noise(seed + 41, 3, 24, 1.2) + .55 * fine + 1.25 * (1 - ease(edge, 0, 34)) - .35 * ease(cavity(h, 5), .2, 1), .75, 2.3)
    c = mix(c, .62 * MOSS * (1 + .4 * fine[..., None].clip(-1, 1)), .70 * moss)
    h += .003 * moss
    return c, h, (.42 - .36 * moss) * bed, m


def plaster(seed=91):
    """Lime wash over a clay coat. It has rubbed through at the arrises and flaked in patches."""
    m = 4.0
    det, hd = grain('white_plaster_rough_01')
    d2, h2 = grain('clay_plaster')
    c = np.array([.40, .365, .295], 'f4') * np.clip(det, .5, 1.5)[..., None] ** 1.2
    c = c * (1 + .06 * noise(seed, 2, 16)[..., None] * np.array([1, .6, .1], 'f4'))
    h = .0014 * hd + .0030 * noise(seed + 2, 2, 14, 1.8)
    lost = noise(seed + 3, 4, 260, 1.15)
    gone = .85 * ease(lost, 1.95, 2.25)
    clay = np.array([.245, .195, .135], 'f4') * np.clip(d2, .5, 1.5)[..., None]
    rim = ease(lost, 1.5, 2.0) * (1 - gone)
    c = mix(c, clay, gone)
    c *= (1 - .10 * rim)[..., None]
    h = h - .005 * gone + .0009 * h2 * gone
    crack = 1 - ease(np.abs(noise(seed + 6, 4, 26, 1.2)), .003, .016)
    crack *= ease(noise(seed + 7, 2, 8), .2, 1.2)
    c *= (1 - .45 * crack)[..., None]
    h -= .0016 * crack
    c = mix(c, c * np.array([.78, .66, .50], 'f4'), .55 * ease(noise(seed + 8, 2, 20, 1.2), .5, 2))
    return c, h.astype('f4'), .07, m


def rock(seed=111, picks=1.):
    """The fresh and the old break of the hill, for the cut. picks: how clear the slanting marks of the picks are; near 0 for a wall that has been rubbed by those who live against it."""
    det, hd = grain('rock_05')
    d2, h2 = grain('quarry_wall')
    k = ease(noise(seed, 2, 12), -.4, .8)
    y, x = np.mgrid[0:N, 0:N].astype('f4') * (2 * np.pi / N)
    bend = noise(seed + 6, 2, 10) * 1.1
    pick = np.maximum(0, np.sin(46 * x + 30 * y + bend)) ** .6 * ease(noise(seed + 7, 5, 30), -.5, .6)      # slanting pick marks, where the break is fresh
    big = noise(seed + 4, 2, 14, 1.8)
    h = .010 * hd * (1 - k) + .012 * h2 * k + .024 * big + .0055 * picks * pick * (1 - k)
    c = _stone(seed + 20, det * (1 - k) + d2 * k, .5 * (1 - k) + .5 * noise(seed + 1, 3, 20) - .2, .15)
    c = mix(c, UMBER, .55 * ease(-cavity(h.astype('f4'), 9), .3, 1.3))
    c = mix(c, PALE * 1.15, .35 * ease(cavity(h.astype('f4'), 5), .3, 1.2) * (1 - .6 * k))
    return c * 1.35, h.astype('f4'), .10, 4.0


def ivory(seed=131):
    """Fine jointed Ayleid stone, pale and cold, far older than the town."""
    m = 4.0
    ident, count, edge, bed, det, h, tone, g = _masonry(seed, (330, 350), (560, 640), 'rock_01', joint=3, lift=.003, proud=.001,
                                                       tilt=.0006, rough=.0009, warp=.8, corner=5)
    c = np.array([.47, .475, .44], 'f4') * np.clip(det, .5, 1.5)[..., None] ** 1.4 * (1 + .05 * tone[..., None])
    run = noise(seed + 5, 2, 60, 1.2, 7)                                # rain marks run down
    c = mix(c, np.array([.16, .18, .155], 'f4'), .5 * ease(run, .4, 2.2))
    c = mix(c, UMBER, .7 * (1 - ease(edge, 0, 5)))
    return c, h, .3, m


def velothi(seed=151):
    """Charred brown Velothi shell plaster, ridged by hand."""
    det, hd = grain('clay_plaster')
    y = np.mgrid[0:N, 0:N][0].astype('f4')
    rib = np.sin(2 * np.pi * (y * 18 / N) + .8 * noise(seed, 2, 9)) * ease(noise(seed + 9, 2, 12), -1.2, .8)
    c = np.array([.098, .078, .062], 'f4') * np.clip(det, .5, 1.6)[..., None] ** 1.6 * (1 + .12 * rib)[..., None]
    c = mix(c, np.array([.20, .165, .125], 'f4'), .5 * ease(noise(seed + 3, 3, 60), .8, 2))
    return c, (.0055 * rib + .0018 * hd).astype('f4'), .22, 4.0


def timber():
    """The town's indoor timber by the shared recipe: a brown jungle hardwood, adzed, a little smoked, never oiled."""
    from . import wood
    return wood.timber(wood.Wood(base=(122, 94, 66), grey=.30, smoke=.12, wear=.45, checks=.55, knots=4., tool='adze', seed=17))


SHEETS = dict(ashlar=ashlar, rubble=rubble, flags=flags, slab=slab, basalt=basalt, plaster=plaster, rock=rock, ivory=ivory,
              velothi=velothi, timber=timber)
