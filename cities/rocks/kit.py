"""Make the rock kits, look at them, write them.   python cities/rocks/kit.py sheets|look|count COUNTRY [piece ...]

    sheets [country ...]     paint the country's sheet and the shared one (about 10 s each)
    count COUNTRY [piece..]  make the pieces, say what each costs
    row COUNTRY [piece ...]  the pieces side by side with a person, as a picture in work/rk/shots
"""
import hashlib, pickle, shutil, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import scene
from scene import MAPS, ROOT, WORK
from lite import shade
from lite.mesh import Mesh
import countries, parts

SOURCES = [ROOT / 'kits/core/lite/cliff.py', ROOT / 'kits/core/lite/rock.py', ROOT / 'kits/core/lite/shade.py']
SKIN = (1., (.4, .4, .4), 24, .25)


def names(country): return [*parts.family(countries.KINDS[country]), *(['Landmark'] if country in countries.LANDMARK else [])]


def make(job):
    country, name, stamp = job; f = WORK / 'made' / f'{country}-{name}-{stamp}.pkl'
    if f.exists(): return pickle.loads(f.read_bytes())
    K = countries.KINDS[country]; m = countries.LANDMARK[country]() if name == 'Landmark' else parts.family(K)[name](); far = getattr(m, 'far', None)
    for q in (m, far):
        if q is not None: shade.place({'a': q}, [('a', (0, 0, 0), 0, 1, 'a')], low=.38, reach=2.6)
    if m.ends and not getattr(m, 'prof', None):                                      # the line of its top, for whoever lays ground to it
        V = m.face[0][m.lip]; i = np.linspace(0, len(V) - 1, 33).astype(int); m.prof = V[i][:, [0, 2]].tolist()
    if m.ends and getattr(m, 'face', None): m.pit = max(0., -float(m.face[0][:m.lip + 1, :, 1].min()))          # how far in its face goes: the ground stays behind that
    m.face = None; m.far = far; f.parent.mkdir(parents=True, exist_ok=True)
    for old in f.parent.glob(f'{country}-{name}-*.pkl'): old.unlink()
    f.write_bytes(pickle.dumps(m)); return m


def reads(f, seen):
    """Every function of ours a function calls, as text: a piece is made again only when something it is made with has changed."""
    if id(f) in seen: return ''
    seen.add(id(f)); out = []
    def code(c): out.append(repr((c.co_code, c.co_names, [k for k in c.co_consts if not hasattr(k, 'co_code')]))); n = set(c.co_names); [n.update(code(k)) for k in c.co_consts if hasattr(k, 'co_code')]; return n
    names_ = code(f.__code__); near = [f.__globals__.get(n) for n in names_] + [c.cell_contents for c in f.__closure__ or ()] + list(f.__defaults__ or ())
    for v in near:
        if callable(v) and hasattr(v, '__code__') and Path(v.__code__.co_filename).parent == Path(__file__).parent: out.append(reads(v, seen))
        elif isinstance(v, (str, int, float, tuple, dict)): out.append(repr(v) if '0x' not in repr(v) else '')
    return ''.join(sorted(out))


SHARED = b''.join(p.read_bytes() for p in SOURCES)


def stamp(c, name):
    """What a piece is made from: the shared code, its country's character, and the functions it is made by."""
    K = countries.KINDS[c]; f = countries.LANDMARK[c] if name == 'Landmark' else parts.family(K)[name]; seen = set(); own = repr([v for k, v in vars(K).items() if k != 'extra' and not callable(v)]) + reads(f, seen) + ''.join(reads(v, seen) for v in vars(K).values() if callable(v))
    return hashlib.sha1(SHARED + own.encode()).hexdigest()[:10]


def pieces(country, only=None):
    n = [k for k in names(country) if not only or k in only]
    with ProcessPoolExecutor(4) as ex: return dict(zip(n, ex.map(make, [(country, k, stamp(country, k)) for k in n])))


def grounds():
    """Earth for pictures only: turf and trodden soil, plain enough to take a colour. Never exported."""
    from PIL import Image
    from sheets.cliff import scan
    for k, n, c in (('ground', 'leafy_grass', .75), ('soil', 'brown_mud_03', .6)):
        L = scan(n)[0] ** c; a = np.clip(.5 * L / np.median(L), 0, 1) ** (1 / 2.2); Image.fromarray((np.repeat(a[..., None], 3, -1) * 255).astype('u1')).resize((1024, 1024)).save(MAPS / f'{k}.png')


def sheets(which):
    from sheets import cliff, field
    grounds()
    for k in which or ['cover', *countries.SHEETS]:
        t = time.time(); field.save(MAPS, k, *(cliff.cover() if k == 'cover' else countries.SHEETS[k]() if callable(countries.SHEETS[k]) else cliff.face(countries.SHEETS[k])), under=False); shutil.move(MAPS / f'{k}_d.png', MAPS / f'{k}.png'); print(k, round(time.time() - t, 1), 's')


def skins(): return {**{k: SKIN for k in countries.SHEETS}, **dict.fromkeys(('cover', 'covered'), (4., (.3, .4, .15), 20, .15))}


def tell(P):
    for k, m in P.items(): lo, hi = m.bounds(); print(f"{k:14}{m.count:6} near{m.far.count if m.far else 0:5} far{len(m.hulls) + len(m.boxes):4} solids  {' x '.join(f'{v:.1f}' for v in hi - lo)}  seat {m.seat}")


def row(country, only=None, wide=34., name=None, turn=0.):
    """Pieces in rows, the lowest in front, with a person, on plain ground."""
    P = pieces(country, only); R, x, y = [], 0., 0.; box = {k: m.bounds() for k, m in P.items()}; order = sorted(P, key=lambda k: round(box[k][1][2] / 1.5)); W = min(wide, max(max(b[1][0] - b[0][0] for b in box.values()), sum(b[1][0] - b[0][0] + 1.1 for b in box.values()))); deep = high = tall = 0.
    for k in order:                                 # y grows away from whoever looks
        lo, hi = box[k]
        if x + hi[0] - lo[0] > W + .1: y += deep + 1.5 + .9 * high; x = deep = high = 0.
        R.append((k, (x - lo[0], y - lo[1], 0), 0, 1)); x += hi[0] - lo[0] + 1.1; deep = max(deep, hi[1] - lo[1]); high = max(high, hi[2]); tall = max(tall, hi[2])
    P = dict(P); W = float(W); P['man'] = scene.person(); P['g'] = scene.ground(lambda X, Y: .04 * scene._noise(np.stack((X, Y, 0 * X), -1), 3, 6, 2), -150, W + 150, -90, y + 300, 3., col=lambda X, Y, Z: np.broadcast_to((.22, .28, .09), (*X.shape, 3))); R += [('man', (-.9, .4, 0), .4, 1), ('g', (0, 0, 0), 0, 1)]; tell({k: P[k] for k in order})
    W = max(at[0] + box[k][1][0] for k, at, *_ in R if k in box); d = max(W * .98, (y + tall) * .95, 8.); scene.draw(name or f'row-{country}', P, R, [dict(name=name or f'row-{country}', eye=(W * .5 - .1 * W, -d, d * .36 + 1), aim=(W * .5, y * .36, tall * .16), lens=round(18 * d / max(.6 * W, .95 * (.42 * y + tall)), 1), size=(1500, 900))], skins=skins())


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'sheets': sheets(a[1:])
    elif a[0] == 'count': tell(pieces(a[1], a[2:]))
    elif a[0] == 'row': row(a[1], a[2:])
