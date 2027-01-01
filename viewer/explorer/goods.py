"""Loose things laid where a goods row says: on the tops of the piece it names, sized from the measured things, none over another."""
import hashlib, json, math, re
import numpy as np
from shapely.geometry import Polygon, Point, box as rect
from shapely import affinity

AMOUNT = dict(none=0, little=.18, few=.28, some=.5, full=.85)
CHOICE = {'for sale': 'jar bottle bowl cloth pouch dagger book candle', 'household': 'cup bowl jug candle plate cloth basket bottle', 'kitchen': 'bread cheese bowl ladle apple cabbage carrot jug fish garlic', 'papers': 'book scroll pen ink book candle paper', 'tools': 'hammer tong saw chisel rope axe', 'offerings': 'flower candle bowl skull gem egg', 'stores': 'bottle crock sack grain salt basket gourd', 'fuel': 'charcoal firewood', 'clothes': 'clothes hat apron boot'}
PEOPLE = 'the a an of and or in on at to for his her their its with by from beside before behind out open last still left laid by one two three four five'.split()
SAY = dict(sword='sword', swords='sword', ledger='book', ledgers='book', papers='scroll', crusts='bread', crust='bread', cups='cup', keys='coin', nails='coin', belts='rope', gloves='gloves')


def pick(shop, row):
    """The things a row lists; where it lists none, what its `why` speaks of, then what such a place holds."""
    if row.get('items'): return [(i, None) for i in row['items']]
    W = [w for w in re.findall('[a-z]+', str(row.get('why', '')).lower()) if w not in PEOPLE]; names = {}
    for i, h in shop.held.items():
        for w in (h['name'].split()[-1], *h.get('words', [])[:2]): names.setdefault(w, i)
    got = []
    for w in W:
        for v in (w, w[:-1] if w.endswith('s') else w, SAY.get(w)):
            if v in names and names[v] not in [g[0] for g in got]: got.append((names[v], None)); break
            if v and v in ('sword', 'gloves', 'helmet', 'shield', 'boots', 'spear', 'bow', 'arrows', 'cuirass'): got.append((None, v)); break
    got = got[:6]; told = len(got)
    for w in CHOICE.get(row.get('goods'), CHOICE['household']).split():
        if len(got) >= max(4, told): break
        if w in names and names[w] not in [g[0] for g in got]: got.append((names[w], None))
    return got


SIZE = dict(sword=(.9, .16, .04), gloves=(.24, .26, .08), helmet=(.26, .3, .26), shield=(.62, .62, .1), boots=(.24, .3, .28), spear=(1.9, .08, .05), bow=(1.3, .3, .05), arrows=(.75, .08, .05), cuirass=(.5, .36, .55))


def model(shop, item, n):
    id_, k = item
    if k and shop.library: id_, k = shop.find([k]), None if shop.find([k]) else k
    if k: key = shop.draw(k, n); return key, shop.fit(key, SIZE[k])
    return shop.loose(id_, n)


def hang(shape, x):
    """How a thing with its own model hangs at x along its rail: a flat one by its edge with its back to the wall, any other as it is modelled."""
    import props
    lo, hi = props.box(shape); T = np.eye(4); m = (lo+hi)/2
    if np.argmin(hi-lo) == 2: R = np.array([[1., 0, 0], [0, 0, 1], [0, -1, 0]]); R = R if hi[1]-lo[1] >= hi[0]-lo[0] else R@np.array([[0., -1, 0], [1, 0, 0], [0, 0, 1]]); T[:3, :3] = R; T[:3, 3] = np.array([x, .02, 0.])-R@[m[0], m[1], lo[2]]
    else: T[:3, 3] = (x-m[0], .02-lo[1], -m[2])
    return T


