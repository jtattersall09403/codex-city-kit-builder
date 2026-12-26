"""What a place costs the game to draw, counted as the game loads it, while you model. No picture, no game: numbers from the meshes.

    from lite import cost
    print(cost.report(cost.scene(pieces, refs, lights, eyes)))  # in memory, before any export: seconds
    python kits/core/lite/cost.py highwater                      # the last export of cities/highwater/draft
    python kits/core/lite/cost.py highwater ARGHigLeaf1 ...      # only these models against the limits for one model

pieces  {key: Mesh, or its row of cost.json}. refs: (key, (x, y, z), turn, scale), lights: (x, y, z), eyes: (x, y, z), in game units.

Two counts. `view` is the heaviest single look: from each eye (a door's step, a spot in the streets), every way round, all whose
bounding ball meets the picture, walls in between or not. `square` is all that stands in the heaviest five by five squares of
ground (SQUARE units a side), which is what the game has loaded at full detail at once. Our side joins what stands in one block of
BLOCK units and wears one sheet into one draw: `draws` is counted after that, `loose` before.

Every limit in LIMITS was measured on Skyrim's own files or in the game: docs/cost.md says which. `nif.write` stops before it writes
a model over the limit of its kind (`before_export`), and writes cost.json beside the export's bases.json by itself, so an export is
always counted as it was made. `tools/export.py push` sends no place over its view (`faults`). A model's kind is `kind` in its row to
nif.write, one of KINDS; `big=True` is a building; one with neither is a piece of a kit. LIMITS['places'] are the three cities made
before the view's limit was Skyrim's own: each figure is what stands there today, it only falls, and no place is added.
"""
import json, sys
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np

SQUARE = 4096.; BLOCK = 2800.; U = 70.
LIMITS = json.loads((Path(__file__).parent/'limits.json').read_text())
KINDS = dict(model='built', building='built', room='built', hall='built', rock='built', furniture='ware', ware='ware', plant='plant', tree='plant')
SAID = dict(built='triangles of buildings and ground', ware='triangles of furniture and wares', plant='triangles of plants')


def kind(q):
    """The kind of a model: of its row to nif.write, or of its row in cost.json."""
    k = q.get('kind') or ('building' if q.get('big') else 'model')
    if k not in KINDS: raise ValueError(f"{q.get('name') or q.get('path')}: no kind {k!r}, one of {', '.join(KINDS)}")
    return k


def size(m):
    """(triangles, sheets, middle, radius) of a Mesh or of a cost.json row; middle and radius in game units."""
    if isinstance(m, dict): return m['triangles'], m['sheets'], m['middle'], m['radius']
    lo, hi = (np.asarray(v, float)*U for v in m.bounds()); return m.count, list(m.parts), ((lo+hi)/2).tolist(), float(np.linalg.norm(hi-lo)/2)


def looks(e, C, R):
    """For each of twelve ways round from e, which balls meet the picture (85 by 54 degrees)."""
    a, b, d, u = np.radians(42.5), np.radians(27.2), C-e, np.array([0, 0, 1.])
    for h in np.radians(np.arange(0, 360, 30)):
        f, r = np.array([np.sin(h), np.cos(h), 0]), np.array([np.cos(h), -np.sin(h), 0]); yield int(round(np.degrees(h))), np.all([d@n > -R for n in (f*np.sin(a)+r*np.cos(a), f*np.sin(a)-r*np.cos(a), f*np.sin(b)+u*np.cos(b), f*np.sin(b)-u*np.cos(b))], axis=0)


