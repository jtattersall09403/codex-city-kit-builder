"""Every fire a kit has: said once as a row of `fires`, never modelled. The game's own flame is put there by the intake.

    python kits/core/lite/fire.py check cities/<city>/draft      every fire of an export, outside and in its rooms

A row of draft/fires.json (outside: world units) or of `fires` in a room's record (inside: metres):
  id       the same on every rebuild
  kind     a word of KINDS
  at       the middle of the bed the fire lies on: the bowl's floor, the hearth's stone, a candle's wick
  width    metres across that bed, inside its rim. Not for a candle, a lantern, a torch, smoke or one that is shut
  light    true, or false with `why` (six lights already reach the spot, a store by day)
  colour   optional lantern glass tint, RGB in [0, 1], applied before conversion to linear light
  light_at where the light stands, when not straight over the flame: before the mouth of a recess
  shadow   true for the few that cast shadows (four at most to a spot)
  out      a torch only: [x, y], the way it stands out from its wall
  own_logs true where the kit has modelled logs on the bed; else the game's flame brings its own
  fixture  the model that holds it, by its key in bases.json, or `built in` where it is part of a bigger model

`light` says it all: the fire's light is written nowhere else. lights(fires) gives those lights for a kit's own count and
its previews; draw(bpy, fires) puts a flame in a picture. Neither is exported."""
import json
import math
import re
import sys
from pathlib import Path

import numpy as np

UNITS = 70.
# bed: metres across the coals of Skyrim's own flame at its full size; least, most: the width of bed it is used on (nine in
# ten of Skyrim's placings, 2,524 of them); high: metres from bed to tip at full size; up: its light above the bed; reach,
# colour: that light's. Measured in Skyrim.esm on 23 December 2026 (skyrim-argonia, tools/places/kit_fires.py).
KINDS = {
    'hearth': dict(bed=1.37, least=.85, most=2.35, high=.96, up=.66, reach=7.3, colour=(.68, .40, .20), say='a fireplace, an open hearth, a camp fire'),
    'brazier': dict(bed=1.09, least=.58, most=1.58, high=.94, up=.79, reach=3.7, colour=(.77, .61, .44), say='a fire bowl or basket on a foot or a chain'),
    'cook': dict(bed=1.09, least=.55, most=1.78, high=.39, up=.60, reach=3.7, colour=(.77, .61, .44), say='a low fire: under a pot, in an oven, a stove or a small bowl'),
    'forge': dict(bed=1.09, least=.58, most=1.58, high=.94, up=.90, reach=7.3, colour=(.89, .55, .25), say="a smith's fire bed"),
    'coals': dict(bed=1.09, least=.55, most=1.87, high=.14, up=.60, reach=3.7, colour=(.77, .61, .44), say='glowing coals with no flame: a kiln, a smelter, a banked fire'),
    'candle': dict(high=.23, up=.15, reach=3.7, colour=(.89, .81, .59), say='a candle, a wick in an oil bowl'),
    'lantern': dict(high=0., up=0., reach=3.7, colour=(.89, .81, .59), say='a lamp whose flame is hidden by glass, horn, paper or reed: its panes glow by their _g sheet'),
    'torch': dict(high=.6, up=.1, reach=3.7, colour=(.77, .61, .44), say="a torch in a wall ring: Skyrim's whole iron torch is put there, so model nothing"),
    'shut': dict(high=0., say='an oven or a stove whose fire nobody can see into. Nothing is put there, and it has no light'),
    'smoke': dict(high=0., say='the head of a chimney or a smoke hole. No light'),
}
OUTDOORS = dict(hearth=7.3, lantern=7.3)       # these reach further out of doors: Skyrim's camp fire and street lamp
FIXTURE = re.compile(r'hearth|oven|stove|fire_?(pit|bowl|place|basket)|brazier|forge|furnace|kiln|smelter|lantern|lamp|candle|sconce|torch', re.I)
COLD = {'cold', 'unlit', 'dead', 'off', 'hood', 'screen', 'tongs', 'shelf'}     # a word of a model's name that says no fire burns in it
FLAMES = re.compile(r'fire|flame|lamp|lantern|brazier|candle|torch|hearth|forge|ember|coal', re.I)      # a light of this kind is a fire's


def holds(key):
    """Whether a model of this name is made to hold a fire."""
    return bool(FIXTURE.search(key)) and not COLD & {w.lower() for w in re.findall('[A-Z]?[a-z]+', key)}


def flame(f):
    """The flame a fire is laid with: a hearth with the kit's own logs takes the one that brings none."""
    return KINDS['brazier' if f['kind'] == 'hearth' and f.get('own_logs') else f['kind']]


