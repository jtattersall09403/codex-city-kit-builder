"""The rooms of the show, each hollowed by the kit's own calls. Every function returns a Room with what its record needs: who, gives, views, furniture."""
import math

from base import DEG, np
import border
import clay
import fit
import goods
import kilns
import rooms
import yard
from rooms import Room
from stock import BRICK, DUNMER, MUD, OCHRE, RED, SLIP, TROD

R3 = lambda *p: [round(float(v), 3) for v in p]


def out(a, r): return np.array([math.cos(a*DEG)*r, math.sin(a*DEG)*r])


def pole(s, a, b, z, n=2, id='pole'):
    """A drying pole hung with bunches of what the owner gathers."""
    rooms.dry_pole(s, a, b, z); p, q = (rooms.wall_at(s, t*DEG, z) for t in (a, b)); C = ((.80, .40, .22), (.85, .66, .28), (.45, .52, .26), (.60, .34, .42)); n = max(3, int(math.dist(p, q)/.55))
    for i in range(n): rooms.bunch(s.m, p+(q-p)*(i+1)/(n+1), .62+.22*((i*7) % 3)/2, .15, C[(i*3+n) % 4], i+n)


SPOTS = {(n, q['put']['fills']): q['piece'] for n, r in goods.ROOMS.items() for q in r['things'] if q.get('piece') and 'fills' in q['put']}          # the true size of whatever fills a spot


def spot(s, id, role, a, w, d, h=1., c=(0, 0), z=0., off=.05): s.want = getattr(s, 'want', [])+([(SPOTS[s.name, id], id, a, c, z)] if (s.name, id) in SPOTS else []); return s


rooms.spot = spot


def finish_spots(s):
    """The rest of what they own goes where the wall is free."""
    G = goods.ROOMS[s.name]
    for r in s.reserves:
        if (s.name, r['id']) in SPOTS and r['role'] != 'berth': r['extent'] = [round(v, 3) for v in fit.size(SPOTS[s.name, r['id']])]
    for w, id, a, c, z in getattr(s, 'want', []):
        if not fit.fill(s, [(w, id)], c, z, a, near=True) and not fit.fill(s, [(w, id)], c, z, a, near=True, off=.05, tight=.03): print(s.name, 'no room for', w, id)
    for k, rows in (G.get('extra') or {}).items():
        c, r, z, _ = s.chambers[k]; got = fit.fill(s, [(w, f'x{k}-{i}') for i, (w, _) in enumerate(rows)], c, z, G['start'], most=r+.35)
        for i, (w, why) in enumerate(rows):
            id = f'x{k}-{i}'
            if id not in got: print(s.name, 'no room for', w, 'in', 'ABCDEFGHJ'[k]); continue
            if any(q['id'] == id for q in G['things']): continue
            kind = fit.TABLE[w].get('kind'); G['things'].append(goods.box(id, w, 'household', G['holder'], why, fills=id) if 'chest' in w else goods.it(id, w, {'bed': 'bed', 'seat': 'seat', 'table': 'table'}.get(kind, 'store'), G['holder'], why, fills=id))
            if w in ('spice stand', 'narrow low cupboard'): G['things'].append(goods.lay(id+'-top', id, 'for sale' if 'spice' in w else 'household', G['holder'], 'full', 'bowls and pots', 'bowl', 'glazed pot', 'dye', 'dye 1'))
            if kind == 'table': G['things'].append(goods.lay(id+'-top', id, 'kitchen', G['holder'], 'some', 'a bowl, a gourd and meat', 'bowl', 'food gourd', 'frog leg raw', 'blade'))
    return s


