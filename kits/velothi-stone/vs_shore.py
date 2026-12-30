"""Bala Karag. Scoured tower footings and the fishermen's broken approach."""
import math
import numpy as np
from vs_stock import Mesh, WALL, FLOOR, TRIM, ROPE, block, rand, tube, curve


def batter(w, level, seed):
    """Mortared setbacks rooted at each storey's corner. Stop short of the central path."""
    m,R=Mesh(),rand(seed)
    half=w/2-.32
    for j in range(level*2+2):
        rise=1.88*j
        face=half-rise*.05
        out=.31+1.84*(1-j/(level*2+2))
        for i in range(3):
            d=out-.16*i
            z=rise+(.0,1.46,1.74)[i]
            h=(1.47,.29,.14)[i]
            for x in (-.79,.79):
                block(m,(face-1.44+x,-face-d*.39,z-1.22),
                     (1.57,d+.8,h),R,mat=WALL if i==0 else TRIM,
                     tilt=0,col=R.uniform(.72,1.06),solid=True)
        if j%2==0:
            block(m,(face-.31,-face-.79*out,rise-1.25),
                  (.62,.54,1.95),R,mat=FLOOR,tilt=0,solid=True)
    return m


def causeway(seed=81):
    """One run of the surviving outer edge, from the first pier forwards."""
    m,R=Mesh(),rand(seed)
    for i in range(19):
        y=1.24*i
        if R.random()<.21:
            continue
        x=R.uniform(-.053,.135)
        block(m,(x,y,-.38),(.71,1.19,R.uniform(.44,.64)),R,mat=WALL,
              yaw=R.uniform(-.11,.11),tilt=0)
        if i%4==0:
            for j in range(R.randrange(1,4)):
                block(m,(x,y+.086*j,.136+.26*j),(.61,.69,.27),R,
                      yaw=R.uniform(-.17,.16),tilt=0)
        for j in range(6):
            size=R.uniform(.05,.21)
            block(m,(x+R.uniform(-.46,.46),y+R.uniform(-.48,.48),-.014),
                  (size,size*.81,size*.58),R,mat=FLOOR,yaw=R.random()*4,solid=False)
    return m


def stumps(seed):
    m,R=Mesh(),rand(seed)
    for j in range(4):
        x,y=R.uniform(-.44,.44),R.uniform(-.49,.49)
        for i in range(R.randrange(3,7)):
            block(m,(x,y,-.92+.422*i),(.81,.9,.44),R,mat=WALL,yaw=.17*j,
                  tilt=0)
    return m


def net(w=2.56,h=1.44):
    """Knotted to a pair of posts in the ruined breakwater."""
    m,R=Mesh(),rand("fowling")
    for side in (-1,1):
        block(m,(side*w/2,0,-.48),(.31,.27,h+.71),R,solid=True)
    def sag(u,v):
        z=h*(1-.79*v)-.45*(1-u*u)
        return np.stack([w*u*.5,-.19-.34*v*v+.063*np.cos(u*12+v),z],1)
    for u in np.linspace(-1,1,17):
        v=np.linspace(0,1,9)
        tube(m,ROPE.mat,sag(u+v*0,v),.012,4)
    for v in np.linspace(0,1,9):
        u=np.linspace(-1,1,17)
        tube(m,ROPE.mat,sag(u,v+u*0),.029 if v in (0,1) else .012,4)
    return m
