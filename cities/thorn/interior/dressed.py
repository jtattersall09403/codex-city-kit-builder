"""A furnished room for our own pictures: build.py CELL --view all --furnished.

Thorn's own furniture is drawn as it is exported (furniture.py). A piece the game or a mod holds has no file here, so a stand-in is drawn at its measured
size, which is for our own eyes. A picture anybody else sees is drawn with ONLY_MADE=1 in front of the command: what we made and nothing else. Never exported.
"""
import json
import os
from pathlib import Path
import numpy as np
from shapely.geometry import Polygon
from furnish.put import Thing, table
from lite.mesh import Mesh
MADE = bool(os.environ.get('ONLY_MADE'))
READER = os.environ.get('ONLY_MADE') == 'goods'          # for our own cold reader: the loose things and turned forms are drawn too, or every shelf reads as empty; still never a block
MAT = dict(bed='weave', rug='reeds', container='boards', store='weave', small='bronze', station='bronze', hung='weave', over='reeds')
OWN = {'crate': 'boards', 'firewood': 'beam', 'tall jar': 'lime', 'wide jar': 'lime', 'wall shelf': 'beam', 'cloak pegs': 'beam', 'washstand': 'beam', 'scroll chest': 'boards', 'hanging lantern': 'bronze', 'wind chimes': 'bronze', 'store barrel': 'beam'}
TINT = {'drying elves ear': (.5, .62, .32), 'drying frost mirriam': (.55, .66, .4), 'sleeping pallet': (1.05, .95, .8), 'tall jar': (.95, .5, .32), 'wide jar': (1., .7, .5)}