def potter_house():
    """A potter's round house: the bed in the wall, the hearth, the window over the wheel, and a second hollow behind where the pots dry."""
    s = Room('PotterHouse', 21); rooms.chamber(s, (0, 0), 3.7, 0, 3.7, .5); rooms.chamber(s, (.3, 4.6), 2.2, 0, 2.7, .55, seed=3); rooms.gallery(s, [(.1, 2.4, 0), (.25, 4., 0)], 1.7, 2.2, 2.4, chart=False)
    rooms.frieze(s, 'steps', 1.92, (0, 0), 3.6, .7, where=lambda C, n: (C[:, 1] < 2.9) & (np.abs(np.arctan2(C[:, 1], C[:, 0])+90*DEG)*3.6 > 1.05))
    rooms.wash(s, 2.42, OCHRE, (1., .97, .92)); rooms.way_out(s, (*rooms.wall_at(s, -90*DEG, 1.)[:2], 0), -90*DEG, slot='red-clay/potter/in'); s.potter = rooms.bed(s, 172, id='berth', w=2.4); kilns.hearth(s, out(36, 3.0), (36+180)*DEG, top=3.3, r=.88)
    rooms.niche(s, 128, 1.02, .80, .72, id='niche-pots', trim=SLIP); rooms.niche(s, -24, 1.55, .62, .55, id='niche-cups', trim=SLIP); rooms.niche(s, -138, 1.30, .56, .60, id='niche-charm', trim=SLIP); rooms.niche(s, 60, 1.0, 1.05, .95, .46, c=(.3, 4.6), id='niche-green', board=True); rooms.niche(s, 125, .9, 1.05, 1.0, .46, c=(.3, 4.6), id='niche-dry', board=True)
    rooms.window(s, 0, 1.75); rooms.window(s, -118, 1.7, .26); rooms.smoke_hole(s, (.3, .2), 3.62, .45)
    rooms.wheel(s, out(-56, 2.45), (180-56)*DEG)
    for id, role, a, w, d, h, *c in (('bench-spot', 'table', 0, 1.42, .90, .9), ('chest-spot', 'chest', 146, 1.27, .68, .8), ('water-spot', 'store', 62, .54, .54, 1.1), ('slip-spot', 'store', -72, .50, .50, .7), ('clay-spot', 'store', -21, .50, .50, .5), ('wood-spot', 'store', 14, .68, .46, .5), ('basket-spot', 'store', -118, .56, .56, .5), ('mat-spot', 'berth', -148, 2.05, .88, .9), ('oil-spot', 'store', 112, .54, .54, 1.1), ('shelf-spot', 'store', 160, .98, .56, 1.65, (.3, 4.6)), ('jars-spot', 'store', 24, .9, .7, 1.2, (.3, 4.6)), ('urn-spot', 'store', 92, .74, .74, 1.1, (.3, 4.6))): rooms.spot(s, id, role, a, w, d, h, *c)
    s.hold('table-spot', 'table', (-.55, .55), 0, (.95, .88, .9), built=False); pole(s, 158, 22, 2.75); s.hold('rug-spot', 'floor', (.35, -.95), 0, (2., 1.02, .1), built=False); s.views = {'in': ((-.2, -3.1, 1.7), (.4, 2.2, 1.35), 15), 'back': ((-.1, 2.3, 1.7), (-.4, -3., 1.2), 15), 'hearth': ((-2.0, -1.2, 1.6), (2.4, 1.6, 1.2), 18), 'store': ((-.1, 1.6, 1.65), (.5, 6., 1.1), 16)}; s.tris = 15000; return s


