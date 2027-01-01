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
from stones import SLAB, U, block, broken, course, cuts, hull, rot, sweep, weather

T = 'XanTrim'


def _band(m, name, x0, x1, z, high, y, mat=T, A=None, col=1.08, u=0.):
    v0, v1, t = look.BAND[name]; k = t/high/4; A = np.eye(3) if A is None else A; m.quad(mat, *[A @ np.array(q) for q in ((x0, y, z), (x1, y, z), (x1, y, z+high), (x0, y, z+high))], [(u, v0), (u+(x1-x0)*k, v0), (u+(x1-x0)*k, v1), (u, v1)], col)


def firebowl(h=.98, r=.40, seed=1):
    """A stone bowl on a square stepped foot. The fire is the game's."""
    m = Mesh(); R = random.Random(f'bowl{h}{seed}'); g = r/.40; a = .34*g**.5
    for z, w, t in ((0, .70, .12), (.12, .56, .10), (h-.44, .46, .07), (h-.37, .58, .09)): block(m, (0, 0, z), (w*g**.5, w*g**.5, t), None, .022, 'd' if z < .2 else '', R=R, rough=.04, tone=R.uniform(.88, 1.))
    block(m, (0, 0, .22), (a*1.12, a*1.12, h-.66), None, .03, 'du', R=R, tone=.94); v0, v1, tall = look.BAND['glyph']; b = min(.20, h-.72) if h > .80 else 0; z = .22+(h-.66-b)/2
    for i in range(4 if b else 0): A = rot(i*math.pi/2); y = -a*.56-.004; k = tall/b/4*a; m.quad('XanTrim', *[A @ np.array(q) for q in ((-a/2, y, z), (a/2, y, z), (a/2, y, z+b), (-a/2, y, z+b))], [(.1+i*.23, v0), (.1+i*.23+k, v0), (.1+i*.23+k, v1), (.1+i*.23, v1)], .95)
    m.lathe(SLAB, (0, 0, h-.28), [(.20*g, 0), (.27*g, .02), (r*.80, .09), (r*.97, .19), (r*1.03, .21), (r*1.04, .25), (r*1.0, .28), (r-.06, .28), (r-.08, .25), (r-.11, .17), (.02, .13)], 26, [.6, .72, .88, .96, .82, 1., 1.04, .9, .6, .42, .28], wraps=2); m.solid((0, 0, h/2), (.62*g**.5, .62*g**.5, h)); m.fire = ('brazier', (0, 0, h-.12), max(.58, 2*(r-.10))); return weather(m, damp=.3, green=.05)


def bed_ledge(L=2.6, d=1.12, h=.30, who='sleeper', seed=1):
    """Where a Stone-Sleeper lies: a ledge of one stone with a neck-stone, its long back against a wall at y 0. A sleeping pallet goes on it, its head to the stone."""
    m = Mesh(); R = random.Random(f'bed{L}{seed}'); block(m, (0, -d/2, 0), (L-.12, d-.12, h-.16), None, .02, 'kdu', R=R, tone=.9); block(m, (0, -d/2, h-.16), (L, d, .16), None, .03, 'k', R=R, rough=.05); block(m, (-L/2+.14, -d/2, h), (.20, d-.3, .20), None, .05, 'd', R=R, rough=.05); m.berth = (.14, -d/2, h, L-.34, d-.02); _band(m, 'fret', -L/2+.12, L/2-.12, .03, h-.21, -d+.045, 'XanPaint'); m.solid((0, -d/2, h/2), (L, d, h)); m.lie = h; return weather(m, damp=.2, green=0)


def bench(L=2.2, d=.46, h=.44, who='sleeper', seed=1):
    """A stone seat along a wall at y 0."""
    m = Mesh(); R = random.Random(f'bench{L}{seed}'); q = cuts(R, L, 1.2); [block(m, ((a+b)/2-L/2, -d/2, h-.14), (b-a-.006, d, .14), None, .03, 'k', R=R, rough=.04) for a, b in zip(q, q[1:])]; n = max(2, round(L/1.1)+1); [block(m, (-L/2+.18+(L-.36)*i/(n-1), -d/2+.03, 0), (.24, d-.08, h-.14), None, .025, 'kdu', R=R) for i in range(n)]; block(m, (0, -d/2+.10, .02), (L-.30, d-.22, h-.15), None, .012, 'kdu', R=R, tone=.8); _band(m, 'meander', -L/2+.30, L/2-.30, .07, h-.26, -d+.208); m.solid((0, -d/2, h/2), (L, d, h)); return weather(m, damp=.2, green=0)


def counter(L=2.4, d=.62, h=.94, who='sleeper', seed=1):
    """A stone counter, its front to -y: a painted face, a top of two stones, a shelf behind for the keeper."""
    m = Mesh(); R = random.Random(f'counter{L}{seed}'); block(m, (0, -d/2+.12, 0), (L-.14, .22, h-.12), None, .02, 'du', R=R, tone=.9); q = cuts(R, L, 1.3); [block(m, ((a+b)/2-L/2, 0, h-.12), (b-a-.006, d, .12), None, .03, '', R=R, rough=.04) for a, b in zip(q, q[1:])]; _band(m, 'eye', -L/2+.12, L/2-.12, .20, .50, -d/2-.002, 'XanPaint'); block(m, (0, -d/2+.02, 0), (L-.04, .30, .16), None, .025, 'd', R=R)
    for s in (-1, 1): block(m, (s*(L/2-.14), .08, 0), (.20, d-.22, h-.12), None, .02, 'du', R=R, tone=.9)
    block(m, (0, .08, .40), (L-.46, d-.30, .07), None, .015, '', R=R, tone=.8); m.solid((0, 0, h-.06), (L, d, .12)); m.solid((0, -d/2+.12, (h-.12)/2), (L-.04, .30, h-.12)); m.solid((0, .08, .435), (L-.46, d-.3, .07)); m.top = h; return weather(m, damp=.2, green=0)


