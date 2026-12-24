"""What stands in Tsonac's streets for good: fires, basins, carved stones, stall frames, and the paved end of each road."""
import math
from math import cos, sin, pi, hypot, atan2
from random import Random
import numpy as np
import worn
import ts_plan as T
from ts_plan import U
from lite import fire
from ts_build import K, Edge, axes, Z, STONE1, STONE2, CAP, ROADS, tie, board_roof

at = lambda x, y: np.array((x * U, y * U, T.RASTER.at(x * U, y * U)[1]))


def local(o, yaw):
    A = axes(yaw)
    return A, lambda x, y, z=0: o + A @ np.array((x, y, z))


def brazier(city, m, o, name='street'):
    """A stone fire bowl on a carved foot."""
    A, f = local(o, 0.)
    m.block('trim', o - Z * .5, A, (.86, .86, .7), CAP, .04, .012, 'd')
    m.block('trim', f(0, 0, .2), A, (.6, .6, .62), STONE1, .04, .014, 'du', taper=.03)
    m.block('trim', f(0, 0, .82), A, (.62, .62, .34), STONE2, .05, .014, 'd', taper=-.13)
    for q in range(4):
        B = axes(q * pi / 2)
        K.band(m, Edge((o + B @ (-.314, -.30, 0))[:2], (o + B @ (.314, -.30, 0))[:2]), 0, .628, o[2] + .42, .24, 'fret', .012, y=-.002, ends=False, bottom=False)
    m.poly('soil', [f(-.36, -.36, 1.165), f(.36, -.36, 1.165), f(.36, .36, 1.165), f(-.36, .36, 1.165)], [(0, 0), (.3, 0), (.3, .3), (0, .3)], (0, 0, 1), (.5, .25, .15))
    m.hit(f(0, 0, .58), (.86, .86, 1.16))
    city.lamps.append(dict(building=name, pos=f(0, 0, 1.75).round(3).tolist(), kind='brazier', at=f(0, 0, 1.165).round(3).tolist(), width=.68))
    city.reserve.append(dict(kind='fire', building=name, pos=f(0, 0, 1.16).round(3).tolist()))


def stela(m, o, yaw, name='slabA', h=2.5):
    A, f = local(o, yaw)
    m.block('trim', o, A, (1.7, .95, .26), STONE2, .05, .015, 'd')
    m.block('trim', f(0, 0, .24), A, (1.3, .44, h), STONE1, .07, .03, 'd', taper=.05)
    for s, n in ((0, name), (pi, 'pierA')):
        K.carve_quad(m, n, f(0, 0, .42), A @ axes(s), 1.04 if s == 0 else .7, h - .55, y=-.225)
    m.hit(f(0, 0, h / 2), (1.4, .8, h), axes=A)


def stall(city, m, o, yaw, w=2.7, green=False):
    """A market stall's fixed part: stone counter, four posts and its roof of cloth. The goods are the place's."""
    A, f = local(o, yaw)
    m.block('trim', f(0, -.55), A, (w, .62, .74), STONE1, .035, .012, 'd')
    m.block('trim', f(0, -.55, .74), A, (w + .16, .80, .13), CAP, .035, .012, '')
    K.band(m, Edge(f(-w / 2, -.86)[:2], f(w / 2, -.86)[:2]), 0, w, o[2] + .30, .34, 'fret', .025, bottom=False)
    for s in (-1, 1):
        x = s * (w / 2 + .02)
        K.timber(m, f(x, .80), f(x, .80, 2.72), .12)
        K.timber(m, f(x, -.98), f(x, -.98, 2.32), .11)
        K.timber(m, f(x, .95, 2.70), f(x, -1.35, 2.13), .08)
        m.hit(f(x, .8, 1.3), (.14, .14, 2.6), axes=A)
        for y, z in ((.80, 2.60), (-.98, 2.19)):
            tie(m, f(x, y, z), .15, .15, A)
    for y, z in ((.80, 2.72), (-.98, 2.30)):
        K.timber(m, f(-w / 2 - .22, y, z), f(w / 2 + .22, y, z), .09)
    K.awning(m, Edge(f(-w / 2 - .15, .95)[:2], f(w / 2 + .15, .95)[:2]), 0, w + .3, o[2] + 2.84, out=2.35, drop=.56, green=green, posts=False, back=True)
    if not city.lod:
        for x in (-1, 1):
            for y, h in ((.80, 2.70), (-.98, 2.28)):
                K.socket(m, f(x * (w / 2 + .02), y), A, .30, .24, .12); K.braces(m, f(x * (w / 2 + .02), y, h), A, (-x,), .12)
    m.hit(f(0, -.55, .43), (w + .1, .78, .86), axes=A)
    city.lamps.append(dict(building='stall', pos=f(w / 2 - .3, -.75, 2.0).round(3).tolist(), kind='lantern', yaw=yaw, hang=.30))
    city.reserve.append(dict(kind='stall goods', pos=f(0, -.55, .87).round(3).tolist(), size=[round(w - .2, 2), .6]))
    city.reserve.append(dict(kind='stall keeper', pos=f(0, .25).round(3).tolist(), yaw=yaw))


