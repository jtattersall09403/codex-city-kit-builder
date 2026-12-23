"""Camera-independent UV phase diagnostic for matched surface samples.

Run directly for a synthetic four-face regression. No game or ray backend needed.
This measures correspondence offsets; it does not alter production meshes.
"""
import numpy as np


def diagnose(delta, face, weights, resolution=2048):
    delta = np.asarray(delta, dtype=float)
    face = np.asarray(face)
    weights = np.asarray(weights, dtype=float)
    if (delta.ndim != 2 or delta.shape[1] != 2 or face.shape != (len(delta),)
            or weights.shape != face.shape or not len(delta)
            or not np.isfinite(delta).all() or not np.isfinite(weights).all()
            or np.any(weights <= 0) or resolution <= 0):
        raise ValueError('Invalid matched samples')

    def fit(d, w):
        z = np.average(np.exp(2j*np.pi*d), axis=0, weights=w)
        offset = np.angle(z)/(2*np.pi)
        residual = d-offset
        error = np.linalg.norm(residual-np.rint(residual), axis=1)*resolution
        return {'offset': offset.tolist(), 'coherence': np.abs(z).tolist(),
                'mean_texels': float(np.average(error, weights=w))}

    return {'whole': fit(delta, weights), 'faces': {
        str(k): fit(delta[face == k], weights[face == k]) for k in np.unique(face)}}


def regression():
    face = np.repeat(np.arange(4), 16)
    delta = np.repeat([[.125,0],[-.125,0],[.375,0],[-.375,0]],16,axis=0)
    weights = np.ones(len(face))
    report = diagnose(delta, face, weights)
    assert report['whole']['mean_texels'] > 400
    assert min(report['whole']['coherence']) < .85
    assert all(r['mean_texels'] < 1e-8 for r in report['faces'].values())
    wrapped = diagnose(delta + [2,-3], face, weights)
    for key in report['faces']:
        np.testing.assert_allclose(wrapped['faces'][key]['offset'], report['faces'][key]['offset'], atol=1e-12)
    try:
        diagnose(delta, face, weights*0)
    except ValueError:
        pass
    else:
        raise AssertionError('Zero weights accepted')
    return report


if __name__ == '__main__':
    import json
    print(json.dumps(regression(), indent=2))
