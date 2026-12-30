"""How the fort's rooms are built: the Legion's low vault on red tile ribs and squat piers, the beam-and-board rooms beside it, deep round windows
with the keepers' reed in them, a bay of vault that fell and was closed with poles and matting. From ../studies/inside.jpg.

A room is drawn in its own metres: floor at 0, the door wall to the south, the two lots of a range either side of x = 0. `Cell.turn` says how it
lies in the world. Every piece is drawn in place; `solids` are what a body meets, `rows` are what room.json says."""
import math, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent/'build'))
from kit import *
from masons import IRON, STONES, onestone, patch, noise
from carpentry import SPAR, REED, ROPE, BOARDS, trunk, bind, boards, beam, twoface, _rng
from mending import _q, tube, V3
from lite import craft
from lite.mesh import Mesh, Face
from lite.parts import outline, opening, panel
import skins
OPEN = skins.OPEN; cell = skins.cell


def bind(m, at, axis, w, n=4, r=.018, h=None, up=(0, 0, 1), close=True):
    """Cord round a joint, seen from a metre: every turn modelled, and the end tucked and left hanging."""
    craft.turns(m, at, axis, w, h or w, n, r, ROPE, up=up); f, x, y = craft.frame(np.asarray(at, float), np.asarray(at, float)+np.asarray(axis, float), up); p = np.asarray(at, float)+x*(w/2+r)+f*r*.5
    tube(m, [p-y*(h or w)*.3, p+x*r*.6, p+x*r*.5+f*r*1.5+V3(0, 0, -max(.05, r*4))], [r*.8, r*.8, r*.5], 'reed', 'rope', 4, .9)


def forged(m, a, b, w, h, col, foot=.0, stock=SPAR, row='edge'):
    """A plain bar of iron or strap of leather: one flat patch of the sheet, so that no wood grain shows; `foot`: how much rust has crept up from its lower end."""
    t = Mesh(); craft.member(t, V3(*a), V3(*b), w, h, stock, row, arris=0, col=1.); col = np.asarray(col, float)*np.ones(3); z = sorted((a[2], b[2]))
    for k, (P, UV, N, *_ ) in t.merged().items():
        P = np.asarray(P).reshape(-1, 3, 3); c = UV.reshape(-1, 2).mean(0); u = c+(UV.reshape(-1, 3, 2)-c)*.015; q = np.clip((P[..., 2]-z[0])/max(z[1]-z[0], .05), 0, 1)[..., None]; m.tris(k, P, u, col*(1-foot*(1-q))+np.array([.44, .22, .11])*foot*(1-q))
RED = np.array([1.30, .80, .63]); GREY = np.array([.98, .97, .95]); PARTY = .5; DEEP = .56; UP = 3.3; RUN = .27


class Cell:
    def __init__(self, id, turn=0.):
        self.id = id; self.turn = turn; self.pieces = {}; self.solids = []; self.lights = []; self.fires = []; self.reserves = []; self.uses = []; self.walls = []; self.doors = []; self.rooms = []; self.checks = {}; self.routes = {}; self.views = {}; self.things = []; self.free = []; self.leaves = []; self.gates = []
    def p(self, name): return self.pieces.setdefault(name, Mesh())
    def solid(self, c, size, yaw=0., tilt=0.):          # middle, size, turn; tilt: a ramp that climbs along its own x
        a, b, s, t = math.cos(yaw), math.sin(yaw), math.sin(tilt), math.cos(tilt); self.solids.append((np.array(c, float), np.array(size, float), np.array([[a*t, -b, -a*s], [b*t, a, -b*s], [s, 0, t]])))


# ---- stone ----------------------------------------------------------------------------------------------------------------------------------
def tone(z0=0., top=3.2, lift=1.):
    """Indoor stone: damp and dark at the foot, smoke under the vault, uneven between."""
    def f(P): P = np.asarray(P, float); h = P[..., 2]-z0; k = lift*(1.02+.10*noise(P*1.7)-.34*np.clip(1-h/.9, 0, 1)**1.4-.20*np.clip((h-top+1.1)/1.1, 0, 1)); w = np.clip(1-h/.8, 0, 1)[..., None]; return k[..., None]*(1-w*np.array([.20, .06, .26]))
    return f


def slabbed(m, P, d, mat='ashlar', col=1., e=.022, seed=0, u=None, back=False):
    """A cut stone from its face outline P (ccw as it is seen), standing d proud: worn edges, its sides, no back."""
    P = np.asarray(P, float); n = np.cross(P[1]-P[0], P[2]-P[1]); n /= np.linalg.norm(n); g = np.random.default_rng(seed+int(abs(P.sum())*97) % 9973); c = P.mean(0); ax = P[1]-P[0]; ax = ax/np.linalg.norm(ax); ay = np.cross(n, ax); u = g.uniform(0, 1, 2) if u is None else u; t = mesh.TILE.get(mat, 1.); col = np.asarray(col, float)*g.uniform(.84, 1.10); sc = np.array([1/t, 1/t])
    if mat == 'ashlar': wx, wy = np.ptp((P-c)@ax), np.ptp((P-c)@ay); u, sc = onestone(g, max(wx, .02), max(wy, .02)); u = u-np.array([((P-c)@ax).max()+((P-c)@ax).min(), ((P-c)@ay).max()+((P-c)@ay).min()])/2*sc          # one cut stone shows one stone of the sheet
    uv = lambda Q: np.stack([(Q-c)@ax*sc[0]+u[0], (Q-c)@ay*sc[1]+u[1]], -1); N = len(P)
    I = np.array([p+(c-p)/np.linalg.norm(c-p)*e*g.uniform(.8, 1.7) for p in P])+n*(d+g.uniform(-.004, .004, (N, 1))); O = P+n*max(d-e*.7, .001); m.poly(mat, I, uv(I), col)
    for i in range(N):
        j = (i+1) % N; s = np.cross(P[j]-P[i], n); s = s/max(np.linalg.norm(s), 1e-9); k = (s+n); k /= np.linalg.norm(k); w = uv(np.array([I[i], I[j]])); mid = uv(c[None])[0]; far = lambda q, m_: q+(mid-q)*min(.8, m_/max(np.linalg.norm(c-P[i]), .02))          # an edge and a side show the same stone going on, at its own size: never the joint beside it, never a smear
        _q(m, mat, [O[i], O[j], I[j], I[i]], [far(w[0], e), far(w[1], e), w[1], w[0]], col*.94, [k, k, n, n]); _q(m, mat, [P[i], P[j], O[j], O[i]], [far(w[0], e+d), far(w[1], e+d), far(w[1], e), far(w[0], e)], col*.62, [s]*4)


