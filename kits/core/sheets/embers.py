"""A fire's bed, painted with its heat: live coals, ash over them, and the skin of a log that is burning. One sheet with its own light.

    colour, height, shine, metres, alpha, glow = embers.embers()
    field.save(folder, 'CbEmber', colour, height, shine, metres, glow=glow)        # LOOKS: glow=1.6, gloss=10, spec=.05
    E = embers.stock('CbEmber')                                                    # rows coals, ash, char, cold: for lite/hearth.py

Heat shows where air gets in, between the lumps, and never on their tops, which are black or grey with ash. That is what tells a coal bed from orange paint."""
import numpy as np

from .field import develop, ease, mix, noise

METRES, ROWS = 1., dict(coals=.40, ash=.20, char=.24, cold=.16)


def rows():
    y, out = 0., {}
    for k, h in ROWS.items(): out[k] = (y+.003, y+h-.003); y += h
    return out


def stock(mat):
    from lite import craft
    return craft.Stock(mat, rows(), METRES, 'coal')


def _lumps(n, tall, size, seed):
    """Broken coal: how far each point is from the edge of its lump, the lump it is on, all wrapping along u."""
    from scipy.spatial import cKDTree
    g = np.random.default_rng(seed); h = round(tall*n); k = max(8, round(tall/size**2)); P = np.column_stack((g.random(k), g.random(k)*tall)); Q = np.vstack([P, P+[1, 0], P-[1, 0]]); y, x = np.mgrid[0:h, 0:n]/n; wob = noise(seed+1, 8, 60, 1., shape=(n, n))[:h]*size*.12; d, i = cKDTree(Q).query(np.column_stack(((x+wob).ravel(), (y-wob).ravel())), k=2)
    return ((d[:, 1]-d[:, 0])/size).reshape(h, n), (i[:, 0] % k).reshape(h, n), g


def embers(n=1024, seed=5, heat=1., ash=.5):
    C, H, G = np.zeros((n, n, 3), 'f4'), np.zeros((n, n), 'f4'), np.zeros((n, n, 3), 'f4'); big, mid, fine = noise(seed, 1, 6, 1.3, shape=(n, n)), noise(seed+1, 10, 70, 1., shape=(n, n)), noise(seed+2, 90, 480, .5, shape=(n, n)); y = 0
    black, grey, pale = (np.array(c, 'f4') for c in ((.022, .018, .016), (.20, .185, .17), (.42, .40, .37))); hue = lambda t: np.stack([np.clip(t*1.5, 0, 1), np.clip(t*t*.62, 0, 1), np.clip(t**4*.22, 0, 1)], -1)
    for k, tall in ROWS.items():
        a = round(y*n); y += tall; b = round(y*n); B, M, F = big[a:b], mid[a:b], fine[a:b]
        if k in ('coals', 'cold'):
            e, i, g = _lumps(n, tall, .036, seed+a); e, i = e[:b-a], i[:b-a]; own = g.random(i.max()+1)[i]; top = ease(e, .04, .55); h = top*.014*(.6+.7*own)+.0008*M+.0005*F; c = mix(np.broadcast_to(black*(1+.35*F)[..., None].clip(.3, 2), (*h.shape, 3)), grey, ash*(1.2 if k == 'coals' else 1.9)*ease(top+.5*M+.6*(own-.5), .5, 1.5))
            t = np.clip((1-ease(e, .0, .30))*.95*ease(B+.5*(own-.5)*2, -1.0, .8)+.42*ease(own, .62, 1.)*(.6+.4*M).clip(0, 1)*ease(B, -.6, .9)*(1-.5*top), 0, 1)*heat*(k == 'coals')
        elif k == 'ash': h = .004*M+.0016*F+.003*B; c = mix(np.broadcast_to(grey, (*h.shape, 3)), pale, ease(.6*M+.5*F+.3*B, -.6, 1.2)); c = c*(1-.75*(F+.6*M > 1.75))[..., None]; t = np.zeros_like(h)
        else:          # a log's skin in the fire: split across into blocks, glowing down in the splits
            v = (np.arange(b-a)/(b-a))[:, None]; x = np.arange(n)[None]/n; w = .012*noise(seed+8, 2, 14, 1.2, shape=(n, n))[a:b]; g = np.random.default_rng(seed+9); e, i, _ = _lumps(n, tall, .030, seed+12); e = e[:b-a]; e = .6*e+.4*np.abs(((x+w)*26+np.round((v+w*3)*7)*.5) % 1-.5)*1.3; top = ease(e, .05, .32); h = .010*top+.0007*F+.001*M; c = mix(np.broadcast_to(black*1.15*(1+.4*F)[..., None].clip(.4, 2), (*h.shape, 3)), grey*.9, .60*ash*ease(top+.8*M+.5*B, .9, 2.1)); t = (1-ease(e, .0, .17))*ease(B+.3*M, -.3, 1.)*heat
        t = t.astype('f4'); C[a:b] = mix(c, np.array([.55, .11, .012], 'f4'), .8*t); H[a:b] = h; G[a:b] = hue(t)
    c, h, s = develop(C.clip(0, 1), H, np.full((n, n), .05, 'f4'), METRES, 'stone', .35); return c, h, s, METRES, None, G.clip(0, 1)
