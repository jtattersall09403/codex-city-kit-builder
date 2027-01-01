"""Everything that grows from earth in a kit: said once as a row of `plants`, never modelled. The game's own plant is put
there by the intake. What climbs a wall or hangs over one is made, by lite/climber.py.

    python kits/core/lite/plants.py check cities/<city>/draft      every plant of an export, outside and in its rooms

A row of draft/plants.json (outside: world units) or of `plants` in a room's record (inside: metres):
  id       the same on every rebuild
  kind     a word of KINDS
  at       the soil it stands in: the middle of the pot's earth, the bed, the ground
  tall     metres from that soil to its top
  wide     metres across that it may fill, where a wall, a walk or a door is near. It is never laid wider
  turn     which way it faces, in radians, where that matters
  fixture  the pot, trough or bed that holds it, by its key in bases.json, or `built in`; a plant in open ground has none
           `joint` for a joint of the paving that is planted on purpose, with `why`

A plant's foot is never on paving or a floor. The intake reads what is under each foot from the real triangles and refuses one that is.

draw(bpy, plants) puts a stand-in in a picture, never exported: it shows where and how big, not how it will look."""
import json
import math
import re
import sys
from pathlib import Path

import numpy as np

UNITS = 70.
# least, most: the height it is asked at; spread: its breadth over its height; pot: whether one of its plants stands in a pot.
# From the plants the game will use, measured from their own triangles on 23 December 2026 (skyrim-argonia, tools/places/kit_plants.py).
KINDS = {
    'fern': dict(least=.45, most=1.3, spread=2.1, pot=True, say='a sword fern: a pot by a door, the foot of a damp wall'),
    'leafy': dict(least=.65, most=2.2, spread=1.3, pot=True, say='broad leaves from the ground, or stiff sword leaves'),
    'shrub': dict(least=.65, most=2.2, spread=.9, pot=True, say='a leafy bush'),
    'flowering': dict(least=.65, most=3.4, spread=1.42, pot=True, say='a bush in flower; under 1.6 m a red bromeliad'),
    'palm': dict(least=1., most=2.6, spread=.9, pot=True, say='a young palm or a tall clump of palm leaves'),
    'banana': dict(least=4.2, most=10., spread=.5, pot=False, say='a banana'),
    'slim': dict(least=3.6, most=11., spread=.47, pot=False, say='the narrowest garden tree, for where a cypress would stand'),
    'tree': dict(least=3.6, most=13., spread=.65, pot=False, say='a round-headed garden tree with a real trunk'),
    'tallpalm': dict(least=6., most=19., spread=.75, pot=False, say='a full palm'),
    # what stands in water or in a flooded bed. Heights from kits/core/furnish/measures.jsonl (saltrice, reed small and medium, lily pads), 30 December 2026
    'rice': dict(least=.35, most=1.1, spread=.6, pot=False, say='a tuft of saltrice in a flooded or a floating bed: one row a tuft'),
    'reed': dict(least=.7, most=3.1, spread=.55, pot=False, say='a stand of lake reed: `at` is the bed it grows from, under the water or at its edge'),
    'lily': dict(least=.1, most=.6, spread=5., pot=False, say='lily pads that lie on the water: `at` is the water'),
}
POT = re.compile(r'(plant|flower)_?-?(pot|tub|bed|box|trough)|planter|jardini', re.I)
GROWN = re.compile(r'\b(shrub|bush|fern|palm|tree|cypress|banana|reed|hist|frond|sapling)s?\b|\b(bloom|ivy|creeper|vine)s?( (hang|climb))?$', re.I)
MADE_FOR = re.compile(r'\bmats?\b|ring|grate|guard|pot|tub|planter|stand|bed|stump|bark|carv|mosaic|frieze|relief|empty|wall|spill|climber|hall|house|sheaves|sheaf|trunk|pool', re.I)     # a thing about a plant, a building named for one, cut reed, a trunk as thick as a house that a deck, a stair or a room is built on (no plant of the game's is over 19 m, and none is cut for a door), the pool a Hist stands in, or a climber on its wall: no plant of the kit's own


