"""One clean picture of every interior for its reader: each room once, from where most of it is in view, on one sheet (progress/rooms/<cell>.jpg).
The loose things of rooms/loose are drawn as stand-ins at their measured size (the game shows its own); a held piece that would be a block is left out.   python pictures.py [cells]      python pictures.py --record: the rows for tools/handover.py"""
import os, subprocess, sys, tempfile, time
from pathlib import Path
os.environ['ONLY_MADE'] = 'goods'
HERE = Path(__file__).resolve().parent; OUT = HERE.parent/'progress/rooms'; CELL = (800, 450); GAP = 6


EYES = {'Canal23': {'0.1': ((-1.75, -2.45), (.15, .75)), '1.0': ((3.0, 3.6), (.5, 1.5))}}          # where the most of a room is seen from is not where its trade is: (from, towards)


def views(c):
    """One eye a room, chosen in the room as it is furnished: where the most of its furniture is seen from at least 1.5 m off, with depth behind it, and
    the most different things of its life among them. A house of one or two rooms shows its largest a second time, from where what the first left out is seen."""
    import json, numpy as np, build, furnishing, dressed, goods
    from embreex import rtcore_scene as rs
    from embreex.mesh_construction import TriangleMesh
    from shapely.geometry import Point
    own = np.concatenate([np.asarray(m[0], 'f4').reshape(-1, 3, 3) for m in dressed.mesh(c.id).merged().values()]); shell = np.load(HERE.parents[2]/f'work/Thorn/Interiors/{c.id}/shell.npy').reshape(-1, 3, 3).astype('f4'); T = np.concatenate([own, shell]); scene = rs.EmbreeScene(); TriangleMesh(scene, T)
    o = np.array(c.origin[:2]); out = {}; U, V = np.meshgrid(np.linspace(-.95, .95, 21), np.linspace(-.60, .30, 10)); V = V.ravel(); U = U.ravel()
    KIND = goods.table()['pieces']; T_ = [q for q in json.loads((HERE.parent/f'rooms/furnish/{c.id}.json').read_text())['things'] if q.get('pose') and 'piece' in q and KIND[q['piece']]['kind'] != 'rug']; at = np.array([q['pose'][:3] for q in T_] or [[1e6]*3]); wide = np.array([max(KIND[q['piece']]['size'][:2])/2+.15 for q in T_] or [1.]); names = [q['piece'] for q in T_] or ['']
    def seen(e, D, q, ok):
        """The kinds of furniture that at least three of the rays meet."""
        P = (e+D*q[:, None])[ok]; d = np.hypot(P[:, None, 0]-at[None, :, 0], P[:, None, 1]-at[None, :, 1])/wide+(P[:, None, 2] < at[None, :, 2]-.1)*9; i = d.argmin(1)[d.min(1) < 1] if len(P) else np.zeros(0, int); return {names[j] for j, k in zip(*np.unique(i, return_counts=True)) if k > 2}
    rec = json.loads((HERE.parent/f'rooms/{c.id}.json').read_text()); H = [np.array(q['position'][:3]) for q in rec['reserves'] if q.get('built') and q['role'] in ('forge', 'counter', 'altar', 'shrine', 'oven', 'stove', 'hearth')]+[np.array(q['position'][:3]) for q in rec['walls'] if q['use'].startswith('own-wall') and q.get('piece')]
    def hearts(e, f, z):
        """How many of what the room is for (its forge, its counter, the wall the house has made its own) stand well inside the picture, two at most."""
        n = 0
        for h in H:
            d = h-e; l = np.hypot(*d[:2])
            if abs(h[2]-z) < .8 and 1.7 < l < 9 and d[:2]@f[:2] > .84*l and scene.run(e[None].astype('f4'), ((d+[0, 0, .9])/np.linalg.norm(d+[0, 0, .9]))[None].astype('f4'), query='DISTANCE')[0] > l-.9: n += 1
        return min(n, 2)
    for r in sorted(c.rooms, key=lambda r: -r.floor.area):          # the largest room first: it gets the large picture
        z = r.z-c.origin[2]; g = r.floor.buffer(-.45); g = r.floor.buffer(-.2) if g.is_empty else g; x0, y0, x1, y1 = g.bounds; step = max(.45, (g.area/60)**.5); P = [(x, y) for x in np.arange(x0, x1+.01, step) for y in np.arange(y0, y1+.01, step) if g.contains(Point(x, y))] or [g.representative_point().coords[0]]; best = None; ALL = []
        for p in P:
            e = np.array([*(np.array(p)-o), z+1.62])
            if 0 <= scene.run(e[None].astype('f4'), np.array([[0, 0, -1.]], 'f4'), query='DISTANCE')[0] < 1.4: continue          # standing in a bed or a table
            for a in np.linspace(0, 2*np.pi, 16, endpoint=False):
                f = np.array([np.cos(a), np.sin(a), 0]); s = np.array([np.sin(a), -np.cos(a), 0]); D = f+U[:, None]*s+V[:, None]*[0, 0, 1.]; q = scene.run(np.broadcast_to(e, D.shape).astype('f4'), D.astype('f4'), query='DISTANCE'); n = scene.run(np.broadcast_to(e, D.shape).astype('f4'), D.astype('f4'), query='INTERSECT'); q = np.where(n < 0, 0, q); near = q < 1.6
                ok = (n >= 0) & (n < len(own)) & ~near & (q < 9); S = seen(e, D, q, ok); m = np.mean(np.minimum(q, 7))/7+1.6*np.mean(ok)-2.5*near.mean()-1.2*np.mean(q < 2.3); m += .25*hearts(e, f, z); ALL.append((m, e, a, S)); m += .07*len(S)
                if best is None or m > best[0]: best = m, e, a, S
        if best is None: v = build.eyes(c); k = build.key_(r); out[k+'a'] = v.get(k+'c', v[k+'a']); continue
        _, e, a, S = best
        if at_ := EYES.get(c.id, {}).get(r.id.split('.', 1)[-1] if r.id.count('.') > 1 else r.id): e = np.array([*at_[0], z+1.62]); a = np.arctan2(*(np.array(at_[1])-at_[0])[::-1])
        look = lambda e, a: (list(e), [e[0]+5*np.cos(a), e[1]+5*np.sin(a), z+1.32], 18); out[build.key_(r)+'a'] = look(e, a)
        if len(c.rooms) < 3 and len(out) == 1: _, e2, a2, _ = max(ALL, key=lambda q: q[0]+.10*len(q[3]-S)-.6*max(0, np.cos(q[2]-a)-.3)); out[build.key_(r)+'b'] = look(e2, a2)
    return out


