"""python cities/show-imperial-above/build.py [scene ...] [--no-models]     Every scene of the show: its spaces worked out and furnished, the kit's models and sheets, and the rows that place them.

Writes draft/ (rows, rooms, yards), draft/Data (models and sheets, never committed) and scenes.json. A scene not named keeps what it has."""
import hashlib, importlib, json, math, pickle, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from scenekit import D, HERE, ROOT, looks
import dig
from lite import dds, nif, shade
from lite.cliff import normals, simplify
U = 70.; FOLDER = 'Argonia\\ImperialAbove'; AT = dict(cage=(0, 0), fort=(200, 0), light_=(400, 0), street=(600, 0)); PEOPLE = ['empire']; KEEP = ROOT/'work/imperial-above/scenes'
HALF = 78


def lean(P, outdoors):
    """Faces nobody can ever see go, piece by piece: what one piece hides of another stays, so a piece may be moved."""
    from lite import unseen
    import hashlib as h_
    d = KEEP.parent/'lean'; d.mkdir(parents=True, exist_ok=True)
    for k, m in P.items():
        if m.count < 300 or 'Climber' in k: continue
        h = h_.sha1(b'2'); [h.update(a.encode()+b''.join(np.asarray(v).astype('f4').tobytes() for q in r for v in q)) for a, r in sorted(m.parts.items())]; f = d/f'{h.hexdigest()[:20]}.pkl'
        if f.exists(): m.parts = pickle.loads(f.read_bytes()); continue
        keep = {n: list(m.parts[n]) for n in ('iwstone', 'iwbrick', 'iwearth') if n in m.parts}          # the joints show what lies behind the stones: that stays
        unseen.drop({k: m}, [(k, (0, 0, 0), 0., 1.)], lambda x, y: np.full(np.shape(x), -9.), skip=looks.CUT, clear=looks.CUT, n=40); m.parts.update(keep); f.write_bytes(pickle.dumps(m.parts))


def spaces(name):
    """One scene's spaces, furnished: everything that is made of it, as plain data."""
    M = importlib.import_module(name); S = M.SCENE; out = S['outside'](); rooms = [f() for f in S['rooms']]; bad = []
    for q in (out, *rooms):
        if q is out: q.world = [(AT[name][0])*U, (AT[name][1])*U, 0.]
        bad += [f'{q.name}: {i}: {w}' for i, w in q.write()]
    keys = {r['key'] for q in (out, *rooms) for r in q.refs}; K = {k: dig.KEEP[k] for k in sorted(keys)}; s = {}
    for q in (out, *rooms):                                              # the dark in corners, once a piece: where it stands first
        seen = {}; [seen.setdefault(r['key'], r) for r in q.refs]; s.update({k: 1 for k in seen})
    P = {k: m for k, m in K.items() if 'TreeStandIn' not in k}; lean(P, {r['key'] for r in out.refs})
    shade.place(P, [(k, ((int(hashlib.sha1(k.encode()).hexdigest()[:6], 16) % 4096)*60., (int(hashlib.sha1(k.encode()).hexdigest()[6:12], 16) % 4096)*60., 0), 0., 1., k) for k in P], low=.42, reach=1.6, skip=('iwleaf', 'iwmoss', 'iwfibre'))
    out.scene = {k: v for k, v in S.items() if k not in ('outside', 'rooms', 'land')}; X = np.arange(-HALF, HALF+1, 1.); Z = S['land'] if 'land' in S else out.shape; Gx, Gy = np.meshgrid(X, X); z = Z(Gx, Gy)
    KEEP.mkdir(parents=True, exist_ok=True); rec = lambda q: dict(name=q.name, refs=q.refs, fires=q.fires, lights=q.lights, plants=q.plants, water=q.water, doors=q.doors, trees=q.trees, outside=q.outside)
    # the workings' names say Wrk; this kit's models are its own files
    (KEEP/f'{name}.pkl').write_bytes(pickle.dumps(dict(pieces=K, out=rec(out), rooms=[rec(q) for q in rooms], scene=out.scene, z=z, x=X, bad=bad))); return name, bad