def high(f):
    """Metres from the bed to the tip of the flame: keep cloth, thatch and wood above that."""
    k = flame(f); return k['high']*(f['width']/k['bed'] if 'bed' in k else 1.)


def size(f):
    """How large the game's flame is laid, 1 its full size."""
    k = flame(f); return f['width']/k['bed'] if 'bed' in k else 1.


def lights(fires, unit=1., outside=False):
    """The lights of these fires, in metres, for a kit's own six-to-a-spot count and its previews; colour as
    a renderer takes it. unit: 70 for draft/fires.json."""
    out = []
    for f in fires:
        k = KINDS[f['kind']]
        if f.get('light') and 'reach' in k:
            at = np.array(f['light_at'], float)/unit if f.get('light_at') else np.array(f['at'], float)/unit+[0, 0, k['up']*max(size(f), .3)]
            colour = f.get('colour', k['colour']) if f['kind'] == 'lantern' else k['colour']
            out.append(dict(fire=f['id'], kind=f['kind'], at=at.round(3).tolist(), radius=OUTDOORS.get(f['kind'], k['reach']) if outside else k['reach'], colour=[round((c/max(colour))**2.2, 3) for c in colour], shadow=bool(f.get('shadow'))))
    return out


def faults(fires, models=(), other=(), unit=1.):
    """What is wrong with one space's fires, a sentence each. models: [(key, where, reach)] of its placed models, in the
    unit of `at`; reach is how far it goes sideways from its origin (one over 2.2 m is a building with a fire's name). other: the space's own light rows."""
    out, ids = [], [f.get('id') for f in fires]
    out += [f'{i}: two fires have this id' for i in sorted({str(i) for i in ids if ids.count(i) > 1})]
    for f in fires:
        i = f.get('id') or f"a {f.get('kind')} at {f.get('at')}"; k = KINDS.get(f.get('kind'))
        if not f.get('id'): out.append(f'{i}: has no id')
        if k is None: out.append(f"{i}: kind `{f.get('kind')}` is not one of {', '.join(KINDS)}"); continue
        if not (isinstance(f.get('at'), list) and len(f['at']) == 3 and np.isfinite(f['at']).all()): out.append(f'{i}: `at` is not a place'); continue
        if 'bed' in k:
            w = f.get('width'); k = flame(f)
            if not w: out.append(f'{i}: a {f["kind"]} says how wide its bed is')
            elif not k['least'] <= w <= k['most']:
                fit = [n for n, q in KINDS.items() if 'bed' in q and q['least'] <= w <= q['most']]
                out.append(f"{i}: a bed {w} m wide; a {f['kind']} is {k['least']} to {k['most']}"+(f" (this width suits {', '.join(fit)})" if fit else ''))
        if f['kind'] == 'torch' and not f.get('out'): out.append(f'{i}: a torch says which way is out from its wall')
        if f['kind'] == 'lantern' and 'colour' in f:
            rgb = f['colour']
            if not (isinstance(rgb, (list, tuple)) and len(rgb) == 3 and all(isinstance(c, (int, float)) and 0 <= c <= 1 for c in rgb) and max(rgb) > 0):
                out.append(f"{i}: a lantern needs three glass colour channels in 0 to 1, at least one lit")
        if 'reach' in k:
            if f.get('light') not in (True, False): out.append(f'{i}: has no `light`')
            elif not f['light'] and not f.get('why'): out.append(f'{i}: gives no light and does not say why')
            if f.get('light_at') and math.dist(f['light_at'], f['at']) > 1.8*unit: out.append(f'{i}: its light stands {math.dist(f["light_at"], f["at"])/unit:.1f} m from it')
        if not f.get('fixture') and f['kind'] not in ('torch', 'smoke'): out.append(f'{i}: does not say what holds it')
    for key, at, reach in models:
        if holds(key) and reach <= 2.2*unit and not any(math.dist(f['at'][:2], at[:2]) <= reach+(.5 if f.get('fixture') == key else .1)*unit and abs(f['at'][2]-at[2]) < 4*unit for f in fires if f.get('at')):
            out.append(f'{key} at {[round(float(v), 1) for v in at]}: a fire fixture with no fire in it (name it cold if it is)')
    out += [f"a light of kind `{l.get('kind')}` at {l.get('at') or l.get('pos')}: write it as a fire, and its light with it" for l in other
            if FLAMES.search(str(l.get('kind') or l.get('key') or ''))]
    return out


def _json(p, empty=()): return json.loads(p.read_text()) if p.exists() else empty


