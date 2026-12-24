"""A door can be used only when its leaf is seen from the step in front of it.

    shut = leaves.hidden(p.pieces, p.refs, lambda r: r[0].startswith('Door'))        # [(owner, leaf, what stands before it)]; must be []

A row of refs is (piece, at, yaw, scale, owner), as faces.py reads it; a leaf looks to -y and is one metre wide and high before its scale.
"""
import math
from collections import Counter
import numpy as np
from . import faces


def hidden(pieces, refs, leaf, step=1.3, round_=9., least=5):
    """Leaves of which fewer than `least` of nine sight lines from `step` metres in front arrive."""
    refs = [r for r in refs if r[0] in pieces]; at = np.array([r[1] for r in refs], float); reach = {}; out = []
    for k in {r[0] for r in refs}: P = np.concatenate([np.asarray(q[0]).reshape(-1, 3) for rows in pieces[k].parts.values() for q in rows] or [np.zeros((1, 3))]); reach[k] = float(np.linalg.norm(P, axis=1).max())
    far = np.array([reach[r[0]]*float(np.max(r[3])) for r in refs])
    for i, r in enumerate(refs):
        if not leaf(r): continue
        near = [refs[k] for k in np.flatnonzero(np.linalg.norm(at-at[i], axis=1) < far+round_)]; me = next(k for k, q in enumerate(near) if q is r)
        T, who = faces.world(pieces, near, ()); keep = np.abs(T.mean(1)-at[i]).max(1) < round_; keep |= np.array([w[0] == me for w in who]); T = T[keep]; who = [w for w, k in zip(who, keep) if k]
        f, u = np.array([math.sin(r[2]), -math.cos(r[2]), 0.]), np.array([math.cos(r[2]), math.sin(r[2]), 0.]); s = np.ones(3)*r[3]
        O = np.array([at[i]+f*step+u*w*s[0]+[0, 0, h*s[2]] for w in (-.3, 0, .3) for h in (.35, .6, .85)]); hit = faces._scene(T).run(O.astype('f4'), np.tile(-f, (9, 1)).astype('f4'))
        met = Counter((near[who[h][0]][0], who[h][1]) if h >= 0 else ('nothing', '') for h in hit)
        if met[(r[0], next((k for q, k in met if q == r[0]), ''))] < least: out.append((r[4], r[0], met.most_common(2)))
    return out
