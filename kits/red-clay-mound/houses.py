"""Houses of shaped earth: round, domed, dug into a bank; towers; the Paatru's mud mouth; their openings, leaves and roofs."""
import math

import numpy as np
import shapely
from shapely.geometry import Polygon

import clay
import earth
from clay import Round
from stock import BAND, BANDS, DARK, FIBRE, GLASS_, METAL, MUD, SLIP, TROD, WOOD, moved, pitch
from lite import cover, craft, works
from lite.mesh import Mesh

DOOR = 1.5, 2.3


def opening(s, at, a, w=1.5, h=2.3, deep=.62, frame=.24, trim=SLIP, tint=1., leaf='Leaf', id=None, k=.10):
    """A round-topped doorway through a face, its clay jamb standing proud and painted. at: the middle of its foot, on the face. a: the way out, an angle. leaf: the
    door that hangs in it, `deep` metres back, or None for a way through."""
    at = np.asarray(at, float); o = np.array([math.cos(a), math.sin(a), 0.]); yaw = a+math.pi/2
    if frame:
        ring = clay.door(at+o*.02, yaw, w+2*frame, h+frame, .34, low=.3); s.b.put(ring, k=.10); edge = clay.door(at-o*.2, yaw, w+2*frame+.10, h+frame+.05, .95, low=.3); s.b.rule(lambda C, n: (edge(C.astype('f4')) < .0) & (n[:, 2] < .6) & (C[:, 2] > at[2]-.12), trim, tint, edge)
    s.b.dig(clay.door(at+o*(1.-deep/2), yaw, w, h, 2.+deep, low=.0), k=k)
    if frame: rim(s.framed(o, at[2]+.6), at+o*.16, a, w+.10, h+.05, .10, trim if isinstance(trim, str) else SLIP, seed=int(abs(at[0]*7)) % 90)
    if leaf is None: return None
    p = at-o*(deep-.10); r = dict(id=id or f'{s.name.lower()}-door-{len(s.doors)}', key=leaf, at=p.round(3).tolist(), yaw=yaw, out=(at+o*1.1).round(3).tolist()); s.doors.append(r)
    v = np.array([-o[1], o[0], 0]); s.m.quad(DARK, *[at-o*(deep+.03)+v*x+[0, 0, z] for x, z in ((-w*.62, -.1), (w*.62, -.1), (w*.62, h+.1), (-w*.62, h+.1))], None, .12); return r


