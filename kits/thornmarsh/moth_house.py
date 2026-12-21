"""Legion masonry facing for the four occupied Thornmoth buildings.

A reusable bay and a returned quoin dress the existing imperial shell. The
inherited tiled hip, load leaf, jambs, light sockets and storey datums survive.
All changes live outside the room. Metres, -Y faces the drill ground.
"""
from functools import partial
from math import cos, pi, sin

from house import BAY, RISE

ROLES = ('MothCaptain', 'MothArms', 'MothBond', 'MothBarracks')


def _corner(f):
    """Long and short stones turn alternate courses about the outside arris."""
    count = 3 if f.lod else 10
    for j in range(count):
        dx, dy = (.502, .389) if j % 2 else (.389, .502)
        # At a front right corner the interior is -X,+Y. A 165 mm toe covers
        # the junction between two adjacent facing skins.
        f.box('freestone', .165 - dx / 2, dy / 2 - .165, (j + .5) * RISE / count,
              dx, dy, RISE / count - .004, .014, exposed=True)
    f.hit(.018, -.018, RISE / 2, .292, .292, RISE)


def _bars(f):
    # Front of pane at +.160. Put the fixed ironwork outside the oak
    # glazing bars, with both rails socketed into the jamb stones.
    for z in (1.175, 2.283):
        f.box('iron', 0, -.081, z, 1.368, .071, .069, .008)
    for j in range(-3, 4):
        x = j * .146
        f.box('iron', x, -.119, 1.73, .041, .046, 1.517, .006)
        if not f.lod:
            for z in (1.175, 2.283):
                f.beam('iron', (x, -.077, z), (x, -.158, z), .059, rounds=7)
    f.hit(0, -.084, 1.73, 1.16, .124, 1.44)


def _colours(f):
    """Three woven pennants tied to the retained iron standard sockets."""
    for x in (-1.2, 1.2):
        f.box('iron', x, -.236, 3.13, .099, .412, .107, .011)
        f.box('iron', x, -.138, 3.13, .213, .121, .225, .012)
    f.beam('drift', (-1.38, -.39, 3.13), (1.38, -.39, 3.13), .074, rounds=9)
    for j in (-1, 0, 1):
        x = .686 * j
        depth = .471 if j else .631
        # An asymmetric hem keeps all pieces clear of the load opening.
        f.slab('madder' if j else 'wicker',
               [(x-.267, 3.091), (x-.09, 3.091-depth), (x+.259, 3.091)], -.393, .017)
        f.box('cord', x, -.392, 3.095, .557, .049, .056, .007)
        if not f.lod:
            for k in (-.206, 0., .206):
                f.beam('cord', (x+k, -.39, 3.048), (x+k, -.39, 3.161),
                       .031, rounds=6)
            for k in (-.267, .259):
                f.beam('cord', (x+k, -.401, 3.091), (x-.09, -.401, 3.091-depth),
                       .022, rounds=6)
    f.hit(0, -.312, 3.122, 2.731, .237, .116)


def _issue(f, role):
    """Fixed joinery keyed into the masonry right of the load door."""
    x = 1.236
    f.box('oak', x, -.139, 1.65, .432, .151, .998, .018, hit=True)
    for z in (1.256, 2.044):
        f.box('iron', x, -.222, z, .458, .054, .071, .008)
        if role == 'MothArms':
            from polish import stud
            for s in (-1, 1):
                u = x + s * .159
                stud(f, 'bronze', (u, -.233, z), (u, -.265, z), .04,
                     rounds=16 if f.lod else 8, compact=True)
            f.hit(x, -.234, z, .464, .064, .077)
        elif not f.lod:
            for s in (-1, 1):
                u = x + s * .159
                f.beam('bronze', (u, -.233, z), (u, -.265, z), .04, rounds=7)
    if role == 'MothArms':
        # A buckler and boss identify the quartermaster's issue point.
        with f.at(x, -.213, 1.65, axes=((1, 0, 0), (0, 0, -1), (0, 1, 0))):
            from buckler import shield
            shield(f, practice=False)
        # Keep the metal rim overhanging the board hittable independently
        # of the small proud boss. Leave the load opening untouched.
        f.hit(x, -.232, 1.65, .486, .092, .31)
        f.hit(x, -.232, 1.65, .386, .092, .486)
        f.hit(x, -.31, 1.65, .206, .08, .206)
        return
    elif role == 'MothBond':
        # Hooped iron field on the jamb. The leaf itself belongs to the
        # inherited portal pair, with the lock bound by the game record.
        f.box('iron', x, -.225, 1.65, .291, .061, .376, .012)
        f.arch('iron', x, -.225, 1.825, .072, .039, .047, 9, rise=.102, key=False)
        f.box('bronze', x, -.267, 1.661, .053, .046, .122, .007)
    else:
        for z in (1.417, 1.614, 1.811):
            for k in (-.113, .113):
                f.beam('oak', (x+k, -.195, z), (x+k, -.346, z+.049), .055, rounds=7)
    f.hit(x, -.268, 1.65, .415, .159, .491)


def _facing(f, role=None, bars=False):
    # 103 mm exposed depth leaves the original dressed jambs, shutters,
    # splash course and projecting capitals proud of the fieldstone.
    half = .924 if role else .757
    for sign in (-1, 1):
        x = sign * (.8 + half / 2)
        f.box('ashlar', x, -.029, 1.838, 1.6-half, .148, 2.853, .009,
              hit=True, exposed=True)
    if not role:
        f.box('ashlar', 0, -.028, .671, 2*half, .143, .483, .009,
              hit=True, exposed=True)
        if bars:
            _bars(f)
    # Keep the old segmented arches visible and close the field behind
    # the arch. The infill sits behind the leaf fanlight and window tympanum.
    top = 2.29 if role else 2.45
    f.box('ashlar', 0, .04, (top+3.26)/2, 2*half, .137, 3.26-top, .007)
    f.box('patina', 0, -.078, 3.28, BAY-.003, .295, .104, .011, drip=True)
    if role == 'MothCaptain':
        _colours(f)
    elif role:
        _issue(f, role)


def dress(lib, put, b):
    """Call after house.assemble with the same building-local put callback."""
    role = b['id']
    if role not in ROLES or (b['style'], b['w'], b['d'], b['levels']) != ('imperial', 3, 2, 2):
        raise ValueError('Thornmoth requires a known two-storey imperial 3 by 2 shell')
    light = 'TmGaolBars' if role == 'MothBond' else 'TmFortBay'
    entry = 'Tm' + role + 'Jamb'
    lib.setdefault('TmFortReturn', _corner)
    lib.setdefault(light, partial(_facing, bars=role == 'MothBond'))
    lib.setdefault(entry, partial(_facing, role=role))
    for j in range(4):
        a = j*pi/2
        n, d = (3, 2) if j % 2 == 0 else (2, 3)
        v = -d * BAY / 2

        def emit(key, u, h):
            put(key, u*cos(a) - v*sin(a), u*sin(a) + v*cos(a), h, a)

        for level in (0, 1):
            emit('TmFortReturn', n*BAY/2, level*RISE)
            for i in range(n):
                emit(entry if level == j == 0 and i == 1 else light,
                     (i-(n-1)*.5)*BAY, level*RISE)
