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
    import bloom_ay as bloom
    from stock import WELK, WHITE, FLOOD
    g = bays.rng(f"flower{seed}")
    for i in range(petals):
        a = math.tau*i/petals
        d = np.array((math.cos(a), math.sin(a), 0.))
        t = np.array((-d[1], d[0], 0.))
        extent = g.uniform(.48,.72) if i%2 else g.uniform(.31,.44)
        # Roll both margins around a recessed central petal, closing its underside.
        u=np.linspace(0.,1.,11)
        run=radius*(.51+.54*u+.18*np.sin(math.pi*u))
        rib=np.array([-.46,.32,.59,.12,-.13,.62,-.13,.12,.59,.32,-.46,-.73,-.46])
        span=np.array([-1.,-1.,-.85,-.74,-.47,0,.47,.74,.85,1.,1.,0.,-1.])
        centre=run[:,None]*d+(height+.021+extent*u)[:,None]*[0,0,1]
        width=radius*math.pi/petals*(.48+.72*np.sin(math.pi*u))*(1.-.96*u**4)
        P=centre[:,None]+width[:,None,None]*(span[:,None]*t+rib[:,None]*d*.54)
        uv=np.stack(np.meshgrid(span*.037+i*.17,u*.22),2)
        m.grid(FLOOD,P,uv,(.63+.34*u)[:,None]*(.71+.42*rib),True)
        bloom.bead(m,P[:,5],.018,WHITE,d,.92,.97-.82*u**3,n=5)
        if i%2:
            W.crystal(m, d*radius*.43+(0,0,height+.2), point*g.uniform(.43,.66),radius*.16,
                      d[:2]*.30,seed=i)
    W.crystal(m,(0,0,height+.21),point,radius*.39,(.04,-.06),seed=seed)
    # The facets facing away from the inner light are translucent blue.
    for j,(_,_,colour,_) in enumerate(m.parts[WELK]):
        colour*=np.array([.31,.68,1.])*(.085,.43,.17,.055,.54,.25)[j%6]
    m.solid((0,0,height+.29),(.72,.72,.58))
    return m
