"""The river side: terrace, turning stair, landing with its vault, river gate, quay, water steps, davit, boat shed with its slip, jetty."""
import math
import numpy as np
import shapely as sh
from shapely.geometry import box
from kit import *
from masons import *
from fittings import *
from bluff import HEAD, STEP, QUAYS
from lite import climber, collide, shade
import wares, green

TX = HEAD[0]+17*.0          # set by the stair


def slime(z0=QUAY, x=None):
    """Colour of quay stone: washed dark and green to the tide line, a pale salt edge above it."""
    def f(P):
        P = np.asarray(P, float); h = P[..., 2]; w = np.clip(1-(h-.15)/.75, 0, 1); k = 1.0+.12*noise(P)-.45*w; return k[..., None]*(1-w[..., None]*np.array([.22, .0, .42]))
    return f


def wetfloor(P):
    P = np.asarray(P, float); e = np.clip((P[..., 0]+193.6+6)/6, 0, 1); k = .92+.10*noise(P*1.7, 3)-.22*e; return k[..., None]*(1-e[..., None]*np.array([.10, .0, .20]))


def front(m, r):
    """The quay's face in the river: big blocks to the tide line, weed on them, timber fenders, iron rings, a drain mouth."""
    y0, y1, x = -32.4, -9.2, -193.6; f = Face((x+.12, y0, -2.6), (x+.12, y1, -2.6), (x, y0, QUAY-.12), (x, y1, QUAY-.12)); o = outline('round', 15.6, 3.02, .7, .72, 3); tint = slime()
    S = cuts(f.L, 2.9); H = [0, 2.3, 2.75, 3.25, f.H]
    for a, b in zip(S, S[1:]):
        for c, d in zip(H, H[1:]): panel(m, f, 'bond', [o], c, d, a, b, tint)
    opening(m, f, o, .7, 'ashlar', 'bond', col=.5, inner=.2, proud=.05); band(m, f, o, .18, .05, 'ashlar', (0, .1), skipbase=False)
    for i in range(len(o)): j = (i+1) % len(o); m.quad('ashlar', f.at(*o[i], 0), f.at(*o[i], .05), f.at(*o[j], .05), f.at(*o[j], 0), None, .55)          # the frame's inner edge, back to the wall
    q = lambda d, z, y: (x+d, y, z); L = cuts(y1-y0, 1.45)+y0
    for a, b in zip(L, L[1:]):          # coping stones, each its own height by a finger
        t = QUAY+r.uniform(-.004, .022); c = r.uniform(.8, 1.); e = .16+r.uniform(-.02, .02); a_, b_ = a+.008, b-.008; w = c*np.array([.86, .92, .74]); m.quad('ashlar', q(e, t, a_), q(e, t, b_), q(-.62, t, b_), q(-.62, t, a_), None, [w*.92, w*.92, np.full(3, c), np.full(3, c)]); m.quad('ashlar', q(e, QUAY-.26, a_), q(e, QUAY-.26, b_), q(e, t, b_), q(e, t, a_), None, w*.85); m.quad('ashlar', q(0, QUAY-.26, a_), q(0, QUAY-.26, b_), q(e, QUAY-.26, b_), q(e, QUAY-.26, a_), None, .4)
    for y in (-31.9, -25.7, -20.2, -11.6):          # fenders: whole trunks chained to the face, chewed by hulls
        trunk(m, (x+.32, y, -1.6), (x+.29, y, QUAY+.30), .165, .14, 1., 7, tide=.1); m.beam('metal', (x-.02, y-.22, QUAY-.45), (x+.46, y, QUAY-.45), .05, .09, .6); m.beam('metal', (x+.46, y, QUAY-.45), (x-.02, y+.22, QUAY-.45), .05, .09, .6)
    for y in (-27.6, -23.9, -9.9): ironwork.ring(m, (x+.06, y, .95), (1, 0, 0), .13, .022, IRON, sides=8)
    m.solid((x-.35, (y0+y1)/2, -.1), (.98, y1-y0, 2*QUAY+.1))