def rim(m, at, a, w, h, r=.07, mat=SLIP, tint=1., foot=False, seed=0, down=.06, on=None):
    """A fat coil of clay pressed round an opening and smoothed flat by hand: round-topped, w wide and h high from its foot at `at`, on a face that looks along a. foot: it goes under the sill too. down: how far its feet go into the ground. on: the body whose skin it is pressed on; it then follows that wall in and out.
    A round opening is one with w equal to h. It hides the cut edge of the wall, and gives it a thickness."""
    from lite import craft
    o = np.array([math.cos(a), math.sin(a), 0.]); v = np.array([-o[1], o[0], 0]); at = np.asarray(at, float); W = w/2; g = np.random.default_rng(seed); up = np.array([0, 0, 1.])
    if abs(w-h) < 1e-6: P = [at+up*W+v*W*math.cos(t)+up*W*math.sin(t) for t in np.linspace(0, math.tau, 19)]
    else: P = [at-v*W-up*down*(not foot)]+[at-v*W+up*z for z in np.linspace(.0, h-W, max(2, round((h-W)/.35)+1))]+[at+up*(h-W)-v*W*math.cos(t)+up*W*math.sin(t) for t in np.linspace(.3, math.pi-.3, 8)]+[at+v*W+up*z for z in np.linspace(h-W, 0, max(2, round((h-W)/.35)+1))]+[at+v*W-up*down*(not foot)]; P = P+[P[0]] if foot else P
    P = np.array(P)
    if on is not None:
        q = np.arange(-.20, .31, .015); C = P[:, None]+q[None, :, None]*o; f = on.field(C.reshape(-1, 3).astype('f4')).reshape(len(P), -1)*(1 if on.air else -1); hit = np.array([q[int(np.argmax(r <= 0))] if r[0] > 0 and (r <= 0).any() else np.nan for r in f])          # from within the wall outward: what is heaped against it is not the wall
        ok = np.isfinite(hit); hit = np.interp(np.arange(len(P)), np.flatnonzero(ok), hit[ok]) if ok.any() else np.zeros(len(P)); hit = np.convolve(np.pad(hit, 2, 'edge'), [.1, .2, .4, .2, .1], 'valid'); P = P+hit[:, None]*o
    T = np.gradient(P, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1), 1e-9)[:, None]
    if np.allclose(P[0], P[-1]): T[0] = T[-1] = (lambda q: q/np.linalg.norm(q))(T[0]+T[-1])
    B = np.cross(T, o); B /= np.maximum(np.linalg.norm(B, axis=1), 1e-9)[:, None]; A = np.linspace(-.3, math.pi+.3, 9); ca, sa = np.sign(np.cos(A))*np.abs(np.cos(A))**.62*1.12, np.sign(np.sin(A))*np.abs(np.sin(A))**.72*.74; k = r*(1+.10*np.sin(np.arange(len(P))*1.7+g.uniform(0, 6))); k[-1] = k[0] if np.allclose(P[0], P[-1]) else k[-1]; run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    G = P[:, None]+(k[:, None]*ca)[..., None]*B[:, None]*1.15+(k[:, None]*sa)[..., None]*o; UV = np.stack(np.broadcast_arrays(run[:, None]/4, (A*r/4)[None]), -1); i = len(P)//2; flip = np.cross(G[i, 5]-G[i, 4], G[i+1, 4]-G[i, 4]) @ (G[i, 4]-P[i]) < 0; m.grid(mat, G, UV, np.repeat((np.array([.60, .84, .97, 1.03, 1.05, 1.03, .97, .84, .60])[:, None]*np.asarray(tint, float)*np.ones(3))[None], len(P), 0), True, flip=flip); del craft


def window(s, at, a, r=.34, deep=.42, tall=0., lit=True, trim=None):
    """A round hole with a clay rim and slats of split cane in it, lamplight behind. tall: a round-topped one instead, so high, 2r wide, a reed blind let half down in it."""
    if tall: return _tall(s, np.asarray(at, float), a, 2*r, tall, deep, lit, trim)
    at = np.asarray(at, float); o = np.array([math.cos(a), math.sin(a), 0.]); v = np.array([-o[1], o[0], 0]); yaw = a+math.pi/2; s.b.put(clay.blob(at, np.abs(o)*.16+np.abs(v)*(r+.17)+[0, 0, r+.17]+.02), k=.12)
    rim(s.framed(o), at-[0, 0, r]+o*.10, a, 2*r+.05, 2*r+.05, .065, tint=.92, seed=int(abs(at[0]*7)) % 90); q = _hole(at, o, v, r, deep); s.b.dig(q, k=.06); A = np.linspace(0, math.tau, 13)[:-1]; c = at-o*(deep-.06)
    s.m.poly(GLASS_, [c+(v*math.cos(t)+np.array([0, 0, math.sin(t)]))*(r+.05) for t in A], [(.5+.42*math.cos(t), .5+.42*math.sin(t)) for t in A], 1. if lit else .3)
    for x in (-.34, 0, .34): works.pole(s.m, c+o*.05+v*x*r*1.5+[0, 0, -math.sqrt(1-x*x*2)*r], c+o*.05+v*x*r*1.5+[0, 0, math.sqrt(1-x*x*2)*r], .022, WOOD, sides=5, caps=(False, False), seed=int(s.g.integers(99)))