def hearth(w=1.35, seed=1, uprights=False, high=False):
    """A square hearth of field stones set on edge, blackened within, a bank of ash, and two flat stones to stand a pot's feet on. high: its ring is laid up in three courses, as where many are cooked for."""
    m = Mesh(); R = random.Random(f'hearth{w}{seed}'); s = .24
    for i in range(4):
        A = rot(i*math.pi/2); q = cuts(R, w-s, .46, .20)
        for a, b in zip(q, q[1:]): block(m, A @ np.array(((a+b)/2-w/2, -w/2+s/2+R.uniform(-.015, .015), -.03)), (b-a-.012, s*R.uniform(.85, 1.02), .155*R.uniform(.90, 1.0)), A @ rot(R.uniform(-.05, .05), R.uniform(-.02, .02), R.uniform(-.02, .02)), .032, 'd', SLAB, np.array([.74, .67, .59])*R.uniform(.78, 1.), R, .20)
        m.solid(A @ np.array((0, -w/2+s/2, .07)), (w, s, .14), i*math.pi/2)
    if high:                                                    # field stones laid up dry in a ring, open to whoever feeds it
        from lite.hearth import lump
        Q_ = np.random.default_rng(seed+70)
        for c_ in range(3):
            t_ = -math.pi/2+(.55 if c_ else .0); end_ = t_+math.tau-(1.1 if c_ else 0.)
            while t_ < end_: z_ = .11+.135*c_; a_ = Q_.uniform(.10, .155); rr = w/2+.02-.035*c_+Q_.uniform(-.02, .02); lump(m, np.array((rr*math.cos(t_), rr*math.sin(t_), z_)), (a_, a_*Q_.uniform(.75, .95), a_*Q_.uniform(.62, .80)), 'XanRock', None, Q_, np.array((1.0, .95, .88))*Q_.uniform(.62, 1.05), 9); t_ += a_*1.62/rr
    for g in (-1, 1): block(m, (g*(w/2-s*.45), g*.05, .055), (s*1.0, .34, .09), rot(g*.12, .05*g), .04, 'd', R=R, rough=.25, tone=np.array([.62, .56, .52]))
    from lite import hearth as fire_
    r = w/2-s+.03; n_ = 7; X, Y = np.meshgrid(np.linspace(-r, r, n_), np.linspace(-r, r, n_)); m.grid('XanRock', np.stack([X, Y, .012+.010*np.random.default_rng(seed).random(X.shape)], -1), np.stack([X, Y], -1), .16)      # the bed under the ash, black
    G_ = np.random.default_rng(seed+9); q_ = r*(.74 if w > 1.2 else .90)
    for i in range(54): t, k = G_.uniform(0, math.tau), G_.random()**.6*q_*1.02; fire_.lump(m, np.array((k*math.cos(t), k*math.sin(t), .016+.050*(1-k/q_/1.1))), (G_.uniform(.022, .050),)*3, look.EMBER, next(iter(look.EMBER.rows)), G_, G_.uniform(.9, 1.5)*np.array((1.15, .86, .72)), 5)      # the live bed
    fire_.fire(m, (0, 0, -.015), r*(.74 if w > 1.2 else .90), look.EMBER, look.WOOD, seed=seed, logs=5)
    fire_.trivet(m, (0, 0, .004), look.BRONZE, .235, .126)      # what the pot stands on over the coals: its foot is at .14
    if uprights:                # two standing stones sooted on the fire's side, for whatever hangs over it
        for g in (-1, 1) if uprights != 'corner' else (-1,): block(m, (g*(w/2-s*.42), .04, .04), (.25, .36, .58), rot(g*.06, .02*g), .042, 'd', SLAB, np.array([.68, .62, .55]), R, .15, .05); m.solid((g*(w/2-s*.42), .04, .33), (.24, .32, .62))
    if uprights == 'corner':    # one on its left and a reredos of three behind, where the light has to reach what stands on its right
        for i, (x_, h_) in enumerate(((-.27, .52), (.0, .62), (.27, .46))): block(m, (x_*w, w/2-s*.40, .03), (.285*w, .25, h_), rot(R.uniform(-.03, .03), R.uniform(-.02, .02)), .040, 'd', SLAB, np.array([.68, .61, .54])*R.uniform(.88, 1.), R, .16, .04)
        m.solid((0, w/2-s*.40, .33), (.82*w, .24, .60))
    for k_, rows in m.parts.items():                            # soot: black where the flame licks the stones, brown above it
        if k_ not in ('XanRock', SLAB): continue
        for i_, (P_, U_, C_, N_) in enumerate(rows): c_ = np.zeros(3); d_ = np.hypot(P_[..., 0], P_[..., 1]); in_ = np.clip((w/2-s*.20-d_)/.20, 0, 1)*np.clip(1.25-P_[..., 2]/.75, .25, 1); face_ = np.clip(-(N_[..., 0]*P_[..., 0]+N_[..., 1]*P_[..., 1])/np.maximum(d_, 1e-3), 0, 1); dark = np.clip(.35*in_+.75*face_*np.clip(1.15-P_[..., 2]/.9, .3, 1), 0, .86)[..., None]; rows[i_] = (P_, U_, C_*(1-dark*np.array((.94, .97, 1.))), N_)
    m.fire = ('hearth', (0, 0, .08), max(.85, w-2*s-.02)); return m


