"""What a model of ours holds once it is a game file: its drawn triangles by shape, and its solids. Metres, the piece's own frame.

    from lite import readback
    q = readback.model(path)          # dict(drawn={shape: [n,3,3]}, solid=[m,3,3])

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
