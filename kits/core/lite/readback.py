"""What a model of ours holds once it is a game file: its drawn triangles by shape, and its solids. Metres, the piece's own frame.

    from lite import readback
    q = readback.model(path)          # dict(drawn={shape: [n,3,3]}, solid=[m,3,3])
    S = readback.dressed(path)        # [dict(P, UV, N, C, I, sheet, cut, two, glow, gloss, spec, tint)], what a viewer draws

It reads what nif.cpp writes and nothing else: BSTriShape blocks (Skyrim SE keeps their positions as full floats), and a list of boxes and
convex solids. A check that reads the file answers for what the game gets, whichever city's code made it.
"""
import struct
from pathlib import Path

import numpy as np
from scipy.spatial import ConvexHull

U, HK = 70., 69.99125                                                     # game units to a metre; to a Havok unit


class _File:
    def __init__(self, raw):
        self.b = raw; o = raw.index(b'\n')+1; o += 4+1+4; n, = struct.unpack_from('<I', raw, o); o += 4+4
        for _ in range(3): o += 1+raw[o]                                  # who exported it, in three short lines
        k, = struct.unpack_from('<H', raw, o); o += 2; names = []
        for _ in range(k): m, = struct.unpack_from('<I', raw, o); names.append(raw[o+4:o+4+m].decode('latin1')); o += 4+m
        kinds = struct.unpack_from(f'<{n}H', raw, o); o += 2*n; size = struct.unpack_from(f'<{n}I', raw, o); o += 4*n
        s, _ = struct.unpack_from('<II', raw, o); o += 8; self.words = []
        for _ in range(s): m, = struct.unpack_from('<I', raw, o); self.words.append(raw[o+4:o+4+m].decode('latin1')); o += 4+m
        g, = struct.unpack_from('<I', raw, o); o += 4+4*g
        self.kinds = [names[k & 0x7fff] for k in kinds]; self.at = np.cumsum([o, *size])[:-1].tolist()

    def get(self, form, o): return struct.unpack_from('<'+form, self.b, o)


def _shape(f, i):
    """One drawn shape: its word and its triangles in game units."""
    o = f.at[i]; word, extra = f.get('iI', o); o += 8+4*extra+4+4; v = f.get('13f', o); o += 52+4; t, R, s = np.array(v[:3]), np.array(v[3:12]).reshape(3, 3), v[12]
    o += 16+12; desc, = f.get('Q', o); tris, verts, data = f.get('HHI', o+8); o += 16; size = (desc & 0xf)*4
    if not data: return f.words[word] if word >= 0 else '', np.zeros((0, 3, 3))
    P = np.ascontiguousarray(np.frombuffer(f.b, 'u1', size*verts, o).reshape(verts, size)[:, :12]).view('<f4').reshape(verts, 3)
    I = np.frombuffer(f.b, '<u2', 3*tris, o+size*verts).reshape(-1, 3); return f.words[word] if word >= 0 else '', np.einsum('ij,kj->ki', R, P.astype(float)*s)[I]+t


def _solid(f, i):
    """The corners of the convex solids of one collision block, in Havok units."""
    k, o = f.kinds[i], f.at[i]
    if k == 'bhkListShape': n, = f.get('I', o); return [P for j in f.get(f'{n}i', o+4) for P in _solid(f, j)]
    if k == 'bhkConvexTransformShape': j, = f.get('i', o); M = np.array(f.get('16f', o+20)).reshape(4, 4).T; return [P@M[:3, :3].T+M[:3, 3] for P in _solid(f, j)]
    if k == 'bhkBoxShape': h = f.get('3f', o+16); return [np.array([(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)])*h]
    if k == 'bhkConvexVerticesShape': n, = f.get('I', o+32); return [np.array(f.get(f'{4*n}f', o+36)).reshape(-1, 4)[:, :3]]
    raise ValueError(f'a solid of the kind {k} is not one of the light kit\'s')


