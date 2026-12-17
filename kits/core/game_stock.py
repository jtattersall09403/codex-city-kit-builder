"""Game silhouette stock. Mean profile stays aligned to authored contact rings."""
import numpy as np
from math import cos,sin,ceil,pi,tau,acos
def stone_turn(f,mat,x,y,profile,angle):
    if len(profile)<2:return
    radius=max(r for _,r in profile)
    if radius<=0:raise ValueError('Missing radius')
    # Reduce repeated co-linear samples. Keep shoulders and turning points.
    rings=[profile[0]]
    for j,(z,r) in enumerate(profile[1:-1],1):
        z0,r0=rings[-1];z1,r1=profile[j+1]
        if z1>z>z0 and abs(r-(r0+(r1-r0)*(z-z0)/(z1-z0)))<.00085:continue
        rings.append((z,r))
    rings.append(profile[-1])
    n=min(40,max(10,ceil(pi/acos(1-min(.15,max(.014,.003/radius))))))
    # The common continuous displacement and split normals still run after this.
    f.loft(mat,[[(x+r*cos(j*tau/n+angle),y+r*sin(j*tau/n+angle),z)
                  for j in range(n)] for z,r in rings])
