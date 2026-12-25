"""Pigmented interior lime plaster, trowel passes, rubbed repairs and salts.

Independent random streams keep the shared workshop surfaces unchanged.
Height in mm. The 3.6 m repeat matches the supported wall and vault charts.
"""
import numpy as np
from scipy.ndimage import map_coordinates


def recipe(key, size):
    from surface_core import sat
    swatches = {'dresochre': ((186, 137, 92), 221240),
                'dreslime': ((208, 188, 159), 221251)}
    base, seed = swatches[key]
    rng = np.random.default_rng(seed)
    v, u = np.indices((size,size),dtype='f')/size

    def noise(w, h=None, x=u, y=v):
        h = h or w
        return map_coordinates(rng.standard_normal((h,w),dtype='f'),
                               [y*h,x*w],order=3,mode='grid-wrap')

    # A broad float mark curls slightly before the return pass covers it.
    wash = .48*noise(8)+.42*noise(14)+.23*noise(31)
    x = u+.007*noise(9)+.002*noise(27)
    y = v+.006*noise(11)+.002*noise(22)
    lap = noise(18,76,x,y)
    drag = noise(103,34,x,y)
    hand = .49*lap+.32*drag+.38*noise(56,x=x,y=y)
    sand = .54*noise(171)+.47*noise(327)+.31*noise(746)
    grain = .54*sand+.41*noise(1121)
    pits = sat(-grain-.23*hand-.95)
    # Alkaline bloom and ochre wash loss expose only the lime beneath.
    wet = sat(-.55*wash+.29*noise(19)-.22*hand-.13*sand-.48)
    patch = sat(.56*wash-.39*hand+.29*noise(113)+.14*grain-.59)
    lip = sat(1-np.abs(patch-.27)*6)*sat(.71*hand+.64)
    salt = sat(.48*noise(212)+.34*hand+.26*grain-.64)
    tint = .992+.046*wash+.044*hand+.049*grain-.118*pits-.126*wet+.044*lip
    pigment = (np.array([9,21,33] if key=='dresochre' else [8,10,13],dtype='f')
               *patch[:,:,None] + np.array([22,24,27],dtype='f')*salt[:,:,None]
               -np.array([0,4,7],dtype='f')*wet[:,:,None])
    height = .48*wash+.36*hand+.16*grain-.64*pits-.25*patch+.14*lip+.063*salt
    return key, base, height, tint, 3.6, 38, pigment


if __name__=='__main__':
    from surface_core import N, out, meta
    import json
    from pathlib import Path
    for key in ('dreslime','dresochre'):
        out(*recipe(key,N))
    Path('measure.json').write_text(json.dumps(meta,indent=1)+'\n')
