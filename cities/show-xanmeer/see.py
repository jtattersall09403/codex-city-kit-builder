"""python cities/show-xanmeer/see.py OUT place [view ...] [--quick|--review]     Pictures of a scene or a room from its own views. place: see PLACES."""
import sys
import warnings
from pathlib import Path

import numpy as np

from place import ROOT, Place, look
from lite import fire, plants
from lite.mesh import Mesh
from lite.show import Stage
from lite.inside import Inside
from lite import shade

warnings.filterwarnings('ignore', category=DeprecationWarning)
MAPS = ROOT/'work/xanmeer/maps'
HOURS = dict(day=((44, 215), 1., 1., (1., .87, .70)), dusk=((9, 262), .42, .62, (1., .58, .30)), morning=((20, 120), .8, .85, (1., .80, .60)))


def water(S):
    """Water you can see into, a little: clear and green from above, a mirror from far."""
    b = S.b; m = b.data.materials.new('water'); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.remove(n['Principled BSDF']); g = n.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = .04; g.inputs['Color'].default_value = (.8, .9, .88, 1); t = n.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value = (.20, .46, .38, 1); d = n.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = (.012, .05, .036, 1); a = n.new('ShaderNodeMixShader'); a.inputs[0].default_value = .42; l.new(t.outputs[0], a.inputs[1]); l.new(d.outputs[0], a.inputs[2]); f = n.new('ShaderNodeFresnel'); f.inputs[0].default_value = 1.33; x = n.new('ShaderNodeMixShader'); l.new(f.outputs[0], x.inputs[0]); l.new(a.outputs[0], x.inputs[1]); l.new(g.outputs[0], x.inputs[2]); w = n.new('ShaderNodeTexNoise'); w.inputs['Scale'].default_value = 1.6; w.inputs['Detail'].default_value = 4; c = n.new('ShaderNodeTexCoord'); l.new(c.outputs['Object'], w.inputs[0]); p = n.new('ShaderNodeBump'); p.inputs[0].default_value = .18; p.inputs[1].default_value = .12; l.new(w.outputs[0], p.inputs['Height']); l.new(p.outputs[0], g.inputs['Normal']); l.new(p.outputs[0], f.inputs['Normal']); l.new(x.outputs[0], n['Material Output'].inputs[0]); S.mats['water'] = m


def loose(folder):
    """Use the explorer's own arrangements and workshop props for the review."""
    import json
    import os
    if os.getenv('EXPLORER_LIBRARY'):
        raise ValueError('Public reviews use workshop props only')
    # The lane and cities/dressing each have a paint.py.
    paths = sys.path[:]
    lane_paint = sys.modules.pop('paint', None)
    try:
        sys.path[:0] = [str(ROOT/'viewer/explorer'), str(ROOT/'cities/dressing')]
        import pack
    finally:
        sys.path[:] = paths
        if lane_paint is not None:
            sys.modules['paint'] = lane_paint
    things = json.loads((folder/'furnish.json').read_text())['things']
    record = json.loads((folder/'room.json').read_text())
    stood = {r['id']: (r, pack.turn(r['pose'][3], r['pose'][:3])) for r in things
             if r.get('pose') and r.get('piece') and r.get('role') != 'goods'}
    reserves = {r['id']: r for r in record.get('reserves', [])}
    shop = pack.props.Shop('arg')
    space = pack.Space(folder.name)
    wrong = []
    pack.goods.lay(shop, space, things, stood, reserves, np.eye(4), wrong, folder.name)
    if wrong:
        raise ValueError(wrong)
    for key, shapes, transform in space.parts:
        for part in shapes:
            faces = part['I']
            points = pack.move(transform, part['P'])[faces]
            normals = part['N'] @ np.linalg.inv(transform[:3, :3])
            normals /= np.maximum(np.linalg.norm(normals, axis=1, keepdims=True), 1e-9)
            yield points, part['UV'][faces], part['C'][faces], normals[faces]


def furnished(stage, folder):
    Inside.furnish(stage, folder)
    props = list(loose(folder))
    if props:
        name = '_goods_' + folder.name
        stage.piece(name, {'_block': tuple(np.concatenate(rows) for rows in zip(*props))})
        stage.place(name)


def stage(P, room=None, hour='day', folder=None):
    skins = {**look.SKINS, 'water': (1, (.02, .05, .04), 400, .6), 'ground': (1, (.5, .5, .5), 12, .1), '_block': (1., (.34, .25, .17), 20, .1)}
    if room:
        S = Inside(skins, MAPS, look.CUT, ambient=.17, tone=(.80, .95, .92), lit='XanGlow', glow=1.3)
        for q in P.lights: S.lamp(q['at'], q['colour'], q.get('watts', 60), q.get('size', .12), q.get('shadow', True))
    else:
        sun, sky, sharp, tint = HOURS[hour]; S = Stage(skins, look.CUT, MAPS, sun=sun, sky=sky); L = S.b.data.lights['sun']; L.energy = 5.6*sharp; L.color = tint; L.angle = .02
    water(S)
    for k, m in P.pieces.items(): S.piece(k, m.merged())
    for k, at, yaw, sc, _ in P.refs: S.place(k, at, yaw, sc)
    if getattr(P, 'ground', None): S.piece('_ground', P.ground.merged()); S.place('_ground')
    if P.water is not None:
        w = Mesh(); lo, hi = P.triangles().reshape(-1, 3).min(0), P.triangles().reshape(-1, 3).max(0); lo, hi = (lo-(90 if not room else 0)), (hi+(90 if not room else 0)); w.quad('water', (lo[0], lo[1], P.water), (hi[0], lo[1], P.water), (hi[0], hi[1], P.water), (lo[0], hi[1], P.water)); S.piece('_water', w.merged()); S.place('_water')
    if P.plants: plants.draw(S.b, P.plants)
    if P.fires: fire.draw(S.b, P.fires, lit=True)
    if folder and room: furnished(S, folder)
    return S


def shaded(P):
    """Corner shade, once for each piece on its own and for a room among its neighbours; remembered between runs."""
    if getattr(P, 'done', False): return
    d = ROOT/'work/xanmeer/shade'; d.mkdir(parents=True, exist_ok=True); shade.place(P.pieces, P.refs, low=.42, skip=('XanGlow', 'XanLeaf', 'XanMoss'), reach=2.2, store=d/f'{P.name}.pkl'); P.done = True


def main(argv):
    import scenes
    out, name, *want = argv; quick = '--quick' in want; review = '--review' in want; want = [w for w in want if w not in ('--quick', '--review')]; P, room, hour, folder = scenes.get(name); shaded(P); S = stage(P, room, hour, folder); Path(out).mkdir(parents=True, exist_ok=True)
    if not room:
        # Outdoor furnishing poses are local to the parent scene, before export offsets.
        for space, (parent, _) in scenes.SPACES.items():
            if parent == name:
                furnished(S, scenes.HERE/'draft/outdoors'/space)
    from lite.show import Stage as Plain
    for v, (eye, aim, lens) in P.views.items():
        if want and v not in want: continue
        Plain.shoot(S, Path(out)/f"{name}-{v.replace(' ', '-').replace(chr(39), '')}.jpg", eye, aim, lens, (2560, 1600) if review else (900, 560) if quick else (1300, 800), 12 if quick else 32, .6 if room else 0.)


if __name__ == '__main__': main(sys.argv[1:])
