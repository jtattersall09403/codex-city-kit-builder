"""The quick drawer: the same picture of the same Stage in seconds. QUICK=1 before any look.py that draws with lite/show.py or lite/inside.py:

    QUICK=1 SIZE=2560x1600 python cities/show-<lane>/look.py ...         QUICK=8 gives smoother shade (rays a pixel, 4 when it says 1); QUICK_THREADS=2

Nothing else changes: `Stage.shoot` hands what stands in the open Blender scene (its meshes, sheets, lamps, sun and sky) to a small ray tracer, which keeps it for the next
view. One ray for each pixel, so every tile of a wide picture is sharp; soft shade, one bounce and the lamps. For your rounds and for `tools/closeup.py`. What it does not
draw: a material made of nodes of its own shows its plain colour, a glass bends nothing, and a lamp's shadow is hard. Needs g++, and the Embree that comes with `embreex`."""
import ctypes as ct
import hashlib
import math
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import numpy as np

SOURCE = Path(__file__).with_suffix('.cpp')
_lib = None


def embree():
    """The runtime: EMBREE says where, or the one inside embreex, or the system's."""
    for d in [os.environ.get('EMBREE', ''), *(str(Path(p)/'embreex.libs') for p in sys.path if p)]:
        d = Path(d) if d else None
        if d and d.is_file(): return d
        for f in sorted(d.glob('libembree4*.so*')) if d and d.is_dir() else []: return f
    return None


def lib(threads=None):
    """The tracer, compiled once for each version of it."""
    global _lib
    if _lib is None:
        e = embree(); key = hashlib.md5(SOURCE.read_bytes()+str(e).encode()).hexdigest()[:10]; so = Path(tempfile.gettempdir())/f'kit-quick-{os.getuid()}'/f'{key}.so'
        if not so.exists():
            so.parent.mkdir(exist_ok=True, mode=0o700); part = so.with_suffix(f'.{os.getpid()}')
            subprocess.run(['g++', '-std=c++17', '-shared', '-fPIC', '-march=native', '-O3', '-fopenmp', str(SOURCE), '-o', str(part), *([str(e), f'-Wl,-rpath,{e.parent}'] if e else ['-l:libembree4.so.4'])], check=True); os.replace(part, so)
        _lib = ct.CDLL(str(so))
    return _lib


def ptr(a): return ct.c_void_p(a.ctypes.data) if a is not None else None


