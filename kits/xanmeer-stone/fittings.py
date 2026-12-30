"""What stands fixed in a xanmeer's rooms and courts: altars, bowls for fire, the slab with its sockets, beds for people who sleep on stone.

Each stands on the origin with its front to -y. A thing that holds a fire gives where it burns in `m.fire` = (kind, at, width).
Tried first, for every one: the held altars and braziers (Nordic, Imperial or of the Nine), the Argonian mods' furniture (wood and reed), and Tsonac's town benches.
"""
import math
import random

import numpy as np

import xanlook as look
from lite import craft
from lite.mesh import Mesh
from stones import SLAB, U, block, course, cuts, hull, rot, sweep, weather

T = 'XanTrim'


def _band(m, name, x0, x1, z, high, y, mat=T, A=None, col=1.08, u=0.):
    v0, v1, t = look.BAND[name]; k = t/high/4; A = np.eye(3) if A is None else A; m.quad(mat, *[A @ np.array(q) for q in ((x0, y, z), (x1, y, z), (x1, y, z+high), (x0, y, z+high))], [(u, v0), (u+(x1-x0)*k, v0), (u+(x1-x0)*k, v1), (u, v1)], col)


def firebowl(h=.98, r=.40, seed=1):
    """A stone bowl on a square stepped foot. The fire is the game's."""
    m = Mesh(); R = random.Random(f'bowl{h}{seed}'); block(m, (0, 0, 0), (.62, .62, .16), None, .03, 'd', R=R); block(m, (0, 0, .16), (.40, .40, h-.50), None, .03, 'd', R=R, taper=.16); block(m, (0, 0, h-.34), (.50, .50, .08), None, .02, '', R=R)
    m.lathe(SLAB, (0, 0, h-.27), [(.20, 0), (r*.86, .10), (r, .24), (r, .27), (r-.07, .27), (r-.11, .17), (.02, .14)], 12, [.7, .85, 1., 1., .8, .4, .3], wraps=1); m.solid((0, 0, h/2), (.62, .62, h)); m.fire = ('brazier', (0, 0, h-.12), max(.58, 2*(r-.10))); return weather(m, damp=.3, green=.05)


def bed_ledge(L=2.6, d=1.12, h=.30, who='sleeper', seed=1):
    """Where a Stone-Sleeper lies: a ledge of one stone with a neck-stone, its long back against a wall at y 0. A sleeping pallet goes on it, its head to the stone."""
    m = Mesh(); R = random.Random(f'bed{L}{seed}'); block(m, (0, -d/2, 0), (L-.12, d-.12, h-.16), None, .02, 'kdu', R=R, tone=.9); block(m, (0, -d/2, h-.16), (L, d, .16), None, .03, 'k', R=R, rough=.05); block(m, (-L/2+.14, -d/2, h), (.20, d-.3, .20), None, .05, 'd', R=R, rough=.05); m.berth = (.14, -d/2, h, L-.34, d-.02); _band(m, 'fret', -L/2+.12, L/2-.12, .03, h-.21, -d+.045, 'XanPaint'); m.solid((0, -d/2, h/2), (L, d, h)); m.lie = h; return weather(m, damp=.2, green=0)


def bench(L=2.2, d=.46, h=.44, who='sleeper', seed=1):
    """A stone seat along a wall at y 0."""
    m = Mesh(); R = random.Random(f'bench{L}{seed}'); q = cuts(R, L, 1.2); [block(m, ((a+b)/2-L/2, -d/2, h-.14), (b-a-.006, d, .14), None, .03, 'k', R=R, rough=.04) for a, b in zip(q, q[1:])]; n = max(2, round(L/1.1)+1); [block(m, (-L/2+.18+(L-.36)*i/(n-1), -d/2+.03, 0), (.24, d-.08, h-.14), None, .025, 'kdu', R=R) for i in range(n)]; m.solid((0, -d/2, h/2), (L, d, h)); return weather(m, damp=.2, green=0)


