"""Opt in with KIT_PROFILE=game KIT_LEAFCARDS=1 on construction.

Use the atlas as authority in subsequent texture and NIF processes.
The ordinary materials/index.json is deliberately never changed.
"""
from contextlib import contextmanager
import json
import os
from pathlib import Path

KEY='leafcards'


def requested():
    flag=os.getenv('KIT_LEAFCARDS','0')
    if flag not in ('0','1'):
        raise ValueError('Set KIT_LEAFCARDS to 0 or 1')
    if flag=='1' and os.getenv('KIT_PROFILE','source')!='game':
        raise ValueError('KIT_LEAFCARDS=1 requires KIT_PROFILE=game')
    return flag=='1'


def enabled(model):
    surfaces=model['surfaces']
    if KEY in surfaces and surfaces[KEY]!=[1.]:
        raise ValueError('Invalid leaf sheet scale')
    if KEY not in surfaces and any(m==KEY for p in model['pieces'].values()
            for lod in ('0','1') for m,_,_ in p.get(lod,())):
        raise ValueError('Masked geometry needs leafcards in the surface table')
    return KEY in surfaces


def installed():
    path=Path('atlas/city.json')
    return path.is_file() and enabled(json.loads(path.read_bytes()))


@contextmanager
def bindings(active):
    """Scope all three registries, including callers inside a stock trace."""
    import finish,relief,soiling
    tables=(finish.profiles,relief.lookup,soiling.MATERIALS)
    absent=object()
    previous=[t.get(KEY,absent) for t in tables]
    if not active and all(v is absent for v in previous):
        yield
        return
    soiling._load.cache_clear()
    try:
        if active:
            import leafsheet
            leafsheet.enable()
        else:
            for table in tables:
                table.pop(KEY,None)
        yield
    finally:
        for table,value in zip(tables,previous):
            if value is absent:
                table.pop(KEY,None)
            else:
                table[KEY]=value
        soiling._load.cache_clear()


@contextmanager
def construction(meta):
    active=requested()
    with bindings(active):
        if active:
            yield {**meta,KEY:[1.]}
        elif KEY in meta:
            yield {k:v for k,v in meta.items() if k!=KEY}
        else:
            yield meta


def prepare():
    """Generate the four native channels without retuning authored roughness."""
    import leafsheet,native_maps
    with bindings(True):
        leafsheet.bake(Path.cwd())
        native_maps.web({KEY:[1.]},True)


def mask():
    from PIL import Image
    mask=Path('materials/leafcards_a.png')
    with Image.open(mask) as image:
        if image.mode!='L' or image.size!=(2048,2048):
            raise ValueError('Expected 2K leaf coverage')
        for y in (0,1024):
            for x in (0,1024):
                lo,hi=image.crop((x,y,x+1024,y+1024)).getextrema()
                if not lo<128<=hi:
                    raise ValueError('Empty or solid leaf quadrant')
        return image.copy()


def validate_dds(folder):
    """Reject wrong formats, mip chains, stale sheets or lost cutout texels."""
    import surface_bake
    width=mask().width
    diffuse=surface_bake._chain(folder/'leafcards.dds',width,'DXT5',True,KEY)
    surface_bake._chain(folder/'leafcards_n.dds',width,'DXT5',False,KEY)
    if diffuse['changedAlphaTestTexels']:
        raise ValueError('Packed leaf coverage differs from the native sheet')
    return diffuse


if __name__=='__main__':
    import argparse
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--project',action='store_true',help='Print the district selection for a second game registration')
    if cli.parse_args().project:
        print(int(installed()))
    else:
        prepare()
