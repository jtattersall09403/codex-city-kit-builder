"""The shared pieces (kits/core/lite/wares.py, works.py), each three ways in two peoples' materials.

    python tools/shared_proof.py sheets OUT                 paints both peoples' sheets, once
    python tools/shared_proof.py look OUT [cloth jetty ...]  a picture for each, OUT/<name>.jpg

An example of how a place calls them: `Folk` is all a place has to say. `SUBJECTS` holds the calls. Thorn's and Tsonac's settings
are those of tools/recipes_proof.py; a new place writes its own.
"""
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from shapely import Polygon
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/'kits/core'), str(ROOT/'tools')]
import ironwork_proof  # noqa: E402
from lite import cover, craft, mesh, rooms, wares, works  # noqa: E402
from sheets import cloth, fibre, field, glass, goods, metal, wood  # noqa: E402

A, B = 'thorn', 'tsonac'          # a trading city in the sun, a deep marsh
LOOKS = {
    A: dict(wood=wood.Wood(base=(122, 86, 56), grey=.18, wear=.28, checks=.35, joints=False, seed=2),
            fibre=fibre.Fibre(straw=(204, 166, 96), cane=(176, 132, 72), rope=(150, 112, 72), dye=(128, 52, 44), weave='lozenge', age=.05, strand=.018, seed=2),
            metal=ironwork_proof.looks()['thorn']['metal'], glass=glass.Window(pattern='scale', panes=(4, 6), tints=(((196, 130, 48), .75), ((150, 70, 40), .15), ((92, 120, 92), .1)), lead=(108, 78, 46), clear=.6, seed=2),
            cloth=cloth.Cloth(cells=dict(wine=((112, 30, 58), (210, 160, 76), 'scallop:band'), ochre=((208, 146, 58), (120, 42, 40), 'fringe:stripe')), fade=.15, dirt=.1, seed=2),
            goods=goods.Goods(heaps=('peach', 'greens', 'rice'), seed=1)),
    B: dict(wood=wood.Wood(base=(112, 90, 64), grey=.55, tool='adze', moss=.3, rings=95, checks=.9, joints=False, seed=3),
            fibre=fibre.Fibre(straw=(138, 122, 80), cane=(126, 116, 74), rope=(112, 102, 78), age=.45, wet=.35, weave='plain', strand=.034, lay=.08, seed=3),
            metal=ironwork_proof.looks()['tsonac']['metal'], glass=glass.Window(pattern='slat', panes=(8, 3), tints=(((176, 150, 100), 1.),), lead=(84, 72, 50), clear=.1, tilt=.15, even=.8, dirt=.5, seed=3),
            cloth=cloth.Cloth(cells=dict(moss=((126, 116, 84), (76, 96, 84), 'fringe:step'), clay=((150, 84, 56), (188, 166, 120), 'straight:plain')), fade=.6, dirt=.7, seed=3),
            goods=goods.Goods(wares=(goods.Ware((96, 92, 70), (70, 78, 62), (176, 160, 118), (112, 88, 64), 'comb', .2), goods.Ware((118, 84, 60), (88, 70, 54), (74, 92, 70), (128, 96, 70), 'coil', .6)), sack=(140, 122, 88), mark=(), heaps=('roots', 'shell', 'salt'), age=.2, seed=3))}
PAINT = dict(wood=wood.timber, fibre=fibre.fibre, metal=lambda p: metal.pair(*p), glass=glass.window, cloth=cloth.cloth, goods=goods.goods)


class Folk:
    """One people's stocks: the name of each sheet, its rows and what it covers."""
    def __init__(self, id):
        n = lambda k: f'{id}_{k}'; L = LOOKS[id]; self.id = id; self.WOOD = craft.Stock(n('wood'), wood.rows(), 2.); self.FIBRE = fibre.stock(n('fibre')); self.METAL = craft.Stock(n('metal'), metal.rows(0), metal.METRES, 'iron', whole=metal.EDGED)
        self.GLASS = craft.Stock(n('glass'), dict(pane=(0, 1)), 1., 'glass'); self.DYES = wares.dyes(L['cloth'], n('cloth')); self.GOODS = wares.shelf(L['goods'], n('goods'))


T, S = Folk(A), Folk(B)


