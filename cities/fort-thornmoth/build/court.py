"""The court: paved by the Legion, mended with river cobble and mud brick, a drill square worn into it; the smith's shelter, the shrine in its niche, the trough and the drain."""
import math, skins
import numpy as np
import shapely as sh
from shapely.geometry import box
from kit import *
from masons import *
from fittings import *
from ranges import LOTS

DRILL = (-250., -39.5, -240., -30.5); SHRINE = (-245., -18.6); SMITH = (-245., -50.6); TROUGH = (-233.6, -27.2)
SPOTS = dict(workbench=(-245.18, -50.55), grindstone=(-244.6, -47.6), shrine=(-245., -19.6))


def floor(m):
    worn = [(-256, -34.6, 6, 2.2), (-233, -35, 7, 2.2), (-245, -26.5, 7, 1.6), (-240, -43.6, 7, 1.6)]
    def tint(V):
        x, y = V[..., 0], V[..., 1]; dx = np.maximum(np.maximum(DRILL[0]-x, x-DRILL[2]), 0); dy = np.maximum(np.maximum(DRILL[1]-y, y-DRILL[3]), 0); k = np.clip(1-np.hypot(dx, dy)/2., 0, 1)
        for a, b, p, q in worn: k = np.maximum(k, .7*np.clip(1.3-np.hypot((x-a)/p, (y-b)/q), 0, 1))
        wall = np.clip(np.minimum.reduce([x-X0-T, X1-T-x, y-Y0-T, Y1-T-y])/2.4, 0, 1); c = (.60+.32*wall)*(1+.05*noise(V)); return c[..., None]*(np.array([1.10, .95, .66])*(1-k[..., None])+np.array([1.42, 1.20, .88])*k[..., None])
    pave(m, box(X0+T-.05, Y0+T-.05, X1-T+.05, Y1-T+.05), Z+.02, 'court', tint, 2.1)


def ways(m):
    """Long flags for the wheels from gate to gate, a kerb of old coping round the drill square, and holes filled with what the river gives."""
    r = np.random.default_rng(15)
    for y in (-35.74, -34.26):
        x = X0+T+.02
        while x < X1-T-.3: l = min(r.uniform(.8, 1.7), X1-T-x); m.box('ashlar', (x+l/2, y+r.uniform(-.03, .03), Z-.05), (l-.025, r.uniform(.54, .66), .078+r.uniform(0, .006)), r.uniform(-.012, .012), np.array([1.04, .96, .78])*r.uniform(.72, 1.), .98, 'b'); x += l
    x0, y0, x1, y1 = DRILL
    for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        a, b = np.array(a), np.array(b); L = np.hypot(*(b-a)); u = (b-a)/L; s = .3
        while s < L-.3:
            l = min(r.uniform(.6, 1.25), L-.3-s); c = a+u*(s+l/2); s += l
            if abs(c[1]+35) < 1.35 or r.random() < .09: continue
            m.box('ashlar', (*c, Z-.05), (l-.03, .34, .080+r.uniform(0, .010)), math.atan2(u[1], u[0])+r.uniform(-.03, .03), np.array([1., .94, .8])*r.uniform(.72, 1.02), .95, 'b')
    for x, y, R in ((-256.6, -39.8, 1.5), (-235.4, -31.2, 1.2), (-252.2, -27.2, 1.35), (-232.6, -38.6, 1.1), (-247.2, -43.4, 1.25), (-259.8, -32.0, 1.)):
        A = np.linspace(0, math.tau, 11)[:-1]; q = np.array([(x+R*r.uniform(.72, 1.15)*math.cos(t), y+.72*R*r.uniform(.72, 1.15)*math.sin(t)) for t in A]); m.poly('rubble', np.column_stack((q, np.full(10, Z+.034))), q/1.9, np.array([1.02, .90, .70])*r.uniform(.86, 1.))
        for a, b in zip(q, np.roll(q, -1, 0)):
            if r.random() < .55: c = (a+b)/2; m.box('ashlar', (*c, Z-.05), (np.hypot(*(b-a))*.9, .2, .082), math.atan2(*(b-a)[::-1]), np.array([1., .93, .78])*r.uniform(.7, 1.), .95, 'b')


