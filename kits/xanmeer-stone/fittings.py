"""What stands fixed in a xanmeer's rooms and courts: altars, bowls for fire, the slab with its sockets, beds for people who sleep on stone.

Each stands on the origin with its front to -y. A thing that holds a fire gives where it burns in `m.fire` = (kind, at, width).
Tried first, for every one: the held altars and braziers (Nordic, Imperial or of the Nine), the Argonian mods' furniture (wood and reed), and Tsonac's town benches.
"""
import math
import random

import numpy as np

import look
from lite import craft
from lite.mesh import Mesh
from stones import SLAB, U, block, course, cuts, hull, rot, sweep, weather

T = 'XanTrim'


def _band(m, name, x0, x1, z, high, y, mat=T, A=None, col=1.08, u=0.):
    v0, v1, t = look.BAND[name]; k = t/high/4; A = np.eye(3) if A is None else A; m.quad(mat, *[A @ np.array(q) for q in ((x0, y, z), (x1, y, z), (x1, y, z+high), (x0, y, z+high))], [(u, v0), (u+(x1-x0)*k, v0), (u+(x1-x0)*k, v1), (u, v1)], col)


def altar(w=1.9, d=1.0, h=.96, who='old', seed=1):
    """A block with a worn dish in its top and a carved band round it."""
    m = Mesh(); R = random.Random(f'altar{w}{seed}'); block(m, (0, 0, 0), (w+.36, d+.36, .18), None, .035, 'd', R=R); block(m, (0, 0, .18), (w-.10, d-.10, h-.42), None, .02, 'du', R=R)
    for i in range(4): A = rot(i*math.pi/2); a, y = ((w, d) if i % 2 == 0 else (d, w)); _band(m, 'eye' if who == 'old' else 'wave', -a/2+.08, a/2-.08, .24, h-.54, -(y-.10)/2-.012, T if who == 'old' else 'XanPaint', A)
    block(m, (0, 0, h-.24), (w+.10, d+.10, .24), None, .04, 'd', R=R, rough=.06); m.solid((0, 0, h/2), (w+.08, d+.08, h)); m.solid((0, 0, .09), (w+.36, d+.36, .18)); return weather(m, damp=.3, green=.1)


def offering_shelf(w=2.2, steps=2, seed=1):
    """Stone steps against a wall for things left there. Its back is at y 0, it stands out to -y; each step is .34 deep and .42 high."""
    m = Mesh(); R = random.Random(f'shelf{w}{steps}{seed}')
    for i in range(steps):
        y1 = -.36*(steps-i); z = .42*(i+1); block(m, (0, y1/2, z-.14), (w, -y1, .14), None, .025, 'k', R=R, rough=.05); block(m, (0, y1/2+.04, z-.42), (w-.12, -y1-.08, .28), None, .012, 'kdu', R=R, tone=.86); m.solid((0, y1/2, z/2), (w, -y1, z)); _band(m, 'meander', -w/2+.10, w/2-.10, z-.36, .16, y1+.075)
    return weather(m, damp=.3, green=.1)