def _tall(s, at, a, w, h, deep, lit, trim):
    o = np.array([math.cos(a), math.sin(a), 0.]); v = np.array([-o[1], o[0], 0]); yaw = a+math.pi/2; f = at-[0, 0, h/2]; s.b.put(clay.door(f+o*.02, yaw, w+.34, h+.17, .30, low=.17), k=.10)
    if trim: e = clay.door(f, yaw, w+.40, h+.20, .8, low=.20); s.b.rule(lambda C, n: e(C.astype('f4')) < 0, trim)
    rim(s.framed(o), f+o*.13, a, w+.05, h+.02, .07, foot=True, tint=.92, seed=int(abs(at[0]*7)) % 90); s.b.dig(clay.door(f+o*(.6-deep/2), yaw, w, h, 1.2+deep), k=.09); b = at-o*(deep-.05); Z = np.linspace(-h/2-.05, h/2+.05, 2); s.m.quad(GLASS_, *[b-v*x*(w/2+.05)+[0, 0, z] for x, z in ((1, Z[0]), (-1, Z[0]), (-1, Z[1]), (1, Z[1]))], [(.1, .05), (.9, .05), (.9, .95), (.1, .95)], 1. if lit else .35)
    cover.reed_wall(s.m, tuple((b+o*.07-v*w*.5)[:2]), tuple((b+o*.07+v*w*.5)[:2]), b[2]+h*.02, h*.5, FIBRE, ragged=.02, seed=int(abs(at[0]*9)) % 50); works.pole(s.m, b+o*.09-v*w*.55+[0, 0, h*.02], b+o*.09+v*w*.55+[0, 0, h*.02], .028, WOOD, sides=6, seed=3)


def _hole(at, o, v, r, deep):
    def f(P): q = P-at.astype('f4'); return np.maximum(np.hypot(q @ v.astype('f4'), q[:, 2])-r, np.abs(q @ o.astype('f4')+deep/2-.3)-deep/2-.3)
    e = r+deep+.4; return clay.Shape(f, at-e, at+e, True)


def _reed(p, seed=0):
    """Reed goes grey where rain runs and stays gold where it was mended; it greens in the wet hollows."""
    from lite.rock import _noise
    p = np.asarray(p, float)[None]; a, b = float(_noise(p, seed+31, 1.6, 2)[0]), float(_noise(p, seed+32, .5, 2)[0]); return np.array([1., .97, .92])*(1+.22*a+.16*b)*(np.array([.80, .90, .70]) if a+b*.5 < -.75 else np.array([1.12, 1.02, .82]) if a > .75 else 1.)


def roof(m, c, R, z, high, over=.8, collar=.42, seed=0, thick=.11, sag=.12, rafters=14, wall=None, cap=True, shag=0.):
    """A deep reed roof over a round plan R(angle), eave at z, its edge uneven, round at the shoulder. cap: a clay collar round its smoke hole."""
    g = np.random.default_rng(seed); w = [(n, g.uniform(0, math.tau), g.uniform(.4, 1)) for n in (3, 5, 7)]; wave = lambda a: sum(q*math.sin(n*a+p) for n, p, q in w)/3; deep = 1.+shag
    def f(u, t): a = math.tau*u; e = R(a)+over+.10*deep*wave(a); r = e*(1-t)+collar*.8*t; k = r/e; return np.array([c[0]+r*math.cos(a), c[1]+r*math.sin(a), z+high*(1-k**1.7)-sag*(1-t)**6+.05*deep*wave(a+t)*(1-t)-.16*shag*(1-t)**3])
    cover.thatch(m, f, FIBRE, course=.52, sheaf=.34, thick=thick*.52, seed=seed, col=1.15, fine=True, tint=lambda p: _reed(p, seed), out=lambda u, t: (.6*math.cos(math.tau*u), .6*math.sin(math.tau*u), 1.)); wall = R if wall is None else wall
    for i in range(rafters): a = math.tau*(i+g.uniform(-.15, .15))/rafters; p, q = f(a/math.tau, .02), f(a/math.tau, .42); works.pole(m, p-[0, 0, .13], q-[0, 0, .15], .055, WOOD, sides=5, seed=seed+i, caps=(True, False))
    A = np.linspace(0, math.tau, 15); craft.rope(m, [f(a/math.tau, .07)-[0, 0, .10] for a in A], .035, FIBRE, sides=5, tail=False)
    if cap: from kilns import collar as ring; ring(m, (c[0], c[1], z+high-.12), collar, .55, seed)
    A = np.linspace(0, math.tau, 13)[:-1]; m.hull([f(a/math.tau, t) for a in A for t in (.14, 1.)])          # its eave is reed: nobody walks into it; return f


