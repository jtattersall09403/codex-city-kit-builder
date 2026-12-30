"""The spring quarry: an old quarry whose spring broke through. Every kind of moving water stands here in a place it would really be. Metres; the river is at z 0 and runs along x."""
import math
import random

import numpy as np

import kits                                                      # noqa: F401
import carved
import fittings
import inside
import outside
import ruins
import roots
import sap as sapkit
import rootkit as rk
from lite import cliff, water, water_own
from lite.mesh import Mesh
from place import U, Place, jungle, look, seam
from stones import SLAB, block, course, noise, rot, weather

Q, T2, LIP = 1.25, 4.91, 13.0                    # the quay, the terrace over it, the lip of the great fall
CLIFF, RIVER = 8., -16.                          # the quarry's face, the quay's edge
POOL = 1.05                                      # the plunge pool's water
W1, E1 = -12., 11.                               # the two small runs of water
GREAT = dict(drop=LIP-POOL, deep=4., wide=7.4, river=True)
great = lambda: water.fall(**GREAT)
STEP = dict(drop=3.25, deep=.5, wide=1.2)
BATH = dict(w=2.5, d=2.1, h=.56, notch=1.16)                # the small stone basins


def land(x, y):
    P = np.stack([x, y, 0*np.asarray(x, float)], -1); n = .35*noise(P, .4).reshape(np.shape(x))+.07*noise(P, 1.6, 4.).reshape(np.shape(x)); k = np.interp(y, [-46, -40, -34, -17.2, RIVER+.4, CLIFF+1, CLIFF+3.4, 24, 46], [3., 1.2, -2.6, -2.8, .4, .7, 13.05, 13.5, 16.5]); a = np.abs(x)
    side = np.clip((a-19)/7, 0, 1)*np.interp(y, [RIVER-1, RIVER+4, CLIFF], [0., 1.6, 1.0]); far = np.clip((a-20)/10, 0, 1); k = k*(1-far)+far*np.interp(y, [-46, -40, -34, -17.2, -13, 8, 22, 46], [3., 1.2, -2.6, -2.8, .9, 6.5, 12.5, 16.5]); up = np.interp(y, [CLIFF+2.6, CLIFF+4], [0, 1])
    k = np.where((a < 5.4) & (y > CLIFF-1) & (y < 11.6), np.minimum(k, .9), k)          # nothing of the hill in the slot behind the fall
    k = np.where((a < 4.2) & (y > CLIFF+1.5), np.minimum(k, 12.2), k-.12*up*(a < 7)); pit = ((a < 6.3) & (y > -5.4) & (y < CLIFF+.4)) | ((a < 1.7) & (y < -2) & (y > RIVER-3)); return np.where(pit, -3.6, k+n*np.clip(np.abs(y-RIVER)/5, 0, 1)*np.where((a < 19) & (y > RIVER) & (y < CLIFF+3), 0, 1))+side


# ---- the stone the water touches, dressed in this place's own -------------------------------------------------------------------
def dressed(m, name='XanInner'):
    """The plain faces of lite/water.py in this place's wet stone, dark and green to the waterline."""
    return weather(m, foot=min(r[0][..., 2].min() for v in m.parts.values() for r in v), damp=1.6, green=.6)


def great_lip():
    f = great(); m = f.lip('XanFlag', out=1.1, high=1.15, below=.9); R = random.Random('lip')
    for s in (-1, 1): block(m, (s*(f.hole['notch']/2+.62), f.hole['wall']+1.1, 1.13), (1.35, 3.1, .34), None, .05, 'd', R=R, rough=.07)          # a coping on each cheek
    return dressed(m)


def great_basin():
    f = great(); b = f.hole['basin']; o = (0., 2.4, .22); m = f.basin('XanInner', rim=.55, over=.20, outlet=o); y0 = f.hole['wall']-b[1]; R = random.Random('rim'); z = -f.drop+.20
    for a, e in (((-b[0]/2-.55, f.hole['wall']), (-b[0]/2-.55, y0-.55)), ((b[0]/2+.55, y0-.55), (b[0]/2+.55, f.hole['wall']))): course(m, a, e, z, .22, .03, .56, R, 1.5, .05, 'd', .015, rough=.1)
    for a, e in (((-b[0]/2-.55, y0-.55), (-1.25, y0-.55)), ((1.25, y0-.55), (b[0]/2+.55, y0-.55))): course(m, a, e, z, .22, .03, .56, R, 1.5, .05, 'd', .015, rough=.1)
    return dressed(m)


# how this quarry's own rock breaks: thick beds, deep joints, buttresses and bays
ROCK = cliff.Country('XanRock', seed=31, beds=(.5, 2.4), proud=.50, joints=(1.6, 4.6), setback=.85, block=.28, stagger=.7, tilt=.12, crack=(.12, .34), seam=(.10, .26), wear=.14, rough=(.10, 1.6), chip=.34, sway=1.3, slant=.9, lean=.07, foot=(.7, .7), top=.45, flow=.8, area=14.)


def rock_tint(P, N, i):
    """Grey rock, dark in its joints and where it is wet, green on what lies flat and low."""
    b = (.62+.30*i['curve']-.42*i['open']+.13*i['tone'])*(1-.22*np.exp(-np.maximum(P[..., 2], 0)/1.6)); g = np.clip(.75*N[..., 2]+.35*noise(P, .55, 3.).reshape(b.shape)+.25*np.exp(-np.maximum(P[..., 2], 0)/2.), 0, .85)
    return np.stack([b*(1-.42*g), b*(1-.16*g), b*(.95-.55*g)], -1)


def rock(L=14., h=12., seed=1, fall=(0, 0), out=0.):
    """A length of the quarry's living rock."""
    return cliff.run(ROCK, seed, L, h, fall=fall, back=3.2, tint=rock_tint, tile=(4., 4.), out=out, limit=2600)


def boulder(size=1.8, seed=1): return cliff.boulder(ROCK, seed, size, tris=260, tint=rock_tint, parts=1+seed % 2, tile=(4., 4.))


def cheek(side=1):
    """The great blocks that hold the fall's lip: a stack of five, each set a little otherwise. The fall is on its -x side for side 1."""
    m = Mesh(); R = random.Random(f'cheek{side}'); z = -5.2
    for i, (w, h, o) in enumerate(((2.9, 1.5, .1), (2.7, 1.35, .35), (2.5, 1.5, .1), (2.75, 1.6, .55), (2.45, 1.35, .40))): a = .0 if i < 3 else -.0; block(m, (side*(a+w/2), 1.2-o/2, z+h/2), (w, 3.0+o, h-.04), rot(R.uniform(-.035, .035), R.uniform(-.02, .02)), .12, 'dkduk'[i], R=R, rough=.13); m.solid((side*(a+w/2), 1.2-o/2, z+h/2), (w, 3.0+o, h)); block(m, (side*(a+w/2), 1.35-o/2, z+h/2-.2), (w-.22, 2.8+o, h+.1), None, .02, 'k', R=R, rough=.02); z += h
    return weather(m, green=.45)


