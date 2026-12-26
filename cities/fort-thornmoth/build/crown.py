"""Four towers, no two alike: the Legion's whole one by the road, the watch over the river, the roofless signal tower, and the broken one under its reed."""
import math
import numpy as np
from kit import *
from masons import *
from fittings import *
import mending

AT = C+np.array([(1.6, 1.6), (-1.6, 1.6), (-1.6, -1.6), (1.6, -1.6)]); HALF, HEAD = 3.3, 2.55          # the middles; half a side at the foot; the walk room's height
DOORS = {0: ((1, (-255., -53.8)), (2, (-263.8, -45.))), 1: ((3, (-235., -53.8)), (2, (-226.2, -45.))), 2: ((3, (-235., -16.2)), (0, (-226.2, -25.))), 3: ((1, (-255., -16.2)), (0, (-263.8, -25.)))}          # which faces the walk goes through


def shaft2(m, k0, top, taper, r, slits=(), lit=(), rough=None, open_=False, crown=None):
    """A leaning square tower with the walk's room through it. rough: the height above which the settlers rebuilt it. Returns its outline at the head."""
    c = AT[k0]; q = square(*c, HALF); t = inset(q, taper); tint = weather(Z, top); at = lambda z: HALF-taper*(z-FOOT)/(top-FOOT); hw = at(WALK+1); hi = hw-1.0; D = dict(DOORS[k0]); I = square(*c, hi); zc = WALK+HEAD if not open_ else top
    for k in range(4):
        a, b = q[k], q[(k+1) % 4]; f = Face([*a, FOOT], [*b, FOOT], [*t[k], top], [*t[(k+1) % 4], top]); e = (b-a)/np.hypot(*(b-a)); hs = []; g = Face([*I[(k+1) % 4], WALK], [*I[k], WALK], [*I[(k+1) % 4], zc], [*I[k], zc]); gh = []
        if k in D:
            s = float((np.array(D[k])-a)@e); d = outline('round', s, WALK-FOOT, .98, 2.05, 2); hs.append(d); opening(m, f, d, 1.03, 'ashlar', back=False, col=.8, inner=.6, proud=.05); band(m, f, d, .2, .05, 'ashlar', (0, .1)); si = float((np.array(D[k])-I[(k+1) % 4])@-e); gh.append(outline('round', si, 0., .98, 2.05, 2)); P = f.at([s-.55, s+.55, s+.55, s-.55], WALK-FOOT, [.02, .02, -1.05, -1.05]); m.quad('ashlar', *P, None, .8)
        for i, (sf, z) in enumerate(slits):
            if k in D and abs(z-WALK-1) < 2.6: continue
            glow = (k, i) in lit; o = outline('round', f.L*sf, z-FOOT, .8, 1.5, 2) if glow else slit(f.L*sf, z-FOOT); hs.append(o); opening(m, f, o, .34, 'ashlar', rect=lambda uv, w=glow: cell(OPEN['win_grille' if w else 'dark'], uv), proud=.04); band(m, f, o, .15, .04, 'ashlar', (0, .08), skipbase=False)
        if k not in D and not open_: o = slit(g.L/2, .9, .3, 1.1); gh.append(o); opening(m, g, o, .4, 'ashlar', rect=lambda uv: cell(OPEN['win_lattice'], uv))
        p = [patch(f, f.L*r.uniform(.35, .65), r.uniform(4.8, 5.6), r.uniform(1.8, 2.8), r.uniform(1.4, 2.2), r)] if k not in D and r.random() < .75 and not any(z < Z+3.4 for _, z in slits) else []; cutz = f.H if rough is None else rough-FOOT; H = [0, 3.5, *[h for h in (4.6, 7.5, 11., 14.5) if h < cutz-.6], cutz]; S = cuts(f.L, 3.4)
        for u0, u1 in zip(S, S[1:]):
            for h0, h1 in zip(H, H[1:]): panel(m, f, 'bond', hs+p, h0, h1, u0, u1, tint)
            if rough is not None: panel(m, f, 'rubble', hs, cutz, f.H, u0, u1, lambda V: tint(V)*np.array([1.2, 1.1, .95]))
        [fill(m, f, x, tint) for x in p]; quoins(m, f, (0, 1), 3., cutz if rough is not None else f.H, r); panel(m, g, 'bond', gh, tint=lambda V: np.full((len(V), 3), .62))
        o0, o1 = f.L/2-hw, f.L/2+hw          # as wide, and as far in, as the leaning wall is drawn at the walk: the room's solid is its seen wall
        for x0, x1, z0, z1 in (((o0, s-.49, WALK, zc), (s+.49, o1, WALK, zc), (s-.49, s+.49, WALK+2.0, zc)) if k in D else ((o0, o1, WALK, zc),)):
            if x1-x0 > .05 and z1-z0 > .05: mid = f.at((x0+x1)/2, 0)[:2]-f.out[:2]*(HALF-hw+.5); m.solid((*mid, (z0+z1)/2), (x1-x0, 1.0, z1-z0), math.atan2(e[1], e[0]))
    m.poly('ashlar', np.column_stack((I, np.full(4, WALK))), None, .78); m.solid((*c, (FOOT+WALK)/2), (2*hw+.2, 2*hw+.2, WALK-FOOT))
    if not open_: m.quad('spar', *[(*I[i], zc) for i in (3, 2, 1, 0)], [(0, 0), (2.2, 0), (2.2, .24), (0, .24)], .5); m.solid((*c, (zc+top)/2), (2*hw, 2*hw, top-zc))
    return t