def export(draft):
    """[(space, faults)] of a city's draft folder, the outside first."""
    draft = Path(draft); out = []
    reach = {k: max(abs(b['obnd'][i]) for i in (0, 1, 3, 4)) for q in (draft/'bases.json', draft/'rooms/bases.json') for k, b in _json(q, {}).items() if b.get('obnd')}
    rows = [json.loads(x) for q in (draft/'refs.jsonl', *sorted((draft/'refs').glob('*.jsonl'))) if q.exists() for x in q.read_text().splitlines() if x.strip()]
    if rows or (draft/'fires.json').exists():
        key = lambda r: r.get('key') or r['base'].split(':')[-1]
        out.append(('outside', faults(_json(draft/'fires.json'), [(key(r), r['pos'], reach.get(key(r), 70)*r.get('scale', 1)) for r in rows], [*_json(draft/'lights.json'), *_json(draft/'lamps.json')], UNITS)))
    put = {}
    for q in (draft/'rooms/placements.jsonl',):
        for x in q.read_text().splitlines() if q.exists() else (): r = json.loads(x); put.setdefault(r['section'], []).append(r)
    for q in sorted([*(draft/'rooms').glob('*/room.json'), *(draft.parent/'rooms').glob('*.json')]):
        r = json.loads(q.read_text())
        if not isinstance(r, dict) or 'arrival' not in r: continue
        name = q.parent.name if q.name == 'room.json' else q.stem
        models = [(p['mesh'], [v/UNITS for v in p['position']], reach.get(p['mesh'], 70)/UNITS) for p in r.get('refs') or put.get(name, []) if 'mesh' in p]
        out.append((name, faults(r.get('fires', []), models, r.get('lights', []))))
    return out


# ---- a flame in a picture. Never exported, never in a mesh of the kit

def _tongue(seed, lick=1., n=(192, 384)):
    """One flame as light on black: orange at its edge, yellow within, broken into licks toward its tip."""
    r = np.random.default_rng(seed); w, h = n; x = np.linspace(-1, 1, w)[None]; y = np.linspace(0, 1, h)[:, None]
    def wave(rows, amp, dim):       # smooth noise, stretched along the flame
        g = r.normal(size=rows); fy = np.linspace(0, rows[0]-1.001, h); fx = np.linspace(0, rows[1]-1.001, w); iy, ix = fy.astype(int), fx.astype(int); s = lambda t: t*t*(3-2*t); ty, tx = s(fy-iy)[:, None], s(fx-ix)[None]
        return amp*((g[iy][:, ix]*(1-tx)+g[iy][:, ix+1]*tx)*(1-ty)+(g[iy+1][:, ix]*(1-tx)+g[iy+1][:, ix+1]*tx)*ty)
    q = x+wave((5, 3), .16*lick, 0)*y+wave((10, 5), .07*lick, 0)*y**.7
    body = .80*np.minimum(1, (y/.10+.35))*(1-y)**.62*(1+.20*np.sin(3*y+seed)); d = 1-np.abs(q)/np.maximum(body, 1e-3)
    heat = np.clip(d, 0, 1)**.8*np.clip(1.15-y*.75, 0, 1)+wave((9, 9), .13*lick, 0)*np.clip(y*2, 0, 1)
    heat = heat*np.clip(.72+wave((5, 24), .42, 0), .12, 1.3)                                    # the fibres a flame is drawn in
    heat = np.where(d > 0, heat, 0)*np.clip(y/.05, 0, 1)*np.clip((1-y)/.12, 0, 1); heat = np.clip((heat-.10)/.80, 0, 1)
    ramp = lambda c: np.interp(heat, [0, .25, .55, .85, 1], c)
    return np.stack([ramp([0, .42, 1., 1., 1.]), ramp([0, .05, .19, .42, .62]), ramp([0, .002, .008, .05, .16]), np.ones_like(heat)], -1).astype('f4')


