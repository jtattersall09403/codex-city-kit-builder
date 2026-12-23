"""Painted sheets as Skyrim SE textures: BC1 colour, BC3 where a cutout needs it, BC3 normal with green running down
and specular strength in alpha. Every smaller copy is stored. A sheet is rewritten only when its picture changes.

    dds.sheets({'lime': 2048, 'glass': 1024}, maps_folder, texture_folder, cutouts=set(), glow={'glass'})
"""
import hashlib, struct
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image


def _file(levels, w, h, four):
    size = len(levels[0]); flags = 0x1007 | 0x20000 | 0x80000
    return b'DDS '+struct.pack('<7I44x', 124, flags, h, w, size, 0, len(levels))+struct.pack('<2I4s5I', 32, 4, four, 0, 0, 0, 0, 0)+struct.pack('<4I4x', 0x401008, 0, 0, 0)+b''.join(levels)


def _mips(a, linear):
    """Halved in linear light for colour, straight for data."""
    out = [a]
    while min(a.shape[:2]) > 1:
        a = a[:a.shape[0]//2*2, :a.shape[1]//2*2]; a = a.reshape(a.shape[0]//2, 2, a.shape[1]//2, 2, -1).mean((1, 3)); out.append(a)
    if linear: out = [np.dstack((np.where(x[..., :3] <= .0031308, x[..., :3]*12.92, 1.055*np.maximum(x[..., :3], 1e-9)**(1/2.4)-.055), x[..., 3:])) for x in out]
    else:
        for x in out: v = x[..., :3]*2-1; v /= np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-6); x[..., :3] = v*.5+.5
    return out


def _pack(levels, kind):
    L = []
    for x in levels:
        im = Image.fromarray(np.rint(np.clip(x, 0, 1)*255).astype('u1'), 'RGBA' if x.shape[2] == 4 else 'RGB').convert('RGBA'); w, h = im.size
        if w < 4 or h < 4: im = im.resize((max(w, 4), max(h, 4)), Image.NEAREST)
        L.append(im.tobytes('bcn', (1 if kind == b'DXT1' else 3,)))
    return _file(L, levels[0].shape[1], levels[0].shape[0], kind)


def _one(q):
    src, dst, size, kind, flip = q; im = Image.open(src); im = im if im.size == (size, size) else im.resize((size, size), Image.BOX if im.size[0] % size == 0 else Image.LANCZOS); a = np.asarray(im.convert('RGBA' if im.mode == 'RGBA' else 'RGB'), 'f4')/255
    if flip: a = a.copy(); a[..., 1] = 1-a[..., 1]; lv = _mips(a, False)
    else: a = a.copy(); c = a[..., :3]; a[..., :3] = np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4); lv = _mips(a, True)
    dst.write_bytes(_pack(lv, kind)); return dst.stat().st_size


def sheets(sizes, maps, out, cutouts=(), glow=(), jobs=4):
    """Returns {file: bytes}."""
    maps, out = Path(maps), Path(out); out.mkdir(parents=True, exist_ok=True); todo = []; done = {}; me = Path(__file__).read_bytes()
    for k, size in sizes.items():
        for end, kind, flip in (('', b'DXT5' if k in cutouts else b'DXT1', False), ('_n', b'DXT5', True), *((('_g', b'DXT1', False),) if k in glow else ())):
            s, d = maps/f'{k}{end}.png', out/f'{k}{end}.dds'; key = hashlib.sha1(me+s.read_bytes()+f'{size}{kind}'.encode()).hexdigest(); mark = maps/f'{k}{end}.dds.key'
            if not d.exists() or not mark.exists() or mark.read_text() != key: todo.append(((s, d, size, kind, flip), mark, key))
            done[d.name] = d
    with ProcessPoolExecutor(jobs) as ex:
        for _, (q, mark, key) in zip(ex.map(_one, [t[0] for t in todo]), todo): mark.write_text(key)
    return {k: d.stat().st_size for k, d in done.items()}
