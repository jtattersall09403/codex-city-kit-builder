"""The crocodile light: a stone head on the top of a drowned town, a lamp in its jaws, and the rooms under its throat where smugglers live."""
import math

import numpy as np

import ruins
import halls
import relics
import carved
import fittings
import inside
import outside
from lite import wares
from place import U, Place, ground, look, seam
from stones import noise
from street import boat

L = 11.                                  # the head, neck to snout
F = 1.3                                  # the landing, and the foot of the head
WAY = (1.55, 2.35)
JAW = F+.115*L                           # the tongue
NECK = 4.6                               # y of the neck, where the door is
BED = -6.6


def land(x, y):
    P = np.stack([x, y, 0*x], -1); d = np.hypot(x, y); return BED+1.6*np.clip(1-d/16, 0, 1)+.5*noise(P, .22).reshape(np.shape(x))+.12*noise(P, .9, 3.).reshape(np.shape(x))


def oil(h=1.55, seed=1): return wares.jar(wares.shelf(look.CLAY, 'XanGoods'), 'ware1', h, .40*h/1.2, lid=look.WOOD, seed=seed)


def outdoors():
    P = Place('CrocodileLight', water=0.); u = lambda n: round(n*U, 4)
    for i in range(2): P.put(ruins.drum, (0, 0, F-.7-3.6*(2-i)), 0., r=7.9, h=3.66, taper=.15, cope=False, n=28, seed=1+i)
    P.put(ruins.drum, (0, 0, F-.7), 0., r=8.3, h=.70, n=28, band='glyph', seed=3); P.put(disc, (0, 0, F-.01), 0., r=7.9)
    # the landing before the jaws, with its stairs down into the sea
    w = 4; y0 = -11.6; HEAPS = []
    for a, b, n in (((-w/2*U, y0), 0., w), ((w/2*U, y0), math.pi/2, 3), ((-w/2*U, y0+3*U), -math.pi/2, 3)): P.put(outside.tier, (*a, F-3.66), b, L=u(n), h=3.66, state='worn', band='eye')
    for i, (a0, L_, d_) in enumerate(((3.6, 2.6, 1.6), (4.05, 2.2, 1.2), (5.6, 2.8, 1.7), (.4, 2.4, 1.4), (1.5, 3.0, 1.8), (2.6, 2.6, 1.3))): P.put(outside.wall_creeper, (8.2*math.cos(a0), 8.2*math.sin(a0), F-2.4), a0+math.pi/2, L=L_, h=2.4, seed=2+i, full=.9)
    for x, y, n_, q in ((-6.6, -3.6, 6, 5), (6.2, -4.4, 8, 3)): HEAPS.append((x, y, 1.9, 1.5, n_, .80, q))
    P.put(outside.paving, (-w/2*U, y0, F-.02), 0., w=u(w), d=u(3)); P.put(outside.flight, (0, y0, F-2.6), 0., w=u(1.6), h=2.6, cheeks=.45, state='worn', down=2.4)
    for g in (-1, 1): P.put(outside.newel, (g*(w/2*U-.5), y0+.5, F), 0., w=.66); P.put(outside.mooring, (g*(w/2*U-.45), y0+2.7, F), g*.3)
    P.put(carved.head, (0, NECK, F), 0., kind='crocodile', L=L, way=WAY)
    s = JAW-F; P.put(outside.flight, (0, NECK-L+.35, F), 0., w=1.5, h=round(s, 4), rise=.21, going=.30, cheeks=.30, state='worn')
    P.put(outside.house, (0, NECK+1.75, F), 0., w=5.4, d=2.4, h=round(JAW-F+2.5+.95, 4), doors=(), who='old', state='worn', crown='glyph', parapet=.35); P.put(portal_in, (0, NECK-.16, JAW), 0.); P.put(relics.sun_bay, (0, NECK+2.95, F+2.35), math.pi, r=.62); P.put(relics.sun_disc, (0, NECK+3.08, F+2.35), math.pi, r=.62); P.put(ruins.roots, (-1.9, NECK+2.95, F), math.pi, h=round(JAW-F+3.0, 3), wide=1.9, trunk=False, seed=3)
    for (x_, y_), a_, L_ in (((-w/2*U, y0), 0., 3.0), ((w/2*U-3.0, y0), 0., 2.8), ((-w/2*U, y0+3*U-.3), -math.pi/2, 4.4), ((w/2*U, y0+.4), math.pi/2, 4.4)): P.put(ruins.curtain, (x_, y_, F-.05), a_, L=L_, drop=.95, y=-.20, seed=int(L_*3) % 5+1, tone=.55)      # weed that hangs from the landing's edge
    P.door('throat', (0, NECK-.13, JAW), 0., 'down the throat')
    P.put(fittings.firebowl, (-.0, NECK-L*.80, round(P.top(0., NECK-L*.80, 3.6)-.03, 3)), 0., h=.72, r=.62)
    for x, y, n, r_, h_, k in ((-19, 6, 3, 3.1, 3.4, 1), (17, 14, 4, 2.7, 3.3, 2), (21, -10, 2, 3.3, 3.9, 3), (-16, -15, 3, 2.5, 2.7, 4)):          # the drowned town's towers
        g = float(land(np.array(float(x)), np.array(float(y))))-.6
        for i in range(n): P.put(ruins.drum, (x, y, g+i*h_), k*.7, r=r_-.22*i, h=h_, taper=.12, band='fret' if i == n-1 else None, cope=i == n-1, n=20, seed=k)
        HEAPS.append((x+.5, y-.3, r_*1.2, r_, 6, .8, k)); P.put(outside.wall_creeper, (x-.7, y-r_+.30, g+(n-1)*h_), 0., L=1.4, h=round(h_, 3), seed=k, full=.5)
    P.put(boat, (4*U+.2, y0+2.6, -.16), 1.45, dry=True); P.put(boat, (-2.7*U, y0-.9, -.16), .35, dry=True)
    for g in (-1, 1):
        for k, (u_, d) in enumerate(((.30, .8), (.52, .6), (.70, .5))): P.put(ruins.curtain, (g*(.245-.09*u_)*L, NECK-(u_ if g < 0 else u_+.11)*L, F+.355*L), -g*-math.pi/2 if g > 0 else -math.pi/2, L=1.2, drop=d, y=-.10, seed=3+k)
    for q, (a0, a1) in enumerate(((.2, 1.1), (1.9, 2.9), (3.4, 4.2))): seam(P, (7.4*math.cos(a0), 7.4*math.sin(a0)), (7.4*math.cos(a1), 7.4*math.sin(a1)), F, 6, 20+q, (.45, .9))
    seam(P, (-2.9, NECK), (-2.9, NECK-5), F, 5, 31); seam(P, (2.9, NECK), (2.9, NECK-5), F, 5, 32)
    # the crew's cargo that waits for the dark, along the ring and at the landing's edge
    from pit import rope_coil
    for k_, n_, x_, y_, a_, q_ in (('bales', 3, 5.5, -3.0, -1.0, 131), ('casks', 2, 6.5, -1.2, -1.35, 132), ('crates', 2, 6.7, .6, -1.6, 133), ('sacks', 3, -5.9, -2.3, 1.2, 134), ('wood', 4, -6.6, -.5, 1.5, 135), ('crates', 1, 3.05, -9.5, -1.5, 136), ('baskets', 2, -3.0, -9.6, 1.5, 137)): P.put(fittings.stock, (x_, y_, F+.005), a_, kind=k_, n=n_, seed=q_)
    P.put(outside.rack, (-6.6, 1.9, F), 1.75, L=2.2, seed=138); P.put(rope_coil, (-2.5, -10.75, F+.004), .5); P.put(rope_coil, (2.35, -10.6, F+.004), 2., r=.19, seed=3); P.put(ruins.grit, (5.4, 2.6, F), .4, w=2.4, d=1.6, n=40, seed=9)
    for h_ in HEAPS: P.heap(*h_)
    P.land = land; P.ground = ground(land, (-46, -46), (46, 46), 2.); P.open = [dict(id='LampLanding', name='The landing', use='quay', **{'for': 'the crew lands its cargo here'}, holder='the smugglers', outline=[(-w/2*U, y0), (w/2*U, y0), (w/2*U, y0+3*U), (-w/2*U, y0+3*U)], ground=F, ways_in=[{'at': (0, y0, F), 'from': 'the sea stair', 'main': True}], ways=[dict(line=[(0, y0, F), (0, y0+3*U, F)], wide=1.4, **{'for': 'people'})], pitches=[], walls=[], edges=[], cover=[], seams=[], views=[dict(eye=(0, y0-1, F+1.6), target=(1., y0+4, F+.6))])]
    P.views = {'from the open sea': ((-17, -31, 1.6), (0, -3, 3.4), 28), 'before the jaws': ((-3.0, -16.5, 1.7), (.4, 0, 4.0), 22), 'on the tongue': ((.45, NECK-L*.80, JAW+1.15), (0, NECK, JAW+1.25), 20), 'out through the teeth': ((.35, NECK-1.4, JAW+1.6), (0, -14, 2.2), 20), 'from the side': ((21, -7, 2.4), (0, -1, 3.8), 26), 'from behind': ((-12, 24, 3.2), (0, 0, 3.6), 26)}
    return P