def drain(m):
    """A gutter cut in the setts from the trough to the south wall, a grate over its fall."""
    P0, P1 = np.array([-232.6, -28.4]), np.array([-229.4, -45.2]); r = np.random.default_rng(6); u = (P1-P0)/np.hypot(*(P1-P0)); n = np.array([u[1], -u[0]]); L = np.hypot(*(P1-P0)); S = cuts(L, .85)
    for a, b in zip(S, S[1:]):
        for g in (-1, 1): c = P0+u*(a+b)/2+n*g*.24; m.box('ashlar', [*c, Z-.05], (b-a-.03, .24, .080+r.uniform(0, .008)), math.atan2(u[1], u[0])+r.uniform(-.02, .02), r.uniform(.7, .95), 1., 'b')
    q = [[*(P0-n*.12), Z+.025], [*(P1-n*.12), Z+.025], [*(P1+n*.12), Z+.025], [*(P0+n*.12), Z+.025]]; q = q[::-1] if turn2(np.subtract(q[1], q[0]), np.subtract(q[3], q[0])) < 0 else q; m.quad('ashlar', *q, None, [.26, .30, .22]); c = P1+u*.35; m.box('ashlar', [*c, Z-.05], (.9, .9, .09), math.atan2(u[1], u[0]), .75, .9, 'b'); [m.beam('metal', [*(c+n*x-u*.33), Z+.075], [*(c+n*x+u*.33), Z+.075], .03, .03, .6) for x in np.linspace(-.3, .3, 7)]


def shrine(m):
    """The Legion's household shrine: a tile-coursed niche with a gable stone, an empty shelf where the game's own shrine stands, and reeds laid before it."""
    x, y = SHRINE; r = np.random.default_rng(8); w, d, h = 2.2, .95, 2.75; y1 = Y1-T; f = Face((x-w/2, y1-d, Z), (x+w/2, y1-d, Z), (x-w/2, y1-d, Z+h), (x+w/2, y1-d, Z+h)); o = outline('round', w/2, .72, 1.3, 1.68, 5); opening(m, f, o, .72, 'ashlar', back=False); I = f.at(o[:, 0], o[:, 1], -.72); m.poly('bond', I, None, .62); band(m, f, o, .22, .06, 'ashlar', (0, .11), skipbase=False); panel(m, f, 'bond', [o], tint=weather(Z, Z+h))
    for s, yy in ((x-w/2, -1), (x+w/2, 1)): q = [[s, y1-d, Z], [s, y1, Z], [s, y1, Z+h], [s, y1-d, Z+h]]; q = q if yy > 0 else q[::-1]; m.quad('bond', *q, None, weather(Z, None)(np.array(q))); 
    quoins(m, f, (0, 1), 0, h, r); m.box('ashlar', (x, y1-d/2-.08, Z+h), (w+.3, d+.2, .16), 0, .9, .9, ''); A, B, C_ = (x-w/2-.1, y1-d-.1, Z+h+.16), (x+w/2+.1, y1-d-.1, Z+h+.16), (x, y1-d-.1, Z+h+.95); m.tris('ashlar', [A, B, C_], [(0, 0), (.8, 0), (.4, .27)], .85)
    for a, b in ((B, C_), (C_, A)): m.quad('tile', a, (a[0], y1+.05, a[2]), (b[0], y1+.05, b[2]), b, None, .9)
    m.box('ashlar', (x, y1-d-.55, Z-.1), (2.9, 1.1, .26), 0, .85, .9, 'b'); m.solid((x, y1-d/2, Z+h/2), (w, d, h)); m.solid((x, y1-d-.55, Z+.03), (2.9, 1.1, .26))
    for g in (-1, 1): m.box('ashlar', (x+g*1.7, y1-1.3, Z-.05), (.46, .46, .72), .1*g, .85, .85, 'b'); m.solid((x+g*1.7, y1-1.3, Z+.3), (.5, .5, .75))