def hanging(L=1.4, drop=1.8, n=9, seed=1):
    """Roots that have come through a ceiling: thick at the break, each bent its own way, with threads off them. They hang from z 0."""
    m = Mesh(); g = np.random.default_rng(seed)
    for i in range(n):
        x, y = g.uniform(-L/2, L/2), g.uniform(-.30, .30); d = drop*g.uniform(.45, 1.); k = np.linspace(0, 1, 9); f = g.uniform(0, 6.3, 4); w = .10+.10*d; r0 = g.uniform(.014, .040)
        P = np.stack([x*(1-.25*k)+w*k*np.sin(4*k+f[0])+.03*np.sin(11*k+f[1]), y+w*k*np.sin(3.4*k+f[2])+.03*np.sin(9*k+f[3]), .05-d*k], -1); ruins.tube(m, P, r0, .004, (.42, .33, .23), 5, seed=seed*40+i)
        for j in range(2):
            a = int(g.integers(2, 7)); e = d*g.uniform(.2, .45); t = np.linspace(0, 1, 5); q = P[a]+np.stack([g.uniform(-.28, .28)*t**.7, g.uniform(-.2, .2)*t**.7, -e*t], -1); ruins.tube(m, q, r0*.42, .003, (.46, .36, .25), 4, seed=seed*70+i*3+j)
    return m


def bath(w=1.9, d=1.75, h=.56, notch=.86, sill=.36, seed=1):
    """A basin of four stones under a small fall, its back to +y, the front cut down where it runs over into the next channel."""
    m = Mesh(); R = random.Random(f'bath{w}{seed}'); t = .24
    for x, y, a, b, hh in ((0, d/2-t/2, w, t, h), (-w/2+t/2, 0, t, d-2*t, h), (w/2-t/2, 0, t, d-2*t, h), (0, -d/2+t/2, w, t, sill)): block(m, (x, y, 0), (a, b, hh), None, .035, 'd', R=R, rough=.05); m.solid((x, y, hh/2), (a, b, hh))
    for s in (-1, 1): e = (w-notch)/2; block(m, (s*(w/2-e/2), -d/2+t/2, sill), (e, t, h-sill), None, .03, 'd', R=R, rough=.05); m.solid((s*(w/2-e/2), -d/2+t/2, (sill+h)/2), (e, t, h-sill))
    m.quad(SLAB, *[(x*(w/2-t+.02), y*(d/2-t+.02), .08) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], None, .4); m.solid((0, 0, .04), (w, d, .08)); return weather(m, damp=.45, green=.45)


def trough(kind='sluice'):
    c = RUNS[kind](); m = c.trough('XanInner', wall=.34, over=.16 if kind == 'sluice' else .12); R = random.Random(kind); L = c.line; F = np.diff(L, axis=0); w = c.hole['wide']/2+.17
    i = 0
    while i < len(L)-1:                                              # a coping of single stones along both sides
        j = min(len(L)-1, i+3); a, b = L[i], L[j]; d = b-a; n = np.linalg.norm(d); y = math.atan2(d[1], d[0]); p = math.asin(d[2]/n); r = np.array([d[1], -d[0], 0])/np.hypot(d[0], d[1])
        for s in (-1, 1): block(m, (a+b)/2+r*s*(w+.02)+[0, 0, .13 if kind == 'sluice' else .10], (n-.012, .40, .15), rot(y, p), .035, 'd', R=R, rough=.08)
        i = j
    return dressed(m)


def bracket(w=.34):
    """A broken gutter's stone: it stands out of the wall and leaks."""
    m = Mesh(); R = random.Random('gutter'); [block(m, (x, .12, z), s, None, .03, '', R=R, rough=.12) for x, z, s in ((0, -.16, (.68, .58, .13)), (-.27, -.03, (.12, .60, .15)), (.27, -.03, (.12, .56, .12)))]; return weather(m)


def seep(w=1.0):
    """A broken course high in a wall with the dark behind it, its lower stone worn into a lip: where a wall lets water through."""
    m = Mesh(); R = random.Random('seep'); block(m, (0, -.05, -.05), (w+.25, .22, .12), None, .04, 'd', R=R, rough=.12); [block(m, (x, -.02, .14), (.20, .16, .26), rot(a, 0), .04, '', R=R, rough=.14) for x, a in ((-w/2-.03, .06), (w/2+.02, -.08))]; block(m, (.03, -.03, .33), (w+.35, .20, .14), rot(0, .02), .04, 'u', R=R, rough=.12)
    m.quad('XanInner', (-w/2, .06, .0), (w/2, .06, .0), (w/2, .06, .30), (-w/2, .06, .30), None, .06); return weather(m, green=.7)


def spout_stones(w=.85):
    """Where a channel ends in the air: a tongue between two cheeks, on two courses that step out."""
    m = Mesh(); R = random.Random(f'spout{w}'); block(m, (0, .40, -.16), (w+.50, 1.0, .16), None, .04, '', R=R); [block(m, (s*(w/2+.13), .27, 0), (.26, 1.3, .30), None, .035, 'd', R=R, rough=.05) for s in (-1, 1)]; m.solid((0, .4, -.08), (w+.5, 1., .16)); [m.solid((s*(w/2+.13), .42, .15), (.26, 1., .3)) for s in (-1, 1)]
    [block(m, (0, y, z), (b, d, .30), None, .05, 'd', R=R, rough=.08) for y, z, b, d in ((.62, -.46, w+.3, .75), (.78, -.76, w, .45))]; return weather(m)


def sluice_side():
    """The quay's side where the sluice cuts down through it: great stones from the river's bed to the paving."""
    m = Mesh(); R = random.Random('side')
    for i in range(5): course(m, (0, -16.0), (0, -8.0), -3.2+i*.64, .64, .16, .5, R, 1.4, .05, 'd', .015, rough=.08); course(m, (0, -8.0), (0, -16.0), -3.2+i*.64, .64, .16, .5, R, 1.4, .05, 'd', .015, rough=.08)
    m.solid((0, -12., -1.6), (.4, 8., 3.2)); return weather(m, foot=-3.2)


def rim_of_sap():
    m = Mesh(); sapkit.pool(m, SAP_RING, .0, 3); m.parts.pop(rk.AMBER, None); return m


def weather_root():
    m = Mesh(); C, R = roots.great(m, ROOT_LINE, ROOT_R, rk.LIVE, sides=26, n=40, plies=4, twist=.14, strands=8, seed=6, moss=.35); return m