def basin(city, m, o, yaw, w, d):
    """A drinking basin fed from a carved spout stone. Its water is a plane the world supplies, at the height given."""
    A, f = local(o, yaw)
    for q, s in (((0, -d + .15), (w, .3)), ((-w / 2 + .15, -d / 2), (.3, d - .6)), ((w / 2 - .15, -d / 2), (.3, d - .6)), ((0, -.15), (w, .3))):
        m.block('trim', f(*q), A, (*s, .62), STONE2, .03, .012, 'd')
        m.block('trim', f(*q, .62), A, (s[0] + .06, s[1] + .06, .13), CAP, .03, .012, 'd')
    P = np.array([f(x, y, .44) for x, y in ((-w / 2 + .28, -d + .28), (w / 2 - .28, -d + .28), (w / 2 - .28, -.28), (-w / 2 + .28, -.28))])
    m.poly('flags', P, P[:, :2] / 4, (0, 0, 1), (.16, .24, .22))
    m.hit(f(0, -d / 2, .37), (w, d, .74), axes=A)
    m.block('trim', f(0, .12), A, (1.5, .5, 2.34), STONE1, .06, .02, 'd', taper=.05)
    m.block('trim', f(0, .10, 2.32), A, (1.8, .74, .28), CAP, .05, .015, '')
    K.carve_quad(m, 'medal', f(0, 0, 1.20), A, 1.0, 1.0, y=-.135)
    m.block('trim', f(0, -.32, .93), A, (.34, .5, .2), STONE2, .04, .01, '')
    m.hit(f(0, .12, 1.22), (1.5, .5, 2.44), axes=A)
    city.reserve.append(dict(kind='falling water', pos=f(0, -.58, 1.01).round(3).tolist(), note='a thread of water down to the basin'))
    city.reserve.append(dict(kind='water', pos=f(0, -d / 2, .5).round(3).tolist(), yaw=yaw, size=[round(w - .6, 2), round(d - .6, 2)]))


def fixed(city):
    m = city.new('Street_Fixed')
    for x, y in ((-13.95, 26.05), (-11.55, 26.05), (12.45, -21.9), (15.05, -21.9), (-10.3, -6.1), (-10.3, -.7), (25., -7.4), (25., -1.3)):
        brazier(city, m, at(x, min(y, 25.8)) + (0, max(0, y - 25.8) * U, 0))        # the two at the west gate stand clear of its piers, on the head of the road
    for x, y, yaw, n, h in ((-14.05, 24.0, pi / 2, 'slabA', 2.6), (15.1, -20.2, -pi / 2, 'slabB', 2.6), (-10.55, -9.2, pi / 2, 'slabA', 3.0), (-10.55, 4.45, pi / 2, 'slabB', 3.0), (27.3, 9.4, -pi / 2, 'slabB', 2.4)):
        stela(m, at(x, y), yaw, n, h)
    for i, (x, y, yaw) in enumerate(((16.7, -15.2, -pi / 2), (16.7, -12.9, -pi / 2), (16.7, -10.6, -pi / 2), (11.2, -2.75, 0), (14.3, -2.75, 0), (7.6, -17.35, pi), (10.2, -17.35, pi), (5.6, 12.1, pi))):
        stall(city, m, at(x, y), yaw, green=i % 3 == 1)
    basin(city, m, at(-17.2, 15.2), 0, 3.6, 1.9)
    for x, y, yaw in ((-22.6, 9.6, pi / 2), (-20.4, 10.15, -pi / 2), (-17., 6.65, 0), (-24., 6.65, 0), (-5.4, -15.85, 0), (13., 5.2, 0), (4.6, 13.7, 0), (-3.75, 13.7, 0), (17.35, 2.4, pi / 2), (3.6, 20.2, 0)):
        bench(city, m, at(x, y), yaw)
    basin(city, m, at(12.25, -19.4), pi / 2, 2.6, 1.2)
    labour(city, m, at(-3.4, 11.62))


