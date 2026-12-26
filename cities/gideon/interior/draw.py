"""Every room as a stranger may judge it: python cities/gideon/interior/draw.py [ROOM...]      (without a name, every room that has no picture yet; under a minute each)

The building is its drawn walls in the kit's own sheets, laid on by box and tinted to each material; the made furniture is its real models; lamps and fires
are the room's own. The held furniture is the game's and is in no repository of ours, so it is drawn as its measured outlines in one pale clay: what stands
where, never how it looks. Pictures go to cities/gideon/progress/rooms; tools/handover.py lists them for the reader."""
import json
import math
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / 'kits/core'), str(HERE)]      # first: furnish.py here has the package's name
OUT = Path(os.environ.get('PICTURES') or ROOT / 'cities/gideon/progress/rooms')      # PICTURES=folder: a look for yourself, that replaces no picture of the room
VIEW = dict(WatchCellar='Hall', CouncilSeat='Petitions', RuctionHall='RuctionReveal', HearingHall='Hearing', Home14='Work', Custody='Sentence', Lodge4='Return',
            SmithyShop=((1.5, -1.8, 1.65), (-3.0, -.1, 1.15)), SaltHold=((-2.7, 0., 1.35), (3.2, .1, .6)), PlaitCabin='Visitor', Home15='Entry', Home30='Entry', Vesting='Press', Retreat='Cell', Shopfloor='Sales', 
            HomeCastleGateTollHouse='Loft', **{k: 'Lights' for k in ('HomeCastleBankFactors', 'HomeCastleBankTallyHouse', 'HomeUpperGateEelSeller', 'HomeUpperGateHerbDryer')},
            **{k: 'Loft' for k in ('Home24', 'Home33')}, **{k: 'Entry' for k in ('Home16', 'Home23', 'Home29', 'Home31', 'Home37', 'HomeWeaver')},
            **{k: 'Work' for k in ('Home36', 'Home38', 'Home41', 'HomeDyer')})      # where the room is known by one thing in it, or the fullest view is of the underside of a stair; a view of the room, or an eye and what it looks at
CLAY = (.62, .60, .56)
STONE = {'brick', 'fired', 'ashlar', 'quarry', 'freestone', 'oldstone', 'flags', 'basalt', 'ivory', 'earth', 'moss', 'patina', 'damp', 'wet', 'splash', 'worn', 'lozenge', 'glaze', 'shadow'}
LIME = {'plaster', 'ochre', 'madder', 'wash'}
METAL = {'iron', 'bronze'}
WOOD = {'oak', 'kit_oak', 'kit_cedar', 'kit_drift'}
PLAIN = {'amber', 'glaze'}      # glass is lit, not painted
MORE = dict(patina=(.52, .48, .41), worn=(.52, .50, .46), wet=(.38, .36, .33), damp=(.42, .40, .35), splash=(.45, .43, .38), shadow=(.12, .11, .10), lozenge=(.45, .20, .16), brocade=(.45, .16, .12), wash=(.78, .72, .60))


def kind(name):
    return 'amber' if name == 'amber' else 'slab' if name in STONE else 'lime' if name in LIME else 'iron' if name in METAL else 'fibre' if name in ('rush', 'straw', 'wicker', 'cord') else 'cloth' if name == 'brocade' else 'oak'


def painted(sheets):
    """The city's own surfaces, painted by kits/materials as the builder paints them (once, some minutes; kept in work/). {name: metres a sheet covers}."""
    import os
    import shutil
    import subprocess
    from PIL import Image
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
                    q = Image.open(at / f'materials/{k}{a}.png').convert('RGB')
                    rough = at / f'materials/{k}_r.png'
                    if a and rough.exists():               # how dull it is goes where the picture looks for it: 0 is .95, 1 is DULL
                        r = np.asarray(Image.open(rough).convert('L'), float) / 255
                        q.putalpha(Image.fromarray((np.clip((.95 - r) / (.95 - DULL), 0, 1) * 255).astype('u1')))
                    q.save(sheets / f'kit_{k}{a}.png', compress_level=1)
    return out


DULL = (1.05 - .13 * 6) * .75                      # what lite/show.py makes of a gloss of 64 where the sheet shines most