def legion():
    """South-west, over the jungle gate: whole, as the Legion left it."""
    m = Mesh(); r = np.random.default_rng(41); t = shaft2(m, 0, Z+8.6, .62, r, ((.5, Z+2.6),)); s = inset(t, -.38); storey(m, s, Z+8.6, Z+11.2, r, lit=(1,)); cap(m, s, Z+11.2, .85, .62); return m


def watch():
    """South-east, where the road comes up from the river: two rooms high, with an open lantern where the watch stands by its bell."""
    m = Mesh(); r = np.random.default_rng(42); t = shaft2(m, 1, Z+11.2, .80, r, ((.5, Z+2.4), (.5, Z+8.8)), lit=((1, 1),)); s = inset(t, -.36); storey(m, s, Z+11.2, Z+13.7, r, lit=(1,)); z = Z+13.7; q = inset(s, -.12); m.poly('ashlar', np.column_stack((s, np.full(4, z))), None, .85)
    for k in range(4): a, b = q[k], q[(k+1) % 4]; L = np.hypot(*(b-a)); u = (b-a)/L; y = math.atan2(u[1], u[0]); c = (a+b)/2+np.array([-u[1], u[0]])*.2; m.box('bond', [*c, z-.05], (L, .4, .95), y, .92, 1., 'b'); m.box('ashlar', [*c, z+.9], (L+.12, .54, .13), y, .92, .97, '')
    p = inset(s, .30)
    for k in range(4): a, b = p[k], p[(k+1) % 4]; beam(m, [*a, z+.9], [*a, z+3.05], .28, .28, .95, ends=False); beam(m, [*a, z+2.92], [*b, z+2.92], .22, .24, .8, ends=False); [beam(m, [*(p0+(p1-p0)*.02), z+2.05], [*(p0+(p1-p0)*.22), z+2.82], .13, .15, .8, ends=False) for p0, p1 in ((a, b), (b, a))]; bind(m, (*a, z+2.62), (0, 0, 1), .36, 5, .022)
    c = s.mean(0); m.quad('spar', *[(*v, z+3.06) for v in inset(s, .1)[::-1]], [(0, 0), (2.5, 0), (2.5, .24), (0, .24)], .45); cap(m, inset(s, .1), z+3.05, .95, .86); m.lathe('metal', (*c, z+1.45), [(.52, 0), (.44, .12), (.36, .5), (.26, .78), (.05, .9)], 10, .9); beam(m, [*(c-[2.1, 0]), z+2.92], [*(c+[2.1, 0]), z+2.92], .2, .24, .7); m.beam('metal', [*c, z+2.3], [*c, z+2.9], .06, .06, .6); craft.rope(m, craft.sag((*c, z+1.55), (*(c+[.5, .3]), z+.25), .02, 3), .02, ROPE, sides=3, tail=False); return m


