"""Survey the WestRim household section independently from the legacy city."""
from functools import partial
from pathlib import Path
from math import atan2, cos, sin
import sys
import numpy as np
import dres_control as control
import dres_section, house, thorn_rooms


def solid(f):
    f.box('ochre',0,.19,1.7,3.2,.38,3.4,hit=True)
    for x in (-1.6,1.6):
        f.socket('left' if x<0 else 'right',x,0,0)


def section(*, west_rim=False):
    # Isolated three-by-two stock trial. No location or shell from the old town.
    original = dict(id='Canal25',style='dres',service='home',w=3,d=2,levels=1)
    district=control.read('../../cities/thorn/blocks/district.json')
    parcels=district['plots']
    parcel=parcels['Canal25']
    ring=np.array(parcel['footprint']['coordinates'][0])
    start,end=ring[0],ring[-2]
    tangent=(end-start)/np.linalg.norm(end-start)
    normal=np.array([-tangent[1],tangent[0]])
    centre=(start+end)/2+.65*tangent+(2.25+3.2)*normal
    if not np.allclose(centre,[-123.265647,-51.508738],rtol=0,atol=1e-5):
        raise ValueError('WestRim frontage changed, repeat the taper survey')
    a=atan2(*tangent[::-1])
    b=dict(original,x=float(centre[0]),y=float(centre[1]),z=parcel['z'],a=a)
    rows=[]
    lib={'TmDresSolid':solid}
    if west_rim:
        lib['TmDresLight']=partial(house._bay, family='dres', door=False, west_rim=True)

    def put(key,u,v,h=0,yaw=0,section=None):
        if key=='TmDresLight' and round(yaw*2/np.pi)%4 in (1,2):
            key='TmDresSolid'
        if key in ('TmDresLight','TmDresSolid','TmDresEntry','Leaf'):
            rows.append([key,b['x']+cos(a)*u-sin(a)*v,b['y']+sin(a)*u+cos(a)*v,
                         b['z']+h,a+yaw,section or b['id'],1,1,1])

    house.assemble(lib,put,b['style'],b['w'],b['d'],b['levels'])
    return b,dict(layout=rows),{r[0]:lib[r[0]] for r in rows}


if __name__=='__main__':
    root=Path(sys.argv[1])
    root.mkdir(exist_ok=False,parents=True)
    b,source,builders=section(west_rim='--matched' in sys.argv[2:])
    control.write(root/'wall-layout.json',source)
    meta=control.read('../../kits/materials/scales.json')
    cls=dres_section.WestRim
    thorn_rooms.bake_one(root/'rooms',b,source,meta,expected=cls.schedule,cell_type=cls)
    # Only the wall band and its independent leaf. This isolated section
    # does not stand in for the eventual roof, gallery, podium or terrain.
    thorn_rooms.roomkit.bake(root/'band',builders,source['layout'],meta,interior=False)
