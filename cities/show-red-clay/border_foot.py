"""The foot of Stormhold: Dunmer stone on two shelves with a bridge between, an Argonian's round house below, the elves' white arch behind the fall."""
import math

from base import DEG, Scene, np
import border
import clay
import earth
import houses
import yard
from lite import wares, works
from lite.mesh import Mesh
from stock import BORDER, DUNMER, DYES, FIBRE, GLASS_, METAL, OCHRE, SHELF, SLIP, TROD, WHITE, WOOD


def ground(x, y): return .05*np.sin(x*.4)*np.sin(y*.3)-1.5*np.exp(-((x-2.6)/2.2)**2)*np.clip((14-y)/3, 0, 1)*np.clip((y+40)/4, 0, 1)-1.3*np.exp(-((x-2.6)/6.)**2-((y-7.5)/4.)**2)


def make():
    sc = Scene('border_foot', (200, 200)); sc.hour = 'forenoon'; sc.ground = ground; Z = 5.4
    w = border.stone('ShelfWest', 70); border.stone_block(w, (-10.5, 9.), 17., 9., Z, course=(3.2,), crown=.4, ribs=False); border.stone_stair(w, (-19.6+1., -2.8, 0), (-19.6+1., 6.0, Z+.15), 2.2); w.b.put(border._lean((-19.4, 9., -.8), (4., 9., Z+.95), .02), k=0.)
    w.b.dig(clay.block((-18.6, 5.2, Z+.7), (2.2, 1.6, 1.2), 0, .02), k=0.); w.b.dig(clay.block((-1.7, 8.2, Z+.7), (2.4, 1.7, 1.2), 0, .02), k=0.); w.b.flat(clay.block((-10.8, 9., Z-.1), (18.6, 7.4, .3), 0, .01)); w.m.solid((-19.4, 9., Z/2), (4., 9., Z)); sc.site(w, 5200, h=.16)
    h = border.stone('Hall', 71); border.stone_block(h, (-12.2, 9.8), 9., 6.2, 4.4, Z, .075, course=(3.5,), steps=2, horns=True); border.stone_door(h, (-12.2, 6.68, Z+.05), -90*DEG, id='red-clay/hall/out'); [border.slit(h, (x, 6.95, Z+1.9), -90*DEG) for x in (-15., -9.4)]; border.slit(h, (-7.96, 9.8, Z+1.9), 0.); sc.site(h, 7000, h=.12)
    t = border.stone('Tower', 72); border.stone_block(t, (-3.9, 10.9), 4.8, 4.8, 10.2, Z, .055, course=(3.6, 7.2), steps=2, horns=True); [border.slit(t, (-3.9, 8.68+.055*q, Z+q), -90*DEG) for q in (2.0, 5.4, 8.4)]; border.slit(t, (-1.88, 10.9, Z+5.4), 0.); sc.site(t, 6200, h=.12)
    e = border.stone('ShelfEast', 73); border.stone_block(e, (12.6, 9.6), 13., 8., Z, course=(3.2,), crown=.4, ribs=False); e.b.dig(clay.block((6.9, 8.2, Z+.7), (2.4, 1.7, 1.2), 0, .02), k=0.); e.b.flat(clay.block((12.6, 9.6, Z-.1), (11.6, 6.6, .3), 0, .01)); border.stone_block(e, (14.8, 10.4), 5.6, 5.6, 5.6, Z, .07, course=(3.6,), steps=2, horns=True); [border.slit(e, (14.8, 7.72+.07*q, Z+q), -90*DEG) for q in (2., 4.9)]; sc.site(e, 7500, h=.15)
    sc.small('Span', border.span((-2.5, 8.2, Z+.06), (7.2, 8.2, Z+.06), 1.7, .35), (0, 0, 0, 0))
    c = earth.Site('Cliff', 74, DUNMER, BORDER, uneven=(.55, 5.), hand=(.06, 1.1), rain=(.30, 1.9)); c.b.flat_ = None; c.b.put(clay.block((-9., 18.5, 5.), (24., 8., 13.), 0, 1.2), clay.block((14.5, 18.5, 5.), (20., 8., 12.), 0, 1.2), clay.block((2.6, 21.5, 5.4), (9., 4., 11.4), 0, .8), k=1.2); c.b.rule(lambda C, n: n[:, 2] > .6, TROD, (.62, .72, .46)); c.b.rule(lambda C, n: n[:, 2] > -2, 'RcMud', (.86, .84, .86)); c.m.solid((-9., 18.5, 5.), (23., 7.4, 12.6)); c.m.solid((14.5, 18.5, 5.), (19., 7.4, 11.6)); sc.site(c, 15000, h=.24)
    a = border.stone('Arch', 75, WHITE); border.white_arch(a, (2.6, 17.4, -.6), -90*DEG, 4.6, 8.2, 1.1); border.white_arch(a, (2.6, 14.6, -.6), -90*DEG, 3.4, 5.4, .9, broken=True); sc.site(a, 8000, h=.12); sc.put('Fall', border.fall((2.6, 19.3), -90*DEG, 3.2, -1., 11.))
    m = earth.Site('Foot', 76, 'RcMud', BORDER, uneven=(.06, 1.7), rain=(.07, 1.2)); earth.terrace(m, (-8.6, -5.4), 6.4, 0, 1.1); earth.stair(m, [(-5.2, -13.6, 0), (-6.4, -12.0, 1.1), (-6.9, -11.2, 1.1)], 1.7); sc.site(m, 5000, h=.15)
    sc.part('HerbHouse', 77, 9000, lambda s: houses.round_house(s, (-8.8, -5.2), 3.8, 1.1, -72*DEG, windows=(-128*DEG, -18*DEG, 120*DEG), band='teeth', seed=5, rise=2.8, mat=OCHRE, over=.7), wall=OCHRE, climate=BORDER)
    p = earth.Site('Quay', 78, 'RcMud', BORDER, uneven=(.05, 1.7)); yard.bench(p, [(-1.2, -9.), (-.9, -7.), (-1.1, -5.)], 0.); sc.site(p, 700, h=.12); sc.small('LowSpan', border.span((-1.0, -11.8, .12), (6.4, -11.4, .12), 1.8, -.25, 4), (0, 0, 0, 0))
    sc.small('Granary', yard.granary(seed=4), (-15.6, -8.6, 0, 40*DEG), (9.6, -7.4, 0, -60*DEG)); L, F = wares.lantern('box', 'post', METAL, glass(), FIBRE, WOOD, high=2.9); sc.small('LampPost', L, (-3.4, -13.2, 0, 0), (7.8, -9.4, 0, 1.), (-15.6, 2.6, 0, .5), (-6.9, 5.4, Z+.05, 0)); [wares.burn(sc.fires, f'lamp-{i}', p, y, fixture='LampPost') if False else sc.fires.extend(lamp(F, i, p, y)) for i, (p, y) in enumerate((((-3.4, -13.2, 0), 0), ((7.8, -9.4, 0), 1.), ((-15.6, 2.6, 0), .5), ((-6.9, 5.4, Z+.05), 0)))]
    sc.small('Stall', works.canopy(3.2, 2.4, DYES, 'yellow', WOOD, FIBRE), (10.6, -12.4, 0, .25), (4.6+6., -2.6, 0, -1.2)); sc.small('Counter', counter(), (10.6, -12.2, 0, .25), (10.6, -2.6, 0, -1.2)); sc.small('Jar', wares.jar(SHELF, 'ware0', .86, .28), (-5.2, -9.0, 1.1, 0), (-11.4, -9.6, 1.1, 1), (8.6, -13.2, 0, 2)); sc.small('JarB', wares.jar(SHELF, 'ware1', .62, .22), (-4.7, -8.4, 1.1, 0), (12.5, -13., 0, 1)); sc.small('Boat', works.boat(5.2, 1.4, .56, WOOD, 'smooth', FIBRE), (2.6, -17.5, -.62, 90*DEG))
    sc.waters = [([(-90, -90), (90, -90), (90, 90), (-90, 90)], -.62)]; sc.bare = lambda x, y: np.clip(1.7-np.hypot(x, y+3)/14, 0, 1)
    sc.views = {'front': ((3.5, -31, 2.0), (-.6, 6, 5.2), 26), 'west': ((-29, -15, 1.9), (-6, 5, 4.6), 26), 'east': ((25, -18, 1.9), (0, 4, 4.6), 26), 'house': ((-1.6, -16.8, 1.7), (-8, -4, 2.6), 24), 'shelf': ((-15.6, 5.4, Z+1.75), (4, 9.4, Z+1.9), 20), 'under': ((1.0, -4.5, 1.7), (2.8, 16, 4.6), 22), 'back': ((-26, 27, 9.), (0, 6, 7.), 26)}; return sc