def words(key): return ' '.join(re.findall('[A-Z]?[a-z]+|[A-Z]+(?![a-z])', key))


def pot(key): return bool(POT.search(key)) and not re.search('empty', key, re.I)


def grown(key):
    """Whether a model of this name is a plant the kit has modelled."""
    w = words(key); return bool(GROWN.search(w)) and not MADE_FOR.search(w)


def faults(plants, models=(), unit=1.):
    """What is wrong with one space's plants, a sentence each. models: [(key, where, reach)] of its placed models, in the unit of `at`."""
    out, ids = [], [p.get('id') for p in plants]
    out += [f'{i}: two plants have this id' for i in sorted({str(i) for i in ids if ids.count(i) > 1})]
    for p in plants:
        i = p.get('id') or f"a {p.get('kind')} at {p.get('at')}"; k = KINDS.get(p.get('kind'))
        if not p.get('id'): out.append(f'{i}: has no id')
        if k is None: out.append(f"{i}: kind `{p.get('kind')}` is not one of {', '.join(KINDS)}"); continue
        if not (isinstance(p.get('at'), list) and len(p['at']) == 3 and np.isfinite(p['at']).all()): out.append(f'{i}: `at` is not a place'); continue
        if not p.get('tall'): out.append(f'{i}: does not say how tall it is'); continue
        if not k['least'] <= p['tall'] <= k['most']:
            fit = [n for n, q in KINDS.items() if q['least'] <= p['tall'] <= q['most'] and (q['pot'] or not p.get('fixture'))]
            out.append(f"{i}: {p['tall']} m tall; a {p['kind']} is {k['least']} to {k['most']}"+(f" (this height suits {', '.join(fit)})" if fit else ''))
        elif p.get('wide') and p['wide'] < k['spread']*p['tall']*.6: out.append(f"{i}: a {p['kind']} {p['tall']} m tall spreads about {k['spread']*p['tall']:.1f} m and has {p['wide']}: lower it, or choose a narrower kind")
        if p.get('fixture') == 'joint' and not p.get('why'): out.append(f'{i}: planted in a joint of the paving, and does not say `why`')
        if p.get('fixture') not in (None, '', 'joint') and not k['pot']: out.append(f"{i}: a {p['kind']} does not stand in a pot")
    for key, at, reach in models:
        if pot(key) and not any(math.dist(p['at'][:2], at[:2]) <= reach+.1*unit and abs(p['at'][2]-at[2]) < 2.5*unit for p in plants if p.get('at')): out.append(f'{key} at {[round(float(v), 1) for v in at]}: a pot with no plant in it (name it empty if it is)')
    seen = {}
    for key, *_ in models:
        if grown(key): seen[key] = seen.get(key, 0)+1
    return out+[f'{key}: {n} placed of a plant the kit modelled: write each as a row, and take the model out' for key, n in seen.items()]


def unfounded(plants, T, give=.12):
    """The rows with nothing under their foot: [(id, how far down the first thing is, None where there is nothing)]. T [n,3,3]: every drawn triangle of the space, its ground too, in the
    unit of `at`; give: how far a foot may stand over what bears it, in the same unit."""
    try: from .walked import _drop, _scene
    except ImportError: from walked import _drop, _scene
    P = np.array([p['at'] for p in plants], float).reshape(-1, 3); d = _drop(_scene(np.asarray(T)), P+[0, 0, give], 1e6)[0]-give
    return [(p.get('id'), float(h) if np.isfinite(h) else None) for p, h in zip(plants, d) if h > give]


