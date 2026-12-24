"""Every room as a stranger may judge it: python cities/gideon/interior/draw.py [ROOM...]      (without a name, every room that has no picture yet; under a minute each)

The building is its drawn walls in the kit's own sheets, laid on by box and tinted to each material; the made furniture is its real models; lamps and fires
are the room's own. The held furniture is the game's and is in no repository of ours, so it is drawn as its measured outlines in one pale clay: what stands
where, never how it looks. Pictures go to cities/gideon/progress/rooms; tools/handover.py lists them for the reader."""
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / 'kits/core'), str(HERE)]      # first: furnish.py here has the package's name
OUT = ROOT / 'cities/gideon/progress/rooms'
VIEW = dict(WatchCellar='Hall', CouncilSeat='Petitions', RuctionHall='RuctionReveal', HearingHall='Hearing', Home14='Work', Custody='Search', Lodge4='Return', SmithyShop='Hot',
            HomeCastleGateTollHouse='Loft', HomeCastleBankFactors='Loft', HomeUpperGateEelSeller='Loft', HomeUpperGateHerbDryer='Loft',
            **{k: 'Work' for k in ('Home24', 'Home29', 'Home33', 'Home37', 'Home38', 'Home41', 'Home23', 'Home36', 'HomeDyer')})      # where the room is known by one thing in it, or the fullest view is of a stair
CLAY = (.62, .60, .56)
STONE = {'brick', 'fired', 'ashlar', 'quarry', 'freestone', 'oldstone', 'flags', 'basalt', 'ivory', 'earth', 'moss', 'patina', 'damp', 'wet', 'splash', 'worn', 'lozenge', 'glaze', 'shadow'}
LIME = {'plaster', 'ochre', 'madder', 'wash'}
METAL = {'iron', 'bronze'}
WOOD = {'oak', 'kit_oak', 'kit_cedar'}
PLAIN = {'amber', 'glaze'}      # glass is lit, not painted
MORE = dict(patina=(.52, .48, .41), worn=(.52, .50, .46), wet=(.38, .36, .33), damp=(.42, .40, .35), splash=(.45, .43, .38), shadow=(.12, .11, .10), lozenge=(.45, .20, .16), brocade=(.45, .16, .12), wash=(.78, .72, .60))


def kind(name):
    return 'amber' if name == 'amber' else 'slab' if name in STONE else 'lime' if name in LIME else 'iron' if name in METAL else 'fibre' if name in ('rush', 'straw', 'wicker', 'cord') else 'cloth' if name == 'brocade' else 'oak'


def painted(sheets):
    """The city's own surfaces, painted by kits/materials as the builder paints them (once, some minutes; kept in work/). {name: metres a sheet covers}."""
    import os
    import shutil
    import subprocess
    at = ROOT / 'work/kit-sheets'
    done = at / 'done.txt'
    if not done.exists():
        for d in ('materials', 'atlas'):
            (at / d).mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / 'kits/materials/scales.json', at / 'materials/index.json')
        env = dict(os.environ, SIZE='2048', PYTHONPATH=os.pathsep.join(str(ROOT / 'kits' / k) for k in ('core', 'materials', 'blackwood')))
        for k in ('surfaces', 'ancient', 'fibre', 'cobbles', 'exposure', 'glazier', 'heartwood', 'kiln', 'native_large', 'plasterwork', 'signpaint', 'finish'):
            subprocess.run([sys.executable, str(ROOT / f'kits/materials/{k}.py')], cwd=at, env=env, check=k in ('surfaces', 'ancient'))
        done.write_text('painted')
    size, out = json.loads((at / 'materials/index.json').read_text()), {}
    for k, v in size.items():
        f = at / f'materials/{k}.png'
        if f.exists():
            out[k] = v[0]
            for a in ('', '_n'):
                if not (sheets / f'kit_{k}{a}.png').exists():
                    shutil.copyfile(at / f'materials/{k}{a}.png', sheets / f'kit_{k}{a}.png')
    return out


