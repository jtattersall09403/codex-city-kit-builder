"""The beds of Tsonac: our own frames with their bedding on them, whole, for the game to lie people down in.

    python cities/tsonac/interior/beds.py            # writes kits/core/furnish/made/tsonac.json, the words a furnish.json uses for them

Each stands on the floor at its middle with its head at +y. What a person needs of a bed was measured in the game's own thirteen (lead-table, pull request 4):
a surface 0.50 to 0.57 m high, 0.70 by 1.85 m to lie on, a pillow 0.72 to 0.74 m from the middle, one plain solid, and level floor on the side they get on from.
"""
import json, sys
from functools import lru_cache
from math import pi, sin
from pathlib import Path

HERE = Path(__file__).resolve()
ROOT = HERE.parents[3]
if __name__ == '__main__':
    sys.path[:0] = [str(ROOT / 'cities/tsonac'), str(ROOT / 'kits/core')]
import numpy as np                                      # noqa: E402
from roomcell.mesh import Piece                         # noqa: E402
from interior import soft as S                          # noqa: E402

W, L, Z = .86, 2.04, .425                               # the frame, and how high the mattress lies in it
MAT = .10
OUT = ROOT / 'kits/core/furnish/made/tsonac.json'
TRIED = 'tried first: sleeping pallet, narrow bed, cot. One household after another had the same bed, and none is of this city\'s make'
# word: frame, bedding, seed, who it suits
BEDS = {
    'pegged bed': ('pegged', 'made', 0, 'a household that keeps its things in order'),
    'pegged bed left open': ('pegged', 'thrown', 1, 'somebody who was up before light'),
    'pegged bed for a guest': ('pegged', 'lent', 2, 'whoever comes: a lodger, a child, a kinsman'),
    'pole bed': ('pole', 'skin', 3, 'a hunter or a raft-hand'),
    'pole bed left open': ('pole', 'thrown', 4, 'a labourer between shifts'),
    'stepped bed': ('stepped', 'made', 5, 'an elder, or the head of an old house'),
    'stone bed': ('stone', 'thrown', 6, 'a watch house or a gallery: it cannot be carried off'),
    'stone bed for a guest': ('stone', 'lent', 7, 'a gallery of strangers')}


def _pegged(p):
    """Squared posts, rails tenoned through them and pegged, a plank between the head posts, cord wound round the rails to carry the mattress."""
    x, y, t = W / 2 - .040, L / 2 - .042, .040
    for sx in (-1, 1):
        for sy in (-1, 1):
            top = Z + (.44 if sy > 0 else .19)
            p.box('timber', sx * x - t, sy * y - t, 0, sx * x + t, sy * y + t, top, .012, 'z', taper=.004)
            p.box('timber', sx * x - .018, sy * (y + t) - .012, Z - .085, sx * x + .018, sy * (y + t) + .012, Z - .035, .004)      # the tenon's end
        p.box('timber', sx * (x - .006) - .022, -y + t, Z - .10, sx * (x - .006) + .022, y - t, Z + .012, .010, 'yY')
        for yy in np.linspace(-y + .28, y - .28, 3):
            for d in (-.016, .016):
                S.ring(p, (sx * (x - .006), yy + d, Z - .044), (1, 0, 0), (0, 0, 1), .034, .020, .008, 6, squash=1.75)
    for sy in (-1, 1):
        p.box('timber', -x + t, sy * (y - .006) - .022, Z - .10, x - t, sy * (y - .006) + .022, Z + .012, .010, 'xX')
    p.box('timber', -x + t, y - .020, Z + .13, x - t, y + .014, Z + .36, .010, 'xX')
    _slats(p, x, y)


def _pole(p):
    """Poles as they were cut, lashed where they cross; the head is two poles with cord wound between them."""
    x, y = W / 2 - .045, L / 2 - .05
    for sx in (-1, 1):
        for sy in (-1, 1):
            top = Z + (.40 if sy > 0 else .15)
            S.crooked(p, (sx * x, sy * y, 0), (sx * (x - .01), sy * y, top), .038, .032, 7, .008)
            S.lash(p, (sx * x, sy * y, Z - .035), (1, 0, 0), (0, 0, 1), .032, .034, tail=.10 if sx * sy > 0 else 0)
        S.crooked(p, (sx * (x - .035), -y - .07, Z - .03), (sx * (x - .035), y + .07, Z - .03), .032, .028, 7, .006)
    for sy in (-1, 1):
        S.crooked(p, (-x - .05, sy * (y - .055), Z - .035), (x + .05, sy * (y - .055), Z - .035), .030, .027, 7, .004)
    for z in (Z + .16, Z + .34):
        S.crooked(p, (-x - .06, y - .035, z), (x + .06, y - .035, z + .012), .024, .020, 6, .006)
    for i in range(9):
        a = -x + .07 + (2 * x - .14) * i / 8
        S.bent(p, [(a, y - .062, Z + .13), (a + .012 * (-1) ** i, y - .066, Z + .25), (a, y - .060, Z + .375)], .008, .008, 4, 'bits', (1, .95, .84), lambda s, k: (.55 + s, .06 + .03 * k), False)
    _slats(p, x, y)