def watersteps(m, r):
    """Steps worn into the river: boats are met here at any height of the water."""
    x, y, w = -192.72, -13.4, 1.42; n = steps(m, (x, y), -math.pi/2, w, QUAY, -.70, .31, r); x1 = x+w/2; tint = slime()
    q = [(x1, y-n, -1.8), (x1, y, -1.8), (x1, y, QUAY), (x1, y-n, -.70)]; m.quad('bond', *q, None, tint(np.array(q))); q = [(x1, y, -1.8), (x-w/2, y, -1.8), (x-w/2, y, QUAY), (x1, y, QUAY)]; m.quad('bond', *q, None, tint(np.array(q))); q = [(x-w/2, y-n, -1.8), (x1, y-n, -1.8), (x1, y-n, -.70), (x-w/2, y-n, -.70)]; m.quad('bond', *q, None, .4)
    for i, t in enumerate(m.parts['ashlar'][-1:]): pass
    beam(m, (x1-.10, y+.1, QUAY-.2), (x1-.10, y+.1, QUAY+1.0), .12, .12, .8); beam(m, (x1-.10, y-n-.1, -1.2), (x1-.10, y-n-.1, .55), .12, .12, .55); craft.rope(m, craft.sag((x1-.10, y+.1, QUAY+.86), (x1-.10, y-n-.1, .40), .12, 6), .022, ROPE, sides=3, tail=False)


def terrace(m, r, height):
    """From the river door: a flagged terrace on the brow, the upper flight, the landing over its vault, the lower flight along the great wall."""
    old = lambda P: (.92+.10*noise(P*1.3, 5))[..., None]*np.array([1., .99, .92]); pave(m, box(-223.4, -24.6, HEAD[0], -19.4), Z-.02, 'ashlar', old); a = steps(m, HEAD, 0., 2.5, Z-.02, STEP, .345, r); tx = HEAD[0]+a
    pave(m, box(tx-.05, -24.6, -206.4, -20.2), STEP, 'ashlar', old); b = steps(m, (-208.4, -20.25), math.pi/2, 2.5, STEP, QUAY, .325, r); yb = -20.25+b
    # the great wall under the landing: a vault in it, a string course, piers capped with tile
    top = STEP+.85; f = Face((-206.26, -24.6, QUAY-.9), (-206.26, -20.2, QUAY-.9), (-206.4, -24.6, top), (-206.4, -20.2, top)); o = outline('round', 2.2, .9, 2.5, 2.75, 6); tint = weather(QUAY, top); skin(m, f, [o], tint, step=2.2, rows=(.9, 2.4, 3.9)); band(m, f, o, .42, .10, 'ashlar', (0, .13)); opening(m, f, o, 2.1, 'bond', 'rubble', col=.72, inner=.34, proud=.10)
    q = [(-206.4-2.1, -23.65, QUAY+.02), (-206.4+.1, -23.65, QUAY+.02), (-206.4+.1, -21.15, QUAY+.02), (-206.4-2.1, -21.15, QUAY+.02)]; m.quad('court', *q, None, [.45, .8, .8, .45])
    for z, e, t in ((QUAY+3.45, .12, .17),): v = [f.at(s, z-QUAY+.9+c, d) for s, c, d in ((0, 0, e), (f.L, 0, e), (f.L, t, e), (0, t, e))]; m.quad('ashlar', *v, None, .95); m.quad('ashlar', v[3], v[2], f.at(f.L, z-QUAY+.9+t), f.at(0, z-QUAY+.9+t), None, .95); m.quad('ashlar', f.at(0, z-QUAY+.9), f.at(f.L, z-QUAY+.9), v[1], v[0], None, .4)
    q = lambda d, z, y: (-206.4+d, y, z); m.quad('ashlar', q(.1, top, -24.6), q(.1, top, -20.2), q(-.42, top, -20.2), q(-.42, top, -24.6), None, .95); m.quad('ashlar', q(.1, top-.17, -24.6), q(.1, top-.17, -20.2), q(.1, top, -20.2), q(.1, top, -24.6), None, .9); m.quad('bond', q(-.42, STEP-.3, -20.2), q(-.42, STEP-.3, -24.6), q(-.42, top, -24.6), q(-.42, top, -20.2), None, .7)
    m.solid((-206.6, -22.4, (STEP+4.4+top)/2-1.5), (.42, 4.4, top-4.4)); [m.solid((-207.4, y, QUAY+1.5), (2.2, .95, 3.2)) for y in (-24.1, -20.7)]; m.solid((-208.6, -22.4, QUAY+1.4), (.3, 2.6, 3.))
    revet(m, [(-206.7, -20.2), (-206.7, yb)], QUAY, [STEP+.85, QUAY+.95], .42); revet(m, [(-210.1, -20.1), (-210.1, -13.25)], QUAY, [STEP+1.15, QUAY+3.3], 1.5)          # it stops at the gate, its cap under the gate's brackets
    revet(m, [(-210.2, -20.05), (tx+.2, -20.45), (HEAD[0], -20.45)], STEP, [STEP+1.2, STEP+1.2, Z+.75], .5); revet(m, [(HEAD[0], -23.55), (tx+.2, -23.55)], STEP, [Z+.75, STEP+1.0], .5); revet(m, [(tx+.2, -24.6), (-206.4, -24.6)], STEP-3, [STEP+.85]*2, .42)
    for p, q_ in (((HEAD[0], -24.6), (HEAD[0], -23.5)), ((HEAD[0], -20.5), (HEAD[0], -19.4)), ((HEAD[0], -19.4), (-223.2, -19.4)), ((-223.2, -24.6), (HEAD[0], -24.6))): revet(m, [p, q_], Z-2, [Z+.8]*2, .4)
    revet(m, [(-206.6, -32.4), (-206.6, -24.7)], QUAY, [QUAY+3.6, QUAY+3.0], 1.5); revet(m, [(-193.9, -32.6), (-200.4, -32.6), (-206.7, -32.6)], QUAY, [QUAY+.75, QUAY+1.9, QUAY+3.4], 1.4); revet(m, [(-210.8, -9.0), (-201.8, -9.0), (-193.9, -9.0)], QUAY, [QUAY+3.2, QUAY+1.9, QUAY+.55], 1.4); revet(m, [(-210.7, -13.4), (-210.7, -9.0)], QUAY, [QUAY+3.6, QUAY+3.2], 1.4)
    for x, y, h, w in ((-206.15, -24.75, STEP+1.15, 1.05), (-206.15, -20.15, STEP+1.15, 1.0), (-206.45, -28.7, QUAY+2.7, 1.1)):          # piers, each under a cap of tile
        q0 = square(x, y, w/2+.10); q1 = square(x, y, w/2-.02)
        for k in range(4):
            if k == 3: continue
            j = (k+1) % 4; g = Face((*q0[k], QUAY-.6), (*q0[j], QUAY-.6), (*q1[k], h), (*q1[j], h)); skin(m, g, [], weather(QUAY, h), 'bond', 9, (2.2,)); quoins(m, g, (0, 1), .5, g.H, r)
        cap(m, q1, h, .16, .5); m.solid((x, y, (h+QUAY)/2), (w+.1, w+.1, h-QUAY))
    return yb


