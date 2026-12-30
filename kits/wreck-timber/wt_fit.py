"""The inside of the wreck-timber kit: the lining and floors of any hull, and the fixed fittings of people who live in one.

`inside` lines the same Lines the outside was cut from. Fittings stand on z = 0 with their back at y = 0 and their front to -y, so they go against a
wall or a hull's side; `lean` tips a back to the round of her side. What a player picks up is never here: it is the game's own thing, laid by furnish.json.
Tried first and left: the held bunks and tables of Skyrim and the mods are farm furniture with four legs, which stands off a round side and slides on a slope.
"""
from wt_parts import *  # noqa: F401,F403
from wt_dress import *  # noqa: F401,F403
from wt_parts import BR, D, F, FE, G, GD, GL, N, O, NET, SALTW, TARW, arr, Z, timber, plank
import math
import numpy as np


def inside(L, P, x0, x1, z0=0., z1=None, holes=(), ribs=True, st=None, strake=.30, step=hull.STEP, seed=0, thick=.10, rib=(.17, .19), lost=None, solid=True, floor=None, broken=0.):
    """The lining of a hull between two frames and two heights, with her ribs standing in the room. z0, z1: numbers. st: the lining's stock."""
    m = Mesh(); st = st or O; z1 = float(L.top(0)) if z1 is None else z1; q0, q1 = max(0, min(L.q(x, z0) for x in (x0, 0, x1))-.01), max(L.q(x, z1) for x in (x0, 0, x1)); hull.planking(m, L, st, x0, x1, holes=holes, only_in=True, strake=strake, step=step, q0=q0, q1=min(1, q1), thick=thick, seed=seed+20, lost=lost, tints=P.lining)
    if ribs: hull.ribs(m, L, P.trim, np.arange(math.ceil((x0+.2)/hull.STEP), math.floor((x1-.2)/hull.STEP)+1)*hull.STEP, max(z0, .02), z1, *rib, off=thick+rib[1]/2-.03, seed=seed, n=11, holes=holes, broken=broken)
    if solid: hull.solids(m, L, x0, x1, whole=False, holes=holes, rail=False, inn=.24, upto=z1)
    return m


def bunk(P, l=2.05, w=.90, z=.52, over=None, board=True, drawers=True, seed=0):
    """A berth, made up (`berth` in wt_dress.py)."""
    return berth(P, l, w, z-.06, over and over-.06, None, drawers, seed)


def hammock(P, a, b, sag=.62, w=.95, seed=0, row=None):
    """A sailcloth hammock between two points, each an iron eye let into the rib, post or beam that stands there, ropes fanned at each end. `rib_at` gives the points."""
    m = Mesh(); a, b = np.asarray(a, float), np.asarray(b, float); u = b-a; L = np.linalg.norm(u); u /= L; v = craft.unit(np.cross(Z, u)); S = np.linspace(.12, .88, 15); Tt = np.linspace(-1, 1, 9); c = lambda s: a+(b-a)*s-Z*4*sag*s*(1-s); row = row or P.sail; e = lambda s: (1-abs(2*(s-.5)/.76)**4*.45)
    W = np.array([[c(s)+v*t*w/2*e(s)*.80+Z*(.20*t*t*e(s)+.02*math.sin(s*31+t*3)) for t in Tt] for s in S]); uv = np.stack(np.broadcast_arrays((S*L/D.metres)[:, None], D.v(row, np.linspace(.05, .92, 9))[None]), -1); m.grid(D.mat, W, uv, (.80+.2*np.abs(Tt))[None]*np.ones((15, 1)), True)
    for s, p in ((0, eye(m, a, u*[1, 1, .3], s=1.1)), (-1, eye(m, b, -u*[1, 1, .3], s=1.1))):
        k = c(.035 if s == 0 else .965)
        for t in range(0, 9, 2): craft.rope(m, [W[s, t], (W[s, t]+k)/2+Z*.01, k], .007, P.fibre, sides=3, tail=False)
        craft.rope(m, [k, (k+p)/2-Z*.02, p], .018, P.fibre, sides=5)
    return m


