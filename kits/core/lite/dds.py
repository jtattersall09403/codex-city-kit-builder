"""Sheets as Skyrim reads them: colour BC1 (BC3 with a cutout), normal BC3 with specular strength in alpha, all mips.

    python -m lite.dds IN_DIR OUT_DIR [name...]

IN_DIR holds name.png (sRGB, alpha when cut out), name_n.png (green running down, specular strength in alpha) and,
where it glows, name_g.png. A file whose source did not change is left alone. Colour mips are averaged in linear
light, normals as vectors, and a cutout keeps the share of its texels that pass the test at every size.
"""
import ctypes, hashlib, io, struct, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
_s = np.arange(256) / 255.
LIN = np.where(_s <= .04045, _s / 12.92, ((_s + .055) / 1.055) ** 2.4).astype('f4')


@lru_cache(None)
def _refine():
    """The kit's own block refiner: better end points for tangent normals and the specular mask."""
    src = ROOT / 'targets/skyrim-se/normalblocks.cpp'
    with tempfile.TemporaryDirectory() as t:
        so = Path(t) / 'n.so'
        subprocess.run(['g++', '-shared', '-fPIC', '-std=c++17', '-O3', str(src), '-o', str(so)], check=True)
        f = ctypes.CDLL(str(so)).refine
    f.argtypes, f.restype = [ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p], None
    return f


def _half(a):
    h, w = a.shape[:2]
    return a.reshape(h // 2, 2, w // 2, 2, -1).mean((1, 3)) if min(h, w) > 1 else a


def _srgb(a):
    return np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 1e-9) ** (1 / 2.4) - .055)


def encode(im, deep, refine=False):
    b = io.BytesIO()
    im.save(b, 'DDS', pixel_format='DXT5' if deep else 'DXT1')
    raw = b.getvalue()
    data = bytearray(raw[128:])
    if refine and im.width >= 4:
        px = np.ascontiguousarray(np.asarray(im.convert('RGBA')))
        _refine()(im.width, px.ctypes.data, ctypes.addressof(ctypes.c_char.from_buffer(data)))
    return bytearray(raw[:128]), bytes(data)


def write(src, dst, kind):
    im = Image.open(src)
    n = im.width
    assert n == im.height and n & (n - 1) == 0, src
    cut = kind == 'colour' and im.mode == 'RGBA'
    a = np.asarray(im.convert('RGBA'))
    if kind == 'normal':
        v = a[..., :3].astype('f4') / 127.5 - 1
        f = np.dstack((v / np.maximum(np.linalg.norm(v, axis=2, keepdims=True), 1e-4), a[..., 3:].astype('f4')))
    else:
        f = np.dstack((LIN[a[..., :3]], a[..., 3:].astype('f4')))
    share = (a[..., 3] > 127).mean()
    head, levels = None, []
    while True:
        if kind == 'normal':
            L = np.linalg.norm(f[..., :3], axis=2, keepdims=True).clip(1e-4, 1)
            px = np.dstack(((f[..., :3] / L + 1) * 127.5, f[..., 3:] * L))      # rough at a distance shines less
        else:
            px = np.dstack((_srgb(f[..., :3]) * 255, f[..., 3:]))
            if cut and f.shape[0] > 4:
                t = np.quantile(px[..., 3], 1 - share)
                px[..., 3] = np.clip(px[..., 3] * 127.5 / max(float(t), 8.), 0, 255)
        q = Image.fromarray(np.rint(px.clip(0, 255)).astype('u1'), 'RGBA')
        deep = cut or kind == 'normal'
        h, d = encode(q if deep else q.convert('RGB').convert('RGBA'), deep, kind == 'normal')
        head = head or h
        levels.append(d)
        if f.shape[0] == 1:
            break
        f = _half(f)
    for o, v in ((8, 0xa1007), (20, len(levels[0])), (28, len(levels)), (108, 0x401008)):
        struct.pack_into('<I', head, o, v)
    dst.write_bytes(head + b''.join(levels))
    return dst.name, n, 'BC3' if deep else 'BC1', dst.stat().st_size


def _job(a):
    src, dst, kind = a
    key = hashlib.sha1(src.read_bytes() + Path(__file__).read_bytes()).hexdigest()
    mark = dst.with_suffix('.key')
    if dst.exists() and mark.exists() and mark.read_text() == key:
        im = Image.open(dst)
        return dst.name, im.width, 'BC1' if dst.read_bytes()[84:88] == b'DXT1' else 'BC3', dst.stat().st_size
    r = write(src, dst, kind)
    mark.write_text(key)
    return r


def pack(src, dst, names=None):
    """Every sheet of a folder; returns {file: (pixels, format, bytes)}."""
    src, dst = Path(src), Path(dst)
    dst.mkdir(parents=True, exist_ok=True)
    names = names or sorted(p.stem for p in src.glob('*.png') if p.stem[-2:] not in ('_n', '_g'))
    jobs = [(src / f'{n}{s}.png', dst / f'{n}{s}.dds', k) for n in names for s, k in (('', 'colour'), ('_n', 'normal'), ('_g', 'colour')) if (src / f'{n}{s}.png').exists()]
    with ProcessPoolExecutor(4) as ex:
        return {a: (b, c, d) for a, b, c, d in ex.map(_job, sorted(jobs, key=lambda j: -j[0].stat().st_size))}


if __name__ == '__main__':
    for k, v in pack(sys.argv[1], sys.argv[2], sys.argv[3:] or None).items():
        print(k, *v)
