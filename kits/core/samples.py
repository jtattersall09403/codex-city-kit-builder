"""One small sample of each solved covering, laid by its library call: what `python tools/solved.py pictures` draws and measures for the page.

Each sample gives (Mesh, eye, aim, what its cost is counted on: (triangles, amount, unit))."""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lite import cover, craft, mesh  # noqa: E402
from lite.mesh import Mesh  # noqa: E402
from sheets import fibre, moss, wood  # noqa: E402

FIBRE, WOOD, MOSS = 'Fibre', 'Wood', 'Moss'
SHEETS = {FIBRE: lambda: fibre.sheet(fibre.Fibre()), WOOD: lambda: wood.timber(wood.Wood()), MOSS: moss.moss}
CUTOUT = (FIBRE, MOSS)
F, W = fibre.stock(FIBRE), craft.Stock(WOOD, wood.rows(), wood.METRES)


def ready():
    mesh.TILE.update({FIBRE: 2., WOOD: 2., MOSS: 1.})


def thatch():
    m, p = Mesh(), [(0, 0), (5, 0), (5, 3.6), (0, 3.6)]
    n = m.count
    cover.thatch_roof(m, p, 2.2, lambda d: d*1.05, F, gables=(1, 3), wood=W)
    return m, (8.6, -6.4, 3.0), (2.4, 1.2, 2.9), (m.count-n, 2*6.0*3.5, 'm2 of roof')


def side(k):
    """Half an upturned boat."""
    return lambda u, t: np.array([-.5+6*u, k*(1.9*math.sin(math.pi*(.10+.80*u))**.5*math.cos(t*math.pi/2)), 1.9+(1.75+.5*(2*u-1)**2)*math.sin(t*math.pi/2)])


def shingles():
    m = Mesh()
    for k in (-1, 1):
        cover.shingles(m, side(k), W, out=lambda u, t, k=k: (0, k*math.cos(t*math.pi/2), .3+math.sin(t*math.pi/2)), seed=k+2)
    n = m.count
    craft.bent(m, [side(1)(u, 1)+[0, 0, .07] for u in np.linspace(0, 1, 9)], .16, .10, W, 'beam0')
    return m, (8.2, -7.0, 3.2), (2.4, 0, 2.6), (n, 32., 'm2 of roof')


def hull():
    """The same call on a curved roof, as an upturned boat: a roof shape is never a reason to lay thatch by hand."""
    m = Mesh()
    for k in (-1, 1):
        cover.thatch(m, side(k), F, out=lambda u, t, k=k: (0, k*math.cos(t*math.pi/2), .3+math.sin(t*math.pi/2)), seed=k+2)
    cover.ridge(m, [side(1)(u, 1)+[0, 0, .1] for u in np.linspace(0, 1, 9)], F)
    return m, (8.2, -7.0, 3.2), (2.4, 0, 2.6), (m.count, 32., 'm2 of roof')


def reed():
    m = Mesh()
    cover.reed_wall(m, (0, 0), (3.6, 0), 0, 2.1, F)
    return m, (2.6, -3.4, 1.6), (1.8, 0, 1.0), (m.count, 3.6, 'm of wall')


def mat():
    m = Mesh()
    cover.mat(m, (0, 0), (2.6, 0), .5, 1.32, F, sag=.10)
    n = m.count
    craft.member(m, (-.2, 0, 1.86), (2.8, 0, 1.86), .07, .07, W, 'beam1')
    return m, (2.2, -2.6, 1.5), (1.3, 0, 1.15), (n, 2.6*1.32, 'm2')


def wattle():
    m = Mesh()
    cover.wattle(m, (0, 0), (2.4, 0), 0, 1.1, F, W)
    return m, (1.9, -1.9, 1.3), (1.2, 0, .55), (m.count, 2.4*1.1, 'm2')


def boards():
    m = Mesh()
    cover.boards(m, (0, 0), (1, 0), (0, 1), 3.4, 2.6, .5, W)
    return m, (3.6, -2.2, 2.0), (1.7, 1.2, .4), (m.count, 3.4*2.6, 'm2')


def hanging_moss():
    m = Mesh()
    craft.member(m, (0, 0, 2.4), (3., .2, 2.5), .16, .14, W, 'beam0')
    n = m.count
    P = [np.array([x, .07*x, 2.38+.03*x]) for x in np.random.default_rng(2).normal(1.5, .7, 34).clip(.1, 2.9)]
    cover.moss(m, P, MOSS)
    return m, (2.4, -3.0, 1.8), (1.5, 0, 1.95), (m.count-n, len(P), 'lock')


def timber():
    m = Mesh()
    craft.member(m, (0, 0, 0), (0, 0, 2.2), .24, .24, W, 'beam0', seed=1)
    craft.member(m, (-.6, 0, 1.9), (1.9, 0, 1.9), .18, .22, W, 'beam1', seed=2)
    craft.member(m, (.1, 0, 1.1), (.9, 0, 1.82), .13, .15, W, 'beam0', seed=3)
    n = m.count
    craft.lashing(m, (0, 0, 1.9), (0, 0, 1), .25, .25, 5, .022, F)
    craft.rope(m, craft.sag((1.6, 0, 1.8), (.1, -.13, .5), .2), .02, F)
    return m, (1.9, -2.3, 1.7), (.5, 0, 1.35), (n, 3, 'timber')


def rope():
    m = Mesh()
    craft.member(m, (0, 0, 0), (0, 0, 1.2), .2, .2, W, 'beam0')
    n = m.count
    craft.lashing(m, (0, 0, .8), (0, 0, 1), .21, .21, 6, .022, F)
    craft.turns(m, (0, 0, .35), (0, 0, 1), .21, .21, 5, .02, F)
    craft.rope(m, craft.sag((.12, 0, .8), (1.3, .3, .9), .3), .022, F)
    return m, (.9, -1.4, 1.0), (.4, 0, .62), (m.count-n, 3, 'binding')


KINDS = dict(thatch=thatch, hull=hull, shingles=shingles, reed=reed, mat=mat, wattle=wattle, boards=boards, moss=hanging_moss, timber=timber, rope=rope)