def roofed(T, least=.004):
    """roofed(T)(x, y, z, clear=.12): whether anything built lies over a spot of ground, so that no reed comes up through a deck, a boat or a stair. T [n,3,3]: what is built, without
    the ground and its plants, in metres. Ask it of each root before the row is written."""
    try: from .walked import _scene
    except ImportError: from walked import _scene
    T = np.asarray(T, float); S = _scene(T[np.linalg.norm(np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]), axis=1)/2 > least]); a = np.arange(8)*math.pi/4; R = np.vstack(([0, 0], .3*np.column_stack((np.cos(a), np.sin(a)))))
    return lambda x, y, z, clear=.12: bool((S.run(np.column_stack((R+[x, y], np.full(len(R), z+clear))).astype('f4'), np.tile(np.array([0, 0, 1], 'f4'), (len(R), 1))) >= 0).any())


def _json(p, empty=()): return json.loads(p.read_text()) if p.exists() else empty


def export(draft):
    """[(space, faults)] of a city's draft folder, the outside first."""
    draft = Path(draft); out = []; lines = lambda q: [json.loads(x) for x in q.read_text().splitlines() if x.strip()] if q.exists() else []
    reach = {k: max(abs(b['obnd'][i]) for i in (0, 1, 3, 4)) for q in (draft/'bases.json', draft/'rooms/bases.json') for k, b in _json(q, {}).items() if b.get('obnd')}
    asked = {k for q in (draft/'bases.json', draft/'rooms/bases.json') for k, b in _json(q, {}).items() if b.get('standIn')}       # a name and a spot for the game's own Hist: no model
    rows = [r for q in (draft/'refs.jsonl', draft/'planting.jsonl', *sorted((draft/'refs').glob('*.jsonl'))) for r in lines(q)]
    if rows or (draft/'plants.json').exists():
        key = lambda r: r.get('key') or str(r.get('base', '')).split(':')[-1]
        out.append(('outside', faults(_json(draft/'plants.json'), [(key(r), r['pos'], reach.get(key(r), 70)*r.get('scale', 1)) for r in rows if key(r) not in asked], UNITS)))
    put = {}
    for r in lines(draft/'rooms/placements.jsonl'): put.setdefault(r['section'], []).append(r)
    for q in sorted([*(draft/'rooms').glob('*/room.json'), *(draft.parent/'rooms').glob('*.json')]):
        r = json.loads(q.read_text())
        if not isinstance(r, dict) or 'arrival' not in r: continue
        name = q.parent.name if q.name == 'room.json' else q.stem
        out.append((name, faults(r.get('plants', []), [(p['mesh'], [v/UNITS for v in p['position']], reach.get(p['mesh'], 70)/UNITS) for p in r.get('refs') or put.get(name, []) if 'mesh' in p])))
    return out


# ---- a stand-in for a picture. Never exported, never in a mesh of the kit

