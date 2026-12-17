"""Metre-registered material cuts for surface_core.out.

Independent seeds preserve the original stone bond RNG. Return relief in mm,
untinted multiplier and a small mineral or dye contribution in sRGB codes.
"""
import numpy as np
from scipy.ndimage import map_coordinates
from math import tau

SEEDS={'freestone':701,'ivory':927,'basalt':1793,'leaf':1907,'madder':7103,
       'amber':539,'glaze':403,'shadow':54}

def recipe(key,size):
    if size not in (2048,4096):raise ValueError('Native 2K or 4K required')
    rng=np.random.default_rng(SEEDS[key])
    v,u=np.indices((size,size),dtype='f')/size
    def noise(w,h=None):
        h=h or w
        field=rng.standard_normal((h,w),dtype='f')
        return map_coordinates(field,[v*h,u*w],order=3,mode='grid-wrap')
    def sat(x):return np.clip(x,0,1)
    def tint(k,rgb):return k[...,None]*np.array(rgb,dtype='f')
    cloud=.69*noise(6)+.43*noise(15)+.25*noise(33)
    mid=.72*noise(66)+.46*noise(133)
    fine=.76*noise(477)+.58*rng.standard_normal(u.shape,dtype='f')
    # Small cavities collect where the wider field has already weakened.
    pores=sat(-.68*noise(254)-.44*fine-.37*mid-1.12)
    stain=sat(.57*cloud+.28*mid+.19*fine-.53)
    if key=='freestone':
        # Firm shelly limestone. Crooked beds interrupted by short parallel
        # strokes. Sparse crushed shells stand proud of worn ground.
        lamina=np.sin(tau*(27*v+3*u+.37*cloud+.049*mid))
        comb=sat(.93*noise(11,419)+.28*mid-.74)*sat(.6*cloud+.54)
        grit=sat(.87*noise(374)+.37*fine-1.16)
        return (1.01*cloud+.51*mid+.16*fine+.092*lamina-.44*comb-.86*pores+.32*grit,
                .997+.058*cloud+.048*mid+.045*fine+.018*lamina-.07*comb-.22*pores+.13*grit,
                tint(stain,(-18,-7,-19)))
    if key=='ivory':
        # Densely cut pale carbonate with fine, branching translucent seams.
        seam=45*v+17*u+1.35*cloud+.18*mid
        line=sat(1-np.abs(np.sin(tau*seam))*5)*sat(mid+.58)
        trail=sat(noise(33,460)+.18*mid-.93)*sat(.81-cloud)
        return (.77*cloud+.38*mid+.14*fine-.37*line-.23*trail-.61*pores,
                1+.051*cloud+.042*mid+.046*fine-.092*line-.033*trail-.16*pores,
                tint(stain,(-19,-8,-23))+tint(line,(-5,-3,0)))
    if key=='basalt':
        # Split volcanic rock. Smooth mineral lenses against vesicular pockets.
        split=np.tanh(3.5*(.7*noise(8,32)+.22*mid))
        gas=sat((-noise(180)-.27*cloud-.33*mid-1.33)*1.42)
        quartz=sat(.87*noise(375)+.35*fine-1.56)
        return (.78*cloud+.4*mid+.21*fine+.21*split-.86*gas-.69*pores+.31*quartz,
                1+.071*cloud+.059*mid+.065*fine+.022*split-.29*gas-.24*pores+.34*quartz,
                tint(stain,(-13,-5,-12))+tint(quartz,(18,17,13)))
    if key=='leaf':
        # Fine waxy reticulation on solid foliage. The masked sprig atlas
        # carries its own oriented midribs and cutout silhouettes.
        rib=sat(1-3.65*np.abs(np.sin(tau*(56*u+36*v+1.16*cloud+.103*mid))))
        branch=sat(1-4.75*np.abs(np.sin(tau*(93*u-57*v-.91*cloud+.113*mid))))
        vein=np.maximum(rib,branch*.74*sat(.41+.68*mid))*sat(.58-.63*cloud+.29*mid)
        return (.29*cloud+.14*mid+.045*fine+.22*vein-.12*pores,
                .96+.11*cloud+.069*mid+.037*fine+.12*vein-.11*pores,
                tint(stain,(23,6,-5)))
    if key=='madder':
        # Broadcloth warp and weft emerge alternately at the surface.
        x=tau*(246*u+.08*cloud+.062*noise(89,9))
        y=tau*(202*v+.092*noise(9,65)-.05*mid)
        top=.5+.5*np.sin(x*.5)*np.sin(y*.5)
        thread=np.cos(x)*top+np.cos(y)*(1-top)
        lint=sat(.88*noise(88,464)+.47*fine-1.28)
        return (.25*cloud+.084*mid+.124*thread+.054*fine+.13*lint,
                .995+.085*cloud+.047*mid+.116*thread+.04*fine+.13*lint,
                tint(stain,(8,3,2)))
    if key=='shadow':
        # Opaque recess lining, low sheen.
        felt=.52*noise(173)+.39*mid+.27*fine
        return .13*felt+.16*cloud,1+.068*cloud+.053*felt,tint(stain,(0,-1,-2))
    # Rolled panes, local waves and elongated seed bubbles. Keep the pane
    # opaque. Glow and light placement are independent of the surface map.
    warm=key=='amber'
    sweep=.62*noise(7,29)+.22*noise(19,88)
    cord=noise(214,13)*.48+.32*noise(354,31)
    seed=sat((noise(223,147)+.14*fine-2.05)*2.3)
    opacity=.54*noise(13)+.27*mid
    return ((.31 if warm else .18)*cloud+.127*sweep+.04*cord-.168*seed+.015*fine,
            1+.041*cloud+.039*sweep+.011*fine+.034*cord+.105*seed+.037*opacity,
            tint(stain,(-5,-10,-12) if warm else (-6,1,4)))