def oven(w=1.25, d=1.0, h=.86, seed=1, courses=False):
    """A stone oven that stands in a street: a block with a slot for the fire in front (-y), over it a slab with a square hole for a pot or a flat loaf. Ash lies in the slot."""
    m = Mesh(); R = random.Random(f'oven{w}{d}{seed}'); z1 = h*.52
    for g in (-1, 1): block(m, (g*(w/2-.15), .02, 0), (.28, d-.06, h-.15), None, .035, 'd', R=R, rough=.12, tone=.92)
    block(m, (0, -d/2+.15, 0), (w-.58, .24, z1), None, .035, 'd', R=R, rough=.12); block(m, (0, d/2-.14, 0), (w-.58, .22, h-.15), None, .03, 'd', R=R, rough=.10, tone=.85)
    m.quad('XanRock', (-w/2+.28, -d/2+.24, z1*.72), (w/2-.28, -d/2+.24, z1*.72), (w/2-.28, d/2-.22, z1*.72), (-w/2+.28, d/2-.22, z1*.72), None, .22)
    for x, y, a, b in ((-w/2+.13, 0, .42, d+.16), (w/2-.13, 0, .42, d+.16), (0, -d/2+.10, w-.66, .36), (0, d/2-.10, w-.66, .36)): block(m, (x, y, h-.15), (a, b, .15), None, .030, '', R=R, rough=.10, tone=.98)
    from lite.hearth import lump
    Q = np.random.default_rng(seed)
    for i in range(26): lump(m, np.array((Q.uniform(-w/2+.34, w/2-.34), Q.uniform(-d/2+.30, d/2-.28), z1*.72+.01)), (Q.uniform(.02, .05),)*3, look.EMBER if i % 3 else 'XanRock', next(iter(look.EMBER.rows)) if i % 3 else None, Q, Q.uniform(.5, .9), 5)
    if courses:
        # Shelves for pots on each cheek, with the binding stones
        # turned across the corner. Keep the fire mouth open.
        for g in (-1,1):
            A = rot(g*math.pi/2)
            for j, low in enumerate((.005,.23,.46)):
                width = d+.055 if j != 1 else d-.04
                course(m,A[:2,:2] @ (-width/2,-w/2), A[:2,:2] @ (width/2,-w/2),
                       low,.225,.055 if j else .092,.21,R,.48,.029,'k',.008,rough=.055)
            block(m,(g*(w/2+.03),0,.215),(.116,d-.045,.238),None,.016,'',R=R,rough=.025,tone=.85)
            _band(m,'wave',-.42,.42,.246,.172,-w/2-.092,A=A)
            for face in (-1,1):
                for j in range(3):
                    block(m,(g*(w/2-.134),face*(d/2-.09),.216*j),(.27,.232,.218),
                          None,.028,'',R=R,rough=.07,tone=R.uniform(.72,.96))
    # A pot stands on the rim. Leave the throat clear down to the ash.
    m.solid((0,0,z1*.36),(w,d,z1*.72))
    m.solid((0,-d/2+.15,z1/2),(w-.66,.24,z1))
    m.solid((0,d/2-.14,(h-.15)/2),(w-.66,.22,h-.15))
    for g in (-1,1):
        m.solid((g*(w/2-.165),0,h/2),(.33,d,h))
        m.solid((0,g*(d/2-.139),h-.075),(w-.66,.278,.15))
    m.top = h; return weather(m, damp=.35, green=.2)


def joists(w, d, step=.95, r=.15, seed=1, lines=None):
    """Round-edged timbers across a room under its slabs, a corner of the room at the origin and their backs at z 0. They run along y, each a little out of true. lines: where each lies, when piers carry some of them."""
    m = Mesh(); R = random.Random(f'joists{w}{d}{seed}'); n = len(lines) if lines else max(2, round(w/step))
    for i in range(n): x = lines[i] if lines else w*(i+.5)/n+R.uniform(-.06, .06); craft.member(m, (x, -.14, -r/2-.005), (x+R.uniform(-.04, .04), d+.14, -r/2-.005), r*R.uniform(.85, 1.1), r, look.WOOD, f'beam{i % 2}', seed=seed+i, col=.72)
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
    for i in range(18):
        a = R.uniform(0, math.tau); r = R.uniform(.30, .95); s = .018+.075*R.random()**2.5; block(m, (r*math.cos(a), r*math.sin(a)*1.15, 0), (s*1.7, s, s*.6), rot(a*3, R.uniform(-.2, .2)), s*.2, 'd', R=R, rough=.45, tone=1.22)
    for i in range(12): s = R.uniform(.015, .045); block(m, (R.uniform(-.33, .05)*L*1.2, R.uniform(-.55, -.40)*L, .26+.145*L-.10*L), (s*1.6, s, s*.6), rot(i), s*.2, 'd', R=R, rough=.4, tone=1.2)
    W = look.WOOD; zt = .26+.045*L; y = -.60*L
    block(m, (.0, y-.16, 0), (.98*L, .30, .20), None, .03, 'd', R=R, rough=.10); z_ = .20
    craft.member(m, (-.34*L, y-.20, z_+.045), (-.10*L, y-.13, z_+.035), .034, .030, W, 'beam0', seed=seed, col=1.); block(m, (-.37*L, y-.21, z_), (.11, .19, .10), rot(.28), .014, '', 'XanWood', .8, R)      # a mallet
    for i, (x, l, a) in enumerate(((.08, .24, .5), (.18, .20, .35), (.30, .26, .75))): c, s_ = math.cos(a), math.sin(a); craft.member(m, (x*L, y-.20, z_+.018), (x*L+c*.10, y-.20+s_*.10, z_+.018), .026, .026, W, 'beam1', seed=seed+i, col=1.1); _iron(m, (x*L+c*.10, y-.20+s_*.10, z_+.016), (x*L+c*l, y-.20+s_*l, z_+.012), .018, .012, .026 if i % 2 else .010)
    m.solid((0, 0, .45), (.80, 1.0, .90)); m.solid((0, y-.16, .1), (.98*L, .30, .20)); return m


