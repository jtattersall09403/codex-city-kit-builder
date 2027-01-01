"""Look at real built pieces. Loads {name: arrays} and placements into Cycles and renders named views.

Seconds a view on four cores: low samples plus the denoiser. Textures are used where the sheet folder
has them, else the flat preview colour, so a coarse build shows the moment it exists.
"""
import math, os, time
from pathlib import Path
import numpy as np


# Mean sRGB below, level and above in four of Skyrim's small mirror pictures (textures/cubemaps), measured.
CUBES = dict(Bronze_e=((41, 35, 31), (82, 63, 37), (100, 86, 65)), ShinyDull_e=((16, 20, 20), (32, 42, 40), (21, 26, 24)), Ore_Steel_e=((39, 42, 43), (78, 86, 85), (50, 54, 53)), Copper_e=((46, 18, 5), (87, 36, 7), (102, 52, 20)))


def stand_apart(P, near=.002):
    """A sheet doubled back to back lies in one place twice, and a ray that passes the one misses the other: the sheet shows as a
    hole, which the game's own drawing does not do. Each of the two stands a millimetre proud of the place; nothing else moves.
    The corners are summed in one order whichever way a triangle runs, or the last digit of the sum parts the two at the edge of a cell."""
    P = np.asarray(P, float).reshape(-1, 3, 3); n = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True)+1e-12
    up = np.take_along_axis(n, np.abs(n).argmax(1)[:, None], 1)[:, 0] > 0; _, k = np.unique(np.rint(np.sort(P, 1).sum(1)/3/near).astype(int), axis=0, return_inverse=True); k = k.ravel()
    two = (np.bincount(k, up) > 0) & (np.bincount(k, ~up) > 0)
    return (P+.001*(n*two[k][:, None])[:, None]).astype('f4')


