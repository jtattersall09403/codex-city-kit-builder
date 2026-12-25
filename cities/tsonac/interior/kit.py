"""Tsonac's room kit. Every constructor returns a Piece; the key says everything about it, so equal keys are one model.

Walls run along +x from 0, seen from the room at -y. Floors start at their south west corner. Heights are above the floor.
"""
import functools
from math import atan2, cos, hypot, pi, sin
import numpy as np
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'kits/core'))
from roomcell.mesh import Piece, T, U, _between, bands
from sheets.trim import BANDS, PANELS, QUARTERS
from . import fittings

B = bands(BANDS)
WHITE = (1, 1, 1)
SOOT = (.34, .31, .29)
WARM = (1, .90, .76)
DARK = (.62, .58, .54)
OLD = (.70, .66, .60)
DOOR_W, DOOR_H = 1.28, 2.38                            # clear opening of the town's single leaf
REVEAL = .56

# A wall style is a stack of courses: kind, material or band, foot, head, projection.
STYLES = dict(
    civic=dict(h=4.10, body='ashlar', plinth=.50, plinth_out=.10, bands=[('mould', 2.60, .05), ('eye', 2.80, .025), ('mould', 3.40, .08)]),
    hall=dict(h=3.55, body='ashlar', plinth=.42, plinth_out=.09, bands=[('mould', 2.55, .045), ('wave', 2.75, .02), ('mould', 3.265, .07)]),
    home=dict(h=3.20, body='plaster', plinth=.95, plinth_out=.05, dado='ashlar', bands=[('meander', .95, .055), ('fret', 2.55, .03)]),
    smith=dict(h=3.20, body='plaster', plinth=1.15, plinth_out=.06, dado='rubble', bands=[('red', 1.15, .035), ('stripes', 2.62, .02)]),
    mason=dict(h=3.20, body='plaster', plinth=1.35, plinth_out=.06, dado='ashlar', bands=[('mould', 1.35, .09), ('jade', 2.64, .02)]),
    quay=dict(h=3.20, body='plaster', plinth=1.00, plinth_out=.045, dado='timber', bands=[('ripple', 1.00, .06), ('scales', 2.50, .03)]),
    caravan=dict(h=3.20, body='plaster', plinth=.34, plinth_out=.07, dado='slab', bands=[('stripes', 1.18, .015), ('stripes', 2.46, .015)]),
    elder=dict(h=3.20, body='plaster', plinth=.40, plinth_out=.07, dado='slab', bands=[('glyph', 2.48, .03), ('mould', 2.85, .06)]),
    vaulted=dict(h=2.42, body='plaster', plinth=.40, plinth_out=.07, dado='slab', bands=[('glyph', 1.90, .03)]),
    temple=dict(h=3.65, body='ashlar', plinth=.50, plinth_out=.10, bands=[('mould', 2.40, .05), ('wave', 2.60, .025), ('mould', 3.114, .07)]),
    watch=dict(h=3.20, body='ashlar', plinth=.34, plinth_out=.08, bands=[('jade', 2.66, .025)]),
    inn=dict(h=3.55, body='timber', plinth=1.02, plinth_out=.09, dado='ashlar', bands=[('ripple', 1.02, .10), ('scales', 2.95, .05)]),
    work=dict(h=3.20, body='rubble', plinth=.0, plinth_out=.0, bands=[('red', 2.62, .03)]),
    store=dict(h=3.20, body='rubble', plinth=.34, plinth_out=.08, dado='slab', bands=[]),
    tarred=dict(h=3.20, body='rubble', plinth=.34, plinth_out=.08, dado='slab', bands=[], tar=2.1),
    tack=dict(h=3.20, body='timber', plinth=1.30, plinth_out=.09, dado='rubble', bands=[('red', 2.66, .03)]),
    lined=dict(h=3.20, body='timber', plinth=.42, plinth_out=.08, dado='ashlar', bands=[('ripple', 2.70, .04)]),
    old=dict(h=3.65, body='basalt', plinth=.55, plinth_out=.12, dado='basalt', bands=[('meander', 2.72, .04)]),
    ivory=dict(h=4.55, body='ivory', plinth=.46, plinth_out=.10, dado='ivory', bands=[]),
    cut=dict(h=3.65, body='rock', plinth=.0, plinth_out=.0, bands=[]),
)


def style(name):
    base, _, h = name.partition(':')                   # 'store:4.6' is the same wall carried higher
    s = dict(STYLES[base], name=base)
    if h:
        s['h'] = float(h)
        if base == 'lined' and s['h'] >= 3.4:           # a high wall has room to carry its band clear over a door's plaque
            s['bands'] = [('ripple', 2.79, .04)]
    return s


DAY = (.93, .95, 1.)                                   # day under leaves, against which the fires read as fire


def _shade(top, tar=0):
    """Damp and dirt at the foot, soot and shade under the ceiling."""
    def f(p, n):
        z = p[2]
        k = .46 + .54 * min(1, max(0, z / .85)) ** .6
        k *= 1 - .48 * min(1, max(0, (z - top + 1.2) / 1.2)) ** 1.4
        if n[2] < -.5:
            k *= .62
        if tar and z < tar + .05:                      # tarred to the height of a hung hide
            k *= .26
        return k
    return f


PX = T / 2048
MASONRY = ('ashlar', 'rubble', 'basalt')
OUTSTAND = dict(fret=.020, wave=.024, eye=.026, glyph=.014)
FULL = [1]                                             # 0 leaves paint flat, for a far cut


def _ph(p):
    return p.phase if np.isscalar(p.phase) else p.phase[0]


def _stones(p, m, x0, x1, z0, z1, y=0., skip=(), lift=(.010, .032), tint=WHITE):
    """The blocks a masonry sheet shows most proud, standing out of the wall."""
    if m not in MASONRY or not FULL[0] or x1 - x0 < .5:
        return
    M = p._m[-1]
    n, o = M[:3, :3] @ (0, -1, 0), M[:3, 3]
    u0 = (o @ (-n[1], n[0], 0) + _ph(p) * U) / PX
    if m == 'rubble':                                  # small stones: many, each a little, or a few read as lumps on a flat wall
        lift = (.004, .015)
    p.relief(m, m, x0, x1, z0, z1, u0=u0, v0=2048 + o[2] / PX, lift=lift, y=y, skip=skip, tint=tint)


def _paint(p, k, x0, x1, z, y=0., u0=0., lift=None, h=None):
    """A painted band's own shapes, standing out of it. z is the band's foot, u0 metres along the sheet at x 0."""
    if k in OUTSTAND and FULL[0]:
        top, hh = BANDS[k]
        p.relief('trim', k, x0, x1, z, z + (h or hh * PX), u0=u0 / PX, v0=top + hh + z / PX, lift=lift or OUTSTAND[k], y=y)


def _row(p, m, x0, x1, y0, y1, z0, z1, *, each=.85, c=.022, skip='', jit=.007, out=.014, tint=WHITE):
    """A course of separate worn stones between two ends, each set a little differently. Neighbours meet at a real joint."""
    k = max(1, round((x1 - x0) / each))
    r = p.rng
    q = y0 + .022                                      # packed joint behind the stones, so no gap shows through
    if y1 > q:
        p.face(m, [(x0, q, z0), (x1, q, z0), (x1, q, z1 - .03), (x0, q, z1 - .03)], tint=(.34, .30, .26))
        p.face(m, [(x0, q, z1 - .03), (x1, q, z1 - .03), (x1, y1, z1 - .03), (x0, y1, z1 - .03)], tint=(.34, .30, .26))
        if 'Y' in skip:
            p.face(m, [(x0, y1, z1 - .03), (x1, y1, z1 - .03), (x1, y1, z1 + .002), (x0, y1, z1 + .002)], tint=(.34, .30, .26))
    cut = [x0, *(x0 + (x1 - x0) * (i + r.uniform(-.22, .22)) / k for i in range(1, k)), x1]
    for i in range(k):
        o, u = r.uniform(0, out), r.uniform(-out, 0) * .5
        g = .004
        t = 1 - .16 * r.random()
        sk = skip + ('x' if i == 0 and '<' in skip else '') + ('X' if i == k - 1 and '>' in skip else '')
        p.box(m, cut[i] + (g if i else 0), y0 - o, z0, cut[i + 1] - (g if i < k - 1 else 0), y1, z1 + u, c * r.uniform(.8, 1.5), sk, tint=tuple(t * v for v in tint), jit=jit if 0 else 0)


def _body(p, s, x0, x1, z0, z1, y=0.):
    """The plain field of a wall between two heights, cut only where the shade needs a corner."""
    if z1 - z0 < .01 or x1 - x0 < .005:
        return
    turn = 1 if s['body'] == 'timber' else 0
    p.rect(s['body'], x0, x1, z0, z1, y, cuts=sorted((.55, s['h'] - .9, *((s['tar'], s['tar'] + .1) if s.get('tar') else ()))), turn=turn)
    if s['body'] == 'timber' and FULL[0] and z1 - z0 > .3:       # every other board laps its neighbours
        r = p.rng
        x = x0 + r.uniform(.08, .3)
        while x < x1 - .22:
            w = r.uniform(.15, .27)
            if x + w < x1 - .03:
                p.box('timber', x, y - r.uniform(.012, .026), z0, x + w, y + .004, z1, .006, 'YzZ', turn=1, tint=(1 - .2 * r.random(),) * 3)
            x += w + r.uniform(.14, .30)


def _courses(p, s, x0, x1, *, foot=True, head=True, ends='<>'):
    """Plinth and painted bands along a stretch of wall."""
    if x1 - x0 < .01:
        return
    if foot and s['plinth']:
        h, o, m = s['plinth'], s['plinth_out'], s.get('dado', 'slab')
        if FULL[0] and h <= .7:
            _row(p, m if m != 'ashlar' else 'slab', x0, x1, -o, .01, 0, h, skip='Yz' + ends, c=.024)
        elif m in ('slab', 'ashlar') and h <= .7:
            p.strip('trim', B['course'], x0, x1, [(-o, 0), (-o, h - .045), (-o + .03, h), (0, h)])
        else:
            p.rect(m, x0, x1, 0, h - .03, -o, cuts=(.3,))
            _stones(p, m, x0, x1, 0, h - .03, -o)
            p.face(m, [(x0, -o, h - .03), (x1, -o, h - .03), (x1, 0, h), (x0, 0, h)])
    if head:
        for k, z, o in s['bands']:
            h = B[k][2]
            if k == 'mould':
                p.strip('trim', B[k], x0, x1, [(0, z), (-o, z + .035), (-o, z + h - .03), (-.0, z + h)])
            else:
                p.strip('trim', B[k], x0, x1, [(-o, z), (-o, z + h)])
                _paint(p, k, x0, x1, z, -o, _ph(p) * U)
                p.face('trim', [(x0, 0, z), (x1, 0, z), (x1, -o, z), (x0, -o, z)], uv=[(0, B['mould'][1]), (.2, B['mould'][1]), (.2, B['mould'][0]), (0, B['mould'][0])])
                p.face('trim', [(x0, -o, z + h), (x1, -o, z + h), (x1, 0, z + h), (x0, 0, z + h)], uv=[(0, B['mould'][1]), (.2, B['mould'][1]), (.2, B['mould'][0]), (0, B['mould'][0])])


def _field(p, s, x0, x1, holes=()):
    """Wall field with rectangular holes (x0, x1, z0, z1). Bands run over holes only above them."""
    xs = sorted({x0, x1, *(h[0] for h in holes), *(h[1] for h in holes)})
    base = s['plinth'] if s['plinth'] else 0.
    if s['body'] in MASONRY:                           # stones over the whole field, clear of holes and bands
        ban = [(h[0] - .05, h[1] + .05, h[2] - .12, h[3] + .05) for h in holes] + [(x0, x1, z - .03, z + B[k][2] + .03) for k, z, _ in s['bands']]
        _stones(p, s['body'], x0, x1, base + .02, s['h'] - .02, skip=ban)
    for a, b in zip(xs, xs[1:]):
        hit = sorted((h for h in holes if h[0] <= a + 1e-6 and h[1] >= b - 1e-6), key=lambda h: h[2])
        z = base
        cut_foot = False
        for h in hit:
            _body(p, s, a, b, z, max(z, h[2]))
            z = max(z, h[3])
            cut_foot |= h[2] < base
        _body(p, s, a, b, z, s['h'])
        low = min([h[2] for h in hit], default=9)
        high = max([h[3] for h in hit], default=0)
        if cut_foot and hit[0][2] > .05:                # a sill lower than the dado: carry the dado up to it
            m = s.get('dado', 'slab')
            p.rect(m, a, b, 0, hit[0][2], -s['plinth_out'], cuts=(.3,))
            p.face(m, [(a, -s['plinth_out'], hit[0][2]), (b, -s['plinth_out'], hit[0][2]), (b, 0, hit[0][2]), (a, 0, hit[0][2])])
        _courses(p, s, a, b, foot=not cut_foot, head=False, ends='<' * (not any(abs(h[1] - a) < 1e-6 and h[2] < base for h in holes)) + '>' * (not any(abs(h[0] - b) < 1e-6 and h[2] < base for h in holes)))
        for h in holes:                                # a painted band's cut end at a hole
            for x, e in ((h[0], b), (h[1], a)):
                for k, z, o in s['bands'] if abs(x - e) < 1e-6 else ():
                    t = z + B[k][2]
                    if z < h[3] - .01 and t > h[2] + .01 and o > .012:
                        q, w = [(x, -o, z), (x, 0, z), (x, 0, t), (x, -o, t)], [(0, B['mould'][1]), (.02, B['mould'][1]), (.02, B['mould'][0]), (0, B['mould'][0])]
                        p.face('trim', q if e == b else q[::-1], uv=w if e == b else w[::-1])
        if s.get('dado') and base > .7:                # the dado's cut end at a way through
            for h in holes:
                for x, e in ((h[0], b), (h[1], a)):
                    if h[2] < base and abs(x - e) < 1e-6 and not cut_foot:
                        q = [(x, -s['plinth_out'], 0), (x, 0, 0), (x, 0, base), (x, -s['plinth_out'], base - .03)]
                        p.face(s['dado'], q if e == b else q[::-1])
        t = dict(s, bands=[q for q in s['bands'] if q[1] >= high - .01 or q[1] + B[q[0]][2] <= low + .01])
        _courses(p, t, a, b, foot=False)