def side_roots():
    """The great root's lesser ones: over the brow, down the rock and out across the terrace."""
    m = Mesh()
    for i, (L, R) in enumerate((([(16.6, 12.2, 12.7), (15.2, 9.6, 13.0), (13.9, 7.6, 11.9), (13.3, 6.9, 9.6), (12.9, 6.5, 7.2), (12.7, 5.4, 5.2), (13.1, 3.6, 4.95), (13.0, 1.4, 4.7)], [.55, .52, .46, .40, .34, .28, .20, .10]), ([(18.0, 11.4, 12.4), (18.9, 8.6, 12.0), (18.7, 6.5, 9.6), (18.3, 5.0, 6.9), (17.9, 3.0, 5.5), (17.5, .2, 4.9), (17.3, -1.3, 3.4), (17.6, -3.1, 1.6), (18.3, -5.6, 1.1)], [.62, .60, .54, .48, .44, .38, .33, .26, .12]), ([(15.6, 3.4, 5.6), (16.2, .6, 4.9), (16.2, -1.2, 3.9), (15.9, -3.0, 2.0), (16.6, -5.0, 1.35), (17.4, -7.2, 1.15)], [.40, .38, .34, .30, .24, .10]), ([(17.3, 13.4, 11.2), (17.3, 12.9, 13.0), (17.4, 12.7, 14.6), (17.5, 12.8, 16.4), (17.4, 13.0, 18.6)], [2.1, 1.75, 1.15, .82, .60]))): roots.great(m, L, R, rk.LIVE, sides=12, n=20, plies=3, twist=.2, strands=3, seed=20+i, moss=.5)
    return m


ROOT_LINE = [(17.6, 15.5, 11.6), (17.2, 11.5, 13.3), (16.6, 8.2, 13.2), (16.0, 6.0, 10.2), (15.4, 4.6, 6.9), (14.9, 1.8, 5.2), (14.6, -1.2, 3.9), (14.4, -3.6, 1.9), (14.6, -6.2, .7), (15.6, -10.5, -.2)]
ROOT_R = [1.5, 1.45, 1.35, 1.25, 1.15, 1.1, 1.0, .9, .75, .5]
SAP_RING = sapkit.blob(0, 0, .95, 4, 1.35, .4)


def on_root(ts, side):
    """Points on the root's upper skin: ts along it, side to its left or right in radians from the top. Laid on the made skin by rays."""
    import embreex.rtcore_scene as rs
    from embreex.mesh_construction import TriangleMesh
    m = weather_root(); T = np.concatenate([r[0] for k, v in m.parts.items() for r in v if k != rk.LEAF and k != rk.MOSS]).astype('f4'); S = rs.EmbreeScene(); TriangleMesh(S, T); P = np.asarray(rk.spline(ROOT_LINE, 120), float); F = rk.unit(np.gradient(P, axis=0)); out, face = [], []
    for t in ts:
        i = t*(len(P)-1); k = int(min(i, len(P)-2)); c = P[k]+(P[k+1]-P[k])*(i-k); f = F[k]; s = rk.unit(np.cross(f, (0, 0, 1.))); b = np.cross(s, f); o = b*math.cos(side)+s*math.sin(side); h = S.run((c+o*3.4)[None].astype('f4'), (-o)[None].astype('f4'), query='DISTANCE')[0]; out.append(c+o*(3.4-min(h, 3.3))+o*.075); face.append(o)
    return np.array(out), np.mean(face, 0)


# ---- the water of our own making -------------------------------------------------------------------------------------------------
y_pool = lambda: 8.-great().hole['basin'][1]                      # the pool's front edge
RUNS = dict(
    river_head=lambda: water_own.channel([(0, 26, LIP+.5), (0, 8.15, LIP+.5)], 6.9, 1.1, 'WatRiverHead', white=.5),
    sluice=lambda: water_own.chute([(0, y_pool()+.1, POOL-.02), (0, -8.6, POOL-.04), (0, -9.6, POOL-.16), (0, -16.9, -.12)], 2.3, .45, 'WatSluice'),          # the race and the sluice are one sheet: no joint where it quickens
    street=lambda: water_own.channel([(W1, 6.1, T2+.26), (W1, .55, T2+.24), (W1, -.12, T2+.10)], 1.15, .22, 'WatStreet'),
    street_low=lambda: water_own.channel([(W1, -2.12, Q+.42), (W1, -2.5, Q+.30), (W1, -3.0, Q+.26), (W1, -15.6, Q+.22), (W1, -16.35, Q+.10)], 1.15, .22, 'WatStreetLow'),
    ditch=lambda: water_own.channel([(E1, 7.85, T2+.26), (E1, .55, T2+.24), (E1, -.12, T2+.10)], 1.15, .22, 'WatDitch', colour='peat', white=.6),
    ditch_low=lambda: water_own.channel([(E1, -2.12, Q+.42), (E1, -2.5, Q+.30), (E1, -3.0, Q+.26), (E1, -15.6, Q+.22), (E1, -16.35, Q+.10)], 1.15, .22, 'WatDitchLow', colour='peat', white=.6))
peat = lambda: water.fall(3.25, .5, 1.2, room=1.8).tinted('peat')          # brown off the peat: the held fall in that colour
peat_last = lambda: water.fall(Q-.02, 2.2, 1.2, piece='fxwaterfallthin128x128', scale=.72).tinted('peat')


class Skin:
    """Where the front of what stands at the cliff is, for what grows on it."""
    def __init__(self, P): T = P.triangles(('XanLeaf', 'XanMoss', rk.LEAF, rk.MOSS)).reshape(-1, 3, 3); self.c = T[(T[..., 1].min(1) > CLIFF-2.4) & (T[..., 1].min(1) < CLIFF+4)].mean(1)
    def __call__(self, a, b, z): c = self.c; k = c[(c[:, 0] > a) & (c[:, 0] < b) & (abs(c[:, 2]-z) < .9)]; return float(np.percentile(k[:, 1], 12)) if len(k) else CLIFF