def signal():
    """North-west: a low drum never roofed, its head rebuilt by the settlers in river stone, the keepers' mast and long reed pennants over it."""
    m = Mesh(); r = np.random.default_rng(43); top = Z+8.7; t = shaft2(m, 3, top, .5, r, ((.5, Z+2.8),), rough=Z+7.0); i = inset(t, .6); w = top-.95; m.poly('ashlar', np.column_stack((i, np.full(4, w))), None, .8)
    for k in range(4): j = (k+1) % 4; a, b = t[k], t[j]; L = np.hypot(*(b-a)); u = (b-a)/L; m.quad('ashlar', [*a, top], [*b, top], [*i[j], top], [*i[k], top], None, .9); m.quad('rubble', [*i[j], w], [*i[k], w], [*i[k], top], [*i[j], top], None, .7); merlons(m, a, u, np.array([u[1], -u[0]]), 0, L, top, r, math.atan2(u[1], u[0]), 1.55, .5, .3, .16)
    o = AT[3]; mast = np.array([o[0]+.12, o[1], w+8.2]); m.box('ashlar', (*o, w-.05), (.9, .9, .42), .2, .8, .85, 'b'); trunk(m, (*o, w+.2), mast, .16, .09, .95, 7, bend=.10, steps=4); A, B = np.array([o[0]-2.0, o[1]+.5, w+6.2]), np.array([o[0]+2.1, o[1]-.5, w+6.6]); trunk(m, A, B, .07, .055, .9, 6); bind(m, (o[0]+.1, o[1], w+6.4), (0, 0, 1), .26, 6, .024)
    for a in (.7, 2.8, 4.9): craft.rope(m, craft.sag((*(o+[.1, 0]), w+7.0), (*(o+np.array([math.cos(a), math.sin(a)])*2.25), w+.95), .05, 3), .018, ROPE, sides=3, tail=False)
    for i_, s in enumerate((.06, .27, .72, .93)): q = A+(B-A)*s; pennant(m, q-[0, 0, .10], .40, (2.7, 2.1, 2.4, 3.0)[i_], (B-A)[:2]/np.hypot(*(B-A)[:2]), i_, 1.05)
    return m


