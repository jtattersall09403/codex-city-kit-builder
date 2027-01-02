"""What the priests left standing, and what thieves bring: altars, star tables, benches for the dead, the great lamp, the slab with its sockets; tripod, sledge and saw.

Each stands on the origin with its front to -y. Tried first: the held altars (Nordic, or of the Nine) and the game's hoists, which are parts of mills.
"""
import math
import random

import numpy as np

import xanlook as look
from fittings import T, _band
from lite import craft, hollow
from lite.mesh import Mesh
from stones import broken, SLAB, block, hull, rot, weather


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
    m = Mesh(); R = random.Random(f'star{w}{seed}'); block(m, (0, 0, 0), (w, w, h-.02), None, .04, 'du', R=R); top = h; f_ = w/2+.17
    for i in range(4): block(m, rot(i*math.pi/2) @ np.array((-.12, -w/2-.05, -.03)), (w+.09, .24, .13), rot(i*math.pi/2), .035, 'd', R=R, rough=.12)      # the step it stands on
    for i in range(4): _band(m, 'fret', -w/2+.06, w/2-.06, .05, h-.12, -w/2-.012, A=rot(i*math.pi/2))
    a = np.linspace(0, math.tau, basins, endpoint=False)+math.pi/basins; r = w*.36; q = w*.075; H = [[(r*math.cos(b)+q*math.cos(c), r*math.sin(b)+q*math.sin(c), top) for c in np.linspace(0, math.tau, 8, endpoint=False)] for b in a]; e = w*.10; H.append([(x*e, y*e, top) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    m.poly(SLAB, [(x*w/2, y*w/2, top) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], None, .80, H)
    for o in H:
        c = np.mean(o, 0); n = len(o); low = [(c[0]+(p[0]-c[0])*.8, c[1]+(p[1]-c[1])*.8, top-.022) for p in o]
        for i in range(n): j = (i+1) % n; m.quad(SLAB, o[j], o[i], low[i], low[j], None, .55) if np.cross(np.subtract(o[i], o[j]), np.subtract(low[i], o[j]))[:2] @ (c[:2]-np.array(o[i][:2])) > 0 else m.quad(SLAB, o[i], o[j], low[j], low[i], None, .55)
        m.poly(SLAB, low, None, .62)
    for i, b in enumerate(a):                      # inlaid bronze lines from the middle to each basin, and the ring they stand on
        A = rot(b); m.quad(SLAB, *[A @ np.array(p) for p in ((e*1.45, -.022, top+.004), (r-q-.02, -.022, top+.004), (r-q-.02, .022, top+.004), (e*1.45, .022, top+.004))], [(0, .27), (.8, .27), (.8, .30), (0, .30)], .34); c = a[(i+1) % basins]; P = [(k*math.cos(t), k*math.sin(t), top+.004) for k, t in ((r-.02, b+q/r+.03), (r+.02, b+q/r+.03), (r+.02, c-q/r-.03 if c > b else c+math.tau-q/r-.03), (r-.02, c-q/r-.03 if c > b else c+math.tau-q/r-.03))]; m.quad(SLAB, *P, [(0, .27), (0, .30), (.5, .30), (.5, .27)], 1.)
    m.solid((0, 0, h/2), (w, w, h)); m.top = top; return weather(m, damp=.1, green=.05)


def vakka(s=.30, seed=1):
    """A vakka stone: a ball of clear stone that holds daylight, ground true, in a low carved cup that is part of what it stands on, the cup on a drum with a belt of signs. s: across the cup."""
    m = Mesh(); R = random.Random(f'vakka{s}{seed}'); m.lathe(SLAB, (0, 0, -.01), [(1.02*s, 0), (1.02*s, .07*s), (.90*s, .10*s), (.84*s, .22*s), (.90*s, .30*s), (.90*s, .38*s), (.76*s, .42*s), (.60*s, .36*s), (.50*s, .22*s)], 20, [.55, .85, .6, .9, .8, 1., 1., .7, .35], wraps=2); q = .60*s; c = np.array((0, 0, .36*s+q*.62))
    for i in range(12): t = math.tau*i/12; block(m, rot(t) @ np.array((.875*s, 0, .115*s)), (.05*s, .24*s, .10*s), rot(t), .012*s, '', R=R, tone=.95)      # a ring of beads round its waist
    v0, v1, tall = look.BAND['glyph']; rr = 1.30*s; hh = .62*s; n_ = 20      # the drum under it, its foot at -hh
    m.lathe(SLAB, (0, 0, -hh), [(1.42*s, 0), (1.42*s, .10*s), (1.32*s, .13*s), (1.28*s, .16*s), (1.28*s, .48*s), (1.34*s, .50*s), (1.34*s, .60*s), (1.24*s, .625*s), (.9*s, .63*s)], n_, [.5, .85, .8, .6, .6, .7, 1., 1., .8], wraps=3)
    for i in range(n_): t0, t1 = math.tau*i/n_, math.tau*(i+1)/n_; k_ = tall/(.30*s)/4*math.tau*rr/n_; m.quad('XanTrim', *[(rr*math.cos(t), rr*math.sin(t), -hh+z_*s) for t, z_ in ((t0, .17), (t1, .17), (t1, .47), (t0, .47))], [(k_*i, v0), (k_*(i+1), v0), (k_*(i+1), v1), (k_*i, v1)], .95)
    g_ = np.random.default_rng(seed); nv, nt = 7, 11; V = np.linspace(-.9, math.pi/2, nv); T = np.linspace(0, math.tau, nt+1); E_ = np.array([[c+q*(1+(.045*g_.normal() if 0 < i < nv-1 else 0))*np.array((math.cos(v)*math.cos(t+.28*(i % 2)), math.cos(v)*math.sin(t+.28*(i % 2)), math.sin(v))) for t in T[:-1]] for i, v in enumerate(V)]); E_ = np.concatenate([E_, E_[:, :1]], 1)      # ground in facets, each with its own light
    for i in range(nv-1):
        for j in range(nt):
            d_ = (.42+.34*(i+.5)/nv+.26*g_.random())*np.array((1., .70, .34)); u_ = .24+.12*g_.random(2)+np.array((0, .36)); tr = [(E_[i, j], E_[i, j+1], E_[i+1, j+1]), (E_[i, j], E_[i+1, j+1], E_[i+1, j])]
            for p_ in tr:
                n_2 = np.cross(p_[1]-p_[0], p_[2]-p_[0]); ln = np.linalg.norm(n_2)
                if ln > 1e-9: m.tris('XanGlow', [p_], [[(u_[0], u_[1]), (u_[0]+.05, u_[1]), (u_[0], u_[1]+.05)]], d_*g_.uniform(.86, 1.12), np.tile(n_2/ln, (1, 3, 1)))
    for i in range(4):                                         # held by four bronze claws that grow from a ring
        t = math.tau*i/4+.4; u = np.array((math.cos(t), math.sin(t), 0)); craft.rope(m, [c+1.05*q*(u*math.cos(v)+(0, 0, math.sin(v))) for v in (-.75, -.35, .05, .42, .70)]+[c+1.16*q*(u*math.cos(.82)+(0, 0, math.sin(.82)))], .050*s, look.BRONZE, 'bar', sides=5, tail=False)
    m.solid((0, 0, c[2]), (1.2*q, 1.2*q, 1.9*q)); m.solid((0, 0, .18*s), (1.8*s, 1.8*s, .38*s)); return m


def niche_god(h=.82, seed=1):
    """A seated god as tall as an arm is long, cut from the block a niche was made for and set in it with lime: nobody carries it off. It stands on its own plinth with a band of signs; its back is y +.2."""
    import carved
    m = Mesh(); R = random.Random(f'nichegod{h}{seed}'); k = (h-.12)/4.02; block(m, (0, 0, 0), (.50*h/.7, .52*h/.7, .12), None, .018, 'd', R=R, rough=.06); _band(m, 'glyph', -.25*h/.7+.02, .25*h/.7-.02, .02, .085, -.26*h/.7-.004); carved.laid(m, 'figure', k, (0, 0, .118), deep=1.3); m.solid((0, 0, h/2), (.50*h/.7, .52*h/.7, h)); return weather(m, damp=.2, green=.2)


def bier(L=2.1, w=.86, h=.62, seed=1):
    """A bench for the dead, hollowed a little, with a stone for the neck. A held skeleton lies along it, its head at -x."""
    m = Mesh(); R = random.Random(f'bier{seed}'); block(m, (0, 0, 0), (L-.16, w-.14, h-.18), None, .02, 'du', R=R); block(m, (0, 0, h-.18), (L, w, .18), None, .035, 'd', R=R, rough=.06); block(m, (-L/2+.30, 0, h), (.16, .42, .10), None, .03, 'd', R=R)
    for i in (0, 2): _band(m, 'glyph', -L/2+.14, L/2-.14, .06, h-.28, -(w-.14)/2-.012, A=rot(i*math.pi/2))
    m.solid((0, 0, h/2), (L, w, h)); return weather(m, damp=.2, green=.1)


def great_lamp(h=2.6, r=.72, seed=1):
    """A lamp for ships to steer by: a bronze bowl as wide as a cart's wheel on a stepped stone."""
    m = Mesh(); R = random.Random(f'lamp{h}'); z = 0.
    for w, q in ((1.7, .28), (1.35, .26), (.95, h-1.24)): block(m, (0, 0, z), (w, w, q), None, .04, 'd', R=R, taper=.0 if q < .4 else .12); z += q
    for i in range(4): x0, y0, x1, y1 = look.PANEL['serpent']; A = rot(i*math.pi/2); m.quad('XanRelief', *[A @ np.array(p) for p in ((-.3, -.487, .62), (.3, -.487, .62), (.29, -.455, .62+h-1.40), (-.29, -.455, .62+h-1.40))], [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 1.1)
    block(m, (0, 0, z), (1.15, 1.15, .16), None, .04, '', R=R); z += .16
    m.lathe('XanMetal', (0, 0, z), [(.26, 0), (.30, .10), (r*.80, .26), (r, .50), (r+.04, .54), (r-.02, .55), (r*.76, .32), (.03, .24)], 18, [.8, .8, .95, 1.1, 1.2, 1., .5, .35], wraps=3, vscale=1.7); m.solid((0, 0, .27), (1.7, 1.7, .54)); m.solid((0, 0, h/2), (1.05, 1.05, h)); m.fire = ('brazier', (0, 0, z+.36), 1.1); return m


def sun_disc(r=1.5):
    """The sun in beaten bronze, gone green where the damp lies, hung flat on a wall: its back at y 0, its middle at the origin."""
    import carved
    m = Mesh(); carved.laid(m, 'sun', r); m.solid((0, -.06, 0), (r*1.6, .12, r*1.6)); return m


def sun_bay(r=1.75, seed=1):
    """The stepped bay that a sun hangs in: three square frames of dressed stone, each standing out beyond the last, signs cut round the middle one. Its back is y 0, its middle the origin."""
    m = Mesh(); R = random.Random(f'bay{r}{seed}')
    for a, d, t in ((r+.10, .14, .26), (r+.36, .28, .34), (r+.70, .44, .36)):
        for g in (-1, 1):
            n = 3
            for i in range(n): h = 2*a/n; block(m, (g*(a+t/2), -d/2, -a+i*h), (t, d, h-.006), None, .03, 'k', R=R, rough=.08, tone=R.uniform(.82, 1.)); w = 2*(a+t)/n; block(m, (-a-t+w*(i+.5), -d/2, a if g > 0 else -a-t), (w-.006, d, t), None, .03, 'k', R=R, rough=.08, tone=R.uniform(.82, 1.))
    v0, v1, tall = look.BAND['glyph']; a = r+.36; b = .24; k = tall/b/4; y = -.288
    for g in (-1, 1): L = 2*a; m.quad('XanTrim', (-a, y, g*(a+.17)-b/2), (a, y, g*(a+.17)-b/2), (a, y, g*(a+.17)+b/2), (-a, y, g*(a+.17)+b/2), [(0, v0), (L*k, v0), (L*k, v1), (0, v1)], .95); x = g*(a+.17); m.quad('XanTrim', (x+b/2, y, -a), (x+b/2, y, a), (x-b/2, y, a), (x-b/2, y, -a), [(0, v0), (L*k, v0), (L*k, v1), (0, v1)], .95)
    return weather(m, damp=.2, green=.15)


def slab_door(w=1.5, h=2.5, sockets=3, seed=1):
    """The slab that seals a chamber: carved, with sockets for vakka stones. It is a leaf of its own; its hinge foot is the origin, it runs along +x, .26 thick."""
    m = Mesh(); R = random.Random(f'slab{seed}'); block(m, (w/2, 0, 0), (w-.02, .26, h-.02), None, .03, '', R=R, tone=.95); x0, y0, x1, y1 = look.PANEL['serpent']
    for s in (-1, 1): A = rot(0 if s < 0 else math.pi); q = [A @ np.array(p) for p in ((-w*.36, -.142, .22), (w*.36, -.142, .22), (w*.36, -.142, .22+w*1.05), (-w*.36, -.142, .22+w*1.05))]; m.quad('XanRelief', *[p+(w/2, 0, 0) for p in q], [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 1.15)
    for i in range(sockets): x = w/2+(i-(sockets-1)/2)*w*.27; a = np.linspace(0, math.tau, 13); P = lambda k, y: [(x+k*math.cos(b), y, h-.42+k*math.sin(b)) for b in a]; A, B, C = P(.115, -.145), P(.085, -.16), P(.075, -.09); [(m.quad('XanMetal', A[j], A[j+1], B[j+1], B[j], [(0, .9), (.1, .9), (.1, .95), (0, .95)], 1.2), m.quad(SLAB, B[j], B[j+1], C[j+1], C[j], None, .35)) for j in range(12)]; m.poly(SLAB, C[:-1], None, .2)
    m.solid((w/2, 0, h/2), (w-.02, .26, h)); return m


def jaw_bar(seed=1):
    """A bronze bar between carved jaws, set in a wall at the height of a hand: its back is at y 0."""
    import carved
    m = Mesh(); block(m, (0, -.05, .72), (.86, .16, .98), None, .03, 'k', R=random.Random(1)); h = carved.head('reptile', .62); m.add(h, (0, -.10, .86)); m.hulls = []; craft.member(m, (0, -.36, 1.12), (0, -.92, 1.16), .05, .05, look.BRONZE, 'bar', col=1.2); block(m, (0, -.92, 1.08), (.24, .06, .06), None, .01, '', 'XanMetal', 1.2); m.solid((0, -.35, 1.1), (.5, .6, .6)); return m


def cargo_net(m, end, R):
    """Six full sacks in a net of cord, slung from `end`, .78 under it and about a metre across: what any hoist or derrick lifts."""
    c = end-(0, 0, .78); a = np.linspace(0, math.tau, 14)[:-1]; hull(m, [c+(x, y, z) for x in (-.38, .38) for y in (-.38, .38) for z in (-.5, .3)])
    for i, (x, y, z, s) in enumerate(((-.17, -.12, -.44, .46), (.18, .12, -.42, .44), (.02, -.04, -.14, .46), (-.16, .17, -.16, .40), (.20, -.16, -.16, .40), (.0, .05, .12, .40))):      # full sacks, each tied at its neck
        q_ = Mesh(); q_.lathe('XanWeave', (0, 0, 0), [(.02, 0), (s*.34, .01), (s*.50, s*.16), (s*.52, s*.36), (s*.42, s*.58), (s*.20, s*.72), (s*.09, s*.78), (s*.15, s*.88), (.02, s*.86)], 10, [.5, .62, .8, .92, 1., .9, .6, .9, .6], wraps=1); A_ = rot(i*1.1, .35*(-1)**i, .3*(i % 3-1)); [m._put(k_, P_ @ A_.T+c+(x, y, z), U_, C_*np.array((1.25, 1.08, .80)), N_ @ A_.T) for k_, v_ in q_.parts.items() for P_, U_, C_, N_ in v_]
    rad = lambda z: .50*math.sqrt(max(0, 1-((z+.06)/.62)**2))+.03
    for t in a: [craft.rope(m, [c+(rad(z)*math.cos(t+g*(z+.6)*1.1), rad(z)*math.sin(t+g*(z+.6)*1.1), z) for z in np.linspace(-.62, .44, 7)]+[end], .011, look.REED, sides=4, tail=False) for g in (-1, 1)]
    for z in np.linspace(-.42, .30, 4):          # a knot where two cords cross
        for t in a: u = t+(z+.6)*1.1; block(m, c+(rad(z)*math.cos(u), rad(z)*math.sin(u), z-.028), (.040, .040, .036), rot(u), .02, '', 'XanFibre', .9, R)



def cargo(seed=1):
    """A `cargo_net` by itself, to hang where any rope ends: its knot is the origin."""
    m = Mesh(); cargo_net(m, np.zeros(3), random.Random(seed)); return m


def tripod(h=3.1, spread=1.25, drop=1.2, load='face', seed=1):
    """Three poles lashed at the head with a rope and a block, to lift what is too heavy for two. `drop`: how far the load hangs under the head. load: 'face' (a slab in a sling), 'net' (bales in a net), None (the hook)."""
    from lite import works
    m = Mesh(); R = random.Random(f'tripod{h}{load}{seed}'); top = np.array([0, 0, h])
    for i in range(3): a = i*math.tau/3+.5; p = np.array([math.cos(a)*spread, math.sin(a)*spread, 0]); u = (top-p)/np.linalg.norm(top-p); works.pole(m, p, top+u*.35, .065, look.WOOD, seed=i); m.hull(np.array([p+(s*.08, t*.08, 0) for s in (-1, 1) for t in (-1, 1)]+[top+(s*.08, t*.08, 0) for s in (-1, 1) for t in (-1, 1)]))
    craft.turns(m, top-(0, 0, .02), (0, 0, 1), .26, .26, 5, .022, look.REED, 'rope', up=(1, 0, 0)); end = top-(0, 0, drop)
    [block(m, top-(g*.06, 0, .62), (.036, .16, .42), None, .015, '', 'XanWood', .85, R) for g in (-1, 1)]; craft.pin(m, top-(.13, 0, .42), top-(-.13, 0, .42), .022, look.BRONZE, 'bar'); craft.pin(m, top-(.04, 0, .42), top-(-.04, 0, .42), .105, look.WOOD, 'beam0', sides=12, heads=(False, False)); craft.rope(m, [top-(0, 0, .1), top-(0, 0, .35)], .018, look.REED); craft.rope(m, [top-(0, .05, .40), end], .016, look.REED); craft.rope(m, list(hollow.curve([top-(0, -.08, .40), (spread*.18, .16, h*.62), (spread*.36, .33, h*.30), (spread*.50, .46, .10), (spread*.56, .58, .022), (spread*.44, .76, .020), (spread*.24, .74, .020), (spread*.18, .56, .022), (spread*.34, .46, .034)], .07)[0]), .016, look.REED)
    if load == 'face':
        A = rot(.3, .04); q = block(m, end-(0, 0, .95), (.95, .34, .72), A, .04, '', R=R, rough=.12); hull(m, q); v0, v1, tall = look.BAND['glyph']; f = lambda x, z_, y=-.178: end+(0, 0, -.95)+A @ np.array((x, y, z_)); m.quad('XanTrim', f(-.42, .40), f(.42, .40), f(.42, .62), f(-.42, .62), [(.2, v0), (.2+.84*tall/.22/4, v0), (.2+.84*tall/.22/4, v1), (.2, v1)], .95)
        for s in (-1, 1):                                       # two bronze eyes let into its head in lead, and a chain from each to the hook
            x = s*.27; block(m, f(x, .712, 0), (.15, .13, .020), A, .006, '', 'XanMetal', .55, R); craft.rope(m, [f(x-.045, .70, 0), f(x-.050, .775, 0), f(x, .815, 0), f(x+.050, .775, 0), f(x+.045, .70, 0)], .014, look.BRONZE, 'bar', sides=6, tail=False, col=.42); craft.chain(m, [f(x, .795, 0), end+(0, 0, .02)], look.BRONZE, 'bar', .085, .012, col=.42)
        craft.rope(m, [end+(0, .05, .05), end+(0, .055, -.02), end+(0, .0, -.06), end+(0, -.055, -.02), end+(0, -.045, .03)], .016, look.BRONZE, 'bar', sides=6, tail=False, col=.42)
    if load == 'net':
        cargo_net(m, end, R)
    return m


def hoist(L=2.6, seed=1, down=0.):
    """A squared beam over a shaft with a sheave slung from it in a strop of rope: its middle at the origin, along x. down: how far under it the two parts of its rope meet at the load."""
    m = Mesh(); craft.member(m, (-L/2, 0, 0), (L/2, 0, 0), .17, .20, look.WOOD, 'beam0', seed=seed); craft.lashing(m, (0, 0, 0), (1, 0, 0), .185, .215, 6, .017, look.REED, col=.72); R = random.Random(seed)
    for g in (-1, 1): block(m, (g*.055, 0, -.56), (.034, .15, .42), None, .015, '', 'XanWood', .85, R); [block(m, (g*.075, 0, -.56+dz), (.012, .165, .035), None, .003, '', 'XanMetal', .7, R) for dz in (.06, .34)]; craft.rope(m, [(g*.03, g*.02, -.10), (g*.045, 0, -.22)], .018, look.REED, tail=False)
    craft.pin(m, (.10, 0, -.36), (-.10, 0, -.36), .020, look.BRONZE, 'bar'); q_ = Mesh(); q_.lathe('XanWood', (0, 0, -.034), [(.004, 0), (.045, 0), (.05, .008), (.185, .008), (.192, .016), (.160, .034), (.192, .052), (.185, .060), (.05, .060), (.045, .068), (.004, .068)], 18, [.5, .8, .5, .95, 1., .45, 1., .95, .5, .8, .5], wraps=1); q_ = {k: [(P @ np.array([[0, 0, -1.], [0, 1, 0], [1, 0, 0]])+(0, 0, -.36), UV, C, N @ np.array([[0, 0, -1.], [0, 1, 0], [1, 0, 0]])) for P, UV, C, N in v] for k, v in q_.parts.items()}; [m._put(k, *r) for k, v in q_.items() for r in v]
    for g in (-1, 1): craft.lashing(m, (g*(L/2-.22), 0, 0), (1, 0, 0), .185, .215, 3, .016, look.REED, col=.72)
    if down: craft.rope(m, [(0, -.02, -down), (0, -.10, -down*.72), (0, -.182, -.50), (0, -.172, -.36), (0, -.12, -.235), (0, 0, -.185), (0, .12, -.235), (0, .172, -.36), (0, .182, -.50), (0, .10, -down*.72), (0, .02, -down)], .015, look.REED, sides=6)      # over the wheel and down to the load, twice
    return m


def stele(w=1.5, h=2.6, t=.42, panel='serpent', lean=0., roll=0., seed=1, cut=False):
    """A great carved slab: a border of signs all round each broad face, a figure in relief within it, signs along its edges. It stands with its foot at 0 and its faces to -y and +y; lean tips it back, roll lays it over to its right, in radians, and it rests on its lowest corner. What the old ones put behind a god, or before a door."""
    m = Mesh(); R = random.Random(f'stele{w}{h}{panel}{seed}'); hull(m, block(m, (0, 0, 0), (w, t, h), None, .05, '', R=R, rough=.036 if cut else .16)); b = .235*min(1., w/1.5); v0, v1, tall = look.BAND['glyph']; k = tall/b/4; x0, y0, x1, y1 = look.PANEL[panel]; e = .006
    for f in (-1, 1):
        y = f*(t/2+e); P = lambda x, z, o=0.: (-f*x, y+f*o, z); W, H = w/2-.07, h-.07
        for (ax, az), (bx, bz) in (((-W, .07), (W, .07)), ((W, .07+b), (W, H-b)), ((W, H), (-W, H)), ((-W, H-b), (-W, .07+b))):
            d = np.array((bx-ax, bz-az)); L = np.hypot(*d); d = d/L; n = np.array((-d[1], d[0])); q = [(ax, az), (bx, bz), (bx+n[0]*b, bz+n[1]*b), (ax+n[0]*b, az+n[1]*b)]; u = R.random(); m.quad('XanTrim', *[P(*p) for p in q], [(u, v0), (u+L*k, v0), (u+L*k, v1), (u, v1)], .92)
        iw, ih = 2*(W-b), H-.07-2*b; r = (x1-x0)*2/((y1-y0)*1.); q = min(iw/r, ih); pw, ph = q*r, q; cz = .07+b+ih/2
        if cut:
            from carved import relief
            relief(m, panel, P(-pw/2, cz-ph/2), (-f*pw, 0, 0), (0, 0, ph))
        else:
            m.quad('XanRelief', P(-pw/2, cz-ph/2), P(pw/2, cz-ph/2), P(pw/2, cz+ph/2), P(-pw/2, cz+ph/2), [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], .95)
        for g in (-1, 1): a = W-b+.01; A = lambda x, z: P(x, z, .0); at = [(-a, .07+b), (-a, H-b)] if g < 0 else [(a, H-b), (a, .07+b)]; craft.rope(m, [A(*at[0]), A(*at[1])], .022, craft.Stock('XanSlab', dict(rope=(.1, .2)), 4.), 'rope', sides=4, tail=False)
    for g in (-1, 1):
        u = R.random(); kk = tall/(t-.10)/4; q = [(g*(w/2+e), -g*(t/2-.05), .1), (g*(w/2+e), g*(t/2-.05), .1), (g*(w/2+e), g*(t/2-.05), h-.1), (g*(w/2+e), -g*(t/2-.05), h-.1)]; m.quad('XanTrim', *q, [(u, v0), (u, v1), (u+(h-.2)*kk, v1), (u+(h-.2)*kk, v0)], .85)
    if lean or roll:
        A = np.array([[1, 0, 0], [0, math.cos(lean), math.sin(lean)], [0, -math.sin(lean), math.cos(lean)]]) @ np.array([[math.cos(roll), 0, math.sin(roll)], [0, 1, 0], [-math.sin(roll), 0, math.cos(roll)]]); low = min((P @ A.T)[..., 2].min() for rows in m.parts.values() for P, *_ in rows)
        for rows in m.parts.values():
            for i, (P, UV, C, N) in enumerate(rows): rows[i] = (P @ A.T-(0, 0, low), UV, C, N @ A.T)
        m.hulls[:] = [np.asarray(q) @ A.T-(0, 0, low) for q in m.hulls]
    return weather(m, damp=.3, green=.30)


def _mound(w, d, h, seed, cell=.12):
    """The lie of a bank of broken stone: (X, Y, Z, z(x, y)). Its edge frays out under the floor, never along a line."""
    from stones import noise
    nx, ny = max(10, round(w/cell)), max(10, round(d/cell)); X, Y = np.meshgrid(np.linspace(-w/2, w/2, nx+1), np.linspace(-d/2, d/2, ny+1)); q = np.stack([X, Y, 0*X+seed], -1); n = lambda k: noise(q, k).reshape(X.shape); r = np.sqrt((X/(w/2))**2+(Y/(d/2))**2)+.16*n(1.3)+.08*n(4.)
    Z = h*np.clip(1-r, 0, 1)**.8*(1+.35*n(1.1))+(.09*n(3.5)+.055*n(8.)+.035*n(15.))*np.clip((1-r)*5, 0, 1)-.07*np.clip((r-.90)*7, 0, 1); z = lambda x, y: float(np.interp(y, Y[:, 0], [np.interp(x, X[0], row) for row in Z])); return X, Y, Z, z


def rubble(w=3.4, d=2.4, h=.55, n=190, seed=1):
    """What lies between great stones that fell from a height: a bank of broken stone in its own dust, deep in the middle, with pieces of every size bedded in it. Its foot is the floor; a man can walk over it. Lay `scree` with the same numbers over it."""
    from stones import noise
    m = Mesh(); R = random.Random(f'rubble{w}{d}{h}{seed}'); X, Y, Z, z = _mound(w, d, h, seed, max(.12, math.sqrt(w*d/1000)))
    q = np.stack([X, Y, 0*X+seed], -1); c = (.58+.20*noise(q, 2.).reshape(X.shape)+.24*noise(q, 11.).reshape(X.shape))[..., None]*np.array([.86, .82, .74]); m.grid('XanRock', np.stack([X, Y, Z], -1), np.stack([X/1.1, Y/1.1], -1), np.clip(c, .1, 1), True)
    for i in range(min(n, 40)):
        a, k = R.uniform(0, math.tau), R.random()**.6*.97; x, y = k*w/2*math.cos(a), k*d/2*math.sin(a); s = .15+.42*R.random()**2.2*(1.1-.5*k); broken(m, (x, y, z(x, y)-s*.16), (s*R.uniform(.9, 1.7), s*R.uniform(.7, 1.1), s*R.uniform(.45, .8)), rot(R.uniform(0, 6.3), R.uniform(-.5, .5), R.uniform(-.4, .4)), R, SLAB, R.uniform(.68, 1.08), snaps=R.randint(1, 3))
    hull(m, [(x*w/2, y*d/2, 0) for x in (-.8, .8) for y in (-.8, .8)]+[(x*w/2, y*d/2, h*.62) for x in (-.35, .35) for y in (-.35, .35)]); return weather(m, damp=.4, green=.06)


def scree(w=3.4, d=2.4, h=.55, n=105, seed=1, lot=1, big=.13):
    """The small stone over a `rubble` of the same numbers and out past its edge: sharp, of every size, thickest at the rim. lot: another throw of stones over the same bank; big: the largest. No solid."""
    m = Mesh(); R = random.Random(f'scree{w}{d}{h}{seed}{lot}'); z = _mound(w, d, h, seed, max(.12, math.sqrt(w*d/1000)))[3]
    for i in range(n):
        a, k = R.uniform(0, math.tau), R.random()**.45*1.16; x, y = k*w/2*math.cos(a), k*d/2*math.sin(a); s = .03+big*R.random()**1.7; broken(m, (x, y, max(z(x, y), 0)-s*.14), (s*R.uniform(.9, 2.), s*R.uniform(.6, 1.1), s*R.uniform(.3, .75)), rot(R.uniform(0, 6.3), R.uniform(-.4, .4), R.uniform(-.3, .3)), R, SLAB, R.uniform(.55, 1.05), snaps=R.randint(1, 3))
    return weather(m, damp=.4, green=.05)


def straw(w=1.26, L=2.04, seed=1):
    """Loose packing reeds under a load, thinnest at the four corners."""
    m = Mesh()
    r = random.Random(seed)
    for i in range(162):
        a = r.uniform(0, math.tau)
        radius = r.random()**.42
        x, y = radius*math.sin(a)*w/2, radius*math.cos(a)*L/2
        angle = r.uniform(-1, 1) if i%3 else a
        dx, dy = r.uniform(.10,.26)*math.sin(angle), r.uniform(.12,.32)*math.cos(angle)
        craft.bent(m, [(x-dx, y-dy, .003), (x, y, r.uniform(.009,.035)), (x+dx, y+dy, .002)],
                   .014, .005, look.REED, 'thatch', col=r.uniform(.78,1.27))
    return m


def sledge(L=1.9, w=.85, load=True, seed=1, padded=False):
    """A stone-hauler's sledge: two runners turned up in front (-y), slats, and a wrapped face roped down on straw."""
    m = Mesh(); R = random.Random(f'sledge{L}{seed}')
    for s in (-1, 1): craft.bent(m, craft.smooth_path([(s*w*.40, L/2, .07), (s*w*.40, -L*.30, .07), (s*w*.40, -L*.46, .16), (s*w*.40, -L*.56, .34)], .15), .10, .12, look.WOOD, 'beam0')
    for i in range(6): y = L*.44-i*L*.155; craft.member(m, (-w/2, y, .16), (w/2, y, .16), .15, .05, look.WOOD, f'board{i % 4}', seed=i)
    craft.member(m, (-w/2, -L*.50, .27), (w/2, -L*.50, .27), .07, .07, look.WOOD, 'beam0'); m.solid((0, 0, .1), (w, L, .2))
    if load:
        q = block(m, (.01, .04, .28), (.66, 1.04, .38), rot(.03), .035, '', R=R, rough=.14, tone=.92); hull(m, q); pts_ = [np.asarray(q)]; pts_.append(broken(m, (-.02, .0, .655), (.62, .84, .30), rot(-.05), R, tone=1.02, worn=.07, snaps=2)); hull(m, pts_[1]); v0, v1, tall = look.BAND['glyph']
        for g in (-1, 1): k = tall/.26/4; m.quad('XanTrim', *[(.01+g*.338, .04-g*(-y_)*.44, z_) for y_, z_ in ((-1, .35), (1, .35), (1, .61), (-1, .61))], [(.1, v0), (.1+.88*k, v0), (.1+.88*k, v1), (.1, v1)], .95)
        k = tall/.24/4; m.quad('XanTrim', (-.27, -.487, .36), (.29, -.487, .36), (.29, -.487, .60), (-.27, -.487, .60), [(.4, v0), (.4+.56*k, v0), (.4+.56*k, v1), (.4, v1)], .95)
        from lite import cover
        if padded:
            from lite import drape
            drape.cushion(m, (0., .02, .175), 1.04, 1.51, .155, look.WEAVE,
                          seed=seed, dent=.42, n=11, hem=True, col=(1.,.84,.60))
            # The stolen cheek of a relief is cradled on the slab,
            # face up between the two ropes.
            import carved
            carving = Mesh()
            carved.laid(carving, 'mask_old', 1.16)
            A = np.array([[1.,0.,0.],[0.,0.,1.],[0.,-1.,0.]])
            for mat, rows in carving.parts.items():
                for P, uv, col, normal in rows:
                    m.parts.setdefault(mat, []).append((P @ A.T+(-.02,-.035,.882),uv,col,normal @ A.T))
            # The outer layer is loosely tied beneath the compressed pad.
            drape.cushion(m, (0.,.05,.145), 1.14, 1.60, .125, look.WEAVE,
                          seed=seed+7, dent=.55, n=9, hem=True, col=(.76,.63,.46))
            g = np.random.default_rng(seed)
            for sign in (-1,1):
                for y in (-.57,-.29,-.01,.27,.55):
                    cover.fringe(m, (.48*sign,y-.15,.23), (.48*sign,y+.15,.23),
                                 (sign,0,-.52), .24, (sign*.4,0,1), look.REED, g=g)
                for x in (-.31,0.,.31):
                    cover.fringe(m, (x-.16,.70*sign,.23), (x+.16,.70*sign,.23),
                                 (0,sign,-.62), .25, (0,.42*sign,1), look.REED, g=g)
                for y in (-.83,.79):
                    for j in range(4):
                        u = sign*w*.40+.018*(j-1.5)
                        craft.rope(m, [(u,y-.05,.066),(u,y-.068,.17),(u,y-.05,.204),
                                       (u,y+.05,.204),(u,y+.07,.12),(u,y+.045,.054)],
                                   .009, look.REED, sides=5, tail=False)
        else:
            X, Y = np.meshgrid(np.linspace(-.47, .47, 7), np.linspace(.70, -.66, 9)); Z = .215+.035*np.random.default_rng(seed).random(X.shape)-.16*np.clip(np.abs(X)-.40, 0, 1)*3; cover.mat_over(m, np.swapaxes(np.stack([X, Y, Z], -1), 0, 1)[::-1], look.REED, 0., .09, True, .03, .9, (0, 0, 1), seed)      # the reed mat it is bedded on
        for g in (-1, 1): craft.member(m, (g*.385, -.52, .225), (g*.385, .60, .225), .055, .075, look.WOOD, 'beam0', seed=seed+g); [block(m, (g*.385, y, .255), (.05, .035, .09), None, .006, '', 'XanWood', .7, R) for y in (-.40, .05, .48)]      # the chocks it is wedged between
        from scipy.spatial import ConvexHull
        for y in (-.26, .22):                                   # two ropes over both stones, tight on every edge they cross, and down to the chocks
            out = {1: [], -1: []}
            for zz in np.linspace(.30, max(float(np.asarray(v)[:, 2].max()) for v in pts_)-.004, 15):
                xs = [x_ for v in pts_ for P_ in (np.asarray(v)[:, [0, 2]],) for V_ in (P_[ConvexHull(P_).vertices],) for (xa, za), (xb, zb) in zip(V_, np.roll(V_, -1, 0)) if (za-zz)*(zb-zz) <= 0 and abs(zb-za) > 1e-6 for x_ in (xa+(xb-xa)*(zz-za)/(zb-za),)]
                if xs: out[1].append((max(xs)+.008, zz)); out[-1].append((min(xs)-.008, zz))
            top_ = out[1][-1][1]+.012; H_ = out[-1]+[(out[-1][-1][0]*.6, top_), (out[1][-1][0]*.6, top_)]+out[1][::-1]; craft.rope(m, [(-.395, y, .235), *[(x_, y+.012*math.sin(9*z_), z_) for x_, z_ in H_], (.395, y, .235)], .013, look.REED, sides=6, tail=False)
        g_ = np.random.default_rng(seed+3)
        for _ in range(0 if padded else 70): x_, y_ = g_.uniform(-.46, .46), g_.uniform(-.72, .72); a_ = g_.uniform(0, 6.3); l_ = g_.uniform(.08, .2); craft.bent(m, [(x_, y_, .245), (x_+l_*.5*math.cos(a_), y_+l_*.5*math.sin(a_), .262), (x_+l_*math.cos(a_), y_+l_*math.sin(a_), .240)], .006, .004, look.REED, 'thatch', col=float(g_.uniform(.7, 1.15)))      # straw under the load
    return m



def saw_left(L=1.75, lean=.22, seed=1):
    """The thieves' two-man saw, stood on its end against whatever they were cutting: its foot at the origin, it leans back towards +y."""
    m = Mesh(); A = rot(0, 0, 0) @ np.array([[1, 0, 0], [0, math.cos(lean), math.sin(lean)], [0, -math.sin(lean), math.cos(lean)]]); q = lambda x, y, z: tuple(A @ np.array((x, y, z))); n = 26; Z = np.linspace(.12, L-.12, n+1)
    for s in (-1, 1):
        for a, b in zip(Z, Z[1:]):
            w = lambda z: .085+.035*math.sin(math.pi*(z-.12)/(L-.24)); P = [q(-w(a), s*.004, a), q(w(a), s*.004, a), q(w(b), s*.004, b), q(-w(b), s*.004, b)]; m.quad('XanMetal', *(P if s < 0 else P[::-1]), None, .55); c = (a+b)/2; T = [q(w(a), s*.004, a), q(w(c)+.030, 0, c), q(w(b), s*.004, b)]; m.tris('XanMetal', [T if s < 0 else T[::-1]], [[(.1, .1), (.2, .15), (.1, .2)]], .8)
    for z in (.06, L-.06): craft.member(m, q(-.19, 0, z), q(.19, 0, z), .042, .042, look.WOOD, 'beam0', seed=seed); craft.lashing(m, q(0, 0, z), (1, 0, 0), .05, .05, 3, .008, look.REED)
    return m


def saw(L=1.7, seed=1):
    """A two-man stone saw standing in its cut: the blade's foot is z 0, it lies along x."""
    m = Mesh(); block(m, (0, 0, 0), (L, .012, .16), None, .004, '', 'XanMetal', .8, random.Random(1)); [craft.member(m, (s*(L/2-.05), 0, .06), (s*(L/2-.05), 0, .52), .045, .045, look.WOOD, 'beam0') for s in (-1, 1)]; m.solid((0, 0, .1), (L, .05, .2)); return m


PIECES = {f.__name__: f for f in (altar, offering_shelf, star_table, vakka, niche_god, bier, great_lamp, sun_disc, sun_bay, slab_door, jaw_bar, tripod, sledge, straw, cargo, saw, saw_left, hoist, stele, rubble, scree)}