def outdoors():
    P = Place('SpringQuarry', water=0.); u = lambda n: round(n*U, 4); P.rows, P.still = [], []; add = lambda s, at=(0, 0, 0), t=0., id=None: (P.rows.extend(s.put(at, t, id)), P.still.extend(s.pools(at, t)))
    # the face of the quarry: four benches, and a deep slot behind the fall
    P.put(rock, (-24.2, CLIFF+1.15, Q), 0., L=19.4, h=11.9, seed=4, fall=(6.5, 0)); P.put(rock, (4.8, CLIFF+1.15, Q), 0., L=19.4, h=11.4, seed=9, fall=(0, 7.5)); [P.put(cheek, (s*3.98, CLIFF, LIP-.75), 0., side=s) for s in (-1, 1)]
    for x, y, z, a, k, sd in ((-6.3, 6.6, Q-.1, .4, 1.7, 1), (-20.8, 5.2, 1.2, 1.1, 2.6, 2), (-22.6, 1.2, 1.6, .2, 2.1, 3), (6.9, 6.9, Q-.1, 2.0, 1.5, 4), (20.9, 5.0, 1.2, .7, 2.7, 5), (22.0, .4, 1.6, 2.4, 2.0, 6), (-21.4, -4.6, 1.2, .9, 1.5, 7), (20.6, -5.2, 1.0, 1.9, 1.7, 8), (-16.8, 7.0, T2-.1, .5, 1.3, 9), (16.9, 6.9, T2-.1, .5, 1.6, 10), (-7.9, 7.1, T2-.1, 1.5, 1.1, 11)): P.put(boulder, (x, y, z), a, size=k, seed=sd)
    for x0 in (W1-3.5, E1-3.5): P.put(outside.quarry, (x0, CLIFF, Q), 0., L=u(4), h=3.05, seed=2)          # cut stone behind the terraces
    P.put(outside.tier, (W1-3.5, CLIFF-.02, T2-.1), 0., L=u(4), h=3.66, who='sleeper', band='wave', seed=1); P.put(outside.quarry, (E1-3.5, CLIFF, T2-.61), 0., L=u(4), h=3.05, seed=3)
    for i in range(4):
        z = Q+i*3.05
        P.put(outside.quarry, (-4.9, CLIFF+1.75, z), 0., L=u(5.4), h=3.05, seed=2+i % 2, wedges=False)
        for s in (-1, 1): P.put(outside.quarry, (-4.58 if s < 0 else 4.6, CLIFF+(-.0 if s < 0 else 1.9), z), s*-math.pi/2 if s < 0 else -math.pi/2, L=1.9, h=3.05, seed=3, wedges=False) if s > 0 else P.put(outside.quarry, (-4.58, CLIFF, z), math.pi/2, L=1.9, h=3.05, seed=3, wedges=False)
    # the great fall, its river, its pool, its race and its sluice
    f = great(); lip = (0., CLIFF-f.hole['wall'], LIP); P.put(great_lip, lip); P.put(great_basin, lip); add(f, lip, 0., 'great')
    P.put(trough, kind='sluice'); [add(RUNS[k](), id=k) for k in ('river_head', 'sluice')]; y0 = CLIFF-f.hole['basin'][1]-.55; hw = f.hole['basin'][0]/2+.55
    P.rows += [dict(water.row('fxrapidsringheavy', (0, -17.15, .0), 0, .26, why='rings and foam where the sluice meets the river'), spot='sluice foot'), dict(water.row('fxsplashsmallparticleslong', (0, -16.85, .05), 0, 1., why='spray along its foot'), spot='sluice foot')]
    # the paved quay round them
    for x0, x1, a, b in ((-19.2, -hw+.45, RIVER+.4, 0.6), (hw-.45, 19.2, RIVER+.4, 0.6), (-hw, -1.65, RIVER+.4, y0+.4), (1.65, hw, RIVER+.4, y0+.4), (-7.4, -hw+.45, .5, CLIFF+.3), (hw-.45, 7.9, .5, CLIFF+.3)): P.put(outside.paving, (x0, a, Q-.02), 0., w=round(x1-x0, 3), d=round(b-a, 3), seed=1+int(abs(x0)) % 3)
    P.put(outside.paving, (-5., CLIFF-.6, Q-.03), 0., w=10., d=2.9, seed=3); [P.put(sluice_side, (s*1.72, 0., Q-.03), 0., dry=True) for s in (-1, 1)]          # the way behind the fall; the quay's two sides at the sluice
    for x0, n in ((-19.2, 3.6), (-11.35, 5.4), (1.5, 4.7), (11.8, 4.05)): P.put(outside.quay, (x0, RIVER, Q), 0., L=u(n), h=3.4, seed=1+int(abs(x0)) % 3)
    for x, w in ((W1, 1.75), (E1, 1.75)): P.put(outside.quay, (x-w/2, RIVER+.42, Q-.18), 0., L=w, h=3.2, seed=2)          # under each spout
    # the west terrace: a head gives the spring, it runs over two edges
    H = T2-Q
    for x0, n in ((-19.2, 1.45), (-14.35, .66)): P.put(outside.tier, (x0, 0., Q), 0., L=u(n), h=H, who='sleeper', band='wave', seed=1+int(abs(x0)) % 2)
    P.put(outside.tier, (W1-1.13, .62, Q), 0., L=2.25, h=H, who='sleeper', band='wave', seed=1); P.put(outside.tier, (W1+1.14, 0., Q), 0., L=3.84, h=H, corner='out', who='sleeper', band='wave'); P.put(outside.tier, (-7.02, 3.84, Q), math.pi/2, L=CLIFF-3.84, h=H, who='sleeper', band='wave'); [P.put(outside.pier, (x, -.34, Q), 0., h=H, w=.62, who='sleeper', panel='serpent') for x in (W1-1.26, W1+1.26)]
    dx = -19.2+1.45*U+1.1; P.put(inside.wall, (dx-1.1, -.10, Q), 0., L=round(-14.35-(dx-1.1), 3), h=H, kind='sleeper', doors=((round((-14.35-dx+1.1)/2, 3),),), seed=5); dm = (dx-1.1-14.35)/2; P.door('hall', (dm, -.22, Q), 0., 'into the hall of the spring')
    P.put(outside.paving, (-19.2, .1, T2-.02), 0., w=12.1, d=CLIFF, seed=2); P.put(carved.head, (W1, CLIFF-.05, T2+.50), 0., L=1.9); P.put(outside.newel, (W1, CLIFF-.42, T2-.3), 0., w=1.3, h=.86, who='sleeper')
    s = water.spout(.72, .22, solid=True); add(s, (W1-s.hole['middle'], CLIFF-1.92, T2+.26+.62), 0., 'spring'); P.put(trough, kind='street'); add(RUNS['street'](), id='street'); P.put(spout_stones, (W1, -.02, T2-.07), 0., w=1.15)
    d = water.fall(**STEP, room=1.8); top = T2-.03; o1 = -.13-d.hole['wall']; add(d, (W1, o1, top), 0., 'step'); by = o1-.70; P.put(bath, (W1, by, Q), 0., **BATH)
    P.put(trough, kind='street_low'); add(RUNS['street_low'](), id='street_low'); P.put(spout_stones, (W1, RIVER-.24, Q-.06), 0., w=1.15); last = water.fall(Q-.02, 2.2, 1.2, scale=.74, piece='fxwaterfallthin128x128'); add(last, (W1, RIVER-.35-last.hole['wall'], Q-.02), 0., 'last')
    P.put(bracket, (-9.35, -.36, T2-.62), 0.); g = water.leak(T2-.62-Q-.34); add(g, (-9.35, -.54, T2-.62), 0., 'gutter'); P.put(fittings.basin, (-9.35, -.54+sum(g.hole['lands'])/2, Q), 0., w=1.28, d=1.04, h=.44, seed=5)          # a trickle is caught
    # the east terrace: brown water off the peat, and the root with its sap
    for x0, n in ((E1+1.1, 3.45),): P.put(outside.tier, (x0, 0., Q), 0., L=u(n), h=H, who='sleeper', band='eye', seed=1+int(abs(x0)) % 2)
    P.put(outside.tier, (E1-1.13, .62, Q), 0., L=2.25, h=H, who='sleeper', band='eye', seed=1); P.put(outside.tier, (7.5, 2.37, Q), -math.pi/2, L=2.37, h=H, corner='out', who='sleeper', band='eye'); P.put(outside.tier, (7.5, CLIFF, Q), -math.pi/2, L=CLIFF-2.37, h=H, who='sleeper', band='eye'); [P.put(outside.pier, (x, -.34, Q), 0., h=H, w=.62, who='sleeper', panel='serpent') for x in (E1-1.26, E1+1.26)]; P.put(outside.paving, (7.6, .1, T2-.02), 0., w=11.6, d=CLIFF, seed=3)
    P.put(ruins.portal, (E1, CLIFF+.28, T2-.35), 0., w=2.0, h=1.7, who='sleeper'); P.put(trough, kind='ditch'); add(RUNS['ditch'](), id='ditch'); P.put(spout_stones, (E1, -.02, T2-.07), 0., w=1.15); q = peat(); o2 = -.13-q.hole['wall']; add(q, (E1, o2, T2-.03), 0., 'peat')
    P.put(bath, (E1, o2-.70, Q), 0., w=2.5, d=2.1, h=.56, notch=1.16, seed=2); P.put(trough, kind='ditch_low'); add(RUNS['ditch_low'](), id='ditch_low'); P.put(spout_stones, (E1, RIVER-.24, Q-.06), 0., w=1.15); pl = peat_last(); add(pl, (E1, RIVER-.35-pl.hole['wall'], Q-.02), 0., 'peat last')
    P.put(side_roots); P.put(weather_root); line, out = on_root(np.linspace(.36, .87, 30), .55); e = line[-1]; P.sap = (float(e[0]-.75), float(e[1]-.45)); line = np.vstack([line, [[e[0]-.20, e[1]-.12, Q+.60*(e[2]-Q)], [e[0]-.42, e[1]-.25, Q+.13], [e[0]-.66, e[1]-.39, Q-.10], [e[0]-.80, e[1]-.47, Q-.30]]]); g = water_own.sap(line, np.interp(np.linspace(0, 1, 8), [0, .2, .7, 1], [.14, .30, .42, .50]), 'WatSapRun', out); P.rows += [dict(q, level=Q+.055) for q in g.put((0, 0, 0), 0., 'sap')]
    line2, out2 = on_root(np.linspace(.50, .74, 14), -.75); P.rows += water_own.sap(line2, (.08, .16, .12), 'WatSapThread', out2, thick=.04).put((0, 0, 0), 0., 'sap thread'); P.put(rim_of_sap, (*P.sap, Q+.01), 0.)
    P.still.append(water.pool([(P.sap[0]+x, P.sap[1]+y) for x, y in SAP_RING*1.05], Q+.055, .3, 'pool', 'sap')); P.still[-1]['enters'] = [float(e[0]-.50), float(e[1]-.30)]; tip = line2[-1]; P.rows += water.drip(float(tip[2]-Q-.05), False, .2, slow=True).tinted('sap').put(tuple(tip-[0, 0, .02]), 0., 'sap drip')
    # what grows
    skin = Skin(P)
    for x, z, L, h, sd in ((-20.5, 9.6, 3.2, 3.0, 1), (-17.0, 12.7, 3.4, 4.2, 2), (-13.2, 12.8, 3.0, 2.6, 3), (-9.4, 12.9, 3.0, 4.8, 4), (7.0, 12.4, 3.0, 4.4, 5), (10.4, 12.3, 2.8, 2.8, 6), (13.2, 12.0, 2.2, 4.0, 7), (18.6, 9.4, 3.2, 3.2, 8), (-8.6, 8.2, 2.2, 2.6, 9), (7.4, 8.2, 2.2, 2.6, 10), (-15.6, 8.5, 2.6, 2.8, 11), (14.2, 7.7, 2.4, 2.4, 12)): P.put(outside.wall_creeper, (x, skin(x, x+L, z-.5)+.16, z-h), 0., L=L, h=h, seed=sd, full=1.)
    for x, L, sd in ((-19., 2.6, 1), (-15.6, 1.2, 2), (-9.0, 2.0, 3), (7.8, 1.9, 4), (12.4, 1.5, 5), (17.0, 1.9, 6)): P.put(outside.wall_creeper, (x, -.02, Q), 0., L=L, h=T2-Q, seed=sd+10, full=.7)
    for x, y, z, a, k in ((-20.3, 6.6, 1.0, .4, dict(w=3.4, d=3.0, n=12, seed=2, big=1.3)), (20.2, 6.4, 1.0, 2.2, dict(w=3.4, d=3.0, n=12, seed=3, big=1.3))): P.put(ruins.tumble, (x, y, z), a, **k)
    for x, L, d, n, sd in ((-17.4, 3.2, 3.6, 12, 1), (-7.6, 2.6, 4.6, 10, 2), (5.2, 2.6, 4.2, 10, 3), (11.0, 3.0, 3.0, 11, 4)): P.put(hanging, (x, skin(x-L/2, x+L/2, 12.)-.06, 12.5), 0., L=L, drop=d, n=n, seed=sd)
    for x, y, a, k in ((-7.6, 1.6, .3, dict(w=1.5, d=1.6, n=6, seed=11, big=.7)), (6.4, 6.6, 1.3, dict(w=1.2, d=1.4, n=5, seed=12, big=.7)), (17.6, -2.4, .7, dict(w=2.4, d=1.8, n=8, seed=13, big=.8)), (-17.8, -10.5, 2.1, dict(w=2.0, d=1.6, n=7, seed=14, big=.8))): P.put(ruins.tumble, (x, y, Q), a, **k)
    for a, b, z, k in (((-18.8, CLIFF+.8), (-5.4, CLIFF+.8), 13.4, 20), ((5.4, CLIFF+.8), (15.0, CLIFF+.8), 13.4, 14), ((-15.4, .5), (-13.2, .5), T2, 4), ((-10.6, .5), (-7.6, .5), T2, 5), ((7.9, .5), (9.7, .5), T2, 4), ((12.4, .5), (18.6, .5), T2, 8)): seam(P, a, b, z, k, seed=int(abs(a[0]*13)+k), tall=(.5, 1.1) if z > 12 else (.4, .75))
    for a, b, z, k in (((-19, -.3), (-15.6, -.3), Q, 6), ((-8.6, -.55), (-7.4, -.55), Q, 3), ((7.5, -.55), (9.6, -.55), Q, 5), ((-18.8, CLIFF-.2), (-13.4, CLIFF-.2), T2, 8), ((-10.4, CLIFF-.2), (-7.4, CLIFF-.2), T2, 6), ((7.6, CLIFF-.2), (9.4, CLIFF-.2), T2, 5), ((-6.9, CLIFF-.2), (-6.1, CLIFF-.2), Q, 3), ((6.1, CLIFF-.2), (6.9, CLIFF-.2), Q, 3)): seam(P, a, b, z, k, seed=int(abs(a[0]*7)))
    def keep(x, y): a = abs(x); return min(max(a-20.5, (y-11.5) if a > 5 else -1, -36.5-y), 99) if y > RIVER-1 or y < -30 else (a-60)
    jungle(P, land, (-52, -46), (52, 46), keep, tries=1500, seed=9, belt=2.5)
    P.views = {'the whole quarry': ((-1.5, -33., 3.2), (0, 4, 6.2), 24), 'the great fall': ((-5.2, -9.5, Q+1.7), (.6, 6, 5.6), 24), 'where it lands': ((-7.4, .2, Q+2.6), (0, 4.2, 1.6), 28), 'the sluice': ((3.6, -12.8, Q+1.7), (-.3, -11.2, .2), 24), 'the spring steps down': ((-15.6, -6.6, Q+1.7), (-11.6, 1.5, 3.3), 26), 'the brown stream and the root': ((8.4, -8.6, Q+1.7), (13.6, 1.8, 3.9), 24), 'the sap': ((10.9, -6.2, Q+1.6), (14.2, -2.9, 2.0), 32), 'from the terrace': ((-8.2, 1.4, T2+1.7), (1.5, 6.5, 5.5), 24)}
    g = np.random.default_rng(8)
    # the forest the river comes out of, and the tree whose root this is
    for i, (x, y, h) in enumerate(((-6.4, 12.8, 11.), (6.6, 13.4, 10.), (-5.6, 18.5, 13.), (5.4, 19.5, 12.), (-2.4, 28.5, 13.), (2.2, 30., 14.), (0., 34., 14.), (-7.5, 25., 13.), (7.8, 26., 13.), (17.45, 12.95, 14.5))): P.plants.append(dict(id=f'river-tree-{i}', kind='tree', at=[x, y, round(float(land(np.array(x), np.array(y)))-.1, 2)], tall=h))
    for k in range(9): x = float((-1)**k*g.uniform(6, 25)); y = float(g.uniform(CLIFF+3.6, CLIFF+6) if abs(x) < 19 else g.uniform(1, 9)); P.put(boulder, (x, y, float(land(np.array(x), np.array(y)))-.2), float(g.uniform(0, 6)), size=round(float(g.uniform(1., 2.2)), 1), seed=20+k)
    for i in range(260):          # ferns and broad leaves on the slopes at both ends, and along the brow
        x, y = (g.choice((-1, 1))*g.uniform(19.8, 28), g.uniform(-13, 13)) if i < 210 else (g.choice((-1, 1))*g.uniform(4.9, 19), g.uniform(CLIFF+2.6, CLIFF+5)); z = float(land(np.array(x), np.array(y))); P.plants.append(dict(id=f'slope-{i}', kind=str(g.choice(['fern', 'fern', 'leafy', 'shrub'])), at=[round(x, 2), round(y, 2), round(z-.05, 2)], tall=round(g.uniform(.6, 1.5), 2)))
    P.info = dict(title='The spring quarry', arrival=[-4., -13., Q, 0.]); return P