def smooth(t, most=38):
    """A normal for each corner: the faces that meet there within `most` degrees are one round surface, as the builder shades them."""
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    flat = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    v = np.unique(np.round(t.reshape(-1, 3) * 500).astype(np.int64), axis=0, return_inverse=True)[1].ravel()
    o = np.argsort(v, kind='stable')
    size = np.bincount(v)
    first, out, f = np.cumsum(size) - size, np.zeros((len(v), 3)), np.repeat(np.arange(len(t)), 3)
    for step in range(int(min(size.max(), 64))):              # each corner meets the step-th corner of its point
        i = np.where(size[v] > step)[0]
        j = f[o[first[v[i]] + step]]
        near = (flat[f[i]] * flat[j]).sum(1) > math.cos(math.radians(most))
        out[i[near]] += n[j[near]]
    long = np.linalg.norm(out, axis=1, keepdims=True)
    return np.where(long > 1e-12, out / np.maximum(long, 1e-12), np.repeat(flat, 3, 0)).reshape(-1, 3, 3)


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
    span = np.sort(top - foot, 1)
    knob = (span[:, 2] < .45) & (span[:, 2] < 1.9 * span[:, 0]) & (c > 24)                 # turned on a lathe from an upright post: its grain stands
    long[knob[who]] = (0, 0, 1.)
    u = long - (long * n).sum(1)[:, None] * n
    end = np.linalg.norm(u, axis=1) < .3                          # the end of a board
    u[end] = np.cross(n[end], np.roll(np.eye(3)[np.abs(n[end]).argmax(1)], 1, 1))
    u /= np.maximum(np.linalg.norm(u, axis=1, keepdims=True), 1e-9)
    x = np.cross(n, u)
    r = r.reshape(-1, 3, 3)
    o = np.random.default_rng(4).integers(0, 16, (len(c), 2))[who] / 16
    return np.stack(((r * u[:, None]).sum(2), (r * x[:, None]).sum(2)), 2) / metres + o[:, None], np.repeat(n[:, None], 3, 1)


def exact(name):
    """The room as its kit builds it: (triangles, material, names, how each lies on its sheet), or None where no kit registers it.
    The packed room is rounded to a centimetre, which drops the face of a thin band, and it holds no lay of the sheets."""
    ours, path = {k: sys.modules.pop(k) for k in ('joinery',) if k in sys.modules}, sys.path[:]       # the kit has a joinery of its own
    sys.path[:0] = [str(ROOT / 'kits' / k) for k in ('core', 'materials', 'blackwood')]
    try:
        return built(name)
    finally:
        sys.path[:] = path
        sys.modules.pop('joinery', None)
        sys.modules.update(ours)


def built(name):
    import importlib
    import re
    from fabric import Fabric
    from base_stock import lib as stock
    import roomkit
    roomkit.light_cut()                                        # drawn as the game gets it; KIT_PROFILE=source draws the master
    lib, rec, parts = dict(stock), json.loads((HERE / 'rooms' / name / 'room.json').read_text()), []
    for p in sorted((ROOT / 'kits/blackwood').glob('*.py')):
        if re.search(r'^def register\(', p.read_text(encoding='utf-8'), re.M):
            made = importlib.import_module(p.stem)
            made.register(lib)
            for r in (made.rooms().values() if hasattr(made, 'rooms') else ()):
                parts += r.get('parts') or [] if r['shell'] == name else []
    if name not in lib and name.startswith('HomeC') | name.startswith('HomeUpper'):          # a house in the curtain is fitted to its run, which the street plan measures: it needs a prepared city in work/
        for survey in sorted((ROOT / 'work').glob('*/survey/wallhomes.json'))[:1]:
            sys.path.append(str(ROOT / 'cities/gideon'))
            importlib.import_module('curtain_rooms').register(lib, survey)
    if name not in lib:
        return None
    size, got = json.loads((ROOT / 'kits/materials/scales.json').read_text()), []
    for key, x, y, z, a, *_ in [(name, 0, 0, 0, 0), *((q['base'], *q['position']) for q in rec['doors']), *parts]:       # the shell, its doors, and what else hangs in it
        if key not in lib:
            print(name, 'is drawn without its', key)
            continue
        f = Fabric(key, 0)
        lib[key](f)
        turn = np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1.]])
        for k, q in f.pack(size).items():
            q = np.asarray(q, float).reshape(-1, 3, 8)
            got.append((k, q[:, :, :3] @ turn + (x, y, z), q[:, :, 6:8]))
    names = list(dict.fromkeys(k for k, _, _ in got))
    return np.concatenate([q for _, q, _ in got]), np.concatenate([np.full(len(q), names.index(k)) for k, q, _ in got]), names, np.concatenate([q for _, _, q in got])