def counter(L=2.4, d=.62, h=.94, who='sleeper', seed=1):
    """A stone counter, its front to -y: a painted face, a top of two stones, a shelf behind for the keeper."""
    m = Mesh(); R = random.Random(f'counter{L}{seed}'); block(m, (0, -d/2+.12, 0), (L-.14, .22, h-.12), None, .02, 'du', R=R, tone=.9); q = cuts(R, L, 1.3); [block(m, ((a+b)/2-L/2, 0, h-.12), (b-a-.006, d, .12), None, .03, '', R=R, rough=.04) for a, b in zip(q, q[1:])]; _band(m, 'eye', -L/2+.12, L/2-.12, .20, .50, -d/2-.002, 'XanPaint'); block(m, (0, -d/2+.02, 0), (L-.04, .30, .16), None, .025, 'd', R=R)
    for s in (-1, 1): block(m, (s*(L/2-.14), .08, 0), (.20, d-.22, h-.12), None, .02, 'du', R=R, tone=.9)
    block(m, (0, .08, .40), (L-.46, d-.30, .07), None, .015, '', R=R, tone=.8); m.solid((0, 0, h-.06), (L, d, .12)); m.solid((0, -d/2+.12, (h-.12)/2), (L-.04, .30, h-.12)); m.solid((0, .08, .435), (L-.46, d-.3, .07)); m.top = h; return weather(m, damp=.2, green=0)


def hearth(w=1.35, seed=1, uprights=False):
    """A square hearth of field stones set on edge, blackened within, a bank of ash, and two flat stones to stand a pot's feet on."""
    m = Mesh(); R = random.Random(f'hearth{w}{seed}'); s = .24
    for i in range(4):
        A = rot(i*math.pi/2); q = cuts(R, w-s, .46, .20)
        for a, b in zip(q, q[1:]): block(m, A @ np.array(((a+b)/2-w/2, -w/2+s/2+R.uniform(-.015, .015), -.03)), (b-a-.012, s*R.uniform(.85, 1.02), .155*R.uniform(.90, 1.0)), A @ rot(R.uniform(-.05, .05), R.uniform(-.02, .02), R.uniform(-.02, .02)), .026, 'd', R=R, rough=.20, tone=np.array([.86, .80, .74])*R.uniform(.8, 1.))
        m.solid(A @ np.array((0, -w/2+s/2, .07)), (w, s, .14), i*math.pi/2)
    for g in (-1, 1): block(m, (g*(w/2-s*.45), g*.05, .055), (s*1.0, .34, .09), rot(g*.12, .05*g), .04, 'd', R=R, rough=.25, tone=np.array([.62, .56, .52]))
    g = np.random.default_rng(seed); n = 9; r = w/2-s+.03; X, Y = np.meshgrid(np.linspace(-r, r, n), np.linspace(-r, r, n)); Z = .03+.05*np.clip(1-np.hypot(X, Y)/r, 0, 1)+.012*g.uniform(-1, 1, X.shape); C = np.clip(.30+.34*np.clip(np.hypot(X, Y)/r, 0, 1)+.10*g.uniform(-1, 1, X.shape), .1, 1)[..., None]*np.array([1., .97, .93]); m.grid('XanRock', np.stack([X, Y, Z], -1), np.stack([X, Y], -1)*.9, C)
    for i in range(26): a = R.uniform(0, 6.28); q_ = r*.80*R.random()**.6; s_ = R.uniform(.03, .065); block(m, (q_*math.cos(a), q_*math.sin(a), .045), (s_*1.4, s_, s_*.8), rot(a*3, R.uniform(-.4, .4)), s_*.2, 'd', 'XanRock', np.array([.30, .22, .19])*R.uniform(.5, 1.2), R, .5)      # coals
    for i in range(3): a = .5+i*2.1; p_ = np.array((math.cos(a), math.sin(a), 0))*r*.62; craft.member(m, tuple(p_+(0, 0, .09)), tuple(-p_*.35+(0, 0, .15+.03*i)), .085, .08, look.WOOD, 'beam0', seed=seed+i, col=.34)      # logs, burnt at the heart
    if uprights:                # two standing stones with a bar across them, sooted on the fire's side, for whatever hangs over it
        for g in (-1, 1): block(m, (g*(w/2-s*.42), .04, .05), (.22, .30, .58), rot(g*.10, .02*g), .045, 'd', R=R, rough=.22, tone=np.array([.66, .62, .58])*(1.05 if g > 0 else .95), taper=.12); m.solid((g*(w/2-s*.42), .04, .33), (.24, .32, .62))
        craft.member(m, (-w/2-.02, .04, .665), (w/2+.02, .04, .665), .035, .035, look.BRONZE, 'bar')
    m.fire = ('hearth', (0, 0, .08), max(.85, w-2*s-.02)); return m