def gatehouse(m, r):
    """The river gate: a squat arch over the stair's foot, its corner rebuilt in river stone, a watch room of reed shutters over it."""
    y0, y1, x0, x1 = -13.3, -10.9, -210.7, -206.1; H = 4.6; z = QUAY; w = (x1-x0)/2; tint = weather(z, None); top = z+H
    for i, (p, q) in enumerate((((x1, y1), (x0, y1)), ((x0, y0), (x1, y0)))):
        f = Face([*p, z-2], [*q, z-2], [*p, top], [*q, top]); o = outline('round', w, 2., 2., 2.7, 5); skin(m, f, [o], tint, step=2.4, rows=(2., 3.2)); band(m, f, o, .36, .1, 'ashlar', (0, .12)); quoins(m, f, (0, 1), 1.6, f.H, r)
        A = f.at(o[:, 0], o[:, 1]); d = np.array([0, y0-y1 if f.out[1] > 0 else y1-y0, 0])/2
        for i in range(1, len(o)): j = (i+1) % len(o); m.quad('bond', A[i], A[j], A[j]+d, A[i]+d, None, .6)
    f = Face((x1, y0, z-2), (x1, y1, z-2), (x1, y0, top), (x1, y1, top)); pt = np.array([(.0, 1.6), (1.5, 1.6), (1.2, 2.6), (1.45, 3.5), (.9, 4.3), (.45, 5.1), (0, 5.4)]); skin(m, f, [pt], tint, step=9, rows=(3.2,)); fill(m, f, pt, tint); quoins(m, f, (1,), 1.6, f.H, r)
    q = [[x0, y1, z-2], [x0, y0, z-2], [x0, y0, top], [x0, y1, top]]; m.quad('bond', *q, None, tint(np.array(q)))
    for x in (-1, 1): m.solid(((x0+x1)/2+x*(w+1.)/2, (y0+y1)/2, z+1.8), (w-1., y1-y0, H+.4))
    m.solid(((x0+x1)/2, (y0+y1)/2, z+(2.7+H)/2), (2., y1-y0, H-2.7)); s = np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]); s = inset(s, -.24); storey(m, s, top, top+2.1, r, 2, (1,), .7, 1.1); cap(m, s, top+2.1, .75, .66)
    for x in (-1., 1.): leaf(m, ((x0+x1)/2+x*.93, y1-.35, z), -math.pi/2, 1.0, 2.62, 1.75, seed=int(x)+4)          # both leaves stand open against the passage
    for s_, l in ((.30, .55), (.78, .42)):          # reed shutters propped out over the river
        F = Face((*s[1], top), (*s[2], top), (*s[1], top+2.1), (*s[2], top+2.1)); a, b = F.L*s_-.46, F.L*s_+.40; q = [F.at(a, 1.85-1.0, .12+l), F.at(b, 1.85-1.0, .12+l), F.at(b, 1.92, .10), F.at(a, 1.92, .10)]; tilted(m, q); beam(m, F.at(a+.1, .9, .1), F.at(a+.1, .92, .1+l), .05, .05, .8)