def carvers_bench(L=.62, seed=1):
    """The carver's work: a head half out of its block on a bench of one slab, waist low, with chips on it and heaped under it. Its front is -y; the strip before the head (.44 high) is kept for his tools."""
    import carved
    m = Mesh(); R = random.Random(f'carve{L}{seed}'); top = .44
    for g in (-1, 1): block(m, (g*.44, .02, 0), (.24, .66, top-.13), None, .035, 'du', R=R, rough=.16, tone=.9)
    block(m, (0, 0, top-.14), (1.30, .96, .14), None, .032, '', R=R, rough=.10, tone=1.02); carved.laid(m, 'half', L, (.02, .14+L*.42, top+.105*L))
    for i in range(54):
        on = i < 40; x, y = (R.uniform(-.58, .58), R.uniform(-.44, .38)) if on else (R.gauss(0, .46), R.gauss(-.10, .42)); s = (.012+.035*R.random()**2.5) if on else .018+.07*R.random()**2.4
        if on and abs(x) < .34 and y > -.18: continue
        block(m, (x, y, top-.002 if on else -.004), (s*R.uniform(1., 1.9), s, s*R.uniform(.4, .8)), rot(R.uniform(0, 6.3), R.uniform(-.2, .2)), s*.16, 'd', R=R, rough=.45, tone=R.uniform(1.05, 1.3))
    m.solid((0, 0, top/2), (1.30, .96, top)); m.solid((0, .10, top+.22), (.62, .62, .44)); return m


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
        x = L*((i+.5)/n-.5)+R.uniform(-.05, .05); q = z(x); d = R.uniform(.08, .20); craft.rope(m, [(x, 0, q), (x, 0, q-d)], .005, look.REED, sides=4, tail=False); q -= d; k = (0, 1, 2, 1, 2, 1, 2)[i % 7]
        if k == 0:                       # seed pods plaited on a cord, as onions are
            G_ = np.random.default_rng([seed, i]); from lite.hearth import lump
            for j in range(9): t = j*2.4; zz = q-.02-.028*j; r = G_.uniform(.030, .042)*(1.1-.03*j); lump(m, np.array((x+.036*math.cos(t), .036*math.sin(t), zz-r)), (r, r, r*.95), 'XanDry', None, G_, np.array((.86, .44, .26) if i % 14 < 7 else (1.15, 1.05, .86))*G_.uniform(.8, 1.1), 7)
            craft.rope(m, [(x, 0, q), (x, 0, q-.34)], .007, look.REED, sides=4)
        elif k == 1:                     # tail feathers bound with thread
            l_ = R.uniform(.22, .38); spread = R.uniform(.045, .08); warm = np.array((.92, .78, .50) if i % 2 else (.66, .76, .42))
            for j in range(11): t = R.uniform(0, math.tau); k_ = R.random()**.5; f_ = R.uniform(.7, 1.12); w_ = R.uniform(-.5, .5); craft.bent(m, [(x, 0, q+.012), (x+.55*spread*k_*math.cos(t), .55*spread*k_*math.sin(t), q-.28*l_*f_), (x+1.05*spread*k_*math.cos(t+w_*.5), 1.05*spread*k_*math.sin(t+w_*.5), q-.66*l_*f_), (x+.80*spread*k_*math.cos(t+w_), .80*spread*k_*math.sin(t+w_), q-l_*f_)], .011 if j % 2 else .006, .004, look.REED, 'thatch', col=warm*R.uniform(.55, 1.05))
            craft.turns(m, (x, 0, q-.02), (0, 0, 1), .022, .022, 4, .004, look.REED, 'rope', up=(1, 0, 0))
        else:                            # a small bag of matting
            k_ = R.uniform(.8, 1.15); tone_ = np.array(((.92, .70, .40), (.70, .66, .38), (.80, .54, .30))[i % 3]); m.lathe('XanWood', (x, 0, q-.24*k_), [(.004, 0), (.040*k_, .006), (.066*k_, .035*k_), (.074*k_, .072*k_), (.060*k_, .112*k_), (.034*k_, .145*k_), (.025*k_, .180*k_), (.027*k_, .215*k_), (.016*k_, .242*k_)], 9, [tone_*v for v in (.45, .6, .85, 1.0, .95, .85, .9, 1., .8)], wraps=1); craft.turns(m, (x, 0, q-.085*k_), (0, 0, 1), .030*k_, .030*k_, 4, .004, look.REED, 'rope', up=(1, 0, 0))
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



def coil(m, at, r=.13, n=4, thick=.016, tilt=(0., 0.), seed=1):
    """A rope coiled by the arm and laid down: n turns, no two quite alike, its end tucked over them. About 130 triangles a turn."""
    g = np.random.default_rng(seed); A = rot(0, *tilt); k = 9*n; t = np.linspace(0, math.tau*n, k+1); q = [np.asarray(at, float)+A @ np.array(((r+.010*math.sin(1.7*a+seed)+g.normal(0, .003))*math.cos(a), (r*.92+.010*math.cos(1.3*a))*math.sin(a), thick*(1+1.35*a/math.tau*(.9 if i % 2 else 1.)))) for i, a in enumerate(t)]
    q += [q[-1]+A @ np.array((-.5*r, -.4*r, .02)), q[-1]+A @ np.array((-1.1*r, -.9*r, -.01))]; craft.rope(m, q, thick, look.REED, sides=5, tail=False)