def round_house(s, c, r, z, door, high=2.45, windows=(), band=None, bandz=1.45, rise=None, mat=None, trim=SLIP, reed=True, over=.8, leaf='Leaf', seed=None, uneven=.05, foot=True, shag=0., smoke=False):
    """A round house under a deep reed roof. c, r: middle and radius of its wall's foot. door: the angle its door looks out at. windows: more angles. rise: the roof's height. smoke: somebody's hearth is lit under it.
    Returns its plan and the door's row."""
    seed = s.seed*31+len(s.b.ops) if seed is None else seed; R = clay.outline(r, seed, uneven); lean = 1/14; s.b.put(clay.drum(c, r, z-.4, z+high+.25, lean, .28 if foot else .1, plan=R, soft=.2), k=.22)
    s.b.chart(Round(c, r, z-.3, z+high+.4, 1.3)); face = lambda a, h: np.array([c[0]+(R(a)-lean*(h+.4))*math.cos(a), c[1]+(R(a)-lean*(h+.4))*math.sin(a), z+h])
    if mat: s.b.rule(lambda C, n: (np.hypot(C[:, 0]-c[0], C[:, 1]-c[1]) < r*1.15+.4) & (C[:, 2] > z+.02) & (n[:, 2] < .8), *((mat, 1.) if isinstance(mat, str) else mat))
    if band:
        keep = [door, *windows]; s.b.band(Round(c, r, z, z+high, .7), z+bandz, .5, BANDS[band], BAND, where=lambda C, n: np.all([np.abs((np.arctan2(C[:, 1]-c[1], C[:, 0]-c[0])-a+math.pi) % math.tau-math.pi)*r > (1.05 if i == 0 else .6) for i, a in enumerate(keep)], 0))
    d = opening(s, [*face(door, 0)[:2], z], door, trim=trim, leaf=leaf)
    for a in windows: window(s, face(a, 1.62), a)
    earth.ring(s.m, c, R, z-.3, z+high, .9, [(door, 1.5)], lean=lean); o = np.array([math.cos(door), math.sin(door)]); s.m.solid((c[0]+o[0]*(R(door)-1.3), c[1]+o[1]*(R(door)-1.3), z+1.2), (1.2, 1.7, 2.6), door)
    if reed: roof(s.m, c, R, z+high-.12, rise or .62*r, over, seed=seed, shag=shag, thick=.11+.07*shag)
    if smoke: s.fire('smoke', (*c, z+high+(rise or .62*r)+.3)); s.fires[-1].update(light=False, why='smoke')
    return R, d


def dome(s, c, r, z, door=None, high=None, windows=(), band=None, smoke=True, leaf='Leaf', mat=None, trim=SLIP, sink=.35):
    """A low dome of one skin of clay, with no roof but itself. sink: how much of it is under the ground."""
    h = high or .85*r; q = clay.blob((*c, z-sink*h), (r, r, h*(1+sink))); s.b.put(q, k=.5); s.b.chart(Round(c, r*.95, z-.3, z+h+.2, r*.25, dome=True))
    if mat: s.b.rule(lambda C, n: (np.hypot(C[:, 0]-c[0], C[:, 1]-c[1]) < r*1.02) & (C[:, 2] > z+.05), mat)
    face = lambda a, y: np.array([c[0], c[1], z+y])+np.array([math.cos(a), math.sin(a), 0])*r*math.sqrt(max(0, 1-((y+sink*h)/(h*(1+sink)))**2))
    if band: s.b.band(Round(c, r*.93, z, z+h, .5), z+1.1, .5, BANDS[band], BAND, where=None if door is None else lambda C, n: np.abs((np.arctan2(C[:, 1]-c[1], C[:, 0]-c[0])-door+math.pi) % math.tau-math.pi)*r > 1.15)
    d = None
    if door is not None: o = np.array([math.cos(door), math.sin(door), 0]); p = np.r_[face(door, 1.1)[:2], z]; s.b.put(clay.door(p-o*.35, door+math.pi/2, 2.3, 2.62, 1.5, low=.3), k=.35); d = opening(s, p+o*.38, door, trim=trim, leaf=leaf, deep=.7)
    for a in windows: window(s, face(a, 1.4), a, .3)
    if smoke: from kilns import chimney; chimney(s, (c[0]+.2, c[1]+.1), z+h-.25, .8, .26)
    A = np.linspace(0, math.tau, 13)[:-1]
    for a, b in zip(A, np.roll(A, -1)):
        t = (a+(b-a) % math.tau/2)
        if door is not None and abs((t-door+math.pi) % math.tau-math.pi) < .30: continue
        s.m.hull([face(q, y)-np.array([math.cos(q), math.sin(q), 0])*d_ for q in (a, b) for y in (-.2, .5*h) for d_ in (0, .8)])
    s.m.hull([face(q, y) for q in A for y in (.5*h, .8*h)]); return face, d