def tilted(m, q):
    """A mat on a tilted frame: both faces."""
    v0, v1 = REED.v('mat', .97), REED.v('mat', .03); L = np.linalg.norm(q[1]-q[0]); uv = [(0, v0), (L/2, v0), (L/2, v1), (0, v1)]; twoface(m, q, uv, 1., .8); [trunk(m, a, b, .025, .025, .9, 4) for a, b in ((q[0], q[1]), (q[3], q[2]))]


def davit(m):
    """The keepers' lift: a grown fork set in the quay, a long bent boom balanced over it, a stone for its counterweight and the net out over the water."""
    y, x = -10.9, -196.0; z = QUAY; m.box('ashlar', (x, y, z-.05), (1.05, 1.05, .32), .04, .9, .9, 'b'); craft.member(m, (x, y, z+.2), (x, y, z+2.75), .30, .30, TIMBER, 'beam0', taper=.86); bind(m, (x, y, z+.42), (0, 0, 1), .30, 4, .022)
    for g in (-1, 1): craft.bent(m, [(x, y+g*.06, z+2.45), (x, y+g*.20, z+2.85), (x, y+g*.23, z+3.35)], .13, .17, TIMBER, 'beam1', arris=0)
    craft.turns(m, (x, y, z+2.6), (0, 0, 1), .32, .36, 5, .022, ROPE); m.beam('metal', (x, y-.36, z+3.22), (x, y+.36, z+3.22), .05, .05, .6)
    path = [(x-3.1, y, z+2.45), (x-1.5, y, z+2.95), (x, y, z+3.22), (x+1.8, y, z+3.62), (x+3.3, y, z+3.78), (x+4.5, y, z+3.66)]; craft.bent(m, path, .20, .22, TIMBER, 'beam0', taper=.55, arris=0); b = np.array(path[-1]); c = np.array(path[0])
    wares.block(m, (c[0]+.12, y, z+.95), (.62, .5, .66), .1, .85, 5, .03); hoist.sling(m, c+[.12, 0, -.05], (c[0]+.12, y, z+1.28), (.62, .5, .66), .022, ROPE, 'rope', .1)
    bind(m, b-[.28, 0, -.02], (1, 0, -.1), .17, 3, .02); k = b-[.22, 0, .1]; e = np.array([k[0], y, z+1.75]); craft.rope(m, np.linspace(k, e, 4), .022, ROPE, sides=5); hoist.hook(m, e+[0, 0, .02], .07, .022, IRON, 'bar', axis=(0, 1, 0), sides=5)
    g = wares.crate(.74, .56, .46, None, 9); m.add(g, (k[0], y, z+.62), .35); [craft.rope(m, craft.sag(e-[0, 0, .12], (k[0]+.33*math.cos(a), y+.25*math.sin(a), z+1.08), .0, 2), .014, ROPE, sides=3, tail=False) for a in (.9, 2.5, 4.0, 5.6)]
    craft.rope(m, craft.sag((x-1.6, y, z+2.86), (x-2.1, y+.7, z+.1), .15, 5), .018, ROPE, sides=3, tail=False); m.solid((x, y, z+1.6), (.5, .5, 3.4)); m.solid((c[0]+.12, y, z+1.2), (.7, .6, .8))