def kiln():
    """The kiln from inside: four chambers up a hill, each hotter-stained than the last; then the old diggings that somebody broke into, the warm egg pits and the root pool."""
    s = Room('Kiln', 31, uneven=(.07, 1.4)); C = [((0, 0), 2.1, 0., 3.0), ((0, 5.0), 2.25, 1.0, 3.2), ((0, 10.2), 2.35, 2.0, 3.3), ((0, 15.6), 2.45, 3.0, 3.5)]
    for i, (c, r, z, h) in enumerate(C): rooms.chamber(s, c, r, z, h, .45, seed=i); s.soot.append((*c, z+h-1.0, 1.3))
    for (a, _, z0, _), (b, _, z1, _) in zip(C, C[1:]): rooms.gallery(s, [(a[0], a[1]+1.5, z0), (a[0], a[1]+1.9, z0), (b[0], b[1]-1.75, z1), (b[0], b[1]-1.4, z1)], 1.4, 2.25, 2.6, steps=False, chart=False); rooms.earth.steps(s.m, np.array([(a[0], a[1]+1.85, z0), (b[0], b[1]-1.75, z1)], float), 1.36, TROD, .9, s.g)
    rooms.way_out(s, (*rooms.wall_at(s, -28*DEG, 1.8, (0, 5.))[:2], 1.), -28*DEG, 1.3, 2.05, leaf='LeafLow', slot='red-clay/kiln/in')
    s.b.dig(clay.door((0, -2.0, .02), 0, 1.1, 1.0, 1.6), k=.08); s.fire('coals', (0, -1.95, .07), .9, light_at=[0, -1.2, .7], id='firebox')
    for i, (c, r, z, h) in enumerate(C):          # vents, and shelves of pots in the two upper chambers
        if i != 1: rooms.smoke_hole(s, (c[0]+.3, c[1]+.2), z+h-.1, .26, .9, strength=.55)
    rooms.bench(s, [(-1.75, 9.3), (-1.95, 10.2), (-1.75, 11.2)], 2., .42, .5, 'saggar'); rooms.bench(s, [(1.55, 16.9), (.7, 17.55), (-.4, 17.6)], 3., .42, .5, 'top-shelf')
    D = [(2.0, 10.4, 2.0), (4.4, 10.6, 1.7), (7.4, 9.2, .5), (8.8, 6.2, -.8), (8.4, 2.6, -2.2), (7.6, .6, -2.8)]; rooms.gallery(s, D, 1.8, 2.25); rooms.stopping(s, (3.3, 10.5), 5*DEG, 2.0, 2.4, 1.85, (.15, .55), 4); rooms.props(s, D[1:], 2.3)
    rooms.chamber(s, (7.2, -2.4), 2.9, -2.8, 3.1, .5, seed=9); rooms.gallery(s, [(9.4, -3.6, -2.8), (12.4, -4.6, -3.4), (14.6, -4.4, -3.6)], 1.7, 2.15); rooms.props(s, [(9.8, -3.8, -2.85), (12.4, -4.6, -3.4), (14.0, -4.5, -3.55)], 1.9)
    rooms.chamber(s, (17., -3.8), 3.0, -3.6, 3.1, .5, seed=10); rooms.egg_pit(s, (17.6, -4.7), -3.6, .95, seed=2); rooms.egg_pit(s, (15.6, -5.3), -3.6, .55, seed=3)
    rooms.gallery(s, [(17.2, -1.4, -3.6), (17.4, 1.4, -4.3), (16.2, 4.2, -5.0)], 1.7, 2.2); c = (15.2, 7.6); rooms.chamber(s, c, 4.0, -5.0, 4.4, .45, seed=12); s.b.flat(clay.blob((c[0]-.4, c[1]+1.1, -5.0), (2.5, 2.1, 1.1)), k=.12); s.m.poly('dye', [(c[0]-.4+2.45*math.cos(q), c[1]+1.1+2.05*math.sin(q), -5.16) for q in np.linspace(0, math.tau, 25)[:-1]], None, (.92, .34, .04)); s.keep = [fit.Point(c[0]-.4, c[1]+1.1).buffer(2.5)]
    for L, r in (([(19.0, 11.2, -.4), (17.0, 9.9, -2.4), (16.0, 9.4, -3.4), (15.2, 8.9, -5.2)], .5), ([(11.0, 10.6, -.6), (12.6, 9.4, -2.8), (13.4, 9.0, -4.2), (14.2, 8.8, -5.6)], .42), ([(14.2, 12.6, -.4), (14.5, 10.8, -2.6), (14.7, 10.0, -4.), (14.8, 9.2, -5.6)], .36), ([(19.8, 5.6, -1.6), (17.9, 6.9, -3.6), (17.2, 7.6, -4.8), (16.4, 8.2, -5.6)], .3)): yard.root(s, L, r, r*.45)
    s.lights += [dict(kind='glow', id='sap', at=R3(c[0]-.4, c[1]+1.1, -4.6), radius=6., strength=1.3, colour=[1., .56, .16], shadow=False, fixture='the pool of sap'), dict(kind='glow', id='warm-wall', at=R3(18.6, -4.9, -2.6), radius=3.2, strength=.5, colour=[1., .45, .2], shadow=False, fixture='the back of the kiln, warm through')]
    rooms.niche(s, 200, -1.9, .7, .6, .4, c=(7.2, -2.4), id='niche-lamp'); s.fire('candle', (*(np.array([7.2, -2.4])+out(200, 3.05)), -1.82), id='lamp-1'); rooms.niche(s, 20, -2.6, .7, .6, .4, c=(17., -3.8), id='niche-lamp-2'); s.fire('candle', (*(np.array([17., -3.8])+out(20, 3.1)), -2.52), id='lamp-2'); s.fire('lantern', (8.75, 6.1, 1.0), id='lamp-3', shadow=True); s.fires[-1]['fixture'] = 'held: the hanging lantern'; s.fire('lantern', (2.3, 10.1, 3.75), id='lamp-4'); s.fires[-1]['fixture'] = 'held: the hanging lantern'; s.fire('lantern', (-1.3, 5.9, 3.0), id='lamp-5'); s.fires[-1]['fixture'] = 'held: the hanging lantern'
    for id, role, a, w, d, h, c, z in (('stack-1', 'store', 150, .9, .7, 1.2, (0, 15.6), 3.), ('stack-2', 'store', 30, .9, .7, 1.2, (0, 15.6), 3.), ('fuel', 'store', 200, 1.2, .5, .7, (0, 0), 0.), ('watch', 'seat', 20, .45, .47, .5, (0, 0), 0.), ('ware-rack', 'store', 180, .98, .56, 1.65, (0, 5.), 1.), ('chest-spot', 'chest', -90, 1.27, .68, .8, (7.2, -2.4), -2.8), ('basket-spot', 'store', 165, .5, .5, .5, (7.2, -2.4), -2.8), ('egg-jar', 'store', 60, .5, .5, .7, (17., -3.8), -3.6), ('sap-urn', 'store', 195, .74, .74, 1.1, (15.2, 7.6), -5.)): rooms.spot(s, id, role, a, w, d, h, c, z)
    s.hold('kneel', 'floor', (16.4, 5.3), 40*DEG, (2., 1.02, .1), -5., built=False); s.views = {'fire': ((.4, 4.2, 2.6), (0, -2., .7), 17), 'up': ((-.7, 3.6, 2.7), (.2, 10.2, 3.3), 17), 'break': ((-1.6, 9.0, 3.7), (3.6, 10.8, 3.), 17), 'dig': ((5.6, 10.2, 2.9), (8.9, 6.4, .4), 16), 'room': ((7.6, .4, -1.1), (7.2, -5., -2.), 15), 'eggs': ((14.9, -3.6, -1.9), (18., -4.6, -3.), 16), 'pool': ((16.7, 4.0, -3.3), (14.8, 9., -4.3), 15)}; s.tris = 30000; s.ambient = .5; return s