def front(s, at, a, w=4.6, high=2.9, z=0., bay=.55, windows=(-1.55, 1.55), band=None, eave=True, leaf='Leaf', trim=SLIP, over=0., tall=False):
    """A house front in a bank: a swelling face of plaster with its door, under a lip of reed; the rooms go back into the hill. at: the middle of its foot, a: the way it looks."""
    o, v = np.array([math.cos(a), math.sin(a), 0.]), np.array([-math.sin(a), math.cos(a), 0.]); at = np.r_[np.asarray(at, float)[:2], z]; yaw = a+math.pi/2; body = clay.blob(at-o*1.2+[0, 0, .9], np.abs(o)*(1.2+bay)+np.abs(v)*w*.62+[0, 0, high*.86]+.01) if min(abs(o[0]), abs(o[1])) < .1 else clay.block(at-o*.7+[0, 0, high/2-.2], (w, 1.4+2*bay, high+.4), yaw, .45)
    s.b.put(clay.block(at-o*(1.2-bay)+[0, 0, high/2-.3], (w, 2.4, high+.6), yaw, .4), k=.4); del body; p = at+o*bay
    if band: s.b.band(clay.Along([p-v*w*.6, p+v*w*.6], .5, z, z+high), z+2.32 if high > 2.9 else z+1.35, .5, BANDS[band], BAND, where=lambda C, n: (n @ o > .5) & (np.abs((C-at) @ v) > (0 if high > 2.9 else 1.05)))
    d = opening(s, p-o*.02, a, trim=trim, leaf=leaf) if leaf else None
    for x in windows: window(s, p+v*x+[0, 0, 1.5 if tall else 1.6]-o*.02, a, .32 if tall else .30, tall=.95 if tall else 0.)
    for sg in (-1, 1): s.m.hull([p+v*sg*x-o*y+[0, 0, t] for x in (.76 if leaf else 0., w/2) for y in (0, 1.6) for t in (-.4, high)])
    s.m.solid((*(p-o*1.25)[:2], z+1.2), (1.6, 1.1, 2.8), yaw)
    if eave:
        g = np.random.default_rng(int(abs(at[0]*31+at[1]*17))); f = lambda u, t: p+v*(u-.5)*(w+1.0+over)*(1-.10*t)+o*(.95+over*.5-(1.75+over)*t)*(1-.45*(2*u-1)**2)+[0, 0, high-.16-.10*over+(.62+.25*over)*math.sin(t*1.5)-.42*(2*u-1)**2-(.05+.05*over)*math.sin(9*u+at[0])]
        cover.thatch(s.m, f, FIBRE, course=.46, sheaf=.34, thick=.075, seed=int(g.integers(99)), fine=True, tint=lambda p: _reed(p, 7), out=(*(o[:2]*.6), 1.))
        for x in np.linspace(-.44, .44, max(7, round(w*1.5))): q = f(.5+x, .03); works.pole(s.m, q-[0, 0, .13], q-o*1.5+[0, 0, .30], .05, WOOD, sides=5, seed=int(x*90)+50, caps=(True, False))
    if eave and over > .3:          # an eave that comes out so far stands on posts
        E = [f(.5+x, .05)-[0, 0, .10] for x in (-.40, -.17, .17, .40)]
        for i, q in enumerate(E): works.pole(s.m, [q[0], q[1], z-.4], q, .085, WOOD, sides=7, seed=i+70); s.m.solid((q[0], q[1], z+q[2]/2-z/2), (.18, .18, q[2]-z), 0)
        for q, r_ in zip(E, E[1:]): works.pole(s.m, q-[0, 0, .04], r_-[0, 0, .04], .06, WOOD, sides=6, seed=77, taper=1.)
    return p, d