def star_table(w=3.0, h=.34, basins=8, seed=1):
    """A low square table cut with the sky: a ring of basins, one for each month's star, round a middle that holds a glowing stone. Things can be laid in the basins."""
    m = Mesh(); R = random.Random(f'star{w}{seed}'); block(m, (0, 0, 0), (w, w, h-.02), None, .04, 'du', R=R); top = h
    for i in range(4): _band(m, 'fret', -w/2+.06, w/2-.06, .05, h-.12, -w/2-.012, A=rot(i*math.pi/2))
    a = np.linspace(0, math.tau, basins, endpoint=False)+math.pi/basins; r = w*.36; q = w*.075; H = [[(r*math.cos(b)+q*math.cos(c), r*math.sin(b)+q*math.sin(c), top) for c in np.linspace(0, math.tau, 8, endpoint=False)] for b in a]; e = w*.10; H.append([(x*e, y*e, top) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    m.poly(SLAB, [(x*w/2, y*w/2, top) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], None, 1.02, H)
    for o in H:
        c = np.mean(o, 0); n = len(o); low = [(c[0]+(p[0]-c[0])*.8, c[1]+(p[1]-c[1])*.8, top-.022) for p in o]
        for i in range(n): j = (i+1) % n; m.quad(SLAB, o[j], o[i], low[i], low[j], None, .55) if np.cross(np.subtract(o[i], o[j]), np.subtract(low[i], o[j]))[:2] @ (c[:2]-np.array(o[i][:2])) > 0 else m.quad(SLAB, o[i], o[j], low[j], low[i], None, .55)
        m.poly(SLAB, low, None, .62)
    for i, b in enumerate(a):                      # inlaid bronze lines from the middle to each basin, and the ring they stand on
        A = rot(b); m.quad('XanMetal', *[A @ np.array(p) for p in ((e*1.45, -.022, top+.004), (r-q-.02, -.022, top+.004), (r-q-.02, .022, top+.004), (e*1.45, .022, top+.004))], [(0, .27), (.8, .27), (.8, .30), (0, .30)], 1.); c = a[(i+1) % basins]; P = [(k*math.cos(t), k*math.sin(t), top+.004) for k, t in ((r-.02, b+q/r+.03), (r+.02, b+q/r+.03), (r+.02, c-q/r-.03 if c > b else c+math.tau-q/r-.03), (r-.02, c-q/r-.03 if c > b else c+math.tau-q/r-.03))]; m.quad('XanMetal', *P, [(0, .27), (0, .30), (.5, .30), (.5, .27)], 1.)
    m.solid((0, 0, h/2), (w, w, h)); m.top = top; return weather(m, damp=.1, green=.05)


def vakka(s=.30, seed=1):
    """A vakka stone: a cut crystal that holds daylight. s: across."""
    m = Mesh(); r = np.random.default_rng(seed); n = 6; a = np.linspace(0, math.tau, n, endpoint=False); L = [np.column_stack((k*np.cos(a+t), k*np.sin(a+t), np.full(n, z))) for k, z, t in ((.30*s, 0, 0), (.5*s, .30*s, .5), (.40*s, .95*s, .4))]; tip = np.array([0, 0, 1.35*s])
    for p, q in zip(L, L[1:]): [m.quad('XanGlow', p[i], p[(i+1) % n], q[(i+1) % n], q[i], [(.23, .63), (.37, .63), (.37, .77), (.23, .77)], r.uniform(.7, 1.)) for i in range(n)]
    [m.tris('XanGlow', [L[2][i], L[2][(i+1) % n], tip], [(.23, .63), (.37, .63), (.3, .77)], r.uniform(.8, 1.)) for i in range(n)]; m.solid((0, 0, .6*s), (.7*s, .7*s, 1.2*s)); return m


def bier(L=2.1, w=.86, h=.62, seed=1):
    """A bench for the dead, hollowed a little, with a stone for the neck. A held skeleton lies along it, its head at -x."""
    m = Mesh(); R = random.Random(f'bier{seed}'); block(m, (0, 0, 0), (L-.16, w-.14, h-.18), None, .02, 'du', R=R); block(m, (0, 0, h-.18), (L, w, .18), None, .035, 'd', R=R, rough=.06); block(m, (-L/2+.30, 0, h), (.16, .42, .10), None, .03, 'd', R=R)
    for i in (0, 2): _band(m, 'glyph', -L/2+.14, L/2-.14, .06, h-.28, -(w-.14)/2-.012, A=rot(i*math.pi/2))
    m.solid((0, 0, h/2), (L, w, h)); return weather(m, damp=.2, green=.1)


def firebowl(h=.98, r=.40, seed=1):
    """A stone bowl on a square stepped foot. The fire is the game's."""
    m = Mesh(); R = random.Random(f'bowl{h}{seed}'); block(m, (0, 0, 0), (.62, .62, .16), None, .03, 'd', R=R); block(m, (0, 0, .16), (.40, .40, h-.50), None, .03, 'd', R=R, taper=.16); block(m, (0, 0, h-.34), (.50, .50, .08), None, .02, '', R=R)
    m.lathe(SLAB, (0, 0, h-.27), [(.20, 0), (r*.86, .10), (r, .24), (r, .27), (r-.07, .27), (r-.11, .17), (.02, .14)], 12, [.7, .85, 1., 1., .8, .4, .3], wraps=1); m.solid((0, 0, h/2), (.62, .62, h)); m.fire = ('brazier', (0, 0, h-.12), max(.58, 2*(r-.10))); return weather(m, damp=.3, green=.05)


def great_lamp(h=2.6, r=.72, seed=1):
    """A lamp for ships to steer by: a bronze bowl as wide as a cart's wheel on a stepped stone."""
    m = Mesh(); R = random.Random(f'lamp{h}'); z = 0.
    for w, q in ((1.7, .28), (1.35, .26), (.95, h-1.24)): block(m, (0, 0, z), (w, w, q), None, .04, 'd', R=R, taper=.0 if q < .4 else .12); z += q
    for i in range(4): x0, y0, x1, y1 = look.PANEL['serpent']; A = rot(i*math.pi/2); m.quad('XanRelief', *[A @ np.array(p) for p in ((-.3, -.487, .62), (.3, -.487, .62), (.29, -.455, .62+h-1.40), (-.29, -.455, .62+h-1.40))], [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 1.1)
    block(m, (0, 0, z), (1.15, 1.15, .16), None, .04, '', R=R); z += .16
    m.lathe('XanMetal', (0, 0, z), [(.26, 0), (.30, .10), (r*.80, .26), (r, .50), (r+.04, .54), (r-.02, .55), (r*.76, .32), (.03, .24)], 18, [.8, .8, .95, 1.1, 1.2, 1., .5, .35], wraps=3, vscale=1.7); m.solid((0, 0, .27), (1.7, 1.7, .54)); m.solid((0, 0, h/2), (1.05, 1.05, h)); m.fire = ('brazier', (0, 0, z+.36), 1.1); return m


def sun_disc(r=1.5, seed=1):
    """The sun in beaten bronze, hung flat on a wall: its back at y 0, its middle at the origin. Rays, a rim and a boss, each with its own thickness."""
    m = Mesh(); n = 32; a = np.linspace(0, math.tau, n+1); ring = lambda k, y: np.column_stack((k*np.cos(a), np.full(n+1, y), k*np.sin(a))); S = [(r*1.0, 0, .8), (r*1.0, -.07, 1.2), (r*.955, -.10, 1.3), (r*.90, -.07, .9), (r*.87, -.035, .75), (r*.34, -.035, .85), (r*.31, -.09, 1.2), (r*.27, -.11, 1.3), (r*.20, -.12, 1.1), (r*.10, -.20, 1.2), (.001, -.22, 1.3)]; run = 0.
    for (k0, y0, c0), (k1, y1, c1) in zip(S, S[1:]):
        P, Q = ring(k0, y0), ring(k1, y1); q = np.stack([P, Q]); lo = .62 if abs(k0+k1-1.21*r) < .1*r or k1 > .95*r else .27; uv = np.stack([np.stack([V[:, 0]*.5, lo+.17*V[:, 2]/r], -1) for V in (P, Q)]); [m.quad('XanMetal', P[i], P[i+1], Q[i+1], Q[i], [uv[0, i], uv[0, i+1], uv[1, i+1], uv[1, i]], [c0, c0, c1, c1]) for i in range(n)]
    for i in range(16):
        b = math.tau*i/16; long = .84 if i % 2 == 0 else .66; w = .085 if i % 2 == 0 else .06; d, s = np.array([math.cos(b), 0, math.sin(b)]), np.array([-math.sin(b), 0, math.cos(b)]); A, B, C, D = d*r*.35-s*w*r, d*r*long, d*r*.35+s*w*r, d*r*.42+np.array([0, -.085, 0]); [q.__iadd__([0, -.036, 0]) for q in (A, B, C)]
        for t in ((A, B, D), (B, C, D)): v = np.cross(t[1]-t[0], t[2]-t[0]); t = t if v[1] < 0 else (t[0], t[2], t[1]); m.tris('XanMetal', t, [(q[0]*.5, .27+.17*(q[2]/r)) for q in t], 1.)
    m.solid((0, -.06, 0), (r*1.6, .12, r*1.6)); return m


def slab_door(w=1.5, h=2.5, sockets=3, seed=1):
    """The slab that seals a chamber: carved, with sockets for vakka stones. It is a leaf of its own; its hinge foot is the origin, it runs along +x, .26 thick."""
    m = Mesh(); R = random.Random(f'slab{seed}'); block(m, (w/2, 0, 0), (w-.02, .26, h-.02), None, .03, '', R=R, tone=.95); x0, y0, x1, y1 = look.PANEL['serpent']
    for s in (-1, 1): A = rot(0 if s < 0 else math.pi); q = [A @ np.array(p) for p in ((-w*.36, -.142, .22), (w*.36, -.142, .22), (w*.36, -.142, .22+w*1.05), (-w*.36, -.142, .22+w*1.05))]; m.quad('XanRelief', *[p+(w/2, 0, 0) for p in q], [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 1.15)
    for i in range(sockets): x = w/2+(i-(sockets-1)/2)*w*.27; a = np.linspace(0, math.tau, 13); P = lambda k, y: [(x+k*math.cos(b), y, h-.42+k*math.sin(b)) for b in a]; A, B, C = P(.115, -.145), P(.085, -.16), P(.075, -.09); [(m.quad('XanMetal', A[j], A[j+1], B[j+1], B[j], [(0, .9), (.1, .9), (.1, .95), (0, .95)], 1.2), m.quad(SLAB, B[j], B[j+1], C[j+1], C[j], None, .35)) for j in range(12)]; m.poly(SLAB, C[:-1], None, .2)
    m.solid((w/2, 0, h/2), (w-.02, .26, h)); return m


def jaw_bar(seed=1):
    """A bronze bar between carved jaws, set in a wall at the height of a hand: its back is at y 0."""
    import carved
    m = Mesh(); block(m, (0, -.05, .72), (.86, .16, .98), None, .03, 'k', R=random.Random(1)); h = carved.head('reptile', .62, 1500); m.add(h, (0, -.10, .86)); m.hulls = []; craft.member(m, (0, -.36, 1.12), (0, -.92, 1.16), .05, .05, look.BRONZE, 'bar', col=1.2); block(m, (0, -.92, 1.08), (.24, .06, .06), None, .01, '', 'XanMetal', 1.2); m.solid((0, -.35, 1.1), (.5, .6, .6)); return m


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


def hearth(w=1.35, seed=1):
    """A square hearth of kerb-stones on the floor, two higher ones to set a pot's bar on."""
    m = Mesh(); R = random.Random(f'hearth{w}'); s = .24
    for i in range(4): A = rot(i*math.pi/2); q = cuts(R, w-s, .62); [block(m, A @ np.array(((a+b)/2-w/2, -w/2+s/2, 0)), (b-a-.008, s, .14), A, .035, 'd', R=R, rough=.12) for a, b in zip(q, q[1:])]; m.solid(A @ np.array((0, -w/2+s/2, .07)), (w, s, .14), i*math.pi/2)
    for g in (-1, 1): block(m, (g*(w/2-s/2), 0, .20), (s, .34, .44), None, .03, 'd', R=R); m.solid((g*(w/2-s/2), 0, .42), (s, .34, .44))
    m.quad(SLAB, *[(x*(w/2-s), y*(w/2-s), .05) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], None, .20); m.fire = ('hearth', (0, 0, .06), max(.85, w-2*s-.02)); return m


def shelf(L=1.8, boards=3, d=.34, gap=.46, foot=.52, seed=1):
    """Stone shelves on corbels, on a wall at y 0. The lowest is `foot` over the floor and `gap` clear under the next."""
    m = Mesh(); R = random.Random(f'shelves{L}{boards}{seed}')
    for i in range(boards):
        z = foot+gap*i; block(m, (0, -d/2, z), (L, d, .07), None, .018, 'k', R=R, rough=.04); m.solid((0, -d/2, z+.035), (L, d, .07)); [block(m, (g*(L/2-.22), -d*.36, z-.16), (.14, d*.72, .16), None, .03, 'ku', R=R) for g in (-1, 1)]
    return m


PIECES = {f.__name__: f for f in (altar, offering_shelf, star_table, vakka, bier, firebowl, great_lamp, sun_disc, slab_door, jaw_bar, bed_ledge, bench, counter, hearth, shelf)}


def basin(w=1.8, d=1.3, h=.52, seed=1):
    """A stone trough for running water, or for washing. Its water is the game's."""
    m = Mesh(); R = random.Random(f'basin{w}{d}{seed}'); t = .22
    for i in range(4): A = rot(i*math.pi/2); a, y = ((w, d) if i % 2 == 0 else (d-2*t, w)); block(m, A @ np.array((0, -y/2+t/2, 0)), (a, t, h), A, .035, 'd', R=R, rough=.05); m.solid(A @ np.array((0, -y/2+t/2, h/2)), (a, t, h), i*math.pi/2); _band(m, 'ripple', -a/2+.06, a/2-.06, .12, h-.28, -y/2-.010, 'XanPaint', A)
    m.quad(SLAB, *[(x*(w/2-t), y*(d/2-t), .10) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], None, .4); m.solid((0, 0, .05), (w, d, .1)); return weather(m, damp=.4, green=.35)


PIECES['basin'] = basin


def tripod(h=3.1, spread=1.25, drop=1.2, load='face', seed=1):
    """Three poles lashed at the head with a rope and a block, to lift what is too heavy for two. `drop`: how far the load hangs under the head. load: 'face' (a slab in a sling), 'net' (bales in a net), None (the hook)."""
    from lite import works
    m = Mesh(); R = random.Random(f'tripod{h}{load}{seed}'); top = np.array([0, 0, h])
    for i in range(3): a = i*math.tau/3+.5; p = np.array([math.cos(a)*spread, math.sin(a)*spread, 0]); u = (top-p)/np.linalg.norm(top-p); works.pole(m, p, top+u*.35, .065, look.WOOD, seed=i); m.hull(np.array([p+(s*.08, t*.08, 0) for s in (-1, 1) for t in (-1, 1)]+[top+(s*.08, t*.08, 0) for s in (-1, 1) for t in (-1, 1)]))
    craft.turns(m, top-(0, 0, .02), (0, 0, 1), .26, .26, 5, .022, look.REED, 'rope', up=(1, 0, 0)); end = top-(0, 0, drop)
    block(m, top-(0, 0, .52), (.10, .20, .28), None, .02, '', 'XanWood', .7, R); craft.rope(m, [top-(0, 0, .1), top-(0, 0, .35)], .018, look.REED); craft.rope(m, [top-(0, .05, .40), end], .016, look.REED); craft.rope(m, craft.smooth_path([top-(0, -.08, .40), (spread*.35, .3, h*.45), (spread*.6, .5, .02), (spread*.4, .75, .02), (spread*.15, .62, .02)], .15), .016, look.REED)
    if load == 'face': q = block(m, end-(0, 0, .95), (.95, .34, .72), rot(.3, .06), .04, '', R=R, rough=.12); hull(m, q); [craft.rope(m, [end, end+rot(.3) @ np.array((s*.36, 0, -.24))], .014, look.REED) for s in (-1, 1)]; [craft.turns(m, end+rot(.3) @ np.array((s*.30, 0, -.60)), rot(.3) @ np.array((1., 0, 0)), .40, .80, 2, .016, look.REED, 'rope') for s in (-1, 1)]
    if load == 'net':
        c = end-(0, 0, .78); a = np.linspace(0, math.tau, 11)[:-1]; hull(m, [c+(x, y, z) for x in (-.38, .38) for y in (-.38, .38) for z in (-.5, .3)])
        for i, (x, y, z, s) in enumerate(((-.16, -.12, -.44, .5), (.18, .12, -.42, .46), (.02, -.02, -.10, .52))): block(m, c+(x, y, z), (s, s*.72, s*.62), rot(i*1.1, .12), .09, '', 'XanFibre' if False else 'XanWood', .85, R)
        rad = lambda z: .50*math.sqrt(max(0, 1-((z+.06)/.62)**2))+.03
        for t in a: [craft.rope(m, [c+(rad(z)*math.cos(t+g*(z+.6)*1.1), rad(z)*math.sin(t+g*(z+.6)*1.1), z) for z in np.linspace(-.62, .44, 7)]+[end], .010, look.REED, sides=4, tail=False) for g in (-1, 1)]
    return m


def sledge(L=1.9, w=.85, load=True, seed=1):
    """A stone-hauler's sledge: two runners turned up in front (-y), slats, and a wrapped face roped down on straw."""
    m = Mesh(); R = random.Random(f'sledge{L}{seed}')
    for s in (-1, 1): craft.bent(m, craft.smooth_path([(s*w*.40, L/2, .07), (s*w*.40, -L*.30, .07), (s*w*.40, -L*.46, .16), (s*w*.40, -L*.56, .34)], .15), .10, .12, look.WOOD, 'beam0')
    for i in range(6): y = L*.44-i*L*.155; craft.member(m, (-w/2, y, .16), (w/2, y, .16), .15, .05, look.WOOD, f'board{i % 4}', seed=i)
    craft.member(m, (-w/2, -L*.50, .27), (w/2, -L*.50, .27), .07, .07, look.WOOD, 'beam0'); m.solid((0, 0, .1), (w, L, .2))
    if load:
        import carved
        h = carved.head('reptile', .92, 1500); m.add(h, (0, .50, .20), 0.); m.hulls = []; m.solid((0, 0, .5), (.62, 1.05, .62)); [craft.turns(m, (0, y, .50), (0, 1, 0), .72, .66, 2, .016, look.REED, 'rope', up=(1, 0, 0)) for y in (.22, -.12)]
    return m


def saw(L=1.7, seed=1):
    """A two-man stone saw standing in its cut: the blade's foot is z 0, it lies along x."""
    m = Mesh(); block(m, (0, 0, 0), (L, .012, .16), None, .004, '', 'XanMetal', .8, random.Random(1)); [craft.member(m, (s*(L/2-.05), 0, .06), (s*(L/2-.05), 0, .52), .045, .045, look.WOOD, 'beam0') for s in (-1, 1)]; m.solid((0, 0, .1), (L, .05, .2)); return m


PIECES.update({f.__name__: f for f in (tripod, sledge, saw)})