def shop():
    """The dyers' shop, dug back into the hill: a counter of clay across it, shelves of ingredients let into the wall, a sleeping place behind."""
    s = Room('DyeShop', 41, wall=OCHRE); rooms.chamber(s, (0, 0), 3.3, 0, 3.1, .55); rooms.chamber(s, (-.4, 4.0), 2.6, 0, 2.8, .55, seed=4); rooms.wash(s, 2.2, SLIP, (1., .93, .86), r=8.); rooms.frieze(s, 'water', 1.70, (0, 0), 3.2, .7, where=lambda C, n: (C[:, 1] < 2.) & (np.abs(np.arctan2(C[:, 1], C[:, 0])+90*DEG)*3.3 > 1.1))
    rooms.way_out(s, (*rooms.wall_at(s, -90*DEG, 1.)[:2], 0), -90*DEG, slot='red-clay/shop/in'); s.window = None
    rooms.bench(s, [(-1.35, .70), (-.4, .55), (.75, .66)], 0, .92, .56, 'counter', face=(0, -2)); s.keep = [fit.Polygon([(-1.9, .2), (1.4, .2), (1.4, 2.7), (-1.9, 2.7)])]; rooms.bed(s, 172, (-.4, 4.0), id='berth'); kilns.hearth(s, np.array([-.4, 4.0])+out(48, 2.0), (48+180)*DEG, top=2.6, r=.74, high=1.35)
    for a, z, w, h, n in ((-28, .95, 1.05, 1.0, 'niche-a'), (4, .95, 1.05, 1.0, 'niche-b'), (-152, .95, 1.05, 1.0, 'niche-c'), (176, .95, 1.05, 1.0, 'niche-d')): rooms.niche(s, a, z, w, h, .46, id=n, board=True, trim=RED)
    rooms.niche(s, 100, 1.0, .7, .66, .4, (-.4, 4.0), id='niche-e'); rooms.smoke_hole(s, (0, -.3), 3.02, .42); rooms.window(s, -58, 1.62, .28); rooms.window(s, -122, 1.62, .28); s.fire('lantern', (1.0, 1.6, 2.05), id='lamp', shadow=True); s.fires[-1]['fixture'] = 'held: the hanging lantern'
    pole(s, 150, 30, 2.4, 3)
    for id, role, a, w, d, h, *c in (('table-spot', 'table', -90+45, .95, .88, .9), ('dye-1', 'store', -76+4, .5, .5, .7), ('dye-2', 'store', -108, .54, .54, 1.1), ('chest-spot', 'chest', 200, 1.0, .6, .8, (-.4, 4.0)), ('board-spot', 'table', 100, .5, .5, .8, (-.4, 4.0)), ('sack-spot', 'store', 8, .6, .6, .8, (-.4, 4.0)), ('jar-spot', 'store', 125, .54, .54, 1.1, (-.4, 4.0))): rooms.spot(s, id, role, a, w, d, h, *c)
    s.hold('rug-spot', 'floor', (0, -.9), 90*DEG, (2., 1.02, .1), built=False); s.hold('stool-spot', 'seat', (-.3, 1.35), 180*DEG, (.45, .47, .5), built=False)
    s.views = {'in': ((.1, -2.8, 1.7), (-.2, 2.4, 1.3), 15), 'back': ((-.8, 2.3, 1.7), (.6, -2.6, 1.2), 15), 'behind': ((.9, 2.2, 1.7), (-1.6, 5.4, .9), 16)}; s.tris = 15000; s.ambient = .7; return s


def wall_room():
    """A guest's room in the great wall: long and curved, a window to the lake at each bay, its oven warm from the cook's side."""
    s = Room('WallRoom', 51, uneven=(.04, 1.6)); A = np.linspace(-32, 32, 7)*DEG; R = 13.; mid = [(R*math.sin(a), R*math.cos(a)-R, 0) for a in A]; rooms.gallery(s, mid, 3.4, 2.95, 3.4); s.ways[-1] = (s.ways[-1][0], 3.4, 2.95); L = np.array(mid); rooms.chamber(s, L[0][:2], 1.75, 0, 2.9, .6, chart=False); rooms.chamber(s, L[-1][:2], 1.75, 0, 2.9, .6, chart=False)
    rooms.level(s, clay.Shape(lambda P: np.maximum(np.maximum(P[:, 2], -1.-P[:, 2]), clay._line(L, P)[0]-2.4), (*(L.min(0)[:2]-2.4), -1), (*(L.max(0)[:2]+2.4), 0)), 0.); g = clay.Along(L, 1.4); s.b.band(g, 1.74, .5, rooms.BANDS['hands'], rooms.BAND, where=lambda C, n: np.abs(C[:, 0]) > 1.35)
    rooms.way_out(s, (*rooms.wall_at(s, 90*DEG, 1., (0, 0))[:2], 0), 90*DEG, slot='red-clay/wall/in')
    for i, x in enumerate((-5.2, -2.6, 0, 2.6, 5.2)): c = (x, -.5*x*x/R-.0); rooms.window(s, -90-math.degrees(x/R), 1.45, .32, c, strength=.5)
    rooms.bed(s, 90+20, (-4.4, -.8), id='berth', w=2.3); rooms.bed(s, 180+30, tuple(L[0][:2]), id='berth-2', w=2.2, small=False) if False else None; c = tuple(L[-1][:2]); kilns.hearth(s, np.array(c)+out(12, 1.05), (12+180)*DEG, top=2.7, r=.74, high=1.35)
    for x, n in ((-1.9, 'niche-a'), (2.2, 'niche-b'), (4.2, 'niche-c')): rooms.niche(s, 90-math.degrees(x/R), 1.0, .8, .66, .42, (x, -.5*x*x/R), id=n, trim=SLIP)
    for id, role, a, w, d, h, *c2 in (('table-spot', 'table', -90-6, 1.42, .9, .9, (1.3, -.1)), ('chest-spot', 'chest', 160, 1.0, .62, .8, tuple(L[0][:2])), ('mat-spot', 'berth', -90+12, 2.05, .88, .9, (-2.9, -.35)), ('jar-1', 'store', 62, .54, .54, 1.1, (4.9, -.95)), ('jar-2', 'store', -60, .54, .54, 1.1, c), ('bas', 'store', 215, .56, .56, .6, tuple(L[0][:2])), ('shelf-spot', 'store', 128, .98, .56, 1.65, tuple(L[0][:2])), ('wood-spot', 'store', -100, .68, .46, .5, (4.6, -.8))): rooms.spot(s, id, role, a, w, d, h, *c2)
    s.hold('rug-spot', 'floor', (0, .15), 0, (2., 1.02, .1), built=False); s.fire('lantern', (-3.9, -.6, 2.0), id='lamp'); s.fires[-1]['fixture'] = 'held: the hanging lantern'; s.views = {'in': ((-.1, 1.2, 1.7), (3.6, -1.2, 1.1), 14), 'west': ((.6, .8, 1.7), (-5.4, -1.4, 1.1), 14), 'east': ((-3.2, -.6, 1.7), (6, -1.5, 1.1), 16)}; s.tris = 14000; s.ambient = .7; return s


