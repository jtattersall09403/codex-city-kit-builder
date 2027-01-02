"""The drowned temple: a stepped pyramid of the Argonians before the Duskfall, standing in a lake that rose round it, its hall half under water, and the camp of the divers who empty it."""
import math

import numpy as np

import ruins
import halls
import relics
import carved
import fittings
import inside
import outside
from place import U, Place, ground, jungle, pyramid, seam
from stones import noise

H = 2.44
TOP = .9+3*H                    # the top step
STEPS = [(19, 17), (16, 14), (13, 11), (10, 8), (7, 5)]
BASE = 1.02
CAMP = (21.5, -9.5)             # the middle of the priests' house, east of the great stair


def land(x, y):
    """The lake's bed, and its bank to the north and the east."""
    b = np.maximum((y-20)/9, (x-24-.25*(y+12))/7); b = np.maximum(b, 1-np.hypot((x-CAMP[0]-3)/13, (y-CAMP[1])/10)*1.0+.12); P = np.stack([x, y, 0*x], -1); return np.interp(b, [-1.2, -.1, .18, 1., 3.], [-4.0, -3.2, .45, 1.5, 3.4])+.16*noise(P, .55).reshape(np.shape(x))+.05*noise(P, 1.7, 5.).reshape(np.shape(x))-1.3*np.clip(1.4-np.maximum(abs(x-CAMP[0]), abs(y-CAMP[1]))/5., 0, 1)*(b > -.1)-1.2*(np.maximum(abs(x-CAMP[0]), abs(y-CAMP[1])) < 4.2)


# what the divers keep along the priests' walls: (piece, x, y, z, yaw, its row), from the middle of the house
CAMPS = [(fittings.hung_tools, 2.555, 1.25, 1.94, -math.pi/2, dict(L=1.5, what=('rope', 'hammer', 'rope', 'pick', 'chisels'), seed=21)), (fittings.garments, -1.2, 2.737, 1.80, 0., dict(L=1.7, what=(('dun', .85), ('straw', .7), ('jade', .6)), seed=22)), (fittings.stock, 2.15, 2.35, 0, 0., dict(kind='baskets', n=1, seed=3)), (fittings.stock, 1.25, 2.42, 0, 0., dict(kind='crates', n=1, seed=5))]