def joists(w, d, step=.95, r=.15, seed=1):
    """Round-edged timbers across a room under its slabs, a corner of the room at the origin and their backs at z 0. They run along y, each a little out of true."""
    m = Mesh(); R = random.Random(f'joists{w}{d}{seed}'); n = max(2, round(w/step))
    for i in range(n): x = w*(i+.5)/n+R.uniform(-.06, .06); craft.member(m, (x, .02, -r/2-.005), (x+R.uniform(-.04, .04), d-.02, -r/2-.005), r*R.uniform(.85, 1.1), r, look.WOOD, f'beam{i % 2}', seed=seed+i, col=.72)
    return m


def peg_rail(L=1.6, n=6, seed=1):
    """A squared rail let into a wall at y 0 with turned pegs in it, its middle at the origin. A `goods` row or a held thing hangs on it."""
    m = Mesh(); R = random.Random(f'pegs{L}{seed}'); craft.member(m, (-L/2, -.03, 0), (L/2, -.03, 0), .05, .11, look.WOOD, f'board{seed % 4}', seed=seed, col=.85)
    for i in range(n): x = -L/2+.12+(L-.24)*i/(n-1)+R.uniform(-.015, .015); craft.pin(m, (x, -.05, 0), (x, -.17, .045), .014, look.WOOD, 'beam0')
    for g in (-1, 1): block(m, (g*(L/2-.05), -.035, -.08), (.07, .075, .16), None, .010, '', 'XanMetal', .5, R)
    return m


def arch(w=1., h=.8, mat='XanRock', seed=1):
    """What rounds the head of a niche cut in rock: two spandrels in the plane of the wall, for a niche w wide and h high whose sill is z 0 at the origin."""
    m = Mesh(); R = random.Random(f'arch{w}{h}{seed}'); r = w/2; n = 7
    for g in (-1, 1):
        q = [(g*r*math.cos(a), h-r*.8+r*.8*math.sin(a)) for a in np.linspace(0, math.pi/2, n)]; c = (g*(r+.03), h+.03)
        for (x0, z0), (x1, z1) in zip(q, q[1:]):
            t = [(c[0], -.02, c[1]), (x0, -.03, z0), (x1, -.03, z1)]; t = t if g < 0 else [t[0], t[2], t[1]]; m.tris(mat, [t], [[(v[0]/2, v[2]/2) for v in t]], .95); e = [(x0, -.03, z0), (x1, -.03, z1), (x1, .22, z1), (x0, .22, z0)]; m.quad(mat, *(e if g > 0 else e[::-1]), None, .55); m.quad(mat, *(e[::-1] if g > 0 else e), None, .55)
    return m


def workpiece(L=.78, seed=1):
    """A head half out of its block, on two bearers, with chips under it and on it: one side is cut to the scales, the other still shows the rows of the point. Its front is -y."""
    import carved
    m = Mesh(); R = random.Random(f'work{seed}'); [block(m, (g*.26, -.02, 0), (.17, L*1.12, .26), None, .03, 'd', R=R, rough=.12) for g in (-1, 1)]; carved.laid(m, 'half', L, (0, L*.50, .26+.105*L))
    for i in range(46):
        a = R.uniform(0, math.tau); r = R.uniform(.30, .95); s = .018+.075*R.random()**2.5; block(m, (r*math.cos(a), r*math.sin(a)*1.15, 0), (s*1.7, s, s*.6), rot(a*3, R.uniform(-.2, .2)), s*.2, 'd', R=R, rough=.45, tone=1.22)
    for i in range(12): s = R.uniform(.015, .045); block(m, (R.uniform(-.33, .05)*L*1.2, R.uniform(-.55, -.40)*L, .26+.145*L-.10*L), (s*1.6, s, s*.6), rot(i), s*.2, 'd', R=R, rough=.4, tone=1.2)
    m.solid((0, 0, .45), (.80, 1.0, .90)); return m


