"""Optional cutout materials. Atlas selection governs all downstream transfer.

KIT_PROFILE=game KIT_LEAFCARDS=1 keeps the ordinary Ivy/reed sheet.
KIT_RICECARDS=1 additionally requests the independent saltrice sheet.
The ordinary materials/index.json is deliberately never changed.
"""
from contextlib import contextmanager
import json
import os
from pathlib import Path

KEY='leafcards'
KEYS=(KEY,'ricecards')
FLAGS={KEY:'KIT_LEAFCARDS','ricecards':'KIT_RICECARDS'}


def requested_keys():
    active=set()
    for key,flag in FLAGS.items():
        value=os.getenv(flag,'0')
        if value not in ('0','1'):
            raise ValueError(f'Set {flag} to 0 or 1')
        if value=='1':
            if os.getenv('KIT_PROFILE','source')!='game':
                raise ValueError(f'{flag}=1 requires KIT_PROFILE=game')
            active.add(key)
    return active


def requested():
    """Legacy boolean selection of architectural foliage."""
    return KEY in requested_keys()


def active(model):
    surfaces=model['surfaces']
    selected=set(KEYS)&surfaces.keys()
    for key in KEYS:
        if key in selected and surfaces[key]!=[1.]:
            raise ValueError(f'Invalid {key} sheet scale')
        if key not in selected and any(m==key for p in model['pieces'].values()
                for lod in ('0','1') for m,_,_ in p.get(lod,())):
            raise ValueError(f'Masked geometry needs {key} in the surface table')
    return selected


def enabled(model):
    """Legacy boolean: use active() for transfer of the complete atlas."""
    return KEY in active(model)


def installed_keys():
    path=Path('atlas/city.json')
    return active(json.loads(path.read_bytes())) if path.is_file() else set()


def installed():
    return KEY in installed_keys()


@contextmanager
def bindings(active):
    """Scope the registries together; boolean retains the original leaf-only API."""
    import finish,relief,soiling
    selected={KEY} if active is True else set() if active is False else set(active)
    if selected-set(KEYS):
        raise ValueError('Unknown cutout material')
    tables=(finish.profiles,relief.lookup,soiling.MATERIALS)
    absent=object()
    previous=[{key:t.get(key,absent) for key in KEYS} for t in tables]
    if not selected and all(v is absent for p in previous for v in p.values()):
        yield
        return
    soiling._load.cache_clear()
    try:
        for key in KEYS:
            if key in selected:
                finish.profiles[key]=finish.profiles['leaf']
                soiling.MATERIALS[key]=soiling.MATERIALS['leaf']
                relief.lookup[key]='fibre'
            else:
                for table in tables:table.pop(key,None)
        yield
    finally:
        for table,old in zip(tables,previous):
            for key,value in old.items():
                if value is absent:table.pop(key,None)
                else:table[key]=value
        soiling._load.cache_clear()


@contextmanager
def construction(meta):
    selected=requested_keys()
    with bindings(selected):
        if selected or set(KEYS)&meta.keys():
            yield {**{k:v for k,v in meta.items() if k not in KEYS},**{k:[1.] for k in sorted(selected)}}
        else:
            yield meta


def prepare(keys=(KEY,)):
    """Generate native channels and previews for requested, distinct atlases.

    Rice requires the authored maps already installed in the prepared site.
    The recipe is owned by Thorn; shared construction cannot replace leafcards.
    """
    import leafsheet,native_maps
    selected=set(keys)
    with bindings(selected):
        if KEY in selected:leafsheet.bake(Path.cwd())
        for card in selected:mask(card)
        native_maps.web({k:[1.] for k in sorted(selected)},True)


def mask(key=KEY):
    from PIL import Image
    if key not in KEYS:raise ValueError('Unknown cutout material')
    path=Path('materials')/(key+'_a.png')
    with Image.open(path) as image:
        if image.mode!='L' or image.size!=(2048,2048):
            raise ValueError(f'Expected 2K {key} coverage')
        for y in (0,1024):
            for x in (0,1024):
                lo,hi=image.crop((x,y,x+1024,y+1024)).getextrema()
                if not lo<128<=hi:
                    raise ValueError(f'Empty or solid {key} quadrant')
        return image.copy()


def validate_dds(folder,key=KEY):
    """Reject wrong formats, mip chains, stale sheets or lost cutout texels."""
    import surface_bake
    width=mask(key).width
    diffuse=surface_bake._chain(folder/(key+'.dds'),width,'DXT5',True,key)
    surface_bake._chain(folder/(key+'_n.dds'),width,'DXT5',False,key)
    if diffuse['changedAlphaTestTexels']:
        raise ValueError(f'Packed {key} coverage differs from the native sheet')
    return diffuse


if __name__=='__main__':
    import argparse
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--project',action='store_true',help='Print the ordinary leaf card selection for a second game registration')
    cli.add_argument('--ricecards',action='store_true',help='Also include prepared saltrice maps in preview output')
    args=cli.parse_args()
    if args.project:
        print(int(installed()))
    else:
        prepare(KEYS if args.ricecards else (KEY,))
