"""Stone and tackle for the high landings. All rigging is fixed to the work."""
from vs_stock import (BRZ, DARK, ROPE, TRIM, WOOD, Face, Mesh, block, craft,
                      math, np, parts, rand, strip, unit)
from vs_made import STONE, Z, planks
from vs_relief import fan
import vs_tower as T
import vs_wall as W


def landing(back=.5):
    """A rider can turn on the head. Catch the exposed corners with keyed stones."""
    width = 3.2+16*back
    m = W.stepped(width, 9, .75, back, climb=False)
    R = rand("landing")
    for i in range(9):
        r = width/2-i*back
        z = .75*i
        parts.ringstrip(m, T.square(2*r), z+.49, z+.57, .076, TRIM, strip("plain"), col=.64, back=.09)
        for x in (-1, 1):
            for y in (-1, 1):
                centre = x*(r-.17), y*(r-.17), z+.015
                block(m, centre, (.61,.61,.58), R, solid=False)
                block(m, (*centre[:2], z+.56), (.68,.68,.22), R, solid=False)
        if i < 8:
            for sign in (-1, 1):
                n = math.ceil((r-1.55)/1.13)
                step = (r-1.55)/n
                for j in range(n):
                    x = sign*(1.35+step*(j+.5))
                    block(m, (x,-r+.17,z+.57), (step-.023,.57,R.uniform(.202,.24)), R, solid=False)
        if i in (0,3,6):
            for sign in (-1,1):
                f = Face((-r,-r-.14,z), (r,-r-.14,z), (-r,-r-.14,z+.6), (r,-r-.14,z+.6))
                fan(m, f, r+sign*(r-.17), .06, .068, .39, 7)
    return m


def stair():
    m = W.stair(2.45, 27, .25, .30, seed=2)
    R = rand("great flight")
    for s in (-1, 1):
        x = 1.435*s
        for i in range(27):
            y = i*.30
            h = .42+(y+.25)*6.75/8.35
            block(m, (x,y+.12,h-.18), (.49,.34,R.uniform(.409,.45)), R, solid=False)
            # Heel stones flanking the worn centre.
            block(m, (s*1.05,y+.13,i*.25+.14), (.34,.315,.13), R, solid=False)
        for i in (0, 9, 18, 26):
            y = i*.3
            h = i*.25
            block(m, (x,y,h-.18), (.63,.58,1.13), R, solid=False)
            block(m, (x,y,h+.91), (.7,.64,.17), R, solid=False)
            block(m, (x,y,h+1.07), (.51,.46,.14), R, solid=False)
            f = Face((x-.3,y-.30,h), (x+.3,y-.30,h), (x-.3,y-.30,h+1), (x+.3,y-.30,h+1))
            fan(m, f, .30, .59, .077, .28, 5)
    return m


def bridge(L, rise, sag, seed, w=1.4):
    """Follow the plank joints. Both rails tie to the uprights above projecting cleats."""
    m = planks(L, w, sag, seed, rise=rise)
    R = rand(f"planks{L}{seed}")
    X = np.linspace(0, L, math.ceil(L/3.1)+1)
    for i in range(1,len(X)-1):
        X[i] += R.uniform(-.15,.15)
    heights = rise*X/L-sag*(1-(X/L*2-1)**2)
    for x,z in zip(X,heights):
        craft.member(m,(x,-w*.64,z-.117),(x,w*.64,z-.117),.14,.18,DARK,"beam1",arris=.013)
    for side in (-1,1):
        y = side*(w/2-.055)
        prev = None
        for i,(x,z) in enumerate(zip(X,heights)):
            p = (x,y,z+.56)
            craft.turns(m,p,Z,.092,.092,3,.014,ROPE)
            craft.turns(m,(x,y+side*.126,z-.117),(0,1,0),.14,.18,3,.018,ROPE)
            if prev is not None:
                craft.rope(m,craft.sag(prev,p,R.uniform(.09,.17),7),.024,ROPE,sides=5,tail=False)
            if (seed+i+side)%3:
                a = np.array([x,y+side*.125,z-.19])
                craft.rope(m,[a,a+[.043,side*.075,-.09],a+[.032,side*.095,-.25],
                              a+[R.uniform(-.11,.11),side*.12,R.uniform(-.69,-.36)]],.017,ROPE,sides=5)
            prev = p
    return m


