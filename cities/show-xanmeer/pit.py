"""The idol pit: a quarry cut down in steps by the old Argonians to bury their gods in, the figures still sitting at its edge, a quarry family's cave, and the hall under the floor."""
import math

import numpy as np

import ruins
import halls
import relics
import carved
import fittings
import inside
import outside
from place import U, Place, ground, jungle, look, runs, seam
from stones import noise

B = 3.05                                         # one bench
TOPS = [(16, 13), (12.5, 9.5), (9, 6)]           # each step's opening, in modules, from the top down; the lip lies at 0
IDOLS = [(-6.2, .18, .10), (-3.1, -.12, .15), (0, .05, .20), (3.1, .20, .12), (6.2, -.22, .08)]


def land(x, y):
    P = np.stack([x, y, 0*x], -1); w, d = TOPS[0][0]*U/2, TOPS[0][1]*U/2; n = .5*noise(P, .3).reshape(np.shape(x))+.08*noise(P, 1.5, 3.).reshape(np.shape(x)); out = np.maximum(abs(x)-w, abs(y)-d)
    # The game samples at 1.5 m. Carry the flat shoulder one sample past
    # the outer kerb, even at a corner, then fade into the undisturbed hill.
    hill = np.interp(out, [1.6, 3, 14, 34], [-.12, -.06, 1.2, 3.4])+n*np.clip(out/5, 0, 1)
    return np.where(out<1.6,-10.2,-.109+(hill+.109)*np.clip((out-4.8)/1.55,0,1))


def cut(P, w, d, z, h, holes=(), skip=()):
    """The inner faces of a square pit w by d modules, their feet on z. holes: {(side, run): function} for a face made otherwise."""
    holes = dict(holes)
    for s in range(4):                           # the face on side s looks to the pit's middle
        a = s*math.pi/2; n, half = (w, d/2) if s % 2 == 0 else (d, w/2); c, q = math.cos(a), math.sin(a); G = lambda x, y: ((c*x-q*y)*U, (q*x+c*y)*U, z)
        P.put(outside.quarry, G(n/2-1, half), a, L=round(U, 4), h=h, corner='in', seed=1+s % 2); x = -n/2+1; m = n-2; i = 0
        while m > .01:
            k = min(4 if m > 5 or m == 4 else 3, m); k = m if m < 4.6 else k
            if (s, i) not in skip: holes[s, i](G(x, half), a, k) if (s, i) in holes else P.put(outside.quarry, G(x, half), a, L=round(k*U, 4), h=h, seed=1+(i+s) % 3)
            x += k; m -= k; i += 1