def stock(kind='sacks', n=3, seed=1):
    """What a store holds and nobody carries off, finished close to: 'sacks' full ones laid in courses, 'bales' cloth or wool roped in matting, 'jars' the people's own, 'crates' open and full, 'casks' open barrels, 'baskets' heaped. n: how many across. Its back lies to +y."""
    from lite import wares
    m = Mesh(); R = random.Random(f'stock{kind}{n}{seed}'); G, W, F = look.GOODS, look.WOOD, look.REED; H = ['rice']
    from lite import basketry, drape
    if kind == 'sacks': drape.stack(m, (0, 0, 0), math.pi/2, look.WEAVE, rows=min(n, 3), wide=n, tie=F, seed=seed, flip=False); [m.solid((0, 0, i*.225+.13), (.40*(n-i)-.04, .72, .24)) for i in range(min(n, 3))]
    elif kind == 'bales':
        for i in range(n):
            up = i >= (n+1)//2 and n > 2; k = i-(n+1)//2 if up else i; m.add(bale(seed+i), ((k-((n+1)//2-1)/2+(.5 if up and n % 2 == 0 else .5 if up else 0))*.66 if n > 2 else (k-(n-1)/2)*.68, R.uniform(-.02, .02), .40 if up else 0), R.uniform(-.07, .07))
    elif kind == 'wood':                       # split and stacked, its cut ends to the front, bark on some
        for k in range(n):
            for i in range(7): x = (i-3)*.135+(.065 if k % 2 else 0)+R.uniform(-.012, .012); t = R.uniform(.095, .135); craft.member(m, (x, -.24+R.uniform(-.03, .03), .065+k*.115), (x+R.uniform(-.02, .02), .24, .065+k*.115+R.uniform(-.008, .008)), t, t*R.uniform(.7, 1.), W, f'beam{R.randrange(2)}', seed=seed+k*9+i, col=R.uniform(.6, 1.05))
        m.solid((0, 0, n*.0575), (1.05, .50, n*.115))
    elif kind == 'jars':
        for i in range(n): h = R.uniform(.52, .92); m.add(wares.jar(G, 'ware1', h, h*R.uniform(.31, .38), lid=W if R.random() < .5 else None, seed=seed+i), ((i-(n-1)/2)*.54+R.uniform(-.03, .03), R.uniform(-.06, .06), 0), R.uniform(0, 6))
    elif kind == 'crates':
        from lite import cover
        for i in range(n):
            x, y, a = (i-(n-1)/2)*.80, R.uniform(-.03, .03), R.uniform(-.08, .08); m.add(wares.crate(H[(seed+i*2) % len(H)], W, G, seed=seed+i), (x, y, 0), a)
            if (i+seed) % 2:                                    # one is shut with a mat tied down over it
                g = np.random.default_rng(seed+i); X = np.array([-.475, -.405, -.375, -.20, 0, .20, .375, .405, .475]); Y = np.array([-.375, -.305, -.27, 0, .27, .305, .375]); hang = lambda v, e: np.clip(np.abs(v)-e, 0, 1); q = np.array([[(p*.97 if abs(p) > .4 else p, r_*.97 if abs(r_) > .3 else r_, .505+.055*(1-(p/.40)**2)*(1-(r_/.30)**2)*(abs(p) < .4)*(abs(r_) < .3)+g.uniform(-.006, .006)-(.17 if abs(p) > .45 else .012 if abs(p) > .39 else 0)-(.16 if abs(r_) > .35 else .012 if abs(r_) > .29 else 0)*(abs(p) < .45)) for p in X] for r_ in Y[::-1]]); q = q @ rot(a).T+(x, y, 0); cover.mat_over(m, q, F, 0., .05, True, .022, .88, (0, 0, 1), seed+i)
                for p in (-.19, .20): craft.rope(m, [np.array((x, y, 0))+rot(a) @ np.array(v) for v in ((p, -.345, .30), (p, -.345, .40), (p, -.325, .52), (p, 0, .585), (p, .325, .52), (p, .345, .40), (p, .345, .30))], .011, F, tail=False)
            else:                                               # the other holds rope in coils
                for q_, (dx, dz, t_) in enumerate(((-.17, 0, .04), (.17, .01, -.05), (.02, .09, .10))): coil(m, np.array((x, y, .500+dz))+rot(a) @ np.array((dx, .02*q_, 0)), .125, 4, .015, (t_, -t_), seed+q_)
    elif kind == 'casks':
        for i in range(n): m.add(wares.barrel(H[(seed+i*3) % len(H)], W, G, look.BRONZE if 'strap' in look.BRONZE.rows else F, 'strap' if 'strap' in look.BRONZE.rows else 'bark', seed=seed+i), ((i-(n-1)/2)*.64, R.uniform(-.04, .04), 0), R.uniform(0, 6))
    elif kind == 'baskets':
        for i in range(n):
            r, h = R.uniform(.24, .30), R.uniform(.26, .40); x, y = (i-(n-1)/2)*.74, R.uniform(-.05, .05); z = basketry.basket(m, (x, y, 0), F, r=r, h=h, form=('bowl', 'tub', 'pannier')[i % 3], yaw=R.uniform(0, 6), seed=seed+i, band=(.45, .62, (.62, .30, .20)) if i % 2 else None); g = np.random.default_rng(seed*5+i); kind_ = (i+seed) % 3
            if kind_ == 0: m.add(wares.heap(G, H[(seed+i*2) % len(H)], r*.84, .15, seed=seed+i), (x, y, z-.075))
            elif kind_ == 1:                                    # cut reed stood on end, for the next mat
                m.lathe('XanFibre', (x, y, z-.10), [(r*.80, 0), (.004, .01)], 10, .22, wraps=1)
                for _ in range(26): t_ = g.uniform(0, 6.283); q_ = r*.74*g.random()**.5; l_ = g.uniform(.30, .56); o_ = np.array((math.cos(t_), math.sin(t_), 0)); craft.bent(m, [np.array((x, y, h*.35))+o_*q_*.7, np.array((x, y, h+.06))+o_*q_, np.array((x, y, h+l_))+o_*(q_*1.35+g.uniform(0, .07))], .012, .008, F, 'thatch', col=float(g.uniform(.6, 1.1)))
            else:                                               # rope, coiled as it came off the post
                m.lathe('XanFibre', (x, y, z-.10), [(r*.80, 0), (.004, .01)], 10, .22, wraps=1); [coil(m, (x, y, z-.085+.05*q_), r*(.66-.12*q_), 3, .016, (.05*(-1)**q_, .04), seed+q_) for q_ in range(2)]
            m.solid((x, y, h/2), (r*1.8, r*1.8, h))
    return m


def _iron(m, a, b, w, t, w1=None, R=None):
    """A bar of beaten metal from a to b, w wide at a and w1 at b, t thick; its flat looks to -y."""
    a, b = np.array(a, float), np.array(b, float); d = (b-a)/np.linalg.norm(b-a); s = np.cross(d, (0, 1, 0)); s /= np.linalg.norm(s); y = np.array((0, t/2, 0)); w1 = w if w1 is None else w1
    P = [a-s*w/2, b-s*w1/2, b+s*w1/2, a+s*w/2]; F = [q-y for q in P]; B = [q+y for q in P]; v = look.BRONZE.v(next(iter(look.BRONZE.rows)), np.array([.2, .8])); L = np.linalg.norm(b-a)/look.BRONZE.metres; U = [(0, v[0]), (L, v[0]), (L, v[1]), (0, v[1])]; c = (.40, .41, .43)
    for q in (F, [F[1], F[0], B[0], B[1]], [F[3], F[2], B[2], B[3]], [F[2], F[1], B[1], B[2]], [F[0], F[3], B[3], B[0]]):
        n = np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0])); o = np.mean(q, 0)-np.mean(P, 0); m.quad(look.BRONZE.mat, *(q if n @ o > 0 else q[::-1]), U, c)


