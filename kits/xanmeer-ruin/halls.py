"""The high halls and the ways between them: stepped vaults with their end walls, passages, and floors with a trap. The walls are kits/xanmeer-stone/inside.py's."""
import math
import random

import numpy as np

import xanlook as look
from inside import WALL, soot
from lite.mesh import Mesh
from stones import SLAB, U, block, course, cuts, rot


def vault(L=4*U, span=8*U, spring=4.88, rise=4.2, steps=6, gap=1.6, kind='old', seed=1, open_=False, worn=0., lined=False, projection=.05):
    """A roof of courses that step inwards till one slab closes them, over a room `span` deep: it runs along x, its walls at y 0 (this side) and y span. gap: the slot left at the top, closed with capstones unless `open_`: then it is a light well, its edge broken, or `lined`: walled up with dressed courses to the day. projection: depth of the exposed stone nose on a worn course. worn: 0 to 1, how far its stones have crept, chipped and dropped: each then lies in its own way, as in a roof that was never pointed."""
    m = Mesh(); R = random.Random(f'vault{L}{span}{seed}'); run = (span-gap)/2/steps; up = rise/steps; mat = WALL[kind]
    for side in (0, 1):
        for i in range(steps):
            a, b = i*run, (i+1)*run; z = spring+i*up; Y = (lambda y: y) if side == 0 else (lambda y: span-y); t = .92-.05*i
            n = max(1, round(L/1.9))
            for j in range(n):
                x0, x1 = L*j/n, L*(j+1)/n; o = R.random(); q = [(x0, Y(a), z), (x1, Y(a), z), (x1, Y(b), z), (x0, Y(b), z)]; q = q if side else q[::-1]; q = q if np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0]))[2] < 0 else q[::-1]; m.quad(mat, *q, None, t*.72)
            if worn: crept(m, R, L, Y, b, side, z-.02, min(.46, up*.94), t, worn, projection)
            else: course(m, *(((L, b), (0, b)) if side == 0 else ((0, Y(b)), (L, Y(b)))), z-.02, min(.46, up*.68), .05, .42, R, 1.05, .055, 'k', .020, gone=.0, rough=.20, tone=t*np.array((1., .97, .88)))
            # Seat the riser at both soffit edges. A setback leaves a slit above the facing stones.
            f0 = z-.02; q = [(0, Y(b), f0), (L, Y(b), f0), (L, Y(b), z+up+.02), (0, Y(b), z+up+.02)]; g = np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0]))[1]; m.quad(mat, *(q if g*(1 if side == 0 else -1) > 0 else q[::-1]), None, t*.84)
    z = spring+rise; c = cuts(R, L, 1.4)
    if open_ and lined:                        # the well, walled up to the day
        for k in range(5):
            zz = z-.34+k*.42
            for p, q, o_ in (((L, span/2-gap/2), (0, span/2-gap/2), 0), ((0, span/2+gap/2), (L, span/2+gap/2), 0), ((0, span/2-gap/2), (0, span/2+gap/2), 1), ((L, span/2+gap/2), (L, span/2-gap/2), 1)):
                if not (o_ and k < 2): course(m, p, q, zz, .415, .03+(.05 if k == 0 else 0), .34, R, .72, .035, 'd' if k else '', .012, rough=.16, tone=.95-.04*k)
    elif open_:                                  # the edge of the hole, broken: stones that still hang on, and what is left of the slab that shut it
        for y, g in ((span/2-gap/2, 1), (span/2+gap/2, -1)):
            x = .1
            while x < L-.25:
                w = R.uniform(.35, .85); o = R.uniform(.06, .50) if R.random() < .75 else .02; block(m, (min(x+w/2, L-.2), y+g*(o/2-.25), z-R.uniform(.02, .10)), (w-.02, o+.5, R.uniform(.24, .40)), rot(R.uniform(-.14, .14), R.uniform(-.05, .05), g*R.uniform(-.02, .12)), .05, '', R=R, rough=.55, tone=R.uniform(.62, .9)); x += w
                for k in range(2): block(m, (min(x, L-.2), y+g*R.uniform(-.05, .10), z+.35+k*.42), (R.uniform(.3, .7), .34, .30), rot(R.uniform(-.2, .2)), .05, '', R=R, rough=.5, tone=R.uniform(.55, .8))
    if open_: [m.quad(mat, *(q if g else q[::-1]), None, .7) for g, y in ((0, span/2-gap/2), (1, span/2+gap/2)) for q in ([(0, y, z), (L, y, z), (L, y, z+1.6), (0, y, z+1.6)],)]; [m.quad(mat, *(q if g else q[::-1]), None, .7) for g, x in ((1, 0), (0, L)) for q in ([(x, span/2-gap/2, z), (x, span/2+gap/2, z), (x, span/2+gap/2, z+1.6), (x, span/2-gap/2, z+1.6)],)]; return m
    for a, b in zip(c, c[1:]): block(m, ((a+b)/2, span/2, z-R.uniform(0, .03)), (b-a-.012, gap+.5, .3), None, .03, 'uk', R=R, tone=.7)
    return m