class Stage:
    def __init__(self, skins, cutout=(), maps=None, hard=(), sun=(38, 205), sky=1.0, grey=False, haze=0.0, both=('water',)):
        import bpy
        self.b = bpy; bpy.ops.wm.read_factory_settings(use_empty=True); self.skins = skins; self.cutout = set(cutout); self.hard = set(hard)          # hard: cut-outs of something solid (broken plaster, a crack), lit as the wall is
        self.both = {*self.cutout, *both}          # drawn from both sides. All else is drawn from its front alone, as the game draws it: a face turned about shows as a hole
        self.maps = Path(maps) if maps else None; self.grey = grey
        s = bpy.context.scene; self.s = s; s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; c.use_denoising = True; c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transparent_max_bounces = 48; c.use_adaptive_sampling = True; c.adaptive_threshold = .04
        s.view_settings.view_transform = 'AgX'
        try: s.view_settings.look = 'AgX - Medium High Contrast'
        except Exception: pass
        s.render.use_persistent_data = True; self.mats = {}; self.data = {}
        w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; n = w.node_tree.nodes; l = w.node_tree.links; bg = n.get('Background') or n.new('ShaderNodeBackground')
        out = n.get('World Output') or n.new('ShaderNodeOutputWorld'); l.new(bg.outputs[0], out.inputs[0])
        g = n.new('ShaderNodeTexGradient'); tc = n.new('ShaderNodeTexCoord'); sep = n.new('ShaderNodeSeparateXYZ'); r = n.new('ShaderNodeValToRGB'); l.new(tc.outputs['Generated'], sep.inputs[0]); l.new(sep.outputs['Z'], r.inputs[0]); l.new(r.outputs[0], bg.inputs[0]); n.remove(g)
        e = r.color_ramp.elements; e[0].position = .0; e[0].color = (.66, .68, .66, 1); e[1].position = .55; e[1].color = (.16, .30, .52, 1); bg.inputs[1].default_value = 1.35*sky
        L = bpy.data.lights.new('sun', 'SUN'); L.energy = 5.6; L.angle = .012; L.color = (1., .87, .70); o = bpy.data.objects.new('sun', L); el, az = map(math.radians, sun); o.rotation_euler = (math.pi/2-el, 0, math.pi-az); s.collection.objects.link(o)

    def material(self, k):
        if k in self.mats: return self.mats[k]
        b = self.b; m = b.data.materials.new(k); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links; p = n['Principled BSDF']; tile, col, gloss, spec, *mirror = self.skins[k]
        p.inputs['Roughness'].default_value = float(np.clip(1.05-.13*math.log2(max(gloss, 2)), .12, .95)); p.inputs['Specular IOR Level'].default_value = min(1., spec)
        vc = n.new('ShaderNodeVertexColor'); vc.layer_name = 'C'; mix = n.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.inputs[0].default_value = 1.; f = self.maps/(k+'.png') if self.maps else None
        l.new(vc.outputs[0], mix.inputs[7])
        if self.grey: mix.inputs[6].default_value = (.5, .5, .5, 1)
        if f and f.exists():
            t = n.new('ShaderNodeTexImage'); t.image = b.data.images.load(str(f))
            if not self.grey: l.new(t.outputs[0], mix.inputs[6])
            if k in self.cutout:      # thin leaf and cloth: light comes through, as the game's soft lighting does
                l.new(t.outputs[1], p.inputs['Alpha']); tr = n.new('ShaderNodeBsdfTranslucent'); mx = n.new('ShaderNodeMixShader'); tp = n.new('ShaderNodeBsdfTransparent'); m2 = n.new('ShaderNodeMixShader'); l.new(mix.outputs[2], tr.inputs[0]); mx.inputs[0].default_value = .5; l.new(p.outputs[0], mx.inputs[1]); l.new(t.outputs[1], m2.inputs[0]); l.new(tp.outputs[0], m2.inputs[1]); l.new(tr.outputs[0], m2.inputs[2]); l.new(m2.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], n['Material Output'].inputs[0])
            if k in self.hard: l.new(t.outputs[1], p.inputs['Alpha'])
            q = self.maps/(k+'_n.png')
            if q.exists():
                u = n.new('ShaderNodeTexImage'); u.image = b.data.images.load(str(q)); u.image.colorspace_settings.name = 'Non-Color'; nm = n.new('ShaderNodeNormalMap'); nm.inputs[0].default_value = 1.; l.new(u.outputs[0], nm.inputs[1]); l.new(nm.outputs[0], p.inputs['Normal'])
                if k not in self.cutout:   # alpha holds the specular amount
                    mp = n.new('ShaderNodeMapRange'); mp.inputs[3].default_value = .95; mp.inputs[4].default_value = p.inputs['Roughness'].default_value*.75; l.new(u.outputs[1], mp.inputs[0]); l.new(mp.outputs[0], p.inputs['Roughness'])
        elif not self.grey: mix.inputs[6].default_value = (*col, 1)
        l.new(mix.outputs[2], p.inputs['Base Color'])
        if mirror: self.metal(m, gloss, spec, mirror[0])
        if k == 'gilt' and not self.grey: p.inputs['Metallic'].default_value = .85; p.inputs['Roughness'].default_value = .32
        if k == 'water':
            p.inputs['Roughness'].default_value = .07; p.inputs['Specular IOR Level'].default_value = .6; w = n.new('ShaderNodeTexNoise'); w.inputs['Scale'].default_value = .9; w.inputs['Detail'].default_value = 5; tc = n.new('ShaderNodeTexCoord'); l.new(tc.outputs['Object'], w.inputs[0]); bp = n.new('ShaderNodeBump'); bp.inputs[0].default_value = .25; bp.inputs[1].default_value = .3; l.new(w.outputs[0], bp.inputs['Height']); l.new(bp.outputs[0], p.inputs['Normal'])
        if k == 'openings' and f and f.exists() and not self.grey:
            g = self.maps/'openings_g.png'
            if g.exists(): t = n.new('ShaderNodeTexImage'); t.image = b.data.images.load(str(g)); l.new(t.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = 1.3
        if k not in self.both: self.front(m)
        self.mats[k] = m; return m

    def front(self, m):
        n = m.node_tree.nodes; l = m.node_tree.links; o = n['Material Output'].inputs[0]; mx = n.new('ShaderNodeMixShader'); l.new(n.new('ShaderNodeNewGeometry').outputs['Backfacing'], mx.inputs[0]); l.new(o.links[0].from_socket, mx.inputs[1]); l.new(n.new('ShaderNodeBsdfTransparent').outputs[0], mx.inputs[2]); l.new(mx.outputs[0], o)

    def metal(self, m, gloss, spec, mirror):
        """Skyrim's own sum for a metal: dark colour, plus a tight highlight of strength shine x specular, plus a mirror of a small
        picture times the shine. A skin's fifth item asks for it: None, or (a name in CUBES, scale) as LOOKS' env in lite/nif.py."""
        n = m.node_tree.nodes; l = m.node_tree.links; p = n['Principled BSDF']; p.inputs['Specular IOR Level'].default_value = 0.
        for q in list(p.inputs['Roughness'].links): l.remove(q)
        p.inputs['Roughness'].default_value = 1.; g = n.new('ShaderNodeBsdfGlossy'); g.distribution = 'GGX'; g.inputs['Roughness'].default_value = (2/(gloss+2))**.25     # the same width as (N.H)^gloss
        nm = next((q for q in n if q.type == 'NORMAL_MAP'), None); t = next((q for q in n if q.type == 'TEX_IMAGE' and q.image.name.split('.')[0].endswith('_n')), None)
        k = n.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; k.inputs[0].default_value = .2; k.inputs[1].default_value = 8*spec/(gloss+2); l.new(k.outputs[0], g.inputs['Color'])
        if t: l.new(t.outputs[1], k.inputs[0])
        if nm: l.new(nm.outputs[0], g.inputs['Normal'])
        a = n.new('ShaderNodeAddShader'); l.new(p.outputs[0], a.inputs[0]); l.new(g.outputs[0], a.inputs[1]); last = a
        if mirror:
            geo = n.new('ShaderNodeNewGeometry'); r = n.new('ShaderNodeVectorMath'); r.operation = 'REFLECT'; i = n.new('ShaderNodeVectorMath'); i.operation = 'SCALE'; i.inputs[3].default_value = -1.; l.new(geo.outputs['Incoming'], i.inputs[0]); l.new(i.outputs[0], r.inputs[0]); l.new(nm.outputs[0] if nm else geo.outputs['Normal'], r.inputs[1])
            z = n.new('ShaderNodeSeparateXYZ'); l.new(r.outputs[0], z.inputs[0]); s = n.new('ShaderNodeMapRange'); s.inputs[1].default_value = -1.; l.new(z.outputs[2], s.inputs[0]); c = n.new('ShaderNodeValToRGB'); l.new(s.outputs[0], c.inputs[0]); e = c.color_ramp.elements; e.new(.5)
            for q, v in zip(e, CUBES[mirror[0]]): q.color = (*[(w/255)**2.2 for w in v], 1)
            f = n.new('ShaderNodeEmission'); l.new(c.outputs[0], f.inputs[0]); w = n.new('ShaderNodeMath'); w.operation = 'MULTIPLY'; w.inputs[0].default_value = .2; w.inputs[1].default_value = mirror[1]*2.; l.new(w.outputs[0], f.inputs[1])
            if t: l.new(t.outputs[1], w.inputs[0])
            last = n.new('ShaderNodeAddShader'); l.new(a.outputs[0], last.inputs[0]); l.new(f.outputs[0], last.inputs[1])
        l.new(last.outputs[0], n['Material Output'].inputs[0])

    def piece(self, name, merged):
        b = self.b; me = b.data.meshes.new(name); P = np.concatenate([(v[0] if k in self.both else stand_apart(v[0])).reshape(-1, 3) for k, v in merged.items()]).astype('f4'); n = len(P); T = n//3
        me.vertices.add(n); me.vertices.foreach_set('co', P.ravel()); me.loops.add(n); me.loops.foreach_set('vertex_index', np.arange(n, dtype='i4')); me.polygons.add(T); me.polygons.foreach_set('loop_start', np.arange(0, n, 3, dtype='i4'))
        me.polygons.foreach_set('material_index', np.concatenate([np.full(len(v[0]), i, 'i4') for i, v in enumerate(merged.values())])); me.polygons.foreach_set('use_smooth', np.ones(T, bool))
        u = me.uv_layers.new(name='U'); u.data.foreach_set('uv', np.concatenate([v[1].reshape(-1, 2) for v in merged.values()]).astype('f4').ravel())
        C = np.concatenate([v[2].reshape(-1, 3) for v in merged.values()]); c = me.color_attributes.new('C', 'FLOAT_COLOR', 'CORNER'); c.data.foreach_set('color', np.column_stack((C, np.ones(n))).astype('f4').ravel())
        me.update(calc_edges=True)
        face = lambda q: np.repeat(np.cross(q[:, 1]-q[:, 0], q[:, 2]-q[:, 0])[:, None], 3, 1)       # a card is lit from both sides here
        N = np.concatenate([(face(v[0]) if k in self.cutout else v[3]).reshape(-1, 3) for k, v in merged.items()]); me.normals_split_custom_set(N.astype('f4'))
        for k in merged: me.materials.append(self.material(k))
        self.data[name] = me

    def place(self, name, at=(0, 0, 0), yaw=0., scale=1.):
        o = self.b.data.objects.new(name, self.data[name]); o.location = at; o.rotation_euler = (0, 0, yaw); o.scale = np.broadcast_to(scale, 3).tolist(); self.s.collection.objects.link(o); return o

    def shoot(self, path, eye, aim, lens=28, size=(1500, 940), spp=24, exposure=0.):
        if os.environ.get('QUICK', '0') != '0': from . import quick; return quick.shoot(self, path, eye, aim, lens, size, exposure)          # seconds a view: lite/quick.py
        b = self.b; from mathutils import Vector
        for o in [o for o in b.data.objects if o.type == 'CAMERA']: b.data.objects.remove(o)
        c = b.data.cameras.new('c'); c.lens = lens; c.clip_end = 3000; c.clip_start = .05; o = b.data.objects.new('c', c); o.location = eye; o.rotation_euler = (Vector(aim)-Vector(eye)).to_track_quat('-Z', 'Y').to_euler(); self.s.collection.objects.link(o); self.s.camera = o
        r = self.s.render; r.resolution_x, r.resolution_y = size; self.s.cycles.samples = spp; self.s.view_settings.exposure = exposure; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 88; r.filepath = str(path); t = time.time(); b.ops.render.render(write_still=True); print('shot', path, round(time.time()-t, 1), 's', flush=True)