def row_of(shop, space, M, items, wide, gap=.05):
    """Things with their own models hung along a rail, each at its own width beside the last, as many as the rail is wide for."""
    import props
    got, x = [], 0.
    for j in range(int(wide/.12)+1):
        G, f = model(shop, items[j % len(items)], j)
        if not G: continue
        T = hang(shop.made[G], 0.)@f; lo, hi = props.box([dict(s, P=s['P']@T[:3, :3].T+T[:3, 3]) for s in shop.made[G]]); w = hi[0]-lo[0]
        if got and x+w > wide+.05: break
        T[0, 3] += x-lo[0]; got.append((G, T)); x += w+gap
    for G, T in got: T[0, 3] -= (x-gap)/2; space.add(G, shop.made[G], M@T)
    return len(got)


def one(shop, space, words, id_, M):
    """A single held thing said in words, or by its id, at a pose."""
    id_ = id_ or shop.library and shop.find([w for w in re.findall('[a-z]+', str(words).lower().split(',')[0]) if w not in PEOPLE])
    if id_: key, f = shop.loose(id_)
    else:
        import props
        W = [w for w in re.findall('[a-z]+', str(words).lower().split(',')[0]) if w not in PEOPLE]; n = next((m for w in W for m, q in props.KINDS.items() if (w == m or w in q['words']) and m not in ('hanging', 'pegs')), None) or shop.name(W or ['thing']); key = shop.draw(n); f = np.eye(4); lo, hi = props.box(shop.made[key]); f[2, 3] = -lo[2]
        if n in ('spear', 'broom') and 'lean' in str(words): f = np.array([[0, 1, 0, 0], [.2, 0, .98, 0], [.98, 0, -.2, .95], [0, 0, 0, 1.]])@f; f[:3, :3] *= np.sign(np.linalg.det(f[:3, :3]))
    if key is None: return 0
    space.add(key, shop.made[key], M@f); return 1


def spread(shop, space, M, tops, items, share, seed, most=26, taken=()):
    """Lays things over flat places: the largest first at the back, the rest where they are clear of what lies there. `taken`: (outline, height) of
    what stands there already; what is laid is added to it."""
    import props
    rng = np.random.default_rng(seed); n = 0; full = sum(t[0].area for t in tops) or 1.
    todo = [items[j % len(items)] for j in range(max(len(items), min(most, int(len(items)*(1+share*2)))))] if share > .4 else items[:max(1, math.ceil(len(items)*max(share*1.8, .5)))]
    got = [(j, *model(shop, q, j)) for j, q in enumerate(todo)]; got = [(j, k, f, *props.box([dict(P=s['P']@f[:3, :3].T+f[:3, 3]) for s in shop.made[k]])) for j, k, f in got if k]; got.sort(key=lambda g: (g[0] >= len(items), -np.prod((g[4]-g[3])[:2]))); laid = {i: [q for q, at in taken if abs(at-t[1]) < .06] for i, t in enumerate(tops)}
    for g, (j, k, f, lo, hi) in enumerate(got):
        w, d, h = hi-lo; order = sorted(range(len(tops)), key=lambda i: (sum(p.area for p in laid[i])/max(tops[i][0].area, 1e-3), i))
        for i in order:
            A, z, head = tops[i]
            if h > (head or 9.)-.01: continue
            x0, y0, x1, y1 = A.bounds; done = False
            for t in range(60):
                a = rng.normal()*.35 if t < 35 else rng.random()*math.tau; x, y = rng.uniform(x0, x1), y1-(y1-y0)*rng.random()**(1.2 if h > .15 else .7); q = affinity.translate(affinity.rotate(rect(-w/2-.008, -d/2-.008, w/2+.008, d/2+.008), a, (0, 0), use_radians=True), x, y)
                if A.buffer(.02 if t < 40 else .05).contains(q) and not any(q.intersects(p) for p in laid[i]):
                    laid[i].append(q); taken.append((q, z)) if isinstance(taken, list) else None; c, s = math.cos(a), math.sin(a); T = np.eye(4); T[:2, :2] = [[c, -s], [s, c]]; m = (lo+hi)/2; T[:3, 3] = (x-c*m[0]+s*m[1], y-s*m[0]-c*m[1], z-lo[2]+.001); space.add(k, shop.made[k], M@T@f); n += 1; done = True; break
            if done: break
    return n