def broken():
    """North-east, over the river stair: its head came down long ago. Open to the sky above the walk's room but for the reed hive that the keepers wove over it, a lookout in it, and one stone that comes out."""
    m = Mesh(); r = np.random.default_rng(44); z0 = Z+6.5; t = shaft2(m, 2, z0, .5, r, ((.5, Z+2.8),), open_=True); H = [1.7, .2, .7, 2.4]; i = inset(t, 1.0)
    for k in range(4):          # the crown, high at one corner, its inside the settlers' never saw
        j = (k+1) % 4; a, b = t[k], t[j]; S = np.linspace(0, 1, 7); h = H[k]+(H[j]-H[k])*S+np.r_[0, r.uniform(-.42, .42, 5), 0]; h = np.maximum(h, .05); o_, n_ = a+(b-a)*S[:, None], i[k]+(i[j]-i[k])*S[:, None]; L = np.hypot(*(b-a))/6
        door = dict(DOORS[2]).get(k); fo = Face([*a, z0], [*b, z0], [*a, z0+3], [*b, z0+3]); fi = Face([*i[j], z0], [*i[k], z0], [*i[j], z0+3], [*i[k], z0+3]); sd = None if door is None else float((np.array(door)-a)@(b-a))/(6*L)          # the walk's own door stands higher than the break: its stones go over its head
        over_ = lambda x: sd is not None and x*L < sd+.8 and (x+1)*L > sd-.8; top = lambda x: max(z0+max(h[x], h[x+1])-(.12 if x % 2 else 0), WALK+2.5 if over_(x) else 0)
        for x in range(6):          # stone by stone: the break steps, it does not slope
            z1 = top(x); P0, P1, Q0, Q1 = o_[x], o_[x+1], n_[x], n_[x+1]; (m.quad('bond', [*P0, z0], [*P1, z0], [*P1, z1], [*P0, z1], [(x*L/4, z0/4), ((x+1)*L/4, z0/4), ((x+1)*L/4, z1/4), (x*L/4, z1/4)], .92)) if not over_(x) else panel(m, fo, 'bond', [outline('round', sd, WALK-z0, .98, 2.05, 2)], 0, z1-z0, x*L, (x+1)*L, lambda V: np.full((len(V), 3), .92)); m.quad('rubble', [*P0, z1], [*P1, z1], [*Q1, z1], [*Q0, z1], None, .95); (m.quad('rubble', [*Q1, z0], [*Q0, z0], [*Q0, z1], [*Q1, z1], None, .6)) if not over_(x) else panel(m, fi, 'rubble', [outline('round', float((np.array(door)-i[j])@(a-b))/(6*L), WALK-z0, .98, 2.05, 2)], 0, z1-z0, *(np.array([5-x, 6-x])*fi.L/6), lambda V: np.full((len(V), 3), .6))
            s0 = max(z0, WALK+2.05) if over_(x) else z0; z1-s0 > .05 and m.hull([[*q, z] for q in (P0, P1, Q0, Q1) for z in (s0, z1)])          # each stone of the break carries a foot by itself
            for e, g in ((x, -1), (x+1, 1)):
                zn = z0 if not 0 <= x+g < 6 else top(x+g)
                if zn < z1-.03: q = [[*o_[e], zn], [*n_[e], zn], [*n_[e], z1], [*o_[e], z1]]; m.quad('rubble', *(q if g > 0 else q[::-1]), None, .75)
    I = inset(t, 1.05); z = z0+1.0; boards(m, I[0], (1, 0), (0, 1), I[1][0]-I[0][0], 1.75, z, .28, .07, .9, 5); trunk(m, (*I[0]+[0, 1.7], z-.16) if False else (I[0][0], I[0][1]+1.7, z-.15), (I[1][0], I[0][1]+1.7, z-.15), .08, .08, .8); m.solid(((I[0][0]+I[1][0])/2, I[0][1]+.88, z-.05), (I[1][0]-I[0][0], 1.75, .14)); import wares
    g = wares.ladder(2.4, 3); m.add(g, (I[1][0]-1.05, I[0][1]+2.05, WALK), math.pi)
    f = Face((I[0][0], I[3][1]-.2, WALK), (I[0][0], I[0][1]+.2, WALK), (I[0][0], I[3][1]-.2, WALK+3), (I[0][0], I[0][1]+.2, WALK+3)); s = f.L*.80; q = f.at([s-.24, s+.24, s+.24, s-.24], [.62, .62, .98, .98], .10); m.quad('ashlar', *q, None, 1.05); m.beam('ashlar', f.at(s-.28, .56, .06), f.at(s+.28, .56, .06), .13, .09, .9, ends=True)          # the shelf stone: one block a finger proud, and room for something on it
    return m


NICHE = (AT[2][0]-2.0, AT[2][1]+1.0, WALK+.62)


def build(): return dict(TowerLegion=legion(), TowerWatch=watch(), TowerSignal=signal(), TowerBroken=broken(), TowerHive=mending.hive())