def stove(P, pipe=2.6, s=1.):
    """A ship's stove on a slab of slate-lined board, rails round its top so that no pan slides, its pipe going up. Its front looks to -y, its fire is `shut` behind the door's bars."""
    m = Mesh(); I = P.metal; b = Mesh(); w, d, h = .84*s, .60*s, .56*s
    plank(b, (-.62*s, -.35*s, .03), (.62*s, -.35*s, .03), .90*s, .06, TARW, seed=1, col=.6)
    for x in (-1, 1):
        for y in (-1, 1): craft.bent(b, [(x*w*.40, y*d*.38-d*.55, .28), (x*w*.47, y*d*.46-d*.55, .16), (x*w*.45, y*d*.44-d*.55, .06)], .055, .06, I, 'bar', up=(1, 0, 0), arris=.006)
    c = arr(0, -d*.55, .26+h/2); X, Y, H = w/2, d/2, h/2
    for n, o, q in (((0, -1, 0), (1, 0, 0), (X, H, Y)), ((0, 1, 0), (-1, 0, 0), (X, H, Y)), ((1, 0, 0), (0, 1, 0), (Y, H, X)), ((-1, 0, 0), (0, -1, 0), (Y, H, X))): n, o = arr(*n), arr(*o); b.quad(I.mat, *[c+n*q[2]+o*i*q[0]+Z*j*q[1] for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, float(I.v('plate', .05))), (q[0]*3, float(I.v('plate', .05))), (q[0]*3, float(I.v('plate', .95))), (0, float(I.v('plate', .95)))], .9)
    for z, o, t in ((c[2]+H, .05, .05), (c[2]-H, .03, .045)): craft.member(b, (-X-o, c[1], z), (X+o, c[1], z), d+2*o, t, I, 'plate', arris=.008)
    f = c[1]-Y; zf = c[2]+.03*s; q = lambda x0, x1, z0, z1, y, c_: b.quad(G.mat, (x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1), [(.05, .05), (.15, .05), (.15, .15), (.05, .15)], c_)          # one bed of coals behind a hung door of bars
    q(-.15*s, .15*s, zf-.12*s, zf-.02*s, f-.006, (1., .42, .12)); q(-.15*s, .15*s, zf-.02*s, zf+.11*s, f-.006, (.62, .17, .05))
    for z in (-.145, .13): craft.member(b, (-.20*s, f-.03, zf+z*s), (.20*s, f-.03, zf+z*s), .05, .055*s, I, 'bar', arris=.006, col=1.1)
    for x in (-.18, .18): craft.member(b, (x*s, f-.03, zf-.17*s), (x*s, f-.03, zf+.155*s), .05*s, .05, I, 'bar', arris=.006, col=1.1, up=(0, 1, 0))
    for i in range(6): x = (-.125+.05*i)*s; craft.member(b, (x, f-.03, zf-.13*s), (x, f-.03, zf+.12*s), .018, .022, I, 'bar', arris=.003, up=(0, 1, 0))
    for z in (-.12, .10): craft.member(b, (-.20*s, f-.058, zf+z*s), (.05*s, f-.058, zf+z*s), .008, .032, I, 'strap', arris=.002); craft.turned(b, (-.215*s, f-.045, zf+z*s-.035), Z, [(0, .017), (.07, .017)], I, 'bar', 7)
    craft.member(b, (.14*s, f-.055, zf), (.27*s, f-.075, zf-.02), .018, .022, I, 'bar', arris=.004); craft.member(b, (-.17*s, f-.02, c[2]-H*.78), (.17*s, f-.02, c[2]-H*.78), .03, .085*s, I, 'plate', arris=.006); craft.turned(b, (0, f-.03, c[2]-H*.78), (0, -1, 0), [(0, .012), (.03, .012), (.035, .022), (.05, .018)], I, 'bar', 7)          # the ash drawer
    t = c[2]+H+.025
    for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)): craft.member(b, (x*X, c[1]+y*Y, t), (x*X, c[1]+y*Y, t+.11), .02, .02, I, 'worn', arris=.003)
    R = [(-X, c[1]-Y, t+.10), (X, c[1]-Y, t+.10), (X, c[1]+Y, t+.10), (-X, c[1]+Y, t+.10)]
    for p, q in zip(R, R[1:]+R[:1]): craft.member(b, p, q, .016, .02, I, 'worn', arris=.003)
    craft.turned(b, (X*.45, c[1]+Y*.25, t), Z, [(0, .11), (.05, .10), *[q_ for f_ in (.24, .47, .70) for q_ in ((pipe*f_, .085), (pipe*f_+.008, .100), (pipe*f_+.045, .100), (pipe*f_+.053, .085))], (pipe-t, .085)], I, 'plate', 9, cap=False)
    b.shade(lambda P_, N_: np.ones((len(P_), 3))*np.array([.62, .50, .44]) if len(P_) else 1.) if False else [rows.__setitem__(i, (V, U, C*np.array([.36, .32, .30]), N_)) for k_, rows in b.parts.items() if k_ == I.mat for i, (V, U, C, N_) in enumerate(rows)]          # fired and rusted
    m.add(b); m.solid(c, (w, d, h+.1)); m.solid((0, -.35*s, .03), (1.24*s, .9*s, .06)); return m