def plan(l, w, h, **k):
    """A stair between two rooms of one outline, through the shared planner."""
    ring = [(0, 0), (l, 0), (l, w), (0, w)]; src = [-1]*4; lo, up = rooms.Room('lo', ring, src, 0, h-.3), rooms.Room('up', ring, src, h, h-.3, level=1); st = rooms.stairs(lo, up, **k)
    if st is None: raise ValueError(f'no stair {l} by {w}, {h} high')
    return st


def stair(folk, *a, risers=True, floor=False, **k):
    """The stair about its own middle. floor: with the edge of the floor it comes up to, for its picture."""
    st = plan(*a, **k); m = works.stairs(st, folk.WOOD, risers=risers); lo, hi = m.bounds(); m = mesh.Mesh().add(m)
    if floor:
        A, B, zs, go, n, _, p, r, u = st.flights[-1]; w = craft.unit(A-p); W = np.hypot(*(A-p)); e, z = p+u*n*go, zs+n*st.flights[0][5]; c = [e+u*x+w*y for x, y in ((0, -.2), (1.3, -.2), (1.3, W+.2), (0, W+.2))]; cover.boards_over(m, Polygon(c), w, z-.004, folk.WOOD, .22, .05, .9, (0, .02))
        for x in (.12, 1.18): a, b = (e+u*x+w*y for y in (-.24, W+.24)); works.pole(m, (*a, z-.125), (*b, z-.125), .075, folk.WOOD, 'sawn'); [works.pole(m, (*(e+u*x+w*y), -.05), (*(e+u*x+w*y), z-.19), .075, folk.WOOD, 'sawn') for y in (-.05, W+.05)]
        P = [e+u*x+w*y for x, y in ((.10, -.13), (1.23, -.13), (1.23, W+.13), (.10, W+.13))]          # the floor's own rail on its open sides, as a place would have it
        for p in P[1:] if len(st.flights) == 1 else P: works.pole(m, (*p, z-.02), (*p, z+1.04), .075, folk.WOOD, 'sawn')
        for a, b in list(zip(P, P[1:]))[len(st.flights) == 1:]: [works.pole(m, (*a, z+h), (*b, z+h), .055, folk.WOOD, 'sawn') for h in (.50, .96)]
        for x, k in ((.12, .5), (1.18, -.5)): q = e+u*x+w*(W+.05); works.pole(m, (*q, z-.75), (*(q+u*k), z-.13), .06, folk.WOOD, 'sawn')
    return mesh.Mesh().add(m, (-(lo[0]+hi[0])/2, -(lo[1]+hi[1])/2, 0))


def cargo(folk, *near):
    m = mesh.Mesh(); [m.add(q, at, yaw) for q, at, yaw in near]; return m