def outdoors():
    P = Place('DrownedTemple', water=0.)
    z = pyramid(P, STEPS, .9-2*H, H, broken={(0, 0, 0), (0, 3, 2), (1, 3, 2), (1, 0, 0), (2, 0, 0), (2, 3, 2), (1, 1, 1), (2, 2, 0), (3, 2, 1)}, band=(None, 'glyph', 'keys', 'eye', 'keys'))
    HEAPS = []; w = round(2*U, 4); front = -2.5*U; P.put(outside.flight, (0, front, 0), 0., w=w, h=round(z, 4), cheeks=.62, state='worn', dish=.035, cracked=True, down=3.0)
    n = 41; s = .2/.30
    P.put(outside.paving, (-U, front-.16, z-.014), 0., w=w, d=.7, seed=8)      # under the joint of stair and terrace
    for g in (-1, 1): x = g*(U+.31); y = front-.30*(z-3.75)/.203; P.put(outside.newel, (x, y, 3.46), 0., w=.86, h=.95, seed=2+g); P.put(carved.head, (x, y+.42, 4.305), 0., L=1.72, seed=1); P.put(fittings.cold_brazier, (g*(U+1.1), front+.85, z), 0.)
    P.put(outside.house, (0, .55*U, z), 0., w=round(5*U, 4), d=round(3*U, 4), h=2.9, doors=((0, .5),), blind=((0, .14), (0, .86), (1, .5), (2, .18), (2, .82), (3, .5)), who='old', state='worn', crown='eye', parapet=.42)
    # The rear sun looks over the older sun at the waterline.
    for f in (relics.sun_bay, relics.sun_disc):
        P.put(f, (0, 2.05*U+(.11 if f is relics.sun_bay else .16), z+1.32), math.pi, r=.48)
    for g in (-1, 1):
        P.put(relics.stele, (g*1.19, -.95*U-.36, z-.06), g*.03,
              w=.68, h=2.42, panel=('serpent', 'keeper')[g > 0], seed=4+g)
    for x_, y_, a_, L_ in ((2.5*U, 2.05*U+.13, math.pi, 5*U), (-2.5*U, .55*U-1.5*U-.13, 0., 5*U), (2.5*U+.13, .55*U-1.5*U, math.pi/2, 3*U), (-2.5*U-.13, .55*U+1.5*U, -math.pi/2, 3*U)): (P.put(outside.frieze, (x_, y_, z+2.36), a_, L=round(L_, 4), H=.50), P.put(outside.frieze, (x_, y_, z+2.94), a_, L=round(L_, 4), H=.44, seed=2))
    fw = round(1.3*U, 4); P.put(outside.flight, (-3.5*U, .9*U, 0), -math.pi/2, w=fw, h=round(z, 4), cheeks=.55, state='worn', dish=.035, cracked=True, down=3.0, seed=3)       # the priests' own stair, on the west flank
    for g in (-1, 1): y_ = .9*U+g*(.65*U+.27); x_ = -3.5*U-.30*(z-3.6)/.203; P.put(outside.newel, (x_, y_, 3.35), -math.pi/2, w=.80, h=.95, seed=5+g); P.put(carved.head, (x_+.55, y_, 4.205), -math.pi/2, L=1.35, seed=2)
    for i_ in (-1, 1):
        for j_ in (-1, 1): P.put(outside.newel, (i_*(2.5*U+.10), .55*U+j_*(1.5*U+.10), z+2.28), 0., w=.34, h=1.20, seed=6+i_+j_)      # the corner stones its friezes run into
    P.door('temple-top', (0, .55*U-1.5*U-.10, z), 0., 'into the hall under the temple')
    for x, y, zz, n_, q in ((-9.6, -15.4, -1.1, 11, 1), (-12.4, -13.2, -1.3, 8, 2), (14.8, 2.2, -1.2, 8, 3), (-8.2, -11.2, .9, 6, 4), (-13.8, -9.4, -1.0, 9, 1), (-11.0, -17.2, -2.0, 9, 3)): HEAPS.append((x, y, 3.8, 3.0, max(4, n_-3), 1.75, q))
    for t, x, L, q, side in ((2, 2.3, 2.2, 1, 0), (3, -8.6, 2.4, 2, 0), (3, 5.4, 2.4, 3, 0), (2, -5., 5., 4, 1), (3, 1., 4., 5, 1), (1, -9., 5., 6, 1), (2, -4., 6., 8, 3), (1, 3.6, 2.6, 10, 0), (3, 4.4, 3.2, 15, 1), (2, 2.2, 4.0, 16, 1), (3, -7.6, 3.4, 18, 1)):
        w_, d_ = STEPS[t]; half = (d_ if side % 2 == 0 else w_)/2*U; a = side*math.pi/2; c, s_ = math.cos(a), math.sin(a); P.put(outside.wall_creeper, (c*x+s_*half, s_*x-c*half, .9-2*H+t*H), a, L=L, h=H, seed=q, stems=True)
    for q_ in range(9): t_ = .15+.085*q_; P.put(ruins.fallen, ((-1)**q_*(.35+.12*(q_ % 4))*U, front-.30*(z*(1-t_))/.203, round(z*t_-.02, 3)), q_*1.3, size=(.22, .30, .18)[q_ % 3], seed=1+q_ % 6)
    # the priests' house on its own low step, roofless, and the way to it
    X, Y = CAMP; base = BASE; h = 1.22; q = 5
    for s in range(4):
        a = s*math.pi/2; c, s_ = math.cos(a), math.sin(a); G = lambda x, y: (X+(c*x-s_*y)*U, Y+(s_*x+c*y)*U, base-h); P.put(outside.tier, G(q/2-1, -q/2), a, L=round(U, 4), h=h, corner='out', state='worn'); P.put(outside.tier, G(-q/2+1, -q/2), a, L=round(3*U, 4), h=h, state='worn', seed=1+s % 2)
    P.put(outside.paving, (X-(q/2-.18)*U, Y-(q/2-.18)*U, base-.02), 0., w=round((q-.36)*U, 4), d=round((q-.36)*U, 4)); P.put(outside.flight, (X-q/2*U, Y, base-.6), -math.pi/2, w=round(1.2*U, 4), h=.6, cheeks=.40, state='worn', down=1.5)
    P.put(outside.house, (X+.3, Y+.35, base), -math.pi/2, w=round(3.6*U, 4), d=round(3.4*U, 4), h=2.5, doors=((0, .5),), windows=(), who='old', state='broken', crown='fret', parapet=.40, roof=False, open_doors=True, seed=3)
    P.put(fittings.hearth, (X+.2, Y+.25, base+.03), 0., w=1.30, tag='DiversCamp')
    for i_, j_ in ((-1, -1), (1, -1), (1, 1), (-1, 1)): P.put(outside.pier, (X+.3+i_*2.70, Y+.35+j_*2.88, base), 0., h=2.45, w=.26, panel=None, state='worn', seed=3+i_+j_, tag='DiversCamp')      # a corner post where two leaning walls meet
    P.put(ruins.tumble, (X+1.5, Y-5.6, .25), .6, n=9, seed=6, w=2.8, d=2.2, big=.8); P.put(outside.mooring, (X-4.4, Y-3.7, base-.35), .2)
    [P.put(f_, (X+.3+x_, Y+.35+y_, base+.03+z_), a_, tag='DiversCamp', **k_) for f_, x_, y_, z_, a_, k_ in CAMPS]
    for i in range(6): P.put(outside.paving, (X+4.7+i*1.86, Y-1.0+.42*i, float(land(np.array(X+5.6+i*1.86), np.array(Y+.42*i)))-.03+.06), .22, w=1.8, d=1.8, seed=1+i % 3)
    gx, gy = X+10.4, Y+.55; gz = float(land(np.array(gx), np.array(gy))); P.put(ruins.portal, (gx, gy, gz-.10), math.pi/2+.22, w=2.1, h=3.1, lintel='glyph', teeth=0, seed=2)       # the old gate of the way to the bank
    for q, (dx, dy) in enumerate(((-1.6, -3.3), (-1.2, 3.9))): P.put(outside.pier, (gx+dx, gy+dy, float(land(np.array(gx+dx), np.array(gy+dy)))-.15), math.pi/2+.22+(.35 if q else -.35), h=2.9, w=.84, core=True, panel=('serpent', 'keeper')[q], state='worn', seed=1+q); P.put(carved.head, (gx+dx, gy+dy, float(land(np.array(gx+dx), np.array(gy+dy)))+2.66), math.pi/2+.22+(.35 if q else -.35), L=1.15, seed=1+q)
    P.open = [dict(id='DiversCamp', name="The divers' camp", use='yard', **{'for': 'the divers sort and sell what they bring up'}, holder='the divers', outline=[(X+.3+i*2.55, Y+.35+j*2.73) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], ground=base+.03, ways_in=[{'at': (X-3.2, Y+.35, base), 'from': 'the lake stair', 'main': True}], ways=[dict(line=[(X-4.2, Y+.2, base), (X-1.2, Y+.35, base)], wide=1.2, **{'for': 'people'})], pitches=[], walls=[], edges=[], cover=[], seams=[], views=[dict(eye=(X-3.4, Y+.3, base+1.6), target=(X+1., Y+.3, base+.8))])]
    yb = STEPS[1][1]/2*U; zb = .9-2*H+H; P.put(relics.sun_bay, (0, yb+.10, zb+1.22+.25), math.pi, r=.62, seed=3); P.put(relics.sun_disc, (0, yb+.14, zb+1.22+.25), math.pi, r=.62); [P.put(relics.stele, (g*3.4, yb+.62, zb-.05), math.pi+g*.05, w=1.3, h=2.5, panel=('serpent', 'tree')[g > 0], lean=.08, seed=7+g) for g in (-1, 1)]
    HEAPS += [(-4.6, STEPS[2][1]/2*U+.9, 3.6, 1.8, 9, .95, 7), (5.6, yb+.9, 4., 1.8, 9, .9, 8)]
    for x, L, t, q in ((-7.4, 3.4, 1, 21), (7.8, 3.0, 2, 22), (1.8, 2.8, 3, 23), (8.6, 2.6, 1, 24)): P.put(outside.wall_creeper, (x+L/2, STEPS[t][1]/2*U, .9-2*H+t*H), math.pi, L=L, h=H, seed=q, full=.9, long=q % 2 == 0, stems=True)
    for x, y, w_, d_, n_, big, q in HEAPS: P.heap(x, y, w_, d_, n_, big, q, slack=.7)
    P.land = land; P.ground = ground(land, (-46, -44), (56, 50)); jungle(P, land, (-46, -44), (56, 50), lambda x, y: min(max(abs(x-X), abs(y-Y))-6.4, max(abs(x)-19, abs(y)-17), 9 if not (X+4 < x < X+17 and abs(y-Y-1) < 2.6) else -1), wet=.25, tries=2800, seed=5, trees=.42, belt=2.)
    b = .9-2*H
    P.put(ruins.roots, (-6.2*U, -STEPS[2][1]/2*U, b+2*H), 0., h=H, wide=4.8, mat=True, seed=2); P.plants.append(dict(id='temple-strangler', kind='tree', at=[round(-6.2*U, 2), round(-STEPS[2][1]/2*U+.7, 2), round(b+3*H-.1, 2)], tall=12.5, wide=8., fixture='joint', why='the tree that broke this corner: its roots are the kit\'s own'))
    P.put(ruins.roots, (4.6*U, STEPS[3][1]/2*U, b+3*H), math.pi, h=H, wide=3.8, seed=3); P.plants.append(dict(id='temple-fig', kind='tree', at=[round(4.6*U, 2), round(STEPS[3][1]/2*U-.7, 2), round(b+4*H-.1, 2)], tall=8.5, wide=6., fixture='joint', why='a second fig, on the far side'))
    # what came out of the broken corner: lumps of its courses, down on the step below and out in the lake, and a root that followed them to the water
    for x, y, zz, a_, k_ in ((-9.3, -14.3, b+H-.10, .5, dict(w=2.7, d=1.35, h=1.25, pitch=.42, roll=.30, seed=1)), (-6.7, -14.9, b+H-.12, -.35, dict(w=2.3, d=1.25, h=1.15, pitch=-.30, roll=.34, seed=2)), (-12.2, -14.6, b+H-.10, 1.1, dict(w=2.0, d=1.2, h=1.1, pitch=.36, roll=-.28, seed=3)), (-7.7, -12.3, b+2*H-1.15, .25, dict(w=2.1, d=1.05, h=.95, pitch=.30, roll=.18, seed=4)), (-10.0, -17.1, b-.3, -.6, dict(w=3.1, d=1.8, h=1.9, pitch=.9, roll=.25, seed=5)), (-4.6, -17.3, b-.3, .4, dict(w=3.0, d=1.8, h=1.9, pitch=.86, roll=-.2, seed=6))): P.put(ruins.cut_fall, (x, y, zz), a_, **k_)
    # Follow the projecting lip down its front. Leave the fresh fracture bare.
    way = ((.34, -.015), (.06, .01), (-.17, .02), (-.225, -.04),
           (-.225, -.21), (-.18, -.26), (-.17, -.37))
    for t, side, along, length, seed in (
            (1, 0, 3.0, 4., 4), (1, 2, -6., 3., 5), (1, 3, -3., 4., 2),
            (2, 0, -11.8, 1.7, 7), (2, 0, 6.4, 4., 5), (2, 1, -9., 4., 3),
            (2, 2, 2., 4., 4), (2, 3, 5., 3., 5), (3, 0, -8.9, 4., 2),
            (3, 0, 2.8, 3., 4), (3, 1, -4., 3., 3), (3, 2, -9., 4., 2),
            (4, 0, -6., 3., 5), (4, 2, -4., 3., 3), (4, 1, 1., 3., 4)):
        a = side*math.pi/2
        half = STEPS[t][1-side%2]*U/2
        p = (along*math.cos(a)+half*math.sin(a), along*math.sin(a)-half*math.cos(a), b+(t+1)*H)
        P.put(ruins.moss_skin, p, a, way=way, L=length, much=.47, thick=.06,
              fringe=.0 if t == 4 else .46, seed=seed, ragged=True)
    R0 = (-6.2*U, -STEPS[2][1]/2*U, b+2*H)
    for dx, height, roll in ((.62, 1.1, .16), (.42, 2.08, -.14)):
        P.put(ruins.cut_fall, (R0[0]+dx, R0[1]+.44, R0[2]+height-.98),
              -.12, w=1.35, d=.98, h=1.06, pitch=.19, roll=roll, seed=6)
    P.put(ruins.trail, R0, 0., path=((-.5, -.55, .16), (-1.0, -1.25, .10), (-1.45, -2.15, .12), (-1.75, -2.85, .08), (-1.95, -3.15, -.35), (-2.25, -3.45, -.95), (-3.0, -4.2, -1.45), (-4.1, -5.0, -2.35)), r=.17, seed=3); P.put(ruins.trail, R0, 0., path=((.9, -.5, .12), (1.7, -1.1, .09), (2.6, -1.9, .10), (3.1, -2.75, .07), (3.2, -3.1, -.4), (3.5, -3.5, -1.3), (4.0, -4.4, -2.5)), r=.13, seed=5)
    for t in (2, 3, 4):
        w_, d_ = STEPS[t-1]; w1, d1 = STEPS[t]; zz = b+t*H
        for s, (a_, b_) in enumerate((((-w1/2*U, -d1/2*U-.55), (-1.9*U, -d1/2*U-.55)), ((1.9*U, -d1/2*U-.55), (w1/2*U, -d1/2*U-.55)), ((w1/2*U+.55, -d1/2*U), (w1/2*U+.55, d1/2*U)), ((-w1/2*U-.55, -d1/2*U), (-w1/2*U-.55, d1/2*U)))): seam(P, a_, b_, zz, 5, t*7+s, (.5, 1.1), ('fern', 'leafy', 'fern', 'shrub'))
    for x, y, a in ((U+.05, -2.5*U-6.4, 0.), (-U-.95, -2.5*U-6.4, 0.)): pass
    P.views = {'from the lake': ((-13, -36, 1.5), (0, -3, 4.2), 28), 'foot of the stair': ((-3.6, -25.5, 1.0), (.6, -6, 5.2), 22), 'fallen corner': ((-23, -25, 2.0), (-7, -9, 3.0), 30), 'from the camp': ((14.6, -14.8, 2.4), (-1, -4, 5.0), 24), 'from the bank': ((27, 21, 4.6), (0, -1, 4.0), 26), 'the gate of claws': ((X+17.5, Y-3.4, 3.2), (X+2, Y+1.5, 2.9), 24), 'at the temple door': ((3.4, -9.0, TOP+1.6), (-.4, .5, TOP+1.5), 18), 'the divers\' camp': ((19.55, -9.3, 2.75), (23.2, -9.0, 1.7), 15)}
    return P


