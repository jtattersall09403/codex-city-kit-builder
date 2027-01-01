"""Light kit models as Skyrim SE files. One writer for every city.

    from lite import nif
    nif.write([dict(path='.../ArgThoWall.nif', parts=mesh.merged(), boxes=mesh.boxes, hulls=[...])], 'Argonia\\Thorn', LOOKS)

parts   {material: (P [n,3,3] metres, UV [n,3,2], RGB [n,3,3] 0..1, N [n,3,3])}. Order (P, UV, RGB, N) as Mesh.merged gives it.
boxes   [[x, y, z, wide, deep, high, turn], ...] metres, centred. hulls: point lists of convex solids, metres.
LOOKS   {material: dict(sheet=, gloss=30, spec=.3, tint=(1,1,1), cutout=False, two=False, glow=0., env=None, solid='stone')}. sheet
        defaults to the material's name; the file holds <folder>\\<sheet>.dds, _n.dds and, with glow, _g.dds.
        env=('Bronze_e', 1.5) gives metal Skyrim's own reflection map (textures\\cubemaps\\Bronze_e.dds, ShinyDull_e.dds: files the
        game has, only their names are written) at that strength. Not with glow, and left out of a far cut.
far     True for a far cut (<model>_lod_0.nif): Skyrim's own far flags, no vertex colour, no collision, no glow.
A shape over 65,535 corners is split. Corners shared by position, UV, normal and colour are written once.
Every file is read back by the writer; one that differs from what was asked stops the run.
"""
import math, multiprocessing, os, struct, subprocess, sys, hashlib
from pathlib import Path
import numpy as np
from scipy.spatial import ConvexHull
try: from . import cost, shelved, whole
except ImportError: import cost, shelved, whole

U = 70.                          # game units a metre
HK = 70/69.99125                 # Havok units a metre: one Havok unit is 69.99125 game units
# Havok surface numbers, as nif.xml lists them (SkyrimHavokMaterial).
SOLID = dict(stone=3741512247, wood=500811281, metal=1288358971, dirt=3106094762, cloth=3839073443)
HERE = Path(__file__).resolve().parent


def writer():
    """The compiled writer, built once a version of nif.cpp. NIFLY names nifly's folder (default work/scratch/nifly)."""
    root = HERE.parents[2]; src = HERE/'nif.cpp'; ny = Path(os.environ.get('NIFLY', root/'work/scratch/nifly')); out = root/'work/scratch'/f'nifmany-{hashlib.sha1(src.read_bytes()).hexdigest()[:10]}'
    if not out.exists():
        if not (ny/'build/libnifly.a').exists(): raise SystemExit(f'nifly is not built in {ny}: run targets/skyrim-se/compile.sh once')
        out.parent.mkdir(parents=True, exist_ok=True); t = out.with_suffix('.tmp'); subprocess.run(['g++', '-std=c++17', '-O1', f'-I{ny}/include', f'-I{ny}/external', str(src), str(ny/'build/libnifly.a'), '-o', str(t)], check=True); t.rename(out)
    return out


def _s(t): b = t.encode(); return struct.pack('<I', len(b))+b


def corners(P, UV, C, N):
    """Shared corners and triangles for one shape."""
    P, UV, N = P.reshape(-1, 3)*U, UV.reshape(-1, 2), N.reshape(-1, 3); C = np.rint(np.clip(C.reshape(-1, 3), 0, 1)*255)
    k = np.column_stack((np.rint(P*100), np.rint(UV*8192), np.rint(N*127), C)).astype('i8'); _, i, t = np.unique(k, axis=0, return_index=True, return_inverse=True); t = t.reshape(-1, 3)
    o = np.argsort(i); r = np.empty_like(o); r[o] = np.arange(len(o)); i, t = i[o], r[t]; keep = (t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])
    return P[i].astype('<f4'), np.column_stack((UV[i][:, 0], 1-UV[i][:, 1])).astype('<f4'), N[i].astype('<f4'), C[i].astype('u1'), t[keep]


def hull(points):
    """Corners and outward planes of a convex solid, as Havok keeps them."""
    P = np.asarray(points, float)*HK; H = ConvexHull(P); E = np.unique(np.round(H.equations, 4), axis=0); V = P[H.vertices]
    return np.column_stack((V, np.zeros(len(V)))).astype('<f4'), E.astype('<f4')


