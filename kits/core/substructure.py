"""Optional immersed masonry for solid wall or tower stock.

Invoke found() on a fresh unit after kit.curtain() or kit.tower(). Supply
the deepest surveyed bed below water anywhere under the whole footing
(including its projecting toe). The water datum is piece-local Z in metres.
Use one conservative depth for a repeated run. Open gate stock needs separate
pier foundations and is deliberately unsupported here.
"""
from math import isfinite,ceil

def found(f,kind,immersion,*,water,cover=.55):
    """Add a closed battered plinth and solid bearing. Return its local bottom."""
    tower=kind in ('Belvedere','Bastion')
    if not tower and kind!='Curtain':
        raise ValueError('solid wall or tower required')
    if not all(isfinite(n) for n in (immersion,water,cover)) or immersion<0 or cover<=0:
        raise ValueError('expected nonnegative water depth and positive bed cover')
    sole=-4.15 if tower else -4.
    w,d=(5.64,5.64) if tower else (6.4,1.74)
    hull=f.hulls[0] if f.hulls else None
    if (hull is None or abs(hull[2]-hull[5]/2-sole)>1.e-5 or
            abs(hull[3]-w)+abs(hull[4]-d)>1.e-5 or getattr(f,'_substructure',False)):
        raise ValueError('apply once to a matching solid unit at its own origin')
    bottom=water-immersion-cover
    if bottom>=sole:
        return sole
    f._substructure=True
    # Overlap by 52 mm to catch the original footing bevel. Keep the
    # lateral stitch inside the party pier even at maximum game relief.
    top=sole+.052
    bottom=min(bottom,sole-.06)
    def dims(t):
        return (2.82+t,2.82+t) if tower else (3.21,1.30+t)
    def ring(z,t):
        a,b=dims(t)
        return [(-a,-b,z),(a,-b,z),(a,b,z),(-a,b,z)]
    def belt(lo,hi):
        for i in range(4):
            j=(i+1)%4
            quad=[lo[i],lo[j],hi[j],hi[i]]
            # Retain the 4 m masonry bond and signed U on all four returns.
            uv=[((x,y,-x,-y)[i],z) for x,y,z in quad]
            f.face('splash',quad,uv=uv)
    H=top-bottom
    rings=[ring(top,.016)]
    if H>.54 and not f.lod:
        # Inset arris above a projecting row of through stones.
        for z,t in ((.059,.034),(.337,.038),(.394,.022)):
            rings.append(ring(top-z,t))
        n=ceil((H-.394)/1.25)
        for i in range(1,n):
            z=.394+(H-.394)*i/n
            rings.extend([ring(top-z+.036,.022+.052*i/n),ring(top-z-.036,.039+.052*i/n)])
    rings.append(ring(bottom,min(.083,.019+.034*H)))
    for a,b in zip(rings,rings[1:]):
        belt(b,a)
    f.face('splash',rings[0])
    f.face('splash',rings[-1][::-1])
    # Retain the existing dry core. The swimmer meets the lower
    # splash apron instead of entering the recess behind its front.
    a,b=dims(min(.041,.018+.02*H))
    f.hit(0,0,(top+bottom)/2,a*2,b*2,H)
    return bottom