def outdoors():
    P = Place('IdolPit'); u = lambda n: round(n*U, 4)
    def face(slot, says, **k):
        def f(at, a, n): P.put(inside.wall, at, a, L=u(n), h=B, kind='rock', doors=((round(n*U/2, 3),),), band=None, seed=5); P.door(slot, (at[0]+math.cos(a)*n*U/2+math.sin(a)*.12, at[1]+math.sin(a)*n*U/2-math.cos(a)*.12, at[2]), a, says)
        return f
    cut(P, *TOPS[0], -B, B); cut(P, *TOPS[1], -2*B, B, {(0, 1): face('cave', "into the quarry family's cave")}); cut(P, *TOPS[2], -3*B, B, {(3, 0): face('hall', 'into the hall under the pit')})
    for t in (0, 1):                             # the ledges
        (w, d), (w1, d1) = TOPS[t], TOPS[t+1]; z = -(t+1)*B
        for g in (-1, 1): P.put(outside.paving, (-w/2*U, d1/2*U if g > 0 else -d/2*U, z), 0., w=u(w), d=u((d-d1)/2), seed=2); P.put(outside.paving, (w1/2*U if g > 0 else -w/2*U, -d1/2*U, z), 0., w=u((w-w1)/2), d=u(d1), seed=3)
    P.put(outside.paving, (-TOPS[2][0]/2*U, -TOPS[2][1]/2*U, -3*B), 0., w=u(TOPS[2][0]), d=u(TOPS[2][1]), seed=4)
    w, d = TOPS[0]; r = 3.3                      # the paved lip the gods sit on
    for g in (-1, 1): P.put(outside.paving, (-w/2*U-r, d/2*U-.1 if g > 0 else -d/2*U-r+.1, -.02), 0., w=round(w*U+2*r, 4), d=r, seed=5); P.put(outside.paving, (w/2*U-.1 if g > 0 else -w/2*U-r+.1, -d/2*U, -.02), 0., w=r, d=u(d), seed=6)
    for s in range(4):                           # its outer edge: one low course, a hand over the earth
        a = s*math.pi/2; c_, q_ = math.cos(a), math.sin(a); n_, half = (w*U+2*r, d/2*U+r-.1) if s % 2 == 0 else (d*U+2*r-.2, w/2*U+r); P.put(outside.kerb, (c_*-n_/2+q_*half, q_*-n_/2-c_*half, -.16), a, L=round(n_, 3), h=.20, w=.34, seed=s+1)
    # ways down: a sledge ramp from the lip, a stair to the middle ledge, a stair to the floor
    e0 = TOPS[0][0]/2*U; y = -TOPS[0][1]/2*U
    P.put(outside.flight, (-4.6*U, y+.1, -B), math.pi, w=u(1.3), h=B, cheeks=.35, going=.17, rise=.20, state='worn'); P.put(outside.flight, (TOPS[1][0]/2*U-.1, -2.2*U, -2*B), -math.pi/2, w=u(1.2), h=B, cheeks=.35, going=.20, rise=.20, state='worn'); P.put(outside.flight, (2.6*U, -TOPS[2][1]/2*U+.1, -3*B), math.pi, w=u(1.3), h=B, cheeks=.35, going=.25, rise=.20, state='worn')
    for g in (-1, 1): x_ = -4.6*U+g*(.65*U+.175); P.put(outside.newel, (x_, y-.10, -.02), 0., w=.48, h=.80, seed=12+g, panel='maze'); x_ = 2.6*U+g*(.65*U+.175); P.put(outside.newel, (x_, -TOPS[2][1]/2*U-.10, -2*B), 0., w=.48, h=.80, seed=14+g, panel='serpent')      # the posts at the head of each way down
    # the five gods at the north lip, tipped towards the drop, and the ones already down
    Y = TOPS[0][1]/2*U+1.35
    for i, (x, a, l) in enumerate(IDOLS): P.put(carved.idol, (x*U, Y, -.10), a, h=4.9, pose=('knees', 'bowl', 'knees', 'broken', 'bowl')[i], lean=l, roll=(-.03, .04, -.02, .05, -.05)[i])
    thrown(P, (1.55*U, .75*U, -3*B), -.98, h=4.2, pose='knees', lean=.08, roll=-1.43); P.put(ruins.cut_fall, (.55, 4.45, -3*B-.05), .5, w=1.5, d=.9, h=.62, pitch=.12, roll=.10, seed=9); P.put(relics.rubble, (1.9, 3.0, -3*B), .5, w=4.4, d=3.0, h=.62, n=60, seed=11); P.put(relics.scree, (1.9, 3.0, -3*B), .5, w=4.4, d=3.0, h=.62, seed=11); HEAPS = [(.2, -.9, 2.4, 1.6, 8, .6, 6), (.2*U, 1.6*U, 4.6, 3.0, 14, 1.0, 3)]
    fallen_head(P, (-.55*U, -.35*U, -3*B), -.9, 1.75, 2)      # its head broke off and rolled to the foot of the heap
    # the yard: cut blocks, a sledge way, the crane at the lip
    X = e0+3.2; P.put(outside.crane, (e0+2.6, 2.2*U, 0), math.pi)
    south = -TOPS[0][1]*U/2
    for x, y_, a, k in ((X+3.6, -4., .1, dict(chipped=True)),
                        (X+4., -7.4, -.2, dict(nx=2, nz=1, seed=2)),
                        (-6.2*U, south-3.2, .05, dict(seed=3)),
                        (-5.2*U, south-6.4, .3, dict(nx=2, ny=1, seed=4))):
        z = -.026 if south-4 < y_ < south else float(land(np.array(x), np.array(y_)))-.04
        P.put(outside.blocks, (x, y_, z), a, **k)
    P.put(outside.blocks, (5.6*U, -5.65*U, -B), 1.5, nx=2, ny=1, nz=2, seed=5)
    c = 5.55*U; P.put(fittings.hearth, (3.2*U, c-.3, -B), 0., w=1.35)
    for x, y_, L_, q in ((-5.6, 6.5, 2.0, 1), (-4.2, 6.5, 1.3, 4), (1.4, 6.5, 1.7, 2), (4.4, 6.5, 2.1, 3)): P.put(outside.wall_creeper, (x*U, y_*U, -B), 0., L=L_, h=B, seed=q, full=.7, face=.10, stems=True)
    from street import shade
    P.put(shade, (2.9*U, c-.35, -B), 0., w=3.6, l=2.2, dye='red', seed=3); P.put(shade, (-4.3*U, 3.95*U, -2*B), 0., w=3.0, l=2.0, dye='straw', seed=2); P.put(outside.blocks, (-2.0*U, 4.0*U, -2*B), .1, nx=2, ny=1, nz=2, seed=9)
    P.put(outside.washing, (-1.75*U, 5.95*U, -B), .06, L=3.4, seed=2); P.put(outside.rack, (4.75*U, 6.42*U, -B), 0., seed=1); P.put(outside.rack, (-4.9*U, 4.70*U, -2*B), 0., L=2.0, seed=4); P.put(outside.washing, (2.6*U, 4.15*U, -2*B), -.05, L=3.0, dyes=('jade', 'straw'), seed=5); P.put(shade, (3.95*U, 3.9*U, -2*B), 0., w=2.6, l=1.7, dye='jade', seed=6); P.put(outside.blocks, (3.9*U, 3.45*U, -2*B), .4, nx=2, ny=1, nz=1, size=(.8, .5, .4), seed=11); P.put(relics.tripod, (-2.9*U, 3.6*U, -2*B), .3, h=2.8, spread=.8, drop=1.1, load='net', seed=5)
    P.open = [dict(id='QuarryYard', name='The quarry ledge', use='yard', **{'for': 'the family cooks, mends and sells picks here'}, holder='the quarry family', outline=[(-6*U, 4.9*U), (6*U, 4.9*U), (6*U, 6.4*U), (-6*U, 6.4*U)], ground=-B, ways_in=[{'at': (-6*U, 5.4*U, -B), 'from': 'the ledge', 'main': True}], ways=[dict(line=[(-6*U, 5.1*U, -B), (6*U, 5.1*U, -B)], wide=1.2, **{'for': 'people'})], pitches=[], walls=[], edges=[], cover=[], seams=[], views=[dict(eye=(-6*U, 5.2*U, -B+1.6), target=(3*U, 5.6*U, -B+.6))])]
    for h_ in HEAPS: P.heap(*h_, below=-3*B+.75)
    P.land = land; P.ground = ground(land, (-44, -44), (44, 44), .4); jungle(P, land, (-44, -44), (44, 44), lambda x, y: -1 if y > 0 and abs(x) < e0+1 and y < TOPS[0][1]/2*U+3.4 or x > e0 and abs(y) < 14 and x < e0+11 else max(abs(x)-e0, abs(y)-TOPS[0][1]/2*U)-3.6, tries=2600, seed=12, trees=.40, belt=1.2)
    from lamp import works_ladder
    for (x, y, zz), a, h_ in (((4.9*U, 4.62*U, -2*B), 0., B), ((-5.3*U, 4.62*U, -2*B), 0., B), ((-3.2*U, 2.85*U, -3*B), 0., B), ((1.42*U, 6.36*U, -B), 0., B), ((3.3*U, 2.85*U, -3*B), 0., B)): P.put(works_ladder, (x, y, zz), a, h=h_)
    r = np.random.default_rng(3)
    for t, ((w_, d_), zz) in enumerate(zip(TOPS, (-B, -2*B, -3*B))):
        for s in range(4):
            a = s*math.pi/2; c, q = math.cos(a), math.sin(a); n, half = (w_, d_/2) if s % 2 == 0 else (d_, w_/2); G = lambda x, y, z_: ((c*x-q*y)*U, (q*x+c*y)*U, z_)
            for k in range(2):
                x = r.uniform(-n/2+.6, n/2-2.4); L_ = 1.25+(r.uniform(2., 3.8)-2.)*.5
                if t == 0 and s > 1 or t == 1 and s == 0 and abs(x+1) < 2.4: continue
                P.put(outside.wall_creeper, G(x, half, zz), a, L=round(L_, 2), h=B, seed=int(r.integers(1, 9)), full=.85, long=True, stems=True, face=.10)
            p0, p1 = G(-n/2+.4, half-.60, zz), G(n/2-.4, half-.60, zz); seam(P, p0[:2], p1[:2], zz, 9, t*5+s, (.45, 1.0), ('fern', 'leafy', 'fern', 'shrub'))
    P.put(relics.tripod, (-1.6*U, .4*U, -3*B), .8, h=3.2, load='face', drop=1.0); P.put(relics.sledge, (-3.3*U, -1.2*U, -3*B), 2.2); P.put(outside.blocks, (3.4*U, 1.9*U, -3*B), .1, nx=2, ny=1, nz=2, seed=7); HEAPS.append((-3.6*U, 2.0*U, 3., 2., 9, .8, 5))
    for j in range(7):
        x,y_dust = e0+3.45,-6.6+j*1.96
        zz = float(land(np.array(x),np.array(y_dust)))
        P.put(ruins.wash,(x,y_dust,zz-.012),math.pi/2,w=2.53,d=.9,seed=9+j)
        P.put(ruins.grit,(x,y_dust,zz),math.pi/2,w=2.24,d=.74,n=32,seed=6+j)
    # A skirt below the kerb closes the gap wherever the soil dips.
    from wells import revetment
    for side in range(4):
        angle = side*math.pi/2
        c,q = math.cos(angle),math.sin(angle)
        length,half = (w*U,d*U/2) if side%2==0 else (d*U,w*U/2)
        def xy(x,y,z): return (c*x-q*y,q*x+c*y,z)
        for j in range(6):
            span = (length+6.52)/6
            P.put(revetment,xy((j-3)*span,-half-3.14,-.86),angle,L=round(span+.012,4),h=.83,seed=j+side)
            span = length/6
            P.put(outside.kerb,xy((j-3)*span,half-.06,-.18),angle,L=round(span,4),h=.215,seed=1+j+side)
        if side in (1,2,3):
            for j in (-1,1):
                P.put(outside.wall_creeper,xy(j*.29*length-1.65,half,-1.83),angle,
                      L=3.3,h=1.84,seed=31+2*side+j,full=.74,stems=True,face=.1)
    P.views = {'from the south lip': ((-9.5, -TOPS[0][1]/2*U-4.5, 2.6), (1.5, 6, -1.6), 22), 'under the gods': ((-2.8, 5.2*U, -B+1.65), (4.2, Y+.5, 1.2), 18), 'from the pit floor': ((-6.6, -4.2, -3*B+1.65), (3.6, 12, .6), 18), 'the thrown god': ((-4.3, -3.0, -3*B+1.9), (.9, .5, -3*B+.8), 20), 'from the yard': ((e0+9.5, -9.5, 2.3), (-2, 6, .2), 24), 'the family\'s ledge': ((-2.9*U, 4.95*U, -B+1.65), (4.5*U, 5.8*U, -B+.6), 20)}
    return P


