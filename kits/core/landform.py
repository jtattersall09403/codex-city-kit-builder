"""Site-independent landform operators for a surveyed height field.

transplant() carries surveyed relief with a site that a project registration moves.
curtain_support() gives the town floor inside a curtain whose gate towers turn off the station line.
Both take plain arrays and polygons in site metres; a site module supplies the numbers from its own data.
"""
import numpy as np
import shapely as sh
from scipy.ndimage import map_coordinates

def transplant(z,x,y,centre,shift,*,origin,step=.5,radius=45.,feather=10.):
 """Carry the surveyed relief with a site the project registration moves by shift metres.
 Its walks follow the surveyed contour, so within radius of the moved centre the field is read
 from the surveyed place and feathered into the receiving ground. No shift leaves z untouched."""
 if not any(shift):return z
 w=np.clip((radius+feather-np.hypot(x-centre[0],y-centre[1]))/feather,0,1);m=w>0
 src=map_coordinates(z,[(origin[1]-y[m]+shift[1])/step,(x[m]-shift[0]-origin[0])/step],order=1,mode='nearest')
 out=z.copy();out[m]+=w[m]*(src-z[m])
 return out
def curtain_support(stations,offsets,*,inset=1.04):
 # Each gate has two flanking towers on the road axis. The straight curtain
 # joins their shoulders. Keep the centre mask and add only the inside of
 # a splayed bay, stopping within the wall body (1.05 m to its inner face).
 # Where a gate axis turns its towers, the centre mask can bulge past the
 # built chord. Clip it there so no town paving runs outside the curtain.
 if len(stations)!=len(offsets) or inset<0:raise ValueError('curtain stations')
 ring=sh.Polygon([p for shoulders in offsets for p in shoulders])
 plan_area=sh.Polygon(stations)
 if not ring.is_valid or not plan_area.is_valid:raise ValueError('crossed curtain')
 support=plan_area.intersection(ring).union(ring.buffer(-inset,join_style='mitre'))
 if support.geom_type!='Polygon' or support.interiors:raise ValueError('broken curtain')
 return list(support.exterior.coords)[:-1]
def hold_foot(z,beyond,*,top,face,rise=.6,reach=6.,keep=None):
 """Hold the ground below a plinth top along a wall foot so no bank rides up the ledge.
 beyond is metres outside the wall axis. Within face of the axis the ground stays at or below top;
 beyond it the limit climbs at rise per metre to reach. keep marks ground left alone (roads, bridges)."""
 hold=(beyond>0)&(beyond<reach)
 if keep is not None:hold&=~keep
 return np.where(hold,np.minimum(z,top+np.maximum(beyond-face,0)*rise),z)
