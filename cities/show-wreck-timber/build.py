"""python cities/show-wreck-timber/build.py [--rows]     The show as the game's side reads it: every model, sheet and row of the five scenes. --rows writes the rows alone. NIFLY names nifly's folder."""
import json, math, shutil, sys
from importlib import import_module
import place
from place import *
from look import MODS
from lite import dds, nif
N = 'WreckTimber'


def one(mod):
    """One scene made in a process of its own, its rooms and spaces furnished and written."""
    import contextlib, io
    M = import_module(mod); S = M.scene(); M.rooms(); out = io.StringIO()
    with contextlib.redirect_stdout(out): [R.write(True) for R in [*S.spaces, *ROOMS.values()]]
    return S, dict(MODELS), dict(ROOMS), out.getvalue()


def rows():
    from concurrent.futures import ProcessPoolExecutor
    refs, doors, fires, plants, spaces = [], [], [], [], []
    with ProcessPoolExecutor(4) as ex: made = list(ex.map(one, MODS.values()))
    for S, P_, Q_, said in made:
        SCENES[S.name] = S; MODELS.update(P_); ROOMS.update(Q_); print(said.rstrip())
        for i, r in enumerate(S.rows):
            pos, turn = S.world(r['at']), round(-r['yaw'], 6); refs.append(dict(id=f"{S.name}/{i}-{r['key']}", key=PRE+r['key'], section=S.name, pos=pos, turn=turn, scale=1., what=r['what']))
            if 'door' in r: d = r['door']; doors.append(dict(id=r['slot'], slot=r['slot'], building=S.name, leads=d['room'], kind='trap' if 'Hatch' in r['key'] or 'Lid' in r['key'] else 'entry', key=PRE+r['key'], pos=pos, turn=turn, middle=S.world(d['mid']), arrival=S.world(d['arrival']), facing=round(-d['facing'], 4), what=r['what'], partner=r['slot']+'/in'))
        lit = []
        for f in sorted((f for f in S.fires if f['light']), key=lambda f: (f['kind'] == 'lantern', not any(w in f['id'] for w in ('door', 'house', 'post', 'store')))):          # one light to 8.4 m of ground: the other lamps glow by their glass
            if any(np.linalg.norm(f['at']-q) < 8.5 for q in lit): f.update(light=False, why='its glass glows, and the lamp next to it lights the ground')
            else: lit.append(f['at'])
        fires += [dict(f, at=S.world(f['at']), **({'light_at': S.world(f['light_at'])} if 'light_at' in f else {})) for f in S.fires]; plants += [dict(p, at=S.world(p['at'])) for p in S.plants]
        for R in S.spaces:
            _, cx, cy, z, use = R.out; lo, hi = R.zones[0]['lo'], R.zones[0]['hi']; q = lambda x, y, h=0.: S.world((cx+x, cy+y, S.z(cx+x, cy+y)+h)); a = R.arrival; mid = q(0, 0)
            spaces.append(dict(id=R.name, name=R.title, use=use, **{'for': R.about}, holder=R.whose, outline=[q(*p)[:2] for p in ((lo[0], lo[1]), (hi[0], lo[1]), (hi[0], hi[1]), (lo[0], hi[1]))], ground=mid[2], ways_in=[dict(at=q(*a[:2]), **{'from': 'the way'}, main=True)], ways=[dict(line=[q(*a[:2]), mid], wide=1.2, **{'for': 'people'})], pitches=[], walls=[], edges=[], cover=[], seams=[], outside=True, serves=[], views=[dict(eye=q(*a[:2], 1.7), target=mid)]))
    J = lambda f, v: (DRAFT/f).write_text(json.dumps(v, indent=1)+'\n'); J('interactions.json', doors); J('fires.json', fires); J('plants.json', plants); J('spaces.json', dict(spaces=spaces)); J('lights.json', []); J('occlusion.json', []); J('reservations.json', []); J('counts.json', dict(anchor=[0, 0])); (DRAFT/'refs.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in refs))
    x = np.arange(-70, 4*SPACING+70.1, 1.5); y = np.arange(-70, 60.1, 1.5); X, Y = np.meshgrid(x, y); Zz = np.zeros(X.shape)
    for S in SCENES.values(): k = np.abs(X-S.o[0]) <= SPACING/2; Zz[k] = S.ground(X[k]-S.o[0], Y[k])
    np.savez_compressed(DRAFT/'land.npz', z=(Zz*U).astype('f4'), x=(x*U).astype('f4'), y=(y*U).astype('f4')); J('water.json', [dict(id=f'sea-{S.name}', what='the salt sea, clear green over sand', at=[round(float(S.o[0])*U, 1), -20*U, 0], level=0, depth=5, outline=[[(float(S.o[0])+a)*U, float(b)*U] for a, b in ((-90, -70), (90, -70), (90, 40), (-90, 40))]) for S in SCENES.values() if S.shore > -50])
    B = {}
    for k, (m, o) in MODELS.items(): lo, hi = m.bounds(); B[PRE+k] = dict(model=f'Argonia\\{N}\\{PRE}{k}.nif', sig=o['sig'], obnd=[*(math.floor(v*U) for v in lo), *(math.ceil(v*U) for v in hi)])
    J('bases.json', B)


def scenes():
    """scenes.json from views.json, where each scene is written about its own middle."""
    d = json.loads((HERE/'views.json').read_text())
    for i, q in enumerate(d['scenes']):
        o = i*SPACING; q['centre'][0] += o; q['start'][0] += o
        for v in q['views']:
            if not v.get('room'): v['eye'][0] += o; v['look'][0] += o
    (HERE/'scenes.json').write_text(json.dumps(d, indent=1)+'\n')


def far(m, keep):
    """A far cut: the largest faces that make its outline, no small gear."""
    q = Mesh()
    for k, (P, UV, C, N_) in m.merged().items():
        a = np.linalg.norm(np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]), axis=1); i = np.argsort(-a)[:max(4, int(len(a)*keep))]
        if k in ('WtNet', 'WtWeed', 'WtGlass', 'WtDay'): continue
        q._put(k, P[i], UV[i], C[i], N_[i])
    return q