SUBJECTS = dict(
    cloth=[lambda: wares.cloth([(-1.3, 1., 2.45), (1.3, 1., 2.45), (1.3, -1., 2.0), (-1.3, -1., 2.0)], T.DYES, 'wine', hem='swag', tie=T.FIBRE),
           lambda: wares.cloth([(-1.3, 1., 2.45), (1.3, 1., 2.45), (1.3, -1., 2.0), (-1.3, -1., 2.0)], T.DYES, 'ochre', hem='fringe', tie=T.FIBRE, seed=2),
           lambda: wares.cloth([(-1.3, 1., 2.45), (1.3, 1., 2.45), (1.3, -1., 2.0), (-1.3, -1., 2.0)], S.DYES, 'clay', sag=.32, hem='roll', tie=S.FIBRE, seed=4)],
    mat=[lambda: wares.mat([(-.75, 0, 2.05), (.75, 0, 2.05), (.75, 0, .35), (-.75, 0, .35)], T.FIBRE, seed=1),
         lambda: wares.mat([(-.75, 0, 2.05), (.75, 0, 2.05), (.75, 0, .35), (-.75, 0, .35)], S.FIBRE, fringe=.24, seed=2),
         lambda: wares.mat([(-.85, .9, .03), (.85, .9, .03), (.85, -.9, .03), (-.85, -.9, .03)], T.FIBRE, fringe=0, seed=3)],
    canopy=[lambda: works.canopy(3.2, 2.6, T.DYES, 'wine', T.WOOD, T.FIBRE, posts='sawn'), lambda: works.canopy(3., 2.5, S.DYES, 'moss', S.WOOD, S.FIBRE, posts='pole', hem='fringe', seed=2),
            lambda: works.canopy(3., 2.5, S.FIBRE, None, S.WOOD, S.FIBRE, posts='bamboo', seed=3)],
    screen=[lambda: works.screen(2., 1.75, T.FIBRE, T.WOOD, seed=1), lambda: works.screen(2., 1.75, S.FIBRE, S.WOOD, 'weave', broken=.02, seed=2), lambda: works.screen(2., 1.75, S.FIBRE, S.WOOD, 'cane', 'bamboo', loose=.2, broken=.18, seed=3)],
    lantern=[lambda: wares.lantern('cage', 'bracket', T.METAL, T.GLASS, T.FIBRE), lambda: wares.lantern('gourd', 'post', None, S.GLASS, S.FIBRE, S.WOOD), lambda: wares.lantern('box', 'rope', T.METAL, T.GLASS, T.FIBRE)],
    basket=[lambda: wares.basket('peach', T.FIBRE, T.GOODS), lambda: wares.basket('roots', S.FIBRE, S.GOODS, r=.32, h=.26, seed=2), lambda: wares.basket('shell', S.FIBRE, S.GOODS, r=.20, h=.24, seed=3)],
    jar=[lambda: wares.jar(T.GOODS, 'ware0', .86, .28), lambda: wares.jar(S.GOODS, 'ware0', .70, .27, lid=S.WOOD, handles=True, seed=1), lambda: wares.jar(S.GOODS, 'ware1', .52, .23, belly=.48, seed=2)],
    sack=[lambda: wares.sack('rice', T.GOODS), lambda: wares.sack('greens', T.GOODS, .52, .25, seed=2), lambda: wares.sack('salt', S.GOODS, .60, .26, seed=3)],
    crate=[lambda: wares.crate('peach', T.WOOD, T.GOODS), lambda: wares.crate('shell', S.WOOD, S.GOODS, .62, .62, .36, seed=2), lambda: wares.crate('roots', S.WOOD, S.GOODS, .92, .56, .50, seed=3)],
    barrel=[lambda: wares.barrel('rice', T.WOOD, T.GOODS, T.METAL), lambda: wares.barrel('salt', S.WOOD, S.GOODS, S.FIBRE, 'bark', seed=2), lambda: wares.barrel('shell', S.WOOD, S.GOODS, S.METAL, h=.60, r=.34, seed=3)],
    pile=[lambda: wares.pile(T.GOODS, T.FIBRE), lambda: wares.pile(S.GOODS, S.FIBRE, 2, 2, seed=4), lambda: wares.pile(T.GOODS, T.FIBRE, 2, 4, seed=9)],
    boat=[lambda: works.boat(5.2, 1.4, .60, T.WOOD, 'smooth', T.FIBRE), lambda: works.boat(5.2, 1.4, .56, S.WOOD, 'lapped', S.FIBRE), lambda: works.boat(3.6, 1.15, .48, S.WOOD, 'smooth', seats=2, oars=False, seed=5)],
    jetty=[lambda: works.jetty([(0, 0), (7, 0)], 2.2, T.WOOD, T.FIBRE, start=True), lambda: works.jetty([(0, 0), (4.5, 0), (4.5, 4.5)], 1.8, S.WOOD, S.FIBRE, start=True, seed=2), lambda: works.jetty([(0, 0), (4, 0), (7, 1.8)], 1.4, S.WOOD, S.FIBRE, z=.8, start=True, seed=3)],
    ladder=[lambda: works.ladder(3., T.WOOD, T.FIBRE), lambda: works.ladder(2.6, S.WOOD, S.FIBRE, kind='bamboo', seed=2), lambda: works.ladder(2.2, S.WOOD, w=.40, lean=.2, seed=3)],
    stairs=[lambda **k: stair(T, 6., 3.4, 3., **k), lambda **k: stair(S, 3.6, 3.4, 3., **k), lambda **k: stair(S, 5.2, 3.2, 2.4, risers=False, **k)])


# ---- the pictures: each piece on what it would stand on or hang from
def paint(job):
    out, id, k = job; name = f'{id}_{k}' if id else k; f, look = PAINT_ALL()[id, k]; made = f(look); more = made[4:]; field.save(out, name, *made[:4], **({'glow' if name.endswith('glass') else 'alpha': more[0]} if more else {})); (out/f'{name}_d.png').rename(out/f'{name}.png'); return name


def PAINT_ALL():
    from recipes_proof import STONE, PLASTER
    from sheets.masonry import of, stone
    from sheets.plaster import plaster
    return {(id, k): (PAINT[k], L[k]) for id, L in LOOKS.items() for k in PAINT} | {('', 'paving'): (stone, of(STONE[3][1], others=())), ('', 'lime'): (plaster, PLASTER[1][1])}


