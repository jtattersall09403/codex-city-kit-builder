"""python cities/show-wreck-timber/look.py OUT SCENE [view ...]     Working pictures of a scene from views.json's own views, out of doors and in its rooms. SIZE, SPP."""
import json, os, sys, time
from place import *
from importlib import import_module
import numpy as np
MODS = {'keel-beach': 'keel_beach', 'freebooters-berth': 'berth', 'hung-boats': 'hung_boats', 'sawn-street': 'sawn_street', 'broken-ship': 'broken_ship'}
CUT = ('WtSail', 'WtNet', 'WtWeed', 'WtFibre')
def skins():
    S = {k: (1, (.4, .35, .25), v['gloss'], v['spec']) for k, v in LOOKS.items()}; S['WtIron'] = (*S['WtIron'], None); S.update(water=(1, (.014, .030, .030), 400, .5), leafs=(1, (.05, .085, .025), 10, .1)); return S
HOURS = dict(day=((44, 215), 1., 5.6, (1., .90, .76), 0.), dusk=((8, 232), .34, 3.6, (1., .52, .26), 1.0), night=((38, 200), .11, .5, (.55, .68, 1.), 2.0), morning=((26, 152), .7, 4.6, (1., .76, .54), .35))
def land(S, r=95, step=1.):
    x, y = np.arange(-r, r+.1, step), np.arange(-r, r+.1, step); X, Y = np.meshgrid(x, y); H = S.ground(X, Y); wet = np.clip((H+.15)/.55, 0, 1); m = Mesh(); C = (.55+.45*wet)*(1+.05*noise(X, Y, 5)); m.grid('WtSand', np.stack([X, Y, H], -1), np.stack([X, Y], -1)/3., np.clip(C, 0, 1)[..., None]*np.array(getattr(S, 'soil', (1., 1., 1.))), True); w = Mesh(); w.quad('water', (-900, -900, 0), (900, -900, 0), (900, 900, 0), (-900, 900, 0)); return m, w
def plants(T, S):
    from lite import plants as pl
    try: pl.draw(T.b, [dict(p, at=list(map(float, p['at']))) for p in S.plants])
    except Exception as e: print('plants not drawn', repr(e)[:120])
def outdoors(out, S, views, hour):
    from lite.show import Stage
    sun, sky, power, colour, lamp = HOURS[hour]; T = Stage(skins(), cutout=CUT, maps=DRAFT/'maps', sun=sun, sky=sky, both=('water',)); T.b.data.lights['sun'].energy = power; T.b.data.lights['sun'].color = colour
    g, w = land(S); T.piece('land', g.merged()); T.place('land'); T.piece('water', w.merged()); T.place('water')
    if hour == 'dusk':
        for n in T.s.world.node_tree.nodes:
            if n.type == 'VALTORGB': n.color_ramp.elements[0].color = (.95, .55, .30, 1); n.color_ramp.elements[1].color = (.20, .22, .38, 1)
    for k in {r['key'] for r in S.rows}: T.piece(k, MODELS[k][0].merged())
    for r in S.rows: T.place(r['key'], r['at'], r['yaw'])
    glow(T, lamp); plants(T, S); held_blocks(T, S)
    if lamp:
        fire.draw(T.b, [dict(f, at=list(map(float, f['at']))) for f in S.fires if f['kind'] != 'smoke' and f['kind'] != 'lantern'], scene=None) if any(f['kind'] not in ('smoke', 'lantern') for f in S.fires) else None
        for l in fire.lights([dict(f, at=list(map(float, f['at']))) for f in S.fires], outside=True): point(T, np.array(l['at'])-[0, 0, .3], l['colour'], 190*lamp**.5)
    for v in views: shoot(T, out, S.name, v, {'dusk': .9, 'night': 2.2}.get(hour, 0.))
