"""Cloth, straw and skins, and wood as hands join it: what the bedding and the trade fittings are made of. Kit metres; `kits/core/sheets/soft.py` paints the sheet."""
from math import cos, hypot, pi, sin
import numpy as np
from sheets.soft import CELLS

CORD = lambda k, w: (.55 + .1 * k, .05 + .06 * w)
WHITE = (1., 1., 1.)


def grid(p, mat, q, uv, tint=WHITE, two=False, shut=False, about=True):
    """One smooth skin over rows of points (rows, columns, 3); uv(i, j) in the sheet, v up. `tint` is one colour or a colour for each point. `shut`
    smooths it across the join of its first and last column. It looks away from the middle of each row, with about=None from the middle of it all, or from the point `about`."""
    q = np.asarray(q, 'f8')
    tint = np.broadcast_to(np.asarray(tint, 'f8'), q.shape)
    mid = q.mean((0, 1), keepdims=True) if about is None else q.mean(1, keepdims=True) if about is True else np.asarray(about, 'f8')
    if (np.cross(np.gradient(q, axis=1), np.gradient(q, axis=0)) * (q - mid)).sum() < 0:
        last, old = q.shape[1] - 1, uv
        q, tint = q[:, ::-1], tint[:, ::-1]
        uv = (lambda i, j, row: old(i, last - j, row)) if old.__code__.co_argcount == 3 else (lambda i, j: old(i, last - j))
    du = np.gradient(q, axis=1)
    if shut:
        du[:, 0] = du[:, -1] = (q[:, 1] - q[:, -2]) / 2
    n = np.cross(du, np.gradient(q, axis=0))
    n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9)
    c = tint
    for i in range(q.shape[0] - 1):
        for j in range(q.shape[1] - 1):
            at = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
            at = [a for k, a in enumerate(at) if np.linalg.norm(q[a] - q[at[k - 1]]) > 1e-6]
            if len(at) > 2:
                w = [uv(*a, i) for a in at] if uv.__code__.co_argcount == 3 else [uv(*a) for a in at]        # given the row it is in, a picture can start again there
                p.face(mat, [q[a] for a in at], uv=w, normals=[n[a] for a in at], tint=np.array([c[a] for a in at]), two=two)


def cell(name, u, v):
    """A place on the soft sheet: u across and v down one cell, 0 to 1 each."""
    u0, v0, u1, v1 = CELLS[name]
    return u0 + (u1 - u0) * min(max(u, .003), .997), 1 - (v0 + (v1 - v0) * min(max(v, .001), .999))