def camp():
    """The divers' camp in the roofless house, with its own floor for zero and the scene's axes."""
    P = Place('DiversCamp'); X, Y = CAMP; q = 5; P.put(outside.paving, (X-(q/2-.18)*U, Y-(q/2-.18)*U, BASE-.02), 0., w=round((q-.36)*U, 4), d=round((q-.36)*U, 4)); a, b = 1.8*U-.56, 1.7*U-.56; o = (X+.3, Y+.35)
    P.put(outside.house, (*o, BASE), -math.pi/2, w=round(3.6*U, 4), d=round(3.4*U, 4), h=2.5, doors=((0, .5),), windows=(), who='old', state='broken', crown='fret', parapet=.40, roof=False, open_doors=True, seed=3)
    for i_, j_ in ((-1, -1), (1, -1), (1, 1), (-1, 1)): P.put(outside.pier, (o[0]+i_*2.70, o[1]+j_*2.88, BASE), 0., h=2.45, w=.26, panel=None, state='worn', seed=3+i_+j_)
    [P.put(f_, (o[0]+x_, o[1]+y_, BASE+.03+z_), a_, **k_) for f_, x_, y_, z_, a_, k_ in CAMPS]
    P.put(fittings.hearth, (o[0]-.1, o[1]-.1, BASE+.03), .0, w=1.30); F = BASE+.03; P.zone('A', (o[0]-b, o[1]-a, F), (o[0]+b, o[1]+a), 3.); P.use('fire', (o[0]+.2, o[1]-1.25, F), (1.4, .8), 'warmth and food'); P.use('sort', (o[0]+1.45, o[1]+.3, F), (1., .9), 'the finds')
    P.info = dict(title="The divers' camp", about="Four divers live in the priests' roofless house beside the lake. They sort what they bring up from the hall and trade it.", kind='works', holder='the divers', by='the Argonians before the Duskfall', who='the lead diver', sleeps=3, arrival=[o[0]-b-1.6, o[1], BASE, 0.], gives=[dict(kind='trade', what='old bronze, jade and shell for sale; potions of waterbreathing', new=True, at=['bench']), dict(kind='rest', what='a fire to cook at', new=True, at=['fire'])], people=[dict(who='the lead diver', at='bench', side='front', does='sorts and sells'), dict(who='a diver', at='stool-1', side='front', does='rests')])
    return P


