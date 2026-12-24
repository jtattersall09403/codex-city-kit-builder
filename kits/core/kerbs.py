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

def _sweep(f,m,rings,shift,chart,ends=True):
    # One developed chart carries the grain across top, batter and exposed lip.
    # Both ends return below the bedding plane, keeping the shoulders of each
    # V-joint visible in grazing light without a separate spacer mesh.
    lean=getattr(f,'lean',False)
    for a,b in zip(rings,rings[1:]):
        for i in range(len(chart)-1):
            p=(a[i],b[i],b[i+1],a[i+1])
            u,v=chart[i:i+2]
            f.face(m,p,shift,uv=((p[0][0],u),(p[1][0],u),(p[2][0],v),(p[3][0],v)))
        if lean:continue         # the bed is under the paving
        # Return the solid below the bearing plane. Fan both ends from the
        # low heel to keep the hollow gutter cap from folding over itself.
        f.face(m,[a[-1],b[-1],b[0],a[0]],shift,uv=[v[:2] for v in (a[-1],b[-1],b[0],a[0])])
    if not ends:return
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
    if getattr(f,'lean',False):
        # The kerb is a real edge: its back, crown, worn arris and face, one length a stone, with its own height and colour.
        w=.021+.5*loss;rings=[]
        for t in (0,1):
            z=top+fall*(t-.5);rings.append([(at(cuts,y,t),y,h) for y,h in ((back,-.02),(back,z-.021),(back+.03,z),(front-w,z+lean),(front,z+lean-w),(front+.014,-.02))])
        return _sweep(f,mat,rings,grain,[0,.062,.098,.315,.357,.47])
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
    if detail and getattr(f,'profile','source')=='game':
        # Preserve the authored end cuts. Carry the deepest wheel scar
        # through the joint and spend a second station only on long crowns.
        peak=max(range(1,stations),key=lambda j:rings[j][4][2]-rings[j][6][2])
        keep={0,peak,stations}
        if length>.56:
            keep.add((peak+stations)//2 if peak*2<stations else peak//2)
        columns=(0,1,2,4,5,7)
        rings=[[rings[j][k] for k in columns] for j in sorted(keep)]
        chart=[chart[k] for k in columns]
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
    if getattr(f,'lean',False):
        # The gutter is a hollow of three faces, one length a stone. Its joints are the change of colour and tilt.
        cuts=[(*c[:2],.006) for c in cuts];d=rng.uniform(-.003,.003)          # a joint a finger wide, and no stone at quite its neighbour's height
        for t in (0.,1.):
            # Every stone meets the next at one height, or a slit of dark shows at each joint of a sloping street.
            rings.append([(at(cuts,y,t),y,h) for y,h in ((lo,.026+d),(.214,.010+d),(.342,.0215+d),(.385,-.012))])
        return _sweep(f,'basalt',rings,(rng.random(),rng.random()),[0,.207,.33,.376],ends=False)         # an end across the hollow would stand up in it as a dark slit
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
    if detail:
        # A sharply tapered mitre can move the short bevel backwards
        # when its two transverse lip cuts vary. Keep every terminal cut
        # and interpolate the width of only the affected bevel.
        for edge,inside in ((0,1),(-1,-2)):
            if any((a[0]-b[0])*(-1 if edge==0 else 1)<.001
                   for a,b in zip(rings[edge],rings[inside])):
                t=stations[inside]
                rings[inside]=[(at(cuts,y,t),y,h) for (_,y,_),(_,_,h)
                               in zip(rings[edge],rings[inside])]
    if getattr(f,'profile','source')=='game':
        # Use the buried first shoulder as the first lip, retain trough
        # and cart-side bevel, keep all joint stations.
        if detail:
            rings=[r[:2]+r[3:] for r in rings]
            del chart[2]
    _sweep(f,'basalt',rings,(rng.random(),rng.random()),chart)

def corner(before,after,side=1):
    """Remember the tangent only where the regular mitre would cross a short return."""
    safe=side*mitre(before,after)
    x,y=before[:2];u,v=after[:2]
    if min(hypot(x,y),hypot(u,v))<.177:return safe
    exact=side*(x*v-y*u)/max(1.e-8,hypot(x,y)*hypot(u,v)+x*u+y*v)
    return (safe,exact) if abs(exact-safe)>.001 else safe


class Return:
    """A splayed terminal. Taper both shoulders to the common bisector.
    Project end cuts horizontally even on a different grade to either side.
    The ordinary saw cuts within the course keep identical relative advances.
    """
    def __init__(self,f,a,b,length,rise):
        self.host=f
        self.lod=f.lod
        self.profile=getattr(f,'profile','source');self.lean=getattr(f,'lean',False)
        self.half=length*.5
        self.st=rise/length
        self.ct=max(0.,1-self.st**2)**.5
        self.terms=[v if isinstance(v,tuple) else (v,None) for v in (a,b)]

    def point(self,p):
        x,y,z=p
        result=[]
        for sign,(safe,tan) in zip((-1,1),self.terms):
            end=sign*self.half
            if tan is None:
                result.append((end+safe*y,y,z))
                continue
            # Narrow the heel before projecting it. A longer backing wedge
            # would reach beyond the next internal cut on acute turns.
            width=y*min(1.,.58*self.half/(.397*abs(tan)))
            along=tan*width
            result.append((end+self.ct*along+self.st*z,width,self.ct*z-self.st*along))
        t=(x+self.half-self.terms[0][0]*y)/(2*self.half+(self.terms[1][0]-self.terms[0][0])*y)
        return [a+(b-a)*t for a,b in zip(*result)]

    def face(self,material,points,*args,**kwargs):
        self.host.face(material,[self.point(p) for p in points],*args,**kwargs)


def bedding(f,p,q,length,start,end):
    """Mortar under two adjacent slabs. Omit for a freestanding stone kerb."""
    if f.lod:return
    seed=','.join(f'{x:.4f}' for x in (*p,*q))
    start,end=[v[0] if isinstance(v,tuple) else v for v in (start,end)]
    # The raised walk and road slabs have independent edge sampling.
    # At an open lime joint the two worn edges may retreat by millimetres.
    # Carry the kerb bed beneath both surfaces with short buried returns
    # into neighbouring mitres. This is entirely below the walk support.
    # Leave these returns square under splayed tops. A clipped mitre
    # would open the inset shoulder again right at the course end.
    half=length*.5+.014
    width=.431 if abs(start)>.36 or abs(end)>.36 else .031
    # Under a pitched return either shoulder can fall clear of a square
    # footing. Restrict the bedding to the joint between the two slabs.
    heel=-.296
    if abs(q[2]-p[2])>.014*length:
        heel,width=-.016,.016
    base=[(-half,heel),(half,heel),(half,width),(-half,width)]
    surface=-random.Random(seed+'/bed').uniform(.011,.017)
    if f.lean:return f.face('basalt',[(*pt,surface) for pt in base])
    f.loft('basalt',[[(*pt,z) for pt in base] for z in (-.047,surface)],wrap=False)

def fit(f,p,q,length,detail,start=0.,end=0.):
    # Separate local streams for pattern and manufacture. Changing a chip,
    # the chunk origin or the LOD must not shift the next joint.
    if isinstance(start,tuple) or isinstance(end,tuple):
        f=Return(f,start,end,length,q[2]-p[2])
        start,end=[v for v,_ in f.terms]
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
