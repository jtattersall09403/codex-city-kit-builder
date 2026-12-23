"""Town furniture by the words furnish.py is written in: what each is in the shared table (WORDS), and the few that have no measured row yet
(STAND_INS), each a block of the usual size of such a thing. A row in kits/core/furnish/table.json always wins over one here.

`table()` is the shared table with these added, and importing this module makes the check use it. A row whose piece is a stand-in carries the form
`stand-in`, and `waiting(rows)` names them: a room that has one is not handed over. When a measured row comes, write its word in WORDS and run
furnish.py --settle: only what no longer fits is moved.
"""
from furnish import check as fc
from furnish.put import table as shared

WORDS = {                                          # our word: the shared table's, or a run of goods where the thing itself is a loose one
    'bed': 'narrow bed', 'good bed': 'fine narrow bed', 'good chair': 'fine chair', 'plain stool': 'high stool', 'plain bench': 'long bench', 'settle': 'long bench',
    'candle': 'table candle', 'table lamp': 'table candle', 'standing lamp': 'candle stand', 'wall lamp': 'wall candle', 'ceiling lamp': 'candle lantern', 'hanging lantern': 'candle lantern',
    'table': 'square table', 'side table': 'end table', 'low table': 'end table', 'work bench': 'narrow table', 'low cupboard': 'dresser', 'show case': 'fine chest', 'standing shelf': 'mid shelf',
    'small crate': 'crate', 'large crate': 'crate', 'sack pile': 'sack', 'small barrel': 'store barrel', 'basket': 'deep basket', 'small stove': 'brazier', 'iron pot': 'iron cooking pot', 'slate': 'small hanging',
    'bucket': 'row household .5', 'tub': 'row household .8', 'timber stack': 'row stores 1.6', 'bale': 'row stores .9', 'plant pot': 'row household .5', 'lectern': 'end table', 'easel': 'row household .7',
    'tool rail': 'row tools 1 @1.5', 'pan rail': 'row kitchen 1 @1.5', 'candle rack': 'row household .8 @1.7', 'hanging cloth': 'row clothes 1 @1.6', 'hanging net': 'row tools 1 @1.6'}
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


STAND_INS = {
    'loom': piece('station', 1.35, .95, 1.75, use=True), 'quern': piece('store', .65, .65, .75), 'spinning wheel': piece('store', .9, .5, 1.1), 'anvil': piece('station', .7, .45, .8, use=True), 'armour bench': piece('station', 1.4, .8, 1., use=True),
    'weapon rack': piece('store', 1.2, .4, 1.4), 'armour stand': piece('store', .65, .55, 1.8), 'cloth rack': piece('store', 1.3, .5, 1.5), 'straw post': piece('store', .6, .6, 1.8),
    'tapestry': piece('hung', 1.2, .06, 1.6), 'small hanging': piece('hung', .7, .05, .9), 'painting': piece('hung', .8, .06, .6), 'wall map': piece('hung', 1., .04, .7), 'mirror': piece('hung', .5, .06, .65),
    'shield': piece('hung', .62, .14, .62), 'crossed blades': piece('hung', .8, .1, .7), 'woven rug': piece('rug', 2.2, 1.4, .014), 'small rug': piece('rug', 1.3, .8, .014),
    'hanging meat': piece('over', .3, .25, .7), 'hanging fish': piece('over', .5, .25, .6),
}


def table(path=None):
    T = shared(path)
    P = T['pieces']
    return dict(T, pieces={**STAND_INS, **P})


def waiting(rows):
    """The words in some rows that have no measured piece yet."""
    P = shared()['pieces']
    return sorted({r['piece'] for r in rows if r.get('piece') and r['piece'] not in P})


fc.table = table
