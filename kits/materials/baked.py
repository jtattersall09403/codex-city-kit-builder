"""Tiling sheets made by looking straight at a small repeating patch of the kit's own modelling.

    python tools/paint_sheets.py work/<City> [name...]          paint them into a built city, once (seconds each)

A roof slope is then a flat face with this picture, and real tiles stand only where the outline shows: eaves, ridge and hips.
The picture takes the colour, the slope of every surface, the polish, and the shade in the crevices from the real thing, so the two
meet without a change of look. A maker asks has(name) and falls back to its full modelling in a city where the sheet is not painted.
"""
import json
from functools import lru_cache
from pathlib import Path
import numpy as np

SIZE = 2048


@lru_cache(maxsize=4)
def _index(path, stamp):
    return json.loads(Path(path).read_bytes())


def has(name):
    p = Path('materials/index.json').resolve()
    return p.exists() and name in _index(str(p), p.stat().st_mtime_ns)


def _picture(root, name):
    from PIL import Image
    a = [np.asarray(Image.open(root/f'{name}{s}.png').convert(m), 'f4') for s, m in (('', 'RGB'), ('_n', 'RGB'), ('_r', 'L'))]; return np.concatenate([a[0], a[1], a[2][..., None]], 2)


def _at(P, uv):
    h, w = P.shape[:2]; x = uv[:, 0] % 1*w-.5; y = (1-uv[:, 1] % 1)*h-.5; i, j = np.floor(x).astype(int), np.floor(y).astype(int); a, b = (x-i)[:, None], (y-j)[:, None]
    return (P[j % h, i % w]*(1-a)+P[j % h, (i+1) % w]*a)*(1-b)+(P[(j+1) % h, i % w]*(1-a)+P[(j+1) % h, (i+1) % w]*a)*b


def look(parts, across, up, root, *, size=SIZE, lean=.3, floor='smoked', shade=(.04, 1.08), reach=.22, fine=2, under=None):
    """parts: {material: (n, 8) rows of a patch that repeats every `across` by `up` metres, z out of the sheet}. `lean` tips the eye down
    the slope, as somebody in the street sees a roof: the mouths of the tiles are in the picture. `under` is the shape of the face
    the picture will lie on, u metres across to (x, z) of its normal: its slope is taken out of the picture's. Returns colour, normal, roughness."""
    from embreex.rtcore_scene import EmbreeScene
    from embreex.mesh_construction import TriangleMesh
    mats = sorted(parts); R = [np.asarray(parts[m], float).reshape(-1, 3, 8) for m in mats]; M = np.concatenate([np.full(len(r), i) for i, r in enumerate(R)]); R = np.concatenate(R)
    step = [(i*across, j*up, 0.) for i in (-1, 0, 1) for j in (-1, 0, 1)]; T = np.concatenate([R[:, :, :3]+s for s in step]); n = len(R); S = EmbreeScene(); TriangleMesh(S, T.astype('f4'))
    P = {m: _picture(root, m) for m in {*mats, floor}}; top = float(T[..., 2].max())+.2; d = np.array([0, lean, -1.]); d /= np.linalg.norm(d); N = size*fine; g = np.random.default_rng(5)
    out = np.zeros((size, size, 7), 'f4'); a = np.arange(24)+.5; z = np.sqrt(1-a/24); t = a*np.pi*(3-5**.5); dome = np.stack([np.cos(t)*np.sqrt(1-z*z), np.sin(t)*np.sqrt(1-z*z), z], 1)
    lin = lambda c: (c/255.)**2.2
    for row in range(0, size, 64):
        y, x = np.mgrid[row*fine:(row+64)*fine, 0:N]; u, v = (x.ravel()+.5)/N*across, (1-(y.ravel()+.5)/N)*up
        o = np.stack([u, v-lean*top, np.full(len(u), top)], 1); h = S.run(o.astype('f4'), np.broadcast_to(d, o.shape).astype('f4'), output=1); ok = h['geomID'] >= 0; q = np.where(ok, h['primID'].astype(int) % n, 0)
        if not ok.all(): raise ValueError('The patch has a hole: %d rays met nothing' % (~ok).sum())
        b, c = h['u'][:, None], h['v'][:, None]; mix = lambda k: R[q, 0, k]*(1-b-c)+R[q, 1, k]*b+R[q, 2, k]*c
        w = mix(slice(3, 6)); w /= np.linalg.norm(w, axis=1)[:, None]; face = h['Ng'] if 'Ng' in h else w; w *= np.sign(-(w@d))[:, None]; uv = mix(slice(6, 8)); px = np.zeros((len(u), 7), 'f4')
        for k, m in enumerate(mats):
            s = M[q] == k
            if s.any(): px[s] = _at(P[m], uv[s])
        # the fine grain of the material, in the frame of its own picture
        e1, e2 = R[q, 1]-R[q, 0], R[q, 2]-R[q, 0]; det = e1[:, 6]*e2[:, 7]-e2[:, 6]*e1[:, 7]; det = np.where(abs(det) < 1e-12, 1e-12, det)[:, None]; U = (e1[:, :3]*e2[:, 7:8]-e2[:, :3]*e1[:, 7:8])/det; U -= w*(U*w).sum(1)[:, None]; U /= np.linalg.norm(U, axis=1)[:, None]+1e-9; V = np.cross(w, U)*np.sign(det)
        t = px[:, 3:6]/127.5-1; w2 = U*t[:, :1]+V*t[:, 1:2]+w*t[:, 2:]
        if under is not None: nx, nz = under(u); w2 = np.stack([w2[:, 0]*nz-w2[:, 2]*nx, w2[:, 1], w2[:, 0]*nx+w2[:, 2]*nz], 1)
        # shade: how much of the sky over the sheet reaches here
        p = o+d*h['tfar'][:, None]+w*.002; s = np.arange(0, len(p), 1) if fine == 1 else np.flatnonzero((x.ravel() % fine == 0) & (y.ravel() % fine == 0)); D = np.tile(dome, (len(s), 1)); f = np.repeat(w[s], 24, 0); D = D-2*np.minimum((D*f).sum(1), 0)[:, None]*f
        free = np.asarray(S.run(np.repeat(p[s], 24, 0).astype('f4'), D.astype('f4'), query='DISTANCE', dists=np.full(len(D), reach, 'f4'))).reshape(-1, 24); light = np.minimum(free/reach, 1).mean(1).reshape(64, size)
        k = lambda q_: q_.reshape(64, fine, size, fine, -1).mean((1, 3)); c = k(lin(px[:, :3]))*(shade[0]+(shade[1]-shade[0])*light[..., None]**1.6); nn = k(w2); nn[..., 2] = np.maximum(nn[..., 2], .3); nn /= np.linalg.norm(nn, axis=2, keepdims=True)
        out[row:row+64] = np.concatenate([255*c.clip(0, 1)**(1/2.2), 127.5*(nn+1), k(px[:, 6:])], 2)
    return out


def save(root, name, a, scale):
    from PIL import Image
    a = np.rint(a).clip(0, 255).astype('u1')
    for s, k in (('', slice(0, 3)), ('_n', slice(3, 6)), ('_r', 6)): Image.fromarray(a[..., k]).save(root/f'{name}{s}.png', compress_level=3)
    p = root/'index.json'; d = json.loads(p.read_bytes()); d[name] = [scale, 32, .655]; p.write_text(json.dumps(d, indent=1))