def grouped(t, colours, kinds, metres, kit=None):
    out = {}
    for k in dict.fromkeys(kinds.tolist()):
        i = kinds == k
        uv, n = (grained if k in WOOD else boxed)(t[i], metres.get(k, 1.))
        if k in WOOD and k != 'oak':                             # the city's timber is painted with its grain up the sheet
            uv = uv[..., ::-1]
        if kit is not None and k.startswith('kit_'):
            uv = kit[i]
        out[k] = [t[i], uv, np.repeat(colours[i][:, None], 3, 1), smooth(t[i]) if k.startswith('kit_') else n]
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


def turned(r, n=8):
    a = np.arange(n) * math.tau / n
    return np.column_stack((np.cos(a), np.sin(a))) * r


def goods(room, things, uses=(), world=None):
    """What the game lays on tops and shelves by the goods rows, as pale shapes: jars, boxes and books by the kind and the amount of each row.
    The loose pieces are the game's and are laid by its side; a picture without them would show empty shops."""
    out = []
    for q in things:
        on = room.things.get((q.get('put') or {}).get('on')) if q.get('role') == 'goods' else None
        if on is None or not on.piece.get('tops'):
            continue
        r = np.random.default_rng(sum(map(ord, q['id'])))
        x, y, z, yaw = on.pose
        c, s = math.cos(yaw), math.sin(yaw)
        tops = on.piece['tops']
        shelf = on.piece['kind'] in ('shelf', 'hung', 'store')
        full = {'few': .3, 'some': .55}.get(q.get('amount'), .85) + .1 * shelf
        for top in tops:
            o = np.array(top['outline'], float)
            lo, hi, head = o.min(0) + .06, o.max(0) - .06, (top.get('head') or .5) - .04
            u = lo[0]
            while u < hi[0] - .05 and head > .08:
                kind = r.choice(['book', 'book', 'box'] if q['goods'] == 'papers' else ['jar', 'jar', 'bowl', 'box'])
                w = {'book': r.uniform(.10, .30), 'box': r.uniform(.16, .28), 'bowl': r.uniform(.14, .22), 'jar': r.uniform(.09, .17)}[kind]
                if u + w > hi[0]:
                    break
                deep = max(hi[1] - lo[1], .02)
                at = np.array([u + w / 2, r.uniform(lo[1] + min(w, deep) / 2, hi[1] - min(w, deep) / 2) if deep > w else (lo[1] + hi[1]) / 2])
                base = z + top['z']

                def put(shape, a, b):
                    p = np.asarray(shape) + at
                    out.extend(prism(np.column_stack((p[:, 0] * c - p[:, 1] * s + x, p[:, 0] * s + p[:, 1] * c + y)), base + a, base + b))
                box = lambda p, d, m=0.: [(m - p, -d), (m + p, -d), (m + p, d), (m - p, d)]
                if r.random() < full:
                    if kind == 'book' and shelf and head > .24:                 # a row of spines, no two of one height
                        k = max(2, int(w / .05))
                        for i in range(k):
                            put(box(w / k * .46, min(deep / 2, .085), (i + .5) * w / k - w / 2), 0, min(head, r.uniform(.19, .29)))
                    elif kind == 'book':
                        put(box(.10, .075), 0, .045)
                        put(box(.085, .065, .01), .045, .085)
                    elif kind == 'box':
                        t = min(head, r.uniform(.10, .18))
                        put(box(w / 2, min(deep / 2, w * .4)), 0, t * .75)
                        put(box(w / 2 + .008, min(deep / 2, w * .4 + .008)), t * .75, t)
                    elif kind == 'bowl':
                        put(turned(w * .28), 0, .025)
                        put(turned(w / 2), .025, .075)
                    else:
                        t = min(head, r.uniform(.15, .27))
                        put(turned(w * .38), 0, t * .15)
                        put(turned(w / 2), t * .15, t * .62)
                        put(turned(w * .30), t * .62, t * .86)
                        put(turned(w * .37), t * .86, t)
                u += w + r.uniform(.03, .10)
    at = {u['use']: u for u in uses}
    for q in things:                                              # and on what is built in: a bench, a ledge, a counter, found from above
        u = at.get((q.get('put') or {}).get('on')) if q.get('role') == 'goods' else None
        if u is None:
            continue
        r = np.random.default_rng(sum(map(ord, q['id'])))
        g = np.array([(u['at'][0] + x, u['at'][1] + y, u['at'][2] + (.22 if u['at'][2] > .3 else 1.45)) for x in np.arange(-.9, .95, .12) for y in np.arange(-.9, .95, .05)])
        ring = np.array([(0, 0), (.06, 0), (-.06, 0), (0, .06), (0, -.06)])
        h = np.array([world.cast(g + (*d, 0.), [0, 0, -1.]) for d in ring])
        z = g[:, 2] - h[0]
        good = g[(np.ptp(h, 0) < .025) & (z > (u['at'][2] - .06 if u['at'][2] > .3 else .55)) & (z < u['at'][2] + 1.15)]
        top = z[(np.ptp(h, 0) < .025) & (z > (u['at'][2] - .06 if u['at'][2] > .3 else .55)) & (z < u['at'][2] + 1.15)]
        kept = []
        for i in r.permutation(len(good)):
            if all(np.linalg.norm(good[i, :2] - k) > .24 for k in kept) and len(kept) < {'few': 3, 'some': 5}.get(q.get('amount'), 8):
                kept.append(good[i, :2])
                t, w = r.uniform(.12, .24), r.uniform(.045, .08)
                for a, b, k in ((0, t * .6, 1), (t * .6, t * .85, .6), (t * .85, t, .75)) if r.random() < .6 else ((0, .05, 1.2), (.05, .09, 1.05)):
                    out.extend(prism(turned(w * k) + good[i, :2], top[i] + a, top[i] + b))
    return out