def _recess(p, m, x0, x1, z0, z1, d, *, taper=0., back=True, tint=WHITE, floor=None, up=None, down=True):
    """The four reveals and the back of a hole in a wall."""
    t = taper
    own, m = m, 'ashlar' if m == 'slab' and d > .3 and z1 - z0 > .9 else m      # a deep reveal is coursed like the wall it is cut through
    p.face(m, [(x0, d, z0 + t), (x0, d, z1 - t), (x0, 0, z1), (x0, 0, z0)], tint=tint)
    p.face(m, [(x1, 0, z0), (x1, 0, z1), (x1, d, z1 - t), (x1, d, z0 + t)], tint=tint)
    m = own
    if down:
        p.face(floor or m, [(x0, 0, z0), (x1, 0, z0), (x1, d, z0 + t), (x0, d, z0 + t)], tint=tint)
    for a, b in ((x0, x1),) if up is None else ((x0, up[0]), (up[1], x1)):      # up is a narrower recess that opens over this one
        p.face(m, [(a, d, z1 - t), (b, d, z1 - t), (b, 0, z1), (a, 0, z1)], tint=tuple(.7 * c for c in tint))
    if back:
        p.rect(m, x0, x1, z0 + t, z1 - t, d, tint=tuple(.75 * c for c in tint))


def _hull_wall(p, L, h, z0=0.):
    p.solid(0, 0, z0, L, .25, h)


# ---------------------------------------------------------------- walls

def wall(st, n, ph=0):
    """Plain wall, n cells."""
    s = style(st)
    if s['name'] == 'cut':
        return crag(n, s['h'], ph)
    p = Piece(f'Wall-{st}-{n}-{ph}'.replace(':', 'x').replace('.', 'p'), ph)
    p.shade = _shade(s['h'], s.get('tar', 0))
    _field(p, s, 0, n * U)
    _hull_wall(p, n * U, s['h'])
    if s['name'] in ('lined', 'inn'):
        for x in (0, n * U):
            p.box('timber', x - .075, -.07, s['plinth'], x + .075, .02, s['h'], .012, 'YzZ', turn=1)
    return p


def _frame(p, x0, x1, z1, band, *, w=.24, out=.09, step=2, z0=0., tint=WHITE):
    """A stepped stone frame, the town's mark: each step sets back into the wall."""
    for i in range(step):
        a, o = w * (step - i) / step, out * (i + 1) / step
        for x, y, sk in ((x0 - a, x0 - w * (step - i - 1) / step, 'YX' if 0 else 'Y'), (x1 + w * (step - i - 1) / step, x1 + a, 'Y')):
            p.box('slab', x, -o, z0, y, .02, z1, .014, sk + ('z' if z0 == 0 else ''), tint=tint, jit=.004)
    H = .34
    p.box('slab', x0 - w - .10, -out - .05, z1, x1 + w + .10, .02, z1 + H, .02, 'Y', tint=tint, jit=.006)
    if band:
        h = B[band][2]
        m = (H - min(h, H - .06)) / 2
        y = -out - .053
        a, b = x0 - w - .05, x1 + w + .05
        t, bt, _ = B[band]
        p.face('trim', [(a, y, z1 + m), (b, y, z1 + m), (b, y, z1 + H - m), (a, y, z1 + H - m)], uv=[(a / T, bt), (b / T, bt), (b / T, t), (a / T, t)])
        _paint(p, band, a, b, z1 + m, y)


def door(st, ph=0, n=2, w=DOOR_W, h=DOOR_H, band='glyph'):
    """The way in or out: a deep stepped reveal round the building's own leaf. Two cells."""
    s = style(st)
    p = Piece(f'Door-{st}-{n}-{int(w * 100)}-{int(h * 100)}-{ph}'.replace(':', 'x').replace('.', 'p'), ph)
    p.shade = _shade(s['h'], s.get('tar', 0))
    c = n * U / 2
    x0, x1 = c - w / 2, c + w / 2
    _field(p, s, 0, n * U, [(x0, x1, 0, h)])
    _recess(p, 'slab', x0, x1, 0, h, REVEAL, back=False, floor='flags')
    p.rect('slab', x0, x1, 0, h, REVEAL, tint=(.10, .09, .08))   # nothing shows round the leaf
    _frame(p, x0, x1, h, band)
    p.socket('door', c, REVEAL - .10, 0, 0, w=w, h=h)
    p.solid(0, 0, 0, x0, .5, s['h'])
    p.solid(x1, 0, 0, n * U, .5, s['h'])
    p.solid(x0, 0, h, x1, .5, s['h'])
    p.solid(x0, REVEAL, 0, x1, REVEAL + .2, h)
    return p