# ---- the hall under the terrace ---------------------------------------------------------------------------------------------------
HW, HD, HH, SILL = 8*U, 6*U, 5.5, 4.2             # wide, deep, high, the lip of the fall in its wall
LEVEL = -.5                                       # the hall's water, half a metre under its floor
CIS = (6.0, 8.45, 4.8, 4.9)                       # the cistern: middle x, y, wide, long
WELL = (12.4, 8.9, 2.2, 2.4)                      # the well it is joined to under the floor
TANK = (1.75, 9.15, 2.5, 2.6, 1.55)               # the settling tank: middle, wide, long, its walls' height
hall_fall = lambda: water.fall(SILL-LEVEL, 3., 1.45)


def hall_lip():
    f = hall_fall(); m = f.lip('XanInner', out=.5, high=.9, below=1.0); R = random.Random('hall-lip'); w = f.hole['notch']/2
    for s in (-1, 1): m.quad('XanInner', *[(s*(w+.02), y, z) for y, z in ((f.hole['wall'], 0), (3.2, 0), (3.2, 1.05), (f.hole['wall'], 1.05))][::s], None, .5)
    m.quad('XanInner', (-w-.1, .3, 1.0), (-w-.1, 3.2, 1.0), (w+.1, 3.2, 1.0), (w+.1, .3, 1.0), None, .35); m.quad('XanInner', (-w-.1, 3.2, -.1), (w+.1, 3.2, -.1), (w+.1, 3.2, 1.05), (-w-.1, 3.2, 1.05), None, .25); m.quad('XanInner', (-w-.1, .9, -.05), (w+.1, .9, -.05), (w+.1, 3.2, -.05), (-w-.1, 3.2, -.05), None, .5)
    block(m, (0, .1, .95), (2*w+1.1, .7, .36), None, .05, '', R=R, rough=.06); return dressed(m)


