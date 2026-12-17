"""Coped kerbs and staggered gutter setts, in metres from the road datum.
X follows the surveyed edge. +Y points into the carriageway. All geometry
is visual. lanes.install owns the continuous walk support along this line.
"""
import random
from math import ceil,cos,hypot,sin,tau

def mitre(before,after):
    """Signed half-angle tangent. Trim the mitre on tight or short returns."""
    x,y=before[:2];u,v=after[:2]
    a,b=hypot(x,y),hypot(u,v)
    if min(a,b)<.177:return 0.
    limit=min(.91,.26*min(a,b)/.395)
    t=(x*v-y*u)/max(1.e-8,a*b+x*u+y*v)
    return min(limit,max(-limit,t))

def joints(p,q,length,count,rng):
    """Pairs of opposed saw cuts share one station, joint thickness and slope."""
    last=(-length*.5,p,.005)
    for i in range(1,count+1):
        if i==count:end=(length*.5,q,.005)
        else:
            # Carry a fraction of both mitres through every internal cut,
            # so the narrow radius cannot fold back at a sharp return.
            t=(i+rng.uniform(-.176,.176))/count
            end=((t-.5)*length,p*(1-t)+q*t+rng.uniform(-.041,.041),rng.uniform(.004,.009))
        yield last,end
        last=end

def at(cuts,y,t):
    (a,p,g),(b,q,h)=cuts
    lo=a+p*y+g
    return lo+(b+q*y-h-lo)*t

def _sweep(f,m,rings,shift,chart):
    # One developed chart carries the grain across top, batter and exposed lip.
    # Both ends return below the bedding plane, keeping the shoulders of each
    # V-joint visible in grazing light without a separate spacer mesh.
    for a,b in zip(rings,rings[1:]):
        for i in range(len(chart)-1):
            p=(a[i],b[i],b[i+1],a[i+1])
            u,v=chart[i:i+2]
            f.face(m,p,shift,uv=((p[0][0],u),(p[1][0],u),(p[2][0],v),(p[3][0],v)))
        # Return the solid below the bearing plane. Fan both ends from the
        # low heel to keep the hollow gutter cap from folding over itself.
        f.face(m,[a[-1],b[-1],b[0],a[0]],shift,uv=[v[:2] for v in (a[-1],b[-1],b[0],a[0])])
    for ring in (rings[0],[rings[-1][0],*rings[-1][:0:-1]]):
        f.face(m,ring,shift,uv=[p[1:] for p in ring])

def cope(f,cuts,rng,mat,detail):
    length=cuts[1][0]-cuts[0][0]
    top=rng.uniform(.111,.14)
    front=rng.uniform(.047,.064)
    back=-rng.uniform(.176,.196)
    lean=rng.uniform(-.014,.011)
    fall=rng.uniform(-.018,.018)
    phase=rng.uniform(0,tau)
    scar=rng.uniform(.21,.79)
    loss=rng.uniform(.006,.031) if rng.random()<.79 else .003
    grain=(rng.random(),rng.random())
    if f.lod:
        # Keep seam, heading, stagger and the actual shoulder in the far mesh.
        rings=[]
        for t in (0,1):
            z=top+fall*(t-.5)
            rings.append([(at(cuts,y,t),y,h) for y,h in
                          ((back,-.036),(back,z),(front,z+lean-.011),(front,-.036))])
        _sweep(f,mat,rings,grain,[0,.158,.419,.57])
        return
    stations=max(4,ceil(length/.111)) if detail else 2
    rings=[]
    for j in range(stations+1):
        t=(j+rng.uniform(-.15,.15))/stations if 0<j<stations else j/stations
        end=j==0 or j==stations
        d=t*length
        # At least one broken facet at the cart edge, with a shallower
        # wear stroke on the crown. Keep the lower toe buried in the setts.
        scarface=max(0.,1-abs(t-scar)*stations*.61)*loss
        wave=.0033*sin(17*d+phase)+.0018*cos(39*d-phase)
        z=top+fall*(t-.5)+wave-(rng.uniform(.007,.018) if end else 0)
        y=front+wave-(rng.uniform(.004,.011) if end else 0)
        chip=scarface+(.011 if end else 0)
        w=.025+.82*chip+.51*wave
        h=z+lean
        if detail:
            edge=[(back,-.02),(back,z-.021),(back+.025,z-.002),
                  (-.082,z+lean*.4+.0022*cos(24*d+phase)),
                  (y-w,h-.22*chip),(y-.011-.61*chip,h-.009-.64*chip),
                  (y-.05*chip,h-.032-chip),(y+.014,-.02)]
            chart=[-.063,.052,.085,.178,.296,.318,.345,.451]
        else:
            edge=[(back,-.02),(back,z),(y-w,h),(y,h-.035),(y+.014,-.02)]
            chart=[0,.083,.315,.357,.47]
        rings.append([(at(cuts,u,t),u,v)for u,v in edge])
    _sweep(f,mat,rings,grain,chart)

def runnel(f,cuts,rng,detail):
    # Wheel passage polishes a shallow hollow and blunts the proud shoulders
    # of each joint. Keep the heel well under the kerb even on dipped stones.
    length=cuts[1][0]-cuts[0][0]
    lo=.014
    hi=rng.uniform(.355,.386)
    tilt=rng.uniform(-.006,.006)
    rise=rng.uniform(.018,.025)
    fall=rng.uniform(-.005,.004)
    trough=rng.uniform(.194,.234)
    rings=[]
    bevel=min(.16,rng.uniform(.021,.046)/length)
    stations=(0.,bevel,1-bevel*rng.uniform(.73,1.43),1.) if detail else (0.,.5,1.)
    for t in stations:
        end=t==0. or t==1.
        lip=hi+rng.uniform(-.008,.008)
        loss=rng.uniform(.007,.013) if end else 0.
        z=rise+tilt*(t-.5)-loss
        low=rng.uniform(.009,.013)-.63*loss
        edge=[(lo,-.086),(lo,z+.004),(rng.uniform(.103,.139),z+rng.uniform(-.003,.002)),
              (trough+rng.uniform(-.019,.019),low),
              (lip-rng.uniform(.022,.041),z+fall),(lip,z+fall-rng.uniform(.009,.016)),
              (lip+.004,-.021)]
        chart=[-.112,0,.106,.207,.328,.353,.388]
        if not detail:
            del edge[2],chart[2]
        rings.append([(at(cuts,y,t),y,h) for y,h in edge])
    _sweep(f,'basalt',rings,(rng.random(),rng.random()),chart)

def fit(f,p,q,length,detail,start=0.,end=0.):
    # Separate local streams for pattern and manufacture. Changing a chip,
    # the chunk origin or the LOD must not shift the next joint.
    seed=','.join(f'{x:.4f}' for x in (*p,*q))
    rng=random.Random(seed)
    n=max(1,round(length/rng.uniform(.55,.81)))
    for j,cuts in enumerate(joints(start,end,length,n,rng)):
        block=random.Random(seed+'/cope/'+str(j))
        mat='basalt' if block.random()<.115 else 'patina'
        cope(f,cuts,block,mat,detail)
    if f.lod:return
    count=max(1,round(length/rng.uniform(.37,.53))) if detail else 1
    for j,cuts in enumerate(joints(start,end,length,count,rng)):
        runnel(f,cuts,random.Random(seed+'/water/'+str(j)),detail)
