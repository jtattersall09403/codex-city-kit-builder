"""One shared sheet for the woods, iron and bronze of a door, so that a leaf is one shape and one draw.

The iron, the bronze and the cut ends of timber on everything else outdoors go onto it too: a few small faces of each stand in
nearly every street, and each material there was a draw of its own.

    python tools/paint_sheets.py work/<City> doorsheet

The sheet is cut in upright strips, one for each material, the grain up the sheet. It repeats up and down and never sideways.
A strip as wide as its material's own repeat keeps every board where it was: a face that crosses the repeat is cut there. A
narrower strip carries metal, which looks the same whichever way it lies: the faces that hang
together (a knob, a ring) are turned lengthwise and slid into it as one, so that no seam is drawn across them.
Nothing of a door's shape, place or turn changes. Glass keeps its own sheet, because it is lit from behind.
"""
from pathlib import Path
import numpy as np

NAME = 'doorsheet'
PIECES = ('Leaf', 'Casement')
SMALL = ('iron', 'bronze', 'endgrain', 'shadow')                              # what any other piece brings
SIZE, PAD, TALL = 2048, 16, 1.82                                   # pixels, pixels of the same picture on each side, metres up the sheet
STRIPS = {'oak': .91, 'cedar': .57, 'endgrain': .368, 'iron': .26, 'bronze': .15, 'shadow': .04}          # metres across
FULL = ('oak', 'endgrain')
METAL = ('iron', 'bronze')
PLAIN = ('shadow',)                                                # one dark colour all over: its faces are drawn small enough to fit
GLOSS, STRENGTH = 24, .8                                           # what the one shape is lit with; the sheet's mask makes up the difference
_wide = sum(STRIPS.values())/(1-2*PAD*len(STRIPS)/SIZE)


def places():
    """{material: (left edge, width) in parts of the sheet, its picture without the margins}"""
    out, x = {}, 0.
    for m, w in STRIPS.items(): out[m] = (x+PAD/SIZE, w/_wide); x += w/_wide+2*PAD/SIZE
    return out


def repeats(m, scale):
    """How often the material's picture stands above itself on the sheet: whole, so its grain is drawn out by a few per cent at most."""
    return max(1, round(TALL/scale))


def _cut(t, at):
    """Triangles (n, 3, 8) cut along u = at; each part whole on one side."""
    s = t[:, :, 6]-at; cross = (s.min(1) < -1e-6) & (s.max(1) > 1e-6); out = [t[~cross]]
    for q in t[cross]:
        for sign in (1, -1):
            ring = []
            for a, b in zip(q, np.roll(q, -1, 0)):
                i, j = (a[6]-at)*sign, (b[6]-at)*sign
                if i >= 0: ring.append(a)
                if i*j < 0: ring.append(a+(b-a)*(i/(i-j)))
            for k in range(2, len(ring)):
                p = np.array([ring[0], ring[k-1], ring[k]])
                if np.linalg.norm(np.cross(p[1, :3]-p[0, :3], p[2, :3]-p[0, :3])) > 1e-9: out.append(p[None])
    return np.concatenate(out)


def _room(t, left, width, least=.002):
    """A face of a few millimetres is given a few pixels of the sheet: the game stores a place there to about a quarter of one."""
    q = t[:, :, 6:8]; low = q.min(1); size = np.ptp(q, axis=1); k = np.flatnonzero(((size < least) & (size > 0)).any(1) & (size.max(1) < .06))
    if not len(k): return
    grow = np.where(size[k] > 0, np.maximum(least/np.maximum(size[k], 1e-9), 1), 1)
    q[k] = low[k, None]+(q[k]-low[k, None])*grow[:, None]; q[k, :, 0] -= np.maximum(q[k, :, 0].max(1)-left-width, 0)[:, None]


def _whole(t):
    """For each triangle, the lowest and highest place on the picture of all the faces that hang together with it."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    i = np.unique(np.round(t[:, :, [0, 1, 2, 6, 7]].reshape(-1, 5), 4), axis=0, return_inverse=True)[1].reshape(-1, 3); n = i.max()+1
    g = connected_components(coo_matrix((np.ones(2*len(i)), (i[:, [0, 1]].ravel(), i[:, [1, 2]].ravel())), (n, n)), False)[1][i[:, 0]]
    low, high = np.full((g.max()+1, 2), np.inf), np.full((g.max()+1, 2), -np.inf); np.minimum.at(low, g, t[:, :, 6:8].min(1)); np.maximum.at(high, g, t[:, :, 6:8].max(1)); return low[g], high[g]


def fits(m, v, scale):
    """Whether a material's faces go into its strip with few cuts."""
    t = np.asarray(v, float).reshape(-1, 3, 8); size = np.ptp(t[:, :, 6:8], axis=1)
    if m in PLAIN: return True
    return bool((size[:, 0] > 1.5).mean() < .02) if m in FULL else bool((np.ceil(size.min(1)*scale/STRIPS[m])-1).sum() <= max(40, .15*len(t)))


def small(out, meta):
    """The packed rows of any piece with its small metal and its timber ends on the sheet, where they fit."""
    go = {m: v for m, v in out.items() if m in SMALL and fits(m, v, meta[m][0])}
    return join(go, meta) | {m: v for m, v in out.items() if m not in go} if go else out