def cistern_(): m, _ = water.cistern(CIS[2], CIS[3], 3., -LEVEL, 'XanInner', ways=[(1, .6, 1.5, .25, 2.05)]); return dressed(m)
def well(): m, _ = water.cistern(WELL[2], WELL[3], 3., -LEVEL, 'XanInner', ways=[(3, .15, 1.5, .25, 2.05)]); return dressed(m)


def dive():
    """The way under the floor from the cistern to the well: a swimmer goes under a lintel and comes up beyond."""
    m = Mesh(); x0, x1 = CIS[0]+CIS[2]/2, WELL[0]-WELL[2]/2; y0, y1 = CIS[1]+.6-.75, CIS[1]+.6+.75; z0, z1 = LEVEL-3+.25, LEVEL-3+2.05
    for a in ([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], [(x0, y1, z1), (x1, y1, z1), (x1, y0, z1), (x0, y0, z1)], [(x1, y0, z0), (x0, y0, z0), (x0, y0, z1), (x1, y0, z1)], [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)]): m.quad('XanInner', *a, None, .5)
    c = ((x0+x1)/2, (y0+y1)/2); m.solid((*c, z0-.15), (x1-x0, y1-y0, .3)); m.solid((*c, z1+.15), (x1-x0, y1-y0, .3)); [m.solid((c[0], y, (z0+z1)/2), (x1-x0, .3, z1-z0)) for y in (y0-.15, y1+.15)]; return m


def coping(w=2., l=2., seed=1, sides=(0, 1, 2, 3)):
    """The edge stones of an opening in the floor."""
    m = Mesh(); R = random.Random(f'cope{w}{l}{seed}')
    for i in sides: A = rot(i*math.pi/2); a, y = ((w+.9, l) if i % 2 == 0 else (l, w)); C = [(-a/2, 0), (a/2, 0)]; p = [(A @ np.array([x, -y/2-.45, 0]))[:2] for x, _ in C]; course(m, p[0], p[1], -.06, .17, .0, .45, R, 1.1, .035, 'd', .008, rough=.06)
    for i in sides: A = rot(i*math.pi/2); a, y = ((w+.9, l) if i % 2 == 0 else (l, w)); m.solid(A @ np.array([0, -y/2-.225, .055]), (a, .45, .11), i*math.pi/2)
    return weather(m, green=.3)


def corbel(out=.72, w=.50, seed=1):
    """Three stones that step out of a wall to carry a beam: their back is y 0, their head 1.3 over their foot."""
    m = Mesh(); R = random.Random(f'corbel{seed}'); [block(m, (0, -out*(i+1)/6, .06+i*.42), (w+.10*i, out*(i+1)/3, .40), None, .045, 'k', R=R, rough=.07) for i in range(3)]; m.solid((0, -out/2, 1.1), (w, out, .4)); return weather(m, green=.3)


