"""Dark, silvered structural oak, 910 mm repeat with V along the beam.

Bake beside the other native maps with python src/grey_oak.py [--ends] [--game].
Keep the original timber construction including its UVs and hand-planed
arris. Call dress(f.pack(meta)) on a selected assembly before writing its
groups. Pass ends=True for weathered crosscuts after baking with --ends.
"""
from pathlib import Path
import argparse
import json
import os

KEY = 'greyoak'
CUT = 'greycross'


def dress(mesh, *, ends=False):
    """Return an oak assembly with weathered sides and unchanged geometry."""
    if 'oak' not in mesh:
        return mesh
    if KEY in mesh:
        raise ValueError('dress the structural oak before merging material groups')
    remap = {'oak':KEY}
    if ends:
        if CUT in mesh:
            raise ValueError('mixed cross-cut finishes')
        remap['endgrain'] = CUT
    return {remap.get(k,k): v for k,v in mesh.items()}


def surface(n):
    """Procedural colour, height in mm and finish mask. Periodic on both axes."""
    from heartwood import Field, side, soft, ink, fract
    import numpy as np
    if n not in (2048,4096):
        raise ValueError('Native oak needs a 2048 or 4096 square sample grid')
    stock = Field('oak',n)
    oak,h,mask = side(stock)
    # Retain the exact oak ring, medullary fleck, pore and knot locations.
    # The softened dark tail keeps fissures legible under the deep eaves.
    value = .2126*oak[:,:,0] + .7152*oak[:,:,1] + .0722*oak[:,:,2]
    del oak
    light = 57 + 41*np.tanh((value-75)*.018)
    noise = stock.noise
    # The overlapping passes follow the long axis of the stock. Measure
    # blade width in metres. A convex sole leaves a hollow with a fine lip
    # where the craftsman lifted the plane or nicked the cutting edge.
    u = stock.u + .0027*noise(16,3) + .00029*noise(125,18)
    v = stock.v + .006*noise(18,5)
    passes = round(stock.scale/.042)
    along = v*4 + .056*noise(14,7) + .3*noise(passes,2,u,v)
    cut = 2*fract(u*passes + .051*noise(17,4) + .023*noise(42,8))-1
    taper = soft(fract(along)*8)*soft((1-fract(along))*11)
    pressure = soft(.62+.36*noise(28,5)) * taper
    hollow = (1-cut*cut)**2 * pressure
    lip = soft((.096-abs(cut-.82))*12)*pressure
    # Leached tannin persists in the low grain. Exposed fibres carry a
    # cooler silver skin, broken by warm, freshly worn plane tracks.
    rain = .44*noise(13,4) + .31*noise(46,8) + .15*noise(263,21)
    open_grain = soft((85-mask)/63)
    silver = soft(.56 + rain + .23*h - .41*open_grain)
    bare = soft(.82*hollow + .29*noise(107,16) + .24*open_grain - .21)
    colour = ink(light,(1.125,.98,.866)) + ink(silver,(5,7,9))
    colour += ink(bare,(13,6,2)) + ink(lip,(19,19,18))
    colour -= ink(open_grain,(4,5,5))
    h += .033*lip - .154*hollow - .071*open_grain
    mask += 22*hollow - 16*open_grain - 8*silver
    return stock,colour,h,mask


def crosscut(n):
    """Exposed end with its radial checks and a warmer, aged centre."""
    import numpy as np
    from heartwood import Field, cross, ink, soft
    if n not in (2048,4096):
        raise ValueError('Native oak needs a 2048 or 4096 square sample grid')
    stock = Field('endgrain',n)
    oak,h,mask = cross(stock)
    value = .2126*oak[:,:,0] + .7152*oak[:,:,1] + .0722*oak[:,:,2]
    exposed = soft(.51 + .37*stock.noise(13) + .16*stock.noise(64) + .46*h)
    light = 53 + 39*np.tanh((value-75)*.023)
    colour = ink(light,(1.17,.99,.86)) + ink(exposed,(3,6,8))
    return stock,colour,h,mask


def bake(n=2048,game=False,*,ends=False):
    import finish
    from heartwood import encode
    for directory in ('materials','atlas'):
        Path(directory).mkdir(exist_ok=True)
    recipes = [(KEY,'oak',surface)]
    if ends:
        recipes.append((CUT,'endgrain',crosscut))
    profiles = {}
    for name, base, recipe in recipes:
        finish.profiles.setdefault(name,finish.profiles[base])
        profiles[name] = encode(name,*recipe(n))
        finish.bake(name)
        if game:
            from dds import emit
            emit(name,False)
            emit(name,True)
    responses = {k:finish.profiles[k]._asdict() for k in profiles}
    for path,records in ((Path('materials/index.json'),profiles),
                         (Path('atlas/response.json'),responses)):
        table = json.loads(path.read_text()) if path.exists() else {}
        table.update(records)
        path.write_text(json.dumps(table,indent=1))
    return profiles


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--size',type=int,choices=(2048,4096),default=int(os.environ.get('SIZE',2048)))
    parser.add_argument('--game',action='store_true')
    parser.add_argument('--ends',action='store_true',help='Bake weathered endgrain too')
    args = parser.parse_args()
    print(bake(args.size,args.game,ends=args.ends))