def tower(s, c, r, z, high, door=None, lean=(0, 0), rim=.22, mouth=.55, windows=(), poles=0, band=None, stair=None, leaf='Leaf', soot=False):
    """A hollow tower or neck of clay, open at the top, leaning a little if you like. poles: how many stand out under its rim to hang cloth from.
    stair: (angle at its foot, way) of a stair that winds up its outside."""
    c = np.asarray(c, 'f4'); L = np.asarray(lean, 'f4')
    def f(P):
        h = P[:, 2]-z; q = np.clip(h/high, 0, 1); x, y = P[:, 0]-c[0]-L[0]*q, P[:, 1]-c[1]-L[1]*q; R = r*(1-.34*q)+.35*np.exp(-np.maximum(h, 0)/.6)+rim*np.exp(-((h-high+.25)/.32)**2); return clay.smax(np.hypot(x, y)-R, np.maximum(h-high, -.8-h), .22)
    e = r+.6+np.abs(L); s.b.put(clay.Shape(f, (*(c-e), z-.8), (*(c+e), z+high)), k=.45); t = c+L; s.b.dig(clay.Shape(lambda P: np.maximum(np.hypot(P[:, 0]-t[0], P[:, 1]-t[1])-r*mouth, z+high-1.6-P[:, 2]), (*(t-r), z+high-1.6), (*(t+r), z+high+.5)), k=.12); s.b.chart(Round(c+L/2, r*.85, z-.2, z+high, 1.1+np.abs(L).max()))
    at = lambda a, h: np.array([*(c+L*h/high), z+h])+np.array([math.cos(a), math.sin(a), 0])*(r*(1-.34*h/high)+.35*math.exp(-h/.6)); s.m.hull([at(a, h) for a in np.linspace(0, math.tau, 13)[:-1] for h in (0, high)]) if door is None else earth.ring(s.m, c, lambda a: r+.15, z-.3, z+2.4, .8, [(door, 1.5)])
    if band: s.b.band(Round(c+L*.4, r*.9, z, z+high, .8), z+high*.42, .5, BANDS[band], BAND)
    d = opening(s, [*at(door, 1.)[:2], z], door, leaf=leaf) if door is not None else None
    if door is not None: s.m.hull([at(a, h) for a in np.linspace(0, math.tau, 13)[:-1] for h in (2.4, high)])
    for a, h in windows: window(s, at(a, h), a, .26)
    for i in range(poles):
        a = math.tau*i/max(poles, 1)+.4; p = at(a, high-.75); o = np.array([math.cos(a), math.sin(a), 0]); works.pole(s.m, p-o*.4, p+o*2.05+[0, 0, .12], .07, WOOD, sides=6, seed=i)
    if soot: s.soot.append((*t, z+high-1.8, 1.2))
    if stair: a0, way = stair; earth.stair(s, *earth.climb(tuple(c), r, z+min(high-2.4, 4.4), a0, way, z, fall=.05, w=1.0, out=.0), z0=z-.6, fall=.0)
    return at, d