def crept(m, R, L, Y, b, side, z, high, tone, worn, projection=.05):
    """One course of a stepped roof after three thousand years: stones of every length, each a little forward or back, some sunk, some with their noses gone, one here and there come away."""
    q = cuts(R, L, 1.0, .30); g = 1 if side == 0 else -1; A0 = rot(math.pi if side == 0 else 0.)
    for s, e in zip(q, q[1:]):
        k = R.random(); d = .44; out = projection+worn*R.uniform(-.09, .06); hh = high*R.uniform(1-.16*worn, 1.04); dz = -worn*R.uniform(0, .045)
        if k < .10*worn: d, out, hh = .26, -.06-.06*R.random(), high*R.uniform(.45, .7)          # its face came away
        y = Y(b)+g*(out-d/2); block(m, ((s+e)/2, y, z+dz), (e-s-R.uniform(.008, .012+.03*worn), d, hh), A0 @ rot(R.uniform(-.03, .03)*worn, R.uniform(-.018, .018)*worn, R.uniform(-.03, .03)*worn), .055, 'k', R=R, rough=.20+.30*worn*R.random(), tone=tone*np.array((1., .97, .88))*R.uniform(.80, 1.10))


def gable(span=8*U, spring=4.88, rise=4.2, steps=6, gap=1.6, kind='old', seed=1):
    """The wall that closes an end of a vault, above the springing. It stands on a `wall` and looks towards -y."""
    m = Mesh(); run = (span-gap)/2/steps; up = rise/steps
    for i in range(steps):
        a = i*run+run; z = spring+i*up; x0, x1 = a-.12, span-a+.12; k = max(1, round((x1-x0)/2.4)); [m.quad(WALL[kind], (x0+(x1-x0)*j/k, 0, z), (x0+(x1-x0)*(j+1)/k, 0, z), (x0+(x1-x0)*(j+1)/k, 0, z+up+.04), (x0+(x1-x0)*j/k, 0, z+up+.04), None, .90-.05*i) for j in range(k)]
    m.solid((span/2, .25, spring+rise/2), (span, .5, rise)); return m