def chart_table(P, l=1.7, w=.92, h=.80, seed=0):
    """A captain's table: a thick top with a raised lip against the roll, turned legs lagged to the deck, a rack of pigeon-holes under one end for rolled charts."""
    m = Mesh(); [plank(m, (-l/2, -w/2+(i+.5)*w/4, h-.025), (l/2, -w/2+(i+.5)*w/4, h-.025), w/4-.004, .05, O, seed=i+seed, col=1.02) for i in range(4)]
    for s in (-1, 1): plank(m, (-l/2-.03, s*(w/2+.012), h+.0), (l/2+.03, s*(w/2+.012), h+.0), .028, .105, P.trim, seed=2); plank(m, (s*(l/2+.012), -w/2, h+.0), (s*(l/2+.012), w/2, h+.0), .028, .105, P.trim, seed=3)
    for x in (-1, 1):
        for y in (-1, 1): p = arr(x*(l/2-.13), y*(w/2-.12), 0); craft.turned(m, p, Z, [(0, .06), (.04, .065), (.07, .04), (.20, .05), (.34, .062), (.46, .04), (.52, .06), (h-.07, .058)], P.trim, 'beam1', 8); craft.member(m, p+Z*.012, p+Z*.03, .17, .17, P.metal, 'plate', arris=.003)
    for y in (-1, 1): plank(m, (-l/2+.16, y*(w/2-.12), h-.12), (l/2-.16, y*(w/2-.12), h-.12), .035, .13, P.trim, seed=4)
    x0, x1 = l/2-.62, l/2-.18
    for i in range(4): x = x0+(x1-x0)*i/3; plank(m, (x, 0, h-.44), (x, 0, h-.06), .025 if 0 else w-.34, .02, O, seed=i, up=(1, 0, 0), arris=0)
    for z in (h-.44, h-.25): plank(m, (x0, 0, z), (x1, 0, z), w-.32, .02, O, seed=6, arris=0)
    m.solid((0, 0, h-.03), (l, w, .06)); m.solid((0, 0, h/2-.05), (l-.2, w-.2, h-.12)); return m


def shelf(P, l=1.6, d=.30, boards=(.95, 1.36, 1.77), lip=.055, seed=0, back=True, z0=None):
    """Shelves between two cheeks with a lip along the front of each, so that nothing walks off in a sea. d takes a book, a jug or a helm (.30)."""
    m = Mesh(); top = boards[-1]+.36; lo = boards[0]-.12 if z0 is None else z0
    for s in (-1, 1): plank(m, (s*l/2, -d/2, lo), (s*l/2, -d/2, top), d, .035, P.trim, seed=s+2, up=(1, 0, 0)); m.solid((s*l/2, -d/2, (lo+top)/2), (.04, d, top-lo))
    for i, z in enumerate(boards): plank(m, (-l/2, -d/2, z-.015), (l/2, -d/2, z-.015), d, .03, O, seed=i+seed); plank(m, (-l/2, -d+.012, z+lip/2), (l/2, -d+.012, z+lip/2), .02, lip+.03, P.trim, seed=i+4); m.solid((0, -d/2, z-.015), (l, d, .03))
    if back: [plank(m, (-l/2, -.012, z), (l/2, -.012, z), .02, .28, O, seed=int(z*9), col=.75) for z in np.arange(lo+.14, top, .29)]
    plank(m, (-l/2-.04, -d/2, top+.01), (l/2+.04, -d/2, top+.01), d+.05, .035, P.trim, seed=8); return m