def along(things):
    """The goods that hang on a wall or stand along it, as pale shapes: pans, tools and cloths on pegs, sacks, baskets and boxes on the floor."""
    out = []
    for q in things:
        w = q.get('put') or {}
        if q.get('role') != 'goods' or not q.get('pose') or w.get('on'):
            continue
        r = np.random.default_rng(sum(map(ord, q['id'])))
        x, y, z, yaw = q['pose']
        c, s = math.cos(yaw), math.sin(yaw)

        def put(shape, a, b):
            p = np.asarray(shape, float)
            out.extend(prism(np.column_stack((p[:, 0] * c - p[:, 1] * s + x, p[:, 0] * s + p[:, 1] * c + y)), z + a, z + b))
        box = lambda m, p, lo, hi: [(m - p, lo), (m + p, lo), (m + p, hi), (m - p, hi)]
        wide = q.get('wide') or .8
        u, some = -wide / 2, {'few': .45, 'some': .7}.get(q.get('amount'), 1.)
        while u < wide / 2 - .08:
            if w.get('hung'):
                kind = {'clothes': 'cloth', 'kitchen': 'pan'}.get(q['goods']) or r.choice(['tool', 'tool', 'pan', 'bag'])
                n = {'cloth': .26, 'pan': r.uniform(.17, .25), 'tool': .08, 'bag': .17}[kind]
                m, top = u + n / 2, .36
                if r.random() < some:
                    if kind == 'cloth':
                        L = r.uniform(.45, .8)
                        for k, d in ((-.33, .05), (0, .075), (.33, .055)):
                            put(box(m + k * n, n / 6, -.03, d - .03), top - L + .04 * abs(k), top)
                    elif kind == 'pan':
                        put(box(m, .012, -.03, -.01), top - .14, top)
                        for k, a, b in ((.6, 0, .2), (1., .2, .8), (.6, .8, 1.)):
                            put(box(m, n / 2 * k, -.03, .03), top - .14 - n * b, top - .14 - n * a)
                    elif kind == 'tool':
                        L = r.uniform(.28, .5)
                        put(box(m, .012, -.03, -.005), top - L, top)
                        put(box(m, .045, -.035, .005), top - L - .09, top - L)
                    else:
                        put(box(m, .03, -.03, .02), top - .12, top)
                        put(box(m, n / 2, -.03, .09), top - .36, top - .12)
                n += .05
            else:
                kind = r.choice(['sack', 'basket', 'box'])
                n = r.uniform(.30, .42)
                m, h = u + n / 2, r.uniform(.28, .5)
                if u + n > wide / 2 + .1:
                    break
                if r.random() < some:
                    at = np.array([m, r.uniform(-.04, .04)])
                    if kind == 'sack':
                        for k, a, b in ((.46, 0, .25), (.5, .25, .65), (.38, .65, .85), (.18, .85, 1.)):
                            put(turned(n * k) + at, h * a, h * b)
                    elif kind == 'basket':
                        for k, a, b in ((.40, 0, .4), (.46, .4, .9), (.5, .9, 1.)):
                            put(turned(n * k, 10) + at, h * .75 * a, h * .75 * b)
                    else:
                        put(box(m, n / 2, -.15, .15), 0, h * .7)
                        put(box(m, n / 2 + .01, -.16, .16), h * .7, h * .8)
                n += .04
            u += n
    return out