def models():
    shutil.rmtree(DRAFT/'Data', ignore_errors=True); (DRAFT/'cost.json').unlink(missing_ok=True); M = DRAFT/'Data/meshes/Argonia'/N          # our own last export, ignored by git
    C = nif.write([dict(path=M/f'{PRE}{k}.nif', parts=m.merged(), boxes=m.boxes, hulls=m.hulls, **({'big': True} if o['big'] else {}), **({'kind': o['kind']} if o['kind'] else {})) for k, (m, o) in MODELS.items()], 'Argonia', LOOKS); print(len(C), 'models,', sum(v['triangles'] for v in C.values()), 'triangles')
    inn = {k for R in ROOMS.values() for k, *_ in R.models}; L = {k: far(m, .13) for k, (m, o) in MODELS.items() if k not in inn and np.ptp(np.array(m.bounds()), axis=0).max() > 512/U}; nif.write([dict(path=DRAFT/'Data/LOD/meshes/Argonia'/N/f'{PRE}{k}_lod_0.nif', name=f'{PRE}{k}_lod_0', far=True, parts=m.merged()) for k, m in L.items()], 'Argonia', LOOKS); (DRAFT/'lod').mkdir(exist_ok=True); (DRAFT/'lod/lod.json').write_text(json.dumps([dict(model=f'Argonia\\{N}\\{PRE}{k}.nif', lod=f'Argonia\\{N}\\{PRE}{k}_lod_0.nif', triangles=m.count) for k, m in L.items()], indent=1)+'\n')
    want = [*wt_stock.SIZES, 'WtSand', 'WtRock']; size = {**wt_stock.SIZES, 'WtSand': 1024, 'WtRock': 1024}; dds.pack(DRAFT/'maps', DRAFT/'Data/textures/Argonia'/N, want, size, 4)


if __name__ == '__main__':
    scenes(); '--views' in sys.argv and sys.exit(); rows(); '--rows' in sys.argv or models()