def buried_street():
    """The first street of the village, under the wall that was built on it: doorways half full of silt, cold ovens, and the seed store at its end."""
    s = Room('BuriedStreet', 52, uneven=(.07, 1.5)); L = [(0, 0, 0), (0, 4.5, 0), (1.2, 9.5, -.1), (3.6, 14., -.2), (7., 17.6, -.3)]; rooms.gallery(s, [(0, -6.6, 2.2), (0, -4.7, 2.2), (0, -1.3, .0), (0, .2, 0)], 1.6, 2.4); rooms.earth.steps(s.m, np.array([(0, -1.2, 0), (0, -4.7, 2.2)], float), 1.36, TROD, .9, s.g); rooms.gallery(s, L, 3.2, 3.3, 3.2)
    rooms.way_out(s, (0, -6.3, 2.2), -90*DEG, 1.3, 2.05, leaf='LeafLow', slot='red-clay/street/in', deep=.7)
    for i, (x, y, z, sg, r) in enumerate(((0, 2.4, 0, -1, 1.9), (.1, 5.0, 0, 1, 2.0), (1.0, 8.6, -.05, -1, 1.9), (2.6, 12.0, -.15, 1, 2.0))):
        c = (x+sg*(1.6+r+.35), y+.2*sg); rooms.chamber(s, c, r, z, 2.5, .55, seed=20+i); a = 0 if sg < 0 else 180; w = np.array([x+sg*1.62, y]); s.b.dig(clay.door((*(w+[sg*.35, 0]), z), 90*DEG, 1.35, 2.05, 1.5), k=.10); s.b.put(clay.blob((*(w+[sg*.5, .3]), z-.1), (1.5, .85, .50)), k=.4); s.ways.append((np.array([(x, y, z), (*c, z)], float), 1.2, 2.))
        e = clay.door((*w, z), 90*DEG, 1.75, 2.28, .5); s.b.rule(lambda C, n, e=e: (e(C.astype('f4')) < 0) & (np.abs(n[:, 2]) < .8), SLIP if i % 2 else OCHRE, (.9, .86, .8), e)
        if i in (1, 2, 3): kilns.oven(s, np.array(c)+out((20 if sg > 0 else 160), r-.62), z, (200 if sg > 0 else -20)*DEG, .6, .7, lit=False); rooms.niche(s, 90 if sg > 0 else 60, z+1.0, .7, .6, .38, c, id=f'niche-{i}')
    rooms.stopping(s, (6.2, 16.8), 46*DEG, 3.4, 3.5, -.28, (-.3, .5), 6, .75); c = (9.4, 20.0); rooms.chamber(s, c, 3.1, -.3, 3.4, .5, seed=30); s.ways.append((np.array([(7., 17.6, -.3), (*c, -.3)], float), 2.2, 2.4))
    for i, (a, w, d) in enumerate(((-10, 1.25, 1.25), (30, 1.25, 1.25), (70, .8, .8), (105, 1.25, 1.25), (150, .8, .8))): rooms.spot(s, f'seed-{i+1}', 'store', a, w, d, 1.5, c, -.3)
    s.b.band(clay.Along(np.array(L)[:, :2], 1.9), 1.55, .5, rooms.BANDS['eels'], rooms.BAND, (.86, .82, .78)); rooms.spot(s, 'chest-spot', 'chest', 300, 1.27, .68, .8, (4.8, 5.2), 0.) if False else rooms.spot(s, 'chest-spot', 'chest', -60, 1.1, .66, .8, (6.55, 12.2), -.15)
    rooms.spot(s, 'table-spot', 'table', 180, .95, .88, .9, (-3.85, 2.2), 0.); rooms.spot(s, 'loom-spot', 'store', 100, .45, .45, .5, (-2.85, 8.4), -.05)
    s.fire('lantern', (.6, .6, 2.4), id='lamp-1', shadow=True); s.fires[-1]['fixture'] = 'held: the hanging lantern'; s.fire('candle', (*(np.array(c)+out(210, 2.4)), -.25), id='lamp-2'); s.fire('candle', (*(np.array((4.05, 5.2))+out(90, 2.05)), 1.05), id='lamp-3'); s.fire('candle', (*(np.array((6.55, 12.2))+out(90, 2.05)), .90), id='lamp-4'); s.lights += [dict(kind='daylight', id='crack', at=R3(1.4, 9.8, 2.7), radius=5., strength=1.1, colour=[.62, .78, .84], shadow=False, fixture='a crack up to the lake shore'), dict(kind='glow', id='fungus', at=R3(5.4, 15.6, .6), radius=3.4, strength=.8, colour=[.35, .85, .7], shadow=False, fixture='pale fungus on the silt'), dict(kind='daylight', id='vent', at=R3(*c, 2.6), radius=4.6, strength=.7, colour=[.7, .78, .8], shadow=False, fixture='the store\'s air hole')]; rooms.smoke_hole(s, c, 3.0, .24, .8, strength=.5)
    s.views = {'stair': ((0, -3.8, 3.0), (.2, 3.8, 1.0), 16), 'street': ((-.6, .6, 1.7), (1.6, 9.6, 1.2), 15), 'door': ((-.3, 7.2, 1.6), (5.6, 13.4, .9), 16), 'house': ((2.7, 5.0, 1.65), (5.6, 5.8, .8), 13), 'store': ((7.2, 18.0, 1.5), (10.2, 21.4, .5), 15)}; s.tris = 30000; s.ambient = .55; return s