def join(out, meta):
    """The packed rows of a door with every material of the sheet moved onto it."""
    rows, rest, where = [], {}, places()
    for m, v in out.items():
        if m not in STRIPS: rest[m] = v; continue
        t = np.asarray(v, float).reshape(-1, 3, 8).copy(); scale = meta[m][0]; left, width = where[m]
        if m in FULL:
            for k in range(int(np.floor(t[:, :, 6].min())), int(np.ceil(t[:, :, 6].max()))+1): t = _cut(t, k)
            t[:, :, 6] -= np.floor(t[:, :, 6].mean(1)+1e-9)[:, None]; u = t[:, :, 6]
        elif m in PLAIN:
            t[:, :, 6:8] -= t[:, :, 6:8].min(1)[:, None]; t[:, :, 6:8] *= np.minimum(1, .9*STRIPS[m]/scale/np.maximum(np.ptp(t[:, :, 6:8], axis=1).max(1), 1e-9))[:, None, None]; u = t[:, :, 6]*scale/STRIPS[m]
        else:
            w = STRIPS[m]/scale; low, high = _whole(t); size = high-low; whole = (size.min(1) if m in METAL else size[:, 0]) <= w; own = np.ptp(t[:, :, 6:8], axis=1); size = np.where(whole[:, None], size, own)
            turn = (size[:, 0] > size[:, 1]) & (m != 'cedar'); t[turn, :, 6:8] = np.stack([-t[turn, :, 7], t[turn, :, 6]], 2)
            left_, wide = np.where(turn, -high[:, 1], low[:, 0]), np.where(turn, size[:, 1], size[:, 0]); together = t[whole], left_[whole], wide[whole]; t = t[~whole]
            if m in METAL and len(t) and (np.ptp(t[:, :, 6], axis=1) > w).any():                       # a plate wider than the strip is cut across it
                t[:, :, 6] -= t[:, :, 6].min(1)[:, None]
                for k in range(1, int(np.ceil(t[:, :, 6].max()/w))): t = _cut(t, k*w)
            low = np.concatenate([together[1], t[:, :, 6].min(1)]); room = w-np.concatenate([together[2], np.ptp(t[:, :, 6], axis=1)]); t = np.concatenate([together[0], t])
            if (room < -1e-6).any(): raise ValueError(f'{m}: a face {np.ptp(t[:, :, 6], axis=1).max()*scale:.3f} m wide, its strip is {STRIPS[m]}')
            t[:, :, 6] += (low % np.maximum(room, 1e-6)-low)[:, None]; u = t[:, :, 6]/w
        t[:, :, 6] = left+np.clip(u, 0, 1)*width; t[:, :, 7] /= repeats(m, scale); _room(t, left, width); rows.append(t.reshape(-1, 8))
    if rows: rest[NAME] = np.concatenate(rows).astype('<f4')
    return rest


def paint(root, meta):
    """(size, size, 7): colour, normal and roughness. The roughness is written so that the game's mask comes out as each material's own."""
    from PIL import Image
    import finish
    out = np.zeros((SIZE, SIZE, 7), 'f4')
    for m, (left, width) in places().items():
        scale, n = meta[m][0], repeats(m, meta[m][0]); px = round(width*SIZE); x0 = round(left*SIZE); tall = SIZE//n
        a = [np.asarray(Image.open(Path(root)/f'{m}{s}.png').convert(c), 'f4') for s, c in (('', 'RGB'), ('_n', 'RGB'), ('_r', 'L'))]
        a = np.concatenate([(a[0]/255)**2.2, a[1]/127.5-1, a[2][..., None]], 2); side = a.shape[0]
        across = (np.arange(-PAD-1, px+PAD+1)+.5)/px*(STRIPS[m]/scale)*side-.5; up = (np.arange(SIZE)+.5)*n/SIZE*side-.5
        # Mean of what one pixel of the sheet covers: straight sampling of a finer picture would sparkle.
        step = max(1, round(side/tall)), max(1, round(STRIPS[m]/scale*side/px)); b = 0
        for i in range(step[0]):
            for j in range(step[1]):
                y, x = up+(i+.5-step[0]/2)*side/tall/step[0], across+(j+.5-step[1]/2)*(STRIPS[m]/scale*side/px)/step[1]
                b = b+a[np.rint(y).astype(int) % side][:, np.rint(x).astype(int) % side]
        b = b/(step[0]*step[1]); b[..., 3:6] /= np.maximum(np.linalg.norm(b[..., 3:6], axis=2), 1e-6)[..., None]
        p = finish.profiles[m]; mask = p.dark+(p.bright-p.dark)*np.clip((p.rough-b[..., 6]/255)/(p.rough-p.smooth), 0, 1)
        row = np.concatenate([255*b[..., :3].clip(0, 1)**(1/2.2), 127.5*(b[..., 3:6]+1), 255-(mask*p.strength/STRENGTH)[..., None]], 2)
        at = np.arange(x0-PAD-1, x0+px+PAD+1); on = (at >= 0) & (at < SIZE); out[:, at[on]] = row[:, on]          # one pixel over, so that no line is left bare between two
    return out
