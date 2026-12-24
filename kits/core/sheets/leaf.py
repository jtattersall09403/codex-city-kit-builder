"""Leaves for every city, cut out of one sheet: a bush, a fern, tall grass, a palm frond, a flowering climber, ivy and two
hanging curtains, and the three pictures a climber is built of. Eight cells, one draw however many plants stand together.

    from sheets import leaf
    colour, height, shine, metres, alpha = leaf.leaf(leaf.Leaf(low=(52, 74, 34), high=(120, 140, 66)))
    u0, v0, u1, v1 = leaf.CELLS['fern']             # v from the sheet's TOP; roots at v1, and at v0 for what hangs

From Thorn's streets (the plants, the flowers) and Tsonac's (the curtains, the colour that runs on under the cut).
* Every leaf has its own depth: deep ones dark, near ones pale. A flat green cut-out never looks full.
* Light must pass through: use a two sided material, and point the card's normals up and outward from the plant.
* What grows from earth (a pot's plant, a fern, a shrub, a tree, a Hist) is the game's own, asked for by a row: docs/plant-kit.md.
* Climbers and what hangs over a wall are made, by lite/climber.py, from `mat`, `trails` and `posy`.
"""
from dataclasses import dataclass, replace
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from .field import noise
from .masonry import lin

METRES = 2.
PLANTS = ('bush', 'fern', 'grass', 'palm', 'flower', 'ivy', 'curtain', 'beard')        # and 'broad', 'bloom', 'mat', 'trails', 'posy': see Leaf.plants
CLIMBER = ('mat', 'trails', 'posy', 'mat2')             # what lite/climber.py lays: Leaf(plants=CLIMBER + four more)