SHED = (-204.0, -195.0, -31.5, -26.5)
def shed(m, r):
    """The watch boat's shed, open to the river: Legion stub walls, river poles bent over in hoops, upright reed, a deep reed roof laid in courses, a windlass and a slip."""
    x0, x1, y0, y1 = SHED; z = QUAY; X = np.linspace(x0, x1, 4); ym = (y0+y1)/2; W = (y1-y0)/2; rise = 2.7; sec = lambda d: rise*math.sin(min(max(d-.62, -.62)/W, 1)*math.pi/2) if d > .62 else (d-.62)*1.45; arch = lambda y: z+2.35+rise*math.sin(max(0, 1-abs(y-ym)/W)*math.pi/2)
    for a, b in (((x0, y1), (x0, y0)), ((x0, y0), (X[2], y0)), ((X[1]-.2, y1), (x0, y1))):          # stub walls of the store that stood here
        a, b = np.array(a), np.array(b); u = (b-a)/np.hypot(*(b-a)); n = np.array([u[1], -u[0]]); L = np.hypot(*(b-a)); K = cuts(L, 1.6); H = [.72+r.uniform(-.14, .14) for _ in K]
        for i in range(len(K)-1):
            p, q = a+u*K[i], a+u*K[i+1]
            for d, g in ((.2, 1), (-.2, -1)): v = [[*(p+n*d), z-.1], [*(q+n*d), z-.1], [*(q+n*d*.9), z+H[i+1]], [*(p+n*d*.9), z+H[i]]]; m.quad('rubble', *(v if g > 0 else v[::-1]), None, [[.6, .66, .46], [.6, .66, .46], [.95]*3, [.95]*3] if g > 0 else [[.9]*3, [.9]*3, [.55]*3, [.55]*3])
            m.quad('rubble', [*(p+n*.18), z+H[i]], [*(q+n*.18), z+H[i+1]], [*(q-n*.18), z+H[i+1]], [*(p-n*.18), z+H[i]], None, .95)
        for e, g in ((a, -1), (b, 1)): v = [[*(e+n*.2), z-.1], [*(e-n*.2), z-.1], [*(e-n*.18), z+.7], [*(e+n*.18), z+.7]]; m.quad('rubble', *(v if g > 0 else v[::-1]), None, .75)
        m.solid([*(a+b)/2, z+.35], (L, .42, .75), math.atan2(u[1], u[0]))
    for i, x in enumerate(X):
        for y in (y0, y1): m.box('ashlar', (x, y, z-.1), (.46, .46, .30), .1*i, .8, .85, 'b'); trunk(m, (x, y, z+.18), (x+.03, y, z+2.45), .14, .12, .85, 7); m.solid((x, y, z+1.4), (.3, .3, 3.)); bind(m, (x, y, z+2.22), (0, 0, 1), .30, 5, .02)
        Y = np.linspace(y0, y1, 9); H = [np.array([x, y, arch(y)-.17]) for y in Y]; [trunk(m, p, q, .062, .062, .8, 5, cap=False) for p, q in zip(H, H[1:])]          # the hoop: two poles bent in and lashed at the crown
        bind(m, H[4], (0, 1, 0), .15, 5, .02); trunk(m, (x, y0-.35, z+2.42), (x, y1+.35, z+2.42), .085, .08, .85)
    for y in (y0, y1): trunk(m, (x0-.5, y, z+2.28), (x1+.6, y, z+2.28), .08, .075, .85)
    for y in (ym-1.55, ym+1.55): trunk(m, (x0-.3, y, arch(y)-.10), (x1+.5, y, arch(y)-.10), .045, .04, .75, 5)
    q = np.array([(x0-.1, y0), (x1+.45, y0), (x1+.45, y1), (x0-.1, y1)]); thatched(m, q, z+2.35, sec, .62, (1, 3), .90, .98, .18, seed=3, gable_over=.5, fine=True)
    for x, g in ((x0-.02, -1), (x1+.18, 1)):          # an apron of reed under each end of the roof; the river's is cut high for the mast
        N = 12; Y = np.linspace(y0+.12, y1-.12, N+1); lo = lambda y: z+2.45+(.95*math.cos((y-ym)/W*1.45) if g > 0 else 0)
        for i in range(N):
            a, b = Y[i], Y[i+1]; za, zb = lo(a)-r.uniform(0, .12), lo(b)-r.uniform(0, .12); P = [(x, a, za), (x, b, zb), (x, b, arch(b)-.02), (x, a, arch(a)-.02)]; f = r.uniform(0, 1); c = r.uniform(.8, 1.05); v0, v1 = REED.v('reed', .03), REED.v('reed', .97)
            uv = [(f, v0), (f, v1), (f+(P[2][2]-zb)/2, v1), (f+(P[3][2]-za)/2, v0)]; k_ = (0, 1, 2, 3) if g > 0 else (2, 1, 0, 3); twoface(m, [np.array(P[k]) for k in k_], [uv[k] for k in k_], c, .55)
    canes(m, (x0, y1), (x0, y0), z+.7, 1.72, seed=1, ragged=.02); canes(m, (x0, y0), (X[1], y0), z+.7, 1.50, seed=2, ragged=.03); canes(m, (X[1], y0), (X[2], y0), z+.7, .85, 1.0, seed=3, ties=(.2, .8)); canes(m, (X[1], y1), (x0, y1), z+.7, 1.1, 1.5, seed=4)
    for x in np.arange(-201.6, -195, 1.45): trunk(m, (x, ym-1.15, z+.08), (x+.08, ym+1.15, z+.08), .085, .08, .85)
    lie = lambda x: z+.10 if x < -193.5 else z+.10-(z+1.05)*(x+193.5)/5.1
    for y in (ym-.75, ym+.75): beam(m, (-195.3, y, lie(-195.3)), (-193.3, y, lie(-193.5)), .24, .20, .75); beam(m, (-193.62, y, lie(-193.5)+.02), (-188.4, y, -.95), .24, .20, .75); m.beam('metal', (-193.9, y-.13, z+.21), (-193.0, y-.13, z+.10), .05, .02, .7); m.beam('metal', (-193.9, y+.13, z+.21), (-193.0, y+.13, z+.10), .05, .02, .7)
    for x in np.arange(-194.6, -189., .86): h = lie(x); w = np.clip((h+.1)/1., .32, .85); trunk(m, (x, ym-1.1, h+.14), (x, ym+1.1, h+.14), .08, .075, w)
    for t in (.42, .78): x = -195.3+6.9*t; h = lie(x)-.10; [trunk(m, (x, ym+g*.95, -2.4), (x, ym+g*.95, h+.1), .11, .10, .9, tide=0.) for g in (-1, 1)]; beam(m, (x, ym-1.2, h-.02), (x, ym+1.2, h-.02), .14, .16, .5)
    # the windlass at the back that hauls her up
    # what the boat hand has out: a sawhorse with a plank half shaped, spare oars, tar on its three stones, shavings
    hx, hy = -198.4, y1+.95
    for d in (-.55, .55):
        for g in (-1, 1): trunk(m, (hx+d+g*.10, hy-g*.28, z), (hx+d-g*.05, hy+g*.05, z+.66), .035, .03, .9, 5)
        trunk(m, (hx+d, hy-.24, z+.60), (hx+d, hy+.24, z+.60), .04, .04, .85, 5)
    boards(m, (hx-1.15, hy-.14, 0), (1, 0), (0, 1), 2.4, .26, z+.68, .26, .045, 1.15, 14); m.solid((hx-.0+.05, hy-.01, z+.36), (2.4, .28, .72)); [m.solid((hx+d, hy, z+.31), (.12, .5, .62)) for d in (-.55, .55)]; m.beam('metal', (hx+.3, hy-.05, z+.70), (hx+.52, hy+.02, z+.71), .06, .03, 1.1); trunk(m, (hx+.40, hy-.02, z+.71), (hx+.36, hy-.02, z+.92), .016, .016, 1.1, 5)
    for i, q in enumerate(((.10, 0), (.02, .28))): A, B = np.array([X[1]+.30+q[1], y1+.05, z+2.55]), np.array([X[1]+.42+q[1]*1.4, y1+.72, z+.02]); trunk(m, A, B, .028, .034, 1.05, 5, cap=False); u_ = (B-A)/np.linalg.norm(B-A); m.beam('spar', B-u_*.02, B-u_*.72, .16, .028, 1.05)
    tx, ty = -200.7, y1+1.15; [m.box('ashlar', (tx+.2*math.cos(a), ty+.2*math.sin(a), z), (.18, .16, .13), a, .5, .85, 'b') for a in (0, 2.1, 4.2)]; m.lathe('metal', (tx, ty, z+.13), [(.10, 0), (.22, .08), (.25, .22), (.21, .33), (.23, .36), (.19, .35), (.18, .27), (0, .27)], 10, [.5, .55, .6, .6, .7, .3, .10, .08]); trunk(m, (tx+.05, ty, z+.36), (tx+.24, ty+.12, z+.86), .014, .014, 1., 5); m.solid((tx, ty, z+.25), (.5, .5, .5))
    for i in range(16): a = r.uniform(0, 6.3); c = np.array([hx+r.normal(0, .55), hy+r.normal(0, .32), z+.012]); e_, f_ = np.array([math.cos(a), math.sin(a), 0])*.09, np.array([-math.sin(a), math.cos(a), .12])*.035; m.quad('spar', c-e_-f_, c+e_-f_, c+e_+f_, c-e_+f_, [(0, .02), (.09, .02), (.09, .05), (0, .05)], 1.6)
    a, b = np.array([x0+.9, ym-.85, z+.78]), np.array([x0+.9, ym+.85, z+.78]); hoist.drum(m, a, b, .12, TIMBER, 'beam0', (REED, 'rope'), 6, .02, sides=8)
    for y in (ym-1., ym+1.): beam(m, (x0+.9, y, z-.05), (x0+.9, y, z+1.15), .16, .22, .95); beam(m, (x0+.9, y, z+.55), (x0+.25, y, z+.05), .1, .12, .8)
    for t in (.3, 1.87): trunk(m, (x0+.9+.5*math.cos(t), ym+1.16, z+.78+.5*math.sin(t)), (x0+.9-.5*math.cos(t), ym+1.16, z+.78-.5*math.sin(t)), .03, .03, 1., 5)
    craft.rope(m, craft.sag((x0+1.02, ym, z+.84), (-201.7, ym, z+.62), .06, 4), .02, ROPE, sides=3, tail=False); m.solid((x0+.9, ym, z+.45), (.28, 2., .9)); [m.solid((x0+.9, y, z+.57), (.18, .24, 1.16)) for y in (ym-1., ym+1.)]          # the boat on the slip has a solid of her own