def locker(P, l=1.4, d=.46, h=.46, seed=0):
    """A bench along her side with a lifting lid: a seat, a store, a step."""
    m = Mesh(); [plank(m, (-l/2, -d+.02, h*(i+.5)/2-.02), (l/2, -d+.02, h*(i+.5)/2-.02), .035, h/2-.02, O, seed=i+seed) for i in range(2)]; [plank(m, (s*l/2, 0, h/2-.02), (s*l/2, -d, h/2-.02), .035, h-.04, P.trim, seed=3) for s in (-1, 1)]; [plank(m, (-l/2-.03, -(i+.5)*(d+.04)/2, h-.02), (l/2+.03, -(i+.5)*(d+.04)/2, h-.02), (d+.04)/2-.004, .04, O, seed=i+5+seed, col=1.05) for i in range(2)]
    for x in (-l*.3, l*.3): craft.member(m, (x, -d*.2, h+.004), (x, -d-.03, h+.004), .05, .008, P.metal, 'strap', arris=.002)
    m.solid((0, -d/2, h/2), (l, d, h)); return m


def counter(P, l=2.6, w=.62, h=1.02, seed=0, name=4):
    """A counter made of hatch covers on casks' heads: planked front, a name board nailed along it, a foot rope."""
    m = Mesh(); n = round(l/.30); g = np.random.default_rng(seed)
    for i in range(n): plank(m, (-l/2+(i+.5)*l/n, -w+.04, .02), (-l/2+(i+.5)*l/n, -w+.04, h-.06), l/n-.008, .045, P.hull, seed=i+seed, up=(0, 1, 0), col=g.uniform(.75, 1.02))
    for i in range(3): plank(m, (-l/2-.08, -w-.06+(i+.5)*(w+.12)/3, h-.03), (l/2+.08, -w-.06+(i+.5)*(w+.12)/3, h-.03), (w+.12)/3-.004, .06, O, seed=i+2, col=1.02)
    for s in (-1, 1): timber(m, (s*(l/2-.05), -w+.02, 0), (s*(l/2-.05), -w+.02, h-.06), .14, .12, P.trim, seed=3); [plank(m, (s*(l/2-.03), -w+.05, z), (s*(l/2-.03), 0, z), .04, .30, P.hull, seed=5) for z in (.17, .48, .79)]; craft.member(m, (s*l*.33, -w-.075, h-.03), (s*l*.33, .07, h-.03), .07, .085, P.metal, 'strap', arris=.004)
    plank(m, (-l/2, -w*.35, .48), (l/2, -w*.35, .48), .34, .03, O, seed=6)
    if name is not None: nameboard(m, name, (0, -w-.01, h*.60), (1, 0, 0), Z, (0, -1, 0), min(2., l*.8))
    P0 = [arr(-l/2+.12+i*(l-.24)/3, -w-.10, .20) for i in range(4)]; [craft.rope(m, craft.sag(a, b, .035, 4), .022, P.fibre, sides=5) for a, b in zip(P0, P0[1:])]; [craft.member(m, p+arr(0, .11, 0), p-arr(0, .02, 0), .04, .04, P.metal, 'bar', arris=.004) for p in P0]
    m.solid((0, -w/2, h-.03), (l+.1, w+.1, .06)); m.solid((0, -w+.06, h/2), (l, .16, h)); m.solid((0, -w*.35, .47), (l, .34, .04)); return m


def armrack(P, l=1.5, n=5, kind='blade'):
    """A rack bolted to a wall. 'blade' takes cutlasses and axes hung by the guard (each .30 wide, 1.20 long, .12 deep); 'pole' takes harpoons and spears laid level in hooks."""
    m = Mesh()
    if kind == 'blade':
        for z, t in ((1.62, .13), (.78, .11)): plank(m, (-l/2, -.03, z), (l/2, -.03, z), .05, t, P.trim, seed=3)
        for i in range(n+1): x = -l/2+.06+i*(l-.12)/n; craft.member(m, (x, -.05, 1.63), (x, -.20, 1.66), .045, .045, P.trim, 'edge', arris=.006)
        plank(m, (-l/2, -.15, .72), (l/2, -.15, .72), .20, .03, O, seed=4); plank(m, (-l/2, -.245, .76), (l/2, -.245, .76), .02, .09, P.trim, seed=5); m.solid((0, -.13, .72), (l, .24, .05))
    else:
        for s in (-1, 1):
            plank(m, (s*l*.36, -.025, .7), (s*l*.36, -.025, 1.95), .13, .05, P.trim, seed=s+3, up=(0, 1, 0))
            for i in range(n): z = .85+i*1.0/max(1, n-1); craft.bent(m, [(s*l*.36, -.04, z), (s*l*.36, -.15, z-.01), (s*l*.36, -.19, z+.05)], .05, .045, P.trim, 'edge', up=(1, 0, 0), arris=.006)
        for i in range(0, n, 2): z = .85+i*1.0/max(1, n-1)+.045; works.pole(m, (-l*.62, -.115, z), (l*.66, -.115, z), .022, P.trim, seed=i, taper=.95, sides=6); craft.member(m, (l*.64, -.115, z), (l*.64+.22, -.115, z), .045, .016, P.metal, 'bar', arris=.004, taper=.2)          # boat hooks and gaffs on every other pair
    return m