def gate_vines(m, o, g):
    L = g['clear'] / 2 + g['w'] + .1
    for y, s in ((-.80, 1), (.80, -1)):
        E = Edge((o + (-L * s, y, 0))[:2], (o + (L * s, y, 0))[:2])
        for i, t in enumerate((.10, .34, .88)):
            K.vines(m, E, 2 * L * t, o[2] + g['h'] + (1.5 if i == 1 else 1.25), m.r.uniform(1.4, 2.2), m.r.uniform(1., 1.6) if i == 1 else m.r.uniform(2.2, 3.4), i, y=0)


def roads(city):
    """The last of each road, paved, from the gate to where the earth takes over."""
    m = city.new('Street_Road')
    for r, reach in zip(ROADS, (26, 30)):
        d = np.arange(0, reach, 6. if city.lod else 2.)
        P = np.array([(q.x, q.y, q.z) for q in (r.interpolate(s) for s in d)])
        t = np.gradient(P[:, :2], axis=0); t /= np.linalg.norm(t, axis=1)[:, None]
        n = np.column_stack((-t[:, 1], t[:, 0]))
        for i in range(len(d) - 1):
            q = [np.array((*(P[j][:2] + n[j] * s * 2.), P[j][2] + .10)) for j, s in ((i, -1), (i + 1, -1), (i + 1, 1), (i, 1))]
            m.poly('flags', q, [(p[0] / 4, p[1] / 4) for p in q], (0, 0, 1), m.r.uniform(.84, 1.02))
            m.slabs.append(np.array([[q[0], q[1], q[2]], [q[0], q[2], q[3]]]))
            for a, b in (() if city.lod else ((q[0], q[1]), (q[3], q[2]))):
                L = np.linalg.norm(b - a); u = (b - a) / L
                v = np.array((-u[1], u[0], 0)); v /= np.linalg.norm(v)
                for h in range(2):
                    if m.r.random() > .03:
                        o, A, s = a + (b - a) * (h + .5) / 2 - Z * .52, np.stack((u, v, np.cross(u, v)), 1), (L / 2 - .04, m.r.uniform(.30, .42), m.r.uniform(.63, .71))
                        m.block('trim', o, A, s, STONE2, .03, .02, 'd')
                        x, y = s[0] / 2, s[1] / 2                    # closed below, for an eye in the field that sees up into it
                        m.poly('trim', [o + A @ np.array(q_) for q_ in ((-x, -y, .05), (-x, y, .05), (x, y, .05), (x, -y, .05))], [(q_ / 4, K.TRIM.rows['stone2'][e_]) for q_, e_ in ((0, 0), (0, 1), (2 * x, 1), (2 * x, 0))], -A[:, 2], .4)


