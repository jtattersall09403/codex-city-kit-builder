"""The timber table. Local water at zero, floor sections at their walking plane."""
import math
import numpy as np

import frame
import weave
from stock import COAST, DARK, WOOD, Mesh, V, Z, craft, works
from lite import grown


def trunk(top=5.4, foot=-3., r=.52, state="sound", seed=0):
    """A standing tree with its roots in the mud, or a snapped length along +X."""
    if state not in ("sound", "wormed", "fallen") or not foot < 0 < top or r <= 0:
        raise ValueError((state, foot, top, r))
    m = Mesh()
    g = np.random.default_rng(seed)
    down = state == "fallen"
    # Irregular flutes widen into buttresses at the water. Borer galleries
    # depress the surface itself, keeping the shadow and the rim together.
    a, t = np.meshgrid(np.linspace(0, math.tau, 49), np.linspace(0, 1, 33))
    z = foot+(top-foot)*t
    b = a+.052*np.sin(z*1.3+seed)
    ridge = np.cos(7*b+seed)*.075 + np.sin(13*b)*.04 + np.sin(21*b+.3*z)*.032
    root = np.exp(-((z-.12)/1.24)**2)
    radius = r*(1.14-.25*t+ridge+root*(.24+.18*np.cos(7*b+seed)))
    bore = np.zeros_like(t)
    if state != "sound":
        for _ in range(25):
            u,v = g.integers(0,48),g.integers(10,24)
            bore = np.maximum(bore,np.exp(-65*(1-np.cos(a-u*math.tau/48))-((t*32-v)/.71)**2))
        radius *= 1-.39*bore
    if down:
        z += (t**14-(1-t)**14)*(.28*np.sin(11*a)+.13*np.cos(19*a))
    x,y = radius*np.cos(a),radius*np.sin(a)
    P = np.stack((z-foot,y,-x) if down else (x,y,z),-1)
    row = DARK.v("board2",.5-.46*np.cos(4*a))
    uv = np.stack((z/DARK.metres,row),-1)
    col = (1+ridge*2)*(.95-.77*bore)*np.clip(.86+.22*z,.5,1.)
    m.grid(DARK.mat,P,uv,col[...,None]*(1-root[...,None]*np.array([.31,.04,.37])))
    for j in (0,-1):
        hub = P[j,:-1].mean(0)
        for p,q in zip(P[j],P[j,1:]):
            m.tris(WOOD.mat,[hub,p,q] if j else [hub,q,p],
                   [[0,WOOD.v("end",.5)],[.18,WOOD.v("end",.15)],[.18,WOOD.v("end",.85)]],.69)
    m.hull(P[[0,-1],:-1:6]*( (1.,.94,.94) if down else (.94,.94,1.)))
    if not down:
        for i in range(7):
            theta = (i*math.tau-seed)/7
            u = V(math.cos(theta),math.sin(theta),0)
            path = [u*r*d+Z*h for d,h in ((.63,min(1.9,top*.9)),(1.12,1.05),(1.37,.62),(1.97,.13),(2.24,-.37),(2.6,foot))]
            grown.root(m,path,r*.39,.055,DARK,row="board1",moss=.67,seed=seed+i)
        weave.lash(m,(0,0,top-.39),Z,r*.93,n=5,rope=.025,per=20)
    return m


def bay(span=4.8, depth=4.8, opening=None, seed=0, edges=""):
    """Tenoned bearers across the two ends. A hatch stays clear through the joists."""
    w,d = span/2,depth/2
    if opening:
        x,y,X,Y = opening
        if not (-w+.25 < x < X < w-.25 and -d+.25 < y < Y < d-.25):
            raise ValueError("opening crosses a bearer")
    m = frame.deck(span,depth,hole=opening,who=COAST,edges=edges,seed=seed)
    for j in (-1,1):
        v = j*(d-.13)
        craft.member(m,(-w,v,-.39),(w,v,-.39),.245,.39,WOOD,"beam1",seed=seed+j)
        m.solid((0,v,-.39),(span,.245,.39))
        for side in (-1,1):
            a,b = (side*(w-.18),v,-1.54),(side*(w-1.34),v,-.47)
            craft.member(m,a,b,.2,.22,WOOD,"beam0",seed=seed)
            for f in (.18,.87):
                x,y,z = np.array(a)*f+np.array(b)*(1-f)
                works.pole(m,(x,y-.13,z),(x,y+.13,z),.042,DARK,sides=8)
    return m