class Drawing:
    """What stands there, as arrays. material(...) gives a number, mesh(...) lays triangles in it, build() once, then render() as often as you like."""
    def __init__(self, table, threads=None):
        """table [64,64,64,3] bytes: the display's colours over linear light from 2^-14 to 2^8, blue last."""
        self.keep = [np.ascontiguousarray(table)]; self.L = lib(); self.L.setup(int(threads or os.environ.get('QUICK_THREADS') or max(1, (os.cpu_count() or 2)//2)), ptr(self.keep[0])); self.L.clear()

    def material(self, colour, gloss=30., spec=.3, power=0., cut=False, both=False, water=False, pane=False, sheet=None, normal=None, glow=None, mirror=None, flame=None, additive=False):
        """sheet, normal, glow [h,w,4] bytes, first row at the foot, all of one size. mirror: three linear colours, down, level and up. flame [h,w,4]: linear light of its own."""
        h, w = (sheet if sheet is not None else flame).shape[:2] if sheet is not None or flame is not None else (0, 0)
        M = [None if a is None else np.ascontiguousarray(fit(a, h, w)) for a in (sheet, normal, glow)]; f = None if flame is None else np.ascontiguousarray(flame, 'f4'); self.keep += [*M, f]
        k = self.L.material(ptr(np.array([*colour[:3], gloss, spec, power, cut, both, water, pane], 'f4')), w, h, *map(ptr, M))
        if mirror is not None: self.L.mirror(k, ptr(np.array(mirror, 'f4')))
        if f is not None: self.L.flame(k, ptr(f), int(additive))
        return k

    def mesh(self, k, P, UV=None, C=None, N=None):
        d = np.zeros((len(P), 3, 11), 'f4'); d[..., :3] = P; d[..., 6:9] = 1. if C is None else C
        if N is not None: d[..., 3:6] = N
        if UV is not None: d[..., 9:] = UV
        self.L.mesh(ptr(d), len(P), k)

    def build(self):
        if self.L.build(): raise RuntimeError('quick: Embree could not take the scene')

    def render(self, eye, aim, lens, size, sun=((0, 0, 1), (0, 0, 0)), sky=((0, 0, 0),)*3, stop=.275, top=.55, inside=False, ambient=(0, 0, 0), gleam=1., lamps=(), exposure=0., rays=4):
        """sun: the way to it and its light. lamps: rows of place, light, shadow, beam, size, axis, face."""
        w, h = size; out = np.empty((h, w, 3), 'u1'); a = np.array(lamps, 'f4').reshape(-1, 13); W = np.array([*sun[0], *sun[1], *np.ravel(sky), stop, top, inside, *ambient, gleam if np.any(ambient) else 0.], 'f4')
        self.L.render(ptr(np.array([*eye, *aim, lens, 2.**exposure], 'f4')), ptr(W), ptr(a) if len(a) else None, len(a), w, h, int(rays), ptr(out)); return out


def fit(a, h, w):
    return a if a.shape[:2] == (h, w) else a[(np.arange(h)*a.shape[0]//h)[:, None], np.arange(w)*a.shape[1]//w]


# ---- from an open Blender scene
def table(S):
    """This Blender's own display colours, as the Stage has set them."""
    b, v = S.b, S.s.view_settings; s = b.data.scenes.new('quick'); s.view_settings.view_transform = v.view_transform; s.view_settings.look = v.look; f = s.render.image_settings; f.file_format = 'PNG'; f.color_mode = 'RGB'; f.color_depth = '8'; s.render.dither_intensity = 0.
    n = 64; g = np.exp2(np.linspace(-14., 8., n)); d = np.ones((n, n, n, 4), 'f4'); d[..., :3] = np.stack(np.meshgrid(g, g, g, indexing='ij'), -1); im = b.data.images.new('quick', n*n, n, float_buffer=True); im.pixels.foreach_set(d.ravel())
    with tempfile.TemporaryDirectory() as t:
        p = str(Path(t)/'t.png'); im.save_render(p, scene=s); q = b.data.images.load(p); a = pixels(q)[..., :3].reshape(n, n, n, 3).copy(); b.data.images.remove(q)
    b.data.images.remove(im); b.data.scenes.remove(s); return a


def pixels(im, flat=False):
    w, h = im.size; a = np.empty(w*h*4, 'f4'); im.pixels.foreach_get(a); a = a.reshape(h, w, 4); return a if flat else np.rint(a.clip(0, 1)*255).astype('u1')


def _image(sock):
    """The picture a socket is fed from, through whatever mixes stand between."""
    todo = [l.from_node for l in sock.links]; seen = 0
    while todo and seen < 12:
        n = todo.pop(0); seen += 1
        if n.type == 'TEX_IMAGE' and n.image: return n.image
        todo += [l.from_node for i in n.inputs for l in i.links]


def _material(S, D, m):
    from .show import CUBES
    k = next((q for q, v in S.mats.items() if v == m), m.name); N = m.node_tree.nodes if m.use_nodes else []; p = next((n for n in N if n.type == 'BSDF_PRINCIPLED'), None); skin = S.skins.get(k); bright = 0.; glow = None
    if p is None:                                                   # a flame card
        e = next((n for n in N if n.type == 'EMISSION'), None); im = _image(e.inputs[0]) if e else None; a = pixels(im, True) if im else np.array([[[*(e.inputs[0].default_value[:3] if e else (.5, .5, .5)), 1.]]], 'f4')
        return D.material((0, 0, 0), 3, .1, e.inputs[1].default_value if e else 0., both=True, flame=a, additive=any(n.type == 'ADD_SHADER' for n in N))
    base, em = p.inputs['Base Color'], p.inputs['Emission Color']; power = p.inputs['Emission Strength'].default_value; col = skin[1] if skin else base.default_value[:3]; gloss, spec = skin[2:4] if skin else (6., .3)
    sheet = normal = None; f = S.maps/(k+'.png') if S.maps else None
    if S.grey: col = (.5, .5, .5)
    elif f and f.exists():
        im = _image(base) or S.b.data.images.load(str(f)); sheet = pixels(im); q = f.with_name(k+'_n.png')
        if q.exists(): normal = pixels(S.b.data.images.load(str(q), check_existing=True))
    if power and not S.grey:
        im = _image(em); c = np.array(em.default_value[:3])
        if im and im.is_float: return D.material((0, 0, 0), 3, .1, power, both=True, flame=pixels(im, True))
        if im: glow, bright = pixels(im), power
        elif c.max() > 0: bright = power*c.max(); c = c/c.max(); glow = np.full((1, 1, 4), 255, 'u1'); glow[..., :3] = np.rint(255*np.where(c < .0031308, 12.92*c, 1.055*c**(1/2.4)-.055))
        if glow is not None and sheet is None: sheet = np.full((*glow.shape[:2], 4), 255, 'u1'); sheet[..., :3] = np.rint(255*np.clip(col, 0, 1)**np.float64(1/2.2))
    env = skin[4] if skin and len(skin) > 4 else None; mirror = 2*env[1]*(np.array(CUBES[env[0]])/255.)**2.2 if env else np.zeros((3, 3)) if skin and len(skin) > 4 else None
    return D.material(col, gloss, spec, bright, cut=(k in S.cutout or k in S.hard) and sheet is not None, both=k in S.both or k not in S.mats, water=k == 'water', pane=glow is not None, sheet=sheet, normal=normal, glow=glow, mirror=mirror)


def _arrays(me):
    """A Blender mesh as triangles: places, picture places, colours, normals and the number of the material."""
    me.calc_loop_triangles(); n = len(me.loop_triangles); g = lambda c, name, w, kind='f4', size=None: (lambda a: (c.foreach_get(name, a), a)[1])(np.empty((size or len(c))*w, kind))
    L = g(me.loop_triangles, 'loops', 3, 'i4').reshape(-1, 3); V = g(me.vertices, 'co', 3).reshape(-1, 3); P = V[g(me.loops, 'vertex_index', 1, 'i4')[L]]; N = g(me.corner_normals, 'vector', 3).reshape(-1, 3)[L]
    U = g(me.uv_layers.active.data, 'uv', 2).reshape(-1, 2)[L] if me.uv_layers.active else None; c = me.color_attributes.get('C'); C = None
    if c: C = g(c.data, 'color', 4).reshape(-1, 4)[:, :3]; C = C[L if c.domain == 'CORNER' else g(me.loops, 'vertex_index', 1, 'i4')[L]]
    return P, U, C, N, g(me.loop_triangles, 'material_index', 1, 'i4') if n else np.zeros(0, 'i4')


def take(S):
    """The Stage's scene in the tracer, made again only when something in it has moved."""
    S.b.context.view_layer.update(); O = [o for o in S.s.objects if o.type == 'MESH' and not o.hide_render]; key = hashlib.md5(repr([(o.data.name, len(o.data.vertices), [round(v, 5) for r in o.matrix_world for v in r]) for o in O]).encode()).hexdigest()
    if getattr(S, '_quick', (0,))[0] == key: return S._quick[1]
    D = Drawing(table(S)); mats, data = {}, {}
    for o in O:
        me = o.data
        if me.name not in data: data[me.name] = _arrays(me)
        P, U, C, N, I = data[me.name]; M = np.array(o.matrix_world, 'f4'); R = M[:3, :3]
        for i in np.unique(I):
            m = me.materials[i] if i < len(me.materials) else None
            if m is None: continue
            if m.name not in mats: mats[m.name] = _material(S, D, m)
            t = I == i; n = N[t] @ np.linalg.inv(R); D.mesh(mats[m.name], P[t] @ R.T+M[:3, 3], None if U is None else U[t], None if C is None else C[t], n/np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9))
    D.build(); S._quick = (key, D); return D


def light(S):
    """The Stage's sun, sky and lamps in the tracer's words."""
    suns, lamps = [], []
    for o in S.s.objects:
        if o.type != 'LIGHT' or o.hide_render: continue
        L, M = o.data, np.array(o.matrix_world); c = np.array(L.color)*L.energy; at, ax = M[:3, 3], -M[:3, 2]/np.linalg.norm(M[:3, 2])
        if L.type == 'SUN': suns.append((L.use_shadow, -ax, c/math.pi, L.specular_factor)); continue
        area = L.type == 'AREA'; size = max(.03, (L.size*.5 if area else L.shadow_soft_size)); lamps.append([*at, *(c/(math.pi**2 if area else 4*math.pi**2)), L.use_shadow, L.spot_size if L.type == 'SPOT' else 0., size, *ax, area])
    suns.sort(key=lambda s: (s[0], s[2].sum())); main = suns.pop() if suns and suns[-1][0] else (1, np.array((0, 0, 1.)), np.zeros(3)); fill = sum((s[2] for s in suns), np.zeros(3))/6; gleam = max((s[3] for s in suns), default=0.)
    n = S.s.world.node_tree.nodes; bg = next(q for q in n if q.type == 'BACKGROUND'); k = bg.inputs[1].default_value; r = next((q for q in n if q.type == 'VALTORGB'), None) if bg.inputs[0].links else None; stop, top = .275, .55
    if r: e = r.color_ramp.elements; top = e[-1].position; stop = e[1].position if len(e) > 2 else (e[0].position+top)/2; sky = [k*np.array(r.color_ramp.evaluate(z)[:3]) for z in (0., stop, top)]
    else: sky = [k*np.array(bg.inputs[0].default_value[:3])]*3
    return dict(sun=main[1:3], sky=sky, stop=stop, top=top, inside=not main[2].any(), ambient=fill, gleam=gleam, lamps=lamps)


def shoot(S, path, eye, aim, lens=28, size=(1500, 940), exposure=0.):
    t = time.time(); D = take(S); u = time.time(); q = int(os.environ.get('QUICK') or 1); I = D.render(eye, aim, lens, size, exposure=exposure, rays=4 if q == 1 else q, **light(S)); path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    try: from PIL import Image
    except ImportError:
        im = S.b.data.images.new('shot', size[0], size[1]); im.pixels.foreach_set(np.concatenate((I[::-1]/255., np.ones((*I.shape[:2], 1))), -1).astype('f4').ravel()); im.filepath_raw = str(path); im.file_format = 'JPEG'; im.save(); S.b.data.images.remove(im)
    else: Image.fromarray(I).save(path, quality=93, subsampling=0)
    print('quick', path, round(u-t, 1), 'and', round(time.time()-u, 1), 's', flush=True)
