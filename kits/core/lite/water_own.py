"""Moving water nobody holds, made to your stone: a channel, a chute, a wet wall, a run of sap. docs/water.md is the recipe.

    from lite import water_own
    c = water_own.channel([(0, 0, 0), (0, -9, 0)], wide=1.0, deep=.18, name='XanSpring')      # its line at the water's middle, downstream
    m.add(c.trough('stone')); rows += c.put()                                               # a row with the model of its own

Each is the water of one spot as sheets laid along a line. A sheet's pattern slides a whole number of tiles in one loop, so it closes; its
speed is the length of a tile times the tiles a second, and it follows the line, so a chute quickens down its slope as one sheet.
The numbers are the game's own of the nearest piece: Whiterun's channels (foam at 94 to 120 units a second, a loop of 4.167 s, over a sheet of
the water shader), its creek (86 to 117), its falls (206 to 499), its water on a wall (79 to 106), its thick liquids (4 to 31)."""
import math
import hashlib
import struct
import subprocess
import sys
from pathlib import Path
import numpy as np
if __package__: from .mesh import Mesh; from .water import COLOUR, U, Spot, WADE, pool, way_out
else: sys.path.insert(0, str(Path(__file__).resolve().parents[1])); from lite.mesh import Mesh; from lite.water import COLOUR, U, Spot, WADE, pool, way_out

# units a second, by kind: (slowest, usual, fastest) of the measured page
SPEED = {'channel': (86, 107, 120), 'chute': (206, 250, 319), 'wall': (79, 92, 106), 'fall': (206, 319, 499), 'sap': (10, 28, 31)}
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
    S = [sheet('water', L, wide+2*e, v, 7.0, 'water', (1, 1, 1), 3, edge=1., drift=None, colour=colour), sheet('foam', L, wide+2*e, v, 1.72*v/107, 'whitefall', (.30*white, .48*white, .52*white, .50*white, .45*white), 5, lift=.025, colour=colour, order=1, edge=.35, tiles_across=max(1, round(wide/1.3)))]
    c = Own('channel', name, S, wide=wide, deep=deep, over=.10, slope=round(float(f), 3), wade=deep <= WADE); c.line = L; F = L[-1]-L[0]; c.rows[0].update(type='creek flow', heading=round(math.degrees(math.atan2(F[0], F[1])) % 360, 1))
    if deep > .4 and abs(L[:, 2]-L[0, 2]).max() < .1 and min(np.ptp(L[:, 0]), np.ptp(L[:, 1])) < .1: lo, hi = L.min(0), L.max(0); w = np.where(np.ptp(L, axis=0)[:2] < .1, wide/2, 0); c.rows[0]['wet'] = [*(lo[:2]-w).round(3).tolist(), round(float(lo[2])-deep, 3), *(hi[:2]+w).round(3).tolist(), round(float(hi[2]), 3)]          # a straight, level run that a player wades: its box is wet
    return c


def chute(path, wide, deep, name, colour='clear', speed=None):
    """Water down a slope steeper than 1 in 6: it quickens from a channel's speed to a fall's. End it over a basin or on a channel's head."""
    L = smooth(path, .3, .35); lo, hi = speed or (SPEED['channel'][1], SPEED['chute'][1]); fell = np.maximum.accumulate(L[0, 2]-L[:, 2]); q = lo+(hi-lo)*np.sqrt(np.clip(fell/max(fell[-1], .01), 0, 1)); w = wide+.10; tile = 2.2
    S = [sheet('water', L, w, q, tile*2.1, 'water', (1, 1, 1), 3, edge=1., drift=None, colour=colour), sheet('foam', L, w, q, tile, 'whitefall', (.50, .66, .78, .80), 5, lift=.03, order=1, edge=.45, colour=colour, tiles_across=max(1, round(wide/1.1))), sheet('stream', L, w*.8, q*1.22, tile*1.6, 'fluid', (0, .30, .35, .1), 5, lift=.05, bow=.05, order=2, shift=(.37, .61), colour=colour)]
    c = Own('chute', name, S, wide=wide, deep=deep, over=.18); c.line = L; c.rows[0].update(type='creek flow', heading=round(math.degrees(math.atan2(L[-1, 0]-L[0, 0], L[-1, 1]-L[0, 1])) % 360, 1)); return c