def lamp(F, i, p, y):
    from lite import wares
    out = []; wares.burn(out, f'border-lamp-{i}', p, y, fixture='LampPost') if False else None
    for n, f in enumerate(F): c, s = math.cos(y), math.sin(y); q = f['at']; out.append({**f, 'id': f'border-lamp-{i}-{n}', 'at': [round(p[0]+q[0]*c-q[1]*s, 3), round(p[1]+q[0]*s+q[1]*c, 3), round(p[2]+q[2], 3)], 'fixture': 'LampPost', 'light': True})
    return out


def glass():
    from lite import craft
    return craft.Stock(GLASS_, {'pane': (.1, .9)}, 1., 'glass')


def counter():
    from lite import cover, craft
    m = Mesh(); cover.boards(m, (-1.2, -.4), (1, 0), (0, 1), 2.4, .75, .92, WOOD, wide=.2, thick=.05); [craft.member(m, (x, y, -.1), (x, y, .87), .12, .12, WOOD, 'beam0', col=.8, seed=int(x*5+y*9), arris=.01) for x in (-1.05, 1.05) for y in (-.3, .25)]; cover.reed_wall(m, (-1.15, -.36), (1.15, -.36), .05, .80, FIBRE, ragged=.02); m.solid((0, -.02, .9), (2.4, .75, .07)); [m.solid((x, 0, .42), (.14, .7, .84)) for x in (-1.05, 1.05)]; return m