def smith(m):
    """Between the bond house and the arms store: a tiled roof on river poles where the garrison's armour is mended."""
    x0, x1 = -246.75, -243.25; a = np.array([x0, Y0+T]); leanto(m, a, np.array([1., 0]), np.array([0, 1.]), .1, x1-x0-.1, 5.0, Z, 4.1, 2.75, 'tile', 3, verge=0.); canes(m, (x0+.25, -52.6), (x0+.25, -49.4), Z, 1.9, seed=8); beam(m, (x0+.6, -53.05, Z+1.55), (x1-.6, -53.05, Z+1.55), .1, .14, .85); [m.lathe('metal', (x, -52.97, Z+1.42), [(.02, 0), (.02, .1)], 4, .7) for x in np.linspace(x0+.9, x1-.9, 5)]
    import wares; y = -52.55; boards(m, (x0+.35, y-.36, 0), (1, 0), (0, 1), 1.75, .72, Z+.86, .24, .09, .95, 6); [beam(m, (x0+.35+a, y+b, Z), (x0+.35+a, y+b, Z+.78), .13, .13, .8) for a in (.12, 1.63) for b in (-.24, .24)]; boards(m, (x0+.42, y-.28, 0), (1, 0), (0, 1), 1.6, .56, Z+.26, .28, .05, .7, 8); m.solid((x0+1.22, y, Z+.45), (1.75, .72, .9))          # the mender's own bench, its shelf, what hangs over it
    m.add(wares.basket('salt', .22, .26), (x0+.8, y, Z+.28)); m.add(wares.coil(.2, 3), (x0+1.6, y, Z+.28)); [m.beam('metal', (x0+.6+i*.22, y-.1, Z+.90), (x0+.66+i*.22, y+.22-.05*i, Z+.90), .035, .03, .75) for i in range(4)]
    for i, x in enumerate(np.linspace(x0+.55, x0+1.95, 5)):          # tongs, hammers, a half-drawn blade
        if i in (0, 3): [m.beam('metal', (x+g*.03, -52.93, Z+1.42), (x-g*.035, -52.93, Z+.98), .022, .018, .8) for g in (-1, 1)]
        elif i in (1, 4): trunk(m, (x, -52.93, Z+1.0), (x, -52.93, Z+1.44), .018, .016, 1.1, 5); m.box('metal', (x, -52.93, Z+1.38), (.17, .06, .07), 0, .8, .96)
        else: m.beam('metal', (x, -52.93, Z+1.46), (x, -52.94, Z+.95), .05, .014, 1.5)
    forge(m, x1-.86, -52.60)
    m.box('bond', (x1-.86, -53.12, Z+.02), (1.9, .03, 3.6), 0, .16, .7, 'b'); m.box('spar', (x0+1.25, -53.13, Z+.98), (1.7, .04, .62), 0, .55)          # soot up the wall; a board behind the tools
    for i in range(4): m.beam('metal', (x0+.55+i*.17, -52.42, Z+.915), (x0+.62+i*.14, -52.75, Z+.915), .05, .022, (.62, .70, .86))          # blanks waiting to be drawn out
    m.box('metal', (x0+1.62, -52.5, Z+.90), (.20, .20, .19), .3, (.52, .58, .70), .62, 'b')          # a helmet's bowl, turned over
    for i in range(2): c = np.array([x0+.36, -50.35-1.0*i, Z+1.35]); [m.poly('reed', [c+[.02+.03*(1-k), R*math.cos(t), R*math.sin(t)] for t in np.arange(12)*math.tau/12], [(.5+.4*math.cos(t), REED.v('mat', .5+.42*math.sin(t))) for t in np.arange(12)*math.tau/12], k*.95) for k, R in ((.8, .38), (1.1, .22))]; m.lathe('metal', c+[.05, 0, -.05], [(.085, 0), (.085, .1)], 8, .8) if False else None          # reed shields drying


FORGE = (-244.11, -52.60, Z+.90)          # its coals: a fire row stands here


V_ = lambda *v: np.array(v, float)