def hung_tools(L=1.6, what=('pick', 'hammer', 'rope', 'maul', 'chisels', 'saw', 'mallet'), seed=1):
    """A mason's tools on a pegged rail, each from its own peg: they belong to the room, as a smith's do. The rail's middle is the origin and the wall is y 0; the longest hangs .8 m under it."""
    m = peg_rail(L, len(what), seed); R = random.Random(f'tools{L}{what}{seed}'); W = look.WOOD; n = len(what)
    for i, k in enumerate(what):
        x = -L/2+.12+(L-.24)*i/max(n-1, 1); a = R.uniform(-.05, .05); y = -.115; z = .02; down = np.array((math.sin(a), 0, -math.cos(a))); side = np.array((math.cos(a), 0, math.sin(a))); o = np.array((x, y, z)); at = lambda u, v=0., q=0.: tuple(o+down*u+side*v+(0, q, 0))
        if k in ('pick', 'hammer', 'maul', 'mallet'):
            l, t = dict(pick=(.74, .034), hammer=(.44, .030), maul=(.82, .036), mallet=(.36, .030))[k]; craft.member(m, at(.0), at(l), t, t*.8, W, 'beam0', seed=seed+i, col=.95, up=(0, 1, 0))
            if k == 'pick':
                for g in (-1, 1): _iron(m, at(.05, g*.015), at(.065, g*.15), .050, .034, .040); _iron(m, at(.065, g*.15), at(.13, g*.30), .040, .030, .008)
            else: w, h_, d_ = dict(hammer=(.20, .075, .070), maul=(.28, .115, .11), mallet=(.22, .13, .12))[k]; block(m, at(.055, 0, 0), (w, d_, h_), np.array([[math.cos(a), 0, -math.sin(a)*-1], [0, 1, 0], [math.sin(a), 0, math.cos(a)]]), .010, 'd' if False else '', 'XanMetal' if k != 'mallet' else 'XanWood', .62 if k != 'mallet' else .8, R)
        elif k == 'chisels':
            craft.member(m, (x-.14, y+.02, -.10), (x+.14, y+.02, -.10), .05, .030, W, 'board1', seed=seed, col=.8)
            for j in range(5): u = x-.11+.055*j; l = R.uniform(.20, .30); craft.member(m, (u, y-.015, -.02), (u, y-.015, -.13), .026, .026, W, 'beam1', seed=seed+j, col=1.); _iron(m, (u, y-.015, -.13), (u, y-.015, -.13-l*.6), .016, .012, .024 if j % 2 else .008)
        elif k == 'saw':
            craft.member(m, at(.02, -.07), at(.02, .07), .03, .05, W, 'beam0', seed=seed, col=.9); _iron(m, at(.04), at(.70), .13, .006, .07)
            for j in range(16): u = .08+.038*j; e = -.065+.030*(u-.04)/.66; _iron(m, at(u, e+.006), at(u+.010, e-.014), .030, .006, .003)
        else:
            r = .115
            for j in range(4): craft.rope(m, [at(r*1.25+(r*1.25+.012*j)*-math.cos(t)*1., (r+.010*j)*math.sin(t), -.012+.018*j-.03) for t in np.linspace(0, math.tau, 13)], .012, look.REED, sides=5, tail=False)
            craft.turns(m, at(.03, 0, 0), (0, 1, 0), .05, .06, 3, .010, look.REED, 'rope', up=(0, 0, 1))
    return m


def lamp_hook(L=.36, seed=1):
    """What a hanging lamp hangs from: a bronze plate and ring in the ceiling and a chain down to the lamp's own ring. The origin is the lamp's top; the ceiling is L above it."""
    from lite import craft
    m = Mesh(); R = random.Random(f'hook{L}{seed}'); block(m, (0, 0, L-.012), (.17, .17, .024), None, .006, '', 'XanMetal', .5, R); craft.chain(m, [(0, 0, L), (0, 0, .03)], look.BRONZE, 'bar', .075, .009); craft.bent(m, [(.034*math.cos(t), 0, .012+.050*math.sin(t)) for t in np.linspace(0, math.tau, 13)], .013, .013, look.BRONZE, 'bar'); return m      # the last ring takes the lamp's own


def leaning(n=3, seed=1, what=('maul', 'pick', 'bar', 'hammer')):
    """Long-handled tools stood against a wall at y 0, each on its iron head, its haft against the stone, as they are put down at night."""
    m = Mesh(); R = random.Random(f'leaning{n}{seed}'); W = look.WOOD
    for i in range(n):
        k = what[(i+seed) % len(what)]; x = (i-(n-1)/2)*.27+R.uniform(-.03, .03); h = R.uniform(.88, 1.12); a = np.array((x+R.uniform(-.05, .05), -.30+R.uniform(-.04, .04), .05)); b = np.array((x+R.uniform(-.07, .07), -.030, h))
        if k == 'bar': _iron(m, tuple(a-(0, 0, .04)), tuple(b), .032, .032, .018); continue
        craft.bent(m, [tuple(a), tuple((a+b)/2+(R.uniform(-.012, .012), .004, 0)), tuple(b)], .036, .030, W, 'beam0', col=R.uniform(.85, 1.05)); y = R.uniform(-.25, .25)
        if k == 'pick':
            for g in (-1, 1): d = np.array((math.cos(y), math.sin(y), 0))*g; _iron(m, tuple(a+d*.02+(0, 0, .03)), tuple(a+d*.18+(0, 0, .015)), .048, .042, .036); _iron(m, tuple(a+d*.18+(0, 0, .015)), tuple(a+d*.33-(0, 0, .035)), .036, .032, .008)
        else: w_, h_ = (.25, .11) if k == 'maul' else (.17, .075); block(m, (a[0], a[1], .004), (w_, h_, h_), rot(y), .016, '', 'XanMetal', .80, R); block(m, (a[0], a[1], h_-.002), (.050, .044, .020), rot(y), .006, '', 'XanWood', .8, R)
    m.solid((0, -.2, .5), (n*.24, .34, 1.0)); return m