def _coals(seed, n=384):
    """A bed of coals from above, drawn here: what the lumps look like, and the heat that shows between them. Two RGBA pictures."""
    r = np.random.default_rng(seed); y, x = np.mgrid[:n, :n]/n; P = np.stack(np.meshgrid(np.arange(27), np.arange(27)), -1).reshape(-1, 2)/26.+r.uniform(-.021, .021, (729, 2)); one = np.full((n, n), 9.); two = one.copy(); who = np.zeros((n, n), int)
    for i, (a, b) in enumerate(P):                 # the two lumps nearest to every point
        d = np.hypot(x-a, y-b); near = d < one; two = np.where(near, one, np.minimum(two, d)); who = np.where(near, i, who); one = np.where(near, d, one)
    gap = np.exp(-((two-one)/.005)**2); d = np.hypot(x-.5, y-.5)*2; hot = np.clip(1.15-d, 0, 1)**1.3; lump = r.uniform(.3, 1.5, 729)[who]*(1-.6*one/.03); glow = r.uniform(0, 1, 729)[who]**2.5; some = r.uniform(.1, 1.2, 729)[who]
    heat = hot*(1.6*gap*some+.55*glow*(1-gap)*np.clip(1.3-one/.03, 0, 1)); base = (.010+.022*np.clip(d-.45, 0, 1))*lump; k = np.ones((n, n))
    return np.stack([base, base*.93, base*.88, k], -1).astype('f4'), np.stack([1.5*heat, .30*heat**1.5, .03*heat**2, k], -1).astype('f4')