def stand_in(n, p):
    """A held piece this machine has no file of, drawn as near its measured shape as a few turned and hung forms come. For our pictures alone."""
    import furniture as W
    m = Mesh(); w, d, h = p['size']; r = min(w, d)/2; G = np.random.default_rng(len(n))
    def leaves(col, k=26, top=h):
        W.round_(m, (0, 0, top-.02), (0, 0, top), .004, 4, 'cloth', ends=False); W.lash(m, (0, 0, top-.12*top), (0, 0, 1), .028, .03)
        for i in range(k): a = G.uniform(0, 6.28); q = r*G.uniform(.25, .9); z = top*G.uniform(.0, .45); b = np.array([q*np.cos(a), q*np.sin(a), z]); t = np.array([0, 0, top*.88]); s = np.array([-np.sin(a), np.cos(a), 0])*.022; mid = t*.35+b*.65; [m.quad('reeds', *(P if f > 0 else P[::-1]), None, np.array(col)*G.uniform(.7, 1.1)) for f in (1, -1) for P in [[t, mid-s, b, mid+s]]]
    if n in ('drying elves ear', 'drying frost mirriam'): leaves((.42, .52, .24) if 'elves' in n else (.52, .60, .34))
    elif n == 'hanging lantern': W.round_(m, (0, 0, h*.75), (0, 0, h), .008, 5, 'bronze'); m.lathe('bronze', (0, 0, 0), [(.02, .0), (.05, .03), (.12, .06), (.12, .08)], 6, smooth=False); m.lathe('lampglass', (0, 0, 0), [(.10, .08), (.10, .36)], 6, smooth=False); m.lathe('bronze', (0, 0, 0), [(.13, .36), (.13, .39), (.05, .50), (.02, .56), (0, .58)], 6, smooth=False); [W.round_(m, (.105*np.cos(a), .105*np.sin(a), .07), (.105*np.cos(a), .105*np.sin(a), .37), .008, 4, 'bronze', ends=False) for a in np.arange(6)*np.pi/3]
    elif n == 'hanging basket': W.woven(m, (0, 0, 0), [(.05, 0), (.14, .05), (r*.95, .20), (r*.9, .26)], 12); W.coil(m, (0, 0, 0), r*.9, .26, .012); [W.round_(m, (r*.9*np.cos(a), r*.9*np.sin(a), .26), (0, 0, h), .008, 4, 'cloth', ends=False) for a in np.arange(3)*2.09]
    elif n == 'cooking pot': m.lathe('bronze', (0, 0, 0), [(0, .0), (r*.6, .01), (r*.97, .09), (r*.95, .17), (r*.8, .20), (r*.88, .225), (r*.8, .22), (r*.75, .1), (0, .06)], 14)
    elif n in ('still', 'alchemy set'):
        if n == 'alchemy set': W.wood(m, -w/2, w/2, -d/2, d/2, 0, .03)
        z = .03 if n == 'alchemy set' else 0; m.lathe('bronze', (-w*.2, 0, z), [(.07, 0), (.09, .06), (.08, .13), (.03, .18), (.02, .26), (0, .28)], 10); W.round_(m, (-w*.2, 0, z+.26), (w*.22, 0, z+.12), .012, 6, 'bronze'); m.lathe('lime', (w*.25, 0, z), [(.05, 0), (.07, .05), (.03, .10), (.035, .13)], 9, .3)
        if n == 'alchemy set': [m.lathe('lime', (x, y, z), [(.03, 0), (.045, .04), (.02, .09), (.025, .12)], 8, .4) for x, y in ((-.3, -.25), (0, -.28), (.3, -.24), (-.05, .26))]; m.lathe('lime', (.05, -.08, z), [(.05, 0), (.085, .05), (.075, .055), (0, .02)], 10, .5)
    elif n == 'resin strings': [[W.turn(m, 'lime', (x, 0, z), [(0, 0), (.018, .012), (.018, .03), (0, .042)], 6, (.9, .42, .08)) for z in np.arange(.02, h-.1, .055)] for x in (-.07, 0, .07)]; W.round_(m, (-w/2, 0, h-.03), (w/2, 0, h-.03), .01, 5)
    elif n in ('candle stand', 'table candle', 'wall candle'):
        wax = lambda x, y, z, l, q=.018: (W.turn(m, 'lime', (x, y, z), [(q, 0), (q, l), (0, l+.004)], 6, (1.3, 1.15, .85)), m.lathe('lampglass', (x, y, z+l), [(.002, 0), (.010, .018), (.001, .05)], 5))
        if n == 'candle stand':
            m.lathe('bronze', (0, 0, 0), [(.03, .16), (.018, .22), (.032, .30), (.016, .36), (.016, h*.6), (.03, h*.62), (.016, h*.66), (.016, h-.22), (.05, h-.19), (.06, h-.17), (0, h-.165)], 8); T_ = [6.283*i/3 for i in range(3)]; [W.round_(m, (0, 0, .22), (r*.75*np.cos(a), r*.75*np.sin(a), .015), .016, 5, 'bronze') for a in T_]
            R = np.array([[r*.85*np.cos(a), r*.85*np.sin(a), h-.24] for a in np.linspace(0, 6.283, 13)]); [W.round_(m, a, b, .012, 5, 'bronze', ends=False) for a, b in zip(R, R[1:])]; [W.round_(m, (0, 0, h-.24), q, .010, 5, 'bronze', ends=False) for q in R[:-1:2]]; [wax(*q, .16) for q in R[:-1:2]]; wax(0, 0, h-.165, .15, .024)
        elif n == 'table candle': m.lathe('bronze', (0, 0, 0), [(r*.9, 0), (r, .015), (r*.4, .02), (.02, .05), (.02, .08), (.035, .09), (0, .09)], 10); wax(0, 0, .09, h-.14)
        else: W.round_(m, (0, d/2, h*.3), (0, d/2-.02, h*.3), .05, 8, 'bronze'); W.round_(m, (0, d/2-.02, h*.3), (0, -d/4, h*.22), .010, 5, 'bronze'); m.lathe('bronze', (0, -d/4, h*.22), [(.01, 0), (.055, .03), (.05, .035), (0, .03)], 8); wax(0, -d/4, h*.22+.03, h*.45)
    elif n in ('armour stand', 'shield stand', 'weapon rack'):          # posts and boards with the mail, shields or spears they hold, all plainly drawn
        if n == 'weapon rack':
            for x in (-w*.44, w*.44): W.wood(m, x-.03, x+.03, -d*.3, d*.4, 0, h*.62, mat='boards')
            for z in (.18, h*.55): W.wood(m, -w*.47, w*.47, -.03, .05, z, z+.07, mat='boards')
            for i, x in enumerate(np.linspace(-w*.33, w*.33, 5)): L = h*(1. if i % 2 else .9); W.round_(m, (x, -.05, .06), (x, .0, L-.24), .013, 6, 'beam'); W.turn(m, 'bronze', (x, .0, L-.25), [(.012, 0), (.035, .07), (.028, .12), (0, .25)], 4, (.55, .58, .62))
        else:
            W.round_(m, (0, 0, 0), (0, 0, h-.1), .035, 7, 'beam'); W.wood(m, -w*.35, w*.35, -.04, .04, 0, .07, mat='boards'); W.wood(m, -.04, .04, -d*.4, d*.4, 0, .07, mat='boards')
            if n == 'armour stand': W.turn(m, 'cloth', (0, 0, h*.40), [(.15, 0), (.16, .10), (.15, .25), (.20, .42), (.19, .50), (.06, .58), (0, .59)], 12, (.42, .22, .16)); W.turn(m, 'bronze', (0, 0, h-.30), [(.10, 0), (.115, .10), (.09, .20), (.03, .27), (0, .29)], 10, (.6, .62, .66))
            else: [W.round_(m, (0, -.06-.03*i, z), (0, -.03-.03*i, z), .24, 14, 'boards') for i, z in enumerate((h*.35, h*.72))]
    elif n == 'wind chimes': W.round_(m, (0, 0, h-.4), (0, 0, h), .004, 3, 'cloth'); m.lathe('beam', (0, 0, h-.42), [(.14, 0), (.14, .02), (0, .03)], 10); [W.round_(m, (.11*np.cos(a), .11*np.sin(a), h-.45-.12*(i % 3)-.3), (.11*np.cos(a), .11*np.sin(a), h-.42), .010, 5, 'beam', (.95, .9, .75)) for i, a in enumerate(np.arange(7)*.9)]
    elif n == 'feather hanging':
        W.round_(m, (-w/2, .02, h-.03), (w/2, .02, h-.03), .014, 6)
        for i in range(14):
            x = -w/2+w*(i+.5)/14; c = [(.30, .17, .10), (.42, .11, .06), (.08, .24, .22)][i % 3]; L = h*(.40+.22*(i % 2)+.12*abs(np.sin(i*.8))); k = [(0, .02), (.024, .22), (.030, .55), (.020, .86), (0, 1.)]; W.round_(m, (x, .015, h-.03), (x, .012, h-.05-L*.1), .003, 3, 'cloth', ends=False)
            P = [[x+q, .004+.004*(i % 2), h-.05-L*(.08+.92*t)] for q, t in k]+[[x-q, .004+.004*(i % 2), h-.05-L*(.08+.92*t)] for q, t in k[-2:0:-1]]; m.poly('lime', P[::-1], None, c); m.poly('lime', P, None, c); m.beam('lime', [x, -.004, h-.05-L*.06], [x, -.004, h-.05-L*.93], .006, .005, (.82, .72, .52))          # a pale shaft down each
    else: return None
    return m