def stands(shop, stood, M, on):
    """(outline, height) in M's own frame of every other piece of the room."""
    out, back = [], np.linalg.inv(M)
    for i, (q, N) in stood.items():
        size = (row := shop.table.get(q['piece'], {})).get('size')
        if i == on or not size: continue
        T = back@N; m = row.get('middle', [0, 0]); P = [(T@[m[0]+a*size[0]*.48, m[1]+b*size[1]*.48, 0, 1])[:3] for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        out.append((Polygon([p[:2] for p in P]), float(P[0][2])))
    return out


def lay(shop, space, things, stood, reserves, M0, wrong, where):
    n = 0; own = json.loads; done = {}
    for r in things:
        if r.get('role') != 'goods': continue
        put = r.get('put') or {}; share = AMOUNT.get(str(r.get('amount')), .5); items = pick(shop, r); seed = int(hashlib.md5(f"{where}{r['id']}".encode()).hexdigest()[:8], 16); on = put.get('on'); tops = []; M = None
        if not items or not share: continue
        if on in stood:
            q, M = stood[on]; row = shop.table.get(q['piece'], {})
            tops = [(Polygon(t['outline']).buffer(0), t['z'], t.get('head')) for t in row.get('tops') or [] if len(t.get('outline') or []) > 2]; b = put.get('board')
            if isinstance(b, int) and tops: tops = [sorted(tops, key=lambda t: t[1])[min(b, len(tops)-1)]]
            if not tops: s = row.get('size', [.5, .5, .5]); m = row.get('middle', [0, 0]); tops = [(rect(m[0]-s[0]*.42, m[1]-s[1]*.42, m[0]+s[0]*.42, m[1]+s[1]*.42), s[2], None)]
        elif on in reserves:
            q = reserves[on]; p = q['position']; e = q.get('extent') or [.6, .4, .8]; c, s = math.cos(p[3] if len(p) > 3 else 0.), math.sin(p[3] if len(p) > 3 else 0.); M = M0@np.array([[c, -s, 0, p[0]], [s, c, 0, p[1]], [0, 0, 1, p[2]], [0, 0, 0, 1.]]); tops = [(rect(-e[0]*.45, -e[1]*.45, e[0]*.45, e[1]*.45), float(q.get('top', e[2])), q.get('head'))]
        elif r.get('pose'):
            *p, a = r['pose']; c, s = math.cos(a), math.sin(a); M = M0@np.array([[c, -s, 0, p[0]], [s, c, 0, p[1]], [0, 0, 1, p[2]], [0, 0, 0, 1.]]); w = float(r.get('wide') or 1.)
            if 'hung' in put:                                                       # on pegs: each hangs by its middle, a hand's breadth off its neighbour
                import props
                if shop.library: n += row_of(shop, space, M, items, w); continue
                for j, x in enumerate(np.arange(-w/2+.16, w/2-.1, .30)): k = shop.draw('hanging', j) if j % 2 else shop.draw('cloth', j); G, f = model(shop, items[j % len(items)], j); T = np.eye(4); T[:3, :3] = [[1, 0, 0], [0, 0, 1], [0, -1, 0]]; T[:3, 3] = (x, .02, 0.); (space.add(G, shop.made[G], M@T@f) if G else None); n += bool(G)
                continue
            tops = [(rect(-w/2, -.24, w/2, .26), 0., None)]
        else: wrong.append(f"{where}: goods `{r['id']}` are put {put}, which gives no place here: `on` must be the id of a piece or a reserve of this room"); continue
        mine = done.setdefault(on or r['id'], stands(shop, stood, M, on))
        n += spread(shop, space, M, [t for t in tops if t[0].area > .004], items, share, seed, taken=mine)
    return n