def irons(P, l=2.4, n=4):
    """A rail of irons bolted along a hold's side, the shackles hanging open."""
    m = Mesh(); craft.member(m, (-l/2, -.10, .55), (l/2, -.10, .55), .045, .045, P.metal, 'bar', arris=.006)
    for x in (-l/2+.08, 0, l/2-.08): craft.member(m, (x, 0, .55), (x, -.13, .55), .06, .09, P.metal, 'plate', arris=.004)
    for i in range(n):
        x = -l/2+.35+i*(l-.7)/max(1, n-1); craft.chain(m, craft.smooth_path([(x, -.11, .53), (x+.02, -.14, .30), (x+.12, -.22, .04), (x+.30, -.34, .03)], .1), P.metal, 'bar', .075, .010); A = np.linspace(.5, math.tau-.3, 9); craft.rope(m, [(x+.37+.065*math.cos(a), -.37+.065*math.sin(a), .025) for a in A], .012, P.metal, 'bar', 5)
    return m


def bars(P, l, h, gap=.17, door=None):
    """A cage front of iron bars let into two timbers, along x from 0. door: (from, to) left open for a gate."""
    m = Mesh()
    for z in (.07, h*.52, h-.07): 
        for a, b in ([(0, l)] if not door or z > h*.9 else [(0, door[0]), (door[1], l)]): (timber if z != h*.52 else lambda *q, **k: craft.member(q[0], q[1], q[2], .05, .06, P.metal, 'strap', arris=.004))(m, (a, 0, z), (b, 0, z), .13, .14, P.trim)
    for x in np.arange(gap/2, l, gap):
        if not (door and door[0]-.02 < x < door[1]+.02): craft.member(m, (x, 0, .12), (x, 0, h-.12), .026, .026, P.metal, 'bar', arris=.006)
    for a, b in ([(0, l)] if not door else [(0, door[0]), (door[1], l)]): m.solid(((a+b)/2, 0, h/2), (b-a, .10, h))
    if door:          # her gate, standing open on two hooks
        w = door[1]-door[0]-.06; hg = h*.9-.30; p = lambda u, z: (door[1]-.02-.20*u, -.06-u*.98, z)
        for z in (.17, hg*.5, .10+hg): craft.member(m, p(0, z), p(w, z), .05, .06, P.metal, 'strap', arris=.004)
        for u in np.arange(.03, w+.01, (w-.06)/5): craft.member(m, p(u, .14), p(u, .13+hg), .024, .024, P.metal, 'bar', arris=.005)
        for z in (.30, hg-.10): craft.turned(m, (door[1]-.01, -.05, z-.05), Z, [(0, .024), (.10, .024)], P.metal, 'bar', 7)
        craft.member(m, p(w-.20, hg*.5+.10), p(w+.03, hg*.5+.10), .10, .14, P.metal, 'plate', arris=.006)
    return m


def post(P, h, w=.26, foot=True):
    m = Mesh(); timber(m, (0, 0, 0), (0, 0, h), w, w, P.trim, seed=3, arris=.022); m.solid((0, 0, h/2), (w, w, h))
    if foot: timber(m, (0, 0, 0), (0, 0, .12), w+.16, w+.16, P.trim, seed=2)
    craft.lashing(m, (0, 0, 1.55), Z, w, w, 4, .018, P.fibre); return m


def ladder(P, h, w=.5, lean=.42, seed=0):
    """A ship's ladder, steep, flat treads: it climbs along +y to h."""
    m = Mesh(); n = max(3, round(h/.26)); L = h*lean
    for s in (-1, 1): plank(m, (s*w/2, -.06, 0), (s*w/2, L+.02, h+.06), .045, .16, P.trim, seed=s+2); craft.rope(m, craft.sag((s*(w/2+.03), .05, .95), (s*(w/2+.03), L, h+.85), .06, 5), .018, P.fibre, sides=5); works.pole(m, (s*(w/2+.03), .05, 0), (s*(w/2+.03), .05, 1.0), .026, P.trim, sides=6); works.pole(m, (s*(w/2+.03), L+.03, h-.10), (s*(w/2+.03), L+.03, h+.92), .026, P.trim, sides=6)
    for i in range(1, n): plank(m, (-w/2, L*i/n, h*i/n), (w/2, L*i/n, h*i/n), .17, .035, O, seed=i)
    m.hull([(x, y, z) for x in (-w/2, w/2) for y, z in ((-.1, 0), (L, h), (L, h-.25), (.15, 0))]); return m


