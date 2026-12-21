"""Compare each foot at its own tile coordinate, including any grout joints."""
from pathlib import Path
import sys
import numpy as np
from fixed_counter_trial import read,write,scene,geometry,local_grids,transform,down
root=Path(sys.argv[1])
room=read(root/'index.json')['Canal25']
atlas=root/room['shell']/'atlas'
model=read(atlas/'city.json')
pose=model['layout'][-1][1:5]
grids={'stock':local_grids('DresLedgerCounter')[0],
       'dense':np.array([[sign*.385+u,.012+v] for sign in (-1,1)
                        for u in np.linspace(-.15,.15,31) for v in np.linspace(-.235,.235,49)])}
out={'revision':room['revision'],'streams':{}}
for mode in ('0','1','collision'):
    desk=geometry(atlas,dict(model,layout=model['layout'][-1:]),mode)
    shell=geometry(atlas,dict(model,layout=model['layout'][:-1]),mode)
    sd,pind=scene(desk)
    sh,pinh=scene(shell)
    data={}
    for name,grid in grids.items():
        xy=transform(grid,pose)
        floor=down(sh,xy,.05)
        origins=np.column_stack((xy,np.full(len(xy),-.04))).astype('f')
        hits=sd.run(origins,np.tile([[0.,0.,1.]],(len(xy),1)).astype('f'),output=1)
        assert (hits['geomID']>=0).all()
        gap=hits['tfar']-.04-floor
        i=gap.argmax()
        data[name]=dict(samples=len(xy),maximumGapMm=float(gap.max()*1e3),maximumSinkMm=float(-gap.min()*1e3),
                        positiveGaps=int((gap>1e-6).sum()),worstXY=xy[i].tolist(),floorAtWorst=float(floor[i]))
    out['streams'][mode]=data
write(root/'matched.json',out)
print(out)