def standing(q):
    """A model's solids as they are written: a piece goods lie on is solid at each top drawn on it (shelved.py), or the export stops."""
    boxes, hulls = q.get('boxes', ()), q.get('hulls', ())
    if not shelved.carries(q): return boxes, hulls
    T = np.concatenate([np.asarray(P, float).reshape(-1, 3, 3) for P, *_ in q['parts'].values()]); boxes, hulls = shelved.shelved(T, boxes, hulls)
    if bad := shelved.fallen(T, boxes, hulls): raise ValueError(f"{Path(q['path']).stem}: goods laid on it would fall in the game: nothing solid carries its top at {', '.join(f'{z} m {at}' for z, at, *_ in bad[:4])}. Give it boxes of its own there, or q['goods'] = False where nobody can lay a thing")
    return boxes, hulls


def solids(kind, boxes, hulls):
    """The writer's bytes for each solid."""
    S = []
    for x, y, z, w, d, h, a in boxes:
        c, s = math.cos(a), math.sin(a); S.append(struct.pack('<II15f', 0, kind, x*HK, y*HK, z*HK, w*HK, d*HK, h*HK, c, -s, 0, s, c, 0, 0, 0, 1))
    for h in hulls: V, E = hull(h); S.append(struct.pack('<IIII', 1, kind, len(V), len(E))+V.tobytes()+E.tobytes())
    return S


def pack(q, folder, looks):
    """One model as the writer's bytes. Returns (bytes, counts)."""
    G = []; tris = verts = 0; stuff = {}; far = bool(q.get('far'))
    for mat, (P, UV, C, N) in q['parts'].items():
        L = dict(looks.get(mat, {})); p, uv, n, c, t = corners(P, UV, C, N); a = 0; area = np.linalg.norm(np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]), axis=1).sum()/2; stuff[L.get('solid', 'stone')] = stuff.get(L.get('solid', 'stone'), 0)+area; k = 0
        while a < len(t):
            b = min(a+65000, len(t))
            while len(np.unique(t[a:b])) > 65535: b = a+(b-a)//2
            i, r = np.unique(t[a:b], return_inverse=True); r = r.reshape(-1, 3).astype('<u2'); flag = bool(L.get('cutout'))+2*bool(L.get('two') or L.get('cutout'))+4*bool(L.get('glow') and not far)+8*far; env = L.get('env') if not far else None
            if env and L.get('glow'): raise ValueError(f'{mat}: a shape has a reflection map or a glow, not both')
            G.append(_s(mat+(f'_{k}' if k else ''))+_s(f"textures\\{folder}\\{L.get('sheet', mat)}")+struct.pack('<I6f', flag+16*bool(env), L.get('gloss', 30.), L.get('spec', .3), *L.get('tint', (1., 1., 1.)), L.get('glow', 0.) or 0.)+(_s(f'textures\\cubemaps\\{env[0]}.dds')+struct.pack('<f', env[1]) if env else b'')+struct.pack('<II', len(i), len(r))+p[i].tobytes()+uv[i].tobytes()+n[i].tobytes()+c[i].tobytes()+r.tobytes()); tris += len(r); verts += len(i); a = b; k += 1
    kind = SOLID[max(stuff, key=stuff.get) if stuff else 'stone']; S = solids(kind, *standing(q))
    return _s(str(q['path']))+_s(q.get('name', Path(q['path']).stem))+struct.pack('<I', len(G))+b''.join(G)+struct.pack('<I', len(S))+b''.join(S), dict(triangles=tris, corners=verts, shapes=len(G), solids=len(S))


def allowed(models, looks):
    """Stops an export while a model costs more than its kind may (cost.py), a solved material is made another way (tools/solved.py) or a
    built space stands bare (tools/furnished.py)."""
    cost.before_export(models, looks)
    t = str(HERE.parents[2]/'tools')
    if t not in sys.path: sys.path.append(t)
    import furnished, solved
    solved.before_export(models, looks); furnished.before_export(models)


