"""python cities/tsonac/interior/paint.py OUT [name...]   The rooms' sheets: Tsonac's own settings for the shared painters.

The quarry is the streets' (kits/arnesian/sleeper_maps.py). Indoors no rain falls, so the same stone is dry, rubbed and without moss.
`slab` and `rock` are painted here: a dressed face without a joint, and the raw break of a hill, are not walls of blocks.
"""
import hashlib, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'kits/core'))
import numpy as np                                      # noqa: E402
from sheets import field, glass, metal, soft, trim, wood      # noqa: E402
from sheets.field import N, cavity, ease, grain, mix, noise      # noqa: E402
from sheets.masonry import Plaster, Stone, of, plaster, stone      # noqa: E402

WALL = Stone(base=(129, 117, 100), pale=(168, 156, 136), joint=(103, 91, 74), others=(((116, 105, 89), .28), ((147, 133, 112), .16)), grain='rock_08',
             high=(.30, .52), long=(.48, 1.15), split=.10, gap=.0095, deep=.009, flush=.10, proud=.006, tilt=.004, rough=.0032, corner=.026, crooked=.005,
             chips=.50, pits=.38, tool='peck', tooled=.32, belly=.006, stain=.55, vary=.55, shine=.14, depth=.75, seed=11)
STONES = dict(
    ashlar=WALL,
    rubble=of(WALL, base=(126, 113, 93), others=(((112, 100, 82), .3), ((144, 128, 104), .15)), joint=(116, 103, 84), grain='quarry_wall', high=(.18, .33), long=(.24, .66), split=0, gap=.018, deep=.016,
              proud=.012, tilt=.008, rough=.0045, corner=.045, crooked=.012, chips=.6, pits=.3, tool='none', flush=.15, shine=.08, seed=12),
    flags=of(WALL, base=(126, 113, 92), pale=(164, 150, 126), others=(((115, 104, 86), .3),), joint=(98, 86, 68), grain='rock_05', high=(.57, .92), long=(.65, 1.40), split=0, gap=.0085, deep=.006, crooked=.004, proud=.0025, tilt=.0022, rough=.0014, corner=.026,
             chips=.35, pits=.3, tool='none', vary=.5, worn=.75, shine=.2, depth=.5, seed=13),
    paving=of(WALL, base=(122, 110, 91), pale=(160, 147, 124), joint=(98, 86, 67), others=(((110, 100, 83), .3), ((138, 125, 102), .15)), grain='rock_05', lay='slabs', slabs=34, split=0, gap=.013, deep=.008, proud=.004,
              tilt=.003, rough=.0018, corner=.034, crooked=.005, chips=.4, pits=.3, tool='none', worn=.7, shine=.18, depth=.55, seed=18),      # the streets' irregular paving, carried indoors
    basalt=of(WALL, base=(116, 111, 102), pale=(134, 129, 119), joint=(80, 74, 63), others=(((102, 99, 93), .3),), grain='rock_01', high=(.39, .65), long=(.5, 1.25), split=0, gap=.011, deep=.010, proud=.010, tilt=.006,
              rough=.0050, corner=.040, crooked=.010, chips=.5, pits=.4, tool='none', vary=.35, moss=.26, mosscolour=(58, 62, 38), wet=.35, seed=14),
    ivory=of(WALL, base=(181, 181, 174), pale=(200, 200, 192), joint=(88, 84, 74), others=(), grain='rock_01', high=(.62, .70), long=(1.1, 1.25), split=0, gap=.005, deep=.003, proud=.001, tilt=.0006, rough=.0009, corner=.010,
             crooked=.0016, chips=.25, pits=.15, tool='none', vary=.12, runs=.7, shine=.3, seed=15))
PLASTERS = dict(
    plaster=Plaster(base=(169, 162, 146), under=(134, 121, 101), grain='white_plaster_rough_01', relief=.0016, drift=.05, wave=.003, flaked=.02, fallen=0., cracks=.35, seed=16),
    velothi=Plaster(base=(90, 80, 72), under=(124, 112, 98), grain='clay_plaster', relief=.0018, drift=.08, wave=.002, flaked=.01, fallen=0., cracks=.2, ribs=1., shine=.22, seed=17))
TIMBER = wood.Wood(base=(122, 94, 66), grey=.30, smoke=.12, wear=.45, checks=.55, knots=4., tool='adze', seed=17)      # jungle hardwood, a little smoked

# Linear albedo. The concept's stone is a grey tan with a warm bloom and near black pits.
TAN = np.array([.178, .143, .102], 'f4')
PALE = np.array([.300, .255, .192], 'f4')
UMBER = np.array([.088, .068, .048], 'f4')


def _stone(seed, detail, tone, dark=.5):
    """Colour of dressed stone from its grain. tone is a per pixel shift, about -1..1."""
    c = mix(TAN, PALE, ease(tone + .45 * noise(seed, 3, 40), -1.3, 1.6))
    warm = noise(seed + 5, 2, 18)
    c = c * (1 + .07 * warm[..., None] * np.array([1.0, .35, -.35], 'f4'))
    return c * np.clip(detail, .35, 1.7)[..., None] ** (1 + dark)


