"""Walkable apron and flower bowl for a healing spring or bath rim."""
import math
import numpy as np

import bays
import works_ay as W
from lite.mesh import Mesh
from stock import TRIM, PAVE, BRONZE, slab


def apron(width=6., depth=3.8, rise=1., seed=12):
    """Origin at the centre of the foundation. The open approach faces +Y."""
    m = Mesh()
    a, b = width/2, depth/2
    for z, top, step, row in ((-.7,.18,0.,"mould"), (.16,.75,.08,"wells"), (.74,.89,0.,"script")):
        slab(m, TRIM, -a+step,-b+step,a-step,b-step, z*rise, top*rise, .025, row=bays.band(row))
    g = bays.rng(f"spring{seed}")
    for i in range(4):
        for j in range(3):
            x, y = -a+i*width/4, -b+j*depth/3
            slab(m, PAVE, x, y, x+width/4,y+depth/3, .885*rise,rise, .012, g.uniform(.8,.99))
    m.solid((0,0,(rise-.7)/2),(width, depth, rise+.7))
    return m


def flower(height=1.02, radius=.53, point=1.25, petals=10, seed=5):
    """The stone and its setting share one base for siting and removal."""
    m = W.altar(h=height, glow=False)
    bays.spun(m, (0,0,height), [(.72*radius,0,"mould"), (.58*radius,.11,"wells"),
                              (.78*radius,.24,"mould"), (.33*radius,.25,"plain")], 16)
    g = bays.rng(f"flower{seed}")
    for i in range(petals):
        a = math.tau*i/petals
        d = np.array((math.cos(a), math.sin(a), 0.))
        t = np.array((-d[1], d[0], 0.))
        extent = g.uniform(.48,.72) if i%2 else g.uniform(.31,.44)
        grid = []
        for z,r,w,rib in ((0,.53,.45,.07),(.42,.84,1.,.17),(.72,1.,.67,.13),(1.,1.09,.035,.01)):
            line = np.array([r,r+rib,r])[:,None]*d
            line += np.array([-.98,0,.98])[:,None]*math.pi/petals*w*t
            grid.append((0,0,height+.04+z*extent)+line*radius)
        p = np.array(grid)
        uv = np.stack([(p@t)*.6+i*.24, .014+(p[...,2]-height)*.13],axis=-1)
        m.grid(TRIM,p,uv, np.broadcast_to([.63,1.,.76],(4,3)))
        m.grid(TRIM,p[:,::-1],uv[:,::-1],.69)
        if i%2:
            W.crystal(m, d*radius*.43+(0,0,height+.2), point*g.uniform(.43,.66),radius*.16,
                      d[:2]*.30,seed=i)
    W.crystal(m,(0,0,height+.21),point,radius*.39,(.04,-.06),seed=seed)
    m.solid((0,0,height+.29),(.72,.72,.58))
    return m