def blockstone(m, c, size, yaw=0., mat='ashlar', col=1., seed=0, e=.03, skip=''):
    """One dressed stone standing on the middle of its foot c."""
    x, y, z = np.asarray(size, float)/2; ux = V3(math.cos(yaw), math.sin(yaw), 0); uy = V3(-ux[1], ux[0], 0); uz = V3(0, 0, 1); c = np.asarray(c, float)+uz*z
    for k, (n, a, b, dn, da, db) in dict(f=(-uy, ux, uz, y, x, z), b=(uy, -ux, uz, y, x, z), r=(ux, uy, uz, x, y, z), l=(-ux, -uy, uz, x, y, z), t=(uz, ux, uy, z, x, y)).items():
        if k not in skip: o = c+n*(dn-e); slabbed(m, [o-a*da-b*db, o+a*da-b*db, o+a*da+b*db, o-a*da+b*db], e, mat, col, e*.75, seed+ord(k))


def pier(C, m, x, y, w, d, h, seed=0, shaft=True, sides=''):
    """A squat pier: a plinth, courses that do not quite line up, a cap wider than itself."""
    g = np.random.default_rng(seed); z = 0.; blockstone(m, (x, y, 0), (w+.14, d+.14, .22), 0, col=GREY*.8, seed=seed, skip=sides); z = .22; k = 0
    while z < h-.30: t = min(g.uniform(.28, .42), h-.16-z); t = h-.16-z if h-.16-z-t < .16 else t; blockstone(m, (x+g.uniform(-.008, .008), y+g.uniform(-.008, .008), z), (w, d, t-.008), g.uniform(-.008, .008), col=GREY*(.82+.2*min(1, z)), seed=seed+k, skip='t'+sides); z += t; k += 1
    blockstone(m, (x, y, h-.16), (w+.16, d+.16, .17), 0, col=GREY*1.02, seed=seed+31, e=.045, skip=sides); C.solid((x, y, h/2), (w+.06, d+.06, h))


def floor(C, m, x0, x1, y0, y1, z=0., seed=0, hole=None, solid=True):
    """Flags laid in rows, no two alike, worn hollow along the ways; earth in the joints."""
    g = np.random.default_rng(seed); m.quad('court', V3(x0, y0, z-.035), V3(x1, y0, z-.035), V3(x1, y1, z-.035), V3(x0, y1, z-.035), [(x0/2, y0/2), (x1/2, y0/2), (x1/2, y1/2), (x0/2, y1/2)], .42); y = y0; tint = tone(z-1.2, 9)
    while y < y1-.05:
        d = min(g.uniform(.50, .82), y1-y); d = y1-y if y1-y-d < .3 else d; x = x0-g.uniform(0, .4)
        while x < x1-.02:
            w = g.uniform(.55, 1.12); a, b = max(x, x0), min(x+w, x1); x += w
            if b-a < .12: continue
            j = g.uniform(.006, .018, 4); q = [V3(a+j[0], y+j[1], z-.03), V3(b-j[2], y+j[0], z-.03), V3(b-j[1], y+d-j[3], z-.03), V3(a+j[3], y+d-j[2], z-.03)]; c = np.array([.92, .90, .86])*(.86+.20*noise(np.array([a*2, y*2, 0.])))*g.uniform(.85, 1.1); slabbed(m, q, .030+g.uniform(-.006, .006), 'ashlar', c, .024, seed)
        y += d
    for p, q, n in (((x0, y1), (x1, y1), V3(0, -1, 0)), ((x1, y0), (x0, y0), V3(0, 1, 0)), ((x0, y0), (x0, y1), V3(1, 0, 0)), ((x1, y1), (x1, y0), V3(-1, 0, 0))): L = math.dist(p, q)/3; _q(m, 'ashlar', [V3(*p, z-.045), V3(*q, z-.045), V3(*q, z+.012), V3(*p, z+.012)][::1], [(0, .1), (L, .1), (L, .12), (0, .12)], GREY*.45, [n]*4)          # the wall goes down past the flags
    if solid: C.solid(((x0+x1)/2, (y0+y1)/2, z-.15), (x1-x0+1., y1-y0+1., .3))


def surround(m, f, o, w=.26, out=.035, col=GREY, red=False, jambs=True):
    """The cut stones round an opening: voussoirs over it, jamb stones long and short by turns."""
    g = np.random.default_rng(int(o[:, 0].sum()*31) % 997); pts = np.roll(o, -1, 0); L = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]; at = lambda s: np.array([np.interp(s, L, pts[:, 0]), np.interp(s, L, pts[:, 1])]); cx = o[:, 0].mean(); top = o[:, 1].max(); wide = np.ptp(o[:, 0]); spring = top-wide/2; n = max(5, round(L[-1]/(.22 if red else .30))); S = np.linspace(0, L[-1], n+1)
    def outw(s): p = at(s); d = V3(p[0]-cx, max(p[1]-spring, 0), 0)[:2]; return d/max(np.hypot(*d), 1e-9)
    for i in range(n):
        a, b = S[i]+.006, S[i+1]-.006; h = at((a+b)/2)[1] > spring; k = w*(1. if h else (1.35, .8)[i % 2])*g.uniform(.95, 1.05); mid = [at((a+b)/2)] if h else []; A, B = at(a), at(b); oa, ob = outw(a), outw(b); om = outw((a+b)/2); Q = [A, A+oa*k, *([mid[0]+om*k*1.01] if h else []), B+ob*k, B, *mid]; P = f.at([q[0] for q in Q], [q[1] for q in Q], 0.)
        if not h and not jambs: continue
        slabbed(m, P, out, 'ashlar', (RED if red else col)*g.uniform(.88, 1.08), .016, i)