def _stepped(p):
    """An old house's bed: broad boards, feet cut like the foot of a temple, and a head board stepped as its roof is, each step picked out in red and jade."""
    x, y = W / 2 - .03, L / 2 - .03
    for sx in (-1, 1):
        p.box('timber', sx * x - .026, -y, Z - .17, sx * x + .026, y, Z + .035, .010)
        for sy in (-1, 1):
            for k, (d, a, b) in enumerate(((.085, 0, .07), (.065, .07, .15), (.045, .15, Z - .17))):
                p.box('timber', sx * (x - .035) - d * .75, sy * (y - .07) - d, a, sx * (x - .035) + d * .75, sy * (y - .07) + d, b, .008, 'z' if not k else '')
        for a, b, c in ((-.115, -.095, (.55, .20, .15)), (-.085, -.065, (.25, .45, .38))):
            q = [(sx * (x + .0268), -y + .06, Z + a), (sx * (x + .0268), y - .06, Z + a), (sx * (x + .0268), y - .06, Z + b), (sx * (x + .0268), -y + .06, Z + b)]
            p.face('plaster', q if sx > 0 else q[::-1], tint=c)
    p.box('timber', -x, -y - .024, Z - .17, x, -y + .024, Z + .10, .010, 'xX')
    steps = ((x + .025, .02), (.31, .28), (.20, .41), (.10, .51), (.10, .56))
    for k, ((w, a), (_, b)) in enumerate(zip(steps, steps[1:])):
        p.box('timber', -w, y - .024, Z + (a if k else -.17), w, y + .024, Z + b, .010)
        for s, z, c in ((-1, b - .055, (.55, .20, .15)), (-1, b - .032, (.25, .45, .38))):
            q = [(-w + .025, y - .0255, Z + z), (w - .025, y - .0255, Z + z), (w - .025, y - .0255, Z + z + .015), (-w + .025, y - .0255, Z + z + .015)]
            p.face('plaster', q, tint=c)
    _slats(p, x, y)


def _stone(p):
    """A sleeping bench of dressed blocks: two courses, a raised stone at the head, and a timber kerb that holds the mattress on."""
    r = p.rng
    x, y = W / 2, L / 2
    y0 = -y
    for i, n in enumerate((.70, .62, .72)):
        g = .004
        p.box('slab', -x + .02, y0 + g, 0, x - .02, y0 + n - g, Z - .13, .022, 'z', jit=.008, tint=(r.uniform(.84, .96),) * 3)
        y0 += n
    p.box('slab', -x - .01, -y - .01, Z - .125, x + .01, y + .01, Z, .024, jit=.007, tint=(.97, .95, .91))
    p.box('slab', -x + .01, y - .12, Z - .004, x - .01, y + .005, Z + .24, .035, 'z', jit=.012, taper=.018, tint=(.93, .90, .85))
    for s in (-1, 1):
        p.box('timber', s * (x - .030) - .020, -y + .03, Z - .002, s * (x - .030) + 0.020, y - .125, Z + .045, .008, 'z')
    p.box('timber', -x + .05, -y + .025, Z - .002, x - .05, -y + .062, Z + .045, .008, 'zxX')


def _slats(p, x, y):
    for i in range(4):                                  # the mattress hides them but for their ends
        yy = -y + .20 + (2 * y - .40) * i / 3
        p.box('timber', -x + .02, yy - .045, Z - .028, x - .02, yy + .045, Z - .006, 0, 'xXZ')