def broken(w=1.9, seed=1):
    """Where a slab of the ceiling has come down: a dark hole with cracked edges, its lip of single stones."""
    m = Mesh(); R = random.Random(f'broken{seed}'); n = 9; A = [math.tau*i/n+R.uniform(-.2, .2) for i in range(n)]; P = [(w/2*R.uniform(.75, 1.15)*math.cos(a), w/2*.8*R.uniform(.75, 1.15)*math.sin(a)) for a in A]
    m.poly('XanInner', [(x*.98, y*.98, -.012) for x, y in P][::-1], None, .10)
    for i in range(n): a, b = np.array(P[i]), np.array(P[(i+1) % n]); d = b-a; block(m, (*(a+b)/2, -.13), (float(np.hypot(*d))*1.05, R.uniform(.22, .42), .15), rot(math.atan2(d[1], d[0])+R.uniform(-.12, .12), R.uniform(-.05, .05)), .04, 'u', R=R, rough=.16)
    return weather(m, green=.3)


def tank():
    """A settling tank with a sluice stone in its front: it fills, stands, and drains again."""
    x, y, w, l, h = TANK; m = Mesh(); R = random.Random('tank'); t = .32
    for i in range(3): course(m, (-w/2, -l/2), (w/2, -l/2), i*h/3, h/3, 0, t, R, .85, .035, 'kd', .008, rough=.05); course(m, (w/2, -l/2), (w/2, l/2), i*h/3, h/3, 0, t, R, .9, .035, 'kd', .008, rough=.05)
    for a, b in (((-w/2, -l/2+t), (w/2, -l/2+t)), ((w/2-t, l/2), (w/2-t, -l/2))): m.quad('XanInner', (*a, 0) if a[1] == b[1] else (*b, 0), (*b, 0) if a[1] == b[1] else (*a, 0), (*b, h) if a[1] == b[1] else (*a, h), (*a, h) if a[1] == b[1] else (*b, h), None, .5)
    m.quad('XanInner', (-w/2, -l/2, .05), (w/2, -l/2, .05), (w/2, l/2, .05), (-w/2, l/2, .05), None, .4); m.solid((0, -l/2+t/2, h/2), (w, t, h)); m.solid((w/2-t/2, 0, h/2), (t, l, h)); block(m, (.35, -l/2-.02, .10), (.62, .16, 1.75), None, .03, 'd', R=R, rough=.04); [block(m, (.35+s*.40, -l/2-.02, 0), (.16, .22, 1.95), None, .03, 'd', R=R, rough=.04) for s in (-1, 1)]
    for a, b, z, k, q in ((-w/2, .35-.50, h, .10, 0), (.35+.50, w/2, h, .10, 0)): block(m, ((a+b)/2, -l/2+t/2, z), (b-a, t+.14, k), None, .03, 'd', R=R, rough=.05)
    block(m, (w/2-t/2, .05, h), (t+.14, l+.1, .10), None, .03, 'd', R=R, rough=.05); fittings._band(m, 'ripple', -w/2+.05, .35-.52, h-.34, .22, -l/2-.012); fittings._band(m, 'ripple', -l/2+.05, l/2-.05, h-.34, .22, -w/2-.012, A=rot(math.pi/2)); return weather(m, damp=1.3, green=.5)