def disc(r=6.):
    """A round floor of flags."""
    from lite.mesh import Mesh
    m = Mesh(); a = np.linspace(0, math.tau, 25); [m.tris('XanFlag', [(0, 0, 0), (r*math.cos(p), r*math.sin(p), 0), (r*math.cos(q), r*math.sin(q), 0)], [(0, 0), (r*math.cos(p)/4, r*math.sin(p)/4), (r*math.cos(q)/4, r*math.sin(q)/4)], .95) for p, q in zip(a, a[1:])]
    for i in range(4): m.solid((0, 0, -.2), (2*r*.92, 2*r*.38, .4), i*math.pi/4)
    return m


def portal_in():
    """The door frame at the back of the throat."""
    return _frame()


def _frame():
    from lite.mesh import Mesh, Face
    from stones import SLAB
    m = Mesh(); w, h = WAY[0]+.7, WAY[1]+.5; f = Face((-w/2, 0, -.1), (w/2, 0, -.1), (-w/2, 0, h), (w/2, 0, h)); import random; o = outside._hole(m, f, w/2, .1, 1.24, 2.10, .0, .4, random.Random(1), 'old', None, True, None); from lite import parts; parts.panel(m, f, 'XanInner', [o]); m.solid((-w/4-.31, .2, h/2), (w/2-.62, .4, h)); m.solid((w/4+.31, .2, h/2), (w/2-.62, .4, h)); return m


