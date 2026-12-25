"""Thorn's lime walls. The plaster sheet is painted as a wall, with rain at its top and damp at its foot, so a wall takes it whole (kits/core/lite/parts.py, Lay) and
every pier, parapet and block beside it takes only the plain middle, which repeats without a line."""
import numpy as np
from lite import parts

LAID = 16.          # a wall laid foot to eaves carries this on its V until `settle`, so the rest can be told from it
A, B = parts.Lay.BODY


def pale(tint, least=.80):
    """A wall's colour without the soft brown shade over its height: the sheet has the damp and the rain now."""
    def f(P): t = np.asarray(tint(P), float); t = t if t.ndim == 2 else np.repeat(t[:, None], 3, 1); k = t.max(1, keepdims=True); return t*np.maximum(k, least)/np.maximum(k, 1e-6)
    return f


def walled(m, f, mat, holes=(), cuts=(), tint=None, sills=(), bare=(), under=None, h0=0., dado=None, foot=0., ground=True, crest=True):
    if mat != 'plaster': return parts.walled(m, f, mat, holes, cuts, tint, sills, bare, under, h0=h0, dado=dado)
    n = len(m.parts.get(mat, [])); parts.walled(m, f, mat, holes, [y for y in cuts if y > f.H-1.3], pale(tint) if tint else None, sills, bare, under, h0=h0, dado=dado, lay=parts.Lay(f, mat, foot=max(foot, h0), ground=ground, crest=crest))
    m.parts[mat][n:] = [(P, U+[0, LAID], C, N) for P, U, C, N in m.parts[mat][n:]]


def _split(P, U, C, N):
    """Triangles cut where V passes from one middle to the next."""
    out = []; todo = [(P, U, C, N)]
    for _ in range(24):
        if not todo: break
        P, U, C, N = (np.concatenate(q) for q in zip(*todo)); todo = []; v = U[..., 1]; lo = np.floor((v.min(1)-A)/(B-A)+1e-5); line = A+(lo+1)*(B-A); over = v.max(1) > line+1e-5; out.append(tuple(q[~over] for q in (P, U, C, N)))
        if not over.any(): break
        P, U, C, N, line = P[over], U[over], C[over], N[over], line[over]; up = U[..., 1] > line[:, None]; two = up.sum(1) == 2; odd = np.where(two, (~up).argmax(1), up.argmax(1)); r = np.arange(len(P)); roll = np.stack([odd, (odd+1) % 3, (odd+2) % 3], 1)
        X = [q[r[:, None], roll] for q in (P, U, C, N)]; a, b, c = X[1][:, 0, 1], X[1][:, 1, 1], X[1][:, 2, 1]; s, t = (line-a)/(b-a), (line-a)/(c-a); T = []
        for q in X: e = q[:, 0]+(q[:, 1]-q[:, 0])*s[:, None]; g = q[:, 0]+(q[:, 2]-q[:, 0])*t[:, None]; T.append((np.stack([q[:, 0], e, g], 1), np.stack([e, q[:, 1], q[:, 2]], 1), np.stack([e, q[:, 2], g], 1)))
        todo += [tuple(q[i] for q in T) for i in range(3)]
    return [q for q in out+todo if len(q[0])]


def settle(m, far=False):
    """Every bit of lime put where it belongs on the sheet. far: whole walls squeezed onto one sheet, no cut made."""
    rows = []
    for P, U, C, N in m.parts.get('plaster', ()):
        laid = U[..., 1].min(1) >= LAID-1
        if laid.any(): rows.append((P[laid], U[laid]-[0, LAID], C[laid], N[laid]))
        P, U, C, N = (q[~laid] for q in (P, U, C, N))
        if not len(P): continue
        v = U[..., 1]; lo, hi = v.min(), v.max(); U = U.copy()
        if hi-lo <= B-A: U[..., 1] = v-lo+A+(B-A-(hi-lo))*.5; rows.append((P, U, C, N))
        elif far or hi-lo <= .7: k = (0., 1.) if far else (A, B); U[..., 1] = k[0]+(v-lo)/(hi-lo)*(k[1]-k[0]); rows.append((P, U, C, N))
        else:
            for P, U, C, N in _split(P, U, C, N): U = U.copy(); k = np.floor((U[..., 1].mean(1)-A)/(B-A)); U[..., 1] -= k[:, None]*(B-A); rows.append((P, U, C, N))
    if rows: m.parts['plaster'] = rows
    return m