def skiff(L=5.2, B=1.38, D=.56):
    """The keepers' own boat: four lapped planks a side on grown ribs, a rail with a rope to it, two seats, bottom boards."""
    m = Mesh(); N = 11; S = np.linspace(-1, 1, N); w = lambda s: B/2*(1-abs(s)**2.4)**.75; top = lambda s: D*(.60+.52*s*s); low = lambda s: -.12+.42*D*abs(s)**3.2; K = 4; g = np.random.default_rng(3)
    def at(s, t, q, off=0.): c = t**.62; return np.array([s*(L/2-.16*(1-t)*abs(s)), q*(w(s)*(.16+.84*c)+off*(1 if w(s) > .02 else 0)), low(s)+(top(s)-low(s))*t**1.35])
    for q in (-1, 1):
        for k in range(K):
            t0, t1 = k/K, (k+1)/K; row = ('board0', 'board2', 'board1', 'board3')[k]; va, vb = SPAR.v(row, .08), SPAR.v(row, .92); u0 = g.uniform(0, 1); c0 = g.uniform(.82, 1.05)*(.72+.10*k)
            for a, b in zip(S, S[1:]):
                P = [at(a, t0, q, .030), at(b, t0, q, .030), at(b, t1, q, .008), at(a, t1, q, .008)]; o = np.array([0, q, -.35*(1-t0)]); uv = [(u0+a*L/4, va), (u0+b*L/4, va), (u0+b*L/4, vb), (u0+a*L/4, vb)]; f = np.cross(P[1]-P[0], P[3]-P[0])@o > 0; m.quad('spar', *(P if f else P[::-1]), uv if f else uv[::-1], c0)
                lo = [at(a, t0, q, 0.), at(b, t0, q, 0.), P[1], P[0]]; m.quad('spar', *(lo[::-1] if f else lo), [(0, va), (.2, va), (.2, va+.01), (0, va+.01)], .30)
                I = [at(a, t0, q, -.012), at(b, t0, q, -.012), at(b, t1, q, -.016), at(a, t1, q, -.016)]; m.quad('spar', *(I[::-1] if f else I), uv[::-1] if f else uv, c0*.72)
        for a, b in zip(S, S[1:]): m.beam('spar', at(a, 1., q)+[0, 0, .012], at(b, 1., q)+[0, 0, .012], .085, .055, 1.08)
        for s in S[2:-2:1]: R = [at(s, t, q, -.03) for t in (0, .22, .5, .78, .99)]; [m.beam('spar', a, b, .05, .05, .9) for a, b in zip(R, R[1:])]
    for g_ in (-1, 1): m.beam('spar', at(g_, 0, 1)*[1, 0, 1]+[0, 0, -.06], at(g_, 1., 1)*[1, 0, 1]+[g_*.02, 0, .12], .08, .10, .9, ends=True)
    m.beam('spar', (-L/2*.86, 0, low(.86)-.05), (0, 0, low(0)-.05), .07, .09, .75); m.beam('spar', (0, 0, low(0)-.05), (L/2*.86, 0, low(.86)-.05), .07, .09, .75)
    boards(m, (-1.5, -.30, 0), (1, 0), (0, 1), 3.0, .60, .10, .2, .03, .8, 6)
    for x in (-1.15, .35, 1.45): ww = w(x*2/L)*1.86; boards(m, (x-.13, -ww/2, 0), (0, 1), (-1, 0), ww, .26, .34, .26, .04, .98, int(x*10)+20) if False else m.box('spar', (x, 0, .32), (.25, ww, .04), 0, 1.0)
    T = np.concatenate([v[0] for v in m.merged().values()]); [m.hull(h) for h in collide.follow(T, 0., pitch=.1, skin=.09, least=.3, below=.10, most=32)]; [trunk(m, (-1.6, y, .40), (1.7, y*.7, .43), .025, .022, 1.05, 5) for y in (-.22, .24)]; return m          # solid as she is built, bottom, seats and sides: a foot stands in her and not over her