def seen(path):
    """A finished model: (its drawn triangles, boxes, hulls, Havok's surface number), in metres."""
    p = subprocess.run([str(writer()), 'seen'], input=struct.pack('<I', 1)+_s(str(path)), capture_output=True)
    if p.returncode: raise RuntimeError('model writer: '+p.stderr.decode().strip())
    b = p.stdout; n, = struct.unpack_from('<I', b); T = np.frombuffer(b, '<f4', 3*n, 4).reshape(-1, 3, 3)/U; at = 4+12*n; k, = struct.unpack_from('<I', b, at); at += 4; boxes, hulls, kind = [], [], SOLID['stone']
    for i in range(k):
        sort, mat = struct.unpack_from('<II', b, at); at += 8; kind = mat if not i else kind
        if sort: m, = struct.unpack_from('<I', b, at); hulls.append(np.frombuffer(b, '<f4', 3*m, at+4).reshape(-1, 3)/HK); at += 4+12*m; continue
        v = np.frombuffer(b, '<f4', 15, at).astype(float); at += 60; R = v[6:].reshape(3, 3); c, z = v[:3]/HK, v[3:6]/HK
        if abs(R[2, 2]-1) < 1e-4: boxes.append([*c, *z, math.atan2(R[1, 0], R[0, 0])])
        else: hulls.append(np.array([(i, j, k) for i in (-.5, .5) for j in (-.5, .5) for k in (-.5, .5)])*z @ R.T+c)
    return T, boxes, hulls, kind


def resolid(models):
    """Finished files given other solids, the drawn blocks untouched: [dict(path=, to=, solid=a surface's number, boxes=, hulls=)]."""
    R = []
    for q in models: S = solids(q['solid'], q.get('boxes', ()), q.get('hulls', ())); Path(q['to']).parent.mkdir(parents=True, exist_ok=True); R.append(_s(str(q['path']))+_s(str(q['to']))+struct.pack('<I', len(S))+b''.join(S))
    p = subprocess.run([str(writer()), 'solids'], input=struct.pack('<I', len(R))+b''.join(R), capture_output=True)
    if p.returncode: raise RuntimeError('model writer: '+p.stderr.decode().strip())


def write(models, folder, looks, jobs=4):
    """Writes every model; returns {file stem: counts}. Several writers run side by side."""
    models = list(models)
    with whole.writing(q['path'] for q in models): return _write(models, folder, looks, jobs)


def near(parts, step=4.):
    """The parts of a model with each face's place on its sheet moved by whole repeats back to nought. The game keeps that place in half precision, and far from nought a picture turns to
    stripes at close quarters. For ground, long walls and whatever is laid by world metres; step: how many repeats at a time, so that neighbours move together."""
    out = {}
    for k, (P, UV, C, N) in parts.items():
        UV = np.array(UV, float)
        if np.abs(UV).max(initial=0) > step*1.5: UV -= (np.round(UV.reshape(-1, 3, 2).mean(1)/step)*step)[:, None]
        out[k] = (P, UV, C, N)
    return out


_WORK = None


def _run(i):
    """One writer's share of the models that `_write` has laid ready."""
    exe, folder, looks, parts = _WORK; part = parts[i]
    try: R = [pack(q, folder, looks) for q in part]
    except SystemExit as e: raise RuntimeError(str(e)) from e          # a worker that left by itself would never be waited for to an end
    p = subprocess.run([str(exe)], input=struct.pack('<I', len(R))+b''.join(r[0] for r in R), capture_output=True)
    if p.returncode: raise RuntimeError('model writer: '+p.stderr.decode().strip())
    return {Path(q['path']).stem: r[1] for q, r in zip(part, R)}


def _write(models, folder, looks, jobs):
    allowed(models, looks); exe = writer(); out = {}; twice = {}
    for q in models:
        if twice.setdefault(str(q['path']), q) is not q: raise SystemExit(f"two models are written to {q['path']}: give each its own name")
    for q in models: Path(q['path']).parent.mkdir(parents=True, exist_ok=True)
    global _WORK
    _WORK = exe, folder, looks, [models[i::jobs] for i in range(min(jobs, len(models)))]
    try:
        if len(models) < 12 or not hasattr(os, 'fork'): got = map(_run, range(len(_WORK[3])))
        else:                                                        # packing is Python's own work, so threads would take turns at it: each writer is a process, which has the models already
            with multiprocessing.get_context('fork').Pool(len(_WORK[3])) as ex: got = ex.map(_run, range(len(_WORK[3])), 1)
        for r in got: out.update(r)
    finally: _WORK = None
    cost.note(models, out, looks); return out