def forge(m, x, y):
    """A small hearth of old tile and river stone against the wall: a bed of coals, a hood on an iron strap, its flue through the roof; bellows, an anvil on a stump, a slack tub."""
    w, d, h = 1.26, .95, .80; tn = lambda V: np.clip(.95-.5*np.clip((np.asarray(V)[..., 2:]-Z-.5)/.4, 0, 1), .3, 1)*np.array([1., .95, .88])
    for a, b, l, t in ((0, -d/2+.10, w, .20), (0, d/2-.10, w, .20), (-w/2+.10, 0, .20, d-.4), (w/2-.10, 0, .20, d-.4)): m.box('rubble', (x+a, y+b, Z-.05), (l, t, h+.05), 0, .72, 1., 'b'); m.box('ashlar', (x+a, y+b, Z+h), (l+.04, t+.04, .10), 0, .26, .96, 'b')
    G = np.array([[[x+u*(w/2-.18), y+v*(d/2-.18), Z+h+.07+.10*(1-u*u)*(1-v*v)+.022*math.sin(9*u+7*v)] for u in np.linspace(-1, 1, 5)] for v in np.linspace(-1, 1, 5)]); m.grid('rock', G, G[..., :2]*1.3, .07); gc = np.random.default_rng(9)
    for i in range(26):          # lumps of charcoal, and the glow between them
        a, q = gc.uniform(0, math.tau), gc.uniform(.02, .42)**1.; cx, cy = x+q*1.1*math.cos(a), y+q*.75*math.sin(a); s = gc.uniform(.05, .11); m.box('rock', (cx, cy, Z+h+.09+.07*(1-q/.45)), (s, s*.8, s*.7), a, .05, .7, 'b')
        if i % 2: e = V_(cx+.05, cy+.03, Z+h+.155+.05*(1-q/.45)); m.quad('rock', e+[-.05, -.04, 0], e+[.05, -.04, 0], e+[.05, .04, 0], e+[-.05, .04, 0], [(.3, .3), (.32, .3), (.32, .32), (.3, .32)], [2.6, .85, .22])
    q0 = [(x-w/2-.02, y-d/2-.02), (x+w/2+.02, y-d/2-.02), (x+w/2+.02, y+d/2-.1), (x-w/2-.02, y+d/2-.1)]; q1 = [(x-.24, y-.42), (x+.24, y-.42), (x+.24, y+.02), (x-.24, y+.02)]; z0, z1 = Z+1.62, Z+2.42
    for k in range(4): j = (k+1) % 4; m.quad('bond', (*q0[k], z0), (*q0[j], z0), (*q1[j], z1), (*q1[k], z1), None, [.62, .62, .45, .45]); m.quad('bond', (*q0[j], z0+.02), (*q0[k], z0+.02), (*q1[k], z1), (*q1[j], z1), None, .16); m.beam('metal', (*q0[k], z0), (*q0[j], z0), .05, .07, .7)
    m.box('bond', (x, y-.20, z1-.02), (.50, .46, 2.55), 0, .8, .97, 'b'); m.box('ashlar', (x, y-.20, z1+2.45), (.68, .64, .12), 0, .7, .94)
    for g in (-1, 1): beam(m, (x+g*(w/2-.02), y+d/2-.14, Z+h+.05), (x+g*(w/2-.02), y+d/2-.14, z0), .07, .07, .5)
    m.solid((x, y, Z+h/2), (w, d, h+.1)); m.solid((x, y-.2, Z+2.6), (w*.8, d*.6, 1.9)); m.solid((x, y-.2, Z+4.), (.5, .46, 2.))
    bx, by = x-.98, y+.30; P = lambda s, t, z: np.array([bx+s*.56, by+t*.20, Z+.66+z])          # bellows on a trestle, the nozzle in the bed
    for z, k in ((0, .85), (.24, 1.)): m.poly('spar', [P(.5, -.12, z*.35), P(.5, .12, z*.35), P(-.1, 1, z), P(-.5, .7, z), P(-.62, 0, z), P(-.5, -.7, z), P(-.1, -1, z)][::1 if z else -1], [(0, .1), (0, .12), (.2, .2), (.3, .18), (.35, .11), (.3, .04), (.2, .02)][::1 if z else -1], k)
    R_ = [P(.5, .12, 0), P(-.1, 1, 0), P(-.5, .7, 0), P(-.62, 0, 0), P(-.5, -.7, 0), P(-.1, -1, 0), P(.5, -.12, 0)]; U_ = [P(.5, .12, .084), P(-.1, 1, .24), P(-.5, .7, .24), P(-.62, 0, .24), P(-.5, -.7, .24), P(-.1, -1, .24), P(.5, -.12, .084)]
    for i in range(6): m.quad('reed', R_[i], R_[i+1], U_[i+1], U_[i], [(0, REED.v('mat', .3)), (.2, REED.v('mat', .3)), (.2, REED.v('mat', .45)), (0, REED.v('mat', .45))], [.55, .4, .28])
    m.beam('metal', P(.45, 0, .04), (x-w/2+.12, y+.18, Z+h+.06), .05, .05, .6); [trunk(m, (bx+a, by+b, Z), (bx+a, by+b, Z+.66), .04, .035, .8, 5) for a, b in ((-.28, -.12), (-.28, .12), (.14, 0))]
    ax, ay = x-.62, y+1.18; m.lathe('spar', (ax, ay, Z), [(.25, 0), (.24, .52), (.235, .54), (0, .54)], 9, [.7, .95, 1., 1.])          # the anvil
    m.box('rock', (ax, ay, Z+.53), (.30, .20, .08), .25, (.09, .11, .16), .8, 'b'); m.box('rock', (ax, ay, Z+.60), (.16, .11, .08), .25, (.08, .10, .15), .98, 'b'); m.box('rock', (ax, ay, Z+.67), (.36, .13, .11), .25, (.20, .22, .26), 1., 'b'); c, s_ = math.cos(.25), math.sin(.25); A = np.array([ax+.18*c, ay+.18*s_, Z+.735]); m.beam('rock', A, A+[.22*c, .22*s_, .02], .10, .08, (.19, .21, .25)); m.beam('rock', (ax-.10, ay-.05, Z+.815), (ax+.12, ay+.10, Z+.815), .035, .035, .35); m.box('metal', (ax, ay, Z+.779), (.34, .11, .006), .25, .5, 1., 'b'); m.solid((ax, ay, Z+.4), (.5, .5, .8))
    import wares; m.add(wares.barrel(.52, .25, 5), (x+.36, y+.86, Z)); m.solid((x+.36, y+.86, Z+.28), (.5, .5, .56)); g = np.random.default_rng(4)
    for i in range(9): a = g.uniform(0, 6.3); r = g.uniform(.05, .30); s = g.uniform(.06, .13); m.box('rock', (x-.1+r*math.cos(a), y+.62+r*.5*math.sin(a), Z), (s, s*.8, s*.7), a, .22, .7, 'b')          # spilt charcoal