def boxed(t, metres):
    """Each triangle's place on a sheet: laid on flat from the side it faces most."""
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    a = np.abs(n).argmax(1)
    uv = np.empty((len(t), 3, 2))
    for k, (u, v) in enumerate(((1, 2), (0, 2), (0, 1))):
        i = a == k
        uv[i] = t[i][:, :, [u, v]] / metres
    return uv, np.repeat(n[:, None], 3, 1)


def grained(t, metres):
    """Timber: the grain along the length of each board, each board from its own part of the sheet. A board is the triangles that share corners."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    _, v = np.unique(np.round(t.reshape(-1, 3) * 1000).astype(np.int64) @ np.array([1, 1 << 20, 1 << 40]), return_inverse=True)
    v, k = v.ravel(), np.repeat(np.arange(len(t)), 3)
    who = connected_components(coo_matrix((np.ones(len(v)), (k, len(t) + v)), shape=(len(t) + v.max() + 1,) * 2), directed=False)[1][:len(t)]
    who = np.unique(who, return_inverse=True)[1].ravel()
    c = np.bincount(who)
    p = t.reshape(-1, 3)
    w = np.repeat(who, 3)
    mid = np.stack([np.bincount(w, p[:, i]) for i in range(3)], 1) / (3 * c[:, None])
    r = p - mid[w]
    M = np.stack([np.bincount(w, r[:, i] * r[:, j]) for i in range(3) for j in range(3)], 1).reshape(-1, 3, 3)
    size, axes = np.linalg.eigh(M)
    long = axes[:, :, 2][who]
    joined = ((size[:, 2] < 4 * size[:, 1]) & (c > 60))[who] & (np.abs(n[:, 2]) < .95)       # many boards in one: they lie level
    long[joined] = np.cross(n[joined], (0, 0, 1.))
    top, foot = np.full((len(c), 3), -1e9), np.full((len(c), 3), 1e9)
    np.maximum.at(top, w, p)
    np.minimum.at(foot, w, p)
    tall = (top - foot)[:, 2] > 1.2 * (top - foot)[:, :2].max(1)                           # a post with its foot and its head
    long[joined & tall[who]] = (0, 0, 1.)
    u = long - (long * n).sum(1)[:, None] * n
    end = np.linalg.norm(u, axis=1) < .3                          # the end of a board
    u[end] = np.cross(n[end], np.roll(np.eye(3)[np.abs(n[end]).argmax(1)], 1, 1))
    u /= np.maximum(np.linalg.norm(u, axis=1, keepdims=True), 1e-9)
    x = np.cross(n, u)
    r = r.reshape(-1, 3, 3)
    o = np.random.default_rng(4).integers(0, 16, (len(c), 2))[who] / 16
    return np.stack(((r * u[:, None]).sum(2), (r * x[:, None]).sum(2)), 2) / metres + o[:, None], np.repeat(n[:, None], 3, 1)


def grouped(t, colours, kinds, metres):
    out = {}
    for k in dict.fromkeys(kinds.tolist()):
        i = kinds == k
        uv, n = (grained if k in WOOD else boxed)(t[i], metres.get(k, 1.))
        if k in WOOD and k != 'oak':                             # the city's timber is painted with its grain up the sheet
            uv = uv[..., ::-1]
        out[k] = [t[i], uv, np.repeat(colours[i][:, None], 3, 1), n]
    return out


def prism(o, a, b):
    """One measured outline stood up between two heights, as triangles."""
    r = np.array(o, float)
    r = r[:-1] if len(r) and (r[0] == r[-1]).all() else r
    if b - a < .004:                                              # a top measured again as a sheet of no height
        return []
    if (r[:, 0] * np.roll(r[:, 1], -1) - r[:, 1] * np.roll(r[:, 0], -1)).sum() < 0:
        r = r[::-1]
    c, out = r.mean(0), []
    for q, w in zip(r, np.roll(r, -1, 0)):
        out += [((*q, a), (*w, a), (*w, b)), ((*q, a), (*w, b), (*q, b)), ((*q, b), (*w, b), (*c, b)), ((*w, a), (*q, a), (*c, a))]
    return out


def standpoint(e, t, shapes, made):
    """The eye that shows the most of our own furniture and the room, with little of the pale stand-ins and nothing right before it."""
    from embreex import rtcore_scene as rtcs
    from embreex.mesh_construction import TriangleMesh
    B, who = [], []
    for i, o, a, b in shapes:
        q = prism(o, a, b)
        B += q
        who += [i] * len(q)
    who, own = np.array(who), len(t)
    scene = rtcs.EmbreeScene()
    TriangleMesh(scene, np.ascontiguousarray(np.concatenate((t, np.array(B, float).reshape(-1, 3, 3))), 'f4'))
    if e.folder_name in VIEW:
        return e.record['views'][VIEW[e.folder_name]][:2]
    stands = [(q[0], q[1], .22 + .06 * (q[0][2] < 2.5)) for k, q in e.record['views'].items() if k != 'Hearth']      # a hearth close by tells nothing of the room
    for z in e.record['zones']:
        lo, hi = np.array(z['lo']), np.array(z['hi'])
        for x, a in ((lo[0] + .5, hi[0]), (hi[0] - .5, lo[0]), ((lo[0] + hi[0]) / 2, (lo[0] + hi[0]) / 2)):
            for y, b in ((lo[1] + .5, hi[1]), (hi[1] - .5, lo[1])):
                stands.append(([x, y, lo[2] + 1.65], [*((lo + hi) / 2)[:2] * .8 + np.array([a, b]) * .2, lo[2] + .9], .12 if z is e.record['zones'][0] else 0))      # a room is known by the floor its door is on
    x, y = (q.reshape(-1, 1) for q in np.meshgrid(np.linspace(-1, 1, 160), np.linspace(1, -1, 90)))
    best = None
    for eye, at, more in stands:
        f = np.array(at, float) - eye
        f /= np.linalg.norm(f)
        r = np.cross(f, (0, 0, 1.))
        r /= np.linalg.norm(r)
        d = f + .767 * (x * r + y * .5625 * np.cross(r, f))
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        h = scene.run(np.tile(np.array(eye, 'f4'), (len(d), 1)), np.ascontiguousarray(d, 'f4'), output=1)
        i, far = np.where(h['geomID'] >= 0, h['primID'], -1).astype(int), h['tfar']
        seen = i >= own
        w, n = np.unique(who[i[seen] - own], return_counts=True) if seen.any() else ((), ())
        ours = sum(min(k / len(i), .04) for q, k in zip(w, n) if q in made)
        theirs = [k / len(i) for q, k in zip(w, n) if q not in made]
        score = more + 3 * ours + sum(min(k, .008) for k in theirs) - .8 * max(0, sum(theirs) - .10) - 2 * max(0, (far < 1.5).mean() - .03) - 1.2 * max(0, (far < 2.2).mean() - .25) - (i < 0).mean() + .02 * min(np.median(far), 5)
        if best is None or score > best[0]:
            best = score, eye, at
    return best[1:]


def draw(name):
    import furniture as F
    import joinery as J
    import see as eyes
    from furnish import check as fc
    from lite.inside import Inside
    from PIL import Image
    from sheets import field, stone
    J.draw()
    if not (J.SHEETS / 'lime.png').exists():
        r = stone.plaster()
        field.save(J.SHEETS, 'lime', *r[:4], alpha=None)
        (J.SHEETS / 'lime_d.png').replace(J.SHEETS / 'lime.png')
    folder = HERE / 'rooms' / name
    e = eyes.Eye(folder)
    e.folder_name = name
    t, m, names = eyes.opened(folder)
    tint = np.array([{**eyes.FLAT, **MORE}.get(n, (.55, .52, .47)) for n in names])
    own = painted(J.SHEETS)
    mean = {k: (np.asarray(Image.open(J.SHEETS / f'{k}.png').convert('RGB').resize((64, 64)), float) / 255).mean((0, 1)) for k in ('oak', 'slab', 'lime', 'fibre')}
    K = np.array([kind(n) for n in names])
    look = np.array([(c / mean[k]) ** 2.2 if k in mean else c ** 2.2 for c, k in zip(tint, K)])
    real = np.array([n in own and n not in PLAIN for n in names])                       # a material with no sheet of its own is another's, tinted
    look[real] = 1.
    K = np.array([f'kit_{n}' if r else k for n, r, k in zip(names, real, K)])
    skins = dict(J.SKINS, lime=(4., None, 12, .1), iron=(1., (1., 1., 1.), 60, .6), amber=(1., (1., 1., 1.), 30, .3), clay=(1., (1., 1., 1.), 6, .05))
    skins.update({f'kit_{n}': (own[n], None, 60 if n in STONE else 120 if n in METAL else 20, .5 if n in METAL else .15) for n, r in zip(names, real) if r})
    s = Inside(skins, J.SHEETS, (), ambient=.38, lit='none')
    s.hard, s.both = {'cloth'}, s.both | J.TWO | {'clay'}
    s.piece('shell', grouped(np.asarray(t, float), look[m], K[m], dict(J.METRES, lime=4., **{f'kit_{n}': own[n] for n in own})))
    s.place('shell')
    glow = s.mats.get('amber')
    if glow:
        p = glow.node_tree.nodes['Principled BSDF']
        p.inputs['Emission Color'].default_value, p.inputs['Emission Strength'].default_value = (1., .62, .28, 1), 3.
    fit = json.loads((folder / 'furnish.json').read_text())
    _, room = fc.check(e.record, fit, fc.read_solids(folder / 'solids.json'), drawn=t)
    made = {i: r for i, r in room.things.items() if str(r.piece.get('form', '')).startswith('made:')} if hasattr(room.things, 'items') else {}
    shapes = [(i, o, a, b) for i, _, o, a, b in fc.shapes(room)]
    eye, at = standpoint(e, np.asarray(t, float), shapes, made)
    A = [q for i, o, a, b in shapes if i not in made for q in prism(o, a, b)]
    if A:
        A = np.array(A, float)
        s.piece('held', grouped(A, np.tile(np.array(CLAY) ** 2.2, (len(A), 1)), np.full(len(A), 'clay'), {}))
        s.place('held')
    by = {r['id']: r for r in fit['things']}
    for i in made:
        x, y, z, yaw = by[i]['pose']
        q = by[i]['piece']
        g = F.build(q)
        if q not in s.data:
            s.piece(q, g.merged())
        s.place(q, (x, y, z - g.bounds()[0][2]), yaw)
    for L in e.record['lights']:
        s.lamp(L['position'], L['color'], min(L['watts'], 120) * .55, .15)
    for f in e.record.get('fires') or ():
        if f.get('light_at'):
            s.lamp(f['light_at'], (1., .55, .24), 45, .15)
    s.lamp([eye[0], eye[1], eye[2] + .35], (1., .93, .84), 14, .5)      # an eye used to the dark
    OUT.mkdir(parents=True, exist_ok=True)
    s.shoot(OUT / f'{name.lower()}.jpg', eye, at, 36 / 2 / math.tan(math.radians(37.5)), (960, 540), 16, .7)
    f = OUT / f'{name.lower()}.jpg'
    px = np.asarray(Image.open(f), float) / 255
    if px.mean() < .30:                                # a dark room is still to be judged: lifted as an eye gets used to it
        px = px ** (math.log(.30) / math.log(px.mean()))
        Image.fromarray((px * 255).astype('u1')).save(f, quality=88)
    return name, len(made), len(room.things)


if __name__ == '__main__':
    drawn = lambda n: (OUT / f'{n.lower()}.jpg').exists()
    for n in sys.argv[1:] or [p.name for p in sorted((HERE / 'rooms').iterdir()) if not drawn(p.name)]:
        print(*draw(n), flush=True)