def wet_wall(path, wide, name, out=(0, -1, 0), colour='clear', speed=None):
    """A film of water down a wall or a root: the line runs on its face, `out` is the way the face looks."""
    L = smooth(path, .3, .2); v = speed or SPEED['wall'][1]; k = max(4, int(np.linalg.norm(np.diff(L, axis=0), axis=1).sum()/.25)); S = [sheet('film', L, wide, v, 3.0*v/100, 'film', (.0, .85, *[.9]*k, 1, 1, .6), 5, up=out, lift=.02, bow=.012, colour=colour, drift=None), sheet('glint', L, _arr(wide)*.6, v, 1.1*v/100*1.35, 'whitefall', (0, .22, .28, .25, .1), 5, up=out, lift=.03, bow=.012, order=1, shift=(.4, .3), colour=colour, drift=None)]
    return Own('trickle', name, S, wide=float(np.max(wide)), thick=.05)


def sap(path, wide, name, out=(0, 0, 1), speed=None, thick=.10):
    """Thick sap that runs, on a floor in a groove (out up) or down a root (out the way its face looks): slow, whole, rounded, its glow in itself. A pool of it is the Hist's sap plane, not this."""
    L = smooth(path, .25, .3); v = speed or SPEED['sap'][1]; w = np.atleast_1d(wide); k = max(4, int(np.linalg.norm(np.diff(L, axis=0), axis=1).sum()/.3)); S = [sheet('sap', L, w, v, 1.4, 'sap', (0, .9, *[1]*k, .9, 0), 7, up=out, lift=-.04, bow=thick+.03, edge=0., drift=None, colour='sap'), sheet('light', L, w*.7, v*1.0, .9, 'glint', (0, .5, .5, 0), 5, up=out, lift=.004, bow=thick, order=1, shift=(.4, .2), drift=None, colour='sap')]
    return Own('sap', name, S, wide=float(w.max()), thick=thick)


def ends(line):
    """Where a run of sap or a film lets go, for a slow drip to hang there: water.drip(..., slow=True, colour='sap') put at this point."""
    return tuple(float(v) for v in _arr(line)[-1])