def mesh(k):
    import build, furniture as W
    m = Mesh(); P = table()['pieces']; f = json.loads((Path(__file__).resolve().parents[1]/f'rooms/furnish/{k}.json').read_text()); bank = {}
    for r in f['things']:
        if 'pose' not in r or 'piece' not in r: continue
        n = r['piece']
        if MADE and not READER and W.STAND_INS.get(n, n) not in W.PIECES: continue
        if n not in bank: bank[n] = W.build(W.STAND_INS.get(n, n)) if W.STAND_INS.get(n, n) in W.PIECES else stand_in(n, P[n])
        if bank[n] is not None:
            x, y, z, a = r['pose']; q = Mesh()
            for mat, rows in bank[n].parts.items(): q.parts[mat] = list(rows)
            m.add(q, (x, y, z), a); continue
        if MADE: continue
        p = P[n]; mat = OWN.get(n) or MAT.get(p['kind'], 'beam'); col = np.array(TINT.get(n, (1., 1., 1.)))
        for lo, hi, outs in Thing(r, p, r['pose']).layers():
            for o in outs:
                q = Polygon(o).buffer(0).simplify(.012)
                for g in getattr(q, 'geoms', [q]):
                    if g.is_empty or g.area < 1e-4: continue
                    g = np.array(g.exterior.coords)[:-1]; g = g if Polygon(g).exterior.is_ccw else g[::-1]; hi = max(hi, lo+.012)
                    top = np.c_[g, np.full(len(g), hi)]; m.poly(mat, top, col=col); m.poly(mat, np.c_[g, np.full(len(g), lo)][::-1], col=col*.7)
                    for a, b in zip(g, np.roll(g, -1, 0)): m.quad(mat, [*a, lo], [*b, lo], [*b, hi], [*a, hi], col=col)
    return build.merge_sheets(m if MADE and not READER else loose(m, k))