def far(m):
    """A piece as it is drawn from far off: a seventh of its triangles or fewer."""
    if getattr(m, 'far', None) is not None: return m.far.merged()
    out = {}
    for k, (P, UV, C, N) in m.merged().items():
        if k in ('iwmoss', 'iwglass'): continue
        n = len(P)
        if n < 24: out[k] = (P, UV, C, N); continue
        V = P.reshape(-1, 3); W, i, inv = np.unique(np.round(V, 3), axis=0, return_index=True, return_inverse=True); T = inv.ravel().reshape(-1, 3); T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]
        if len(T) < 8: continue
        v, t = simplify(W, T, max(8, n//9))
        if not len(t): out[k] = (P, UV, C, N); continue
        nn, _ = normals(v, t, .5); from scipy.spatial import cKDTree; j = cKDTree(V).query(v[t].reshape(-1, 3))[1]; out[k] = (v[t], UV.reshape(-1, 2)[j].reshape(-1, 3, 2), C.reshape(-1, 3)[j].reshape(-1, 3, 3), nn)
    return out


def main(a):
    t0 = time.time(); names = [n for n in AT if (HERE/f'{n}.py').exists()]; todo = [n for n in a if not n.startswith('-')] or names; looks.main(); bad = []; todo = [] if '--kept' in a else todo
    with ProcessPoolExecutor(4) as ex:
        for n, b in ex.map(spaces, todo): print(f'{n}: {len(b)} faults in its furnishing, {time.time()-t0:.0f} s', flush=True); bad += b
    S = {n: pickle.loads((KEEP/f'{n}.pkl').read_bytes()) for n in names if (KEEP/f'{n}.pkl').exists()}; P = {}; [P.update(s['pieces']) for s in S.values()]
    B, R, FI, LI, PL, WA, DO, SC, TR = {}, [], [], [], [], [], [], [], []; w = lambda p, o: [round((p[0]+o[0])*U, 1), round((p[1]+o[1])*U, 1), round(p[2]*U, 1)]; near, away, outdoors = [], [], set()
    x0 = min(AT[n][0] for n in S)-HALF; x1 = max(AT[n][0] for n in S)+HALF; X, Y = np.arange(x0, x1+1, 1.), np.arange(-HALF, HALF+1, 1.); H = np.full((len(Y), len(X)), -1.6)
    for n, s in S.items():
        o = AT[n]; q = s['out']; outdoors |= {r['key'] for r in q['refs']}
        for r in q['refs']: R.append(dict(id=f"ia/{hashlib.sha1(r['id'].encode()).hexdigest()[:14]}", key=r['key'], section=f"{n} {r['section']}", pos=w(r['at'], o), turn=round(-r['yaw'] % (2*math.pi), 4), scale=r['scale']))
        FI += [dict(f, id=f"{n}-{f['id']}", at=w(f['at'], o)) for f in q['fires']]; LI += [dict(l, at=w(l['at'], o), radius=l['radius']) for l in q['lights']]; PL += [dict(p, at=w(p['at'], o)) for p in q['plants']]
        TR += [dict(id=f'{n}-tree-{i}', kind='tree', at=w((x, y, z), o), tall=round(h, 1)) for i, (x, y, z, h) in enumerate(q['trees'])]
        WA += [dict(outline=[w((*p, 0), o)[:2] for p in v['outline']], level=round(v['z']*U, 1), kind=v.get('kind', 'marsh')) for v in q['water']]
        for d in q['doors']: p, v = d['position'], d['arrival']; DO.append(dict(slot=d['slot'], building=n, kind='entry', key=d['leaf'], pos=w(p, o), turn=round(-p[3] % (2*math.pi), 4), arrival=[*w(v, o), round(-v[3] % (2*math.pi), 4)], facing=round(-v[3] % (2*math.pi), 4)))
        i = np.rint((s['x']+o[0]-X[0])).astype(int); H[:, i] = s['z'][:len(Y)]
        e = s['scene']; SC.append(dict(id=e['id'], title=e['title'], peoples=PEOPLE, review=e['review'], line=e['line'], centre=list(o), radius=e['radius'], rooms=[v['name'] for v in s['rooms']], start=[e['start'][0]+o[0], e['start'][1]+o[1], round(float(e['stand'] if 'stand' in e else s['z'][int(np.argmin(np.abs(s['x']-e['start'][1]))), int(np.argmin(np.abs(s['x']-e['start'][0])))]), 2)+.05, e['start'][2]], hour=e['hour'],
                  views=[dict(name=v[0], **({'room': v[1]} if v[1] else {}), eye=list(v[2]) if v[1] else [v[2][0]+o[0], v[2][1]+o[1], v[2][2]], look=list(v[3]) if v[1] else [v[3][0]+o[0], v[3][1]+o[1], v[3][2]], lens=v[4], **({'hour': v[5]} if len(v) > 5 else {})) for v in e['views']], stands_for=e['stands_for'], covers=e.get('covers', []), props='imp'))
    for k, m in P.items():                                                # a wall with a window in its name is no shelf: nobody lays goods on what is longer than 4.6 m
        lo, hi = m.bounds(); big = m.count > 6000 and 'TreeStandIn' not in k; kind = 'tree' if 'TreeStandIn' in k else 'hall' if m.count > 40000 else 'building' if big else None; path = D/f'Data/meshes/Argonia/ImperialAbove/{k}.nif'
        near.append(dict(path=path, parts=m.merged(), boxes=m.boxes, hulls=m.hulls, **({'kind': kind} if kind else {}), **({'big': True} if big else {}), **({'goods': False} if float((hi-lo).max()) > 4.6 else {}))); B[k] = dict(model=f'{FOLDER}\\{k}.nif', sig='DOOR' if 'Door' in k else 'STAT', obnd=[*(math.floor(v*U) for v in lo), *(math.ceil(v*U) for v in hi)])
        if k in outdoors and float((hi-lo).max()) > 7.: away.append(dict(path=D/f'Data/LOD/meshes/Argonia/ImperialAbove/{k}_lod_0.nif', name=f'{k}_lod_0', far=True, parts=far(m)))
    if '--no-models' not in a:
        made = {q['path'] for q in near+away}; [f.unlink() for f in (*(D/'Data/meshes/Argonia/ImperialAbove').glob('*.nif'), *(D/'Data/LOD/meshes/Argonia/ImperialAbove').glob('*.nif')) if f not in made]
        stamp = KEEP.parent/'written.json'; old = json.loads(stamp.read_text()) if stamp.exists() else {}; look = repr(sorted(looks.LOOKS.items()))+(ROOT/'kits/core/lite/nif.py').read_text(); new = {}
        def mark(q): h = hashlib.sha1(look.encode()); [h.update(k.encode()+b''.join(np.asarray(v).astype('f4').tobytes() for v in t)) for k, t in sorted(q['parts'].items())]; h.update(repr((np.round(np.array([[*np.ravel(b)] for b in q.get('boxes', ())], float), 4).tolist(), [np.round(np.asarray(z, float), 4).tolist() for z in q.get('hulls', ())], q.get('kind'), q.get('big'))).encode()); return h.hexdigest()
        new = {str(q['path']): mark(q) for q in near+away}; todo_ = lambda Q: [q for q in Q if not q['path'].exists() or old.get(str(q['path'])) != new[str(q['path'])]]
        for Q in (todo_(near), todo_(away)):
            if Q: nif.write(Q, 'Argonia', looks.LOOKS); print(len(Q), 'models written', f'{time.time()-t0:.0f} s')
        stamp.write_text(json.dumps(new)); print(len(near), 'models', sum(len(v[0]) for q in near for v in q['parts'].values()), 'triangles')
        t = D/'Data/textures/Argonia/ImperialAbove'; want = [k for k in looks.PAINT if not (t/f'{k}.dds').exists() or (t/f'{k}.dds').stat().st_mtime < (looks.MAPS/f'{k}.png').stat().st_mtime]
        if want: dds.pack(looks.MAPS, t, want, {k: 2048 if k in looks.BIG else 1024 for k in want}, 3)
    dump = lambda f, v: (D/f).write_text(json.dumps(v, separators=(',', ':'))); (D/'refs.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in R)); dump('bases.json', B); dump('fires.json', FI); dump('lights.json', LI); dump('plants.json', PL); dump('trees.json', TR); dump('water.json', WA); dump('interactions.json', DO); dump('reservations.json', []); dump('counts.json', dict(anchor=[0, 0], placed=len(R), models=len(B), rooms=sum(len(s['rooms']) for s in S.values()), doors=len(DO)))
    np.savez_compressed(D/'land.npz', x=X*U, y=Y*U, height=(H*U).astype('f4'), weight=np.ones(H.shape, 'u1')); (HERE/'scenes.json').write_text(json.dumps(dict(kit='imperial-above', scenes=SC), indent=1)); print(*bad, sep='\n'); print(f'{len(R)} placed outside, {time.time()-t0:.0f} s')


if __name__ == '__main__': main(sys.argv[1:])
