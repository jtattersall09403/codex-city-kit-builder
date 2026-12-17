"""Preserve UV winding through SSE half-float quantisation, per triangle."""
import numpy as np


def area2(uv):
    q = np.asarray(uv, dtype=np.float64)
    a, b = q[..., 1, :] - q[..., 0, :], q[..., 2, :] - q[..., 0, :]
    return a[..., 0]*b[..., 1] - a[..., 1]*b[..., 0]


def pack_uv(uv, key, *, atlas=False):
    """Modify a writable UV view. Move across whole tile repeats before changing shape."""
    if atlas:
        if not np.isfinite(uv).all() or (uv<0).any() or (uv>1).any():
            raise ValueError((key,'atlas coordinates outside the sheet'))
        encoded=area2(uv.astype('f2'))
        if not np.all(encoded*area2(uv)>0):
            raise ValueError((key,'collapsed or reversed atlas triangle'))
        return float(abs(encoded).min())
    uv -= np.rint(uv.mean(axis=1, keepdims=True))
    area = area2(uv)
    if not np.all(np.isfinite(area)) or (area == 0).any():
        raise ValueError((key, 'invalid source UV area'))
    encoded = area2(uv.astype('f2'))
    weak = encoded * area <= 0
    if weak.any():
        uv[weak] -= np.round(uv[weak, :1])
        encoded[weak] = area2(uv[weak].astype('f2'))
    for idx in np.flatnonzero(encoded * area <= 0):
        p = uv[idx]
        # Test all one-ULP neighbours. Keep the original handedness even
        # if quantisation inverted a narrow triangle rather than closing it.
        options = np.tile(p.astype('f2'), (12, 1, 1))
        cells = options.reshape(12, 6)
        indices = np.arange(12), np.arange(12) // 2
        direction = np.tile(np.array([-np.inf, np.inf], dtype='f2'), 6)
        cells[indices] = np.nextafter(cells[indices], direction)
        candidate = area2(options)
        error = np.where(candidate * area[idx] > 0, abs(candidate - area[idx]), np.inf)
        best = error.argmin()
        if not np.isfinite(error[best]):
            raise ValueError((key, 'unrepresentable UV triangle', p))
        uv[idx] = options[best]
    actual = area2(uv.astype('f2'))
    if not np.all(actual * area > 0):
        raise ValueError((key, 'UV tangent lost after packing'))
    return float(abs(actual).min())