def calendar(city, m, c, top):
    """The shrine's floor: the Argonian year. Twelve carved stones, a month each, about two turning rings and the oath stone."""
    n = 12 if city.lod else 36
    at = lambda t: np.array((np.cos(t), np.sin(t), 0))

    def ring(r0, r1, h, row, tone):
        a, b = K.TRIM.rows[row]
        for i in range(n):
            d0, d1 = at(2 * pi * i / n), at(2 * pi * (i + 1) / n)
            u0, u1 = i * r1 * 2 * pi / n / 4, (i + 1) * r1 * 2 * pi / n / 4
            z = np.array((*c[:2], top + h))
            m.poly('trim', [z + d0 * r0, z + d0 * r1, z + d1 * r1, z + d1 * r0], [(u0, b), (u0, a), (u1, a), (u1, b)], (0, 0, 1), tone)
            if not city.lod:
                m.poly('trim', [z + d0 * r1 - Z * h, z + d1 * r1 - Z * h, z + d1 * r1, z + d0 * r1], [(u0, b), (u1, b), (u1, b - .02), (u0, b - .02)], (d0 + d1) / 2, .6)
    ring(.9, 1.225, .075, 'stone2', .62)                    # the bed the oath stone stands in
    ring(1.22, 1.77, .10, 'panels', .92); ring(1.765, 2.545, .085, 'frieze', .88)
    ring(2.5, 4.05, .035, 'stone2', .5)                     # the joints between the months, filled
    ring(4.00, 4.40, .05, 'fret', .86)
    r0, r1, k = 2.55, 3.995, 1 if city.lod else 4
    for i in range(12):
        gap = .0035
        h = .058 + (.03 if i == 2 else 0) + m.r.uniform(-.004, .004)          # the month at hand stands proud of the rest
        a0, a1 = pi / 2 - 2 * pi * i / 12 - gap, pi / 2 - 2 * pi * (i + 1) / 12 + gap
        z = np.array((*c[:2], top + h))
        tone = np.full(3, m.r.uniform(.86, 1.08))
        for j in range(k):
            s, t = j / k, (j + 1) / k
            p, q = at(a0 + (a1 - a0) * s), at(a0 + (a1 - a0) * t)
            # read from outside the ring: the sign's head is toward the oath stone
            m.poly('months', [z + p * r1, z + p * r0, z + q * r0, z + q * r1], [K.sign_uv(i, 1 - s, 1), K.sign_uv(i, 1 - s, 0), K.sign_uv(i, 1 - t, 0), K.sign_uv(i, 1 - t, 1)], (0, 0, 1), tone)
            if not city.lod:
                v0, v1 = K.TRIM.rows['cap']
                for r, sg in ((r1, 1), (r0, -1)):
                    w = [z + p * r - Z * h, z + p * r, z + q * r, z + q * r - Z * h]
                    uv = [(s * .5, v1), (s * .5, v0), (t * .5, v0), (t * .5, v1)]
                    m.poly('trim', w if sg > 0 else w[::-1], uv if sg > 0 else uv[::-1], (p + q) / 2 * sg, .7)
        if not city.lod:
            v0, v1 = K.TRIM.rows['cap']
            for p, sg in ((at(a0), 1), (at(a1), -1)):
                w = [z + p * r0 - Z * h, z + p * r0, z + p * r1, z + p * r1 - Z * h]
                nrm = np.array((-p[1], p[0], 0)) * sg
                m.poly('trim', w if sg > 0 else w[::-1], [(0, v1), (0, v0), (.35, v0), (.35, v1)][::1 if sg > 0 else -1], nrm, .6)
    m.hit(np.array((*c[:2], top + .05)), (6.4, 6.4, .1))


def bench(city, m, o, yaw, w=2.4):
    A, f = local(o, yaw)
    for s in (-1, 1):
        leg = (.3, .42, .34), STONE2, .03, .012, 'du'
        if city.lod:
            m.block('trim', f(s * (w / 2 - .3), 0), A, *leg)
        else:
            K.swap(m, f(0, 0), A, *leg)
            with K.aside(m, f(s, 0)):
                worn.dressed(m, 'trim', f(s * (w / 2 - .3), 0), (.34, .46, .35), STONE2, A, r=.03, seg=.24, chips=0, taper=.03, belly=-.02, top=False)
    top = (w, .54, .15), CAP, .035, .012, ''
    if city.lod:
        m.block('trim', f(0, 0, .33), A, *top)
    else:                               # worn hollow where people sit
        K.swap(m, f(0, 0), A, *top)
        with K.aside(m, f(0, 1)):
            worn.dressed(m, 'trim', f(0, 0, .33), (w, .54, .15), CAP, A, r=.035, seg=.24, chips=5, chip=.05, dish=.018, damp=False)
    m.hit(f(0, 0, .24), (w, .54, .48), axes=A)
    city.reserve.append(dict(kind='seat', pos=f(0, 0, .48).round(3).tolist(), yaw=yaw, size=[round(w, 2), .5]))