def mud_mouth(s, at, a, z=0., w=3.4, h=2.3, deep=3.2, low=.4, lip=.5, eye=False):
    """The Paatru's way in: a wide wet mouth under a swollen lip, no higher than it must be, going down. low: how far its floor lies under the ground before it."""
    o, v = np.array([math.cos(a), math.sin(a), 0.]), np.array([-math.sin(a), math.cos(a), 0.]); at = np.r_[np.asarray(at, float)[:2], z]; A = np.linspace(.12, math.pi-.12, 9)
    if eye:          # wider than high, pointed at its corners like an eye half shut, its brow swollen over it
        for x in np.linspace(-1, 1, 11): q = 1-abs(x)**1.7; s.b.put(clay.blob(at+v*(w/2+.15)*x+[0, 0, max(.05, (h-.05)*q)+.10]+o*(.35*q-.1), (lip+.25*q, lip+.25*q, lip*(.75+.35*q))), k=.5)
        for x in np.linspace(-.9, .9, 7): s.b.put(clay.blob(at+v*(w/2)*x+[0, 0, -.16+.36*abs(x)**1.4]+o*(.45-.20*abs(x)), (lip*1.35, lip*1.3, .26)), k=.35)          # a lower lip, swollen at its corners and low where feet go
        line = [at+o*1.8+[0, 0, .02], at-o*.4+[0, 0, -low*.4], at-o*deep+[0, 0, -low]]; s.b.dig(clay.tunnel(line, w, h, p=1.45), k=.16); return line
    for t in A: s.b.put(clay.blob(at+v*(w/2+.10)*math.cos(t)+[0, 0, (h+.05)*math.sin(t)-.15]+o*.1*math.sin(t*5), (lip+.12, lip+.12, lip*(.9+.2*math.sin(t*7)))), k=.4)
    line = [at+o*1.6+[0, 0, -low*.1], at-o*.4+[0, 0, -low*.4], at-o*deep+[0, 0, -low]]; s.b.dig(clay.tunnel(line, w, h, p=2.3), k=.14); return line


# ---------------------------------------------------------------- the leaves that hang in them: models of their own
def leaf(kind='plank', w=1.5, h=2.3, seed=3):
    """A door for a round-topped opening, its foot at 0, its face to -y, hung on its left. plank: split boards on two battens with a peg handle; mat: woven reed on a frame of cane."""
    m = Mesh(); W, H = w-.06, h-.04; A = np.linspace(0, math.pi, 13); g = Polygon([(-W/2, .02), (W/2, .02)]+[(W/2*math.cos(t), H-W/2+W/2*math.sin(t)) for t in A]); flat = Mesh(); up = pitch(math.pi/2)
    if kind == 'plank':
        cover.boards_over(flat, g, (0, 1), 0., WOOD, .23, .055, .80, seed=seed, over=(0, 0)); m.add(moved(flat, up, (0, -.0, 0)))
        for z in (.42, 1.62): craft.member(m, (-W/2+.06, -.035, z), (W/2-.06, -.035, z), .055, .15, WOOD, 'beam0', col=.62, seed=seed+int(z*9), arris=.008)
        for z in (.42, 1.62):
            for x in (-.5, -.17, .17, .5): craft.pin(m, (x, -.03, z), (x, -.078, z), .017, WOOD, 'end', sides=6, heads=(False, True), col=.95)
        craft.member(m, (.52, -.075, 1.02), (.52, -.075, 1.30), .05, .05, WOOD, 'beam1', col=.95, seed=4); [craft.member(m, (.52, -.01, z), (.52, -.075, z), .04, .04, WOOD, 'beam1', col=.8, seed=5) for z in (1.05, 1.27)]
    else:
        pts = np.array(g.exterior.coords)[:-1]; rows = np.linspace(.03, H-.03, 12); half = lambda z: W/2 if z < H-W/2 else math.sqrt(max((W/2)**2-(z-H+W/2)**2, .0025)); cover.mat_over(m, [[(x*half(z), -.012, z) for x in np.linspace(-1, 1, 7)] for z in rows[::-1]], FIBRE, 0., .0, hem=False, out=(0, -1, 0)); path = [(x*.985, 0, z) for x, z in pts]; path = [*path, path[0]]
        for p, q in zip(path, path[1:]):
            if math.dist(p, q) > .05: works.pole(m, p, q, .034, WOOD, sides=6, seed=int(abs(p[0]*50)), taper=1., caps=(False, False))
        for z in (.75, 1.45): works.pole(m, (-half(z), .03, z), (half(z), .03, z), .026, WOOD, sides=6, seed=int(z*9)); [craft.bind(m, (x*half(z)*.97, .015, z), (1, 0, 0), .036, 3, FIBRE, .010) for x in (-1, 1)]
    m.boxes = []; m.solid((0, 0, H/2), (W, .10, H)); return m