def burrow():
    """A Paatru family's burrow: a dry hall behind the mouth, then the red mud, then the cool mud, then water to the waist and over the head."""
    s = Room('Burrow', 61, wall=MUD, climate=rooms.weather.Climate(damp=1.0, foot=.3, green=.35, runs=0., moss=0., bleach=0., dust=0., depth=.8), uneven=(.09, 1.3), hand=(.02, .4)); C = [((0, 0), 3.3, -.4, 2.9), ((-.8, 6.4), 2.7, -1.45, 2.6), ((2.2, 11.6), 2.7, -2.5, 2.6), ((6.8, 14.4), 2.7, -3.55, 3.1), ((11.9, 14.8), 3.4, -4.9, 4.6)]
    for i, (c, r, z, h) in enumerate(C): rooms.chamber(s, c, r, z, h, .5, floor=MUD, seed=i+40, uneven=.10)
    for (a, r, z0, _), (b, q, z1, _) in zip(C, C[1:]): d = np.subtract(b, a); n = np.hypot(*d); u = d/n; rooms.gallery(s, [(*(np.array(a)+u*(r-.5)), z0), (*(np.array(b)-u*(q-.4)), z1)], 1.7, 2.0, 2.3, mat=MUD)
    rooms.gallery(s, [(0, -5.6, -.4), (0, -2.6, -.4)], 2.6, 2.2, 2.3, mat=MUD); rooms.way_out(s, (0, -5.7, -.4), -90*DEG, 1.5, 2.1, leaf='LeafMat', slot='red-clay/burrow/in', trim=MUD, deep=.6)
    s.b.flat(clay.drum((-.9, 6.6), 1.6, -1.59, -1.2, 0, 0, uneven=.12, soft=.05), k=.12); s.waters += [dict(at=(6.8, 14.4), r=3.6, z=-2.95, kind='water'), dict(at=(11.9, 14.8), r=3.9, z=-2.95, kind='water')]; s.b.rule(lambda C_, n: (np.hypot(C_[:, 0]+.9, C_[:, 1]-6.6) < 2.05) & (C_[:, 2] < -1.35), RED, (.8, .7, .66), clay.drum((-.9, 6.6), 2.05, -3, -1.35, 0, 0, uneven=0))
    rooms.bed(s, 158, z=-.4, id='berth', trim=None); rooms.bed(s, 100-4+90-180, id='berth-2', trim=None, small=False) if False else None; rooms.bench(s, [out(a, 2.95) for a in (-6, 14, 34)], -.4, .42, .5, 'ledge', seat=True); rooms.niche(s, 60, .55, .8, .55, .42, id='niche-a'); rooms.niche(s, 118, .5, .7, .55, .42, id='niche-b'); rooms.niche(s, 200, -.45, .8, .55, .42, (-.8, 6.4), id='niche-c'); rooms.niche(s, 100, -1.55, .8, .55, .42, (2.2, 11.6), id='niche-d')
    s.b.put(clay.drum((.2, -.2), .60, -.7, -.10, .1, .08, soft=.12), k=.1); s.b.dig(clay.blob((.2, -.2, -.02), (.44, .44, .22)), k=.05); s.fire('cook', (.2, -.2, -.2), .7, id='hearth'); s.hold('fire', 'hearth', (.2, -.2), 0, (1.3, 1.3, .3), -.4); rooms.smoke_hole(s, (.2, .1), 2.35, .20, .8, strength=.35, day=(.6, .75, .6))
    yard.totem(s, (12.9, 16.6), -128*DEG, 2.45, -3.12); s.b.put(clay.drum((12.9, 16.6), 1.7, -5.3, -3.05, .2, .2, soft=.2), k=.3); s.b.rule(lambda C, n: (np.hypot(C[:, 0]-12.9, C[:, 1]-16.6) < 1.22) & (C[:, 2] > -2.9), SLIP, (.92, .80, .62), clay.drum((12.9, 16.6), 1.22, -2.9, 1., 0, 0, uneven=0., soft=.02)); s.b.dig(clay.block((15.2, 13.0, -3.6), (2.4, .55, 1.9), 20*DEG, .15), k=.2)
    s.b.put(clay.bank([(5.2, 16.1, -2.75), (6.6, 16.7, -2.8), (8.4, 16.6, -2.85)], .9, -3.9, .2, .3), k=.3); s.ways.append((np.array([(5.2, 16.1, -2.77), (6.6, 16.7, -2.82), (8.4, 16.6, -2.87)]), .9, 2.)); s.hold('dry-ledge', 'top', (6.6, 16.65), 180*DEG, (2.2, .6, .02), -2.78)
    for id, role, a, w, d, h, *c in (('mat-spot', 'berth', -150, 2.05, .88, .9, (0, 0), -.4), ('chest-spot', 'chest', -28, 1.0, .62, .8, (0, 0), -.4), ('jar-1', 'store', 82, .54, .54, 1.1, (0, 0), -.4), ('bas', 'store', 128, .56, .56, .6, (0, 0), -.4), ('gourds', 'store', 20, .5, .5, .7, (2.2, 11.4), -1.9), ('jar-2', 'store', 40, .54, .54, 1.1, (-.8, 6.4), -1.1), ('board-spot', 'table', 100, .6, .6, .7, (0, 0), -.4), ('hide-spot', 'station', -62, 1.2, .7, 1.6, (0, 0), -.4)): rooms.spot(s, id, role, a, w, d, h, *c)
    s.hold('mat-here', 'berth', out(222, 2.35), (222+90)*DEG, (2.05, .9, .9), -.4, built=False); s.hold('rug-spot', 'floor', (1.0, -1.6), 0, (2., 1.02, .1), -.4, built=False); s.lights += [dict(kind='glow', id='root-glow', at=R3(6.6, 14.4, -1.8), radius=5., strength=1.8, colour=[.45, .9, .6], shadow=False, fixture='pale fungus over the water'), dict(kind='daylight', id='gap', at=R3(14.2, 13.4, -2.3), radius=6., strength=2.6, colour=[.4, .72, .66], shadow=False, fixture='the river, through the ragged gap')]; s.fire('candle', (*(np.array([-.8, 6.4])+out(200, 2.75)), -.41), id='lamp-1'); s.fire('candle', (*(np.array([2.2, 11.6])+out(100, 2.75)), -1.51), id='lamp-2')
    s.views = {'in': ((.3, -3.6, 1.5), (-.4, 2.2, .5), 15), 'back': ((-.6, 2.4, 1.2), (.6, -3., .3), 15), 'red': ((.2, 4.4, .3), (-1.4, 7.6, -.9), 15), 'cool': ((1.0, 9.8, -.8), (5.6, 13.6, -2.4), 15), 'totem': ((9.0, 13.8, -1.6), (13.0, 16.5, -2.0), 17)}; s.tris = 24000; s.ambient = .95; return s


