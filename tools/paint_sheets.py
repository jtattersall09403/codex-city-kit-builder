"""Paint into a built city the sheets a changed kit asks for: python tools/paint_sheets.py work/<City> [name...]

The tiled roof picture and its like (kits/materials/baked.py), and the see-through leaves. Needed once after a change to one of them;
the rest of the city's sheets stay as they are. A sheet whose rows, sheets and code are as they were is left."""
import hashlib, inspect, os, sys, time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(ROOT/p) for p in ('cities/gideon', 'kits/blackwood', 'kits/core', 'kits/materials')]


KEYS = {}


def same(root, name, parts, code, painter, **more):
    """Whether the sheet on disk was painted from these very rows, sheets and code: then it is left as it is."""
    h = hashlib.sha256(repr(sorted(more.items())).encode()+inspect.getsource(code).encode()+inspect.getsource(painter).encode())
    for m in sorted({*parts, 'smoked', 'rush', 'earth'}):                                  # ... the last three: what lies under a patch
        h.update(m.encode()+np.asarray(parts.get(m, ())).tobytes())
        for f in sorted(root.glob(f'{m}*.png')):
            if f.stem.split('_')[0] == m and m != name: h.update(f.name.encode()+hashlib.sha256(f.read_bytes()).digest())
    KEYS[name] = h.hexdigest(); f = root/f'{name}.painted'
    return (root/f'{name}.png').is_file() and f.is_file() and f.read_text() == KEYS[name]


def rooftile(root):
    import baked, json, roofing
    from fabric import Fabric
    f = Fabric('RoofPatch'); f.profile = 'source'; roofing.tile_patch(f); meta = json.loads((root/'index.json').read_bytes()); parts = plain(f, meta)
    if same(root, 'rooftile', parts, baked, rooftile): return
    baked.save(root, 'rooftile', baked.look(parts, roofing.LANES*roofing.GAUGE[0], roofing.SHEET, root, under=roofing.ripple), roofing.SHEET)


def thatch(root):
    import baked, json, thatching
    from fabric import Fabric
    f = Fabric('ThatchPatch'); f.profile = 'source'; thatching.patch(f); meta = json.loads((root/'index.json').read_bytes())
    parts = plain(f, meta)
    if same(root, 'thatch', parts, baked, thatch, roof=thatching.SHEET): return
    baked.save(root, 'thatch', baked.look(parts, thatching.SHEAVES*thatching.GAUGE[0], thatching.SHEET, root, floor='rush', reach=.3), thatching.SHEET)


def courtstone(root):
    import baked, json, reedcourt as R
    from fabric import Fabric
    f = Fabric('CourtPatch'); f.profile = 'source'; R.court_patch(f); meta = json.loads((root/'index.json').read_bytes())
    parts = plain(f, meta)
    if same(root, 'courtstone', parts, baked, courtstone, roof=R.SHEET): return
    a = baked.look(parts, R.CELLS*R.GO, R.ROWS*R.PITCH, root, floor='earth', lean=.0, reach=.12, shade=(.62, 1.03)); a[..., 6] = a[..., 6].clip(120)          # a wet stone's steep edge would flash white
    baked.save(root, 'courtstone', a, R.SHEET)


def plain(f, meta):
    """The rows of a patch just as drawn: no wear, which would not repeat."""
    import relief
    form, relief.form = relief.form, lambda *a, **k: None; keep = os.environ.get('KEEP_BURIED'); os.environ['KEEP_BURIED'] = '1'
    try: return f.pack(meta)
    finally:
        relief.form = form; os.environ.pop('KEEP_BURIED') if keep is None else os.environ.__setitem__('KEEP_BURIED', keep)


def leafcards(root):
    import leafsheet
    if same(root, 'leafcards', {}, leafsheet, fringe): return
    leafsheet.bake(root.parent); fringe(root)


def fringe(root):
    """The ragged lip of a thatch: cut reeds hanging, which repeat sideways. It takes the second of the two broad blades' places."""
    import numpy as np
    from PIL import Image
    from scipy.ndimage import distance_transform_edt
    im = {s: np.asarray(Image.open(root/f'leafcards{s}.png')).astype('f4') for s in ('', '_n', '_r', '_a')}; n = im[''].shape[0]; w, h = n//4, n//2
    rush = np.asarray(Image.open(root/'rush.png').convert('RGB')).astype('f4'); g = np.random.default_rng(11); C, N, A = np.zeros((h, w, 3), 'f4'), np.zeros((h, w, 3), 'f4')+(127.5, 127.5, 255), np.zeros((h, w), 'f4')
    count = 120; tuft = [g.uniform(.2, 1) for _ in range(23)]
    for i in range(count):                                       # the back first, dark; the front last, pale
        k = i/count; x0 = g.uniform(0, w); long = h*np.clip((.42+.5*tuft[int(x0/w*23)])*g.uniform(.4, 1.12), .14, .985); y = np.arange(int(long)); t = y/long; half = g.uniform(2.2, 4.8)*n/2048*(1-.45*t**3)+.35; lean, curl = g.normal(0, .035)*long, g.normal(0, .012)*long
        mid = x0+lean*t+curl*np.sin(t*3); r = max(3, int(half.max()+2)); d = np.arange(-r, r+1); X = np.floor(mid)[:, None]+d; e = (X+.5-mid[:, None])/half[:, None]; on = abs(e) < 1; yy = np.repeat(y[:, None], len(d), 1)[on]; xx = X[on].astype(int) % w; e = e[on]; tt = t[yy]
        c = rush[(yy*2+int(g.integers(2048))) % rush.shape[0], int(g.integers(rush.shape[1]))]*(.34+1.12*k)*g.uniform(.82, 1.2)*(1-.30*tt)[:, None]*(.45+.55*np.clip(yy/(h*.10), 0, 1))[:, None]*(1-.35*e*e)[:, None]
        if g.random() < .07: c = c*(.62, .92, .5)
        C[yy, xx] = c; A[yy, xx] = 255; m = np.stack([e*.75, np.zeros_like(e), np.sqrt(1-(e*.75)**2)], 1); N[yy, xx] = 127.5*(m+1)
    near = distance_transform_edt(A == 0, return_distances=False, return_indices=True); s = (slice(n-h, n), slice(w, 2*w)); im[''][s] = C[tuple(near)].clip(0, 255); im['_n'][s] = N[tuple(near)]; im['_a'][s] = A; im['_r'][s] = 205
    for k, a in im.items(): Image.fromarray(np.rint(a).astype('u1')).save(root/f'leafcards{k}.png', compress_level=3)


def doorsheet(root):
    """The woods, iron and bronze of a door on one sheet (kits/materials/doorsheet.py)."""
    import baked, doorsheet as D, json
    meta = json.loads((root/'index.json').read_bytes()); parts = {m: () for m in D.STRIPS}
    if same(root, D.NAME, parts, D, doorsheet): return
    baked.save(root, D.NAME, D.paint(root, meta), D.TALL)


SHEETS = dict(rooftile=rooftile, thatch=thatch, courtstone=courtstone, leafcards=leafcards, doorsheet=doorsheet)
if __name__ == '__main__':
    root = Path(sys.argv[1]).resolve()/'materials'
    for n in sys.argv[2:] or SHEETS: t = time.time(); SHEETS[n](root); f = root/f'{n}.painted'; left = f.is_file() and f.read_text() == KEYS[n]; f.write_text(KEYS[n]); print('left as it is' if left else 'painted', n, round(time.time()-t), 's')