def join(files, out):
    from PIL import Image
    def lit(q):          # a dark room is brought up to where its things can be told apart; the game has its own light
        m = sum(i*n for i, n in enumerate(q.convert('L').histogram()))/q.width/q.height/255; g = min(2.2, max(1., .30/max(m, .02))); return q.point(lambda v: int(255*(1-(1-v/255)**g))) if g > 1.02 else q
    a = [lit(Image.open(f)) for f in files]; w, h = CELL; n = len(a)
    if n == 1: a[0].save(out, quality=82); return
    cols = 2 if n < 9 else 3; wide = n % cols; S = Image.new('RGB', (cols*w+(cols-1)*GAP, 0)); rows = []; top = 0          # the first pictures fill their row, so no cell is black
    head, rest = a[:wide], a[wide:]
    for row in ([head] if head else [])+[rest[i:i+cols] for i in range(0, len(rest), cols)]:
        W = (S.width-(len(row)-1)*GAP)//len(row); rows.append((top, [x.resize((W, W*9//16), Image.LANCZOS) for x in row])); top += W*9//16+GAP
    S = Image.new('RGB', (S.width, top-GAP))
    for y, row in rows:
        x = 0
        for q in row: S.paste(q, (x, y)); x += q.width+GAP
    S.save(out, quality=82)


def one(k):
    import build
    t = time.time(); c = build.make(build.layout.cells()[k]); V = views(c); n = len(V)
    with tempfile.TemporaryDirectory() as d: made = build.picture(c, d, False, V, (1100, 619) if n == 1 or n == 3 else CELL, 5, furnished=True); OUT.mkdir(parents=True, exist_ok=True); join(made, OUT/f'{k}.jpg')
    print(k, n, 'rooms', round(time.time()-t), 's', flush=True)


def record(ks):
    import full
    for k in ks: subprocess.run([sys.executable, str(HERE.parents[2]/'tools/handover.py'), 'add', 'thorn', '--picture', f'cities/thorn/progress/rooms/{k}.jpg', '--room', k, '--kind', full.kind(k)], check=True, stdout=subprocess.DEVNULL)


if __name__ == '__main__':
    ks = [a for a in sys.argv[1:] if a[0] != '-'] or [p.stem for p in sorted((HERE.parent/'rooms').glob('*.json')) if not p.stem.startswith('Moth')]
    if '--record' not in sys.argv: import palette; palette.build()
    if '--record' in sys.argv: record(ks)
    elif len(ks) == 1: one(ks[0])
    else:
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(2) as p: bad = [k for k, r in zip(ks, p.map(lambda k: subprocess.run([sys.executable, __file__, k]).returncode, ks)) if r]          # each in a process of its own: the renderer keeps what it has loaded
        print('failed:', bad) if bad else None; sys.exit(bool(bad))
