"""Moving water nobody holds, made to your stone: a channel, a chute, a wet wall, a coloured fall, a run of sap. docs/water.md is the recipe.

    from lite import water_own
    c = water_own.channel([(0, 0, 0), (0, -9, 0)], wide=1.0, deep=.18, name='XanSpring')      # its line at the water's middle, downstream
    m.add(c.trough('stone')); rows += c.put()                                               # a row with the model of its own

Each is the water of one spot as sheets laid along a line. A sheet's pattern slides a whole number of tiles in one loop, so it closes; its
speed is the length of a tile times the tiles a second, and it follows the line, so a chute quickens down its slope as one sheet.
The numbers are the game's own of the nearest piece: Whiterun's channels (foam at 94 to 120 units a second, a loop of 4.167 s, over a sheet of
the water shader), its creek (86 to 117), its falls (206 to 499), its water on a wall (79 to 106), its thick liquids (4 to 31)."""
import math
import struct
import subprocess
import sys
import hashlib
from pathlib import Path
import numpy as np
if __package__: from .mesh import Mesh; from .water import U, Spot, WADE, pool, way_out
else: sys.path.insert(0, str(Path(__file__).resolve().parents[1])); from lite.mesh import Mesh; from lite.water import U, Spot, WADE, pool, way_out

# units a second, by kind: (slowest, usual, fastest) of the measured page
SPEED = {'channel': (86, 107, 120), 'chute': (206, 250, 319), 'wall': (79, 92, 106), 'fall': (206, 319, 499), 'sap': (10, 22, 31)}
COLOUR = {'clear': (.678, .678, .678), 'peat': (.52, .37, .20), 'green': (.44, .56, .36), 'silt': (.60, .52, .40), 'sap': (.95, .50, .10)}
_arr = lambda v: np.asarray(v, float)