# How the loose things are drawn: (word in its name, form, sheet, colour). Forms of turned things are (share of width, share of height).
JAR = [(.45, 0), (.62, .04), (.95, .35), (1., .52), (.82, .74), (.48, .86), (.46, .93), (.62, .98), (.60, 1.), (.44, .97), (.40, .8)]
JUG = [(.5, 0), (.72, .05), (.95, .30), (.88, .52), (.48, .76), (.42, .88), (.56, 1.), (.46, .98), (.36, .8)]
CUP = [(.62, 0), (.68, .04), (.80, .5), (.86, 1.), (.76, .98), (.66, .15), (0, .12)]
GOB = [(.62, 0), (.60, .05), (.16, .14), (.14, .40), (.60, .52), (.82, .75), (.86, 1.), (.76, .97), (.5, .55), (0, .5)]
BOWL = [(.42, 0), (.50, .10), (.88, .62), (1., 1.), (.93, .96), (.60, .3), (0, .2)]
DISH = [(.5, 0), (.62, .15), (1., .85), (1., 1.), (.68, .45), (0, .35)]
FLASK = [(.62, 0), (.84, .04), (.88, .42), (.68, .58), (.28, .70), (.24, .92), (.34, .94), (.34, 1.), (0, 1.)]
PAIL = [(.74, 0), (.78, .02), (.96, 1.), (.88, .99), (.74, .2), (0, .2)]
CAP = [(.30, 0), (.26, .35), (.24, .60), (.95, .62), (1., .70), (.70, .90), (0, 1.)]
LUMP = [(0, 0), (.55, .03), (.85, .16), (1., .42), (.93, .68), (.70, .88), (.35, .98), (0, 1.)]
SHELL = [(0, 0), (.5, .03), (.92, .16), (1., .30), (.86, .40), (.88, .46), (.66, .56), (.68, .62), (.46, .72), (.47, .77), (.24, .88), (0, 1.)]          # a whorled sea shell
CREEL = [(0, .02), (.66, 0), (.92, .3), (1., .55), (.86, .92), (.80, 1.), (.73, .97), (.88, .55), (.60, .14), (0, .12)]
CLOSED = [*CREEL[:6], (.82, 1.02), (.45, 1.07), (0, 1.08)]
CLAY, WOOD, IRON, PALE, LEAF = (.40, .20, .12), (.8, .62, .42), (.50, .50, .52), (.85, .78, .62), (.42, .5, .25)
FORMS = (('Tankard|Flagon', CUP, 'boards', (.8, .7, .6)), ('SilverGoblet', GOB, 'bronze', (.8, .9, 1.)), ('Goblet', GOB, 'lime', (.10, .20, .19)), ('GlazedCup|Inkwell', CUP, 'lime', (.30, .30, .20)), ('BowlWood|WoodenBowl', BOWL, 'boards', (.95, .8, .65)), ('WoodenPlate', DISH, 'boards', (.95, .8, .65)), ('SilverPlate|BasicPlate', DISH, 'bronze', (.75, .8, .85)), ('GlazedPlate', DISH, 'lime', (.34, .17, .10)),
         ('Soup|Noodles', BOWL, 'lime', (.42, .22, .12)), ('WineBottle0?2|Bottle02|Resist|Cure', FLASK, 'lime', (.20, .10, .05)), ('AltoWine|Fortify|JeelSa', FLASK, 'lime', (.09, .13, .20)), ('Bottle|Alto|Restore|Resist|Fortify|Cure|JeelSa|TeeLel', FLASK, 'lime', (.10, .14, .07)), ('BasketClosed', CLOSED, 'basket', (1., 1., 1.)), ('Basket0|ClutterBasket', CREEL, 'basket', (1., 1., 1.)), ('IronPot', BOWL, 'bronze', (.32, .32, .35)), ('Urn0|Pottery04|Pottery03|Jug02', JAR, 'lime', (.30, .16, .09)), ('Glazed02', JAR, 'lime', (.10, .19, .18)), ('Jug', JUG, 'lime', (.20, .20, .10)), ('Pot0|Pottery|ClutterPot', JAR, 'lime', CLAY),
         ('Mushroom', CAP, 'lime', (.62, .42, .26)), ('Garlic$|Egg|Pearl', LUMP, 'lime', (.95, .88, .74)), ('Apple', LUMP, 'lime', (.35, .06, .03)), ('Potato|Bread|Flatbread', LUMP, 'lime', (.55, .33, .15)), ('Cabbage|Pod', LUMP, 'lime', (.22, .32, .12)), ('JazBay|Juniper', LUMP, 'lime', (.10, .05, .14)), ('Cheese', PAIL, 'lime', (.75, .5, .18)), ('SaltPile|BoneMeal', LUMP, 'lime', (.95, .92, .85)), ('Shell0', SHELL, 'lime', (.74, .55, .42)), ('Amber', LUMP, 'lime', (.62, .30, .05)), ('Doll|Turtle', LUMP, 'lime', (.20, .26, .13)), ('Ore|Bee|Chitin|Shell', LUMP, 'lime', (.35, .30, .24)), ('Sap', LUMP, 'lime', (.75, .32, .05)))


def round_form(prof, mat, c, hx, hy, h, n=14):
    import furniture as W
    q = Mesh(); r = max(hx, hy); P = [(a*r, b*h) for a, b in prof]
    if mat == 'basket': W.woven(q, (0, 0, 0), P, 10, min(hx, hy)/r); W.coil(q, (0, 0, 0), P[-1][0], P[-1][1], .012, 10, min(hx, hy)/r)
    else: q.lathe(mat, (0, 0, 0), P, n, 1., min(hx, hy)/r); V, U, C, N = q.parts[mat][-1]; q.parts[mat][-1] = (V, U, C*np.array(c), N)
    return q


