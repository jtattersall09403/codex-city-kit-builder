"""Game files: models by the shared writer, sheets as DDS. Nothing here is committed."""
import json, time
from pathlib import Path
import skins
from skins import SKINS, CUTOUT
from lite import nif, dds

FOLDER = 'Argonia\\Thorn'; WORK = Path(__file__).resolve().parents[3]/'work/Thorn'; NIFS = WORK/'Data/meshes/Argonia/Thorn'; DDS = WORK/'Data/textures/Argonia/Thorn'; LOD = WORK/'LOD/meshes/Argonia/Thorn'
SOLID = dict(wood='wood', timber='wood', metal='metal', fibre='cloth', bark='wood', thatch='cloth', weave='cloth', cloth='cloth', wares='wood', leaf='cloth', gilt='metal', land='dirt', mud='dirt')
LOOKS = {k: dict(sheet=k, gloss=float(v[2]), spec=float(v[3]), env=v[4] if len(v) > 4 else None, cutout=k in CUTOUT, two=k in CUTOUT and k != 'worn', glow=1. if k == 'openings' else 0., solid=SOLID.get(k, 'stone'), tint=(1., .82, .52) if k == 'gilt' else (1., 1., 1.)) for k, v in SKINS.items()}
LOOKS['openings']['glow'] = 0.; LOOKS.update({k: {**LOOKS[v], 'glow': 1.} for k, v in skins.GLASS.items()})          # only lit glass glows
UNSEEN = {'water', 'land'}      # water is a held surface at the reserved spot; land is the world's own


def textures(used):
    import paint; late = paint.old(WORK/'maps', sorted({skins.GLASS.get(k, k) for k in used}))
    if late: raise SystemExit(f"these sheets are older than their recipes, paint them again: python paint.py {WORK/'maps'} {' '.join(late)}")
    n = dds.pack(WORK/'maps', DDS, sorted({skins.GLASS.get(k, k) for k in used})); [f.unlink() for f in DDS.glob('*.dds') if f.name not in n]; return sum(v[2] for v in n.values()), len(n)


def write(p, lod, bases):
    t = time.time(); rows = []; used = set()
    for d in (NIFS, LOD): d.mkdir(parents=True, exist_ok=True)
    for key, b in bases.items():
        if b.get('stand_in'): continue
        m = p.pieces[key[6:]]; parts = {k: v for k, v in m.merged().items() if k not in UNSEEN}; used |= set(parts); rows.append(dict(path=NIFS/f'{key}.nif', name=key, parts=parts, boxes=m.boxes, hulls=m.hulls, **({'goods': False} if key[6:].startswith(('House_', 'Mark_')) else {}), big=key[6:].startswith(('House_', 'Mark_', 'SaltriceQueen'))))          # each a whole building
    for k, m in lod.items(): rows.append(dict(path=LOD/f'ARGTho{k}_lod_0.nif', name=k, far=True, parts={a: b for a, b in m.merged().items() if a not in UNSEEN}))
    keep = {r['path'].name for r in rows}; [f.unlink() for d in (NIFS, LOD) for f in d.glob('ARGTho*.nif') if f.name not in keep]
    n = nif.write(rows, FOLDER, LOOKS); size, made = textures(used); print(len(rows), 'models', sum(v['triangles'] for v in n.values()), 'triangles', len({skins.GLASS.get(k, k) for k in used}), 'sheets', round(size/1e6), 'MB,', made, 'files;', round(time.time()-t, 1), 's'); return n