# ---- the game's files ------------------------------------------------------------------------------------------------------------
_F1 = dict(Specular=0, Vertex_Alpha=3, Greyscale_To_PaletteColor=4, Greyscale_To_PaletteAlpha=5, Use_Falloff=6, Recieve_Shadows=8, Cast_Shadows=9, Own_Emit=22, Remappable_Textures=25, External_Emittance=29, Soft_Effect=30, ZBuffer_Test=31)
_F2 = dict(ZBuffer_Write=0, Double_Sided=4, Vertex_Colors=5, EnvMap_Light_Fade=15, Effect_Lighting=30)
flags = lambda T, *n: sum(1 << T[k] for k in n)
FALL = flags(_F1, 'Vertex_Alpha', 'Greyscale_To_PaletteColor', 'Greyscale_To_PaletteAlpha', 'Use_Falloff', 'External_Emittance', 'Soft_Effect', 'ZBuffer_Test')
FOAM = flags(_F1, 'Vertex_Alpha', 'Greyscale_To_PaletteColor', 'Greyscale_To_PaletteAlpha', 'External_Emittance', 'ZBuffer_Test'); DRAWN = flags(_F2, 'Double_Sided', 'Vertex_Colors', 'Effect_Lighting')
# look: (kind, sheet, ramp, scale, soft edge in units, falloff, flags 1, flags 2, alpha). Each row is one of the game's own sheets, taken whole: the foam of Whiterun's channels, the sheet of a thin fall, the water over norextwallbg1way01.
LAID = {'water': ('water', '', '', 1., 0., (1, 1, 0, 0), flags(_F1, 'Vertex_Alpha', 'ZBuffer_Test'), flags(_F2, 'ZBuffer_Write', 'Vertex_Colors'), 0),
        'white': ('foam', 'textures\\effects\\fxwhitewater01.dds', 'textures\\effects\\gradients\\gradwhitewatersoft.dds', .9, 5., (.174, .087, 1, 0), FOAM, DRAWN, 4333),
        'whitefall': ('foam', 'textures\\effects\\fxwhitewater01.dds', 'textures\\effects\\gradients\\gradwhitewatersoft.dds', .9, 5., (.174, .087, 1, 0), FOAM, DRAWN, 4333),
        'fluid': ('fall', 'textures\\effects\\fxfluidtile01.dds', 'textures\\effects\\gradients\\gradwhitewater.dds', .75, 5., (.423, .174, 1, 0), FALL, DRAWN, 4333),
        'film': ('fall', 'textures\\effects\\fxfluidtile01.dds', 'textures\\effects\\gradients\\gradwhitewater.dds', .75, 5., (.423, .174, 1, 0), FALL, DRAWN, 4333),
        'glint': ('fall', 'textures\\effects\\fxfluidtile01.dds', '', .75, 5., (.423, .174, 1, 0), flags(_F1, 'Vertex_Alpha', 'Use_Falloff', 'External_Emittance', 'Soft_Effect', 'ZBuffer_Test'), DRAWN, 4109),
        'sap': ('sap', '{sap}', '', .24, 0., (1, 1, 0, 0), flags(_F1, 'Specular', 'Vertex_Alpha', 'Recieve_Shadows', 'Cast_Shadows', 'Own_Emit', 'Remappable_Textures', 'ZBuffer_Test'), flags(_F2, 'Vertex_Colors', 'EnvMap_Light_Fade'), 4333)}
SAP_SHEET = 'textures\\Argonia\\RootCanopy\\RooSap'          # the root kit's own sheet of sap; a kit with another gives it to write()


def tracks(s):
    """The controllers of a sheet as (what is driven, times, values, even): V a whole tile back in its loop, U a tile across, the stretch of the falls' sheets."""
    if s['look'] == 'water': return []
    light = s['look'] == 'sap'; U_, S_, V_ = (20, 21, 22) if light else (6, 7, 8); T = [(V_, [0, s['v'][1]], [0, -s['v'][0]], True)]
    if s['u'][0]: T.append((U_, [0, s['u'][1]], [0, s['u'][0]], True))
    if s['look'] in ('white', 'whitefall', 'fluid', 'film'): T.append((S_, [0, 4.167, 8.333], [1, 1.05, 1], False))
    return T