def passage(L=2*U, w=1.6, h=2.6, drop=0., kind='old', ends=(False, False), seed=1, worn=False, reveal=None):
    """A way through the stone along +y, its floor's middle at the origin, its last courses stepping in. drop: it goes down by that much, in steps. ends: a wall across its near or far end. worn: face a level run with eroded courses and carved corbels."""
    m = Mesh(); R = random.Random(f'passage{L}{w}{drop}{seed}'); mat = WALL[kind]; n = max(1, round(abs(drop)/.2)) if drop else 0; s = -drop/L if drop else 0.; Z = lambda y: s*y
    if n:
        for i in range(n):
            y0, y1 = L*i/n, L*(i+1)/n; z0, z1 = (-drop*i/n, -drop*(i+1)/n); a, b = (z0, z1) if drop > 0 else (z1, z0); o = R.random(); z = max(z0, z1) if drop < 0 else z0
            m.quad(SLAB, (-w/2, y0, z), (w/2, y0, z), (w/2, y1, z), (-w/2, y1, z), None, R.uniform(.85, 1.)); m.quad(SLAB, *([(w/2, y1, z), (w/2, y1, z-abs(drop)/n), (-w/2, y1, z-abs(drop)/n), (-w/2, y1, z)] if drop > 0 else [(-w/2, y0, z-abs(drop)/n), (w/2, y0, z-abs(drop)/n), (w/2, y0, z), (-w/2, y0, z)]), None, .6)
        a = math.atan2(-drop, L); D = math.hypot(L, drop); m.hull(np.array([(x, y, Z(y)-t) for x in (-w/2, w/2) for y in (0, L) for t in (.02, .5)])); m.steps = [(0, L*(i+.5)/n, (-drop*i/n if drop > 0 else -drop*(i+1)/n)-.2, w, L/n, .4, 0.) for i in range(n)]
    else: k = max(1, round(L/U)); [m.quad('XanFlag', (-w/2, L*i/k, 0), (w/2, L*i/k, 0), (w/2, L*(i+1)/k, 0), (-w/2, L*(i+1)/k, 0), None, R.uniform(.82, .95)) for i in range(k)]; m.solid((0, L/2, -.2), (w, L, .4))
    prof = [(w/2, -.05), (w/2, h-.75), (w/2-.20, h-.75), (w/2-.20, h-.38), (w/2-.42, h-.38), (w/2-.42, h)]
    for g in (-1, 1):
        for (a, z0), (b, z1) in zip(prof, prof[1:]):
            k = max(1, round(L/1.9))
            for i in range(k):
                y0, y1 = L*i/k, L*(i+1)/k; q = [(g*a, y0, z0+Z(y0)), (g*a, y1, z0+Z(y1)), (g*b, y1, z1+Z(y1)), (g*b, y0, z1+Z(y0))]; q = q if g < 0 else q[::-1]; nz = np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0])); inward = nz[0]*-g if a == b else -nz[2]; q = q if inward > 0 else q[::-1]; m.quad(mat, *q, None, (.92 if a == b else .55)*(1-.12*(z0 > 1)))
        if drop: m.hull(np.array([(g*(w/2+t), y, Z(y)+z) for t in (0, .4) for y in (0, L) for z in (-.4, h)]))
        else: m.solid((g*(w/2+.2), L/2, h/2), (.4, L, h))
        if drop: [m.steps.append((g*(w/2+.2), L*(i+.5)/n, Z(L*(i+.5)/n)+h/2, .4, L/n, h+.4, 0.)) for i in range(n)]
    m.quad(mat, (-w/2+.42, 0, h+Z(0)), (-w/2+.42, L, h+Z(L)), (w/2-.42, L, h+Z(L)), (w/2-.42, 0, h+Z(0)), None, .5)
    m.hull(np.array([(x, y, h+Z(y)+t) for x in (-w/2, w/2) for y in (0, L) for t in (0, .3)]))
    for far, y in enumerate((0, L)):
        if ends[far]: q = [(-w/2, y, Z(y)), (w/2, y, Z(y)), (w/2, y, h+Z(y)), (-w/2, y, h+Z(y))]; m.quad(mat, *(q if far else q[::-1]), None, .8); m.solid((0, y+(.2 if far else -.2), h/2+Z(y)), (w, .4, h))
    if worn and not drop:
        # Break the arrises along the two projecting shoulders, using the
        # original continuous backing to close each chipped joint.
        for side in (-1, 1):
            def face(x, z, depth, height, long, mark=None):
                ends = [(side*x, 0), (side*x, L)]
                if side > 0:
                    ends.reverse()
                course(m, *ends, z, height, .036, depth, R, long, .035, 'k',
                       loose=.005, rough=.48, signs=mark, tone=R.uniform(.72, .95))
            face(w/2, 0, .18, .22, .78)
            face(w/2, h-1.10, .14, .31, 1.15, 'glyph')
            face(w/2-.20, h-.78, .29, .36, .91)
            face(w/2-.42, h-.40, .32, .40, 1.35)
    if reveal:
        # The host wall shows the outside of the jamb. Return it inside the
        # passage, closing the back of the reveal down to a through sill.
        clear, depth = reveal
        if drop or not 0 < clear < w or not 0 < depth < L/2:
            raise ValueError("a level passage needs a narrower opening at each end")
        for sign in (-1, 1):
            y = depth if sign < 0 else L-depth
            block(m, (0, y+sign*depth/2, -.09), (w+.12, depth+.24, .115),
                  None, .015, 'd', R=R, rough=.035)
            for g in (-1, 1):
                for i in range(3):
                    z = (h-.07)*i/3
                    width = (w-clear)/2+.23
                    # Same lean as the door stones on the other side.
                    lean = np.array([[1., 0., -g*.035], [0., 1., 0.], [0., 0., 1.]])
                    block(m, (g*(clear/2+width/2-.035*z-.072), y+sign*(depth-.16)/2, z),
                          (width, depth+.12, (h-.07)/3+.004), lean, .032, '', R=R, rough=.045)
            block(m, (0, y, h-.07), (w+.08, .34, .105), None, .026, 'u', R=R, rough=.04)
    return soot(m, -99)