def cover(C, m, f, holes, mat, tint, step=1.7, rows=(.32, 1.5), solid=True, thick=.5, proud=0, foot=True, seed=0):
    """A wall seen from inside, in pieces that carry its weather, some stones standing out of it, and what a body meets."""
    H = [0, *[r for r in rows if r < f.H-.4], f.H]; S = np.linspace(0, f.L, max(1, round(f.L/step))+1); os = [h['o'] for h in holes]; g = np.random.default_rng(seed+int(f.L*100)); y = f.yaw()
    for a, b in zip(S, S[1:]):
        for c, d in zip(H, H[1:]): panel(m, f, mat, os, c, d, a, b, tint)
    clear = lambda a, b, c, d: all(b < o[:, 0].min()-.36 or a > o[:, 0].max()+.36 or c > o[:, 1].max()+.34 or d < o[:, 1].min()-.2 for o in os)
    for k in range(0):          # no odd stones laid over the courses: they cut the wall's own joints
        w, t = g.uniform(.34, .72), g.uniform(.20, .34); s, h = g.uniform(.05, max(.06, f.L-w-.05)), g.uniform(.34, max(.4, f.H-t-.5))
        if clear(s, s+w, h, h+t): q = f.at([s, s+w, s+w, s], [h, h, h+t, h+t], 0.); slabbed(m, q, g.uniform(.014, .034), 'ashlar', tint(q.mean(0))*g.uniform(.86, 1.08), .02, k)
    if foot:          # a course of footing stones, broken at the doors
        s = 0.
        while s < f.L-.03:
            w = min(g.uniform(.5, .95), f.L-s); w = f.L-s if f.L-s-w < .25 else w; a, b = s, s+w; s += w
            for o in os:
                if o[:, 1].min() < .05: l, r = o[:, 0].min()-.02, o[:, 0].max()+.02; a, b = (r, b) if l <= a < r else (a, b); a, b = (a, l) if l < b <= r else (a, b)
            if b-a > .1: q = f.at([a+.005, b-.005, b-.005, a+.005], [0, 0, .20, .20], 0.); slabbed(m, q, .055, 'ashlar', GREY*.66, .022, 5)
    if solid:
        cut = sorted((h['o'][:, 0].min(), h['o'][:, 0].max(), h['o'][:, 1].max()) for h in holes if h.get('through')); s = 0.
        put = lambda a, b, c, d: b-a > .03 and d-c > .03 and C.solid(f.at((a+b)/2, (c+d)/2, -thick/2), (b-a, thick, d-c), y)
        for a, b, t in cut: put(s, a, 0, f.H); put(a, b, t-.02, f.H); s = b
        put(s, f.L, 0, f.H)


def window(C, f, s, y=1.05, w=.85, t=1.35, screen=True, lit=True, name='Windows', deep=DEEP, room=None, bars=False, use=True):
    """A round window in the thickness of the wall: a splayed reveal, a worn sill, a glazed grille, and reed strips hung before it."""
    m = C.p(name); g = np.random.default_rng(int(s*77)); o1, o2 = outline('round', s, y-.12, w+.42, t+.36, 4), outline('round', s, y, w, t, 4); A, B = f.at(o1[:, 0], o1[:, 1]), f.at(o2[:, 0], o2[:, 1], -deep); n = len(o1); run = 0.
    for i in range(n):
        j = (i+1) % n; d = np.linalg.norm(A[j]-A[i]); nn = np.cross(A[j]-A[i], B[i]-A[i]); c = np.append(o1.mean(0), 0); nn = nn/np.linalg.norm(nn); mid = f.at(s, y+t/2, -deep/2); nn = nn if nn@(mid-A[i]) > 0 else -nn; _q(m, 'ashlar', [A[i], A[j], B[j], B[i]], [(run/3, .1), ((run+d)/3, .1), ((run+d)/3, .3), (run/3, .3)], [GREY*.95]*2+[GREY*(1.05 if lit else .7)]*2, [nn]*4); run += d
    lo, hi = o2.min(0), o2.max(0); m.poly('paneglass', B, cell(OPEN['win_grille'], (o2-lo)/(hi-lo)), [1.25, 1.3, 1.35] if lit else .5); surround(m, f, o1)
    q = f.at([s-w/2-.36, s+w/2+.36, s+w/2+.36, s-w/2-.36], [y-.30]*2+[y-.13]*2, 0.); slabbed(m, q, .10, 'ashlar', GREY*.98, .03, 3)          # the sill, a stone the width of the opening
    top = [f.at(s-w/2-.34, y-.135, .10), f.at(s+w/2+.34, y-.135, .10), f.at(s+w/2+.2, y-.125, -.02), f.at(s-w/2-.2, y-.125, -.02)]; m.quad('ashlar', *top, None, 1.05)
    for x in np.linspace(s-w/2+.14, s+w/2-.14, 4 if bars else 3): a, b = f.at(x, y, -deep+.09), f.at(x, y+t-.02-(abs(x-s)/w)**2*w*.9, -deep+.09); craft.member(m, a, b, .026, .026, IRON, 'bar', col=.8)
    if screen:          # reed split and sewn to three cords, rolled part way up
        half = lambda h: (w+.30)/2 if h < y+t+.18-(w+.3)/2 else math.sqrt(max(0, ((w+.30)/2)**2-(h-(y+t+.18-(w+.3)/2))**2)); h0 = y+(.02 if screen is True else screen); h = h0+.10; va, vb = REED.v('reed', .2), REED.v('reed', .32)
        while h < y+t+.12:
            r = half(h+.03)-.01; dz = g.uniform(-.006, .006); th = g.uniform(.020, .030)
            if r > .06: q = [f.at(s-r, h+dz, -.24), f.at(s+r, h-dz, -.24), f.at(s+r, h-dz+th, -.235), f.at(s-r, h+dz+th, -.235)]; u = g.uniform(0, 1); twoface(m, q, [(u, va), (u+r, va), (u+r, vb), (u, vb)], g.uniform(.8, 1.15), .7)
            h += .047
        for x in (-.3, 0, .3): craft.rope(m, [f.at(s+x*w, h0+.06, -.225), f.at(s+x*w, y+t*.62+.1, -.225), f.at(s+x*w, y+t-.05+.16*(x == 0), -.225)], .008, ROPE, sides=3, tail=False)
        tube(m, [f.at(s-w/2-.10, h0+.05, -.23), f.at(s, h0+.035, -.23), f.at(s+w/2+.10, h0+.05, -.23)], .045, row='mat', n=6, col=.95)
    if lit: C.lights.append(dict(at=f.at(s, y+t*.55, -deep+.16).tolist(), colour=[.78, .90, 1.], watts=26., radius=3.2, kind='daylight', room=room, size=.30))
    if use: C.walls.append(dict(window=True, at=f.at(s, y+t/2, 0).tolist(), w=w+.42, t=t+.36))
    return dict(o=o1)


