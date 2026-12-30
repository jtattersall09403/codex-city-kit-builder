"""Pictures of a space with its own lamps: draw(dig, [(name, eye, look, lens)], out). Working pictures for the maker and the reader."""
import math, sys
from pathlib import Path
import numpy as np
import looks
from lite import fire, plants
from lite.mesh import Mesh
from lite.show import Stage


def stage(outside, hour='noon', ambient=.28):
    sun = dict(noon=(48, 215), morning=(20, 120), dusk=(9, 255), grey=(52, 200)).get(hour, (40, 215)); s = Stage(looks.skins(), looks.CUT, looks.MAPS, sun=sun, sky=dict(dusk=.45, grey=.8, morning=.8).get(hour, .9) if outside else 1.); b = s.b; sky = s.s.world.node_tree
    L = b.data.objects['sun'].data
    if outside:
        L.energy = dict(grey=1.6, dusk=2.6, morning=3.4).get(hour, 4.2); L.color = dict(dusk=(1., .62, .36), morning=(1., .80, .60)).get(hour, (1., .92, .80)); L.angle = .10 if hour == 'grey' else .02
    else:
        b.data.objects.remove(b.data.objects['sun']); n = sky.nodes['Background']; [sky.links.remove(l) for l in list(n.inputs[0].links)]; n.inputs[0].default_value = (.80, .90, 1., 1); n.inputs[1].default_value = ambient
    return s


def glows(s):
    m = s.material('iwglass'); n, l = m.node_tree.nodes, m.node_tree.links; p = n['Principled BSDF']; t = n.new('ShaderNodeTexImage'); t.image = s.b.data.images.load(str(looks.MAPS/'iwglass_g.png')); l.new(t.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = 5.


def fog(s, box, thick=.012, colour=(.75, .82, .80)):
    b = s.b; m = b.data.materials.new('fog'); m.use_nodes = True; n = m.node_tree.nodes; n.clear(); v = n.new('ShaderNodeVolumeScatter'); v.inputs['Density'].default_value = thick; v.inputs['Color'].default_value = (*colour, 1); v.inputs['Anisotropy'].default_value = .3; o = n.new('ShaderNodeOutputMaterial'); m.node_tree.links.new(v.outputs[0], o.inputs['Volume'])
    (x0, y0, z0), (x1, y1, z1) = box; me = b.data.meshes.new('fog'); V = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]; me.from_pydata(V, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); me.materials.append(m); s.s.collection.objects.link(b.data.objects.new('fog', me))


def draw(d, views, out, outside=False, hour='noon', size=(760, 480), spp=10, exposure=0., extra=(), mist=0., ambient=.28, only=None):
    out = Path(out); out.mkdir(parents=True, exist_ok=True); s = stage(outside, hour, ambient); glows(s)
    for k, m in d.pieces.items(): s.piece(k, m.merged())
    if not outside:                                                       # the game's own ambient light, which reaches everywhere
        for k, m in s.mats.items():
            p = m.node_tree.nodes.get('Principled BSDF')
            if p and k not in ('water', 'iwglass'): q = p.inputs['Base Color'].links[0].from_socket; m.node_tree.links.new(q, p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = ambient*.22
    for r in d.refs:
        o = s.place(r['key'], r['at'], r['yaw'], r['scale'])
        if r['section'] == 'lamp': o.visible_shadow = False
    for i, w in enumerate(d.water):
        m = Mesh(); m.poly('water', [(x, y, w['z']) for x, y in w['outline']]); s.piece(f'_water{i}', m.merged()); s.place(f'_water{i}')
    for i, m in enumerate(extra): s.piece(f'_extra{i}', m.merged()); s.place(f'_extra{i}')
    import standin
    for i, m in enumerate(standin.goods(d)): s.piece(f'_held{i}', m.merged()); s.place(f'_held{i}')
    fire.draw(s.b, d.fires, scene=s.s)
    for at, reach, colour, watts in d.lit():
        L = s.b.data.lights.new('l', 'POINT'); L.energy = watts*(5. if outside else 3.2); L.color = colour; L.shadow_soft_size = .10; L.use_custom_distance = True; L.cutoff_distance = reach*2.2; o = s.b.data.objects.new('l', L); o.location = at; s.s.collection.objects.link(o)
    if d.plants: plants.draw(s.b, d.plants, scene=s.s)
    if mist: P = np.array([r['at'] for r in d.refs]); fog(s, (P.min(0)-30, P.max(0)+30) if outside else (P.min(0)-6, P.max(0)+6), mist)
    s.s.cycles.max_bounces = 5; s.s.cycles.diffuse_bounces = 3
    for name, eye, look, lens in views:
        if only is None or name in only: s.shoot(str((out/f'{name}.jpg').resolve()), eye, look, lens, size, spp, exposure)