def shaft_floor(w=4*U, d=4*U, hole=1.7, thick=.55, state='fallen', stair=None, seed=1):
    """The floor of a room over another, a corner at the origin, with a trap in its middle. state: 'shut' (the slab in place), 'fallen' (gone), 'ragged' (more of the floor went with it), 'hung' (the slab hangs by one side), 'none'.
    stair: (x0, y0, x1, y1) left open for a stair down."""
    import shapely as sh
    from shapely.geometry import Polygon
    m = Mesh(); R = random.Random(f'shaft{w}{d}{state}{seed}'); g = hole/2*(1.35 if state == 'ragged' else 1.); c = np.array([w/2, d/2]); n = 4 if state != 'ragged' else 13; a = np.linspace(0, math.tau, n, endpoint=False)+math.pi/4; H = []
    if state not in ('shut', 'none'): H.append((c+np.stack([np.cos(a), np.sin(a)], 1)*(g*math.sqrt(2) if n == 4 else np.array([g*R.uniform(.85, 1.3) for _ in a])[:, None]), n > 4))
    if stair: x0, y0, x1, y1 = stair; H.append((np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]), False))
    whole = Polygon([(0, 0), (w, 0), (w, d), (0, d)]).difference(sh.union_all([Polygon(q) for q, _ in H])) if H else Polygon([(0, 0), (w, 0), (w, d), (0, d)])
    for part in sh.get_parts(whole):
        part = sh.orient_polygons(part); q = np.array(part.exterior.coords)[:-1]; I = [np.array(r.coords)[:-1] for r in part.interiors]; m.poly('XanFlag', [(*p, 0) for p in q], None, .95, [[(*p, 0) for p in r] for r in I]); m.poly('XanInner', [(*p, -thick) for p in q][::-1], None, .62, [[(*p, -thick) for p in r[::-1]] for r in I])
    for o, rough in H:
        for i in range(len(o)): p, q = o[i], o[(i+1) % len(o)]; m.quad('XanRock' if rough else 'XanInner', (*p, 0), (*q, 0), (*q, -thick), (*p, -thick), [(t_/2.2, v_/2.2) for t_, v_ in ((0, 0), (np.hypot(*(q-p)), 0), (np.hypot(*(q-p)), -thick), (0, -thick))], .8)
    xs, ys = sorted({0, w, *[float(np.clip(v, 0, w)) for o, _ in H for v in (o[:, 0].min(), o[:, 0].max())]}), sorted({0, d, *[float(np.clip(v, 0, d)) for o, _ in H for v in (o[:, 1].min(), o[:, 1].max())]})
    for x0, x1 in zip(xs, xs[1:]):
        for y0, y1 in zip(ys, ys[1:]):
            if min(x1-x0, y1-y0) > .02 and not any(o[:, 0].min() < (x0+x1)/2 < o[:, 0].max() and o[:, 1].min() < (y0+y1)/2 < o[:, 1].max() for o, _ in H): m.solid(((x0+x1)/2, (y0+y1)/2, -thick/2), (x1-x0, y1-y0, thick))
    if state in ('shut', 'fallen', 'hung'):
        for i in range(4): A = i*math.pi/2; e = (hole/2+.16); v = np.array([math.cos(A), math.sin(A)])*e; block(m, (*(c+v), -.05), (.30, hole+(.62 if i % 2 == 0 else .02), .14), rot(A), .02, 'd', R=R)       # the raised rim
    if state == 'hung':                                        # by two bronze straps on the edge it was hinged to, and a chain that caught it
        from lite import craft
        for s in (-1, 1): craft.chain(m, craft.sag((w/2-hole/2-.255, d/2+s*hole*.42, -thick-.20), (w/2+hole/2-.26, d/2+s*hole*.40, -thick-hole+.25), .10), look.BRONZE, 'bar', .10, .014)
        for s in (-1, 1):                                       # what bears it: a chain at each strap, from a ring under the floor to a ring in the slab's face
            for g in (-1, 1): X = w/2+hole/2+.02+g*.19; craft.chain(m, [(X, d/2+s*hole*.30, -thick+.02), (X, d/2+s*hole*.30+.01, -thick-.55)], look.BRONZE, 'bar', .17, .026); craft.rope(m, [(X, d/2+s*hole*.30-.05, -thick-.66), (X, d/2+s*hole*.30-.055, -thick-.56), (X, d/2+s*hole*.30, -thick-.52), (X, d/2+s*hole*.30+.055, -thick-.56), (X, d/2+s*hole*.30+.05, -thick-.66)], .018, look.BRONZE, 'bar', sides=6, tail=False); block(m, (X, d/2+s*hole*.30, -thick-.66), (.05, .20, .05), None, .010, '', 'XanMetal', .5, R); block(m, (X, d/2+s*hole*.30, -thick-.05), (.16, .16, .05), None, .010, '', 'XanMetal', .5, R)
    if state == 'hung':
        for s in (-1, 1): block(m, (w/2-hole/2-.245, d/2+s*hole*.42, -thick-.27), (.03, .16, .15), None, .008, '', 'XanMetal', .42, R)      # the plate on the beam that the chain is made fast to
        for s in (-1, 1):
            [block(m, (w/2+hole/2-.250, d/2+s*hole*.40, -thick-hole+.20), (.034, .15, .15), None, .008, '', 'XanMetal', .42, R), craft.rope(m, [(w/2+hole/2-.25-o_, d/2+s*hole*.40, -thick-hole+.275+q_) for o_, q_ in ((0, .035), (.05, .04), (.075, 0), (.05, -.04), (0, -.035))], .013, look.BRONZE, 'bar', sides=6, tail=False), *[block(m, (w/2+hole/2-.27, d/2+s*hole*.40+a_*.052, -thick-hole+.215+b_*.10), (.02, .022, .022), None, .006, '', 'XanMetal', .7, R) for a_ in (-1, 1) for b_ in (0, 1)]]      # and its fellow on the slab
        A = rot(0, .10); o = np.array((w/2+hole/2-.12, d/2, -thick-hole+.1)); e = hole-.1; block(m, o, (.24, e, e), A, .05, '', R=R, rough=.14); x0, y0, x1, y1 = look.PANEL['keeper']
        for g, back in ((-1, 0), (1, 1)): q = [o+A @ np.array((g*.128, s*e*.36, e*(.10 if t == 0 else .90))) for s, t in ((1, 0), (-1, 0), (-1, 1), (1, 1))]; uv = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; m.quad('XanRelief', *(q if not back else [q[1], q[0], q[3], q[2]]), uv, .95)      # a guardian cut on both faces
    if stair and state != 'none':                              # the trimmer along the stair's well: the short beams end on it
        xt = stair[2]+.13 if stair[0] < w-stair[2] else stair[0]-.13; block(m, (xt, (stair[1]+stair[3])/2, -thick-.24), (.24, stair[3]-stair[1]+.5, .25), None, .03, 'uk', R=R, tone=.8, rough=.06)
    if state != 'none':
        for g in (-1, 1): block(m, (w/2+g*(hole/2+.42), d/2, -thick-.25), (.34, d, .27), None, .035, 'uk', R=R, tone=.8, rough=.06)
        for y_ in (d*.13, d/2-hole/2-.30, d/2+hole/2+.30, d*.87):        # and the smaller ones that lie across between them and the walls
            for x0_, x1_ in ((0 if not stair or stair[0] > .1 else stair[2], w/2-hole/2-.59), (w/2+hole/2+.59, w if not stair or stair[2] < w-.1 else stair[0])): block(m, ((x0_+x1_)/2, y_, -thick-.20), (x1_-x0_, .22, .21), None, .025, 'ulr', R=R, tone=.78, rough=.05)      # the beams that carry the floor, one each side of the trap
    return m