def fallen_head(P, at, yaw, L, seed):
    """A head that broke off, its jaw a finger deep in what it lies on."""
    from place import piece
    kw = dict(L=L, whole=True, seed=seed); low = piece(carved.head, kw)[1].bounds()[0][2]; return P.put(carved.head, (at[0], at[1], round(at[2]-low-.03, 3)), yaw, **kw)


def thrown(P, at, yaw, **kw):
    """A god that lies as it fell: its lowest point is a hand deep in what it fell on."""
    from place import piece
    low = piece(carved.idol, kw)[1].bounds()[0][2]; return P.put(carved.idol, (at[0], at[1], round(at[2]-low-.10, 3)), yaw, **kw)


CW, CD = 5*U, 3.2*U


def rope_coil(r=.24, n=5, seed=1):
    """A hauling rope, thrown down in its coil."""
    from lite.mesh import Mesh
    m = Mesh(); fittings.coil(m, (0, 0, 0), r, n, .020, (0., 0.), seed); return m


def pier_rope(w=.7, seed=1):
    """Rope wound about a pier, where things are tied to it."""
    from lite import craft
    from lite.mesh import Mesh
    m = Mesh(); a = w/2+.012; c = a*.86; q = [(-c, -a), (c, -a), (a, -c), (a, c), (c, a), (-c, a), (-a, c), (-a, -c)]
    craft.rope(m, [(*q[i % 8], .0045*i) for i in range(8*5+1)], .017, look.REED, sides=6, tail=False); return m