def sheets(out):
    with ProcessPoolExecutor(4) as pool: print(*pool.map(paint, [(out, *k) for k in PAINT_ALL()]))


def skins():
    kind = dict(wood=(2., (.3, .2, .1), 20, .25), fibre=(2., (.4, .3, .2), 12, .12), metal=(.5, (.1, .1, .1), 160., 1., ('Bronze_e', 1.)), glass=(1., (.8, .5, .2), 60, .5), cloth=(4., (.4, .1, .1), 10, .08), goods=(2., (.4, .3, .2), 40, .35)); mesh.TILE.update(paving=3., lime=4., water=4.)
    return {f'{i}_{k}': v for i in LOOKS for k, v in kind.items()} | dict(paving=(3., (.4, .35, .3), 20, .2), lime=(4., (.7, .6, .45), 12, .1), water=(4., (.030, .042, .034), 90, .9))


def host(name, i, folk):
    """What a piece hangs from or leans on in its picture."""
    m = mesh.Mesh(); post = lambda x, y, h, r=.06: works.pole(m, (x, y, -.1), (x, y, h), r, folk.WOOD, seed=i); bar = lambda a, b, r=.045: works.pole(m, a, b, r, folk.WOOD, seed=i+5)
    if name == 'cloth':
        for y, z in ((1., 2.45), (-1., 2.0)):
            for x in (-1.42, 1.42): post(x, y, z+.12)
            if y > 0 or i < 2: bar((-1.55, y+.02, z-.052), (1.55, y+.02, z-.052))
        for x in (-1.42, 1.42):
            for y, z in ((1., 2.45), (-1., 2.0)): craft.rope(m, [(x, y, z), (x*.92, y, z)], .010, folk.FIBRE, sides=4); craft.turns(m, (x, y, z), (0, 0, 1), .125, .125, 3, .010, folk.FIBRE)
    elif name == 'mat' and i < 2:
        for x in (-.95, .95): post(x, .03, 2.25)
        bar((-1.05, .03, 2.13), (1.05, .03, 2.13), .035)
        for x in (-.6, 0, .6): craft.turns(m, (x, .02, 2.105), (1, 0, 0), .09, .13, 3, .009, folk.FIBRE)
    elif name == 'lantern' and i == 2:
        for x in (-.75, .75): post(x, 0, 2.95, .08)
        craft.member(m, (-.95, 0, 2.56), (.95, 0, 2.56), .12, .12, folk.WOOD, 'beam0', arris=.008)
    return m


VIEW = dict(cloth=(3.4, (0, -9., 1.8)), mat=(2.5, (0, -7.5, 1.8)), canopy=(4.3, (0, -12.5, 3.3)), screen=(2.6, (0, -7.8, 1.7)), lantern=(1.7, (0, -5.4, 1.9)), basket=(.84, (0, -2.7, 1.35)), jar=(.86, (0, -2.9, 1.25)), sack=(.84, (0, -2.7, 1.25)),
            crate=(1.1, (0, -3.1, 1.45)), barrel=(.92, (0, -3.2, 1.6)), pile=(1.5, (-1.4, -4.6, 2.)), boat=(2.7, (0, -9., 4.2)), jetty=(9.5, (1., -13., 4.6)), ladder=(1.4, (-1.6, -7., 1.7)), stairs=(5.2, (.5, -12.5, 2.9)))


def frame(eye, seen, size, edge=.93):
    """The aim, the lens and the picture's size that just hold every point of `seen`: no wider sky or floor than they need."""
    E, P = np.array(eye, float), np.array(seen); aim = (P.min(0)+P.max(0))/2
    for _ in range(12):
        f = craft.unit(aim-E); x = craft.unit(np.cross(f, (0, 0, 1))); y = np.cross(x, f); D = P-E; d = D @ f; u, v = D @ x/d, D @ y/d; aim = aim+d.mean()*(x*(u.min()+u.max())/2+y*(v.min()+v.max())/2)
    wide, high = np.ptp(u), np.ptp(v); size = (size[0], int(np.clip(size[0]*(high/wide)*1.12, .42*size[0], size[1])))
    return tuple(aim), float(18*edge/max(wide/2, high/2*size[0]/size[1])), size