def scene(pieces, refs, lights=(), eyes=()):
    """The place's cost in its heaviest view and its heaviest squares, and the models that make the view."""
    S = {k: size(m) for k, m in pieces.items()}; lost = Counter(r[0] for r in refs if r[0] not in S); R = [r for r in refs if r[0] in S]
    if not R: return dict(view=None, square=None, unknown=dict(lost), models={}, lamp_gap=None)
    t = np.array([r[2] for r in R], float); g = np.array([r[3] for r in R], float); m = np.array([S[r[0]][2] for r in R])*g[:, None]; P = np.array([r[1] for r in R], float)
    C = P+np.column_stack((m[:, 0]*np.cos(t)-m[:, 1]*np.sin(t), m[:, 0]*np.sin(t)+m[:, 1]*np.cos(t), m[:, 2])); B = np.array([S[r[0]][3] for r in R])*g; T = np.array([S[r[0]][0] for r in R])
    sort = np.array([KINDS[kind(pieces[r[0]])] if isinstance(pieces[r[0]], dict) else 'built' for r in R])
    names = {s: i for i, s in enumerate(sorted({s for k, _, _, _ in R for s in S[k][1]}))}; rows, blk = [], np.floor(P[:, :2]/BLOCK).astype(int)
    for i, r in enumerate(R): rows += [(i, blk[i, 0], blk[i, 1], names[s]) for s in S[r[0]][1]]
    rows = np.array(rows); _, joined = np.unique(rows[:, 1:], axis=0, return_inverse=True); joined = joined.ravel(); L = np.array(lights, float).reshape(-1, 3); sq, lq = np.floor(P[:, :2]/SQUARE), np.floor(L[:, :2]/SQUARE)
    def count(k, lit):
        q = k[rows[:, 0]]; return dict(triangles=int(T[k].sum()), draws=len(np.unique(joined[q])), loose=int(q.sum()), sheets=len(np.unique(rows[q, 3])), **{w: int(T[k & (sort == w)].sum()) for w in SAID}, lights=int(lit.sum()), placed=int(k.sum()))
    best = None; stand = [*np.array(eyes, float).reshape(-1, 3), *(C[::max(1, len(C)//80)]*[1, 1, 0]+np.column_stack((np.zeros((len(C), 2)), P[:, 2]))[::max(1, len(C)//80)])]
    for e in stand:
        e = e+[0, 0, 120]; ball = np.vstack((C, L)); near = (np.abs(np.vstack((sq, lq))-np.floor(e[:2]/SQUARE)) <= 2).all(1)
        for h, k in looks(e, ball, np.concatenate((B, np.full(len(L), 512.)))):
            k &= near; n = count(k[:len(C)], k[len(C):]); w = n['triangles']/LIMITS['view']['triangles']+n['draws']/LIMITS['view']['draws']
            if best is None or w > best[0]: best = (w, dict(n, eye=e.round().tolist(), way=h), k[:len(C)])
    full = max((count((np.abs(sq-c) <= 2).all(1), (np.abs(lq-c) <= 2).all(1)) | dict(at=c.astype(int).tolist()) for c in np.unique(sq, axis=0)), key=lambda n: n['triangles'])
    by, one = Counter(), Counter(R[i][0] for i in np.flatnonzero(best[2])); by.update({k: n*S[k][0] for k, n in one.items()})
    gap = min((float(np.linalg.norm(a-b)) for i, a in enumerate(L) for b in L[:i]), default=None)
    return dict(view=best[1], square=full, lamp_gap=gap and round(gap/U, 1), models={k: (n, one[k], S[k][0]) for k, n in by.most_common()}, unknown=dict(lost))


def over(c, limits=None):
    """What stands over the limits of a whole place, as plain sentences; empty when it is inside them."""
    out = []
    for w, said in (('view', 'the heaviest view'), ('square', 'the heaviest 25 squares')):
        L = LIMITS.get(w, {}) | (limits or {}).get(w, {}); out += [f"{c[w][q]:,} {SAID.get(q, q)} in {said}, limit {n:,}" for q, n in L.items() if c[w] and c[w][q] > n]
    if out and c['view']: out.append(f"{len(c['models'])} models stand in that view: {LIMITS['view']['triangles']//len(c['models']):,} triangles each, evenly shared")
    if out: out.append('most of the view: '+', '.join(f'{k} {n:,} ({m} x {t:,})' for k, (n, m, t) in list(c['models'].items())[:8]))
    if c['lamp_gap'] is not None and c['lamp_gap'] < LIMITS['lamp_gap']: out.append(f"two lamps stand {c['lamp_gap']} m apart, nearest allowed {LIMITS['lamp_gap']} m")
    return out


def models(pieces, only=None, big=()):
    """Models over the limit for one of their kind. `big` lists the place's few landmarks and whole buildings."""
    out = []
    for k, m in pieces.items():
        if only and k not in only: continue
        t, s = size(m)[:2]; w = kind(m) if isinstance(m, dict) and m.get('kind') else 'building' if k in big else 'model'; L = LIMITS[w]
        if t > L['triangles']: out.append(f"{k}: {t:,} triangles, limit of a {w} {L['triangles']:,}")
        if len(s) > L['sheets']: out.append(f"{k}: {len(s)} sheets, limit of a {w} {L['sheets']}")
    return out


def report(c, limits=None):
    b = over(c, limits); say = lambda n: f"{n['triangles']:,} triangles, {n['draws']:,} draws once joined ({n['loose']:,} before), {n['sheets']} sheets, {n['lights']} lights, {n['placed']:,} things"
    v = c['view'] and [f"heaviest view, from {c['view']['eye']} facing {c['view']['way']}: {say(c['view'])}", f"heaviest 25 squares, round {c['square']['at']}: {say(c['square'])}"] or ['nothing placed']
    return '\n'.join([*v, *(['OVER: '+x for x in b] or ['inside the limits'])]+([f"not counted, no model known: {sum(c['unknown'].values())} things"] if c['unknown'] else []))


def export(draft):
    """The last export of a place: (pieces, refs, lights, eyes, big models), read from its draft folder."""
    d = Path(draft); P = json.loads((d/'cost.json').read_text()); F = [d/'refs.jsonl'] if (d/'refs.jsonl').exists() else sorted((d/'refs').glob('*.jsonl'))
    R = [json.loads(x) for f in F for x in f.read_text().splitlines() if x.strip()]; key = lambda r: (r.get('key') or r['base']).split(':')[-1]
    R = [(key(r), r['pos'], r['turn'] if 'turn' in r else -r['rot'][2], r.get('scale', 1)) for r in R]
    f = d/'fires.json'; f = json.loads(f.read_text()) if f.exists() else []; e = d/'interactions.json'; e = json.loads(e.read_text()) if e.exists() else []
    e = e if isinstance(e, list) else [v for v in e.values() if isinstance(v, dict)]
    return P, R, [q['at'] for q in f if q.get('light')], [q[k] for q in e for k in ('pos', 'at', 'position') if len(q.get(k) or ()) == 3], {k for k, r in P.items() if r.get('big')}


def ball(parts):
    V = [np.asarray(p[0], float).reshape(-1, 3) for p in parts.values()]; lo, hi = np.min([v.min(0) for v in V], 0)*U, np.max([v.max(0) for v in V], 0)*U
    return dict(middle=((lo+hi)/2).round(1).tolist(), radius=round(float(np.linalg.norm(hi-lo)/2), 1))


def before_export(rows, looks):
    """Called by nif.write before it writes anything: a model over the limit of its kind stops the export, said by its name. Far models pass."""
    bad = []
    for q in rows:
        if q.get('far'): continue
        k = q.get('name') or Path(q['path']).stem; t = sum(np.asarray(p[0]).size//9 for p in q['parts'].values()); s = {looks.get(m, {}).get('sheet', m) for m in q['parts']}; w = kind(q)
        bad += models({k: dict(triangles=t, sheets=sorted(s), middle=[0, 0, 0], radius=0, kind=w)})
    if bad: raise SystemExit('Over the cost of its kind, nothing is written (docs/cost.md):\n'+'\n'.join(bad)+"\nMake it lighter by the methods of docs/cost.md. A whole building, a room's shell or a hall says so in its row: kind='building', 'room', 'hall'.")


def note(models, counts, looks):
    """Called by nif.write: the cost of each model it wrote, merged into cost.json beside bases.json."""
    F = defaultdict(dict)
    for q in models:
        p = Path(q['path'])
        if q.get('far') or 'Data' not in p.parts: continue
        F[Path(*p.parts[:p.parts.index('Data')])/'cost.json'][p.stem] = dict(triangles=counts[p.stem]['triangles'], sheets=sorted({looks.get(m, {}).get('sheet', m) for m in q['parts']}), **ball(q['parts']), **({'big': True} if q.get('big') else {}), **({'kind': q['kind']} if q.get('kind') else {}))
    for f, new in F.items():
        old = json.loads(f.read_text()) if f.exists() else {}; old.update(new); f.write_text(json.dumps(dict(sorted(old.items())), indent=0)+'\n')


def faults(place, draft):
    """Every limit the last export of a place breaks: its models, then the whole."""
    P, R, L, E, big = export(draft); used = {r[0] for r in R}
    return models({k: v for k, v in P.items() if k in used}, None, big)+over(scene(P, R, L, E), LIMITS['places'].get(place))


def main(a):
    P, R, L, E, big = export(Path(__file__).resolve().parents[3]/'cities'/a[0]/'draft'); bad = models(P, set(a[1:]) or {r[0] for r in R}, big); print('\n'.join('OVER: '+b for b in bad))
    if a[1:]: return bool(bad)
    c = scene(P, R, L, E); own = LIMITS['places'].get(a[0]); print(report(c, own)); return bool(bad or over(c, own))


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