def trough(m):
    """Water for horses, long since the ducks': a Legion sarcophagus-long basin with a worn lip and a ramp of river stone."""
    x, y = TROUGH; L, W, H = 3.0, 1.15, .62; t = .15
    for a, b, l, w in ((0, -W/2+t/2, L, t), (0, W/2-t/2, L, t), (-L/2+t/2, 0, t, W-2*t), (L/2-t/2, 0, t, W-2*t)): m.box('ashlar', (x+a, y+b, Z-.06), (l, w, H+.06), 0, .9, 1., 'b')
    m.quad('ashlar', *[(x+a*(L/2-t), y+b*(W/2-t), Z+H-.12) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], None, [.18, .24, .18]); m.solid((x, y, Z+H/2), (L, W, H)); q = [(x+L/2+.95, y-.35, Z), (x+L/2+.95, y+.35, Z), (x+L/2, y+.3, Z+H+.02), (x+L/2, y-.3, Z+H+.02)]; m.quad('rubble', *q, None, .85); [m.poly('rubble', v, None, .65) for v in ([q[0], q[3], (x+L/2, y-.3, Z)], [q[1], (x+L/2, y+.3, Z), q[2]])]
    trunk(m, (x-L/2-.35, y+.2, Z-.3), (x-L/2-.35, y+.2, Z+1.35), .10, .09, .85); trunk(m, (x-L/2-.5, y+.2, Z+1.15), (x-L/2+.5, y+.1, Z+1.0), .055, .045, .95); m.solid((x-L/2-.35, y+.2, Z+.6), (.24, .24, 1.4))


def drill(m):
    """The square the captain teaches in: kerb stones sunk at its corners, two striking posts bound in reed, a rail for shields."""
    x0, y0, x1, y1 = DRILL
    for x, y, t in ((x0, y0, .1), (x1, y0, -.2), (x1, y1, .3), (x0, y1, 0.)): m.box('ashlar', (x, y, Z-.1), (.5, .5, .30), t, .9, .9, 'b')
    for x, y in ((-248.9, -31.4), (-246.6, -31.2)): trunk(m, (x, y, Z-.3), (x, y, Z+1.95), .12, .11, .95, 7); roll(m, (x, y, Z+.75), (x, y, Z+1.6), .19, .95, 4); trunk(m, (x-.5, y, Z+1.42), (x+.5, y+.05, Z+1.42), .05, .045, .9); m.solid((x, y, Z+1.), (.4, .4, 2.))
    rail(m, [(-243.6, -31.0, Z+.02), (-240.6, -31.0, Z+.02)], .95, 1.5); m.solid((-242.1, -31., Z+.5), (3., .15, 1.))


def build():
    y = Mesh(); floor(y); w = Mesh(); ways(w); drain(w); shrine(w); smith(w); trough(w); drill(w); import mending; return dict(Court=y, CourtWorks=w, MusterRoof=mending.muster(), Cistern=mending.well(), Cords=mending.cords())
