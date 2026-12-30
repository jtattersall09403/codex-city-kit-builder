"""What the ground is made of round the city, as strokes the place builder's painter reads, and planes that hide what stands behind.

The strokes name the look wanted by a word; the texture's own editor id is chosen by whoever holds the game's list.
"""
from math import atan2
import numpy as np
from shapely import LineString
import ts_build as B
import ts_plan as T

WANT = dict(leaf='wet jungle floor, leaf litter, no grass', path='trodden dark earth, no grass', mud='dark river mud, no grass', moss='mossy rock and roots, no grass')


def strokes(world):
    w2 = lambda p: world((p[0], p[1], 0))[:2]
    o = B._o
    rows = [dict(id='ground.city', want='path', polygon=[w2(p) for p in list(o.buffer(1.2, join_style='mitre').simplify(.4).exterior.coords)[:-1]], strength=1., why='bare earth wherever paving stops short, so no grass comes through the stones'),
            dict(id='ground.rim', want='leaf', points=[w2(p) for p in list(o.buffer(5).simplify(1.).exterior.coords)], width=560, strength=.9, why='leaf litter against the city wall and beds'),
            dict(id='ground.bank', want='mud', points=[w2(p) for p in ((T.QUAY_EDGE + 1, -44), (T.QUAY_EDGE + 1, 24))], width=420, strength=1., why='the river bed and bank under the quay'),
            dict(id='ground.back', want='moss', points=[w2(p) for p in ((-57, -46), (-57, 0), (-54, 30), (-40, 52), (-22, 56))], width=700, strength=.8, why='the steep made ground behind the pyramid and under the Tselan gate')]
    for i, r in enumerate(B.ROADS):
        rows.append(dict(id=f'ground.road.{i + 1}', want='path', points=[w2(p) for p in r.coords], width=330, strength=1., why='the road to the ' + ('Tselan' if i == 0 else 'Thorn') + ' gate'))
    return dict(status='symbolic: resolve each want to a grassless land texture', want=WANT, rows=rows)


def occlusion(c, world):
    good, leaks = tight(c)
    return dict(status='at most 45, the largest that hold: upright, inside closed stone, every level and rising line tested against the built walls', planes=[dict({k: v for k, v in p.items() if k != 'open'}, at=world(p['at'])) for p in good])


def tight(c, best=45):
    """The best planes that hold: every level or rising line from a plane meets stone or a shut door (three lines in 4,320 may slip a joint)."""
    from embreex import rtcore_scene as rs
    from embreex.mesh_construction import TriangleMesh
    tri = [v[:, :, :3] for n, m in c.mesh.items() if n != 'Leaf' for q, v in m.arrays().items() if q not in ('vine', 'cloth', 'hide')]
    for d in c.doors:                   # a shut door stops a line of sight
        a, b = np.array((np.cos(d['yaw']), np.sin(d['yaw']), 0)), np.array((0, 0, 1.))
        w, h = (d['size'][0], d['size'][1]) if d.get('double') else B.K.LEAF[:2]
        o = np.array((*d['pos'][:2], d['sill']))
        tri.append(np.array(((o, o + a * w, o + a * w + b * h), (o, o + a * w + b * h, o + b * h))))
    for v in T.BUILD.values():          # earth and paving banked against a wall hide it, and the wall behind is left out
        r = T.m2(v['rect']); z0 = v['floor'] - 4
        for a, b, n in (((r[0], r[1]), (r[2], r[1]), (0, -1)), ((r[2], r[1]), (r[2], r[3]), (1, 0)), ((r[2], r[3]), (r[0], r[3]), (0, 1)), ((r[0], r[3]), (r[0], r[1]), (-1, 0))):
            a, b, n = (np.array(q, float) for q in (a, b, n))
            for t in np.arange(0, 1, .05):
                p, q = a + (b - a) * t, a + (b - a) * (t + .05)
                x, y = (p + q) / 2 + n * .5
                k, h, _ = T.RASTER.at(x, y)
                h = h if k in (1, 2) else float(B.land(x, y)) if not k else v['floor']
                tri.append(np.array((((*p, z0), (*q, z0), (*q, h)), ((*p, z0), (*q, h), (*p, h)))))
    s = rs.EmbreeScene(); TriangleMesh(s, np.concatenate(tri).astype('f4'))
    out, leaks = [], []
    for p in planes(lambda v: [float(q) for q in v])['planes']:
        w, h = p['wide'] / 70, p['high'] / 70
        a, b = np.meshgrid(np.linspace(-.48, .48, 9), np.linspace(-.46, .46, 5))
        O = np.array(p['at']) + np.outer(a.ravel() * w, (1, 0, 0) if p['along'] == 'x' else (0, 1, 0)) + np.outer(b.ravel() * h, (0, 0, 1))
        far = 0
        for t in np.arange(0, 2 * np.pi, np.pi / 12):
            for up in (0, .35, .8, 1.2):
                d = np.array((np.cos(t) * np.cos(up), np.sin(t) * np.cos(up), np.sin(up)))
                got = np.asarray(s.run(O.astype('f4'), np.tile(d, (len(O), 1)).astype('f4'), dists=np.full(len(O), 200, 'f4'), query='DISTANCE'))
                far += int((got > 30).sum())
        (leaks if far > 3 else out).append(dict(p, open=far))
    out.sort(key=lambda p: -p['wide'] * p['high'])
    return out[:best], leaks


def planes(world):
    """Upright planes inside solid stone, two crossing in each house that stands two metres clear, four in the pyramid."""
    out = []
    def add(what, x, y, z0, z1, wide, along):
        out.append(dict(inside=what, at=world((x, y, (z0 + z1) / 2)), wide=round(wide * 70), high=round((z1 - z0) * 70), along=along))
    for k, v in T.BUILD.items():
        r = T.m2(v['rect']); s = v['sides']
        d = {q: s[q]['d'] * T.U if s[q]['k'] in B.OPEN else 0. for q in 'SENW'}
        x0, x1, y0, y1 = r[0] + d['W'] + .3, r[2] - d['E'] - .3, r[1] + d['S'] + .3, r[3] - d['N'] - .3
        z0, z1 = v['floor'] - .4, v['roof'] - .1
        add(k, (x0 + x1) / 2, (y0 + y1) / 2, z0, z1, x1 - x0, 'x'); add(k, (x0 + x1) / 2, (y0 + y1) / 2, z0, z1, y1 - y0, 'y')
    yc, u, h = T.PYR['y'], T.U, 16 * T.RISE
    for i, (hw, a, b) in enumerate(((8.6, T.S, T.S + h), (7.3, T.S + h, T.S + 2 * h), (6., T.S + 2 * h, B.SUMMIT - .2))):
        add('Xanmeer', T.PYR['x0'] + (6 + i * 1.) * u, yc, a, b, 2 * hw * u, 'y')
    add('Xanmeer', T.PYR['x0'] + 7 * u, yc, T.S, B.SUMMIT - .2, 9.5 * u, 'x')
    return dict(planes=out)