def cords(P, w=1.2, n=9, seed=0):
    """A sea-faith's wall: a spar hung with knotted cords, one for each crew that did not come home, corks and bronze rings tied in. Hung at its spar."""
    m = Mesh(); g = np.random.default_rng(seed); works.pole(m, (-w/2-.1, -.07, 0), (w/2+.1, -.07, .03), .035, P.trim, seed=seed)
    for i in range(n):
        x = -w/2+w*(i+.5)/n; L = g.uniform(.35, .95)*(1-.35*abs(2*i/(n-1)-1)); craft.rope(m, [(x, -.11, .05), (x, -.115, -.08), (x+g.uniform(-.02, .02), -.10, -L)], .010, P.fibre, sides=4)
        for z in np.arange(.14, L, g.uniform(.09, .16)):
            if g.random() > .2: craft.turned(m, (x, -.108, -z-.02), Z, [(0, .012), (.012, .024), (.028, .024), (.04, .012)], P.fibre, 'rope', 6)
            else: craft.turned(m, (x, -.108, -z-.03), Z, [(0, .02), (.02, .04), (.06, .04), (.08, .02)], *((BR, 'worn') if g.random() < .5 else (SALTW, 'edge')), 6, col=1.4)
    return m


def ship_wheel(P, r=.62):
    """A ship's wheel off its stand, hung on a wall: its back at y = 0, its middle at 0."""
    m = Mesh(); A = np.linspace(0, math.tau, 17)
    for q, w in ((r, .040), (r*.86, .022)): craft.rope(m, [(q*math.cos(a), -.10, q*math.sin(a)) for a in A], w, P.trim, 'beam1', 6, tail=False)
    for a in np.arange(8)*math.pi/4: d = arr(math.cos(a), 0, math.sin(a)); craft.member(m, d*.05-arr(0, .10, 0), d*r-arr(0, .10, 0), .040, .040, P.trim, 'beam1', arris=.006, up=(0, 1, 0)); craft.turned(m, d*r-arr(0, .10, 0), d, [(0, .022), (.05, .018), (.10, .028), (.17, .030), (.20, .012)], P.trim, 'beam1', 7)
    craft.turned(m, (0, 0, 0), (0, -1, 0), [(0, .10), (.05, .12), (.13, .12), (.15, .06), (.17, .02)], BR, 'worn', 12); return m


def tackle(P, drop=.6, seed=0):
    """A ship's block hung from a beam at z = 0: wooden cheeks, an iron strop, the sheave between them, its fall coiled up and a hook under it."""
    m = Mesh(); g = np.random.default_rng(seed); craft.turns(m, (0, 0, .08), (0, 1, 0), .30, .30, 3, .016, P.fibre); craft.rope(m, [(0, 0, -.05), (.01, 0, -drop*.5), (0, 0, -drop)], .016, P.fibre, sides=6, tail=False); c = arr(0, 0, -drop-.17); s = g.uniform(.85, 1.15)
    for e in (-1, 1): craft.turned(m, c+arr(0, e*.022*s, 0), (0, e, 0), [(0, .115*s), (.022*s, .118*s), (.036*s, .100*s), (.042*s, .05*s)], P.trim, 'end', 12, col=1.15)
    craft.turned(m, c-arr(0, .024*s, 0), (0, 1, 0), [(0, .085*s), (.018*s, .066*s), (.030*s, .066*s), (.048*s, .085*s)], BR, 'worn', 12); craft.turned(m, c-arr(0, .075*s, 0), (0, 1, 0), [(0, .010), (.006, .022), (.144*s, .022), (.150*s, .010)], FE, 'worn', 8)
    A = np.linspace(-.35, math.pi+.35, 13); [craft.bent(m, [c+arr(.128*s*math.cos(a), e*.056*s, .150*s*math.sin(a)-.02) for a in A], .030, .010, FE, 'strap', up=(0, 1, 0), arris=.002) for e in (-1, 1)]
    h = c-Z*.13*s; craft.bent(m, [h, h-Z*.06, h+arr(.035, 0, -.10), h+arr(.030, 0, -.15), h+arr(-.015, 0, -.165), h+arr(-.040, 0, -.125)], .020, .018, FE, 'bar', up=(0, 1, 0), arris=.004, taper=.6); q = c+arr(.075*s, 0, 0)
    craft.rope(m, [c+arr(.070*s, 0, .02), q-Z*.18, q-Z*.36+arr(.01, .01, 0)], .012, P.fibre, sides=5, tail=False); [craft.rope(m, [q-Z*.36+arr(.055*math.sin(a)*(1+.1*k), .018*k-.02, -.09*(1-math.cos(a))) for a in np.linspace(0, math.tau, 10)], .011, P.fibre, sides=5, tail=False) for k in range(3)]
    return m


