"""Lime washed out of the occupied spans. Coordinates on the wall in metres."""
import numpy as np
import shapely as sh

import bays
from lite import craft, parts
from stock import BRICK, BRONZE, PLASTER, W as OAK


def loss(g, x, z, rx, rz):
    """Undercut along the beds of the brick, interrupted by short ragged bites."""
    n = int(2*np.pi*max(rx, rz)/.036)
    a = np.arange(n)*2*np.pi/n
    r = np.ones(n)
    for k, depth in ((6,.21), (17,.115), (39,.052)):
        r += np.interp(a, np.arange(k)*2*np.pi/k, g.uniform(-depth,depth,k), period=2*np.pi)
    u = x+rx*r*np.cos(a)
    v = z+rz*r*np.sin(a)
    # The brick sheet has roughly 54 courses per four metres.
    v += .72*(np.round(v*13.5)/13.5-v)
    q = np.column_stack((u,v))+g.uniform(-.012,.012,(n,2))
    return sh.Polygon(q).buffer(0).simplify(.009)


def lime(m, f, holes, seed, sill, rear=None):
    g = bays.rng(f"lost lime {seed}")
    base = 0 if rear is None else 1.12
    mask = sh.box(0,base,f.L,f.H)
    holes = list(holes)
    if rear is None:
        scars = [(.53,.49,.89,.84),(4.55,.58,.95,.86),(.98,2.51,.67,.76),
                 (3.62,3.81,.94,.78),(2.42,4.38,.67,.56),(1.56,1.53,.25,.19)]
        if sill < 2:
            scars.extend([(2.33,.24,.55,.41),(3.44,.85,.22,.18)])
    else:
        holes.extend(p.exterior.coords for p in sh.get_parts(mask-sh.Polygon(rear)) if p.area)
        scars = [(1.52,1.37,.51,.65),(3.59,3.14,.53,.56),(2.23,4.32,.61,.53),
                 (4.54,1.72,.32,.56),(.96,2.69,.37,.36)]
    open_wall = mask-sh.union_all([sh.Polygon(o) for o in holes])
    flaws = []
    for x,z,w,h in scars:
        if seed % 4 in (2,3):
            x = f.L-x
        flaws.append(loss(g,x+g.uniform(-.17,.17),z+g.uniform(-.12,.12),w,h))
    exposed = sh.union_all(flaws) & open_wall
    bare = [p.exterior.coords for p in sh.get_parts(exposed) if p.area>.05]
    f.u0 = seed*1.31

    def tint(p):
        x, z = p[:,0], p[:,2]
        rising = z+.11*np.sin(4*x+seed)+.07*np.sin(11*x)
        value = np.interp(rising,[0,.37,.91,f.H-.84,f.H],[.37,.69,1.,1.,.54])
        return value[:,None]*[.96,1.,.99]

    sills = [(f.L/2-.71,f.L/2+.71,sill,.65)] if sill else ()
    parts.walled(m,f,PLASTER,holes,bare=bare,under=BRICK,deep=.029,h0=base,
                 cuts=(.33,.68,1.48,2.68,3.57,4.12),tint=tint,sills=sills)


def ledge(m, base):
    """A pair of oak knees under the projecting sill, fixed through the tenon."""
    for x in (-.49,.49):
        craft.member(m,(x,.04,base-.17),(x,-.18,base-.17),.114,.135,OAK,"beam1",
                     up=(0,0,1),arris=.009,taper=.82)
        craft.member(m,(x,.019,base-.42),(x,-.134,base-.216),.088,.082,OAK,"beam0",
                     up=(0,-1,0),arris=.009,col=.81)
        craft.pin(m,(x,0,base-.17),(x,-.18,base-.17),.014,BRONZE,"worn",6,(False,True))


def relieving_arch(m, opening, seed):
    """Shallow fan of fired bricks set just above the salvaged stone window rim."""
    g = bays.rng(f"arch heads {seed}")
    # Follow both shoulders from the spring to the point.
    for s in (-1,1):
        path = opening[2:len(opening)//2+2].copy()
        path[:,0] = s*(path[:,0]-opening[0,0]-(opening[1,0]-opening[0,0])/2)
        grad = np.gradient(path,axis=0)
        normal = grad[:,::-1]*[s,-s]/np.linalg.norm(grad,axis=1)[:,None]
        normal[-1] = (0,1.13)
        inner = path+.136*normal
        outer = path+.273*normal
        for j in range(len(path)-1):
            corners = np.array([inner[j],outer[j],outer[j+1],inner[j+1]])
            if s<0:
                corners = corners[::-1]
            corners += .07*(corners[[3,2,1,0]]-corners)
            depth = g.uniform(.045,.067) if j >= 6 else g.uniform(.008,.015)
            face = np.column_stack((corners[:,0],np.full(4,-depth),corners[:,1]))
            # Keep the face inside one fired stretcher of AyBrick.
            u,v = [(61,10),(191,8),(102,47),(215,46),(101,84)][g.integers(5)]
            uv = (np.array([[0,0],[74,0],[74,21],[0,21]])+[u,v])/2048
            m.quad(BRICK,*face,uv,col=g.uniform(.76,1.04))
            back = face+[0,depth+.035,0]
            for i in range(4):
                k = (i+1)%4
                m.quad(BRICK,face[k],face[i],back[i],back[k],uv,col=.72)


def pegs(m, f, window):
    """Drawbore pins at the braces, plus the framed casement on the middle bay."""
    def pin(x, h, depth):
        craft.pin(m,f.at(f.L/2+x,h),f.at(f.L/2+x,h,depth),.015,BRONZE,"worn",6,(False,True))

    for side in (-1,1):
        for x in (.75,1.45):
            pin(side*x,1.14,.11)
            pin(side*x,2.72,.09)
        if window:
            for h in (1.6,2.3):
                for x in (.74,1.11):
                    pin(side*x,h,.148)
    if not window:
        return
    for h in (1.74,2.14):
        for x in (-.31,.31):
            craft.member(m,(x-.28,.092,h),(x+.28,.092,h),.031,.034,OAK,"edge",arris=.003)
    for x in (-.31,.31):
        craft.member(m,(x,.105,1.35),(x,.105,2.55),.024,.033,BRONZE,"bar",up=f.out,arris=.003)
    craft.member(m,(-.71,-.025,2.57),(.71,-.025,2.57),.108,.17,OAK,"beam1",up=f.out,arris=.008)