def cells(look=None):
    return {k: (i % 4 / 4, i // 4 / 2, i % 4 / 4 + .25, i // 4 / 2 + .5) for i, k in enumerate(look.plants if look else PLANTS)}


CELLS = cells()
HANG = ('bloom', 'flower', 'ivy', 'curtain', 'beard')
FORMS = dict(heart=((0, .06, .22, .48, .76, 1.), (.10, .62, 1., .80, .36, 0), .46), lance=((0, .12, .36, .66, .86, 1.), (.10, .62, 1., .74, .34, 0), .24),
             lobed=((0, .08, .24, .40, .52, 1.), (.12, .70, 1., .50, .58, 0), .54), bract=((0, .14, .36, .62, .84, 1.), (.16, .74, 1., .94, .60, .10), .86))          # places along a leaf, half widths there, width to length


@dataclass(frozen=True)
class Leaf:
    low: tuple = (50, 70, 32)           # deep, shaded leaves
    high: tuple = (124, 142, 66)        # near, sunlit leaves
    stem: tuple = (84, 66, 44)
    bloom: tuple = (196, 60, 96)
    tip: tuple = (150, 132, 74)         # dry ends
    broad: float = 1.                   # width of the leaves: .6 for a dry place, 1.6 for a swamp
    full: float = 1.                    # how many
    dry: float = .15                    # share of dry leaves
    flowers: float = .5
    plants: tuple = PLANTS              # any eight. 'broad' is a clump of wide leaves from the ground, 'bloom' a wall of flowers, 'mat' a
    #                                     ragged mass of leaf, 'mat2' another, 'trails' two hanging shoots side by side, 'posy' two sprays of flower
    size: float = 1.                    # a climber's leaf: 1 is 7 cm, 1.8 a big jungle leaf
    form: str = 'heart'                 # a climber's leaf: heart, lance or lobed
    seed: int = 1


of = replace


def leaf(look=Leaf(), n=1024):
    k = 2 * n
    r = np.random.default_rng(look.seed * 100 + 17)
    col, cut, deep = Image.new('RGB', (k, k), look.low), Image.new('L', (k, k), 0), Image.new('L', (k, k), 0)
    D = [ImageDraw.Draw(i) for i in (col, cut, deep)]
    low, high, tip = [np.array(c, float) for c in (look.low, look.high, look.tip)]

    def tone(z, dry=True):
        c = low + (high - low) * z ** 1.2
        if dry and r.random() < look.dry:
            c = c * .4 + tip * .6 * (.6 + .5 * z)
        return np.clip(c * r.uniform(.88, 1.12), 0, 255)

    def blade(x, y, a, L, w, z, c=None, bend=0., box=None):
        """A pointed leaf from its foot, with a lit half and a rib. Pixels of the double sheet; a: 0 right, 90 degrees down."""
        w = w * look.broad
        t = np.array((0, .18, .42, .70, 1.))
        m = np.array((.12, .75, 1., .62, 0)) * w
        ang = a + bend * t
        px, py = x + L * t * np.cos(ang), y + L * t * np.sin(ang)
        nx, ny = -np.sin(ang), np.cos(ang)
        up = [(px[i] + nx[i] * m[i], py[i] + ny[i] * m[i]) for i in range(5)]
        dn = [(px[i] - nx[i] * m[i], py[i] - ny[i] * m[i]) for i in range(5)]
        pts = up + dn[::-1]
        if box and (min(p[0] for p in pts) < box[0] or max(p[0] for p in pts) > box[2] or min(p[1] for p in pts) < box[1] or max(p[1] for p in pts) > box[3]):
            return
        c = tone(z) if c is None else np.asarray(c, float)
        mid = [(px[i], py[i]) for i in range(5)]
        D[0].polygon(pts, fill=tuple(int(v) for v in c * .86))
        D[0].polygon(up + mid[::-1], fill=tuple(int(min(v, 255)) for v in c * 1.10))
        if w > 5:
            D[0].line(mid, fill=tuple(int(min(v, 255)) for v in c * 1.28), width=max(1, int(w / 7)))
        D[1].polygon(pts, fill=255)
        D[2].polygon(pts, fill=int(40 + 150 * z))
        D[2].polygon(up + mid[::-1], fill=int(75 + 180 * z))

    def stalk(pts, w, z=.3, c=None):
        c = np.array(look.stem if c is None else c) * (.7 + .5 * z)
        pts = [tuple(map(float, p)) for p in pts]
        for d, v in zip(D, (tuple(int(q) for q in c), 255, int(40 + 160 * z))):
            d.line(pts, fill=v, width=max(1, int(w)), joint='curve')

    def lamina(x, y, a, L, z, c=None, form=None, fold=0., box=None):
        """One leaf of a climber: its shadow on what lies beneath, a lit and a shaded half, ribs. fold: -1 to 1, how far it is turned."""
        t, m, wide = [np.array(q) for q in FORMS[form or look.form]]
        m = m * L * wide * .5 * (look.broad if c is None else 1.)
        ang = a + r.normal(0, .28) * t
        px, py = x + L * t * np.cos(ang), y + L * t * np.sin(ang)
        nx, ny = -np.sin(ang), np.cos(ang)
        up, dn = [np.stack([px + g * nx * m, py + g * ny * m], 1) for g in (1 - max(fold, 0), -(1 + min(fold, 0)))]
        ring, mid = np.concatenate([up, dn[::-1]]), np.stack([px, py], 1)
        if box and (ring.min(0) < box[:2]).any() | (ring.max(0) > box[2:]).any():
            return
        P = lambda q: [tuple(v) for v in q.tolist()]
        C = lambda q: tuple(int(v) for v in np.clip(q, 0, 255))
        c = tone(z) if c is None else np.asarray(c, float)
        D[0].polygon(P(ring + [L * .05, L * .10]), fill=C(np.array(look.low) * .42 if form is None else c * .5))        # colour only: it shows where a leaf is under it
        lit, dim = (up, dn) if ny[2] * .7 + nx[2] * .7 < 0 else (dn, up)
        D[0].polygon(P(ring), fill=C(c * .80))
        D[0].polygon(P(np.concatenate([lit, mid[::-1]])), fill=C(c * 1.12))
        for i in (1, 2, 3):
            for q in (up, dn):
                D[0].line(P(np.stack([mid[i], q[i + 1] * .8 + mid[i + 1] * .2])), fill=C(c * (1.24 if q is lit else .94)), width=max(1, int(L / 34)))
        D[0].line(P(mid), fill=C(c * 1.32 + 8), width=max(1, int(L / 22)))
        D[1].polygon(P(ring), fill=255)
        D[2].polygon(P(ring), fill=int(30 + 150 * z))
        D[2].polygon(P(np.concatenate([lit, mid[::-1]])), fill=int(70 + 180 * z))

    W, T = k / 4, k / 2                                     # one cell, in pixels: W is half a metre
    leaf7 = .07 / METRES * k * look.size                    # a climber's leaf in pixels
    for name, (u0, v0, _, _) in cells(look).items():
        x0, y0 = u0 * k, v0 * k
        box = (x0 + 8, y0 + 8, x0 + W - 8, y0 + T - 8)
        cx, foot, top = x0 + W / 2, y0 + T - 10, y0 + 9
        N = lambda q: int(q * look.full)
        if name == 'bush':
            for i in range(9):
                a = -np.pi / 2 + r.uniform(-.75, .75)
                stalk([(cx, foot), (cx + .5 * T * np.cos(a) * .5, foot - .45 * T), (cx + T * .5 * np.cos(a), foot + T * .8 * np.sin(a))], 9)
            for z in np.sort(r.random(N(430))):
                d, a = np.sqrt(r.random()), r.uniform(0, 2 * np.pi)
                x, y = cx + d * W * .43 * np.cos(a), foot - T * .50 + d * T * .46 * np.sin(a)
                blade(x, y, np.arctan2(y - (foot - T * .3), x - cx) + r.normal(0, .5), W * r.uniform(.10, .17), W * .026, z, box=box)
        elif name == 'fern':
            fronds = sorted((r.random(), i) for i in range(N(15)))
            for z, i in fronds:
                a = -np.pi / 2 + (i / max(1, N(15) - 1) - .5) * 2.1 + r.normal(0, .07)
                L = T * r.uniform(.66, .95) * (1 - .30 * abs(np.cos(a)))
                t = np.linspace(0, 1, 30)
                px, py = cx + L * t * np.cos(a) * .62, foot + L * (t * np.sin(a) + .30 * t ** 3 * abs(np.cos(a)))
                stalk(zip(px, py), 5, z, look.low)
                for j in range(3, 30):
                    b = np.arctan2(py[j] - py[j - 1], px[j] - px[j - 1])
                    for s in (-1, 1):
                        blade(px[j], py[j], b + s * 1.15, W * .20 * np.sin(np.pi * t[j] ** .7) + 4, W * .012, z * .9 + .1, box=box)
        elif name == 'grass':
            for z in np.sort(r.random(N(150))):
                blade(x0 + W * r.uniform(.10, .90), foot, -np.pi / 2 + r.normal(0, .10), T * r.uniform(.45, .97), W * .011, z, bend=r.normal(0, .38), box=box)
        elif name == 'broad':
            for z in np.sort(r.random(N(46))):
                a = r.uniform(-1.2, 1.2)
                blade(cx + W * r.uniform(-.10, .10), foot - T * r.uniform(0, .08), -np.pi / 2 + .75 * a, T * r.uniform(.42, .86) * (1 - .35 * abs(a) / 1.2), W * .055, z, bend=.45 * a, box=box)
        elif name == 'bloom':                               # masses of flower that spill down a wall, with leaf between them
            lobes = [(r.uniform(.22, .78), r.uniform(.10, .72), r.uniform(.14, .24), r.uniform(.09, .20)) for _ in range(9)] + [(.5, .10, .42, .10)]
            for z in np.sort(r.random(N(3200))):
                u, v = r.random(2)
                if max(1 - ((u - a) / b) ** 2 - ((v - c) / d) ** 2 for a, c, b, d in lobes) < .2 + .4 * r.random():
                    continue
                x, y, t = x0 + W * u, y0 + T * v, r.uniform(0, 6.28)
                if r.random() > .35 + look.flowers * .55:
                    blade(x, y, t, W * .085, W * .018, z * .6, box=box)
                    continue
                c = np.clip(np.array(look.bloom) * (.55 + .6 * z) * r.uniform(.9, 1.15), 0, 255)
                for j in range(3):
                    blade(x, y, t + j * 2.09, W * .050, W * .017 / look.broad, z, c, box=box)
        elif name in ('mat', 'mat2'):                       # a mass of leaf half a metre by one, shoots down it, ragged all round and holed
            lobes = [(.5 + r.uniform(-.14, .14), v, r.uniform(.30, .44), r.uniform(.12, .18)) for v in np.linspace(.12, .88, 7)]
            for i in range(7):
                q = np.linspace(.04, r.uniform(.6, .95), 12)
                stalk(zip(x0 + W * (.5 + r.uniform(-.22, .22) + .07 * np.sin(q * 7 + i)), y0 + T * q), 5, .25)
            gaps = [(*r.uniform((.2, .1), (.8, .9)), r.uniform(.02, .05)) for _ in range(8)]
            for z in np.sort(r.random(N(900 / look.size ** 1.7))):
                u, v = r.random(2)
                d = max(1 - ((u - a) / b) ** 2 - ((v - c) / e) ** 2 for a, c, b, e in lobes)
                if d < .55 * r.random() or min(np.hypot((u - a) * W, (v - b) * T) - c * W * 1.6 for a, b, c in gaps) < 0:
                    continue
                lamina(x0 + W * u, y0 + T * v, np.pi / 2 + r.normal(0, .8), leaf7 * r.uniform(.65, 1.25), z * (.55 + .45 * min(d * 2, 1)), fold=r.normal(0, .35), box=box)
        elif name == 'trails':                              # two shoots, one in each half of the cell, thick above and one leaf wide at the tip
            for side in (.25, .75):
                q = np.linspace(0, 1, 40) * .97 * T
                px = x0 + W * (side + .05 * np.sin(q / T * 9 + side * 9) * q / T)
                half = (x0 + W * (side - .24), box[1], x0 + W * (side + .24), box[3])
                stalk(zip(px, top + q), 5, .35)
                Q = []
                for v in np.arange(0, .955, .026 * look.size ** .5):
                    for s in (-1, 1):
                        g = 1.1 - .55 * v
                        Q.append((r.random(), v + r.uniform(-.008, .008), s, g))
                        if v < .62 and r.random() < .75 - v:
                            Q.append((r.random() * .6, v, s * r.uniform(.2, 1), g))
                for z, v, s, g in sorted(Q):
                    lamina(np.interp(v * T, q, px) + s * W * .02, top + v * T, np.pi / 2 - s * r.uniform(.35, 1.15), min(leaf7 * g * r.uniform(.8, 1.1), W * .2), z * .8 + .2, fold=r.normal(0, .35), box=half)
        elif name == 'posy':                                # two sprays of papery flower, one above the other, a few leaves behind each
            for mid in (.25, .75):
                part = (box[0], y0 + T * (mid - .245), box[2], y0 + T * (mid + .245))
                knots = [(.5 + r.normal(0, .13), mid + r.normal(0, .07), r.uniform(.11, .20)) for _ in range(9)]
                for i in range(N(34)):
                    a, b, e = knots[i % 9]
                    lamina(x0 + W * (a + r.normal(0, .12)), y0 + T * (b + r.normal(0, .06)), r.uniform(0, 6.28), leaf7 * r.uniform(.7, 1.1), .25 * r.random(), box=part)
                for z in np.sort(r.random(N(170))):
                    a, b, e = knots[int(r.integers(9))]
                    t, d = r.uniform(0, 6.28), e * np.sqrt(r.random())
                    x, y, t = x0 + W * (a + d * np.cos(t)), y0 + T * (b + d * .55 * np.sin(t)), r.uniform(0, 6.28)
                    c = np.array(look.bloom) * (.42 + .62 * z) * r.uniform(.88, 1.12)
                    c = c + (255 - c) * .16 * max(0, z - .7) / .3               # old bracts pale where the sun takes them
                    flat = r.uniform(.55, 1.)
                    for j in range(3):
                        g = t + j * 2.09 + r.normal(0, .12)
                        lamina(x, y, np.arctan2(np.sin(g) * flat, np.cos(g)), .046 / METRES * k * np.hypot(np.cos(g), np.sin(g) * flat), z, c, 'bract', r.uniform(-.2, .2), part)
                    if z > .5:
                        D[0].ellipse([x - 5, y - 5, x + 5, y + 5], fill=(236, 222, 176))
        elif name == 'palm':                                # one frond, seen from above, foot at the bottom
            t = np.linspace(0, 1, 46)
            px, py = cx + W * .05 * np.sin(2 * t), foot - T * .96 * t
            stalk(zip(px, py), 11, .9, look.high)
            for j in range(4, 46):
                for s in (-1, 1):
                    z = r.uniform(.3, 1)
                    blade(px[j], py[j], -np.pi / 2 + s * (1.10 - .55 * t[j]) + r.normal(0, .06), W * .50 * np.sin(np.pi * (.16 + .80 * t[j])) ** .8, W * .017, z, bend=-s * .10, box=box)
        else:
            count = dict(flower=13, ivy=12, curtain=20, beard=34)[name]
            ends = []
            for i in range(N(count)):
                x = x0 + W * r.uniform(.12, .88)
                L = T * r.uniform(.25, .97) * (1 - .5 * abs((x - cx) / W) ** 1.0)
                ph = r.uniform(0, 6)
                y = np.linspace(0, L, 40)
                px = x + W * .035 * np.sin(y / T * 9 + ph) * (y / L)
                stalk(zip(px, top + y), 4 if name != 'beard' else 3, .35)
                ends.append((px, y, L))
            Q = []
            for px, y, L in ends:
                step = dict(flower=17, ivy=19, curtain=15, beard=11)[name]
                for _ in range(int(L / step)):
                    q = r.uniform(0, L)
                    Q.append((r.random(), np.interp(q, y, px) + r.normal(0, W * .03), top + q, 1.15 - .45 * q / T))
            for _ in range(N(120)):                         # full where it spills over the wall
                Q.append((r.random(), x0 + W * r.uniform(.1, .9), top + r.uniform(0, T * .08), 1.2))
            for z, x, y, g in sorted(Q):
                down = np.pi / 2 + r.normal(0, .75)
                if name == 'flower' and r.random() < look.flowers:
                    c = np.array(look.bloom) * (.62 + .5 * z)
                    for j in range(5):
                        blade(x, y, j * 1.257 + z * 6, W * .032 * g, W * .013 / look.broad, z, np.clip(c * r.uniform(.9, 1.15), 0, 255), box=box)
                elif name == 'ivy':
                    for s in (-.75, 0, .75):
                        blade(x, y, down + s, W * (.085 if s else .11) * g, W * .024, z, box=box)
                elif name == 'beard':
                    blade(x, y, np.pi / 2 + r.normal(0, .2), W * .16 * g, W * .006, z, box=box)
                else:
                    blade(x, y, down, W * .10 * g, W * .024, z, box=box)
    col, cut, deep = [i.resize((n, n), Image.LANCZOS) for i in (col, cut, deep)]
    a = np.asarray(cut, 'f4') / 255
    near = ndi.distance_transform_edt(a < .5, return_distances=False, return_indices=True)
    c, h = lin(np.asarray(col, 'f4'))[near[0], near[1]], ndi.gaussian_filter(np.asarray(deep, 'f4') / 255, .8)[near[0], near[1]]
    c = c * (1 + .08 * noise(look.seed + 5, 40, 400, .4, shape=(n, n)))[..., None]
    return c.clip(0, 1), (h * .010).astype('f4'), np.full((n, n), .16, 'f4'), METRES, a