def polerack(P, n=7, w=1.15):
    """Boat hooks, harpoons and oars stood in a floor rack: two pierced rails on posts. Its back at y = 0. Gear as long as a man is never carried in a bag."""
    m = Mesh(); g = np.random.default_rng(3)
    for s in (-1, 1): timber(m, (s*w/2, -.16, 0), (s*w/2, -.16, 1.18), .08, .08, P.trim, seed=2); craft.turned(m, (s*w/2, -.16, 1.18), Z, [(0, .045), (.02, .055), (.05, .04), (.07, .015)], P.trim, 'edge', 8)
    for z in (.12, 1.08): plank(m, (-w/2, -.16, z), (w/2, -.16, z), .24, .05, P.trim, seed=int(z*5)); [craft.member(m, (s*w/2-.03, -.03-.26*k, z+.03), (s*w/2+.03, -.03-.26*k, z+.03), .02, .012, P.metal, 'strap', arris=0) for s in (-1, 1) for k in (0, 1)]
    for i in range(n):
        x = -w/2+.11+(w-.22)*i/(n-1); y = -.16+.05*(-1)**i; l = g.uniform(1.75, 2.15); q = g.uniform(-.05, .05); b = arr(x+q, y*.6, l); works.pole(m, (x, y, .08), b, .019, SALTW if i % 2 else P.trim, seed=i, sides=7, taper=.9)
        if i % 3 == 0: craft.member(m, b-Z*.02, b+Z*.13, .030, .016, P.metal, 'bar', arris=.004, taper=.3); craft.bent(m, [b+Z*.02, b+arr(.05, 0, .05), b+arr(.09, 0, .02), b+arr(.095, 0, -.03)], .016, .014, P.metal, 'bar', up=(0, 1, 0), arris=.003, taper=.5); craft.turned(m, b-Z*.10, Z, [(0, .022), (.01, .027), (.11, .024)], P.metal, 'worn', 7)
        elif i % 3 == 1: craft.member(m, b-Z*.05, b+Z*.20, .055, .012, P.metal, 'bar', arris=.004, taper=.15, up=(0, 1, 0)); [craft.member(m, b+arr(e*.012, 0, .05), b+arr(e*.055, 0, -.02), .014, .010, P.metal, 'bar', arris=0, taper=.4) for e in (-1, 1)]; craft.turns(m, b-Z*.10, Z, .044, .044, 5, .007, P.fibre)
        else: craft.member(m, b-Z*.45, b+Z*.12, .145, .022, SALTW, f'board{i % 4}', arris=.006, up=(0, 1, 0), taper=.82, col=1.05); craft.turns(m, b-Z*.52, Z, .05, .05, 4, .007, P.fibre)
    m.solid((0, -.16, .9), (w, .30, 1.8)); return m