def bent(p, pts, r0, r1, n=7, mat='timber', tint=WHITE, uvw=None, caps=True):
    """A pole as it grew: through several points, tapering, its grain running on."""
    pts = np.asarray(pts, 'f8')
    d = np.gradient(pts, axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    a = np.cross(d, (0, 0, 1) if abs(d[len(d) // 2][2]) < .9 else (1, 0, 0))
    a /= np.linalg.norm(a, axis=1, keepdims=True)
    b = np.cross(d, a)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    r = r0 + (r1 - r0) * s / s[-1]
    t = 2 * pi * np.arange(n + 1) / n
    q = pts[:, None] + r[:, None, None] * (np.cos(t)[None, :, None] * a[:, None] + np.sin(t)[None, :, None] * b[:, None])
    m = (n + 1) // 2
    off, k = p.rng.random() * 2, p.rng.random() > .5
    uv = uvw and (lambda i, j: uvw(s[i], j / n)) or (lambda i, j: (off + s[i] / 2, 1 - (1.01 + .3 * k + .28 * (j / m if j <= m else (n - j) / (n - m))) / 2))
    grid(p, mat, q, uv, tint, shut=True)
    if caps:
        for i, sg in ((0, -1), (-1, 1)):
            ring = [q[i, j] for j in range(n)]
            w = [((.5 + .44 * cos(x)) / 8, .0625 + .055 * sin(x)) for x in t[:n]] if mat == 'timber' else [CORD(0, 0)] * n
            m = np.cross(ring[1] - ring[0], ring[2] - ring[0]) @ d[i] * sg > 0
            p.face(mat, ring if m else ring[::-1], uv=w if m else w[::-1], tint=tint)
    return s[-1]


def crooked(p, a, b, r0, r1, n=7, bow=.02, k=4):
    """A pole from a to b with the bend a branch has."""
    a, b = np.asarray(a, 'f8'), np.asarray(b, 'f8')
    r = p.rng
    pts = [a + (b - a) * i / k + (np.array([r.uniform(-bow, bow), r.uniform(-bow, bow) * .5, 0]) if 0 < i < k else 0) for i in range(k + 1)]
    return bent(p, pts, r0, r1, n)


def ring(p, at, across, along, r, wide=.018, thick=.011, n=8, tint=WHITE, squash=1.):
    """One turn of cord about the axis `across` x `along`: half round, so it has a lit top and a dark foot."""
    x, y = np.asarray(across, 'f8'), np.asarray(along, 'f8')
    x, y = x / np.linalg.norm(x), y / np.linalg.norm(y)
    z = np.cross(x, y)
    t = 2 * pi * np.arange(n + 1) / n
    o = np.asarray(at, 'f8') + r * (np.cos(t)[:, None] * x + squash * np.sin(t)[:, None] * y)
    out = np.cos(t)[:, None] * x + np.sin(t)[:, None] * y
    q = np.stack([o - z * wide / 2, o + out * thick, o + z * wide / 2], 1)
    grid(p, 'bits', q.transpose(1, 0, 2), lambda j, i: (.55 + .4 * i / n * min(1, r * 6.3), .06 + .012 * j), tint, shut=True)


def lash(p, at, a, b, ra, rb, tail=0., tint=WHITE):
    """The cord that holds two poles crossing at `at`, one along a and one along b: two turns each way over the cross, and its end left hanging."""
    a, b = (np.asarray(v, 'f8') / np.linalg.norm(v) for v in (a, b))
    n = np.cross(a, b)
    n /= np.linalg.norm(n)
    for s in (1, -1):
        w = a + s * b                                   # the turn lies over the cross from corner to corner
        w /= np.linalg.norm(w)
        side = np.cross(w, n)
        for k in (-.5, .5):
            ring(p, np.asarray(at) + side * k * .024, w, n, (ra + rb) * .80 + .008, .022, .010, 6, tint, squash=1.22)
    if tail:
        x = np.asarray(at, 'f8') - n * np.sign(n[1] or 1) * (ra + rb + .012)
        r = p.rng
        bent(p, [x, x + (r.uniform(-.02, .02), -.01, -tail * .5), x + (r.uniform(-.03, .03), 0, -tail)], .007, .009, 4, 'bits', tint, lambda s, k: (.55 + s, .06 + .05 * k), False)


# ---- bedding

def mattress(p, w, l, h=.10, seed=0, tint=WHITE):
    """Straw plaits sewn side by side, stuffed: proud in the middle, round at the edge, pressed where somebody sleeps. Long way along y, its foot at -y."""
    r = np.random.default_rng(seed)
    m = max(2, round(l / .5))                           # the plait's picture holds half a metre of its length
    along = [0, .05, .16, .5, *np.arange(1, m - .4, .5)[:-1], m - .5, m - .16, m - .05, m]
    half = [(-.485, 0), (-.500, .30), (-.488, .70), (-.43, .93), (-.2, 1.), (0, .97), (.2, 1.), (.43, .93), (.488, .70), (.500, .30), (.485, 0)]
    q, sink = np.zeros((len(along), len(half), 3)), np.zeros((len(along), len(half)))
    for i, s in enumerate(along):
        t = s / m
        e = min(1, min(s, m - s) / .16)
        end = (1 - (1 - e) ** 2) ** .5
        for j, (a, b) in enumerate(half):
            press = .22 * np.exp(-((a / .28) ** 2)) * np.exp(-(((t - .52) / .30) ** 2))
            lump = r.uniform(-.004, .004) if b > .5 else 0
            q[i, j] = (a * w * (.965 + .035 * end), -l / 2 + l * t, h * (.22 + .78 * end) * b * (1 - press) + lump)
            sink[i, j] = .60 + .40 * min(1, b * 1.3) * (.6 + .4 * end)
    across = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q[len(along) // 2], axis=0), axis=1))]
    k = across / across[-1]
    grid(p, 'soft', q, lambda i, j, row: cell('plait', along[i] - int((along[row] + along[row + 1]) / 2), k[j]), np.asarray(tint) * sink[..., None])
    for s in (-1, 1):                                   # its two ends, turned under
        e = q[0 if s < 0 else -1]
        p.face('soft', e if s < 0 else e[::-1], uv=[cell('plait', .5 + a[0] / w, .06 * j / 10) for j, a in enumerate(e if s < 0 else e[::-1])], tint=np.asarray(tint) * .6)
    c = .035                                            # and the plait sewn round its edge
    x, y, z = w / 2 - .008, l / 2 - .006, .026
    pts = [(-x, -y + c, z), (-x, 0, z), (-x, y - c, z), (-x + c * .3, y - c * .3, z), (-x + c, y, z), (0, y, z), (x - c, y, z), (x - c * .3, y - c * .3, z), (x, y - c, z), (x, 0, z), (x, -y + c, z), (x - c * .3, -y + c * .3, z), (x - c, -y, z), (0, -y, z), (-x + c, -y, z), (-x + c * .3, -y + c * .3, z), (-x, -y + c, z)]
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.array(pts), axis=0), axis=1))]
    for i in range(len(pts) - 1):
        a, b = d[i] / .5, d[i + 1] / .5
        base = int((a + b) / 2) if b - a < .9 else a
        n = 1 if b - a < 1 else int(np.ceil(b - a))
        for g in range(n):
            A, B = (np.asarray(pts[i]) + (np.asarray(pts[i + 1]) - pts[i]) * (g + o) / n for o in (0, 1))
            wide = (b - a) / n
            u0 = a - base if n == 1 else 0
            p.tube('soft', A, B, .022, n=5, caps=False, tint=np.asarray(tint) * .93, uvw=lambda s, f: cell('plait', u0 + wide * s, .0625 * 2 * f))


def roll(p, w, r=.085, at=(0, 0, 0), tint=WHITE):
    """A mat rolled up for a pillow, tied twice, with its turns seen at each end. Along x."""
    with p.at(*at):
        n, k = 12, 5
        xs = [-w / 2, -w * .28, 0, w * .28, w / 2]
        rr = [r * .97, r * .90, r, r * .90, r * .97]
        t = 2 * pi * np.arange(n + 1) / n
        q = np.array([[(x, q_ * cos(a), r * .94 + q_ * sin(a) * (.94 if sin(a) < 0 else 1)) for a in -t] for x, q_ in zip(xs, rr)])
        grid(p, 'soft', q, lambda i, j: cell('plait', .5 + xs[i] / .5 * .5, j / n * .5), tint, shut=True)
        for s in (-1, 1):
            x = s * w / 2                               # the end: its turns wind in, each a step deeper
            for a, b, z in ((1., .72, .012), (.72, .44, .020), (.44, 0, .026)):
                for i in range(n):
                    A, B = t[i], t[i + 1]
                    f = lambda c, e, d: (x - s * d, c * r * .97 * cos(e), r * .94 + c * r * .97 * sin(e))
                    m = [f(a, A, 0 if a == 1 else z - .008), f(a, B, 0 if a == 1 else z - .008), f(b, B, z), f(b, A, z)]
                    m = m[:3] if b == 0 else m
                    uv = [cell('plait', (i % 4) / 4, .01), cell('plait', (i % 4 + 1) / 4, .01), cell('plait', (i % 4 + 1) / 4, .058), cell('plait', (i % 4) / 4, .058)][:len(m)]
                    g = [np.asarray(tint) * (.95 if j < 2 else .35 if b else .2) for j in range(len(m))]
                    p.face('soft', m if s < 0 else m[::-1], uv=uv if s < 0 else uv[::-1], tint=np.array(g if s < 0 else g[::-1]))
            for d in (-.012, .012):
                ring(p, (s * w * .28 + d, 0, r * .94), (0, 1, 0), (0, 0, 1), r * .905, .017, .010, 10)


def cushion(p, w, d, h, at=(0, 0, 0), a=0., cloth='blanket-a', tint=WHITE):
    """A stuffed pillow: full in the middle, thin and puckered at the seam."""
    r = p.rng
    with p.at(*at, a=a):
        m, n = 7, 6
        for s in (1, -1):
            q = np.zeros((n + 1, m + 1, 3))
            for i in range(n + 1):
                for j in range(m + 1):
                    x, y = 2 * j / m - 1, 2 * i / n - 1
                    full = ((1 - x ** 4) * (1 - y ** 4)) ** .5
                    pinch = 1 - .07 * (1 - abs(x * y)) * max(abs(x), abs(y)) ** 6
                    q[i, j] = (x * w / 2 * pinch, y * d / 2 * pinch, h * (.36 + s * (.64 if s > 0 else .36) * full) + (.004 * sin(5 * x + 3 * y) * full))
            grid(p, 'soft', q, lambda i, j: cell(cloth, j / m * .5 + .2, .42 + .40 * i / n), np.asarray(tint) * (1 if s > 0 else .6))


def throw(p, bed, top, z0, long, wide, y=0., slew=.12, down=(.34, .22), cloth='blanket-a', seed=0, tint=WHITE, gather=.16, soft=.034, rail=0.):
    """A blanket thrown over a bed `bed` wide whose top is `top` high, lying across it: it follows the bed over both edges and hangs in folds, which are
    shallow on top and deep at the fringe. `down` is how far it hangs at -x and at +x; z0 is the least height its fringe may have."""
    r = np.random.default_rng(seed)
    e = bed / 2
    rad = .035                                          # `rail`: how far the frame stands out past the mattress, for the cloth to clear
    parts = [(-e - .012, -down[0]), (-e - .016, -down[0] * .66), (-e - .014, -down[0] * .33), (-e - .006, -.035), (-e + rad * .8, .004), (-e * .55, .012), (0, .006), (e * .55, .012), (e - rad * .8, .004), (e + .006, -.035), (e + .014, -down[1] * .33),
             (e + .016, -down[1] * .66), (e + .012, -down[1])]
    m, n = len(parts), 11
    d = np.r_[0, np.cumsum([hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(parts, parts[1:])])]
    ph = r.uniform(0, 6.28, 3)
    q, dark = np.zeros((m, n + 1, 3)), np.ones((m, n + 1, 3))
    for i, (x, z) in enumerate(parts):
        hang = max(0., -z) / max(down)
        side = -1 if x < 0 else 1
        for j in range(n + 1):
            t = j / n - .5
            wave = .60 * sin(2 * pi * 2.6 * t + ph[0] + .5 * side) + .40 * sin(2 * pi * 4.3 * t + ph[1] * side)
            lie = (.004 + .5 * soft * (1 + wave)) * (1 - min(1, hang * 3))
            draw = 1 - gather * min(1, hang * 1.6) - .06 * sin(pi * (i / (m - 1)))
            rag = .022 * sin(1.7 * i + ph[1]) * (abs(t) * 2) ** 3        # no edge of it lies straight
            q[i, j] = (x + side * (rail * min(1, hang * 6 if hang else 0) + .006 + .025 * min(1, hang * 1.4) * (1 + wave)), y + t * wide * draw + rag + slew * x / e * .5 + .012 * hang * sin(9 * t + ph[2]), max(top + z + lie + (.018 * sin(7 * t + ph[2]) * hang if i in (0, m - 1) else 0), z0))
            dark[i, j] *= 1 - .34 * (1 - (wave + 1) / 2) * (.25 + .30 * min(1, soft / .03) * (hang == 0) + .75 * min(1, hang * 2))
    k = m // 2                                          # each half of it is an end of the same cloth, its fringe at the bottom
    for lo, hi, sg in ((0, k, 1), (k, m - 1, -1)):
        ends = (lambda i: d[i] / max(d[-1] / 2, long / 2)) if sg > 0 else (lambda i: (d[-1] - d[i]) / max(d[-1] / 2, long / 2))
        grid_part(p, q, lo, hi, lambda i, j: cell(cloth, j / n, min(.999, ends(i))), dark * np.asarray(tint), lambda i: i < 4 or i > 7)


def grid_part(p, q, lo, hi, uv, c, back=None, mat='soft'):
    """Rows lo to hi of a cloth, its normals those of the whole, seen from both sides; `back(i)` says in which rows its under side can be seen at all."""
    c = np.broadcast_to(np.asarray(c, 'f8'), q.shape)
    n = np.cross(np.gradient(q, axis=1), np.gradient(q, axis=0))
    n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9)
    mid = n[q.shape[0] // 2, q.shape[1] // 2][2]
    for i in range(lo, hi):
        for j in range(q.shape[1] - 1):
            at = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
            at = at if mid > 0 else at[::-1]
            w, N, C = [uv(*a) for a in at], [n[a] * (1 if mid > 0 else -1) for a in at], np.array([c[a] for a in at])
            p.face(mat, [q[a] for a in at], uv=w, normals=N, tint=C)
            if back and not back(i):
                continue
            p.face(mat, [q[a] - v * .003 for a, v in zip(at, N)][::-1], uv=w[::-1], normals=[-v for v in N][::-1], tint=C[::-1] * .86)      # cloth has two sides and a thickness


def folded(p, w, d, h=.036, layers=3, at=(0, 0, 0), a=0., cloth='blanket-b', tint=WHITE):
    """A blanket folded on itself: each layer runs into the next round a soft edge, now at the front and now at the back."""
    r = p.rng
    with p.at(*at, a=a):
        for k in range(layers):
            z, s = k * h * .95, 1 if k % 2 else -1
            dx, dy, wk = r.uniform(-.008, .008), r.uniform(-.008, .008), w * (1 - .015 * k)
            prof = [(-s * d / 2, 0), (s * (d / 2 - .012), 0), (s * (d / 2 + .004), h * .22), (s * (d / 2 + .007), h * .5), (s * (d / 2 + .004), h * .80), (s * (d / 2 - .014), h), (0, h * 1.10), (-s * d * .44, h * 1.0), (-s * d / 2, h * .82), (-s * d / 2, 0)]
            run = np.r_[0, np.cumsum([hypot(b[0] - a_[0], b[1] - a_[1]) for a_, b in zip(prof, prof[1:])])]
            xs = np.linspace(-wk / 2, wk / 2, 6)
            q = np.array([[(x + dx, y + dy + .004 * sin(9 * x + k), z + zz + (.004 * sin(11 * x + 2 * k) if zz > h * .6 else 0)) for x in xs] for y, zz in prof])
            last = k == layers - 1
            v = lambda i: (.06 + .50 * run[i] / run[-1]) if last else (.45 + .5 * run[i] / run[-1])
            grid(p, 'soft', q, lambda i, j: cell(cloth, j / 5 * min(1, w), v(i)), np.asarray(tint) * (1 if last else .88), about=None)
            for sg in (-1, 1):                          # the ends, where the layer is seen edge on
                x = sg * wk / 2 + dx
                e = [(x, y + dy, z + zz) for y, zz in prof[:-1]]
                nrm = np.cross(np.subtract(e[2], e[0]), np.subtract(e[5], e[0]))[0] * sg > 0
                uv = [cell(cloth, .5 + .5 * y, .47 + .3 * zz) for y, zz in prof[:-1]]
                p.face('soft', e if nrm else e[::-1], uv=uv if nrm else uv[::-1], tint=np.asarray(tint) * .62)


def pelt(p, bed, top, y, w=.95, l=1.45, down=.2, a=0., tint=WHITE, seed=0, rail=0.):
    """A skin laid over the bed's foot, its flanks hanging at the sides. Its spine lies along x, or along y with a=pi/2."""
    r = np.random.default_rng(seed)
    m, n = 12, 8
    q = np.zeros((m + 1, n + 1, 3))
    e, ca, sa = bed / 2, cos(a), sin(a)
    for i in range(m + 1):
        for j in range(n + 1):
            u, v = (i / m - .5) * l, (j / n - .5) * w
            x, yy = u * ca - v * sa, u * sa + v * ca
            over = max(0, abs(x) - e + .02)
            s = 1 if x > 0 else -1
            bend = min(over, .05)
            q[i, j] = (s * (min(abs(x), e - .02) + bend * .62 + rail * min(1, over / .07) + .012 * (over > .05) * (1 + sin(8 * yy + s))), y + yy, top + .012 + .006 * sin(6 * x + 4 * yy + seed) - max(0, over - .02))
    grid_part(p, q, 0, m, lambda i, j: cell('skin', j / n, i / m), np.broadcast_to(np.asarray(tint, 'f8'), q.shape), lambda i: abs(q[i:i + 2, n // 2, 0]).max() > e - .03)


def sheet(p, mat, q, uv, tint=WHITE):
    """A cloth of any fall, seen from both sides."""
    q = np.asarray(q, 'f8')
    grid_part(p, q, 0, q.shape[0] - 1, uv, np.broadcast_to(np.asarray(tint, 'f8'), q.shape))