def reed_mat(w=2., d=1.1, seed=1, press=1.):
    """A mat of plaited reed on a stone floor, its rim rolled and its two short ends left loose: worn pale where people sit, a corner lifting. press: under 1 where furniture stands on it and holds it down. Its middle is the origin. Held rugs were tried first: they are wool and dyed, and the bare reed mat of these houses is not among them."""
    from lite import cover
    m = Mesh(); g = np.random.default_rng(seed); nx, ny = 7, 5; X, Y = np.meshgrid(np.linspace(-w/2, w/2, nx), np.linspace(d/2, -d/2, ny)); Z = .018+.008*np.abs(g.uniform(-1, 1, X.shape)); c = (int(g.integers(2))*-1, int(g.integers(2))*-1); Z[c] += .016; Z[c[0], 1 if c[1] == 0 else -2] += .005; X = X+.012*g.uniform(-1, 1, X.shape); Y = Y+.014*g.uniform(-1, 1, X.shape)
    Z = Z*press; P = np.stack([X, Y, Z], -1); cover.mat_over(m, np.swapaxes(P, 0, 1)[::-1], look.REED, 0., .09, True, .026*press, np.array(((1., 1., 1.), (.80, .74, .62), (.96, .84, .66), (.78, .82, .70))[seed % 4])*float(g.uniform(.86, 1.)), (0, 0, 1), seed)
    for s in (-1, 1):
        for i in range(int(d*34)): y = -d/2+.02+(d-.04)*(i+.5)/int(d*34); l = g.uniform(.05, .11); a = g.uniform(-.03, .03); craft.bent(m, [(s*(w/2-.01), y, .014), (s*(w/2+l*.6), y+a*.5, .012), (s*(w/2+l), y+a, .005)], .009, .006, look.REED, 'thatch', col=float(g.uniform(.7, 1.1)))      # its loose ends
    return m


def garments(L=1.5, what=(('red', .95), ('dun', .75), ('jade', .6)), seed=1):
    """Cloths and cloaks hung over a pegged rail, each in the folds it fell in, its middle at the origin and the wall at y 0. They dry here, or hang till they are wanted; the clothes a player takes are goods rows."""
    from lite import drape
    m = peg_rail(L, len(what)+1, seed); D = dict(red=(.55, .20, .13), jade=(.20, .40, .32), dun=(.52, .44, .33), straw=(.78, .66, .44), blue=(.20, .26, .40)); n = len(what)
    for i, (c, l) in enumerate(what): x = -L/2+L*(i+.5)/n; w = L/n*.72; drape.over(m, (x-w/2, -.10, .02), (x+w/2, -.10, .02+.01*(i % 2)), l, look.WEAVE, col=D[c], seed=seed+i, stripes=[(.10, .15, D['straw']), (.19, .21, D['straw'])] if i % 2 == 0 else None, r=.022)
    return m


def drawn_curtain(L=1.9, drop=2.1, dye='dun', seed=1, up=0):
    """A curtain on a pole that shuts a bed off from the room, half drawn: along x from the origin, its pole at z 0, its rings on it. up: how far over it the ceiling is that its two cords hang from."""
    from lite import drape
    m = Mesh(); D = dict(red=(.55, .20, .13), jade=(.20, .40, .32), dun=(.52, .44, .33), straw=(.78, .66, .44)); craft.member(m, (-.06, 0, 0), (L+.06, 0, 0), .045, .045, look.WOOD, 'beam0', seed=seed, col=.85); drape.curtain(m, (0, 0, -.03), (L, 0, -.03), drop, look.WEAVE, col=D[dye], open_=.45, seed=seed, rings=look.REED, band=D['straw'])
    for x in (-.05, L+.05): block(m, (x, 0, -.06), (.07, .10, .22), None, .012, '', 'XanWood', .7, random.Random(seed)); up and craft.rope(m, [(x, 0, .12), (x, 0, up)], .014, look.REED, tail=False)
    return m


def board(L=2.1, w=.78, h=.80, seed=1):
    """A table that people stand or sit at to eat: the same thick planks as the low one, on crossed trestles, its edge cut and worn by knives."""
    return low_table(L, w, h, seed)


def bale(seed=1, w=.62, d=.50, h=.40):
    """Wool or cloth pressed in matting and roped twice each way: its corners round, its sides bulged between the ropes."""
    from lite import cover
    m = Mesh(); g = np.random.default_rng(seed); n = 9; S = look.REED; a = np.linspace(-1, 1, n); pinch = lambda t: 1-.055*np.exp(-((np.abs(t)-.45)/.10)**2)
    def face(o, u, v, k, flip):
        A, B = np.meshgrid(a, a); P = o[None, None]+A[..., None]*u+B[..., None]*v; q = P/np.array([w/2, d/2, h/2]); r = (np.abs(q)**5).sum(-1, keepdims=True)**.2; q = q/np.maximum(r, 1e-6)*(1+0*r); b = np.stack([pinch(q[..., 1])*pinch(q[..., 2]*0+9), pinch(q[..., 0]), pinch(q[..., 0])*pinch(q[..., 1]*0+9)], -1); P = q*b*np.array([w/2, d/2, h/2])*(1+.010*g.uniform(-1, 1, (n, n, 1)))+[0, 0, h/2]
        c = .62+.34*np.clip(P[..., 2]/h*1.3, 0, 1); uv = np.stack([A*np.linalg.norm(u)/S.metres+seed*.3, S.v('mat', .5+.42*B)], -1); m.grid(S.mat, P if flip else P[:, ::-1], uv if flip else uv[:, ::-1], np.repeat((c if flip else c[:, ::-1])[..., None], 3, -1)*np.array([.95, .88, .78]), True)
    X, Y, Z = np.diag([w/2, d/2, h/2])
    for o, u, v, f in ((-Y, X, Z, True), (Y, -X, Z, True), (X, Y, Z, True), (-X, -Y, Z, True), (Z, X, Y, True)): face(o, u, v, 0, f)
    for x in (-.45, .45):
        q = [(x*w/2, y*d/2*.99, h/2+z*h/2*.99) for y, z in ((-.80, -1), (-.97, -.8), (-.99, 0), (-.97, .8), (-.80, .97), (0, .985), (.80, .97), (.97, .8), (.99, 0), (.97, -.8))]; craft.rope(m, q, .012, S, sides=5, tail=False)
    craft.rope(m, [(x*w/2*.99, 0, h/2+z*h/2*.99) for x, z in ((-.97, -.9), (-.99, 0), (-.97, .8), (-.80, .97), (0, 1.0), (.80, .97), (.97, .8), (.99, 0), (.97, -.9))], .012, S, sides=5, tail=False); m.solid((0, 0, h/2), (w*.96, d*.96, h*.98)); return m


