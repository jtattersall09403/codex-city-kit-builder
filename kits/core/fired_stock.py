"""Hollow fired stock, with a single bearing wall behind repeated socket rolls."""
from math import pi,tau,sin,cos,acos,ceil
import numpy as np
from polish import circle,cut_profile

def vessel(f,x,y,profile,bore,*,m='fired'):
    """Metre stations (height, outer radius), open ends and a continuous throat.
    Skirt and throat meet through folded annular rims. Keep both axial end
    planes for stacking. Use piece-local variation without consuming site RNG.
    """
    if (m not in ('smoked','fired') or len(profile)<2 or
        not np.isfinite([x,y,bore]).all() or not np.isfinite(profile).all()
        or bore<.02 or min(r for _,r in profile)<bore+.011
        or min(b[0]-a[0] for a,b in zip(profile,profile[1:]))<.002):
        raise ValueError('Expected increasing finite fired wall with 11 mm land')
    game=getattr(f,'profile','source')=='game'
    radius=max(r for _,r in profile)
    n=7 if f.lod else ceil(pi/acos(1-.00136/radius)) if game else circle(radius,24,m)
    lo,ro=profile[0]
    hi,ri=profile[-1]
    shape=list(profile)
    if not f.lod:
        # The return of the socket is touched more often than the buried end.
        e=min(.004,(ri-bore)*.22,(hi-profile[-2][0])*.31)
        shape[-1]=(hi-e,ri)
        shape.extend([(hi,ri-e),(hi,bore+e),(hi-e,bore)])
        if not game:shape=cut_profile(shape,m)
    else:
        shape.append((hi,bore))
    shape.append((lo,bore))
    u,v,w=f.org+f.R@[x,y,lo]
    phase=11.2*u+3.45*v+6.32*w
    shift=(.53+.41*cos(phase),.51+.36*sin(phase))
    rings=[]
    for z,r in shape:
        ring=[]
        for j in range(n):
            a=pi/2+j*tau/n
            runout=.0012*cos(3*a+phase+z)+.00067*sin(5*a-2*phase+3*z)
            rad=r+runout
            ring.append((x+rad*cos(a),y+rad*sin(a),z))
        rings.append(ring)
    # Split in the shadow under the rim, away from the broad glaze.
    k=len(rings)-2
    f.loft(m,rings[:k+1],shift,cap=False)
    f.loft(m,rings[k:]+rings[:1],shift,cap=False)

def flue(f,x,y,z):
    """Socket starts at the buried seat. Keep a 186 mm smoke path."""
    profile=[(0,.145),(.458,.116),(.471,.12),(.49,.15),(.56,.149),(.57,.144)]
    if f.lod:profile=[profile[0],profile[1],profile[3],profile[-1]]
    vessel(f,x,y,[(z+h,r) for h,r in profile],.093)

def stack(f,x,y,z,sections=5):
    """Socketed rainwater pipe. One clear throat through all couplings."""
    if not isinstance(sections,int) or sections<1:raise ValueError('Expected pipe sections')
    path=[]
    for i in range(sections):
        stations=[(0,.094),(.55,.117),(.572,.133),(.622,.133),(.633,.118)]
        if i+1<sections:stations.extend([(.666,.118),(.672,.114),(.675,.096)])
        else:stations.append((.68,.118))
        if f.lod:stations=[stations[0],(.56,.133),(.628,.133)]+([(.68,.118)] if i+1==sections else [])
        path.extend((z+i*.68+h,r) for h,r in stations)
    vessel(f,x,y,path,.076)