def doorway(C, f, s, slot=None, room=None, w=1.2, t=2.2, name='Doors', leaf=True, deep=.42, sill=True):
    """The way in: a cut arch, the leaf set back in it, a threshold worn in the middle."""
    m = C.p(name); o = outline('round', s, 0., w+.10, t+.06, 4); opening(m, f, o, deep, 'ashlar', back=False, col=.92, inner=.62); surround(m, f, o, .30, .045)
    if sill: q = [f.at(s-w/2-.03, 0, -deep), f.at(s+w/2+.03, 0, -deep), f.at(s+w/2+.03, 0, .16), f.at(s-w/2-.03, 0, .16)]; q = [p-V3(0, 0, .012) for p in q]; slabbed(m, q, .026, 'ashlar', GREY*.92, .02, 8)
    back = f.at(o[:, 0], o[:, 1], -deep-.02); m.poly('openings', back, cell(OPEN['dark'], (o-o.min(0))/np.ptp(o, 0)), .12)
    if leaf: C.leaves.append((slot, f.at(s, 0, -deep+.09), f.yaw())); C.solid(f.at(s, t/2, -deep-.1), (w+.1, .3, t), f.yaw())
    if slot: a = f.yaw(); C.doors.append(dict(slot=slot, room=room, position=[*f.at(s, 0, -.26), a+math.pi], arrival=[*f.at(s, 0, 1.0), a+math.pi], width=w, height=t))
    return dict(o=o, through=True)


def leaf(w=1.2, t=2.2):
    """A door leaf seen from inside, on the middle of its foot: boards on ledges, strap hinges, a bar that drops in iron hooks."""
    m = Mesh(); k = 6; o = lambda x: t-w/2+math.sqrt(max((w/2)**2-x*x, .0))
    for i in range(k):
        a, b = -w/2+w*i/k+.004, -w/2+w*(i+1)/k-.004; h = min(o(a), o(b)) if abs(a)*abs(b) else t; g = np.random.default_rng(i); z = lambda x: max(o(x), t-w/2+.02); row = BOARDS[i % 4]; va, vb = SPAR.v(row, .1), SPAR.v(row, .9); u = g.uniform(0, 1); c = g.uniform(.75, 1.0); d = .008*(i % 2)
        _q(m, 'spar', [V3(a, -.03-d, 0.02), V3(b, -.03-d, 0.02), V3(b, -.03-d, z(b)), V3(a, -.03-d, z(a))], [(u, va), (u, vb), (u+z(b)/2, vb), (u+z(a)/2, va)], [c*.6, c*.6, c, c], [V3(0, -1, 0)]*4)
    for h in (.32, 1.12, 1.78): r = min(w/2-.05, math.sqrt(max(0, (w/2)**2-max(0, h+.08-(t-w/2))**2))-.04); craft.member(m, V3(-r, -.065, h), V3(r, -.065, h), .05, .13, SPAR, 'beam0', arris=0, col=.8); [craft.pin(m, V3(x, -.05, h), V3(x, -.100, h), .012, IRON, 'worn', 5, (False, True)) for x in np.linspace(-r+.1, r-.1, 4)]
    for h in (.52, 1.55): forged(m, (-w/2+.01, -.047, h), (w/2-.22, -.047, h), .016, .065, np.array([.17, .16, .16])); [craft.pin(m, V3(x, -.045, h), V3(x, -.064, h), .011, IRON, 'worn', 5, (False, True)) for x in np.linspace(-w/2+.08, w/2-.28, 5)]
    craft.member(m, V3(-w/2-.02, -.12, 1.30), V3(w/2+.02, -.12, 1.27), .09, .07, SPAR, 'beam1', col=.95); [craft.member(m, V3(x, -.05, 1.22), V3(x, -.17, 1.22), .05, .014, IRON, 'strap', col=.8) for x in (-w/2+.12, w/2-.12)]
    A = np.linspace(0, math.tau, 9); tube(m, [V3(.40+.06*math.cos(a), -.075, 1.02+.06*math.sin(a)) for a in A], .009, 'spar', 'edge', 4, .35)
    return m


def archway(C, name, x0, x1, y, w, t, z=0., red=True, room=None):
    """A way through a wall that runs along y, from x0 to x1: its lining and its ring of tile on both faces. Gives the hole for a face that starts at `start` along y."""
    m = C.p(name); o = outline('round', 0., 0., w, t, 4); g = np.random.default_rng(int(y*10) % 97)
    for i in range(1, len(o)):
        j = (i+1) % len(o); a, b = o[i], o[j]; P = [V3(x0, y+a[0], z+a[1]), V3(x0, y+b[0], z+b[1]), V3(x1, y+b[0], z+b[1]), V3(x1, y+a[0], z+a[1])]; n = V3(0, -(a[0]+b[0])/2, max(0, 0)-(max((a[1]+b[1])/2-(t-w/2), 0))); n /= max(np.linalg.norm(n), 1e-9); k_ = max(1, round(math.dist(a, b)/.36)); nw = max(1, round(abs(x1-x0)/.55))
        for r_ in range(k_):          # its lining: cut stones turned into the opening, joints broken course by course
            L0, L1 = (P[0]+(P[1]-P[0])*r_/k_, P[3]+(P[2]-P[3])*r_/k_), (P[0]+(P[1]-P[0])*(r_+1)/k_, P[3]+(P[2]-P[3])*(r_+1)/k_); cut = [0, *([.5+.14*(-1)**(i+r_)] if nw > 1 else []), 1]
            for f0, f1 in zip(cut, cut[1:]): Q = [L0[0]+(L0[1]-L0[0])*f0, L1[0]+(L1[1]-L1[0])*f0, L1[0]+(L1[1]-L1[0])*f1, L0[0]+(L0[1]-L0[0])*f1]; k2 = g.uniform(0, .022); Q = [p+n*k2 for p in Q]; slabbed(m, Q if np.cross(Q[1]-Q[0], Q[2]-Q[1])@n > 0 else Q[::-1], .030, 'ashlar', GREY*g.uniform(.68, .96), .024, i*7+r_)
        _q(m, 'ashlar', P, [(.45, .48), (.46, .48), (.46, .49), (.45, .49)], GREY*.35, [n]*4)
    q = [V3(x0-.14, y-w/2-.02, z-.030), V3(x1+.14, y-w/2-.02, z-.030), V3(x1+.14, y+w/2+.02, z-.030), V3(x0-.14, y+w/2+.02, z-.030)]; [_q(m, 'ashlar', [V3(x0, y+s*(w/2-.004), z-.06), V3(x1, y+s*(w/2-.004), z-.06), V3(x1, y+s*(w/2-.004), z+.03), V3(x0, y+s*(w/2-.004), z+.03)], [(0, .1), (.33, .1), (.33, .13), (0, .13)], GREY*.5, [V3(0, -s, 0)]*4) for s in (-1, 1)]; slabbed(m, q, .034, 'ashlar', GREY*.85, .03, 4)
    return lambda f, flip=False: dict(o=outline('round', abs(y-f.bl[1]), 0., w, t, 4), through=True)


