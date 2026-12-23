"""Town furniture by its word and usual size, until the measured rows reach kits/core/furnish/table.json: a row there always wins over one here.

`table()` is the shared table with these added, and importing this module makes the check use it. A row whose piece is a stand-in carries the form
`stand-in`. When a measured piece has another word, write it in SAME and run furnish.py --settle: only what no longer fits is moved.
"""
from furnish import check as fc
from furnish.put import table as shared

SAME = {}                                          # our word: the shared table's word, once it is there
B = {'-y': (0, -1), '+x': (1, 0), '-x': (-1, 0)}


def piece(kind, w, d, h, tops=(), enter=(), use=False, lid=0, light=False, legs=False):
    """A block w wide, d deep, h high, its front to -y. tops: heights things lie on. legs: open under its board."""
    box = lambda a, b: [[-a / 2, -b / 2], [a / 2, -b / 2], [a / 2, b / 2], [-a / 2, b / 2]]
    p = dict(form='stand-in', kind=kind, size=[w, d, h], middle=[0., 0.], front='-y', digest='stand-in',
             layers=[dict(z=[round(q, 3), round(min(q + .05, h), 3)], outlines=[box(w, d)]) for q in [i * .05 for i in range(max(1, int(h / .05 + .5)))] if q < h - .001],
             tops=[dict(z=z, outline=box(w - .04, d - .04), head=round(n - z - .04, 2) if n else None) for z, n in zip(tops, [*tops[1:], None])])
    side = lambda s, out: dict(side=s, stand=[round(B[s][0] * (w / 2 + out), 3), round(B[s][1] * (d / 2 + out), 3)])
    if enter:
        p['enter'] = [side(s, .2) for s in enter]
        if kind == 'bed':
            p['front'] = '+x'
    if use:
        p['use'] = [side('-y', .36)]
    if lid:
        p['lid'] = lid
    if light:
        p['light'] = True
    return p


SEAT = ('-y', '+x', '-x')
STAND_INS = {
    'bed': piece('bed', .86, 2.03, .8, enter=('+x', '-x')), 'good bed': piece('bed', .95, 2.1, 1.1, enter=('+x', '-x')), 'wide bed': piece('bed', 1.25, 2.05, 1.1, enter=('+x', '-x')),
    'table': piece('table', 1.4, .8, .78, (.78,), use=True), 'square table': piece('table', .9, .9, .78, (.78,), use=True), 'long table': piece('table', 2.3, .9, .78, (.78,), use=True),
    'side table': piece('table', .6, .5, .7, (.7,)), 'desk': piece('table', 1.4, .7, .8, (.8,), use=True), 'counter': piece('table', 1.7, .6, 1., (1.,), use=True),
    'work bench': piece('table', 1.6, .7, .88, (.88,), use=True), 'low table': piece('table', .9, .6, .45, (.45,)),
    'chair': piece('seat', .5, .52, .95, enter=SEAT), 'good chair': piece('seat', .62, .62, 1.15, enter=SEAT), 'plain stool': piece('seat', .38, .38, .45, enter=SEAT),
    'plain bench': piece('seat', 1.4, .38, .45, enter=('-y',)), 'long bench': piece('seat', 2.2, .42, .5, enter=('-y',)), 'settle': piece('seat', 1.5, .6, 1.1, enter=('-y',)),
    'cupboard': piece('container', 1.1, .5, 1.9, use=True), 'low cupboard': piece('container', 1.1, .5, .95, (.95,), use=True), 'wardrobe': piece('container', 1.2, .6, 2., use=True),
    'chest of drawers': piece('container', 1., .5, .95, (.95,), use=True), 'small chest': piece('container', .7, .45, .45, (.45,), use=True, lid=.4), 'strongbox': piece('container', .6, .42, .42, (.42,), use=True, lid=.35),
    'show case': piece('container', 1.1, .55, 1., (1.,), use=True),
    'bookcase': piece('shelf', 1.1, .4, 1.95, (.1, .55, 1., 1.45), use=True), 'standing shelf': piece('shelf', 1.1, .42, 1.7, (.1, .6, 1.1, 1.65), use=True), 'low shelf': piece('shelf', 1.1, .4, .95, (.1, .5, .95), use=True),
    'small barrel': piece('store', .48, .48, .7), 'sack pile': piece('store', .95, .6, .5), 'sack': piece('store', .5, .45, .6), 'bucket': piece('store', .34, .34, .32), 'tub': piece('store', .75, .75, .5),
    'small crate': piece('store', .5, .4, .35), 'large crate': piece('store', .9, .7, .7), 'bale': piece('store', .8, .5, .5), 'timber stack': piece('store', 1.6, .5, .5), 'plant pot': piece('store', .38, .38, .85),
    'basket': piece('store', .5, .5, .42), 'slate': piece('hung', .6, .05, .8), 'bunk': piece('bed', .9, 2., 1.9, enter=('+x', '-x')),
    'weapon rack': piece('store', 1.2, .4, 1.4), 'armour stand': piece('store', .65, .55, 1.8), 'cloth rack': piece('store', 1.3, .5, 1.5), 'straw post': piece('store', .6, .6, 1.8), 'folding screen': piece('store', 1.4, .3, 1.7),
    'lectern': piece('store', .6, .5, 1.2), 'easel': piece('store', .7, .5, 1.5), 'quern': piece('store', .65, .65, .75), 'spinning wheel': piece('store', .9, .5, 1.1), 'loom': piece('station', 1.35, .95, 1.75, use=True),
    'grindstone': piece('station', 1.15, .8, 1.1, use=True), 'armour bench': piece('station', 1.4, .8, 1., use=True), 'anvil': piece('station', .7, .45, .8, use=True), 'iron pot': piece('store', .42, .42, .4),
    'brazier': piece('hearth', .62, .62, .8, light=True), 'small stove': piece('hearth', .8, .6, 1., light=True),
    'candle': piece('small', .16, .16, .24, light=True), 'table lamp': piece('small', .2, .2, .35, light=True), 'standing lamp': piece('store', .4, .4, 1.5, light=True),
    'wall lamp': piece('hung', .24, .26, .42, light=True), 'ceiling lamp': piece('over', .45, .45, .6, light=True),
    'tapestry': piece('hung', 1.2, .06, 1.6), 'small hanging': piece('hung', .7, .05, .9), 'painting': piece('hung', .8, .06, .6), 'wall map': piece('hung', 1., .04, .7), 'mirror': piece('hung', .5, .06, .65),
    'tool rail': piece('hung', 1., .14, .55), 'pan rail': piece('hung', 1., .22, .55), 'shield': piece('hung', .62, .14, .62), 'crossed blades': piece('hung', .8, .1, .7),
    'woven rug': piece('rug', 2.2, 1.4, .014), 'small rug': piece('rug', 1.3, .8, .014), 'long rug': piece('rug', 2.8, .9, .014),
    'hanging meat': piece('over', .3, .25, .7), 'hanging fish': piece('over', .5, .25, .6), 'hanging net': piece('over', .9, .45, .7), 'candle rack': piece('over', .9, .3, .45), 'hanging cloth': piece('over', 1.1, .12, .9),
}


def table(path=None):
    T = shared(path)
    P = T['pieces']
    return dict(T, pieces={**{k: P.get(SAME.get(k, k), v) for k, v in STAND_INS.items()}, **P})


fc.table = table
