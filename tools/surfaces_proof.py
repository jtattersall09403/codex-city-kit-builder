"""One material, as every kit has it, side by side at one scale and in one light: how the surfaces lane chose what the library calls.

    QUICK=4 python tools/surfaces_proof.py look OUT thatch [boards ...]        OUT/<name>.jpg, left to right as SHOWN[name] lists them
    python tools/surfaces_proof.py sheets OUT                                  the library's own sheets, once

A subject is a function that gives a Mesh, or `built('export/thorn', 'ThoInBench_dres_160')`: a model of a kit as its export branch holds it, read back
from the game file with its own sheets (fetch the branch first: git fetch --depth=1 --filter=blob:none origin export/<kit>)."""
import io
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/'kits/core'), str(ROOT/'tools')]
from lite import craft, mesh, readback  # noqa: E402

OUT = Path('.')
SKINS, CUT = {}, set()
_tree = {}


def git(*a): return subprocess.run(['git', '-C', str(ROOT), *a], capture_output=True, check=True).stdout


def tree(ref):
    if ref not in _tree: _tree[ref] = {p.rsplit('/', 1)[-1].lower(): p for p in git('ls-tree', '-r', '--name-only', ref).decode().splitlines() if '/LOD/' not in p}
    return _tree[ref]


def picture(ref, sheet, name):
    """A sheet of an export as the pictures a Stage reads; the normal map turned to run up, as Blender has it."""
    for tail in ('', '_n'):
        to = OUT/f'{name}{tail}.png'; src = tree(ref).get(sheet.split('\\')[-1]+tail+'.dds')
        if to.exists() or not src: continue
        im = Image.open(io.BytesIO(git('show', f'{ref}:{src}'))).convert('RGBA'); a = np.asarray(im).copy()
        if tail: a[..., 1] = 255-a[..., 1]
        Image.fromarray(a).save(to)


def built(branch, *models):
    """The models of an export as one Mesh, each where its own zero is."""
    def make():
        ref, m = 'origin/'+branch, mesh.Mesh()
        for w in models:
            p = OUT/'nif'/f'{w}.nif'; p.parent.mkdir(exist_ok=True)
            if not p.exists(): p.write_bytes(git('show', f"{ref}:{tree(ref)[('' if w.lower().startswith('gid') else 'arg')+w.lower()+'.nif']}"))
            for s in readback.dressed(p):
                k = branch.split('/')[-1]+'_'+(s['sheet'].split('\\')[-1] or 'none'); picture(ref, s['sheet'], k); SKINS[k] = (1., (.5, .45, .4), s['gloss'], s['spec'])
                if s['cut'] is not None: CUT.add(k)
                i = s['I']; uv = s['UV'].copy(); uv[:, 1] = 1-uv[:, 1]; m.tris(k, s['P'][i], uv[i], s['C'][i]*s['tint'], s['N'][i])
        return m
    return make


def tall(made, x0=None, x1=None, y0=None, y1=None, z0=None, z1=None):
    """Only what lies in a box: a corner of a house held against another."""
    def make():
        m, q = made(), mesh.Mesh()
        for k, parts in m.parts.items():
            for P, UV, C, N in parts:
                c = P.mean(1); ok = np.ones(len(P), bool)
                for a, lo, hi in ((0, x0, x1), (1, y0, y1), (2, z0, z1)): ok &= (c[:, a] >= (lo if lo is not None else -1e9)) & (c[:, a] <= (hi if hi is not None else 1e9))
                if ok.any(): q.parts.setdefault(k, []).append((P[ok], UV[ok], C[ok], N[ok]))
        return q
    return make


def count(m): return sum(len(p[0]) for v in m.parts.values() for p in v)


def draw(name, subjects, eye=(0, -1., .35), gap=.3, size=(2000, 800), turn=0., sun=(42, 215), skins=None, lens=70, wall=False):
    """Every subject on one floor in a row along x, seen from the way `eye` points, all whole in the picture."""
    from lite.show import Stage
    made = [f() if callable(f) else f for f in subjects]; K = {**SKINS, **(skins or {}), 'floor': (3., (.34, .33, .31), 12, .1)}
    S = Stage(K, cutout=CUT, maps=OUT, sun=sun, sky=1.1); x = 0.; spots = []
    for i, m in enumerate(made):
        t = turn[i] if np.ndim(turn) else turn; q = mesh.Mesh().add(m, yaw=t); lo, hi = map(np.array, q.bounds()); S.piece(f's{i}', q.merged()); S.place(f's{i}', (x-lo[0], -(lo[1]+hi[1])/2, -lo[2])); spots.append((x, x+hi[0]-lo[0], hi[1]-lo[1], hi[2]-lo[2])); x += hi[0]-lo[0]+gap
    x -= gap; h, d = max(s[3] for s in spots), max(s[2] for s in spots); g = mesh.Mesh(); g.quad('floor', (-60, -60, 0), (60+x, -60, 0), (60+x, 60, 0), (-60, 60, 0))
    if wall: g.quad('floor', (-60, d/2+.05, 0), (60+x, d/2+.05, 0), (60+x, d/2+.05, 40), (-60, d/2+.05, 40))
    S.piece('g', g.merged()); S.place('g'); aim = np.array([x/2, 0, h/2]); e = craft.unit(np.array(eye, float))
    C = np.array([(a, b, c) for s in spots for a in s[:2] for b in (-s[2]/2, s[2]/2) for c in (0, s[3])]); far = max(x, h)*3
    for _ in range(30):
        E = aim+e*far; f = -e; r = craft.unit(np.cross(f, (0, 0, 1))); u = np.cross(r, f); D = C-E; z = D @ f; X, Y = D @ r/z, D @ u/z; aim = aim+far*(r*(X.min()+X.max())/2+u*(Y.min()+Y.max())/2)
        far *= max((X.max()-X.min())/2, (Y.max()-Y.min())/2*size[0]/size[1])*1.04/(18/lens)
    S.shoot(OUT/f'{name}.jpg', tuple(aim+e*far), tuple(aim), lens, size); print(name, [count(m) for m in made], [tuple(round(float(v), 2) for v in (s[1]-s[0], *s[2:])) for s in spots], flush=True)