def jetty(m, a, yaw, L, w, z=QUAY, foot=-3.2, seed=0):
    """Split boards pegged across three poles, on bents of river trunks tied with rope: every board its own, the odd one new; outer trunks stand up for the lines."""
    u = np.array([math.cos(yaw), math.sin(yaw)]); v = np.array([-u[1], u[0]]); a = np.array(a, float); P = lambda s, t, h: np.array([*(a+u*s+v*t), h]); boards(m, P(0, -w/2, 0), v, -u if False else u, w, L, z, .31, .07, .95, seed, over=.10) if u[0]*v[1]-u[1]*v[0] < 0 else boards(m, P(0, w/2, 0), -v, u, w, L, z, .31, .07, .95, seed, over=.10)
    for t in (-w*.36, 0, w*.36): trunk(m, P(0, t, z-.155), P(L-.05, t, z-.155), .085, .08, .7)
    N = max(1, round(L/3.1))
    for i in range(1, N+1):
        s = L*i/N-.25
        for g in (-1, 1):
            up = (i+g) % 2 or i == N; h = z+(1.0 if up else .06); trunk(m, P(s+.05*g, g*(w/2+.16), foot), P(s, g*(w/2+.14), h), .165, .135, .95, 7, tide=0.); m.solid(P(s, g*(w/2+.14), (foot+h)/2), (.28, .28, h-foot)); bind(m, P(s, g*(w/2+.15), z-.34), (0, 0, 1), .33, 5, .024)
        trunk(m, P(s+.16, -w/2-.42, z-.30), P(s+.16, w/2+.42, z-.30), .09, .085, .75); trunk(m, P(s-.14, -w/2-.05, -.45), P(s-.14, w/2+.05, z-.45), .06, .055, .7, 5, cap=False)
    m.solid(P(L/2, 0, z-.15), (L, w, .3), yaw)


