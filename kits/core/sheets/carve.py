"""Bas-relief as a sculptor builds it: rounded parts laid over each other, each with its outline cut round it.

    c = Carve(512, 1024)                     # pixels; every point below is in units of the width, y down
    c.limb([(.4, .7, .10), (.5, 1.0, .06)])  # a rounded, tapering part through points (x, y, half width)
    c.shape(points, lift=.02, round=.02)     # a flat topped part with a rounded edge
    c.groove(points, .008)                   # a cut line
    c.h, c.parts, c.paint                    # height in metres, how much of a pixel is raised, pigment by name

One figure is 20 to 40 parts and takes a second. Give each figure its own bones; the way of cutting is what is shared.
"""
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from scipy.interpolate import PchipInterpolator, splev, splprep


def through(points, n=None):
    """A smooth line through points, any extra columns carried along it without overshoot."""
    q = np.array(points, 'f8')
    if len(q) < 3:
        t = np.linspace(0, 1, n or 24)[:, None]
        return q[0] * (1 - t) + q[-1] * t
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(q[:, :2], axis=0).T))]
    tck, u = splprep(q[:, :2].T, u=d, s=0, k=min(3, len(q) - 1))
    t = np.linspace(0, d[-1], n or max(24, int(d[-1] * 260)))
    xy = np.stack(splev(t, tck), 1)
    return np.concatenate([xy, PchipInterpolator(d, q[:, 2:])(t)], 1) if q.shape[1] > 2 else xy


class Carve:
    def __init__(self, w, h, metres=1.0):
        self.w, self.H = w, h
        self.px = metres / w
        self.h = np.zeros((h, w), 'f4')
        self.parts = np.zeros((h, w), 'f4')
        self.skin = np.zeros((h, w), 'f4')             # where scales are cut
        self.paint = {}

    def _box(self, pts, r):
        x0, y0 = np.floor((pts.min(0) - r) * self.w).astype(int) - 8
        x1, y1 = np.ceil((pts.max(0) + r) * self.w).astype(int) + 8
        return max(x0, 0), max(y0, 0), min(x1, self.w), min(y1, self.H)

    def _lay(self, b, dome, inside, lift, z, cut, paint, skin):
        """Set a part down over what is there, its outline cut into its neighbours."""
        x0, y0, x1, y1 = b
        s = np.s_[y0:y1, x0:x1]
        far = ndi.distance_transform_edt(inside < .5)
        self.h[s] -= (cut * np.exp(-(far / 3.2) ** 2) * (inside < .5)).astype('f4')
        self.h[s] = np.where(inside > 0, np.maximum(self.h[s] * (1 - inside), 0) + inside * np.maximum(z + lift * dome, self.h[s] if cut == 0 else -1), self.h[s])
        self.parts[s] = np.maximum(self.parts[s], inside)
        self.skin[s] = np.where(inside > .5, skin, self.skin[s])
        for k in self.paint:
            self.paint[k][s] *= 1 - inside
        if paint:
            self.paint.setdefault(paint, np.zeros_like(self.h))[s] += inside

    def limb(self, points, lift=.022, z=.004, cut=.006, paint=None, skin=0.):
        q = through(points)
        b = self._box(q[:, :2], q[:, 2].max())
        x0, y0, x1, y1 = b
        if x1 <= x0 or y1 <= y0:
            return
        Y, X = np.mgrid[y0:y1, x0:x1].astype('f4') / self.w
        best = np.full(X.shape, -9., 'f4')
        edge = np.full(X.shape, -9., 'f4')
        for x, y, r in q[:, :3]:
            d = np.hypot(X - x, Y - y)
            np.maximum(best, 1 - (d / r) ** 2, out=best)
            np.maximum(edge, r - d, out=edge)
        inside = np.clip(edge * self.w + .5, 0, 1)
        self._lay(b, np.sqrt(np.clip(best, 0, 1)), inside, lift, z, cut, paint, skin)

    def shape(self, points, lift=.018, round=.02, z=.004, cut=.006, paint=None, skin=0., smooth=False):
        q = through([*points, points[0]])[:, :2] if smooth else np.array(points, 'f8')
        b = self._box(q, 0.)
        x0, y0, x1, y1 = b
        im = Image.new('L', ((x1 - x0) * 4, (y1 - y0) * 4))
        ImageDraw.Draw(im).polygon([((x * self.w - x0) * 4, (y * self.w - y0) * 4) for x, y in q], fill=255)
        inside = np.asarray(im.resize((x1 - x0, y1 - y0), Image.BOX), 'f4') / 255
        d = ndi.distance_transform_edt(np.pad(inside, 1) > .5)[1:-1, 1:-1] / max(round * self.w, 1)
        self._lay(b, np.sqrt(np.clip(1 - (1 - np.clip(d, 0, 1)) ** 2, 0, 1)), inside, lift, z, cut, paint, skin)

    def groove(self, points, width=.008, deep=.007, smooth=True):
        q = through(points)[:, :2] if smooth and len(points) > 2 else np.array(points, 'f8')
        im = Image.new('L', (self.w * 2, self.H * 2))
        ImageDraw.Draw(im).line([(x * self.w * 2, y * self.w * 2) for x, y in q], fill=255, width=max(2, int(width * self.w * 2)), joint='curve')
        self.h -= deep * ndi.gaussian_filter(np.asarray(im.resize((self.w, self.H), Image.BOX), 'f4') / 255, .9)

    def dot(self, x, y, r, **k):
        self.limb([(x, y, r), (x + 1e-4, y, r)], **k)

    def scales(self, pitch=.034, deep=.0032):
        """Overlapping scales over every part laid with skin above nothing."""
        p = pitch * self.w
        Y, X = np.mgrid[0:self.H, 0:self.w].astype('f4')
        row = np.floor(Y / (p * .62))
        u = (X / p + .5 * (row % 2)) % 1 - .5
        v = Y / (p * .62) - row
        arc = np.abs(np.hypot(u * 1.15, v * .62) - .46)
        self.h -= deep * self.skin * np.clip(1 - arc / .10, 0, 1)
