"""blender -b -P ts_render.py -- OUTDIR VIEW[,VIEW] [width] [samples] [clay] [dusk] [clean]
Every render shows the exported triangles, game-size maps and vertex colours; only the light is Blender's."""
import bpy, sys, json, os
from math import atan, radians
from pathlib import Path
import numpy as np
from mathutils import Vector
args = sys.argv[sys.argv.index('--') + 1:]
out, views = Path(args[0]), args[1].split(',')
W = int(args[2]) if len(args) > 2 else 1280
SPP = int(args[3]) if len(args) > 3 else 24
clay, dusk = 'clay' in args, 'dusk' in args
CLEAN = 'clean' in args       # no stand-in trees and no stand-in furniture: the pictures a hand-over carries
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2] / 'work/ts'
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
data = np.load(ROOT / (os.environ.get('SCENE', 'scene') + '.npz'))
M = ROOT / 'maps'


def material(name, group):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    N, L = mat.node_tree.nodes, mat.node_tree.links
    b = N['Principled BSDF']
    if name == 'water':
        b.inputs['Base Color'].default_value = (.012, .035, .032, 1)
        b.inputs['Roughness'].default_value = .06
        n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 160; n.inputs['Detail'].default_value = 4
        u = N.new('ShaderNodeBump'); u.inputs['Strength'].default_value = .10; u.inputs['Distance'].default_value = .3
        L.new(n.outputs[0], u.inputs['Height']); L.new(u.outputs[0], b.inputs['Normal'])
        return mat
    vc = N.new('ShaderNodeVertexColor'); vc.layer_name = 'C'
    mul = N.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = 1
    L.new(vc.outputs[0], mul.inputs[7])
    L.new(mul.outputs[2], b.inputs['Base Color'])
    file = M / ('soil.png' if name == 'land' else f'{name}.png')
    if clay:
        mul.inputs[6].default_value = (.55, .53, .5, 1)
        b.inputs['Roughness'].default_value = .9
    if file.exists() and not (clay and name not in ('vine', 'hide', 'leaf', 'blade')):
        t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(str(file))
        L.new(t.outputs[0], mul.inputs[6])
        if name == 'land':          # the preview's own ground: laid on from three sides, so that a steep bank is not drawn out, and broken up by a slow noise
            t.projection, t.projection_blend = 'BOX', .35
            tc, vm = N.new('ShaderNodeNewGeometry'), N.new('ShaderNodeVectorMath'); vm.operation = 'SCALE'; vm.inputs['Scale'].default_value = .27
            L.new(tc.outputs['Position'], vm.inputs[0]); L.new(vm.outputs[0], t.inputs['Vector'])
            u = N.new('ShaderNodeBump'); u.inputs['Strength'].default_value = .5; u.inputs['Distance'].default_value = .06
            L.new(t.outputs[0], u.inputs['Height']); L.new(u.outputs[0], b.inputs['Normal'])
        if name in ('vine', 'hide', 'leaf', 'blade'):
            c = N.new('ShaderNodeMath'); c.operation = 'GREATER_THAN'; c.inputs[1].default_value = .5
            L.new(t.outputs[1], c.inputs[0]); L.new(c.outputs[0], b.inputs['Alpha'])
            b.inputs['Transmission Weight'].default_value = 0
            b.inputs['Roughness'].default_value = .6
    elif not clay:
        mul.inputs[6].default_value = dict(bark=(.10, .075, .05, 1), rock=(.12, .115, .10, 1), plain=(.55, .55, .55, 1)).get(name, (.3, .3, .3, 1))
        b.inputs['Roughness'].default_value = .85
        if name in ('land', 'rock', 'bark'):
            n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = dict(land=.45, rock=1.1, bark=1.6)[name]; tc = N.new('ShaderNodeTexCoord'); L.new(tc.outputs['Object'], n.inputs['Vector']); n.inputs['Detail'].default_value = 8
            r = N.new('ShaderNodeValToRGB')
            cols = dict(land=((.022, .034, .008, 1), (.075, .066, .030, 1)), rock=((.035, .045, .018, 1), (.15, .135, .11, 1)), bark=((.05, .045, .025, 1), (.20, .16, .11, 1)))[name]
            r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = cols
            r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = .35, .7
            L.new(n.outputs[0], r.inputs[0]); L.new(r.outputs[0], mul.inputs[6])
            u = N.new('ShaderNodeBump'); u.inputs['Strength'].default_value = .7; u.inputs['Distance'].default_value = .12
            L.new(n.outputs[0], u.inputs['Height']); L.new(u.outputs[0], b.inputs['Normal'])
    nf = M / ('soil_n.png' if name == 'land' else f'{name}_n.png')
    if nf.exists() and not clay and name != 'land':
        t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(str(nf)); t.image.colorspace_settings.name = 'Non-Color'
        t.image.alpha_mode = 'CHANNEL_PACKED'
        s = N.new('ShaderNodeSeparateColor'); L.new(t.outputs[0], s.inputs[0])
        inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1; L.new(s.outputs[1], inv.inputs[1])
        c = N.new('ShaderNodeCombineColor'); L.new(s.outputs[0], c.inputs[0]); L.new(inv.outputs[0], c.inputs[1]); L.new(s.outputs[2], c.inputs[2])
        n = N.new('ShaderNodeNormalMap'); n.uv_map = 'UV'; L.new(c.outputs[0], n.inputs['Color']); L.new(n.outputs[0], b.inputs['Normal'])
        if name in ('vine', 'hide'):          # a leaf is lit from whichever side it is seen
            ge = N.new('ShaderNodeNewGeometry'); dt = N.new('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'; sg = N.new('ShaderNodeMath'); sg.operation = 'SIGN'; sc = N.new('ShaderNodeVectorMath'); sc.operation = 'SCALE'
            L.new(n.outputs[0], dt.inputs[0]); L.new(ge.outputs['Incoming'], dt.inputs[1]); L.new(dt.outputs['Value'], sg.inputs[0]); L.new(n.outputs[0], sc.inputs[0]); L.new(sg.outputs[0], sc.inputs['Scale']); L.new(sc.outputs[0], b.inputs['Normal'])
        # specular strength in alpha: wet stone is smoother
        r = N.new('ShaderNodeMapRange'); r.inputs[1].default_value = .1; r.inputs[2].default_value = .9; r.inputs[3].default_value = .8; r.inputs[4].default_value = .2
        L.new(t.outputs[1], r.inputs[0]); L.new(r.outputs[0], b.inputs['Roughness'])
    g = M / f'{name}_g.png'
    if g.exists() and not clay:
        t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(str(g))
        L.new(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.6 if dusk else 1.1
    if name not in ('vine', 'hide', 'leaf', 'blade', 'bark', 'plain', 'land'):          # a face is drawn from its front alone, as the game draws it
        o = N['Material Output'].inputs[0]; mx = N.new('ShaderNodeMixShader'); ge = N.new('ShaderNodeNewGeometry'); L.new(ge.outputs['Backfacing'], mx.inputs[0])
        L.new(o.links[0].from_socket, mx.inputs[1]); L.new(N.new('ShaderNodeBsdfTransparent').outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o)
    return mat


def stand_apart():
    """A sheet doubled back to back: a ray that passes the one would miss the other, lying in the same place, so each of the two stands a millimetre proud. Nothing else moves, or a line of sky would show at every edge."""
    keys = [k for k in data.files if k != 'trees' and k.split(':')[1] not in ('leaf', 'blade', 'land', 'bark')]; A = [data[k] for k in keys]
    P = np.concatenate([a[..., :3] for a in A]).astype(float); n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    up = np.take_along_axis(n, np.abs(n).argmax(1)[:, None], 1)[:, 0] > 0; _, k = np.unique(np.round(P.mean(1) * 500).astype(int), axis=0, return_inverse=True); k = k.ravel()
    P += .001 * (n * ((np.bincount(k, up) > 0) & (np.bincount(k, ~up) > 0))[k][:, None])[:, None]; at = 0; out = {}
    for q, a in zip(keys, A):
        a = a.copy(); a[..., :3] = P[at:at + len(a)]; at += len(a); out[q] = a
    return out


apart = stand_apart()
trees = {}
mats = {}
for key in data.files:
    if key == 'trees':
        continue
    group, name = key.split(':')
    if CLEAN and (group[:4] == 'tree' or name in ('leaf', 'blade', 'bark', 'plain')):
        continue
    a = data[key]
    if clay and group == 'nature' and name in ('leaf', 'blade'):
        continue
    n = len(a)
    a = apart.get(key, a)
    f = a.reshape(-1, 11)
    me = bpy.data.meshes.new(key)
    me.vertices.add(3 * n); me.loops.add(3 * n); me.polygons.add(n)
    me.vertices.foreach_set('co', f[:, :3].ravel())
    me.loops.foreach_set('vertex_index', np.arange(3 * n, dtype='i4'))
    me.polygons.foreach_set('loop_start', np.arange(0, 3 * n, 3, dtype='i4'))
    uv = me.uv_layers.new(name='UV')
    q = f[:, 6:8].copy(); q[:, 1] = 1 - q[:, 1]
    uv.data.foreach_set('uv', q.ravel().astype('f4'))
    ca = me.color_attributes.new('C', 'FLOAT_COLOR', 'CORNER')
    ca.data.foreach_set('color', np.column_stack((f[:, 8:11], np.ones(3 * n))).ravel().astype('f4'))
    me.update()
    me.normals_split_custom_set(f[:, 3:6].astype('f4'))
    me.materials.append(mats.setdefault(name, None) or mats.__setitem__(name, material(name, group)) or mats[name])
    if group[:4] == 'tree':
        trees.setdefault(int(group[4:]), []).append(me)
        continue
    ob = bpy.data.objects.new(key, me)
    S.collection.objects.link(ob)

grown = []
for k, x, y, z, yaw, s, wild in data['trees']:
    for me in trees.get(int(k), ()):
        ob = bpy.data.objects.new('t', me); ob.location = (x, y, z); ob.rotation_euler = (0, 0, yaw); ob.scale = (s, s, s)
        S.collection.objects.link(ob)
        if wild:
            grown.append((ob, x, y))

w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True
bg = w.node_tree.nodes['Background']
sky = w.node_tree.nodes.new('ShaderNodeTexSky')
sky.sky_type = 'NISHITA'; sky.sun_disc = False
sky.sun_elevation = radians(4 if dusk else 24); sky.sun_rotation = radians(100)
sky.air_density = 1.3; sky.dust_density = 1.2
w.node_tree.links.new(sky.outputs[0], bg.inputs[0])
bg.inputs[1].default_value = .85 if dusk else .33
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = .5 if dusk else 11; sun.color = (.8, .7, 1) if dusk else (1, .85, .64); sun.angle = .02
so = bpy.data.objects.new('sun', sun); S.collection.objects.link(so)
so.rotation_euler = Vector((-.62, .50, -.52)).to_track_quat('-Z', 'Y').to_euler()
if not clay:
    for p in json.loads((ROOT / 'lamps.json').read_text()):
        l = bpy.data.lights.new('l', 'POINT'); l.energy = 420 if dusk else 190; l.color = (1, .56, .22); l.shadow_soft_size = .12
        o = bpy.data.objects.new('l', l); o.location = p; S.collection.objects.link(o)
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'kits/core'))
    from lite import fire       # drawn flames are stand-ins too
    CLEAN or fire.draw(bpy, json.loads((ROOT / 'fires.json').read_text()))