def look(out, names, size=(1600, 890), spp=20):
    from lite.show import Stage
    for name in names or SUBJECTS:
        gap, eye = VIEW[name]; wet = name in ('boat', 'jetty'); K = skins(); S_ = Stage(K, cutout=[k for k in K if k.endswith('cloth')], maps=out, sun=(42, 215), sky=1.1); g = mesh.Mesh()
        for k in K:          # the light in a lamp's panes, for the picture alone
            if k.endswith('glass'):
                m = S_.material(k); n, l = m.node_tree.nodes, m.node_tree.links; t = n.new('ShaderNodeTexImage'); t.image = S_.b.data.images.load(str(out/f'{k}_g.png')); p = n['Principled BSDF']; l.new(t.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = .9
        if wet: g.quad('water', (-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0))
        else:
            for x in range(-5, 5):
                for y in range(-4, 5): g.quad('paving', (x*3, y*3, 0), (x*3+3, y*3, 0), (x*3+3, y*3+3, 0), (x*3, y*3+3, 0), [(0, 0), (1, 0), (1, 1), (0, 1)])
        back = dict(lantern=0., ladder=0., mat=1.6, screen=1.5, basket=.75, jar=.7, sack=.7, crate=.8, barrel=.8, pile=1.3, cloth=2.2, canopy=3., stairs=1.8).get(name)
        if back is not None: g.quad('lime', (-16, back, 0), (16, back, 0), (16, back, 4), (-16, back, 4), [(0, 0), (8, 0), (8, 1), (0, 1)]) if name != 'ladder' else g.quad('lime', (-16, back, 0), (16, back, 0), (16, back, 4), (-16, back, 4), [(0, 0), (8, 0), (8, 1), (0, 1)])
        fires, seen = [], []
        for i, f in enumerate(SUBJECTS[name]):
            made = f(**({'floor': True} if name == 'stairs' else {})); folk = S if any(k.startswith(B) for k in (made[0] if isinstance(made, tuple) else made).parts) else T; x = (i-1)*gap; y, z, a = 0., 0., 0.
            if name == 'boat': a = -.9
            if name == 'stairs': a = math.pi*(i != 1)
            if name == 'stairs':          # its closed side stands against a wall, as the plan means it to
                p, q = made.bounds(); y = back-.02-(q[1] if i == 1 else -p[1])
                if i == 1: e = x+q[0]+.02; [g.quad('lime', (u, v, 0), (r, s, 0), (r, s, 3.4), (u, v, 3.4), [(0, 0), (.7, 0), (.7, .85), (0, .85)]) for u, v, r, s in ((e, back, e, y+p[1]-.1), (e, y+p[1]-.1, e+.35, y+p[1]-.1), (e+.35, y+p[1]-.1, e+.35, back))]; g.quad('lime', (e, y+p[1]-.1, 3.4), (e+.35, y+p[1]-.1, 3.4), (e+.35, back, 3.4), (e, back, 3.4), [(0, 0), (.1, 0), (.1, .7), (0, .7)])
            if name == 'jetty': x, y, a = (-6.8, -1.8, 5.6)[i], 3., -1.05
            if name == 'lantern': z = (2.05, 0, 2.5)[i]; y = (0, -.9, -.5)[i]
            if name == 'pile': a = .15
            if isinstance(made, tuple): made, ff = made; fires += wares.burn(ff, f'{name}-{i}', (x, y, z), a)
            m = mesh.Mesh().add(made); m.add(host(name, i, folk), (0, 0, -z)); S_.piece(f'{name}{i}', m.merged()); S_.place(f'{name}{i}', (x, y, z), a); (p, q), (c, n) = made.bounds() if name == 'cloth' else m.bounds(), (math.cos(a), math.sin(a)); seen += [(x+c*u-n*v, y+n*u+c*v, max(z+w, 0)) for u in (p[0], q[0]) for v in (p[1], q[1]) for w in (p[2], q[2])]
        S_.piece('ground', g.merged()); S_.place('ground')
        if fires: from lite import fire; bad = fire.faults(fires); assert not bad, bad; fire.draw(S_.b, fires, lit=True)
        S_.shoot(out/f'{name}.jpg', eye, *frame(eye, seen, size), spp)


if __name__ == '__main__':
    do, out = sys.argv[1], Path(sys.argv[2]).resolve(); out.mkdir(parents=True, exist_ok=True)
    sheets(out) if do == 'sheets' else look(out, sys.argv[3:]) if do == 'look' else look(out, sys.argv[3:], (1100, 610), 14)