def boarded(w, d, wide=.26, seed=1):
    """Split boards over the joists of a low room, seen from below, a corner of the room at the origin and their faces at z 0: no two of one width or tone, gaps of dark between them, soot in the grain."""
    m = Mesh(); R = random.Random(f'boarded{w}{d}{seed}'); S = look.WOOD; y = 0.
    m.quad('XanRock', (0, 0, .05), (0, d, .05), (w, d, .05), (w, 0, .05), None, .30)
    while y < d-.03:
        b = min(d-y, wide*R.uniform(.72, 1.28)); b = d-y if d-y-b < .10 else b; x = -R.uniform(0, 1.2)
        z = R.uniform(0, .012)
        while x < w:
            L = R.uniform(1.7, 2.9); x0, x1 = max(x, 0), min(x+L-.001, w); row = f'board{R.randrange(4)}'; u = R.random()*3; v0, v1 = (float(S.v(row, t)) for t in (.04, .96)); t = R.uniform(.50, .86)
            if x1-x0 > .05:
                y0, y1 = y+.003, y+b-.003; m.quad(S.mat, (x0, y0, z), (x0, y1, z), (x1, y1, z), (x1, y0, z), [(u, v0), (u, v1), (u+(x1-x0)/S.metres, v1), (u+(x1-x0)/S.metres, v0)], t)
                for yy, f in ((y0, 1), (y1, 0)): q = [(x0, yy, z), (x1, yy, z), (x1, yy, z+.035), (x0, yy, z+.035)]; m.quad(S.mat, *(q if not f else q[::-1]), [(u, v0), (u+1, v0), (u+1, v0+.01), (u, v0+.01)], t*.5)
            x += L
        y += b
    return m


def shutter(w=.66, h=.9, open_=1.9, seed=1):
    """A plank shutter thrown open against a wall at y 0, hung at x 0 from two bronze straps on pins; it turns to +x when shut. Its foot is z 0. open_: radians it stands open."""
    m = Mesh(); R = random.Random(f'shutter{w}{h}{seed}'); c, s = math.cos(math.pi-open_*0-.10), math.sin(-.10); u = np.array([-math.cos(.10), -math.sin(.10), 0]); n = np.array([-u[1], u[0], 0])*-1.; k = max(3, round(w/.17))
    for i in range(k): a = w*(i+.5)/k; craft.member(m, tuple(u*a-np.array([0, .035, 0])+(0, 0, R.uniform(0, .012))), tuple(u*a-np.array([0, .035, 0])+(0, 0, h-R.uniform(0, .012))), w/k-.006, .030, look.WOOD, f'board{i % 4}', seed=seed+i, col=R.uniform(.7, .95), up=tuple(n))
    for z in (h*.20, h*.80): craft.member(m, tuple(u*.02-np.array([0, .062, 0])+(0, 0, z)), tuple(u*(w-.03)-np.array([0, .062, 0])+(0, 0, z)), .034, .085, look.WOOD, 'board1', seed=seed+7, col=.8); block(m, tuple(u*.16-np.array([0, .088, 0])+(0, 0, z-.022)), (.20, .008, .030), rot(.10), .003, '', 'XanMetal', .26, R); craft.pin(m, (0, -.05, z-.06), (0, -.05, z+.06), .017, look.BRONZE, 'bar' if 'bar' in look.BRONZE.rows else next(iter(look.BRONZE.rows)))
    return m


PIECES = {f.__name__: f for f in (carvers_bench, leaning, stock, garments, drawn_curtain, board, reed_mat, bale, hung_tools, boarded, shutter, firebowl, cold_brazier, oil_lamp, bed_ledge, bench, counter, hearth, shelf, basin, joists, peg_rail, workpiece, arch, low_table, drying_line)}


def shelf_stack(kind='bowls', count=4, seed=1):
    """Nested pottery or folded linens for a fixed store, centred at shelf level."""
    from lite import drape
    rng = random.Random(seed)
    m = Mesh()
    if kind == 'cloth':
        for j in range(count):
            drape.cushion(m, (rng.uniform(-.01,.01),0.,j*.054), .29,.335,.068,
                          look.WEAVE, yaw=rng.uniform(-.09,.09), row='linen',
                          col=((.85,.52,.37),(.96,.87,.64),(.42,.62,.55))[j%3],
                          n=7, hem=True, seed=seed+j, dent=.03)
    elif kind == 'bowls':
        for j in range(count):
            dye = ((.68,.30,.17),(.83,.59,.35),(.29,.50,.43))[j%3]
            m.lathe('XanDry', (0,0,j*.051),
                    [(.044,0),(.059,.008),(.061,.025),(.111,.077),(.132,.12),
                     (.135,.133),(.126,.139),(.116,.121),(.098,.088),(.051,.04),(0,.037)],
                    18, dye, phase=rng.random())
            m.lathe('XanDry', (0,0,j*.051),[(.127,.109),(.133,.115),(.134,.122)],
                    18, (.95,.78,.48))
    else:
        raise ValueError(kind)
    return m


def drying_rail(L=2., seed=1):
    """Cross rail lashed beneath a pair of joists. Centre on their lower faces."""
    m = Mesh()
    craft.member(m, (-L/2-.065,0,-.036), (L/2+.065,0,-.036), .071,.087,
                 look.WOOD, 'beam1', seed=seed)
    for side in (-1,1):
        for k in (-1,0,1):
            x = side*L/2+.017*k
            craft.rope(m, [(x,-.054,.09),(x,-.055,-.067),(x,-.03,-.09),
                           (x,.037,-.09),(x,.052,-.067),(x,.05,.09)],.009,look.REED)
    m.solid((0,0,-.036),(L+.13,.071,.087))
    return m