def _pane(w, h):
    """The panes at their true size, one fret in the middle of the opening."""
    return [(.5 + x * w / 2, .5 + y * h / 2) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def light(st, ph=0, kind='slot', w=.55, z0=1.45, h=.75, n=1):
    """A light slot at the exterior window's own height: stepped splay, two bars or a reed panel, glowing pane behind."""
    s = style(st)
    p = Piece(f'Light-{st}-{kind}-{n}-{int(w * 100)}-{int(z0 * 100)}-{int(h * 100)}-{ph}'.replace(':', 'x').replace('.', 'p'), ph)
    p.shade = _shade(s['h'], s.get('tar', 0))
    c = n * U / 2
    e = .11
    X0, X1, Z0, Z1 = c - w / 2 - e, c + w / 2 + e, z0 - e, z0 + h + e
    _field(p, s, 0, n * U, [(X0, X1, Z0, Z1)])
    _recess(p, 'slab', X0, X1, Z0, Z1, .16, back=False)
    # the step: a ring at .16 deep
    y = .16
    for a, b, q, r in ((X0, c - w / 2, Z0, Z1), (c + w / 2, X1, Z0, Z1), (c - w / 2, c + w / 2, Z0, z0), (c - w / 2, c + w / 2, z0 + h, Z1)):
        p.rect('slab', a, b, q, r, y)
    with p.at(0, y, 0):
        _recess(p, 'slab', c - w / 2, c + w / 2, z0, z0 + h, .34, back=False)
    yy = y + .34
    # The horn is thick and grimed at the foot and clear at the head, and no two windows were scraped from the same skins.
    off, warm = p.rng.random() * 3, p.rng.uniform(-.06, .06)
    cut = (0, .30, .68, 1)
    grime = (.34, .66, .92, 1.0)
    for a, b, ka, kb in zip(cut, cut[1:], grime, grime[1:]):
        q = [(c - w / 2, yy, z0 + h * a), (c + w / 2, yy, z0 + h * a), (c + w / 2, yy, z0 + h * b), (c - w / 2, yy, z0 + h * b)]
        uv = [(off + .5 + x * w / 2, .5 + (2 * v - 1) * h / 2) for x, v in ((-1, a), (1, a), (1, b), (-1, b))]
        p.face('glass', q, uv=uv, tint=tuple((ka + kb) / 2 * v for v in (1 + warm, 1, 1 - warm)))
    if kind == 'lattice':
        # The wide window's head steps in, as its outside arch does; reed lattice across the light.
        p.face('screen', [(c - w / 2, y + .16, z0), (c + w / 2, y + .16, z0), (c + w / 2, y + .16, z0 + h), (c - w / 2, y + .16, z0 + h)], uv=[(0, 0), (w / U, 0), (w / U, h / (2 * U)), (0, h / (2 * U))])
        for i, (q, zz) in enumerate(((.42, .20), (.24, .38), (.11, .54))):
            for s_ in (-1, 1):
                a, b = sorted((c + s_ * w / 2, c + s_ * (w / 2 - q)))
                p.box('slab', a, y - .02, z0 + h - zz, b, y + .14, z0 + h - (0 if i == 0 else (.20, .38)[i - 1]), .012, 'Y')
    if kind == 'slot':
        k = max(1, round(w / .42) - 1)
        for i in range(k):
            x = c + (i + 1) * w / (k + 1) - w / 2
            p.box('slab', x - .045, y + .16, z0, x + .045, y + .27, z0 + h, .012, 'Zz')
    elif kind == 'reed':
        p.face('screen', [(c - w / 2, y + .1, z0), (c + w / 2, y + .1, z0), (c + w / 2, y + .1, z0 + h), (c - w / 2, y + .1, z0 + h)], uv=[(0, 0), (1, 0), (1, h / (2 * U)), (0, h / (2 * U))])
    p.box('slab', X0 - .06, -.088, Z0 - .11, X1 + .06, .02, Z0, .014, 'Y')
    p.socket('daylight', c, .1, z0 + h / 2, 0, w=w, h=h, colour=DAY)
    _hull_wall(p, n * U, s['h'])
    return p


def niche(st, ph=0, kind='lamp', n=1):
    """A recess in the wall. lamp: a stepped head over a lamp ledge. shelf: built in shelves. bed: a sleeping recess."""
    s = style(st)
    p = Piece(f'Niche-{st}-{kind}-{n}-{ph}'.replace(':', 'x').replace('.', 'p'), ph)
    p.shade = _shade(s['h'], s.get('tar', 0))
    c = n * U / 2
    if kind == 'lamp':
        w, z0, z1, d = .44, 1.22, 1.72, .26
        _field(p, s, 0, n * U, [(c - w / 2, c + w / 2, z0, z1), (c - w / 4, c + w / 4, z1, z1 + .16)])
        _recess(p, 'slab', c - w / 2, c + w / 2, z0, z1, d, tint=(.36, .31, .27), up=(c - w / 4, c + w / 4))
        _recess(p, 'slab', c - w / 4, c + w / 4, z1, z1 + .16, d, tint=(.22, .19, .17), down=False)
        p.box('slab', c - w / 2 - .07, -.10, z0 - .10, c + w / 2 + .07, .02, z0, .014, 'Y')
        p.socket('lamp', c, .07, z0, 0, out=.40)
    elif kind == 'shelf':
        w, z0, z1, d = n * U - .34, .50, 2.20, .36
        x0, x1 = c - w / 2, c + w / 2
        _field(p, s, 0, n * U, [(x0, x1, z0, z1)])
        _recess(p, 'slab', x0, x1, z0, z1, d, tint=(.75, .70, .63))
        for i, z in enumerate((1.02, 1.56)):
            p.box('timber', x0, .02, z, x1, d, z + .055, .008, 'xXY')
        p.box('slab', x0 - .08, -.09, z0 - .12, x1 + .08, .02, z0, .015, 'Y')
        p.box('timber', x0 - .10, -.05, z1, x1 + .10, .05, z1 + .16, .015, 'Y')
        for z in (z0, 1.075, 1.615):
            p.socket('shelf', c, d / 2, z, 0, w=w, d=d - .04, h=.44)
    elif kind == 'bed':
        w, z0, z1, d = n * U - .30, .46, 1.72, .95
        x0, x1 = c - w / 2, c + w / 2
        _field(p, s, 0, n * U, [(x0, x1, z0, z1)])
        _recess(p, s['body'], x0, x1, z0, z1, d, floor='slab')
        p.box('slab', x0 - .10, -.12, z0 - .14, x1 + .10, .02, z0, .02, 'Y')
        _lintel(p, x0 - .16, x1 + .16, z1)
        p.socket('bed', c, d / 2, z0, 0, w=w, d=d, h=1.2)
    _hull_wall(p, n * U, s['h'])
    return p


def _lintel(p, x0, x1, z, h=.26, o=.07):
    p.box('slab', x0, -o, z, x1, .05, z + h, .018, 'Y', jit=.005)


def opening(st, n=2, ph=0, w=None, h=2.35, kind='post', st2=None):
    """A way through an inner wall: half the thickness either side, so it is one piece and both rooms see it finished.

    The other face takes its own style. kind arch gives stepped corbels under the lintel.
    """
    s, s2 = style(st), style(st2 or st)
    w = w or n * U - .56
    p = Piece(f'Open-{st}-{st2 or st}-{n}-{kind}-{int(w * 100)}-{int(h * 100)}-{ph}'.replace(':', 'x').replace('.', 'p'), ph)
    c, L = n * U / 2, n * U
    x0, x1 = c - w / 2, c + w / 2
    t = .32
    for k, q in ((0, s), (1, s2)):
        p.shade = _shade(q['h'], q.get('tar', 0))
        with (p.at(0, 0, 0) if k == 0 else p.at(L, t, 0, a=pi)):
            _field(p, q, 0, L, [(x0, x1, 0, h)])
    p.shade = _shade(s['h'], s.get('tar', 0))
    for x, a in ((x0, 1), (x1, 0)):
        pts = [(x, 0, 0), (x, t, 0), (x, t, h), (x, 0, h)]
        p.face('slab', pts if a else pts[::-1])
    p.face('slab', [(x0, t, h), (x1, t, h), (x1, 0, h), (x0, 0, h)], tint=DARK)
    p.box('slab', x0 - .20, -.06, h, x1 + .20, t + .06, h + .30, .02, jit=.005)
    if kind == 'arch':
        for i in range(3):
            q = .13 * (3 - i)
            z = h - .17 * (i + 1)
            if z < 2.0:                                # at a walker's height the steps leave the 0.91 m that a body needs
                q = min(q, (w - .94) / 2)
            p.box('slab', x0, -.02, z, x0 + q, t + .02, z + .17, .012, 'xZ' if i == 0 else 'x')
            p.box('slab', x1 - q, -.02, z, x1, t + .02, z + .17, .012, 'XZ' if i == 0 else 'X')
    p.solid(0, 0, 0, x0, t, s['h'])
    p.solid(x1, 0, 0, L, t, s['h'])
    p.solid(x0, 0, h, x1, t, s['h'])
    return p


def partition(st, n, ph=0, st2=None):
    s, s2 = style(st), style(st2 or st)
    p = Piece(f'Party-{st}-{st2 or st}-{n}-{ph}'.replace(':', 'x').replace('.', 'p'), ph)
    L, t = n * U, .32
    for k, q in ((0, s), (1, s2)):
        p.shade = _shade(q['h'], q.get('tar', 0))
        with (p.at() if k == 0 else p.at(L, t, 0, a=pi)):
            if q['name'] == 'cut':
                _crags(p, 0, n, q['h'], ph=ph)
            else:
                _field(p, q, 0, L)
    p.solid(0, 0, 0, L, t, s['h'])
    return p


def post(st, w=.42):
    """A corner stone standing where two walls turn outwards into the room, and at a wall's free end."""
    s = style(st)
    p = Piece(f'Post-{st}-{int(w * 100)}'.replace(':', 'x').replace('.', 'p'))
    p.shade = _shade(s['h'], s.get('tar', 0))
    m = 'timber' if s['name'] in ('lined', 'inn', 'tack') else 'basalt' if s['name'] == 'old' else 'ivory' if s['name'] == 'ivory' else 'rock' if s['name'] == 'cut' else 'slab'
    h = max(s['h'], 3.58)                              # up behind the highest ceiling beside it
    z, i = 0., 0
    r = p.rng
    if m == 'timber':
        p.box(m, -w / 2, -w / 2, 0, w / 2, w / 2, h, .03, 'zZ', turn=1)
    else:
        p.box(m, -w / 2 - .07, -w / 2 - .07, 0, w / 2 + .07, w / 2 + .07, .42, .025, 'z')
        z = .42
        while z < h - .02:
            d = min(r.uniform(.42, .66), h - z)
            if h - z - d < .2:
                d = h - z
            o = r.uniform(-.008, .012)
            p.box(m, -w / 2 - o, -w / 2 - o, z, w / 2 + o, w / 2 + o, z + d, .016, 'zZ' if z + d >= h - .02 else 'z', tint=(1 - .12 * r.random(),) * 3)
            z += d
    p.solid(-w / 2, -w / 2, 0, w / 2, w / 2, h)
    return p


# ---------------------------------------------------------------- floors, levels, stairs

FLOORS = dict(earth=('plaster', (.50, .40, .30), 0), boards=('timber', (.92, .86, .80), 0), cobble=('paving', (.92, .89, .85), 0), dressed=('ashlar', (.86, .83, .78), 0), old=('basalt', (1., .95, .9), 0), pale=('ivory', (.7, .7, .7), 0))


def floor(m, nx, ny, px=0, py=0, wet=0):
    p = Piece(f'Floor-{m}-{nx}x{ny}-{px}{py}', (px, py))
    # One quad a two cell square, so a lamp's pool and vertex shade have corners to use.
    kind = m
    m, tint, turn = FLOORS.get(m, (m, WHITE, 0))
    if kind == 'earth':                                # a tamped floor is laid over field stones, and feet have worn it down to some of them
        r = p.rng
        for _ in range(max(1, round(nx * ny * U * U / 1.1))):
            x, y, q, a0 = r.uniform(.25, nx * U - .25), r.uniform(.25, ny * U - .25), r.uniform(.07, .21), r.uniform(0, 6.28)
            n = r.choice((5, 6, 7))
            ring = [(x + q * k * cos(a0 + 6.283 * i / n), y + q * k * .78 * sin(a0 + 6.283 * i / n)) for i, k in enumerate(r.uniform(.78, 1.12) for _ in range(n))]
            k = r.uniform(.62, .84)
            for i in range(n):                         # cut from its middle, as its outline may be dented; the earth is banked up round it
                p.face('slab', [(x, y, .009), (*ring[i], .009), (*ring[(i + 1) % n], .009)], tint=(k, .90 * k, .76 * k))
                (ax, ay), (bx, by) = ring[i], ring[(i + 1) % n]
                out = lambda u, v: (x + (u - x) * 1.22, y + (v - y) * 1.22, .001)
                p.face('plaster', [out(ax, ay), out(bx, by), (bx, by, .009), (ax, ay, .009)], tint=[tint, tint, tuple(.62 * v for v in tint), tuple(.62 * v for v in tint)])
    for i in range(0, nx, 2):
        for j in range(0, ny, 2):
            a, b = min(i + 2, nx), min(j + 2, ny)
            p.face(m, [(i * U, j * U, 0), (a * U, j * U, 0), (a * U, b * U, 0), (i * U, b * U, 0)], tint=tint, turn=turn)
    p.solid(0, 0, -.25, nx * U, ny * U, 0)
    return p


def riser(dz, n, ph=0, m='slab', bench=0):
    """The face between two levels. bench n steps the drop as seats .46 deep; the top lip is one long worn stone."""
    p = Piece(f'Riser-{int(round(dz * 100))}-{n}-{m}-{bench}-{ph}', ph)
    L = n * U
    k = bench + 1
    d = dz / k
    for i in range(k):
        y = -.46 * (bench - i)
        z = -dz + i * d
        lip = .13
        p.strip('trim', B['course'], 0, L, [(y - .004, z), (y - .004, z + d - lip)])
        # The top lip stands a finger proud of the paving it meets.
        _row(p, m, 0, L, y - .04, y + (.46 if i < bench else .30), z + d - lip, z + d + (0 if i < bench else .012), each=1.0, c=.026, skip='Y<>' if i < bench else '<>', tint=(.95, .92, .88))
        p.solid(0, y, z, L, y + .5, z + d)
        if i < bench:
            p.socket('seat', L / 2, y + .23, z + d, 0, w=L, d=.42)
    return p


def steps(dz, w, m='slab', cheek=0, tread=.31, rise=.19):
    """A straight flight down from its head at y 0, running to -y. cheek adds a sloping stone wall: 1 left, 2 right, 3 both."""
    n = max(1, round(dz / rise))
    r = dz / n
    p = Piece(f'Steps-{int(round(dz * 100))}-{int(round(w * 100))}-{m}-{cheek}-{n}')
    p.shade = lambda q, k: .8 if k[1] < -.5 else 1.
    for i in range(n):
        z = -r * i
        y = -tread * i
        if i:
            p.box(m, 0, y - .040, z - .055, w, y + tread + .02, z, .020, 'xXY', jit=.0, tint=(1 - .10 * p.rng.random(),) * 3)      # a tread slab, its edge out over the riser
            p.face(m, [(0, y, z - r), (w, y, z - r), (w, y, z - .05), (0, y, z - .05)], tint=(.74,) * 3)
            p.solid(0, y, -dz, w, y + tread, z)
        else:
            p.box(m, 0, -.015, -r, w, .30, 0, .018, 'xXYz')
            p.solid(0, 0, -r, w, .3, 0)
    if dz > 1:                                         # the closed end under the head
        p.face('ashlar', [(w, .285, -dz), (0, .285, -dz), (0, .285, -r), (w, .285, -r)])
        for x, f in ((.004, 1), (w - .004, -1)):       # the head stands a stride past the wall beside the flight
            p.face('ashlar', [(x, .285, -dz), (x, 0, -dz), (x, 0, -.01), (x, .285, -.01)][::f])
        p.solid(0, 0, -dz, w, .285, -r)
    for i in range(max(0, n - 5) if dz > 1 else 0, n):  # and its first treads are open to the side
        for x, f, k in ((.004, 1, 1), (w - .004, -1, 2)):
            if not cheek & k:
                p.face(m, [(x, -tread * i + (tread if i else .285), -dz), (x, -tread * i - .012, -dz), (x, -tread * i - .012, -r * i - .012), (x, -tread * i + (tread if i else .285), -r * i - .012)][::f], tint=DARK)
    run = tread * (n - 1)
    p.face(m, [(0, -run, -dz), (w, -run, -dz), (w, -run - .02, -dz), (0, -run - .02, -dz)])
    t = .30
    for k, x in ((1, -t), (2, w)):
        if cheek & k:
            a = [(x, -run - .25, -dz), (x, .10, -dz), (x, .10, .62), (x, 0, .62), (x, -run - .25, -dz + .62)]
            b = [(x + t, y, z) for _, y, z in a]
            p.face('ashlar', a[::-1])
            p.face('ashlar', b)
            p.face('slab', [a[4], b[4], b[3], a[3]])
            p.face('slab', [a[3], b[3], b[2], a[2]])
            p.face('slab', [a[0], b[0], b[4], a[4]])
            p.face('ashlar', [b[1], a[1], a[2], b[2]])
            ang = atan2(dz, run + .25)
            p.solid(x, -.0, -dz, x + t, .1, .62)
            p.hull(x + t / 2, -(run + .25) / 2, -dz / 2 + .31, t, hypot(run + .25, dz), .62 * cos(ang), 0, ang)
    p.run = run
    return p


# ---------------------------------------------------------------- ceilings

def deck(kind, nx, ny, px=0, py=0, tint=None):
    """Ceiling field seen from below. slab: stone planks. pole: round poles under reed mats. plank: joists and boards."""
    if kind == 'rock':
        return crown(nx, ny, px, py)
    p = Piece(f'Deck-{kind}-{nx}x{ny}-{px}{py}', (px, py))
    X, Y = nx * U, ny * U
    dn = lambda m, z, tn, turn=0: p.face(m, [(0, Y, z), (X, Y, z), (X, 0, z), (0, 0, z)], tint=tn, turn=turn)
    if kind == 'slab':
        dn('flags', 0, (.62, .58, .54))
        k = max(1, round(X / .8))
        for i in range(k):                             # stone planks, every other one hung lower
            if i % 2 == 0:
                p.box('slab', (i + .06) * X / k, 0, -.05 - .02 * p.rng.random(), (i + .94) * X / k, Y, .01, .014, 'yYZ', tint=(.66, .62, .58))
    elif kind == 'pole':
        dn('mat', .17, (.62, .54, .46))
        k = max(1, round(X / .46))
        for i in range(k):
            x = (i + .5) * X / k
            r = p.rng.uniform(.062, .085)
            p.tube('timber', (x + p.rng.uniform(-.02, .02), 0, .085), (x + p.rng.uniform(-.02, .02), Y, .085), r, n=6, caps=False, tint=(.85, .80, .74), v0=p.rng.random() * 3)
    elif kind == 'plank':
        dn('timber', .16, (.55, .50, .46), 0)
        k = nx
        for i in range(k):
            x = (i + .5) * U
            with p.at(x, 0, 0, a=pi / 2):
                p.box('timber', 0, -.07, 0, Y, .07, .165, .012, 'xXZ', tint=(.8, .75, .7))
    elif kind == 'old':
        dn('basalt', 0, (.75, .72, .68))
    elif kind == 'mat':
        dn('mat', .06, (.7, .62, .52))
    p.solid(0, 0, .02, X, Y, .3)
    return p


def beam(kind, n, band='wave', ph=0):
    """A beam n cells long along x, its underside at 0 and its bed .42 up. stone: stepped with painted cheeks. log: hewn timber."""
    p = Piece(f'Beam-{kind}-{n}-{band}-{ph}', ph)
    L = n * U
    if kind == 'stone':
        w = .30
        for a in (0, pi):
            with (p.at() if a == 0 else p.at(L, 0, 0, a=pi)):
                o = B[band][2]
                p.strip('trim', B['mould'], 0, L, [(-w, 0), (-w, .13), (-w + .06, .145)], tint=(.9, .87, .84))
                p.strip('trim', B[band], 0, L, [(-w + .06, .145), (-w + .06, .145 + min(o, .34))])
                if o <= .34:
                    _paint(p, band, 0, L, .145, -w + .06, _ph(p) * U)
                _row(p, 'slab', 0, L, -w - .012, -w + .10, 0, .135, each=1.1, c=.03, skip='Y<>', tint=(.92, .88, .84))
                p.strip('trim', B['mould'], 0, L, [(-w + .06, .145 + min(o, .34)), (-w - .03, .52), (-w - .03, .66)], tint=(.8, .77, .74))
        p.face('slab', [(0, w, .014), (L, w, .014), (L, -w, .014), (0, -w, .014)], tint=(.70, .66, .62))
        p.solid(0, -w, 0, L, w, .66)
    else:
        r = .15
        p.box('timber', 0, -r, 0, L, r, .30, .035, 'xXZ', tint=(.9, .84, .78))
        p.solid(0, -r, 0, L, r, .3)
    return p


def corbel(kind='stone'):
    """The stone a beam end rests on, against the wall. Origin at the wall, under the beam's bed line at z 0."""
    p = Piece(f'Corbel-{kind}')
    for i, (o, h) in enumerate(((.46, .20), (.33, .17), (.18, .16))):
        z = -sum((.20, .17, .16)[:i + 1])
        p.box('slab', -.34 + .03 * i, -o, z, .34 - .03 * i, .02, z + h, .018, 'YZ' if i == 0 else 'YZ', tint=(.92, .88, .84))
    p.solid(-.34, -.33, -.5, .34, 0, 0)
    return p


def vault(span, n, spring=2.30, m='slab', st='elder', ph=0):
    """A stepped corbel vault. span cells wide in x, n cells long in y. It rests on walls whose heads are cut at spring."""
    p = Piece(f'Vault-{m}-{span}x{n}-{int(spring * 100)}-{ph}', (0, ph))
    W, L = span * U, n * U
    cap = .62
    k = max(3, round((W - cap) / 2 / .30))
    out = (W - cap) / 2 / k
    rise = min(.30, 2.3 / k)
    for side in (0, 1):
        with (p.at(0, 0, spring) if side == 0 else p.at(W, L, spring, a=pi)):
            for i in range(k):
                x, z = out * (i + 1), rise * i
                f = 1 - .45 * i / k
                # soffit then face of each course, looking into the room
                p.face('ashlar', [(x - out, 0, z), (x - out, L, z), (x, L, z), (x, 0, z)], tint=(.5 * f,) * 3)
                p.face('ashlar' if (i + 1) % 3 else 'trim', [(x, 0, z), (x, L, z), (x + .02, L, z + rise), (x + .02, 0, z + rise)][::1],
                       tint=(f, f * .98, f * .95), **({} if (i + 1) % 3 else dict(uv=[(0, B['meander'][1]), (L / T, B['meander'][1]), (L / T, B['meander'][0]), (0, B['meander'][0])])))
            p.hull(W / 4, L / 2, rise * k / 2 + .15, hypot(W / 2, rise * k), L, .1, 0, 0) if False else None
    top = spring + rise * k
    p.face('slab', [(W / 2 - cap / 2 - .1, L, top), (W / 2 + cap / 2 + .1, L, top), (W / 2 + cap / 2 + .1, 0, top), (W / 2 - cap / 2 - .1, 0, top)], tint=(.45,) * 3)
    p.solid(0, 0, top, W, L, top + .2)
    p.top, p.steps, p.out, p.rise = top, k, out, rise
    return p


def gable(span, spring=2.30, st='elder', slot=1):
    """The end wall over a vault's springing: a stepped triangle, with a high light slot in it."""
    s = style(st)
    v = vault(span, 1, spring)
    p = Piece(f'Gable-{st}-{span}-{int(spring * 100)}-{slot}'.replace(':', 'x').replace('.', 'p'))
    W = span * U
    sw, sh = .5, .62
    for i in range(v.steps):
        z = spring + v.rise * i
        a = v.out * i
        x0, x1 = a, W - a
        if slot and z + v.rise > spring + .5 and z < spring + .5 + sh and x1 - x0 > sw + .5:
            p.rect(s['body'], x0, W / 2 - sw / 2, z, z + v.rise, 0, tint=(.86,) * 3)
            p.rect(s['body'], W / 2 + sw / 2, x1, z, z + v.rise, 0, tint=(.86,) * 3)
        else:
            p.rect(s['body'], x0, x1, z, z + v.rise, 0, tint=(.86,) * 3)
    if slot:
        zs = [spring + v.rise * i for i in range(v.steps) if spring + v.rise * i + v.rise > spring + .5 and spring + v.rise * i < spring + .5 + sh and W - 2 * v.out * i > sw + .5]
        if zs:
            z0, z1 = zs[0], zs[-1] + v.rise
            _recess(p, 'slab', W / 2 - sw / 2, W / 2 + sw / 2, z0, z1, .42, back=False)
            p.face('glass', [(W / 2 - sw / 2, .42, z0), (W / 2 + sw / 2, .42, z0), (W / 2 + sw / 2, .42, z1), (W / 2 - sw / 2, .42, z1)], uv=_pane(sw, z1 - z0))
            p.box('slab', W / 2 - .05, .2, z0, W / 2 + .05, .3, z1, .01, 'zZ')
            p.socket('daylight', W / 2, .05, (z0 + z1) / 2, 0, w=sw, h=z1 - z0)
    p.solid(0, 0, spring, W, .25, v.top)
    return p


def well(nx, ny, depth=1.1):
    """An open light well through the roof: painted curb, then sky."""
    p = Piece(f'Well-{nx}x{ny}')
    X, Y = nx * U, ny * U
    for a, L, x, y in ((0, X, 0, Y), (-pi / 2, Y, X, Y), (pi, X, X, 0), (pi / 2, Y, 0, 0)):
        with p.at(x, y, 0, a=a):
            p.strip('trim', B['mould'], 0, L, [(.02, .01), (.02, -.05), (-.05, -.06), (-.05, .14)])
            p.strip('trim', B['fret'], 0, L, [(0, .14), (0, .14 + B['fret'][2])])
            _paint(p, 'fret', 0, L, .14)
            p.rect('ashlar', 0, L, .14 + B['fret'][2], depth)
    p.face('sky', [(0, Y, depth), (X, Y, depth), (X, 0, depth), (0, 0, depth)], uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
    p.socket('daylight', X / 2, Y / 2, depth - .1, 0, w=X * .8, h=Y * .8, down=1)
    p.solid(0, 0, depth, X, Y, depth + .2)
    return p


# ---------------------------------------------------------------- piers

def pier(h, w=.92, panel='keeper', plain=0):
    """The council's pier: foot, low jade band, carved panel, red band, fret capital, block. Carved on the two faces across y."""
    p = Piece(f'Pier-{int(round(h * 100))}-{int(w * 100)}-{panel}-{plain}')
    p.shade = _shade(h + .4)
    r = w / 2
    p.box('slab', -r - .11, -r - .11, 0, r + .11, r + .11, .44, .03, 'z', jit=.006)
    p.box('slab', -r - .05, -r - .05, .44, r + .05, r + .05, .74, .02, 'z', jit=.004)
    cap = h - .74
    for k in range(4):
        with p.at(a=k * pi / 2):
            q = r + .035
            def band(b, z, zz, o, x=q):
                t, bt, hh = B[b]
                off = (k * .23)
                p.face('trim', [(-x, -o, z), (x, -o, z), (x, -o, zz), (-x, -o, zz)], uv=[(off, bt), (off + 2 * x / T, bt), (off + 2 * x / T, t), (off, t)])
            band('meander', .50, .68, r + .054, r + .03)
            body0, body1 = .74, cap - .26
            if k % 2 == 0 and panel and not plain:
                px, py, pw, ph = PANELS[panel]
                pw_m = min(w - .16, (body1 - body0 - .12) / 2)
                zz = min(body1 - .06, body0 + .06 + pw_m * 2)
                z0 = body0 + .06
                full = pw_m * 2
                v1 = 1 - py / 1024
                v0 = 1 - (py + ph) / 1024
                v0 = v1 - (v1 - v0) * 1.0
                x = pw_m / 2
                uv = [(px / 2048 + .003, v0), ((px + pw) / 2048 - .003, v0), ((px + pw) / 2048 - .003, v1), (px / 2048 + .003, v1)]
                p.face('relief', [(-x, -r + .01, z0), (x, -r + .01, z0), (x, -r + .01, zz), (-x, -r + .01, zz)], uv=uv)
                if FULL[0]:
                    e = pw_m / 512
                    p.relief('relief', 'panel-' + panel, -x + .03, x - .03, z0 + .03, zz - .03, u0=px + x / e, v0=py + ph + z0 / e, lift=.034, s=e, y=-r + .01, wrap=0, tall=1024)
                p.rect('ashlar', -r, -x, body0, body1, -r)
                p.rect('ashlar', x, r, body0, body1, -r)
                p.rect('slab', -x, x, body0, z0, -r)
                p.rect('slab', -x, x, zz, body1, -r)
            else:
                p.rect('ashlar', -r, r, body0, body1, -r, cuts=(1.4,))
            band('red', body1, body1 + .115, r + .015, r + .015)
            band('fret', cap, cap + B['fret'][2], r + .035)
            _paint(p, 'fret', -q, q, cap, -r - .034, k * .23 * T + q, lift=.022)
    p.box('slab', -r - .06, -r - .06, cap - .145, r + .06, r + .06, cap, .02)
    p.box('slab', -r - .09, -r - .09, cap + B['fret'][2], r + .09, r + .09, cap + .44, .02)
    p.box('slab', -r, -r, cap + .44, r, r, h, .015, 'z')
    p.solid(-r - .08, -r - .08, 0, r + .08, r + .08, .7)
    p.solid(-r, -r, .7, r, r, h)
    return p


def _lash(p, r, z, turns, thick=.017, e=.045):
    """Turns of rope round a squared post: 48 triangles a turn."""
    base = [(-r + e, -r), (r - e, -r), (r, -r + e), (r, r - e), (r - e, r), (-r + e, r), (-r, r - e), (-r, -r + e)]
    for i in range(turns):
        c = z + (i - (turns - 1) / 2) * thick * 1.95
        rows = [[(x + o * thick * (x / r), y + o * thick * (y / r), c + s * thick) for x, y in base] for s, o in ((-1, 0.), (-.5, 1.), (.5, 1.), (1, 0.))]
        run = 0.
        for k in range(8):
            q = (k + 1) % 8
            L = hypot(base[q][0] - base[k][0], base[q][1] - base[k][1])
            for j in range(3):
                v = [.02 + .30 * run + .01 * i, .02 + .30 * (run + L) + .01 * i]
                u = [.62 + .05 * i + .012 * j, .632 + .05 * i + .012 * j]
                p.face('bits', [rows[j][k], rows[j][q], rows[j + 1][q], rows[j + 1][k]], uv=[(u[0], v[0]), (u[0], v[1]), (u[1], v[1]), (u[1], v[0])], tint=(.72 if j != 1 else 1.,) * 3)
            run += L


def stub(h, w=.34, m='timber'):
    """A plain post under a timber beam: hewn trunk on a stone shoe."""
    p = Piece(f'Stub-{m}-{int(round(h * 100))}-{int(w * 100)}')
    p.shade = _shade(h + .5)
    r = w / 2
    p.box('slab', -r - .08, -r - .08, 0, r + .08, r + .08, .26, .025, 'z')
    if m == 'timber':
        p.box(m, -r, -r, .26, r, r, h, .045, 'zZ', turn=1)
    else:                                              # stone comes in drums, each cut to sit on the last, and ropes have worn a waist in the second
        z, k = .26, 0
        for t in (.62, .50, .72, 9):
            z1 = min(z + t, h - .34)
            q = r - (.012 if k % 2 else 0)
            p.box(m, -q, -q, z, q, q, z1 - .006, .030, 'z', jit=.006)
            z, k = z1, k + 1
        _lash(p, r + .004, 1.16, 6)                    # where the watch hang their lines
    p.box(m, -r - .10, -r * .92, h - .34, r + .10, r * .92, h - .17, .02, '')      # a stepped bolster, the town's mark in wood
    p.box(m, -r - .30, -r * .8, h - .17, r + .30, r * .8, h, .02, 'Z')
    if m == 'timber':                                  # rope binds the head, and again low down where goods knock it
        _lash(p, r + .002, h - .46, 5)
        _lash(p, r + .002, .74, 3)
    p.solid(-r, -r, 0, r, r, h)
    return p


# ---------------------------------------------------------------- fixed fittings

def course(n):
    """A string course where one storey's wall stands on another's with no floor between."""
    p = Piece(f'Course-{n}')
    p.box('slab', 0, -.12, -.09, n * U, .02, .03, .022, 'xX', jit=.004)
    p.box('slab', 0, -.085, -.15, n * U, .02, -.09, .016, 'xXZ')
    return p


def fascia(n, z0=3.0, z1=3.66, m='wave'):
    """The open edge of an upper floor: a painted band between the ceiling below and the paving above. Seen from -y."""
    p = Piece(f'Fascia-{n}-{int(z0 * 100)}-{int(z1 * 100)}-{m}')
    L = n * U
    h = min(B[m][2], z1 - z0 - .14)
    p.strip('trim', B[m], 0, L, [(0, z0 + .06), (0, z0 + .06 + h)])
    if h == B[m][2]:
        _paint(p, m, 0, L, z0 + .06)
    p.box('slab', 0, -.06, z0 - .02, L, .10, z0 + .06, .015)
    p.box('slab', 0, -.08, z0 + .06 + h, L, .12, z1 + .012, .02)
    p.solid(0, -.05, z0, L, .1, z1)
    return p


def stairwall(run, rise=3.66, w=.32, guard=.0, foot=0., m='fret', cut=''):
    """The wall on the open side of a flight: it follows the treads up and stands as the guard of the floor above. Head at y 0.

    Its room side (+x) has a foot course and a quoin at the high end. cut makes more of it: lamp, shelf, or the name of a carved panel."""
    p = Piece(f'Stairwall-{int(run * 100)}-{int(rise * 100)}-{int(foot * 100)}-{m}' + (f"-{'niche' if cut == 'lamp' else cut}" if cut else ''))
    t = w
    full, run = run, run - foot                      # foot leaves the first treads open to the side
    a = [(0, .02, -rise), (0, .02, guard), (0, -.55, guard), (0, -run - .1, -rise + .80 + foot * .9), (0, -run - .1, -rise)]
    b = [(t, y, z) for _, y, z in a]
    p.face('ashlar', a[::-1])
    p.face('slab', [a[4], b[4], b[3], a[3]])
    p.face('ashlar', [b[0], a[0], a[1], b[1]])
    q = np.array([(*v, 0, 0) for v in b], 'f8')
    if cut in ('lamp', 'shelf'):
        n, z0, z1 = (.22, 1.22, 1.72) if cut == 'lamp' else (.52, .72, 1.86)
        mid = -1.15 if cut == 'lamp' else -.95
        y0, y1, z0, z1 = mid - n, mid + n, z0 - rise, z1 - rise
        parts = [_between(q, -99, y0, 1), _between(q, y1, 99, 1), *(_between(_between(q, y0, y1, 1), *k, 2) for k in ((-99, z0), (z1, 99)))]
        with p.at(t, y0, -rise, a=pi / 2):
            z0, z1, n = z0 + rise, z1 + rise, 2 * n
            _recess(p, 'slab', 0, n, z0, z1, .24, tint=(.36, .31, .27) if cut == 'lamp' else (.8, .74, .66))
            p.box('slab', -.07, -.10, z0 - .10, n + .07, .02, z0, .014, 'Y')
            _lintel(p, -.14, n + .14, z1, h=.2, o=.05)
            if cut == 'lamp':
                p.socket('lamp', n / 2, .06, z0, 0, out=.40)
            else:
                p.box('timber', 0, .02, 1.27, n, .24, 1.32, .008, 'xXY')
                for z in (z0, 1.32):
                    p.socket('shelf', n / 2, .12, z, 0, w=n, d=.2, h=.44)
    else:
        parts = [q]
    for q in parts:
        p.face('ashlar', q[:, :3])
    with p.at(t, -run - .1, -rise, a=pi / 2):
        L = run + .12
        _row(p, 'slab', 0, L, -.05, 0, 0, .30, skip='zY')
        for i, z in enumerate(np.linspace(.30, rise - .02, 9)[:-1]):      # quoins, long and short by turns
            p.box('slab', L - (.44 if i % 2 else .28), -.042, z + .012, L, 0, z + (rise - .32) / 8 - .012, .022, 'Y', tint=((.92, .88, .80), (1, .96, .88))[i % 3 > 0])
        if cut in PANELS:
            px, py, pw, ph = PANELS[cut]
            hh = 1.36
            e = hh / 1024
            c, z0 = L - 1.12, .62
            p.box('slab', c - .43, -.045, z0 - .09, c + .43, 0, z0 + hh + .09, .02, 'Y')
            v = 1 - (py + ph) / 1024, 1 - py / 1024
            u = px / 2048 + .003, (px + pw) / 2048 - .003
            p.face('relief', [(c - .34, -.047, z0), (c + .34, -.047, z0), (c + .34, -.047, z0 + hh), (c - .34, -.047, z0 + hh)], uv=[(u[0], v[0]), (u[1], v[0]), (u[1], v[1]), (u[0], v[1])])
            p.relief('relief', 'panel-' + cut, c - .34, c + .34, z0, z0 + hh, u0=px + (.34 - c) / e, v0=py + ph + z0 / e, lift=.03, s=e, y=-.047, wrap=0, tall=1024)
    c = .05
    for (y0, z0), (y1, z1) in (((-run - .15, -rise + .78 + foot * .9), (-.55, guard - .02)), ((-.55, guard - .02), (.04, guard - .02))):
        q = [(-c, y0, z0), (t + c, y0, z0), (t + c, y1, z1), (-c, y1, z1)]
        up = [(x, y, z + .12) for x, y, z in q]
        p.face('slab', up)
        p.face('slab', q[::-1])
        p.face('slab', [q[3], q[0], up[0], up[3]])
        p.face('slab', [q[1], q[2], up[2], up[1]])
        p.face('slab', [q[0], q[1], up[1], up[0]])
        p.face('slab', [q[2], q[3], up[3], up[2]])
    if m:                                              # a painted band climbs with the treads under the coping
        (_, y0, z0), (_, y1, z1) = a[3], a[2]
        tt, bt, hb = B[m]
        s = hypot(y1 - y0, z1 - z0) / T
        o = .13
        for x, f in ((-.012, 1), (t + .012, -1)):
            q = [(x, y0, z0 - o - hb), (x, y1, z1 - o - hb), (x, y1, z1 - o), (x, y0, z0 - o)]
            uv = [(0, bt), (s, bt), (s, tt), (0, tt)]
            p.face('trim', q[::-f], uv=uv[::-f])
            e = [(0, y0, z0 - o - hb), (0, y1, z1 - o - hb), (0, y1, z1 - o), (0, y0, z0 - o)] if f > 0 else [(t, y, z) for _, y, z in q]
            for i in range(4):                         # its four edges
                r = [e[i], e[(i + 1) % 4], q[(i + 1) % 4], q[i]]
                p.face('trim', r[::f], uv=[(0, bt), (s, bt), (s, bt + .004), (0, bt + .004)][::f], tint=(.8,) * 3)
    low, k = .80 + foot * .9, 6                        # the solid climbs with the coping, from the height the wall is drawn at its foot
    for i in range(k):
        y0, y1 = -run - .1 + (run - .45) * i / k, -run - .1 + (run - .45) * (i + 1) / k
        p.solid(0, y0, -rise, t, y1, -rise + low + (rise + guard - low) * (i + .5) / k)
    p.solid(0, -.55, -rise, t, .02, guard + .1)
    return p


def hatch(nx, ny, z0, z1):
    """The four faces of a floor's thickness round a stair hole."""
    p = Piece(f'Hatch-{nx}x{ny}-{int(z0 * 100)}-{int(z1 * 100)}')
    X, Y = nx * U, ny * U
    for a, L, x, y in ((0, X, 0, Y), (-pi / 2, Y, X, Y), (pi, X, X, 0), (pi / 2, Y, 0, 0)):
        with p.at(x, y, 0, a=a):
            p.rect('slab', 0, L, z0, z1, .008, tint=(.8, .76, .7), two=True)     # its back shows past the joists
    return p


def gate(w=1.36, h=2.3):
    """The masons' sealed door: a slab of the old stone on a bronze pin, in a stepped frame. It swings; the frame stays."""
    p = Piece(f'Gate-{int(w * 100)}')
    _frame(p, 0, w, h, 'glyph', w=.26, out=.10)
    with p.at(w, .32, 0, a=pi):
        _frame(p, 0, w, h, None, w=.26, out=.10)
    p.socket('gate', w / 2, .16, 0, 0, w=w, h=h)
    return p


def parapet(n, h=.86, w=.34, ends=3):
    """The thick low wall round a stair well or a pit, capped with long worn slabs. Along x, centred on y 0."""
    p = Piece(f'Parapet-{n}-{int(h * 100)}-{int(w * 100)}-{ends}')
    L, r = n * U, w / 2
    for a, x, y, q in ((0, 0, -r, L), (pi, L, r, L)):
        with p.at(x, y, 0, a=a):
            p.rect('ashlar', 0, q, 0, h - .14, 0)
            _row(p, 'slab', -.03, q + .03, -.03, .01, 0, .2, skip='Y')     # its foot is seen from the stair below
            _stones(p, 'ashlar', 0, q, .2, h - .15)
    p.face('slab', [(0, r, 0), (L, r, 0), (L, -r, 0), (0, -r, 0)], tint=DARK)
    for k, a, x in ((1, -pi / 2, 0), (2, pi / 2, L)):
        if ends & k:
            with p.at(x, r if k == 1 else -r, 0, a=a):
                p.rect('ashlar', 0, w, 0, h - .14, 0)
    k = max(1, round(L / 1.5))
    for i in range(k):
        o = p.rng.uniform(-.008, .008)
        p.box('slab', i * L / k - (.05 if i == 0 else 0), -r - .05, h - .14 + o, (i + 1) * L / k + (.05 if i == k - 1 else 0), r + .05, h + o, .03, jit=.006)
    p.solid(0, -r - .03, 0, L, r + .03, h)
    p.socket('ledge', L / 2, 0, h, 0, w=L, d=w)
    return p


def sconce():
    """A stone ledge on two small corbels, a lamp's width, for a wall with no niche."""
    p = Piece('Sconce')
    p.box('slab', -.21, -.27, -.09, .21, .03, 0, .015, 'Y')
    p.box('slab', -.14, -.19, -.20, .14, .03, -.09, .015, 'YZ')
    p.box('slab', -.07, -.11, -.32, .07, .03, -.20, .015, 'YZ')
    p.solid(-.2, -.26, -.2, .2, 0, 0)
    p.socket('lamp', 0, -.14, 0, 0, out=.26)
    return p


def treescreen(w=2.4, h=1.95):
    """The tree-minders' screen: a tree worked in dark cord on fine reed cloth by people's hands, a lit pane's depth behind it."""
    p = Piece(f'TreeScreen-{int(w * 100)}')
    p.face('tree', [(-w / 2, 0, .42), (w / 2, 0, .42), (w / 2, 0, .42 + h), (-w / 2, 0, .42 + h)], uv=[(0, 0), (1, 0), (1, 1), (0, 1)], two=True)
    for x in (-w / 2, w / 2):
        p.box('timber', x - .07, -.07, 0, x + .07, .07, h + .72, .02, 'z', turn=1)
    p.box('timber', -w / 2 - .25, -.08, h + .40, w / 2 + .25, .08, h + .56, .02)
    p.box('timber', -w / 2, -.06, .30, w / 2, .06, .42, .015, 'xX')
    p.solid(-w / 2, -.06, 0, w / 2, .06, h + .6)
    return p


def rubbleheap(w=1.6, d=1.1, h=.5, seed=0):
    """Broken stone, a few big blocks over a low skirt."""
    p = Piece(f'Heap-{int(w * 100)}-{int(h * 100)}-{seed}')
    g = p.rng
    n = 9
    ring = [(w / 2 * cos(2 * pi * i / n) * g.uniform(.8, 1.1), d / 2 * sin(2 * pi * i / n) * g.uniform(.8, 1.1), .0) for i in range(n)]
    mid = [(x * .5, y * .5, h * g.uniform(.45, .7)) for x, y, _ in ring]
    for i in range(n):
        k = (i + 1) % n
        p.face('rock', [ring[i], ring[k], mid[k], mid[i]])
        p.face('rock', [mid[i], mid[k], (0, 0, h * .8)])
    for i in range(7):
        a = g.uniform(0, 2 * pi)
        s = g.uniform(.16, .34)
        with p.at(cos(a) * w * .3, sin(a) * d * .3, h * g.uniform(.05, .5), a=g.uniform(0, 3), rx=g.uniform(-.4, .4), ry=g.uniform(-.4, .4)):
            p.box('ashlar', -s, -s * .7, -s * .4, s, s * .7, s * .55, .03, jit=.03)
    p.solid(-w * .4, -d * .4, 0, w * .4, d * .4, h)
    return p


def block(w=1.5, d=1.1, h=.95):
    """A sawn quarry block on two chocks."""
    p = Piece(f'Block-{int(w * 100)}-{int(h * 100)}')
    for x in (-w * .3, w * .3):
        p.box('timber', x - .09, -d / 2 - .1, 0, x + .09, d / 2 + .1, .13, .015, 'z')
    p.box('rock', -w / 2, -d / 2, .13, w / 2, d / 2, .13 + h, .035, jit=.02)
    for i in range(7):                                 # the row of wedges that is to split it, and the line they were set out by
        x, t = -w / 2 + w * (i + .7) / 7.4, .13 + h
        p.box('timber', x - .045, -.030, t - .02, x + .045, .030, t + .006, .004, 'z', tint=(.18, .15, .12))
        p.box('bits', x - .030, -.012, t - .01, x + .030, .012, t + .050 + p.rng.uniform(0, .03), .004, 'z', tint=(.62, .52, .40))
    for s, y in ((1, -d / 2), (-1, d / 2)):            # chisel strokes on the faces already begun
        for i in range(16):
            x, z = p.rng.uniform(-w / 2 + .1, w / 2 - .2), p.rng.uniform(.25, h - .05)
            q = [(x, y - s * .008, z), (x + .012, y - s * .008, z - .008), (x + .085, y - s * .008, z + .10), (x + .073, y - s * .008, z + .108)]
            p.face('slab', q[::s], tint=(1., .97, .90))
    p.solid(-w / 2, -d / 2, 0, w / 2, d / 2, h + .13)
    return p


def _pointed(w, h, r, n=7):
    """Outline of a pointed arch grown outwards by r: foot, springing, point, springing, foot."""
    c = .34 * w
    R = w / 2 + c + r
    top = (R * R - c * c) ** .5
    s = h - ((w / 2 + c) ** 2 - c * c) ** .5             # springing
    a1 = atan2(top, c)
    left = [(c - R * cos(a1 * i / n) , s + R * sin(a1 * i / n)) for i in range(n + 1)]
    return [(left[0][0], 0), *left, *((-x, z) for x, z in left[-2::-1]), (-left[0][0], 0)]


def arch(w=1.5, h=2.3, d=.7, m='velothi', rings=3, back=1):
    """A pointed niche of nested rings with a seat and a leaf shaped stone, the Velothi mark; with back 0 a rib to walk under."""
    p = Piece(f'Arch-{m}-{int(w * 100)}-{int(h * 100)}-{int(d * 100)}-{rings}-{back}')
    e = .20 if back else .13
    f = lambda q, y: (q[0], y, q[1])
    for k in range(rings):
        y0, y1 = (-.10 * (k + 1), 0.) if back else (.09 * k, d - .09 * k)
        A, B_ = _pointed(w, h, e * k), _pointed(w, h, e * (k + 1))
        for i in range(len(A) - 1):
            a0, a1, b0, b1 = A[i], A[i + 1], B_[i], B_[i + 1]
            t = 1 - .14 * p.rng.random()
            p.face(m, [f(b0, y0), f(a0, y0), f(a1, y0), f(b1, y0)], tint=(t,) * 3)
            p.face(m, [f(a0, y0), f(a0, y1), f(a1, y1), f(a1, y0)], tint=(t * .72,) * 3)
            p.face(m, [f(b0, y1), f(b0, y0), f(b1, y0), f(b1, y1)], tint=(t * .9,) * 3)
            if not back:
                p.face(m, [f(b0, y1), f(b1, y1), f(a1, y1), f(a0, y1)], tint=(t,) * 3)
    if back:
        line = _pointed(w, h, 0)
        p.face(m, [f(q, -.014) for q in line][::-1], tint=(.40, .38, .36))
        inner = _pointed(w * .42, h * .74, 0)            # the leaf stone in the back
        for i in range(len(inner) - 1):
            p.face(m, [f(inner[i], -.014), f(inner[i], -.13), f(inner[i + 1], -.13), f(inner[i + 1], -.014)][::-1], tint=(.5, .48, .45))
        p.face(m, [f(q, -.13) for q in inner][::-1], tint=(.72, .70, .66))
        _row(p, m, -w / 2 - .3, w / 2 + .3, -.60, 0, 0, .44, each=.8, c=.03, skip='Yz')
        _row(p, m, -w / 2 - .36, w / 2 + .36, -.68, 0, .44, .56, each=.9, c=.03, skip='Y')
        p.solid(-w / 2 - .36, -.66, 0, w / 2 + .36, 0, .56)
        for x in (-w / 2 - e * rings, w / 2):
            p.solid(x, -.10 * rings, .56, x + e * rings, 0, h * .62)
        p.socket('lamp', 0, -.42, .56, 0)
    else:
        A, B_ = _pointed(w, h, 0, 4), _pointed(w, h, e * rings, 4)
        for (ax, az), (bx, bz), (cx, cz), (ex, ez) in zip(A, A[1:], B_, B_[1:]):       # the rib is solid along its curve
            mx, mz, a = (ax + bx + cx + ex) / 4, (az + bz + cz + ez) / 4, atan2(bz - az, bx - ax)
            with p.at(mx, 0, mz, a=pi / 2):
                p.hull(d / 2, 0, 0, d, hypot(bx - ax, bz - az), e * rings, 0, -a)
        for x in (-w / 2 - e * rings, w / 2):            # a base and a ring stone
            p.box(m, x - .06, -.06, 0, x + e * rings + .06, d + .06, .34, .03, 'z')
            p.box(m, x - .05, -.05, h * .44, x + e * rings + .05, d + .05, h * .44 + .16, .03)
    return p


def pointvault(span, n, top=4.1, m='ivory'):
    """A smooth pointed vault from the floor up: span cells across x, n along y. Ribs stand under it as arches."""
    p = Piece(f'PointVault-{m}-{span}x{n}-{int(top * 100)}')
    W, L = span * U, n * U
    line = _pointed(W, top, 0, 6)
    v = 0.
    for (x0, z0), (x1, z1) in zip(line[1:-1], line[2:-1]):
        q = hypot(x1 - x0, z1 - z0)
        t = .92 - .10 * max(z0, z1) / top
        for j in range(0, n, 2):
            y0, y1 = j * U, min(j + 2, n) * U
            p.face(m, [(x0 + W / 2, y0, z0), (x0 + W / 2, y1, z0), (x1 + W / 2, y1, z1), (x1 + W / 2, y0, z1)],
                   uv=[(y0 / T, v), (y1 / T, v), (y1 / T, v + q / T), (y0 / T, v + q / T)], tint=(t,) * 3)
        v += q / T
        x, z, a = (x0 + x1) / 2 + W / 2, (z0 + z1) / 2, atan2(z1 - z0, x1 - x0)        # solid where it leans in, a hand thick behind its face
        with p.at(x - .1 * sin(a), 0, z + .1 * cos(a), a=pi / 2):
            p.hull(L / 2, 0, 0, L, q + .06, .2, 0, -a)
    p.solid(0, 0, top, W, L, top + .2)
    return p


def pointend(span, top=4.1, m='ivory'):
    """The wall that closes a pointed vault, seen from -y."""
    p = Piece(f'PointEnd-{m}-{span}-{int(top * 100)}')
    W = span * U
    line = [(x + W / 2, z) for x, z in _pointed(W, top, 0, 6)]
    s = line[1][1]
    up = line[1:-1]
    k = len(up)
    for i in range(k // 2):                              # course by course, so its joints run level
        a, b, c, d = up[i], up[i + 1], up[k - 2 - i], up[k - 1 - i]
        p.face(m, [(a[0], 0, a[1]), (d[0], 0, d[1]), (c[0], 0, c[1]), (b[0], 0, b[1])], tint=(.9,) * 3)
    return p


# ---------------------------------------------------------------- broken rock

def _crag(x, z, amp=.34):
    """How far the rock stands out: broken by slanting beds, repeating every four cells along x."""
    k = 2 * pi / (4 * U)
    g = sin(k * x + 1.3 * z + .6) * .42 + sin(2 * k * x - 2.1 * z + 2.) * .30 + sin(5 * k * x + 3.7 * z) * .17 + sin(3 * k * x - 6.1 * z + 1.) * .15
    return amp * max(0, .5 + .5 * g) ** 1.4


def _crags(p, f, n, z1, holes=(), y=0., flip=0, ph=0, z0=0.):
    """A rock face of n cells by z1, on a grid of about .45 m."""
    nx, nz = 2 * n, max(2, round((z1 - z0) / .5))
    X = [i * n * U / nx for i in range(nx + 1)]
    Zs = [z0 + (z1 - z0) * j / nz for j in range(nz + 1)]
    pt = lambda i, j: (X[i], y - _crag(X[i] + ph * U, Zs[j] * (1 + 0 * i)) , Zs[j])
    for i in range(nx):
        for j in range(nz):
            a, b, c, d = pt(i, j), pt(i + 1, j), pt(i + 1, j + 1), pt(i, j + 1)
            t = .82 + .18 * p.rng.random()
            for q in ((a, b, c), (a, c, d)) if (i + j) % 2 else ((a, b, d), (b, c, d)):
                p.face('rock', list(q), uv=[((v[0] + ph * U) / T, v[2] / T) for v in q], tint=(t,) * 3)
    for i, f in ((0, 1), (nx, -1)):                    # its two ends, which show where the rock stops short of a corner
        for j in range(nz):
            a, b = pt(i, j), pt(i, j + 1)
            p.face('rock', [(X[i], y, a[2]), a, b, (X[i], y, b[2])][::f], tint=(.72,) * 3)


def crag(n, h=4.0, ph=0):
    """A wall of quarried rock, broken along its beds."""
    p = Piece(f'Crag-{n}-{int(h * 100)}-{ph}', ph)
    p.shade = _shade(h)
    _crags(p, 0, n, h, ph=ph)
    p.solid(0, -.12, 0, n * U, .25, h)
    return p


def crown(nx, ny, px=0, py=0):
    """The rock overhead, broken downwards."""
    p = Piece(f'Crown-{nx}x{ny}-{px}{py}', (px, py))
    X = [i * U for i in range(nx + 1)]
    Y = [j * U for j in range(ny + 1)]
    k = 2 * pi / 4
    g = lambda i, j: (X[i], Y[j], -.45 * max(0, .5 + .34 * sin(k * (i + px) + k * (j + py)) + .30 * sin(2 * k * (i + px) - k * (j + py) + 1.) + .2 * sin(k * (i + px) + 2 * k * (j + py) + 2.)))
    for i in range(nx):
        for j in range(ny):
            a, b, c, d = g(i, j), g(i + 1, j), g(i + 1, j + 1), g(i, j + 1)
            t = .50 + .12 * p.rng.random()
            for q in ((a, d, c), (a, c, b)):
                p.face('rock', list(q), uv=[((v[0] + px * U) / T, (v[1] + py * U) / T) for v in q], tint=(t,) * 3)
    p.solid(0, 0, .02, nx * U, ny * U, .3)
    return p


def breach(st, n=4, ph=0, h=4.0, st2=None, w=2.1, up=2.7, thick=.9):
    """Where the masons broke through: a ragged hole in rock a stride thick. The far side shows the older stone, broken back."""
    p = Piece(f'Breach-{n}-{int(h * 100)}-{int(w * 100)}-{ph}', ph)
    g = p.rng
    L, c = n * U, n * U / 2
    k = 11
    ang = [pi * (1 - i / (k - 1)) for i in range(k)]
    hole = lambda s, j: [(c + s * w / 2 * cos(a) * (1.0 if i in (0, k - 1) else g.uniform(.86, 1 + j)), 0 if i in (0, k - 1) else up * (.12 + .88 * max(0, sin(a)) ** .55) * g.uniform(.95, 1 + j * .6)) for i, a in enumerate(ang)]
    rim = [(0, 0), (0, h * .33), (0, h * .7), (0, h), (L * .25, h), (c, h), (L * .75, h), (L, h), (L, h * .7), (L, h * .33), (L, 0)]
    A, M_, B_ = hole(1.12, .10), hole(1.0, .06), hole(1.2, .12)
    ya, yb = -.10, thick
    for mat, R, y, back in ((style(st)['body'], A, ya, 0), (style(st2 or st)['body'], B_, yb, 1)):
        for i in range(k - 1):
            q = [(*rim[i], y if not back else y), (*R[i], y), (*R[i + 1], y), (*rim[i + 1], y)]
            q = [(a, yy + (0 if v in (0, 3) else (-.12 if not back else .05) * g.random()), b) for v, (a, b, yy) in enumerate(q)]
            for t3 in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
                t = .85 + .15 * g.random()
                p.face(mat, list(t3) if not back else list(t3)[::-1], uv=[(v[0] / T, v[2] / T) for v in t3][:: 1 if not back else -1], tint=(t,) * 3)
    for (R, y0), (S, y1), t0 in (((A, ya - .05), (M_, thick * .45), 1.1), ((M_, thick * .45), (B_, thick + .02), 1.1)):
        for i in range(k - 1):
            q = [(R[i][0], y0, R[i][1]), (S[i][0], y1, S[i][1]), (S[i + 1][0], y1, S[i + 1][1]), (R[i + 1][0], y0, R[i + 1][1])]
            for t3 in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
                t = t0 * (.8 + .2 * g.random())
                p.face('rock', list(t3), tint=(t,) * 3)
    body = style(st2 or st)['body']                    # its two ends, where the room runs past it
    p.face(body, [(0, thick, 0), (0, 0, 0), (0, 0, h), (0, thick, h)])
    p.face(body, [(L, 0, 0), (L, thick, 0), (L, thick, h), (L, 0, h)])
    x0, x1 = c - w / 2 + .05, c + w / 2 - .05
    p.solid(0, 0, 0, x0, thick, h)
    p.solid(x1, 0, 0, L, thick, h)
    p.solid(x0, 0, up * .86, x1, thick, h)
    return p


def cutfill(n=4, w=2.62, up=2.95, y=.24, thick=.42):
    """The broken wall made good: courses of new squared stone, each fitted to the last, filling the masons' breach from side to side."""
    p = Piece(f'CutFill-{n}')
    g = p.rng
    c, z, k = n * U / 2, 0., 0
    while z < up - .05:
        h = min(up - z, g.uniform(.30, .44))
        x = c - w / 2
        while x < c + w / 2 - .05:
            q = min(c + w / 2 - x, g.uniform(.48, .86))
            if c + w / 2 - x - q < .3:
                q = c + w / 2 - x
            o, t = g.uniform(0, .025), g.uniform(.86, 1.)
            p.box('ashlar', x, y - o, z, x + q, y + thick + o, z + h, .018, tint=(t, t, t * .98))
            x += q
        z += h
        k += 1
    p.solid(c - w / 2, y, 0, c + w / 2, y + thick, up)
    return p


def coldstone(h=1.0):
    """A clear stone that has burned cold since the ivory halls stood, on its own fluted stand."""
    p = Piece(f'ColdStone-{int(h * 100)}')
    for i, (r, z0, z1) in enumerate(((.34, 0, .16), (.24, .16, h - .14), (.31, h - .14, h))):
        p.tube('ivory', (0, 0, z0), (0, 0, z1), r, n=8, caps=True)
    n = 6
    for k in range(n):
        a, b = 2 * pi * k / n, 2 * pi * (k + 1) / n
        r = .13
        A_, B2 = (r * cos(a), r * sin(a), h + .22), (r * cos(b), r * sin(b), h + .22)
        for tip, q in (((0, 0, h + .62), (A_, B2)), ((0, 0, h - .02), (B2, A_))):
            p.face('sky', [q[0], q[1], tip], uv=[(.2, .2), (.8, .2), (.5, .8)], tint=(.35, .75, 1.))
    p.solid(-.3, -.3, 0, .3, .3, h + .5)
    p.socket('cold', 0, 0, h + .4, 0)
    return p


def gateleaf(w=1.5, h=2.5, t=.22):
    """The sealed slab itself, its pin on the left as seen from -y. The masons' square spiral is cut in both faces."""
    p = Piece(f'GateLeaf-{int(w * 100)}-{int(h * 100)}')
    p.box('basalt', 0, 0, .02, w, t, h, .03, tint=(1.3, 1.25, 1.2))
    px, py, pw, ph = PANELS['maze']
    e = (w - .24) / 512
    for a, x, y in ((0, 0, 0), (pi, w, t)):
        with p.at(x, y, 0, a=a):
            z0 = (h - 1024 * e) / 2
            p.relief('relief', 'panel-maze', .16, w - .16, .06, h - .06, u0=px - .12 / e, v0=py + ph + z0 / e, lift=.035, s=e, wrap=0, tall=1024, tint=(.40, .41, .40))
    p.tube('basalt', (0, t / 2, 0), (0, t / 2, h + .05), .055, n=6)
    p.solid(0, 0, 0, w, t, h)
    return p


def gateframe(w=1.5, h=2.5):
    """What the sealed slab hangs in, on the face of a wall that looks to -y: a socket stone over it, a sill with the pin's hole, and the stop it closes on."""
    p = Piece(f'GateFrame-{int(w * 100)}-{int(h * 100)}')
    p.box('basalt', -.30, -.34, h + .03, w + .24, .02, h + .30, .03, tint=(1.15, 1.1, 1.05))
    p.box('basalt', -.24, -.32, 0, w + .18, .02, .035, .012, 'z', tint=(1.1, 1.05, 1.0))
    p.box('basalt', w + .03, -.27, .03, w + .17, .02, h + .04, .02, 'zZ', tint=(1.15, 1.1, 1.05))
    p.solid(-.30, -.34, h + .03, w + .24, 0, h + .30)
    p.solid(w + .03, -.27, 0, w + .17, 0, h)
    return p


def aged(make):
    """The same piece in the dark stone of the old foundations."""
    @functools.wraps(make)
    def f(*a, **k):
        p = make(*a, **k)
        p.key += '-old'
        for m in ('slab', 'ashlar'):
            if m in p.tri:
                p.tri.setdefault('basalt', []).extend((P, UV, N, C) for P, UV, N, C in p.tri.pop(m))
        return p
    return f


def bench(n, d=.46, h=.46, ends=3):
    """Stone seat along a wall, n cells: slabs on two or three feet, or solid."""
    p = Piece(f'Bench-{n}-{int(d * 100)}-{ends}')
    L = n * U
    _row(p, 'slab', 0, L, -d + .05, 0, 0, h - .12, each=.72, c=.020, skip='YzZ', out=.012)
    _row(p, 'slab', 0, L, -d, .02, h - .12, h, each=1.15, c=.026, skip='Yz' + ('' if ends & 1 else '<') + ('' if ends & 2 else '>'), out=.02)
    for k, x in ((1, 0), (2, L)):
        if ends & k:
            x += .004 if k == 2 else -.004               # clear of the packed joint behind the front stones
            pts = [(x, -d + .05, 0), (x, 0, 0), (x, 0, h - .12), (x, -d + .05, h - .12)]
            p.face('slab', pts[::-1] if k == 1 else pts)
    p.solid(0, -d, 0, L, 0, h)
    p.socket('seat', L / 2, -d / 2, h, 0, w=L, d=d)
    return p


def bunk(n=2, d=1.0, h=.46, mat=1):
    """Stone sleeping bench with a raised head end; the mat is woven in."""
    p = Piece(f'Bunk-{n}-{mat}')
    L = 2.16 if n == 2 else n * U
    p.box('ashlar', 0, -d, 0, L, .02, h - .10, .015, 'YzZ')
    p.box('slab', -.03, -d - .04, h - .10, L + .03, .02, h, .025, 'Y')
    if mat:
        p.box('slab', 0, -d, h, .26, .02, h + .12, .03, 'Yz')
    if mat:
        p.box('mat', .30, -d + .08, h, L - .08, -.08, h + .045, .02, 'z')
    p.solid(0, -d, 0, L, 0, h)
    p.socket('bed', L / 2, -d / 2, h + .045 * mat, 0, w=L, d=d, h=1.0)
    return p


def tier(n=2, levels=2, d=.95):
    """Crew bunks: hewn posts, slung mat beds, a ladder peg rail. Two high."""
    p = Piece(f'Tier-{n}-{levels}')
    L = n * U + .16
    H = 1.15 * levels + .45
    for x in (0, L):
        for y in (-d, -.09):
            p.box('timber', x - .055, y - .055, 0, x + .055, y + .055, H, .014, 'z', turn=1)
    for i in range(levels):
        z = .42 + 1.15 * i
        for y in (-d, -.09):
            p.box('timber', 0, y - .04, z - .09, L, y + .04, z + .06, .012, 'xX')
        for x in (0, L):
            with p.at(x, 0, 0, a=pi / 2):
                p.box('timber', -d, -.035, z - .07, -.09, .035, z + .05, .01, 'xX')
        p.face('mat', [(.05, -d + .04, z), (L - .05, -d + .04, z), (L - .05, -.13, z), (.05, -.13, z)])
        p.face('mat', [(.05, -.13, z - .02), (L - .05, -.13, z - .02), (L - .05, -d + .04, z - .02), (.05, -d + .04, z - .02)], tint=(.5,) * 3)
        p.solid(0, -d, z - .08, L, 0, z)
        p.socket('bed', L / 2, -d / 2, z, 0, w=L, d=d, h=1.0)
    for i in range(4):
        p.tube('timber', (L, -d - .02, .3 + .36 * i), (L + .30, -d - .02, .3 + .36 * i), .022, n=5) if 0 else None
    p.solid(-.05, -d - .05, 0, .05, 0, H)
    p.solid(L - .05, -d - .05, 0, L + .05, 0, H)
    return p


def counter(n, d=.62, h=.98, ends=3, face='fret', wash=None):
    """The sales counter: solid stone with a painted band under a thick worn slab. wash: limewashed in that tone over the stone, so that it stands out from a wall of bare stone."""
    p = Piece(f'Counter-{n}-{int(d * 100)}-{ends}-{face}' + (f'-{wash}' if wash else ''))
    tone = dict(ochre=(1., .70, .36), rose=(.94, .54, .42), sea=(.70, .90, .82), chalk=(1., .97, .90)).get(wash)
    L = n * U
    p.shade = _shade(2.5)
    t, bt, bh = B[face]
    for a, x, y, w in ((0, 0, -d, L), (pi, L, 0, L), (-pi / 2, 0, 0, d), (pi / 2, L, -d, d)):
        if (a == -pi / 2 and not ends & 1) or (a == pi / 2 and not ends & 2):
            continue
        with p.at(x, y, 0, a=a):
            p.strip('trim', B['course'], 0, w, [(-.05, 0), (-.05, .20), (0, .24)])
            p.rect('plaster' if wash else 'ashlar', 0, w, .24, h - .15 - bh - .02, **(dict(tint=tone) if wash else {}))
            c = .05 if a in (0, pi) else 0             # the long sides carry the corner
            _row(p, 'slab', -c if ends & (1 if a == 0 else 2) else 0, w + (c if ends & (2 if a == 0 else 1) else 0), -.05, .01, 0, .22, skip='Yz')
            if not wash:
                _stones(p, 'ashlar', 0, w, .24, h - .17 - bh)
            p.strip('trim', B[face], 0, w, [(-.012, h - .15 - bh - .02), (-.012, h - .15)])
            _paint(p, face, 0, w, h - .17 - bh, -.012, h=bh)
    _row(p, 'slab', -.05 if ends & 1 else 0, L + (.05 if ends & 2 else 0), -d - .06, .06, h - .15, h, each=1.3, c=.03, skip=('' if ends & 1 else '<') + ('' if ends & 2 else '>'), out=.012, tint=(.96, .92, .86))
    p.solid(0, -d - .04, 0, L, .04, h)
    p.socket('counter', L / 2, -d / 2, h, 0, w=L, d=d)
    return p


def oven(w=1.5, soot=1):
    """The town's domed hearth: an arched fire mouth in a stone dome on a plinth, its flue rising into the wall."""
    p = Piece(f'Oven-{int(w * 100)}')
    d = w * .78
    bh = .52
    p.box('slab', -w / 2 - .12, -d - .16, 0, w / 2 + .12, .02, bh, .03, 'Yz', jit=.006)
    p.box('slab', -w / 2 - .20, -d - .26, bh, w / 2 + .20, .02, bh + .11, .028, 'Y', jit=.004)
    n = 9
    R, z0 = w / 2, bh + .11
    mouth = .36 * w
    front = -d
    # voussoir front: a stone ring round a dark mouth
    for i in range(n):
        a0, a1 = pi - pi * i / n, pi - pi * (i + 1) / n
        o = lambda a, r: (r * cos(a), r * sin(a) * 1.02)
        q = [o(a0, mouth), o(a0, R), o(a1, R), o(a1, mouth)]
        tn = (1 - .25 * p.rng.random()) * (1 - .55 * soot * sin(pi * (i + .5) / n) ** 3)      # smoke has blackened the crown
        inn = (tn * .45, tn * .40, tn * .36)
        p.face('slab', [(q[0][0], front, z0 + q[0][1]), (q[3][0], front, z0 + q[3][1]), (q[2][0], front, z0 + q[2][1]), (q[1][0], front, z0 + q[1][1])],
               tint=[inn, inn, (tn,) * 3, (tn,) * 3])
        nr = [(cos(a0), 0, sin(a0)), (cos(a1), 0, sin(a1))]
        p.face('ashlar', [(q[1][0], front, z0 + q[1][1]), (q[2][0], front, z0 + q[2][1]), (q[2][0], .02, z0 + q[2][1]), (q[1][0], .02, z0 + q[1][1])], normals=[nr[0], nr[1], nr[1], nr[0]], tint=(tn * .9,) * 3)
        b = -d * .30
        p.face('slab', [(q[3][0], front, z0 + q[3][1]), (q[0][0], front, z0 + q[0][1]), (q[0][0] * .86, b, z0 + q[0][1] * .86), (q[3][0] * .86, b, z0 + q[3][1] * .86)], tint=(.20, .15, .12))
    b = -d * .30
    arc = [(mouth * .86 * cos(pi * i / n), b, z0 + mouth * .86 * 1.02 * sin(pi * i / n)) for i in range(n + 1)]
    p.face('slab', arc, tint=(.13, .09, .07))
    p.face('slab', [(-mouth, front, z0 + .004), (mouth, front, z0 + .004), (mouth * .86, b, z0 + .004), (-mouth * .86, b, z0 + .004)], tint=(.16, .12, .10))
    p.box('slab', -.24, -.40, z0 + R - .10, .24, .02, 3.6, .02, 'YzZ', taper=.03, tint=(.66, .61, .57))
    p.solid(-w / 2 - .12, -d - .2, 0, w / 2 + .12, 0, bh + .1)
    p.solid(-w / 2, -d, bh, w / 2, 0, z0 + R)
    p.solid(-.24, -.4, z0 + R - .1, .24, 0, 3.6)
    p.socket('fire', 0, -d - .16, z0 + .16, 0, fire='cook', width=round(mouth * 1.75, 2), bed=[d * .38 + .16, -.15], mouth=1)      # its light stands at the mouth, its flame inside, low enough for the vault
    p.socket('work', 0, -d - .85, 0, 0, w=w + .3, d=.9)
    return p


def firepit(r=.62):
    """An open hearth in the floor: a ring of kerb stones round clay."""
    p = Piece(f'Firepit-{int(r * 100)}')
    n = 9
    for i in range(n):
        a = 2 * pi * (i + .5) / n
        w = 2 * r * sin(pi / n) + .02
        with p.at(r * cos(a) * 1.0, r * sin(a), 0, a=a + pi / 2):
            t = 1 - .3 * p.rng.random()
            p.box('slab', -w / 2, -.12, 0, w / 2, .13, .19 + .03 * p.rng.random(), .03, 'z', tint=(t, t * .97, t * .93))
    s = .5 / 2
    pts = [(r * cos(2 * pi * i / n), r * sin(2 * pi * i / n), .03) for i in range(n)]
    p.face('slab', pts, tint=(.13, .12, .115))         # ash
    for P, _, _, C in p.tri['slab']:                   # the kerb is burnt black on its inner side
        C *= np.clip((np.hypot(P[:, 0], P[:, 1]) - r + .16) / .24, .16, 1)[:, None]
    p.solid(-r - .1, -r - .1, 0, r + .1, r + .1, .19)
    p.socket('fire', 0, 0, .58, 0, fire='hearth', width=round(2 * r - .26, 2), bed=[0, -.545])
    return p


def basin(w=1.4, d=1.0, h=.62):
    """Cistern with a thick rim and dark water."""
    p = Piece(f'Basin-{int(w * 100)}x{int(d * 100)}-{int(h * 100)}')
    t = .20
    for a, L, x, y in ((0, w, -w / 2, -d / 2), (pi / 2, d, w / 2, -d / 2), (pi, w, w / 2, d / 2), (-pi / 2, d, -w / 2, d / 2)):
        with p.at(x, y, 0, a=a):
            p.strip('trim', B['course'], 0, L, [(0, 0), (0, h - .28)])
            p.strip('trim', B['ripple'], 0, L, [(-.01, h - .28), (-.01, h - .10)])
            p.box('slab', -.04, -.04, h - .10, L - t, t, h, .02, 'xz' if 0 else 'z')
            p.rect('slab', t, L - t, 0, h - .1, t, tint=(.4, .42, .38)) if 0 else p.face('slab', [(L - t, t, h - .3), (t, t, h - .3), (t, t, h - .02), (L - t, t, h - .02)], tint=(.35, .40, .33))
    p.face('water', [(-w / 2 + t, -d / 2 + t, h - .16), (w / 2 - t, -d / 2 + t, h - .16), (w / 2 - t, d / 2 - t, h - .16), (-w / 2 + t, d / 2 - t, h - .16)])
    p.solid(-w / 2, -d / 2, 0, w / 2, d / 2, h)
    return p


def screen(n=1, h=2 * U, frame=1):
    """Reed screen standing on a sill, n cells. Light passes; people do not."""
    p = Piece(f'Screen-{n}-{int(h * 100)}')
    L = n * U
    for i in range(n):
        p.face('screen', [(i * U, 0, .10), ((i + 1) * U, 0, .10), ((i + 1) * U, 0, .10 + h), (i * U, 0, .10 + h)], uv=[(0, 0), (1, 0), (1, 1), (0, 1)], two=True)
    p.box('timber', -.04, -.05, 0, L + .04, .05, .11, .012, 'z')
    p.box('timber', -.04, -.045, .09 + h, L + .04, .045, .19 + h, .012)
    for x in (0, L):
        p.box('timber', x - .05, -.05, 0, x + .05, .05, h + .30, .012, 'z', turn=1)
        p.box('timber', x - .045, -.26, 0, x + .045, .26, .085, .014, 'z')
    p.solid(0, -.05, 0, L, .05, h + .2)
    return p


def table(w=1.6, d=.7, h=.82, m='slab'):
    """A fixed work slab on two stone feet."""
    p = Piece(f'Table-{m}-{int(w * 100)}x{int(d * 100)}')
    for x in (-w / 2 + .18, w / 2 - .18 - .22):
        p.box('slab', x, -d / 2 + .08, 0, x + .22, d / 2 - .08, h - .11, .02, 'zZ', taper=.02, tint=(.85, .82, .78))
    p.box(m, -w / 2, -d / 2, h - .11, w / 2, d / 2, h, .025, jit=.004)
    p.solid(-w / 2, -d / 2, h - .11, w / 2, d / 2, h)
    p.solid(-w / 2 + .18, -d / 2 + .08, 0, w / 2 - .18, d / 2 - .08, h - .11)
    p.socket('table', 0, 0, h, 0, w=w, d=d)
    return p


def plinth(h=.80, w=.50):
    """The lamp stone beside a pier."""
    p = Piece(f'Plinth-{int(h * 100)}-{int(w * 100)}')
    r = w / 2
    p.box('slab', -r, -r, 0, r, r, h * .55, .02, 'z', jit=.004)
    p.box('slab', -r - .03, -r - .03, h * .55, r + .03, r + .03, h, .02, 'z', jit=.004)
    for k in range(4):
        with p.at(a=k * pi / 2):
            t, b, _ = B['meander']
            p.face('trim', [(-r, -r - .034, h * .62), (r, -r - .034, h * .62), (r, -r - .034, h * .62 + .17), (-r, -r - .034, h * .62 + .17)], uv=[(0, b), (2 * r / T, b), (2 * r / T, t), (0, t)])
    p.solid(-r, -r, 0, r, r, h)
    p.socket('lamp', 0, 0, h, 0)
    return p


def firebowl(h=1.05, w=.8):
    """A stepped stone with a wide bronze bowl of fire on it: the light of a hall that has no window."""
    p = plinth(h, w)
    p.key = f'FireBowl-{int(h * 100)}-{int(w * 100)}'
    p.sockets.clear()
    n = 12
    c = lambda r, z, i: (r * cos(2 * pi * i / n), r * sin(2 * pi * i / n), h + z)
    p.lathe('bits', [(r, h + z) for r, z in ((.17, 0), (.20, .05), (.12, .09), (.34, .17), (.44, .30), (.47, .31), (.42, .29), (.33, .24))], n=n, uv0=(.03, .55), w=.4)
    p.face('bits', [c(.33, .24, i) for i in range(n)], uv=[(.25 + .2 * cos(2 * pi * i / n), .25 + .2 * sin(2 * pi * i / n)) for i in range(n)], tint=(.3, .26, .24))
    p.socket('fire', 0, 0, h + .24, 0, fire='brazier', width=.66)
    return p


def rack(n=2, h=2.1, rails=3, d=.34):
    """Open timber shelving, fixed to the wall at its back."""
    p = Piece(f'Rack-{n}-{rails}')
    L = n * U
    for x in (.05, L - .05) if n < 3 else (.05, L / 2, L - .05):
        p.box('timber', x - .045, -d, 0, x + .045, -d + .09, h, .012, 'z', turn=1)
        p.box('timber', x - .045, -.09, 0, x + .045, 0, h, .012, 'zY', turn=1)
    for i in range(rails):
        z = .34 + i * (h - .5) / max(rails - 1, 1) * .98
        p.box('timber', 0, -d, z, L, 0, z + .045, .01, 'Y')
        p.socket('shelf', L / 2, -d / 2, z + .045, 0, w=L, d=d, h=(h - .5) / rails)
        p.solid(0, -d, z, L, 0, z + .045)
    return p


def rail(n=2, z=1.75):
    """Peg rail on a wall for tools, tack, hides or poles."""
    p = Piece(f'Rail-{n}')
    L = n * U
    p.box('timber', .04, -.055, z - .07, L - .04, .0, z + .07, .012, 'Y')
    k = n * 3
    for i in range(k):
        x = (i + .5) * L / k
        p.tube('timber', (x, -.05, z), (x, -.20, z + .05), .018, .014, n=5)
    p.socket('hang', L / 2, -.12, z, 0, w=L)
    return p


def hangpole(L=3.0, load=0):
    """A drying pole slung on cords from the ceiling. Origin at its middle, z at the pole. With load, bunches of leaf and strings of roots tied along it."""
    p = Piece(f'Hangpole-{int(L * 100)}' + (f'-{load}' if load else ''))
    from . import soft as S
    r = p.rng
    for i in range(load):
        x = (-.5 + (i + .5) / load) * (L - .5) + r.uniform(-.05, .05)
        S.ring(p, (x, 0, 0), (0, 1, 0), (0, 0, 1), .034, .022, .010, 7, (1, .95, .84))
        if i % 3 == 2:                                  # a string of roots
            for k in range(5):
                with p.at(x + r.uniform(-.012, .012), 0, -.10 - .085 * k, a=r.random() * 6, rx=r.uniform(-.4, .4)):
                    p.lathe('bits', [(0, -.048), (.028, -.030), (.036, .004), (.020, .034), (0, .044)], n=7, uv0=(.03, .04), w=.15, tint=((.80, .52, .30), (.86, .74, .52))[k % 2])
            continue
        tone = ((.46, .50, .26), (.56, .46, .24))[i % 2]
        for k in range(9):                              # a bunch, stalks up, its leaf spreading as it falls
            a, q, n = 2 * pi * k / 9, r.uniform(.05, .10), r.uniform(.30, .46)
            d = (cos(a) * q, sin(a) * q)
            S.bent(p, [(x + d[0] * .12, d[1] * .12, -.03), (x + d[0] * .55, d[1] * .55, -.05 - n * .5), (x + d[0], d[1], -.05 - n)], .010, .024, 4, 'bits', tuple(c * r.uniform(.8, 1.15) for c in tone), lambda s, k: (.55 + s, .06 + .03 * k), k == 0)
    p.tube('timber', (-L / 2, 0, 0), (L / 2, 0, 0), .035, .03, n=6)
    for x in (-L / 2 + .25, L / 2 - .25):
        p.tube('bits', (x, 0, .02), (x, 0, .95), .013, n=4, caps=False, uvw=lambda a, b: (.75 + .02 * b, .1 + .3 * a))
    p.socket('hang', 0, 0, 0, 0, w=L)
    return p


def drain(n, w=.30):
    """A stone channel let into the floor, n cells along x."""
    p = Piece(f'Drain-{n}')
    L = n * U
    for y in (-w / 2 - .13, w / 2):
        p.box('slab', 0, y, -.02, L, y + .13, .035, .015, 'xXz', tint=(.85, .82, .76))
    p.face('slab', [(0, -w / 2, .006), (L, -w / 2, .006), (L, w / 2, .006), (0, w / 2, .006)], tint=(.30, .30, .26))
    return p


def ladder(h=3.0):
    p = Piece(f'Ladder-{int(h * 100)}')
    lean = .28 * h / 3
    for x in (-.26, .26):
        p.tube('timber', (x, -lean, 0), (x * .92, 0, h + .7), .042, .036, n=6)
    k = int((h + .3) / .3)
    for i in range(1, k + 1):
        z = i * .3
        y = -lean + lean * z / (h + .7)
        p.tube('timber', (-.27, y, z), (.27, y, z), .022, n=5)
    p.hull(0, -lean / 2, h / 2, .6, .10, h, 0, -.09)
    return p


def bowl(r=.17, out=0.):
    """The oil bowl that lights every ledge here. Bronze, with its small flame spot. out: in a recess its light stands this far before
    the flame, at the mouth, or it burns the recess out and leaves the room dim."""
    p = Piece(f'Bowl-{int(r * 100)}' + (f'-{int(out * 100)}' if out else ''))
    p.lathe('bits', [(.05, 0), (r * .85, .05), (r, .115), (r * .93, .115), (r * .8, .075), (0, .06)], n=10, uv0=(.03, .55), w=.4)
    p.socket('flame', 0, -out, .10, 0, **(dict(bed=[out, 0], mouth=1) if out else {}))
    return p


def lantern(drop=.9):
    """A hanging bronze bowl lamp on three cords."""
    p = Piece(f'Lantern-{int(drop * 100)}')
    r = .21
    p.lathe('bits', [(0, -.02), (.07, 0), (r * .9, .075), (r, .14), (r * .93, .14), (r * .78, .09), (0, .07)], n=12, uv0=(.03, .55), w=.4)
    for i in range(3):
        a = 2 * pi * i / 3
        p.tube('bits', (r * .95 * cos(a), r * .95 * sin(a), .13), (.012 * cos(a), .012 * sin(a), .52), .007, n=3, caps=False, uvw=lambda a, b: (.75 + .02 * b, .1 + .2 * a))
    p.tube('bits', (0, 0, .50), (0, 0, drop), .009, n=3, caps=False, uvw=lambda a, b: (.75 + .02 * b, .1 + .4 * a))
    p.socket('flame', 0, 0, .12, 0)
    return p


MAKERS = {'_style': style, '_low': lambda st, d: f"{st.partition(':')[0]}:{max(style(st)['h'], 3.58) + d:.2f}", '_bed': dict(pole=.17, plank=.16, mat=.06), 'oldpier': aged(pier), 'oldbeam': aged(beam), 'oldplinth': aged(plinth), 'oldbench': aged(bench), 'oldbowl': aged(firebowl), 'firebowl': firebowl,
          **{f.__name__: f for f in (pointvault, pointend, crag, crown, breach, cutfill, coldstone, gateleaf, gateframe)}, **{f.__name__: f for f in (wall, door, light, niche, opening, partition, post, floor, riser, steps, deck, beam, corbel, vault, gable, well,
                                  pier, stub, bench, bunk, tier, counter, oven, firepit, basin, screen, table, plinth, rack, rail, hangpole, drain,
                                  ladder, bowl, lantern, parapet, fascia, course, stairwall, hatch, gate, treescreen, sconce, rubbleheap, block, arch)}, **fittings.MAKERS}