def smooth(path, step=.4, turn=.5):
    """The line with its corners rounded (turn: metres either side) and cut every `step` metres."""
    P = _arr(path); Q = [P[0]]
    for a, b, c in zip(P, P[1:], P[2:]):
        r = min(turn, .45*np.linalg.norm(b-a), .45*np.linalg.norm(c-b)); p, q = b+(a-b)/np.linalg.norm(a-b)*r, b+(c-b)/np.linalg.norm(c-b)*r; Q += [(1-t)**2*p+2*t*(1-t)*b+t*t*q for t in np.linspace(0, 1, 5)]
    Q = _arr(Q+[P[-1]]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; keep = np.r_[True, np.diff(s) > 1e-6]; Q, s = Q[keep], s[keep]; n = max(3, math.ceil(s[-1]/step)+1); T = np.unique(np.r_[np.linspace(0, s[-1], n), s[1:-1] if len(P) > 2 else []]); T = T[np.r_[True, np.diff(T) > .02]]
    return np.stack([np.interp(T, s, Q[:, k]) for k in range(3)], 1)


def sheet(name, line, wide, speed, tile, look, strong=(.2, .6, .3), across=5, up=None, lift=0., bow=0., drift=33.333, colour='clear', order=0, shift=(0, 0), edge=0., tiles_across=None):
    """A sheet along a line. wide, speed (units a second) and strong may change along it; tile: metres of one tile where it runs at speed[0]. up: the way the sheet faces.

    edge: how strong the sheet is at its two sides. Loop = one tile at that speed, so it is a whole tile and closes."""
    P = _arr(line); n = len(P); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; t = s/s[-1]; W = np.interp(t, np.linspace(0, 1, np.size(wide)), np.atleast_1d(wide)); V = np.interp(t, np.linspace(0, 1, np.size(speed)), np.atleast_1d(speed))/U
    F = np.gradient(P, s, axis=0); F /= np.linalg.norm(F, axis=1)[:, None]; N = np.tile(_arr(up if up is not None else (0, 0, 1)), (n, 1)); R = np.cross(F, N); R /= np.maximum(np.linalg.norm(R, axis=1), 1e-9)[:, None]; N = np.cross(R, F)
    loop = tile/V[0]; run = np.r_[0, np.cumsum(np.diff(s)*2/(V[1:]+V[:-1]))]/loop; X = np.linspace(-1, 1, across); G = P[:, None]+R[:, None]*(X[None, :, None]*W[:, None, None]/2)+N[:, None]*(lift+bow*(1-X**2))[None, :, None]
    k = tiles_across or max(1, round(float(np.median(W))/tile*1.6)); UV = np.stack(np.broadcast_arrays((X+1)/2*k+shift[0], run[:, None]+shift[1]), -1); A = np.interp(t, np.linspace(0, 1, len(strong)), strong)[:, None]*(edge+(1-edge)*(1-np.abs(X)**3))
    return dict(name=name, P=G.round(4).tolist(), UV=UV.round(4).tolist(), A=np.clip(A, 0, 1).round(3).tolist(), v=[1, round(float(loop), 3)], u=[1, drift] if drift else [0, 1], look=look, order=order, speed=round(float(np.median(V))*U, 1), tile=round(float(tile), 3), colour=list(COLOUR[colour]) if isinstance(colour, str) else list(colour))


class Own(Spot):
    """A spot whose water is a model of its own."""
    def __init__(self, kind, name, sheets, drops=(), **hole): super().__init__(kind); self.name = name; self.hole = hole; self.rows = [dict(piece=None, model=name, at=[0., 0., 0.], turn=0., lean=0., scale=1., sheets=sheets, drops=list(drops), why=f'{kind}, made to its stone')]; self.line = None

    @property
    def draws(self): return len(self.rows[0]['sheets'])+len(self.rows[0]['drops'])

    def sheets(self):
        T = []
        for s in self.rows[0]['sheets']:
            P = _arr(s['P']); m = P.mean(1, keepdims=True); P = m+(P-m)*.86; a, b, d, e = P[:-1, :-1], P[:-1, 1:], P[1:, :-1], P[1:, 1:]; T += [np.stack([a, b, e], -2).reshape(-1, 3, 3), np.stack([a, e, d], -2).reshape(-1, 3, 3)]
        return np.concatenate(T)

    def trough(self, mat, wall=.18, over=.10, col=1., ends=(True, True)):
        """The stone it runs in: a bed and two sides, each side met by the sheet's hidden edge. Lay your own coping on it."""
        L, w, d = self.line, self.hole['wide'], self.hole['deep']; m = Mesh(); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; F = np.gradient(L, s, axis=0); F[:, 2] = 0; F /= np.linalg.norm(F, axis=1)[:, None]; R = np.stack([F[:, 1], -F[:, 0], 0*F[:, 0]], 1); Z = _arr([0, 0, 1])
        prof = [(-w/2-wall, -d-.12), (-w/2-wall, over), (-w/2, over), (-w/2, -d), (w/2, -d), (w/2, over), (w/2+wall, over), (w/2+wall, -d-.12)]
        for i, ((a, za), (b, zb)) in enumerate(zip(prof, prof[1:])): k = np.hypot(b-a, zb-za); wet = i in (2, 3, 4); m.grid(mat, np.stack([L+R*a+Z*za, L+R*b+Z*zb], 1), np.stack([np.stack([s, 0*s], 1), np.stack([s, 0*s+k], 1)], 1), col*(.6 if i == 3 else .75 if wet else 1), True)
        for on, i in ((ends[0], 0), (ends[1], -1)):
            if on: Q = [L[i]+R[i]*a+Z*z for a, z in prof]; [m.quad(mat, *(v if i else v[::-1]), None, col) for v in ([Q[0], Q[3], Q[2], Q[1]], [Q[0], Q[7], Q[4], Q[3]], [Q[7], Q[6], Q[5], Q[4]])]
        for a, b in zip(L[:-1:2], L[2::2] if len(L) > 2 else L[1:]):
            for q in ((-w/2-wall/2, wall, -d-.12, over), (w/2+wall/2, wall, -d-.12, over), (0, w, -d-.15, -d)):
                k = (b-a)[:2]/np.linalg.norm((b-a)[:2]); r = _arr([k[1], -k[0], 0]); m.hull([p+r*(q[0]+x*q[1]/2)+Z*z for p in (a, b) for x in (-1, 1) for z in q[2:]])
        return m


def channel(path, wide, deep, name, speed=None, colour='clear', white=1.):
    """Water in a cut bed. path: the middle of its surface, downstream, level or falling up to 1 in 6. white: how much foam, 0 to 1.5 (0: a lazy ditch)."""
    L = smooth(path, turn=max(.5, wide/2+.35)); f = abs(L[-1, 2]-L[0, 2])/np.linalg.norm((L[-1]-L[0])[:2]); v = speed or float(np.clip(SPEED['channel'][1]+80*f, *SPEED['channel'][::2])); e = .05
    S = [sheet('water', L, wide+2*e, v, 7.0, 'water', (1, 1, 1), 3, edge=1., drift=None, colour=colour), sheet('foam', L, wide+2*e, v, 1.72*v/107, 'white', (.10*white, .42*white, .5*white, .42*white, .30*white), 5, lift=.025, colour=colour, order=1, edge=.35, tiles_across=max(1, round(wide/1.3)))]
    c = Own('channel', name, S, wide=wide, deep=deep, over=.10, slope=round(float(f), 3), wade=deep <= WADE); c.line = L; return c


def chute(path, wide, deep, name, colour='clear', speed=None):
    """Water down a slope steeper than 1 in 6: it quickens from a channel's speed to a fall's. End it over a basin or on a channel's head."""
    L = smooth(path, .3, .35); lo, hi = speed or (SPEED['channel'][2]*1.2, SPEED['chute'][1]); q = (lo, (lo+hi)/2, hi); w = wide+.10; tile = 2.2
    S = [sheet('water', L, w, q, tile*2.1, 'water', (1, 1, 1), 3, edge=1., drift=None, colour=colour), sheet('foam', L, w, q, tile, 'white', (.30, .60, .80, .75), 5, lift=.03, order=1, edge=.45, colour=colour, tiles_across=max(1, round(wide/1.1))), sheet('stream', L, w*.8, q, tile*1.6, 'fluid', (0, .30, .35, .1), 5, lift=.05, bow=.05, order=2, shift=(.37, .61), colour=colour)]
    c = Own('chute', name, S, wide=wide, deep=deep, over=.18); c.line = L; return c


def wet_wall(path, wide, name, out=(0, -1, 0), colour='clear', speed=None):
    """A film of water down a wall or a root: the line runs on its face, `out` is the way the face looks."""
    L = smooth(path, .3, .2); v = speed or SPEED['wall'][1]; S = [sheet('film', L, wide, v, 3.0*v/100, 'fluid', (.05, .5, .55, .1), 5, up=out, lift=.02, bow=.012, colour=colour, drift=None), sheet('glint', L, _arr(wide)*.6, v, 1.1*v/100*1.35, 'white', (0, .25, .3, 0), 5, up=out, lift=.03, bow=.012, order=1, shift=(.4, .3), colour=colour, drift=None)]
    return Own('trickle', name, S, wide=float(np.max(wide)), thick=.05)


def throw(drop, out):
    """The line of a sheet that leaves level and falls: `out` metres forward after `drop`."""
    t = np.linspace(0, 1, max(8, int(drop/.35)))**1.1; z = np.r_[.10, .06, -drop*t]; y = np.r_[.30, .12, -out*np.sqrt(t)*(1-.18*t)/.82]; return np.stack([0*z, y, z], 1)


def coloured_fall(drop, wide, deep, name, colour='peat', speed=None, spread=1.35):
    """A fall of brown, green or silted water, which no record can colour: two crossed sheets as the thin falls have, foot `min(.5, half the depth)` under water. It throws 0.14 of its height, as the thin 512 does."""
    under = min(.5, deep*.5); L = throw(drop+under, .14*(drop+under)); v = speed or float(np.clip(231+9*(drop-7), *SPEED['fall'][::2])); w = np.linspace(wide, wide*spread, 4); tile = 304.5/U*max(.45, min(1.6, drop/7.3)); e = .97
    S = [sheet('front', L, w, v, tile, 'fluid', (.12, .45, .42, .36, .08), 7, up=(0, -1, 0), bow=.10*wide, colour=colour), sheet('cross', L*[1, .72, 1], w*.62, v*1.03, tile*1.04, 'fluid', (.05, .40, .35, .3, 0), 7, up=(0, -1, 0), bow=.24*wide, order=1, shift=(.37, .61), colour=colour)]
    f = Own('fall', name, S, [dict(at=[0, -.10, 0], half=[wide*.42, .06], round=False, rate=30., life=round(math.sqrt(2*drop/(315/U)), 2), speed=0., up=[0, 0, 1], spread=0., pull=315/U, size=.2, most=82, kind='fall')], notch=round(wide*.9, 2), sheet=wide, sill=-.03, wall=.12, cheek=.25, over=.27, reach=.4, foot=round(wide*spread, 2), lands=[round(float(L[-1, 1]), 2)-.2, round(float(L[-1, 1]), 2)+.3], under=under, basin=[round(wide*spread+.5, 2), round(.14*drop+.12+.35*wide*spread+.45, 2)], feed=0.)
    f.drop, f.deep = drop, deep; b = f.hole['basin']; f.still.append(dict(outline=[[-b[0]/2, .12-b[1]], [b[0]/2, .12-b[1]], [b[0]/2, .12], [-b[0]/2, .12]], level=-drop, deep=deep, kind='pool', type='still', colour=colour)); return f


def sap(path, wide, name, out=(0, 0, 1), speed=None, thick=.06, bead=True):
    """Thick sap that runs, on a floor in a groove (out up) or down a root (out the way its face looks): slow, whole, rounded, its glow in itself. A pool of it is the Hist's sap plane, not this."""
    L = smooth(path, .25, .3); v = speed or SPEED['sap'][1]; w = np.atleast_1d(wide); S = [sheet('sap', L, w, v, 1.4, 'sap', (.95, 1, 1, .95), 7, up=out, lift=-.01, bow=thick, edge=1., drift=None, colour='sap'), sheet('light', L, w*.7, v*1.0, .9, 'glint', (0, .5, .5, 0), 5, up=out, lift=.004, bow=thick, order=1, shift=(.4, .2), drift=None, colour='sap')]
    return Own('sap', name, S, wide=float(w.max()), thick=thick)


def sap_drip(drop, name):
    """A slow drop of sap: one each second and a half, as the ichor's 3.9 pieces in 6.7 s are slower than the slow drip's 2.4 a second. It strings out before it falls."""
    v = SPEED['sap'][0]; L = np.stack([np.zeros(6), np.zeros(6), np.linspace(0, -min(.5, drop*.3), 6)], 1); S = [sheet('string', L, (.05, .02, .012), v, .35, 'sap', (1, 1, .8), 5, up=(0, -1, 0), bow=.012, edge=1., drift=None, colour='sap')]
    return Own('sap', name, S, [dict(at=[0, 0, float(L[-1, 2])], half=[.01, .01], round=True, rate=.6, life=round(math.sqrt(2*(drop+L[-1, 2])/(225/U)), 2), speed=0., up=[0, 0, -1], spread=0., pull=225/U, size=.03, most=3, kind='sap')], clear=.2)


def answer(q):
    """What a channel, chute, trickle or sap row of docs/identities/<lane>/water.json gets, in the metres of its scene."""
    a, b, w, k = q['top'], q['foot'], q.get('wide') or 1., q['kind']; n = f"{q['scene']}-{k}"
    if k == 'sap': return sap([a, b], w, n)
    f = abs(a[2]-b[2])/max(.01, math.dist(a[:2], b[:2])); return (channel if f < 1/6 else chute)([a, b], w, q.get('deep') or .2, n)