def cave():
    """The family's cave: one long room cut in the rock of the second bench."""
    P = Place('QuarryCave'); P.lived = True; h = 2.9
    P.chamber('Cave', CW, CD, h, 'rock', at=(0, 0), seed=71, band=None, floor=False, roof='none', s=dict(doors=((round(CW/2, 3),),)), n=dict(niches=((1.7, 1.0, 1.0, .8, .4), (CW-1.7, 1.0, 1.0, .8, .4))), e=dict(niches=((round(CD-3.6, 3), 1.0, .55, .60, .3),)), wst=dict(niches=((3.6, 1.0, .55, .60, .3),)), beams=0); P.zone('A', (0, 0, 0), (CW, CD), h)
    for i,x in enumerate((1.7,CW-1.7)):
        P.put(ruins.niche_arch, (x,CD,1.), seed=i+1)
    for i,x in enumerate((0.,CW)):
        P.put(ruins.niche_arch, (x,3.6,1.), (1-2*i)*math.pi/2, w=.55, high=.60, seed=i+3)
    P.door('cave-in', (CW/2, 0, 0), math.pi, 'out to the ledge')
    P.put(fittings.bed_ledge, (0, 3.6, 0), math.pi/2, L=2.6, as_='ledge-1', role='berth')
    P.put(fittings.bed_ledge, (CW, 3.6, 0), -math.pi/2, L=2.6, as_='ledge-2', role='berth')
    shelves = P.put(fittings.shelf, (CW/2, CD, 0), 0., L=2.2, boards=3, gap=.57)
    P.two_rows('shelf-1', (CW/2, CD-.22, 0), 0., 1.44, shelves.boards, 1.15)
    [P.item(k_, (CW/2+x_, CD-.20, shelves.boards[-1]), a_) for k_, x_, a_ in (('figure', -.98, .2), ('headlet', -.72, -.3), ('lizard', .78, 1.2), ('turtle', 1.0, .5))]
    P.put(fittings.joists, (0, 0, h-.005), 0., w=CW, d=CD, lines=(.75, CW/2-2.0, 4.1, 5.6, CW/2+2.5, 8.4), seed=3)
    for i in (0,1):
        P.put(ruins.split_flags, (CW*i/2,0,0), w=CW/2, d=CD, size=1.12, seed=5+3*i, chipped=True)
    P.put(fittings.reed_mat, (4.55, 1.85, .004), math.pi/2, w=2.2, d=1.3, seed=10)
    P.put(fittings.stock, (6.55, 5.62, 0), 0., kind='sacks', n=2, seed=8)
    P.put(fittings.board, (7.05, 4.35, 0), math.pi/2, L=1.5, w=.62, h=.78, seed=3)
    P.reserve('mend', (7.05, 4.35, 0), math.pi/2, extent=[1.4, .56, .78])
    P.put(fittings.drawn_curtain, (1.32, 1.55, 2.42), math.pi/2, L=1.5, drop=2.36, dye='red', seed=4, up=.47)
    P.put(fittings.garments, (.13, 2.15, 1.95), math.pi/2, L=.9, what=(('dun', .9),), seed=6)
    P.put(fittings.garments, (CW-.13, 1.55, 1.95), -math.pi/2, L=1.5, seed=7)
    P.put(fittings.garments, (2.2, .13, 1.95), math.pi, L=1.5, what=(('straw', .8), ('dun', .95), ('jade', .7)), seed=8)
    P.put(inside.rock_roof, (0, 0, h-.03), 0., w=CW, d=CD, soot_=((2.9, 4.6, .9), (CW/2, 1.2, .6), (6.9, 4.4, .7)), seed=3)
    P.put(fittings.stock, (.48, 5.36, 0), math.pi/2, kind='jars', n=2, seed=9)
    P.put(fittings.stock, (5.9, .40, 0), math.pi, kind='baskets', n=2, seed=3)
    P.put(outside.pier, (CW/2-2.0, 3.0, 0), 0., h=h-.155, w=.7, panel=None)
    P.put(outside.pier, (CW/2+2.5, 3.0, 0), 0., h=h-.155, w=.7, panel=None)
    for j, z in enumerate(shelves.boards[:-1]):
        for side in (-1, 1):
            stack = P.put(fittings.shelf_stack, (CW/2+side*.91, CD-.24, z),
                  kind='cloth' if side==(-1)**j else 'bowls', count=4-j, seed=6+j)
            # The corbel hangs 16 cm below the 7 cm board.
            assert z+stack.bounds()[1][2]+.04 < shelves.boards[j+1]-.23
    for a,b,seed in ((.75,CW/2-2.,1),(CW/2-2.,4.1,2),(5.6,CW/2+2.5,3),(CW/2+2.5,8.4,4)):
        P.put(fittings.drying_rail, ((a+b)/2,CD*.90,2.74), L=round(b-a,4), seed=seed)
        if seed in (1,4):
            P.put(fittings.drying_line, ((a+b)/2, CD*.90, 2.683),
                  L=round(b-a-.08,4), n=7, drop=.047, seed=seed)
    P.use('sleep', (1.8, 3.4, 0), (1., 1.2), 'sleep'); P.use('eat', (3.15, 4.45, 0), (.9, .9), 'supper'); P.reserve('dine', (4.55, 4.45, 0), 0., role='seat', extent=[1.25, .85, .80]); P.use('enter', (CW/2, 2.5, 0), (2.0, 1.0), 'way in'); P.info = dict(title="The quarry family's cave", about='A quarryman, his wife and his brother live in a room that the first quarrymen cut. They sell picks and hammers at the door.', kind='home', by='the Argonians before the Duskfall', holder='the quarry family', who='the quarryman', sleeps=3, gives=[dict(kind='training', what='heavy armour to Journeyman, from the quarryman', new=True, at=['table']), dict(kind='trade', what='picks, hammers, torches and cut stone', new=True, at=['shelf-1'])], people=[dict(who='the quarryman', at='table', side='front', does='rests')], lives=[dict(who='the quarryman and his wife', use='berth', at='ledge-1'), dict(who='his brother', use='berth', at='ledge-2')])
    P.lights = [dict(kind='daylight', at=[CW/2, .8, 1.7], radius=5., strength=1., colour=[1., .95, .85], shadow=False, fixture='the open door', watts=90, size=.5)]
    P.put(fittings.oil_lamp, (-.02, 3.6, 1.0), math.pi/2)
    for k_, n_, x_, y_, a_, q_ in (('bales', 2, CW-.44, 1.15, -math.pi/2, 42),): P.put(fittings.stock, (x_, y_, 0), a_, kind=k_, n=n_, seed=q_)
    P.put(outside.blocks, (3.85, CD-.36, 0), .05, nx=3, ny=1, nz=3, size=(.27, .22, .17), seed=8); P.put(fittings.hung_tools, (6.28, CD, 1.95), 0., L=.80, what=('rope', 'mallet', 'chisels'), seed=45)
    P.put(outside.blocks, (CW/2+2.55, 2.05, 0), .12, nx=2, ny=2, nz=2, size=(.34, .26, .20), seed=6)      # two blocks he squares of an evening
    for x_ in (CW/2-2.0, CW/2+2.5): P.put(fittings.hung_tools, (x_, 3.0-.37, 1.78), 0., L=.62, what=('rope', 'hammer') if x_ < CW/2 else ('chisels', 'rope'), seed=int(x_*3)); P.put(pier_rope, (x_, 3.0, 2.02), 0., w=.70)
    P.put(fittings.reed_mat, (4.55, 4.35, .004), .03, w=2.5, d=1.6, seed=11, press=.35); [P.put(fittings.reed_mat, (x_, 3.35, .004), math.pi/2+a_, w=1.9, d=.95, seed=q_) for x_, a_, q_ in ((1.62, .05, 12), (CW-1.62, -.04, 14))]; P.put(outside.blocks, (6.02, 5.2, 0), -.15, nx=2, ny=2, nz=3, size=(.27, .24, .17), seed=9)      # the blocks he brought in to square by the fire
    for x_, y_, q_ in ((1.25, 2.1, 6), (CW-1.3, 4.9, 7), (CW/2-1.6, 2.55, 8)): P.put(ruins.grit, (x_, y_, 0), q_*.7, w=1.2, d=.7, n=45, seed=q_)
    from lamp import oil; P.put(outside.newel, (1.95, CD-.46, 0), .1, w=.44, h=.34, seed=5); P.put(oil, (1.95, CD-.46, .34), .7, h=.86, seed=4)      # the water jar on its stone
    for k_, x_, a_, s_ in (('figure', CW-1.95, .2, 1.1), ('headlet', CW-1.62, -.3, .9), ('figure', 1.50, .3, .9), ('turtle', 2.02, -.5, .8)): P.item(k_, (x_, CD+.24, 1.005), a_, k=s_)
    P.hook(4.572, 3.511, 2.858); P.put(fittings.leaning, (CW-.12, 1.55, 0), -math.pi/2, n=4, seed=5); P.put(fittings.leaning, (.12, 1.3, 0), math.pi/2, n=3, seed=6); P.put(fittings.garments, (.13, 2.0, 2.0), math.pi/2, L=1.1, what=(('dun', .9), ('straw', .75)), seed=36); P.put(fittings.oil_lamp, (CW+.02, 3.6, 1.0), -math.pi/2); P.put(fittings.oil_lamp, (1.38, CD-.02, 1.0), 0.); P.put(fittings.oil_lamp, (CW-1.38, CD-.02, 1.0), 0.); P.put(fittings.stock, (8.1, 5.35, 0), -math.pi/2, kind='crates', n=2, seed=12); P.put(fittings.stock, (.50, 5.40, 0), math.pi/2, kind='jars', n=2, seed=13); P.put(ruins.grit, (1.2, 1.2, 0), 0., w=1.8, d=1.4, n=50, seed=4); P.put(ruins.grit, (CW-1.4, 2.0, 0), 1., w=1.6, d=1.4, n=40, seed=5)
    P.views = {'in the cave': ((5.6, .8, 1.65), (2.9, 5.6, 1.0), 16), 'to the cave door': ((CW-.7, CD-.7, 1.6), (1.6, .8, .9), 16), 'the bedside niche': ((1.85, 3.19, 1.53), (0., 3.6, 1.27), 32)}; return P