def stand_in(p, unit=1., seed=5):
    """Triangles of a stand-in in metres, (green, brown): arched leaves for what grows from the ground, a trunk and a head of leaf for a tree."""
    k = KINDS[p['kind']]; at = np.array(p['at'], float)/unit; H = p['tall']; R = min(p.get('wide') or 99, k['spread']*H)/2; r = np.random.default_rng(seed+int(abs(at[:2]).sum()*10)); G, B = [], []
    def leaf(c, d, L, w, rise, fall):       # a leaf along d, rising then falling over
        t = np.linspace(0, 1, 5); s = np.array([-d[1], d[0], 0]); P = c+np.outer(t*L, d)+np.outer(rise*t-fall*t**2, (0, 0, 1)); W = (w*np.sin(np.pi*np.clip(t*.9+.1, 0, 1)))[:, None]*s
        for i in range(4): a, b, e, f = P[i]-W[i], P[i]+W[i], P[i+1]+W[i+1], P[i+1]-W[i+1]; G.extend([(a, b, e), (a, e, f)])
    way = lambda a: np.array([math.cos(a), math.sin(a), 0])
    if p['kind'] in ('rice', 'reed'):
        for i in range(16 if p['kind'] == 'rice' else 40):
            a = r.uniform(0, 6.28); leaf(at+way(a)*R*r.uniform(0, .5), way(a+r.normal(0, .5)), R*r.uniform(.3, .9), max(.006, H*.0042), H*r.uniform(1., 1.5), H*r.uniform(.15, .55))
    elif p['kind'] == 'lily':
        for i in range(7):
            c, q = at+way(r.uniform(0, 6.28))*R*r.uniform(0, .8)+[0, 0, .015*(i+1)/7+.01], r.uniform(.14, .30); a0 = r.uniform(0, 6.28); G.extend([(c, c+way(a0+j*.72)*q, c+way(a0+(j+1)*.72)*q) for j in range(8)])
        for i in range(6): leaf(at, way(i*1.05), R*.10, R*.03, H*1.3, H*.35)          # its flower
    elif p['kind'] in ('fern', 'leafy', 'palm', 'shrub', 'flowering'):
        n = dict(fern=16, leafy=18, palm=14).get(p['kind'], 60)
        for i in range(n):
            q = r.uniform(.3, 1); up = H*(1.12-.5*q) if n < 60 else 0
            if n < 60: leaf(at, way(i*2.4+r.normal(0, .2)), R*q, R*(.10 if p['kind'] != 'leafy' else .17), up*1.5, up*.75)
            else: a, z = r.uniform(0, 6.28), r.uniform(.15, .92); leaf(at+[0, 0, H*z]+way(a)*R*.5*math.sin(math.pi*z)*q, way(a), R*.45, R*.12, H*.12, H*.10)
    else:
        top = H*(.62 if p['kind'] == 'tree' else .4 if p['kind'] == 'slim' else .82); w = H*.022
        for i in range(6): a, b = way(i*math.tau/6)*w, way((i+1)*math.tau/6)*w; c = at+[0, 0, top]; B.extend([(at+a*1.6, at+b*1.6, c+b), (at+a*1.6, c+b, c+a)])
        if p['kind'] in ('banana', 'tallpalm'):
            for i in range(16): q = r.uniform(-.2, 1); leaf(at+[0, 0, top], way(i*2.4), R, R*.10, H*.22*q+H*.05, H*.20)
        else:
            for i in range(420): v = r.normal(size=3); v /= np.linalg.norm(v); v *= r.uniform(.55, 1)**.5; c = at+[v[0]*R, v[1]*R, top+(H-top)*(.45+.52*v[2])]; leaf(c, way(r.uniform(0, 6.28)), H*.055, H*.018, H*.02, H*.03)
    return np.array(G, float).reshape(-1, 3, 3), np.array(B, float).reshape(-1, 3, 3)


def draw(bpy, plants, unit=1., scene=None, seed=5):
    """Stand-ins for a preview, in the open Blender scene. unit: 70 for draft/plants.json. Returns the objects made."""
    S = scene or bpy.context.scene; made = []; mats = bpy.data.materials
    for name, colour, part in (('preview-leaf', (.055, .10, .022), 0), ('preview-trunk', (.10, .07, .045), 1)):
        T = [t for t in (stand_in(p, unit, seed)[part] for p in plants) if len(t)]
        if not T: continue
        m = mats.get(name) or mats.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*colour, 1); b.inputs['Roughness'].default_value = .6
        V = np.concatenate(T).reshape(-1, 3); me = bpy.data.meshes.new(name); me.from_pydata(V.tolist(), [], np.arange(len(V)).reshape(-1, 3).tolist()); me.materials.append(m); me.update(); o = bpy.data.objects.new(name, me); S.collection.objects.link(o); made.append(o)
    return made


if __name__ == '__main__':
    if len(sys.argv) != 3 or sys.argv[1] != 'check': raise SystemExit(__doc__)
    seen = export(sys.argv[2]); n = sum(len(b) for _, b in seen)
    for space, bad in seen:
        for b in bad[:8]: print(f'{space}: {b}')
        if len(bad) > 8: print(f'{space}: and {len(bad)-8} more')
    print(f'{len(seen)} spaces, {n} faults of plants'); raise SystemExit(bool(n))