def wattle(m, at, L, z0, z1):
    """A woven screen: stakes with split withies passed before one and behind the next, each course the other way about, its top left ragged. at(along, out, up)."""
    r = Random('ts wattle')
    n = 3 if m.lod else 6
    X = np.linspace(.04, L - .04, n)
    for x in X:
        K.pole(m, at(x, 0, z0 - .06), at(x + r.uniform(-.02, .02), 0, z1 + r.uniform(.03, .14)), .024, 5)
    if m.lod:
        for s in (.02, -.02):
            P = [at(0, s, z0), at(L, s, z0), at(L, s, z1), at(0, s, z1)]
            m.poly('wood', P if s > 0 else P[::-1], [(0, .1), (.8, .1), (.8, .2), (0, .2)], None, .8)
        return
    v0, v1 = [q / 2 for q in K.WOOD['weave']]
    k, z = 0, z0
    while z < z1 - .03:
        h = r.uniform(.062, .088)
        x0, x1 = -r.uniform(.0, .07), L + r.uniform(.0, .07)
        S = np.concatenate(([x0], np.sort(np.concatenate((X, (X[1:] + X[:-1]) / 2))), [x1]))
        side = [0. if i % 2 == 0 else (1 if ((i - 1) // 2 + k) % 2 else -1) for i in range(len(S))]        # 0 half way between two stakes, out or in where it passes one
        side[0], side[-1] = -side[1] * .6, -side[-2] * .6
        lift = [r.uniform(-.008, .008) for _ in S]
        v = r.uniform(v0, v1 - .03)
        rgb = np.array((1, .95, .84)) * r.uniform(.62, 1.04)
        for i in range(len(S) - 1):
            p, q = ((S[j], side[j] * .034, z + lift[j]) for j in (i, i + 1))
            uv = [(S[i] / 2, v + .03), (S[i + 1] / 2, v + .03), (S[i + 1] / 2, v), (S[i] / 2, v)]
            c = [(rgb * (.72 + .28 * w)).clip(0, 1) for w in (side[i], side[i + 1])]
            for t, w in ((.011, 1), (-.011, -1)):
                A, B, C, D = at(p[0], p[1] + t, p[2]), at(q[0], q[1] + t, q[2]), at(q[0], q[1] + t * .3, q[2] + h), at(p[0], p[1] + t * .3, p[2] + h)
                g = [rgb * (.78 + .22 * w * e) for e in (side[i], side[i + 1], side[i + 1], side[i])]
                if w > 0:
                    m.poly('wood', [A, B, C, D], uv, None, np.array(g).clip(0, 1))
                else:
                    m.poly('wood', [B, A, D, C], [uv[1], uv[0], uv[3], uv[2]], None, np.array([g[1], g[0], g[3], g[2]]).clip(0, 1))
        z += h - .010
        k += 1


def labour(city, m, o):
    """Where a debt is worked off: a breaking stone, rough lumps about it, and an awning on the mason's wall over a bed's space."""
    f = lambda x, y, z=0.: o + (x, y, z)
    A, mid = axes(0.), 1.5
    slope = lambda y: 2.46 - .24 * y            # y from the middle of the roof; it falls toward the lane
    for x in (-1.4, 1.4):
        for y in (.62, 2.38):
            h = slope(y - mid)
            m.block('trim', f(x, y, -.3), A, (.46, .46, .72), STONE1, .05, .03, 'd', taper=.03)       # a stone foot keeps the post out of the wet
            K.timber(m, f(x, y, .38), f(x, y, h), .17)
            tie(m, f(x, y, h - .12), .20, .20, n=5, r=.018)
            m.hit(f(x, y, h / 2), (.3, .3, h))
            if not city.lod:
                K.timber(m, f(x, y, h - .62), f(x - np.sign(x) * .52, y, h - .03), .09)
        K.timber(m, f(x, .30, slope(.30 - mid) - .02), f(x, 2.78, slope(2.78 - mid) - .02), .12)
    for y in (.45, 1.1, 1.8, 2.6):
        K.timber(m, f(-1.72, y, slope(y - mid) + .06), f(1.72, y, slope(y - mid) + .06), .08 if y in (1.1, 1.8) else .11)
    board_roof(m, lambda x, y, z: f(x, mid + y, z + .07), 3.1, 2.3, slope, rows=3)
    # a woven screen on the bed's side
    for z in (.52, 1.38):
        K.timber(m, f(1.4, .62, z), f(1.4, 2.38, z), .07)
    wattle(m, lambda u, out, z: f(1.4 + out, .72 + u, z), 1.58, .44, 1.44)
    m.hit(f(1.4, 1.5, .8), (.1, 1.6, 1.3))
    m.block('trim', f(-2.9, 1.6), axes(.3), (.95, .8, .52), STONE1, .06, .03, 'd', taper=.06)
    m.hit(f(-2.9, 1.6, .26), (.9, .75, .52), axes=axes(.3))
    for i in range(1 if city.lod else 7):
        a, r = 2.4 + i * .55, .62 + m.r.random() * .4
        w = m.r.uniform(.16, .36)
        m.block('trim', f(-2.9 + r * cos(a) * 1.2, 1.6 + r * sin(a) * .8, -.03), axes(m.r.uniform(0, 3)), (w, w * .8, w * .7), STONE2, .03, .05, 'd', taper=.05)
    city.reserve.append(dict(kind='bedroll', pos=f(0, .78).round(3).tolist(), yaw=0., size=[2.1, .92], note='under the awning; for whoever is working a debt off'))


SIGNS = dict(TreeMindersHall='ArgoniaSignDiscSpells', Forge='ArgoniaSignDiscSmith', HuntersHouse='00GV_Banner01', SapSeller='ArgoniaSignDiscSap', LowerMarket='ArgoniaSignDiscTrader', QuayHouse='ArgoniaSignDiscLodge', CarversYard='ArgoniaSignDiscTrader')


def signs(city, edge, open_):
    """A bracket on each trading front, and where its sign hangs. The signs themselves are the project's own."""
    m = city.new('Street_Signs')
    for k, mark in SIGNS.items():
        v = T.BUILD[k]; F = v['floor']
        fronts = [s for s in 'ESNW' if v['sides'][s]['k'] in open_]
        if fronts:
            E = edge(T.m2(v['rect']), fronts[0]); x = .46
        else:
            d = next(q for q in city.doors if q['name'] == k); E = Edge(*d['wall']); x = min(E.len - .5, d['x'] + 1.5)
        z = F + 2.72
        p = lambda y, h: E.at(x, y, h)
        K.timber(m, p(.05, z + .30), p(-1.25, z + .30), .10)
        K.timber(m, p(-.02, z - .28), p(-.78, z + .27), .07)
        for y in (-.62, -1.1):
            K.pole(m, p(y, z + .02), p(y, z + .28), .018, 4, 'rope', rgb=(1, 1, 1))
        city.reserve.append(dict(kind='sign', building=k, pos=p(-.86, z).round(3).tolist(), yaw=E.yaw + pi / 2, size=[.75, .75], note=mark))
    for (x, y), what in (((-14.05, 23.6), 'WestWay'), ((12.5, -20.9), 'ThornCauseway')):
        city.reserve.append(dict(kind='sign', building=what, pos=(at(x, y) + Z * 2.7).round(3).tolist(), note='00GV_ArgonianTotem01'))


def banners(city, edge):
    """Where the owners of a hall hang their own banner: under the lintel of the porch bay on each side of the door that faces Hist Square. The cloths are the project's."""
    k = 'TreeMindersHall'; v = T.BUILD[k]; E = edge(T.m2(v['rect']), 'N')
    over = next(l['pos'][2] + l['hang'] for l in city.lamps if l['building'] == k and 'hang' in l)
    n = 4          # its bays, as the porch sets its piers
    for i in (0, 2):
        city.reserve.append(dict(kind='banner', building=k, pos=E.at(.46 + (E.len - .92) * (i + .5) / n, .40, over).round(3).tolist(), yaw=E.yaw, size=[.95, .10], height=round(over - v['floor'] - .75, 2),
                                 note='ArgoniaBannerSiseiXul; pos is the middle of its rod, under the lintel; height is the longest cloth that clears the paving by 0.75 m'))


def lights(lamps):
    """Which lamps cast light: fires first, then lanterns kept apart, so no spot has more than six and the heaviest square stays inside Skyrim's own count."""
    rows = [dict(l, radius=fire.OUTDOORS.get(l['kind'], fire.KINDS[l['kind']]['reach'])) for l in lamps]
    chosen = []
    for gap in (13., 11., 9.):
        for i, l in enumerate(sorted(rows, key=lambda l: l['kind'] == 'lantern')):
            if len(chosen) >= 28:
                break
            if not any(l is q for q in chosen) and all(math.dist(l['pos'], q['pos']) > gap for q in chosen):
                chosen.append(l)
    for l in rows:
        l['light'] = any(l is q for q in chosen)
    P = np.array([l['pos'] for l in chosen]); R = np.array([l['radius'] for l in chosen])
    worst = max(int((np.linalg.norm(P - p, axis=1) < R).sum()) for p in np.array([l['pos'] for l in rows]))
    return rows, dict(fittings=len(rows), lights=len(chosen), mostAtOneSpot=worst)


def fires(rows, ident=lambda i: f'fire-{i}', place=lambda p: list(p)):
    """The rows of docs/fire-kit.md, from what `lights` chose. A lantern's light stands at its own panes."""
    out = []
    for i, l in enumerate(rows):
        q = dict(id=ident(i), kind=l['kind'], at=place(l.get('at') or l['pos']), light=bool(l['light']), fixture='built in', building=l['building'])
        if 'width' in l:
            q['width'] = l['width']
        if l.get('mouth'):
            q['light_at'] = place(l['pos'])
        if not l['light']:
            q['why'] = 'a lit neighbour within 13 m lights this spot'
        out.append(q)
    return out