# ---- the vault ------------------------------------------------------------------------------------------------------------------------------
def rib(m, P, side, w=.24, d=.20, col=RED, seed=0, every=.27):
    """A rib of moulded tile along P, its belly down: each voussoir a hair out of line with the next."""
    P = np.asarray(P, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(4, round(L[-1]/every)); at = lambda s: np.array([np.interp(s, L, P[:, k]) for k in range(3)]); g = np.random.default_rng(seed); side = np.asarray(side, float)
    for i in range(n):
        a, b = L[-1]*i/n+.006, L[-1]*(i+1)/n-.006; pa, pb = at(a), at(b); t = (pb-pa)/np.linalg.norm(pb-pa); dn = np.cross(t, side); dn = dn if dn[2] < 0 or abs(dn[2]) < 1e-6 else -dn; dn /= np.linalg.norm(dn); c = col*g.uniform(.74, 1.12); u = g.uniform(0, 1); e = d*g.uniform(.94, 1.06); s = [(-w/2, 0), (-w/2, e*.55), (-w*.28, e), (w*.28, e), (w/2, e*.55), (w/2, 0)]; run = 0
        for (x0, y0), (x1, y1) in zip(s, s[1:]):
            nn = side*(y1-y0)*0+(side*(x0+x1)+dn*(y0+y1)*1.2); nn /= np.linalg.norm(nn); l = math.dist((x0, y0), (x1, y1)); _q(m, 'ashlar', [pa+side*x0+dn*y0, pb+side*x0+dn*y0, pb+side*x1+dn*y1, pa+side*x1+dn*y1], [(u, run), (u+(b-a)/3, run), (u+(b-a)/3, run+l/3), (u, run+l/3)], c*(.7 if y0*y1 == 0 else 1.), [nn]*4); run += l/3


def vault(C, name, x0, x1, y0, y1, ny, spring, rise, fallen=None, n=6, seed=0):
    """Cross vaults, one bay wide and ny deep. fallen: (bay, side) of the web that came down: side 0 south, 1 east, 2 north, 3 west."""
    webs, ribs = C.p(name+'Web'), C.p(name+'Ribs'); hx, hy = (x1-x0)/2, (y1-y0)/ny/2; T = np.sin(np.linspace(-math.pi/2, math.pi/2, 2*n+1)); arch = lambda u: spring+rise*np.sqrt(np.maximum(0, 1-u*u)); cx = (x0+x1)/2; shade_ = lambda P: np.array([.80, .79, .78])*(1.0+.13*noise(np.asarray(P)*2.1)[..., None]-.16*np.clip((np.asarray(P)[..., 2:]-spring-rise*.6)/rise, 0, 1))
    for b in range(ny):
        cy = y0+hy*(2*b+1)
        for k, (ax, sg) in enumerate((('y', -1), ('x', 1), ('y', 1), ('x', -1))):
            K = 5; V = np.array([[abs(u)+(1-abs(u))*j/K for u in T] for j in range(K+1)]); U = np.broadcast_to(T, V.shape); Z_ = np.broadcast_to(arch(T), V.shape); P = np.stack([cx+U*hx, cy+sg*V*hy, Z_], -1) if ax == 'y' else np.stack([cx+sg*V*hx, cy+U*hy, Z_], -1); h = hx if ax == 'y' else hy; s = np.r_[0, np.cumsum(np.hypot(np.diff(T)*h, np.diff(arch(T))))]
            for j in range(K):
                for i in range(2*n):
                    if fallen == (b, k) and j >= 1 and 3 <= i < 2*n-3+(j % 2)*0 and (j, i) not in ((1, 3), (K-1, 2*n-4), (1, 2*n-4)): continue
                    q = [P[j, i], P[j, i+1], P[j+1, i+1], P[j+1, i]]; W = [(s[i]/4, V[j, i]*(hy if ax == 'y' else hx)/4+.3*k), (s[i+1]/4, V[j, i+1]*(hy if ax == 'y' else hx)/4+.3*k), (s[i+1]/4, V[j+1, i+1]*(hy if ax == 'y' else hx)/4+.3*k), (s[i]/4, V[j+1, i]*(hy if ax == 'y' else hx)/4+.3*k)]
                    um = T[[i, i+1, i+1, i]]; N = [(-V3(um_*0, 0, 1)-(V3(1, 0, 0) if ax == 'y' else V3(0, 1, 0))*np.clip(um_/max(math.sqrt(max(1-um_*um_, .02)), .15)*rise/h, -4, 4)) for um_ in um]; N = [v/np.linalg.norm(v) for v in N]; q = np.array(q); keep = np.linalg.norm(q[0]-q[3]) > 1e-6 or np.linalg.norm(q[1]-q[2]) > 1e-6
                    if keep: _q(webs, 'bond', list(q), W, list(shade_(q)), N)
            if fallen == (b, k): mend(C, name, P, T, cx, cy, sg, ax, hx, hy, spring, rise)
        for sx in (-1, 1): d = [V3(cx+u*hx, cy+sx*u*hy, arch(u)+.02) for u in T]; v = V3(-sx*hy, hx, 0); rib(ribs, d, v/np.linalg.norm(v), .20, .15, RED*.95, seed+b*7+sx)
        blockstone(ribs, (cx, cy, spring+rise-.23), (.34, .34, .20), math.pi/4, col=GREY*.95, seed=b, skip='t'); C.p(name+'Ribs').quad('ashlar', *[V3(cx+a*.17*math.sqrt(1), cy+c*.17, spring+rise-.23) for a, c in ((0, -1.41), (-1.41, 0), (0, 1.41), (1.41, 0))], None, .8)
    for b in range(ny+1): y = y0+2*hy*b; i = .10 if b == 0 else -.10 if b == ny else 0; rib(ribs, [V3(cx+u*hx, y+i, arch(u)+.02) for u in T], V3(0, 1, 0), .30 if 0 < b < ny else .22, .22, RED, seed+b)
    for b in range(ny):
        for x, i in ((x0, .10), (x1, -.10)): rib(ribs, [V3(x+i, y0+hy*(2*b+1)+u*hy, arch(u)+.02) for u in T], V3(1, 0, 0), .22, .18, RED*.95, seed+20+b)
    for b in range(ny+1):          # what the ribs stand on
        for x, s in ((x0, 1), (x1, -1)): e = (.21 if b == 0 else -.21 if b == ny else 0); pier(C, C.p(name+'Piers'), x+s*.20, y0+2*hy*b+e, .42, .42 if e else .46, spring, seed+b*3+(s > 0), sides='l' if s > 0 else 'r')
    return lambda x, y: max(float(arch((x-cx)/hx)), float(arch(((y-y0) % (2*hy)-hy)/hy)))


def mend(C, name, P, T, cx, cy, sg, ax, hx, hy, spring, rise):
    """The fallen web: its broken lip, poles pushed up under it, a mat laid over them, and the dark above."""
    m = C.p('Mending'); g = np.random.default_rng(7); q = lambda u, v, z: V3(cx+u*hx, cy+sg*v*hy, z) if ax == 'y' else V3(cx+sg*v*hx, cy+u*hy, z); top = spring+rise
    w = [q(-.72, .20, top+.10), q(.72, .20, top+.10), q(.72, 1., top-.02), q(-.72, 1., top-.02)]; _q(m, 'spar', [p+V3(0, 0, .22) for p in w], [(0, .05), (1.4, .05), (1.4, .45), (0, .45)], .16, [V3(0, 0, -1)]*4)
    A = lambda u: spring+rise*math.sqrt(max(0, 1-u*u)); h = hx if ax == 'y' else hy; K = 5; va, vb = REED.v('mat', .03), REED.v('mat', .97); X = np.sin(np.linspace(-math.pi/3.4, math.pi/3.4, 13)); S = np.r_[0, np.cumsum(np.hypot(np.diff(X)*h, np.diff([A(x) for x in X])))]          # mats bent to the line the web had, sewn in widths, from rib to wall
    for j in range(K):
        at = lambda i, k, l: q(X[i], abs(X[i])+(1-abs(X[i]))*k/K, A(X[i])+.030+.012*l); f = g.uniform(0, 1); c = (.80, 1., .88, 1.06, .84)[j]
        for i in range(12): _q(m, 'reed', [at(i, j, 0), at(i+1, j, 0), at(i+1, j+1.06, 1), at(i, j+1.06, 1)], [(f+S[i]/2, va), (f+S[i+1]/2, va), (f+S[i+1]/2, vb), (f+S[i]/2, vb)], c, [V3(-X[i_]*.8, 0, -1)/math.hypot(X[i_]*.8, 1) if ax == 'y' else V3(0, -X[i_]*.8, -1)/math.hypot(X[i_]*.8, 1) for i_ in (i, i+1, i+1, i)])
    for u in (-.52, -.18, .20, .54): a, b = q(u, abs(u)+.02, A(u)-.02), q(u, .97, A(u)-.02); trunk(m, a, b, .036, .030, .9, 6)          # laths from the cross rib to the wall rib
    for v in (.42, .66, .88):          # green poles bent under them, each end let into the side of a rib
        U = np.linspace(-v, v, 9); P = [q(u, v+.03*math.sin(3*u+v*9), A(u)-.085) for u in U]; tube(m, P, [.040, .043, .045, .046, .046, .045, .043, .041, .037], 'spar', 'beam1', 7, .95); [bind(m, q(u, v+.03*math.sin(3*u+v*9), A(u)-.055), (P[5]-P[4]), .115, 4, .013) for u in (-.18, .20, *((-.52, .54) if v > .6 else ()))]


# ---- timber ---------------------------------------------------------------------------------------------------------------------------------
def under(m, x0, x1, y0, y1, z, along='x', w=.27, col=.62, seed=0, hole=None):
    """The boards of the floor above, seen from below."""
    g = np.random.default_rng(seed); L0, L1, W0, W1 = (x0, x1, y0, y1) if along == 'x' else (y0, y1, x0, x1); n = max(1, round((W1-W0)/w)); E = np.linspace(W0, W1, n+1)
    for a, b in zip(E, E[1:]):
        runs = [(L0, L1)]
        if hole: h = hole if along == 'x' else (hole[2], hole[3], hole[0], hole[1]); runs = [(L0, h[0]), (h[1], L1)] if h[2]-.05 < (a+b)/2 < h[3]+.05 else runs
        for l0, l1 in runs:
            if l1-l0 < .05: continue
            row = BOARDS[int(g.integers(4))]; va, vb = SPAR.v(row, .04), SPAR.v(row, .96); u = g.uniform(0, 1); c = col*g.uniform(.72, 1.12); p = [(l0, a), (l1, a), (l1, b), (l0, b)]; dz = g.uniform(0, .010); P = [V3(*(q if along == 'x' else q[::-1]), z+dz) for q in p]; _q(m, 'spar', P, [(u, va), (u+(l1-l0)/2, va), (u+(l1-l0)/2, vb), (u, vb)], c, [V3(0, 0, -1)]*4)


def ceiling(C, name, x0, x1, y0, y1, z=2.98, hole=None, every=1.05, corbel=True, top=UP, seed=0, w=.22, h=.26, at=None):
    """Hewn beams on stone corbels, joists let in over them, the boards above; and those boards' upper face for the room over it."""
    m = C.p(name); n = max(2, round((x1-x0)/every)); X = np.linspace(x0, x1, n+1)[1:-1] if at is None else at; under(m, x0, x1, y0, y1, z+.02, 'x', seed=seed, hole=hole)
    for i, x in enumerate(X):
        parts = [(y0, y1)]
        if hole and hole[0]-.1 < x < hole[1]+.1: parts = [(y0, hole[2]), (hole[3], y1)]
        for a, b in parts:
            if b-a > .25: beam(m, V3(x, a-.02, z-h/2), V3(x, b+.02, z-h/2), w, h, .86, arris=.018)
        if corbel:
            for y, s in ((y0, 1), (y1, -1)):
                if not (hole and hole[0]-.1 < x < hole[1]+.1): blockstone(m, (x, y+s*.13, z-h-.22), (.26, .28, .22), 0, col=GREY*.85, seed=i, skip='t')
    if not hole: _q(m, 'spar', [V3(x0-.1, y0-.1, z+.045), V3(x0-.1, y1+.1, z+.045), V3(x1+.1, y1+.1, z+.045), V3(x1+.1, y0-.1, z+.045)], [(0, .1), (1, .1), (1, .12), (0, .12)], .12, [V3(0, 0, -1)]*4)          # the dark over the joints
    if not hole: [beam(m, V3(*p, z-.03), V3(*q, z-.03), .16, .15, .70) for p, q in (((x0, y0), (x1, y0)), ((x0, y1), (x1, y1)), ((x0, y0), (x0, y1)), ((x1, y0), (x1, y1)))]          # wall plates close the head of the wall
    if hole:
        a, b, c, d = hole
        for p, q in (((a, c), (b, c)), ((a, d), (b, d)), ((a, c), (a, d))): beam(m, V3(*p, z-.09), V3(*q, z-.09), .14, .20, .8)
    f = C.p(name+'Boards'); g = [(x0, x1, y0, y1)] if not hole else [(x0, hole[0], y0, y1), (hole[0], x1, y0, hole[2]), (hole[0], x1, hole[3], y1), (hole[1], x1, hole[2], hole[3])]
    if hole: [_q(m, 'spar', [V3(a, c, z+.045), V3(a, d, z+.045), V3(b, d, z+.045), V3(b, c, z+.045)], [(0, .1), (1, .1), (1, .12), (0, .12)], .12, [V3(0, 0, -1)]*4) for a, b, c, d in g if b-a > .02 and d-c > .02]          # no light between the boards
    for i, (a, b, c, d) in enumerate(g):
        if b-a > .05 and d-c > .05: boards(f, (a, c), (1, 0), (0, 1), b-a, d-c, top-.008, .26, .05, .84, seed+i, .008, 0., under=False, pegs=False); C.solid(((a+b)/2, (c+d)/2, top-.16), (b-a+.02, d-c+.02, .32))


def stair(C, name, x, y, L, z0, z1, w=1.0, dir=1, rail=-1, along='y', treads=None):
    """A timber flight: strings, treads let into them with worn noses, risers open, a rail with a rope to it."""
    m = C.p(name); n = treads or round((z1-z0)/.235); u = V3(0, dir, 0) if along == 'y' else V3(dir, 0, 0); s = V3(1, 0, 0) if along == 'y' else V3(0, 1, 0); o = V3(x, y, z0); r = (z1-z0)/n; go = L/n; g = np.random.default_rng(3)
    for k in (-1, 1): a, b = o+s*k*(w/2-.035)+V3(0, 0, .0)-u*.10, o+s*k*(w/2-.035)+u*(L-.02)+V3(0, 0, z1-z0-.16); craft.member(m, a+V3(0, 0, .02), b, .065, .26, SPAR, 'beam0', col=.8)
    for i in range(n-1): c = o+u*(go*(i+.55))+V3(0, 0, r*(i+1)-.025); craft.member(m, c-s*(w/2-.01), c+s*(w/2-.01), go+.045, .05, SPAR, BOARDS[i % 4], arris=.014, col=g.uniform(.82, 1.05), seed=i, up=(0, 0, 1))
    if rail:
        k = s*rail*(w/2-.04); P = [o+k+u*t*L+V3(0, 0, t*(z1-z0)) for t in (.04, .5, .97)]; [trunk(m, p, p+V3(0, 0, 1.0), .042, .036, .9, 6) for p in P]; trunk(m, P[0]+V3(0, 0, .93)-u*.1, P[2]+V3(0, 0, .93)+u*.1, .034, .03, 1.0, 6); craft.rope(m, craft.sag(P[0]+V3(0, 0, .52), P[1]+V3(0, 0, .52), .05, 5)+craft.sag(P[1]+V3(0, 0, .52), P[2]+V3(0, 0, .52), .05, 5)[1:], .014, ROPE, sides=4, tail=False); [bind(m, p+V3(0, 0, .92), (0, 0, 1), .10, 4, .012) for p in P]
    H = math.hypot(L, z1-z0); th = math.atan2(z1-z0, L); mid = o+u*(L/2)+V3(0, 0, (z1-z0)/2); yaw = math.atan2(u[1], u[0]); C.solid(mid-V3(0, 0, .10/math.cos(th)), (H, w, .20), yaw, th)
    if rail: C.solid(mid+s*rail*(w/2-.04)+V3(0, 0, .5), (H, .07, .95), yaw, th)
    C.routes[name] = [[*(o-u*.5)], [*o], [*mid], [*(o+u*L+V3(0, 0, z1-z0))], [*(o+u*(L+.45)+V3(0, 0, z1-z0))]]


def railing(C, name, pts, z, h=1.0):
    m = C.p(name)
    for a, b in zip(pts, pts[1:]):
        a, b = V3(*a, z), V3(*b, z); L = np.linalg.norm(b-a); n = max(1, round(L/1.1)); [trunk(m, a+(b-a)*t, a+(b-a)*t+V3(0, 0, h+.05), .045, .04, .9, 6) for t in np.linspace(0, 1, n+1)]; trunk(m, a+V3(0, 0, h-.03), b+V3(0, 0, h-.03), .035, .032, 1., 6); trunk(m, a+V3(0, 0, .11), b+V3(0, 0, .11), .034, .031, .92, 5); q0, q1 = REED.v('mat', .97), REED.v('mat', .03); e = [a+V3(0, 0, .12), b+V3(0, 0, .12), b+V3(0, 0, .86), a+V3(0, 0, .86)]; twoface(m, e, [(0, q0), (L/2, q0), (L/2, q1), (0, q1)], .9)
        c = (a+b)/2+V3(0, 0, h/2); C.solid(c, (L, .09, h), math.atan2(*(b-a)[[1, 0]]))


def rafters(C, name, x0, x1, y0, y1, eave, ridge, every=1.15, trusses=2, seed=0):
    """The roof over an upper room: boards on rafters, a purlin each side, tied trusses."""
    m = C.p(name); ym = (y0+y1)/2; g = np.random.default_rng(seed); n = 7
    for s, ye in ((-1, y0), (1, y1)):
        d = V3(0, ym-ye, ridge-eave); L = np.linalg.norm(d); nn = np.cross(V3(1, 0, 0), d)*(1 if s > 0 else -1); nn = nn/np.linalg.norm(nn); nn = nn if nn[2] < 0 else -nn
        for i in range(n): a, b = V3(0, ye, eave)+d*i/n, V3(0, ye, eave)+d*(i+1)/n; row = BOARDS[int(g.integers(4))]; va, vb = SPAR.v(row, .04), SPAR.v(row, .96); u = g.uniform(0, 1); c = .58*g.uniform(.75, 1.1); _q(m, 'spar', [V3(x0, 0, 0)+a, V3(x1, 0, 0)+a, V3(x1, 0, 0)+b, V3(x0, 0, 0)+b], [(u, va), (u+(x1-x0)/2, va), (u+(x1-x0)/2, vb), (u, vb)], c, [nn]*4)
        for x in np.arange(x0+.35, x1-.2, every*.62): beam(m, V3(x, ye, eave)+nn*.06, V3(x, ym, ridge)+nn*.06, .09, .12, .72, ends=False)
        beam(m, V3(x0, ye, eave)+d*.5+nn*.18, V3(x1, ye, eave)+d*.5+nn*.18, .15, .15, .8, ends=False)
        beam(m, V3(x0, ye-s*.08, eave-.05), V3(x1, ye-s*.08, eave-.05), .16, .16, .8, ends=False)
    beam(m, V3(x0, ym, ridge-.12), V3(x1, ym, ridge-.12), .13, .20, .8, ends=False)
    for x in np.linspace(x0, x1, trusses+2)[1:-1]:
        beam(m, V3(x, y0-.05, eave+.02), V3(x, y1+.05, eave+.02), .18, .22, .9, arris=.016); beam(m, V3(x, ym, eave+.12), V3(x, ym, ridge-.18), .15, .15, .9, ends=False)
        for s, ye in ((-1, y0), (1, y1)): beam(m, V3(x, ye-s*.15, eave+.14), V3(x, ym-s*.02, ridge-.26), .14, .16, .85, ends=False); beam(m, V3(x, ym, eave+.32), V3(x, (ym+ye*1.2)/2.2, eave+(ridge-eave)*.50), .10, .10, .85, ends=False)
        c = V3(x, ym, eave+.02); r = .013; W, H = .09+r*.8, .11+r*.8; Q = [(-W, -H), (W, -H), (W, H), (-W, H)]
        craft.rope(m, [c+V3(q[0], (k+j/4-2.5)*r*2.1, q[1]) for k in range(5) for j, q in enumerate(Q)]+[c+V3(-W, 2.5*r*2.1, -H), c+V3(0, 2.5*r*2.1, -H)], r, ROPE, sides=5, tail=False)          # five turns of cord about the tie, corner to corner


def gable(C, name, f, eave, ridge, mat, tint):
    """The pointed head of an end wall; f is that wall."""
    m = C.p(name); L = f.L; P = f.at([0, L, L/2], [f.H, f.H, f.H], 0.); P[2, 2] = P[0, 2]+ridge-eave; m.poly(mat, P, f.uv(np.array([0, L, L/2]), np.array([f.H, f.H, f.H+ridge-eave]), mat), tint(P))


# ---- light ----------------------------------------------------------------------------------------------------------------------------------
def lantern():
    """An iron cage lantern of the Legion's, horn in its sides, a reed cord wound where the ring wore through. Hangs from its origin."""
    m = Mesh(); w, h = .11, .26; z = -.42
    craft.member(m, V3(0, 0, 0), V3(0, 0, -.06), .05, .014, IRON, 'strap'); A = np.linspace(0, math.tau, 9); tube(m, [V3(.035*math.cos(a), 0, -.085+.035*math.sin(a)) for a in A], .007, 'metal' if False else 'spar', 'edge', 4, .25)
    m.poly('metal', [V3(-w-.03, -w-.03, z), V3(-w-.03, w+.03, z), V3(w+.03, w+.03, z), V3(w+.03, -w-.03, z)], [(0, .3), (.2, .3), (.2, .4), (0, .4)], .7); top = V3(0, 0, z+h+.16)
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): craft.member(m, V3(a*w, b*w, z), V3(a*w, b*w, z+h), .020, .020, IRON, 'bar'); craft.member(m, V3(a*(w+.03), b*(w+.03), z+h), top, .018, .010, IRON, 'bar', col=.9)
    for a, b, c, d in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1)):
        p, q = V3(a*w, b*w, 0), V3(c*w, d*w, 0); n = V3((a+c)/2, (b+d)/2, 0)
        for t in (z+.01, z+h-.01): craft.member(m, p+V3(0, 0, t), q+V3(0, 0, t), .022, .018, IRON, 'bar')
        _q(m, 'lampglass', [p*.93+V3(0, 0, z+.02), q*.93+V3(0, 0, z+.02), q*.93+V3(0, 0, z+h-.02), p*.93+V3(0, 0, z+h-.02)], [*cell(OPEN['win_amber'], np.array([(.1, .1), (.4, .1), (.4, .6), (.1, .6)]))], 1.2, [n]*4)
        e = [p*1.27+V3(0, 0, z+h), q*1.27+V3(0, 0, z+h), top]; k = np.cross(e[1]-e[0], e[2]-e[0]); k = k/np.linalg.norm(k); m.tris('metal', np.array([e if k@n > 0 else e[::-1]]), np.array([[(0, .3), (.2, .3), (.1, .42)]]), .75)
    bind(m, V3(0, 0, -.075), (0, 0, 1), .035, 4, .008); return m


def hang(C, id, at, foot, room, watts=70., radius=4.6):
    """A lantern hung from `at` so that its foot stands at `foot`."""
    at = V3(*at); top = foot+.42; m = C.p('Lamps'); m.add(lantern(), (at[0], at[1], top)); craft.member(m, V3(*at[:2], at[2]), V3(*at[:2], at[2]-.05), .09, .09, IRON, 'strap')
    if at[2]-top > .05: craft.rope(m, [at+V3(0, 0, 0), (at+V3(at[0], at[1], top))/2+V3(.004, 0, 0), V3(at[0], at[1], top-.02)], .012, ROPE, sides=5, tail=False)
    C.fires.append(dict(id=id, kind='lantern', at=[float(at[0]), float(at[1]), foot+.10], fixture='Lamps', room=room, light=True)); C.lights.append(dict(at=[float(at[0]), float(at[1]), foot+.14], colour=[1., .72, .45], watts=watts*1.35, radius=radius, kind='lantern', room=room, size=.07))