def build(height):
    """({piece: mesh}, refs that stand on it)."""
    r = np.random.default_rng(23); m = Mesh(); yb = terrace(m, r, height); front(m, r); watersteps(m, r); G = Mesh(); gatehouse(G, r); pave(m, QUAYS, QUAY, 'court', wetfloor, 2.9); K, B, J = Mesh(), Mesh(), Mesh(); shed(B, r); davit(K); jetty(J, (-193.45, -22.), 0., 15.2, 2.2, seed=1); jetty(J, (-179.5, -22.9), -math.pi/2, 4.4, 2.6, seed=2)
    for y in (-28.9, -24.6, -17.9): m.lathe('ashlar', (-194.35, y, QUAY), [(.24, 0), (.19, .30), (.25, .40), (.26, .54), (.06, .64)], 7, .8); m.solid((-194.35, y, QUAY+.3), (.42, .42, .6)); 
    bind(K, (-194.35, -17.9, QUAY+.22), (0, 0, 1), .42, 3, .022); craft.rope(K, craft.sag((-194.2, -17.8, QUAY+.2), (-184.2, -19.7, .72), .9, 9), .02, ROPE, sides=3, tail=False)
    W = wares; goods(K, [(W.barrel(seed=1), -207.9, -23.1, .3), (W.barrel(seed=2), -207.6, -22.35, 1.), (W.crate(.8, .6, .5, None, 3), -207.95, -21.55, .1),          # in the vault
                         (W.crate(.72, .52, .46, None, 5), -205.25, -26.05, .3),
                         (W.crate(1., .7, .6, None, 6), -197.2, -13.3, .12), (W.barrel(seed=4), -198.3, -13.0, 0.), (W.bale(1), -200.6, -10.3, .1), (W.crate(1., .62, .46, None, 8), -199.6, -10.2, .05), (W.netting(1), -196.2, -16.4, 1.55),
                         (W.basket('salt'), -201.4, -11.6, 0.)], QUAY)
    goods(K, [(W.basket(None), -179.0, -25.9, 0.)], QUAY); LOOK = climber.Look(cells=skins.LEAVES, leaf='leaf', stem='spar', flower=.05, size=1.24, full=.60, fine=False)
    for a, b, za, zb, s0, s1, d, seed in (((-206.6, -32.4), (-206.6, -24.7), QUAY+3.6, QUAY+3.0, 4.0, 6.7, 1.9, 3), ((-210.8, -9.), (-193.9, -9.), QUAY+3.2, QUAY+.55, 2.2, 6.0, 1.3, 9)):
        if s1 > s0: climber.spill(K, Face((*a, QUAY-1), (*b, QUAY-1), (*a, za+.16), (*b, zb+.16)), s0, s1, LOOK, drop=d, holes=[], over=.1, seed=seed)
    refs = [('Skiff', (-181.6, -19.6, -.02), .06, 1.15), ('Skiff', (-199.4, -29.0, QUAY+.30), .02, 1.05), ('LampPost', (-194.95, -20.6, QUAY), 1.571, 1.), ('Brazier', (-205.3, -15.4, QUAY), 0., 1.), ('Brazier', (-218.4, -20.2, Z-.02), 0., 1.)]
    return dict(Quay=m, RiverGate=G, BoatShed=B, Jetty=J, Davit=K), refs