def draw(bpy, fires, unit=1., scene=None, seed=3, bright=1.25, lit=False):
    """Flames for a preview, in the open Blender scene: soft cards of light over glowing coals, with the logs the game's
    hearth flame brings. No bake, a few triangles a fire. unit: 70 for draft/fires.json. lit=True adds each fire's light
    too, for a viewer that does not take them from lights(). Returns the objects made."""
    S = scene or bpy.context.scene; r = np.random.default_rng(seed); made = []; mats = bpy.data.materials
    def light_only(name, image=None, colour=None, power=1.):
        m = mats.get(name)
        if m: return m
        m = mats.new(name); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear(); o = n.new('ShaderNodeOutputMaterial'); e = n.new('ShaderNodeEmission'); e.inputs[1].default_value = power
        if image is None: e.inputs[0].default_value = (*colour, 1); l.new(e.outputs[0], o.inputs[0]); return m
        h, w = image.shape[:2]; im = bpy.data.images.new(name, w, h, float_buffer=True); im.colorspace_settings.name = 'Linear Rec.709'; im.pixels.foreach_set(image.ravel()); im.pack()
        t = n.new('ShaderNodeTexImage'); t.image = im; t.extension = 'EXTEND'; a = n.new('ShaderNodeAddShader'); c = n.new('ShaderNodeBsdfTransparent'); l.new(t.outputs[0], e.inputs[0]); l.new(e.outputs[0], a.inputs[0]); l.new(c.outputs[0], a.inputs[1]); l.new(a.outputs[0], o.inputs[0]); return m
    def solid(name, colour):
        m = mats.get(name) or mats.new(name); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*colour, 1); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .9; return m
    def coals():
        m = mats.get('preview-coals')
        if m: return m
        m = solid('preview-coals', (.02, .018, .017)); n, l = m.node_tree.nodes, m.node_tree.links; p = n['Principled BSDF']; p.inputs['Emission Strength'].default_value = 1.
        for name, a, to in zip(('preview-coal-dark', 'preview-coal-heat'), _coals(seed), ('Base Color', 'Emission Color')):
            im = bpy.data.images.new(name, a.shape[1], a.shape[0], float_buffer=True); im.colorspace_settings.name = 'Linear Rec.709'; im.pixels.foreach_set(a.ravel()); im.pack(); t = n.new('ShaderNodeTexImage'); t.image = im; l.new(t.outputs[0], p.inputs[to])
        return m
    def mesh(name, V, F, uv, slots, which):
        me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); u = me.uv_layers.new(name='U'); u.data.foreach_set('uv', np.array(uv, 'f4').ravel())
        for m in slots: me.materials.append(m)
        me.polygons.foreach_set('material_index', which); me.update(); o = bpy.data.objects.new(name, me); S.collection.objects.link(o); o.visible_shadow = False; o.visible_diffuse = False; made.append(o); return o
    tongues = [light_only(f'preview-flame-{i}', _tongue(seed*10+i), power=bright) for i in range(5)]; wick = light_only('preview-wick', _tongue(seed, .15), power=bright*3)
    for f in fires:
        k = f['kind']; at = np.array(f['at'], float)/unit
        if k in ('lantern', 'smoke', 'shut'): continue
        V, F, UV, W = [], [], [], []
        def card(c, w, h, a, m):
            d = np.array([math.cos(a), math.sin(a), 0])*w/2; b = len(V); V.extend(map(tuple, (c-d, c+d, c+d+[0, 0, h], c-d+[0, 0, h]))); F.append((b, b+1, b+2, b+3)); UV.extend([(0, 0), (1, 0), (1, 1), (0, 1)]); W.append(m)
        if k == 'candle':
            for a in (0., math.pi/3, 2*math.pi/3): card(at, .035, .085, a, 0)
            mesh('preview-fire', V, F, UV, [wick], W)
        else:
            s = size(f); w = f.get('width', .3); H = high(f); at = at+([.28*v for v in f['out']]+[.55] if k == 'torch' else [0, 0, 0]); turn = r.uniform(0, math.pi)
            if k != 'coals':
                for i in range(3): card(at+[0, 0, .02], w*.86, H, turn+i*math.pi/3, i)                                  # the body of the fire
                for i in range(6 if k != 'torch' else 2):                                                             # and smaller licks round it
                    a = turn+i*math.tau/6; c = at+np.array([math.cos(a), math.sin(a), 0])*w*.27; q = r.uniform(.38, .66); [card(c, w*.42, H*q, a+b, int(r.integers(5))) for b in (.4, .4+math.pi/2)]
                mesh('preview-fire', V, F, UV, tongues, W)
            if k != 'torch':                                                                                          # a low heap of coals: dark lumps, the heat in the gaps between them
                V, F, UV, W = [], [], [], []; R = (0, .3, .6, .85, 1.); Z = (.075, .068, .045, .018, .003); N = 20
                for d, z in zip(R, Z): V.extend(tuple(at+[w*.49*d*math.cos(g), w*.49*d*math.sin(g), z*max(s, .5)]) for g in np.arange(N)*math.tau/N)
                for i in range(4):
                    for g in range(N):
                        q = [(i, g), (i+1, g), (i+1, g+1), (i, g+1)]; F.append(tuple(x*N+y % N for x, y in q)); UV.extend((.5+.5*R[x]*math.cos(y*math.tau/N), .5+.5*R[x]*math.sin(y*math.tau/N)) for x, y in q); W.append(0)
                mesh('preview-coals', V, F, UV, [coals()], W)
            if k == 'hearth' and not f.get('own_logs'):                                                                 # split logs leaning together, each bent and knotted, burnt black towards the top
                V, F, UV, W = [], [], [], []
                for i in range(5):
                    a = turn+i*math.tau/5+r.uniform(-.25, .25); o, t = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0])
                    p, q = at+o*w*r.uniform(.34, .44)+[0, 0, .05*s], at+o*w*.03+t*w*r.uniform(-.07, .07)+[0, 0, r.uniform(.24, .38)*s]
                    z = np.cross(q-p, t); z /= np.linalg.norm(z); e = r.uniform(.030, .050)*s; b = len(V); g0 = r.uniform(.72, 1.1, 9); n = 6
                    for h in range(n):
                        c = p+(q-p)*h/(n-1)+(t*r.uniform(-.4, .4)+z*r.uniform(-.3, .3))*e*(0 < h < n-1); k_ = e*r.uniform(.84, 1.14)*(1-.05*h)
                        V.extend(tuple(c+k_*g0[g]*(math.cos(g*math.tau/9)*t+math.sin(g*math.tau/9)*z)) for g in range(9))
                    for h in range(n-1):
                        for g in range(9): F.append((b+9*h+g, b+9*h+(g+1) % 9, b+9*(h+1)+(g+1) % 9, b+9*(h+1)+g)); UV.extend([(0, 0)]*4); W.append(int(h > 1))
                    F.append(tuple(range(b+9*(n-1), b+9*n))); UV.extend([(0, 0)]*9); W.append(1); F.append(tuple(range(b+8, b-1, -1))); UV.extend([(0, 0)]*9); W.append(2)
                mesh('preview-logs', V, F, UV, [solid('preview-log', (.050, .030, .020)), solid('preview-log-burnt', (.008, .007, .007)), solid('preview-log-end', (.16, .10, .055))], W)
    for q in lights(fires, unit) if lit else ():
        L = bpy.data.lights.new('preview-firelight', 'POINT'); L.energy = 9*q['radius'] if q['kind'] not in ('candle', 'lantern') else 22; L.color = q['colour']; L.shadow_soft_size = .12; o = bpy.data.objects.new('preview-firelight', L); o.location = q['at']; S.collection.objects.link(o); made.append(o)
    return made


if __name__ == '__main__':
    if len(sys.argv) != 3 or sys.argv[1] != 'check': raise SystemExit(__doc__)
    seen = export(sys.argv[2]); n = sum(len(b) for _, b in seen)
    for space, bad in seen:
        for b in bad[:6]: print(f'{space}: {b}')
        if len(bad) > 6: print(f'{space}: and {len(bad)-6} more')
    print(f'{len(seen)} spaces, {n} faults of fire'); raise SystemExit(bool(n))