def architrave(L=12., w=.72, h=.60, seed=1):
    """The great beam over a row of piers: long stones, joint over pier, with a moulding under and over and a course of signs cut along both faces. From the origin along x, its foot z 0, its middle y 0."""
    from stones import cuts, weather
    m = Mesh(); R = random.Random(f'arch{L}{seed}'); q = cuts(R, L, 2.4); v0, v1, tall = look.BAND['glyph']; b = h-.28; k = tall/b/4; o = R.random()
    for s, e in zip(q, q[1:]): block(m, ((s+e)/2, 0, .10), (e-s-.006, w-.10, h-.20), None, .03, 'du', R=R, rough=.10, tone=.92)
    for z, t, o_ in ((0, .11, 0), (h-.11, .11, .06)):
        for s, e in zip(q, q[1:]): block(m, ((s+e)/2, 0, z), (e-s-.010, w+o_, t), None, .028, '', R=R, rough=.12)
    for g in (-1, 1): y = g*(w/2-.05+.006); P = [(0, y, .14), (L, y, .14), (L, y, .14+b), (0, y, .14+b)]; uv = [(o, v0), (o+L*k, v0), (o+L*k, v1), (o, v1)]; m.quad('XanTrim', *(P if g < 0 else [P[1], P[0], P[3], P[2]]), uv if g < 0 else uv, .92)
    m.solid((L/2, 0, h/2), (L, w, h)); return weather(m, damp=.1, green=.15)


PIECES = {f.__name__: f for f in (architrave, vault, gable, passage, shaft_floor)}