def hall():
    P = Place('SpringHall', water=LEVEL); P.rows, P.still = [], []; add = lambda s, at=(0, 0, 0), t=0., id=None: (P.rows.extend(s.put(at, t, id)), P.still.extend(s.pools(at, t))); f = hall_fall(); yl = HD-f.hole['wall']
    P.chamber('Spring', round(HW, 4), round(HD, 4), h=HH, kind='sleeper', floor=False, beams=3, n=dict(holes=((CIS[0], SILL-.05, round(f.hole['notch'], 2), 1.0),)), s=dict(doors=((round(HW-3.2, 3),),)), e=dict(), wst=dict()); P.door('hall-in', (3.2, .12, 0.), math.pi, 'back to the quay')
    x0, x1, y0 = CIS[0]-CIS[2]/2, CIS[0]+CIS[2]/2, CIS[1]-CIS[3]/2; a0, a1, b0, b1 = WELL[0]-WELL[2]/2, WELL[0]+WELL[2]/2, WELL[1]-WELL[3]/2, WELL[1]+WELL[3]/2
    for a, b, c, d in ((0, HW, 0, y0), (0, x0, y0, HD), (x1, a0, y0, HD), (a0, HW, y0, b0), (a1, HW, b0, HD), (a0, a1, b1, HD)): P.put(outside.paving, (a, c, 0.), 0., dry=True, w=round(b-a, 3), d=round(d-c, 3), lie=.006, seed=1+int(a+c) % 3)
    P.put(cistern_, (CIS[0], CIS[1], 0.), dry=True); P.put(well, (WELL[0], WELL[1], 0.), dry=True); P.put(dive, dry=True); P.put(coping, (WELL[0], WELL[1], 0.), dry=True, w=WELL[2], l=WELL[3]); P.put(hall_lip, (CIS[0], yl-.025, SILL), dry=True); add(f, (CIS[0], yl, SILL), 0., 'hall fall'); P.still.clear()
    P.still.append(water.flooded([(0, 0), (HW, 0), (HW, HD), (0, HD)], LEVEL-3, LEVEL, LEVEL+.5))
    P.rows += water_own.channel([(CIS[0], yl+3.1, SILL+.17), (CIS[0], yl+.32, SILL+.15)], round(f.hole['notch']-.12, 2), .12, 'WatHallHead', white=.7).put((0, 0, 0), 0., 'hall head')
    # the head and its trough, on the left wall
    P.put(carved.head, (.10, 5.2, 1.0), math.pi/2, L=1.3, dry=True); s = water.spout(1.02, .3, solid=.55); s.put((0, 0, 0)); mid = s.hole['middle']; P.rows += s.put((1.17, 5.2-mid, 1.43), 90., 'hall spout'); P.put(bath, (1.58, 5.2, 0.), math.pi/2, dry=True, w=1.9, d=1.5, h=.60, notch=.5, sill=.52, seed=4); P.still.append(water.pool([(1.08, 4.5), (2.08, 4.5), (2.08, 5.9), (1.08, 5.9)], .44, .34, 'basin'))
    # the gutter that leaks, the wall that weeps, the roots that drip
    P.put(bracket, (HW-.18, 3.75, 3.1), -math.pi/2, dry=True); lk = water.leak(3.1-.36); P.put(fittings.basin, (HW-.42+sum(lk.hole['lands'])/2, 3.75, 0.), math.pi/2, dry=True, w=1.28, d=1.04, h=.46, seed=6); P.still += lk.pools((HW-.42, 3.75, 3.1), -90.); P.put(fittings.basin, (HW-.47, 5.86, 0.), math.pi/2, dry=True, w=1.72, d=.86, h=.40, seed=7); P.still.append(water.pool([(HW-.67, 5.24), (HW-.13, 5.24), (HW-.13, 6.48), (HW-.67, 6.48)], .30, .2, 'basin')); P.rows += lk.put((HW-.42, 3.75, 3.1), -90., 'hall leak'); P.put(seep, (HW-.10, 5.86, 4.10), -math.pi/2, dry=True); P.rows += water_own.wet_wall([(HW-.13, 5.86, 4.12), (HW-.12, 5.90, 3.0), (HW-.12, 5.84, 1.0), (HW-.14, 5.86, .74), (HW-.22, 5.86, .56), (HW-.30, 5.86, .42), (HW-.36, 5.86, .26)], (.92, 1.02, 1.05, 1.10), 'WatWeep', (-1, 0, 0)).put((0, 0, 0), 0., 'weeping wall'); P.rows += [dict(water.row('fxdripssplash01', (HW-.40, y, .33), 0, .42, why='it runs off the wall into its puddle'), spot='weeping foot') for y in (5.55, 6.17)]+[dict(water.row('fxsplashheavyfountain', (HW-.40, 5.86, .30), 0, .34, why='foam where it runs in'), spot='weeping foot')]
    P.put(ruins.lianas, (7.6, 3.3, HH-.02), 0., dry=True, L=2.2, drop=1.3, n=9, seed=3); P.rows += water.drip(HH-1.25, True, 1.5).put((8.7, 3.3, HH-1.2), 0., 'root drip'); P.rows += water.drip(HH-1.25, True, .4, slow=True).put((8.0, 3.35, HH-1.2), 0., 'slow drip'); th = np.linspace(0, math.tau, 49)[:-1]; P.still.append(water.pool([(8.6+1.35*math.cos(t)*(1+.12*math.sin(3*t)), 3.3+.95*math.sin(t)*(1+.10*math.cos(2*t))) for t in th], .035, .03, 'puddle'))
    # what carries the roof, what has come through it, and what grows where it is wet
    for y in (HD*.25, HD*.5, HD*.75):
        for x, a in ((.02, math.pi/2), (HW-.02, -math.pi/2)): P.put(corbel, (x, y, HH-1.32), a, dry=True)
    for x in (2.2, 9.9, 13.4): P.put(corbel, (x, HD-.02, HH-1.32), 0., dry=True)
    P.put(coping, (CIS[0], CIS[1]-.0, 0.), dry=True, w=CIS[2], l=CIS[3], seed=3, sides=(0, 1, 3)); P.put(broken, (8.7, 3.3, HH), 0., dry=True, w=2.3); P.put(broken, (3.6, 7.4, HH), 1.1, dry=True, w=2.5, seed=2); P.put(broken, (12.6, 7.6, HH), .4, dry=True, w=2.3, seed=4)
    for x, y, L, d, n, sd in ((3.6, 7.4, 1.8, 2.3, 16, 5), (8.7, 3.3, 1.4, 2.0, 15, 6), (12.6, 7.6, 1.6, 1.6, 12, 7)): P.put(hanging, (x, y, HH-.02), 0., dry=True, L=L, drop=d, n=n, seed=sd)
    for x, y, z, a, L, h, sd in ((HW-.03, 6.9, 1.2, -math.pi/2, 1.4, 3.6, 21), (HW-.03, 4.6, 2.4, -math.pi/2, .9, 2.6, 22), (3.4, HD-.03, 1.9, 0., 1.6, 2.9, 23), (9.1, HD-.03, 2.6, 0., 1.5, 2.4, 24), (.03, 6.4, 2.0, math.pi/2, 1.2, 2.8, 25)): P.put(outside.wall_creeper, (x, y, z), a, dry=True, L=L, h=h, seed=sd, full=.8)
    for a, b, k in (((HW-.22, 6.6), (HW-.22, 7.4), 3), ((3.3, HD-.22), (3.55, HD-.22), 2), ((8.7, HD-.22), (11.0, HD-.22), 5), ((.25, 6.7), (.25, 7.6), 3), ((2.62, 4.3), (2.62, 4.7), 1)): seam(P, a, b, 0., k, seed=int(b[0]*7+k), tall=(.35, .7))
    # the settling tank fills and drains
    x, y, w, l, h = TANK; P.put(tank, (x-.0, y-.0, 0.), dry=True); P.still.append(water.rising([(0, y-l/2+.28), (x+w/2-.28, y-l/2+.28), (x+w/2-.28, HD), (0, HD)], .05, .22, h-.22, 45.))
    P.put(fittings.bench, (7.4, .06, 0.), math.pi, dry=True, L=2.2, as_='bench'); P.zone('S', (.05, .05, 0.), (round(HW-.05, 3), 3.4)); P.zone('M', (8.75, 5.1, 0.), (11.2, HD-.05)); P.put(fittings.shelf, (10.4, .04, 0.), math.pi, dry=True, L=1.9, as_='shelf'); P.use('fill a jar', (6., 5.2, 0.), (1.2, .8)); P.use('the door', (3.2, 1.3, 0.), (1.2, 1.2))
    P.rows += water.leak(2.55-.22, False).put((1.05, HD-.30, 2.55), 0., 'tank inlet'); P.rows.append(dict(water.row('fxsplashheavyfountain', (1.05, HD-.98, .22), 0, .34, why='rings where it lands: the script that moves the water moves them'), spot='tank inlet rings', rides=[round(h-.44, 3), 45.])); P.put(bracket, (1.05, HD-.16, 2.50), 0., dry=True)          # what fills it
    sip = (x+w/2+.26, 8.45, .80); P.put(bracket, (sip[0]-.02, sip[1], sip[2]-.0), math.pi/2, dry=True); o = water.leak(sip[2]-LEVEL, False); P.rows += o.put(sip, 90., 'tank outlet'); P.rows.append(dict(water.row('fxsplashheavyfountain', (sip[0]-sum(o.hole['lands'])/2, sip[1], LEVEL), 0, .34, why='foam where it lands'), spot='tank outlet'))          # and what empties it: a pipe that draws once the tank is full, as a siphon does
    for px, py in ((3.0, 4.4), (10.6, 4.9)): P.put(fittings.firebowl, (px, py, 0.), dry=True)
    P.lights.append(dict(id='shaft', kind='daylight', at=[CIS[0], HD-1.0, SILL+.9], colour=[.80, .92, 1.], reach=9., radius=9., strength=2.6, watts=60)); P.lights.append(dict(id='shaft-back', kind='daylight', at=[CIS[0], HD+1.9, SILL+.7], colour=[.80, .92, 1.], reach=3., radius=3., strength=.7, watts=10)); P.lights.append(dict(id='well', kind='glow', at=[WELL[0], WELL[1], -.2], colour=[.45, .85, .75], reach=4., radius=4., strength=1.6, watts=10))
    P.views = {'the hall': ((4.6, .9, 1.7), (6.2, 9.0, 1.6), 20), 'the cistern': ((8.9, 5.2, 1.75), (5.4, 9.6, 1.0), 24), 'the stone head': ((4.0, 6.6, 1.6), (.9, 5.0, .8), 28), 'the tank': ((4.0, 6.3, 2.0), (1.5, 9.4, .7), 26), 'drips and the weeping wall': ((5.4, 1.6, 1.65), (12.5, 4.2, 1.4), 24)}
    P.info = dict(title='The hall of the spring', about='An old quarry hall over the spring. People come down for clean water.', by='the first builders', holder='nobody', who='anyone who fetches water', kind='cistern', gives='clean water, a dry floor, and a way under it that few have swum', dark='', arrival=[3.2, 1.35, 0., 0.]); return P