def model(path):
    f = _File(Path(path).read_bytes()); drawn = {}; solid = []
    for i, k in enumerate(f.kinds):
        if k == 'BSTriShape': w, T = _shape(f, i); drawn[w or str(i)] = T/U
        if k in ('bhkRigidBody', 'bhkRigidBodyT'): solid += [P*HK/U for P in _solid(f, f.get('i', f.at[i])[0])]
    T = [P[ConvexHull(P, qhull_options='QJ').simplices] for P in solid]
    return dict(drawn=drawn, solid=np.concatenate(T) if T else np.zeros((0, 3, 3)))


def _look(f, shader, alpha):
    """What a shape is drawn with: its sheet's name (no folder 'textures', no .dds) and its flags."""
    L = dict(sheet='', cut=None, two=False, glow=0., gloss=30., spec=.3, tint=(1., 1., 1.), far=False)
    if shader >= 0 and f.kinds[shader] == 'BSLightingShaderProperty':
        o = f.at[shader]+4; _, extra = f.get('iI', o); o += 8+4*extra+4; one, two, *_ = f.get('II', o); o += 8+16; tex, = f.get('i', o); o += 4
        glow = f.get('4f', o); o += 16+4; o += 4+4; gloss, *spec = f.get('5f', o)
        L.update(two=bool(two & 16), gloss=gloss, spec=spec[3], tint=tuple(spec[:3]), glow=glow[3]*max(glow[:3]) if one & (1 << 22) else 0.)
        if tex >= 0:
            q = f.at[tex]; n, = f.get('I', q); q += 4; W = []
            for _ in range(n): m, = f.get('I', q); W.append(f.b[q+4:q+4+m].decode('latin1')); q += 4+m
            L['sheet'] = W[0].replace('/', '\\').lower().removeprefix('textures\\').removesuffix('.dds') if W else ''; L['glowing'] = len(W) > 2 and bool(W[2])
    if alpha >= 0:
        o = f.at[alpha]; _, extra = f.get('iI', o); o += 8+4*extra+4; flags, least = f.get('HB', o)
        if flags & 0x201: L['cut'] = least/255 if flags & 0x200 else .5
    return L


def dressed(path):
    """Every drawn shape with what a viewer needs: corners in metres, UV as the game reads it (down the sheet), normals, colours 0..1, faces."""
    f = _File(Path(path).read_bytes()); out = []
    for i, k in enumerate(f.kinds):
        if k != 'BSTriShape': continue
        o = f.at[i]; word, extra = f.get('iI', o); o += 8+4*extra+4+4; v = f.get('13f', o); o += 52+4; t, R, s = np.array(v[:3]), np.array(v[3:12]).reshape(3, 3), v[12]
        o += 16; _, shader, alpha = f.get('3i', o); o += 12; desc, = f.get('Q', o); tris, verts, data = f.get('HHI', o+8); o += 16; size = (desc & 0xf)*4
        if not data or not tris: continue
        B = np.frombuffer(f.b, 'u1', size*verts, o).reshape(verts, size); at = lambda n: int(desc >> n & 0xf)*4; has = lambda b: bool(desc >> 44 & 1 << b)
        take = lambda a, n, t: np.ascontiguousarray(B[:, a:a+n]).view(t).astype(float)
        P = take(0, 12, '<f4')*s @ R.T+t; UV = take(at(8), 4, '<f2') if has(1) else np.zeros((verts, 2)); N = take(at(16), 3, 'u1')/127.5-1 if has(3) else np.tile([0., 0, 1], (verts, 1)); C = take(at(24), 4, 'u1')/255 if has(5) else np.ones((verts, 4))
        I = np.frombuffer(f.b, '<u2', 3*tris, o+size*verts).reshape(-1, 3).astype('i4')
        out.append(dict(P=P/U, UV=UV, N=N @ R.T, C=C[:, :3], I=I, word=f.words[word] if word >= 0 else str(i), **_look(f, shader, alpha)))
    return out