def folded(q, L, w, h, n=3):
    """Cloth folded and laid by: each piece turned over twice, round at the fold, its leaves apart at the open side, no two quite square to each other."""
    import furniture as W
    G = np.random.default_rng(int(L*1e3)); t = h/n; A = np.linspace(np.pi/2, -np.pi/2, 6); X = np.linspace(-1, 1, 6)
    for i in range(n):
        c = ('linen', 'ochre', 'wine')[(i+int(L*50)) % 3]; r = t*.47; l, b, dx, dy = L*G.uniform(.88, .97), w*G.uniform(.88, .97), G.uniform(-.03, .03)*L, G.uniform(-.03, .03)*w
        prof = np.array([(b, r*1.8), (b*.4, r*2.05), (-b*.4, r*2.), *[(-b+r-r*np.cos(a), r+r*np.sin(a)) for a in A], (0, 0), (b, .1*r)]); sag = 1-.06*X**4
        lay = np.array([[(x*l+dx, y+dy, i*t+z*s) for x, s in zip(X, sag)] for y, z in prof]); W.lay(q, lay, c, 2*l, 4*b+3*r, .95, flip=True)
        for s in (-1, 1):          # the ends: leaf on leaf, with the dark between them
            for k in range(3): z0, z1 = i*t+r*(.08+.66*k), i*t+r*(.52+.66*k); E_ = np.array([[(s*l*.998+dx, y+dy, z) for y in (-b+r*.6, 0, b)] for z in (z0, z1)]); W.lay(q, E_, c, 2*b, .02, .72, flip=s < 0)
            E_ = np.array([[(s*l*.985+dx, y+dy, z) for y in (-b+r*.5, 0, b)] for z in (i*t, i*t+r*1.95)]); W.lay(q, E_, c, 2*b, .02, .22, flip=s < 0)
        E_ = np.array([[(x*l+dx, b*.99+dy, z) for x in (-1, 0, 1)] for z in (i*t, i*t+r*1.8)]); W.lay(q, E_, c, 2*l, .02, .3, flip=True)