def works_ladder(h=3.):
    from lite import works
    return works.ladder(h, look.WOOD, look.REED, w=.58)


def landing():
    from street import part
    y0 = -11.6; P = part('LampLanding', (-1.85*U, y0+.2, 1.85*U, y0+3*U+.4), F, scene='lamp', by='the Argonians before the Duskfall', title='The landing under the jaws', about='The crew lands its cargo here by night and has it down the throat before morning.', holder='the smugglers', who='the smugglers', arrival=[0, y0-.4, F, 0.], gives=[dict(kind='container', what='a chest not yet carried in', new=True, at=['chest'])], people=[dict(who='a smuggler', at='way', side='front', does='keeps watch')]); P.use('way', (0, y0+2.2, F), (1.2, 1.2), 'the way in')
    for n, x, y in (('cargo-1', -1.35*U, y0+1.9),): P.use(n, (x, y, F), (.8, .8), 'the cargo')
    P.reserve('casks', (-1.45*U, y0+4.2, F), math.pi/2, role='urn', extent=[.9, .9, 1.2]); P.reserve('chest', (1.45*U, y0+4.4, F), -math.pi/2, role='chest', extent=[1.1, .75, .9])
    return P


W = 4*U; H = 3.4; STEP = H+.55


def rooms():
    """One interior: three square rooms one under another, a stair in each, and a shaft that fell through all of them."""
    P = Place('LampRooms'); k = 19; run = round(k*.27, 3); sw = 1.15
    for i in range(3):
        z = -i*STEP; east = i % 2 == 0; n = dict(niches=((1.5, 1.05, .8, 1.0, .42), (W-1.5, 1.05, .8, 1.0, .42))); e = dict(niches=((2.2, 1.05, .8, 1.0, .42),)) if not east else {}; w_ = dict(niches=((W-2.2, 1.05, .8, 1.0, .42),)) if east else {}
        P.chamber(f'Room{i+1}', W, W, H, 'old', at=(0, 0), z=z, n=n, e=e, wst=w_, s=dict(doors=((round(W/2, 3),),)) if i == 0 else dict(niches=((W/2, 1.05, 1.5, 1.25, .85, .05),)), roof='flat' if i == 0 else 'none', floor=False, band=('eye', 'glyph', 'fret')[i], seed=61+i*7)
        x = W-sw/2 if east else sw/2
        if i < 2:
            slot = (round(x-sw/2, 3), 1.2, round(x+sw/2, 3), round(1.2+run, 3)); P.put(halls.shaft_floor, (0, 0, z), 0., w=W, d=W, hole=1.7, state=('fallen', 'hung')[i], stair=slot, seed=i+1)
            P.put(outside.flight, (x, 1.2+run, z-STEP), 0., w=sw, h=round(STEP, 4), rise=round(STEP/k, 4), going=.27, cheeks=0, seed=i+1); xk = slot[0]-.0 if east else slot[2]
            P.put(outside.parapet, (xk, 1.2 if not east else 1.2+run-.9, z), math.pi/2*(1 if not east else -1), L=round(run-.9, 4), h=.70, w=.22, seed=i+1)
        else: P.put(outside.paving, (0, 0, z), 0., w=W, d=W, seed=4)
        P.zone('ABC'[i], (0, 0, z), (W, W), H)
    z2, z3 = -STEP, -2*STEP
    P.put(relics.tripod, (W/2, W/2, 0), .55, h=3.0, spread=1.55, drop=2.55, load=None, seed=2); P.put(relics.hoist, (W/2, W/2, H-.42), 0., L=round(W+.30, 3), down=3.72); P.put(relics.hoist, (W/2, W/2+.02, -.91), 0., L=3.0, seed=2, down=2.05); P.put(relics.cargo, (W/2, W/2+.02, -.91-2.05), .3, seed=2)
    P.door('throat-in', (W/2, 0, 0), math.pi, 'out along the tongue'); P.put(relics.jaw_bar, (1.9, 0, 0), math.pi); P.put(relics.rubble, (4.35, 3.35, z3), .3, w=2.6, d=2.2, h=.34, n=46, seed=4); P.put(relics.scree, (4.35, 3.35, z3), .3, w=2.6, d=2.2, h=.34, n=90, seed=4); P.put(relics.stele, (4.5, 3.2, z3+.20), .7, w=.95, h=1.5, t=.30, panel='keeper', lean=1.42, roll=.08, seed=5); P.put(fittings.reed_mat, (3.1, 5.9, z3+.004), .1, w=2.2, d=1.2, seed=18); P.put(fittings.firebowl, (1.0, W-1.0, 0), 0., h=.9)
    for x, y, h, q in ((.7, W-.7, 1.6, 1), (1.75, W-.62, 1.45, 2), (.62, W-1.75, 1.5, 3), (2.75, W-.6, 1.6, 4)): P.put(oil, (x+3.6*0, y, z3), q, h=h, seed=q)
    P.put(fittings.firebowl, (1.95, 5.3, z2), 0., h=.9); P.put(fittings.firebowl, (4.6, 6.6, z3), 0., h=.9)
    P.put(fittings.reed_mat, (4.0, 1.72, z2+.004), .04, w=2.3, d=1.1, seed=8); P.put(fittings.stock, (1.62, 2.45, z2), math.pi/2, kind='bales', n=3, seed=1); P.put(fittings.stock, (1.74, 4.05, z2), 0., kind='sacks', n=3, seed=2); P.put(fittings.stock, (1.85, .42, z2), math.pi, kind='casks', n=2, seed=3); 
    P.put(fittings.stock, (6.95, 3.35, z3), -math.pi/2, kind='bales', n=3, seed=5); P.put(fittings.stock, (2.9, .42, z3), math.pi, kind='crates', n=2, seed=6)
    P.put(fittings.garments, (5.1, W, z2+1.95), 0., L=1.0, what=(('dun', .9), ('red', .7)), seed=2); P.put(fittings.garments, (2.9, W, z2+2.0), 0., L=1.2, what=(('jade', .8), ('dun', .95)), seed=3)
    P.hook(3.536, .607, -.795); P.hook(5.026, 5.115, -4.765)
    from street import niche_panel
    P.put(niche_panel, (W/2, -.84, z3+1.06), math.pi, which='tree', w=.44, h=1.0)
    P.put(fittings.stock, (5.45, .44, 0), math.pi, kind='casks', n=2, seed=11); P.put(fittings.stock, (.50, 1.35, 0), math.pi/2, kind='sacks', n=2, seed=12); P.put(fittings.stock, (4.75, W-.46, 0), 0., kind='crates', n=2, seed=13); P.put(fittings.stock, (2.55, W-.45, 0), 0., kind='jars', n=2, seed=15); P.put(fittings.stock, (W-.5, 5.15, z3), -math.pi/2, kind='casks', n=2, seed=16); P.put(fittings.stock, (5.1, .46, z3), math.pi, kind='sacks', n=3, seed=17)
    for k_, n_, x_, y_, a_, q_ in (('bales', 3, 5.55, 5.1, -math.pi/2, 41), ('crates', 2, 5.62, 3.55, -math.pi/2, 42), ('casks', 2, 5.35, .46, math.pi, 43), ('bales', 2, 1.64, 1.20, math.pi/2, 44)): P.put(fittings.stock, (x_, y_, z2), a_, kind=k_, n=n_, seed=q_)
    P.put(fittings.reed_mat, (4.6, 5.6, z2+.004), .1, w=1.6, d=1.0, seed=46); P.put(fittings.drying_line, (3.66, 1.05, z2+2.55), 0., L=3.6, n=14, seed=48)
    P.put(fittings.stock, (5.9, 3.0, z3), -math.pi/2, kind='crates', n=2, seed=49); P.put(fittings.stock, (2.9, W-.45, z3), 0., kind='baskets', n=2, seed=50)
    for k_, n_, x_, y_, a_, q_ in (('bales', 3, 5.80, 3.0, -math.pi/2, 51), ('sacks', 3, 5.78, 4.4, -math.pi/2, 52)): P.put(fittings.stock, (x_, y_, 0), a_, kind=k_, n=n_, seed=q_)
    P.put(fittings.joists, (0, 0, H-.005), 0., w=W, d=W, step=1.30, seed=7); P.put(fittings.garments, (W, 3.9, 1.95), -math.pi/2, L=1.3, what=(('red', .8), ('dun', .95)), seed=61)
    P.put(fittings.stock, (5.95, 1.05, z2), -math.pi/2, kind='casks', n=1, seed=62)
    P.put(fittings.reed_mat, (1.6, 2.55, .004), math.pi/2, w=2.0, d=1.0, seed=53); P.put(fittings.drying_line, (3.66, .85, H-.03), 0., L=3.4, n=12, seed=54)
    P.put(fittings.bench, (W/2+1.9, W, z2), 0., L=2.0, as_='seat-1', role='seat')
    P.use('arrive', (W/2, 1.2, 0), (1.6, 1.0), 'way in'); P.use('watch', (1.6, 3.4, 0), (1., 1.4), 'the lamp'); P.use('eat', (W-3.6, 1.9, z2), (1.6, .9), 'the crew'); P.use('store', (W-2.0, W-2.2, z3), (1.6, 1.2), 'the cargo')
    P.info = dict(title='The rooms under the light', about='A stair goes down the throat to square rooms one under another. A lever once dropped the floors, and a shaft still falls through all of them. A crew keeps oil, bales and beds here between cargoes.', kind='store', by='the Argonians before the Duskfall', holder='the smugglers', who='the smugglers', sleeps=2, dark='the shaft and the corners behind the jars', gives=[dict(kind='treasure', what="the captain's chest, with brandy and moon sugar", new=True, at=['captain-chest']), dict(kind='treasure', what='old temple bronzes not yet sold, in the niches', new=True, at=['niche-1']), dict(kind='route', what='the fallen shaft: three floors in one jump into the bales', new=True, at=['store'])], people=[dict(who='a smuggler', at='stool-1', side='front', does='eats')])
    P.lights = [dict(kind='daylight', at=[W/2, .9, 1.9], radius=5., strength=1., colour=[.85, .93, 1.], shadow=False, fixture='the open jaws beyond the door', watts=70, size=.5)]
    P.put(fittings.oil_lamp, (W/2+.56, -.14, z2+1.05), math.pi); [P.item(k_, (W/2+x_, -y_, z2+1.05), math.pi+a_, k=s_) for k_, x_, y_, a_, s_ in (('figure', -.10, .66, .1, 1.25), ('figure', .26, .68, -.2, 1.), ('headlet', -.46, .62, .3, 1.))]; P.put(fittings.oil_lamp, (1.2, W+.2, z2+1.05), 0.); P.lights += [dict(kind='well', at=[W/2, W/2, z2-.9], radius=4., strength=.3, colour=[.62, .84, .80], shadow=False, fixture='light that comes up the shaft', watts=30, size=.4)]
    P.views = {'down the throat': ((W/2-.6, .7, 1.65), (W/2+.5, W, .6), 16), 'the crew room': ((4.55, W-.55, z2+1.65), (2.2, .6, z2+.9), 16), 'the oil store': ((W-.8, 1.0, z3+1.65), (1.4, W-.6, z3+.9), 16), 'up the shaft': ((W-.9, 1.3, z3+1.5), (W/2-.6, W/2+.9, z3+3.1), 16)}
    return P