FL, DEEP = 1.4, -2.2             # the dry floors, and the floor under the water
W2, L_ = 4*U, 12*U
CH = (-W2-1.0-5*U, 7.6*U)        # the south-west corner of the star chamber
POOL = 4.1                       # how long its pool is, from its east wall


def hall():
    P = Place('WaterHall', water=0.); h = 4.6; low = FL-DEEP; e = 2.5*U
    P.put(outside.flags, (-W2, 0, FL), 0., w=round(8*U, 4), d=round(2*U, 4), size=1.3)
    for i in range(2):
        P.put(ruins.split_flags, (-W2+i*4*U, 9*U, FL), w=round(4*U, 4), d=round(3*U, 4), seed=2+i)
    for y_ in (1.55*U, 9*U-.08): P.put(outside.paving, (-e-.3, y_, FL-.07), 0., w=round(5*U+.6, 4), d=round(.45*U+.08, 4), seed=7)      # under the joint of kerb, stair and floor
    for g in (-1, 1): P.put(outside.flags, (-W2 if g < 0 else e, 2*U, FL), 0., w=round(1.5*U, 4), d=round(7*U, 4), seed=3+g)
    P.put(outside.paving, (-e, 2*U, DEEP), 0., w=round(5*U, 4), d=round(7*U, 4), seed=5)
    # the faces that hold the ledges up, with the drowned doorway to the west
    y0 = CH[1]+.5*U; P.wall((-e, 2*U), (-e, 9*U), DEEP, low, band=None, bays=tuple(round(v*U, 3) for v in (.35, 2.1, 3.95, 5.25, 6.65)), niches=((round(1.2*U, 3), 1.45, 1.1, 1.45, .8), (round(3.05*U, 3), 1.45, 1.1, 1.45, .8)), doors=((round(y0-2*U, 3), 1.3, 1.95),), plinth=False); P.wall((e, 9*U), (e, 5.5*U), DEEP, low, band=None, plinth=False, bays=(.6, round(2.9*U, 3)), niches=((round(1.75*U, 3), 1.45, 1.2, 1.5, .8),)); P.wall((e, 5.5*U), (e, 2*U), DEEP, low, band=None, plinth=False, bays=(.5, round(1.9*U, 3), 5.9), niches=((round(1.1*U, 3), 1.45, 1.2, 1.5, .8), (round(2.6*U, 3), 1.45, 1.1, 1.5, .8)))
    P.wall((e, 2*U), (-e, 2*U), DEEP, low, band=None, plinth=False, seed=2); P.wall((-e, 9*U), (e, 9*U), DEEP, low, band=None, plinth=False, seed=3)
    w = round(2*U, 4); P.put(ruins.flight_damp, (0, 2*U, DEEP), math.pi, w=w, h=round(low, 4), cheeks=.50, state='worn', dish=.035); P.put(ruins.flight_damp, (0, 9*U, DEEP), 0., w=w, h=round(low, 4), cheeks=.50, state='worn', seed=2, dish=.035)
    for g in (-1, 1):
        P.put(ruins.parapet_damp, (g*e, 2*U if g > 0 else 9*U, FL), g*math.pi/2, L=round(7*U, 4), h=.46, w=.58, who='old', seed=2+g, gone=.12); P.put(halls.architrave, (g*(W2-.66), 1.95*U, FL+4.59), math.pi/2, L=round(7.1*U, 3), h=.66, seed=5+g)
        for y, a in ((2*U, math.pi), (9*U, 0.)): x = U+.50; P.put(ruins.parapet_damp, (-x if (g < 0) == (a > 0) and a > 0 else (-e if g < 0 else x) if a == 0 else e, y, FL), a, L=round(e-x, 4), h=.44, w=.56, who='old', seed=3, gone=.12)
        for i in range(4): P.put(carved.serpent_stack, (g*(W2-.66), (2.7+1.86*i)*U, FL), g*-math.pi/2 if g > 0 else math.pi/2, h=4.60, w=.85, coils=(4.16, 3.76, 4.38, 3.92)[i], seed=1+i, rear=1.15, low=1.30)
    for g in (-1, 1):
        for y_ in (2*U, 9*U):
            for x_ in (U+.25, e-.02): P.put(outside.newel, (g*x_, y_+(-.02 if y_ > 3*U else .02), FL), 0., w=.56, h=.84, seed=3+(x_ > 3), panel=('serpent', 'maze')[x_ > 3])      # posts where the kerb turns and where the stairs go down
    for y_ in (2*U, 9*U): P.put(outside.sill, (-U-.02, y_-.22, FL-.02), 0., L=round(2*U+.04, 3), seed=int(y_), signs=False, rough=.16)      # the sill of each stair, its edge gone
    niche = lambda *x: tuple((round(v*U, 3), .80, 1.42, 1.50, .95, .10) for v in x)      # deep enough to stand great jars in, their jambs leaning in
    P.wall((-W2, 0), (-W2, 4*U), FL, h, niches=niche(3.6)); P.wall((-W2, 4*U), (-W2, 8*U), FL, h, niches=niche(1.45, 3.35), seed=2); P.wall((-W2, 8*U), (-W2, 12*U), FL, h, doors=((round(2.5*U, 3), 1.5, 2.5),), seed=3)
    P.wall((W2, 12*U), (W2, 8*U), FL, h, niches=niche(.9, 2.15), seed=4); P.wall((W2, 8*U), (W2, 4*U), FL, h, niches=niche(.65, 2.5), seed=5); P.wall((W2, 4*U), (W2, 0), FL, h, niches=niche(.4, 2.6), seed=6)
    P.wall((-W2, 12*U), (W2, 12*U), FL, h, band=None, seed=7, niches=niche(1.1, 6.9), bays=(round(2.2*U, 3), round(5.8*U, 3))); P.wall((W2, 0), (-W2, 0), FL, h, seed=8, doors=((round(4*U, 3),),), niches=niche(1.6, 6.4))
    v = dict(span=round(8*U, 4), spring=0, rise=4.5, steps=10, gap=1.8)
    for y, n, o in ((0, 4, False), (4, 3, False), (7, 2, True), (9, 3, False)): P.put(halls.vault, (W2, y*U, FL+h), math.pi/2, L=round(n*U, 4), open_=o, lined=True, worn=.65, projection=.18, seed=1+y, **v)
    P.put(halls.gable, (-W2, 12*U, FL+h), 0., **v); P.put(halls.gable, (W2, 0, FL+h), math.pi, **v)
    P.put(relics.sun_bay, (0, 12*U, FL+3.5), 0., r=1.75); P.put(relics.sun_disc, (0, 12*U-.02, FL+3.5), 0., r=1.75); P.put(relics.altar, (0, 11.1*U, FL), 0., w=2.2, as_='altar')
    for g in (-1, 1): P.put(fittings.firebowl, (g*2.15, .75, FL), 0.)
    P.put(ruins.roots, (e, 7.6*U, DEEP), -math.pi/2, h=round(low-.02, 4), wide=2.2, trunk=False, over=.40, thick=.88, bole=1.32, seed=6)
    P.put(ruins.roots, (-e, 3.5*U, DEEP), math.pi/2, h=round(low-.02, 4), wide=2.6, trunk=False, over=.05, thick=1.1, bole=2.1, seed=4)
    for g, y, w_, q in ((-1, 2.55, 1.8, 13), (1, 3.35, 2.0, 8), (-1, 6.55, 2.2, 9), (1, 5.35, 1.6, 14), (-1, 7.25, 1.6, 12)): P.put(ruins.roots, (g*e, y*U, DEEP), -g*math.pi/2, h=round(low, 4), wide=w_, trunk=False, foot=False, thick=.82, bole=1.06, over=.34, seed=q)
    P.put(ruins.strangler, (e, 8.62*U, FL), height=h, reach=round(W2-e, 4), seed=5)
    import drowned
    for x, y, a, w_, d_, h_, c_, q in ((-e, 2*U, math.pi/2, 2.6, 1.7, .7, True, 1), (e, 9*U, -math.pi/2, 2.8, 1.8, .8, True, 2), (e, 2.9*U, -math.pi/2, 2.2, 1.2, .45, False, 3)): P.put(drowned.silt, (x+(0 if c_ is False else 0), y+(1.3 if a > 0 else -1.4)*(1 if c_ else 0), DEEP), a, w=w_, d=d_, h=h_, corner=c_, seed=q)
    P.door('hall-in', (0, .0, FL), math.pi, 'out to the top of the temple')
    P.waters = [dict(kind='flooded', top=[0., 5.5*U, 0.], foot=[0., 5.5*U, DEEP], wide=round(5*U, 2), deep=-DEEP, why='the hall stands in the lake: one level, still and green, from wall to wall of the pit and through the low passage'), dict(kind='flooded', top=[CH[0]+5*U-POOL/2, CH[1]+.5*U, 0.], foot=[CH[0]+5*U-POOL/2, CH[1]+.5*U, DEEP], wide=round(U, 2), deep=-DEEP, why='the pool in the star chamber where the swum way comes up: the same level')]
    # the way under the water, and the chamber it comes up in
    X, Y = CH; S = round(5*U, 4); x1 = X+5*U; P.put(halls.passage, (-e, y0, DEEP), math.pi/2, L=round(-e-x1, 4), w=1.5, h=2.0, worn=True, reveal=(1.3, .5))
    pw = round(U, 4); P.put(outside.flight, (x1-POOL, Y+.5*U, DEEP), math.pi/2, w=pw, h=round(low, 4), cheeks=0, rise=.24, going=.235, seed=4, dish=.027, state="worn")
    P.put(outside.paving, (x1-1.2, Y, DEEP), 0., w=1.2, d=pw, seed=4)      # the pool's bed before the door
    P.wall((x1, Y+U), (x1, Y), DEEP, low, band=None, plinth=False, doors=((round(.5*U, 3), 1.3, 1.95),), seed=9); 
    P.wall((x1, Y), (x1-POOL, Y), DEEP, low, band=None, plinth=False, seed=11); P.wall((x1-POOL, Y+U), (x1, Y+U), DEEP, low, band=None, plinth=False, seed=12)
    P.put(outside.paving, (X, Y, FL), 0., w=round(5*U-POOL, 4), d=pw, seed=2); P.put(outside.flags, (X, Y+U, FL), 0., w=S, d=round(4*U, 4), seed=6); P.put(outside.kerb, (x1-POOL, Y+U, FL), 0., L=round(POOL, 4), h=.22, w=.30, seed=5)
    P.chamber('Star', S, S, 3.2, at=(X, Y), z=FL, floor=False, roof='vault', seed=21, vaulted=dict(rise=2.4, steps=4, gap=1.3), e=dict(doors=((round(S-2.9*U, 3), 1.5, 2.5),)), n=dict(niches=((round(1.2*U, 3), .62, 1.9, 1.0, .8), (round(3.8*U, 3), .62, 1.9, 1.0, .8))), wst=dict(niches=((round(1.2*U, 3), 1.0, .9, 1.2, .45), (round(3.8*U, 3), 1.0, .9, 1.2, .45))), s=dict(niches=((round(3.9*U, 3), 1.0, .8, 1.1, .45),)))
    c = (X+2.15*U, Y+2.75*U); P.put(relics.star_table, (*c, FL), 0., w=2.8, as_='star'); P.put(relics.vakka, (*c, FL+.335+.255), 0., s=.42); P.put(relics.offering_shelf, (X+.0, Y+2.5*U, FL), math.pi/2, w=2.4, as_='shelf')
    P.put(outside.kerb, (-W2-.02, 10.5*U-.86, FL-.07), math.pi/2, L=1.72, h=.09, w=.62, seed=4)
    P.put(relics.slab_door, (-W2-.32, 10.5*U-.75, FL), math.pi/2, w=1.5, h=2.5, tag='door:star-slab')
    for x, y, a, p_, q_ in ((X+2.5*U, Y+4.84*U, .04, 'keeper', 11), (X+.42, Y+4.35*U, math.pi/2-.1, 'serpent', 12)): P.put(relics.stele, (x, y, FL-.02), a, w=1.05, h=2.15, t=.30, panel=p_, lean=.10, seed=q_)      # the stones that were turned to the wall when the room was shut
    P.put(fittings.reed_mat, (X+2.15*U, Y+1.62*U, FL+.004), .05, w=2.3, d=1.1, seed=61)
    for x, y, a in ((X+1.3*U, Y+5*U-.62, 0.), (X+3.5*U, Y+5*U-.62, 0.)): P.put(relics.bier, (x, y, FL), a, as_=f'bier-{1 if x < X+2*U else 2}'); P.slab = dict(slot='star-slab', at=[-W2-.32, 10.5*U-.75, FL], yaw=math.pi/2)
    for x, y, s in ((-1.6, 2.6, 1), (1.2, 7.6, 2)): P.put(ruins.tumble, (x*U, y*U, DEEP), s*2., w=2.0, d=1.5, n=6, seed=s, big=.7)
    for x, y, z, s in ((-W2-.25, 5.45*U, FL+.85, .22), (W2+.25, 7.35*U, FL+.85, .22), (e+.25, 7*U, DEEP+.5, .26), (e+.25, 4*U, DEEP+.5, .26)): P.put(relics.vakka, (x, y, z), 0., s=s, dry=True)
    for x, y, a in ((-W2-.60, 7.35*U, math.pi/2), (W2+.60, 9.85*U, -math.pi/2), (-W2+1.1*U, 12*U+.60, 0.), (-W2+6.9*U, 12*U+.60, 0.), (W2-1.6*U, -.60, math.pi)): P.put(relics.niche_god, (x, y, FL+.80), a, seed=int(abs(x*3+y)))      # the gods some of the niches were cut for
    from lamp import oil
    for x, y, a, q in ((-W2-.62, 3.6*U, math.pi/2, 1), (W2+.62, 5.5*U, -math.pi/2, 2), (W2+.62, 3.6*U, -math.pi/2, 3), (W2+.62, 11.1*U, -math.pi/2, 4), (W2+.62, 1.4*U, -math.pi/2, 5), (W2-6.4*U, -.62, math.pi, 6)):      # and the oil and grain that the others were kept full of
        c_, s_ = math.cos(a), math.sin(a)
        for i_, (u_, h_) in enumerate(((-.30, .74), (.24, .56)) if q % 2 else ((.28, .78), (-.22, .60))): P.put(oil, (x+c_*u_-s_*(-.10*i_), y+s_*u_+c_*(-.10*i_), FL+.80), q+i_*1.7, h=h_, seed=q*2+i_)
    for g in (-1, 1):
        for y_, width_, seed_ in ((3.5, .92, 4), (6.55, 1.86, 11)) if g < 0 else ((5.35, .78, 8),):
            P.put(ruins.coping_roots, (g*e, y_*U, FL), -g*math.pi/2, spread=width_, seed=seed_)
        for y_, l_, hi, q in ((2.3, 3.2, 1.5, 5), (4.6, 2.8, 1.2, 6), (6.9, 3.4, 1.6, 7)): P.put(ruins.moss_skin, (g*(e-.012), (y_*U if g < 0 else y_*U+l_), FL-.02), -g*math.pi/2, way=[(0, 0), (-.004, -hi/2), (0, -hi)], L=l_, ragged=True, much=.12, thick=.028, seed=q+10*(g > 0))
        for i in range(4): P.put(ruins.moss_skin, (g*(W2-.66)-.60, (2.7+1.86*i)*U-.64, FL+.30), 0., way=[(.16, .002), (.0, .002), (-.03, -.05), (-.02, -.29)], L=1.16, much=.15, thick=.04, seed=21+i+4*(g > 0)) if i < 2 else None
    for x_, y_, w_, d_, q in ((-3.4, 1.9, 2.6, 1.0, 1), (2.6, 2.6, 2.4, 1.2, 2), (-W2+.15, 4.5*U, 1.6, 1.4, 3), (W2-2.1, 7.1*U, 1.8, 1.3, 4), (2.2, 17.2, 2.6, 1.1, 5)): P.put(ruins.moss_skin, (x_, y_, FL+.004), 0., way=[(d_, 0), (0, 0)], L=w_, much=-.12, thick=.028, seed=40+q)      # in the joints of the floor, where the drip falls
    for x, y, z_, a in ((X-.22, Y+1.2*U, .9, math.pi/2), (X-.22, Y+3.8*U, .9, math.pi/2), (X+5*U-3.9*U, Y-.22, .8, math.pi)): P.put(relics.niche_god, (x, y, FL+z_), a, h=.66, seed=5)
    P.zone('S', (-W2, 0, FL), (W2, 2*U), 6.); P.zone('N', (-W2, 9*U, FL), (W2, 12*U), 6.); P.zone('W', (-W2, 2*U, FL), (-e, 9*U), 4.6); P.zone('E', (e, 2*U, FL), (W2, 9*U), 4.6); P.zone('Q', (-e, 2*U, DEEP), (e, 9*U), 8.); P.zone('T', (X, Y+U, FL), (x1, Y+5*U), 3.2)
    P.use('arrive', (0, 1.3*U, FL), (3., 1.6), 'way in'); P.use('swim', (0, 5.5*U, DEEP), (4., 3.), 'the flooded floor'); P.use('offer', (0, 10.4*U, FL), (2.6, 1.2), 'the altar'); P.use('stars', (c[0], c[1]-1.95, FL), (2., .9), 'the star table'); P.use('dead', (X+2.4*U, Y+4.2*U, FL), (2.4, .9), 'the priests who shut the room')
    for i, (g, k) in enumerate(((-1, 0), (-1, 1), (-1, 2), (1, 0), (1, 1), (1, 2))): P.reserve(f'bay-{i+1}', (g*(e+.60), (3.63+1.86*k)*U, FL), -g*math.pi/2, role='urn', extent=[1.25, 1.25, 1.6])
    P.reserve('chest', (X+.62, Y+1.45*U, FL), math.pi/2, role='chest', extent=[1.5, .85, .9])
    P.spots = [dict(id='dreugh', kind='beast', at=[1.2*U, 7*U, DEEP], **{'for': 'a beast of the water, five metres of open floor under it'}), *[dict(id=f'remains-{i+1}', kind='remains', at=[x, y, FL+.62], turn=0., **{'for': 'a held Argonian skeleton, its head on the neck-stone at the west end'}) for i, (x, y) in enumerate(((X+1.3*U, Y+5*U-.62), (X+3.5*U, Y+5*U-.62)))]]
    P.info = dict(title='The hall under the temple', about='A stair runs down from the door into green water and comes up again before a bronze sun. Snakes of stone hold up a roof that closes in steps. One room is shut with a carved slab; a drowned doorway in the west ledge leads up into it.', kind='temple', holder='nobody', by='the Argonians before the Duskfall', who='nobody', dark='the ledges behind the snakes are dim; the stones in the niches and the slot in the roof light the ways',
                  gives=[dict(kind='treasure', what="the priests' chest in the shut chamber", new=True, at=['chest']), dict(kind='route', what='the slab opens from inside: a short way back to the hall', new=True, at=['star-slab']), dict(kind='treasure', what='green gold and jade in the basins of the star table', new=True, at=['star'])], routes=dict(ledge=[[0, 1.3*U, FL], [-3.6*U, 1.3*U, FL], [-3.6*U, 10*U, FL], [0, 10.2*U, FL]], swim=[[0, 5.6*U, DEEP], [-2*U, y0, DEEP], [x1-.9, y0, DEEP]]))
    day, glow = [.72, .86, .80], [.42, .95, .72]
    P.lights = [dict(kind='well', at=[0, 8*U, FL+h+4.4], radius=14., strength=2.6, colour=day, shadow=True, fixture='the slot in the roof', watts=3000, size=.7), dict(kind='water', at=[0, 7.4*U, -1.0], radius=9., strength=2.4, colour=glow, shadow=False, fixture='daylight in the water', watts=200, size=.8), dict(kind='water', at=[e-.4, 4*U, -1.2], radius=6., strength=1.3, colour=glow, shadow=False, fixture='a glowing stone in a drowned niche', watts=60, size=.2),
                dict(kind='vakka', at=[-W2+.95, 5.45*U, FL+1.5], radius=5., strength=1.2, colour=[1., .74, .36], shadow=False, fixture='a vakka stone in its niche', watts=45, size=.12), dict(kind='vakka', at=[W2-.95, 7.35*U, FL+1.5], radius=5., strength=1.2, colour=[1., .74, .36], shadow=False, fixture='a vakka stone in its niche', watts=45, size=.12),
                dict(kind='vakka', at=[c[0], c[1], FL+1.15], radius=8., strength=1.3, colour=[1., .74, .36], shadow=True, fixture='the vakka stone on the star table', watts=150, size=.16), dict(kind='water', at=[x1-1.4, Y+.5*U, -.7], radius=3.4, strength=1.2, colour=glow, shadow=False, fixture='the pool', watts=40, size=.4)]
    P.views = {'from the door': ((-.8, .9, FL+1.7), (.3, 9*U, 2.6), 17), 'from the west ledge': ((-e-.35, 5.98*U, FL+1.7), (3.8, 11.2*U, 2.1), 17), 'down in the water': ((-1.2*U, 3.4*U, 2.2), (.4*U, 11*U, 2.5), 17), 'back to the door': ((2.3, 10.5*U, FL+1.7), (-.6, 1*U, 2.6), 17), 'the sealed door': ((-1.3*U, 11.3*U, FL+1.6), (-W2, 10.3*U, FL+1.3), 20), 'the star chamber': ((X+4.5*U, Y+4.5*U, FL+1.7), (X+1.6*U, Y+2.*U, FL+.7), 16), 'out of the pool': ((x1-POOL-.15, Y+.45*U, FL+1.5), (X+1.5*U, Y+3.4*U, FL+.9), 16), 'the way under the ledge': ((-e-.6, y0+.02, DEEP+1.15), (x1-1.5, y0-.02, DEEP+1.05), 18)}
    return P