def mud_house():
    """The herbalist's: a round house of the border, ochre and white, its shelves full, its drying poles hung low."""
    s = Room('HerbHouse', 71, wall=OCHRE); rooms.chamber(s, (0, 0), 3.5, 0, 3.5, .55); rooms.wash(s, 2.35, SLIP); rooms.frieze(s, 'teeth', 1.85, (0, 0), 3.4, .7, where=lambda C, n: np.abs(np.arctan2(C[:, 1], C[:, 0])+90*DEG)*3.5 > 1.1); rooms.way_out(s, (*rooms.wall_at(s, -90*DEG, 1.)[:2], 0), -90*DEG, slot='red-clay/herbs/in'); rooms.bed(s, 150, id='berth'); kilns.hearth(s, out(52, 2.85), (52+180)*DEG, top=3.1, r=.82)
    rooms.bench(s, [(1.5, -1.7), (1.1, -.5), (1.6, .55)], 0, .90, .54, 'counter', face=(-1, -.8)); [rooms.niche(s, a, .95, 1.0, 1.0, .46, id=n, board=True, trim=RED) for a, n in ((-34, 'niche-a'), (-6, 'niche-b'), (98, 'niche-c'))]; rooms.window(s, -128, 1.65, .30); rooms.window(s, 180+22, 1.65, .28); rooms.smoke_hole(s, (-.2, .3), 3.42, .42); pole(s, 160, 20, 2.45, 3); pole(s, 200, -20, 2.5, 2, 'low')
    for id, role, a, w, d, h in (('table-spot', 'table', 184, .95, .88, .9), ('chest-spot', 'chest', 118, .9, .56, .8), ('jar-1', 'store', -70, .54, .54, 1.1), ('jar-2', 'store', -112, .5, .5, .7), ('bas', 'store', -150, .56, .56, .6)): rooms.spot(s, id, role, a, w, d, h)
    s.hold('rug-spot', 'floor', (-.7, -1.3), 0, (2., 1.02, .1), built=False); s.views = {'in': ((-.3, -3.0, 1.7), (.4, 2.4, 1.3), 15), 'back': ((-.6, 2.3, 1.7), (.6, -2.8, 1.2), 15), 'counter': ((-2.0, -.2, 1.65), (3., -.6, 1.1), 15)}; s.tris = 15000; s.ambient = .7; return s


