"""The rooms of the show, each hollowed by the kit's own calls. Every function returns a Room with what its record needs: who, gives, views, furniture."""
import math

from base import DEG, np
import border
import clay
import freewall
import goods
import kilns
import living
import stock
import rooms
import takes
import yard
from rooms import Room
from lite import craft, works
from stock import BRICK, CARVED, COIL, DUNMER, FIBRE, GLAZE, MUD, OCHRE, RED, SLIP, TROD, WOOD

R3 = lambda *p: [round(float(v), 3) for v in p]


def out(a, r): return np.array([math.cos(a*DEG)*r, math.sin(a*DEG)*r])


def pole(s, a, b, z, n=2, id='pole', skeins=(), leaf=.4):
    """A drying pole hung with bunches of what the owner gathers, of many lengths and none evenly spaced. skeins: rows of dyed yarn among them."""
    rooms.dry_pole(s, a, b, z); p, q = (rooms.wall_at(s, t*DEG, z) for t in (a, b)); B = ('BunchMat', 'BunchFern', 'BunchBush', 'BunchBeard', 'BunchReed', 'BunchMadder'); L = math.dist(p, q); g = np.random.default_rng(int(abs(a)*7+z*10)); t, i = .30, 0
    while t < L-.30:
        at = p+(q-p)*t/L; i += 1
        if skeins and i % 3 == 0: yard.skein(s.m, at, skeins[(i//3) % len(skeins)], g.uniform(.46, .74), i); t += .30+.12*g.random(); continue
        takes.lay(s.m, B[int(g.integers(4))] if g.random() < leaf else B[4+int(g.integers(2))], np.asarray(at)-[0, 0, .05*g.random()], g.uniform(0, 6.2), g.uniform(.82, 1.25)); t += g.uniform(.20, .52)


def hung(s, at, id, shadow=False):
    """A pot lamp on a cord from the roof over it: the roof is read, never guessed."""
    at = np.asarray(at, float); Z = np.arange(at[2], at[2]+4., .03); f = s.b.field(np.column_stack((np.full(len(Z), at[0]), np.full(len(Z), at[1]), Z)).astype('f4')); i = np.argmax(f > 0); s.lamps = getattr(s, 'lamps', [])+[id]; yard.pot_lamp(s, at-[0, 0, .13], Z[i]+.06 if f[i] > 0 else at[2]+1., id=id, shadow=False)


def wall_mark(s, a, z, w, h, cell, c=(0, 0), **k):
    """A stain on the wall of a round room, at an angle and a height."""
    s.b.mark(rooms.wall_at(s, a*DEG, z, c), -np.r_[out(a, 1), 0], w, h, cell, **k)


def floor_mark(s, x, y, z, w, h, cell, **k): s.b.mark((x, y, z), (0, 0, 1.), w, h, cell, deep=.12, **k)


SPOTS = {(n, q['put']['fills']): q['piece'] for n, r in goods.ROOMS.items() for q in r['things'] if q.get('piece') and 'fills' in q['put']}          # the true size of whatever fills a spot


def spot(s, id, role, a, w, d, h=1., c=(0, 0), z=0., off=.05): s.want = getattr(s, 'want', [])+([(SPOTS[s.name, id], id, a, c, z)] if (s.name, id) in SPOTS else []); return s


rooms.spot = spot


def finish_spots(s):
    """The rest of what they own goes where the wall is free."""
    G = goods.ROOMS[s.name]
    for r in s.reserves:
        if (s.name, r['id']) in SPOTS and r['role'] != 'berth': r['extent'] = [round(v, 3) for v in freewall.size(SPOTS[s.name, r['id']])]
    for w, id, a, c, z in getattr(s, 'want', []):
        if not freewall.fill(s, [(w, id)], c, z, a, near=True) and not freewall.fill(s, [(w, id)], c, z, a, near=True, off=.05, tight=.03): print(s.name, 'no room for', w, id)
    for k, rows in (G.get('extra') or {}).items():
        c, r, z, _ = s.chambers[k]; got = freewall.fill(s, [(w, f'x{k}-{i}') for i, (w, _) in enumerate(rows)], c, z, G['start'], most=r+.35)
        for i, (w, why) in enumerate(rows):
            id = f'x{k}-{i}'
            if id not in got: print(s.name, 'no room for', w, 'in', 'ABCDEFGHJ'[k]); continue
            if any(q['id'] == id for q in G['things']): continue
            kind = freewall.TABLE[w].get('kind'); G['things'].append(goods.box(id, w, 'household', G['holder'], why, fills=id) if 'chest' in w else goods.it(id, w, {'bed': 'bed', 'seat': 'seat', 'table': 'table'}.get(kind, 'store'), G['holder'], why, fills=id))
            if w in ('spice stand', 'narrow low cupboard'): G['things'].append(goods.lay(id+'-top', id, 'for sale' if 'spice' in w else 'household', G['holder'], 'full', 'bowls and pots', 'bowl', 'glazed pot', 'dye', 'dye 1'))
            if kind == 'table': G['things'].append(goods.lay(id+'-top', id, 'kitchen', G['holder'], 'some', 'a bowl, a gourd and meat', 'bowl', 'food gourd', 'frog leg raw', 'blade'))
    return s


def potter_house():
    """A potter's round house: the bed in the wall, the hearth, the window over the wheel, and a second hollow behind where the pots dry."""
    s = Room('PotterHouse', 21); rooms.chamber(s, (0, 0), 3.7, 0, 3.7, .5); rooms.chamber(s, (.3, 4.6), 2.2, 0, 2.7, .55, seed=3); rooms.gallery(s, [(.1, 2.4, 0), (.25, 4., 0)], 1.7, 2.2, 2.4, chart=False)
    rooms.frieze(s, 'steps', 1.92, (0, 0), 3.6, .7, where=lambda C, n: (C[:, 1] < 2.9) & (np.abs(np.arctan2(C[:, 1], C[:, 0])+90*DEG)*3.6 > 1.05))
    rooms.wash(s, 2.42, OCHRE, (1., .97, .92)); rooms.way_out(s, (*rooms.wall_at(s, -90*DEG, 1.)[:2], 0), -90*DEG, slot='red-clay/potter/in'); s.potter = rooms.bed(s, 172, id='berth', w=2.4, trim=RED, lamp=True); kilns.hearth(s, out(36, 3.0), (36+180)*DEG, top=3.3, r=.88)
    rooms.niche(s, 128, 1.02, .92, .86, .50, id='niche-pots', trim=RED, board=True); rooms.niche(s, -24, 1.55, .62, .55, id='niche-cups', trim=RED); rooms.niche(s, -138, 1.38, .56, .54, id='niche-charm', trim=RED); rooms.niche(s, -141, .52, .74, .60, id='niche-low'); rooms.bench(s, [out(q, 3.42) for q in (112, 120, 129, 138)], 0, .46, .62, 'bench-low'); [wall_mark(s, *q) for q in ((-62, 1.25, .62, .62, 'hands-white'), (118, 1.5, .5, .5, 'hands-red'), )]; rooms.niche(s, 60, 1.0, 1.05, .95, .46, c=(.3, 4.6), id='niche-green', board=True); rooms.niche(s, 125, .9, 1.05, 1.0, .46, c=(.3, 4.6), id='niche-dry', board=True)
    rooms.tool_shelf(s, 2, 1.50, 1.25, seed=3); rooms.window(s, -118, 1.7, .26); rooms.smoke_hole(s, (.3, .2), 3.62, .45)
    hung(s, (-.5, 4.3, 2.25), 'cool-lamp'); rooms.niche(s, 17, 1.0, .62, .56, id='niche-r1'); rooms.niche(s, 60, 1.62, .5, .46, id='niche-r2'); rooms.wheel(s, out(-56, 2.45), (180-56)*DEG)
    for id, role, a, w, d, h, *c in (('bench-spot', 'table', 0, 1.42, .90, .9), ('chest-spot', 'chest', 146, 1.27, .68, .8), ('water-spot', 'store', 62, .54, .54, 1.1), ('slip-spot', 'store', -72, .50, .50, .7), ('clay-spot', 'store', -21, .50, .50, .5), ('wood-spot', 'store', 14, .68, .46, .5), ('basket-spot', 'store', -118, .56, .56, .5), ('mat-spot', 'berth', -148, 2.05, .88, .9), ('oil-spot', 'store', 112, .54, .54, 1.1), ('shelf-spot', 'store', 160, .98, .56, 1.65, (.3, 4.6)), ('jars-spot', 'store', 24, .9, .7, 1.2, (.3, 4.6)), ('urn-spot', 'store', 92, .74, .74, 1.1, (.3, 4.6))): rooms.spot(s, id, role, a, w, d, h, *c)
    s.hold('table-spot', 'table', (-.55, .55), 0, (.95, .88, .9), built=False); pole(s, 158, 22, 2.75); s.views = {'in': ((-.2, -3.1, 1.6), (.4, 2.2, 1.65), 14), 'back': ((-.1, 2.3, 1.7), (-.4, -3., 1.2), 15), 'hearth': ((-2.0, -1.2, 1.6), (2.4, 1.6, 1.2), 18), 'store': ((-.1, 1.6, 1.65), (.5, 6., 1.1), 16)}; s.age = dict(damp=.65, high=.42, stain=.6, mottle=.18); rooms.herb_rail(s, 76, 1.62, .8, (0, 0), 4, 1); s.tris = 21000
    [living.lay_mat(s, l_, w_, (x_, y_, 0.), a_, n_) for x_, y_, a_, l_, w_, n_ in ((.62, -.85, .22, 1.9, .95, 3), (-1.28, -.95, -.30, 1.8, .95, 5))]; q_ = out(131, 3.30); s.fit.add(living.folded(('red', 'brown', 'yellow'), .42, .34, 3), (*q_, .462), 131*DEG-math.pi/2); q_ = out(121, 3.28); s.fit.add(living.throw(.5, .42, .34, 'yellow', 4), (*out(121, 3.10), .462), 121*DEG-math.pi/2); s.fit.add(living.cushion(.42, .32, .15, 'brown', 2), (*out(115, 3.34), .475), 115*DEG)
    [living.stock(s, k_, t_, n_) for k_, t_, n_ in (('niche-pots', .42, 1), ('niche-cups', .32, 2), ('niche-low', .40, 4), ('niche-green', .40, 5), ('niche-dry', .42, 6), ('niche-r1', .36, 7), ('niche-r2', .30, 8))]; living.stand(s, living.bucket(.15, .28, 2), 'slip-bucket', (.62, -2.2, 0), .4, .34); living.litter(s, (1.3, -1.6), 1.3, 0, 60, 3); living.litter(s, (1.4, .9), .9, 0, 40, 4, ('straw', 'crumb')); return s


def _belt(C):
    """How high the ash ran to glass on a kiln's wall: to the waist, higher by the draught, over floors that climb the hill."""
    f = np.interp(C[:, 1], (2., 2.9, 7.1, 8.2, 12.4, 13.4), (0, 1., 1., 2., 2., 3.)); return f+1.35+.30*np.sin(C[:, 0]*3.1+C[:, 1]*2.3)+.13*np.sin(C[:, 0]*7.7-C[:, 1]*8.9)+.08*np.sin(C[:, 0]*19+C[:, 1]*23)


def _scorch(P):
    """Over the glass the wall is black, then orange, then grey and plum at the crown."""
    h = np.clip((P[:, 2]-_belt(P))/1.7, -.6, 1.); hill = (P[:, 0] < 3.2) & (P[:, 1] > -2.7) & (P[:, 1] < 18.7); a_ = np.arctan2(P[:, 0], (P[:, 1]+2.6) % 5.2-2.6); run = np.maximum(0, .5*np.sin(a_*23+P[:, 1])+.5*np.sin(a_*41+2)+.35*np.sin(a_*67))**1.5; h = h-.16*run*(h > -.5)          # dark runs where the ash turned to glass and dripped
    K = np.array([(.17, .145, .115), (.70, .60, .52), (1., .94, .88), (.72, .64, .70)]); q = np.clip(h+.22, 0, 1); C = np.stack([np.interp(q, (0, .25, .55, 1.), K[:, i]) for i in range(3)], -1); return np.where(hill[:, None], C, np.array([.86, .80, .76]))


def kiln():
    """The kiln from inside: four chambers up a hill, each hotter-stained than the last; then the old diggings that somebody broke into, the warm egg pits and the root pool."""
    s = Room('Kiln', 31, wall=COIL, uneven=(.07, 1.4)); s.tint = lambda P, N: _scorch(P); s.age = dict(damp=.92, high=.80, stain=.55, mottle=.2); C = [((0, 0), 2.1, 0., 3.0), ((0, 5.0), 2.25, 1.0, 3.2), ((0, 10.2), 2.35, 2.0, 3.3), ((0, 15.6), 2.45, 3.0, 3.5)]
    for i, (c, r, z, h) in enumerate(C): rooms.chamber(s, c, r, z, h, .45, seed=i); s.soot.append((*c, z+h-1.0, 1.3)); i < 3 and s.soot.append((c[0], c[1]+r+.1, z+2.6, .9))
    for (a, _, z0, _), (b, _, z1, _) in zip(C, C[1:]): rooms.gallery(s, [(a[0], a[1]+1.5, z0), (a[0], a[1]+1.9, z0), (b[0], b[1]-1.75, z1), (b[0], b[1]-1.4, z1)], 1.4, 2.25, 2.6, steps=False, chart=False); rooms.earth.steps(s.m, np.array([(a[0], a[1]+1.85, z0), (b[0], b[1]-1.75, z1)], float), 1.36, TROD, .9, s.g, logs=True)
    rooms.way_out(s, (*rooms.wall_at(s, -28*DEG, 1.8, (0, 5.))[:2], 1.), -28*DEG, 1.3, 2.05, leaf='LeafLow', slot='red-clay/kiln/in')
    q_ = rooms.wall_at(s, -64*DEG, 2.3, (0, 10.2)); e_ = np.r_[out(-64, 1), 0]; q_ = np.r_[q_[:2], 2.04]; s.b.dig(clay.door(q_+e_*.3, (-64-90)*DEG, .56, .50, 1.1), k=.06); __import__('houses').rim(s.framed(-e_), q_-e_*.02, (-64+180)*DEG, .64, .55, .06, RED, .55, True, 4); s.fire('coals', (*(q_+e_*.25)[:2], 2.08), .5, light_at=[round(float(t_), 3) for t_ in q_-e_*.45+[0, 0, .35]], id='stoke-hole'); s.soot.append((*q_[:2], 2.7, .6))
    s.b.dig(clay.door((0, -2.0, .02), 0, 1.1, 1.0, 1.6), k=.08); s.fire('coals', (0, -1.95, .07), .9, light_at=[0, -1.2, .7], id='firebox')
    for i, (c, r, z, h) in enumerate(C):          # vents, and shelves of pots in the two upper chambers
        if i != 1: rooms.smoke_hole(s, (c[0]+.3, c[1]+.2), z+h-.1, .26, strength=.55)
    rooms.bench(s, [(-1.75, 9.3), (-1.95, 10.2), (-1.75, 11.2)], 2., .42, .5, 'saggar'); [(takes.stand(s.m, yard.kiln_shelf(l, b, .44, sd, 1.), (x, y, z), a*DEG), s.hold(f'ware-{sd}', 'store', (x, y), a*DEG, (l+.05, .5, 1.3), z)) for x, y, z, a, l, b, sd in ((-1.62, 15.2, 3., 90, 1.5, 3, 5), (1.72, 15.4, 3., -90, 1.3, 3, 6), (.92, 11.72, 2., -30, .95, 3, 7), (1.86, 9.35, 2., -106, 1.05, 3, 9), (-1.62, 4.6, 1., 90, 1.3, 2, 8))]; [s.b.mark(*q) for q in ()]; rooms.bench(s, [(1.55, 16.9), (.7, 17.55), (-.4, 17.6)], 3., .42, .5, 'top-shelf')
    D = [(2.0, 10.4, 2.0), (4.4, 10.6, 1.7), (7.4, 9.2, .5), (8.8, 6.2, -.8), (8.4, 2.6, -2.2), (7.6, .6, -2.8)]; rooms.gallery(s, D, 1.8, 2.25); s.soot.append((2.3, 10.4, 4.1, 1.2)); rooms.stopping(s, (3.3, 10.5), 5*DEG, 2.0, 2.4, 1.85, (.15, .55), 4); rooms.props(s, D[1:], 2.3)
    s.m.add(yard.shards(.42, .10, 16, 5), (1.35, 11.3, 2.0)); s.m.add(yard.sherds(1.5, 110, 5), (.2, 10.4, 2.0)); s.m.add(yard.shards(.45, .14, 20, 6), (.9, 13.9, 3.0)); s.m.add(yard.sherds(1.4, 60, 6), (0., 15.4, 3.0)); s.m.add(yard.sherds(1.3, 50, 7), (0., 5.1, 1.0)); [takes.pot(s.m, (x_, y_, 2.02), r_, h_, False, i_) for i_, (x_, y_, r_, h_) in enumerate(((-1.45, 11.75, .15, .26), (-1.15, 11.95, .11, .16), (-.85, 12.1, .13, .3)))]
    rooms.chamber(s, (7.2, -2.4), 2.9, -2.8, 3.1, .5, seed=9); rooms.gallery(s, [(9.4, -3.6, -2.8), (12.4, -4.6, -3.4), (14.6, -4.4, -3.6)], 1.7, 2.15); rooms.props(s, [(9.8, -3.8, -2.85), (12.4, -4.6, -3.4), (14.0, -4.5, -3.55)], 1.9)
    rooms.chamber(s, (17., -3.8), 3.0, -3.6, 3.1, .5, seed=10); rooms.egg_pit(s, (17.6, -4.7), -3.6, .95, seed=2); rooms.egg_pit(s, (15.6, -5.3), -3.6, .55, seed=3)
    rooms.gallery(s, [(17.2, -1.4, -3.6), (17.4, 1.4, -4.3), (16.2, 4.2, -5.0)], 1.7, 2.2); c = (15.2, 7.6); rooms.chamber(s, c, 4.0, -5.0, 4.4, .45, seed=12); s.b.flat(clay.blob((c[0]-.4, c[1]+1.1, -5.0), (2.5, 2.1, 1.1)), k=.12); s.m.poly('dye', [(c[0]-.4+2.45*math.cos(q), c[1]+1.1+2.05*math.sin(q), -5.16) for q in np.linspace(0, math.tau, 25)[:-1]], None, (.92, .34, .04)); s.keep = [freewall.Point(c[0]-.4, c[1]+1.1).buffer(2.5)]
    for L, r in (([(19.0, 11.2, -.4), (17.0, 9.9, -2.4), (16.0, 9.4, -3.4), (15.2, 8.9, -5.2)], .5), ([(11.0, 10.6, -.6), (12.6, 9.4, -2.8), (13.4, 9.0, -4.2), (14.2, 8.8, -5.6)], .42), ([(14.2, 12.6, -.4), (14.5, 10.8, -2.6), (14.7, 10.0, -4.), (14.8, 9.2, -5.6)], .36), ([(19.8, 5.6, -1.6), (17.9, 6.9, -3.6), (17.2, 7.6, -4.8), (16.4, 8.2, -5.6)], .3)):
        l_ = np.array(L, float); q_ = np.concatenate([l_[0]+(l_[1]-l_[0])*t_[:, None] if n_ == 0 else l_[n_]+(l_[n_+1]-l_[n_])*t_[:, None] for n_ in range(len(l_)-1) for t_ in (np.linspace(0, 1, 40),)]); f_ = s.b.field(q_.astype('f4')); e_ = q_[int(np.argmax(f_ < 0))]; s.b.put(clay.blob(e_, (r*2.3, r*2.3, r*1.9)), k=.4)          # the clay is heaved up where it comes through
        yard.root(s, [*L, tuple(np.array(L[-1])+[.05, 0, -1.])], r, r*.45)
    s.lights += [dict(kind='glow', id='sap', at=R3(c[0]-.4, c[1]+1.1, -4.6), radius=6., strength=1.3, colour=[1., .56, .16], shadow=False, fixture='the pool of sap'), dict(kind='glow', id='warm-wall', at=R3(18.6, -4.9, -2.6), radius=3.2, strength=.5, colour=[1., .45, .2], shadow=False, fixture='the back of the kiln, warm through')]
    rooms.niche(s, 200, -1.9, .7, .6, .4, c=(7.2, -2.4), id='niche-lamp'); s.fire('candle', (*(np.array([7.2, -2.4])+out(200, 3.05)), -1.82), id='lamp-1'); rooms.niche(s, 20, -2.6, .7, .6, .4, c=(17., -3.8), id='niche-lamp-2'); s.fire('candle', (*(np.array([17., -3.8])+out(20, 3.1)), -2.52), id='lamp-2'); hung(s, (8.75, 6.1, 1.0), 'lamp-3', True); hung(s, (-.1, 10.7, 4.35), 'lamp-4', False); hung(s, (-1.3, 5.9, 3.0), 'lamp-5', False); hung(s, (.5, 15.9, 5.3), 'lamp-6', False)
    for id, role, a, w, d, h, c, z in (('stack-1', 'store', 150, .9, .7, 1.2, (0, 15.6), 3.), ('stack-2', 'store', 30, .9, .7, 1.2, (0, 15.6), 3.), ('fuel', 'store', 200, 1.2, .5, .7, (0, 0), 0.), ('watch', 'seat', 20, .45, .47, .5, (0, 0), 0.), ('ware-rack', 'store', 180, .98, .56, 1.65, (0, 5.), 1.), ('chest-spot', 'chest', -90, 1.27, .68, .8, (7.2, -2.4), -2.8), ('basket-spot', 'store', 165, .5, .5, .5, (7.2, -2.4), -2.8), ('egg-jar', 'store', 60, .5, .5, .7, (17., -3.8), -3.6), ('sap-urn', 'store', 195, .74, .74, 1.1, (15.2, 7.6), -5.)): rooms.spot(s, id, role, a, w, d, h, c, z)
    s.hold('kneel', 'floor', (16.4, 5.3), 40*DEG, (2., 1.02, .1), -5., built=False); s.views = {'fire': ((.4, 4.2, 2.6), (0, -2., .7), 17), 'up': ((-.7, 3.6, 2.7), (.2, 10.2, 3.3), 17), 'break': ((-1.6, 9.0, 3.7), (3.6, 10.8, 3.), 17), 'dig': ((5.6, 10.2, 2.9), (8.9, 6.4, .4), 16), 'room': ((7.6, .4, -1.1), (7.2, -5., -2.), 15), 'eggs': ((14.9, -3.6, -1.9), (18., -4.6, -3.), 16), 'pool': ((16.7, 4.0, -3.3), (14.8, 9., -4.3), 15)}; s.tris = 42000; s.ambient = .5; return s


def shop():
    """The dyers' shop, dug back into the hill: a counter of clay across it, shelves of ingredients let into the wall, a sleeping place behind."""
    s = Room('DyeShop', 41, wall=OCHRE); rooms.chamber(s, (0, 0), 3.3, 0, 3.1, .55); rooms.chamber(s, (-.4, 4.0), 2.6, 0, 2.8, .55, seed=4); rooms.wash(s, 2.2, SLIP, (1., .93, .86), r=8.); rooms.frieze(s, 'water', 1.70, (0, 0), 3.2, .7, where=lambda C, n: (C[:, 1] < 2.) & (np.abs(np.arctan2(C[:, 1], C[:, 0])+90*DEG)*3.3 > 1.1))
    rooms.way_out(s, (*rooms.wall_at(s, -90*DEG, 1.)[:2], 0), -90*DEG, slot='red-clay/shop/in'); s.window = None; g_ = np.random.default_rng(4); [wall_mark(s, *q) for q in ((-162, .92, .8, .8, 'splash-blue'), (-140, .60, .62, .62, 'hands-red'), (-50, .55, .6, .6, 'hands-blue'), (22, 1.0, .75, .75, 'splash-yellow'), (-118, 1.0, .55, .55, 'hands-red'), (-66, 1.05, .55, .55, 'hands-white'), (-150, 1.35, 1.0, 1.0, 'run-blue'), (-128, 1.1, .7, .7, 'splash-red'), (-40, 1.0, .9, .9, 'run-red'), (30, .75, .6, .6, 'splash-blue'), (12, 1.35, .8, .8, 'run-red'), (150, 1.2, .9, .9, 'splash-red'), (160, .7, .6, .6, 'hands-red'), (133, .8, .7, .7, 'run-blue'), (52, .9, .5, .5, 'hands-red'))]; s.age = dict(damp=.55, high=.4, stain=.75, mottle=.2); rooms.herb_rail(s, 124, 1.62, 1.0, (-.4, 4.0), 6, 3); s.b.rules.insert(0, (lambda C, n: (np.abs(C[:, 0]+.15)+.25*np.sin(C[:, 2]*11)*.4 < .30+.07*np.sin(C[:, 2]*23+1)) & (np.abs(C[:, 2]-.42) < .17+.05*np.sin(C[:, 0]*17)) & (C[:, 1] < .62) & (C[:, 1] > .0), RED, (.62, .52, .48)));del g_; s.b.put(clay.drum((2.15, -1.0), .56, -.3, .22, .1, .06, soft=.1), k=.08); s.b.dig(clay.drum((2.15, -1.0), .40, .02, .6, -.05, 0., soft=.05), k=.04); living.turned(s.m, OCHRE, living.loft([(.66, -.03), (.64, .10), (.58, .21), (.50, .245), (.44, .21), (.41, .10), (.40, .02)], 3), np.linspace(.75, 1.1, 19)[:, None]*np.array([1., .82, .74])*np.r_[np.ones(11), np.linspace(.9, .45, 8)][:, None], 34, (2.15, -1.0, 0), lump=.030, seed=6, tile=2.); A_ = np.linspace(0, math.tau, 33); R_ = (0., .18, .30, .37, .415); s.m.grid('dye', np.array([[(2.15+r_*math.cos(q), -1.0+r_*math.sin(q), .155+.004*math.sin(q*5+r_*30)*(r_ > .3)) for q in A_] for r_ in R_]), np.array([[(r_*math.cos(q)*2, r_*math.sin(q)*2) for q in A_] for r_ in R_]), np.array([(.17, .018, .022), (.19, .02, .024), (.24, .03, .03), (.42, .10, .085), (.30, .05, .045)])[:, None]*np.ones((5, 33, 1)), True, flip=True); s.m.solid((2.15, -1.0, .1), (1.0, 1.0, .22), 0); s.hold('vat', 'store', (2.15, -1.0), 0, (1.12, 1.12, .25)); s.b.mark((.35, .32, .55), (0, -1, 0), .42, .42, 'splash-blue'); s.b.mark((-.62, .34, .60), (0, -1, 0), .62, .62, 'run-blue'); s.b.mark((.66, .36, .60), (0, -1, 0), .62, .62, 'splash-yellow'); s.b.mark((-1.1, .42, .62), (0, -1, 0), .5, .5, 'splash-red'); s.b.mark((-.9, .42, .5), (0, -1, 0), .5, .5, 'hands-red'); rooms.shells(s, [(-1.35, .70), (-.4, .55), (.75, .66)], .12, .30, (0, -1), 16, 3, .26)
    rooms.bench(s, [(-1.35, .70), (-.4, .55), (.75, .66)], 0, .92, .56, 'counter', face=(0, -2)); s.keep = [freewall.Polygon([(-1.9, .2), (1.4, .2), (1.4, 2.7), (-1.9, 2.7)])]; rooms.bed(s, 172, (-.4, 4.0), id='berth'); kilns.hearth(s, np.array([-.4, 4.0])+out(48, 2.0), (48+180)*DEG, top=2.6, r=.74, high=1.35, pot=True)
    for a, z, w, h, n in ((-28, .95, 1.05, 1.0, 'niche-a'), (4, .95, 1.05, 1.0, 'niche-b'), (-152, .95, 1.05, 1.0, 'niche-c'), (176, .95, 1.05, 1.0, 'niche-d')): rooms.niche(s, a, z, w, h, .46, id=n, board=True, trim=OCHRE)
    rooms.niche(s, 100, 1.0, .7, .66, .4, (-.4, 4.0), id='niche-e'); rooms.niche(s, 41, 1.12, .58, .58, .36, id='niche-f', trim=OCHRE); rooms.niche(s, 143, 1.12, .58, .58, .36, id='niche-g', trim=OCHRE); rooms.smoke_hole(s, (0, -.3), 3.02, .42); rooms.window(s, -58, 1.62, .28); rooms.window(s, -122, 1.62, .28); hung(s, (1.0, 1.6, 2.05), 'lamp', True)
    pole(s, 150, 30, 2.4, 3, skeins=('red', 'yellow', 'red', 'brown'))
    for id, role, a, w, d, h, *c in (('table-spot', 'table', -90-30, .95, .88, .9), ('dye-1', 'store', -76+4, .5, .5, .7), ('dye-2', 'store', -108, .54, .54, 1.1), ('chest-spot', 'chest', 200, 1.0, .6, .8, (-.4, 4.0)), ('board-spot', 'table', 100, .5, .5, .8, (-.4, 4.0)), ('sack-spot', 'store', 8, .6, .6, .8, (-.4, 4.0)), ('jar-spot', 'store', 125, .54, .54, 1.1, (-.4, 4.0))): rooms.spot(s, id, role, a, w, d, h, *c)
    s.hold('stool-spot', 'seat', (-.3, 1.35), 180*DEG, (.45, .47, .5), built=False)
    s.views = {'in': ((.1, -2.8, 1.7), (-.2, 2.4, 1.3), 15), 'back': ((-.8, 2.3, 1.7), (.6, -2.6, 1.2), 15), 'behind': ((.9, 2.2, 1.7), (-1.6, 5.4, .9), 16)}; s.tris = 17000; s.ambient = .6
    [living.lay_mat(s, l_, w_, (x_, y_, 0.), a_, n_) for x_, y_, a_, l_, w_, n_ in ((.15, -1.25, 1.52, 2.0, .95, 7), (-1.55, -1.2, .12, 1.9, .9, 8))]; L_ = np.array([(-1.35, .70), (-.4, .55), (.75, .66)]); t_ = np.linspace(-1.42, .86, 10); [takes.lay(s.m, k_, (x_, float(np.interp(x_, L_[:, 0], L_[:, 1]))+dy_, .925), i_*1.3, q_) for i_, (x_, k_, dy_, q_) in enumerate(zip(t_, ('Jug', 'DyeRed', 'BowlPlain', 'DyeYellow', 'PotPlain', 'DyeBlue', 'Gourd', 'DyeRed', 'JarGreen', 'DyeYellow'), (.06, -.05, .06, -.04, .08, -.06, .07, -.05, .06, -.03), (1., 1.05, .8, 1., .8, 1.1, .9, .9, 1., 1.05)))]
    [living.stock(s, k_, t_, n_) for k_, t_, n_ in (('niche-a', .44, 11), ('niche-b', .44, 12), ('niche-c', .44, 13), ('niche-d', .44, 14), ('niche-f', .34, 15), ('niche-g', .34, 16))]; living.stand(s, living.basket(.25, .30, False, 3, 'roots'), 'root-basket', (.52, .14, 0), .3, .54); s.fit.add(living.basket(.20, .22, False, 4, 'madder'), (-.95, .46, .93), 1.1); [floor_mark(s, *q) for q in ((1.45, -.75, 0, .9, .9, 'splash-red'), (1.9, -1.65, 0, .8, .8, 'splash-blue'), (.9, -.2, 0, .6, .6, 'splash-yellow'), (-.5, -.1, 0, .7, .7, 'splash-red'))]; living.litter(s, (.6, -.6), 1.6, 0, 60, 5); return s


def wall_room():
    """A guest's room in the great wall: long and curved, a window to the lake at each bay, its oven warm from the cook's side."""
    s = Room('WallRoom', 51, uneven=(.04, 1.6)); A = np.linspace(-32, 32, 7)*DEG; R = 13.; mid = [(R*math.sin(a), R*math.cos(a)-R, 0) for a in A]; rooms.gallery(s, mid, 3.8, 2.95, 3.4); s.ways[-1] = (s.ways[-1][0], 3.8, 2.95); L = np.array(mid); rooms.chamber(s, L[0][:2], 1.75, 0, 2.9, .6, chart=False); rooms.chamber(s, L[-1][:2], 1.75, 0, 2.9, .6, chart=False)
    rooms.level(s, clay.Shape(lambda P: np.maximum(np.maximum(P[:, 2], -1.-P[:, 2]), clay._line(L, P)[0]-2.4), (*(L.min(0)[:2]-2.4), -1), (*(L.max(0)[:2]+2.4), 0)), 0.); g = clay.Round((0, -R), R, 1.7, 2.7, 2.4); s.b.band(g, 1.98, .5, rooms.BANDS['steps'], rooms.BAND, where=lambda C, n: (C[:, 1] < -.3) | (C[:, 0] < -1.) | (C[:, 0] > 1.)); s.b.rule(lambda C, n: (C[:, 2] < .46+.03*np.sin(C[:, 0]*4)) & (n[:, 2] < .6), RED, (.72, .66, .64))
    rooms.way_out(s, (*rooms.wall_at(s, 90*DEG, 1., (0, 0))[:2], 0), 90*DEG, slot='red-clay/wall/in', trim=RED)
    for i, x in enumerate((-5.2, -2.6, .10, 5.35)): c = (x, -.5*x*x/R-.0); q_ = rooms.tall_window(s, -90-math.degrees(x/R), .78, .80, .98, c, strength=.75); o_ = out(-90-math.degrees(x/R), 1); takes.lay(s.m, ('Jug', 'PotPlain', 'JarGreen', 'PotTall')[i], (*(q_[:2]+o_*.20+np.array([-o_[1], o_[0]])*.18), .785), i*2., .95)
    rooms.bed(s, 90+20, (-4.4, -.8), id='berth', w=2.3, trim=RED, lamp=True); rooms.bench(s, [(1.15, 1.74), (1.75, 1.68), (2.45, 1.57)], 0, .46, .56, 'sill-bench', seat=True, face=(1.7, 0)); [rooms.bed(s, -90-math.degrees(x_/R), (x_, -.5*x_*x_/R), id=n_, w=2.42, h=1.50, deep=1.0, high=.44, trim=RED, lamp=True) for x_, n_ in ((2.95, 'berth-2'),)]; rooms.bed(s, 180+30, tuple(L[0][:2]), id='berth-2', w=2.2, small=False) if False else None; c = tuple(L[-1][:2]); kilns.hearth(s, np.array(c)+out(12, 1.05), (12+180)*DEG, top=2.7, r=.74, high=1.35, pot=True)
    for x, n in ((-1.9, 'niche-a'), (2.2, 'niche-b'), (4.2, 'niche-c')): rooms.niche(s, 90-math.degrees(x/R), 1.0, .8, .66, .42, (x, -.5*x*x/R), id=n, trim=RED)
    q_ = rooms.wall_at(s, (90-math.degrees(3.18/R))*DEG, 1.60, (3.18, -.5*3.18**2/R)); yard.pegs(s.fit, (*q_[:2], 1.60), -np.r_[out(90-math.degrees(3.18/R), 1), 0], 1.05, 4); yard.bedding(s.fit, (1.72, 1.70, .462), math.pi-.10, 1.0, .46, 4); rooms.herb_rail(s, 90-math.degrees(5.55/R), 1.62, .9, (5.55, -.5*5.55**2/R), 5, 2)
    for id, role, a, w, d, h, *c2 in (('table-spot', 'table', 90-14, 1.42, .9, .9, (3.2, -.5)), ('chest-spot', 'chest', 160, 1.0, .62, .8, tuple(L[0][:2])), ('mat-spot', 'berth', -90+12, 2.05, .88, .9, (-2.9, -.35)), ('jar-1', 'store', 62, .54, .54, 1.1, (4.9, -.95)), ('jar-2', 'store', -60, .54, .54, 1.1, c), ('bas', 'store', 215, .56, .56, .6, tuple(L[0][:2])), ('shelf-spot', 'store', 128, .98, .56, 1.65, tuple(L[0][:2])), ('wood-spot', 'store', -100, .68, .46, .5, (4.6, -.8))): rooms.spot(s, id, role, a, w, d, h, *c2)
    [s.b.mark((x, y, z), (0, sg, 0), w, h, k) for x, y, z, sg, w, h, k in ((-1.2, 1.75, 1.2, -1, .6, .6, 'hands-red'), )]; pass; hung(s, (-3.9, -.6, 2.0), 'lamp', False); s.views = {'in': ((-.1, 1.2, 1.7), (3.6, -1.2, 1.1), 14), 'west': ((.6, .8, 1.7), (-5.4, -1.4, 1.1), 14), 'east': ((-3.2, -.6, 1.7), (6, -1.5, 1.1), 16)}; s.age = dict(damp=.6, high=.45, stain=.6, mottle=.18); s.tris = 17500; s.ambient = .6
    [living.lay_mat(s, l_, w_, (x_, y_, 0.), a_, n_) for x_, y_, a_, l_, w_, n_ in ((1.15, .28, 1.62, 2.1, .9, 9), (4.5, -.72, 1.35, 1.9, .9, 10))]; living.stand(s, living.plaster_board(3), 'float-board', (.15, -.92, 0), .35, .9, .6); living.stand(s, living.bucket(.16, .30, 6), 'clay-bucket', (.98, -1.12, 0), .8, .36); living.stand(s, living.basket(.24, .46, True, 7), 'cloth-basket', (-1.30, 1.42, 0), .8, .54); [living.stock(s, k_, .38, n_) for k_, n_ in (('niche-a', 21), ('niche-c', 23))]; q_ = np.array([2.95, -.5*2.95**2/R]); o_ = out(-90-math.degrees(2.95/R), 1); v_ = np.array([-o_[1], o_[0]]); w_ = rooms.wall_at(s, (-90-math.degrees(2.95/R))*DEG, .8, q_)[:2]; s.fit.add(living.throw(.62, .42, .34, 'red', 6), (*(w_+o_*.02+v_*.35), .452), math.atan2(o_[1], o_[0])-math.pi/2); living.litter(s, (.3, -.6), 1.0, 0, 50, 6, ('crumb', 'straw')); living.litter(s, (4., -.4), 2., 0, 40, 7); return s


def buried_street():
    """The first street of the village, under the wall that was built on it: house fronts that still stand upright, their doors sunk in silt, cold ovens inside, and the seed store at its end."""
    s = Room('BuriedStreet', 52, uneven=(.05, 1.6)); s.tint = (.66, .60, .58); L = [(0, 0, 0), (0, 4.5, 0), (1.2, 9.5, -.1), (3.6, 14., -.2), (7., 17.6, -.3)]; rooms.gallery(s, [(0, -6.6, 2.2), (0, -4.7, 2.2), (0, -1.3, .0), (0, .2, 0)], 1.6, 2.4); rooms.earth.steps(s.m, np.array([(0, -1.2, 0), (0, -4.7, 2.2)], float), 1.36, TROD, .9, s.g, logs=True); rooms.gallery(s, L, 4.3, 4.1, 3.6); s.ways[-1] = (s.ways[-1][0], 2.6, 3.3)
    rooms.way_out(s, (0, -6.3, 2.2), -90*DEG, 1.3, 2.05, leaf='LeafLow', slot='red-clay/street/in', deep=.7)
    F = (((-2.15, 4.9), (-2.15, .6), (1, 0), OCHRE, RED, 1.35, ((3.25, .05),), ((1.7, 1.55, .19),)), ((2.15, 1.0), (2.15, 3.6), (-1, 0), OCHRE, RED, 1.05, (), ((1.3, 1.6, .20),)), ((-2.15, 6.85), (-2.18, 4.98), (1, 0), SLIP, RED, 1.5, ((.95, .1),), ((.28, 1.55, .15),)), ((2.2, 3.7), (2.3, 6.9), (-1, 0), SLIP, RED, 1.65, ((1.3, .05),), ((2.55, 1.35, .17), (.35, 2.05, .15))), ((-1.0, 10.2), (-2.05, 6.9), (1, -.32), OCHRE, RED, 1.2, ((1.75, .25),), ((.6, 1.5, .2), (2.9, 1.5, .18))), ((2.75, 7.4), (3.6, 10.4), (-1, .28), SLIP, OCHRE, 1.3, (), ((.8, 1.5, .2), (2.2, 1.45, .2))), ((4.0, 10.6), (5.75, 13.4), (-.85, .53), SLIP, RED, 1.55, ((1.6, .25),), ((.5, 1.45, .17), (2.75, 1.5, .18))))
    for i, (a, b, o_, up, low, line, D, W) in enumerate(F): rooms.street_front(s, a, b, o_, -.02*i, .10+.10*(i % 2), up, low, line, D, W, seed=i*7)
    for i, (x, y, z, sg, r) in enumerate(((0, 2.4, 0, -1, 1.7), (.1, 5.0, 0, 1, 2.0), (1.0, 8.6, -.05, -1, 1.9), (2.6, 12.0, -.15, 1, 2.0))):
        c = (x+sg*(2.15+r+.55), y+.2*sg-(.75 if i == 0 else 0)); rooms.chamber(s, c, r, z, 2.5, .55, seed=20+i); w = np.array([x+sg*2.1, c[1]]); s.b.dig(clay.door((*(w+[sg*.55, 0]), z), 90*DEG, 1.12, 1.98, 2.2), k=.06); s.ways.append((np.array([(x, c[1], z), (*c, z)], float), 1.1, 2.))
        if i in (1, 2, 3): rooms.apart(s, lambda b, c=c, z=z, sg=sg, r=r: kilns.oven(b, np.array(c)+out((20 if sg > 0 else 160), r-.66), z, (200 if sg > 0 else -20)*DEG, .6, .7, lit=False), 3000, .05, i+3); yard.sunk_jar(s, (c[0]-(.9 if i == 2 else sg*.2), c[1]+r*.62, z+.10), 1.2, i*2.1, .55, .2, 'ware1' if i % 2 else 'ware0'); [takes.pot(s.m, (c[0]+x_, c[1]+y_, z+.01), r_, h_, False, i*7+n_) for n_, (x_, y_, r_, h_) in enumerate(((-.5*sg, -.55, .13, .24), (-.75*sg, -.3, .11, .16), (.2*sg, -.9, .12, .12)))]; s.m.add(yard.shards(.42, .10, 18, i+30), (c[0]-.25*sg, c[1]-.95, z)); rooms.silt(s, [(c[0]-.6, c[1]-r*.8), (c[0]+.7, c[1]-r*.75)], (0, 1), z, .34, .6, i+40); rooms.niche(s, 90 if sg > 0 else 60, z+1.0, .7, .6, .38, c, id=f'niche-{i}')
    for i, (q, o_, h) in enumerate((([(-1.75, -.5), (-1.75, .35)], (1, 0), .7), ([(-1.8, 3.0), (-1.6, 6.6)], (1, 0), .62), ([(1.85, .6), (1.9, 3.7)], (-1, 0), .75), ([(2.0, 6.2), (3.2, 10.6)], (-1, .3), .6), ([(-1.5, 7.2), (-1.35, 7.4)], (1, -.3), .5), ([(-.5, 9.6), (1.6, 13.8)], (1, -.3), .8), ([(4.8, 13.6), (6.0, 15.2)], (-.8, .6), .7))): rooms.silt(s, q, o_, -.02*i, h, .8, i)
    s.b.rules.insert(0, (lambda C, n: (n[:, 2] > .30) & (C[:, 2] < .95), TROD, 1.)); [s.b.rules.insert(0, (lambda C, n, x_=x_, y_=y_, w_=w_: (np.hypot(C[:, 0]-x_, C[:, 1]-y_) < w_*.52*(1+.22*np.sin(np.arctan2(C[:, 1]-y_, C[:, 0]-x_)*5)+.10*np.sin(np.arctan2(C[:, 1]-y_, C[:, 0]-x_)*11))) & (n[:, 2] < -.2) & (C[:, 2] > 2.4), 'RcCoats', (.42, .38, .36))) for x_, y_, w_ in ((.3, 3.6, 1.7), (2.0, 9.2, 1.5), (-.3, 7.4, 1.2))]; [yard.lath(s, *q) for q in ((.3, 3.6, 1.7, 1.2, .1, 4.2, 1), (2.0, 9.2, 1.5, 1.4, .5, 4.2, 2), (-.3, 7.4, 1.2, 1.1, -.2, 4.2, 3))]; s.m.add(yard.sherds(1.0, 60, 8), (-.4, 5.6, .03)); s.m.add(yard.shards(.36, .08, 14, 8), (-1.05, 6.5, .06)); rooms.stopping(s, (6.2, 16.8), 46*DEG, 4.4, 4.2, -.28, (-.2, .35), 6, 1.2); c = (9.4, 20.0); rooms.chamber(s, c, 3.1, -.3, 3.4, .5, seed=30); s.ways.append((np.array([(7., 17.6, -.3), (*c, -.3)], float), 2.2, 2.4))
    for i, (a, w, d) in enumerate(((-10, 1.25, 1.25), (30, 1.25, 1.25), (70, .8, .8), (105, 1.25, 1.25), (150, .8, .8))): rooms.spot(s, f'seed-{i+1}', 'store', a, w, d, 1.5, c, -.3)
    rooms.spot(s, 'chest-spot', 'chest', -60, 1.1, .66, .8, (7.3, 12.4), -.15); rooms.spot(s, 'table-spot', 'table', 180, .95, .88, .9, (-4.4, 1.45), 0.); rooms.spot(s, 'loom-spot', 'store', 100, .45, .45, .5, (-3.6, 8.4), -.05)
    for a, b, r in (((-3.2, 4.2, 3.62), (3.2, 5.6, 3.40), .10), ((-2.4, 8.4, 3.62), (4.4, 7.0, 3.40), .10), ((-1.2, 12.0, 3.45), (5.4, 9.8, 3.55), .10)): works.pole(s.m, a, b, r, WOOD, seed=int(r*100), sides=8, col=.36)
    rooms.smoke_hole(s, (.55, 5.2), 3.55, .95, .8, strength=1.9, day=(.70, .80, .84)); works.pole(s.m, (1.5, 6.4, 3.62), (-2.6, 3.7, 2.75), .11, WOOD, seed=31, sides=9, col=.6, taper=.8)
    for at, o_, w, h, k in (((-1.95, 3.6, 1.0), (1, 0, 0), .6, .6, 'hands-white'), ((2.0, 6.3, .95), (-1, 0, 0), .6, .6, 'hands-white'), ((4.9, 12.6, 2.2), (-.85, .5, 0), 1.2, 1.2, 'moss')): s.b.mark(at, o_, w, h, k)
    [yard.sunk_jar(s, *q) for q in (((-1.35, .05, .32), 1.1, .4), ((1.45, 1.9, .30), 1.35, 2.2, .62, .22, 'ware1'), ((1.7, 7.0, .28), .5, 1.), ((-.4, 9.1, .30), 1.3, 3.9), ((2.5, 9.6, .22), .9, 5.1, .55, .2))]; craft.member(s.m, (-1.15, 4.05, .16), (-.55, 5.2, .07), .30, .07, WOOD, 'board1', col=.6, seed=4)
    hung(s, (.6, .6, 2.6), 'lamp-1', True); s.fire('candle', (*(np.array(c)+out(210, 2.4)), -.25), id='lamp-2'); s.fire('candle', (*(np.array((4.8, 5.2))+out(90, 2.05)), 1.05), id='lamp-3'); s.fire('candle', (*(np.array((7.3, 12.2))+out(90, 2.05)), .90), id='lamp-4'); hung(s, (4.6, 14.6, 2.6), 'lamp-5', False)
    s.lights += [dict(kind='daylight', id='crack', at=R3(2.0, 10.6, 3.0), radius=5., strength=.7, colour=[.62, .78, .84], shadow=False, fixture='the hole in the vault, farther on'), dict(kind='daylight', id='stairfoot', at=R3(.2, 2.6, 3.0), radius=4.5, strength=.7, colour=[.80, .74, .62], shadow=False, fixture='the stair, from the shore'), dict(kind='glow', id='fungus', at=R3(5.4, 15.6, .6), radius=3.4, strength=.6, colour=[.35, .85, .7], shadow=False, fixture='pale fungus on the silt')]
    s.views = {'stair': ((0, -3.8, 3.9), (.2, 3.8, 1.2), 16), 'street': ((-.7, .3, 1.7), (1.5, 9.6, 1.6), 15), 'door': ((-.3, 7.2, 1.7), (5.6, 13.4, 1.4), 16), 'house': ((3.4, 5.0, 1.65), (6.4, 5.8, .8), 13), 'store': ((7.2, 18.0, 1.5), (10.2, 21.4, .5), 15)}; s.age = dict(damp=.7, high=.62, stain=.6, mottle=.2); works.pole(s.m, (2.62, 7.62, -.2), (2.28, 7.44, 3.40), .125, WOOD, seed=77, sides=10, col=.45); craft.bind(s.m, (2.29, 7.44, 3.30), (0, 0, 1), .13, 4, FIBRE, .014); g_ = np.random.default_rng(12); hang_roots(s, (.55, 5.2), range(10, 360, 38), 3.3, g_); s.tris = 62000; s.ambient = .4; return s


def hearth_pole(s, c, z):
    """A bent green pole over the fire, on a forked post, and a clay pot on its cord. The Paatru have no iron."""
    a = np.array([c[0]+.95, c[1]+.35, z]); works.pole(s.m, a-[0, 0, .2], a+[0, 0, 1.02], .045, WOOD, sides=7, seed=4, col=1.); [works.pole(s.m, a+[0, 0, .98], a+[.05*d, .12*d, 1.22], .03, WOOD, sides=6, seed=5+d) for d in (-1, 1)]; e = np.array([c[0]-.05, c[1], z+1.28]); P = [a+[.55, .20, .72], a+[0, 0, 1.06], e]; [works.pole(s.m, p, q, .034, WOOD, sides=6, seed=i+9, taper=.9, col=1.) for i, (p, q) in enumerate(zip(P, P[1:]))]
    craft.rope(s.m, [e+[.05, 0, 0], e+[.05, 0, -.30]], .010, FIBRE, sides=5, tail=False); s.fit.add(living.kettle(.175), e+[.05, 0, -.28], .5); s.m.solid(a+[0, 0, .5], (.12, .12, 1.1), 0)


def hang_roots(s, c, angles, z, g):
    """Roots that came through a vault: each a tuft from one hole, a few as thick as a finger among many like hair, hanging straight down with a slow wave, forked at the end."""
    for a in angles:
        q = rooms.wall_at(s, a*DEG, z, c, r0=.3, far=6.); d = np.r_[out(a, 1), 0]; e = q-d*g.uniform(.05, .5); Z = np.arange(e[2]-.2, e[2]+2.2, .03); f = s.b.field(np.column_stack((np.full(len(Z), e[0]), np.full(len(Z), e[1]), Z)).astype('f4'))
        if not (f > 0).any(): continue
        e[2] = Z[int(np.argmax(f > 0))]; L = g.uniform(.5, 1.5)
        for k in range(12):
            r = .016*g.uniform(.5, 1.1) if k < 2 else g.uniform(.0025, .006); l = L*g.uniform(.45, 1.); w, h, lean = g.uniform(0, 6), g.uniform(.02, .06), g.normal(size=2)*.16; P = [e+[.05*math.cos(k*2.4)+lean[0]*t+h*math.sin(w+t*7), .05*math.sin(k*2.4)+lean[1]*t+h*math.cos(w+t*6), .06-l*t] for t in np.linspace(0, 1, 6)]
            if k < 2: yard.root(s, craft.smooth_path(np.array(P), .10), r, .004, col=(.24, .19, .15))
            else: craft.rope(s.m, craft.smooth_path(P, .12), r, FIBRE, 'bark', sides=3, col=.26, tail=False)
            if k < 4: craft.rope(s.m, craft.smooth_path([P[3], P[3]+[lean[1]*.4, -lean[0]*.4, -.12], P[3]+[lean[1]*.7, -lean[0]*.6, -.32]], .1), .003, FIBRE, 'bark', sides=3, col=.26, tail=False)


def burrow():
    """A Paatru family's burrow: a dry hall behind the mouth, then the red mud, then the cool mud, then water to the waist and over the head."""
    s = Room('Burrow', 61, wall=MUD, climate=rooms.weather.Climate(damp=1.0, foot=.3, green=.35, runs=0., moss=0., bleach=0., dust=0., depth=.8), uneven=(.09, 1.3), hand=(.02, .4)); C = [((0, 0), 3.3, -.4, 2.9), ((-.8, 6.4), 2.7, -1.45, 2.6), ((2.2, 11.6), 2.7, -2.5, 2.6), ((6.8, 14.4), 2.7, -3.55, 3.1), ((11.9, 14.8), 3.4, -4.9, 4.6)]
    for i, (c, r, z, h) in enumerate(C): rooms.chamber(s, c, r, z, h, .5, floor=TROD, seed=i+40, uneven=.10)
    for (a, r, z0, _), (b, q, z1, _) in zip(C, C[1:]): d = np.subtract(b, a); n = np.hypot(*d); u = d/n; e = max(0., abs(z1-z0)/.55-(n-(r-.5)-(q-.4))); rooms.gallery(s, [(*(np.array(a)+u*(r-.5-e)), z0), (*(np.array(b)-u*(q-.4)), z1)], 1.7, 2.4, 2.3, mat=MUD)
    s.passes.append((np.array([(8.3, 14.5, -4.9), (10.9, 14.7, -4.9)]), 1.7, 2.3))          # the two drowned hollows are one: no lip of theirs is solid across the way
    rooms.gallery(s, [(0, -5.6, -.4), (0, -2.6, -.4)], 2.6, 2.2, 2.3, mat=MUD); rooms.way_out(s, (0, -5.7, -.4), -90*DEG, 1.5, 2.1, leaf='LeafMat', slot='red-clay/burrow/in', trim=MUD, deep=.6)
    s.b.flat(clay.drum((-.9, 6.6), 1.6, -1.59, -1.2, 0, 0, uneven=.12, soft=.05), k=.12); s.waters += [dict(at=(6.8, 14.4), r=3.6, z=-2.95, kind='water'), dict(at=(11.9, 14.8), r=3.9, z=-2.95, kind='water')]; s.b.rules.insert(0, (lambda C_, n: (np.hypot(C_[:, 0]+.9, C_[:, 1]-6.6) < 1.75+.22*np.sin(np.arctan2(C_[:, 1]-6.6, C_[:, 0]+.9)*3+1)+.10*np.sin(np.arctan2(C_[:, 1]-6.6, C_[:, 0]+.9)*8)+.06*np.sin(C_[:, 0]*17+C_[:, 1]*13)) & (C_[:, 2] < -1.28) & (C_[:, 2] > -1.9), TROD, (.86, .50, .42))); s.b.rules.insert(1, (lambda C_, n: (n[:, 2] > .6) & (C_[:, 2] < -.28), MUD, (1., .74, .60)))
    rooms.ribs(s, [(0, -2.2, -.4), (0, 2.6, -.4)], 3.3, 2.9, 1.15, .04, 3); rooms.ribs(s, [(-.5, 4.8, -1.4), (-1., 8.2, -1.4)], 2.7, 2.6, 1.2, .035, 4); [s.b.mark(*q) for q in (((-.4, 3.2, -.7), (0, -.3, 1.), 2.0, 2.0, 'slick'), ((-.3, 4.6, -1.2), (0, -.3, 1.), 1.8, 1.8, 'slick'))]; rooms.bed(s, 158, z=-.4, id='berth', trim=None); rooms.bed(s, 100-4+90-180, id='berth-2', trim=None, small=False) if False else None; rooms.bench(s, [out(a, 2.95) for a in (-6, 14, 34)], -.4, .42, .5, 'ledge', seat=True); rooms.niche(s, 60, .55, .8, .55, .42, id='niche-a'); rooms.niche(s, 118, .5, .7, .55, .42, id='niche-b'); rooms.niche(s, 200, -.45, .8, .55, .42, (-.8, 6.4), id='niche-c'); rooms.niche(s, 100, -1.55, .8, .55, .42, (2.2, 11.6), id='niche-d')
    P_ = living.loft([(.94, -.03), (.84, .08), (.74, .22), (.70, .34), (.60, .41), (.50, .36), (.43, .22), (.34, .14), (.001, .12)], 3); living.turned(s.m, MUD, P_, np.interp(np.linspace(0, 8, len(P_)), range(9), (.7, .85, 1., .95, .55, .17, .09, .06, .05)), 30, (.2, -.2, -.4), lump=.035, seed=5, tile=2.); s.m.hull([(.2+.72*math.cos(q), -.2+.72*math.sin(q), z) for q in np.linspace(0, math.tau, 11)[:-1] for z in (-.5, -.02)]); hearth_pole(s, (.2, -.2), -.4); s.fire('cook', (.2, -.2, -.24), .46, id='hearth', light_at=[.2, -.2, 1.0]); s.fit.add(living.embers(.32, 3, 34), (.2, -.2, -.275)); [works.pole(s.m, (.2+.36*math.cos(q), -.2+.36*math.sin(q), -.10), (.2-.05*math.cos(q), -.2-.05*math.sin(q), -.24), .026+.018*abs(math.sin(q*3)), stock.CHAR, sides=8, seed=int(q*9), col=.42*(1+.7*(int(q) % 3 == 0))) for q in (.4, 1.1, 1.8, 2.9, 3.6, 4.4, 5.3)]; s.hold('fire', 'hearth', (.2, -.2), 0, (1.3, 1.3, .3), -.4); rooms.smoke_hole(s, (.2, .1), 2.35, .20, .4, strength=.35, day=(.6, .75, .6))
    [yard.root(s, L, .09, .02) for L in ([(9.2, 16.2, .2), (9.5, 16.0, -.8), (9.4, 16.3, -1.7)], [(10.2, 17.2, .3), (10.4, 17.0, -.5), (10.3, 17.2, -1.2)])]; [takes.pot(s.m, (11.9+3.12*math.cos(q*DEG), 14.8+3.12*math.sin(q*DEG), -2.72), r_, h_, False, i_) for i_, (q, r_, h_) in enumerate(((24, .12, .22), (37, .09, .13), (43, .14, .3), (50, .08, .16), (18, .12, .18), (30, .1, .2), (111, .12, .24), (124, .09, .14), (132, .14, .26), (139, .08, .15), (153, .1, .2)))]; yard.totem(s, (12.55, 16.15), -128*DEG, 2.9, -3.45, 32000, water=-2.95); [s.b.put(clay.bank([(*(np.array([11.9, 14.8])+out(q, 3.35)), -2.72) for q in Q], .8, -5., .15, .2), k=.35) for Q in (range(-12, 71, 10), range(108, 160, 10))]; [(s.fire('candle', (11.9+3.15*math.cos(q*DEG), 14.8+3.15*math.sin(q*DEG), -2.70), id=f'gift-{q}')) for q in (30, 118, 146)]; s.b.put(clay.drum((12.55, 16.15), 1.75, -5.3, -2.90, .3, .2, soft=.12, uneven=.12), k=.3); s.b.dig(clay.block((15.2, 13.0, -3.6), (2.4, .55, 1.9), 20*DEG, .15), k=.2)
    s.b.put(clay.bank([(5.2, 16.1, -2.75), (6.6, 16.7, -2.8), (8.4, 16.6, -2.85)], .9, -3.9, .2, .3), k=.3); s.ways.append((np.array([(5.2, 16.1, -2.77), (6.6, 16.7, -2.82), (8.4, 16.6, -2.87)]), .9, 2.)); s.hold('dry-ledge', 'top', (6.6, 16.65), 180*DEG, (2.2, .6, .02), -2.78)
    for id, role, a, w, d, h, *c in (('mat-spot', 'berth', -150, 2.05, .88, .9, (0, 0), -.4), ('chest-spot', 'chest', -28, 1.0, .62, .8, (0, 0), -.4), ('jar-1', 'store', 82, .54, .54, 1.1, (0, 0), -.4), ('bas', 'store', 128, .56, .56, .6, (0, 0), -.4), ('gourds', 'store', 20, .5, .5, .7, (2.2, 11.4), -1.9), ('jar-2', 'store', 40, .54, .54, 1.1, (-.8, 6.4), -1.1), ('board-spot', 'table', 100, .6, .6, .7, (0, 0), -.4), ('hide-spot', 'station', -62, 1.2, .7, 1.6, (0, 0), -.4)): rooms.spot(s, id, role, a, w, d, h, *c)
    s.hold('mat-here', 'berth', out(222, 2.35), (222+90)*DEG, (2.05, .9, .9), -.4, built=False); s.lights += [dict(kind='glow', id='root-glow', at=R3(6.6, 14.4, -1.8), radius=5., strength=.9, colour=[.40, .9, .5], shadow=False, fixture='pale fungus over the water'), dict(kind='daylight', id='gap', at=R3(14.2, 13.4, -2.3), radius=6., strength=1.3, colour=[.36, .74, .52], shadow=False, fixture='the river, through the ragged gap')]; s.fire('candle', (*(np.array([-.8, 6.4])+out(200, 2.75)), -.41), id='lamp-1'); s.fire('candle', (*(np.array([2.2, 11.6])+out(100, 2.75)), -1.51), id='lamp-2')
    s.views = {'in': ((.3, -3.6, 1.5), (-.4, 2.2, .5), 15), 'back': ((-.6, 2.4, 1.2), (.6, -3., .3), 15), 'red': ((.2, 4.4, .3), (-1.4, 7.6, -.9), 15), 'cool': ((1.0, 9.8, -.8), (5.6, 13.6, -2.4), 15), 'totem': ((9.0, 13.8, -1.6), (13.0, 16.5, -2.0), 17)}
    for a, q in ((20, 5), (27, 6), (34, 1), (41, 7), (48, 2), (-20, 3), (70, 4), (140, 8)): p = rooms.wall_at(s, a*DEG, .95); d = -np.r_[out(a, 1), 0]; works.pole(s.m, p-d*.2, p+d*.16+[0, 0, .05], .022, WOOD, sides=5, seed=q); takes.lay(s.m, ('BunchMat', 'BunchBeard', 'BunchReed', 'BunchFern')[q % 4], p+d*.12+[0, 0, .02], q*1.1, .8+.05*q)
    s.age = dict(damp=.8, high=.6, stain=.5, mottle=.2); s.b.rules.insert(0, (lambda C_, n: (np.hypot(C_[:, 0]-.2, C_[:, 1]+.2) < 1.45+.16*np.sin(np.arctan2(C_[:, 1]+.2, C_[:, 0]-.2)*5)+.08*np.sin(np.arctan2(C_[:, 1]+.2, C_[:, 0]-.2)*13)) & (n[:, 2] > .6) & (C_[:, 2] < -.2), TROD, (1.25, 1.12, .95))); rooms.herb_rail(s, 6, 1.02, 1.1, n=6, seed=5); [yard.hang(s.m, *(np.r_[(p_-out(a_, .05))[:2]+np.array([-math.sin(a_*DEG), math.cos(a_*DEG)])*e_, 1.12] for e_ in (-.07, .07)), .62+.1*math.sin(a_), 'hide', int(a_), .02, .7) for a_ in (52, 57, 62) for p_ in (np.asarray(rooms.wall_at(s, a_*DEG, .95))[:2],)]; [takes.pot(s.m, (11.9+3.12*math.cos(q_*DEG), 14.8+3.12*math.sin(q_*DEG), -2.72), r_, h_, False, i_+40) for i_, (q_, r_, h_) in enumerate(((-9, .12, .2), (-3, .09, .13), (9, .13, .28), (14, .09, .15)))]; s.fire('candle', (11.9+3.1*math.cos(3*DEG), 14.8+3.1*math.sin(3*DEG), -2.79), id='gift-3'); g_ = np.random.default_rng(6); s.b.dig(clay.blob((13.55, 17.95, -1.5), (1.7, 1.25, 1.7)), k=.35); hang_roots(s, (11.9, 14.8), (12, 19, 27, 38, 44, 49, 54, 59, 63, 67, 72, 77, 83, 90, 99, 109, 118, 128, 140), -1.35, g_); [yard.root(s, L_, .055, .012) for L_ in ([(12.1, 17.4, .3), (12.0, 17.0, -.4), (12.15, 16.9, -1.1)], [(13.2, 17.3, .3), (13.35, 16.8, -.5), (13.2, 16.7, -1.3)], [(11.3, 17.5, .2), (11.2, 17.1, -.6), (11.0, 17.2, -1.4)], [(14.0, 16.6, .2), (14.1, 16.2, -.7), (13.9, 16.1, -1.2)])]; s.tris = 56000; s.ambient = .8
    living.lay_mat(s, 1.9, 1.0, (.75, -1.95, -.4), .35, 11); living.stand(s, living.basket(.27, .52, True, 12), 'store-basket', (4.25, 10.85, -2.5), .5, .62); living.stand(s, living.basket(.23, .26, False, 13, 'roots'), 'root-basket', (1.55, .95, -.4), .9, .5); living.stand(s, living.firewood(.6, 10, .042, .5, 3), 'fire-wood', (-1.05, .55, -.4), .6, .62, .55); living.litter(s, (.1, -.1), 2.4, -.4, 90, 8); living.stock(s, 'niche-a', .36, 31); living.stock(s, 'niche-b', .36, 32, ('Gourd', 'PotPlain', 'BowlPlain')); return s


def mud_house():
    """The herbalist's: a round house of the border, ochre and white, its shelves full, its drying poles hung low."""
    s = Room('HerbHouse', 71, wall=OCHRE); rooms.chamber(s, (0, 0), 3.5, 0, 3.0, .86); T_ = rooms.thatch_inside(s, (0, 0), 3.50, 2.5, 2.1, .40, 7); rooms.roof_light(s, T_, 98, .34, .27); rooms.frieze(s, 'teeth', 1.93, (0, 0), 3.4, .7, where=lambda C, n: np.abs(np.arctan2(C[:, 1], C[:, 0])+90*DEG)*3.5 > 1.1); rooms.way_out(s, (*rooms.wall_at(s, -90*DEG, 1.)[:2], 0), -90*DEG, slot='red-clay/herbs/in'); rooms.bed(s, 150, id='berth'); kilns.hearth(s, out(52, 2.85), (52+180)*DEG, top=2.75, r=.82, pot=True)
    rooms.bench(s, [(1.5, -1.7), (1.1, -.5), (1.6, .55)], 0, .90, .54, 'counter', face=(-1, -.8)); [rooms.niche(s, a, .95, 1.0, 1.0, .46, id=n, board=True, trim=OCHRE) for a, n in ((-34, 'niche-a'), (-6, 'niche-b'), (98, 'niche-c'))]; rooms.window(s, -128, 1.65, .30); rooms.window(s, 180+22, 1.65, .28); pole(s, 160, 20, 2.40, 3, leaf=.75); pole(s, 200, -20, 2.36, 2, 'low', leaf=.75); rooms.shells(s, [(1.5, -1.7), (1.1, -.5), (1.6, .55)], .25, .74, (-1, 0), 34, 5, .25); [wall_mark(s, *q) for q in ((-60, 1.0, .6, .6, 'hands-white'), )]
    for id, role, a, w, d, h in (('table-spot', 'table', 184, .95, .88, .9), ('chest-spot', 'chest', 118, .9, .56, .8), ('jar-1', 'store', -70, .54, .54, 1.1), ('jar-2', 'store', -112, .5, .5, .7), ('bas', 'store', -150, .56, .56, .6)): rooms.spot(s, id, role, a, w, d, h)
    s.views = {'in': ((-.3, -3.0, 1.7), (.4, 2.4, 1.3), 15), 'back': ((-.6, 2.3, 1.7), (.6, -2.8, 1.2), 15), 'counter': ((-2.0, -.2, 1.65), (3., -.6, 1.1), 15)}; s.age = dict(damp=.7, high=.42, stain=.7, mottle=.19); yard.rail(s, [(1.60, -1.95, .80), (1.30, -1.2, .80), (1.14, -.5, .80), (1.32, .1, .80), (1.75, .72, .80)], 1, .16, posts=False, r=.075, mat=OCHRE); s.tris = 10000; s.b.rule(lambda C, n: (C[:, 2] < .34+.05*np.sin(C[:, 0]*5+C[:, 1]*3)) & (n[:, 2] < .6), OCHRE, (.66, .58, .52)); s.ambient = .6
    [living.lay_mat(s, l_, w_, (x_, y_, 0.), a_, n_) for x_, y_, a_, l_, w_, n_ in ((-.75, -.25, .28, 1.9, .95, 13), (-.55, 1.62, 1.75, 1.7, .85, 14))]; L_ = np.array([(1.5, -1.7), (1.1, -.5), (1.6, .55)]); T_ = np.linspace(-1.62, .5, 9); [takes.lay(s.m, k_, (float(np.interp(y_, L_[:, 1], L_[:, 0]))+dx_, y_, .905), i_*1.7, q_) for i_, (y_, k_, dx_, q_) in enumerate(zip(T_, ('Jug', 'BowlPlain', 'DyeYellow', 'PotPlain', 'JarGreen', 'BowlPlain', 'Gourd', 'DyeRed', 'PotSmall'), (.02, -.10, .06, .08, -.08, .06, .04, -.08, .05), (.9, .9, .8, .75, .95, 1., .95, .85, .9)))]
    living.stock(s, 'niche-b', .44, 41, ('JarGreen', 'Jug', 'PotSmall', 'Gourd'), size=.72); living.stock(s, 'niche-a', .44, 42, size=.8); living.stock(s, 'niche-c', .44, 43, ('JarGreen', 'Jug', 'Gourd', 'PotPlain'), size=.66); living.stand(s, living.basket(.25, .28, False, 15, 'roots'), 'root-basket', (.62, -1.72, 0), .3, .54); living.stand(s, living.basket(.21, .40, True, 16), 'leaf-basket', (-2.95, .75, 0), .3, .5); living.stand(s, living.firewood(.55, 9, .04, .46, 5), 'fire-wood', (.55, 2.42, 0), .5, .58, .5); living.litter(s, (-.4, .2), 2.2, 0, 90, 9, ('straw', 'crumb')); return s


def stone_hall():
    """The hall of a Dunmer merchant who guards the border: square, beamed and dim, armour on its walls and his mother's ashes by the door."""
    s = Room('StoneHall', 72, wall=DUNMER, uneven=(0., 1.), hand=(.006, .5)); border.hall(s, 9.4, 7.2, 3.7, (4, 2)); rooms.way_out(s, (0, -3.6, 0), -90*DEG, slot='red-clay/hall/in', trim=DUNMER); s.b.put(clay.block((3.6, 0, .06), (2.2, 7.1, .24), 0, .02), k=0.) if False else None
    border.hood_hearth(s, (0, 3.6), 3.7); border.shrine(s, (-2.35, 3.52), 90*DEG); [s.b.mark(*q) for q in (((4.6, -2.0, 1.2), (-1, 0, 0), 1.3, 1.3, 'moss-2'),)]; pass
    for x in (-3.0, 3.0): s.lights.append(dict(kind='daylight', id=f'slit-{x:.0f}', at=R3(x, -3.0, 2.0), radius=3.8, strength=.6, colour=[.75, .82, .88], shadow=False, fixture='the narrow window')); s.b.dig(clay.door((x, -3.8, 1.5), 0, .36, 1.3, 1.1), k=0.); s.m.quad('RcGlass', (x+.25, -4.1, 1.45), (x-.25, -4.1, 1.45), (x-.25, -4.1, 2.85), (x+.25, -4.1, 2.85), [(.2, .1), (.6, .1), (.6, .9), (.2, .9)], 1.)
    for i, (x, y, z, col) in enumerate(((-1.75, 1.7, 2.35, 'amber'), (-2.4, 1.1, 2.05, 'red'), (1.9, 1.5, 2.3, 'amber'), (2.5, .6, 2.6, 'blue'), (-3.2, -1.2, 2.3, 'amber'))): border.silk_lantern(s, (x, y, z), 3.42, col, i)
    for id, role, x, y, turn, w, d, h in (('bed-spot', 'berth', 3.70, 1.62, 90, 2.8, 1.8, 1.5), ('counter-spot', 'table', -2.12, -.6, -90, 2., .82, 1.), ('table-spot', 'table', .05, .72, 0, 1.4, 1.36, .9), ('shelf-spot', 'store', -4.08, -.6, -90, 2.1, .9, 2.), ('chest-spot', 'chest', -4.2, 1.4, -90, 1.2, .7, .9), ('urn-1', 'store', 2.35, -3.1, 0, .76, .76, 1.), ('urn-2', 'store', -2.35, -3.1, 0, .76, .76, 1.), ('stand', 'store', -1.55, -3.12, 0, .7, .5, 2.), ('stand-2', 'store', 1.55, -3.12, 0, .7, .5, 2.), ('desk-spot', 'table', 4.1, -2.0, 90, .95, .9, .9), ('s1', 'store', 3.2, -3.05, 0, .7, .6, 1.), ('s3', 'store', -3.4, -3.25, 0, 1., .45, .8), ('s4', 'store', -4.15, 2.3, -90, .8, .6, .5), ('s5', 'store', -3.6, 3.05, 180, 1., .6, 1.), ('s6', 'store', -4.2, -1.95, -90, .5, .5, .5), ('s7', 'store', -3.95, -2.75, 0, .5, .5, .5), ('s8', 'store', 4.3, -.55, 90, .5, .5, .5), ('s9', 'store', 3.85, -2.85, 0, .5, .5, 1.)): s.hold(id, role, (x, y), turn*DEG, (w, d, h), built=False)
    s.views = {'in': ((.2, -3.1, 1.7), (-.6, 2.6, 1.3), 15), 'trade': ((3.6, -1.4, 1.7), (-3.6, .4, 1.2), 17), 'bed': ((-3.4, -2.6, 1.7), (3.8, 2.0, 1.0), 16)}; s.age = dict(damp=.6, high=.35, stain=.45, mottle=.10); s.tris = 14500; s.ambient = .55
    s.fit.add(living.rug(3.2, 1.6, 0), (.35, -1.05, 0), 90*DEG+.05); s.fit.add(living.rug(1.9, .95, 1), (1.95, 1.45, 0), .04); s.fit.add(living.hanging(.95, 1.85, 1), (-4.60, -1.55, 2.92), 90*DEG); s.fit.add(living.hanging(.85, 1.65, 2), (2.75, 3.50, 2.90), 0.); s.fit.add(living.screen(.60, 1.72), (1.78, -.08, 0), .10); s.hold('screen', 'store', (2.62, -.02), 0, (1.75, .42, 1.8)); [s.fit.add(living.cushion(.52, .52, .17, r_, n_), (x_, y_, .02), a_) for x_, y_, a_, r_, n_ in ((-.75, -1.45, .4, 'red', 7), (1.35, -1.55, -.3, 'yellow', 8), (1.05, -.35, .9, 'brown', 9))]; living.stock(s, 'shrine', .30, 51, ('JarGreen', 'BowlPlain'), .5); return s


ALL = dict(PotterHouse=potter_house, DyeShop=shop, Kiln=kiln, WallRoom=wall_room, BuriedStreet=buried_street, Burrow=burrow, HerbHouse=mud_house, StoneHall=stone_hall)
for _k, _f in list(ALL.items()): ALL[_k] = (lambda f=_f: finish_spots(f()))


def lifted(s, P):
    """The same room with its first floor at 0, where the shared check looks for it."""
    d = -s.chambers[0][2]
    if abs(d) < 1e-6 or getattr(s, 'up', 0): return s, P
    s.up = d; v = np.array([0, 0, d]); s.m.take = [(k, (p[0], p[1], p[2]+d), a, q) for k, p, a, q in getattr(s.m, 'take', ())]
    for m in P.values():
        for k, rows in m.parts.items(): m.parts[k] = [(A+v, U, C, N) for A, U, C, N in rows]
        m.boxes = [[b[0], b[1], b[2]+d, *b[3:]] for b in m.boxes]; m.hulls = [np.asarray(h)+v for h in m.hulls]
    s.chambers = [(c, r, z+d, g) for c, r, z, g in s.chambers]; s.ways = [(np.asarray(L)+v, w, h) for L, w, h in s.ways]; s.views = {k: (tuple(np.array(e)+v), tuple(np.array(t)+v), l) for k, (e, t, l) in s.views.items()}
    for r in s.reserves: r['position'][2] = round(r['position'][2]+d, 3)
    for r in s.waters: r['z'] += d
    for r in [*s.fires, *s.lights]: r['at'][2] = round(r['at'][2]+d, 3); r.update(light_at=[*r['light_at'][:2], round(r['light_at'][2]+d, 3)]) if 'light_at' in r else None
    for r in s.doors:
        for k in ('at', 'inward'): r[k][2] = round(r[k][2]+d, 3)
    return s, P