def small_form(n, hx, hy, h):
    """A loose thing about its own middle, from its foot."""
    import re, furniture as W
    m = Mesh(); L, w = max(hx, hy), min(hx, hy); yaw = 0 if hx >= hy else np.pi/2
    if re.search('MeadBarrel|Bucket', n):          # staves and hoops, as the store barrel has
        p = W.build('thorn barrel'); lo, hi = p.bounds(); k = np.array([2*hx/(hi[0]-lo[0]), 2*hy/(hi[1]-lo[1]), h/(hi[2]-lo[2])]); low = 0. if 'Barrel' in n else .45          # a bucket is the lower half of one
        for mat, L_ in p.parts.items():
            for V, U, C, N in L_:
                V = V.copy(); V[..., 2] = V[..., 2] if not low else np.minimum(V[..., 2], low*hi[2]); q = V-np.array([0, 0, lo[2]]); m._put(mat, q*k*[1, 1, 1/(low or 1)], U, C, N)
        return m
    if 'WallBasket' in n: p = Mesh(); R_ = max(hx, h/2); W.woven(p, (0, 0, 0), [(.96*R_, .05), (.86*R_, .02), (.4*R_, .008), (0, .004)], 24); W.coil(p, (0, 0, 0), .96*R_, .05, .014, 24); q = Mesh(); [q._put(mat, np.stack([V[..., 0], -V[..., 2]-.03+.04, V[..., 1]+h/2], -1), U, C, np.stack([N[..., 0], -N[..., 2], N[..., 1]], -1)) for mat, L_ in p.parts.items() for V, U, C, N in L_]; [W.round_(q, (x_, .02, h*.93), (0, .02, h+.09), .007, 5, 'cloth', ends=False) for x_ in (-R_*.42, R_*.42)]; W.round_(q, (0, .05, h+.09), (0, -.03, h+.10), .012, 6, 'bronze'); return q          # on a cord over a nail
    for word, prof, mat, c in FORMS:
        if re.search(word, n): return round_form(prof, mat, c, hx, hy, h)
    q = Mesh()
    if n.startswith('Book'): c = [(.30, .06, .05), (.07, .14, .13), (.26, .16, .06), (.12, .09, .06)][sum(map(ord, n)) % 4]; q.box('lime', (0, 0, 0), (2*L, 2*w, h*.16), 0, c); q.box('lime', (.004, 0, h*.16), (2*L-.02, 2*w-.02, h*.68), 0, (.85, .76, .58)); q.box('lime', (0, 0, h*.84), (2*L, 2*w, h*.16), 0, c); q.box('lime', (0, -w+.004, 0), (2*L, .010, h), 0, c)
    elif 'Linen' in n: folded(q, L, w, h)
    elif 'Leather' in n or 'Pelt' in n: W.cushion(q, (0, 0, 0), 2*L, 2*w, h, 'linen', 5, 4, seed=3, col=(.42, .25, .14) if 'Leather' in n else (.28, .32, .18))
    elif 'PaperRoll' in n or 'Scrolls' in n: K = [(0, 0)] if 'Roll' in n else [(-.8, 0), (0, 0), (.8, 0), (-.4, 1), (.4, 1)]; r = h/2 if 'Roll' in n else h/3.6; [W.round_(q, (-L*.95, a*r*2.4, r+b*r*1.75), (L*.95, a*r*2.4+.01, r+b*r*1.75), r, 12, 'lime', (.80, .70, .50)) for a, b in K]; [W.round_(q, (-L*.08, a*r*2.4, r+b*r*1.75), (L*.08, a*r*2.4+.002, r+b*r*1.75), r*1.05, 12, 'lime', (.30, .08, .06), ends=False) for a, b in K]; [W.round_(q, (s_*L*.94, a*r*2.4, r+b*r*1.75), (s_*L*.955, a*r*2.4+.002, r+b*r*1.75), r*.45, 8, 'lime', (.45, .36, .24)) for a, b in K for s_ in (-1, 1)]
    elif 'Firewood' in n: k = 3 if 'Pile' in n else 1; r = h/(2*k); [W.round_(q, (-L*.95, (j-(k-i-1)/2)*2*r, r+i*1.8*r), (L*.95, (j-(k-i-1)/2)*2*r, r+i*1.8*r), r, 7) for i in range(k) for j in range(k-i)]
    elif re.search('Hanging|fishhang', n):
        G = np.random.default_rng(len(n)); fish = 'fish' in n or 'Rabbit' in n or 'Pheas' in n; garlic = 'Garlic' in n; q = Mesh(); W.round_(q, (0, 0, h*(.03 if garlic else .5 if fish else .8)), (0, 0, h+.05), .016 if garlic else .009, 6, 'reeds' if garlic else 'cloth', ends=False); W.round_(q, (0, -.03, h+.05), (0, .09, h+.05), .013, 6, 'bronze')
        for i in range(5 if fish else 10 if garlic else 16):
            if fish or garlic: z = h*(.02+.8*(i/(5 if fish else 10))); x = (.35*L if fish else min(.35*L, .036))*(-1)**i; p = round_form(LUMP, 'lime', (.38, .34, .28) if fish else (.92, .85, .72), .045 if fish else .035, .02 if fish else .035, h*.42 if fish else .06, 7); q.add(p, (x if not fish else x*.8, 0, min(z, h*.55) if fish else z))
            else: a = G.uniform(0, 6.28); b = np.array([L*.8*np.cos(a), w*.8*np.sin(a), h*G.uniform(0, .45)]); t = np.array([0, 0, h*.86]); s_ = np.array([-np.sin(a), np.cos(a), 0])*.02; mid = t*.35+b*.65; [q.quad('lime', *(P if f > 0 else P[::-1]), None, np.array((.20, .28, .11))*G.uniform(.7, 1.3)) for f in (1, -1) for P in [[t, mid-s_, b, mid+s_]]]
        return q
    elif 'Lantern01' in n: q.lathe('bronze', (0, 0, 0), [(.8*w, 0), (.8*w, .03), (.6*w, .05)], 8, .8); q.lathe('lampglass', (0, 0, 0), [(.6*w, .05), (.6*w, h*.62)], 8, 1.); q.lathe('bronze', (0, 0, 0), [(.8*w, h*.62), (.75*w, h*.67), (.25*w, h*.84), (0, h*.85)], 8, .8); W.round_(q, (0, 0, h*.83), (0, 0, h*.93), .008, 5, 'bronze'); W.coil(q, (0, 0, 0), .2*w, h*.93, .006, 8); W.round_(q, (-.2*w, 0, h*.93), (.2*w, 0, h*.93), .005, 4, 'bronze')
    elif 'GlazedCandles' in n: q.lathe('lime', (0, 0, 0), [(L*.8, 0), (L, h*.10), (L*.9, h*.12), (0, h*.06)], 12, .4); [W.round_(q, (x*L, y*L, h*.06), (x*L, y*L, h*t), L*.22, 8, 'lime', (.95, .85, .62)) for x, y, t in ((-.35, -.2, .95), (.35, -.1, .7), (0, .4, .5))]
    elif 'KeyPegHolder' in n: q.box('boards', (0, w*.6, h*.35), (2*L, .03, h*.5), 0, .85); [W.round_(q, (x*L, w*.6, h*.5), (x*L, w*.6-.09, h*.55), .012, 6, 'beam') for x in (-.7, -.23, .23, .7)]; [W.round_(q, (x*L, w*.6-.06, h*.5), (x*L, w*.6-.06, h*.05), .006, 4, 'bronze') for x in (-.7, .23)]
    elif 'BeeHoneyComb' in n or 'Rags' in n: W.cushion(q, (0, 0, 0), 2*L, 2*w, h, 'ochre' if 'Bee' in n else 'linen', 5, 4, seed=7, col=(.85, .6, .25) if 'Bee' in n else (.8, .75, .65))
    elif 'Feather' in n:          # three of them laid across each other: a pale shaft, a brown vane to each side, a dark tip
        for a, g, z in ((-.30, 1., .004), (.05, .82, .009), (.38, 1.12, .014)):
            u = np.array([np.cos(a), np.sin(a), 0]); v = np.array([-u[1], u[0], 0]); l = L*.95; e = max(.022, min(.05, w*.35)); o = np.array([0, 0, z]); S_ = np.linspace(-.55, 1., 6); B_ = np.array([.5, .95, 1., .9, .6, 0.])*e
            for f in (1, -1):
                for j in range(5): q.quad('lime', *([o+u*l*S_[j], o+u*l*S_[j+1], o+u*l*S_[j+1]+v*f*B_[j+1]+[0, 0, .006], o+u*l*S_[j]+v*f*B_[j]+[0, 0, .006]][::f]), None, np.array((.52, .36, .22) if j < 3 else (.20, .13, .09))*g)
            q.beam('lime', o-u*l+[0, 0, .003], o+u*l*.8+[0, 0, .007], .006, .005, (.88, .80, .62))
    elif re.search('Lavender|DragonsTongue|Nightshade|ElvesEar|Juniper|deathBell|Mirriam|Wheat|Thistle|SpikyGrass', n):          # a tied bunch lying on its side: stalks, a cord, leaves that bend up and down, a flower or an ear on some
        G = np.random.default_rng(sum(map(ord, n))); green = np.array((.46, .36, .14) if 'Wheat' in n else (.30, .36, .20) if 'Mirriam' in n else (.17, .27, .09)); bloom = dict(Lave=(.34, .22, .46), Nigh=(.28, .16, .40), Whea=(.62, .46, .16), Thist=(.42, .20, .40), Drag=(.62, .34, .08), deat=(.30, .24, .52), Juni=(.12, .16, .34)); b_ = next((c for a, c in bloom.items() if n.startswith(a)), None); hh = max(h, .035); e = min(w, L*.6)
        for j in range(11):
            t = (j-5)/5; end = np.array([L*G.uniform(.55, .98), e*t*.92, hh*G.uniform(.15, .95)]); mid = np.array([L*.10, e*t*.34, hh*(.45+.25*(j % 2))]); foot = np.array([-L*.95, e*t*.18, .010+.004*(j % 3)]); W.round_(q, foot, mid, .0035, 4, 'lime', green*.8, ends=False); W.round_(q, mid, end, .003, 4, 'lime', green*.9, ends=False)
            d = (end-mid)/np.linalg.norm(end-mid); sd = np.array([-d[1], d[0], 0]); sd = sd/np.linalg.norm(sd); up = np.array([0, 0, 1.])
            for k in range(3):
                for f in (1, -1): a = mid+(end-mid)*(.1+.28*k); l = L*.26; tip = a+d*l+sd*f*l*.55+up*G.uniform(-.004, .012); m1 = (a+tip)/2+up*.006; q_ = [a, m1-sd*f*.0+d*.013, tip, m1-d*.013]; g = green*G.uniform(.75, 1.3); q.quad('lime', *q_, None, g); q.quad('lime', *q_[::-1], None, g*.8)
            if b_ and j % 2 == 0: p = round_form(LUMP, 'lime', b_, .011, .011, .05, 6); V, U, C, N = p.parts['lime'][0]; R = np.column_stack([np.cross([0, 1., 0], d)/np.linalg.norm(np.cross([0, 1., 0], d)), np.cross(d, np.cross([0, 1., 0], d))/np.linalg.norm(np.cross([0, 1., 0], d)), d]); q._put('lime', V@R.T+end-d*.03, U, C, N@R.T)
        W.round_(q, (-L*.42, 0, hh*.30), (-L*.34, 0, hh*.32), max(.012, e*.22), 9, 'cloth')
    elif re.search('Feather|MothWing|Lavender|DragonsTongue|Nightshade|ElvesEar|Juniper|deathBell|Mirriam|Wheat|Thistle|SpikyGrass', n): c = (.40, .28, .18) if 'Feather' in n else (.75, .42, .12) if 'Monarch' in n else (.18, .28, .50) if 'Moth' in n else LEAF; [q.quad('reeds' if c is LEAF else 'lime', *(P if f > 0 else P[::-1]), None, np.array(c)*g) for g, a in ((1., -.35), (.8, 0.), (1.1, .35)) for f in (1, -1) for P in [[[-L*.95, 0, .006], [0, w*a*2-w*.22, max(h*.5, .008)], [L*.95, w*a*2.4, .006], [0, w*a*2+w*.22, max(h*.5, .010)]]]]
    elif re.search('FoodCarrot|FoodLeek$|Taproot|CanisRoot|CreepCluster|Lichen|FoodPotato$|ClothesIron', n):
        c = (.62, .25, .06) if 'Carrot' in n else (.55, .62, .35) if 'Leek' in n else (.48, .32, .18) if 'Potato' in n else IRON if 'Iron' in n else (.36, .26, .16); p = round_form([(0, 0), (.35, .05), (.75, .30), (1., .62), (.92, .86), (.5, .97), (0, 1.)], 'bronze' if 'Iron' in n else 'lime', c, h/2, h/2, 2*L, 10); V, U, C, N = p.parts['bronze' if 'Iron' in n else 'lime'][0]; k = max(w/(h/2), 1); R = np.array([[0, 0, 1.], [0, k, 0], [-1, 0, 0]]); q._put('bronze' if 'Iron' in n else 'lime', V@R.T+[-L, 0, h/2], U, C, N@R.T)
    elif re.search('Knife|Dagger|Sword|Axe|Mace|club|Hammer|Saw|Tongs|Ladle|Spear|Arrow|Bow|Flute|Lockpick|Quill|Charcoal', n):
        up = h > 2.2*L; iron = not re.search('Ladle|Flute|Bow|Quill|Bone', n); r = min(.016, w, h/2) if not up else min(.014, L)
        if up: W.round_(q, (0, 0, 0), (0, 0, h*.8), r*.8, 6); q.box('bronze' if iron else 'lime', (0, 0, h*.75), (2*L, max(2*w, .02), h*.25), 0, IRON)
        else: W.round_(q, (-L*.98, 0, h/2), (-L*.2 if iron and not re.search('Spear|Arrow|Axe|Mace|club', n) else L*.8, 0, h/2), r, 6); q.box('bronze' if iron else 'lime', (L*(.38 if not re.search('Spear|Arrow|Axe|Mace|club', n) else .8), 0, h*.3), (L*(1.2 if not re.search('Spear|Arrow|Axe|Mace|club', n) else .4), max(min(2*w*.9, .16), .012), max(h*.4, .004)), 0, IRON if iron else PALE)
    elif re.search('Fish|Salmon|Snail|Frog|Beef', n): p = round_form(LUMP, 'lime', (.42, .30, .20) if 'Cook' in n else (.36, .33, .29), h/2+.004, h/2+.004, 2*L, 7); V, U, C, N = p.parts['lime'][0]; R = np.array([[0, 0, 1.], [0, max(w/(h/2+.004), 1), 0], [-1, 0, 0]]); q._put('lime', V@R.T+[-L, 0, h/2], U, C, N@R.T)
    elif re.search('Token|Coin|Gold|Gem|Soul', n): q.lathe('bronze' if 'Gem' not in n else 'lime', (0, 0, 0), [(L, 0), (L, h), (0, h)], 8, 1., smooth=False)
    elif 'Ingot' in n: q.box('bronze', (0, 0, 0), (2*L, 2*w, h), 0, IRON, .75)
    else: return round_form(LUMP, 'lime', (.50, .36, .22), hx, hy, h)
    return Mesh().add(q, (0, 0, 0), yaw)


def loose(m, k):
    """Every loose thing where the record lays it, drawn as a stand-in at its measured size."""
    import goods
    p = Path(__file__).resolve().parents[1]/f'rooms/loose/{k}.json'; bank = {}
    for r in json.loads(p.read_text())['loose'] if p.exists() else []:
        c, hx, hy, _, h = goods.small(r['edid']); n = r['edid']; bank.setdefault(n, None); a = r['pose'][3]
        if bank[n] is None: bank[n] = small_form(n, hx, hy, h)
        x, y = np.array(r['pose'][:2])+goods.turned(c, a); m.add(bank[n], (x, y, r['pose'][2]+goods.SIZE[n]['from'][2]), a)
    return m