HW, HD = 7*U, 8*U


def hall():
    """The hall under the pit: heaped with thrown-down gods, crossed over their backs."""
    P = Place('IdolHall'); HEAPS = []; h = 4.4; g = np.random.default_rng(6)
    P.put(outside.paving, (0, 0, 0), 0., w=round(HW, 4), d=round(HD, 4)); n4 = round(HD/2, 4)
    P.wall((0, 0), (0, HD/2), 0, h, niches=((3.2, 1.1, .9, 1.2, .5),), band='glyph', seed=1); P.wall((0, HD/2), (0, HD), 0, h, niches=((3.6, 1.1, .9, 1.2, .5),), band='glyph', seed=2); P.wall((HW, HD), (HW, HD/2), 0, h, niches=((3.6, 1.1, .9, 1.2, .5),), band='glyph', seed=3); P.wall((HW, HD/2), (HW, 0), 0, h, niches=((4.0, 1.1, .9, 1.2, .5),), band='glyph', seed=4)
    P.wall((0, HD), (HW, HD), 0, h, band='glyph', seed=5); P.wall((HW, 0), (0, 0), 0, h, band='glyph', seed=6, bays=(.42, 2.35, 4.35), doors=((round(HW/2, 3),),))
    v = dict(span=round(HW, 4), spring=0, rise=3.0, steps=5, gap=1.6)
    for y, n, o in ((0, 3, False), (3, 2, True), (5, 3, False)): P.put(halls.vault, (HW, y*U, h), math.pi/2, L=round(n*U, 4), open_=o, worn=.58, projection=.14, seed=3+y, **v)
    P.put(halls.gable, (0, HD, h), 0., **v); P.put(halls.gable, (HW, 0, h), math.pi, **v)
    P.door('hall-in2', (HW/2, 0, 0), math.pi, 'out to the pit')
    # the largest sits at the far wall; the rest lie as they fell, with slabs laid over them for a way across
    P.put(carved.idol, (HW/2, HD-1.7, .28), 0., h=5.4, pose='votive', cut=True); P.put(outside.paving, (HW/2-1.8, HD-3.6, .28), 0., w=3.6, d=3.4, seed=2); P.put(outside.kerb, (HW/2-1.8, HD-3.9, 0), 0., L=3.6, h=.28, w=.4, seed=2); P.put(outside.kerb, (HW/2-1.8, HD-.05, 0), -math.pi/2, L=3.75, h=.285, w=.3, seed=3); P.put(outside.kerb, (HW/2+1.8, HD-3.8, 0), math.pi/2, L=3.75, h=.285, w=.3, seed=4)
    for side, kinds in ((-1, ('figure','headlet','turtle')), (1, ('lizard','figure'))):
        # The last offerings, on short steps flanking the plinth.
        x, y = HW/2+side*2.38, HD-2.6
        P.put(relics.offering_shelf, (x,y,0), 0., w=1.06, steps=1, seed=5+side)
        for j, kind in enumerate(kinds):
            P.item(kind, (x+.32*(j-(len(kinds)-1)/2),y-.17,.42), .17*side*(j+1))
    for x, kind in ((-.95,'turtle'),(-.65,'figure'),(.91,'headlet'),(1.23,'figure')):
        P.item(kind,(HW/2+x,HD-3.9,.28), x*.34)
    for x, y, a, h_, p, l, r_ in ((1.95, 7.3, 1.90, 4.3, 'bowl', .10, -1.47), (10.85, 7.6, -1.92, 4.3, 'knees', .08, 1.50), (3.75, 9.95, 3.02, 4.1, 'knees', -1.50, .06), (9.48, 10.0, 3.75, 3.9, 'bowl', -1.22, -.28), (1.45, 10.35, 1.0, 3.7, 'broken', .24, .10)): thrown(P, (x, y, 0), a, h=h_, pose=p, cut=True, lean=l, roll=r_)      # two on their sides with their faces to the way, two on their backs, one that broke as it stood
    for x, y, n, q in ((6.4, 6.4, 14, 1), (2.6, 7.4, 10, 2), (10.8, 8.0, 10, 3), (7.0, 9.6, 8, 4)): HEAPS.append((x, y, 4.2, 3.2, n, 1.05, q))
    way = [(6.4, 3.0, 0.), (6.2, 5.0, .85), (6.5, 7.0, 1.05), (6.3, 9.0, .8), (6.4, 10.7, 0.)]
    for (x0, y0, z0), (x1, y1, z1) in zip(way, way[1:]):
        n = 5
        for i in range(n): t = (i+.5)/n; P.put(step_stone, (x0+(x1-x0)*t+g.uniform(-.06, .06), y0+(y1-y0)*t, z0+(z1-z0)*t-1.0), g.uniform(-.12, .12), seed=5*way.index((x0,y0,z0))+i)
    for x, y, z, a, l_, q in ((11.2, 2.9, 0, -.9, 1.35, 3), (3.35, 4.75, .22, 1.02, 2.2, 1), (9.35, 5.05, .22, -1.08, 1.95, 2)): fallen_head(P, (x, y, z), a, l_, q)      # heads that broke off, with their faces to the door
    for x, y, z, a, k in ((1.35, 4.05, -.12, .30, dict(w=1.55, h=2.7, panel='serpent', lean=.20, roll=.10, seed=1)), (2.95, 5.35, .35, .12, dict(w=1.35, h=2.9, panel='maze', lean=.16, roll=1.42, seed=2)), (10.15, 4.35, -.10, -.28, dict(w=1.5, h=2.5, panel='keeper', lean=.30, roll=-.16, seed=3)), (11.85, 4.9, -.10, -.55, dict(w=1.4, h=2.7, panel='tree', lean=.18, roll=.20, seed=4))): P.put(relics.stele, (x, y, z), a, cut=True, **k)
    for x, y, w_, d_, h_, q in ((2.9, 5.1, 5.2, 3.0, .70, 1), (9.9, 5.4, 4.8, 3.0, .62, 2), (1.9, 8.6, 3.4, 3.6, .75, 3), (11.0, 9.0, 3.4, 3.6, .70, 4), (11.3, 12.3, 2.2, 1.8, .35, 6)): P.put(relics.rubble, (x, y, 0), q*.3, w=w_, d=d_, h=h_, n=60, seed=q); P.put(relics.scree, (x, y, 0), q*.3, w=w_, d=d_, h=h_, seed=q); P.put(relics.scree, (x, y, 0), q*.3, w=w_, d=d_, h=h_, seed=q, lot=2, big=.30, n=70)
    for x, y, a, k in ((HW-.30, 1.25, -math.pi/2+.06, dict(w=1.15, h=2.35, t=.30, panel='serpent', lean=.10, seed=8)), (HW-.30, 3.55, -math.pi/2-.05, dict(w=1.25, h=2.6, t=.32, panel='tree', lean=.09, roll=.03, seed=9)), (.30, 2.65, math.pi/2, dict(w=1.1, h=2.3, t=.30, panel='keeper', lean=.10, seed=10))): P.put(relics.stele, (x, y, -.02), a, cut=True, **k)      # slabs the thieves stood against the walls to choose from
    for x_, y_, a_, L__, q in ((HW/2-.80, 3*U, math.pi/2, 2*U, 1), (HW/2+.80, 5*U, -math.pi/2, 2*U, 2), (HW/2-.8, 5*U-.02, 0., 1.6, 3), (HW/2+.8, 3*U+.02, math.pi, 1.6, 4)): P.put(ruins.ragged, (x_, y_, h+3.0), a_, L=round(L__, 3), seed=q)
    for x, y, q, n_ in ((3.2, 2.3, 7, 7), (9.6, 3.9, 8, 7), (5.4, 1.9, 9, 5), (7.2, 5.6, 10, 6)): HEAPS.append((x, y, 1.9, 1.4, n_, .30, q))      # chips and grit
    for x, y, w_, d_, q in ((4.6, 2.2, 3.4, 2.6, 1), (8.4, 2.4, 3.4, 2.4, 2), (2.4, 3.6, 2.6, 2.2, 3), (10.8, 2.6, 2.8, 2.6, 4), (6.4, 11.4, 3.6, 2.2, 5)): P.put(ruins.grit, (x, y, 0), q*.6, w=w_, d=d_, n=90, seed=q)
    # Water follows the underside of a projecting course and collects
    # at its nose. Several joints feed their own fine sprays of roots.
    edge = ((.00,.34),(-.12,.23),(-.145,.07),(-.12,-.026),(.0,-.037),(.26,-.009))
    for g in (-1,1):
        for i,mid,length,seed in ((2,6.,1.65,7),(3,9.3,2.1,4),(4,4.9,2.2,1),(4,8.6,2.45,3)):
            x = HW/2+g*(.80+(4-i)*(HW-1.60)/10)
            y = mid+g*length/2+g*.38
            yaw = -g*math.pi/2
            foot = (x,y,h+.60*i-.02)
            P.put(ruins.moss_skin,foot,yaw,L=length,way=edge,much=.49,thick=.036,seed=seed,ragged=True)
            P.put(ruins.beard,(x-g*.048,y,h+.60*i+.012),yaw,L=length,long=.43,n=23,seed=seed)
    for x,y,q in ((HW/2-.8,3.04*U,5),(HW/2+.2,3.04*U,6),(HW/2-.75,4.97*U,7)):
        P.put(ruins.lianas,(x,y,h+2.96),0.,L=.64,drop=1.45,n=4,seed=q, curling=True)
    for x,y,a,q in ((5.53,3.14,-.6,1),(7.36,3.48,1.24,4),(4.87,2.55,.72,3),
                    (9.01,3.75,-.22,2),(8.72,2.14,.09,5),(5.52,10.67,1.24,6),
                    (7.44,10.74,.55,4),(1.7,3.24,.2,3),(10.43,4.1,-.5,2)):
        P.put(ruins.wash,(x,y,.004),a,seed=q)
    for k_, n_, x_, y_, a_, q_ in (('crates', 2, 2.02, .48, math.pi, 71), ('baskets', 2, 4.35, 2.95, .5, 72), ('sacks', 2, 3.2, .62, math.pi, 73), ('bales', 3, 11.9, 1.05, -math.pi/2, 74), ('wood', 4, 4.9, .55, math.pi, 75)): P.put(fittings.stock, (x_, y_, 0), a_, kind=k_, n=n_, seed=q_)      # the thieves' camp just inside the door
    P.put(fittings.reed_mat, (3.1, 1.75, .006), .15, w=2.0, d=1.0, seed=76); P.put(fittings.leaning, (HW, 2.6, 0), -math.pi/2, n=4, seed=7)
    P.put(relics.straw, (8.0, 2.75, .004), 1.25, seed=3)
    P.put(relics.tripod, (9.75, 2.0, 0), .4, h=3.0, spread=.95, drop=1.0, load='face', seed=3); P.put(relics.sledge, (8.0, 2.75, 0), 1.25, padded=True); P.put(ladder, (2.6, 3.25, 0), 0., h=2.2)
    for (x, y, zz), a_, k_ in (((5.15, 4.15, .0), 2.5, dict(lean=.30)), ((8.55, 4.75, .0), -2.2, dict(lean=.26, seed=2))): P.put(relics.saw_left, (x, y, zz), a_, **k_)
    P.put(rope_coil, (8.72, 1.66, .004), -.5, r=.18, n=6, seed=9)
    P.put(rope_coil, (4.77, 2.57, .004), .43, r=.22, n=4, seed=7)
    for x,y,q in ((5.02,3.27,3),(7.82,3.52,5),(8.82,1.86,6),(4.60,1.53,9)):
        P.put(ruins.grit,(x,y,.006),q*.92,w=1.72,d=1.15,n=42,seed=q)
    P.put(rope_coil, (7.3, 2.05, .004), .4); P.put(rope_coil, (4.05, 1.35, .004), 1.4, r=.17, seed=2)
    for x, y in ((3.1, 2.0), (10.9, 3.6), (12.2, 5.8)): P.put(fittings.oil_lamp, (x, y, 0), 0.)       # the thieves' lamps
    HEAPS += [(5.0, 3.75, 1.6, .9, 7, .38, 8), (8.3, 3.9, 1.8, .9, 7, .42, 9)]
    for x, y in ((1.0, 1.0), (HW-1.0, 1.0), (HW/2-3.3, HD-1.2), (HW/2+3.3, HD-1.2)): P.put(fittings.firebowl if y > 3 else fittings.cold_brazier, (x, y, 0), 0.)
    for h_ in HEAPS: P.heap(*h_, below=1.25, way=[(a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t) for a, b in zip(way, way[1:]) for t in (0, .25, .5, .75, 1.)])
    P.zone('A', (0, 0, 0), (HW, 3.0), h); P.zone('B', (0, HD-3.6, 0), (HW, HD), h); P.zone('M', (0, 3.0, 0), (HW, HD-3.6), h)
    P.use('arrive', (HW/2, 1.6, 0), (2., 1.4), 'way in'); P.use('offer', (HW/2+2.6, HD-1.6, 0), (1.2, 1.2), 'the largest god'); P.reserve('chest', (1.2, HD-.62, 0), 0., role='chest', extent=[1.5, .85, .9])
    P.spots = [dict(id='thief-1', kind='person', at=[3.0, 1.8, 0], **{'for': 'a thief at work on a face'}), dict(id='leader', kind='person', at=[HW-2.4, HD-2.2, 0], **{'for': 'the leader of the thieves'})]
    P.info = dict(title='The hall under the pit', about='The old Argonians threw their gods in here from above until the hall was half full, and closed it. The way across is over the backs of the fallen. Thieves have come to saw the faces off.', kind='temple', by='the Argonians before the Duskfall', holder='nobody', who='nobody', dark='between the fallen', gives=[dict(kind='treasure', what='the offering chest at the feet of the largest god', new=True, at=['chest']), dict(kind='treasure', what='jade and gold in the niches', new=True, at=['niche-1'])])
    P.lights = [dict(kind='well', at=[HW/2, 4*U, h+2.2], radius=12., strength=2.3, colour=[.95, .92, .80], shadow=True, fixture='the slot the gods were thrown in by', watts=1500, size=.7)]
    P.views = {'the thieves at work': ((5.6, .8, 1.65), (10.6, 3.6, .9), 16), 'from the hall door': ((HW/2-.9, .8, 1.65), (HW/2+.2, HD, 1.3), 16), 'over the fallen': ((6.4, 5.4, 2.75), (HW/2, HD-1, 2.6), 17), 'the largest god': ((4.9, 6.7, 3.0), (HW/2, HD-1.6, 2.6), 17), 'back over the heap': ((6.5, 10.9, 1.65), (3.6, 2.0, 1.1), 17)}
    return P