def stone_hall():
    """The hall of a Dunmer merchant who guards the border: square, beamed and dim, armour on its walls and his mother's ashes by the door."""
    s = Room('StoneHall', 72, wall=DUNMER, uneven=(0., 1.), hand=(.006, .5)); border.hall(s, 9.4, 7.2, 3.7); rooms.way_out(s, (0, -3.6, 0), -90*DEG, slot='red-clay/hall/in', trim=DUNMER); s.b.put(clay.block((3.6, 0, .06), (2.2, 7.1, .24), 0, .02), k=0.) if False else None
    a = np.array([0, 3.0]); s.b.put(clay.block((0, 3.35, .75), (2.3, .9, 1.9), 0, .03), clay.block((0, 3.5, 2.6), (3.2, .5, 2.6), 0, .03), clay.block((0, 3.12, 1.62), (2.6, 1.0, .20), 0, .02), clay.block((0, 2.9, .07), (2.4, 1.0, .18), 0, .02), k=0.); s.b.dig(clay.door((0, 3.2, .16), 0, 1.3, 1.05, 1.1), k=0.); s.b.rule(lambda C, n: (np.abs(C[:, 0]) < .67) & (C[:, 1] > 2.93) & (C[:, 2] < 1.25), DUNMER, (.35, .31, .30)); s.fire('hearth', (0, 3.25, .20), .9, id='hearth', light_at=[0, 2.4, .9]); s.hold('hearth', 'hearth', (0, 3.2), 180*DEG, (2.6, 1.3, 1.7)); s.m.solid((0, 3.4, 1.8), (2.4, .7, 3.6)); s.soot.append((0, 2.9, 1.0, .5)); del a
    for x in (-3.0, 3.0): s.lights.append(dict(kind='daylight', id=f'slit-{x:.0f}', at=R3(x, -3.0, 2.0), radius=3.8, strength=.6, colour=[.75, .82, .88], shadow=False, fixture='the narrow window')); s.b.dig(clay.door((x, -3.8, 1.5), 0, .36, 1.3, 1.1), k=0.); s.m.quad('RcGlass', (x+.25, -4.1, 1.45), (x-.25, -4.1, 1.45), (x-.25, -4.1, 2.85), (x+.25, -4.1, 2.85), [(.2, .1), (.6, .1), (.6, .9), (.2, .9)], 1.)
    for i, (x, y) in enumerate(((-3.1, .2), (3.1, .2))): s.fire('lantern', (x, y, 2.35), id=f'lamp-{i+1}', shadow=i == 0); s.fires[-1]['fixture'] = 'held: the hanging lantern'
    for id, role, x, y, turn, w, d, h in (('bed-spot', 'berth', 3.78, 2.05, 90, 2.8, 1.8, 1.5), ('counter-spot', 'table', -2.3, -.6, -90, 2., .82, 1.), ('table-spot', 'table', .9, .75, 0, 1.4, 1.36, .9), ('shelf-spot', 'store', -4.2, -.6, -90, 2.1, .9, 2.), ('chest-spot', 'chest', -4.2, 1.4, -90, 1.2, .7, .9), ('urn-1', 'store', 2.35, -3.1, 0, .76, .76, 1.), ('urn-2', 'store', -2.35, -3.1, 0, .76, .76, 1.), ('stand', 'store', -2.4, 2.9, 180, .7, .5, 2.), ('stand-2', 'store', 2.3, 3.0, 180, .7, .5, 2.), ('rug-spot', 'floor', .4, -1.5, 90, 2.77, 2.08, .05), ('rug-2', 'floor', 2.3, 1.95, 0, 1.4, 2.1, .02), ('desk-spot', 'table', 4.1, -2.0, 90, .95, .9, .9), ('s1', 'store', -4.2, -2.9, 0, .7, .6, 1.), ('s3', 'store', -3.4, -3.25, 0, 1., .45, .8), ('s4', 'store', -4.15, 2.3, -90, .8, .6, .5), ('s5', 'store', -3.6, 3.05, 180, 1., .6, 1.)): s.hold(id, role, (x, y), turn*DEG, (w, d, h), built=False)
    s.views = {'in': ((.2, -3.1, 1.7), (-.6, 2.6, 1.3), 15), 'trade': ((3.6, -1.4, 1.7), (-3.6, .4, 1.2), 17), 'bed': ((-3.4, -2.6, 1.7), (3.8, 2.0, 1.0), 16)}; s.tris = 9000; s.ambient = .85; return s


ALL = dict(PotterHouse=potter_house, DyeShop=shop, Kiln=kiln, WallRoom=wall_room, BuriedStreet=buried_street, Burrow=burrow, HerbHouse=mud_house, StoneHall=stone_hall)
for _k, _f in list(ALL.items()): ALL[_k] = (lambda f=_f: finish_spots(f()))


def lifted(s, P):
    """The same room with its first floor at 0, where the shared check looks for it."""
    d = -s.chambers[0][2]
    if abs(d) < 1e-6 or getattr(s, 'up', 0): return s, P
    s.up = d; v = np.array([0, 0, d])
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