def low_table(L=1.3, w=.62, h=.42, seed=1):
    """A table to kneel at: two thick planks, dark with use, on trestles of squared wood pegged through."""
    m = Mesh(); R = random.Random(f'low{L}{seed}')
    for i in (-1, 1): craft.member(m, (-L/2, i*w*.252, h-.035), (L/2+.01*i, i*w*.252, h-.035), w*.49, .07, look.WOOD, 'board1' if i > 0 else 'board2', arris=.012, seed=seed+i, col=.82)
    for s in (-1, 1):
        x = s*L*.36; craft.member(m, (x, -w*.46, h-.105), (x, w*.46, h-.105), .085, .07, look.WOOD, 'beam0', seed=seed+3, col=.72)
        for g in (-1, 1): craft.member(m, (x+s*.045, g*w*.40, 0), (x, g*w*.33, h-.07), .085, .085, look.WOOD, 'beam0', seed=seed+5+g, col=.75); craft.pin(m, (x, g*w*.33, h-.02), (x, g*w*.33, h+.006), .014, look.WOOD, 'beam0')
        craft.member(m, (x+s*.03, -w*.38, .13), (x+s*.03, w*.38, .13), .05, .06, look.WOOD, 'beam0', seed=seed+9, col=.7)
    m.solid((0, 0, h/2), (L, w, h)); m.top = h; return m


def drying_line(L=2.6, drop=.16, n=7, seed=1):
    """A cord under a roof beam with small nets, gourds and feathers tied to it for keeping: it runs along x, its ends at z 0. What a hand would take (herbs, fish) hangs beside it as rows."""
    m = Mesh(); R = random.Random(f'line{L}{seed}'); z = lambda x: -drop*(1-(2*x/L)**2); craft.rope(m, [(x, 0, z(x)) for x in np.linspace(-L/2, L/2, 11)], .010, look.REED, tail=False); [block(m, (s*L/2, 0, -.03), (.05, .07, .06), None, .01, '', 'XanWood', .8, R) for s in (-1, 1)]
    for i in range(n):
        x = L*((i+.5)/n-.5)+R.uniform(-.05, .05); q = z(x); d = R.uniform(.08, .20); craft.rope(m, [(x, 0, q), (x, 0, q-d)], .005, look.REED, sides=4, tail=False); q -= d; k = i % 3
        if k == 0:                       # a gourd in a net
            r = R.uniform(.055, .085); m.lathe('XanGoods', (x, 0, q-2.5*r), [(.003, 0), (r*.8, r*.25), (r, r*.9), (r*.55, r*1.75), (r*.28, r*2.2), (r*.20, r*2.55)], 9, [.55, .7, .9, .95, .8, .6], wraps=1); [craft.rope(m, [(x+r*1.03*math.cos(a+j*.5)*v, r*1.03*math.sin(a+j*.5)*v, q-2.5*r+zz*r) for j, (zz, v) in enumerate(((0., .15), (.9, 1.), (1.75, .60), (2.5, .22)))], .0045, look.REED, sides=4, tail=False) for a in np.linspace(0, math.tau, 6)[:-1]]
        elif k == 1:                     # tail feathers bound with thread
            for j in range(3): a = (j-1)*.22+R.uniform(-.06, .06); l_ = R.uniform(.24, .36); c, s = math.sin(a), -math.cos(a); w = .024; P = [(x, 0, q), (x+c*l_*.4-w, .004*j, q+s*l_*.4), (x+c*l_, .004*j, q+s*l_), (x+c*l_*.4+w, .004*j, q+s*l_*.4)]; [m.quad('XanFibre' if False else 'XanMetal', *(P if f else P[::-1]), [(.1, .62), (.12, .66), (.1, .72), (.08, .66)], (.55, .75, .62) if j != 1 else (.9, .55, .35)) for f in (0, 1)]
            craft.turns(m, (x, 0, q-.02), (0, 0, 1), .022, .022, 4, .004, look.REED, 'rope', up=(1, 0, 0))
        else:                            # a small bag of matting
            m.lathe('XanFibre', (x, 0, q-.21), [(.004, 0), (.055, .02), (.075, .08), (.05, .15), (.018, .19), (.03, .22)], 8, [.6, .75, .95, .9, .7, .95], wraps=1)
    return m