def slab(seed=51):
    """Dressed stone with no joints: benches, piers, lintels, treads. Kept pale so vertex colour can tint it."""
    det, hd = grain('rock_08')
    d2, h2 = grain('rock_05')
    k = ease(noise(seed, 2, 10), -.5, .5)
    det = det * (1 - k) + d2 * k
    hd = hd * (1 - k) + h2 * k
    c = _stone(seed + 20, det, .55 * noise(seed + 1, 2, 9) + .2, -.25)
    # Fine diagonal dressing left by a toothed chisel.
    y, x = np.mgrid[0:N, 0:N].astype('f4')
    comb = np.sin(2 * np.pi * (x * 84 + y * 60) / N + 1.6 * noise(seed + 4, 3, 22))
    comb *= ease(noise(seed + 6, 2, 14), -.3, 1.2)
    h = .0024 * hd + .00030 * comb
    pits = ease(-noise(seed + 30, 60, 420, .7), 1.4, 2.3)
    h -= .0022 * pits
    c *= (1 - .22 * pits + .02 * comb)[..., None]
    return c, h.astype('f4'), .16, 4.0


def rock(seed=111):
    """The fresh and the old break of the hill, for the cut."""
    det, hd = grain('rock_05')
    d2, h2 = grain('quarry_wall')
    k = ease(noise(seed, 2, 12), -.4, .8)
    y, x = np.mgrid[0:N, 0:N].astype('f4') * (2 * np.pi / N)
    bend = noise(seed + 6, 2, 10) * 1.1
    pick = np.maximum(0, np.sin(46 * x + 30 * y + bend)) ** .6 * ease(noise(seed + 7, 5, 30), -.5, .6)      # slanting pick marks, where the break is fresh
    big = noise(seed + 4, 2, 14, 1.8)
    h = .010 * hd * (1 - k) + .012 * h2 * k + .024 * big + .0055 * pick * (1 - k)
    c = _stone(seed + 20, det * (1 - k) + d2 * k, .5 * (1 - k) + .5 * noise(seed + 1, 3, 20) - .2, .15)
    c = mix(c, UMBER, .55 * ease(-cavity(h.astype('f4'), 9), .3, 1.3))
    c = mix(c, PALE * 1.15, .35 * ease(cavity(h.astype('f4'), 5), .3, 1.2) * (1 - .6 * k))
    return c * 1.35, h.astype('f4'), .10, 4.0


METALS = (metal.of(metal.BRONZE, green=.30, blows=9., dents=.5, rub=.45, seed=21), metal.of(metal.IRON, rust=.30, seed=22))      # a beaten lamp in damp air, and a hinge


def bits():
    """The small things' sheet: the shared bronze and iron in its upper corners, clay and rope below as `trim` paints them."""
    c, h, s, m = trim.SHEETS['bits']()
    n = N // 2
    for i, look in enumerate(METALS):
        q = (slice(0, n), slice(i * n, (i + 1) * n))
        for a, b in zip((c, h, s), metal._metal(look, n, 2 * n, 1.)):       # its plate, a metre square
            a[q] = b[:n]
    return c, h, s, m


# The diagonal reed lattice that the streets show in every window, here with scraped horn behind it and the day behind that.
PANE = glass.Window(pattern='lozenge', panes=(6, 6), tints=(((168, 146, 104), .32), ((206, 188, 148), .18), ((126, 112, 74), .22), ((92, 98, 66), .16), ((150, 104, 58), .12)), lead=(84, 62, 40), bar=.016, raised=.010, clear=.2, tilt=.6, lamp=(222, 200, 160),
                    inside=.75, even=.0, dirt=1., seed=23)


OWN = dict(slab=(slab, .35), rock=(rock, .75))      # and how far each is brought to the depth of the game's own stone
ALL = {**{k: ('stone', v) for k, v in STONES.items()}, **{k: ('plaster', v) for k, v in PLASTERS.items()}, 'timber': ('timber', TIMBER),
       'slab': ('own', None), 'rock': ('own', None), **{k: ('trim', None) for k in trim.SHEETS}, 'bits': ('bits', METALS), 'glass': ('glass', PANE), 'soft': ('soft', soft.Soft())}
USES = dict(stone=('masonry.py',), plaster=('masonry.py',), timber=('wood.py',), own=(), trim=('trim.py', 'carve.py'), bits=('trim.py', 'metal.py'), glass=('masonry.py', 'glass.py'), soft=('soft.py',))


def mark(name):
    kind, look = ALL[name]
    return hashlib.sha256((Path(__file__).read_bytes() if kind == 'own' else b'') + b''.join((ROOT / 'kits/core/sheets' / f).read_bytes() for f in ('field.py', *USES[kind])) + repr(look).encode()).hexdigest()


def one(job):
    out, name = job
    kind, look = ALL[name]
    r = dict(stone=stone, plaster=plaster, timber=wood.timber, bits=lambda _: bits(), glass=lambda k: glass.window(k, 512), soft=soft.soft)[kind](look) if look else (OWN[name][0] if kind == 'own' else trim.SHEETS[name])()
    if kind == 'own':
        shine = r[2] if np.ndim(r[2]) else np.full(r[1].shape, r[2], 'f4')
        r = (*field.develop(np.asarray(r[0], 'f4').clip(0, 1), r[1], shine, r[3], 'stone', OWN[name][1]), r[3])
    field.save(out, name, *r[:4], **({} if len(r) < 5 else {'glow' if kind == 'glass' else 'alpha': r[4]}))
    (Path(out) / f'{name}.key').write_text(mark(name))
    return name


def main(out, *names):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    todo = [(str(out), n) for n in (names or ALL) if names or not (out / f'{n}.key').exists() or (out / f'{n}.key').read_text() != mark(n)]
    with ProcessPoolExecutor(3) as p:
        for n in p.map(one, todo):
            print('painted', n, flush=True)
    if {n for _, n in todo} & {'ashlar', 'rubble', 'basalt', 'trim', 'reed'}:      # what stands out of a wall follows what is painted on it
        from sheets import raised
        raised.main({k: STONES[k] for k in ('ashlar', 'rubble', 'basalt')}, dict(rubble=.62))


if __name__ == '__main__':
    main(*sys.argv[1:])
