"""What several pieces are built from: a case on four posts, a drawer, a door, a stand on legs."""
import numpy as np
from lite import craft                                          # noqa: F401


def case(k, W, D, H, w=.045, floor=.10, sides=True, back=True, top=True, over=.012, goods=('household',), fits='', t=.024, mid=(), lining=True):
    """A case on four posts, its top at H. Gives (left, right, front face, the inside's floor)."""
    x, yf, yb = W/2-w/2-over, -D+w/2+over, -w/2-.004
    for s in (-1, 1):
        k.upright(s*x, yb, 0, H-t, w, None, head=False); k.upright(s*x, yf, 0, H-t, w, (0, -1), head=False)
        if sides: cheek(k, s*x, yb, yf, floor, H-t-.01, w, not lining)
        for z in (floor+.016, H-t-.020): k.joint((s*x, yf, z), (0, -1, 0), (0, 0, 1), w)
        if not sides: k.rail((s*x, yf, floor+.016), (s*x, yb, floor+.016), .028, ends=(False, False)); k.rail((s*x, yf, H-t-.020), (s*x, yb, H-t-.020), .028, ends=(False, False))
    for z in (floor+.016, H-t-.020)+tuple(mid): k.rail((-x, yf, z), (x, yf, z), .030, ends=(False, False))
    if back: k.sheet((-x, -.010, floor), (x, -.010, floor), (x, -.010, H-t), (-x, -.010, H-t), k.pick('mat', 'board0', 'board0', 'board1'), .7)
    if lining:                                          # behind drawers and doors: dark, so no light comes through the gaps
        q = yf+w/2+.022 if not k.poo else yb-.01; k.sheet((-x, q, floor), (x, q, floor), (x, q, H-t), (-x, q, H-t), 'board1', .30)
    if top: k.deck(-W/2, W/2, -D, -.002, H, t, goods, fits)
    return -x+w/2, x-w/2, yf-w/2, floor


def cheek(k, x, yb, yf, z0, z1, w, inner=False):
    s = 1 if x > 0 else -1; f = k.pick('cane', 'board0', 'paint', 'board1')
    if k.poo:
        n = max(2, round((z1-z0)/.15)); q = np.linspace(z0, z1, n+1)
        for i in range(n): k.board(x-.007, x+.007, yf, yb, q[i]+.003, q[i+1]-.003, 'paint' if i % 3 == 1 else None, ends=(False, False))
        return
    a, b = (yf+w*.3, yb-w*.3); y = x+s*.006; P = [(y, a, z0), (y, b, z0), (y, b, z1), (y, a, z1)]
    if s < 0: P = [P[1], P[0], P[3], P[2]]
    k.sheet(*(P[1:]+P[:1] if not k.arg else P), f, .97)
    if inner: Q = [(x-s*.006, *p[1:]) for p in (P[1], P[0], P[3], P[2])]; k.sheet(*(Q[1:]+Q[:1]), f if not k.dun else 'board0', .85)
    for z in (z0+.012, z1-.012): k.rail((x, yf, z), (x, yb, z), .028, ends=(False, False))


def drawer(k, x0, x1, z0, z1, y, pulls=1, out=.0):
    """A drawer's front in its opening. out: how far it stands open."""
    g = .004; x0, x1, z0, z1 = x0+g, x1-g, z0+g, z1-g; y -= out; c, h = (z0+z1)/2, z1-z0
    if k.arg:
        k.sheet((x0, y+.010, z0), (x1, y+.010, z0), (x1, y+.010, z1), (x0, y+.010, z1), 'cane'); [k.round([(x0, y+.007, z), (x1, y+.007, z)], .010, 'beam0', 6) for z in (z0+.010, z1-.010)]
        for x in (x0+.012, x1-.012): k.tie((x, y+.007, c), (0, 0, 1), .016, .016, 3, .003) if h > .1 else None
    else:
        k.board(x0, x1, y, y+.018, z0, z1, k.pick(None, 'board0', 'paint', 'board1'), arris=.005)
        if k.imp or k.dun: k.board(x0+.022, x1-.022, y-.005, y+.004, z0+.022, z1-.022, k.pick(0, 'paint', 'board0', 0), arris=.004)
    if out > .02:
        for x in (x0+.006, x1-.006): k.board(x-.006, x+.006, y+.018, y+.018+out, z0, z1-.012, ends=(False, False))
    d = 0 if k.arg or k.poo else .005
    for i in range(pulls): k.pull(((x0+x1)/2+(i-(pulls-1)/2)*(x1-x0)*.5, y-d, c), r=.011)


def door(k, x0, x1, z0, z1, y, hinge=-1):
    """A cupboard's door, shut, with what it hangs on and what it is held by."""
    g = .003; k.panel(x0+g, x1-g, z0+g, z1-g, y, w=.042)
    h = x0+.004 if hinge < 0 else x1-.004; p = x1-.030 if hinge < 0 else x0+.030; c = (z0+z1)/2
    for z in (z0+(z1-z0)*.18, z0+(z1-z0)*.82):
        if k.arg or k.poo: k.tie((h, y+.006, z), (0, 0, 1), .026, .030, 3, .0045)
        else: k.turned((h, y-.002, z-.026), (0, 0, 1), [(0, .006), (.052, .006)], 'strap', 6, grain=False); k.board(min(h, h-hinge*.055), max(h, h-hinge*.055), y-.004, y+.001, z-.011, z+.011, 'strap', arris=.001, ends=(True, True))
    k.pull((p, y-(.0 if not k.arg else .006), c+.02), r=.010)


def legs(k, W, D, H, w=.04, low=None, splay=.0):
    """Four legs and their rails for a table's top."""
    x, y0, y1 = W/2-w/2-.02, -D+w/2+.02, -w/2-.02
    for sx in (-1, 1):
        for y, f in ((y0, -1), (y1, None)): k.upright(sx*x, y, 0, H, w, (0, f) if f else None, head=False)
        k.rail((sx*x, y0, H-.035), (sx*x, y1, H-.035), .028, ends=(False, False))
        if low: k.rail((sx*x, y0, low), (sx*x, y1, low), .026, ends=(False, False))
        for z in (H-.035,)+((low,) if low else ()): k.joint((sx*x, y0, z), (0, -1, 0), (0, 0, 1), w)
    k.rail((-x, y0, H-.035), (x, y0, H-.035), .030, .05, ends=(False, False)); return x, y0, y1