def shelf(L=1.8, boards=3, d=.44, gap=.46, foot=.52, seed=1):
    """Stone shelves on corbels, on a wall at y 0. The lowest is `foot` over the floor and `gap` clear under the next."""
    m = Mesh(); R = random.Random(f'shelves{L}{boards}{seed}')
    for i in range(boards):
        z = foot+gap*i; block(m, (0, -d/2, z), (L, d, .07), None, .018, 'k', R=R, rough=.04); m.solid((0, -d/2, z+.035), (L, d, .07)); [block(m, (g*(L/2-.22), -d*.36, z-.16), (.14, d*.72, .16), None, .03, 'ku', R=R) for g in (-1, 1)]
    m.boards = [foot+gap*i+.07 for i in range(boards)]; return m


def basin(w=1.8, d=1.3, h=.52, seed=1, out=None):
    """A stone trough for running water, or for washing. Its water is the game's. out: how wide a sill is cut in its front, where it runs over into the next channel."""
    m = Mesh(); R = random.Random(f'basin{w}{d}{seed}'); t = .22
    for i in range(4):
        A = rot(i*math.pi/2); a, y = ((w, d) if i % 2 == 0 else (d-2*t, w))
        if out and i == 0:
            e = (w-out)/2; [block(m, (g*(out/2+e/2), -d/2+t/2, 0), (e, t, h), None, .035, 'd', R=R, rough=.05) for g in (-1, 1)]; block(m, (0, -d/2+t/2, 0), (out+.01, t, h-.13), None, .03, 'd', R=R, rough=.05); m.solid((0, -d/2+t/2, (h-.13)/2), (w, t, h-.13)); [_band(m, 'ripple', g*(out/2+e/2)-e/2+.03, g*(out/2+e/2)+e/2-.03, .12, h-.28, -d/2-.010, 'XanPaint') for g in (-1, 1)]; continue
        block(m, A @ np.array((0, -y/2+t/2, 0)), (a, t, h), A, .035, 'd', R=R, rough=.05); m.solid(A @ np.array((0, -y/2+t/2, h/2)), (a, t, h), i*math.pi/2); _band(m, 'ripple', -a/2+.06, a/2-.06, .12, h-.28, -y/2-.010, 'XanPaint', A)
    m.quad(SLAB, *[(x*(w/2-t), y*(d/2-t), .10) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], None, .4); m.solid((0, 0, .05), (w, d, .1)); return weather(m, damp=.4, green=.35)


def cold_brazier(h=.98, r=.40, seed=1):
    """The same bowl with no fire in it: long dead, or kept for water."""
    m = firebowl(h, r, seed); del m.fire; return m


def oil_lamp(r=.085, seed=1):
    """A lamp hollowed out of one squared stone that is bedded where it stands: oil, a lip and a wick. Nobody takes it for a dish: it is a building stone. For a niche, a step or a post."""
    m = Mesh(); R = random.Random(f'lamp{seed}'); block(m, (0, .01, 0), (r*4.2, r*3.4, .10), None, .02, 'd', R=R, rough=.10, tone=.9); m.lathe(SLAB, (0, 0, .085), [(r*1.35, 0), (r*1.42, .02), (r*1.30, .034), (r*1.12, .035), (r*.80, .012), (.004, .008)], 12, [.8, .95, 1.05, .8, .4, .3], wraps=1); block(m, (0, -r*1.45, .095), (.06, .09, .026), None, .006, '', R=R); m.solid((0, 0, .06), (r*4.2, r*3.4, .12)); m.fire = ('candle', (0, -r*.95, .12), .05); return m


PIECES = {f.__name__: f for f in (firebowl, cold_brazier, oil_lamp, bed_ledge, bench, counter, hearth, shelf, basin, joists, peg_rail, workpiece, arch, low_table, drying_line)}