def _bytes(r, path, sap):
    t = lambda x: struct.pack('<I', len(x.encode()))+x.encode(); f = lambda *v: struct.pack(f'<{len(v)}f', *v); n = lambda *v: struct.pack(f'<{len(v)}I', *v); S = r['sheets']; wet = r.get('wet'); out = [t(str(path)), t(r['model']), n(len(S), 643 if wet else 513)]; count = 0
    for s in sorted(S, key=lambda s: s['order']):
        kind, tex, ramp, scale, soft, fall, f1, f2, alpha = LAID[s['look']]; P, UV, A = _arr(s['P'])*U, _arr(s['UV']), _arr(s['A']); r_, c = P.shape[:2]; du, dv = np.gradient(P, axis=1), np.gradient(P, axis=0); N = np.cross(du, dv); N /= np.maximum(np.linalg.norm(N, axis=2), 1e-9)[..., None]; i = np.arange(r_*c).reshape(r_, c); q = np.stack([i[:-1, :-1], i[1:, :-1], i[:-1, 1:], i[1:, 1:]], -1).reshape(-1, 4); T = q[:, [0, 1, 2, 2, 1, 3]].reshape(-1, 3); up = N.reshape(-1, 3)[T].sum(1); g = np.cross(P.reshape(-1, 3)[T[:, 1]]-P.reshape(-1, 3)[T[:, 0]], P.reshape(-1, 3)[T[:, 2]]-P.reshape(-1, 3)[T[:, 0]]); T = np.where((g*up).sum(1)[:, None] < 0, T[:, ::-1], T)
        if s['look'] == 'water':
            if N[..., 2].mean() < 0: N, T = -N, T[:, ::-1]
            A = np.full(A.shape, .10); A[:, [0, -1]] = .03                                          # the corners' alpha is the depth here: Whiterun's lie between .03 and .1
        elif s['look'] == 'sap' and (N[..., 2].mean() < -.05): N, T = -N, T[:, ::-1]
        col = np.concatenate([np.ones((r_, c, 3)), A[..., None]], -1); K = tracks(s); tint = s.get('colour') or COLOUR['clear']; out += [t(s['name']), t(kind), t(tex.format(sap=sap)), t(ramp), f(*(tint if kind != 'sap' else (1, .62, .22)), 1.), f(scale, soft, *fall), n(f1, f2, alpha, len(K))]
        for d, tt, v, even in K: out += [n(d, len(tt)), f(*tt), f(*v), n(int(even))]
        out += [n(r_*c, len(T)), P.reshape(-1, 3).astype('<f4').tobytes(), UV.reshape(-1, 2).astype('<f4').tobytes(), N.reshape(-1, 3).astype('<f4').tobytes(), col.reshape(-1, 4).astype('<f4').tobytes(), T.astype('<u2').tobytes()]; count += len(T)
    out.append(n(int(bool(wet)))+(f(*(float(v)*U for v in wet)) if wet else b'')); return b''.join(out), count


def writer():
    import os; root = Path(__file__).resolve().parents[3]; src = Path(__file__).resolve().parent/'water_nif.cpp'; ny = Path(os.environ.get('NIFLY', root/'work/scratch/nifly')); out = root/'work/scratch'/f'waternif-{hashlib.sha1(src.read_bytes()).hexdigest()[:10]}'
    if not out.exists():
        if not (ny/'build/libnifly.a').exists(): raise SystemExit(f'nifly is not built in {ny}: run targets/skyrim-se/compile.sh once')
        out.parent.mkdir(parents=True, exist_ok=True); t = out.with_suffix('.tmp'); subprocess.run(['g++', '-std=c++17', '-O1', f'-I{ny}/include', f'-I{ny}/external', str(src), str(ny/'build/libnifly.a'), '-o', str(t)], check=True); t.replace(out)
    return out


def write(rows, folder, sap=SAP_SHEET):
    """The game file of every row that has a model of its own, into folder; each is read back. Returns {model: dict(triangles, draws, record, water)}. The record is an activator with a water type where
    the model has water of its own, else a movable static."""
    done, R = {}, []
    for r in rows:
        if not r.get('sheets') or r['model'] in done: continue
        path = Path(folder)/f"{r['model']}.nif"; path.parent.mkdir(parents=True, exist_ok=True); b, n = _bytes(r, path, sap); R.append(b); wet = any(s['look'] == 'water' for s in r['sheets']); done[r['model']] = dict(triangles=n, draws=len(r['sheets']), record='ACTI' if wet else 'MSTT', **(dict(water=r.get('type', 'creek flow'), heading=r.get('heading')) if wet else {}))
    p = subprocess.run([str(writer())], input=struct.pack('<I', len(R))+b''.join(R), capture_output=True)
    if p.returncode: raise RuntimeError('water writer: '+p.stderr.decode().strip())
    return done


def answer(q):
    """What a channel, chute, trickle or sap row of docs/identities/<lane>/water.json gets, in the metres of its scene."""
    a, b, w, k = q['top'], q['foot'], q.get('wide') or 1., q['kind']; n = f"{q['scene']}-{k}"
    if k == 'sap': return sap([a, b], w, n)
    f = abs(a[2]-b[2])/max(.01, math.dist(a[:2], b[:2])); return (channel if f < 1/6 else chute)([a, b], w, q.get('deep') or .2, n)