def ladder(h=2.4):
    from lamp import works_ladder
    return works_ladder(h)


def step_stone(seed=1):
    """A flat stone laid over the heap for feet."""
    import random
    from lite.mesh import Mesh
    from stones import block, weather
    from stones import rot
    from stones import broken
    m = Mesh(); R = random.Random(seed*7+1); c_ = (R.uniform(-.10, .10), R.uniform(-.05, .05), .66); W_ = (R.uniform(1.25, 1.9), R.uniform(.60, .80), R.uniform(.30, .38)); A_ = rot(R.uniform(-.14, .14), R.uniform(-.03, .03), R.uniform(-.03, .03)); block(m, c_, W_, A_, .055, '', R=R, rough=.009, tone=R.uniform(.72, 1.0))
    if seed % 4 != 3:                                           # most were something before: a lintel with its signs, a panel with half a figure
        q_ = lambda x, y, z: np.array(c_)+A_ @ np.array((x*W_[0], y*W_[1], W_[2]*z+.006)); F_ = [q_(-.40, -.34, 1.), q_(.40, -.34, 1.), q_(.40, .34, 1.), q_(-.40, .34, 1.)]
        if seed % 2: v0, v1, tall = look.BAND[('glyph', 'fret')[seed % 4 // 2]]; u_ = R.random(); k_ = tall/(.68*W_[1])/4*.8*W_[0]; m.quad('XanTrim', *F_, [(u_, v0), (u_+k_, v0), (u_+k_, v1), (u_, v1)], .9)
        else: x0, y0, x1, y1 = look.PANEL[('serpent', 'tree', 'keeper', 'maze')[(seed//2) % 4]]; m.quad('XanRelief', *F_, [(x1, y0), (x1, y1), (x0, y1), (x0, y0)], .9)
    [broken(m, (R.uniform(-.7, .7), R.uniform(-.25, .25), .30+.20*(i % 2)), (R.uniform(.35, .8), R.uniform(.3, .5), .34), rot(R.uniform(0, 3), .1), R, tone=.7) for i in range(4)]
    # Spalls gather at a joint, with splinters and grains around the
    # broad flakes. Keep the smaller pieces on top of any painted panel.
    from scipy.spatial import ConvexHull
    from stones import SLAB
    dust = random.Random(317*seed+16)
    for g in dust.sample([-1, 1], dust.choice([1, 1, 2])):
        cx, cy = g*dust.uniform(.14,.35), dust.uniform(-.205,.205)
        for j in range(dust.randint(14,44)):
            size = dust.uniform(.052,.113) if j < 2 else dust.uniform(.006,.046)
            x = np.clip(dust.gauss(cx,.094),-.378,.378)
            y = np.clip(dust.gauss(cy,.104),-.29,.29)
            base = np.array(c_)+A_ @ np.array((x*W_[0], y*W_[1], W_[2]-.003))
            angle = dust.uniform(0,math.tau)
            axes = A_ @ rot(angle)
            # A flake has one snapped heel, a thin lip and a sloping face.
            outline = [(1,0),(-.2,.65),(-.76,dust.uniform(-.13,.3)),(-.3,-.4)]
            pts = [(a,b,0.) for a,b in outline]
            pts.extend(((.87,.01,.14),(-.47,.21,dust.uniform(.46,.9)),(-.24,-.28,.38)))
            pts = base+(np.array(pts)*[size,size*dust.uniform(.5,1.25),size*dust.uniform(.4,1.)]) @ axes.T
            hull_ = ConvexHull(pts)
            tint = dust.uniform(.52,1.13)
            for face, normal in zip(hull_.simplices,hull_.equations[:,:3]):
                if normal[2] < -.95: continue
                tri = pts[face]
                if np.cross(tri[1]-tri[0],tri[2]-tri[0]) @ normal < 0: tri = tri[::-1]
                m.poly(SLAB,tri,None,tint*(.67+.37*max(0,normal[2])))
    w = R.uniform(.5, .8)
    if seed % 3 < 2: block(m, (R.uniform(-.1, .1), R.choice((-1, 1))*.30, .80), (w*1.5, .16, .22), rot(R.uniform(-.1, .1), 0), .03, '', R=R, rough=.3, tone=.9)
    m.solid((0, 0, .5), (1.2, .50, 1.0)); m.steps = [(0, 0, .5, 1.2, .5, 1., 0.)]; return weather(m, damp=.1, green=.1)


def ledge():
    from street import part
    z = -B; P = part('QuarryYard', (-1.2*U, 4.95*U, 5.8*U, 6.35*U), z, scene='pit', by='the Argonians before the Duskfall', title='The quarry ledge', about='The family cooks, mends and sells picks on the ledge outside its cave, under the feet of the leaning gods.', holder='the quarry family', who="the quarryman's wife", arrival=[-1.0*U, 5.2*U, z, 0.], gives=[dict(kind='food', what='a pot on the fire', new=True, at=['light-1']), dict(kind='trade', what='picks, hammers and torches', new=True, at=['bench'])], people=[dict(who="the quarryman's wife", at='bench', side='front', does='sells')]); P.use('sell', (.6*U, 5.3*U, z), (1.2, .9), 'picks and hammers'); return P