def logs(fires):
    """A fire laid ready, pale as every piece of the game's: the flame itself is the game's too."""
    out = []
    for f in fires or ():
        if f.get('kind') in ('hearth', 'forge') and f.get('light_at'):
            x, y, z = f['at']
            d = np.array(f['light_at'][:2], float) - (x, y)
            d /= max(np.linalg.norm(d), 1e-6)
            w = np.array([-d[1], d[0]])
            long = min(f.get('width', .8), 1.) * .32
            for a, b, h, k in ((-.10, 0, 0, 1.), (.10, 0, 0, .95), (0, .02, .11, .85)):
                m = np.array([x, y]) + d * a + w * b
                out += prism([m - w * long * k - d * .055, m + w * long * k - d * .055, m + w * long * k + d * .055, m - w * long * k + d * .055], z + h, z + h + .11)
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
    import os
    if os.environ.get('SEE') or e.folder_name in VIEW:              # SEE=Entry: try one of the room's other views, or a look of your own, SEE='x,y,z>x,y,z'
        v = os.environ.get('SEE') or VIEW[e.folder_name]
        if isinstance(v, str) and '>' in v:
            return [[float(q) for q in w.split(',')] for w in v.split('>')]
        return e.record['views'][v][:2] if isinstance(v, str) else v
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
    whole = exact(name)
    t, m, names = whole[:3] if whole else eyes.opened(folder)
    tint = np.array([{**eyes.FLAT, **MORE}.get(n, (.55, .52, .47)) for n in names])
    own = painted(J.SHEETS)
    mean = {k: (np.asarray(Image.open(J.SHEETS / f'{k}.png').convert('RGB').resize((64, 64)), float) / 255).mean((0, 1)) for k in ('oak', 'slab', 'lime', 'fibre')}
    K = np.array([kind(n) for n in names])
    look = np.array([(c / mean[k]) ** 2.2 if k in mean else c ** 2.2 for c, k in zip(tint, K)])
    real = np.array([n in own and n not in PLAIN for n in names])                       # a material with no sheet of its own is another's, tinted
    look[real] = 1.
    K = np.array([f'kit_{n}' if r else k for n, r, k in zip(names, real, K)])
    skins = dict(J.SKINS, lime=(4., None, 12, .1), iron=(1., (1., 1., 1.), 60, .6), amber=(1., (1., 1., 1.), 30, .3), clay=(1., (1., 1., 1.), 6, .05))
    skins.update({f'kit_{n}': (own[n], None, 64, .5 if n in METAL else .3) for n, r in zip(names, real) if r})
    s = Inside(skins, J.SHEETS, (), ambient=.38, lit='none')
    s.hard, s.both = {'cloth'}, s.both | J.TWO | {'clay'}
    s.piece('shell', grouped(np.asarray(t, float), look[m], K[m], dict(J.METRES, lime=4., **{f'kit_{n}': own[n] for n in own}), whole[3] if whole else None))
    s.place('shell')
    glow = s.mats.get('amber')
    if glow:
        p = glow.node_tree.nodes['Principled BSDF']
        p.inputs['Emission Color'].default_value, p.inputs['Emission Strength'].default_value = (1., .62, .28, 1), 3.
    fit = json.loads((folder / 'furnish.json').read_text())
    _, room = fc.check(e.record, fit, fc.read_solids(folder / 'solids.json'), drawn=np.asarray(t, 'f4'))
    made = {i: r for i, r in room.things.items() if str(r.piece.get('form', '')).startswith('made:')} if hasattr(room.things, 'items') else {}
    shapes = [(i, o, a, b) for i, _, o, a, b in fc.shapes(room)]
    eye, at = standpoint(e, np.asarray(t, float), shapes, made)
    rows = {q['id'] for q in fit['things'] if q.get('role') == 'goods'}                # drawn as what lies there, not as the room they take
    A = [q for i, o, a, b in shapes if i not in made and i not in rows for q in prism(o, a, b)]
    for q in e.record.get('reserves') or ():                        # the place the building keeps for the game's shrine: a foot, a shaft and a figure
        if q['role'].endswith('Shrine'):
            (x, y, z, _), (w, d, h) = q['position'], q['extent']
            for k, u, v in ((1., 0, .16), (.8, .16, .42), (.42, .42, .8), (.24, .8, 1.)):
                A += prism(turned(.5, 12) * (w * k, d * k) + (x, y), z + h * u, z + h * v)
    A += goods(room, fit['things'], e.record.get('uses') or (), room.world) + along(fit['things']) + logs(e.record.get('fires'))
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