@lru_cache(None)
def bed(word):
    frame, style, seed, _ = BEDS[word]
    p = Piece('Bed-' + '-'.join(w.capitalize() for w in word.replace(' bed', '').split()))
    dict(pegged=_pegged, pole=_pole, stepped=_stepped, stone=_stone)[frame](p)
    stone = frame == 'stone'
    w, l = W - .11, 1.88 if not stone else 1.85
    mid = (0 if not stone else -.03)
    a, b = ('blanket-a', 'blanket-b')[::1 if seed % 2 == 0 else -1]
    straw = ((1, .98, .94), (.92, .88, .80), (.98, .92, .78))[seed % 3]
    top, foot = MAT * .97, -l / 2
    with p.at(0, mid, Z):
        S.mattress(p, w, l, MAT, seed, straw)
        py = .735 - mid if not stone else .72
        if style in ('thrown', 'lent'):
            S.roll(p, w * .86, .074, (0, py, top - .012), straw)
        else:
            S.cushion(p, w * .86, .35, .14, (.01, py, top - .015), .05, b)
        e = dict(cloth=a, seed=seed, rail=.062)
        if style == 'thrown':
            S.throw(p, w, top, -.32, 1.9, .90, y=-.04, slew=.28 * (1 if seed % 4 else -1), down=(.36, .22), **e)
            S.folded(p, w * .74, .27, .040, 2, (.02, foot + .20, top), .08, b)
        elif style == 'made':
            S.throw(p, w, top, -.32, 1.9, 1.14, y=-.14, slew=.03, down=(.30, .27), gather=.05, soft=.012, **e)
            S.folded(p, w * .84, .29, .030, 2, (0, foot + .22, top + .012), -.03, b)
        elif style == 'lent':
            S.throw(p, w, top, -.32, .80, .80, y=foot + .52, slew=.05, down=(.24, .30), gather=.06, soft=.016, **e)       # the guest's own blanket over the foot, as it is left ready
            S.folded(p, w * .80, .24, .040, 2, (0, foot + .98, top + .006), -.04, b)
        else:
            S.throw(p, w, top, -.32, 1.9, .84, y=.12, slew=.10, down=(.26, .30), **e)
            S.pelt(p, w, top + .012, foot + .52, a=.08, seed=seed, rail=.062)
    p.solid(-W / 2, -L / 2, 0, W / 2, L / 2, Z + MAT)
    high = dict(pegged=.44, pole=.40, stepped=.52, stone=.24)[frame]
    p.solid(-W / 2, L / 2 - .10, 0, W / 2, L / 2, Z + high)
    return p


def row(word):
    """The bed as the furnishing's table has every piece: its outline in slices, and how it is used."""
    import hashlib
    import shapely
    p = bed(word)
    T = np.array([t[0] for q in p.tri.values() for t in q])
    lo, hi = T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0)
    layers = []
    for a, b in ((0, .05), (.05, .30), (.30, .62), (.62, float(hi[2]))):
        parts = []
        for t in T[(T[..., 2].min(1) < b) & (T[..., 2].max(1) > a)]:
            pts = []
            for i in range(3):                          # the triangle's own cut between the two heights
                u, v = t[i], t[(i + 1) % 3]
                for z in (a, b):
                    if (u[2] - z) * (v[2] - z) < 0:
                        pts.append((u + (v - u) * (z - u[2]) / (v[2] - u[2]))[:2])
                if a <= u[2] <= b:
                    pts.append(u[:2])
            if pts:
                parts.append(shapely.MultiPoint(np.array(pts)).convex_hull.buffer(.008, quad_segs=1))
        g = shapely.unary_union(parts).simplify(.012) if parts else None
        if g is not None and not g.is_empty:
            layers.append(dict(z=[a, round(b, 3)], outlines=[np.round(np.array(q.exterior.coords)[:-1], 3).tolist() for q in shapely.get_parts(g) if q.area > .0004]))
    q = np.concatenate([np.array(o) for l in layers for o in l['outlines']])
    size, mid = np.ptp(q, 0), (q.max(0) + q.min(0)) / 2
    body = dict(form=f'made:tsonac:{p.key}', model=f'ARGTsoIn{p.key.replace("-", "")}', kind='bed', suits=BEDS[word][3], made=f'{(BEDS[word][0])} frame with its bedding, {W:.2f} by {L:.2f} m; {TRIED}',
                size=[round(float(size[0]), 3), round(float(size[1]), 3), round(float(hi[2]), 3)], middle=np.round(mid, 3).tolist(), front='+x', layers=layers, tops=[],
                enter=[dict(side='+x', stand=[.64, -.16]), dict(side='-x', stand=[-.64, -.16])], lie=dict(z=round(Z + MAT * .95, 2), head='+y', pillow=[0., .74 if BEDS[word][0] != 'stone' else .69], size=[round(W - .11, 2), 1.88 if BEDS[word][0] != 'stone' else 1.85]),
                culture='argonian', wealth=[2, 3] if BEDS[word][0] == 'stepped' else [0, 2], triangles=sum(len(v) for v in p.tri.values()))
    body['digest'] = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()[:12]
    return body


def main():
    from interior import beds as M
    rows = {w: M.row(w) for w in BEDS}
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(dict(city='Tsonac', by='cities/tsonac/interior/beds.py', pieces=rows), separators=(',', ':')).replace('},"', '},\n"') + '\n')
    for w, q in rows.items():
        print(w, q['size'], q['triangles'], 'triangles')


if __name__ == '__main__':
    main()