def lip():
    m = T.lip(deep=1.6)
    for w,d,z,h,k in [(2.72,1.68,-.23,.14,"rib"), (2.46,1.49,-.39,.18,"names"),
                      (2.16,1.29,-.53,.14,"a"), (1.99,1.08,-.63,.11,"rib")]:
        craft.member(m,(-w/2,-d/2,z),(w/2,-d/2,z),d,h,STONE,k,arris=.024)
    for x in (-.83,.83):
        craft.member(m,(x,-.18,-1.39),(x,-.18,-.54),.67,.59,STONE,"a",arris=.046)
        f = Face((x-.4,-.32,-1.5),(x+.4,-.32,-1.5),(x-.4,-.32,0),(x+.4,-.32,0))
        fan(m,f,.4,.23,.21,.62,9)
    return m


def crown(w, count, over, hook, corners):
    """Stone sleeves sit on the four rising ribs, below the inward turn."""
    v = w-T.STEP*count
    fat = w/9.6*.35+.65
    m = Mesh()
    for z,h,out,band in [(-.67,.12,.21,"plain"),(-.52,.29,.25,"rib"),(-.205,.14,.33,"plain")]:
        parts.ringstrip(m,T.square(v),z,z+h,out,TRIM,strip(band),col=.96,back=.09)
    for i in corners:
        radial = unit([*T.square(2)[(i+2)%4],0])
        for q,offset,slope in [(.07,.082,.28/over),(.32,.16,0),(.62,-.10*hook,-1.35*hook/over),(.86,-.62*hook,-3*hook/over)]:
            width = .62*fat*(1-.86*q**1.5)
            depth = .62*fat*(1-.80*q**1.5)
            axis = unit(Z+radial*slope)
            out = unit(radial-Z*slope)
            p = radial*(v/math.sqrt(2)+offset)+Z*(over*q)-out*.42*depth
            craft.hoop(m,p,axis,width,depth,.22*width,STONE,"rib",up=out,gauge=.046)
            craft.hoop(m,p+axis*.168*width,axis,width,depth,.082*width,BRZ,"strap",up=out,gauge=.029)
    return m


def cradle():
    """The packers' trestle with a bolted top rail for the riding shell."""
    m = Mesh()
    craft.member(m,(-1.36,0,2.53),(1.36,0,2.53),.16,.16,WOOD,"beam1",arris=.014)
    for x in (-1.14,1.14):
        for side in (-1,1):
            a,b = np.array([x,.64*side,0]),np.array([x,0,2.57])
            craft.member(m,a,b,.14,.13,DARK,"beam0",arris=.009)
            craft.hoop(m,a+(b-a)*.09,b-a,.14,.13,.16,BRZ,"strap")
        craft.member(m,(x,-.51,.74),(x,.51,.74),.116,.1,WOOD,"beam1")
        craft.turns(m,(x,0,2.53),(1,0,0),.2,.18,6,.018,ROPE)
        m.solid((x,0,.4),(.16,1.06,.8))
    return m


def lightwell():
    """The hood projects from a sloping tower wall. A socket under the key holds the chain."""
    m = Mesh()
    for radius,depth,height,key in [(1.15,.46,.22,"a"),(1.28,.53,.08,"rib"),
                                    (1.38,.32,.16,"names"),(1.5,.23,.08,"a")]:
        t = np.linspace(0,math.tau,33)
        path = np.stack((radius*np.cos(t),radius*np.sin(t)*.05-depth*.37,radius*np.sin(t)),1)
        craft.bent(m,path,height,depth,STONE,key,up=(0,-1,0),arris=.012)
    craft.member(m,(0,0,1.25),(0,-.79,1.25),.36,.41,STONE,"rib",arris=.043)
    craft.turned(m,(0,-.60,1.07),-Z,[(0,.16),(.055,.15),(.095,.055)],BRZ,"plate",9)
    return m


def ruts():
    """The carters bend east to clear the fire. Bare flagstones show in the wheel tracks."""
    from vs_hall import drift
    from vs_stock import noise2

    def track(x,y):
        return abs(x-1.74-.64*np.sin((y+14)*.23))-.82

    def height(x,y):
        d = track(x,y)
        silt = .024+.055*noise2(x,y,4)+.024*np.sin(y*2+x*3)
        bank = .058*np.exp(-((abs(d)-.21)/.13)**2)-.11*np.exp(-(d/.106)**2)
        edge = np.minimum(np.minimum(x+.7,4.3-x), np.minimum(y+20.,-6.-y))
        return np.minimum(silt+bank,.53*edge-.09)

    def colour(x,y):
        return (1-.47*np.exp(-(track(x,y)/.19)**2))[...,None]*[.51,.38,.26]

    return drift([(-.7,-20.),(4.3,-20.),(4.3,-6.),(-.7,-6.)], height, col=colour, cell=.17, solid=False)