S.render.engine = 'CYCLES'
S.cycles.device = 'CPU'; S.cycles.samples = SPP; S.cycles.use_denoising = True; S.cycles.use_adaptive_sampling = True
S.cycles.max_bounces = 5; S.cycles.transparent_max_bounces = 12; S.cycles.use_light_tree = True
S.cycles.sample_clamp_indirect = 4
S.render.use_persistent_data = True
S.view_settings.exposure = .35; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'
S.view_settings.exposure = float(os.environ.get('EV', 0))
S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 90
cam = bpy.data.cameras.new('cam'); co = bpy.data.objects.new('cam', cam); S.collection.objects.link(co); S.camera = co
cam.clip_end = 2000
if not clay:
    S.view_layers[0].use_pass_mist = True
    w.mist_settings.start = 60; w.mist_settings.depth = 330; w.mist_settings.falloff = 'LINEAR'
    S.use_nodes = True
    t = S.node_tree; t.nodes.clear()
    rl, mx, co_ = t.nodes.new('CompositorNodeRLayers'), t.nodes.new('CompositorNodeMixRGB'), t.nodes.new('CompositorNodeComposite')
    mm = t.nodes.new('CompositorNodeMath'); mm.operation = 'MULTIPLY'; mm.inputs[1].default_value = .62
    mx.inputs[2].default_value = (.40, .50, .50, 1) if not dusk else (.13, .13, .22, 1)
    t.links.new(rl.outputs['Mist'], mm.inputs[0]); t.links.new(mm.outputs[0], mx.inputs[0]); t.links.new(rl.outputs['Image'], mx.inputs[1]); t.links.new(mx.outputs[0], co_.inputs[0])
