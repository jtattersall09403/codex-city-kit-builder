"""The fortification and the grain crossing both use the old masonry core."""
from math import pi, hypot, atan2, ceil
from functools import partial


def joint(f, length):
    """Coursed closure between full panels. The width is a cut, never a scaled reference."""
    f.box('oldstone', 0, 0, 1.64, length, 1.74, 11.28, hit=True)
    for side in (-1, 1):
        f.box('splash', 0, side*.902, -1.39, length, .36, 4.5, .016)
        for j in range(10):
            f.box('freestone' if j % 4 else 'patina', 0, side*.875,
                  1.17 + .62*j, length-.009, .19, .612, .012)
    f.box('freestone', 0, 0, 7.31, length, 2.37, .24, .012)
    f.box('oldstone', 0, -.79, 7.7, length, .57, .6, .01, True)
    f.box('ivory', 0, -.79, 8.03, length, .69, .14, .01)


def belvedere(f):
    """Use the near clay substrates on the distant tower's bed and hip caps."""
    from base_stock import lib
    if not f.lod or f.profile!='game':
        return lib['Belvedere'](f)
    previous=getattr(f,'distant_ceramic',None)
    f.distant_ceramic='fired'
    try:
        lib['Belvedere'](f)
    finally:
        if previous is None:
            del f.distant_ceramic
        else:
            f.distant_ceramic=previous
    # The tower has one umber surface, the dark sheathing under the caps.
    f.faces['smoked'].extend(f.faces.pop('umber'))


def curtain(lib, put, points, gates):
    from base_stock import lib as blackwood
    lib['Belvedere']=belvedere
    for name in ('Throat', 'Curtain', 'Bastion'):
        lib[name] = blackwood[name]
    def wide(f):
        from base_stock import fit_defences
        blackwood['Throat'](f)
        fit_defences('Throat',f)
    lib['HighThroat']=wide
    def extent(i):
        return 3.2*1.228 if gate.get(i)=='Coldbrine' else (3.2 if i in gate else 2.28)
    n = len(points)
    gate = {i:key for key, i in gates.items()}
    for i, (x,y) in enumerate(points):
        left, right = points[i-1], points[(i+1)%n]
        yaw = atan2(right[1]-left[1], right[0]-left[0])
        # The polygon is clockwise. The carved outer face looks outwards.
        if i in gate:
            put('HighThroat' if gate[i]=='Coldbrine' else 'Throat',x,y,0,yaw+pi,gate[i])
        else:
            put('Belvedere' if i in (1,3,8) else 'Bastion',x,y,0,0,'Old wall')
        dx,dy = right[0]-x,right[1]-y
        span = hypot(dx,dy)
        a = atan2(dy,dx)
        u,v = dx/span,dy/span
        start = extent(i)
        end = span-extent((i+1)%n)
        if end < start:
            raise ValueError('two wall nodes too close', i)
        while end-start >= 6.4-1e-7:
            t = start+3.2
            put('Curtain',x+t*u,y+t*v,0,a+pi,'Old wall')
            start += 6.4
        if end-start > .0001:
            t = (end+start)*.5
            mm = round((end-start)*1000)
            key = 'GrainCut'+str(mm)
            lib[key] = partial(joint,length=mm/1000)
            put(key,x+t*u,y+t*v,0,a+pi,'Old wall')


def bent(f):
    for y in (-2.28,2.28):
        for x in (-.57,.57):
            f.turn('drift',x,y,[(-10,.268),(-1.72,.242),(-1.21,.235)],12)
            for z in (-1.94,-1.7):
                f.turn('iron',x,y,[(z-.062,.27),(z+.062,.27)],12)
        f.beam('oak',(-.57,y,-3.82),(.57,y,-1.24),.22,.23,.014)
        f.box('oak',0,y,-1.193,1.8,.616,.44,.024)
    f.box('oak',0,0,-1.081,1.52,6.3,.29,.014)
    for x in (-.57,.57):
        for side in (-1,1):
            f.beam('drift',(x,side*2.28,-3.5),(x,side*.49,-1.12),.2,.21,.012)


def crossing(lib,put,x0,x1,y):
    from paving import causeway
    if (x1-x0)%4:raise ValueError('crossing must use complete 4m beds')
    lib.update(Causeway=partial(causeway,laid=True),GrainBent=bent)
    for x in range(x0,x1,4):
        put('Causeway',x+2,y,0,-pi/2,'Grain bridge')
        if (x-x0)%8==0:put('GrainBent',x+2,y,0,0,'Grain bridge')


def sale(f):
    from market_walk import stall
    stall(f)
    for side in (-1,1):
        f.box('oak',side*1.22,.45,1.365,.117,.136,2.73,.01,True)
        f.beam('drift',(side*1.22,-.84,2.29),(side*1.22,.82,2.74),.087,.105,.01)
        f.beam('oak',(side*1.22,.45,1.72),(side*1.22,-.57,2.35),.07,.07)
    # The bearing of each roller overlaps the ends of the side rails.
    # The full strip width follows X. A beam along Y put the stripes on edge.
    for y,z in ((-.84,2.367),(.82,2.817)):
        f.beam('oak',(-1.404,y,z),(1.404,y,z),.108,rounds=10)
    _sale_cover(f)
    f.socket('attendant',0,1.12,0)


def _sale_cover(f):
    """Alternating madder and woven bands sewn across the sale counter."""
    from fibre_stock import skin, master
    from math import sin, cos, tau
    rows = []
    # Retain the crest and trough of every dye band at distance.
    steps, spans = (8,12) if master(f) else ((2,3) if f.lod else (4,6))
    for i in range(9*steps+1):
        u = i/steps
        x = (u-4.5)*.31
        crease = .5-.5*cos(tau*u)
        fall = .061*(1-min(1.,abs(x)/1.22)**2)+.011*crease
        row = []
        # Developed length keeps the grain running through the turned edge.
        length = 0.
        def add(y,z,dy,dz):
            nonlocal length
            if row:
                _,py,pz = row[-1][0]
                length += hypot(y-py,z-pz)
            row.append(((x,y,z),(x,y+dy,z+dz),(x,length)))
        for j in range(spans+1):
            t = j/spans
            add(.82-1.66*t,2.878-.45*t-sin(pi*t)*fall,.001,-.026 if j in (0,spans) else -.006)
        for j in range(1,4):
            a = pi*j/6
            add(-.84-.061*sin(a),2.367+.061*cos(a),.016*sin(a),-.016*cos(a))
        add(-.911-.006*sin(4.94*u),2.256-.034*crease-.009*cos(3.82*u),.006,0)
        rows.append(row)
    skin(f,rows,lambda i,j:'madder' if i//steps%2 else 'wicker',paired=True)
