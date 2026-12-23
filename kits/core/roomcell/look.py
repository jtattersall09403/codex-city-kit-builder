"""Render rooms with Cycles from standing eyes. Import bpy only here."""
from math import cos, pi, sin
from pathlib import Path
import numpy as np
import bpy
from mathutils import Matrix, Vector


AMBIENT = .10


def material(name, tex, cutouts=('reed',)):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    N = t.nodes.new
    out = N('ShaderNodeOutputMaterial')
    L = t.links.new
    if name in ('glass', 'sky'):
        e = N('ShaderNodeEmission')
        if (Path(tex) / f'{name}_g.png').exists():         # panes: what they give out, bars and all
            g = N('ShaderNodeTexImage')
            g.image = bpy.data.images.load(str(Path(tex) / f'{name}_g.png'), check_existing=True)
            L(g.outputs[0], e.inputs[0]); e.inputs[1].default_value = 1.7
            L(e.outputs[0], out.inputs[0])
            return m
        e.inputs[0].default_value = (1, .78, .50, 1) if name == 'glass' else (.75, .88, 1, 1)
        e.inputs[1].default_value = 1.9 if name == 'glass' else 4
        L(e.outputs[0], out.inputs[0])
        return m
    b = N('ShaderNodeBsdfPrincipled')
    L(b.outputs[0], out.inputs[0])
    if name == 'water':
        b.inputs['Base Color'].default_value = (.012, .022, .018, 1)
        b.inputs['Roughness'].default_value = .06
        return m
    d, n = N('ShaderNodeTexImage'), N('ShaderNodeTexImage')
    d.image = bpy.data.images.load(str(Path(tex) / f'{name}_d.png'), check_existing=True)
    n.image = bpy.data.images.load(str(Path(tex) / f'{name}_n.png'), check_existing=True)
    n.image.colorspace_settings.name = 'Non-Color'
    n.image.alpha_mode = 'CHANNEL_PACKED'
    c = N('ShaderNodeVertexColor')
    c.layer_name = 'C'
    x = N('ShaderNodeMix')
    x.data_type = 'RGBA'
    x.blend_type = 'MULTIPLY'
    x.inputs[0].default_value = 1
    L(d.outputs[0], x.inputs[6]); L(c.outputs[0], x.inputs[7]); L(x.outputs[2], b.inputs['Base Color'])
    # A cell's ambient term: every surface gives back a little of its own colour, less where the corner is dark.
    L(x.outputs[2], b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value = AMBIENT
    k = N('ShaderNodeNormalMap')
    L(n.outputs[0], k.inputs[1]); L(k.outputs[0], b.inputs['Normal'])
    r = N('ShaderNodeMapRange')
    r.inputs[1].default_value, r.inputs[2].default_value, r.inputs[3].default_value, r.inputs[4].default_value = 0, .7, .92, .28
    L(n.outputs[1], r.inputs[0]); L(r.outputs[0], b.inputs['Roughness'])
    if name in cutouts:
        L(d.outputs[1], b.inputs['Alpha'])
        b.inputs['Transmission Weight'].default_value = 0
        d.image.alpha_mode = 'CHANNEL_PACKED'
    return m


class Look:
    def __init__(self, tex, size=(1280, 720), samples=40):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s = self.s = bpy.context.scene
        s.render.engine = 'CYCLES'
        s.cycles.device = 'CPU'
        s.cycles.samples = samples
        s.cycles.use_adaptive_sampling = True
        s.cycles.adaptive_threshold = .04
        s.cycles.use_denoising = True
        s.cycles.max_bounces = 5
        s.cycles.diffuse_bounces = 3
        s.cycles.sample_clamp_indirect = 4
        s.render.use_persistent_data = True
        s.render.resolution_x, s.render.resolution_y = size
        s.view_settings.view_transform = 'AgX'
        s.view_settings.look = 'AgX - Medium High Contrast'
        s.render.image_settings.file_format = 'JPEG'
        s.render.image_settings.quality = 90
        w = s.world = bpy.data.worlds.new('w')
        w.use_nodes = True
        self.ambient = w.node_tree.nodes['Background']
        self.ambient.inputs[0].default_value = (.55, .62, .72, 1)
        self.ambient.inputs[1].default_value = .0
        self.tex, self.mats, self.made = tex, {}, {}

    def mesh(self, key, arrays):
        if key in self.made:
            return self.made[key]
        P, UV, N, C, F, M = [], [], [], [], [], []
        n = 0
        me = bpy.data.meshes.new(key)
        for i, (mat, a) in enumerate(arrays.items()):
            if mat not in self.mats:
                self.mats[mat] = material(mat, self.tex)
            me.materials.append(self.mats[mat])
            P.append(a['P']); UV.append(a['UV']); N.append(a['N']); C.append(a['C'])
            F.append(a['F'] + n); M.append(np.full(len(a['F']), i))
            n += len(a['P'])
        P, UV, N, C, F, M = map(np.concatenate, (P, UV, N, C, F, M))
        me.from_pydata(P.tolist(), [], F.tolist())
        me.polygons.foreach_set('material_index', M.astype('i4'))
        me.polygons.foreach_set('use_smooth', np.ones(len(F), bool))
        idx = F.reshape(-1)
        me.uv_layers.new(name='UV').data.foreach_set('uv', UV[idx].reshape(-1))
        me.color_attributes.new('C', 'FLOAT_COLOR', 'CORNER').data.foreach_set('color', np.c_[C[idx], np.ones(len(idx))].astype('f4').reshape(-1))
        me.normals_split_custom_set(N[idx].tolist())
        me.update()
        self.made[key] = me
        return me

    def room(self, room, *, clay=False, extra=1.0):
        holds = []
        for key, x, y, z, a in room.items:
            o = bpy.data.objects.new(key, self.mesh(key, room.arrays(key)))
            o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(a, 4, 'Z')
            self.s.collection.objects.link(o)
            if any(s['role'] == 'fire' for s in room.pieces[key].sockets):
                holds.append(o)
        from .prove import lights
        lit = {(o['kind'].replace('well', 'daylight'), tuple(o['at'])) for o in lights(room)[0]}
        for k in room.sockets():
            r = k['role']
            on = (r, tuple(round(float(v), 3) for v in k['at'])) in lit
            if r == 'daylight' and on:
                w, h = k['w'], k['h']
                l = bpy.data.lights.new('day', 'AREA')
                l.shape = 'RECTANGLE'
                l.size, l.size_y = w, h
                l.energy = (150 if not k.get('down') else 75) * min(w * h, .8 if not k.get('down') else 3.2) * extra
                l.color = (1, .86, .66) if not k.get('down') else (.82, .92, 1)
                o = bpy.data.objects.new('day', l)
                o.location = k['at']
                d = Vector((-sin(k['yaw']) * -1, -cos(k['yaw']), -.45)) if not k.get('down') else Vector((.12, .1, -1))
                o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
                if k.get('down'):
                    l.spread = .9
                self.s.collection.objects.link(o)
            elif r == 'cold' and on:
                l = bpy.data.lights.new('cold', 'POINT')
                l.energy, l.color, l.shadow_soft_size = 130 * extra, (.30, .66, 1), .12
                o = bpy.data.objects.new('cold', l)
                o.location = Vector(k['at']) + Vector((0, 0, .35))
                self.s.collection.objects.link(o)
            elif r in ('flame', 'fire'):
                b = k.get('bed', (0, 0))
                self._flame((k['at'][0] - sin(k['yaw']) * b[0], k['at'][1] + cos(k['yaw']) * b[0], k['at'][2] + b[1]), .05 if r == 'flame' else .16)
                if not on:
                    continue
                l = bpy.data.lights.new('lamp', 'POINT')
                l.energy = (85 if r == 'flame' else 210) * extra
                l.color = (1, .50, .19)
                l.shadow_soft_size = .05 if r == 'flame' else .14
                o = bpy.data.objects.new('lamp', l)
                o.location = Vector(k['at']) + Vector((0, 0, .10 if r == 'flame' else .22))
                self.s.collection.objects.link(o)
                if r == 'fire' and holds:              # so near its own flame a stone would burn out in the picture: it gets a weaker light of its own
                    for name, state, e in (('fire', 'EXCLUDE', 1.), ('ember', 'INCLUDE', .16)):
                        c = bpy.data.collections.new(name)
                        for h in holds:
                            c.objects.link(h)
                        q = o if e == 1. else o.copy()
                        if e < 1.:
                            q.data = l.copy()
                            q.data.energy *= e
                            self.s.collection.objects.link(q)
                        q.light_linking.receiver_collection = c
                        for h in c.collection_objects:
                            h.light_linking.link_state = state
            elif r == 'door':
                pass

    def blocks(self, rows):
        """Furniture as plain upright blocks: rows of (id, kind, outline, low, high)."""
        tone = dict(bed=(.30, .25, .15), seat=(.22, .13, .07), table=(.20, .12, .065), station=(.12, .17, .16), container=(.16, .09, .05), shelf=(.18, .11, .06), store=(.33, .20, .11), rug=(.34, .28, .15),
                    hung=(.36, .24, .11), over=(.14, .20, .08), small=(.16, .14, .11), hearth=(.12, .10, .09))
        for i, kind, q, a, b in rows:
            n = len(q)
            me = bpy.data.meshes.new(i)
            me.from_pydata([(*p, z) for z in (a, b) for p in q], [], [tuple(range(n))[::-1], tuple(range(n, 2 * n)), *((k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n))])
            m = bpy.data.materials.get('block-' + kind) or bpy.data.materials.new('block-' + kind)
            m.use_nodes = True
            s = m.node_tree.nodes['Principled BSDF'].inputs
            s['Base Color'].default_value, s['Roughness'].default_value = (*tone.get(kind, (.2, .2, .2)), 1), .8
            me.materials.append(m)
            self.s.collection.objects.link(bpy.data.objects.new(i, me))

    def _flame(self, at, r):
        if 'flame' not in self.made:
            me = bpy.data.meshes.new('flame')
            V, F = [], []                                  # a stand-in for the game's own fire: tongues that lean, wide at the foot
            for x, y, s, h, bend in ((0, 0, 1., 2.5, .12), (.5, .1, .62, 1.7, .3), (-.45, .2, .66, 1.9, -.28), (.1, -.5, .55, 1.4, .2), (-.15, .5, .5, 1.3, -.1)):
                b, m_ = len(V), ((0, .42), (.18, .5), (.45, .36), (.72, .17), (.9, .06))
                V += [(x + bend * t * t * h + s * w * cos(i * pi / 4), y + s * w * sin(i * pi / 4), t * h) for t, w in m_ for i in range(8)] + [(x + bend * h * 1.1, y, h)]
                F += [(b + 8 * j + i, b + 8 * j + (i + 1) % 8, b + 8 * j + 8 + (i + 1) % 8, b + 8 * j + 8 + i) for j in range(4) for i in range(8)] + [(b + 32 + i, b + 32 + (i + 1) % 8, b + 40) for i in range(8)]
            me.from_pydata(V, [], F)
            me.polygons.foreach_set('use_smooth', [True] * len(F))
            m = bpy.data.materials.new('flame')
            m.use_nodes = True
            m.node_tree.nodes.clear()
            e, o = m.node_tree.nodes.new('ShaderNodeEmission'), m.node_tree.nodes.new('ShaderNodeOutputMaterial')
            e.inputs[0].default_value = (1, .30, .045, 1)
            e.inputs[1].default_value = 1.1
            N, K = m.node_tree.nodes.new, m.node_tree.links.new      # bright where you look through it, red and thin at its edge
            f, a, x = N('ShaderNodeLayerWeight'), N('ShaderNodeBsdfTransparent'), N('ShaderNodeMixShader')
            f.inputs[0].default_value = .35
            K(f.outputs[1], x.inputs[0]); K(e.outputs[0], x.inputs[1]); K(a.outputs[0], x.inputs[2]); K(x.outputs[0], o.inputs[0])
            t, s, c = N('ShaderNodeTexCoord'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeValToRGB')      # yellow at the foot, red at the tip
            c.color_ramp.elements[0].color, c.color_ramp.elements[1].color = (1, .50, .12, 1), (.62, .07, .008, 1)
            c.color_ramp.elements[0].position, c.color_ramp.elements[1].position = .12, .85
            K(t.outputs['Generated'], s.inputs[0]); K(s.outputs[2], c.inputs[0]); K(c.outputs[0], e.inputs[0])
            me.materials.append(m)
            self.made['flame'] = me
        o = bpy.data.objects.new('flame', self.made['flame'])
        o.location = at
        o.scale = (r, r, r)
        o.visible_shadow = False
        o.visible_diffuse = False
        self.s.collection.objects.link(o)

    def shoot(self, path, eye, aim, lens=20, exposure=0.):
        c = bpy.data.cameras.new('c')
        c.lens = lens
        c.clip_start = .05
        o = bpy.data.objects.new('c', c)
        o.location = eye
        o.rotation_euler = (Vector(aim) - Vector(eye)).to_track_quat('-Z', 'Y').to_euler()
        self.s.collection.objects.link(o)
        self.s.camera = o
        self.s.view_settings.exposure = exposure
        self.s.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)