V = json.loads(Path(os.environ.get('VIEWS', HERE / 'ts_views.json')).read_text())
for v in views:
    eye, at, lens = V[v][:3]
    asp = V[v][3] if len(V[v]) > 3 else 1.5
    if lens < 0:
        cam.type = 'ORTHO'; cam.ortho_scale = -lens
    else:
        cam.type = 'PERSP'; cam.lens = lens
    co.location = eye
    co.rotation_euler = (Vector(at) - Vector(eye)).to_track_quat('-Z', 'Y').to_euler()
    # the hour that lights this side: the sun comes over the shoulder, never from the north
    h = np.arctan2(at[1] - eye[1], at[0] - eye[0])
    if lens > 0:
        q = max((h + radians(39), h - radians(39)), key=np.sin)
        q = q if np.sin(q) > -.25 else max((h + radians(90), h - radians(90)), key=np.sin)
        so.rotation_euler = Vector((.8 * np.cos(q), .8 * np.sin(q), -.52)).to_track_quat('-Z', 'Y').to_euler()
        sky.sun_rotation = radians(90) - (q + np.pi)
    # nothing wild stands between the eye and the city
    D = np.array(at[:2]) - np.array(eye[:2]); L = np.hypot(*D); D = D / L
    for ob, x, y in grown:
        u, q = (x - eye[0]) * D[0] + (y - eye[1]) * D[1], abs(-(x - eye[0]) * D[1] + (y - eye[1]) * D[0])
        ob.hide_render = bool(-5 < u < L - 6 and q < u * 16 / lens + 9 and L > 60 or (u ** 2 + q ** 2 < 100))
    w.mist_settings.start = L + 45 if L > 60 else 60
    S.render.resolution_x, S.render.resolution_y = W, round(W / asp)
    S.render.filepath = str(out / f'{v}.jpg')
    bpy.ops.render.render(write_still=True)
