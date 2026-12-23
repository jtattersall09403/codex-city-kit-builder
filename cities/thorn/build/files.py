"""Game files: models by the shared writer, sheets as DDS. Nothing here is committed."""
import json, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import struct
import numpy as np
from PIL import Image
import skins
from skins import SKINS, CUTOUT
from lite import nif

FOLDER = 'Argonia\\Thorn'; WORK = Path(__file__).resolve().parents[3]/'work/Thorn'; NIFS = WORK/'Data/meshes/Argonia/Thorn'; DDS = WORK/'Data/textures/Argonia/Thorn'; LOD = WORK/'LOD/meshes/Argonia/Thorn'
SOLID = dict(wood='wood', bark='wood', thatch='cloth', weave='cloth', cloth='cloth', sail='cloth', leaf='cloth', gilt='metal', land='dirt', mud='dirt')
LOOKS = {k: dict(sheet=k, gloss=float(v[2]), spec=float(v[3]), cutout=k in CUTOUT, two=k in CUTOUT, glow=1. if k == 'openings' else 0., solid=SOLID.get(k, 'stone'), tint=(1., .82, .52) if k == 'gilt' else (1., 1., 1.)) for k, v in SKINS.items()}
UNSEEN = {'water', 'land'}      # water is a held surface at the reserved spot; land is the world's own


def head(n, code, size, mips):
    return b'DDS '+struct.pack('<7I44x', 124, 0xA1007, n, n, size, 0, mips)+struct.pack('<II4s20x', 32, 4, code)+struct.pack('<I16x', 0x401008)


def sheet(src, dst, kind):
    """kind: colour, cutout, normal or glow. Every smaller copy is averaged in light, a cutout keeps its cover."""
    im = np.asarray(Image.open(src).convert('RGBA')).astype('f4')/255; n = im.shape[0]; out = []; five = kind in ('cutout', 'normal')
    if kind == 'normal': im = im.copy(); im[..., 1] = 1-im[..., 1]          # the game's green runs down
    rgb = im[..., :3] if kind == 'normal' else im[..., :3]**2.2; a = im[..., 3]; cover = (a > .5).mean(); size = n
    while True:
        v = rgb*2-1 if kind == 'normal' else rgb
        c = (v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-6)*.5+.5) if kind == 'normal' else v**(1/2.2); b = a
        if kind == 'cutout' and size < n and 0 < cover < 1: t = np.quantile(a, 1-cover); b = np.clip(a*(.5/max(t, .02)), 0, 1)
        q = Image.fromarray(np.rint(np.dstack((c, b if five else np.ones_like(b))).clip(0, 1)*255).astype('u1'), 'RGBA')
        if size < 4: q = q.resize((4, 4), 0)
        out.append(q.tobytes('bcn', (3 if five else 1,)))
        if size == 1: break
        size //= 2; half = lambda z: z.reshape(size, 2, size, 2, *z.shape[2:]).mean((1, 3)); rgb, a = half(rgb), half(a)
    dst.write_bytes(head(n, b'DXT5' if five else b'DXT1', len(out[0]), len(out))+b''.join(out)); return dst.stat().st_size


def textures(used):
    DDS.mkdir(parents=True, exist_ok=True); M = WORK/'maps'; jobs = []
    for k in sorted(used): jobs += [(M/f'{k}.png', DDS/f'{k}.dds', 'cutout' if k in CUTOUT else 'colour'), (M/f'{k}_n.png', DDS/f'{k}_n.dds', 'normal')]+([(M/f'{k}_g.png', DDS/f'{k}_g.dds', 'glow')] if LOOKS[k]['glow'] else [])
    jobs = [j for j in jobs if not j[1].exists() or j[1].stat().st_mtime < j[0].stat().st_mtime]
    with ThreadPoolExecutor(4) as ex: list(ex.map(lambda j: sheet(*j), jobs))
    return sum(f.stat().st_size for f in DDS.glob('*.dds')), len(jobs)


def write(p, lod, bases):
    t = time.time(); rows = []; used = set()
    for d in (NIFS, LOD): d.mkdir(parents=True, exist_ok=True)
    for key, b in bases.items():
        if b.get('stand_in'): continue
        m = p.pieces[key[6:]]; parts = {k: v for k, v in m.merged().items() if k not in UNSEEN}; used |= set(parts); rows.append(dict(path=NIFS/f'{key}.nif', name=key, parts=parts, boxes=m.boxes, hulls=m.hulls))
    for k, m in lod.items(): rows.append(dict(path=LOD/f'ARGTho{k}_lod_0.nif', name=k, far=True, parts={a: b for a, b in m.merged().items() if a not in UNSEEN}))
    keep = {r['path'].name for r in rows}; [f.unlink() for d in (NIFS, LOD) for f in d.glob('ARGTho*.nif') if f.name not in keep]
    n = nif.write(rows, FOLDER, LOOKS); size, made = textures(used); print(len(rows), 'models', sum(v['triangles'] for v in n.values()), 'triangles', len(used), 'sheets', round(size/1e6), 'MB,', made, 'new;', round(time.time()-t, 1), 's'); return n
