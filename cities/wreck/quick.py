"""A quick look without Blender: the models' own triangles drawn to a depth buffer with their sheets, vertex colour and lamps.

    python cities/wreck/quick.py out flank door ...      python cities/wreck/quick.py in enter aisle ...
Lamps throw no shadow here; it judges shape, stowage and gaps, never the final light.
"""
import math, sys
from pathlib import Path
import numpy as np
from numba import njit
from PIL import Image
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parents[1]/'kits/core')]


@njit(cache=True, fastmath=True)
def draw(T, UV, C, N, W, tex, cut, two, w, h, buf, col, nor, pos):
    H_, W_ = tex.shape[0], tex.shape[1]
    for i in range(len(T)):
        V = np.empty((4, 11)); n = 0; clip = np.empty((4, 11))          # near plane clip at z = .05
        for k in range(3):
            clip[k, :3] = T[i, k]; clip[k, 3:5] = UV[i, k]; clip[k, 5:8] = C[i, k]; clip[k, 8:11] = N[i, k]
        for k in range(3):
            a, b = clip[k], clip[(k+1) % 3]
            if a[2] > .05: V[n] = a; n += 1
            if (a[2] > .05) != (b[2] > .05): t = (.05-a[2])/(b[2]-a[2]); V[n] = a+(b-a)*t; n += 1
        for q in range(1, n-1):
            A, B, D = V[0], V[q], V[q+1]; ax, ay, bx, by, dx, dy = A[0]/A[2], A[1]/A[2], B[0]/B[2], B[1]/B[2], D[0]/D[2], D[1]/D[2]; ar = (bx-ax)*(dy-ay)-(by-ay)*(dx-ax)
            if abs(ar) < 1e-9 or (ar > 0 and not two): continue
            x0, x1 = max(0, int(min(ax, bx, dx))), min(w-1, int(max(ax, bx, dx))+1); y0, y1 = max(0, int(min(ay, by, dy))), min(h-1, int(max(ay, by, dy))+1)
            for y in range(y0, y1+1):
                for x in range(x0, x1+1):
                    u = ((bx-x)*(dy-y)-(by-y)*(dx-x))/ar; v = ((dx-x)*(ay-y)-(dy-y)*(ax-x))/ar; s = 1-u-v
                    if u < 0 or v < 0 or s < 0: continue
                    iz = u/A[2]+v/B[2]+s/D[2]; z = 1/iz
                    if z >= buf[y, x]: continue
                    a, b, d = u/A[2]*z, v/B[2]*z, s/D[2]*z; tu = a*A[3]+b*B[3]+d*D[3]; tv = a*A[4]+b*B[4]+d*D[4]; tx = int((tu % 1)*W_) % W_; ty = int(((1-tv) % 1)*H_) % H_
                    if cut and tex[ty, tx, 3] < 128: continue
                    buf[y, x] = z
                    for k in range(3): col[y, x, k] = (tex[ty, tx, k]/255)**2.2*(a*A[5+k]+b*B[5+k]+d*D[5+k])**1.0; nor[y, x, k] = a*A[8+k]+b*B[8+k]+d*D[8+k]
                    if two and not cut: pass


def view(parts, maps, cutouts, eye, at, lens, size=(960, 620), lamps=(), sun=None, sky=(.45, .52, .56), amb=.35, glow=(), tone=(1, 1, 1), expose=1., fog=0., lampcol=(.62, 1., .8), power=1.):
    w, h = size; e, a = np.asarray(eye, float), np.asarray(at, float); f = a-e; f /= np.linalg.norm(f); r = np.cross(f, [0, 0, 1]); r /= np.linalg.norm(r); u = np.cross(r, f); foc = lens/36*w
    buf = np.full((h, w), 1e9); col = np.zeros((h, w, 3)); nor = np.zeros((h, w, 3)); pos = np.zeros(1); lit = np.zeros((h, w), bool)
    for mat, (P, UV, C, N) in parts.items():
        im = Image.open(maps/f'{mat}.png').convert('RGBA') if (maps/f'{mat}.png').exists() else Image.new('RGBA', (4, 4), (112, 112, 98, 255)); t = np.asarray(im); q = P-e; X = np.stack([q@r, q@u, q@f], -1); S = np.stack([X[..., 0]*foc+w/2*X[..., 2], -X[..., 1]*foc+h/2*X[..., 2], X[..., 2]], -1)
        was = buf.copy(); draw(S.astype('f8'), np.asarray(UV, 'f8'), np.asarray(C, 'f8'), np.asarray(N, 'f8'), 0, t, mat in cutouts, mat in cutouts, w, h, buf, col, nor, pos)
        if mat in glow: lit |= buf < was
    yy, xx = np.mgrid[:h, :w]; d = np.stack([(xx-w/2)/foc, -(yy-h/2)/foc, np.ones((h, w))], -1); on = buf < 1e8; Z = np.where(on, buf, 0); W = e+(d[..., :1]*r+d[..., 1:2]*u+f)*Z[..., None]
    n = nor/np.maximum(np.linalg.norm(nor, axis=-1, keepdims=True), 1e-6); L = np.full((h, w, 3), amb)*(.75+.25*n[..., 2:3])*np.array(sky)*2
    if sun is not None: s = np.array(sun, float); s /= np.linalg.norm(s); L = L+np.clip(n@s, 0, 1)[..., None]*np.array([1.9, 1.8, 1.6])
    for p in lamps: v = np.asarray(p)-W; dd = np.linalg.norm(v, axis=-1); L = L+(np.clip((n*v).sum(-1)/np.maximum(dd, .05)*.7+.3, 0, 1)*np.clip(1-(dd/7.5)**2, 0, 1)**1.5*power)[..., None]*np.array(lampcol)
    out = col*L*expose; out[lit] = (.45, .95, .75); k = 1-np.exp(-fog*Z)[..., None]; out = out*(1-k)+np.array(sky)*k; out[~on] = sky; out = np.clip(out*np.array(tone), 0, None); out = out/(1+out*.35)
    return Image.fromarray((np.clip(out, 0, 1)**(1/2.2)*255).astype('u1'))


def merged(ps, up=0.):
    g = {}
    for m in ps:
        for k, v in m.merged().items(): v = list(v); v[0] = v[0]+[0, 0, up]; g.setdefault(k, []).append(v)
    return {k: tuple(np.concatenate([q[i] for q in v]) for i in range(4)) for k, v in g.items()}


if __name__ == '__main__':
    import look
    (HERE/'views').mkdir(exist_ok=True)
    if sys.argv[1] == 'in':
        R, L = look.rooms(); G = merged(R.values())
        for v in sys.argv[2:] or look.IN: e, a, l = look.IN[v]; view(G, HERE/'maps', {'growth'}, look.lay(e), look.lay(a), l, lamps=L, amb=.16, glow={'gleam'}, sky=(.16, .24, .20), expose=2.2, fog=.012).save(HERE/f'views/{v}.jpg', quality=90)
    else:
        P = look.parts(); print({k: (m.count, len(m.parts)) for k, m in P.items()}); G = merged(P.values(), look.UP); B = merged([look.bed()]); G.update(B)
        for v in sys.argv[2:] or look.VIEWS: e, a, l = look.VIEWS[v]; view(G, HERE/'maps', {'growth'}, e, a, l, sun=(.45, -.75, .9), sky=(.55, .62, .66), fog=.004).save(HERE/f'views/{v}.jpg', quality=90)
