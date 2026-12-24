"""Every rock and bank as a game file, its row, its sheets, and the stretches made of them.   python cities/rocks/build.py [country ...]

Writes cities/rocks/draft: bases.json (model, bounds, seat, ends, what grows where), refs.jsonl (the stretches, each at its own spot),
lod/lod.json, cost.json, and the game files under Data/, which are never committed. A country not named keeps the rows it has.
"""
import hashlib, json, math, sys
from pathlib import Path
import numpy as np
import countries, kit, scene, stretch
from lite import dds, nif

HERE = Path(__file__).resolve().parent; D = HERE / 'draft'; U = 70.; FOLDER = 'Argonia\\Rocks'; STANDS = tuple(countries.KINDS)
LOOKS = {**{k: dict(sheet=f'Rocks\\{k}', gloss=28, spec=countries.SHINE.get(k, .3), solid=countries.UNDERFOOT.get(k, 'stone')) for k in countries.SHEETS}, 'cover': dict(sheet='Rocks\\cover', gloss=16, spec=.2, cutout=True, two=True, solid='dirt')}


def model(c, k): return f'ARGRok{countries.KINDS[c].word}{k}'


def far(m): lo, hi = m.bounds(); return m.far is not None and float((hi - lo).max()) > 7.


def spots(c, seed, m, most=5):
    """Level places on a piece where a plant can root, at least 1.4 m apart: (x, y, z, kind), metres."""
    g = np.random.default_rng(seed); kinds = countries.GROWS[c]; out = []; P = np.concatenate([r[0] for q in m.merged().values() for r in [q]]); n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); a = np.linalg.norm(n, axis=1); ok = np.flatnonzero((n[:, 2] > .86 * a) & (a > .12) & (P[..., 2].mean(1) > .25))
    for i in g.permutation(ok):
        p = P[i].mean(0)
        if len(out) < most and all(math.dist(p, q[:3]) > 1.4 for q in out): out.append([*(round(float(v), 2) for v in p), kinds[int(g.integers(len(kinds)))]])
    return out


def pictured(L):
    """Is every large piece of a stretch in one of its own near pictures? The draft holds only such stretches, and `rows`, where every piece stands: nothing in it is unseen."""
    import handover
    big = {}
    for i, (k, at, yaw, s) in enumerate(L.refs):
        if k not in L.P: continue
        lo, hi = (np.array(v) for v in L.P[k].bounds())
        if (hi - lo).max() * s * U < handover.BIG: continue
        x, y, z = (lo + hi) / 2 * s; big[i] = (k, '', (at[0] + x * math.cos(yaw) - y * math.sin(yaw)) * U, (at[1] + x * math.sin(yaw) + y * math.cos(yaw)) * U, (at[2] + z) * U, (hi - lo).max() * s * U / 2)
    seen = set(); [seen.update(handover.saw(big, [p * U for p in v['eye']], [p * U for p in v['aim']])) for v in L.view]; return set(big) <= seen


def main(which):
    which = which or STANDS; D.mkdir(exist_ok=True); (D / 'lod').mkdir(exist_ok=True); near, away, B, L, R = [], [], {}, [], []
    for i, c in enumerate(STANDS):
        P = kit.pieces(c); box = lambda m: (lambda lo, hi: [*(math.floor(v * U) for v in lo), *(math.ceil(v * U) for v in hi)])(*m.bounds())
        for j, (k, m) in enumerate(P.items()):
            n = model(c, k); f = rf'{FOLDER}\{n}'; near.append(dict(path=D / f'Data/meshes/Argonia/Rocks/{n}.nif', big=k == 'Landmark', parts=m.merged(), boxes=m.boxes, hulls=m.hulls))
            B[n] = dict(model=f + '.nif', sig='STAT', obnd=box(m), country=c, seat=round(m.seat, 2), high=round(float(m.high), 2), ends=[[round(v, 3) for v in e] for e in m.ends], grows=spots(c, j, m), **({'up': round(m.up, 2)} if getattr(m, 'up', 0) else {}))
            if far(m): away.append(dict(path=D / f'Data/LOD/meshes/Argonia/Rocks/{n}_lod_0.nif', name=f'{n}_lod_0', far=True, parts=m.far.merged())); L.append(dict(model=f + '.nif', lod=f + '_lod_0.nif', triangles=m.far.count))
        for q, (s, f) in enumerate(stretch.lands(c).items()):
            T = f(c)
            if not pictured(T): continue
            for r, (k, at, yaw, scale) in enumerate(T.refs):
                n = model(c, k); R.append(dict(id=f"rocks/{hashlib.sha1(f'{c}/{s}/{r}'.encode()).hexdigest()[:16]}", key=n, section=f'{c} {s}', pos=[round(at[0] * U + q * 20000, 1), round(at[1] * U + i * 30000, 1), round(at[2] * U, 1)], turn=round(-yaw % (2 * math.pi), 4), scale=scale, what=s))
    a = nif.write(near, 'Argonia', LOOKS); b = nif.write(away, 'Argonia', LOOKS); dump = lambda rows: '[\n' + ',\n'.join(json.dumps(r) for r in rows) + '\n]\n'
    (D / 'bases.json').write_text('{\n' + ',\n'.join(f'{json.dumps(k)}: {json.dumps(v)}' for k, v in B.items()) + '\n}\n'); (D / 'lod/lod.json').write_text(dump(L)); (D / 'refs.jsonl').write_text(''.join(json.dumps(r) + '\n' for r in R))
    for n in ('cover', *countries.SHEETS):              # the packer reads name.png and name_n.png
        if not (kit.MAPS / f'{n}.png').exists(): kit.sheets([n])
    t = D / 'Data/textures/Argonia/Rocks'; want = [n for n in ('cover', *countries.SHEETS) if not (t / f'{n}.dds').exists() or (t / f'{n}.dds').stat().st_mtime < (kit.MAPS / f'{n}.png').stat().st_mtime]
    if want: print(dds.pack(kit.MAPS, t, want, {n: 2048 for n in want}, 3))
    print(len(a), 'models', sum(v['triangles'] for v in a.values()), 'triangles;', len(b), 'far', sum(v['triangles'] for v in b.values()), 'triangles;', len(R), 'placed')


if __name__ == '__main__': main(sys.argv[1:])