def held_blocks(T, S):
    """Held things of the outdoor spaces, as plain blocks where furnish.json lays them."""
    m = Mesh()
    for R in S.spaces:
        d = DRAFT/'outdoors'/R.name; room = check.check(json.loads((d/'room.json').read_text()), json.loads((d/'furnish.json').read_text()), check.read_solids(d/'solids.json'))[1]; _, cx, cy, z, _ = R.out
        for i, kind, o, a, b in check.shapes(room):
            o = np.asarray(o, float)+[cx, cy]; o = o[:-1] if np.allclose(o[0], o[-1]) else o; o = o if np.sum(o[:, 0]*np.roll(o[:, 1], -1)-np.roll(o[:, 0], -1)*o[:, 1]) > 0 else o[::-1]; lo, hi = np.column_stack((o, np.full(len(o), a+z))), np.column_stack((o, np.full(len(o), b+z))); m.poly('_block', hi, np.zeros((len(o), 2))); [m.quad('_block', lo[k], lo[(k+1) % len(o)], hi[(k+1) % len(o)], hi[k], [(0, 0)]*4) for k in range(len(o))]
    if m.count: T.skins['_block'] = (1., (.30, .21, .13), 20, .1); T.piece('_held', m.merged()); T.place('_held')
def glow(T, lamp):
    for k in ('WtGlass', 'WtDay'):
        if k in T.mats:
            m = T.mats[k]; n, l = m.node_tree.nodes, m.node_tree.links; p = n['Principled BSDF']; t = n.new('ShaderNodeTexImage'); t.image = T.b.data.images.load(str(DRAFT/'maps'/f'{k}_g.png')); l.new(t.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = .25+1.9*lamp
def point(T, at, colour, watts, r=.1, shadow=True):
    L = T.b.data.lights.new('lamp', 'POINT'); L.energy, L.color, L.shadow_soft_size = watts, tuple(v**1.6 for v in colour), r; o = T.b.data.objects.new('lamp', L); o.location = at; o.visible_glossy = False; L.use_shadow = shadow; T.s.collection.objects.link(o)
def shoot(T, out, name, v, ex=0.):
    f = Path(out)/f"{name}-{v['name'].replace(' ', '-')}.jpg"; T.shoot(f, v['eye'], v['look'], v.get('lens', 26), size=tuple(int(q) for q in os.environ.get('SIZE', '960x540').split('x')), spp=int(os.environ.get('SPP', '14')), exposure=ex); print(f, flush=True)
def indoors(out, R, views):
    from lite.inside import Inside
    T = Inside(skins(), DRAFT/'maps', cutout=CUT, ambient=.20, lit='none'); T.furnish(DRAFT/'rooms'/R.name)
    for k in {q[0] for q in R.models}: T.piece(k, MODELS[k][0].merged())
    for k, at, yaw, _ in R.models: T.place(k, at, yaw)
    if R.k.get('water') is not None: w = Mesh(); z = R.k['water']; w.quad('water', (-40, -40, z), (40, -40, z), (40, 40, z), (-40, 40, z)); T.piece('water', w.merged()); T.place('water')
    glow(T, .9); fire.draw(T.b, [dict(f, at=f['at']) for f in R.fires if f['kind'] not in ('smoke', 'lantern', 'shut')]) if any(f['kind'] not in ('smoke', 'lantern', 'shut') for f in R.fires) else None
    [(point(T, np.array(l['at'])-[0, 0, .45], l['colour'], 110), point(T, l['at'], l['colour'], 55, .3, False)) for l in fire.lights(R.fires)]
    for l in R.lights: point(T, l['at'], l['colour'], 60*l['strength'], .5)
    for v in views: shoot(T, out, R.name, v, .5)
def main(out, name, want):
    Path(out).mkdir(parents=True, exist_ok=True); M = import_module(MODS[name]); S = M.scene(); M.rooms(); [R.write(False) for R in S.spaces]; sc = next(q for q in json.loads((HERE/'views.json').read_text())['scenes'] if q['id'] == name); V = sc['views']; pick = lambda v: not want or any(w in v['name'] for w in want)
    if 'write' in want or not want: [ROOMS[r].write(False) for r in sc['rooms']]
    o = [v for v in V if not v.get('room') and pick(v)]; outdoors(out, S, o, os.environ.get('HOUR', sc['hour'])) if o else None
    for r in sc['rooms']:
        q = [v for v in V if v.get('room') == r and pick(v)]
        if q: indoors(out, ROOMS[r], q)
if __name__ == '__main__': main(sys.argv[1], sys.argv[2], sys.argv[3:])
