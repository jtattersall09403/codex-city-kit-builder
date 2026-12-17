"""A staggered pavement on a continuous recessed bed. Dimensions in metres.

Local Z=0 is the walking datum. Only the original rectangular bearing has
collision. Camber is a rise in metres at (x,y), for example where the margin
crosses a slightly proud footing. Use one grain of stone on each flag. The
bonded flags texture stays on the bedding and simplified distance shell.
"""
from math import sin, cos, hypot, isfinite, pi
from random import Random


def _joints(length,pitch,stagger,rng):
    count=max(1,round(length/pitch))
    step=length/count
    yield -length/2
    if count>1:
        for i in range(1,count):
            # Half closures on alternate courses. Keep the narrowest piece
            # large enough to support the chipped corners on its own bed.
            yield (i-count*.5+rng.uniform(-.097,.097)-.45*stagger)*step
        if stagger:yield length/2-step*rng.uniform(.395,.528)
    yield length/2


def _stone(f,rng,mat,width,depth,lift):
    a,b=width/2,depth/2
    tilt=rng.uniform(-.003,.003),rng.uniform(-.003,.003)
    settle=rng.uniform(-.0037,.0023)
    phase=rng.uniform(0,2*pi)
    shift=rng.random(),rng.random()
    wear=rng.uniform(.001,.006)
    def surface(x,y):
        return (lift(x,y)+settle+tilt[0]*x/a+tilt[1]*y/b+
                .0015*cos(16*x-7*y+phase)+.0009*sin(41*x+22*y+phase))

    # Short straight breaks at the corners, an occasional lost flake
    # bounded by two intact stations, and an individually pitched lip.
    corners=[(-a,-b),(a,-b),(a,b),(-a,b)]
    stations=[]
    for i,(x,y) in enumerate(corners):
        u,v=corners[(i+1)%4]
        length=hypot(u-x,v-y)
        chip=length>.366 and rng.random()<.49
        t=rng.uniform(.335,.665)
        scar=rng.uniform(.014,.039) if chip else 0.
        half=rng.uniform(.039,.073)/length
        points=[(t-half,0.),(t,scar),(t+half,0.)] if chip else [(t,0.)]
        size=min(.054,length*.111)
        for frac,loss in [(rng.uniform(.008,size)/length,0.),*points,(1-rng.uniform(.008,size)/length,0.)]:
            X=x+(u-x)*frac;Y=y+(v-y)*frac
            z=surface(X,Y)
            gap=rng.uniform(.0028,.0061)
            def inset(amount,height):
                return X*(1-amount/a),Y*(1-amount/b),height
            stations.append((inset(gap,-.041),
                             inset(gap+.003+loss*.36,z-rng.uniform(.009,.016)-.26*loss),
                             inset(gap+rng.uniform(.007,.021)+loss,z-.16*loss)))
    # Keep one grain projection over the whole walking face. Turn the
    # grain down the skirt by measured run rather than projecting it flat.
    x,y=a*rng.uniform(-.14,.14),b*rng.uniform(-.14,.14)
    centre=(x,y,surface(x,y)-wear)
    run=0.
    for i,p in enumerate(stations):
        q=stations[i-1]
        end=run+hypot(p[0][0]-q[0][0],p[0][1]-q[0][1])
        for j in (0,1):
            panel=[q[j],p[j],p[j+1],q[j+1]]
            f.face(mat,panel,shift,uv=[(u,v[2]) for u,v in zip((run,end,end,run),panel)])
        tri=[q[2],p[2],centre]
        f.face(mat,tri,shift,uv=[v[:2] for v in tri])
        run=end


def floor(f,width,depth,thickness,*,pitch=(.899,.682),stone='worn',
          seed='floor',camber=None,hit=True):
    """Lay a centred rectangular field. Pitch gives nominal length and course depth."""
    if (len(pitch)!=2 or not all(map(isfinite,(width,depth,thickness,*pitch))) or
            min(width,depth)<.23 or min(pitch)<.52 or thickness<.072):
        raise ValueError('invalid pavement dimensions')
    if stone not in ('freestone','worn','basalt','ivory','wet'):
        raise ValueError('use single-stone grain for set flags')
    if hit:f.hit(0,0,-thickness/2,width,depth,thickness)
    if f.lod:
        f.box('flags',0,0,-thickness/2,width,depth,thickness)
        return
    rng=Random(str(f.key)+'/'+str(seed))
    recess=.017
    f.box('flags',0,0,-(thickness+recess)/2,width,depth,thickness-recess,.009)
    rows=list(_joints(depth,pitch[1],False,rng))
    for j,(south,north) in enumerate(zip(rows,rows[1:])):
        joints=list(_joints(width,pitch[0],j%2,rng))
        for left,right in zip(joints,joints[1:]):
            x,y=(left+right)/2,(south+north)/2
            def lift(u,v):
                z=camber(x+u,y+v) if camber else 0.
                if not isfinite(z) or not 0<=z<=.018:raise ValueError('excessive paving camber')
                return z
            with f.at(x,y):
                _stone(f,rng,stone,right-left,north-south,lift)
