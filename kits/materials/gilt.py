"""Metre-calibrated aged gilt sheet. Share the wrought stock hammer field,
but use a separate warm alloy base and faded cooler deposits.

The 1 m sample is intended for architectural sheet and rounded crown
fittings, with the material response defined in finish.py.
"""
import numpy as np
from forgeskin import recipe as forged

def recipe(N):
    _,_,height,tint,scale,spec,oxide=forged('bronze',N)
    # Gilded architectural sheet is hammered and burnished. The same
    # physical metre scale and shallow dimples from the stock are used;
    # the more thinly worked face has restrained relief and depleted
    # warm pigment across aged low points.
    aged=np.clip(-oxide[:,:,0]/58.,0.,1.)
    deposits=aged[...,None]*np.array([-63,-48,-17],dtype='f')
    base=(151,121,71)
    return 'gilt',base,height*.58,.98+(tint-1)*.73,scale,spec,deposits

if __name__=='__main__':
    # Incremental reproduction after the normal site preparation and bake.
    # The ordinary surfaces/finish generators also handle this opt-in recipe.
    from pathlib import Path
    import json
    from surface_core import out,meta,N
    import finish
    out(*recipe(N))
    path=Path('materials/index.json')
    all_=json.loads(path.read_text())
    all_.update(meta)
    path.write_text(json.dumps(all_,indent=1)+'\n')
    finish.bake('gilt')
    path=Path('atlas/response.json')
    if path.is_file():
        all_=json.loads(path.read_text())
        all_['gilt']=finish.response('gilt')
        path.write_text(json.dumps(all_,indent=1)+'\n')
