"""Tileable metal stock for surface_core.out. Dimensions in millimetres."""
import numpy as np
from scipy.ndimage import map_coordinates


def recipe(k,N):
    """Generate hammered bloom iron or cast and rubbed bronze on a one-metre sheet."""
    if k not in ('iron','bronze'):
        raise KeyError(k)
    iron=k=='iron'
    rng=np.random.default_rng(22117 if iron else 17047)
    y,x=np.indices((N,N),dtype='f')/N
    def grain(a,b=None):
        b=b or a
        v=rng.standard_normal((b,a),dtype='f')
        return map_coordinates(v,[y*b,x*a],order=1,mode='grid-wrap')
    def sat(v):
        return np.clip(v,0.,1.)

    # Box and rounding hammers leave overlapping scallops of slightly
    # different extent. Each new blow consumes some of the raised rim.
    field=np.zeros_like(x)
    passes=((2750,15.5,.92),(4800,6.5,.32)) if iron else ((1520,18.,.73),(3800,5.,.27))
    px=N/1000.
    for count,size,depth in passes:
        reach=int(np.ceil(1.54*size*px))
        offset=np.arange(-reach,reach+1)
        q,p=np.meshgrid(offset.astype('f')/px,offset.astype('f')/px)
        for i,j in rng.integers(N,size=(count,2)):
            r=size*rng.uniform(.48,1.42)
            a=rng.uniform(-.7,.7)+(0 if iron else rng.uniform(-2.,2.))
            c,s=np.cos(a),np.sin(a)
            u=(q*c+p*s)/r
            v=(p*c-q*s)/(r*rng.uniform(.48,.91))
            d=u*u+v*v
            stamp=np.maximum(0.,1.-d)
            rows=np.ix_((j+offset)%N,(i+offset)%N)
            z=field[rows]
            force=rng.uniform(.34,1.)*depth
            field[rows]=z*(1.-.55*stamp)-force*stamp**1.22+.085*force*np.maximum(0.,1.-abs(d-.92)*5.)
    scale=grain(8)*.8+grain(19)*.43+grain(52)*.21
    speck=grain(187)+.51*grain(362)
    scale_band=grain(102)+.57*grain(231)+.31*grain(66)
    fine=rng.standard_normal(x.shape,dtype='f')
    # Oxide around the deeper marks. Patchy skin on the bar and small
    # casting pits on the bronze leave islands of the original high finish.
    pits=sat(-1.1*grain(289)-.47*speck-.38*fine-.27*scale_band-(.79 if iron else .92))
    oxide=sat(-.49*scale-.31*scale_band-.28*speck-.24*field+(0 if iron else -.15))
    if iron:
        # Elongated inclusions were drawn along the bar.
        draw=grain(244,32)+.65*grain(439,57)
        height=field+.117*scale+.07*draw+.071*speck+.066*fine-.58*pits-.35*oxide+.09*scale_band
        tint=1+.112*scale+.15*field+.044*draw+.072*fine-.26*pits+.093*scale_band+.045*speck+.047
        color=oxide[:,:,None]*np.array([12,-4,-12],'f')
        base=(57,53,49)
    else:
        # Light chase marks follow the sweep of a scraper. Interrupt the
        # stroke over low, oxidised spots rather than cutting a regular groove.
        draw=(grain(23,330)+.52*grain(63,632))*(1.-oxide)
        height=field+.076*scale+.059*draw+.065*speck+.049*fine-.48*pits-.25*oxide+.068*scale_band
        tint=1+.109*scale+.16*field+.027*draw+.046*fine-.255*pits+.081*scale_band+.048*speck+.042
        color=oxide[:,:,None]*np.array([-58,-11,11],'f')
        base=(134,81,45)
    return k,base,height,tint,1,123,color


def wear(k,value,prior):
    """Leave dark oxide and depressed marks rough. Burnish the high metal."""
    if k=='bronze':
        high=(value-.366)*4.2+.39
    elif k=='iron':
        high=(value-.213)*8.3+.42
    else:
        raise KeyError(k)
    return .58*prior+.42*np.clip(high,0,1)
