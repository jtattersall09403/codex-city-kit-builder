"""How dressed each street and outdoor space of Tsonac looks to a walker (kits/core/lite/dressed.py: the bar and how it is taken).

    python cities/tsonac/exterior/ts_dressed.py [SPACE ...] [--write]      a line for each; --write keeps them in draft/dressed.json

The drawn city, our own furniture and the ground, with a stand-in for every plant and held thing the game puts there: arched leaves of the
height and breadth its row asks for, and a held thing's own outlines pulled up to its height. The stand-ins are thinner than the game's plants.
"""
import json, sys
import numpy as np
from shapely import box, unary_union
import ts_build as B
import ts_plan as T
import ts_street
import ts_green
from ts_spaces import INFO
from lite import dressed, plants
import lean

K = B.K
KIND = lambda use: 'street' if use in ('street', 'gate') else 'yard'
MADE = [(ts_green, 'climb'), (K, 'awning'), (K, 'lantern'), (K, 'vines'), (B, 'hide_frame'), (B, 'pots'), (B, 'planter')] + [(ts_street, k) for k in ('brazier', 'stall', 'bench', 'labour', 'signs', 'banners') if hasattr(ts_street, k)]
LEAF = ('vine', 'cloth', 'hide', 'lantern')


def built():
    """(city, {id of an array: it is dressing}): what is dressing is marked as its maker makes it, before it is joined to a wall."""
    mark = set(); olds = []
    def wrap(mod, name):
        f = getattr(mod, name); olds.append((mod, name, f))
        def g(*a, **k):
            ms = [q for q in (*a, *k.values()) if isinstance(q, lean.Mesh)] + [m for q in a if hasattr(q, 'mesh') for m in q.mesh.values()]
            n = {(id(m), mat): len(v) for m in ms for mat, v in m.tri.items()}
            out = f(*a, **k)
            ms += [m for q in a if hasattr(q, 'mesh') for m in q.mesh.values()]
            for m in {id(m): m for m in ms}.values():
                for mat, v in m.tri.items():
                    mark.update(id(x) for x in v[n.get((id(m), mat), 0):])
            return out
        setattr(mod, name, g)
    for q in MADE:
        wrap(*q)
    try:
        c = B.city()
    finally:
        for mod, name, f in olds:
            setattr(mod, name, f)
    return c, mark


def soup(c, mark):
    """(triangles, whether each is dressing) of all that is drawn, but for the plants."""
    import ts_dress, ts_yard, ts_rocks, ts_preview
    tri, on = [], []
    def put(t, flag):
        t = np.asarray(t)[..., :3]; tri.append(t); on.append(np.broadcast_to(flag, len(t)))
    for k, m in c.mesh.items():
        if k == 'Leaf':
            continue
        for mat, v in m.tri.items():
            for a in v:
                put(a, (np.ptp(a[..., 2], axis=1) > .02) if mat == 'vine' else mat in LEAF or id(a) in mark)         # leaf litter lies on the paving and is paving
    made = {}
    for _, r, p, yaw in ts_dress.placed():
        n = r['piece']
        if n not in made:
            made[n] = ts_yard.build(n)
        m = lean.Mesh('t'); m.add(made[n], p, yaw)
        for a in m.arrays().values():
            put(a, True)
    P = ts_dress.pieces()['pieces']
    for _, r, p, yaw in ts_dress.placed(False):
        q = P[r['piece']]; R = np.array(((np.cos(yaw), -np.sin(yaw)), (np.sin(yaw), np.cos(yaw))))
        for l in q['layers']:
            for o in l['outlines']:
                o = np.array(o) @ R.T + p[:2]; o2 = np.roll(o, -1, 0); z0, z1 = p[2] + l['z'][0], p[2] + l['z'][1]; f = lambda a, z: np.column_stack((a, np.full(len(a), z))); mid = np.tile(o.mean(0), (len(o), 1))
                put(np.concatenate([np.stack((f(o, z0), f(o2, z0), f(o2, z1)), 1), np.stack((f(o, z0), f(o2, z1), f(o, z1)), 1), np.stack((f(o, z1), f(o2, z1), f(mid, z1)), 1)]), q['kind'] != 'rug')
    put(ts_rocks.laid(c.rocks).arrays()['rock'], False); put(c.ground if hasattr(c, 'ground') else np.zeros((0, 3, 3)), False)
    return tri, on


def grown(rows):
    T_ = [t for q in rows for t in plants.stand_in(q)]
    return np.concatenate([t for t in T_ if len(t)])


def outlines():
    """{space: (kind, [outline of each length], ground)}"""
    import ts_dress
    use = {q['id']: q['use'] for q in json.loads((ts_dress.DRAFT / 'spaces.json').read_text())['spaces']}; out = {}
    for name in T.FLATS:
        i = ts_dress.ident(name); g = unary_union([box(*T.m2(q)) for q in T.FLATS[name]] + [box(*T.m2(q[1:5])) for q in T.STAIRS if q[0] == name]); k = KIND(use[i])          # its flights are walked too: the outline draft/spaces.json gives
        out[i] = (k, dressed.lengths(g) if k == 'street' else [g])
    return out


GROUND = lambda x, y: float(T.RASTER.at(x, y)[1])


def main(argv):
    import ts_plants
    only = [a for a in argv if a[:2] != '--']
    c, mark = built(); tri, on = soup(c, mark); g = grown(ts_plants.rows(c))
    T_ = np.concatenate([*tri, g]).astype('f4'); D = np.concatenate([*on, np.ones(len(g), bool)]); rows, bad = {}, 0
    np.savez(B.HERE.parents[2] / 'work/ts/dressed.npz', T=T_, D=D, P=len(T_) - len(g))
    for i, (kind, parts) in outlines().items():
        if only and i not in only:
            continue
        for j, o in enumerate(parts):
            r = dressed.measure(T_, D, o, kind, GROUND); n = i + (f' {j + 1}' if len(parts) > 1 else ''); bad += not r['good']
            rows[n] = dict(kind=kind, dressed=round(r['dressed'], 3), blank=round(r['blank'], 3), stands=r['stands'], good=bool(r['good']))
            print(f"{'ok   ' if r['good'] else 'UNDER'} {n:22} {kind:6} dressed {r['dressed']:.3f}  blank {r['blank']:.2f}  {r['stands']} stands")
    print(f'{len(rows)} measured, {bad} under the bar')
    if '--write' in argv and not only:
        (B.HERE.parent / 'draft/dressed.json').write_text(json.dumps(dict(bar=dressed.BAR, rows=rows), indent=1) + '\n')
    return bool(bad)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