def blockbin(P, l=.95, w=.62, h=.42):
    """An open bin of blocks, deadeyes and shackles, each as heavy as a head: her rigging sorted for sale."""
    m = Mesh(); g = np.random.default_rng(6)
    for s in (-1, 1):
        for k in range(2): plank(m, (-l/2, s*w/2, (k+.5)*h/2), (l/2, s*w/2, (k+.5)*h/2), .03, h/2-.008, P.hull, seed=k+s+2); plank(m, (s*l/2, -w/2, (k+.5)*h/2), (s*l/2, w/2, (k+.5)*h/2), .03, h/2-.008, P.hull, seed=k+s+4)
        for e in (-1, 1): timber(m, (s*(l/2-.03), e*(w/2-.03), 0), (s*(l/2-.03), e*(w/2-.03), h+.03), .06, .06, P.trim, seed=1, arris=.006); craft.member(m, (s*(l/2+.018), e*(w/2-.12), .06), (s*(l/2+.018), e*(w/2-.12), h-.02), .04, .008, P.metal, 'strap', arris=.002, up=(1, 0, 0))
    plank(m, (-l/2, 0, h*.52), (l/2, 0, h*.52), w-.05, .02, P.hull, seed=3, col=.3)
    for i in range(17):
        x, y = g.uniform(-l/2+.13, l/2-.13), g.uniform(-w/2+.13, w/2-.13); c = arr(x, y, h*.56+.10*g.random()+.05); u = craft.unit(g.normal(0, 1, 3)); r = g.uniform(.06, .095)
        if i % 4: craft.turned(m, c-u*r*.45, u, [(0, r*.55), (r*.15, r*.95), (r*.36, r), (r*.45, r*.84), (r*.54, r), (r*.75, r*.95), (r*.9, r*.55)], P.trim if i % 3 else SALTW, 'end', 11, col=1.1); craft.turned(m, c-u*r*.52, u, [(0, .012), (.005, r*.26), (r*1.02, r*.26), (r*1.04, .010)], FE, 'worn', 7)
        else: v = craft.unit(np.cross(u, Z)); craft.rope(m, [c+(u*math.cos(a)+v*math.sin(a))*r*.9 for a in np.linspace(.5, math.tau-.5, 9)], .015, P.metal, 'bar', 6, tail=False)
    m.solid((0, 0, h/2), (l, w, h)); return m


def ceiling_table(P, l=1.5, w=.8, h=.62):
    """A cabin table with its bench, still bolted where the shipwright put it: it hangs from what is now the ceiling. Its top is at -h."""
    m = Mesh(); m.add(chart_table(P, l, w, h)); r = pose(m, math.pi); return r


def sand(outline, high, seed=0, mat='WtSand', n=22):
    """Sand that has blown or washed in: a drift over a flat outline (shapely), high(x, y) over the floor."""
    m = Mesh(); a, c, b, d = outline.bounds; X, Y = np.linspace(a, b, n), np.linspace(c, d, max(5, int(n*(d-c)/(b-a)))); g = lambda x, y: high(x, y)+.03*np.sin(x*3.1+seed)*np.sin(y*2.7)+.012*np.sin(x*9+y*7); W = np.array([[(x, y, g(x, y)) for x in X] for y in Y]); m.grid(mat, W, W[..., :2]/3., 1., True); return m


def curb(P, A, z0, z1, st=None, solid=True):
    """The low wall between a turned hull's rail and the floor under it, inside: two boards round the outline A (shapely), seen from within."""
    m = Mesh(); C = np.array(A.simplify(.02).exterior.coords); C = C if A.exterior.is_ccw else C[::-1]; n = max(1, round((z1-z0)/.26))
    for i, (a, b) in enumerate(zip(C, C[1:])):
        if np.linalg.norm(b-a) < .05: continue
        for k in range(n): h = z0+(k+.5)*(z1-z0)/n; plank(m, (*a, h), (*b, h), .05, (z1-z0)/n+.01, st or O, seed=i*3+k, col=.8)
        if solid: c = (a+b)/2; m.solid((*c, (z0+z1)/2), (np.linalg.norm(b-a), .10, z1-z0), math.atan2(*(b-a)[::-1]))
    return m


def garland(P, a, b, drop=.4, n=9, seed=0):
    """Corks, shells and bronze rings strung on a line between two points."""
    m = Mesh(); L = craft.sag(a, b, drop, 14); craft.rope(m, L, .012, P.fibre, sides=4, tail=False); g = np.random.default_rng(seed)
    for t in (np.arange(n)+.5)/n:
        p = np.array([np.interp(t, np.linspace(0, 1, len(L)), np.array(L)[:, i]) for i in range(3)]); h = g.uniform(.08, .24); craft.rope(m, [p, p-Z*h], .006, P.fibre, sides=3, tail=False)
        if g.random() < .55: craft.turned(m, p-Z*(h+.12), Z, [(0, .03), (.03, .065), (.09, .07), (.13, .035)], SALTW, 'edge', 6, col=1.45)
        else: fan(m, P, p-Z*(h+.08), (0, -1, 0), .09)
    return m
